# Tasks: add-spec-trace-core

Work orders for the executor session. Each card is self-contained: goal, files, scenario IDs,
done-check. Work top to bottom; one commit per card (trailer `Model: claude-opus-5-5`, no
`Co-Authored-By`). Push only to `agent/add-spec-trace-core`. Stop and write a handoff block (end of
this file) when a card cannot be finished or a spec question comes up — do not edit
`specs/spec-trace/spec.md` yourself; ask the human.

Sources to read first: `AGENTS.md`, `openspec/project.md`, `specs/spec-trace/spec.md` (this change),
`proposal.md` (decisions 1–5), `docs/design/FINAL.md` §3.2–3.5. Reference only, do not copy:
`../harness-concept/teams/team-b/template/tools/spec_trace.py` (Z prototype).

Test naming: one test function (or parametrized test) per scenario, named
`test_S_TRACE_<NNx>_<short_name>`; table rows become `pytest.mark.parametrize` cases with
`ids=` taken from the table. 1b will match tests to scenarios by this name.

## 0. Setup

- [x] **0.1 Dependency.** Run `uv add tomli-w`. Check that its latest release is ≤ 12 months old and
  its license MIT-compatible; add the date and license to the log row in
  `docs/decisions/0001-dependencies.md`.
  Done: `uv sync --locked && just check` green.

## 1. Red tests (one commit, before any implementation)

- [x] **1.1 Fixture helper.** `tests/conftest.py`: fixture `repo(tmp_path)` that builds a minimal repo
  (`openspec/specs/`, `openspec/changes/`) and helpers `write_spec(area, text)`,
  `write_delta(change_id, area, text)`, `write_lock(entries | raw_text)`, `run(*argv) -> (code, out)`
  that calls `harness.cli.main([... , "--root", str(root)])` and captures stdout+stderr.
  Keep fixture spec texts in the test files, invented, small (requirement `R-DEMO-01`).
- [x] **1.2 Tests for all 24 scenarios** in `tests/test_spec.py` (01a–01f, 02a–02b),
  `tests/test_lock.py` (03a–03b), `tests/test_trace_check.py` (04a–08a),
  `tests/test_trace_accept.py` (09a–09c). Property tests (02a, 02b) with hypothesis: generate
  scenario text from printable non-whitespace tokens joined by random whitespace.
  Accept tests (09a–09c): inject TTY state and input via parameters of the accept function
  (e.g. `accept(root, change_id, *, stdin_isatty, env, input_fn)`), do not rely on a real terminal.
- [x] **1.3 Dependency-rule test** `tests/test_dependency_rule.py`: parse `paths.py`, `lock.py`,
  `spec.py`, `trace.py` with `ast`; every import must be in `sys.stdlib_module_names`, a
  `harness.*` module, or `tomli_w` (only in `lock.py`). This guards the security-core rule of ADR 0001.
  Done for section 1: `uv run pytest` collects all tests and they fail (not error on collection
  where avoidable — create empty modules if imports would break collection). Commit
  `test: red tests for spec-trace core (S-TRACE-01a…09c)`.

## 2. Implementation (make the tests green, card by card)

- [x] **2.1 `src/harness/paths.py`** — `CHANGE_ID_RE`, `validate_change_id()`,
  `safe_file(root, rel) -> Path` (rejects symlinks in every component below root, rejects
  non-regular files and paths resolving outside root), `spec_files(root)`, `active_changes(root)`
  (folders under `openspec/changes/` except `archive`, each validated).
  Scenarios: S-TRACE-07a, S-TRACE-07b. Stdlib only.
  Done: `uv run pytest -k "07a or 07b"` green.
