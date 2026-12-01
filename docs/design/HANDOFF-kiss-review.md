# Handoff: KISS review of the harness design

Written 2026-12-01. Input for a **review and planning session only** — no implementation.
Conversation in German, repo in English (AGENTS.md).

## Goal

Set the harness up so that the harness itself **and every project built with it stay simple**.
The human feels the build started slightly too early and that `docs/design/FINAL.md` (v6, 1,158
lines, plus EFFICIENCY.md 403 lines) overshoots. Agents tend to overdo things; there is often a
simpler way to reach the same outcome. Find those simplifications before more code is written.

## Tasks for this session

1. **Find KISS skills.** Start with https://www.skills.sh/jordancoin/codingskills/kiss, then look for
   alternatives (skills.sh, Anthropic/community skill collections, e.g. the collection `grill-me` comes
   from). Compare them briefly and recommend the most promising one. Read every skill before
   recommending or installing it; install nothing without asking.
2. **Combine KISS with grill-me.** Propose how a planning/grilling session applies KISS by default
   (e.g. every grill question also asks "what is the simplest thing that reaches this goal?",
   or a KISS pass after grilling). Output: a concrete proposal, not yet a skill.
3. **Independent simplification review with three agents** (the human explicitly asked for this).
   Give each agent the same goal statement (§ "Goal of the harness" below) and FINAL.md, but a
   different lens, e.g.:
   - A: *Minimal viable harness* — which parts are needed to reach the goal for one solo developer?
   - B: *Existing tools first* — what do git, GitHub (rulesets, required checks, PR reviews), OpenSpec,
     pytest, pre-commit, just already do, so the harness need not?
   - C: *Threat model check* — which protections defend against realistic agent mistakes, which only
     against unlikely attacks?
   Each agent returns: keep / simplify / drop per FINAL feature, with reason and what replaces it.
   Then **consolidate**: list the simplifications at least two agents agree on, the disputed ones,
   and the impact on the roadmap. Grill the human on the disputed ones.
4. **Decide with the human** and write the result: a short simplified target design (replace or
   heavily cut FINAL — the human decides which), an updated `openspec/ROADMAP.md`, and the list of
   changes to already-built code.

## Goal of the harness (what must still be reached after simplifying)

Spec-driven work with AI coding agents for a solo developer: the human plans and accepts specs,
agents implement unattended, and the human can trust that (a) accepted spec text was not changed
silently, (b) every accepted scenario has a passing proof, (c) agents cannot weaken that by editing
tests, specs or gates, (d) the result is reviewable in the morning. Works for software, later also
firmware and homelab projects.

## Questions the human already raised (must be answered)

- **`harness merge`, `harness push`, signatures:** are they really needed, or a wrapper around git?
  The repo already has GitHub rulesets (main only via PR, no bypass, tags owner-only; agents push only
  `agent/*`). What do required CI checks + PR review already cover?
- **CLI surface:** correct and reduce it to what is really needed. FINAL scatters ~15 commands
  (`trace check/accept`, `accept`, `lock-tests`, `push`, `run-check`, `examples`, `merge`, `setup`,
  `setup-machine`, `sync`, `doctor`, `hook`, `migrate`, `usage`) plus ~11 `just` recipes, with
  duplicates (`just prove` vs `harness run-check`, `spec_trace <change>` vs `harness trace check`).
  Produce one short CLI reference (`docs/cli.md`) for the reduced set.
- **Subcommand name:** `trace` means traceability (spec ↔ acceptance ↔ test), not tracer bullet.
  Candidate rename: `harness spec check` + top-level `harness accept`.
- **`art:` front matter:** our own invention from the German FINAL (not OpenSpec); German word for
  "kind" — in English it reads as "art". Rename (e.g. `kind: mini|normal|critical`) or drop entirely?
  FINAL is also inconsistent about where it lives (spec front matter §3.2 vs `tasks.md` §2).
- **VERIFY values:** seven methods (`test/example|property|approval|contract`, `analysis`,
  `inspection`, `demo`). Keep `test/x` (not `test::x`), flatten, or reduce the set?
- **"Red tests first":** writing all tests up front is horizontal slicing; decided: readiness probe in
  planning, red acceptance tests per card during execution (see the plan-readiness handoff).

## State of the repo (do not lose)

- `main`: scaffold + plan for `add-spec-trace-core`.
- `agent/add-spec-trace-core`: change 1a fully implemented (94 tests, 502 lines, budget accepted,
  eight gap decisions confirmed, S-TRACE-08a corrected to "… 22 more"). **Not accepted, not merged** —
  the human paused acceptance until this review. Its `tasks.md` handoff block lists all deviations.
  Expect it to survive mostly; adapt names (`trace`, `art`) if the review decides so.
- `agent/plan-readiness`: roadmap entry + `openspec/changes/add-plan-readiness/HANDOFF.md`
  (readiness probe, `plan check`, reversibility rule for unattended runs, decision log, skill wrapper).
  Its planning session should run **after** this review and be simplified by it too.
- Human's rule for unattended runs: reversible decisions → continue, log decision + alternatives +
  reasons, grill review next morning; one-way decisions → stop early.

## Constraints

- Do not edit accepted spec text, `openspec/trace.lock` or locked tests (AGENTS.md). Nothing is
  accepted yet, but changes to the 1a delta go through the human.
- Commit and push only on `agent/*`; no PR; trailer `Model: <model-id>`, never `Co-Authored-By`.
- Planning and execution stay in separate sessions: end with a handoff, do not start building.
