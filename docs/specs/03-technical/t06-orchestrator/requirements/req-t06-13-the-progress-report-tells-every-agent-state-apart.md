🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-13 The progress report tells every agent state apart

# 📌 REQ-T06-13 The progress report tells every agent state apart

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The progress report must tell apart every state of an agent and of a run: live, working, stopped, deadlocked, silent, capped and failed, each from its own evidence, and one agent's failure must mark that agent and never the run.

## 💭 Why

The report is how the person sees a run move ([REQ-T06-06](../../../03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), [UC-F5-10](../../../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)). A run waiting on one long tool call looked dead, one agent's failure marked the whole run, and a stopped run looked live. Each state needs its own evidence.

## ☑️ Acceptance criteria

1. Given a run that waits on one long tool call, when a report is printed, then it is live as long as the call is within its timeout.
2. Given one agent that fails, when the report is printed, then that agent is marked failed and the run is not.
3. Given a working agent, when its time is shown, then it runs from its first row of the journal.
4. Given an open ticket whose run is not live, when the report is printed, then it shows stopped.
5. Given a run stopped by hand, when the person records it (`hscaffold ticket status --stopped`, Proposed), then the journal holds the stop and the next report shows it.
6. Given a ticket with no pull request number, when the report is printed, then the pull request line is not shown.
7. Given an agent with a turn limit, when the report is printed, then its turns are counted against the limit and shown as capped when it reached it ([REQ-T06-18](../../../03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)).
8. Given agents that block each other or that have not written for longer than a set time (Proposed: `orchestrator.silent-after-s`), when the report is printed, then they are shown as deadlocked or silent ([REQ-T06-10](../../../03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md)).
9. Given a run that shows none of these states, when the report is printed, then it is the report of [REQ-T06-06](../../../03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md), unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Reports that mark a run failed for one agent's failure: 0. Open tickets with no live run shown as live: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md).

## 🧪 Tests

A report built from journals of each state, with an injected clock and a stand-in runner, on the three systems ([P5](../../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md), ticket T5.25).

## ❓ Open questions

None.

---

⬅️ [REQ-T06-12 The done check writes one verdict file](req-t06-12-the-done-check-writes-one-verdict-file.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-14 The engine runs versioned workflow packs](req-t06-14-the-engine-runs-versioned-workflow-packs.md)
