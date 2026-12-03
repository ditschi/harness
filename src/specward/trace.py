"""Static gate: `specward check` and the human `specward accept`."""

from __future__ import annotations

import subprocess
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path

from specward import lock, paths, proof, spec

MAX_LINES = 40
ACCEPTABLE = ("ADDED", "MODIFIED")


class UsageError(Exception):
    """Bad invocation or repository layout (exit code 2)."""


@dataclass
class Result:
    errors: list[str]
    warnings: list[str]
    summary: str

    @property
    def code(self) -> int:
        return 1 if self.errors else 0

    def lines(self) -> list[str]:
        body = [f"FAIL {e}" for e in self.errors] + [f"WARN {w}" for w in self.warnings]
        if len(body) > MAX_LINES - 1:
            body = [*body[: MAX_LINES - 2], f"… {len(body) - (MAX_LINES - 2)} more"]
        return [*body, self.summary]


def require_openspec(root: Path) -> None:
    if not (root / "openspec").is_dir():
        raise UsageError(f"{root}: no openspec/ directory")


def require_commit(root: Path, ref: str) -> None:
    """`--base REF` must name a commit (`git rev-parse --verify`)."""
    cmd = ["git", "-C", str(root), "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"]
    if ref.startswith("-") or subprocess.run(cmd, capture_output=True).returncode != 0:
        raise UsageError(f"--base {ref!r}: not a commit")


def run_git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    cmd = ["git", "-C", str(root), "-c", "core.quotepath=off", *args]
    return subprocess.run(cmd, capture_output=True, text=True)


def merge_base(root: Path, ref: str) -> str:
    out = run_git(root, "merge-base", ref, "HEAD")
    if out.returncode != 0:
        raise UsageError(f"--base {ref!r}: no merge base with HEAD")
    return out.stdout.strip()


def changed_files(root: Path, rev: str) -> list[str]:
    """Files changed by the commits since `rev` (renames count as delete plus add)."""
    out = run_git(root, "diff", "--name-only", "--no-renames", rev, "HEAD")
    return out.stdout.splitlines()


def lock_at(root: Path, rev: str) -> dict[str, lock.Entry]:
    """`trace.lock` as committed at `rev`; empty when it does not exist there."""
    out = run_git(root, "show", f"{rev}:{lock.LOCK}")
    return lock.parse_lock(out.stdout) if out.returncode == 0 else {}


def lock_changes(old: dict[str, lock.Entry], new: dict[str, lock.Entry]) -> dict[str, str]:
    """{ID: owning change} for lock entries added, changed or removed."""
    return {
        sid: (new.get(sid) or old[sid]).change_id
        for sid in sorted(old.keys() | new.keys())
        if old.get(sid) != new.get(sid)
    }


def plan_pr_errors(root: Path, base: str) -> list[str]:
    """A PR that changes trace.lock touches only change folders (R-TRACE-13)."""
    rev = merge_base(root, base)
    files = changed_files(root, rev)
    if lock.LOCK not in files:
        return []
    prefix = f"{paths.CHANGES}/"
    errors = [
        f"{f}: a PR that changes trace.lock may touch only {prefix}"
        for f in files
        if f != lock.LOCK and not f.startswith(prefix)
    ]
    touched = {f.split("/")[2] for f in files if f.startswith(prefix) and f.count("/") > 2}
    try:
        changes = lock_changes(lock_at(root, rev), lock_at(root, "HEAD"))
    except lock.LockError as exc:
        return [*errors, f"{lock.LOCK}: {exc}"]
    return errors + [
        f"{sid}: lock change of {cid}, which this PR does not touch"
        for sid, cid in changes.items()
        if cid not in touched
    ]


def parse_dir(root: Path, rel_dir: str, errors: list[str], delta: bool) -> list[spec.ParsedFile]:
    parsed = []
    for rel in paths.spec_files(root, rel_dir, errors):
        try:
            text = paths.read_text(root, rel)
        except (paths.PathError, OSError) as exc:
            errors.append(str(exc))
            continue
        pf = spec.parse(text, rel, delta=delta)
        errors.extend(str(e) for e in pf.errors)
        parsed.append(pf)
    return parsed


def _read_lock(root: Path, errors: list[str]) -> dict[str, lock.Entry]:
    path = root / lock.LOCK
    if not (path.exists() or path.is_symlink()):
        return {}
    try:
        return lock.parse_lock(paths.read_text(root, lock.LOCK))
    except paths.PathError as exc:
        errors.append(str(exc))
    except lock.LockError as exc:
        errors.append(f"{lock.LOCK}: {exc}")
    return {}


