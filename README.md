# harness

A small, versioned Python CLI that keeps AI coding agents inside a spec-driven workflow.

> A rule only counts once a machine checks it.

Agents work inside a project skeleton guarded by deterministic gates. Specs are written from
concrete examples, every scenario gets a stable ID and exactly one verification method, and the
gate `spec_trace` is only green when every accepted scenario is unchanged since acceptance and has
a passing test in *this* run. Merging to `main` stays a human action.

**Status:** early bootstrap (v0.1.0). The CLI currently only prints its version. The first real
feature, `spec_trace` core, is planned in
[`openspec/changes/add-spec-trace-core`](openspec/changes/add-spec-trace-core/proposal.md);
see [`openspec/ROADMAP.md`](openspec/ROADMAP.md) for what follows.

## Design

- [`docs/design/OVERVIEW.md`](docs/design/OVERVIEW.md) — English summary and deviations.
- [`docs/design/FINAL.md`](docs/design/FINAL.md) — full design (German, v6).
- [`docs/design/EFFICIENCY.md`](docs/design/EFFICIENCY.md) — session/context efficiency (German).
- [`docs/decisions/`](docs/decisions/) — architecture decision records.

## Development

Requires [uv](https://docs.astral.sh/uv/) and [just](https://just.systems/)
(`mise install` pins both, plus Python).

```bash
uv sync
just check      # lint + tests, JUnit report in build/junit.xml
uv run harness --version
```

Install the CLI globally from a tag (no PyPI release):

```bash
uv tool install git+https://github.com/ditschi/harness@v0.1.0
```

## License

[MIT](LICENSE)
