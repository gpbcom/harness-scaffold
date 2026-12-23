# 🎫 T5.23: A verified assignee before a ticket is planned or run

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.23](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): the whole method, for one ticket and for a group, the flow as data, the specifications from the interview and parity with the bootstrap
- **Epic:** [E5.2 Tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the ticket method on the orchestrator, from opening a ticket to its commit, with groups, the verified assignee and parity

## 🔭 What it delivers

- The claim comes before the plan and the run of a ticket: the person who starts it is shown their verified account, confirms it, and it is written to the board item through the claim of T6.09 before any agent starts, as [BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md) and [D44](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md) state, with the code in `src/hscaffold/module/ticket/assignee/`, as [the repository layout](../../specs/03-technical/repository-layout.md#tree) lays it out.
- The account is never read from `git config`. On plain Git the person is asked once, with `hscaffold whoami --set` (Proposed), as [UC-F9-03](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md) states.
- A ticket assigned to someone else is asked about, never taken over silently, as [BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md) states.
- The start rule wants a verified assignee who is the person starting, in `src/hscaffold/module/ticket/start/rule/`, as [BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md) states.
- The assignee is read and set through the project-management adapter, as [the project-management tool interface](../../technical/interfaces/pm-tool.md#operations) lists its operations.
- The tests are in `tests/module/ticket/assignee/` and `tests/module/ticket/start/rule/`.

## 📚 Features, use cases and business rules

- [📏 BR-F5-11 A verified assignee before a ticket is planned or run](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
- [📏 BR-F5-08 The start rule](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)
- [📝 UC-F5-02 Plan a ticket as a task graph](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-04 Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📝 UC-F5-09 Plan and run a group of tickets](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)
- [📝 UC-F9-03 Claim a ticket](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)
- [🔀 FL-F5-01 Plan a ticket](../../specs/02-functional/f05-tickets/flows/fl-f5-01-plan-a-ticket.md)
- [🔀 FL-F5-02 Run a ticket](../../specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md)
- [🗃️ E-F5-01 Ticket](../../specs/02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [🗃️ E-F9-03 Claim](../../specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md)
- [📌 REQ-T03-07 The person behind each account](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md)
- [📌 REQ-T04-07 Assignees of the board items](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
- [📜 D44 A verified assignee before a ticket is planned or run](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [🏗️ Project-management tool interface](../../technical/interfaces/pm-tool.md#operations): the `assign` operation, which refuses an item another account holds and names that holder, and the read of the assignee.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#tree): the layers and folders of `src/hscaffold/` where the assignee module and the start rule sit.

## 🖥️ Screens touched

- ➖ No screen: the roadmap row names none, and the ticket changes no front end.

## 📊 Budgets touched

- [🔐 Security](../../specs/05-non-functional/security.md#measure): no secret is printed or logged, and an agent takes no action reserved to a person, so it never claims a ticket for one.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the tests of the ticket run on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** a stand-in tool, a ticket with no assignee and a person with a verified account, **when** the ticket is planned, **then** the person is shown who it will be assigned to, confirms, and the assignee is written before the planner starts. ([📏 BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md))
2. **Given** a ticket with no assignee, **when** it is run, **then** it is claimed by the confirmed account of the person, and no agent starts before. ([📏 BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
3. **Given** a ticket already assigned to the person who starts it, **when** it is planned or run, **then** it starts with no question about the assignee. ([📏 BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [📝 UC-F9-03](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md))
4. **Given** a ticket assigned to someone else, **when** a person plans or runs it, **then** the engine names the assignee, asks whether to leave the ticket to them, which is recommended, leaves the item unchanged and starts no agent. ([📏 BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md))
5. **Given** nobody who can be asked or confirm, **when** a ticket that needs a claim or is assigned to someone else is started, **then** it stops with the reason and no agent starts. ([📏 BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md))
6. **Given** an account that cannot be verified, **when** a ticket is started, **then** the person is asked once to state who they are with `hscaffold whoami --set` (Proposed), the ticket does not start until they do, and `git config` is never read. ([📏 BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [📝 UC-F9-03](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md))
7. **Given** plain Git with no project-management tool, **when** a ticket is claimed, **then** the claim is the confirmed account, written as `**Assignee:** @login` in the ticket's `TICKET.md`, and the claim is not refused. ([📏 BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [📝 UC-F9-03](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md))
8. **Given** a CI run whose verified actor is an automation account, **when** a ticket is started, **then** that account never becomes the assignee. ([📏 BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [📝 UC-F9-03](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md))
9. **Given** a group of tickets, some unassigned and one assigned to someone else, **when** the group is started, **then** every ticket is checked first, the unassigned ones are listed and assigned together after one confirmation, and the other is left out and named. ([📏 BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))
10. **Given** a ticket with no verified assignee, or assigned to someone else, **when** it is run with `--force`, **then** the assignee is still required. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
11. **Given** the start rule of T5.11, **when** the assignee condition is added, **then** every other behaviour of the start rule and its tests are unchanged. ([📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md), [📝 UC-F5-09](../../specs/02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md))

## 🚫 Out of scope

- The people of the project, their accounts and `hscaffold whoami --set`, see [T6.08](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- The claim itself, its conflict screen, hand-over, idle release and the assignee operations of the adapters, see [T6.09](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- The start rule of groups apart from the assignee condition, see [T5.11](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The same rule in the bootstrap harness, see [T3.17](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md).

## 🧐 Assumptions

- The command names `hscaffold whoami --set` and `ticket reassign` are Proposed in the specifications and are not settled.
- BR-F5-11 names a `ticket reassign` skill, with the reassignment recorded in `PROGRESS.md`. The roadmap row does not name it, so it is not built here: the ticket stays with its assignee until it is handed over through what T6.09 built.
- The roadmap row lists only `module/ticket/assignee/` and `module/ticket/start/rule/` with their tests. Calling the claim before the plan and the run is assumed to need the smallest change to the existing plan, run and group code outside those folders.
- BR-F5-11 also gives the one-person team (one confirmation at the first ticket, none later). The roadmap row does not mention it; the plan treats it as the rule's behaviour only where the team in `team.people` has one person (Proposed key).
- The assignee written on a tool with no assignee field, or with no tool, follows BR-F5-11 and UC-F9-03 (`TICKET.md` and the files-only board). T6.09 recorded that it reports the lack instead, so what is not built yet is assumed to fall to this ticket.
