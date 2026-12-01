"""Gate `spec_trace` (static part): `harness trace check` and the interim `accept`."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from harness import lock, paths, spec

MAX_LINES = 40
ACCEPTABLE = ("ADDED", "MODIFIED")


class UsageError(Exception):
    """Bad invocation or repository layout (exit code 2)."""


@dataclass
class Result:
    mode: str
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


def _parse_dir(root: Path, rel_dir: str, errors: list[str], delta: bool) -> list[spec.ParsedFile]:
    files, errs = paths.spec_files(root, rel_dir)
    errors.extend(errs)
    parsed = []
    for rel in files:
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


def _where(s: spec.Scenario) -> str:
    return f"{s.file}:{s.line}"


def check(root: Path, mode: str = "branch") -> Result:
    """Static spec_trace check in mode branch, main or strict (R-TRACE-04..06)."""
    require_openspec(root)
    errors: list[str] = []
    warnings: list[str] = []
    specs = _parse_dir(root, paths.SPECS, errors, delta=False)
    change_ids, errs = paths.active_changes(root)
    errors.extend(errs)
    deltas = [
        (cid, pf)
        for cid in change_ids
        for pf in _parse_dir(root, f"{paths.CHANGES}/{cid}/specs", errors, delta=True)
    ]
    entries = _read_lock(root, errors)

    in_spec: dict[str, spec.Scenario] = {}
    for s in (s for pf in specs for s in pf.scenarios):
        if s.id in in_spec:
            errors.append(f"{s.id}: duplicate ID ({_where(in_spec[s.id])}, {_where(s)})")
        in_spec.setdefault(s.id, s)
    in_delta: dict[str, tuple[str, spec.Scenario]] = {}
    for cid, s in ((cid, s) for cid, pf in deltas for s in pf.scenarios):
        if s.section not in ACCEPTABLE:
            continue
        if s.id in in_delta:
            errors.append(f"{s.id}: duplicate ID ({_where(in_delta[s.id][1])}, {_where(s)})")
        elif s.section == "ADDED" and s.id in in_spec:
            errors.append(f"{s.id}: ID already exists ({_where(in_spec[s.id])}, {_where(s)})")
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
    for sid in sorted(in_spec.keys() - entries.keys()):
        if mode == "branch":
            warnings.append(f"{sid}: draft (not accepted)")
        else:
            errors.append(f"{sid}: not accepted")
    for sid, (cid, _) in sorted(in_delta.items()):
        if mode == "strict" and (sid not in entries or entries[sid].change_id != cid):
            errors.append(f"{sid}: draft in active change {cid}")
    for pf in [*specs, *(pf for _, pf in deltas)]:
        for no in pf.open_lines:
            (errors if mode == "strict" else warnings).append(f"{pf.file}:{no}: open question")

    counts = (
        f"{len(in_spec)} spec scenarios, {len(in_spec.keys() & entries.keys())} accepted, "
        f"{len(in_delta)} in active changes"
    )
    if mode != "branch":
        counts += "; verification not checked (JUnit matching comes later)"
    status = f"FAIL, {len(errors)} errors" if errors else "ok"
    return Result(mode, errors, warnings, f"spec_trace[{mode}]: {status} ({counts})")
