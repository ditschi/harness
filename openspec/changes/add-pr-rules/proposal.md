# Change: add-pr-rules

## Why

DESIGN §5 splits work into a plan PR (only `openspec/changes/<id>/**` and `trace.lock`) and an
implementation PR (never `trace.lock`). Today only the human's review enforces that split, and a
PR that accepts a scenario and implements it at once would slip through. DESIGN §6 promises a CI
summary of what a reviewer must not miss (protected paths, deleted test lines, manual scenarios,
lock changes); it does not exist yet. A skipped test carrying a delta scenario ID silently passes
`check` (R-TRACE-10 covers only spec scenarios). And the decision review of 1b (D19) changed an
unparsable test file from "silently skipped" to an error; the code does it, but no accepted
scenario says so (ROADMAP 1c).

## What changes

Capability `spec-trace`:

- MODIFIED `R-TRACE-12`: the requirement text also fails unparsable test files; S-TRACE-12a is
  copied unchanged (re-accepted because the requirement hash changes), ADDED S-TRACE-12b. The code
  exists; card 1.1 only renames the test.
- ADDED `R-TRACE-13` plan PR rule under `--base`: a PR that changes `trace.lock` touches only
  `openspec/changes/`, and each lock change belongs to a change folder the PR touches.
- ADDED `R-TRACE-14`: a skipped test case carrying the ID of a scenario that exists only in an
  active delta fails (with `--junit`).
- ADDED `R-TRACE-15` `--summary FILE` (needs `--base`): appends markdown with four lines —
  protected paths, existing test files with deleted lines, manual scenarios of the touched
  changes, lock changes. Warnings only.
- CI runs `specward check --base origin/main --junit build/junit.xml --summary
  "$GITHUB_STEP_SUMMARY"` with full history, on PRs and on pushes to `main`.

## Scope boundaries

Not in this change: "new tests with/without ID" from DESIGN §6 (dropped: R-TRACE-10/11 already
cover ID tests, and telling tests without ID apart needs file classification for little value);
REMOVED requirements (pre-existing gap: `accept` does not delete lock entries; listed in "for
later changes" in `tasks.md`); `--base` in `just check` (local runs stay as they are).

Code: R-TRACE-13 in `trace.py` (security core, stdlib + `git`); R-TRACE-14 in `proof.py`;
R-TRACE-15 in a new module `summary.py` outside the security core (it never decides pass/fail).

Budget: about 130 lines in `src/specward/` (676 → about 805, under the ~1,000 soft target).
