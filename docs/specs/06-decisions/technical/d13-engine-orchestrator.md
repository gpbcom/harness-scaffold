🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › ⚙️ [Technical](README.md) › 📜 D13 The engine orchestrates the agents

# 📜 D13 The engine orchestrates the agents

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

The source project's ticket workflows are Claude Code workflow scripts; Codex, Gemini CLI and Cursor have no such engine.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **Engine orchestrator** | The engine runs the task graph and starts each agent through the tool's headless mode; one behaviour for every tool, tested once |
| Native per tool | Best use of each tool, but one implementation each, and a reduced harness where a tool has none |
| Native first, engine fallback | Two paths to keep equal |

## 🔑 Choice

The Python engine runs the task graph itself and starts each agent through the AI coding tool's headless mode (`claude -p`, `codex exec`, `gemini -p`), with each tool's model and tool limits.

## 🖋️ Decided by

The owner, in the founding interview of 2026-12-03 ([record](../../../INTERVIEW.md)).

## 🌱 Consequences

- The workflows become engine code. Amended by [D43](d43-workflows-as-provider-neutral-data.md) on 2026-12-11: the engine runs workflow definitions, versioned data that name no provider, tool or model.
- Fixed commands are run by the engine directly, their exit code deciding ([REQ-T06-03](../../03-technical/t06-orchestrator/README.md)).
- Cost limits are open: [Q11](../../07-questions/q11-cost-limits-of-agent-runs.md).

## 🔗 Related

[T6 Orchestrator](../../03-technical/t06-orchestrator/README.md)

---

⬆️ [Up](README.md) · ➡️ [D19 Credentials in the OS keyring, overridden by environment variables](d19-os-keyring-and-environment-variables.md)
