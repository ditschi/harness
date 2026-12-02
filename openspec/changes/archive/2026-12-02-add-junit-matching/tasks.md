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

- [x] **0.1 Branch.** `agent/add-junit-matching` from `origin/main` (after this plan PR is merged).
  Done: `just check` green.

## 1. Gate

- [x] **1.1 JUnit proof (R-TRACE-10, R-TRACE-05 modified).**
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
- [x] **1.2 Unknown and malformed IDs (R-TRACE-11).**
  Red: S-TRACE-11a in `tests/test_proof.py`. Green: known IDs = spec scenarios + ADDED/MODIFIED
  delta scenarios of active changes; name starts with `test_S_` but no well-formed ID → malformed.
  Done: `uv run pytest -k 11a` green.
- [x] **1.3 Assertion check (R-TRACE-12).**
  Red: S-TRACE-12a in `tests/test_proof.py`. Green: in `proof.py`, walk `tests/**/*.py` via
  `paths` (no symlinks, inside root), `ast.parse`, every `FunctionDef`/`AsyncFunctionDef` whose
  name carries an ID needs an `ast.Assert` or a call whose function is attribute `raises` on name
  `pytest` anywhere in its body. A test file with a syntax error → error "<file>: cannot parse".
  Runs only with `--junit`.
  Done: `uv run pytest -k 12a` green, and `uv run pytest` fully green.

## 2. Wire up, docs, archive, PR

- [x] **2.1 Wiring.** `justfile` `check`: `uv run specward check --junit build/junit.xml`;
  `.github/workflows/ci.yml` step "Specward check" the same (after `just test`). Do not change the
  required `check` job.
  Done: `just check` green; its last line shows every `VERIFY: test` spec scenario as verified.
- [x] **2.2 Docs.** DESIGN §6 `--junit` bullets: manual scenarios are counted; listing the
  manual scenarios a PR adds or changes moves to `--summary` (1c). `docs/cli.md`: `--junit` row
  and status line. `openspec/ROADMAP.md`: 1b done, 1c gains "list manual scenarios added or
  changed vs. base". Budget: `wc -l src/specward/*.py` ≤ ~655 (simplify first if clearly over;
  report the number).
  Done: `just check` green.
- [x] **2.3 Archive.** Merge the delta into `openspec/specs/spec-trace/spec.md`: replace
  R-TRACE-05 with the MODIFIED version (05b/05c text unchanged), append the ADDED requirements
  after R-TRACE-09; update the capability intro line about JUnit. `git mv` the folder to
  `openspec/changes/archive/<date>-add-junit-matching/`.
  Done: `just check` green and `uv run specward check` reports every spec scenario accepted and
  0 in active changes from this change.
- [x] **2.4 Review and PR.** Review `git diff origin/main...HEAD` (code-review skill or careful
  self-review), fix confirmed findings (red test first), open the PR; body lists decision entries
  for the morning review and the line count.

## Handoff

<!-- specward:handoff -->
status: unattended run done (2026-12-02, branch `agent/add-junit-matching`); PR open, decision review done (2026-12-02)
last card: 2.4
tests: 121 (95 before this change)
lines: 676 in `src/specward/*.py` (~655 planned; proof 117, trace 187, cli 55)
gates: `just check` green after each card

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

decisions (unattended run 2026-12-02, for the morning review):
- D6 [two-way] Card 0.1 changes no file — chose to tick it in card 1.1's red-test commit;
  alternatives: an empty commit; why: as D7 of add-plan-readiness (confirmed). — confirmed
- D7 [two-way] Summary note with `--base` and without `--junit` — chose
  "verification not checked (no --junit)" instead of "… yet (JUnit matching comes later)";
  alternatives: keep the old text; why: the old text is false once 1b exists; 05c only needs
  "verification not checked". — confirmed
- D8 [two-way] Usage error text for a missing `--junit` file — chose
  "--junit <file>: no such file" (also when the path is a directory); alternatives: argparse
  `FileType`; why: matches the `--base` message style, exit 2 via the existing `UsageError`. — confirmed
- D9 [two-way] A report that exists but cannot be read (permissions, I/O) — chose the same error as
  bad XML, "<file>: not a JUnit report" (exit 1); alternatives: a separate "cannot read" message,
  or a traceback; why: no extra branch, the spec does not name the case. — confirmed