- [x] **2.2 `src/harness/spec.py`** — line-based parser. Data classes `Requirement`, `Scenario`
  (id, title, requirement_id, section, verify, file, line, block text), `ParseError(file, line, msg)`.
  Canonical regexes: requirement `^### Requirement: (R-[A-Z][A-Z0-9]*-\d{2}) \S.*$`, scenario
  `^#### Scenario: \[(S-[A-Z][A-Z0-9]*-\d{2}[a-z])\] \S.*$`, suspicious heading
  `^#{1,6}\s*(scenario|requirement)\b` (case-insensitive) → error if not canonical. Delta sections
  `## (ADDED|MODIFIED|REMOVED|RENAMED) Requirements`. VERIFY:
  `^- \*\*VERIFY\*\*: (test/(example|property|approval|contract)|analysis|inspection|demo)$`;
  any other line matching `^\s*[-*]?\s*\*\*VERIFY\*\*` is "invalid VERIFY" (table rows start
  with `|` and are never headings or VERIFY lines — this change's own delta relies on that). `> OPEN:` lines collected per file.
  `text_hash(requirement_text, scenario_block)` per proposal decision 2.
  Scenarios: S-TRACE-01a–01f, 02a, 02b. Stdlib only.
  Done: `uv run pytest tests/test_spec.py` green.
- [x] **2.3 `src/harness/lock.py`** — `read_lock(path) -> dict[str, Entry]` (tomllib, strict
  validation, raises `LockError` with reason), `write_lock(path, entries)` (tomli-w, header comment,
  `version = 1`, sorted IDs, deterministic bytes; write to temp file in the same directory, then
  `os.replace`). Scenarios: S-TRACE-03a, 03b.
  Done: `uv run pytest tests/test_lock.py` green.
- [x] **2.4 `src/harness/trace.py` — check.** `check(root, mode) -> Result(errors, warnings, summary)`
  implementing branch/main/strict per spec R-TRACE-04–06 and proposal decision 1 (lock entry with
  `change_id` of an active change is compared to that change's delta; otherwise to `openspec/specs/`).
  Output formatting per R-TRACE-08 (green: one line `spec_trace[<mode>]: ok (…)`; red: ≤ 40 lines).
  Scenarios: S-TRACE-04a–04e, 05a, 06a, 06b, 08a.
  Done: `uv run pytest tests/test_trace_check.py` green.
- [x] **2.5 `src/harness/trace.py` — accept.** Interim unsigned accept per R-TRACE-09: refuse
  (exit 2) if stdin is not a TTY or `CI` is set in env; validate change ID; parse the change delta;
  refuse on OPEN / parse errors / nothing to accept; print each ADDED/MODIFIED scenario ID + title +
  short hash; one prompt `Accept N scenarios of change <id>? Type "yes": `; only exact `yes` writes.
  Scenarios: S-TRACE-09a–09c.
  Done: `uv run pytest tests/test_trace_accept.py` green.
- [x] **2.6 CLI wiring** in `src/harness/cli.py`: subcommand `trace` with `check
  [--main | --strict] [--root DIR]` (mutually exclusive group) and `accept <change-id> [--root DIR]`;
  `--root` defaults to cwd; missing `openspec/` → exit 2. Keep `harness --version` working.
  Done: `uv run pytest` fully green.

## 3. Wire the gate into this repo

- [x] **3.1** Add `uv run harness trace check` to the `check` recipe in `justfile` (after `test`) and a
  step `just trace` (or equivalent) in `.github/workflows/ci.yml`. This repo's own
  `openspec/specs/` is still empty and the 24 delta scenarios of this change are drafts (allowed in
  branch mode), so the gate must pass. Also run it once by hand with `--strict` and confirm it
  fails only with the 24 "draft in active change" errors — that proves this delta parses cleanly.
  Done: `just check` green, output ends with `spec_trace[branch]: ok …`.
- [x] **3.2 Budget.** `wc -l src/harness/{paths,spec,lock,trace}.py` plus the CLI diff ≤ 450 lines
  (proposal). If over, simplify before asking for review; report the number in the handoff.
- [x] **3.3 Review request.** Push the branch, open no PR yourself unless the human asked; write the
  handoff block below with: test count, line count, open questions, anything that deviates from
  the spec. The human then runs `harness trace accept add-spec-trace-core` (it is a human action) and
  merges by hand.

## Handoff

<!-- harness:handoff -->
status: done
last card: 3.3
tests: 94/94 passed (test_spec 31, test_lock 9, test_trace_check 37, test_trace_accept 10,
  test_dependency_rule 4, test_cli 3)
lines: 502 (budget 450): paths 80, spec 143, lock 81, trace 169, CLI diff +29 net; simplified from 533
gates: `just check` green, ends with `spec_trace[branch]: ok`; `harness trace check --strict` fails
  with exactly the 24 "draft in active change add-spec-trace-core" errors

deviations from spec / plan:
- S-TRACE-08a, row "60 drifted": the planned spec text said "… 21 more", but 39 lines with
  "… N more" last leave 38 shown, so 60 − 38 = 22. Implemented and tested "… 22 more"; the spec row
  was corrected to 22 at the human's request (2026-12-01), before acceptance.
- No `tomli-w` (human decision 2026-12-01): latest release 1.2.0 is from 2025-01-15, older than the
  ADR 0001 limit of 12 months. `lock.write_lock` is a small stdlib writer; ADR 0001 notes it.
  The dependency-rule test therefore allows only stdlib + `harness` in all four core modules.
- Card order: the tests for 2.1–2.3 (07a/07b, 01b–01f, 03b) run through `trace check`/CLI, so their
  done-checks could only turn green after 2.4–2.6. `cli.py` was written alongside 2.4 and committed
  as card 2.6.
- `paths.safe_file` became `safe_path` + `read_text`; `spec_files`/`active_changes` take an `errors`
  list instead of raising (collects every symlink error in one run).
- Budget exceeded by 52 lines (see above); further cuts would make the security core harder to read.
  Accepted by the human at 502 lines (2026-12-01).

gaps the spec leaves open, decided by the executor (all eight confirmed by the human 2026-12-01,
kept as implemented, not turned into spec text):
- Two active changes with the same scenario ID in ADDED/MODIFIED → "duplicate ID" (spec only lists
  ADDED+ADDED).
- A scenario in a delta file outside any `## ADDED|MODIFIED|REMOVED|RENAMED Requirements` section
  → error "scenario outside delta section".
- REMOVED/RENAMED scenarios are parsed (format rules apply) but ignored for duplicates, drafts and
  acceptance.
- A spec scenario whose lock entry names an active change counts as accepted (04e row 1 needs it);
  a lock entry naming an active change whose delta lacks that ID is compared to the spec.
- Warnings (drafts, open questions) are printed before the summary even when green, so a green run
  with warnings has more than one line (04d requires the WARN line). Delta drafts are not printed in
  branch/main mode, so this repo's own `just check` stays one line.
- `harness trace accept`: any answer other than exact `yes` exits 1 with "trace.lock unchanged".
- A symlinked `openspec/changes/archive` is reported as "symlink not allowed".
- FINAL makes `art` part of the acceptance hash, but stores it in the signed approval record
  (`openspec/approvals/<id>.toml`, roadmap #2), not in `trace.lock`. `text_hash` follows R-TRACE-02
  (requirement + scenario text only); front matter is parsed but not hashed.

open questions: none. Next human steps:
`harness trace accept add-spec-trace-core`, review, merge by hand.
