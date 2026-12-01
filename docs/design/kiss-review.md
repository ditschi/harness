# KISS review record — 2026-12-01

> Note (2026-12-02): the CLI was renamed `harness` → `specward` after this review; the record
> keeps the old name.

Review and planning session on branch `agent/kiss-review` (handoff of the same date, now removed;
see git history). Outcome: [DESIGN.md](DESIGN.md), [../cli.md](../cli.md),
[`openspec/ROADMAP.md`](../../openspec/ROADMAP.md). FINAL v6, OVERVIEW and EFFICIENCY moved to
[archive/](archive/).

## 1. KISS skills

All candidates were read in full; nothing was installed.

| Skill | Adoption | Scope | Verdict |
|---|---|---|---|
| [jordancoin/codingskills `kiss`](https://www.skills.sh/jordancoin/codingskills/kiss) (+ `yagni`) | 16★, MIT | code readability | code only |
| florianbuetow `kiss` | 22★, MIT | scored code audit | code only |
| ElliotJLT `keep-it-simple` | 62★, MIT | YAGNI, rule of three | code abstractions only |
| Yeachan-Heo/oh-my-claudecode `minimal-code-discipline` | 41k★, MIT | existence first, dependency ladder, shortest diff | best for code |
| DecisionNerd `kiss` | 0★, MIT | goals, processes, plans: earned / accidental / wrong-shaped | best for plans; heavy "operating contract" |
| Robot-Inventor `simple-engineering` | 3★ | alternatives before building | thin |
| tizee `kiss` | no license | minimal | excluded |

Decision: write an own `kiss` skill for plans **and** code in a separate repo `ditschi/agent-skills`
(DecisionNerd's verdicts + minimal-code-discipline's existence-first and dependency ladder,
without the operating contract). Built in a separate session; GitHub repo creation needs the
human's yes.

## 2. KISS + grill-me

- Before grilling: a KISS pass over the design tree; accidental branches are not grilled.
- During grilling: every question shows a "simplest option" line next to the recommended answer.
  The recommendation is the most probably correct decision after weighing keep-arguments; when it
  deviates from the simplest option it says why. Simplicity rule: DESIGN §2.
- Soft budgets (lines, commands, concepts) are set up front; exceeding them needs a question.
- Big reviews only: one counterweight reviewer argues for keeping.

## 3. Four independent reviews

Lenses: A minimal viable harness, B existing tools first, C realistic threat model, D earned
complexity (counterweight, added at the human's request).

**All four agree:** drop the signature stack (signed accept/lock-tests, approval records,
`merge`, `push`, agent signing, trailer hook), setup/sync/doctor/migrate/usage/hook commands,
Copier/packs/tiers, reviewer subagents, model routing, privacy lane, `art:`, run-check/examples/
evidence; VERIFY → `test`/`manual`; red tests per card; keep IDs, parser, JUnit matching, handoff
block.

**Disputed, decided:**

| Point | A | B | C | D | Decision |
|---|---|---|---|---|---|
| `trace.lock` | keep | delete, compare to `main` | keep | keep (offline, stale worktrees, visible diff) | keep, unsigned |
| Check modes | one | `--base` | branch + main | one + `--base` | default + `--base REF` |
| Locked-test hashes | defer | diff flag | add | defer, diff flag | defer; summary flags deleted lines in existing tests |
| CODEOWNERS | yes | visibility only | optional | drop | drop (solo owner cannot self-approve) |
| Mutation | drop | defer | drop | AST check + optional mutmut | AST check in gate; mutmut for harness, opt-in for projects |
| Secret scanning | gitleaks in CI | push protection + pre-commit | push protection | push protection | push protection **and** gitleaks (pre-commit + CI) |

**Found during consolidation:** the `main` ruleset requires 0 approvals and no status check, and
agent sessions use the human's `gh` token (scope `repo`) and SSH key; no deploy key exists. An
agent could merge its own PR and create tags. Every simplification rests on "only the human
merges", so this is fixed first (ROADMAP §0, DESIGN §4).

D also found: acceptance must be two-step (plan PR, then implementation PR) — enforced by the plan
PR rule (DESIGN §5–6); `just check` must work offline; the base-compare must be ID-keyed.

## 4. Decisions (grill rounds, all answered "yes" to the recommendation unless noted)

| # | Decision |
|---|---|
| Q1 | Replace FINAL with a short DESIGN.md; archive FINAL/OVERVIEW/EFFICIENCY. |
| Q2a | Machine account `ditschi-agent` (write role) instead of deploy key + restricted token. |
| Q2b | Ruleset `main`: 1 approval, last-push approval, required check `check`, admin bypass PR-only. Set up by the human or an ops session. |
| Q2c | Agent identity via `env` in `~/.claude/settings.json` + deny rules; separate OS user deferred. |
| Q2d | Private repos: soft protection, documented; no GitHub Pro for now. |
| Q3 | Keep `trace.lock`, unsigned. |
| Q4 | Two-step acceptance; implementation PRs must not touch `trace.lock`. |
| Q5 | CLI: `harness check [--base REF]`, `harness accept <change-id>`; no `trace`/`spec` namespace; archive via `git mv`/OpenSpec. |
| Q6 | VERIFY `test` / `manual`; manual scenarios listed in CI. |
| Q7 | Drop `art:`. |
| Q8 | AST "has assertion" check in the gate (1b). |
| Q8b | mutmut for the harness (nightly/manual, report-only first); opt-in for projects. |
| Q9 | Red tests per card, separate `test:` commit. |
| Q10 | CI summary of protected paths etc. (warnings); hand-written `.claude/settings.json` deny list; no CODEOWNERS. |
| Q11 | Push protection (already on) **plus gitleaks** (human added: "gitleaks wollen wir"). |
| Q12 | `ci.yml` runs from the PR head: documented residual risk. |
| Q13 | Own skill repo `ditschi/agent-skills`, separate session (started). |
| Q14 | Adapt 1a before acceptance (§5). |
| Rule | Simplicity rule as in DESIGN §2. |

## 5. Changes to existing code — branch `agent/add-spec-trace-core` (1a)

Nothing is accepted yet, so this is the cheapest moment. Spec delta edits need the human's
go-ahead (AGENTS.md); an execution session does them after the human confirms this list.

**CLI (`cli.py`)**
- `harness trace check [--main|--strict]` → `harness check [--base REF]`. Default = old branch
  mode. `--base REF` = old main + strict semantics (all scenarios accepted, `> OPEN:` fails);
  validate REF with `git rev-parse --verify`. The lock-diff rule follows in 1c.
- `harness trace accept` → `harness accept`; drop "interim" from help, docs and spec titles.
  Keep the TTY guard and confirmation (cheap speed bump; the real guard is the plan PR rule).

**Spec delta (`specs/spec-trace/spec.md`)**
- R-TRACE-04/05/06: merge into "default check" and "`--base` check"; re-word 04d (warn by
  default), 05a + 06a + 06b (fail with `--base`). Scenario IDs are never reused — removed
  scenarios keep their IDs retired.
- R-TRACE-09 title "Interim human acceptance" → "Human acceptance".
- S-TRACE-01c and the VERIFY regex: values `test` and `manual` only; `test/example` etc. become
  invalid. All 24 scenarios' VERIFY lines: `test/example`/`test/property` → `test`.
- S-TRACE-01f example table: replace `art: normal` with a neutral key (e.g. `owner: human`).
- Command names in every WHEN line: `harness trace check` → `harness check`.

**Code**
- `spec.py`: `VERIFY_RE` → `(test|manual)`.
- `trace.py`: mode enum → `base: str | None`; rename module to `check.py` (optional, keeps
  imports clear). Expect a net reduction.
- `justfile`: recipe `trace` → part of `check` (`uv run harness check`).
- Tests: rename `test_trace_check.py`/`test_trace_accept.py` → `test_check.py`/`test_accept.py`;
  adjust mode tests; the dependency-rule test follows the module rename.
- `proposal.md`/`tasks.md` of the change: drop `art: normal` front matter, update decision 4
  (VERIFY), budget reference (DESIGN §8 soft ~1,000 lines), references FINAL → DESIGN.
- Card order for the rework: red tests first (rename + new VERIFY values), then code.

## 6. Changes to `agent/plan-readiness`

The handoff (`openspec/changes/add-plan-readiness/HANDOFF.md`) stays the input; its planning
session applies the KISS skill and these decisions:
- **Red tests per card** is already decided (Q9) — remove it from "open for grilling"; AGENTS.md
  was updated on `agent/kiss-review`.
- **Locked tests** (question 7) no longer exist; a test contradicting the spec at night is a
  one-way stop.
- **Panel of three** for unattended decisions: keep optional and cheap; the counterweight idea
  from §2 applies.
- **`harness plan check`**: only if a rule is deterministic and was violated in practice
  (evidence list in the handoff); otherwise the checks live in the skill. Weigh against the CLI
  budget (question 10 → DESIGN §8).
- **Skill wrappers** (`/plan-check`, `/execute`, `/review-decisions`) belong in
  `ditschi/agent-skills` if they are not harness-specific.
- Roadmap entry on that branch is superseded by ROADMAP §2 here; rebase it onto this result.

## 7. Other repo files (done on this branch)

- AGENTS.md: design pointer → DESIGN.md, red tests per card, never merge/approve/push `main`,
  budget reference.
- README.md and `openspec/project.md`: pointers and VERIFY values updated. `project.md` describes
  the target format; 1a's delta stays as is until the rework above.
- ADR 0001 unchanged (it records history).
