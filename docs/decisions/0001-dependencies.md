# 0001 — Third-party dependencies

- Status: accepted
- Date: 2026-11-30

In the context of building the `harness` CLI, facing FINAL v6's rule "stdlib only", we decided to
**allow established libraries where they clearly save code, but keep the security core stdlib-only**,
and against both "stdlib only" and "anything goes", to keep the CLI small and maintainable without
reinventing well-solved problems, accepting a small supply-chain surface pinned by `uv.lock`.

## Rule

1. **Allowed:** established, actively maintained libraries — latest release ≤ 12 months old,
   license compatible with MIT — when they noticeably reduce our own code.
2. **Write it ourselves** with the stdlib when it is small (a parser of a few dozen lines, a
   helper, a format we fully control).
3. **Pin** everything through `uv.lock` (committed). CI runs `uv sync --locked`.
4. **Exception — security core:** signature verification, `harness merge`, lock hashing and path
   checks use **only the Python stdlib plus the `git` and `ssh-keygen` executables**. A bug or
   compromise in a dependency must not be able to fake an acceptance or a green gate.

## Consequences

- First runtime dependency (change `add-spec-trace-core`): `tomli-w` to *write* `trace.lock`.
  Reading uses `tomllib`. Writing the lock is not part of the security core: what counts is the
  hash computed and compared by stdlib code on read.
- The spec parser is our own, line-based (the format is ours; a Markdown library would not
  understand IDs or `VERIFY`). JUnit XML is read later with `xml.etree.ElementTree`.
- Dev-only tools (pytest, hypothesis, ruff) live in the `dev` dependency group.
- Adding a runtime dependency requires a line in this ADR's log below.

## Log

| Date | Package | Why | Change |
|---|---|---|---|
| 2026-11-30 | `tomli-w` | write `openspec/trace.lock` | `add-spec-trace-core` |
