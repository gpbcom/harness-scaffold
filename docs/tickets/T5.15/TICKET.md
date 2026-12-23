# 🎫 T5.15: Workflow packs: step kinds, the pack schema and the `default` pack

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.15](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): The whole method, for one ticket and for a group, the flow as data, the specifications from the interview and parity with the bootstrap
- **Epic:** [E5.4 Workflows as data](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the engine runs versioned workflow packs and model catalogues that name no provider, with `quick` and `thorough` beside `default`, routing to several tools and a sixth adapter

## 🔭 What it delivers

- The step kinds in code and their registry, as [REQ-T06-14](../../specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md) and [I-T06-01](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md) state them, in `src/hscaffold/engine/orchestrator/pack/`.
- The workflow pack schema with its `engine` range and, for each step, its kind, agent kind, tier, reasoning level, turn limit and capabilities, as versioned data that names no provider, tool or model, as [REQ-T06-14](../../specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md) and [D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) state, its models under `model/`.
- The `default` pack, which reproduces today's flow of [FL-F5-02](../../specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md) and is what a project that says nothing runs.
- A schema that cannot express the removal of a control of the person, as [BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md) states.
- The optional keys `orchestrator.workflow` and `orchestrator.routing` (Proposed names), as [D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) states.
- The tests in `tests/engine/orchestrator/pack/`.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-14 The engine runs versioned workflow packs](../../specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md): the step kinds, the schema and the `default` pack, tested by T5.15.
- [🔌 I-T06-01 Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): `step_kinds()` is the registry, and an `AgentRequest` carries `reasoning` and `max_turns`.
- [📏 BR-F5-12 No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md): the schema of a workflow pack cannot express the person's controls.
- [📏 BR-F5-13 A workflow pack names no provider, tool or model](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md): the `default` pack names none.
- [📝 UC-F5-12 Choose the workflow pack of a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md): a project that says nothing about workflows gets the `default` pack.
- [🔀 FL-F5-02 Run a ticket](../../specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md): the flow the `default` pack reproduces.
- [📜 D43 Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md): step kinds are code and a workflow pack is data.
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): every new key is optional and defaults to today's behaviour.
- [📜 D54 The engine's code in layers, and one class per entity or action](../../specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md): the layers the pack code and its models follow.
- [📜 D56 The engine's data and templates in one conf folder](../../specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md): where the engine's data, the shipped pack included, is kept.

## 🏗️ Technical pages it builds on

- [🔌 I-T06-01 Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): the step kinds registry and the `reasoning` and `max_turns` of a request.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): the layers, the one-word folders and the `conf/` rule for data.
- [🏗️ Configuration](../../technical/configuration.md#orchestrator): the `orchestrator` section of `harness.yaml`, which the two new keys belong to.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds engine code, models and pack data and changes no front end.

## 📊 Budgets touched

- [🎚️ Maintainability](../../specs/05-non-functional/maintainability.md#measure): NFR-MAINT-10, with none of the keys of V2 every test that passed before passes unchanged, with the same output and exit codes.
- [🎚️ Platforms](../../specs/05-non-functional/platforms.md): NFR-PLAT-01 and NFR-PLAT-09, the same behaviour and tests on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** the registry of step kinds, **when** it is read, **then** it holds the kinds the code knows: run an agent, run a fixed command, integrate hand-offs, run a gate, stop for a person, commit and publish. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md))
2. **Given** a workflow pack with an unknown step kind, or an `engine` range that excludes the running engine, **when** it is loaded and validated against the schema, **then** it is refused and the kind or range is named. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), [📌 REQ-T06-14](../../specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md))
3. **Given** a project with no `orchestrator.workflow`, **when** a ticket runs, **then** it runs the `default` pack on the tool it chose, and every test of T5.06 to T5.10 passes unchanged. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md))
4. **Given** the `default` pack, **when** a ticket runs, **then** it goes through planning with a strong tier and high reasoning (40 turns), tests first, waves of at most 8 agents with one owner per file, integration, the done check with 2 fix rounds, a converging review, the explanatory documents, the person's review and one commit. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), [🔀 FL-F5-02](../../specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md))
5. **Given** the same sample ticket run with the `default` pack and without packs, **when** the two runs are compared, **then** the steps, their order and their limits are the same, and the tests of the orchestrator pass unchanged. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), [📌 REQ-T06-14](../../specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md))
6. **Given** a pack that removes the plan's approval, the person's code review, the commit rule, the start rule, the credit check, the machine's limits, the verified assignee or a project check, **when** it is validated, **then** the schema refuses it, while a pack that only adds a check is accepted. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md))
7. **Given** the `default` pack, **when** it is read, **then** it names no provider, tool or model. ([📏 BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md))
8. **Given** a `harness.yaml` without `orchestrator.workflow` and `orchestrator.routing`, **when** it is read, **then** it is valid and the behaviour is today's. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- The check that a pack names no provider, tool or model on every adapter, see [T5.17](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The `quick` and `thorough` packs and the choice of a pack per ticket, see [T5.18](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The `hscaffold workflow` commands (update, new, check, explain), see [T5.19](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- Routing agent kinds to several AI coding tools, see [T5.20](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- Review lenses in parallel, see [T5.21](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The verified assignee before a ticket is planned or run, see [T5.23](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The model catalogues, see [T5.16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).

## 🧐 Assumptions

- The roadmap row names the step kinds as plan, claim, run, check, review and finish, while REQ-T06-14, I-T06-01 and D43 name run an agent, run a fixed command, integrate hand-offs, run a gate, stop for a person, commit and publish. The registry takes the specification's kinds, and the row's words are read as the stages of the `default` pack. The owner is to confirm.
- The roadmap row gives the models `src/hscaffold/model/workflow/`, which D54 and the repository layout do not allow (the folders of `model/` mirror the layers). The models go under `model/engine/orchestrator/pack/`.
- The row gives no place for the data of the `default` pack. It follows D56, which keeps the engine's data in `src/hscaffold/conf/`.
- The two keys of `harness.yaml` are added to `OrchestratorConfig` although the row's paths do not name it. `orchestrator.routing` is only accepted as optional here, its behaviour belonging to T5.20.
- The file format of a workflow pack, its key names and the form of the `engine` range are not stated by the specifications. The most conservative choice is taken: kebab-case keys (D38).
- The limits of the `default` pack that REQ-T06-14 does not give are those of today's flow, none is invented.
- BR-F5-12, BR-F5-13, UC-F5-12, FL-F5-02, REQ-T06-14 and I-T06-01 are marked proposed, waiting for the owner's confirmation of their "(Proposed)" items, the key names among them.
