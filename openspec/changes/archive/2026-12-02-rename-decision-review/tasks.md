# Tasks: rename-decision-review

Work orders for the executor session (may run unattended). Work top to bottom; one commit per card,
conventional commits ending with the trailer `Model: <model id>`, never `Co-Authored-By`, never
`--no-verify`. Push only to `agent/rename-decision-review` (this repo) and
`agent/decision-review-follow-up` (`ditschi/agent-skills`). Do not edit `specs/workflow/spec.md`
of this change, accepted spec text or `openspec/trace.lock`.

Unattended rules: DESIGN §5 "Unattended runs" (two-way → best guess + decision entry; one-way or a
done command failing three times → finish independent cards, push, stop without a PR).

Sources to read first: `AGENTS.md`, `docs/design/DESIGN.md` §1, §4, §5, `proposal.md`,
`specs/workflow/spec.md` (this change), `openspec/specs/workflow/spec.md`.

The only scenario is `VERIFY: manual`: no red tests. The human ticks S-FLOW-03a in the
implementation PR by reading the text that implements it (the PR body names file and section).

Wording rule for every card: name the review "decision review" and tie it to "the run is done or
has stopped, before the PR is approved"; no evening/overnight/morning framing. Leave "nightly" for
the mutation-testing CI schedule.

## 0. Setup

- [x] **0.1 Branch.** `agent/rename-decision-review` from `origin/main` (after this plan PR is
  merged). Done: `just check` green.

## 1. Docs in this repo

- [x] **1.1 DESIGN.** `docs/design/DESIGN.md`:
  - §1: "agents implement unattended (often overnight)" → without the time of day; "(d) the result
    is reviewable in the morning" → reviewable when the human comes back to it.
  - §4 table: "(CI is done by morning)" → "(CI is done before the review)".
  - §5 step 3 "**Morning.**" → "**Review.**"; "Unattended runs" intro: drop "in the evening" /
    "in the morning" (the human starts an executor on an accepted plan and reviews once the run is
    done or has stopped); bullet "**Morning review** (R-FLOW-03)" → "**Decision review**
    (R-FLOW-03)", and add the follow-up rule of S-FLOW-03a in one clause.
  Done: `grep -niE "morning|evening|overnight" docs/design/DESIGN.md` prints nothing; `just check`
  green.
- [x] **1.2 AGENTS.md and ROADMAP.** AGENTS.md "Workflow" bullet: "morning" → "decision" at the
  end of line 17 ("review" stays on line 18). `openspec/ROADMAP.md` §2: "morning review" →
  "decision review"; §4 Pilot:
  "overnight implementation → morning review" → "unattended implementation → decision review".
  Done: `grep -niE "morning|evening|overnight" AGENTS.md openspec/ROADMAP.md` prints nothing;
  `just check` green.

## 2. Skill in `ditschi/agent-skills`

- [x] **2.1 Follow-up rule in the skill.** Preconditions: read/write access to
  `/home/family/documents/DIY/sbx/agent-skills` (outside this worktree) and push access for
  `ditschi-agent` to `ditschi/agent-skills` (granted in add-plan-readiness card 0.1; check with
  `gh api repos/ditschi/agent-skills --jq .permissions.push` → `true`, else skip this card's push
  and PR and log it as a decision). `~/.claude/skills/plan-readiness` is a symlink into that
  clone, so never switch its branch: `git -C /home/family/documents/DIY/sbx/agent-skills worktree
  add <scratchpad>/agent-skills -b agent/decision-review-follow-up origin/main`, work there: in
  `skills/plan-readiness/SKILL.md` §3, change "Every `changed` entry becomes a fix commit on the
  branch … before the PR is approved" so that a fix needing new accepted spec text becomes a
  follow-up in the project's roadmap, named in the entry (generic wording; specward only as the
  example). ≤ 3 changed lines. Push, open a PR as `ditschi-agent` (the human merges).
  Done: PR URL in the handoff block.

## 3. Archive, handoff, PR

