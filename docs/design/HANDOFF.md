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

1. ✅ `agent/kiss-review` merged (#2, #4).
2. ✅ **ROADMAP §0 done (2026-12-02)** — #3 merged, rulesets applied with `just ruleset`, agent
   identity live (`ditschi-agent`, write). Step-7 probe as `ditschi-agent`, all blocked:
   `gh pr merge` / REST merge (last-push approval + `check`), self-approval, `--admin`, push to
   `main`, tag push, release with a new tag. A `gh` call without `GH_TOKEN` finds no login
   (`GH_CONFIG_DIR`). Note for the human: run admin commands (`just ruleset`) in a normal
   terminal, never via `!` in Claude, and with `env -u GH_TOKEN -u GITHUB_TOKEN` (a dotfiles
   `GITHUB_TOKEN` fine-grained PAT overrides the keyring login).
3. **Execution session — rework 1a** on `agent/add-spec-trace-core` per `kiss-review.md` §5.
   The human first confirms the spec delta changes listed there (accepted-spec rule). Rebase onto
   `main` after step 1. Then the human accepts and merges.
   **Status 2026-12-02: rework done** on `agent/add-spec-trace-core` (main merged in, spec delta
   confirmed by the human, 95 tests green, 544 lines in `src/specward/`; details in the change's
   `tasks.md` handoff). CLI and package renamed `harness` → `specward` (`harness` collided with the
   Harness Inc. CLI); the GitHub repo is now `ditschi/specward`. Accepted by the human and archived
   (`openspec/changes/archive/2026-12-02-add-spec-trace-core/`); human: approve and merge the PR.
4. **Planning session — `add-plan-readiness`**: start from
   `openspec/changes/add-plan-readiness/HANDOFF.md` on `agent/plan-readiness`, apply
   `kiss-review.md` §6 and the `kiss` skill (if ready).
   **Status 2026-12-02: planned** on `agent/plan-readiness` (main merged in). Process change, no
   CLI code: readiness probe, reversibility rules and morning review as capability `workflow`
   (7 `VERIFY: manual` scenarios), rules in DESIGN §5, skill `plan-readiness` in
   `ditschi/agent-skills`; `specward plan check` dropped (decisions in the change's `proposal.md`
   and `tasks.md` handoff). Human: accept, merge the plan PR, then make `ditschi-agent` a write
   collaborator on `ditschi/agent-skills` with a `main` ruleset (card 0.1) before the run.
5. Then 1b, 1c, mutation job, pilot (`openspec/ROADMAP.md`).

## Open points (not blocking)

- Verified against GitHub docs (2026-12-01) and by the step-7 probe: write access can merge;
  last-push approval needs an approver other than the last pusher; admin bypass in PR mode merges
  without approval (and skips `check`); tag "restrict creations" blocks write collaborators, also
  for releases. Residual risk: the agent account can approve human-authored PRs (DESIGN §4).
- Whether `specward check --base` should also run on pushes to `main` (probably: default mode only).
- 1a module rename `trace.py` → `check.py`: decided against (see the archived change's `tasks.md` handoff).
