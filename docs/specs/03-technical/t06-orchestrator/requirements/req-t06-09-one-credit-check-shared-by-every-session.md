🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-09 One credit check shared by every session

# 📌 REQ-T06-09 One credit check shared by every session

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The orchestrator must keep, for each provider of the AI coding tools, one credit check shared by every session and every run of the machine, and must not start an agent the provider's rate limit cannot take, so that agents do not meet HTTP 429 answers ([D41](../../../06-decisions/technical/d41-one-credit-check-shared-by-every-session.md)).

## 💭 Why

[D41](../../../06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), answering [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md): several runs start agents at once on the same account of the same provider. Each keeps under its own limits ([REQ-T06-08](req-t06-08-limits-on-agents-cpu-and-memory.md)), but together they pass the provider's rate limit, and an agent that meets a 429 fails or stalls.

## ☑️ Acceptance criteria

1. Given `orchestrator.credit` in `harness.yaml`, per provider, with a budget of requests and of tokens per minute (Proposed keys and defaults), when an agent is ready, then it starts only when its share of the budget is free, and waits otherwise.
2. Given two sessions of the AI coding tool, each running a ticket on the same machine, when both start agents, then both draw on the same budget, held in lock files that the system releases when a process dies (Proposed: under the user's folder, so that runs of several repositories share it).
3. Given an agent meets a rate-limit answer (HTTP 429, or the tool's own message for it), when the orchestrator reads it, then no session starts a new agent for that provider until the delay the provider gives has passed, or a back-off that doubles from 30 seconds up to 10 minutes when it gives none (Proposed).
4. Given an agent that runs, when the budget is spent or a rate-limit answer is met by another agent, then the running agent is never stopped for it.
5. Given an agent waits for credit, when the report is printed, then it shows it as waiting, the provider and why ([S-F5-01](../../../02-functional/f05-tickets/screens/s-f5-01-progress-report.md)).
6. Given no `orchestrator.credit` key, when a run starts, then the check still holds the new agents after a rate-limit answer, and takes no budget before it (Proposed).

## 📊 Measure

Agents failed by a 429 in a run of two tickets at once against a stand-in provider limited to half their load: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md).

## 🧪 Tests

A stand-in provider that answers 429 above a set rate: two stand-in runs share the budget and no agent fails; a 429 met by one run holds the other's next agent for the given delay; the lock is released after a killed holder. On Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T06-08 Limits on agents, CPU and memory](req-t06-08-limits-on-agents-cpu-and-memory.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-10 Blocking findings reach the owners of their files](req-t06-10-blocking-findings-reach-the-owners-of-their-files.md)
