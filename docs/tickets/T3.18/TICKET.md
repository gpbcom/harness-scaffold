# 🎫 T3.18: The plan written from the planner's answer, and approvals never silent

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.18](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.4 Bootstrap harness V2](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the fixes of the harness that builds this repository (bootstrap harness only, removed after P5)

## 🔭 What it delivers

- The bootstrap harness only (Python 3.13, Linux): the plan is written from the planner's structured answer, whose schema refuses an empty field, and never by the agent, as [UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) states (TKT-3).
- `tickets-approve` takes the changed plan of a stopped ticket, so that the next run resumes with it, as [UC-F5-03](../../specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md) states (TKT-20).
- `tickets-approve` is never silent: it prints one line per ticket and exits 1 when a plan is missing or failing, naming it, as [UC-F5-03](../../specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md) states.
- The code is in `.claude/scripts/bootstrap_harness/plans/commands/`, `.claude/scripts/bootstrap_harness/plans/rendering/`, `.claude/scripts/bootstrap_harness/tickets/group/`, `.claude/workflows/ticket-plan.js` and `.claude/agents/planner.md`, with its tests in `tests/harness/check_plan/`, as the roadmap row says.
- Today's behaviour is unchanged: a well-formed answer renders the same `PLAN.md` as before and the existing tests pass as they are ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📚 Features, use cases and business rules

- [📝 UC-F5-02 Plan a ticket as a task graph](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-03 Approve a plan](../../specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)
- [📏 BR-F5-01 Nothing is built before a person approves the plan](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)
- [📜 D34 Bootstrap harness copied from the source project](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T08-04 Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md): an agent never writes the approval, so `tickets-approve` asks the person to confirm and cannot be run by an agent.
- [📌 REQ-T13-10 Every harness command is a skill of each AI coding tool](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md): the skill `tickets-approve` runs the approve command with its arguments, and its exit code decides whether the skill reports a failure.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the bootstrap harness (`.claude/`) and its tests only, and has no front end.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure of `docs/specs/05-non-functional/`.

## ☑️ Acceptance criteria

1. **Given** a planner answer with an empty field, **when** it is checked, **then** its schema refuses it. ([📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md))
2. **Given** a well-formed planner answer, **when** the plan is written, **then** the engine writes `PLAN.md`, never the agent, and it renders the same `PLAN.md` as before. ([📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))
3. **Given** a group of three plans, two passing their check, **when** `tickets-approve` runs and the person confirms, **then** two plans are approved, the third is named with its failure, one line is printed per ticket and the exit code is 1. ([📏 BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [📝 UC-F5-03](../../specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md))
4. **Given** a group with a missing plan, **when** `tickets-approve` runs, **then** it prints one line per ticket, names the missing plan and exits 1. ([📏 BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [📝 UC-F5-03](../../specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md))
5. **Given** a stopped ticket whose plan changed, **when** `tickets-approve` runs and the person confirms, **then** the changed plan is approved and the next run resumes with it. ([📏 BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [📝 UC-F5-03](../../specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md))
6. **Given** an agent session, **when** it runs `tickets-approve` or writes the approval line, **then** the approval is refused. ([📏 BR-F5-01](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [📝 UC-F5-03](../../specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md))
7. **Given** the existing tests of the bootstrap harness, **when** they run, **then** they pass as they are. ([📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- The verified assignee before a ticket is planned or run, see [T3.17](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).
- The workflow constants and agent tiers as provider-neutral data, see [T3.20](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The engine's own planning and approval commands, see [P5](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).

## 🧐 Assumptions

- The roadmap row names UC-F5-02 and UC-F5-03 and no business rule: BR-F5-01 is linked because both use cases list it and it states the approval gate the criteria verify.
- The specifications describe `hscaffold ticket approve`, marked Proposed, which this bootstrap harness version names `tickets-approve` (D40, TKT-34); the ticket changes the latter only.
- The order of the sprint dates is not fixed (sprints are ordering groups), and T3.18 waits for T3.17 because both edit `.claude/workflows/ticket-plan.js`.
- UC-F5-02 and UC-F5-03 are Proposed pages waiting for the owner's confirmation.
