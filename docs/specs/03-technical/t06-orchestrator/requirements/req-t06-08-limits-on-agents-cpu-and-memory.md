🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-08 Limits on agents, CPU and memory

# 📌 REQ-T06-08 Limits on agents, CPU and memory

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The orchestrator must keep the number of agents at once, the CPU and the memory of the machine under their limits, and must not start a new agent while a limit is reached.

## 💭 Why

[BR-F5-09](../../../02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md): several tickets run at once and each agent may start heavy checks. In SimpleERP a load of 100 to 150 on 22 cores filled the memory and the swap (TKT-27 there). The limits keep a laptop usable, and several runs of one repository share them.

## ☑️ Acceptance criteria

1. Given `orchestrator.max-agents` (default 8, Proposed), when more tasks are ready, then no more than that number of agents run at once.
2. Given `orchestrator.max-cpu-percent` and `orchestrator.max-memory-percent` (Proposed, defaults 85 and 80), when the machine is above one, then no new agent starts until it drops, and a running agent is never stopped for it.
3. Given `orchestrator.heavy-slots` (default 2, Proposed), when more fixed commands that build or test are ready, then no more than that number run at once, across every run of the same repository.
4. Given two ticket runs on one repository, when both start agents, then both share the same limits and the same slots, held in lock files of the Git directory that the system releases when a process dies.
5. Given an agent waits for a slot, when the report is printed, then it shows it as waiting and why ([S-F5-01](../../../02-functional/f05-tickets/screens/s-f5-01-progress-report.md)).
6. Given a limit is read on Windows, macOS and Linux, when the machine line is built, then the figures come from the same library of the engine and are `not known` only if the system gives none.

## 📊 Measure

Agents above the limit at any moment: 0. Starts while a limit is reached: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md).

## 🧪 Tests

A stand-in meter feeds the orchestrator a memory above the limit and checks that no agent starts, then a drop and a start; two stand-in runs share the slots; the lock is released after a killed holder. On Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T06-07 Timings, tokens and costs of each run](req-t06-07-timings-tokens-and-costs-of-each-run.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-09 One credit check shared by every session](req-t06-09-one-credit-check-shared-by-every-session.md)
