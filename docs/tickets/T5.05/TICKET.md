# 🎫 T5.05: Progress report every two minutes

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.05](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S15](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15), no fixed dates (sprints are ordering groups): A ticket from planning to a passing done check, with no provider overloaded, and the interview facilitated
- **Epic:** [E5.1 Orchestrator](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the engine that runs a task graph in waves through an AI coding tool, in worktrees, with a journal and a report

## 🔭 What it delivers

- The progress report every two minutes: one line per agent with its task, what it is doing, its result so far and its tokens, and the CPU and RAM of the machine, as [REQ-T06-06](../../specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md) states.
- The report in the terminal kit's colours and in a plain form, with no colour code and no cursor movement, for CI and pipes, as [REQ-T09-03](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md) states.
- Limits on the agents at once, on CPU and on memory, so that the machine is never saturated and no new agent starts over a limit, as [REQ-T06-08](../../specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md) states, with a default of eight agents at once (Proposed in the roadmap row).
- The code is in `src/hscaffold/orchestrator/progress/`, `src/hscaffold/orchestrator/limits/` and `src/hscaffold/terminal/progress/`, with its tests in `tests/orchestrator/progress/`, `tests/orchestrator/limits/` and `tests/terminal/progress/`, as the roadmap row says and the [repository layout](../../specs/03-technical/repository-layout.md) places the orchestrator and the terminal kit.

## 📚 Features, use cases and business rules

- [🖥️ S-F5-01 Progress report](../../specs/02-functional/f05-tickets/screens/s-f5-01-progress-report.md)
- [📝 UC-F5-10 Follow the progress of the runs](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)
- [📏 BR-F5-09 The machine is never saturated](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)
- [📌 REQ-T06-06 Progress report every two minutes](../../specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md)
- [📌 REQ-T06-08 Limits on agents, CPU and memory](../../specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T06-06 Progress report every two minutes](../../specs/03-technical/t06-orchestrator/requirements/req-t06-06-progress-report-every-two-minutes.md): the interval, one line per agent, the machine line, the plain form and the report built by one class that reads only the journal and the machine.
- [📌 REQ-T06-08 Limits on agents, CPU and memory](../../specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md): the limits on agents, CPU and memory, and no new start over a limit.
- [📌 REQ-T09-03 Plain output without a TTY or with `NO_COLOR`](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md): the plain form of the report.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/orchestrator/` holds the progress, and `src/hscaffold/terminal/` the rich kit with its progress and plain output.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds the report as engine output in the terminal, with no front end.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): NFR-PERF-07, the machine is never saturated, at most 8 agents at once, limits on CPU and memory, and a progress report every 2 minutes.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the roadmap row says the tests pass on three systems (NFR-PLAT-01).

## ☑️ Acceptance criteria

1. **Given** a run of four agents and a clock set to two minutes in a test, **when** an interval passes, **then** one report is printed per interval with four agent lines, each with its task, what it is doing, its result so far and its tokens, and the CPU and RAM. ([📏 BR-F5-09](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md))
2. **Given** the memory in use passes its limit, **when** more tasks are ready, **then** no new agent starts until it drops, and a running agent is never stopped for it. ([📏 BR-F5-09](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md))
3. **Given** more ready tasks than `orchestrator.max-agents`, **when** the engine starts agents, **then** no more than that number run at once. ([📏 BR-F5-09](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md))
4. **Given** standard output is not a terminal or `NO_COLOR` is set, **when** a report is printed, **then** it holds no colour code and no cursor movement. ([📏 BR-F5-09](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md))
5. **Given** a figure cannot be read, **when** a report is printed, **then** it shows `not known` and the report still prints. ([📏 BR-F5-09](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md))
6. **Given** the tests of this ticket, **when** they run on Windows, macOS and Linux, **then** they pass on the three systems. ([📏 BR-F5-09](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [📝 UC-F5-10](../../specs/02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md))

## 🚫 Out of scope

- The states stopped, deadlocked, silent and capped and the turn counts, see [T5.25](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- Timings, tokens and costs written to `PROGRESS.md`, and the efficiency report, see [T5.12](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The heavy-slots limit shared across runs and `hscaffold ticket status`, see [T5.07](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15) and [T5.11](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The credit check shared by every session, see [T5.14](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).

## 🧐 Assumptions

- The roadmap row names S-F5-01, REQ-T06-06, REQ-T06-08, BR-F5-09 and T9; UC-F5-10 and REQ-T09-03 are linked because REQ-T06-06 and S-F5-01 state them for this report.
- The specifications and the default of eight agents at once are Proposed, so the ticket keeps their wording as it stands until the owner confirms them.
- Only the criteria of REQ-T06-06 and REQ-T06-08 that the roadmap row's "Done when" covers are criteria here; `orchestrator.heavy-slots`, the shared lock files of several runs, `ticket status` and the agent states of REQ-T06-13 are left to other tickets, as the roadmap row names none of them.
- The default CPU and memory limits (85 and 80 percent) are those of REQ-T06-08, taken as Proposed.
- The ticket builds the report as engine output, with no front end, so TKT-21 does not apply.
