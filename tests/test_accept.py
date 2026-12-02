"""`specward accept`: S-TRACE-09a…09c."""

import pytest

from specward import lock, spec, trace

OLD_HASH = "sha256:" + "1" * 64

DELTA = """\
## ADDED Requirements

### Requirement: R-DEMO-02 Frost guard
WHEN the temperature falls below 5.0, the system SHALL open the valve.

#### Scenario: [S-DEMO-02a] Frost guard opens the valve
- **THEN** the valve opens
- **VERIFY**: test

## MODIFIED Requirements

### Requirement: R-DEMO-01 Valve control
WHILE heating is on, the system SHALL open the valve below the band.

#### Scenario: [S-DEMO-01a] Valve opens below band
- **THEN** the valve opens within 5 s
- **VERIFY**: test

## REMOVED Requirements

### Requirement: R-DEMO-01 Valve control
WHILE heating is on, the system SHALL open the valve below the band.

#### Scenario: [S-DEMO-01b] No flapping
- **THEN** the valve switches at most once per band crossing
- **VERIFY**: manual
"""


def no_input(_prompt: str) -> str:
    raise AssertionError("must not prompt")


@pytest.fixture
def demo(repo):
    repo.write_delta("add-demo", "demo", DELTA)
    repo.write_lock({"S-DEMO-01a": (OLD_HASH, "add-old"), "S-DEMO-01b": (OLD_HASH, "add-old")})
    return repo


@pytest.mark.parametrize(
    ("isatty", "env"),
    [(False, {}), (True, {"CI": "true"})],
    ids=["stdin-not-tty", "ci-env-set"],
)
def test_S_TRACE_09a_refuses_to_run_without_a_human(demo, capsys, isatty, env):
    before = demo.lock_path.read_bytes()
    code = trace.accept(demo.root, "add-demo", stdin_isatty=isatty, env=env, input_fn=no_input)
    assert code == 2
    assert "accept is a human action" in capsys.readouterr().out
    assert demo.lock_path.read_bytes() == before


@pytest.mark.parametrize(
    "answer",
    ["yes", " yes ", "y", "", "no"],
    ids=["yes", "yes-padded", "y", "empty", "no"],
)
def test_S_TRACE_09b_only_yes_writes_the_lock(demo, capsys, answer):
    before = demo.lock_path.read_bytes()
    prompts = []

    def answer_fn(prompt: str) -> str:
        prompts.append(prompt)
        return answer

    trace.accept(demo.root, "add-demo", stdin_isatty=True, env={}, input_fn=answer_fn)
    assert len(prompts) == 1
    if answer.strip() != "yes":
        assert demo.lock_path.read_bytes() == before
        return
    delta_hashes = {s.id: s.text_hash for s in spec.parse(DELTA, "x").scenarios}
    assert lock.read_lock(demo.lock_path) == {
        "S-DEMO-02a": lock.Entry(delta_hashes["S-DEMO-02a"], "add-demo"),
        "S-DEMO-01a": lock.Entry(delta_hashes["S-DEMO-01a"], "add-demo"),
        "S-DEMO-01b": lock.Entry(OLD_HASH, "add-old"),
    }


ADDED_ONLY = DELTA.split("## MODIFIED")[0]


@pytest.mark.parametrize(
    ("change_id", "delta", "code", "reason"),
    [
        ("add-missing", None, 2, "unknown change"),
        ("add-demo", ADDED_ONLY + "\n> OPEN: which threshold?\n", 1, "open question"),
        ("add-demo", ADDED_ONLY.replace("- **VERIFY**: test\n", ""), 1, "missing VERIFY"),
        (
            "add-demo",
            "## REMOVED Requirements" + DELTA.split("## REMOVED Requirements")[1],
            1,
            "nothing to accept",
        ),
    ],
    ids=["unknown-change", "open-question", "parse-error", "nothing-to-accept"],
)
def test_S_TRACE_09c_refuses_changes_that_are_not_ready(
    repo, capsys, change_id, delta, code, reason
):
    if delta is not None:
        repo.write_delta(change_id, "demo", delta)
    repo.write_lock({"S-DEMO-01b": (OLD_HASH, "add-old")})
    before = repo.lock_path.read_bytes()
    got = trace.accept(repo.root, change_id, stdin_isatty=True, env={}, input_fn=no_input)
    assert got == code
    assert reason in capsys.readouterr().out
    assert repo.lock_path.read_bytes() == before
