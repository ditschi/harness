# Handoff after the KISS review

Written 2026-12-01 at the end of the KISS review session (branch `agent/kiss-review`).
Conversation in German, repo in English. Read first: `AGENTS.md`, `docs/design/DESIGN.md`,
`docs/design/kiss-review.md`, `openspec/ROADMAP.md`.

## State

- **Decided** (record in `kiss-review.md` §4): DESIGN.md replaces FINAL v6 (archived); CLI is
  `specward check [--base REF] [--junit FILE] [--summary FILE]` + `specward accept <change-id>`;
  unsigned `trace.lock`; two-step acceptance (plan PR, implementation PR that must not touch the
  lock); VERIFY `test|manual`; no `art:`; red tests per card; AST "has assertion" check; mutmut for
  the specward; push protection + gitleaks; machine account `ditschi-agent` + stricter `main` ruleset.
- **Not done here** (planning only): no code, no spec delta, no GitHub settings changed.
- `agent/kiss-review` is for the human to merge to `main` (no PR opened, as instructed).
- `agent/add-spec-trace-core` and `agent/plan-readiness` are untouched.
- A separate session builds the `kiss` skill in `/home/family/documents/DIY/sbx/agent-skills`
  (local repo, no GitHub remote yet).

## Next steps, in order

1. **Human:** review and merge `agent/kiss-review` to `main`.
2. **ROADMAP §0 — repo part done** on `agent/close-merge-path` (based on `agent/kiss-review`;
   merge that first): CI job `check` (aggregate of test matrix + gitleaks), gitleaks pre-commit
   hook + CI job, `.github/rulesets/{main,tags}.json`, `just ruleset`, AGENTS.md, DESIGN §4.
   **Left, in order** (human, or an ops session with the human's yes per step):
   a. Merge `agent/kiss-review`, then `agent/close-merge-path` (old ruleset still allows it), so
      the `check` job exists on `main`. Run `uv run pre-commit install` once in the main clone.
   b. ✅ Human creates `ditschi-agent` (2FA, SSH key `~/.ssh/ditschi-agent`, classic token `repo`).
   c. ✅ Invite `ditschi-agent` as write collaborator; the account accepts the invite.
   d. ✅ Human adds `env` + `permissions.deny` to `~/.claude/settings.json`; a new Claude session
      checks `gh api user` = `ditschi-agent` and that `git push` uses the agent key.
   e. `just ruleset` (human terminal) applies both rulesets.
   f. Test: agent account cannot merge a test PR or push a tag; delete the test branch.
   Until e is done an agent session can still merge its own PRs with the human's token.
3. **Execution session — rework 1a** on `agent/add-spec-trace-core` per `kiss-review.md` §5.
   The human first confirms the spec delta changes listed there (accepted-spec rule). Rebase onto
   `main` after step 1. Then the human accepts and merges.
   **Status 2026-12-02: rework done** on `agent/add-spec-trace-core` (main merged in, spec delta
   confirmed by the human, 91 tests green, 535 lines in `src/specward/`; details in the change's
   `tasks.md` handoff). CLI and package renamed `harness` → `specward` (`harness` collided with the
   Harness Inc. CLI); the GitHub repo is now `ditschi/specward`. Human: `uv run specward accept add-spec-trace-core`, commit `openspec/trace.lock`, merge.
4. **Planning session — `add-plan-readiness`**: start from
   `openspec/changes/add-plan-readiness/HANDOFF.md` on `agent/plan-readiness`, apply
   `kiss-review.md` §6 and the `kiss` skill (if ready).
5. Then 1b, 1c, mutation job, pilot (`openspec/ROADMAP.md`).

## Open points (not blocking)

- Verified against GitHub docs (2026-12-01): write access can merge; last-push approval needs an
  approver other than the last pusher; admin bypass in PR mode merges without approval (and skips
  `check`); tag "restrict creations" blocks write collaborators. Not stated in the docs: whether
  tags created via a GitHub release are blocked too — test in step 2f. New residual risk: the
  agent account can approve human-authored PRs (DESIGN §4).
- Whether `specward check --base` should also run on pushes to `main` (probably: default mode only).
- 1a module rename `trace.py` → `check.py`: decided against (see the change's `tasks.md` handoff).
