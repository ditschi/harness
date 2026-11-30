# Project context: harness

## Purpose
`harness` is a versioned Python CLI (plus, later, a Copier template) that enforces a spec-driven
workflow for AI coding agents: scenario IDs, verification methods, drift detection, signed
acceptance and test locks, protected paths and a human-only merge to `main`.
Design: `docs/design/OVERVIEW.md`, `docs/design/FINAL.md` (German).

## Tech stack
- Python ≥ 3.12, uv (`uv_build`), `src/harness/`, `argparse`
- pytest (JUnit via `--junitxml`), hypothesis, ruff
- just, mise; GitHub Actions

## Spec conventions (overlay on the OpenSpec format, FINAL §3.2)
- Capability specs live in `openspec/specs/<capability>/spec.md`; active changes in
  `openspec/changes/<change-id>/` with `proposal.md`, `tasks.md` and delta specs under
  `specs/<capability>/spec.md` (`## ADDED|MODIFIED|REMOVED Requirements`).
- Change IDs: kebab-case verbs, `^[a-z0-9][a-z0-9-]*$` (e.g. `add-spec-trace-core`).
- Requirement heading: `### Requirement: R-<AREA>-<NN> <title>`, with an EARS sentence
  ("WHEN/WHILE … the system SHALL …").
- Scenario heading: `#### Scenario: [S-<AREA>-<NN><x>] <title>`; the scenario ID extends its
  requirement ID with one lowercase letter. IDs are never reused.
- Scenario body: `- **GIVEN** / **WHEN** / **THEN**` bullets, optional example table, and exactly
  one `- **VERIFY**: <method>` line, method ∈ `test/example`, `test/property`, `test/approval`,
  `test/contract`, `analysis`, `inspection`, `demo` (FINAL §3.3).
- Open questions are written as `> OPEN: …` and block `check --strict`.
- Tests reference scenarios by ID in the test name: `test_S_TRACE_01a_…`.

## Areas
| Area | Capability |
|---|---|
| `TRACE` | `spec-trace` — parser, `trace.lock`, `harness trace check` |
