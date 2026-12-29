🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-28 Running agents and starts per minute are capped across every session of the machine

# 📌 REQ-T06-28 Running agents and starts per minute are capped across every session of the machine

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Before an agent starts, the orchestrator must take one slot of a cap on the agents running and one start of a cap on
the agents started per minute, both shared by every session, run and repository of the machine, must give the slot
back however the agent ends, and must never block the work by its own failure.

## 💭 Why

The credit check of [REQ-T06-09](req-t06-09-one-credit-check-shared-by-every-session.md) budgets requests and tokens
per provider, but an AI coding tool tells the engine neither the tokens an agent will ask for nor the provider's own
budget, so the only figures it can count before a start are the agents. The bootstrap harness counts them: one cap on
the agents running and one on the starts of the last minute, shared by every session of the machine, after several
sessions passed the provider's rate limit together (TKT-35, lesson L-77,
[D41](../../../06-decisions/technical/d41-one-credit-check-shared-by-every-session.md)). A run stopped by hand once kept
four of its ten slots held, since its agents were killed with no stop event (L-161). The one-off agent calls of the
engine take the same slot ([REQ-T06-22](req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
[D63](../../../06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md) carries it into
the engine.

## ☑️ Acceptance criteria

1. Given `orchestrator.throttle.max-running` (Proposed key, default 10 as the bootstrap harness), when two sessions on
   one machine each start agents, then no more than that number run at once across both, and the next agent waits.
2. Given `orchestrator.throttle.max-starts-per-minute` (Proposed key, default 10 as the bootstrap harness) and its window
   `orchestrator.throttle.start-window-s` (default 60), when more agents are ready, then no more than that number start
   in any window, across every session.
3. Given two repositories of the machine with different settings, when their agents wait, then the stricter value of
   each cap and window applies to both: the smallest cap that is not zero, the longest window and back-off.
4. Given a rate-limit answer met by one agent of one repository, when it is read ([REQ-T06-09](req-t06-09-one-credit-check-shared-by-every-session.md),
   criterion 3), then the hold applies to the next agents of every repository of the machine, and an answer met during
   a hold does not lengthen it.
5. Given an agent that holds a slot, when it stops, ends on an API error, outlives `orchestrator.throttle.max-hold-s` (Proposed, default 7,200),
   or its session or holder process dies (`SIGKILL` included), then its slot is free again, held in a lock the system
   releases when its process ends.
6. Given a run stopped by hand, when the stop is recorded ([REQ-T06-13](req-t06-13-the-progress-report-tells-every-agent-state-apart.md),
   criterion 5), then the slot of every agent that the run's journal shows started and not finished is given back, and
   no slot of another run; recorded again, it gives back nothing ([REQ-T01-03](../../t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
7. Given an agent that waits longer than `orchestrator.throttle.wait-limit-s` (Proposed, default 1,500 as the bootstrap harness), or whose slot
   cannot be taken because the throttle itself fails, when the time passes, then it starts anyway with a warning in
   the journal and the report, and a running agent is never stopped by the throttle.
8. Given no `orchestrator.throttle` settings, when a run starts, then no agent takes a slot or a start, and the hold
   after a rate-limit answer still applies, as [REQ-T06-09](req-t06-09-one-credit-check-shared-by-every-session.md)
   criterion 6 says.
9. Given an agent that waits, when the report is printed, then the run's section opens with the agents running, the
   starts of the minute and any hold with who met it, then one line per waiting agent, since when and why
   ([S-F5-01](../../../02-functional/f05-tickets/screens/s-f5-01-progress-report.md)).

## 📊 Measure

Agents running at once beyond the cap, across two stand-in sessions of two repositories: 0. Slots still held one
second after their agent, session or run ended: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md),
[T5 AI coding tool adapters](../../t05-ai-coding-tool-adapters/README.md).

## 🧪 Tests

Two stand-in sessions of two sample repositories, each start agents through the stand-in adapter: they share both caps
and the stricter settings; a killed holder, an ended session, an API error and a recorded hand stop each free exactly
their slots; an agent held past the wait limit starts with a warning; the report names a waiting agent and why. The
parity rows of TKT-35 and `.claude/hooks/throttle.py` turn `carried`. On Windows, macOS and Linux, the lock being the
system's own on each.

## ❓ Open questions

None.

---

⬅️ [REQ-T06-27 Each step records what shaped its agent](req-t06-27-each-step-records-what-shaped-its-agent.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-29 The watch follows a run until it really ends](req-t06-29-the-watch-follows-a-run-until-it-really-ends.md)
