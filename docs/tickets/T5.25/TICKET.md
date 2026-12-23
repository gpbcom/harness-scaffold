# T5.25: Progress states, turn counts and what each step ran on

**Status:** ✅ Done

## Roadmap

- **Ticket:** [T5.25](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): review, push, groups, efficiency, specifications from the interview, workflows as data and parity
- **Epic:** [E5.2 Tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the ticket method on the orchestrator, from open and plan to run, check, review, push approval and finish, with the verified assignee, fix routing, progress states and parity

## What it delivers

- The progress report tells every agent state apart: live within its timeout during a long tool call, stopped, deadlocked, silent and capped, with the turns counted against the limit, in `src/hscaffold/engine/orchestrator/run/progress/` with its tests in `tests/engine/orchestrator/run/progress/`, as [REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md) and [S-F5-01](../../specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md) state.
- One agent's failure marks that agent and never the run, as [REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md) states.
- Each step records its provider, model, reasoning level and turns in the progress file, in `src/hscaffold/module/ticket/timing/` with its tests in `tests/module/ticket/timing/`, compared in the efficiency reports with the cost from the catalogue's prices, as [REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md) states.
- Each agent's instructions end with its turn limit, tied to its setting by a test, as [REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md) states.
- The report of T5.05 keeps its lines for a run with no such state, as [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) states.

## Features, use cases and business rules

- [📌 REQ-T06-13 The progress report tells every agent state apart](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md)
- [📌 REQ-T06-18 Each step records its provider, model, reasoning level and turns](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)
- [📌 REQ-T06-06 Progress report every two minutes](../../specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md)
- [📌 REQ-T06-07 Timings, tokens and costs of each run](../../specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)
- [📝 UC-F5-10 Follow the progress of the runs](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## Technical pages it builds on

- [📌 REQ-T06-13 The progress report tells every agent state apart](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md): the states live, stopped, deadlocked, silent, capped and failed, each from its own evidence.
- [📌 REQ-T06-18 Each step records its provider, model, reasoning level and turns](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md): what the journal holds for each step and the turn limit that ends each agent's instructions.
- [🏗️ Architecture](../../technical/architecture.md#managed-files-and-the-orchestrator): the orchestrator in `engine/orchestrator/` runs the agents of a ticket, which the report follows.

## Screens touched

- ➖ No screen: the report is engine output in the terminal, with no front end. The states it shows are those of [S-F5-01](../../specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md), which T5.05 builds.

## Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md): NFR-PERF-07, a progress report every 2 minutes, which this ticket must keep.
- [💻 Platforms](../../specs/05-non-functional/platforms.md): the roadmap row and the requirements say the tests run on the three systems (NFR-PLAT-01).

## Acceptance criteria

1. **Given** a run that waits on one long tool call, **when** a report is printed with a clock set in the test, **then** the agent is live as long as the call is within its timeout. ([📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [📌 REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md))
2. **Given** a stand-in agent that has written nothing for longer than the silence limit, **when** the report is printed, **then** it shows as silent. ([📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [📌 REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md))
3. **Given** a stand-in agent at its turn limit, **when** the report is printed, **then** its turns are counted against the limit and it shows as capped. ([📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [📌 REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md))
4. **Given** tasks that block each other, **when** the report is printed, **then** they show as deadlocked. ([📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [📌 REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md))
5. **Given** an open ticket whose run is not live, **when** the report is printed, **then** it shows stopped. ([📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [📌 REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md))
6. **Given** one agent that fails, **when** the report is printed, **then** that agent is marked failed and the run is not. ([📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [📌 REQ-T06-13](../../specs/03-technical/t06-orchestrator/requirements/req-t06-13-the-progress-report-tells-every-agent-state-apart.md))
7. **Given** a step that ends, **when** the progress file is written, **then** it holds the step's provider, model, reasoning level and turns, each `not known` when it cannot be read. ([📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [📌 REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md))
8. **Given** an agent's rendered instructions, **when** the test reads them against its setting, **then** they end with its turn limit, and the test fails when the two differ. ([📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [📌 REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md))
9. **Given** a run that shows none of these states, **when** the report is printed, **then** it is the report of T5.05 unchanged, and its existing tests pass unchanged. ([📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## Out of scope

- The report every two minutes and the limits on agents, CPU and memory, see [T5.05](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- The efficiency report and the timings written per run, see [T5.12](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- Fix routing, the retry of an agent and the verdict file, see [T5.24](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The model catalogue with its prices and turn limits, see [T5.16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).

## Assumptions

- The roadmap row names REQ-T06-13, REQ-T06-18 and S-F5-01; UC-F5-10, REQ-T06-06, REQ-T06-07 and D47 are linked because those pages and the row state them for this report and its records.
- The specifications are Proposed, so the ticket keeps their wording as it stands until the owner confirms them.
- The silence limit `orchestrator.silent-after-s` and the command `hscaffold ticket status --stopped` are Proposed in REQ-T06-13 and not named in the roadmap row. The ticket builds the states the row names and treats those as conservative extras to settle in the plan.
- The comparison of each role at each level with the current pin and the protocol of one change at a time (REQ-T06-18, criteria 3 and 4) belong to the efficiency reports of T5.12, and the cost from the catalogue's prices to T5.16, so only the recording of the data is a criterion here.
- The row's "Where" lists no front end, so TKT-21 does not apply.
