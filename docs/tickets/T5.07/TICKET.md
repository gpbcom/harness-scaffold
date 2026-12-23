# 🎫 T5.07: Run and integrate a ticket

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.07](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S15](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15), no fixed dates (sprints are ordering groups): A ticket from planning to a passing done check, with no provider overloaded, and the interview facilitated
- **Epic:** [E5.2 Tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the ticket method on the orchestrator: open, plan, run, check, review, push approval, finish, groups, efficiency, plan questions, the verified assignee, fix routing, progress states, the documents' icons and parity

## 🔭 What it delivers

- `hscaffold ticket run <ID>`: the approved plan run wave by wave through the task graph, worktrees, hand-offs and journal of T5.01 to T5.04, as [UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) and [FL-F5-02](../../specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md) state.
- Tests first: the tasks that write tests run in wave 1 and their tests load before the hand-off, as [BR-F5-02](../../specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md) states.
- Each worker in its own worktree on the tier of its agent kind, handing off an uncommitted patch that the engine integrates in task order, as [BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md) and [BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) state.
- The ticket's own files only: a file is owned by one task per wave, as [BR-F5-03](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md) states.
- The command `hscaffold ticket run` in `src/hscaffold/command/ticket.py`, which calls the module `src/hscaffold/module/ticket/run/`, with its tests in `tests/module/ticket/run/`, as the roadmap row says and the [repository layout](../../specs/03-technical/repository-layout.md) places commands and modules.
- A second run that does nothing twice, because the journal lists the integrated tasks, as [REQ-T06-05](../../specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md) states.

## 📚 Features, use cases and business rules

- [📝 UC-F5-04 Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [🔀 FL-F5-02 Run a ticket](../../specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md)
- [📏 BR-F5-01 Nothing is built before a person approves the plan](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)
- [📏 BR-F5-02 Tests come first](../../specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md)
- [📏 BR-F5-03 A file is owned by one task per wave](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)
- [📏 BR-F5-04 Workers hand off uncommitted patches from their own worktrees](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)
- [📏 BR-F5-10 Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [🗃️ E-F5-03 Run journal](../../specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md)
- [🗃️ E-F5-04 Hand-off](../../specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): the engine is one package, `src/hscaffold/`, with `command` calling `module`, and the ticket module under `module/ticket/`.
- [📌 REQ-T06-01 Task graph run in waves with file ownership](../../specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md): the waves the run goes through (T5.01).
- [📌 REQ-T06-04 Worktrees and hand-offs](../../specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md): the worktree of each worker and the integration of its patch (T5.03).
- [📌 REQ-T06-05 Journal and resume](../../specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md): the journal that makes a second run do nothing twice (T5.04).

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a terminal command and its module, and no front end. The progress report of S-F5-01 is built by T5.05.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure.

## ☑️ Acceptance criteria

1. **Given** a sample ticket with an approved three-wave plan and a stand-in AI tool, **when** `hscaffold ticket run <ID>` runs, **then** it ends with the ticket's files in the working tree, uncommitted, and the journal lists every task as integrated. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
2. **Given** a plan with a task that writes tests, **when** the run starts, **then** that task runs in an earlier wave than the code it tests, and its tests load before its hand-off. ([📏 BR-F5-02](../../specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
3. **Given** a plan with two tasks owning one file in one wave, **when** the run starts, **then** the two tasks never run together. ([📏 BR-F5-03](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
4. **Given** a worker whose patch touches a file outside its task, **when** the engine integrates the wave, **then** the patch is refused and the task goes back to its owner. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
5. **Given** each agent kind of the plan, **when** its worker starts, **then** the AI tool runs it on the tier of its kind. ([📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
6. **Given** a plan that is not approved, **when** `hscaffold ticket run <ID>` runs, **then** it exits non-zero, names the failing step and builds nothing. ([📏 BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
7. **Given** a run that ends, passes or fails, **when** it returns, **then** no worktree and no temporary file of the run is left. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
8. **Given** a run already finished, **when** `hscaffold ticket run <ID>` runs a second time, **then** it does nothing twice and redoes no task. ([📏 BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))

## 🚫 Out of scope

- The done check of the language packs, see [T5.08](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- The review and the person's push approval, see [T5.09](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The commit and its pull request, see [T5.10](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- Groups of tickets and the start rule, see [T5.11](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The progress report every two minutes and the limits on agents, see [T5.05](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- Opening and planning a ticket, see [T5.06](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).

## 🧐 Assumptions

- The roadmap row names UC-F5-04 and FL-F5-02; BR-F5-01 to BR-F5-04, BR-F5-10, E-F5-03 and E-F5-04 are linked because UC-F5-04 lists them for the run.
- UC-F5-04 and FL-F5-02 are Proposed, so the ticket keeps their wording as it stands until the owner confirms them, and builds neither `--force` nor the `.git/hscaffold/<ID>/` location of the run state beyond what the row says.
- The start rule (BR-F5-08), the done check, the review and the verified assignee are other tickets, so the gate of this ticket checks the plan's approval and its paths and the tool, and the other gates are not built here.
- The row's "Done when" names "a stand-in AI tool" and a "three-wave plan"; the stand-in is the one of the contract suites of T5.02, taken as an assumption.
- The roadmap row names no technical page; the repository layout and REQ-T06-01, REQ-T06-04 and REQ-T06-05 are linked because they settle where the code sits and what T5.01, T5.03 and T5.04 give it.
- The ticket builds no screen and no front end, so TKT-21 does not apply.
