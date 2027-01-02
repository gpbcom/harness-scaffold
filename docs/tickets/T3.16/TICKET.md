# 🎫 T3.16: Progress report states and turn counts

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.16](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09), no fixed dates (sprints are ordering groups): Rules, enforcement, the specifications folder, packs and the bootstrap harness fixes
- **Epic:** [E3.4 Bootstrap harness V2](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the fixes of the harness that builds this repository (routing of blocking findings, one verdict file, progress states, a verified assignee, the plan from the planner's answer, board updates, provider-neutral constants, a shared credit check, finish rebuilt on `origin/develop`), bootstrap harness only, removed after P5

## 🔭 What it delivers

- The 2-minute progress report of the bootstrap harness tells every agent state apart (live, working, stopped, deadlocked, silent, capped, failed), each from its own evidence, as [REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md) states.
- A run waiting on one long tool call is live within the timeout of the call, and one agent's failure marks that agent and never the run.
- A working agent's time runs from its first row of the journal, and an open ticket whose run is not live shows stopped.
- A run stopped by hand is recorded in the journal and the next report shows it, and the pull request line is shown only when the ticket has a pull request number.
- An agent's turns are counted against its limit and shown as capped at the limit, as [REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md) states.
- Agents that block each other or have been silent for longer than a set time are shown as deadlocked or silent, as [REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md) states.
- The code is in `.claude/scripts/bootstrap_harness/reports/progress/`, with its tests in `tests/harness/progress/`, as the roadmap row says.

## 📚 Features, use cases and business rules

- [📝 UC-F5-10 Follow the progress of the runs](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)
- [📌 REQ-T06-13 The progress report tells every agent state apart](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md)
- [📌 REQ-T06-06 Progress report every two minutes](../../specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md)
- [📌 REQ-T06-18 Each step records its provider, model, reasoning level and turns](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)
- [📌 REQ-T06-10 Blocking findings reach the owners of their files](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md)
- [📜 D34 A bootstrap harness copied from the source project's](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T06-13 The progress report tells every agent state apart](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md): its nine acceptance criteria are the states and evidence the report must show, and its tests are a report built from journals of each state, with an injected clock and a stand-in runner.
- [📌 REQ-T06-06 Progress report every two minutes](../../specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md): the report that stays unchanged for a run showing none of the new states.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the text report of a harness script and no front end.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure of `docs/specs/05-non-functional/`, and the measure of REQ-T06-13 is its own (no run marked failed for one agent's failure, no open ticket without a live run shown as live).

## ☑️ Acceptance criteria

1. **Given** a run that waits on one long tool call, **when** a report is printed, **then** it is live as long as the call is within its timeout. ([📌 REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md))
2. **Given** one agent that fails, **when** the report is printed, **then** that agent is marked failed and the run is not. ([📌 REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md))
3. **Given** a working agent, **when** its time is shown, **then** it runs from its first row of the journal. ([📌 REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md))
4. **Given** an open ticket whose run is not live, **when** the report is printed, **then** it shows stopped. ([📌 REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md))
5. **Given** a run stopped by hand, **when** the person records it, **then** the journal holds the stop and the next report shows it. ([📌 REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md))
6. **Given** a ticket with no pull request number, **when** the report is printed, **then** the pull request line is not shown. ([📌 REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md), [📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md))
7. **Given** an agent with a turn limit, **when** the report is printed, **then** its turns are counted against the limit and shown as capped when it reached it. ([📌 REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), [📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md))
8. **Given** agents that block each other or that have not written for longer than a set time, **when** the report is printed, **then** they are shown as deadlocked or silent. ([📌 REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md), [📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md))
9. **Given** a run that shows none of these states, **when** the report is printed, **then** it is the report it was before, and the existing tests pass as they are. ([📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md))

## 🚫 Out of scope

- The engine's own version of the report, see [T5.25](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).
- The routing of blocking findings and the retry of unfinished agents, see [T3.14](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The done check's verdict file, see [T3.15](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).

## 🧐 Assumptions

- The roadmap row names REQ-T06-13 only; REQ-T06-06, REQ-T06-18, REQ-T06-10 and UC-F5-10 are linked because REQ-T06-13 itself refers to them.
- REQ-T06-13 is Proposed: the command `hscaffold ticket status --stopped` and the setting `orchestrator.silent-after-s` are engine items. The bootstrap harness records a hand stop and sets its silence threshold in its own way, and the ticket fixes no name for them.
- The silence threshold has no value in the specifications; the plan picks the most conservative one (the longest) and records it.
- The ticket changes no screen and no front end, and touches no budget of `docs/specs/05-non-functional/`.
