🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F5-09 The machine is never saturated

# 📏 BR-F5-09 The machine is never saturated

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The machine is never saturated: the engine limits the agents at once, the CPU and the memory in use, and the heavy runs, and starts no new agent over a limit.

## 💭 Why

A laptop that freezes fails the checks on load and costs the person's time. SimpleERP's owner asked that it never be saturated, and a run of several tickets multiplies the agents.

## 🔎 Examples

| Case | Result |
|---|---|
| A wave of ten tasks, `max-agents` 8 | Eight run, two wait |
| Memory in use over the limit | No new agent starts until it drops |
| Two tickets running the code checks, `heavy-slots` 2 | Both run, a third waits |
| A running agent when a limit is passed | Never killed, only no new start |

## 📍 Applies to

- [📝 UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📝 UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)
- [📝 UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)
- [📝 UC-F5-10](../../../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)

## 🚧 Exceptions

None.

## 🎛️ Configurable

Yes: `orchestrator.max-agents` (default 8, Proposed), `orchestrator.max-cpu-percent`, `orchestrator.max-memory-percent`, `orchestrator.heavy-slots` (default 2). See [REQ-T06-08](../../../03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md).

## ❓ Open questions

- Cost limits: [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md).

---

⬅️ [BR-F5-08 The start rule](br-f5-08-the-start-rule.md) · ⬆️ [Up](README.md) · ➡️ [BR-F5-10 Each agent kind runs on its tier](br-f5-10-each-agent-kind-runs-on-its-tier.md)