- [x] **3.1 Archive.** In `openspec/specs/workflow/spec.md`, replace R-FLOW-03 (heading,
  requirement text, S-FLOW-03a) with the MODIFIED version from this change's delta, hash-equal;
  `git mv` the folder to `openspec/changes/archive/<date>-rename-decision-review/`.
  Done: `uv run specward check` ends with `0 in active changes (0 accepted)` and reports every spec
  scenario accepted; `trace.lock` unchanged by this card; `grep -rni morning openspec/specs/`
  prints nothing.
- [x] **3.2 HANDOFF.** `docs/design/HANDOFF.md` "Next steps": add a step for this change
  (renamed, archived, waiting for merge) and keep history lines as they are.
  Done: `just check` green.
- [x] **3.3 Review and PR.** Review `git diff origin/main...HEAD` (code-review skill or careful
  self-review), fix confirmed findings, open the implementation PR. The body names file and section
  for S-FLOW-03a, links the agent-skills PR, and lists the decision entries for the decision review.

## Handoff

<!-- specward:handoff -->
status: implemented in one run (2026-12-02, branch `agent/rename-decision-review`), no stop;
  archived; implementation PR #17 open; decision review 2026-12-03: D3–D6 confirmed, no fixes
last card: 3.3 (review: no findings; implementation PR)
tests: none in this change (`VERIFY: manual`)
lines: 0 in `src/specward/`; docs +27/−21 outside this folder, skill 1 line
gates: `just check` green after each card
skill PR: https://github.com/ditschi/agent-skills/pull/5 (open for the human to merge)

readiness probe (subagent, 2026-12-02), all findings fixed in the plan:
- Card 3.1 done grep lacked `-r` (checked nothing) → `grep -rni morning openspec/specs/`.
- Card 2.1 runs in a repo outside the worktree; the live skill is a symlink into that clone →
  preconditions line, `git worktree add` instead of switching branches.
- Skill and spec disagree until the agent-skills PR is merged → merge order in "Next human steps".
- AGENTS.md wording wraps over lines 17/18 → card 1.2 names the word on line 17.
- Line estimate ~15 too low → ~25–30 in `proposal.md`.
- No example rows, no dependencies, human steps only before card 0.1 and after the merge.

decisions (planning session, reversible):
- D1 [two-way] S-FLOW-03a keeps its ID — chose MODIFIED with the same ID; alternatives: REMOVED
  03a + ADDED 03b; why: MODIFIED keeps IDs (S-TRACE-01d row "spec + change MODIFIED: ok",
  S-TRACE-04e; precedent R-TRACE-05 in 1b), and the scenario's behaviour stays the same apart from
  the follow-up branch.
- D2 [two-way] The plan PR does not touch `docs/design/HANDOFF.md`; card 3.2 does — alternatives:
  update it in the plan PR as in add-plan-readiness D5; why: DESIGN §5 says a plan PR touches only
  `openspec/changes/<id>/**` and `trace.lock`.

decisions (implementation run 2026-12-02, all two-way; for the decision review):
- D3 [two-way] Card 0.1 changes no file — chose to tick it in card 1.1's commit; alternatives: an
  empty commit; why: as D7 of add-plan-readiness (confirmed). — confirmed
- D4 [two-way] DESIGN §1 wording — chose "agents implement unattended while the human is away"
  and "(d) the result is reviewable when the human comes back to it"; alternatives: drop the
  clause; why: keeps the point that nobody watches the run, without a time of day. — confirmed
- D5 [two-way] DESIGN §5 step 3 heading — chose "**Review.**"; alternatives: "**Approve.**";
  why: the step is reading CI summary and diff before approving. — confirmed
- D6 [two-way] HANDOFF step 6 still said "next: approve and merge #15" although #15 is merged —
  chose to mark it done while adding step 7; alternatives: add step 7 only; why: the file is the
  cross-session pointer, a stale step misleads the next session. — confirmed

answered by the human in the planning grill (2026-12-02):
- Q1 S-FLOW-03a allows a follow-up in `openspec/ROADMAP.md` when the fix needs new accepted spec
  text (case D19 of 1b) — yes.
- Q2 The skill is aligned in this change (card 2.1), not in a later mini PR — yes.

open questions: none.
Next human steps: tick S-FLOW-03a in the implementation PR; merge
ditschi/agent-skills#5, then approve and merge the implementation PR.
