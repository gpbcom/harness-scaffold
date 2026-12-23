# 🎫 T5.04: Run journal and resume

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.04](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S14](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14), no fixed dates (sprints are ordering groups): The engine runs a graph
- **Epic:** [E5.1 Orchestrator](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the engine that runs a task graph in waves through an AI coding tool, in worktrees, with a journal and a report

## 🔭 What it delivers

- The journal of a run: each task's state, its timings and its hand-off, written as the run goes, as [E-F5-03](../../specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md) and [REQ-T06-05](../../specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md) state.
- The resume: a run started again skips the tasks the journal lists as integrated and starts from the first wave with work left, as [UC-F5-11](../../specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md) states.
- A change to an approved plan needs the person's approval again before a run starts, as [BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md) states.
- The code is in `src/hscaffold/orchestrator/journals/`, with its tests in `tests/orchestrator/journals/`, as the roadmap row says and the [repository layout](../../specs/03-technical/repository-layout.md) places the orchestrator.

## 📚 Features, use cases and business rules

- [🗃️ E-F5-03 Run journal](../../specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md)
- [📝 UC-F5-11 Resume a stopped run](../../specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md)
- [📌 REQ-T06-05 Journal and resume](../../specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md)
- [📏 BR-F5-01 Nothing is built before a person approves the plan](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)
- [📏 BR-F5-04 Workers hand off uncommitted patches from their own worktrees](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)
- [🗃️ E-F5-04 Hand-off](../../specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T06-05 Journal and resume](../../specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md): the journal in `.git/hscaffold/<ID>/state.json` written atomically, the skip of integrated tasks, the refusal of a changed plan, the unreadable journal.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/orchestrator/` holds the task graph, agent runs, worktrees, hand-offs, journal and progress.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds the journal and the resume logic of the orchestrator, with no terminal view (the report is T5.05).

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): NFR-REL-01, NFR-REL-03 and NFR-REL-04, a second run does nothing twice, a journal write leaves no half-written file, and a killed run loses at most the task being integrated.

## ☑️ Acceptance criteria

1. **Given** a run, **when** each task starts, hands off and is integrated, **then** its state, its UTC timestamps and its hand-off are written to the journal as the run goes, atomically. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-11](../../specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md))
2. **Given** a run killed in wave 2, **when** the same command runs again, **then** wave 1 is not redone and the run ends with the same result as an uninterrupted run. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-11](../../specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md))
3. **Given** a finished run, **when** the same command runs again, **then** nothing is done twice. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-11](../../specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md))
4. **Given** the approved plan changed since the journal was written, **when** a run starts, **then** it is refused, naming the changed task, until the person approves the plan again. ([📏 BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [📝 UC-F5-11](../../specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md))
5. **Given** a write of the journal killed between the temporary file and the rename, **when** the journal is read, **then** it holds its previous content and no half-written file is seen. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-11](../../specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md))

## 🚫 Out of scope

- The task graph and the waves, see [T5.01](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14).
- Worktrees and hand-offs, see [T5.03](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14).
- The progress report, see [T5.05](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- `hscaffold ticket run`, see [T5.07](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- Timings and tokens of each agent and the efficiency report, see [T5.12](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).

## 🧐 Assumptions

- The roadmap row names E-F5-03, REQ-T06-05 and UC-F5-11 only; BR-F5-01, BR-F5-04 and E-F5-04 are linked because UC-F5-11 lists them as business rules and entities.
- The journal path `.git/hscaffold/<ID>/state.json` is Proposed in the specifications and is kept as written.
- The unreadable journal (REQ-T06-05 criterion 5), the mirroring to `PROGRESS.md` (criterion 6) and the cleaning of leftover worktrees are not in the roadmap row's done-when, so they are not criteria here.
- The roadmap row does not mention the three systems, but REQ-T06-05 tests the atomic write on Windows, macOS and Linux, so the tests are written to run on all three.
- The specifications are Proposed, so the ticket keeps their wording as it stands until the owner confirms them.
