# Delta: workflow (rename-decision-review)

Terms as in `openspec/specs/workflow/spec.md`.

## MODIFIED Requirements

### Requirement: R-FLOW-03 Decision review of logged decisions
WHEN an unattended run is done or has stopped, the agent SHALL walk the human through every
decision entry in the handoff block before the run's PR is approved.

#### Scenario: [S-FLOW-03a] Each decision is explained, then confirmed or changed
- **GIVEN** a handoff block with decision entries
- **WHEN** the human starts the decision review
- **THEN** the agent grills the human on one entry at a time, explaining question, choice and alternatives
- **AND** appends ` — confirmed` or ` — changed: <what>` to each entry
- **AND** every change becomes a fix on the branch before the PR is approved, or, when the fix needs new accepted spec text, a follow-up recorded in `openspec/ROADMAP.md` that the entry names
- **VERIFY**: manual
