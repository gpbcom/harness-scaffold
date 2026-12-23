# 🎫 T5.06: Open and plan a ticket

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.06](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S15](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15), no fixed dates (sprints are ordering groups): A ticket from planning to a passing done check, with no provider overloaded, and the interview facilitated
- **Epic:** [E5.2 Tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the ticket method on the orchestrator: open, plan, run, check, review, push approval, finish, groups, efficiency, plan questions, the verified assignee, fix routing, progress states and parity

## 🔭 What it delivers

- `hscaffold ticket open <ID>`: it writes `TICKET.md` and an empty `PROGRESS.md` from the ticket template, from the roadmap and the specifications only, each item linked by its ID, and checks it, as [UC-F5-01](../../specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) states.
- `hscaffold ticket plan <ID>`: the planner agent writes `PLAN.md`, a task graph in its json block rendered as a page, then the command stops until the person writes the approval in it, as [UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) and [UC-F5-03](../../specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md) state.
- The plan view of [S-F5-02](../../specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md), printed after the plan is written.
- A question the specifications do not answer becomes the most conservative option, recorded as an assumption in the ticket's progress file, as [BR-F5-06](../../specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md) states.
- The code is in `src/hscaffold/module/ticket/opening/`, `src/hscaffold/module/ticket/plan/` and `src/hscaffold/command/ticket.py`, with its tests in `tests/module/ticket/opening/` and `tests/module/ticket/plan/`, as the roadmap row says and the [repository layout](../../specs/03-technical/repository-layout.md) places the ticket module.

## 📚 Features, use cases and business rules

- [📝 UC-F5-01 Open a ticket from the roadmap](../../specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md)
- [📝 UC-F5-02 Plan a ticket as a task graph](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-03 Approve a plan](../../specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)
- [📏 BR-F5-01 Nothing is built before a person approves the plan](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)
- [📏 BR-F5-06 A ticket states nothing the specifications and the roadmap do not state](../../specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)
- [🗃️ E-F5-01 Ticket](../../specs/02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [🗃️ E-F5-02 Plan and task](../../specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/module/ticket/` holds the tickets: open, plan, run, verify, review, finish.
- [🔌 I-T01-01 Command line](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): the `ticket open|plan|...` command takes a ticket ID, and a failed check or a stopped run exits 1 and invalid input exits 2.

## 🖥️ Screens touched

- ➖ No screen: the plan view is terminal output with no front end, and its page S-F5-02 is not named as a screen page the ticket check accepts.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): NFR-PLAT-01, the command behaves the same on Windows, macOS and Linux, apart from path separators.

## ☑️ Acceptance criteria

1. **Given** a roadmap ticket whose row names specification items, **when** `hscaffold ticket open <ID>` runs on a sample project, **then** `TICKET.md` links those items by their IDs and the ticket check prints nothing. ([📏 BR-F5-06](../../specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [📝 UC-F5-01](../../specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md))
2. **Given** a ticket that cites an item the specifications do not hold, **when** `ticket open` runs, **then** it refuses, exits non-zero, names the item and writes no `TICKET.md`. ([📏 BR-F5-06](../../specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [📝 UC-F5-01](../../specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md))
3. **Given** a `TICKET.md` that passes the check, **when** `ticket open` runs again, **then** no file changes. ([📏 BR-F5-06](../../specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [📝 UC-F5-01](../../specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md))
4. **Given** a valid `TICKET.md` and a stand-in planner, **when** `hscaffold ticket plan <ID>` runs, **then** `PLAN.md` starts with `**Plan:** 🟡 Awaiting approval`, its json block validates with the task graph of T5.01, and the command stops after the plan view. ([📏 BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md))
5. **Given** a plan not approved, **when** `hscaffold ticket run <ID>` runs, **then** it exits non-zero and builds nothing. ([📏 BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [📝 UC-F5-03](../../specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md))
6. **Given** a question the specifications do not answer, **when** the ticket or the plan is written, **then** the most conservative option is recorded as an assumption in the ticket's progress file. ([📏 BR-F5-06](../../specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md))

## 🚫 Out of scope

- Running the approved plan and integrating it, see [T5.07](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- The done check from the language packs, see [T5.08](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- Groups of tickets and the start rule, see [T5.11](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The plan questions on `covers`, the data model and the Compose file, see [T5.22](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The verified assignee before a ticket is planned, see [T5.23](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The choice of a workflow pack per ticket, see [T5.18](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).

## 🧐 Assumptions

- The roadmap row names UC-F5-01 to UC-F5-03, BR-F5-01, BR-F5-06 and S-F5-02; E-F5-01, E-F5-02, the repository layout and I-T01-01 are linked because those use cases and the layout state what the ticket reads, writes and where it lives.
- The use cases and the plan view are Proposed, so the ticket keeps their wording until the owner confirms them.
- The roadmap row does not name the claim, `ticket approve`, `ticket show`, `--replace` or the plan questions: they belong to T5.23, T5.11 and T5.22 or are Proposed, so they are not criteria here.
- The planner runs through the agent run contract of T5.02 and its plan is validated by T5.01, which this ticket takes as available.
- `ticket plan` is not built to refuse a missing assignee here, since BR-F5-11 is T5.23's.
- The page of S-F5-02 is named `s-f5-02-plan-view.md` and sits in `f05-tickets/screens/`, which the screen-page pattern (`s-f05-MM-*`) does not match, so it is not listed under Screens touched until the page is renamed.
- The ticket builds terminal output with no front end, so TKT-21 does not apply.
