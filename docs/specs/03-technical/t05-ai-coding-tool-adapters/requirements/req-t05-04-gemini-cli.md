🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🤖 [T5 AI coding tool adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T05-04 Gemini CLI

# 📌 REQ-T05-04 Gemini CLI

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The Gemini CLI adapter must install the harness in `.gemini/` and `GEMINI.md` at project scope and in `~/.gemini/` at global scope, and must build the command line of `gemini -p` for a headless run.

## 💭 Why

Gemini CLI is the third tool of the first release ([D7](../../../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)), and one of the two that read a folder in the user's own home ([D24](../../../06-decisions/product/d24-project-or-global-scope.md)). It proves that the two scopes work for more than one tool.

## ☑️ Acceptance criteria

1. Given `ai-tools` holds `gemini` at project scope, when `hscaffold upgrade` runs, then `GEMINI.md` and `.gemini/` (agents, skills, commands, settings with hooks and MCP servers) are written in the repository and listed in the project's manifest: every surface of [REQ-T13-09](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md) that Gemini CLI has.
2. Given `gemini` at global scope, when `hscaffold upgrade` runs against a temporary home folder, then the files that may go global are under `~/.gemini/` and listed in the global manifest, and the repository-only kinds are written nowhere in the home folder ([BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).
3. Given a skill of the same name at both scopes, when the adapter is asked where each goes, then the project one wins ([BR-F3-04](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)).
4. Given a run request, when the adapter builds the headless command, then the command is `gemini -p` with the model mapped to the tier, the tool limits Gemini CLI offers and the output the orchestrator reads back.
5. Given what Gemini CLI lacks of the interface, when the adapter is asked, then each lack is listed ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).

## 📊 Measure

Contract tests passed: all of [I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md). Both scopes written and listed in their manifest on the three systems.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [T6 Orchestrator](../../../03-technical/t06-orchestrator/README.md).

## 🧪 Tests

The contract suite and the adapter's own tests, with a stand-in `gemini` executable, a temporary project and a temporary home folder, on Windows, macOS and Linux.

## ❓ Open questions

[Q14](../../../07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md): Gemini CLI serves only enterprise users and paid API keys since 2026-06-18, Antigravity CLI the others ([REQ-T05-08](req-t05-08-antigravity-cli.md)).

---

⬅️ [REQ-T05-03 Codex](req-t05-03-codex.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T05-05 Cursor](req-t05-05-cursor.md)
