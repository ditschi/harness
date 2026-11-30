# Capability: spec-trace

Static part of the gate `spec_trace` (FINAL §3.2–3.5): parse specs, hash scenario text, keep
`openspec/trace.lock`, and fail on drift, missing IDs, invalid `VERIFY` lines and lock tampering.
Matching test results (JUnit) follows in change `add-junit-matching`.

Terms used below: *spec scenario* = scenario in `openspec/specs/*/spec.md`; *delta scenario* =
scenario in an active change `openspec/changes/<id>/specs/*/spec.md` (`<id>` ≠ `archive`);
*accepted* = the scenario ID has an entry in `trace.lock` whose `text_hash` equals the current hash;
*draft* = no lock entry.

## ADDED Requirements

### Requirement: R-TRACE-01 Parse the spec format strictly
WHEN `harness trace check` reads spec and delta files, the system SHALL extract every requirement
and scenario with ID, title, delta section and verification method, and SHALL report an error for
every heading, ID, `VERIFY` line or front matter line that does not follow the format.

#### Scenario: [S-TRACE-01a] Well-formed spec is parsed completely
- **GIVEN** a spec file with front matter `art: normal`, requirement `R-DEMO-01` and two scenarios
- **WHEN** the parser reads it
- **THEN** it returns these scenarios with their fields and reports no errors

| Scenario ID | Title | Requirement | VERIFY |
|---|---|---|---|
| S-DEMO-01a | Valve opens below band | R-DEMO-01 | test/example |
| S-DEMO-01b | No flapping | R-DEMO-01 | test/property |

- **VERIFY**: test/example

#### Scenario: [S-TRACE-01b] Malformed scenario or requirement headings are errors
- **GIVEN** a spec file containing one of the headings below
- **WHEN** `harness trace check` runs
- **THEN** it fails with an error naming the file and line of that heading

| Heading line |
|---|
| `#### Scenario: Valve opens` |
| `#### Scenario: [s-demo-01a] Valve opens` |
| `#### Scenario: [S-DEMO-1a] Valve opens` |
| `#### Scenario: [S-DEMO-01] Valve opens` |
| `#### Scenario: S-DEMO-01a Valve opens` |
| `##### Scenario: [S-DEMO-01a] Valve opens` |
| `#### scenario: [S-DEMO-01a] Valve opens` |
| `###Requirement: R-DEMO-01 Control` |
| `### Requirement: Control without ID` |

- **VERIFY**: test/example

#### Scenario: [S-TRACE-01c] Missing, invalid or repeated VERIFY lines are errors
- **GIVEN** a scenario whose VERIFY lines are as in the table
- **WHEN** `harness trace check` runs
- **THEN** the result is as in the table

| VERIFY lines in the scenario | Result |
|---|---|
| `- **VERIFY**: test/example` | ok |
| `- **VERIFY**: analysis` | ok |
| (none) | error "missing VERIFY" |
| `- **VERIFY**: test` | error "invalid VERIFY" |
| `- **VERIFY**: test/unit` | error "invalid VERIFY" |
| `- **VERIFY**: test/example` and `- **VERIFY**: demo` | error "more than one VERIFY" |

- **VERIFY**: test/example

#### Scenario: [S-TRACE-01d] Duplicate scenario IDs are errors
- **GIVEN** the same scenario ID appears twice, as in the table
- **WHEN** `harness trace check` runs
- **THEN** the result is as in the table

| First occurrence | Second occurrence | Result |
|---|---|---|
| spec `a/spec.md` | spec `b/spec.md` | error "duplicate ID" |
| spec `a/spec.md` | same file `a/spec.md` | error "duplicate ID" |
| change `x`, ADDED | change `y`, ADDED | error "duplicate ID" |
| spec `a/spec.md` | change `x`, MODIFIED | ok |
| spec `a/spec.md` | change `x`, ADDED | error "ID already exists" |

- **VERIFY**: test/example

