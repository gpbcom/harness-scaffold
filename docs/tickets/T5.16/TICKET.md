# 🎫 T5.16: One model catalogue per provider, and generic reasoning levels

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T5.16](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15) in [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Phase:** [🛣️ P5: Orchestrator and tickets](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md)
- **Sprint:** [S15](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s15), no fixed dates (sprints are ordering groups): A ticket from planning to a passing done check, with no provider overloaded, and the interview facilitated
- **Epic:** [E5.4 Workflows as data](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#epics): the engine runs versioned workflow packs and model catalogues that name no provider, with `quick` and `thorough` beside `default`, routing to several tools and a sixth adapter

## 🔭 What it delivers

- One model catalogue per provider: the tier (`strong`, `mid`, `light`) to model, the reasoning level (`low`, `medium`, `high`) to the provider's own setting, the turn limit, the context and the prices, as [REQ-T05-10](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md) states, in `src/hscaffold/catalogue/` and `src/hscaffold/model/catalogue/`.
- The tier mapping of each adapter of T5.02 (Claude Code, Codex, Gemini CLI, Cursor) becomes its provider's first catalogue, with the same models, in `src/hscaffold/adapter/ai/claude/`, `codex/`, `gemini/` and `cursor/`.
- `model_for_tier` reads the catalogue and a new `setting_for_reasoning` turns a reasoning level into the provider's setting, in `src/hscaffold/adapter/ai/tool.py`, as [I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) describes.
- A tool that lacks a setting is reported, with what replaces it (the engine's time limit), as [REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) requires.
- The tests in `tests/contract/ai/catalogue/`.

## 📚 Features, use cases and business rules

- [📌 REQ-T05-10 One model catalogue per provider](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [📏 BR-F5-10 Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [📜 D43 Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md): a model catalogue is data, one per provider, and each adapter's `TIER_MODELS` becomes the first catalogue of its provider.
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): today's behaviour is unchanged.

## 🏗️ Technical pages it builds on

- [📌 REQ-T05-10 One model catalogue per provider](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md): the catalogue's content, its first build from `TIER_MODELS` and the contract suite over every tier and level.
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): `model_for_tier` reads the catalogue pinned for the provider.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds catalogues and adapter methods and changes no front end.

## 📊 Budgets touched

- The ticket touches no budget: the roadmap row and the specifications give it none.

## ☑️ Acceptance criteria

1. **Given** each adapter, **when** its catalogue is read, **then** it returns for each tier the model T5.02 maps today, and the contract suite of T5.02 passes unchanged. ([📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [📌 REQ-T05-10](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md))
2. **Given** a reasoning level `low`, `medium` or `high`, **when** `setting_for_reasoning` is called on each stand-in tool, **then** it returns the setting of its provider: an effort, a reasoning effort or a thinking budget. ([📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md), [📌 REQ-T05-10](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md))
3. **Given** a catalogue, **when** it is read, **then** it holds each model's turn limit, context and price per token, and a figure it does not know is `not known`. ([📌 REQ-T05-10](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), [🔌 I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md))
4. **Given** a tool with no turn limit or no reasoning setting, **when** the limit or the level is asked for, **then** it is reported as a degradation and the engine's time limit stands in for the turns. ([📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), [📌 REQ-T05-10](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md))
5. **Given** the contract suite, **when** it runs, **then** it builds the headless command of each adapter for every tier and every level of its catalogue, against its stand-in executable. ([📌 REQ-T05-10](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md), [🔌 I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md))
6. **Given** a project that sets none of the new keys, **when** it runs, **then** it behaves as today: the `default` pack reproduces today's flow and its existing tests pass unchanged. ([📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [📌 REQ-T05-10](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md))

## 🚫 Out of scope

- Provider neutrality checked on every adapter, see [T5.17](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The workflow packs and `hscaffold workflow update`, which fetches newer catalogues, see [T5.15](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16) and [T5.19](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s16).
- The agent runs through each tool's headless mode, see [T5.02](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md#s14).

## 🧐 Assumptions

- The `catalogues` pin in `harness.yaml` and `ai-tools[].tiers` are Proposed in REQ-T05-10 and BR-F5-10; the roadmap row does not list them, so this ticket does not build the pin and keeps today's per-tool tier override as it is.
- Fetching and previewing a newer catalogue (criterion 6 of REQ-T05-10) belongs to the `workflow update` command of T5.19, not to this ticket.
- The settings each provider's reasoning level maps to (values of the effort, reasoning effort or thinking budget) are not stated by the specifications; the most conservative choice is taken, to be confirmed by the owner.
- Prices and contexts of models the specifications do not give are `not known`, none is invented.
