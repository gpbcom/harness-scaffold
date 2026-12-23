# 🎫 T5.09: Review and the person's push approval

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.09](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): review, push, groups, efficiency, specifications from the interview, workflows as data and parity
- **Epic:** [E5.2 Tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the ticket method on the orchestrator, from open and plan to run, check, review, push approval and finish

## 🔭 What it delivers

- The reviewer agent reads the whole diff against `TICKET.md`, the specifications and the rules, and returns approve or changes, in `src/hscaffold/module/ticket/review/` with its tests in `tests/module/ticket/review/`, as [UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md) states.
- Findings are blocking or follow-up. Only blocking ones are fixed, the first round is the one full review and later rounds only confirm the fixes, as [UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md) states.
- The run that completes a ticket commits and pushes nothing: it writes `**Push:** 🟡 Awaiting code review`, and the person approves the push in the plan, in `src/hscaffold/module/ticket/push/approval/` with its tests in `tests/module/ticket/push/approval/`, as [UC-F5-07](../../specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md) and [BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md) state.

## 📚 Features, use cases and business rules

- [📝 UC-F5-06 Review a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- [📝 UC-F5-07 Review the code and approve the push](../../specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)
- [📏 BR-F5-07 A person reviews the code before the push](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)
- [📏 BR-F5-06 A ticket states nothing the specifications and the roadmap do not state](../../specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)
- [📏 BR-F5-10 Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [🗃️ E-F5-02 Plan and task](../../specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)
- [📌 REQ-T08-04 Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)

## 🏗️ Technical pages it builds on

- [🏗️ Architecture](../../technical/architecture.md#managed-files-and-the-orchestrator): the orchestrator in `engine/orchestrator/` runs the agents of a ticket, each as a runnable built through its factory, which the reviewer run follows.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): the layers and folders of `src/hscaffold/` where `module/ticket/review/` and `module/ticket/push/approval/` sit.

## 🖥️ Screens touched

- [🖥️ S-F5-02 Plan view](../../specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md): UC-F5-07 names it for the `Push` line of the plan.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications it follows give it a measure of `docs/specs/05-non-functional/`.

## ☑️ Acceptance criteria

1. **Given** a stand-in reviewer that returns one blocking and one follow-up finding, **when** the review runs, **then** the blocking one gets one fix round, then is confirmed, and the follow-up is listed without holding the ticket. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md))
2. **Given** a ticket that is complete, **when** the run ends, **then** it stays uncommitted, `git log` shows no new commit until the approval is written, and `PLAN.md` says `**Push:** 🟡 Awaiting code review`. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-07](../../specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md))
3. **Given** a re-run after a stop on blocking findings, **when** the review runs, **then** it is confirm-only on those findings, not a new full review. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md))
4. **Given** blocking findings left after the fix rounds, **when** the run ends, **then** it stops, saves the findings and starts no new full review. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md))
5. **Given** an assumption that contradicts the specifications, **when** the reviewer reads it, **then** it returns a blocking finding. ([📏 BR-F5-06](../../specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md))
6. **Given** the line still says awaiting, **when** `hscaffold ticket run <ID>` runs, **then** it commits nothing and exits non-zero naming the line. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-07](../../specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md))
7. **Given** an approval written by an agent, **when** the gate reads it, **then** it is refused and logged. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-07](../../specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md))

## 🚫 Out of scope

- The commit and the pull request after the approval, see [T5.10](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- Review lenses run in parallel, see [T5.21](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- Fix routing, retries and the verdict file, see [T5.24](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).

## 🧐 Assumptions

- The commands `hscaffold ticket diff` and `hscaffold ticket review <ID> --start|--end`, the key `tickets.fix-rounds-max` and the file name `review-findings.json` are Proposed in the specifications and are not named in the roadmap row. The ticket builds the review and the push gate the row names, and treats those as conservative extras to settle in the plan.
- Who may approve (`team.approvers`, [BR-F9-02](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)) belongs to P6, so the gate here refuses only an approval written by an agent.
- Until review lenses exist (T5.21), the review runs the single `default` lens, the specifications, as UC-F5-06 states.
- The `tickets.push-approval` key (default `true`, Proposed) is not built unless the plan needs it.
