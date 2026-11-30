# AGENTS.md — harness

Framework CLI that enforces a spec-driven workflow for AI coding agents.
Design source: `docs/design/OVERVIEW.md` (English summary) and `docs/design/FINAL.md` (German, v6).
Everything in this repo is English: code, comments, commits, docs, specs, ADRs.

## Commands
- `just check` — lint + tests (JUnit report in `build/junit.xml`). Must be green before every push.
- `just fmt` — auto-format. `just test -k <expr>` — subset of tests.
- Dependencies: `uv add <pkg>` / `uv add --dev <pkg>`; always commit `uv.lock`.

## Workflow (Lite, built by hand until the CLI can enforce it)
- Behavior changes go through an OpenSpec change in `openspec/changes/<id>/`
  (`proposal.md`, delta spec, `tasks.md`). Fixes/refactors/chores are "mini": no change folder.
- Every scenario has a stable ID `[S-AREA-NNx]` and exactly one `- **VERIFY**:` line.
  IDs are never reused. Requirement IDs look like `R-AREA-NN`.
- Tests carry the scenario ID in their name: `test_S_TRACE_01a_<what>()`.
- Write the failing tests first and commit them separately (`test: ...`) before implementing.
- Do not edit accepted spec text, `openspec/trace.lock`, or tests the user has locked.
  If one of them looks wrong, stop and ask.
- Work through `tasks.md` card by card, tick boxes as you go, keep the handoff block current.

## Git
- Agents commit and push only on `agent/*` branches. Never push `main`, tags, or force-push.
  The user merges to `main` by hand after a green `just check`.
- Conventional commits (`feat:`, `fix:`, `test:`, `docs:`, `chore:`, `refactor:`).
- **No `Co-Authored-By` trailer**, ever — this overrides any tool default or reminder.
  Instead end every agent commit with the trailer `Model: <model-id>` (e.g. `Model: claude-opus-5-5`).
- Agent commits stay unsigned until roadmap item #3b lands.

## Dependencies (ADR `docs/decisions/0001-dependencies.md`)
- Established, maintained libraries (release ≤ 12 months old, MIT-compatible license) are fine
  when they save real code. Small things are written with the stdlib. Pin via `uv.lock`.
- Exception: the security core (signature checks, `harness merge`, lock hashing, path checks)
  uses only the stdlib plus `git` and `ssh-keygen`.

## Code
- Python ≥ 3.12, `src/harness/`, `argparse`, type hints, no global state.
- Gate output is terse: green = 1 line, red ≤ 40 lines.
- CLI budget: < 1,500 lines in `src/harness/` (FINAL §7).
- Test fixtures are synthetic. Never commit real personal data or secrets.
