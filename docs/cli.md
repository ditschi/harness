# harness CLI

Two commands. Design and rules: [design/DESIGN.md](design/DESIGN.md) §6.
Status: target interface; the code on `agent/add-spec-trace-core` still uses `harness trace …`
and is renamed in change 1a (see [design/kiss-review.md](design/kiss-review.md) §5).

## `harness check`

```
harness check [--root DIR] [--base REF] [--junit FILE] [--summary FILE]
```

Checks specs, `openspec/trace.lock` and test results.

| Option | Effect |
|---|---|
| (none) | Parse all specs and active change deltas; lock entries must match their scenario's hash; scenarios in `openspec/specs/` must be accepted; unaccepted change scenarios warn. Works offline. |
| `--base REF` | PR mode: everything must be accepted, `> OPEN:` fails, and a PR that changes `trace.lock` may touch only `openspec/changes/**` (plan PR rule). |
| `--junit FILE` | Every accepted `VERIFY: test` scenario in `openspec/specs/` needs passing test cases named with its ID; unknown IDs fail; ID tests must assert something. Lists `VERIFY: manual` scenarios. |
| `--summary FILE` | Append a markdown summary (protected paths touched, existing tests with deleted lines, new tests with/without ID, manual scenarios, lock changes). Warnings only. |
| `--root DIR` | Repository root (default: current directory). |

Exit codes: `0` ok, `1` gate failed, `2` usage error. Output: green 1 line, red ≤ 40 lines.

CI (on `agent/**` pushes and PRs):

```
harness check --base origin/main --junit build/junit.xml --summary "$GITHUB_STEP_SUMMARY"
```

## `harness accept`

```
harness accept <change-id> [--root DIR]
```

Human only: writes the lock entries (`text_hash`, `change_id`) for every scenario in the change's
delta. Refuses without an interactive terminal, asks for confirmation, refuses changes with parse
errors or `> OPEN:` lines. Commit the resulting `openspec/trace.lock` in the plan PR.

## `just` recipes (per project)

| Recipe | Does |
|---|---|
| `just check` | lint + tests (JUnit to `build/junit.xml`) + `harness check --junit build/junit.xml` |
| `just fmt` | auto-format |
| `just test [-k expr]` | tests only |
| `just ruleset` (planned) | apply the committed GitHub ruleset JSON and invite the agent account via `gh api` |
| `just mutation` (harness repo only, planned) | `mutmut` on `src/harness/`, report only |

Not commands (handled elsewhere): merge → GitHub after approval; push → plain `git push`, guarded
by push protection and gitleaks; archive → `git mv` (or the OpenSpec CLI) in the last card.
