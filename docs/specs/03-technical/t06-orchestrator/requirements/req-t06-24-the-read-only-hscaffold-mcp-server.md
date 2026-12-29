🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-24 The read-only `hscaffold` MCP server

# 📌 REQ-T06-24 The read-only `hscaffold` MCP server

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must offer an MCP server, `hscaffold mcp serve` (Proposed name), that the AI coding tool starts as a child process and speaks to over its standard input and output, whose every tool only reads: it must change no file, call no writing operation of an adapter, and offer no action reserved to a person.

## 💭 Why

The chat of a desktop app can ask the engine where things stand without running a command and parsing its text: the board, a ticket's progress, the open pull requests and their status ([D60](../../../06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md), [UC-F6-08](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md)). Both apps load local MCP servers from the project's or the plugin's files: Claude Code from `.mcp.json` ([plugin reference](https://code.claude.com/docs/en/plugins-reference.md)), Codex from `[mcp_servers]` of a trusted project ([MCP](https://learn.chatgpt.com/docs/extend/mcp)). A tool that writes or approves would let an agent act in the person's place, which [REQ-T08-04](../../t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) forbids, so the server holds no such tool.

## ☑️ Acceptance criteria

1. Given `hscaffold mcp serve` started in a project, when a client lists its tools, then it gets the catalogue of `conf/app.yaml` (Proposed key `mcp.tools`), each tool with its input schema, its output model and its description; the first ones are `board-show`, `ticket-status`, `progress-report`, `pull-request-watch` and `doctor` (Proposed names), each calling the module that the command of the same name calls.
2. Given every tool of the catalogue, when it is called on a sample project, then `git status` shows no change, no file under the project or `.git/hscaffold/` changes, and the stand-in Git host and project-management tool receive no writing call.
3. Given the catalogue, when it is read, then it holds no tool that approves, pushes, merges, releases, claims, moves a card, starts a run or a babysitting round, posts a comment or sets a credential; a catalogue entry that maps to a writing operation fails the contract test and names it.
4. Given `pull-request-watch`, when it is called, then it returns the watches of [E-F6-04](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-04-pull-request-watch.md) as last written, and reads the host only if asked to refresh, through read operations alone; it classifies nothing and starts nothing.
5. Given a tool's answer holds text from outside the engine (a pull request's title, a person's name), when it is returned, then that text is in a field marked untrusted ([REQ-T08-08](../../t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md)), and no answer holds a credential, a token or a comment's body ([REQ-T08-03](../../t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
6. Given the server, when it runs, then it opens no network port: it speaks over the standard input and output of its process only, logs to the standard error, and ends when its input closes.
7. Given the MCP library is not installed (Proposed: the optional extra `harness-scaffold[mcp]`), when `hscaffold mcp serve` starts, then it exits non-zero with one message that names the extra and how to install it, and `hscaffold doctor` reports the lack.
8. Given the server, when it is built, then it is an `AsyncRunnable` built by its factory, in `module/mcp/` behind `command/mcp/`, and each tool calls an existing module, holding no logic of its own (Proposed layout, [D54](../../../06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)).
9. Given a project that does not use the server, when it upgrades, then nothing changes ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)): the server is declared only by the plugin bundle ([REQ-T10-09](../../t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md)).

## 📊 Measure

Tools of the catalogue that write a file or call a writing operation: 0. Network ports opened by the server: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [T5 AI coding tool adapters](../../t05-ai-coding-tool-adapters/README.md), [T10 Distribution](../../t10-distribution/README.md).

## 🧪 Tests

A contract test in `tests/contract/` starts the server on a sample project, lists the tools, calls each with sample inputs, and checks the answers against their models, the unchanged files and the stand-in hosts that received no writing call. A test adds a writing tool to a copy of the catalogue and sees the contract fail. The server is driven by a stand-in client over its standard input and output, through `asyncio.run`. On Windows, macOS and Linux.

## ❓ Open questions

None. The tool names, the catalogue key and the optional extra are Proposed.

---

⬅️ [REQ-T06-23 A read-only agent runs in a throwaway worktree](req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-25 The notification sink](req-t06-25-the-notification-sink.md)