#### Scenario: [S-TRACE-01e] Scenario ID must extend its requirement ID
- **GIVEN** requirement `R-DEMO-01`
- **WHEN** it contains scenario `[S-DEMO-02a]` or `[S-OTHER-01a]`
- **THEN** `harness trace check` fails with "scenario ID does not match requirement R-DEMO-01"
- **AND** a scenario heading before any requirement heading fails with "scenario outside requirement"
- **VERIFY**: test/example

#### Scenario: [S-TRACE-01f] Front matter allows only flat key-value lines
- **GIVEN** a spec file starting with a `---` front matter block containing the line below
- **WHEN** `harness trace check` runs
- **THEN** the result is as in the table

| Front matter line | Result |
|---|---|
| `art: normal` | ok |
| `exec-model: claude-opus-5-5` | ok |
| `art:` followed by indented `  - normal` | error "front matter must be flat key: value" |
| `just text` | error "front matter must be flat key: value" |
| (block opened with `---` but never closed) | error "unterminated front matter" |

- **VERIFY**: test/example

### Requirement: R-TRACE-02 Text hash ignores whitespace only
The system SHALL compute each scenario's text hash over its requirement heading and text plus the
scenario block (heading to the next heading), normalized so that only whitespace changes keep the
hash, and SHALL format it as `sha256:` followed by 64 lowercase hex digits.

#### Scenario: [S-TRACE-02a] Whitespace-only edits keep the hash
- **GIVEN** any requirement text and scenario block
- **WHEN** whitespace is changed only (indentation, trailing spaces, runs of spaces, blank lines,
  `\r\n` instead of `\n`)
- **THEN** the text hash is identical
- **VERIFY**: test/property

#### Scenario: [S-TRACE-02b] Any visible edit changes the hash
- **GIVEN** any requirement text and scenario block
- **WHEN** one non-whitespace character is inserted, removed or replaced in either of them,
  including the VERIFY line or a table cell
- **THEN** the text hash differs
- **AND** every hash matches `^sha256:[0-9a-f]{64}$`
- **VERIFY**: test/property

### Requirement: R-TRACE-03 trace.lock format
The system SHALL store acceptances in `openspec/trace.lock` as TOML with `version = 1` and one table
`[scenarios."<ID>"]` per scenario holding exactly `text_hash` and `change_id`, and SHALL treat any
deviation from this format as a gate failure.

#### Scenario: [S-TRACE-03a] Lock is written in canonical form
- **GIVEN** acceptances for `S-DEMO-01b` and `S-DEMO-01a` from change `add-demo`
- **WHEN** the lock is written
- **THEN** reading it back yields the same entries
- **AND** the file starts with a "generated by harness, do not edit" comment and `version = 1`
- **AND** scenario tables are sorted by ID, so writing the same entries twice gives identical bytes
- **VERIFY**: test/example

#### Scenario: [S-TRACE-03b] Malformed lock fails the gate
- **GIVEN** a `trace.lock` as in the table
- **WHEN** `harness trace check` runs
- **THEN** it fails with an error naming `trace.lock` and the reason, and exit code 1

| trace.lock content | Reason |
|---|---|
| not valid TOML | "invalid TOML" |
| `version = 2` | "unsupported lock version" |
| no `version` key | "unsupported lock version" |
| entry with extra key `accepted_by` | "unexpected key" |
| entry without `change_id` | "missing key" |
| `text_hash = "abc123"` | "invalid text_hash" |
| `change_id = "../../etc"` | "invalid change_id" |
| table key `"S-demo-1"` | "invalid scenario ID" |

- **VERIFY**: test/example

### Requirement: R-TRACE-04 Branch-mode check
WHEN `harness trace check` runs without mode flag, the system SHALL fail on text drift after
acceptance, lock entries without a scenario and every parse error from R-TRACE-01, and SHALL only
warn about draft spec scenarios.

#### Scenario: [S-TRACE-04a] Unchanged accepted scenarios pass
- **GIVEN** spec scenarios `S-DEMO-01a` and `S-DEMO-01b`, both accepted with matching hashes
- **WHEN** `harness trace check` runs
- **THEN** exit code is 0 and output is exactly one line starting with `spec_trace[branch]: ok`
- **VERIFY**: test/example

