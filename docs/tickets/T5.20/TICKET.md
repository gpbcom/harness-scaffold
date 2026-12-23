# 🎫 T5.20: Agent kinds routed to several AI coding tools

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.20](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16), no fixed dates (sprints are ordering groups): The whole method, for one ticket and for a group, the flow as data, the specifications from the interview and parity with the bootstrap
- **Epic:** [E5.4 Workflows as data](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the engine runs versioned workflow packs and model catalogues that name no provider, with `quick` and `thorough` beside `default`, routing to several tools and a sixth adapter

## 🔭 What it delivers

- Each agent kind of a pack routed to one of the AI coding tools of `ai-tools` through `orchestrator.routing` (Proposed name), in `src/hscaffold/engine/orchestrator/routing/`, as [REQ-T06-16](../../specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) states.
- The default, every agent kind on the first tool of `ai-tools`, as today, as [REQ-T06-16](../../specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) and [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) state.
- One credit budget per provider, shared as before, across the tools of a routed run, as [REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) states.
- The tests in `tests/engine/orchestrator/routing/`, which run the `default` pack routed across two stand-in adapters and with no routing, as [REQ-T06-16](../../specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T06-16 Agent kinds routed to several AI coding tools](../../specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md): "The orchestrator must be able to run each agent kind on any tool of `ai-tools`".
- [📌 REQ-T06-09 One credit check shared by every session](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md): one credit check "for each provider of the AI coding tools", shared by every session and run.
- [📌 REQ-T05-10 One model catalogue per provider](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md): a routed kind takes the tier and level of its tool's provider catalogue, and `ai-tools[].tiers` still overrides one tier for one tool.
- [📌 REQ-T01-02 `harness.yaml` validated with clear errors](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md): a refused value names the file, the field, the value and the values expected.
- [📏 BR-F5-10 Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md): each agent kind runs on its tier, whatever the tool.
- [📏 BR-F5-12 No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md): no pack, override or project setting removes a control, the routing included.
- [📝 UC-F5-04 Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md): the run whose agents are routed.
- [📜 D43 Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md): the project pins `orchestrator.routing`, optional, and a project that says nothing runs on the tool it chose.
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project that sets no new key behaves as today.

## 🏗️ Technical pages it builds on

- [🔌 I-T06-01 Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md): under Operations, `AgentRun(adapter, request)` runs one task through one adapter, and `SEAgentUnavailable` names a missing tool and the fix.
- [🏗️ Configuration](../../technical/configuration.md#orchestrator): `orchestrator.routing` "maps each agent kind to the AI coding tool that serves it", and its behaviour "comes with T5.20".

## 🖥️ Screens touched

- ➖ No screen: the ticket builds engine code and changes no front end.

## 📊 Budgets touched

- [🎚️ Maintainability](../../specs/05-non-functional/maintainability.md#measure): NFR-MAINT-10, with none of the keys of V2 every test that passed before passes unchanged, with the same output and exit codes.
- [🎚️ Platforms](../../specs/05-non-functional/platforms.md): NFR-PLAT-01 and NFR-PLAT-09, the same behaviour and tests on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** two stand-in tools and an `orchestrator.routing` that sends the reviewer to the second, **when** a ticket runs, **then** the reviewer runs on the second tool and the workers on the first, each with the tier and level of its provider's catalogue. ([📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
2. **Given** a routing that names a tool not in `ai-tools`, **when** `harness.yaml` is loaded, **then** it is refused and the message names the tools that are in `ai-tools`. ([📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [📌 REQ-T01-02](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md))
3. **Given** no `orchestrator.routing`, **when** a ticket runs, **then** every agent kind runs on the first tool of `ai-tools` and the tests of T5.07 pass unchanged. ([📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
4. **Given** a routed tool that is not installed, **when** the run is started, **then** it is reported with the agent kind and the tool, as an error and not a crash. ([📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [🔌 I-T06-01](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md))
5. **Given** a run of the `default` pack routed across two stand-in adapters, **when** it ends, **then** each agent kind went to its tool, the journal records the tool of each step and no agent started on a tool the routing does not name. ([📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [📌 REQ-T06-16](../../specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md))
6. **Given** a run routed across two providers, **when** the credit check meters them and one answers 429, **then** each provider has its own budget and only that provider's agents are held. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [📌 REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md))
7. **Given** a routing, **when** a pack's controls are read, **then** none is removed or changed by it. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md))
8. **Given** a project that sets none of the new keys, **when** it runs, **then** it behaves as today, the `default` pack reproduces today's flow and its existing tests pass unchanged. ([📏 BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [📝 UC-F5-04](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- The model catalogues a routed tool reads, see [T5.16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- The shared credit check itself, see [T5.14](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15).
- The check that a pack names no provider, tool or model on every adapter, see [T5.17](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- Recording the provider, model, reasoning level and turns of each step, see [T5.25](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The adapter for an open, multi-provider coding agent, see [T5.26](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).

## 🧐 Assumptions

- The configuration page says a routing value may carry its model in parentheses, while the model already in the code accepts a kebab-case tool name only, and REQ-T06-16 maps a kind to a tool of `ai-tools`. The most conservative choice is taken: a tool name only, with no model.
- The roadmap row gives only `engine/orchestrator/routing/` and its tests. Refusing a tool that is not in `ai-tools` (the load of `harness.yaml`), recording the tool in the journal and using the routing where agents are started may need changes outside those folders.
- REQ-T06-16 asks for the tool of each step in the journal and cites REQ-T06-18, which T5.25 builds. This ticket records the tool only.
- A routing that names only some agent kinds leaves every other kind on the first tool of `ai-tools`.
- The specifications do not say what a run does when `ai-tools` is empty. Today's behaviour is kept.
- REQ-T06-16, REQ-T06-09, REQ-T05-10, REQ-T01-02, BR-F5-10, BR-F5-12 and I-T06-01 are marked proposed, waiting for the owner's confirmation of their "(Proposed)" items, the key names among them.
