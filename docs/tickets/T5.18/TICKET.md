# 🎫 T5.18: The `quick` and `thorough` packs, chosen per ticket

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.18](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): The whole method, for one ticket and for a group, the flow as data, the specifications from the interview and parity with the bootstrap
- **Epic:** [E5.4 Workflows as data](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the engine runs versioned workflow packs and model catalogues that name no provider, with `quick` and `thorough` beside `default`, routing to several tools and a sixth adapter

## 🔭 What it delivers

- The shipped `quick` pack for a small ticket and `thorough` pack for a risky one, beside `default`, as [REQ-T06-15](../../specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md) and [D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) state, in `src/hscaffold/engine/orchestrator/pack/shipped/`.
- A pack proposed from the size of the ticket and confirmed by the person, `default` staying unless another is chosen, as [UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md) states, in `src/hscaffold/module/ticket/pack/`.
- The pack's name and version written in `PLAN.md` and named by the plan view, and a run that follows the pack's steps, as [UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md) states.
- The tests in `tests/engine/orchestrator/pack/shipped/` and `tests/module/ticket/pack/`, which run each pack through a stand-in runner on a small and on a risky sample ticket, as [REQ-T06-15](../../specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-15 The `quick` and `thorough` packs beside the default](../../specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md): what each pack does, the proposal from the ticket's size, and `default` for a ticket that names none.
- [📝 UC-F5-12 Choose the workflow pack of a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md): the proposal, the confirmation, the named pack, the case with no terminal and the errors.
- [📏 BR-F5-12 No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md): neither shipped pack skips a control.
- [📏 BR-F5-13 A workflow pack names no provider, tool or model](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md): the shipped packs name none.
- [📏 BR-F5-10 Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md): UC-F5-12 applies it to the agents of a pack.
- [🔀 FL-F5-01 Plan a ticket](../../specs/02-functional/f05-tickets/flows/fl-f5-01-plan-a-ticket.md): the ticket is planned with the pack the person chose, `default` otherwise.
- [🔀 FL-F5-02 Run a ticket](../../specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md): the approved plan runs with the workflow pack read, one reviewer per lens of the pack.
- [🗃️ E-F5-01 Ticket](../../specs/02-functional/f05-tickets/data/e-f5-01-ticket.md): the ticket a pack is chosen for.
- [🗃️ E-F5-02 Plan and task](../../specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md): the plan that records the pack.
- [📌 REQ-T06-17 Review lenses run in parallel](../../specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md): the review lenses that `thorough` adds.
- [📜 D43 Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md): two more packs ship, the ticket's size proposes one and the person confirms.
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project that sets none of the new keys behaves as today.

## 🏗️ Technical pages it builds on

- [🏗️ Configuration](../../technical/configuration.md#orchestrator): `orchestrator.workflow` pins the pack the project's tickets run, one of the shipped packs.
- [🔌 I-T06-01 Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): how each agent step of a pack is run.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): the layers, the folders and where the engine's data is kept.

## 🖥️ Screens touched

- [🖥️ S-F5-02: Plan view](../../specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md)

## 📊 Budgets touched

- [🎚️ Maintainability](../../specs/05-non-functional/maintainability.md#measure): NFR-MAINT-10, with none of the keys of V2 every test that passed before passes unchanged, with the same output and exit codes.
- [🎚️ Platforms](../../specs/05-non-functional/platforms.md): NFR-PLAT-01 and NFR-PLAT-09, the same behaviour and tests on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** the pack `quick`, **when** a ticket runs, **then** one implementing agent writes the tests and the code, the project's checks run, and the person approves the plan and reviews the code. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), [📌 REQ-T06-15](../../specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md))
2. **Given** the pack `thorough`, **when** a ticket runs, **then** it adds to `default` the review lenses, a second planner's reading of the plan and a third fix round. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), [📌 REQ-T06-15](../../specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md))
3. **Given** the packs `quick` and `thorough`, **when** each is loaded, **then** it passes the schema of the workflow packs, names no provider, tool or model and skips no control of the person. ([📏 BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md))
4. **Given** a small ticket, or a risky one, and a terminal, **when** it is planned with no pack named, **then** the person is asked with `quick`, or `thorough`, first as the recommended option, and the confirmed pack is the one of the plan. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md))
5. **Given** a proposed pack, **when** the person has not confirmed it, **then** the ticket does not change pack and keeps the one it had, `default` when none. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md))
6. **Given** a pack the developer names with `--workflow`, **when** the ticket is planned, **then** nothing is asked and that pack is used. ([📏 BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md))
7. **Given** no terminal, **when** the ticket is planned with no pack named, **then** the pack already set or `default` is used and a warning shows the proposal. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md))
8. **Given** a named pack that is not installed, fails its check or whose `engine` range excludes the running engine, **when** the ticket is planned, **then** the pack and the problem are named and no plan is written with it. ([📏 BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md))
9. **Given** a chosen pack, **when** the plan is written, **then** `PLAN.md` records its name and version, the plan view names it, and the run follows its steps. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md))
10. **Given** a project that says nothing about workflows and a ticket with no choice, **when** it is planned and run, **then** it runs `default`, the plan is the one of today and the existing tests pass unchanged. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- The check that a pack names no provider, tool or model, and the contract suite that runs the shipped packs on every adapter, see [T5.17](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The `hscaffold workflow` commands (update, new, check, explain), see [T5.19](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- Routing agent kinds to several AI coding tools, see [T5.20](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- Running the review lenses in parallel and merging their findings, see [T5.21](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The head-to-head against BMAD and OpenSpec that uses a quick ticket's measures, see [REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md).

## 🧐 Assumptions

- UC-F5-12 reads the ticket's size from the roadmap row and gives its thresholds as "Proposed", with no value. The roadmap rows show no size, while `phases/gantt/ticket-graph.json` holds a `size` per ticket. That size is taken as the source, a small one proposing `quick`. The owner is to confirm.
- No page says what makes a ticket "risky". The most conservative choice is taken: only the size read for the ticket proposes `thorough`, on its largest value, and every other ticket proposes `default`.
- The roadmap row says the person confirms the pack "with the plan", while UC-F5-12 asks before planning. UC-F5-12 is followed, and the plan that records the pack is then approved by the person.
- T5.15 keeps the shipped `default` pack in the `workflow-pack` section of `src/hscaffold/conf/app.yaml`, while the row's path is `engine/orchestrator/pack/shipped/`. The data of `quick` and `thorough` goes beside `default` in `conf/app.yaml` (D56).
- The row's paths name neither the `ticket plan` command, the plan writer and plan view, nor the pack models, which the `--workflow` option, the recording of the pack and the lenses of `thorough` may need to change.
- The schema of T5.15 has no key for review lenses. Which lenses `thorough` lists, what "a second planner's reading" does with its findings and which fix round becomes the third (done check or review) are not stated. The five lenses of REQ-T06-17 and a third round for each step that today has 2 are taken.
- REQ-T06-15 asks that a quick ticket's measured tokens and time be recorded. It is read as the timings and tokens every run already records (T5.12, T5.25), with no new record in this ticket.
- The tiers, reasoning levels and turn limits of `quick` and `thorough` are not stated. Those of `default` are reused.
- The `--workflow` option, `orchestrator.workflow` and the thresholds are marked "(Proposed)", and UC-F5-12, BR-F5-12, BR-F5-13, REQ-T06-15 and REQ-T06-17 are proposed, waiting for the owner's confirmation.
