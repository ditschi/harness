# Roadmap

Target design: [`docs/design/DESIGN.md`](../docs/design/DESIGN.md) (KISS review 2026-12-01,
record in [`docs/design/kiss-review.md`](../docs/design/kiss-review.md)). FINAL v6 numbering is
retired. Only the next change is planned in full; later items stay bullet points.
Everything not listed here is deferred until a real need shows up (DESIGN §9).

## 0. Close the merge path — done 2026-12-02
Before this, agents ran with the human's `gh` token and SSH key, and the `main` ruleset required
0 approvals and no status check, so an agent could merge its own PR. Mini, no change folder.
- Machine account `ditschi-agent` (2FA, SSH key, classic token `repo`), write collaborator.
- `~/.claude/settings.json`: `env` (`GH_TOKEN`, `GIT_SSH_COMMAND`, `GH_CONFIG_DIR`), a
  `SessionStart` hook for `SSH_AUTH_SOCK=/dev/null`, and `permissions.deny` (`gh auth`, `secret-tool`, `~/.config/gh/**`).
- Ruleset `main`: 1 approval, approval of the most recent push, required check `check`, admin
  bypass in PR mode only. Tag ruleset unchanged (admin bypass only).
- Committed ruleset JSON + `just ruleset` (gh api) so new repos get the same settings.
- gitleaks: `.pre-commit-config.yaml` + CI step. Push protection is already on.
- AGENTS.md: "agents never merge or push `main`, never approve"; push via the agent account.
- Rename the CI job to `check` (it is the required status check).

## 1a `add-spec-trace-core` — done (accepted and archived 2026-12-02)
Branch `agent/add-spec-trace-core`. Changes listed in `kiss-review.md` §5: `harness trace check`
→ `specward check` (modes `--main`/`--strict` → `--base REF`), `harness trace accept` →
`specward accept` (no longer "interim"), VERIFY `test|manual`, `art` out of the examples; CLI and
package renamed `harness` → `specward`. Spec: `openspec/specs/spec-trace/spec.md`.

## 1b `add-junit-matching` — done (implemented and archived 2026-12-02)
- `specward check --junit FILE` (stdlib `xml.etree`): accepted `VERIFY: test` scenarios in
  `openspec/specs/` need passing test cases with their ID; skipped/xfail/error/missing = no proof;
  unknown or malformed IDs fail. No freshness stamp (CI runs tests in the same job), no
  example-row count.
- AST check: a test function carrying a scenario ID must contain `assert` or `pytest.raises`
  and must not be `pass`-only.
- Count `VERIFY: manual` scenarios in the summary line (listing them moved to 1c `--summary`).

## 1c `add-pr-rules` — done (implemented and archived 2026-12-03)
- `--base REF`: plan PR rule — a PR that changes `trace.lock` touches only `openspec/changes/**`,
  and changed entries belong to the changes in the PR.
- `--junit`: a skipped test case (incl. xfail) carrying the ID of a delta-only scenario is an
  error (ADDED R-TRACE-14; spec scenarios were already covered by R-TRACE-10). Closes the gap
  that an active change could merge with its tests skipped; red and missing tests stay allowed.
- ADDED S-TRACE-12b: an unparsable file under `tests/` fails ("<file>: cannot parse"); rename
  `test_unparsable_test_file_fails` to `test_S_TRACE_12b_…` (D19 of 1b).
- `--summary FILE`: protected paths touched, existing test files with deleted lines, manual
  scenarios of the touched changes (by lock `change_id`), lock changes. Warnings only. "New tests
  with/without ID" was dropped (R-TRACE-10/11 cover ID tests).
- CI: `specward check --base origin/main --junit build/junit.xml --summary "$GITHUB_STEP_SUMMARY"`.

## 2 `add-plan-readiness` — done (implemented and archived 2026-12-02)
Process change, no CLI code. Readiness probe before the plan PR, unattended decisions by
reversibility (two-way: continue and log; one-way or a done-check failing three times: stop early),
decision review of the logged decisions with the `grilling` skill. Rules in DESIGN §5, spec
`openspec/specs/workflow/spec.md` (7 `VERIFY: manual` scenarios), skill `plan-readiness` in
`ditschi/agent-skills`. No `specward plan check` (decisions in the archived `proposal.md`).

## 3 Mutation testing for the specward — mini, done (#11, 2026-12-02)
`just mutation` + nightly/manual CI job running `mutmut` on `src/specward/`, report only;
threshold gate once stable.

## 4 Pilot
`paperless-deadlines` (separate repo): set it up by hand from DESIGN §7 and run one change end to
end (plan PR → unattended implementation → decision review). Record what actually went wrong;
those records decide what of DESIGN §9 gets built.

## Related, outside this repo
- `kiss` skill in `ditschi/agent-skills` (separate session, local repo
  `/home/family/documents/DIY/sbx/agent-skills`), and `plan-readiness` from ROADMAP 2.
