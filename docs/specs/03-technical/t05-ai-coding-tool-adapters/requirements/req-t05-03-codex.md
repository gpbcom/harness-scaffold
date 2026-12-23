🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🤖 [T5 AI coding tool adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T05-03 Codex

# 📌 REQ-T05-03 Codex

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The Codex adapter must install the harness in the files Codex reads, at the scopes its configuration supports, and must build the command line of `codex exec` for a headless run.

## 💭 Why

Codex is the second tool of the first release ([D7](../../../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)), so a team that does not use Claude Code gets the same behaviour from the engine ([D13](../../../06-decisions/technical/d13-engine-orchestrator.md)). Its files and its limits are different, which is why the adapter declares them rather than the engine assuming them.

## ☑️ Acceptance criteria

1. Given `ai-tools` holds `codex` at project scope, when `hscaffold upgrade` runs, then its instruction file (`AGENTS.md`), its agents, skills, settings and rules, hooks and MCP servers are written in the repository and listed in the project's manifest: every surface of [REQ-T13-09](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md) that Codex has.
2. Given `codex` at global scope, when the adapter declares its scopes, then it lists `~/.codex/` only if Codex's configuration supports it (Proposed in [E-F3-03](../../../02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md)), and a scope it does not list is refused with the scope and the supported ones named.
3. Given a run request, when the adapter builds the headless command, then the command is `codex exec` with the model mapped to the requested tier, the tool limits Codex offers and the output the orchestrator reads back.
4. Given Codex lacks one capability of the interface, when the adapter is asked what it lacks, then the capability and what replaces it are listed ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
5. Given the `codex` executable is not on the path, when a run is requested, then the adapter reports it and nothing crashes.

## 📊 Measure

Contract tests passed: all of [I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md). Capabilities of the interface that are neither implemented nor listed as lacking: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [T6 Orchestrator](../../../03-technical/t06-orchestrator/README.md).

## 🧪 Tests

The contract suite and the adapter's own tests, with a stand-in `codex` executable, on Windows, macOS and Linux. The list of what Codex lacks is written from Codex's own documentation when the adapter is built, and the tests keep it true (Proposed).

## ❓ Open questions

None.

---

⬅️ [REQ-T05-02 Claude Code](req-t05-02-claude-code.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T05-04 Gemini CLI](req-t05-04-gemini-cli.md)