def check(root: Path, base: str | None = None, junit: Path | None = None) -> Result:
    """Default check, stricter against a base commit, test proof with a JUnit report."""
    require_openspec(root)
    if base is not None:
        require_commit(root, base)
    if junit is not None and not junit.is_file():
        raise UsageError(f"--junit {junit.as_posix()}: no such file")
    errors: list[str] = []
    warnings: list[str] = []
    specs = parse_dir(root, paths.SPECS, errors, delta=False)
    deltas = [
        (cid, pf)
        for cid in paths.active_changes(root, errors)
        for pf in parse_dir(root, f"{paths.CHANGES}/{cid}/specs", errors, delta=True)
    ]
    entries = _read_lock(root, errors)

    in_spec: dict[str, spec.Scenario] = {}
    for s in (s for pf in specs for s in pf.scenarios):
        if s.id in in_spec:
            errors.append(f"{s.id}: duplicate ID ({in_spec[s.id].where}, {s.where})")
        in_spec.setdefault(s.id, s)
    in_delta: dict[str, tuple[str, spec.Scenario]] = {}
    for cid, s in ((cid, s) for cid, pf in deltas for s in pf.scenarios):
        if s.section not in ACCEPTABLE:
            continue
        if s.id in in_delta:
            errors.append(f"{s.id}: duplicate ID ({in_delta[s.id][1].where}, {s.where})")
        elif s.section == "ADDED" and s.id in in_spec:
            errors.append(f"{s.id}: ID already exists ({in_spec[s.id].where}, {s.where})")
        else:
            in_delta[s.id] = (cid, s)

    # Decision 1: an entry of an active change is compared to that change's delta.
    for sid, entry in sorted(entries.items()):
        cid, delta_s = in_delta.get(sid, (None, None))
        target = delta_s if cid == entry.change_id else in_spec.get(sid, delta_s)
        if target is None:
            errors.append(f"{sid}: in trace.lock but scenario not found")
        elif target.text_hash != entry.text_hash:
            errors.append(f"{sid}: text changed since acceptance")
    errors += [f"{sid}: not accepted" for sid in sorted(in_spec.keys() - entries.keys())]
    drafts = [
        (sid, cid)
        for sid, (cid, _) in sorted(in_delta.items())
        if sid not in entries or entries[sid].change_id != cid
    ]
    if base is not None:
        errors += [f"{sid}: draft in active change {cid}" for sid, cid in drafts]
        errors += plan_pr_errors(root, base)
    for pf in [*specs, *(pf for _, pf in deltas)]:
        for no in pf.open_lines:
            (errors if base is not None else warnings).append(f"{pf.file}:{no}: open question")

    accepted = f"{len(in_spec.keys() & entries.keys())} accepted"
    if junit is not None:
        required = sorted(sid for sid, s in in_spec.items() if s.verify == "test")
        manual = sum(s.verify == "manual" for s in in_spec.values())
        known = in_spec.keys() | in_delta.keys()
        delta_only = in_delta.keys() - in_spec.keys()
        found, verified = proof.check_report(junit, required, known, delta_only)
        errors += found + proof.hollow_tests(root)
        accepted += f", {verified} verified, {manual} manual"
    counts = (
        f"{len(in_spec)} spec scenarios ({accepted}), "
        f"{len(in_delta)} in active changes ({len(in_delta) - len(drafts)} accepted)"
    )
    if base is not None and junit is None:
        counts += "; verification not checked (no --junit)"
    status = f"FAIL, {len(errors)} errors" if errors else "ok"
    return Result(errors, warnings, f"check: {status} — {counts}")


def accept(
    root: Path,
    change_id: str,
    *,
    stdin_isatty: bool,
    env: Mapping[str, str],
    input_fn: Callable[[str], str],
) -> int:
    """Human acceptance of a change's ADDED/MODIFIED scenarios (R-TRACE-09)."""
    if not stdin_isatty or "CI" in env:
        print("accept is a human action: run it yourself in an interactive terminal, not in CI")
        return 2
    try:
        require_openspec(root)
        paths.validate_change_id(change_id)
        change_dir = paths.safe_path(root, f"{paths.CHANGES}/{change_id}")
    except (UsageError, paths.PathError) as exc:
        print(f"specward: error: {exc}")
        return 2
    if not change_dir.is_dir():
        print(f"specward: error: unknown change {change_id!r}")
        return 2
    errors: list[str] = []
    deltas = parse_dir(root, f"{paths.CHANGES}/{change_id}/specs", errors, delta=True)
    entries = _read_lock(root, errors)
    errors += [f"{pf.file}:{no}: open question" for pf in deltas for no in pf.open_lines]
    todo = [s for pf in deltas for s in pf.scenarios if s.section in ACCEPTABLE]
    if not errors and not todo:
        errors.append(f"nothing to accept in change {change_id}")
    if errors:
        print("\n".join(Result(errors, [], "accept: refused").lines()))
        return 1
    for s in todo:
        print(f"  {s.section:<8} {s.id}  {s.title}  {s.text_hash[7:19]}")
    answer = input_fn(f'Accept {len(todo)} scenarios of change {change_id}? Type "yes": ')
    if answer.strip() != "yes":
        print(f"not accepted; {lock.LOCK} unchanged")
        return 1
    entries.update({s.id: lock.Entry(s.text_hash, change_id) for s in todo})
    lock.write_lock(paths.safe_path(root, lock.LOCK), entries)
    print(f"accepted {len(todo)} scenarios of change {change_id} into {lock.LOCK}")
    return 0
