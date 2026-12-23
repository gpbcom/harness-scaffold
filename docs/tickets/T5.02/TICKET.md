# 🎫 T5.02: Agent runs through each AI coding tool's headless mode

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.02](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S14](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14), no fixed dates (sprints are ordering groups): The engine runs a graph
- **Epic:** [E5.1 Orchestrator](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the engine that runs a task graph in waves through an AI coding tool, in worktrees, with a journal and a report

## 🔭 What it delivers

- The agent run contract implemented through each AI coding tool adapter: the orchestrator builds an `AgentRequest`, asks the adapter for the command line and reads the answer back, with no orchestrator code naming a tool, as [REQ-T06-02](../../specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md) and [I-T06-01](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md) state.
- The command line of each tool: `claude -p` for Claude Code, `codex exec` for Codex and `gemini -p` for Gemini CLI, as [REQ-T05-02](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md), [REQ-T05-03](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-03-codex.md) and [REQ-T05-04](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md) state, through `headless_command(request)` of [I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).
- The tier of the agent kind mapped to the tool's model (`model_for_tier`), the planner and the reviewer on the strongest tier and the workers on the mid tier, as [BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) states.
- The tool limits of the task (a read-only agent kind may only read, search and list) and the expected output read back, as [REQ-T06-02](../../specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md) states.
- Cursor / Grok Build runs agents through its command-line agent (`grok -p`) when it is installed, its configuration being full either way, and the absence of the agent is reported, as [REQ-T05-05](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md) and [REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) state (Proposed until [Q9](../../specs/07-questions/q9-cursor-headless-runs.md) is answered).
- A tool that is not installed gives a reported error naming the tool and the fix, not a crash.
- The code is in `src/hscaffold/orchestrator/agent_runs/` and `src/hscaffold/adapters/ai/{claude_code,codex,gemini,cursor}/`, with its tests in `tests/orchestrator/agent_runs/` and `tests/contracts/ai_adapters/headless/`, as the roadmap row says and the [repository layout](../../specs/03-technical/repository-layout.md) places the orchestrator.

## 📚 Features, use cases and business rules

- [📏 BR-F5-10 Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [📝 UC-F5-04 Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T06-02 Agents started through the AI coding tool adapter](../../specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md): the request built from the task, the tier, the tool limits, the output read back, the missing tool reported.
- [🔌 I-T06-01 Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): `AgentRequest`, `AgentResult`, `run_agent` and its errors `SEAgentUnavailable`, `SEAgentTimeout` and `SEAgentOutputUnreadable`.
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): `check_available`, `model_for_tier` and `headless_command` of each adapter.
- [📌 REQ-T05-02 Claude Code](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md): `claude -p` with the model of the tier, the read tools only and the output format read back.
- [📌 REQ-T05-03 Codex](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-03-codex.md): `codex exec` with the model of the tier and the tool limits Codex offers.
- [📌 REQ-T05-04 Gemini CLI](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md): `gemini -p` with the model of the tier and the tool limits Gemini CLI offers.
- [📌 REQ-T05-05 Cursor](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md): agent runs through the command-line agent when installed, the lack reported when not.
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): a tool with no headless mode does not start a run and the message names the tool and the lack.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/orchestrator/` holds the task graph, agent runs, worktrees, hand-offs, journal and progress.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds the agent run through the adapters, with no terminal view.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the contract suite runs on Windows, macOS and Linux against a stand-in executable per tool (NFR-PLAT-01, NFR-PLAT-09).

## ☑️ Acceptance criteria

1. **Given** a task of agent kind `implementer`, **when** it starts, **then** the orchestrator builds an `AgentRequest` and asks the adapter for the command line, and no orchestrator code names a tool. ([📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
2. **Given** the planner and the reviewer, **when** their requests are built, **then** their tier is the strongest and the workers' is the mid tier, each mapped to the tool's model by its adapter. ([📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
3. **Given** a stand-in executable for Claude Code, Codex and Gemini CLI, **when** the contract suite runs, **then** the command line is `claude -p`, `codex exec` and `gemini -p`, with the model of each tier, the tool limits and the output read back. ([📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
4. **Given** a read-only agent kind, **when** its command is built, **then** its tool limits allow only reading, searching and listing. ([📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
5. **Given** a tool that is not installed or not signed in, **when** a run starts, **then** it does not start, and the message names the tool and the way to fix it, with no crash. ([📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
6. **Given** Cursor's command-line agent is installed, **when** a run is requested, **then** the adapter builds its command line and the agent runs through it, and **given** it is not installed, **then** a run naming Cursor refuses to start and says why, while its configuration stays full. ([📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
7. **Given** the contract suite and its stand-in executables, **when** it runs on Windows, macOS and Linux, **then** it passes on the three systems. ([📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))

## 🚫 Out of scope

- The task graph and waves, and the fixed commands, see [T5.01](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14).
- Worktrees and hand-offs, see [T5.03](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14).
- The journal and the resume, see [T5.04](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14).
- The model catalogue per provider and the reasoning levels, see [T5.16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- The retry of an agent that ends without its result and the verdict file, see [T5.24](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The progress report, the limits on agents and the credit check, see [T5.05](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15) and [T5.14](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).

## 🧐 Assumptions

- The roadmap row names I-T06-01, REQ-T06-02, REQ-T05-07, Q9 and no business rule or use case; BR-F5-10 and UC-F5-04 are linked because REQ-T06-02 cites BR-F5-10 and the run of a ticket in waves is the use case the agent runs serve.
- The adapter pages REQ-T05-02 to REQ-T05-05 and I-T05-01 are linked because they state the command line, the tier mapping and `headless_command` of each tool.
- Cursor's `grok -p` command line and the whole Cursor row are Proposed until [Q9](../../specs/07-questions/q9-cursor-headless-runs.md) is answered, and REQ-T05-05 states no arguments for it; the stand-in is built to the contract only.
- The real Claude Code run that answers a fixed prompt is Proposed in the roadmap and kept out of the default CI; it is not an acceptance criterion here.
- REQ-T06-02 criteria 5 and 6 (the retry once and `orchestrator.agent-timeout-s`) are Proposed and the retry belongs to T5.24, so they are not criteria of this ticket.
- The tier mapping is the first catalogue of each provider, taken by T5.16, so the models of the tiers are left to the adapters' contract and none is named here.
- The specifications are Proposed, so the ticket keeps their wording as it stands until the owner confirms them.
