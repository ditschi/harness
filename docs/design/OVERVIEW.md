# Design overview

English summary of [FINAL.md](FINAL.md) §0 (German, v6, 2026-11-30). FINAL.md is the full design;
this page is the entry point. Deviations decided after v6 are listed at the end and take precedence.

## Core idea

A rule only counts once a machine checks it. Agents work in a project skeleton guarded by
check scripts ("gates"). Long instruction files alone do not keep an agent inside the harness.

## Flow of a change

1. Briefly capture the idea.
2. Write specs from concrete examples. The human accepts them with a command (signed).
3. Write failing tests. The human locks them with a command; afterwards the agent cannot change
   them unnoticed.
4. Write the code.
5. Gate green → archive the change.
6. The agent pushes its own branch so CI runs early. The **human** brings it to `main` with
   `harness merge` (hardware key touch).

The **Full** tier adds architecture from proven blueprints and a walking skeleton (a thin real
slice through all layers) before step 1.

## Two project tiers

- **Lite** is the default for weekend projects (FINAL §2.1).
- **Full** is for anything long-lived or touching hardware or core home-lab infrastructure.

## Core promise

Holds in both tiers **if the approval key requires a touch or confirmation** (FIDO2, or
`ssh-add -c` with a passphrase-protected key file) **and the repository is protected server-side**
(GitHub ruleset, FINAL §4.2):

- **The boundary is "getting to `main`", not "pushing".** Agents may push `agent/*` branches. A
  server ruleset forbids changes to `main`, tags, force-pushes and deletions. Only what the human
  releases via `harness merge` reaches `main`.
- Every agent commit is signed with a dedicated **agent key** and carries session trailers, so
  "made by an agent" is provable.
- Acceptances and test locks are **signed with the approval key and stored in the repo**. The agent
  cannot forge them; `harness merge` and CI verify the signatures on any machine.
- Any change to specs, locked tests, gate configuration or workflows surfaces at merge time.
  Workflows on agent branches get no secrets.
- `harness merge` in the human's shell is authoritative; CI is the second instance.
- **Not covered:** other paths to the git server (write-capable MCP servers, logged-in browsers,
  HTTPS tokens). Only access hygiene helps there.

## Key decisions (FINAL §0 table)

| Question | Decision |
|---|---|
| Keep OpenSpec? | **Combine.** Keep the OpenSpec format and change flow, add a thin overlay: every scenario gets a fixed ID and exactly one verification method; example tables become test data. `spec_trace` is green only if every accepted scenario has a passing proof *in this CI run* and its text is unchanged since acceptance. No schema fork; the OpenSpec CLI is optional. |
| Claude Code + Opus? | **Yes, as the main tool.** Opus plans, writes gate tests and implements. Savings come from small contexts and cheap subagents. The in-repo core is tool-neutral (Codex CLI, OpenCode can step in). |
| Budget | Keep the current subscription, add pay-per-use for second-model reviews and the EU lane. Measure before changing plans. |
| Privacy lane | Tiered: *public* → normal tooling; *private* → EU providers or Claude via AWS Bedrock EU; *secret* → not at all, or local only. Private data never lives in a repo. |

## Where to read on

- Spec format and IDs: FINAL §3.2; verification methods: §3.3; lifecycle and gate modes: §3.4;
  threat model: §3.5.
- Enforcement layers and per-machine setup: §4.2. Build list: §9. First steps: §12.
- Session and context discipline: §2.5 and [EFFICIENCY.md](EFFICIENCY.md).

## Deviations from FINAL v6 (decided 2026-11-30)

1. **Dependencies** (replaces "stdlib only", FINAL §2.1/§7/§11): established, maintained libraries
   are allowed where they save real code; the security core stays stdlib + `git` + `ssh-keygen`.
   See [ADR 0001](../decisions/0001-dependencies.md).
2. **Python ≥ 3.12** (FINAL §7 says ≥ 3.11). Packaging with uv and `uv_build`, `src/` layout.
   CI matrix: 3.12 and the newest release.
3. **Commit trailers** (FINAL §4.3): **no `Co-Authored-By`** trailer. The model is recorded in a
   `Model: <model-id>` trailer instead, later joined by `Agent-Session:`, `Agent-Tool:` and
   `Change:`. Reason: the owner's dotfiles reject `Co-Authored-By` via a commit-msg hook, and
   `Model:` carries the same information.
4. **Repository**: public (`ditschi/harness`, MIT); CLI and repo are both named `harness`.
5. **Bootstrap**: until `spec_trace` exists the harness is built by hand following Lite (OpenSpec
   changes, scenario IDs, `VERIFY`). From change `add-spec-trace-core` on, the repo checks itself.
6. **`spec_trace` (#1) is split** into three changes: core, JUnit matching, change mode
   (see [ROADMAP](../../openspec/ROADMAP.md)).
