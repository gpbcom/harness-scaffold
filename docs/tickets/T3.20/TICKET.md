# 🎫 T3.20: Workflow constants and agent tiers as provider-neutral data

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.20](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.4 Bootstrap harness V2](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the fixes of the harness that builds this repository (bootstrap harness only, removed after P5)

## 🔭 What it delivers

- The bootstrap harness only (Python 3.13, Linux): the constants of the workflows and the tier of each agent (TKT-7) move to `.claude/harness.json` as data that names no provider, as [D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) decides.
- Each agent's instructions in `.claude/agents/` end with its turn limit, and a test in `tests/harness/wiring/` ties that limit to the agent's setting, as [REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md) states.
- Each step of a run records its model and reasoning level, written by `.claude/workflows/ticket-run.js`, as [REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md) states.
- The tiers keep their meaning: planner, reviewer and analyst on the strongest tier, coding agents on the mid tier, mechanical work on the lightest, as [BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) states.
- The code is in `.claude/harness.json`, `.claude/agents/`, `.claude/workflows/ticket-run.js` and `tests/harness/wiring/`, as the roadmap row says.
- Today's behaviour is unchanged: every agent runs on the model it ran on before and the existing tests pass as they are ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📚 Features, use cases and business rules

- [📌 REQ-T06-18 Each step records its provider, model, reasoning level and turns](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)
- [📜 D43 Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- [📏 BR-F5-10 Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [📏 BR-F5-13 A workflow pack names no provider, tool or model](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)
- [📜 D34 Bootstrap harness copied from the source project](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T06-18 Each step records its provider, model, reasoning level and turns](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md): each step records its model and reasoning level, each agent's instructions end with its turn limit tied to its setting by a test.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the bootstrap harness (`.claude/`) and its tests only, and has no front end.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure of `docs/specs/05-non-functional/`.

## ☑️ Acceptance criteria

1. **Given** the constants of the workflows and the tier of each agent, **when** the harness reads them, **then** they come from `.claude/harness.json` as data that names no provider. ([📜 D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [📏 BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md))
2. **Given** an agent's instructions in `.claude/agents/`, **when** the wiring test runs, **then** they end with the turn limit of its setting, and the test fails when the two differ. ([📌 REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md))
3. **Given** a run of a ticket, **when** a step ends, **then** its model and reasoning level are recorded. ([📌 REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md))
4. **Given** each agent kind, **when** its tier is read from the data, **then** it is the model it ran on before: the planner, the reviewer and the analyst on the strongest tier, the coding agents on the mid tier, mechanical work on the lightest. ([📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md))
5. **Given** a run recorded before this ticket, **when** it is read, **then** it is shown as before. ([📌 REQ-T06-18](../../specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))
6. **Given** the existing tests of the bootstrap harness, **when** they run, **then** they pass as they are. ([📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- The engine's own version, with packs, catalogues and recorded provider, see [T5.25](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).
- The plan written from the planner's answer, see [T3.18](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- Fix routing and agent retries, which this ticket waits for, see [T3.14](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09).

## 🧐 Assumptions

- The roadmap row names no use case and no business rule: BR-F5-10 and BR-F5-13 are linked because they state the tiers and the provider-neutral wording the ticket moves into data.
- REQ-T06-18 is a Proposed page: its Proposed item (one role changed at a time in a candidate protocol) belongs to the efficiency reports of the engine and is not built here.
- The roadmap says the model and reasoning level of each step are recorded, and REQ-T06-18 adds provider, turns and tokens: only the model and reasoning level are built here, as the row states.
- The shape of `.claude/harness.json` is not specified: the planner proposes it, keeping every value of today's workflows and agents, so that every agent runs on the model it ran on before.
- T3.20 waits for T3.14 because both edit `.claude/workflows/ticket-run.js`, as the risks table of the phase page says.
