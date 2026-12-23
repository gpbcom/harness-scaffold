# 🎫 T5.01: Task graph and waves

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.01](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S14](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14), no fixed dates (sprints are ordering groups): The engine runs a graph
- **Epic:** [E5.1 Orchestrator](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the engine that runs a task graph in waves through an AI coding tool, in worktrees, with a journal and a report

## 🔭 What it delivers

- The task graph model with the fields `id`, `title`, `agent`, `depends-on`, `files`, `brief`, `done-when` and `interface`, as [E-F5-02](../../specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) states.
- The validation of the graph and its split into waves in dependency order: a cycle, an unknown dependency, an unknown agent kind or a file owned by two tasks of one wave is refused with the task ids and the field named, as [REQ-T06-01](../../specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md) states.
- A file owned by one task per wave, as [BR-F5-03](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md) states.
- Tests of a wave 1 task before the code they test: a code task with no test task before it is refused, as [BR-F5-02](../../specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md) states.
- Fixed commands run by the engine with no agent, their exit code deciding, as [REQ-T06-03](../../specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) states.
- The code is in `src/hscaffold/orchestrator/graphs/` and `src/hscaffold/orchestrator/fixed_commands/`, with its tests in `tests/orchestrator/graphs/` and `tests/orchestrator/fixed_commands/`, as the roadmap row says and the [repository layout](../../specs/03-technical/repository-layout.md) places the orchestrator.

## 📚 Features, use cases and business rules

- [🗃️ E-F5-02 Plan and task](../../specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)
- [📏 BR-F5-02 Tests come first](../../specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md)
- [📏 BR-F5-03 A file is owned by one task per wave](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)
- [📝 UC-F5-02 Plan a ticket as a task graph](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-04 Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T06-01 Task graph run in waves with file ownership](../../specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md): the validation, the waves in dependency order, the same waves on every run, and the test task before each code task.
- [📌 REQ-T06-03 Fixed commands run by the engine, their exit code deciding](../../specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md): a command run with no agent, no shell, its exit code deciding, its whole process group stopped at the timeout.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/orchestrator/` holds the task graph, agent runs, worktrees, hand-offs, journal and progress.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a graph model, its validation and the running of fixed commands, with no terminal view (the plan view belongs to T5.06).

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the roadmap row says the tests pass on three systems, and a fixed command given as an argument list runs without a shell with paths that hold spaces (NFR-PLAT-01, NFR-PLAT-03).

## ☑️ Acceptance criteria

1. **Given** a graph with a cycle, a missing dependency, an unknown agent kind or one file owned by two tasks of a wave, **when** the engine validates it, **then** it is refused with the task ids and the field named. ([📏 BR-F5-03](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md))
2. **Given** a valid graph, **when** the engine computes the waves, **then** each task is in a wave after all its dependencies and the same graph gives the same waves on every run. ([📏 BR-F5-03](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
3. **Given** a code task with no test task before it, **when** the engine validates the graph, **then** it is refused. ([📏 BR-F5-02](../../specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md), [📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md))
4. **Given** a fixed command that exits non-zero, **when** the engine runs it, **then** its task fails, with the code and the captured output kept as evidence, and a command that exits with 0 is done. ([📏 BR-F5-02](../../specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
5. **Given** the tests of this ticket, **when** they run on Windows, macOS and Linux, **then** they pass on the three systems. ([📏 BR-F5-03](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))

## 🚫 Out of scope

- The agent run contract through each AI coding tool, see [T5.02](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14).
- Worktrees and hand-offs, see [T5.03](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14).
- The journal and the resume, see [T5.04](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14).
- The limits on agents, CPU and memory, see [T5.05](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- `hscaffold ticket plan` and `ticket run`, see [T5.06](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15) and [T5.07](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).

## 🧐 Assumptions

- The roadmap row names E-F5-02, BR-F5-03, BR-F5-02 and REQ-T06-03 only; UC-F5-02 and UC-F5-04 are linked because the business rule pages list them under "Applies to".
- The check for an unknown agent kind and the field naming come from REQ-T06-01; the list of agent kinds of a project is taken as an input of the validation, as the specifications fix none here.
- Only REQ-T06-01 criteria 1 to 3 and REQ-T06-03 criterion 1 are criteria of this ticket; the roadmap row gives no other, so the timeout, the credential removal and the batching (Proposed) of REQ-T06-03 are not criteria here.
- The specifications are Proposed, so the ticket keeps their wording as it stands until the owner confirms them.
- The roadmap row names no budget; the platforms page is linked because the row says the tests pass on three systems.
