# Delta: spec-trace (add-junit-matching)

Terms as in `openspec/specs/spec-trace/spec.md`. A test case *carries* scenario ID `S-AREA-NNx`
when its name starts with `test_S_AREA_NNx` followed by `_`, `[` or the end of the name
(parametrized cases keep the function name plus `[…]`).

## MODIFIED Requirements

### Requirement: R-TRACE-05 Check against a base
WHEN `specward check --base REF` runs, the system SHALL verify that REF names a commit, apply all
default-check rules, and additionally fail every open question and every draft scenario in an active
change, and, when `--junit` is not given, SHALL state in its summary that test verification is not
checked.

#### Scenario: [S-TRACE-05b] Open questions fail only with --base
- **GIVEN** a spec or delta file containing a line starting with `> OPEN:`
- **WHEN** `specward check` runs as below
- **THEN** the result is as in the table

| Invocation | Result |
|---|---|
| `specward check` | ok, warning "open question" |
| `specward check --base main` | error "open question" |

- **VERIFY**: test

#### Scenario: [S-TRACE-05c] Draft delta scenarios fail only with --base
- **GIVEN** active change `add-demo` with ADDED scenario `S-DEMO-02a` without lock entry
- **WHEN** `specward check --base main` runs
- **THEN** it fails with "S-DEMO-02a: draft in active change add-demo"
- **AND** the summary line contains "verification not checked"
- **AND** without `--base` the same repo passes without mentioning `S-DEMO-02a` as error
- **VERIFY**: test

## ADDED Requirements

### Requirement: R-TRACE-10 Passing test proof for accepted scenarios
WHEN `specward check --junit FILE` runs, the system SHALL require for every spec scenario with
`VERIFY: test` at least one test case in FILE that carries its ID, and SHALL fail the scenario
unless all those test cases passed. `VERIFY: manual` scenarios and delta scenarios need no test case.

#### Scenario: [S-TRACE-10a] Test case outcomes decide the proof
- **GIVEN** accepted spec scenario `S-DEMO-01a` with `VERIFY: test`
- **WHEN** `specward check --junit build/junit.xml` runs with the test cases below in the report
- **THEN** the result is as in the table

| Test cases in the report | Result |
|---|---|
| `test_S_DEMO_01a_opens` passed | ok |
| `test_S_DEMO_01a_opens[low]` passed, `test_S_DEMO_01a_opens[high]` passed | ok |
| `test_S_DEMO_01a_opens[low]` passed, `test_S_DEMO_01a_opens[high]` failed | error "S-DEMO-01a: not proven (failed)" |
| `test_S_DEMO_01a_opens` skipped (also how pytest reports xfail) | error "S-DEMO-01a: not proven (skipped)" |
| `test_S_DEMO_01a_opens` error | error "S-DEMO-01a: not proven (error)" |
| no test case carrying `S-DEMO-01a` | error "S-DEMO-01a: not proven (no test)" |

- **VERIFY**: test

#### Scenario: [S-TRACE-10b] Manual and delta scenarios need no test case
- **GIVEN** a report without any test case carrying the scenarios below
- **WHEN** `specward check --junit build/junit.xml` runs
- **THEN** none of them is an error

| Scenario |
|---|
| accepted spec scenario `S-DEMO-01b` with `VERIFY: manual` |
| draft scenario `S-DEMO-02a` with `VERIFY: test`, ADDED in active change `add-demo` |

- **VERIFY**: test

#### Scenario: [S-TRACE-10c] Summary counts verified and manual scenarios
- **GIVEN** three accepted spec scenarios: two with `VERIFY: test` and a passing test case each, one with `VERIFY: manual`
- **WHEN** `specward check --junit build/junit.xml` runs, with and without `--base main`
- **THEN** both runs print one line that contains "3 spec scenarios (3 accepted, 2 verified, 1 manual)"
- **AND** neither line contains "verification not checked"
- **VERIFY**: test

#### Scenario: [S-TRACE-10d] Unreadable report
- **GIVEN** the `--junit` argument below
- **WHEN** `specward check --junit <file>` runs
- **THEN** output and exit code are as in the table

| `--junit` file | Output | Exit code |
|---|---|---|
| does not exist | 1 usage error line | 2 |
| is not well-formed XML | error "build/junit.xml: not a JUnit report" + 1 summary line | 1 |
| root element is neither `testsuites` nor `testsuite` | error "build/junit.xml: not a JUnit report" + 1 summary line | 1 |

- **VERIFY**: test

### Requirement: R-TRACE-11 Test cases with unknown or malformed IDs
WHEN `specward check --junit FILE` runs, the system SHALL fail every test case whose name starts
with `test_S_` but does not carry a well-formed scenario ID, and every test case that carries an ID
which is neither a spec scenario nor an ADDED or MODIFIED scenario of an active change.

#### Scenario: [S-TRACE-11a] Test case names are checked against known IDs
- **GIVEN** spec scenario `S-DEMO-01a` and active change `add-demo` with ADDED scenario `S-DEMO-02a`
- **WHEN** `specward check --junit build/junit.xml` runs with the passed test case below in the report
- **THEN** the result is as in the table

| Test case name | Result |
|---|---|
| `test_S_DEMO_01a_opens` | ok |
| `test_S_DEMO_02a_closes[slow]` | ok |
| `test_S_DEMO_09z_opens` | error "test_S_DEMO_09z_opens: unknown scenario S-DEMO-09z" |
| `test_S_DEMO_1a_opens` | error "test_S_DEMO_1a_opens: malformed scenario ID" |
| `test_S_DEMO_01ab_opens` | error "test_S_DEMO_01ab_opens: malformed scenario ID" |
| `test_version_flag` | ok (carries no ID) |

- **VERIFY**: test

### Requirement: R-TRACE-12 ID tests must assert something
WHEN `specward check --junit FILE` runs, the system SHALL parse every Python file under `tests/`
and fail every function whose name carries a scenario ID and whose body contains neither an
`assert` statement nor a call to `pytest.raises`.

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
