🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🪝 [T13 AI tool settings and hooks](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T13-15 Writing Claude Code runs go through the tool's sandbox

# 📌 REQ-T13-15 Writing Claude Code runs go through the tool's sandbox

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

When the orchestrator starts a Claude Code agent that may write, it must turn on the tool's own Bash sandbox for that run, writes limited to the agent's worktree and the network to the hosts the run needs, as the Codex adapter already runs its writing agents in `workspace-write`; and where the sandbox cannot run, the lack must be reported and the run go on under today's guards unless the project asks for the sandbox to be required ([D61](../../../06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).

## 💭 Why

Codex agents run in its sandbox: read-only for a run that writes nothing, `workspace-write` otherwise. Claude Code agents run with `--allowedTools`, the `deny` list and the hooks, and no sandbox. Anthropic advises testing agents "in sandboxed environments, along with the appropriate guardrails" (<https://www.anthropic.com/engineering/building-effective-agents>). Claude Code's own sandbox "is off until you turn it on", limits what shell commands write and reach, and "isn't a security boundary": hooks and local MCP servers run outside it (<https://code.claude.com/docs/en/sandboxing>). It is one more layer, not a replacement of the guards of [REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).

## ☑️ Acceptance criteria

1. Given a Claude Code agent run that may edit, write or run a shell command, when the adapter starts it, then it passes the sandbox settings to that run only, through the tool's documented way of giving settings to one headless run (Proposed: `--settings`, checked when the ticket starts), with writes allowed in the agent's worktree and the tool's temporary folder only.
2. Given the run's network, when the sandbox settings are written, then the hosts allowed are the project's Git host and the package indexes the chosen language packs declare (Proposed: a list in each pack's data), and nothing else.
3. Given a run of the planner or the reviewer, when it starts, then it stays read-only by its tool list, as today.
4. Given Windows without WSL2, a Linux without the sandbox's packages, or a sandbox that fails to start, when a writing run starts, then the lack is reported at the start of the run and in `hscaffold doctor` ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)), and the run goes on under the guards of today; with `orchestrator.sandbox: required` (Proposed), the run is refused instead.
5. Given a command blocked by the sandbox, when the agent's run ends, then the journal records it as a hook refusal is recorded ([REQ-T06-27](../../../03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md)).
6. Given the person's own interactive sessions, when the harness is installed, then the project's settings file does not turn the sandbox on, since the tool reads sandbox settings from the user's and the local settings, which the engine never writes ([REQ-T13-04](req-t13-04-personal-settings-are-never-written-into-the-project.md)); `hscaffold doctor` says whether it is on and the user manual says how to turn it on.
7. Given a project with none of the new keys, when tickets run on Linux or macOS with the sandbox available, then the same tests pass as before, with the sandbox on.
8. Given another supported tool, when one of its agents that may write starts, then the tool's own sandbox is used where its documentation gives one to a headless run, as Codex's `workspace-write`, and otherwise the fallback of [REQ-T05-16](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md) applies: the run in its worktree with only the environment it needs, and the hand-back failing on a file changed outside it (Proposed, [D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)).

## 📊 Measure

Writing Claude Code runs started without the sandbox where it is available, or without a reported lack where it is not: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md), [T8 Credentials and safety](../../../03-technical/t08-credentials-and-safety/README.md).

## 🧪 Tests

The adapter's contract test checks the command line and the settings of a writing run and of a read-only run; on Linux and macOS a real sandboxed run that tries to write outside its worktree and to reach an unlisted host is blocked; on Windows the lack is reported; `orchestrator.sandbox: required` refuses a run where the sandbox cannot start.

## ❓ Open questions

None.

---

⬅️ [REQ-T13-14 MCP servers are checked before they are written](req-t13-14-mcp-servers-are-checked-before-they-are-written.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T13-16 Every registered command is in the catalogue or on the list of plumbing commands](req-t13-16-every-registered-command-is-in-the-catalogue-or-on-the-list-of-plumbing-commands.md)
