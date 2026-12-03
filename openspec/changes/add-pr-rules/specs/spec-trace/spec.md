# Delta: spec-trace (add-pr-rules)

Terms as in `openspec/specs/spec-trace/spec.md`. Protected paths (DESIGN §6):
`openspec/specs/**`, `openspec/trace.lock`, `.github/**`, `justfile`, `pyproject.toml`,
`.pre-commit-config.yaml`, `AGENTS.md`, `.claude/**`.

## MODIFIED Requirements

### Requirement: R-TRACE-12 ID tests must assert something
WHEN `specward check --junit FILE` runs, the system SHALL parse every Python file under `tests/`,
fail every file that does not parse, and fail every function whose name carries a scenario ID and
whose body contains neither an `assert` statement nor a call to `pytest.raises`.

#### Scenario: [S-TRACE-12a] Hollow ID tests fail
- **GIVEN** `tests/test_demo.py` with function `test_S_DEMO_01a_opens` whose body is as below, and a passing test case for it in the report
- **WHEN** `specward check --junit build/junit.xml` runs
- **THEN** the result is as in the table

| Body | Result |
|---|---|
| `assert valve.open` | ok |
| `with pytest.raises(ValueError): parse("x")` | ok |
| `for v in valves: assert v.open` | ok |
| `pass` | error naming `tests/test_demo.py`, the line of the `def` and "test_S_DEMO_01a_opens asserts nothing" |
| a docstring only | error "… asserts nothing" |
| `check_valve(valve)` (the helper asserts) | error "… asserts nothing" |

- **VERIFY**: test

#### Scenario: [S-TRACE-12b] Unparsable test files fail
- **GIVEN** `tests/test_demo.py` containing `def test_x(:` (a syntax error)
- **WHEN** `specward check --junit build/junit.xml` runs
- **THEN** it fails with "tests/test_demo.py: cannot parse"
- **VERIFY**: test

## ADDED Requirements

### Requirement: R-TRACE-13 Plan PR rule
WHEN `specward check --base REF` runs, the system SHALL compare the commits since the merge base
of REF and `HEAD` (*changed files*, renames counted as delete plus add, *lock changes* = lock
entries added, changed or removed against `trace.lock` at the merge base). If `trace.lock` is a
changed file, every other changed file SHALL lie under `openspec/changes/`, and every lock change
SHALL belong to a change the PR touches: its `change_id` (the old one for a removed entry) names a
folder `openspec/changes/<change_id>/` that contains a changed file.

#### Scenario: [S-TRACE-13a] A PR that changes trace.lock touches only change folders
- **GIVEN** a base commit with spec scenario `S-DEMO-01a` accepted by change `add-old`, and a branch whose commits change the files below; an added lock entry carries the hash of `S-DEMO-02a` in the delta of `add-demo`
- **WHEN** `specward check --base main` runs on the branch
- **THEN** the result is as in the table (ok: exit code 0; error: exit code 1 and the output contains the line)

| Changed files (lock changes) | Result |
|---|---|
| `openspec/changes/add-demo/specs/demo/spec.md`, `openspec/trace.lock` (added `S-DEMO-02a`, change `add-demo`) | ok |
| `src/app.py` | ok |
| `openspec/changes/add-demo/specs/demo/spec.md`, `src/app.py`, `openspec/trace.lock` (added `S-DEMO-02a`, change `add-demo`) | error "src/app.py: a PR that changes trace.lock may touch only openspec/changes/" |
| `openspec/changes/add-demo/specs/demo/spec.md`, `openspec/trace.lock` (added `S-DEMO-02a`, change `add-other`) | error "S-DEMO-02a: lock change of add-other, which this PR does not touch" |
| `openspec/changes/add-demo/specs/demo/spec.md`, `openspec/trace.lock` (added `S-DEMO-02a`, change `add-demo`; removed `S-DEMO-01a`) | error "S-DEMO-01a: lock change of add-old, which this PR does not touch" |

- **VERIFY**: test

#### Scenario: [S-TRACE-13b] Without --base there is no plan PR rule
- **GIVEN** the branch of the third row of S-TRACE-13a
- **WHEN** `specward check` runs without `--base`
- **THEN** no error mentions "may touch only"
- **VERIFY**: test

### Requirement: R-TRACE-14 Skipped tests of delta scenarios fail
WHEN `specward check --junit FILE` runs, the system SHALL fail every scenario that exists only as
an ADDED or MODIFIED scenario of an active change (not in `openspec/specs/`) and has a skipped test case carrying its ID.
Failed and missing test cases stay allowed for these scenarios.

#### Scenario: [S-TRACE-14a] Delta tests may be red or missing, not skipped
- **GIVEN** active change `add-demo` with ADDED scenario `S-DEMO-02a` (`VERIFY: test`)
- **WHEN** `specward check --junit build/junit.xml` runs with the test cases below in the report
- **THEN** the result is as in the table

| Test cases in the report | Result |
|---|---|
| `test_S_DEMO_02a_closes` passed | ok |
| `test_S_DEMO_02a_closes` failed | ok |
| no test case carrying `S-DEMO-02a` | ok |
| `test_S_DEMO_02a_closes` skipped (also how pytest reports xfail) | error "S-DEMO-02a: test skipped" |
| `test_S_DEMO_02a_closes[low]` passed, `test_S_DEMO_02a_closes[high]` skipped | error "S-DEMO-02a: test skipped" |

- **VERIFY**: test

### Requirement: R-TRACE-15 PR summary
WHEN `specward check --base REF --summary FILE` runs, the system SHALL append a markdown summary
of the changes since the merge base to FILE and SHALL NOT let the summary change errors, output
or exit code. `--summary` without `--base` is a usage error.

#### Scenario: [S-TRACE-15a] Summary lists what a reviewer must not miss
- **GIVEN** a base commit and a branch in the state below
- **WHEN** `specward check --base main --summary build/summary.md` runs on the branch
- **THEN** `build/summary.md` contains the line in the table

| Branch state | Line in the summary |
|---|---|
| changes `justfile` and `src/app.py` | `- protected paths touched: justfile` |
| changes only `src/app.py` | `- protected paths touched: none` |
| deletes 2 lines from `tests/test_app.py`, which exists at the base | `- existing test files with deleted lines: tests/test_app.py (-2)` |
| adds the new file `tests/test_new.py` | `- existing test files with deleted lines: none` |
| changes `openspec/changes/add-demo/tasks.md`; `S-DEMO-02b` (`VERIFY: manual`) is accepted with change `add-demo` | `- manual scenarios to tick: S-DEMO-02b` |
| moves `openspec/changes/add-demo/` to `openspec/changes/archive/2026-01-31-add-demo/`; `S-DEMO-02b` is now in `openspec/specs/`, lock entry change `add-demo` | `- manual scenarios to tick: S-DEMO-02b` |
| changes `trace.lock`: adds `S-DEMO-02a`, removes `S-DEMO-01b` | `- trace.lock: added S-DEMO-02a; removed S-DEMO-01b` |
| does not change `trace.lock` | `- trace.lock: unchanged` |

- **VERIFY**: test

#### Scenario: [S-TRACE-15b] Summary is warnings only and needs --base
- **GIVEN** a branch that changes `justfile`
- **WHEN** `specward check` runs as below
- **THEN** the result is as in the table

| Invocation | Result |
|---|---|
| `--base main --summary build/summary.md` | exit code and output as without `--summary`; `build/summary.md` appended |
| `--summary build/summary.md` | 1 usage error line "--summary needs --base", exit code 2 |

- **VERIFY**: test
