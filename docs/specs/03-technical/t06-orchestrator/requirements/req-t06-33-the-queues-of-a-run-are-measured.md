🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-33 The queues of a run are measured

# 📌 REQ-T06-33 The queues of a run are measured

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 🗣️ Statement

The orchestrator must record how long each check ran and waited for a heavy-work slot, each hand-back check that gave
up waiting, the wait of each agent in the throttle and each distinct reason the start rule refused an approved ticket, and
the efficiency report must give the time from a plan's approval to its first build run.

## 💭 Why

A wait that is not recorded cannot be shortened. Approved tickets waited hours or days for their first run with no
event saying why ([efficiency of P5](../../../../tickets/HARNESS-EFFICIENCY-P5.md), LV-P5-09; [of P9](../../../../tickets/HARNESS-EFFICIENCY-P9.md), LV-P9-13), and the checks outgrew their time
cap on loaded machines ([L-157](../../../../tickets/LESSONS.md#l-157), [L-209](../../../../tickets/LESSONS.md#l-209)). The report of a run shows a waiting agent only while it
waits ([REQ-T06-28](req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md)) ([D67](../../../06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)).

## ☑️ Acceptance criteria

1. Given a done check, when it ends, then each check of the verdict file ([REQ-T06-12](req-t06-12-the-done-check-writes-one-verdict-file.md)) holds its start, its end, its duration and the time it waited for a heavy-work slot, zero when it did not wait.
2. Given a hand-back check that gives up waiting for a slot ([REQ-T06-31](req-t06-31-heavy-checks-never-wait-on-themselves-and-keep-their-temporary-files-with-their-run.md), criterion 3), when it lets the worker go, then an event of the run names the task and the time waited.
3. Given an agent that waited in the throttle, for a cap, the starts of the minute or a hold, when it starts, then the run's journal keeps how long it waited and why, after the run too.
4. Given an approved ticket that the start rule refuses ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)), when it is refused, then an event of its `PROGRESS.md` holds the reason, once per distinct reason: the same refusal again writes nothing ([REQ-T01-03](../../t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)). (Proposed) A reason is distinct by what holds the ticket, the rule and the other tickets or files it names, never by a time or a count.
5. Given the facts of a phase ([UC-F7-06](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)), when the collector reads them, then each ticket has the time from the approval of its plan to the start of its first build run, with the reasons recorded between the two, and `not known` when either time is missing.
6. Given any of these records, when a run happens, then its steps, its verdicts and its exit codes are those of today ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Checks of a verdict without their times: 0. Events repeated for one unchanged refusal: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md)

## 🧪 Tests

Stand-in runs with two checks sharing one slot, a hand-back check held past its wait, agents held by each cap and by a
hold, a ticket refused twice for one reason and then for another, and the collector on a sample phase. On Windows, macOS
and Linux ([P9](../../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md), ticket T9.73).

## ❓ Open questions

None.

---

⬅️ [REQ-T06-32 The push run reuses the passing verdict of the ticket's own tree](req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-34 Between full runs only what a fix changed is verified](req-t06-34-between-full-runs-only-what-a-fix-changed-is-verified.md)
