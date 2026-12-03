"""Test proof: JUnit report and assertion check (security core: stdlib only)."""

from __future__ import annotations

import ast
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

from specward import paths

# R-TRACE-11: an ID token is `test_S_AREA_NNx` or `Test_S_AREA_NNx` after a non-word character
# (or at the start), followed by the end or a character that is not a letter or digit.
START_RE = re.compile(r"(?<![A-Za-z0-9_])(?:test|Test)_(?=S_)")
ID_RE = re.compile(r"S_[A-Z][A-Z0-9]*_\d{2}[a-z](?![A-Za-z0-9])")
NAME_RE = re.compile(r"[A-Za-z0-9_]+")
# R-TRACE-12: assertion tokens of the brace languages (Python is parsed instead).
C_TOKENS = ("EXPECT_", "ASSERT_", "REQUIRE", "CHECK", "TEST_ASSERT", "assert(")
GO_TOKENS = (
    ".Error(",
    ".Errorf(",
    ".Fatal(",
    ".Fatalf(",
    ".Fail(",
    ".FailNow(",
    "assert.",
    "require.",
)
ASSERT_TOKENS: dict[str, tuple[str, ...]] = {
    ".rs": ("assert",),
    **dict.fromkeys((".c", ".h", ".cc", ".cpp", ".cxx", ".hpp"), C_TOKENS),
    ".go": GO_TOKENS,
    **dict.fromkeys((".js", ".mjs", ".ts", ".tsx"), ("expect(", "assert")),
    **dict.fromkeys((".kt", ".java"), ("assert", "should", "verify")),
}
SOURCE_SUFFIXES = {".py", *ASSERT_TOKENS}
# Inside a body: double-quoted strings and comments (skipped), and the braces that count.
BODY_RE = re.compile(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/|[{}]', re.S)
OUTCOMES = (("failure", "failed"), ("error", "error"), ("skipped", "skipped"))


class ReportError(Exception):
    """The `--junit` file is not a JUnit report."""


@dataclass(frozen=True)
class Case:
    name: str
    outcome: str  # passed, failed, error or skipped


def scenario_id(name: str) -> str | None:
    """The scenario ID the first ID token start in `name` carries, if well-formed."""
    start = START_RE.search(name)
    m = ID_RE.match(name, start.end()) if start else None
    return m[0].replace("_", "-") if m else None


def _name_at(text: str, pos: int) -> str:
    m = NAME_RE.match(text, pos)
    return m[0] if m else ""


def test_name(text: str) -> str | None:
    """The run of letters, digits and `_` from the first ID token start (R-TRACE-16)."""
    start = START_RE.search(text)
    return _name_at(text, start.start()) if start else None


def _outcome(case: ET.Element) -> str:
    return next((label for tag, label in OUTCOMES if case.find(tag) is not None), "passed")


def read_junit(path: Path) -> list[Case]:
    """Name and outcome of every test case in the report."""
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        raise ReportError(f"{path.as_posix()}: not a JUnit report") from exc
    if root.tag not in ("testsuites", "testsuite"):
        raise ReportError(f"{path.as_posix()}: not a JUnit report")
    return [Case(case.get("name", ""), _outcome(case)) for case in root.iter("testcase")]


def _outcomes_by_id(cases: list[Case]) -> dict[str, set[str]]:
    outcomes: dict[str, set[str]] = {}
    for case in cases:
        if sid := scenario_id(case.name):
            outcomes.setdefault(sid, set()).add(case.outcome)
    return outcomes


def unproven(required: list[str], cases: list[Case]) -> list[str]:
    """Errors for required scenario IDs without a test case, or with one that did not pass."""
    outcomes = _outcomes_by_id(cases)
    errors = []
    for sid in required:
        seen = outcomes.get(sid)
        if not seen:
            errors.append(f"{sid}: not proven (no test)")
        elif bad := next((label for _, label in OUTCOMES if label in seen), None):
            errors.append(f"{sid}: not proven ({bad})")
    return errors


def bad_names(known: set[str], cases: list[Case]) -> list[str]:
    """Errors for test cases with a malformed scenario ID or one that no scenario has."""
    errors = []
    for name in sorted({case.name for case in cases}):
        sid = scenario_id(name)
        if sid is None and START_RE.search(name):
            errors.append(f"{name}: malformed scenario ID")
        elif sid is not None and sid not in known:
            errors.append(f"{name}: unknown scenario {sid}")
    return errors


def skipped(delta_only: set[str], cases: list[Case]) -> list[str]:
    """Errors for delta-only scenarios with a skipped test case (R-TRACE-14)."""
    seen = {scenario_id(case.name) for case in cases if case.outcome == "skipped"}
    return [f"{sid}: test skipped" for sid in sorted(delta_only & seen)]


def check_report(
    reports: list[Path], required: list[str], known: set[str], delta_only: set[str]
) -> tuple[list[str], int]:
    """Errors and the number of verified scenarios (R-TRACE-10, 11, 14)."""
    try:
        cases = [case for path in reports for case in read_junit(path)]
    except ReportError as exc:
        return [str(exc)], 0
    missing = unproven(required, cases)
    errors = missing + bad_names(known, cases) + skipped(delta_only, cases)
    return errors, len(required) - len(missing)


def _asserts(func: ast.AST) -> bool:
    return any(
        isinstance(node, ast.Assert)
        or (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "raises"
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == "pytest"
        )
        for node in ast.walk(func)
    )


def _is_hollow(node: ast.AST) -> bool:
    if not isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
        return False
    return scenario_id(node.name) is not None and not _asserts(node)


@dataclass(frozen=True)
class _Source:
    rel: str
    text: str


def _hollow_python(src: _Source) -> list[str]:
    try:
        tree = ast.parse(src.text, src.rel)
    except SyntaxError:
        return [f"{src.rel}: cannot parse"]
    return [
        f"{src.rel}:{node.lineno}: {node.name} asserts nothing"
        for node in ast.walk(tree)
        if _is_hollow(node)
    ]


def _id_tokens(text: str) -> list[int]:
    """Start offsets of the ID tokens with a well-formed scenario ID."""
    return [start.start() for start in START_RE.finditer(text) if ID_RE.match(text, start.end())]


@dataclass(frozen=True)
class _Body:
    end: int  # offset after the closing brace
    code: str  # the body without strings and comments


def _body(text: str, open_at: int) -> _Body | None:
    """The body from the `{` at `open_at` to its matching `}`; None if there is none."""
    depth, pos, code = 0, open_at, []
    for m in BODY_RE.finditer(text, open_at):
        code.append(text[pos : m.start()])
        pos = m.end()
        if m[0] in ("{", "}"):
            code.append(m[0])
            depth += 1 if m[0] == "{" else -1
            if depth == 0:
                return _Body(m.end(), "".join(code))
    return None


def _hollow_braces(src: _Source, tokens: tuple[str, ...]) -> list[str]:
    text, errors, scanned_to = src.text, [], 0
    for at in _id_tokens(text):
        if at < scanned_to:
            continue  # an ID inside a body already scanned (assert message, nested string)
        open_at = text.find("{", at)
        body = _body(text, open_at) if open_at >= 0 else None
        if body is None:
            return [f"{src.rel}: cannot parse"]
        scanned_to = body.end
        if not any(token in body.code for token in tokens):
            line = text.count("\n", 0, at) + 1
            errors.append(f"{src.rel}:{line}: {_name_at(text, at)} asserts nothing")
    return errors


def _hollow_in_file(root: Path, rel: str) -> list[str]:
    try:
        raw = paths.read_bytes(root, rel)
    except (paths.PathError, OSError):
        return []  # symlinks, gitlinks and listed-but-deleted files are not sources
    if not _id_tokens(raw.decode("latin-1")):  # one char per byte: no decode error
        return []
    try:
        src = _Source(rel, raw.decode("utf-8"))
    except UnicodeDecodeError:
        return [f"{rel}: cannot parse"]
    suffix = Path(rel).suffix
    if suffix == ".py":
        return _hollow_python(src)
    return _hollow_braces(src, ASSERT_TOKENS[suffix])


def hollow_tests(root: Path, files: list[str]) -> list[str]:
    """Errors for ID tests that assert nothing, in the listed source files (R-TRACE-12)."""
    return [
        error
        for rel in files
        if Path(rel).suffix in SOURCE_SUFFIXES
        for error in _hollow_in_file(root, rel)
    ]
