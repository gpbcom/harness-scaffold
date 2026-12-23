🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-07 Timings, tokens and costs of each run

# 📌 REQ-T06-07 Timings, tokens and costs of each run

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The orchestrator must record, for each run, the start and end of every task, the tokens each task used per model, each API call counted once, and the cost when the tool reports one, and must write `not known` where the tool gives no figure.

## 💭 Why

The efficiency report of a phase ([UC-F7-06](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)) is written from facts, and the person needs to see what a run costs ([S-F5-01](../../../02-functional/f05-tickets/screens/s-f5-01-progress-report.md)). A tool that bills per seat reports no cost, and the engine must not invent one.

## ☑️ Acceptance criteria

1. Given a run, when each task ends, then its start, end and duration in UTC are in the journal ([E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md)).
2. Given an agent's output reports tokens, when the adapter reads it, then the counts are stored per model, and one API call that appears twice in the output is counted once.
3. Given a tool that reports no tokens or no cost, when the figures are recorded, then they are `not known` and are never replaced by an estimate.
4. Given the run is resumed, when the figures are summed, then the tokens of the run before the stop are kept.
5. Given the timings, when `PROGRESS.md` is written, then it holds each run's timings and tokens as a table, and `hscaffold rule efficiency` reads them.
6. Given a limit on tokens or cost is set, when it is reached, then the run pauses (Proposed, [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md)); with no limit set, nothing stops it.

## 📊 Measure

Calls counted twice: 0. Invented figures: 0. Tasks without a start and an end in the journal: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md).

## 🧪 Tests

The adapter's `read_output` is tested on recorded outputs of each tool, with a duplicated call and with no token field, and the journal on a resumed stand-in run.

## ❓ Open questions

[Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md): limits on the tokens or money a run, a ticket or a phase may spend.

---

⬅️ [REQ-T06-06 Progress report every two minutes](req-t06-06-progress-report-every-two-minutes.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-08 Limits on agents, CPU and memory](req-t06-08-limits-on-agents-cpu-and-memory.md)
