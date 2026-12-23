🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🤖 [T5 AI coding tool adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T05-05 Cursor

# 📌 REQ-T05-05 Cursor

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The Cursor adapter, for Cursor renamed Grok Build on 2026-11-30, must configure it fully at project scope (rules, agents, skills, commands, hooks, MCP servers and permissions, for its editor and for its `grok` command line, [REQ-T13-09](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)), and must run agents through its command-line agent when it is installed, the lack reported when it is not.

## 💭 Why

Cursor is the fourth tool of the first release ([D7](../../../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)). It is first an editor, and its command-line agent is newer than the headless modes of Claude Code, Codex and Gemini CLI, so how the orchestrator starts agents with it is not decided ([Q9](../../../07-questions/q9-cursor-headless-runs.md)).

## ☑️ Acceptance criteria

1. Given `ai-tools` holds `cursor` at project scope, when `hscaffold upgrade` runs, then `AGENTS.md`, `.cursor/` (rules, agents, skills, commands, `hooks.json` with the guards refusing on failure, `mcp.json`) and `.grok/` (rules, skills, hooks, `config.toml` with its permissions and MCP servers) are written in the repository and listed in the project's manifest.
2. Given `cursor` at global scope, when the adapter declares its scopes, then it declares none beyond the project (Proposed in [E-F3-03](../../../02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md)), and the request is refused with the supported scope named.
3. Given Cursor's command-line agent is installed, when a run is requested, then the adapter builds its command line and the orchestrator starts the agent through it (Proposed, [Q9](../../../07-questions/q9-cursor-headless-runs.md)).
4. Given Cursor's command-line agent is not installed, when `hscaffold doctor` runs, then it reports that agent runs with Cursor are not available while every surface of the tool stays configured, and a ticket run that names Cursor as its tool refuses to start and says why ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
5. Given the page is read, then it states nothing about the command line of Cursor's agent: its arguments are written when [Q9](../../../07-questions/q9-cursor-headless-runs.md) is answered.

## 📊 Measure

Contract tests passed: all of [I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), with the headless operations answering "not available" when the agent is absent. Silent degradations: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [T6 Orchestrator](../../../03-technical/t06-orchestrator/README.md) (when the agent is installed).

## 🧪 Tests

The contract suite and the adapter's own tests on Windows, macOS and Linux: every surface written and listed, and the doctor report with and without a stand-in command-line agent on the path.

## ❓ Open questions

[Q9](../../../07-questions/q9-cursor-headless-runs.md): how the orchestrator starts agents with Cursor. [Q14](../../../07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md): the adapter named Cursor, Grok Build, or both.

---

⬅️ [REQ-T05-04 Gemini CLI](req-t05-04-gemini-cli.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T05-06 Project and global scopes](req-t05-06-project-and-global-scopes.md)
