# Tasks: add-spec-trace-core

Work orders for the executor session. Each card is self-contained: goal, files, scenario IDs,
done-check. Work top to bottom; one commit per card (trailer `Model: claude-opus-5-5`, no
`Co-Authored-By`). Push only to `agent/add-spec-trace-core`. Stop and write a handoff block (end of
this file) when a card cannot be finished or a spec question comes up — do not edit
`specs/spec-trace/spec.md` yourself; ask the human.

Sources to read first: `AGENTS.md`, `openspec/project.md`, `specs/spec-trace/spec.md` (this change),
`proposal.md` (decisions 1–6), `docs/design/DESIGN.md` §5–6, `docs/cli.md`. Reference only, do not copy:
`../harness-concept/teams/team-b/template/tools/spec_trace.py` (Z prototype).

Cards 0–3 are the first implementation (commands then named `harness trace …`, VERIFY
`test/example` etc.); section 4 reworks it per `docs/design/kiss-review.md` §5.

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
  that calls `specward.cli.main([... , "--root", str(root)])` and captures stdout+stderr.
  Keep fixture spec texts in the test files, invented, small (requirement `R-DEMO-01`).
- [x] **1.2 Tests for all 24 scenarios** in `tests/test_spec.py` (01a–01f, 02a–02b),
  `tests/test_lock.py` (03a–03b), `tests/test_trace_check.py` (04a–08a),
  `tests/test_trace_accept.py` (09a–09c). Property tests (02a, 02b) with hypothesis: generate
  scenario text from printable non-whitespace tokens joined by random whitespace.
  Accept tests (09a–09c): inject TTY state and input via parameters of the accept function
  (e.g. `accept(root, change_id, *, stdin_isatty, env, input_fn)`), do not rely on a real terminal.
- [x] **1.3 Dependency-rule test** `tests/test_dependency_rule.py`: parse `paths.py`, `lock.py`,
  `spec.py`, `trace.py` with `ast`; every import must be in `sys.stdlib_module_names`, a
  `specward.*` module, or `tomli_w` (only in `lock.py`). This guards the security-core rule of ADR 0001.
  Done for section 1: `uv run pytest` collects all tests and they fail (not error on collection
  where avoidable — create empty modules if imports would break collection). Commit
  `test: red tests for spec-trace core (S-TRACE-01a…09c)`.

## 2. Implementation (make the tests green, card by card)

- [x] **2.1 `src/specward/paths.py`** — `CHANGE_ID_RE`, `validate_change_id()`,
  `safe_file(root, rel) -> Path` (rejects symlinks in every component below root, rejects
  non-regular files and paths resolving outside root), `spec_files(root)`, `active_changes(root)`
  (folders under `openspec/changes/` except `archive`, each validated).
  Scenarios: S-TRACE-07a, S-TRACE-07b. Stdlib only.
  Done: `uv run pytest -k "07a or 07b"` green.
- [x] **2.2 `src/specward/spec.py`** — line-based parser. Data classes `Requirement`, `Scenario`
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
- [x] **2.3 `src/specward/lock.py`** — `read_lock(path) -> dict[str, Entry]` (tomllib, strict
  validation, raises `LockError` with reason), `write_lock(path, entries)` (tomli-w, header comment,
  `version = 1`, sorted IDs, deterministic bytes; write to temp file in the same directory, then
  `os.replace`). Scenarios: S-TRACE-03a, 03b.
  Done: `uv run pytest tests/test_lock.py` green.
