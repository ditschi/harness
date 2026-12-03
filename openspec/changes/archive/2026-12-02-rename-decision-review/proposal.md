# Change: rename-decision-review

## Why

The human does not only start unattended runs in the evening: a run may start before work and be
reviewed in the afternoon. "Morning review" ties the review to a time of day; what matters is that
the run is done or has stopped and the PR is not yet approved. The skill `plan-readiness` already
uses "decision review" (ditschi/agent-skills#4, decided 2026-12-02); specward's accepted
`workflow` spec, DESIGN, AGENTS.md and the roadmap still say "morning review".

Second, S-FLOW-03a demands that every changed decision becomes a fix on the branch before the PR
is approved. In the 1b review, D19 was changed, but the fix needed a new accepted scenario
(S-TRACE-12b), which an implementation PR must not accept (DESIGN §5). It went to 1c instead,
which the accepted text does not allow.

## What changes

A process change: no code in `src/specward/`.

- MODIFIED `R-FLOW-03`: heading "Decision review of logged decisions"; the review happens once an
  unattended run is done or has stopped, before the run's PR is approved. S-FLOW-03a keeps its ID
  (wording only; MODIFIED keeps IDs, S-TRACE-01d/04e) and allows a follow-up in
  `openspec/ROADMAP.md` when the fix needs new accepted spec text.
- Docs drop the evening/overnight/morning framing: DESIGN §1, §4, §5; AGENTS.md; ROADMAP 2 and 4.
  "Nightly" for the scheduled mutation-testing job stays (it is a CI schedule, not the review).

## Scope boundaries

Not changed: archived changes, history lines in `docs/design/HANDOFF.md` (e.g. "Morning review:
D7–D11 confirmed"), `docs/design/kiss-review.md` (a record). The skill text in
`ditschi/agent-skills` still says every change becomes a fix commit; aligning it with the
follow-up rule is a separate PR there (card 2.1).

The skill's description keeps "morning review" and "run overnight" as trigger phrases on purpose
(people still say them).

Budget: 0 lines in `src/specward/`; about 25–30 changed doc lines, ≤ 3 in the skill.