#### Scenario: [S-TRACE-04b] Edits after acceptance are drift
- **GIVEN** accepted spec scenario `S-DEMO-01a`
- **WHEN** one of the edits below is made and `harness trace check` runs
- **THEN** it fails with "S-DEMO-01a: text changed since acceptance"

| Edit |
|---|
| THEN line reworded |
| example table cell changed from `auf` to `zu` |
| VERIFY changed from `test/example` to `inspection` |
| requirement sentence of `R-DEMO-01` reworded |
| requirement title changed |

- **VERIFY**: test/example

#### Scenario: [S-TRACE-04c] Lock entry without scenario fails
- **GIVEN** `trace.lock` has an entry for `S-DEMO-01c`
- **WHEN** no spec file and no active change delta contains `S-DEMO-01c`
- **THEN** `harness trace check` fails with "S-DEMO-01c: in trace.lock but scenario not found"
- **VERIFY**: test/example

#### Scenario: [S-TRACE-04d] Draft spec scenarios only warn in branch mode
- **GIVEN** spec scenario `S-DEMO-01a` without lock entry and no other problems
- **WHEN** `harness trace check` runs
- **THEN** exit code is 0 and output contains "WARN S-DEMO-01a: draft (not accepted)"
- **VERIFY**: test/example

#### Scenario: [S-TRACE-04e] Acceptance of an active change is checked against its delta
- **GIVEN** active change `add-demo` whose delta has MODIFIED scenario `S-DEMO-01a`
- **AND** the lock entry for `S-DEMO-01a` has `change_id = "add-demo"` and the hash of the delta text
- **WHEN** `harness trace check` runs
- **THEN** the result is as in the table

| Situation | Result |
|---|---|
| delta text unchanged, spec still has the old text | ok |
| delta text edited after acceptance | error "text changed since acceptance" |
| change folder moved to `openspec/changes/archive/` and spec text equals accepted delta text | ok |
| change folder archived but spec text still the old text | error "text changed since acceptance" |

- **VERIFY**: test/example

### Requirement: R-TRACE-05 Main-mode check
WHEN `harness trace check --main` runs, the system SHALL apply all branch-mode rules and
additionally fail every spec scenario that is not accepted, and SHALL state in its summary that
test verification is not checked by this version.

#### Scenario: [S-TRACE-05a] Draft spec scenarios fail on main
- **GIVEN** spec scenario `S-DEMO-01a` accepted and `S-DEMO-01b` without lock entry
- **WHEN** `harness trace check --main` runs
- **THEN** it fails with "S-DEMO-01b: not accepted"
- **AND** the summary line contains "verification not checked"
- **VERIFY**: test/example

### Requirement: R-TRACE-06 Strict-mode check
WHEN `harness trace check --strict` runs, the system SHALL apply all main-mode rules and
additionally fail open questions and draft scenarios in active changes.

#### Scenario: [S-TRACE-06a] Open questions fail only in strict mode
- **GIVEN** a spec or delta file containing a line starting with `> OPEN:`
- **WHEN** `harness trace check` runs in the mode below
- **THEN** the result is as in the table

| Mode | Result |
|---|---|
| branch | ok, warning "open question" |
| `--main` | ok, warning "open question" |
| `--strict` | error "open question" |

- **VERIFY**: test/example

#### Scenario: [S-TRACE-06b] Draft delta scenarios fail only in strict mode
- **GIVEN** active change `add-demo` with ADDED scenario `S-DEMO-02a` without lock entry
- **WHEN** `harness trace check --strict` runs
- **THEN** it fails with "S-DEMO-02a: draft in active change add-demo"
- **AND** in branch mode and `--main` the same repo passes without mentioning `S-DEMO-02a` as error
- **VERIFY**: test/example

### Requirement: R-TRACE-07 Path safety
The system SHALL read only regular files inside the repository root, SHALL never follow symlinks
for spec, delta or lock files, and SHALL accept only change IDs matching `^[a-z0-9][a-z0-9-]*$`.

