🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › ⚙️ [Technical](README.md) › 📜 D41 One credit check shared by every session

# 📜 D41 One credit check shared by every session

**Status:** ✅ decided by the owner on 2026-12-08, answering [Q11](../../07-questions/q11-cost-limits-of-agent-runs.md)

## 🗺️ Context

Several ticket runs start agents at once ([D33](../product/d33-as-many-tickets-at-once-as-allowed.md)), each in its own session of the AI coding tool, and each session draws on the same account of the same provider. Each run keeps under its own limits ([REQ-T06-08](../../03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md)), but none knows what the others ask of the provider, so together they can pass its rate limit and get HTTP 429 answers. The owner asked for a "cross sessions credit check to avoid overloading LLM provider APIs (and therefore HTTP 429 errors)".

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **One credit check shared by every session of the machine, in the orchestrator, and a shared throttle in the bootstrap harness now** | No session starts an agent the provider cannot take, and a 429 met by one session holds the others too. The state is shared through lock files, as the slots of REQ-T06-08 are |
| A check per run only | Simple, but two runs still overload the provider together |
| No check: the tools retry on a 429 | Nothing to build, but agents fail or stall and a run's time is lost |

## 🔑 Choice

The orchestrator keeps one credit check per provider, shared by every session and every run of the machine: before an agent starts, it takes a share of the provider's budget of requests and tokens per minute, and waits when the budget is spent. When an agent meets a rate-limit answer (HTTP 429, or the tool's own message for it), every session holds its new agents until the delay the provider gives, or a back-off when it gives none ([REQ-T06-09](../../03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)). A running agent is never stopped for it. The budgets are set in `harness.yaml`, per provider (Proposed).

The per-run and per-ticket cost limit that Q11 proposed is kept, off by default ([REQ-T06-07](../../03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md), Proposed).

The bootstrap harness of this repository ([D34](d34-bootstrap-harness-copied-from-simpleerp.md)) gets a shared throttle now: the workflows of its ticket runs take a slot of one throttle, held in lock files of the Git directory, before they start an agent, and hold back after a rate-limit answer.

## 🖋️ Decided by

The owner, on 2026-12-08, in `IDEAS.md` and in the answer "Both" to the question of whether the orchestrator, the bootstrap harness or both get the check.

## 🌱 Consequences

- [❓ Q11](../../07-questions/q11-cost-limits-of-agent-runs.md) is answered.
- [📌 REQ-T06-09](../../03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) requires the check, and T5.14 of [P5](../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md) builds it.
- The progress report shows an agent that waits for credit and why ([S-F5-01](../../02-functional/f05-tickets/screens/s-f5-01-progress-report.md)).
- The bootstrap harness gets its throttle on a `feature/harness-*` branch with its test and its rule (TKT-22).

## 🔗 Related

[D13 The engine orchestrates the agents](d13-engine-orchestrator.md), [T6 Orchestrator](../../03-technical/t06-orchestrator/README.md)

---

⬅️ [D38 Data names in kebab-case, Python names in snake_case](d38-kebab-case-data-names.md) · ⬆️ [Up](README.md) · ➡️ [D42 CI minutes spent where they find faults](d42-ci-minutes-spent-where-they-find-faults.md)
