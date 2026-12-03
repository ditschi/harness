"""Line-based parser for spec and delta files (security core: stdlib only)."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from typing import NamedTuple

REQ_RE = re.compile(r"### Requirement: (R-[A-Z][A-Z0-9]*-\d{2}) (\S.*)")
SCEN_RE = re.compile(r"#### Scenario: \[(S-[A-Z][A-Z0-9]*-\d{2}[a-z])\] (\S.*)")
SCENARIO_ID_RE = re.compile(r"S-[A-Z][A-Z0-9]*-\d{2}[a-z]")
SUSPICIOUS_RE = re.compile(r"#{1,6}\s*(scenario|requirement)\b", re.IGNORECASE)
SECTION_RE = re.compile(r"## (ADDED|MODIFIED|REMOVED|RENAMED) Requirements")
VERIFY_RE = re.compile(r"- \*\*VERIFY\*\*: (test|manual)")
VERIFY_LIKE_RE = re.compile(r"\s*[-*]?\s*\*\*VERIFY\*\*")
FRONT_RE = re.compile(r"([A-Za-z][\w-]*): (\S.*)")
HEADING_RE = re.compile(r"#{1,6}(\s|$)")
FENCE_RE = re.compile(r"\s{0,3}(```|~~~)")


@dataclass(frozen=True)
class ParseError:
    file: str
    line: int
    msg: str

    def __str__(self) -> str:
        return f"{self.file}:{self.line}: {self.msg}"


@dataclass
class Scenario:
    id: str
    title: str
    requirement_id: str
    section: str | None
    file: str
    line: int
    requirement_text: str
    block: list[str]
    verify: str | None = None
    verify_lines: int = 0

    @property
    def where(self) -> str:
        return f"{self.file}:{self.line}"

    @property
    def text_hash(self) -> str:
        return text_hash(self.requirement_text, "\n".join(self.block))


@dataclass
class ParsedFile:
    file: str
    front_matter: dict[str, str] = field(default_factory=dict)
    scenarios: list[Scenario] = field(default_factory=list)
    errors: list[ParseError] = field(default_factory=list)
    open_lines: list[int] = field(default_factory=list)

    def error(self, line: int, msg: str) -> None:
        self.errors.append(ParseError(self.file, line, msg))


def _normalize(text: str) -> str:
    lines = (" ".join(line.split()) for line in text.splitlines())
    return "\n".join(line for line in lines if line)


def text_hash(requirement_text: str, scenario_block: str) -> str:
    """SHA-256 over whitespace-normalized text; a blank line separates the two parts."""
    data = _normalize(requirement_text) + "\n\n" + _normalize(scenario_block)
    return "sha256:" + hashlib.sha256(data.encode("utf-8")).hexdigest()


def _front_matter(lines: list[str], out: ParsedFile) -> int:
    """Parse a leading `---` block; return the index of the first body line."""
    if not lines or lines[0].rstrip() != "---":
        return 0
    for i, raw in enumerate(lines[1:], 1):
        line = raw.rstrip()
        if line == "---":
            return i + 1
        if m := FRONT_RE.fullmatch(line):
            out.front_matter[m[1]] = m[2]
        elif line:
            out.error(i + 1, "front matter must be flat key: value")
    out.error(1, "unterminated front matter")
    return len(lines)


def _finish(scen: Scenario | None, out: ParsedFile) -> None:
    if scen is not None:
        if scen.verify_lines != 1:
            many = "more than one" if scen.verify_lines else "missing"
            out.error(scen.line, f"{scen.id}: {many} VERIFY")
        out.scenarios.append(scen)


class _Line(NamedTuple):
    no: int
    raw: str
    text: str  # `raw` without trailing whitespace


@dataclass
class _Requirement:
    id: str
    lines: list[str]  # heading + text lines


def _is_heading(line: str) -> bool:
    return bool(HEADING_RE.match(line) or SUSPICIOUS_RE.match(line))


@dataclass
class _Parser:
    out: ParsedFile
    delta: bool
    section: str | None = None
    req: _Requirement | None = None
    scen: Scenario | None = None
    fenced: bool = False

    def feed(self, ln: _Line) -> None:
        if ln.text.startswith("> OPEN:"):
            self.out.open_lines.append(ln.no)
        if FENCE_RE.match(ln.text):
            self.fenced = not self.fenced
        if not self.fenced and _is_heading(ln.text):
            self._heading(ln)
        elif self.scen is not None:
            self._scenario_line(self.scen, ln)
        elif self.req is not None:
            self.req.lines.append(ln.raw)

    def _heading(self, ln: _Line) -> None:
        _finish(self.scen, self.out)
        self.scen = None
        if m := SECTION_RE.fullmatch(ln.text):
            self.section, self.req = m[1], None
        elif m := REQ_RE.fullmatch(ln.text):
            self.req = _Requirement(m[1], [ln.raw])
        elif m := SCEN_RE.fullmatch(ln.text):
            self._start_scenario(m, ln)
        elif SUSPICIOUS_RE.match(ln.text):
            self.out.error(ln.no, f"malformed heading: {ln.text}")
        else:
            self.req = None

    def _start_scenario(self, m: re.Match[str], ln: _Line) -> None:
        req = self.req
        if req is None:
            problem = "scenario outside requirement"
        elif m[1][2:-1] != req.id[2:]:
            problem = f"scenario ID does not match requirement {req.id}"
        elif self.delta and self.section is None:
            problem = "scenario outside delta section"
        else:
            text = "\n".join(req.lines)
            self.scen = Scenario(
                m[1], m[2], req.id, self.section, self.out.file, ln.no, text, [ln.raw]
            )
            return
        self.out.error(ln.no, f"{m[1]}: {problem}")

    def _scenario_line(self, scen: Scenario, ln: _Line) -> None:
        scen.block.append(ln.raw)
        if not VERIFY_LIKE_RE.match(ln.text):
            return
        scen.verify_lines += 1
        if m := VERIFY_RE.fullmatch(ln.text):
            scen.verify = scen.verify or m[1]
        else:
            self.out.error(ln.no, f"{scen.id}: invalid VERIFY: {ln.text.strip()}")


def parse(text: str, file: str, *, delta: bool = False) -> ParsedFile:
    """Parse one spec (or, with `delta`, change delta) file."""
    out = ParsedFile(file)
    lines = text.splitlines()
    parser = _Parser(out, delta)
    start = _front_matter(lines, out)
    for no, raw in enumerate(lines[start:], start + 1):
        parser.feed(_Line(no, raw, raw.rstrip()))
    _finish(parser.scen, out)
    return out
