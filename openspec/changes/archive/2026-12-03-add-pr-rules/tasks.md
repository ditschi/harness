# Tasks: add-pr-rules

Work orders for the executor session (may run unattended). Work top to bottom; one commit per card
plus a separate red-test commit (`test: ...`) before each implementation; conventional commits
ending with the trailer `Model: <model id>`, never `Co-Authored-By`, never `--no-verify`. Push
only to `agent/add-pr-rules`. Do not edit `specs/spec-trace/spec.md` of this change, accepted spec
text (except card 2.3, hash-equal to the delta), `openspec/trace.lock`, or existing tests (except
the rename in card 1.1).

Unattended rules: DESIGN §5 "Unattended runs" (two-way → best guess + decision entry; one-way or a
done command failing three times → finish independent cards, push, stop without a PR).

Sources to read first: `AGENTS.md`, `docs/design/DESIGN.md` §5–§7, `docs/cli.md`, `proposal.md`,
`specs/spec-trace/spec.md` (this change), `src/specward/trace.py`, `src/specward/proof.py`,
`src/specward/cli.py`, `tests/conftest.py`.

Line budget: about 130 lines in `src/specward/` (676 → about 805). Clearly more → decision entry
with the reason.

## 0. Setup

- [x] **0.1 Branch.** `agent/add-pr-rules` from `origin/main` (after this plan PR is merged and
  the lock commit is on `main`). Done: `just check` green and it reports the 7 scenarios of this
  change as accepted.

## 1. Code (red test first, each)

- [x] **1.1 S-TRACE-12b.** Rename `tests/test_proof.py::test_unparsable_test_file_fails` to
  `test_S_TRACE_12b_unparsable_test_file_fails`; make it assert the exact message
  "tests/test_demo.py: cannot parse" (strengthening is allowed, weakening is not). No code change
  expected; this card has no red commit (the behaviour exists, D19 of 1b).
  Done: `just test -k S_TRACE_12b` green; `just check` green.
- [x] **1.2 R-TRACE-14 skipped delta tests.** Red: `test_S_TRACE_14a_*` covering every row of
  S-TRACE-14a (parametrize is fine). Then in `proof.py` add a check over the report for scenarios
  that are in an active delta but not in `openspec/specs/` (`trace.check` already has both sets),
  error "<ID>: test skipped" once per scenario. Spec scenarios stay with R-TRACE-10.
  Done: `just test -k S_TRACE_14` green; `just check` green.
- [x] **1.3 R-TRACE-13 plan PR rule.** Red: `test_S_TRACE_13a_*` (every row) and
  `test_S_TRACE_13b_*`. Add a `Repo` helper in `tests/conftest.py` that commits the current tree on
  a new branch (e.g. `git_branch_commit(name)`); fixtures stay synthetic. Then in `trace.py`
  (security core: stdlib + `git` only), under `--base`:
  - changed files: `git diff --name-only --no-renames BASE...HEAD`;
  - base lock: `git show <merge-base>:openspec/trace.lock` parsed with the existing lock reader;
    missing at the base → empty;
  - lock changes: IDs added, removed, or with a different entry; owning change = new entry's
    `change_id`, or the old one for a removed entry;
  - branch lock: `git show HEAD:openspec/trace.lock` (committed state, D6), not the working tree;
  - `openspec/trace.lock` itself is exempt from the "only `openspec/changes/`" test;
  - paths unquoted: run git with `-c core.quotepath=off`;
  - errors exactly as in S-TRACE-13a, sorted, counted under the 40-line cap like other errors.
  Test style: error rows assert exit 1 and that the output contains the row's line (other checks
  may fire too, e.g. row 4 also reports a draft, row 5 "not accepted"); ok rows need the whole
  `--base` run green, so the fixture gives every added lock entry the delta's hash and puts
  `S-DEMO-01a` into the base lock.
  No merge base → usage error "--base REF: no merge base with HEAD" (exit 2).
  Done: `just test -k S_TRACE_13` green; `just check` green.
