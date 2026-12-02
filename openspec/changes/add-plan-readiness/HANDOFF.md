# Handoff: planning session for `add-plan-readiness`

Written 2026-12-01 at the end of the execution session for `add-spec-trace-core`.
This is input for a **planning (grill-me) session only**. Do not implement anything in that session.

Start the session in `/home/family/documents/DIY/sbx/harness` with:
`Read openspec/changes/add-plan-readiness/HANDOFF.md and plan the change with grill-me.`
Conversation in German, repo in English (AGENTS.md).

## Problem

The human wants to start an agent session in the evening on a plan they consider final and find a
finished result in the morning. In `add-spec-trace-core` the spec had gone through grill-me, yet the
executor still had to stop twice for questions and took eight decisions the spec did not cover.
The goal is to make sure the human-in-the-loop phase is really finished before an unattended run,
and to define what an unattended run does when a question comes up anyway.

## Evidence from `add-spec-trace-core` (see its `tasks.md` handoff block)

1. **Wrong example in the spec:** S-TRACE-08a said "… 21 more", the arithmetic gives 22. Spec and
   red test were both wrong; nobody computed the example during planning.
2. **Dependency rule checked too late:** the plan named `tomli-w`; at execution time it failed the
   ADR 0001 "release ≤ 12 months" rule. The human had to decide mid-run.
3. **Card order:** the done-checks of cards 2.1–2.4 could only pass after the CLI wiring of 2.6.
4. **Eight gap decisions** the spec left open (duplicate IDs across changes, scenarios outside delta
   sections, warning output when green, …). Reasonable, but taken silently by the executor.
5. **Budget:** 502 lines against a planned 450; the estimate was not checked during planning.

## Decisions already taken by the human (do not renegotiate)

- **No red tests during planning.** Writing all tests up front is horizontal slicing: tests against
  imagined behavior. Instead a **readiness probe**: during planning an agent sketches a test for every
  scenario and computes the examples; the sketches are discarded, only questions and contradictions
  are kept and grilled. (The red acceptance tests are still written during execution — ATDD stays core,
  FINAL §8, row "Executable Specs / ATDD"; unit TDD stays optional.)
- The **readiness probe** ("question probe") is wanted.
- A **skill** to run specward from inside the AI is wanted, e.g. for plan check.
- **Unattended sessions decide by reversibility:**
  - *Two-way decision* (cheap to change later, and does not force large rework of dependent cards):
    continue on a best guess. Where unclear, ask three independent agents and take the best guess from
    their opinions. Log every such decision: the question, the chosen solution, the alternatives
    considered, the reasons. Next day the human reviews the log in a new grill-me session and gets
    each decision explained before confirming or changing it.
  - *One-way decision* (fundamental, expensive to change later): do not continue — stop before a large
    amount of tokens is burned.
  - Plain "decision authority" is not enough when the open card blocks other cards.

## Proposals from the execution session (open for grilling)

- **`specward plan check`** (static, CLI, deterministic) — candidate checks:
  no `> OPEN:` left; every card has a done command; a card's done command depends only on cards up to
  and including itself; new dependencies listed with version, release date, license and pass ADR 0001;
  line estimate present; every card or decision point marked for reversibility; decision log section
  present.
- **Default list of one-way decisions** so it is not re-judged each time: on-disk formats
  (e.g. `trace.lock`), public CLI interface, security core, accepted spec text, locked tests,
  architecture across module boundaries. **Blast radius counts:** a small decision that many later
  cards build on is one-way.
- **Panel of three:** use different roles or models, otherwise they share blind spots.
  Disagreement is a signal that it is a real design question → lean towards stop.
- **On a one-way stop:** finish the cards that do not depend on the question, commit, write the handoff
  with the question and prepared options, then stop.
- **Red tests per card** instead of all in card 0.1 (changes the AGENTS.md workflow line
  "Write the failing tests first and commit them separately").
- **Skill/plugin wrapper:** thin. The CLI stays the source of truth (gates run in CI); skills only drive
  it: `/plan-check` (runs `specward plan check` + the readiness probe), `/execute` (cards, decision log,
  handoff), `/review-decisions` (morning grill over the log). Later bundle with the hooks of #4 as a
  plugin. Overlaps with roadmap #4 and #5.

## Questions to grill

1. Roadmap position: before 1b, after 1c, or split (static `plan check` now, skills with #5)?
2. Where does the decision log live — the `tasks.md` handoff block, or a separate
   `openspec/changes/<id>/decisions.md`? Format per entry?
3. How is reversibility marked — per card, per decision, or both? Who marks it: planner, probe, executor?
4. Which `plan check` rules are enforceable statically, which stay advisory in a skill?
5. Panel of three: which models/roles, cost cap, how is disagreement measured, when is it skipped?
6. Token/time budget and the exact stop criterion for an unattended session.
7. Locked tests (FINAL 4b, roadmap #2) vs. a test that contradicts the spec at night: always stop
   (one-way by definition), or log and continue when the fix is local?
8. How does the probe run: subagents from the skill, a separate session, or a CLI command that only
   prepares prompts? Does it compute examples by actually running code?
9. Does the morning review need CLI support (e.g. `specward decisions list`) or is it skill-only?
10. CLI budget: FINAL §7 caps `src/specward/` at < 1,500 lines; 1a already uses ~500.

## Inputs

- `openspec/changes/add-spec-trace-core/tasks.md` (handoff block, deviations, gap decisions) —
  on branch `agent/add-spec-trace-core` until merged.
- `docs/design/FINAL.md` §2.5 (handoff block), §8 (pattern catalog, ATDD row), §9 (build list, items #4, #5, #9, #19–#24).
- `docs/design/EFFICIENCY.md`, `openspec/project.md`, `AGENTS.md`, `openspec/ROADMAP.md`.

## Expected output of the planning session

- `proposal.md`, delta spec(s) with scenario IDs and one `VERIFY` line each, `tasks.md` with cards,
  done commands and an empty handoff block — in this folder.
- Update the roadmap entry with the decided position and scope.
- Dogfooding: before handing over to execution, run the readiness probe by hand (a subagent sketches a
  test per scenario and computes the examples), grill what it finds, then delete this `HANDOFF.md`
  or mark it superseded.
