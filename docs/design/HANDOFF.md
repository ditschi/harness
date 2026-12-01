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
2. **Human / ops session — ROADMAP §0 (security-relevant, do before more agent runs):** create
   `ditschi-agent`, set agent `env` + deny rules in `~/.claude/settings.json`, tighten the `main`
   ruleset (1 approval, last-push approval, required check `check`, admin bypass PR-only), rename
   the CI job to `check`, add gitleaks (pre-commit + CI). Until then an agent session can merge
   its own PRs with the human's token.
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

- Verify before relying on it (not checked against GitHub docs in this session): merge via API
  needs write access; "approval of the most recent push" blocks agent pushes after approval;
  admin bypass in "pull request" mode lets the human merge own plan PRs without a second approver.
- Whether `specward check --base` should also run on pushes to `main` (probably: default mode only).
- 1a module rename `trace.py` → `check.py` is optional; decide in the rework session.
