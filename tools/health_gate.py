"""Absolute code health gate (ROADMAP 5c): red on any finding, unlisted skip or suppression."""

from __future__ import annotations

import argparse
import io
import json
import re
import subprocess
import tempfile
import tokenize
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

CONFIG = ".aihealth.toml"
ALLOW = ".aihealth-allow"
MAX_LINES = 40
ALLOW_RE = re.compile(r"(\S+) skip -- (\S.{9,})")
SUPPRESSION_RE = re.compile(r"(#|//)\s*aihealth:\s*disable=")


class GateError(Exception):
    """Red in one line: bad input or a failed aihealth run."""


@dataclass(frozen=True)
class Allowed:
    path: str
    reason: str


@dataclass
class Inputs:
    config: Path
    allowlist: str
    notes: list[str] = field(default_factory=list)  # `bootstrap: <file> from head`


def parse_allowlist(text: str) -> list[Allowed]:
    """`<path> skip -- <reason>` per line; `#` comments and blank lines are ignored."""
    entries = []
    for no, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not (m := ALLOW_RE.fullmatch(line.strip())):
            raise GateError(f"{ALLOW}:{no}: malformed entry (want: <path> skip -- <reason>)")
        entries.append(Allowed(m[1], m[2]))
    return entries


def _comments(path: Path) -> list[tuple[int, str]]:
    """(line, comment text); outside parsable Python every line counts as a comment."""
    text = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix == ".py":
        try:
            tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
            return [(t.start[0], t.string) for t in tokens if t.type == tokenize.COMMENT]
        except (tokenize.TokenError, SyntaxError):
            pass  # unparsable: fall back to every line, like other languages
    return list(enumerate(text.splitlines(), 1))


def _suppressions(root: Path, rel: str) -> list[str]:
    return [
        f"{rel}:{no}: suppression comment"
        for no, text in _comments(root / rel)
        if SUPPRESSION_RE.search(text)
    ]


def _file_errors(root: Path, entry: dict[str, Any]) -> list[str]:
    rel = entry["path"]
    errors = [f"{rel}:{f['line']}: {f['message']}" for f in entry["findings"]]
    if entry["parse_errors"]:
        errors.append(f"{rel}: {entry['parse_errors']} parse error(s)")
    errors += [f"{rel}: unknown suppression {s}" for s in entry["unknown_suppressions"]]
    return errors + _suppressions(root, rel)


def evaluate(scan: dict[str, Any], allowed: list[Allowed], root: Path) -> list[str]:
    """All gate errors for one aihealth scan (JSON) of `root`."""
    listed = {a.path for a in allowed}
    errors = [e for entry in scan["files"] for e in _file_errors(root, entry)]
    return errors + [
        f"{s['path']}: skipped ({s['reason']}), not on {ALLOW}"
        for s in scan["skipped"]
        if s["path"] not in listed
    ]


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)


def _trusted_text(root: Path, ref: str, name: str, notes: list[str]) -> str:
    """`name` at `ref`; a file that `ref` does not have yet comes from the head (bootstrap)."""
    shown = _git(root, "show", f"{ref}:{name}")
    if shown.returncode == 0:
        return shown.stdout
    notes.append(f"bootstrap: {name} from head")
    return _head_text(root, name)


def _head_text(root: Path, name: str) -> str:
    if not (root / name).is_file():
        raise GateError(f"{name}: missing")
    return (root / name).read_text(encoding="utf-8")


def load_inputs(root: Path, ref: str | None, tmp: Path) -> Inputs:
    """Profile and allowlist: from `ref` when given (a PR cannot loosen its own gate)."""
    if ref is None:
        return Inputs(root / CONFIG, _head_text(root, ALLOW))
    if _git(root, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}").returncode:
        raise GateError(f"--trusted-ref {ref}: not found (run `git fetch origin main` first)")
    inputs = Inputs(tmp / CONFIG, "")
    inputs.config.write_text(_trusted_text(root, ref, CONFIG, inputs.notes), encoding="utf-8")
    inputs.allowlist = _trusted_text(root, ref, ALLOW, inputs.notes)
    return inputs


def run_scan(root: Path, config: Path) -> dict[str, Any]:
    cmd = ["aihealth", "scan", ".", "--config", str(config), "--format", "json"]
    try:
        done = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    except FileNotFoundError as exc:
        raise GateError("aihealth not found (uv sync)") from exc
    if done.returncode:
        last = (done.stderr.strip().splitlines() or [""])[-1]
        raise GateError(f"aihealth exited {done.returncode}: {last}")
    try:
        scan = json.loads(done.stdout)
    except json.JSONDecodeError as exc:
        raise GateError("aihealth output is not JSON") from exc
    if not isinstance(scan, dict) or not {"files", "skipped"} <= scan.keys():
        raise GateError("aihealth output has no files/skipped")
    return scan


def _report(notes: list[str], errors: list[str], scan: dict[str, Any]) -> list[str]:
    if not errors:
        ok = f"health-gate: ok — {len(scan['files'])} files, {len(scan['skipped'])} skipped"
        return [*notes, ok]
    shown = errors[: MAX_LINES - len(notes) - 2]
    more = [f"… and {len(errors) - len(shown)} more"] if len(shown) < len(errors) else []
    return [*notes, *shown, *more, f"health-gate: FAIL, {len(errors)} errors"]


def _gate(root: Path, ref: str | None, tmp: Path) -> list[str]:
    inputs = load_inputs(root, ref, tmp)
    allowed = parse_allowlist(inputs.allowlist)
    scan = run_scan(root, inputs.config)
    return _report(inputs.notes, evaluate(scan, allowed, root), scan)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trusted-ref", help="read profile and allowlist from this commit")
    args = parser.parse_args(argv)
    with tempfile.TemporaryDirectory() as tmp:
        try:
            lines = _gate(Path.cwd(), args.trusted_ref, Path(tmp))
        except GateError as exc:
            lines = [f"health-gate: {exc}"]
    print("\n".join(lines))
    return 0 if lines[-1].startswith("health-gate: ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
