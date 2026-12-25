🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › ⚙️ [Technical](README.md) › 📜 D43 Workflows as provider-neutral data

# 📜 D43 Workflows as provider-neutral data

**Status:** ✅ decided by the owner on 2026-12-11

## 🗺️ Context

[D13](d13-engine-orchestrator.md) made the ticket workflows engine code: the step order of [FL-F5-02](../../02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md) is fixed, and each AI coding tool adapter names its models in code (`TIER_MODELS`). So a better model, a better prompt or a new way of working needs a new release of the engine, then `upgrade` in every project. The owner asked, on 2026-12-11, for an agentic workflow that changes as the models improve, with no reinstall, today's workflow staying the default, and for a rework that runs on any provider's models, today's and tomorrow's.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **The engine runs versioned workflow definitions: workflow packs and agent packs that name no provider, tool or model, and one model catalogue per provider** | A better model of any provider changes a pin, not the engine. It needs a pack schema, a catalogue per provider and checks that keep packs neutral |
| Workflows stay engine code, with only the models, efforts and limits in `harness.yaml` | Simpler, but a new way of working needs a new engine release |
| Workflow packs that name their models | Quick to write, but a pack then works on one provider only, and goes stale with each release of a model |

## 🔑 Choice

The engine runs workflow definitions, and keeps in code only what it must know how to do.

- **Step kinds are code**: run an agent, run a fixed command, integrate hand-offs, run a gate, stop for a person, commit and publish. They change with the engine, rarely.
- **A workflow pack is data**: which steps a ticket goes through, in which order, which agent kind does each, how many agents at once, how many fix and review rounds, which review lenses and gates. It names no provider, tool or model: it asks for a tier (`strong`, `mid`, `light`), a reasoning level (`low`, `medium`, `high`), turn and time limits, generic tools and the capabilities a step needs.
- **An agent pack is data**: each agent kind's instructions, generic tools and hand-off format, in tool-neutral Markdown, rendered by each adapter into its tool's own files.
- **A model catalogue is data, one per provider**: for each tier the model, for each reasoning level the provider's own setting (an effort, a reasoning effort, a thinking budget), the turn limit, the context and the price per token. Each adapter's `TIER_MODELS` becomes the first catalogue of its provider.
- **The project pins them** in `harness.yaml` with the keys `orchestrator.workflow`, `orchestrator.routing` and `catalogues` (Proposed names), all optional. A project that says nothing runs the pack `default`, which is today's ticket flow with today's models, reasoning levels and turn limits, on the tool it chose ([D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- **Two more packs ship**, `quick` for a small ticket and `thorough` for a risky one. The ticket's size proposes one, and the person confirms.
- **The commands** are `workflow update`, `workflow new`, `workflow check` and `workflow explain` (Proposed names). `update` fetches newer packs and catalogues, checks their signature and their `engine` range, shows what would change (models, reasoning settings, turn limits, prices, steps) and changes nothing until the person confirms. The engine is not reinstalled. A rollback is the previous pin.
- **The same packs pass on every adapter.** The contract suite runs `default`, `quick` and `thorough` on each registered adapter through its stand-in executable, and `workflow check` refuses a pack that holds a model or provider name.
- **A sixth adapter** drives an open, multi-provider coding agent run headless, so that any provider's API and local models run the same packs. The agent is OpenCode, the owner's answer to [Q17](../../07-questions/q17-open-multi-provider-coding-agent-of-the-sixth-adapter.md).
- **What no pack can change**: the schema cannot express the removal of the plan's approval, the person's code review, one commit per ticket, the start rule, the shared credit check, the machine's limits, the verified assignee ([D44](../product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)) and the project's own checks. A pack may add checks, never remove them ([BR-F5-12](../../02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)).

D13's sentence "the workflows become engine code" now reads "the engine runs workflow definitions". The rest of D13 stands: the engine runs the task graph and starts each agent through the tool's headless mode.

## 🖋️ Decided by

The owner, on 2026-12-11, accepting the recommended option, with the compatibility rule of [D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

## 🌱 Consequences

- [📜 D13](d13-engine-orchestrator.md) is amended: workflows are data run by the engine, not code of the engine.
- A model change is a change of a catalogue pin, measured by the efficiency reports ([REQ-T06-18](../../03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)), and never a release of the engine.
- New requirements: [REQ-T06-14](../../03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md) (the engine runs packs), [REQ-T06-15](../../03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md) (`quick` and `thorough`), [REQ-T06-16](../../03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md) (agent kinds routed to several tools), [REQ-T05-09](../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md) (neutral packs), [REQ-T05-10](../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md) (one catalogue per provider) and [REQ-T05-12](../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md) (the sixth adapter).
- New pages in F3 and F5: [UC-F3-08](../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), [UC-F5-12](../../02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), [BR-F5-12](../../02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md) and [BR-F5-13](../../02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md).
- [📏 BR-F5-10](../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [I-T05-01](../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) and [I-T06-01](../../03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md) speak of generic tiers and reasoning levels that the provider's catalogue translates.
- [🛣️ P5](../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md) builds it in the epic E5.4, and the bootstrap harness of this repository gets its workflow constants and agent tiers as data now (T3.20 of [P3](../../00-vision/roadmap/phases/04-p3-rules-and-specifications.md)), to prove the idea before the engine exists.
- It rules out a workflow that names a model, a provider or a tool, a pack that removes a control of the person, and an engine release as the only way to change a model.

## 🔗 Related

[D13 The engine orchestrates the agents](d13-engine-orchestrator.md), [D41 One credit check shared by every session](d41-one-credit-check-shared-by-every-session.md), [D47 V2 keeps today's behaviour and asks when in doubt](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [Q17](../../07-questions/q17-open-multi-provider-coding-agent-of-the-sixth-adapter.md), [T5 AI coding tool adapters](../../03-technical/t05-ai-coding-tool-adapters/README.md), [T6 Orchestrator](../../03-technical/t06-orchestrator/README.md)

---

⬅️ [D42 CI minutes spent where they find faults](d42-ci-minutes-spent-where-they-find-faults.md) · ⬆️ [Up](README.md) · ➡️ [D54 The engine's code in layers, and one class per entity or action](d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)
