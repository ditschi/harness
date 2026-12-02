"""Parser and text hash: S-TRACE-01a…01f, S-TRACE-02a…02b."""

import re
import string

import pytest
from hypothesis import given
from hypothesis import strategies as st

from specward import spec

SPEC = """\
---
owner: human
---
# Capability: demo

### Requirement: R-DEMO-01 Valve control
WHILE heating is on, the system SHALL open the valve below the band.

#### Scenario: [S-DEMO-01a] Valve opens below band
- **GIVEN** setpoint 21.0, valve closed
- **WHEN** temperature drops to 20.6
- **THEN** the valve opens

| Temp | Before | After |
|---|---|---|
| 20.6 | zu | auf |

- **VERIFY**: test

#### Scenario: [S-DEMO-01b] No flapping
- **GIVEN** any temperature sequence
- **THEN** the valve switches at most once per band crossing
- **VERIFY**: manual
"""

BASE = """\
### Requirement: R-DEMO-01 Valve control
WHILE heating is on, the system SHALL open the valve below the band.

#### Scenario: [S-DEMO-01a] Valve opens
- **THEN** the valve opens
- **VERIFY**: test
"""

PATH = "openspec/specs/demo/spec.md"


def test_S_TRACE_01a_well_formed_spec_is_parsed_completely():
    parsed = spec.parse(SPEC, PATH)
    assert parsed.errors == []
    assert parsed.front_matter == {"owner": "human"}
    got = [(s.id, s.title, s.requirement_id, s.verify) for s in parsed.scenarios]
    assert got == [
        ("S-DEMO-01a", "Valve opens below band", "R-DEMO-01", "test"),
        ("S-DEMO-01b", "No flapping", "R-DEMO-01", "manual"),
    ]
    assert [(s.file, s.line) for s in parsed.scenarios] == [(PATH, 9), (PATH, 20)]


@pytest.mark.parametrize(
    "heading",
    [
        "#### Scenario: Valve opens",
        "#### Scenario: [s-demo-01a] Valve opens",
        "#### Scenario: [S-DEMO-1a] Valve opens",
        "#### Scenario: [S-DEMO-01] Valve opens",
        "#### Scenario: S-DEMO-01a Valve opens",
        "##### Scenario: [S-DEMO-01a] Valve opens",
        "#### scenario: [S-DEMO-01a] Valve opens",
        "###Requirement: R-DEMO-01 Control",
        "### Requirement: Control without ID",
    ],
)
def test_S_TRACE_01b_malformed_headings_are_errors(repo, heading):
    repo.write_spec("demo", BASE + "\n" + heading + "\n")
    code, out = repo.run("check")
    assert code == 1
    assert f"{PATH}:8" in out


@pytest.mark.parametrize(
    ("verify_lines", "error"),
    [
        (["- **VERIFY**: test"], None),
        (["- **VERIFY**: manual"], None),
        ([], "missing VERIFY"),
        (["- **VERIFY**: test/example"], "invalid VERIFY"),
        (["- **VERIFY**: analysis"], "invalid VERIFY"),
        (["- **VERIFY**: test", "- **VERIFY**: manual"], "more than one VERIFY"),
    ],
    ids=["test", "manual", "none", "test-example", "analysis", "two-lines"],
)
def test_S_TRACE_01c_verify_lines(repo, verify_lines, error):
    text = BASE.replace("- **VERIFY**: test\n", "".join(f"{v}\n" for v in verify_lines))
    repo.write_spec("demo", text)
    if error is None:
        repo.accept_specs()
    code, out = repo.run("check")
    if error is None:
        assert code == 0, out
    else:
        assert code == 1
        assert error in out


def _spec_a(repo):
    repo.write_spec("a", BASE)


DELTA_ADDED = "## ADDED Requirements\n\n" + BASE
DELTA_MODIFIED = "## MODIFIED Requirements\n\n" + BASE.replace("opens\n-", "opens fully\n-")


@pytest.mark.parametrize(
    ("setup", "error"),
    [
        (lambda r: (_spec_a(r), r.write_spec("b", BASE)), "duplicate ID"),
        (lambda r: r.write_spec("a", BASE + "\n" + BASE.split("\n\n", 1)[1]), "duplicate ID"),
        (
            lambda r: (r.write_delta("x", "a", DELTA_ADDED), r.write_delta("y", "a", DELTA_ADDED)),
            "duplicate ID",
        ),
        (lambda r: (_spec_a(r), r.write_delta("x", "a", DELTA_MODIFIED)), None),
        (lambda r: (_spec_a(r), r.write_delta("x", "a", DELTA_ADDED)), "ID already exists"),
    ],
    ids=["spec-spec", "same-file", "added-added", "spec-modified", "spec-added"],
)
def test_S_TRACE_01d_duplicate_scenario_ids(repo, setup, error):
    setup(repo)
    if error is None:
        repo.accept_specs()
    code, out = repo.run("check")
    if error is None:
        assert code == 0, out
    else:
        assert code == 1
        assert error in out
        assert "S-DEMO-01a" in out


