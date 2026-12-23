🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🤖 [T5 AI coding tool adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T05-10 One model catalogue per provider

# 📌 REQ-T05-10 One model catalogue per provider

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must hold one model catalogue for each provider, that turns a tier into the provider's model, a reasoning level into the provider's own setting, and holds the turn limit, the context and the price per token, updated apart from the engine and overridable per project.

## 💭 Why

Each adapter hard-codes its models in `TIER_MODELS`, and a model name in the engine goes stale with each release of a provider ([D43](../../../06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)). The reasoning level and the turn limit are in no specification yet, and the prices are needed to compare a model of one provider with another's on the same scale ([REQ-T06-18](../../../03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)).

## ☑️ Acceptance criteria

1. Given a provider, when its catalogue is read, then it maps each tier (`strong`, `mid`, `light`) to a model and each reasoning level (`low`, `medium`, `high`) to the provider's own setting: an effort for Anthropic, a reasoning effort for OpenAI, a thinking budget for Google.
2. Given a catalogue, when it is read, then it also holds each model's turn limit, its context and its price per token, and a figure it does not know is `not known`.
3. Given the adapters of today, when the first catalogues are built, then each adapter's `TIER_MODELS` becomes the first catalogue of its provider with the same models, so that a project that sets nothing runs on the same models as today.
4. Given `catalogues` in `harness.yaml` (Proposed), when a pin is set, then the catalogue of that version is read, and `ai-tools[].tiers` of [BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) still overrides one tier for one tool.
5. Given a provider with no reasoning setting or a tool with no turn limit, when the level or the limit is asked for, then it is a lack, degraded and reported, and the engine's time limit stands in for the turns ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
6. Given a newer catalogue, when `hscaffold workflow update` fetches it, then it is shown in the preview (models, settings, limits, prices) and nothing changes until the person confirms ([UC-F3-08](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), [REQ-T01-07](../../../03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)).
7. Given the contract suite, when it runs, then it builds the headless command of each adapter for every tier and every level of its catalogue, against its stand-in executable.
8. Given a project that sets none of the new keys, when it runs, then it behaves as today and its existing tests pass unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Model names in the engine's code outside the catalogues: 0. Tiers and levels the contract suite builds a command for, per adapter: all.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[T6 Orchestrator](../../../03-technical/t06-orchestrator/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md).

## 🧪 Tests

`tests/contract/ai/` and the tests of `src/hscaffold/catalogue/` read each catalogue, build each command, and compare a project that sets nothing with today's models. Run on the three systems ([P5](../../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md), ticket T5.16).

## ❓ Open questions

None.

---

⬅️ [REQ-T05-09 Packs and agent instructions are provider-neutral](req-t05-09-packs-and-agent-instructions-are-provider-neutral.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T05-11 A common layer for any AI coding tool](req-t05-11-a-common-layer-for-any-ai-coding-tool.md)
