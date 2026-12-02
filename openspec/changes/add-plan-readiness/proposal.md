# Change: add-plan-readiness

## Why

The human wants to start an agent in the evening on a plan they consider final and find a finished
result in the morning. In `add-spec-trace-core` the plan had been grilled, yet the executor stopped
twice and took eight decisions on its own. Evidence (archived `tasks.md` handoff block of 1a):
a wrong number in an example (S-TRACE-08a: 21 vs. 22), a dependency that failed the age rule only
at execution time (`tomli-w`), done-checks of cards 2.1–2.4 that could pass only after card 2.6,
eight gap decisions taken silently, 502 lines against a planned 450.

## What changes

A process change: no code in `src/specward/`.

- **Readiness probe** before the plan PR: one subagent sketches a test per scenario, works every
  example through (running code where arithmetic is involved), checks new dependencies against
  DESIGN §2 and card order against done commands; only questions survive, sketches are thrown away.
- **Unattended runs decide by reversibility**: two-way questions → best guess, logged as a
  decision entry in the `tasks.md` handoff block; one-way questions (default list in the delta
  spec) → finish independent cards, commit, write the handoff, stop. A done-check that still fails
  after three attempts also stops the run.
- **Morning review**: the human is grilled over the logged decisions (existing `grilling` skill).
- Where it lives: the rules in DESIGN §5 and AGENTS.md; a generic skill `plan-readiness` in
  `ditschi/agent-skills` that runs the probe and carries the procedures, so the pilot project can
  reuse it.

## Decisions (planning session 2026-12-02, KISS pass + human answers)

1. No `specward plan check`: none of the five evidence items would have been caught by a static
   rule (OPEN lines already fail `check --base`; dependency age needs the network, which the
   security core must not use; card order and arithmetic are semantic). Add a CLI rule only when a
   deterministic rule was violated in practice (DESIGN §2).
2. Skill in `ditschi/agent-skills`, not in this repo (kiss-review §6).
3. Spec delta with `VERIFY: manual` scenarios (capability `workflow`), so the rules become
   accepted, hashed text an agent cannot weaken silently.
4. One-way list as in S-FLOW-02b; no per-card reversibility marks (a plan may name extra one-way
   questions).
5. Decision log lives in the `tasks.md` handoff block, not a separate file.
6. Panel of three dropped to one optional counterweight subagent; disagreement counts as one-way.
7. No token/time budget; the stop criterion is S-FLOW-02b/02c.
8. No `specward decisions list` and no own morning-review skill: the `grilling` skill over the
   handoff block is enough.

## Scope boundaries

Not in this change: any CLI command or check rule, hooks (DESIGN §9), templates. How 1b lists
`VERIFY: manual` scenarios per PR is decided when 1b is planned.

Budget: 0 lines in `src/specward/`; DESIGN §5 + AGENTS.md ~40 lines; skill ~120 lines.
