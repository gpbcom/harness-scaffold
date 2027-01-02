🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-02 Agents started through the AI coding tool adapter

# 📌 REQ-T06-02 Agents started through the AI coding tool adapter

**Status:** ✅ specified

**Built:** ⬜ not yet: `orchestrator.agent-timeout-s`.

## 🗣️ Statement

The orchestrator must start every agent through the adapter of the project's AI coding tool, in its headless mode, with the agent kind's tier, the tool limits of its task and the output it must return, and must read the answer back.

## 💭 Why

[D13](../../../06-decisions/technical/d13-engine-orchestrator.md): Codex, Gemini CLI and Cursor have no workflow engine, so the engine starts each agent itself (`claude -p`, `codex exec`, `gemini -p`), with each tool's model and tool limits. The behaviour is the same for every tool, and it is tested once ([REQ-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)).

## ☑️ Acceptance criteria

1. Given a task of agent kind `implementer`, when it starts, then the orchestrator builds an `AgentRequest` ([I-T06-01](../../../03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)) and asks the adapter for the command line, and no orchestrator code names a tool.
2. Given the planner and the reviewer, when their requests are built, then their tier is the strongest, and the workers' is the mid tier ([BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)).
3. Given a read-only agent kind, when its command is built, then its tool limits allow only reading, searching and listing, and a one-off call runs it in a throwaway worktree ([REQ-T06-23](../../../03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)).
4. Given the tool is not installed or not signed in, when a run starts, then it does not start, and the message names the tool and the way to fix it ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
5. Given an agent returns no result, or output the adapter cannot read, when the run reads it, then the task is retried once, and if it is silent again it is `failed`, never read as a pass (as the retry of the source project's runner).
6. Given an agent runs longer than `orchestrator.agent-timeout-s` (Proposed), when the time passes, then its process group is stopped and the task is `failed` with the reason.

## 📊 Measure

Agents started without going through an adapter: 0. Runs that report a lack of the tool before starting: 100 % of the cases of the contract suite.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F2 Project adoption](../../../02-functional/f02-project-adoption/README.md), [F4 Specifications](../../../02-functional/f04-specifications/README.md), [F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md).

## 🧪 Tests

The run contract is tested against a stand-in executable per tool that records its arguments and prints a canned answer, on Windows, macOS and Linux. The stand-in is also run without answer, with a malformed answer and with a delay, to test the retry and the timeout.

## ❓ Open questions

[Q9](../../../07-questions/q9-cursor-headless-runs.md): how an agent is started with Cursor.

---

⬅️ [REQ-T06-01 Task graph run in waves with file ownership](req-t06-01-task-graph-run-in-waves-with-file-ownership.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-03 Fixed commands run by the engine, their exit code deciding](req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md)
