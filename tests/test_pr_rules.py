"""`specward check --base`: plan PR rule S-TRACE-13a/b."""

import pytest
from test_check import DELTA_ADDED, SPEC, accepted

DELTA = "openspec/changes/add-demo/specs/demo/spec.md"


@pytest.fixture
def based(repo):
    """Base commit on `main`: S-DEMO-01a/01b accepted by change `add-old`."""
    repo.write_spec("demo", SPEC)
    repo.write_lock(accepted(SPEC))
    repo.git_commit()
    return repo


def _branch(repo, files, lock_change="add-demo", remove=()):
    """Commit the given changes on branch `feature`."""
    if DELTA in files:
        repo.write_delta("add-demo", "demo", DELTA_ADDED)
    if "src/app.py" in files:
        repo.write_test_file("src/app.py", "print('hi')\n")
    if "openspec/trace.lock" in files:
        entries = accepted(SPEC) | accepted(DELTA_ADDED, lock_change)
        repo.write_lock({k: v for k, v in entries.items() if k not in remove})
    repo.git_branch_commit("feature")


@pytest.mark.parametrize(
    ("files", "lock_change", "remove", "error"),
    [
        ([DELTA, "openspec/trace.lock"], "add-demo", (), None),
        (["src/app.py"], "add-demo", (), None),
        (
            [DELTA, "src/app.py", "openspec/trace.lock"],
            "add-demo",
            (),
            "src/app.py: a PR that changes trace.lock may touch only openspec/changes/",
        ),
        (
            [DELTA, "openspec/trace.lock"],
            "add-other",
            (),
            "S-DEMO-02a: lock change of add-other, which this PR does not touch",
        ),
        (
            [DELTA, "openspec/trace.lock"],
            "add-demo",
            ("S-DEMO-01a",),
            "S-DEMO-01a: lock change of add-old, which this PR does not touch",
        ),
    ],
    ids=["plan-pr", "code-only", "lock-and-code", "foreign-change", "removed-entry"],
)
def test_S_TRACE_13a_lock_changing_pr_touches_only_change_folders(
    based, files, lock_change, remove, error
):
    _branch(based, files, lock_change, remove)
    code, out = based.run("check", "--base", "main")
    if error is None:
        assert code == 0, out
    else:
        assert code == 1, out
        assert error in out


def test_S_TRACE_13b_without_base_there_is_no_plan_pr_rule(based):
    _branch(based, [DELTA, "src/app.py", "openspec/trace.lock"])
    code, out = based.run("check")
    assert code == 0, out
    assert "may touch only" not in out
