# 🎫 T5.21: Review lenses in parallel

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.21](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): The whole method, for one ticket and for a group, the flow as data, the specifications from the interview and parity with the bootstrap
- **Epic:** [E5.2 Tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the ticket method on the orchestrator: open, plan, run, check, review, push approval, finish, groups, efficiency, plan questions, the verified assignee, fix routing, progress states, the documents' icons and parity

## 🔭 What it delivers

- The reviewer's work split into lenses (specifications, tests, security, performance, readability), set by the workflow pack and run in parallel, as [REQ-T06-17](../../specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md) states, in `src/hscaffold/module/ticket/review/`.
- One merged list of findings, each naming its lens and being blocking or follow-up, as [UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md) states.
- Later rounds that only confirm the fixes, as [REQ-T06-17](../../specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md) states from TKT-12.
- A `default` pack whose lens list is today's single review, as [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) requires.
- The tests in `tests/module/ticket/review/`, with stand-in agents, as [REQ-T06-17](../../specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-17 Review lenses run in parallel](../../specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md): parallel lenses set by the workflow pack, findings blocking or follow-up, the default being today's single review.
- [📝 UC-F5-06 Review a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): one read-only reviewer per lens of the pack, one merged list, the `default` pack listing the specifications lens.
- [🔀 FL-F5-02 Run a ticket](../../specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md): "Review, one reviewer per lens of the pack".
- [📏 BR-F5-06 A ticket states nothing the specifications and the roadmap do not state](../../specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md): the reviewer checks each recorded assumption against the specifications.
- [📏 BR-F5-07 A person reviews the code before the push](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md): the person's review still comes after the reviewers' approval.
- [📏 BR-F5-10 Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md): the reviewers run on the strongest tier.
- [📏 BR-F5-12 No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md): "A pack that adds a security review lens or a check" is accepted.
- [📜 D43 Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md): a workflow pack is data and says which review lenses run.
- [📜 D46 The scope of V2 and the head-to-head](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): review lenses in parallel are one of the additions of V2.
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project that says nothing keeps today's review.

## 🏗️ Technical pages it builds on

- [🔌 I-T06-01 Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): how each reviewer agent is started.
- [🏗️ Configuration](../../technical/configuration.md#orchestrator): the `orchestrator` section of `harness.yaml`, with the agents at once and the pack of the project.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): the layers and folders the code and its data follow.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds engine code of the review and changes no front end.

## 📊 Budgets touched

- [🎚️ Performance](../../specs/05-non-functional/performance.md#measure): NFR-PERF-07, at most 8 agents run at once, the reviewers of every lens included.
- [🎚️ Maintainability](../../specs/05-non-functional/maintainability.md#measure): NFR-MAINT-10, with none of the keys of V2 every test that passed before passes unchanged, with the same output and exit codes.
- [🎚️ Platforms](../../specs/05-non-functional/platforms.md): the same behaviour and tests on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** a pack with three lenses, **when** the review step runs, **then** three read-only stand-in reviewers run at once, counted against `orchestrator.max-agents`, and one merged list of findings is returned. ([📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md))
2. **Given** a finding of any lens, **when** it is written, **then** it names its lens and is blocking or follow-up, and only blocking ones are fixed. ([📏 BR-F5-06](../../specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md))
3. **Given** a second round, **when** it runs, **then** it only confirms the fixes of the first, and follow-ups never hold the merge. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md))
4. **Given** the `default` pack, **when** a ticket is reviewed, **then** one reviewer runs with the specifications lens, as today, and the tests of T5.09 pass unchanged. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))
5. **Given** the approval of the reviewers of every lens, **when** the run continues, **then** the person's code review still comes before any commit or push. ([📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md))

## 🚫 Out of scope

- The review itself, its fix rounds and the person's push approval, already those of [T5.09](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The `quick` and `thorough` packs and their lists of lenses, see [T5.18](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- Routing agent kinds to several AI coding tools, see [T5.20](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- Sending blocking findings to the owners of the files a check names, see [T5.24](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).

## 🧐 Assumptions

- The key that lists the lenses in a workflow pack, and its format, are not stated. It is taken as a kebab-case key of the review step (D38), optional, and absent means the specifications lens alone.
- A pack may list only the five lenses that REQ-T06-17 and UC-F5-06 name, since no page allows another.
- The specifications give each lens its name and no further instructions. Each prompt stays limited to its name and to the checks UC-F5-06 states.
- The roadmap row names only `src/hscaffold/module/ticket/review/` and its tests. Since the pack sets the lenses, the ticket also changes the pack's step model, the pack data and the review templates where needed.
- The specifications say nothing about two lenses reporting the same problem. Every finding is kept with its own lens.
- Which reviewers run a confirming round is not stated. The most conservative reading is taken: one per lens that has an open blocking finding.
- A lens whose reviewer returns no structured verdict is asked once more, then the whole review stops without approving, as UC-F5-06 states for a reviewer.
- REQ-T06-17, UC-F5-06, FL-F5-02 and BR-F5-12 are marked proposed, waiting for the owner's confirmation of their "(Proposed)" items.
