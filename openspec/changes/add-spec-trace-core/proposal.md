---
exec-model: claude-opus-5-5
---
# Change: add-spec-trace-core

## Why

The central gate `specward check` (DESIGN §6, ROADMAP 1a) does not exist yet. Without it, scenario
IDs, `VERIFY` lines and acceptance are conventions only, and this repo cannot check itself. A working
prototype exists (`harness-concept/teams/team-b/template/tools/spec_trace.py`, 212 lines, the "Z
prototype"); it already parses the target format but links tests through comment markers, keeps a flat
JSON lock and has no path safety. The gate is split into three changes (ROADMAP); this is the first:
the parser, the lock and the static checks, without JUnit matching.

## What changes

- New package modules in `src/specward/` (port, not copy, of the Z prototype):
  - `spec.py` — line-based parser for `openspec/specs/*/spec.md` and active change deltas
    `openspec/changes/<id>/specs/*/spec.md`: flat front matter, requirements, scenarios, delta section
    (ADDED/MODIFIED/REMOVED/RENAMED), `VERIFY`, `> OPEN:` markers; strict ID and heading validation.
  - `spec.text_hash()` — normalized SHA-256 over requirement text + scenario block (whitespace-insensitive).
  - `lock.py` — `openspec/trace.lock` in TOML: `version = 1`, one table per scenario ID with
    `text_hash` and `change_id`. Read with `tomllib`, written by a small stdlib writer (ADR 0001).
  - `paths.py` — path safety: no symlinks, nothing outside the repo root, change IDs validated.
  - `trace.py` — `check` (default, or against a base commit) and `accept`.
- CLI: `specward check [--base REF] [--root DIR]` and `specward accept <change-id> [--root DIR]`.
- `just check` and CI additionally run `uv run specward check` on this repo.
- Attack fixtures from the threat model (DESIGN §3) as tests.

## Scope boundaries (not in this change)

- **No "verified" state.** Matching test results (`--junit`) is change 1b. In 1a, `--base` fails
  scenarios that are not *accepted*; the summary line states that verification is not checked yet.
- **No plan-PR rule.** The `trace.lock` diff check of `--base` (DESIGN §6) comes with 1c.
- **No signatures.** `specward accept` is unsigned and interactive-only (DESIGN §3, §9).
- No `--summary`, no protected-path report (1c). No archive command: archiving is a manual
  `git mv` + spec merge in the last card.

## Impact

- New capability spec: `spec-trace` (delta in `specs/spec-trace/spec.md`, 8 requirements,
  23 scenarios, area `TRACE`).
- Retired IDs (removed in the KISS rework before acceptance, never to be reused): `R-TRACE-06`,
  `S-TRACE-05a`, `S-TRACE-06a`, `S-TRACE-06b`.
- No runtime dependency.
- CLI budget: soft ~1,000 lines for all of `src/specward/` (DESIGN §8); this change uses ~535.

## Decisions taken in this plan

1. **Lock lookup across active changes.** A lock entry whose `change_id` names an *active* change
   (`openspec/changes/<id>/` exists, not under `archive/`) is compared against that change's delta text;
   otherwise against `openspec/specs/`. This is how acceptance on the delta (plan PR) and the
   hash-equal archive (last card of the implementation PR, DESIGN §5) fit one lock.
2. **Hash normalization:** split lines (any line ending), strip each line, collapse internal whitespace
   runs to one space, drop empty lines, join with `\n`, SHA-256, stored as `sha256:<64 hex>` (full
   digest, no truncation — the prototype's 12 hex chars are too short for a security check).
3. **Strict headings:** any line that looks like a scenario or requirement heading
   (`^#{1,6}\s*(scenario|requirement)\b`, case-insensitive) but is not exactly canonical is an error.
   This closes "smuggle a scenario past the parser".
4. **`VERIFY` is `test` or `manual`** (DESIGN §6). Further values come with the first firmware or
   homelab project (DESIGN §9).
5. **Exit codes:** 0 pass (warnings allowed), 1 gate failure, 2 usage/config error (bad root, bad
   change ID, `--base` not a commit; an unreadable lock is a gate failure = 1).
6. **Unaccepted spec scenarios always fail** (DESIGN §6): a scenario reaches `openspec/specs/` only
   by archiving an accepted change, so an unaccepted one means spec text was written past the plan PR.
