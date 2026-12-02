# Tasks: add-plan-readiness

Work orders for the unattended executor session. Work top to bottom; one commit per card,
conventional commits ending with the trailer `Model: <model id>`, never `Co-Authored-By`, never
`--no-verify`. Push only to `agent/add-plan-readiness` (this repo) and `agent/plan-readiness`
(`ditschi/agent-skills`). Do not edit `specs/workflow/spec.md` or `openspec/trace.lock`.

This change dogfoods its own rules: decide by reversibility (S-FLOW-02a–02c), log two-way
decisions in the handoff block below, stop early on one-way questions.

Sources to read first: `AGENTS.md`, `docs/design/DESIGN.md` §2 and §5, `proposal.md`,
`specs/workflow/spec.md` (this change), `/home/family/documents/DIY/sbx/agent-skills/skills/kiss/SKILL.md`
(style reference for the new skill).

All scenarios are `VERIFY: manual`: there are no red tests in this change. The human ticks the
scenarios in the implementation PR by reading the text that implements them (the PR body lists
which file and section covers each ID). The real test is the pilot (ROADMAP 4).

## 0. Preconditions (human, before the run)

- [x] **0.1** Human: invite `ditschi-agent` as write collaborator on `ditschi/agent-skills` and add
  a `main` ruleset there (PR required, 1 approval of the last push, no force push, no deletion;
  no required check while that repo has no CI). Executor: verify with
  `gh api repos/ditschi/agent-skills --jq .permissions.push` → `true`; if not, do cards 1.x and
  2.x except 2.1's push and PR, then stop per S-FLOW-02b.

## 1. Rules in this repo

- [ ] **1.1 Branch.** `agent/add-plan-readiness` from `origin/main` (after the plan PR is merged).
  Done: `just check` green.
- [ ] **1.2 DESIGN §5.** Replace the sentence "Unattended runs decide by reversibility … details are
  the subject of the planning change `add-plan-readiness`." with a short subsection "Unattended
  runs" covering: readiness probe before the plan PR (R-FLOW-01), the one-way list and the
  counterweight rule (R-FLOW-02, table of S-FLOW-02b), decision entry format, stop protocol
  (S-FLOW-02b, 02c), morning review (R-FLOW-03). Point to the spec for the exact wording; do not
  restate the scenarios. Budget ≤ 30 lines.
  Done: `just check` green.

## 2. Skill in `ditschi/agent-skills`

- [ ] **2.1 Skill `plan-readiness`.** In `/home/family/documents/DIY/sbx/agent-skills`, branch
  `agent/plan-readiness` from `origin/main`: `skills/plan-readiness/SKILL.md`, ~120 lines, same
  style as `skills/kiss/SKILL.md`. Generic for scenario-based specs (no specward commands except as
  an example). Three sections:
  - **Probe** (R-FLOW-01): when to run it, the subagent prompt (sketch one test per scenario,
    compute every example row with code where it involves arithmetic, check new dependencies online
    against the project's dependency rule, check each done command against card order, compare
    cards to the line estimate, return findings only, write nothing to the repo), what to do with
    findings (S-FLOW-01c).
  - **Unattended run** (R-FLOW-02): the project's one-way list if it has one, else the default list
    of S-FLOW-02b; optional counterweight subagent; decision entry format; stop protocol including
    the three-attempt rule.
  - **Morning review** (R-FLOW-03): use the `grilling` skill over the decision entries, one at a
    time, append `— confirmed` / `— changed: …`.
  Add a line for the skill to the repo's `README.md` if it lists skills. Push, open a PR as
  `ditschi-agent` (the human merges).
  Done: PR URL in the handoff block.

## 3. Wire up, archive, PR

- [ ] **3.1 AGENTS.md.** In "Workflow": one bullet "Use the `plan-readiness` skill before opening
  a plan PR, in unattended runs and for the morning review (DESIGN §5)", with the same install hint
  as the `kiss` bullet. Budget ≤ 5 lines.
  Done: `just check` green.