@pytest.mark.parametrize(
    ("text", "error"),
    [
        (BASE.replace("[S-DEMO-01a]", "[S-DEMO-02a]"), "does not match requirement R-DEMO-01"),
        (BASE.replace("[S-DEMO-01a]", "[S-OTHER-01a]"), "does not match requirement R-DEMO-01"),
        (BASE.split("\n\n", 1)[1], "scenario outside requirement"),
    ],
    ids=["other-number", "other-area", "before-requirement"],
)
def test_S_TRACE_01e_scenario_id_extends_requirement_id(repo, text, error):
    repo.write_spec("demo", text)
    code, out = repo.run("check")
    assert code == 1
    assert error in out


@pytest.mark.parametrize(
    ("front_matter", "error"),
    [
        ("---\nowner: human\n---\n", None),
        ("---\nexec-model: claude-opus-5-5\n---\n", None),
        ("---\nowner:\n  - human\n---\n", "front matter must be flat key: value"),
        ("---\njust text\n---\n", "front matter must be flat key: value"),
        ("---\nowner: human\n", "unterminated front matter"),
    ],
    ids=["owner", "exec-model", "nested-list", "just-text", "unterminated"],
)
def test_S_TRACE_01f_front_matter_is_flat(repo, front_matter, error):
    repo.write_spec("demo", front_matter + BASE)
    if error is None:
        repo.accept_specs()
    code, out = repo.run("check")
    if error is None:
        assert code == 0, out
    else:
        assert code == 1
        assert error in out


# --- text hash -------------------------------------------------------------------------------

TOKEN_CHARS = string.ascii_letters + string.digits + string.punctuation + "äöüß°\u2013€"
tokens = st.text(alphabet=TOKEN_CHARS, min_size=1, max_size=6)
lines_of_tokens = st.lists(st.lists(tokens, min_size=1, max_size=5), min_size=1, max_size=6)
spaces = st.text(alphabet=" \t", min_size=1, max_size=3)
pads = st.text(alphabet=" \t", max_size=3)


@st.composite
def layouts(draw, lines):
    """Render token lines with random indentation, gaps, blank lines and line endings."""
    newline = draw(st.sampled_from(["\n", "\r\n"]))
    out = []
    for line in lines:
        out.extend("" for _ in range(draw(st.integers(0, 2))))
        body = line[0] + "".join(draw(spaces) + tok for tok in line[1:])
        out.append(draw(pads) + body + draw(pads))
    return newline.join(out) + draw(st.sampled_from(["", newline]))


@given(st.data(), lines_of_tokens, lines_of_tokens)
def test_S_TRACE_02a_whitespace_only_edits_keep_the_hash(data, req, block):
    first = spec.text_hash(data.draw(layouts(req)), data.draw(layouts(block)))
    second = spec.text_hash(data.draw(layouts(req)), data.draw(layouts(block)))
    assert first == second


@st.composite
def one_char_edit(draw, text):
    positions = [i for i, c in enumerate(text) if not c.isspace()]
    kind = draw(st.sampled_from(["insert", "remove", "replace"]))
    i = draw(st.sampled_from(positions))
    char = draw(st.sampled_from(TOKEN_CHARS))
    if kind == "insert":
        return text[:i] + char + text[i:]
    if kind == "remove":
        return text[:i] + text[i + 1 :]
    char = draw(st.sampled_from(TOKEN_CHARS.replace(text[i], "")))
    return text[:i] + char + text[i + 1 :]


@given(st.data(), lines_of_tokens, lines_of_tokens, st.booleans())
def test_S_TRACE_02b_any_visible_edit_changes_the_hash(data, req_lines, block_lines, edit_req):
    req, block = data.draw(layouts(req_lines)), data.draw(layouts(block_lines))
    original = spec.text_hash(req, block)
    if edit_req:
        edited = spec.text_hash(data.draw(one_char_edit(req)), block)
    else:
        edited = spec.text_hash(req, data.draw(one_char_edit(block)))
    assert edited != original
    assert re.fullmatch(r"sha256:[0-9a-f]{64}", original)
    assert re.fullmatch(r"sha256:[0-9a-f]{64}", edited)


@pytest.mark.parametrize(
    ("extra", "edited"),
    [
        ("#note\n- **AND** it stays open\n", "#note\n- **AND** it closes\n"),
        ("```bash\n# reset\nrun\n```\n", "```bash\n# reset\nrun --force\n```\n"),
    ],
    ids=["non-heading-hash-line", "hash-line-in-code-fence"],
)
def test_S_TRACE_02b_hash_lines_that_are_not_headings_stay_in_the_scenario(extra, edited):
    original, changed = spec.parse(BASE + extra, PATH), spec.parse(BASE + edited, PATH)
    assert original.errors == changed.errors == []
    assert original.scenarios[0].text_hash != changed.scenarios[0].text_hash
