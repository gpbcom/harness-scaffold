# 🎫 T3.17: A verified assignee before a ticket is planned or run

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.17](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09), no fixed dates (sprints are ordering groups): Rules, enforcement, the specifications folder, packs and the bootstrap harness fixes
- **Epic:** [E3.4 Bootstrap harness V2](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the fixes of the harness that builds this repository (bootstrap harness only, removed after P5)

## 🔭 What it delivers

- The bootstrap harness only: a claim step, the skill `tickets-claim`, that takes the verified account of whoever starts the ticket, asks them to confirm it and writes it to the tracker before any agent starts, as [BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md) and [D44](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md) state.
- The assignee is never read from `git config`, and the claim asks before taking a ticket assigned to someone else (BR-F5-11, D44).
- The rule TKT-36, written by this ticket with its page `docs/harness/rules/tkt-36.md`, its enforcers in `.claude/rules/enforcement.json` and its skill in `.claude/rules/command-skills.json` (TKT-22, TKT-34), as the roadmap row says.
- The code is in `.claude/skills/tickets-claim/`, `.claude/scripts/bootstrap_harness/tickets/start/`, `.claude/scripts/bootstrap_harness/tickets/claims/`, `.claude/workflows/ticket-plan.js` and `.claude/rules/`, with its tests in `tests/harness/tickets/claims/`, as the roadmap row says.
- Today's behaviour is unchanged for a ticket claimed by its own person: the existing tests pass as they are ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📚 Features, use cases and business rules

- [📏 BR-F5-11 A verified assignee before a ticket is planned or run](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
- [📏 BR-F5-08 The start rule](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)
- [📝 UC-F5-02 Plan a ticket as a task graph](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-04 Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📝 UC-F9-03 Claim a ticket](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)
- [📜 D44 A verified assignee before a ticket is planned or run](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
- [📜 D34 A bootstrap harness copied from the source project's](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T04-07 Assignees of the board items](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md): the tracker's assignee, a Must after D44, is where the claim writes the confirmed account.
- [📌 REQ-T03-07 The person behind each account](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md): the verified account of the person, with no fallback to `git config` after D44.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the bootstrap harness (`.claude/`) and its tests only, and has no front end.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure of `docs/specs/05-non-functional/`.

## ☑️ Acceptance criteria

1. **Given** a ticket with no assignee and a verified account of the person who starts it, **when** the ticket is planned or run, **then** the person is shown "will be assigned to you", confirms it, and the assignee is on the tracker before the first agent starts. ([📏 BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md))
2. **Given** a ticket with no verified account, or nobody who can be asked or confirmed, **when** it is planned or run, **then** nothing starts, and the name is never read from `git config`. ([📏 BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
3. **Given** a ticket assigned to someone else, **when** another person starts it, **then** the claim names the assignee and asks first, never takes the ticket over silently, and starts nothing until it is answered. ([📏 BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [📝 UC-F9-03](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md))
4. **Given** a ticket already assigned to the person who starts it, **when** it starts, **then** it starts with no question, as it did before. ([📏 BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md))
5. **Given** the start rule `--force`, **when** a ticket has no verified assignee, **then** the claim is still made. ([📏 BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [📏 BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md))
6. **Given** the rule TKT-36 and the skill `tickets-claim`, **when** the rules check runs, **then** `tickets-claim` is listed in `command-skills.json` and the TKT-36 page and its enforcers pass it. ([📏 BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [📝 UC-F9-03](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md))

## 🚫 Out of scope

- The engine's own claim before the plan, see [T5.23](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).
- The plan written from the planner's answer and approvals that are never silent, see [T3.18](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- A claim left idle released after a set time, a feature of F9 ([UC-F9-03](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)), which the roadmap row does not give this ticket.

## 🧐 Assumptions

- The roadmap row names the skill `tickets-claim` and the rule TKT-36, but not the exact check commands or the way the person's account is verified in the bootstrap harness; the plan fixes them, taking the most conservative option (nothing starts when the account cannot be verified).
- The reassignment (`ticket reassign`) and `hscaffold whoami --set` are Proposed by BR-F5-11 for the engine; this ticket builds neither.
- The handling of several tickets at once (UC-F5-09), of an automation account and of a tracker with no assignee field are in BR-F5-11 for the engine; the roadmap row does not give them to this ticket, so the plan keeps them out unless the bootstrap harness already needs them.
- BR-F5-11 and D44 are waiting for the owner's confirmation of their "(Proposed)" items.
