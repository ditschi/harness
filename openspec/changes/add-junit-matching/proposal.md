# Change: add-junit-matching

## Why

`specward check` proves that accepted spec text did not drift, but not that every accepted
scenario has a passing proof (DESIGN §1 b). The threat model (DESIGN §3) names exactly the gaps a
diff does not show: a missing test, a skipped test, a test that asserts nothing. ROADMAP 1b.

## What changes

- `specward check --junit FILE` (stdlib `xml.etree`): every spec scenario with `VERIFY: test`
  needs at least one test case carrying its ID, and all of them passed (R-TRACE-10).
- Test cases with an unknown or malformed ID fail (R-TRACE-11).
- AST check: every test function carrying an ID contains `assert` or `pytest.raises` (R-TRACE-12).
- The summary line counts verified and manual scenarios; R-TRACE-05 is reworded so the
  "verification not checked" note appears only without `--junit` (05b/05c unchanged, re-accepted).
- `just check` and CI run `specward check --junit build/junit.xml`.

## Decisions (planning session 2026-12-02, KISS pass + human answers)

1. `VERIFY: manual` scenarios are only counted in 1b. Listing the manual scenarios a PR adds or
   changes (for the human to tick) moves to 1c `--summary`, which knows the base. Listing all of
   them on every run would be noise and break "green = 1 line". DESIGN §6 and `docs/cli.md` are
   updated accordingly.
2. R-TRACE-05 is MODIFIED (accepted text would be false with `--junit`).
3. AST rule counts only `assert` and `pytest.raises` inside the test function; asserting helpers
   do not count. All 23 existing ID tests already comply.
4. Not in 1b (DESIGN §6/§9): freshness stamp (CI runs tests in the same job), example-row count,
   `--base` in CI and the plan PR rule (1c), several `--junit` files.

## Scope

New security-core module `src/specward/proof.py` (JUnit reading + AST check, stdlib only), small
changes in `trace.py` and `cli.py`. Budget: ~110 lines (544 → ~655, soft budget ~1,000).
