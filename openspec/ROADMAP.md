# Roadmap

Build order follows FINAL §9 ("MVP = Lite"). Numbers (#1, #2, …) refer to FINAL §9.
Only the next change is planned in full; later items are bullet points until they are next.

## #1 `spec_trace` — split into three changes

### 1a `add-spec-trace-core` — planned
Port of the Z prototype into `src/harness/`: line-based spec parser, `trace.lock`
`{text_hash, change_id}`, `harness trace check` (branch / `--main` / `--strict`), interim unsigned
`harness trace accept`, attack fixtures as tests. See `changes/add-spec-trace-core/`.
After 1a, `just check` and CI run `harness trace check` on this repo.

### 1b `add-junit-matching`
- Read JUnit XML (`xml.etree.ElementTree`, stdlib) produced by the pack's test runner.
- A scenario counts as **verified** only if test cases with its ID in the name are in the report
  and all of them `passed` (skipped / error / failure / missing = no proof).
- Parametrized tests: number of cases for an ID must equal the number of rows in the scenario's
  example table (`test/example`).
- Test case with an unknown or malformed scenario ID → FAIL.
- Fresh report only: `check` accepts a report only if it carries the current tree hash; merge/CI
  delete old reports and run the tests themselves in a fresh temp directory (FINAL §3.4).
- `check --main` then fails every spec scenario that is not accepted **and** verified.
- `test/approval`: additionally require `tests/approvals/S-….approved.*`.

### 1c `add-change-mode`
- `harness trace check <change-id>`: enforce ADDED/MODIFIED scenarios of one change; report legacy
  scenarios without tests only as info (migration aid, FINAL §3.4, §10).
- `harness run-check <ID> -- <cmd>`: run a command, record exit code and output as a JUnit test
  case for `analysis` scenarios (FINAL §3.3).
- Evidence check for `inspection`/`demo`: `evidence/S-….md` with current spec hash and `rev:`.
- `harness examples`: export every example table to `build/examples/S-….json`; Python loader
  `examples("S-…")` for parametrized tests.

## Plan readiness — `add-plan-readiness` (new, not in FINAL §9; position to be confirmed)
Goal: a change that leaves the human-in-the-loop planning phase can run unattended (e.g. overnight)
without blocking questions, or stops early and cheaply. Lessons from 1a: a wrong number in an
accepted scenario (08a), eight gap decisions taken by the executor, card done-checks that only
passed after later cards, a dependency that failed the ADR 0001 age rule at execution time.
- **Readiness probe** in the planning phase: an agent sketches a test per scenario and works the
  examples through; the sketches are thrown away, only questions and contradictions remain.
  Replaces "write all red tests during planning" (horizontal slicing, tests against imagined behavior).
- **`harness plan check`**: static readiness gate (no `> OPEN:`, every card has a done command that
  only depends on earlier cards, new dependencies listed and ADR-compliant, reversibility marked).
- **Reversibility rule** for unattended sessions: two-way decisions → continue on a best guess
  (optionally a panel of three independent agents), log decision, alternatives and reasons for a
  grill-me review next morning; one-way decisions (on-disk formats, public CLI, security core,
  accepted spec text, cross-module architecture, large blast radius) → stop early.
- **Decision log** per change and a morning `review-decisions` grill session.
- Red acceptance tests per card instead of all in card 0.1.
- Thin skill/plugin wrapper (`/plan-check`, `/execute`, `/review-decisions`); the CLI stays the
  source of truth, skills only drive it. Overlaps with #4 and #5.
See `changes/add-plan-readiness/HANDOFF.md` (planning session input; change not yet planned).

## Later (FINAL §9, unchanged order)
- **#2** `accept`, `lock-tests` with SSH signatures (`ssh-keygen -Y sign/verify`), approval
  records with sequence number + predecessor hash, protected-path check, `push`. Replaces the
  interim unsigned `harness trace accept` from 1a.
- **#3b** `harness setup --repo` (ruleset, deploy key, workflow permissions), `harness merge`,
  agent commit signing + `prepare-commit-msg` trailers (`Model:`, `Agent-Session:`, `Agent-Tool:`,
  `Change:` — never `Co-Authored-By`).
- **#3** `harness setup`, `sync`, `doctor`.
- **#4** `harness hook` (PreToolUse guard, Stop stamp, SessionStart).
- **#5** skills `spec` and `change`. Template: GuardedSleep `origin/main`
  (`.claude/skills/example-mapping`, `.claude/skills/atdd` incl. evals,
  `openspec/schemas/spec-by-example/templates/example-map.md`), rewritten to the ID + `VERIFY`
  format. `scripts/lib/spec-check.mjs` there is only an idea source for fixtures (no code reuse).
- **#6** minimal Copier template + one Python pack (JUnit, ID pattern, `examples` loader).
- Efficiency items #19–#24 (FINAL §9, EFFICIENCY.md §7).

## Pilot
`paperless-deadlines` (separate repo) runs in parallel from the start; every CLI feature is
finished against it.