#### Scenario: [S-TRACE-07a] Symlinks are rejected
- **GIVEN** one of the paths below is a symlink (target inside or outside the repo)
- **WHEN** `harness trace check` runs
- **THEN** it fails with "symlink not allowed" naming that path

| Symlinked path |
|---|
| `openspec/specs/demo/spec.md` |
| `openspec/specs/demo` |
| `openspec/changes/add-demo` |
| `openspec/trace.lock` |

- **VERIFY**: test/example

#### Scenario: [S-TRACE-07b] Invalid change IDs are rejected
- **GIVEN** a change ID as in the table, as argument of `harness trace accept` or as folder name
  under `openspec/changes/`
- **WHEN** the command runs
- **THEN** the result is as in the table

| Change ID | Result |
|---|---|
| `add-demo` | ok |
| `fix-2` | ok |
| `../outside` | error "invalid change ID" |
| `Add_Demo` | error "invalid change ID" |
| `-x` | error "invalid change ID" |

- **VERIFY**: test/example

### Requirement: R-TRACE-08 Terse output and exit codes
The system SHALL print one summary line when the check passes, at most 40 lines when it fails,
and SHALL exit with 0 on pass, 1 on gate failure and 2 on usage errors.

#### Scenario: [S-TRACE-08a] Output length and exit codes
- **GIVEN** a repository in the state below
- **WHEN** `harness trace check` runs
- **THEN** output and exit code are as in the table

| State | Output | Exit code |
|---|---|---|
| no problems | 1 line | 0 |
| 3 drifted scenarios | 3 error lines + 1 summary line | 1 |
| 60 drifted scenarios | 39 lines, the last one "… 21 more" plus 1 summary line (40 total) | 1 |
| `--root` points to a directory without `openspec/` | 1 usage error line | 2 |
| `--main` and `--strict` given together | usage error | 2 |

- **VERIFY**: test/example

### Requirement: R-TRACE-09 Interim human acceptance
WHEN the human runs `harness trace accept <change-id>` in an interactive terminal, the system SHALL
show the ADDED and MODIFIED delta scenarios of that change, ask once for confirmation of the whole
change, and on "yes" write their current hashes with that change ID to `trace.lock`. It SHALL refuse
to run non-interactively or in CI. This command is unsigned and is replaced by a signed `accept` in
change #2.

#### Scenario: [S-TRACE-09a] Refuses to run without a human
- **GIVEN** active change `add-demo` with a valid delta
- **WHEN** `harness trace accept add-demo` runs with stdin not a TTY, or with env `CI` set
- **THEN** it exits with code 2 and "accept is a human action" and `trace.lock` is unchanged
- **VERIFY**: test/example

#### Scenario: [S-TRACE-09b] Confirmation writes the lock, anything else does not
- **GIVEN** active change `add-demo` with ADDED `S-DEMO-02a`, MODIFIED `S-DEMO-01a` and REMOVED
  `S-DEMO-01b`, in an interactive terminal
- **WHEN** the human answers as in the table
- **THEN** `trace.lock` is as in the table

| Answer | trace.lock afterwards |
|---|---|
| `yes` | entries for `S-DEMO-02a` and `S-DEMO-01a` with the delta hashes and `change_id = "add-demo"`; entry for `S-DEMO-01b` unchanged |
| `y` | unchanged |
| (empty) | unchanged |
| `no` | unchanged |

- **VERIFY**: test/example

#### Scenario: [S-TRACE-09c] Refuses changes that are not ready
- **GIVEN** an interactive terminal
- **WHEN** `harness trace accept <id>` runs for a change in the state below
- **THEN** it exits with the code below, prints the reason, and `trace.lock` is unchanged

| Change state | Exit code | Reason |
|---|---|---|
| folder `openspec/changes/<id>/` does not exist | 2 | "unknown change" |
| delta contains `> OPEN:` | 1 | "open question" |
| delta has a parse error (e.g. missing VERIFY) | 1 | the parse error |
| delta has no ADDED or MODIFIED scenarios | 1 | "nothing to accept" |

- **VERIFY**: test/example
