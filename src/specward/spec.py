"""Line-based parser for spec and delta files (security core: stdlib only)."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field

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


def parse(text: str, file: str, *, delta: bool = False) -> ParsedFile:
    """Parse one spec (or, with `delta`, change delta) file."""
    out = ParsedFile(file)
    lines = text.splitlines()
    section: str | None = None
    req: tuple[str, list[str]] | None = None  # (requirement ID, heading + text lines)
    scen: Scenario | None = None
    fenced = False
    start = _front_matter(lines, out)
    for no, raw in enumerate(lines[start:], start + 1):
        line = raw.rstrip()
        if line.startswith("> OPEN:"):
            out.open_lines.append(no)
        if FENCE_RE.match(line):
            fenced = not fenced
        if not fenced and (HEADING_RE.match(line) or SUSPICIOUS_RE.match(line)):
            _finish(scen, out)
            scen = None
            if m := SECTION_RE.fullmatch(line):
                section, req = m[1], None
            elif m := REQ_RE.fullmatch(line):
                req = (m[1], [raw])
            elif m := SCEN_RE.fullmatch(line):
                if req is None:
                    out.error(no, f"{m[1]}: scenario outside requirement")
                elif m[1][2:-1] != req[0][2:]:
                    out.error(no, f"{m[1]}: scenario ID does not match requirement {req[0]}")
                elif delta and section is None:
                    out.error(no, f"{m[1]}: scenario outside delta section")
                else:
                    scen = Scenario(m[1], m[2], req[0], section, file, no, "\n".join(req[1]), [raw])
            elif SUSPICIOUS_RE.match(line):
                out.error(no, f"malformed heading: {line}")
            else:
                req = None
        elif scen is not None:
            scen.block.append(raw)
            if VERIFY_LIKE_RE.match(line):
                scen.verify_lines += 1
                if m := VERIFY_RE.fullmatch(line):
                    scen.verify = scen.verify or m[1]
                else:
                    out.error(no, f"{scen.id}: invalid VERIFY: {line.strip()}")
        elif req is not None:
            req[1].append(raw)
    _finish(scen, out)
    return out