- [ ] **3.2 Archive.** Copy the delta to `openspec/specs/workflow/spec.md` without the
  `## ADDED Requirements` line (hash-equal, lock unchanged); `git mv` the folder to
  `openspec/changes/archive/<date>-add-plan-readiness/`.
  Done: `uv run specward check` ends with `30 spec scenarios (30 accepted), 0 in active changes`.
- [ ] **3.3 Docs.** `openspec/ROADMAP.md` §2 → done (scope as in `proposal.md`); `docs/design/HANDOFF.md`
  step 4 status. Done: `just check` green.
- [ ] **3.4 Review and PR.** Review `git diff origin/main...HEAD` (code-review skill or careful
  self-review), fix confirmed findings, then open the implementation PR. The PR body maps each
  S-FLOW ID to the file and section that implements it, links the agent-skills PR, and lists the
  decision entries for the morning review.

## Handoff

<!-- specward:handoff -->
status: planned; waiting for the human to accept (`uv run specward accept add-plan-readiness`)
and merge the plan PR
last card: none (planning only)
tests: none in this change (all scenarios `VERIFY: manual`)
lines: 0 in `src/specward/` planned; DESIGN §5 ≤ 30, AGENTS.md ≤ 5, skill ~120
gates: `uv run specward check` ok (7 drafts in this change); `--base origin/main` fails with exactly
  the 7 "draft in active change add-plan-readiness" errors until accepted (expected)

readiness probe (run by hand by the planning agent, 2026-12-02):
- Example rows: no arithmetic in this delta; S-FLOW-01b rows checked against the 1a evidence.
- Dependencies: none.
- Card order: skill (2.1) before the AGENTS.md pointer (3.1); archive (3.2) after every doc card.
- Finding, grilled: `ditschi-agent` had no push right on `ditschi/agent-skills` → human chose
  write collaborator + `main` ruleset there (card 0.1).
- Card 0.1 done (2026-12-02): push right granted (`permissions.push` = `true`); ruleset
  `main protection` active on `ditschi/agent-skills` (rules for `main`: deletion,
  non_fast_forward, pull_request with 1 approval of the last push), checked via
  `gh api repos/ditschi/agent-skills/rules/branches/main` as `ditschi-agent`.

decisions (planning session, reversible; human answered the one-way ones in the grill):
- D1 [two-way] Capability name and area — chose `workflow` / `FLOW`; alternatives:
  `plan-readiness` / `PLAN`; why: the rules cover planning, execution and review, and later
  workflow rules fit the same capability.
- D2 [two-way] The probe may run code and query package indexes — chose yes (read-only, nothing
  written to the repo); alternatives: reasoning only; why: evidence 1 (arithmetic) and 2
  (dependency age) need it.
- D3 [two-way] Stop criterion — chose three failed attempts at one done command; alternatives:
  token or time budget; why: Claude Code exposes no reliable token budget, attempts are countable.
- D4 [two-way] On a one-way stop the executor pushes but opens no PR; alternatives: draft PR;
  why: a PR signals "ready for review", the handoff block is where the question is read.
- D5 [two-way] The plan PR also updates `docs/design/HANDOFF.md` step 4 (requested by the human),
  although DESIGN §5 says a plan PR touches only `openspec/changes/<id>/**`; ROADMAP §2 is updated
  in card 3.3 instead. The plan PR rule is not enforced before 1c.
- D6 [two-way] The planning `HANDOFF.md` of this folder is deleted (folded into `proposal.md`;
  git history keeps it).

for later changes:
- 1b: `--junit` lists `VERIFY: manual` scenarios; with this change there are 7 permanent workflow
  scenarios in `openspec/specs/`. Decide in 1b whether to list only manual scenarios of changes in
  the PR.

open questions: none.
Next human steps: review the plan PR, `uv run specward accept add-plan-readiness` in a checkout of
`agent/plan-readiness`, commit `openspec/trace.lock`, approve, merge. Card 0.1 is done; the run can start.
