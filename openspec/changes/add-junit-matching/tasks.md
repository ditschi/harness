# Tasks: add-junit-matching

Work orders for the unattended executor session. Work top to bottom. Every card starts with a red
test committed separately (`test: …`), then the implementation (`feat: …`). Commits end with the
trailer `Model: <model id>`, never `Co-Authored-By`, never `--no-verify`. Push only to
`agent/add-junit-matching`. Do not edit `specs/spec-trace/spec.md` of this change, accepted spec
text or `openspec/trace.lock`.

Unattended rules (`add-plan-readiness`, DESIGN §5 once merged): two-way questions → best guess,
decision entry in the handoff block; one-way questions → finish independent cards, commit, write
the handoff, push, stop without a PR; a done command still failing after three attempts → stop.

Sources to read first: `AGENTS.md`, `docs/design/DESIGN.md` §2, §3, §6, `docs/cli.md`,
`proposal.md`, `specs/spec-trace/spec.md` (this change), `openspec/specs/spec-trace/spec.md`,
`src/specward/trace.py`, `tests/conftest.py`.

Test naming as in 1a: `test_S_TRACE_<NNx>_<short_name>`, table rows as
`pytest.mark.parametrize` with `ids=` from the table. Fixture texts invented and small.

## 0. Setup

- [ ] **0.1 Branch.** `agent/add-junit-matching` from `origin/main` (after this plan PR is merged).
  Done: `just check` green.

## 1. Gate

- [ ] **1.1 JUnit proof (R-TRACE-10, R-TRACE-05 modified).**
  Red: `tests/conftest.py` helpers `write_junit(cases)` (list of `(name, outcome)` with outcome
  `passed|failed|skipped|error`, writes pytest-style `testsuites/testsuite/testcase` XML to
  `build/junit.xml` in the synthetic repo; for 10d also raw text) and `write_test_file(rel, text)`;
  tests for S-TRACE-10a–10d in `tests/test_proof.py`; add `"proof.py"` to `CORE` in
  `tests/test_dependency_rule.py` (strengthens the existing test; it goes red because the module
  is missing).
  Green: `src/specward/proof.py` (stdlib only): read the report (`xml.etree.ElementTree`; missing
  file → `UsageError`/exit 2; parse error or wrong root → error "<file>: not a JUnit report"),
  map test case names to IDs (regex per the delta's definition, strip `[…]`), outcome per case
  from child elements `failure`/`error`/`skipped`. `trace.check(root, base, junit)` adds the
  R-TRACE-10 errors, the counts "(N accepted, V verified, M manual)" and drops the "verification
  not checked" note when `junit` is given. CLI: `check --junit FILE` (path relative to cwd, like
  any CLI file argument).
  Done: `uv run pytest -k "10a or 10b or 10c or 10d or security_core or 05b or 05c"` green.
- [ ] **1.2 Unknown and malformed IDs (R-TRACE-11).**
  Red: S-TRACE-11a in `tests/test_proof.py`. Green: known IDs = spec scenarios + ADDED/MODIFIED
  delta scenarios of active changes; name starts with `test_S_` but no well-formed ID → malformed.
  Done: `uv run pytest -k 11a` green.
- [ ] **1.3 Assertion check (R-TRACE-12).**
  Red: S-TRACE-12a in `tests/test_proof.py`. Green: in `proof.py`, walk `tests/**/*.py` via
  `paths` (no symlinks, inside root), `ast.parse`, every `FunctionDef`/`AsyncFunctionDef` whose
  name carries an ID needs an `ast.Assert` or a call whose function is attribute `raises` on name
  `pytest` anywhere in its body. A test file with a syntax error → error "<file>: cannot parse".
  Runs only with `--junit`.
  Done: `uv run pytest -k 12a` green, and `uv run pytest` fully green.

## 2. Wire up, docs, archive, PR

- [ ] **2.1 Wiring.** `justfile` `check`: `uv run specward check --junit build/junit.xml`;
  `.github/workflows/ci.yml` step "Specward check" the same (after `just test`). Do not change the
  required `check` job.
  Done: `just check` green; its last line shows every `VERIFY: test` spec scenario as verified.
- [ ] **2.2 Docs.** DESIGN §6 `--junit` bullets: manual scenarios are counted; listing the
  manual scenarios a PR adds or changes moves to `--summary` (1c). `docs/cli.md`: `--junit` row
  and status line. `openspec/ROADMAP.md`: 1b done, 1c gains "list manual scenarios added or
  changed vs. base". Budget: `wc -l src/specward/*.py` ≤ ~655 (simplify first if clearly over;
  report the number).
  Done: `just check` green.
- [ ] **2.3 Archive.** Merge the delta into `openspec/specs/spec-trace/spec.md`: replace
  R-TRACE-05 with the MODIFIED version (05b/05c text unchanged), append the ADDED requirements
  after R-TRACE-09; update the capability intro line about JUnit. `git mv` the folder to
  `openspec/changes/archive/<date>-add-junit-matching/`.
  Done: `just check` green and `uv run specward check` reports every spec scenario accepted and
  0 in active changes from this change.
- [ ] **2.4 Review and PR.** Review `git diff origin/main...HEAD` (code-review skill or careful
  self-review), fix confirmed findings (red test first), open the PR; body lists decision entries
  for the morning review and the line count.

## Handoff

<!-- specward:handoff -->
status: planned; waiting for the human to accept (`uv run specward accept add-junit-matching`)
and merge the plan PR
last card: none (planning only)
tests: 95 before this change; planned new tests for S-TRACE-10a–12a
lines: 544 in `src/specward/`; planned ~655
gates: `uv run specward check` ok; `--base origin/main` fails with exactly the 8 drafts of this
  change (05b, 05c, 10a–10d, 11a, 12a) plus any not-yet-archived change, until accepted (expected)

readiness probe (by hand, planning agent, 2026-12-02):
- Example rows: 10c counts 3 = 2 + 1; 11a regex cases checked by hand (`01ab` → malformed,
  `1a` → malformed, `test_version_flag` → no ID).
- All 23 existing ID test functions contain `assert` or `pytest.raises` (checked with `ast`), so
  R-TRACE-12 does not break this repo.
- Card order: 1.1 includes the CLI flag, because every test runs through `specward.cli.main`.
- Dependencies: none (stdlib `xml.etree`, `ast`).
- After acceptance, `trace.lock` entries of S-TRACE-05b/05c carry `change_id`
  `add-junit-matching`; the archive keeps them hash-equal.

decisions (planning session, reversible):
- D1 [two-way] Module name `proof.py` (JUnit + AST) — alternatives: `junit.py` + AST in
  `trace.py`; why: one module for "is the scenario proven", keeps `trace.py` small. Part of the
  security core.
- D2 [two-way] Test sources are `tests/**/*.py` (fixed) — alternatives: derive files from JUnit
  `classname`; why: simpler, independent of the report, matches DESIGN §7 layout.
- D3 [two-way] Missing `--junit` file → exit 2 (usage); unreadable report → gate error (exit 1).
- D4 [two-way] Outcome of a test case with several child elements: any `failure`/`error`/
  `skipped` child decides, in that order.
- D5 [two-way] `xml.etree` is not hardened against hostile XML; acceptable under the eager-intern
  threat model (DESIGN §3), the report is produced by our own test run.

open questions: none.
Next human steps: review the plan PR, `uv run specward accept add-junit-matching` in a checkout of
`agent/plan-junit-matching`, commit `openspec/trace.lock`, approve, merge.
