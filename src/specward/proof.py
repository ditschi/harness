"""Test proof for accepted scenarios: JUnit report reading (security core: stdlib only)."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

# A test case carries `S-AREA-NNx` when its name starts with `test_S_AREA_NNx` + `_`, `[` or end.
CARRY_RE = re.compile(r"test_(S_[A-Z][A-Z0-9]*_\d{2}[a-z])(?=[_\[]|$)")
OUTCOMES = (("failure", "failed"), ("error", "error"), ("skipped", "skipped"))


class ReportError(Exception):
    """The `--junit` file is not a JUnit report."""


def scenario_id(name: str) -> str | None:
    m = CARRY_RE.match(name)
    return m[1].replace("_", "-") if m else None


def _outcome(case: ET.Element) -> str:
    return next((label for tag, label in OUTCOMES if case.find(tag) is not None), "passed")


def read_junit(path: Path) -> list[tuple[str, str]]:
    """(test case name, outcome) for every test case in the report."""
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        raise ReportError(f"{path.as_posix()}: not a JUnit report") from exc
    if root.tag not in ("testsuites", "testsuite"):
        raise ReportError(f"{path.as_posix()}: not a JUnit report")
    return [(case.get("name", ""), _outcome(case)) for case in root.iter("testcase")]


def unproven(required: list[str], cases: list[tuple[str, str]]) -> list[str]:
    """Errors for required scenario IDs without a test case, or with one that did not pass."""
    outcomes: dict[str, set[str]] = {}
    for name, outcome in cases:
        if sid := scenario_id(name):
            outcomes.setdefault(sid, set()).add(outcome)
    errors = []
    for sid in required:
        seen = outcomes.get(sid)
        if not seen:
            errors.append(f"{sid}: not proven (no test)")
        elif bad := next((label for _, label in OUTCOMES if label in seen), None):
            errors.append(f"{sid}: not proven ({bad})")
    return errors
