# 🎫 T5.22: Plan questions: `covers`, the data model and the Compose file

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.22](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): The whole method, for one ticket and for a group, the flow as data, the specifications from the interview and parity with the bootstrap
- **Epic:** [E5.2 Tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the ticket method on the orchestrator: open, plan, run, check, review, push approval, finish, groups, efficiency, plan questions, the verified assignee, fix routing, progress states, the documents' icons and parity

## 🔭 What it delivers

- A task gains a `covers` list of the requirements of the ticket it answers, optional, as [E-F5-02](../../specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) states. A plan with no `covers` stays valid.
- The plan check asks about a requirement no task covers, a plan that changes storage without its data model page, and a plan that changes an image or a chart without the one Compose file, as [BR-F5-14](../../specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md) states.
- Each is a clarification question shown with the plan for the person's approval, with its options and the recommended one first, never a refusal ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). With no terminal each is a warning and the exit code of the plan check is the one it gives without them.
- The code is in `src/hscaffold/module/ticket/plan/question/` and `src/hscaffold/engine/orchestrator/run/graph/`, with its tests in `tests/module/ticket/plan/question/` and `tests/engine/orchestrator/run/graph/`, as the roadmap row says.

## 📚 Features, use cases and business rules

- [📏 BR-F5-14 The plan check asks about what a plan seems to miss](../../specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md)
- [📝 UC-F5-02 Plan a ticket as a task graph](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-03 Approve a plan](../../specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)
- [📏 BR-F5-01 Nothing is built before a person approves the plan](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)
- [🗃️ E-F5-02 Plan and task](../../specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): everything about a run is under `run/`, so the graph code of the orchestrator sits in `engine/orchestrator/run/graph/`.
- [📌 REQ-T06-01 Task graph run in waves with file ownership](../../specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md): the task graph the `covers` field is added to.

## 🖥️ Screens touched

- ➖ No screen: the questions are shown beside the plan view, which is terminal output with no front end, and the page of S-F5-02 is not a screen page the ticket check accepts.

## 📊 Budgets touched

- The ticket touches no budget.

## ☑️ Acceptance criteria

1. **Given** a sample plan with a requirement of `TICKET.md` that no task lists in `covers`, a storage change with no data model page and an image change with no Compose file, **when** the plan check runs, **then** it gives three questions, each with its options and the recommended one first. ([📏 BR-F5-14](../../specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), [📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md))
2. **Given** no terminal, **when** the plan check raises its questions, **then** each is a warning in the plan view and the exit code is the one it gives without them. ([📏 BR-F5-14](../../specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), [📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md))
3. **Given** a plan with no `covers` on any task, **when** it is validated, **then** it stays valid. ([📏 BR-F5-14](../../specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), [📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md))
4. **Given** a plan whose every requirement is covered and that has neither change, **when** the plan check runs, **then** it asks nothing. ([📏 BR-F5-14](../../specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), [📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md))
5. **Given** a question the person answers, **when** the answer is applied, **then** it is applied only with their approval and the plan stays awaiting approval. ([📏 BR-F5-14](../../specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), [📝 UC-F5-03](../../specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md))
6. **Given** the `default` pack and the plans of the earlier tickets, **when** the tests of those tickets run, **then** they pass unchanged. ([📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md))

## 🚫 Out of scope

- Opening and planning a ticket, see [T5.06](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- The verified assignee before a ticket is planned, see [T5.23](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The data model drafted and enforced from the personas and entities, see [T5.29](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The workflow pack schema and the `default` pack, see [T5.15](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).

## 🧐 Assumptions

- The roadmap row names BR-F5-14, E-F5-02 and D47; UC-F5-02, UC-F5-03 and BR-F5-01 are linked because BR-F5-14 lists the first two as where it applies and BR-F5-01 as the approval its answers keep.
- BR-F5-14, E-F5-02 and the use cases are Proposed, so the ticket keeps their wording until the owner confirms them.
- The switch `tickets.plan-questions` of BR-F5-14 is Proposed and is not a criterion here.
- The roadmap row names no code that detects a storage, image or chart change, so how a plan is judged to change one is left to the plan, from the files the tasks own.
- The roadmap row names no requirement page of a technical capability for the questions; REQ-T06-01 is linked only for the task graph.
- The ticket builds terminal output with no front end, so TKT-21 does not apply.
- The ticket touches no budget: neither the roadmap row nor BR-F5-14 gives it a measure.
