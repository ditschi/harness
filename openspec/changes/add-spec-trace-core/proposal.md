---
art: normal
exec-model: claude-opus-5-5
---
# Change: add-spec-trace-core

## Why

The framework's central gate `spec_trace` (FINAL §3.4, §9 #1) does not exist yet. Without it, scenario
IDs, `VERIFY` lines and acceptance are conventions only, and this repo cannot check itself. A working
prototype exists (`harness-concept/teams/team-b/template/tools/spec_trace.py`, 212 lines, the "Z
prototype"); it already parses the target format but links tests through comment markers, keeps a flat
JSON lock and has no path safety. #1 is split into three changes (ROADMAP); this is the first: the
parser, the lock and the static checks, without JUnit matching.

## What changes

- New package modules in `src/harness/` (port, not copy, of the Z prototype):
  - `spec.py` — line-based parser for `openspec/specs/*/spec.md` and active change deltas
    `openspec/changes/<id>/specs/*/spec.md`: flat front matter, requirements, scenarios, delta section
    (ADDED/MODIFIED/REMOVED/RENAMED), `VERIFY`, `> OPEN:` markers; strict ID and heading validation.
  - `spec.text_hash()` — normalized SHA-256 over requirement text + scenario block (whitespace-insensitive).
  - `lock.py` — `openspec/trace.lock` in TOML: `version = 1`, one table per scenario ID with
    `text_hash` and `change_id`. Read with `tomllib`, written with `tomli-w` (first runtime dependency,
    ADR 0001).
  - `paths.py` — path safety: no symlinks, nothing outside the repo root, change IDs validated.
  - `trace.py` — `check` in modes branch / main / strict; interim `accept`.
- CLI: `harness trace check [--main | --strict] [--root DIR]` and
  `harness trace accept <change-id> [--root DIR]`.
- `just check` and CI additionally run `uv run harness trace check` on this repo.
- Attack fixtures from the threat model (FINAL §3.5) as tests.

## Scope boundaries (not in this change)

- **No "verified" state.** Matching test results (JUnit) is change 1b. In 1a, `--main` fails scenarios
  that are not *accepted*; the summary line states that verification is not checked yet.
- **No signatures.** `harness trace accept` is an interim, unsigned, interactive-only command for the
  human. Change #2 replaces it with a signed `accept` and approval records (`openspec/approvals/`).
- No change mode, `run-check`, evidence, `examples` export (1c). No protected-path enforcement (#2).
- No archive command. Archiving stays a manual `git mv` + spec merge until skill `change` (#5).

## Impact

- New capability spec: `spec-trace` (delta in `specs/spec-trace/spec.md`, 9 requirements,
  24 scenarios, area `TRACE`).
- New runtime dependency `tomli-w`.
- CLI budget: target ≤ 450 lines for this change (whole CLI < 1,500, FINAL §7).

## Decisions taken in this plan

1. **Lock lookup across active changes.** A lock entry whose `change_id` names an *active* change
   (`openspec/changes/<id>/` exists, not under `archive/`) is compared against that change's delta text;
   otherwise against `openspec/specs/`. This is how acceptance on the delta (FINAL §2.4 step 3) and the
   hash-equal archive (step 8) fit one lock.
2. **Hash normalization:** split lines (any line ending), strip each line, collapse internal whitespace
   runs to one space, drop empty lines, join with `\n`, SHA-256, stored as `sha256:<64 hex>` (full
   digest, no truncation — the prototype's 12 hex chars are too short for a security check).
3. **Strict headings:** any line that looks like a scenario or requirement heading
   (`^#{1,6}\s*(scenario|requirement)\b`, case-insensitive) but is not exactly canonical is an error.
   This closes "smuggle a scenario past the parser".
4. **`VERIFY` must be qualified** (`test/example`, not bare `test`), matching FINAL §3.3.
5. **Exit codes:** 0 pass (warnings allowed), 1 gate failure, 2 usage/config error (bad root, bad
   change ID, unreadable lock is a gate failure = 1).
