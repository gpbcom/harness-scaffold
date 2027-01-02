🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🤖 [T5 AI coding tool adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T05-16 Every stage works with every supported AI tool

# 📌 REQ-T05-16 Every stage works with every supported AI tool

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 🗣️ Statement

Every stage of the engine built in P0 to P9 must give the same result with each supported AI coding tool, `claude-code`, `codex`, `gemini`, `cursor` (with Grok Build), `antigravity` and `opencode`, and with the common layer `agents-md`: where a tool lacks a capability the stage needs, the engine must reach the same result another way, with a test for each tool and each such way, and only a capability that no tool-neutral way can replace may stay a lack, reported with its reason ([REQ-T05-07](req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).

## 💭 Why

The owner decided on 2027-01-02 that all stages before P10 work whatever the AI tools supported, the engine reaching the same result when a tool lacks a capability ([D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)). [REQ-T05-07](req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) only asks that a lack be reported, so on that day a team on OpenCode had no hooks, a team on Gemini CLI no structured answers, and only Claude Code had the status line, the role guard in CI and the sandbox. A harness whose guarantees depend on the tool is weaker on the tools it serves less, which is what the owner ruled out.

## ☑️ Acceptance criteria

The capabilities and their fallbacks, as the adapters stood on 2027-01-02. Each fallback is Proposed.

| Capability a stage needs | Tools that lack it | The same result, another way |
|---|---|---|
| `hooks`: format the edited files, the Git and ownership guards, the checks at hand-back | OpenCode; and any tool whose project hooks stay off until the person trusts the folder ([REQ-T13-09](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md), criterion 3) | The engine runs the same `hscaffold hook` steps at the end of each agent's run in its worktree: the format, the checks of the touched layers and the ownership guard on the files the run changed; the Git hooks of `hscaffold git-hook` keep the Git guards; a file outside the task's files fails the hand-back |
| Each tool's own hook files naming their tool and a hook of the catalogue | Antigravity CLI, whose hooks file calls a name that is no hook of the catalogue, and each tool whose hook command names no tool | Every generated hook file calls `hscaffold hook <name> --tool <id>` with a name of the catalogue ([REQ-T13-01](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)), and the hook packs of [REQ-T01-12](../../t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md) have a surface for each tool, OpenCode's being the end-of-run checks above |
| `skills` | OpenCode | The harness commands as the tool's custom commands, with the same text |
| `commands` | Codex, Antigravity CLI | The harness commands as skills, with the same text |
| `structured-output` | Codex, Gemini CLI, Cursor, Antigravity CLI, OpenCode | The answer read from the last text of the run and validated against the same schema; on a mismatch, one more turn quoting the error, then the run fails as a wrong answer does ([REQ-T06-20](../../t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)) |
| `tool-limits` | Codex, Cursor, Antigravity CLI, OpenCode | The tool's permissions file denies the forbidden actions, and the hand-back refuses a change the agent's tools did not allow, such as any file change by a read-only agent |
| `permissions` | Antigravity CLI, which has no project permissions file | The same refusals from the hooks that the tool runs, and the end-of-run checks above |
| The status line ([REQ-T13-06](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-06-the-status-line.md)) | Every tool but Claude Code as written; Gemini CLI has none; Antigravity CLI and Grok Build only in the person's own settings | `hscaffold status-line` written into the project settings of each tool that has the setting there, Codex included; where it is only in the person's settings, which the engine never writes ([REQ-T13-04](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md)), `hscaffold doctor` prints the one line to add; where the tool has none, the same line heads each progress report of a run |
| The role guard of the agents in CI ([REQ-T13-05](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md)) | Every tool but Claude Code as written | A CI settings or hooks file with the role guard for each tool that reads one; for the others, the role's allowed tools checked by the engine on the run's changes and commands before anything of the run is kept, the same deny list refused by the tool's permissions |
| The sandbox of writing runs ([REQ-T13-15](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md)) | Every tool but Claude Code and Codex | Each tool's own sandbox where its documentation gives one to a headless run; elsewhere the run starts in its worktree with an environment that holds only what the run needs, and the hand-back fails when a file outside the worktree changed |
| Token counts of a run | Cursor | The counts estimated from the text sent and received, marked as estimated in the journal and in the efficiency report |
| `mcp-client` | Each tool whose adapter declares no MCP client, though the engine writes its MCP file | The capability declared for every tool whose MCP file the engine writes; for a tool with none, the read-only views of the MCP server reached through the commands that serve them ([REQ-T06-24](../../t06-orchestrator/requirements/req-t06-24-the-read-only-hscaffold-mcp-server.md)) |
| The rule layout | Antigravity CLI, OpenCode | The rules rendered into `.agents/rules/` for Antigravity CLI and into `AGENTS.md` for OpenCode, as for the common layer |
| The transcripts an efficiency report reads ([UC-F7-06](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)) | Every tool, the interface having no reader | A transcript reader for each tool that keeps one; for the others, the events of the run's own output, which the engine keeps with the run journal |
| `rate-limit-answer` | Every tool | A run that fails with no answer, then another of the same tool within a minute, holds the new starts of that tool for the hold of [REQ-T06-09](../../t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md), as a told rate limit does; the lack stays listed until a recorded answer of the tool exists (T9.20) |
| The write approval of a file a rule or a pack requires | Every tool folder but `.claude/` | Every chosen tool's folder accepted, as `.claude/` is |

What stays a reported lack, because nothing outside the tool can give it (Proposed):

| Lack | Why no tool-neutral way replaces it |
|---|---|
| `headless`, for a tool with no way to run an agent without a person | The engine can only start an agent through the tool; the run is refused, as today ([REQ-T05-07](req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), criterion 6, [Q9](../../../07-questions/q9-cursor-headless-runs.md)) |
| `tiers` and `reasoning-levels`, where the tool or the provider has one model or no level | A model or a level the provider does not offer cannot be chosen; every tier runs on the model there is |
| `turn-limit` | The engine's time limit stands in for the turns, but cannot count a turn the tool does not report |
| A sign-in for agents in CI, where the tool documents none (Antigravity CLI) | No agent of that tool can be started in CI ([REQ-T13-09](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md), criterion 7); the pipeline uses another chosen tool, or none |
| A confinement of the writes of a run while it runs, where the tool has no sandbox and the system offers none | Checked after the run by the hand-back, never prevented during it |
| The desktop capabilities of [REQ-T05-13](req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md) | They belong to the two desktop apps, not to the six command-line tools, and keep their own lacks |

1. Given each supported tool and `agents-md`, each with a stand-in executable, when the stages of P0 to P9 that start or configure an agent run (the setup, the adoption, the specifications, the rules, the tickets, the board, the QA fleet, the interview), then each gives the same result as with Claude Code: the same files written for the same surfaces, the same verdicts and the same refusals.
2. Given each row of the first table and each tool of its second column, when the contract suite runs, then one test proves the fallback gives the result the capability would, and fails when the fallback is removed.
3. Given a capability an adapter neither implements, nor replaces by a fallback, nor lists among the lacks of the second table, when the contract suite runs, then it fails and names the adapter and the capability.
4. Given a fallback in use, when `hscaffold doctor` runs and when a run starts, then each says which capability is replaced and how, beside the lacks that stay ([REQ-T05-07](req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), criterion 3).
5. Given OpenCode and a worker that writes an unformatted file and a file of another task, when its run ends, then the file is formatted and the hand-back refuses the other task's file, as the hooks do on Claude Code.
6. Given a tool with no structured output and a typed call, when its answer is a valid profile, plan or verdict in text, then the call returns the same typed answer as a tool with structured output, and a wrong answer fails the same way.
7. Given each tool in CI, when an agent of a role calls a tool outside its list, then the call or its result is refused, as with Claude Code.
8. Given a project with none of the new keys and Claude Code chosen, when its tests run, then they pass unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Stages of P0 to P9 that give another result on one tool: 0. Fallbacks without a test per tool: 0. Lacks outside the second table: 0.

## 🚦 Priority

Must, before the 1.0.0 release ([D65](../../../06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)).

## 🔗 Capabilities served

[F1 Project setup](../../../02-functional/f01-project-setup/README.md), [F2 Project adoption](../../../02-functional/f02-project-adoption/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [T6 Orchestrator](../../t06-orchestrator/README.md), [T13 AI tool settings and hooks](../../t13-ai-tool-settings-and-hooks/README.md).

## 🧪 Tests

The contract suite of `tests/contract/ai/`, run once per tool with its stand-in executable, gains one test per fallback and per tool, and a parametrised run of each stage on the seven tool IDs, on Windows, macOS and Linux. A run with each real tool answering a fixed prompt is kept out of the default CI.

## ❓ Open questions

[Q9](../../../07-questions/q9-cursor-headless-runs.md): Cursor's headless runs. [Q10](../../../07-questions/q10-hooks-on-windows.md): the hooks on Windows.

---

⬅️ [REQ-T05-15 The neutral agent pack is rendered into every adapter](req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md) · ⬆️ [Up](README.md)