- [x] **1.4 R-TRACE-15 summary.** Red: `test_S_TRACE_15a_*` (every row) and `test_S_TRACE_15b_*`.
  Then a new module `src/specward/summary.py` (not part of the security core; may import `trace`,
  `lock`, `spec`), `--summary FILE` in `cli.py`; without `--base` → `UsageError("--summary needs
  --base")`. Output appended to FILE, nothing extra on stdout:
  ```
  ### specward summary
  - protected paths touched: <paths, comma-separated, or none>
  - existing test files with deleted lines: <path (-N), ... or none>
  - manual scenarios to tick: <IDs or none>
  - trace.lock: <added A, B; changed C; removed D — or unchanged>
  ```
  Protected paths as in DESIGN §6 (the list at the top of this change's delta). Deleted lines from
  `git diff --numstat --no-renames BASE...HEAD -- tests/`, only for files that exist at the merge
  base; skip binary rows (`-`). Touched changes = ids from changed paths `openspec/changes/<id>/…` and
  `openspec/changes/archive/<YYYY-MM-DD>-<id>/…` (strip the date prefix; the id matches the
  existing change-id pattern); manual scenarios = `VERIFY: manual` scenarios in
  `openspec/specs/` or active deltas whose lock entry has one of those change ids. Errors and exit
  code must not depend on `--summary`.
  Done: `just test -k S_TRACE_15` green; `just check` green; `wc -l src/specward/*.py` within
  budget (else decision entry).

## 2. CI, docs, archive, PR

- [x] **2.1 CI.** `.github/workflows/ci.yml`: checkout with `fetch-depth: 0`; the "Specward check"
  step runs `uv run specward check --base origin/main --junit build/junit.xml --summary
  "$GITHUB_STEP_SUMMARY"`, the same command on PRs and on pushes to `main` (on `main`,
  `origin/main` is HEAD: no changed files, rule trivially green). Every matrix leg runs the same
  command; each job has its own summary.
  Done: `just check` green; the PR's CI run is green and its job summary shows the four lines.
- [x] **2.2 Docs.** DESIGN §6: summary items as built (drop "new tests with/without ID", Q3);
  §7 command matches ci.yml. `docs/cli.md`: `--base` (plan PR rule), `--summary`, skip rule;
  remove the "follows in 1c" note. `openspec/ROADMAP.md`: 1c done; correct the skip item to what
  was built (`--junit` alone, delta-only scenarios; D1, Q1). `docs/design/HANDOFF.md`: add a
  step for this change and resolve the open point "should `--base` also run on pushes to main"
  (yes, same command).
  Done: `grep -rn "1c" docs/cli.md` shows no "follows" note; `just check` green.
- [x] **2.3 Archive.** In `openspec/specs/spec-trace/spec.md` replace R-TRACE-12 (text, 12a) with
  the MODIFIED version incl. S-TRACE-12b, and insert R-TRACE-13, 14, 15 after it, all hash-equal
  to the delta; `git mv` the folder to `openspec/changes/archive/<date>-add-pr-rules/`.
  Done: `uv run specward check` ends with `0 in active changes (0 accepted)` and reports every spec
  scenario accepted; `trace.lock` unchanged by this card.
- [x] **2.4 Review and PR.** Review `git diff origin/main...HEAD` (code-review skill or careful
  self-review), fix confirmed findings (red test first), open the implementation PR. The body
  lists the decision entries for the decision review. This PR must pass its own new rules in CI
  (it touches no `trace.lock`).

## Handoff

<!-- specward:handoff -->
status: implemented in one run (2026-12-03, branch `agent/add-pr-rules`), no stop; archived;
  implementation PR #20 open; decision review 2026-12-03: D7–D11 confirmed, no fixes
last card: 2.4 (self-review of `git diff origin/main...HEAD`: no confirmed bugs; one open point)
tests: 121 → 142 (+14a ×5, 13a ×5, 13b, 15a ×8, 15b ×2; 12b renamed)
lines: 676 → 842 in `src/specward/` (summary.py 90, trace.py +60, proof.py +9, cli.py +7)
gates: `just check` green after each card; `specward check --base 75ee03a` on the plan PR's
  head (b2da631) is green, so #18 would have passed R-TRACE-13

readiness probe (subagent, 2026-12-03), no blockers; all findings fixed in the plan:
- S-TRACE-13a rows 4/5 also trigger draft / "not accepted" errors → THEN says "output contains";
  card 1.3 test style; GIVEN gives added lock entries the delta's hash.
- Branch side of the lock diff was unclear (working tree vs. D6) → `git show HEAD:…` in card 1.3;
  `trace.lock` exempt from its own path test; `core.quotepath=off`.
- S-TRACE-15a archive row lacked where the scenario lives afterwards → added; date prefix strip.
- Dangling "Q3" references → reason in `proposal.md`; questions listed below.
- Nits: header exception for card 2.3; ROADMAP skip wording in 2.2; "(not in `openspec/specs/`)"
  in R-TRACE-14; binary numstat rows; budget 115 → 130; D3 side effect on `agent/**` pushes.

decisions (planning session, reversible):
- D1 [two-way] R-TRACE-14 is ADDED, not a MODIFIED R-TRACE-10 — alternatives: extend R-TRACE-10;
  why: MODIFIED would change the hash of S-TRACE-10a–d and force their re-acceptance for no
  behaviour change.
- D2 [two-way] The summary lives in a new module `summary.py` outside the security core —
  alternatives: inside `trace.py`; why: it never decides pass/fail, so it does not need the stdlib
  rule, and `trace.py` stays small.
- D3 [two-way] CI runs the same command on pushes to `main` — alternatives: `--base` only on PRs;
  why: one command, no event branching; on `main` the diff is empty and the rule is green. Side
  effect: `--base` also enforces drafts and `> OPEN:` on `agent/**` pushes, which only matters
  before accept; the implementation branch starts after accept (card 0.1).
- D4 [two-way] `--summary` writes only to FILE, nothing to stdout — alternatives: echo it; why:
  keeps gate output terse (green = 1 line).
- D5 [two-way] No merge base → usage error (exit 2) — alternatives: treat as "no changes"; why:
  silently passing the rule on a shallow clone would hide the missing `fetch-depth: 0`.
- D6 [two-way] The plan PR rule counts committed changes only (`BASE...HEAD`) — alternatives:
  include the working tree; why: CI sees commits only, and local runs should match CI.

decisions (implementation run 2026-12-03, all two-way; for the decision review):
- D7 [two-way] Budget overrun: 842 lines instead of about 805 — chose to keep it; alternatives:
  squeeze comprehensions; why: ruff formatting splits the comprehensions over several lines, the
  logic is about the size planned, and 842 is well under the ~1,000 soft target. — confirmed
- D8 [two-way] `summary.py` reuses `trace` helpers, so `_parse_dir` became `parse_dir` and the git
  helpers (`run_git`, `merge_base`, `changed_files`, `lock_at`, `lock_changes`) are public —
  alternatives: duplicate them in `summary.py`; why: one place for git calls, no copy. — confirmed
- D9 [two-way] `--summary FILE` is relative to the current directory like `--junit`, and its
  directory must exist (no `mkdir`) — alternatives: create parents; why: CI's
  `$GITHUB_STEP_SUMMARY` always exists, and no other option creates directories. — confirmed
- D10 [two-way] An unreadable lock at the base or HEAD prints `- trace.lock: unreadable` in the
  summary — alternatives: let the summary crash; why: the summary must not change the exit code;
  `check` already reports the bad lock. — confirmed
- D11 [two-way] Card 0.1 changes no file — chose to tick it in card 1.1's commit (as D3 of
  rename-decision-review, confirmed). — confirmed

open after review (not fixed, for the human):
- `--summary` to a path whose directory does not exist raises a traceback (exit 1). Not reachable
  in CI; a usage error would change the exit code too, so it was left as is.

for later changes:
- REMOVED requirements: `accept` does not delete lock entries, and archiving a REMOVED scenario
  would leave an orphan lock entry. Needs its own change before the first REMOVED requirement.

answered by the human in the planning grill (2026-12-03):
- Q1 Skip rule (R-TRACE-14) runs whenever `--junit` is given, not only with `--base` — yes.
- Q2 Summary picks manual scenarios by lock `change_id` of the changes the PR touches, not by a
  hash diff against the base (which would miss scenarios moved to the archive) — yes.
- Q3 Drop "new tests with/without ID" from the summary and DESIGN §6 — yes.

open questions: none.
Next human steps: check the job summary of #20's CI run; approve and merge #20.
