🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🤖 [T5 AI coding tool adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T05-13 The desktop capabilities of the adapters, each lack reported

# 📌 REQ-T05-13 The desktop capabilities of the adapters, each lack reported

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The interface of the AI coding tool adapters must gain five capabilities, `plugin-bundle`, `mcp-client`, `notify`, `scheduled-run` and `conversation` (Proposed names), and each adapter must implement each one or list it as lacking, with what replaces it, as for every other capability ([REQ-T05-07](req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).

## 💭 Why

The desktop integration of [D60](../../../06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md) rests on what each tool offers, and the tools differ. The packs name no tool ([REQ-T05-09](req-t05-09-packs-and-agent-instructions-are-provider-neutral.md)), so each surface becomes a capability the engine asks the adapter about, never a tool's name it tests. The capabilities a desktop app could offer but this epic does not need (publishing a page, an MCP App, a run in the vendor's cloud) are out of scope, each for a decision of its own.

## ☑️ Acceptance criteria

1. Given `AdapterCapability`, when it is read, then it holds the five values of the statement beside the twelve of [REQ-T05-07](req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), and the contract suite fails for an adapter that neither implements nor lacks one of them, naming both.
2. Given an adapter, when it is asked for its desktop profile (Proposed: `desktop_profile()` of [I-T05-01](../interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), with a default that lacks all five), then it returns, for each capability it has, the data the engine needs: the plugin manifest's layout, the MCP file and its key, the tool event mapped to `hscaffold hook notify`, the scheduler's name and the steps of its form, the commands that name and resume a conversation.
3. Given the Claude Code adapter, when its capabilities are read, then they are, as its vendor documents them on 2026-12-29:

   | Capability | Claude Code | Source |
   |---|---|---|
   | `plugin-bundle` | Has: `.claude-plugin/plugin.json`, read from `.claude-plugin/marketplace.json` | [plugin reference](https://code.claude.com/docs/en/plugins-reference.md) |
   | `mcp-client` | Has: `.mcp.json` of the project or the plugin | [plugin reference](https://code.claude.com/docs/en/plugins-reference.md) |
   | `notify` | Has: the `Notification` hook event, mapped to `hscaffold hook notify` | [hooks](https://code.claude.com/docs/en/hooks.md) |
   | `scheduled-run` | Lacks creating one by file or API. Replaced by `board-schedule`, which gives the steps and asks the app's chat after the person's yes | [desktop scheduled tasks](https://code.claude.com/docs/en/desktop-scheduled-tasks.md) |
   | `conversation` | Lacks creating a conversation the app lists. Replaced as [REQ-T05-14](req-t05-14-a-conversation-per-ticket-in-the-desktop-apps.md) says | [CLI reference](https://code.claude.com/docs/en/cli-reference.md) |

4. Given the Codex adapter, when its capabilities are read, then they are:

   | Capability | Codex in the ChatGPT desktop app | Source |
   |---|---|---|
   | `plugin-bundle` | Has: root `plugin.json`, and the legacy `.claude-plugin/marketplace.json` is read. A plugin with hooks is out of the public directory, so the bundle carries none | [plugins](https://developers.openai.com/plugins/build/plugins.md) |
   | `mcp-client` | Has: `[mcp_servers]` of `.codex/config.toml` in a trusted project, and `mcp.json` of a plugin | [MCP](https://learn.chatgpt.com/docs/extend/mcp) |
   | `notify` | Lacks: `notify` is ignored in a project's `.codex/config.toml`. Replaced by the engine's own sinks, and by a line `hscaffold doctor` prints for the person's own `~/.codex/config.toml`, never written by the engine | [advanced configuration](https://learn.chatgpt.com/docs/config-file/config-advanced) |
   | `scheduled-run` | Lacks creating one by file, CLI or API. Replaced as for Claude Code | [automations](https://learn.chatgpt.com/docs/automations) |
   | `conversation` | Lacks a conversation the app is documented to list. Replaced as [REQ-T05-14](req-t05-14-a-conversation-per-ticket-in-the-desktop-apps.md) says | [App Server](https://learn.chatgpt.com/docs/app-server) |

5. Given the other adapters (Gemini CLI, Cursor, Antigravity CLI, the open agent and the common layer), when their capabilities are read, then they lack all five, each with its replacement (the command skills, the progress report, a round called by hand), until a ticket of their own documents more (the conservative side).
6. Given a fact the vendor's pages do not state (whether the ChatGPT desktop app reads the project's `.codex/` folder as the command line does), when the adapter is written, then it is listed as a lack with the words "not documented", never assumed.
7. Given an adapter lists a lack of the five, when `hscaffold doctor` runs, then the report prints it with its replacement ([S-F3-02](../../../02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md)), and the start of a babysitting round prints the lacks that bear on it once.

## 📊 Measure

Desktop capabilities neither implemented nor listed as lacking: 0 on every adapter. Lacks without a replacement: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[T5 AI coding tool adapters](../README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [T6 Orchestrator](../../t06-orchestrator/README.md).

## 🧪 Tests

The contract suite of [I-T05-01](../interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) runs every registered adapter against the five capabilities and the profile's model. The doctor report is tested with a stand-in adapter that lacks each in turn. The tables of criteria 3 and 4 are kept true by the adapters' own tests, rewritten from the vendors' pages when they change. On Windows, macOS and Linux.

## ❓ Open questions

[Q14](../../../07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md): which Google and Cursor tools the adapters keep, which bears on criterion 5.

---

⬅️ [REQ-T05-12 An adapter for an open, multi-provider coding agent](req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T05-14 A conversation per ticket in the desktop apps](req-t05-14-a-conversation-per-ticket-in-the-desktop-apps.md)
