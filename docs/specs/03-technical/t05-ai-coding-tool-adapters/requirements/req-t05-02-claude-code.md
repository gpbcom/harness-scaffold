🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🤖 [T5 AI coding tool adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T05-02 Claude Code

# 📌 REQ-T05-02 Claude Code

**Status:** ✅ specified

## 🗣️ Statement

The Claude Code adapter must install the harness in the files Claude Code reads, at project and at global scope, and must build the command line of `claude -p` for a headless run with the tier, the tools and the output the orchestrator asks for.

## 💭 Why

Claude Code is the tool the source project's harness is written for, and the first of the two the first release serves ([D7](../../../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)). Its files were the first the adapters were written from, and [D13](../../../06-decisions/technical/d13-engine-orchestrator.md) makes its headless mode the way agents are started. It is no model the other tools must copy: each stage gives the same result on every supported tool, by each tool's own surfaces or the engine's fallbacks ([REQ-T05-16](req-t05-16-every-stage-works-with-every-supported-ai-tool.md), [D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)).

## ☑️ Acceptance criteria

1. Given `ai-tools` holds `claude-code` at project scope, when `hscaffold upgrade` runs, then `CLAUDE.md` and `.claude/` (the agents, the skills, the permissions and the hooks settings) are in the repository and listed in the project's manifest.
2. Given `claude-code` at global scope, when `hscaffold upgrade` runs against a temporary home folder, then the agents and skills are under `~/.claude/`, the rule index, the hooks that call repository scripts and the CI files are not written there ([BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)), and the global manifest lists exactly what was written.
3. Given the same agent name at both scopes, when the adapter is asked where each file goes, then the project one is the one in force ([BR-F3-04](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)).
4. Given a run request for an agent of the strongest tier with read tools only, when the adapter builds the headless command, then the command is `claude -p` with the model mapped to that tier, the read tools only, and the output format the orchestrator reads back.
5. Given the `claude` executable is not on the path, when the orchestrator asks for a run, then the adapter reports that the tool is missing and names how to install it, and nothing crashes.
6. Given the harness is installed, when the permissions file is read, then it refuses the git writes and the actions reserved to a person ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)); the settings file is managed key by key ([REQ-T13-03](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-03-the-settings-file-is-managed-key-by-key.md)).
7. Given the hooks of the harness are installed, when the hooks settings are read, then each hook calls `hscaffold hook <name>` (Proposed, [Q10](../../../07-questions/q10-hooks-on-windows.md)), on the catalogue and contract of [T13](../../t13-ai-tool-settings-and-hooks/README.md), and the whole of `.claude/` is set up by the engine ([REQ-T13-08](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md)).

## 📊 Measure

Contract tests passed: all of [I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md). Files written by the adapter that are not in the manifest: 0. The stand-in executable receives the expected arguments in 100 % of the cases of the contract suite.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [T6 Orchestrator](../../../03-technical/t06-orchestrator/README.md).

## 🧪 Tests

The contract suite, and the adapter's own tests: files written and listed at both scopes in a temporary project and a temporary home folder, the command line checked against a stand-in executable, on Windows, macOS and Linux. A run with the real Claude Code that answers a fixed prompt is kept out of the default CI.

## ❓ Open questions

[Q10](../../../07-questions/q10-hooks-on-windows.md): the language of the hooks, on Windows too.

---

⬅️ [REQ-T05-01 One interface for every AI coding tool](req-t05-01-one-interface-for-every-ai-coding-tool.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T05-03 Codex](req-t05-03-codex.md)