- D10 [two-way] Several non-passing outcomes for one scenario (e.g. one case failed, one skipped) —
  chose one error per scenario, reason picked in the order failed, error, skipped; alternatives:
  one error per test case; why: matches D4's order and keeps red output short. — confirmed
- D11 [two-way] "verified" in the summary — chose: `VERIFY: test` spec scenarios whose proof
  passed; 0 when the report is unreadable; alternatives: count every proven ID incl. deltas;
  why: R-TRACE-10 only proves spec scenarios. — confirmed
- D12 [two-way] Test cases are matched by their `name` attribute only (`classname` ignored); test
  layout: `tests/test_proof.py` imports `SPEC`, `DELTA_ADDED`, `accepted` from `test_check.py`
  and `chdir`s into the synthetic repo for `--junit build/junit.xml`; alternatives: move the
  fixtures to `conftest.py`, pass absolute paths; why: no duplication, and the error text in
  10d names the path as given. — confirmed
- D13 [two-way] Order and granularity of unknown/malformed errors — chose one error per distinct
  test case name, sorted by name (a parametrized unknown test gives one line per parameter);
  alternatives: one error per function; why: names are what the report has, `Result` caps the
  output at 40 lines anyway. — confirmed
- D14 [two-way] Where the report logic lives — chose `proof.check_report(junit, required, known)`
  returning (errors, verified); `trace.check` makes one call; alternatives: the steps inline in
  `trace.check`; why: keeps `trace.py` small (as planning D1 intended). — confirmed
- D15 [two-way] Hollow-test error text — chose "<file>:<def line>: <name> asserts nothing";
  alternatives: name only; why: the spec asks for file, line and that phrase; `file:line` is the
  format the gate already uses for spec errors. — confirmed
- D16 [two-way] Edges of the `tests/` walk — chose: no `tests/` → no check; a symlinked `tests/`
  or test file, or a non-UTF-8 file, → the existing `paths` error; `rglob` does not follow
  symlinked folders; alternatives: skip symlinks silently; why: same rule as for spec files. — confirmed
- D17 [two-way] What counts as an assertion — chose `assert` or `pytest.raises(...)` anywhere in
  the function, nested functions included; `from pytest import raises` / `raises(...)` does not
  count; alternatives: also accept a bare `raises`; why: the card names attribute `raises` on name
  `pytest`; all tests here use `pytest.raises`. — confirmed
- D18 [two-way] The AST check runs even when the report is unreadable — alternatives: skip it;
  why: independent errors, no extra branch. — confirmed
- D19 [two-way] The "cannot parse" error from card 1.3 has no scenario row — chose an extra test
  without ID, `test_unparsable_test_file_fails`; alternatives: no test; why: tested behaviour,
  and an ID-less test is allowed. — changed: scenario S-TRACE-12b in 1c `add-pr-rules`, test
  renamed then (accepted text, so no fix in this PR)
- D20 [two-way] Line budget: 676 lines against ~655 planned (+21, about 3 %) — chose to keep the
  code as is; alternatives: merge `unproven`/`bad_names` into `check_report`, inline `_outcome`;
  why: not "clearly over", and the merged version would be harder to read for a few lines. — confirmed
- D21 [two-way] DESIGN §6 `--summary` paragraph — chose to change "manual scenarios" to "manual
  scenarios added or changed (by ID; the human ticks them in the PR)"; alternatives: only edit
  the `--junit` bullet; why: the ticking step moved with the list, so 1c's input stays complete. — confirmed
- D22 [two-way] The delta's intro defines *carries* — chose to move it into the Terms paragraph of
  `openspec/specs/spec-trace/spec.md` when archiving; intro line now "with `--junit`, match test
  results to scenarios (test proof)"; alternatives: drop the definition; why: R-TRACE-10/11/12
  use the term, and the Terms paragraph is not hashed. — confirmed
- D23 [two-way] Review finding: DESIGN §2 and AGENTS.md listed the security core without `proof`,
  while `tests/test_dependency_rule.py` enforces it — chose to add `proof` to both lists;
  alternatives: leave the docs; why: planning D1 put `proof` in the core, the docs were stale.
  AGENTS.md is a protected path, so 1c's `--summary` would flag this edit. — confirmed

open questions: none.
Next human steps: approve, merge.