- [x] **2.4 `src/specward/trace.py` — check.** `check(root, mode) -> Result(errors, warnings, summary)`
  implementing branch/main/strict per spec R-TRACE-04–06 and proposal decision 1 (lock entry with
  `change_id` of an active change is compared to that change's delta; otherwise to `openspec/specs/`).
  Output formatting per R-TRACE-08 (green: one line `spec_trace[<mode>]: ok (…)`; red: ≤ 40 lines).
  Scenarios: S-TRACE-04a–04e, 05a, 06a, 06b, 08a.
  Done: `uv run pytest tests/test_trace_check.py` green.
- [x] **2.5 `src/specward/trace.py` — accept.** Interim unsigned accept per R-TRACE-09: refuse
  (exit 2) if stdin is not a TTY or `CI` is set in env; validate change ID; parse the change delta;
  refuse on OPEN / parse errors / nothing to accept; print each ADDED/MODIFIED scenario ID + title +
  short hash; one prompt `Accept N scenarios of change <id>? Type "yes": `; only exact `yes` writes.
  Scenarios: S-TRACE-09a–09c.
  Done: `uv run pytest tests/test_trace_accept.py` green.
- [x] **2.6 CLI wiring** in `src/specward/cli.py`: subcommand `trace` with `check
  [--main | --strict] [--root DIR]` (mutually exclusive group) and `accept <change-id> [--root DIR]`;
  `--root` defaults to cwd; missing `openspec/` → exit 2. Keep `specward --version` working.
  Done: `uv run pytest` fully green.

## 3. Wire the gate into this repo

- [x] **3.1** Add `uv run specward trace check` to the `check` recipe in `justfile` (after `test`) and a
  step `just trace` (or equivalent) in `.github/workflows/ci.yml`. This repo's own
  `openspec/specs/` is still empty and the 24 delta scenarios of this change are drafts (allowed in
  branch mode), so the gate must pass. Also run it once by hand with `--strict` and confirm it
  fails only with the 24 "draft in active change" errors — that proves this delta parses cleanly.
  Done: `just check` green, output ends with `spec_trace[branch]: ok …`.
- [x] **3.2 Budget.** `wc -l src/specward/{paths,spec,lock,trace}.py` plus the CLI diff ≤ 450 lines
  (proposal). If over, simplify before asking for review; report the number in the handoff.
- [x] **3.3 Review request.** Push the branch, open no PR yourself unless the human asked; write the
  handoff block below with: test count, line count, open questions, anything that deviates from
  the spec. The human then runs `specward trace accept add-spec-trace-core` (it is a human action) and
  merges by hand.

## 4. KISS rework (kiss-review.md §5, before acceptance)

- [x] **4.0 Merge main.** Merge `main` (KISS review, PR #2) into the branch (merge, not rebase:
  no force push).
- [x] **4.1 Spec delta** (confirmed by the human 2026-12-02): `specward check`/`specward accept` in
  every WHEN line; VERIFY `test|manual`; `owner: human` instead of `art: normal`; R-TRACE-04 default
  check (unaccepted spec scenarios fail, 04d), R-TRACE-05 `--base` check (05b open questions, 05c
  delta drafts); 08a row "unknown base"; R-TRACE-09 "Human acceptance". Retired: R-TRACE-06,
  S-TRACE-05a, S-TRACE-06a, S-TRACE-06b.
- [x] **4.2 Red tests.** Rename to `tests/test_check.py`, `tests/test_accept.py`; new command names,
  VERIFY values, 04d, 05b, 05c, 08a. Commit `test: …` before the code.
- [x] **4.3 Code.** `spec.VERIFY_RE` → `(test|manual)`; `trace.check(root, base)` with
  `git rev-parse --verify` for REF; CLI `check [--base REF]`, `accept`; summary `check: …`.
  Done: `uv run pytest` green.
- [x] **4.4 Wiring.** `justfile`: `trace` recipe folded into `check`; CI step `uv run specward check`.
  Done: `just check` green, ends with `check: ok`.
- [x] **4.5 Docs.** `proposal.md` (DESIGN references, decisions 4 and 6, retired IDs, budget
  DESIGN §8), this file, `docs/cli.md` status, `docs/design/HANDOFF.md` step 3.
- [x] **4.6 Rename** (human decision 2026-12-02): CLI, package (`src/specward/`), distribution name,
  lock header and every doc/spec reference `harness` → `specward` (`harness` collides with the
  Harness Inc. CLI). The human renamed the GitHub repo to `ditschi/specward`. Not renamed:
  `docs/design/archive/`, the record `docs/design/kiss-review.md`.

## 5. Acceptance and archive

- [x] **5.1 Acceptance** (human, 2026-12-02): `specward accept add-spec-trace-core`, 23 scenarios
  in `openspec/trace.lock`.
- [x] **5.2 Archive.** Delta copied to `openspec/specs/spec-trace/spec.md` without the
  `## ADDED Requirements` line (hash-equal, lock unchanged); folder moved to
  `openspec/changes/archive/2026-12-02-add-spec-trace-core/`.
  Done: `specward check` ends with `23 spec scenarios (23 accepted)`.

## Handoff

<!-- specward:handoff -->
status: done, accepted and archived; waiting for the human to approve and merge the PR
last card: 5.2
tests: 95/95 passed (test_spec 33, test_lock 9, test_check 35, test_accept 11,
  test_dependency_rule 4, test_cli 3)
lines: 543 in `src/specward/` (soft budget ~1,000, DESIGN §8): paths 80, spec 145, lock 81,
  trace 178, cli 49, `__init__`/`__main__` 10
gates: `just check` green, ends with `check: ok — 23 spec scenarios (23 accepted), 0 in active
  changes (0 accepted)` after the archive; `specward check --base origin/main` fails with exactly the 23 "draft in active change
  add-spec-trace-core" errors (proves the delta parses cleanly)

decisions in the rework (reversible, logged here):
- `trace.py` keeps its name (not `check.py`): it holds `check` and `accept`, matching capability
  `spec-trace`; a rename would put `accept` into a module named after the other command. The
  dependency-rule test stays unchanged.
- Summary prefix `check:` for both modes; with `--base` it adds "verification not checked yet".
- `--base` values starting with `-` are rejected as "not a commit" before calling git (no option
  injection into `git rev-parse`).
- Test fixtures for `--base` make the synthetic repo a git repo with one commit on `main`
  (`git commit --no-verify --no-gpg-sign`, so global hooks or signing config do not interfere).
- After the rework (human yes): `accept` strips whitespace around the answer (`" yes "` counts),
  and the summary counts accepted scenarios for spec and active changes separately.
- Code review fix: only real headings (`#{1,6}` + space or end) outside code fences end a
  scenario; `#note` lines and fenced `# comments` stay in the hashed block.
- CI keeps running the default `specward check`, not `--base origin/main`: this repo's own delta is
  not accepted yet, and the CI rework (`--base`, `--junit`, `--summary`) belongs to 1b/1c.

deviations from spec / plan (first implementation, still valid):
- No `tomli-w` (human decision 2026-12-01): latest release older than the ADR 0001 limit;
  `lock.write_lock` is a small stdlib writer.
- `paths.safe_file` became `safe_path` + `read_text`; `spec_files`/`active_changes` take an `errors`
  list instead of raising (collects every symlink error in one run).

gaps the spec leaves open, decided by the executor (confirmed by the human 2026-12-01, kept):
- Two active changes with the same scenario ID in ADDED/MODIFIED → "duplicate ID".
- A scenario in a delta file outside any `## ADDED|MODIFIED|REMOVED|RENAMED Requirements` section
  → error "scenario outside delta section".
- REMOVED/RENAMED scenarios are parsed (format rules apply) but ignored for duplicates, drafts and
  acceptance.
- A spec scenario whose lock entry names an active change counts as accepted (04e row 1 needs it);
  a lock entry naming an active change whose delta lacks that ID is compared to the spec.
- Warnings (open questions) are printed before the summary even when green. Delta drafts are not
  printed without `--base`, so this repo's own `just check` stays one line.
- `specward accept`: any answer other than exact `yes` exits 1 with "trace.lock unchanged".
- A symlinked `openspec/changes/archive` is reported as "symlink not allowed".
- Front matter is parsed but not hashed (R-TRACE-02).

open questions: none.
Next human steps: `uv run specward accept add-spec-trace-core` (in a checkout of this branch), commit `openspec/trace.lock`, review, merge.
