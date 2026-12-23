🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🤖 [T5 AI coding tool adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T05-09 Packs and agent instructions are provider-neutral

# 📌 REQ-T05-09 Packs and agent instructions are provider-neutral

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A workflow pack and an agent pack must name no provider, no AI coding tool and no model, so that `hscaffold workflow check` refuses a pack that does, and the contract suite renders the agent pack for every adapter and runs the shipped packs on each.

## 💭 Why

The owner's request of 2026-12-11 wants the workflow to run unchanged on any provider's models, today's and tomorrow's ([D43](../../../06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [BR-F5-13](../../../02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)). A model name inside a pack goes stale with each release of a provider, and a pack that passes on one adapter and fails on another is a defect.

## ☑️ Acceptance criteria

1. Given a workflow pack or an agent pack that holds a model name or a provider name (the names the catalogues hold, and the tools' own names), when `hscaffold workflow check` runs on it, then it is refused and the line and the name are given.
2. Given the packs the engine ships, when the same check runs on them, then it passes, and a pack that fails it is a defect of the engine's release.
3. Given the agent pack, when the contract suite renders it for every registered adapter through `files()` ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)), then each rendering holds no tool's own name in the neutral text, and the generic tool names (`read`, `search`, `edit`, `write`, `shell`) are the only ones used.
4. Given a pack that adds a variant of an instruction for a model family, when it is measured better, then the neutral text stays the default and the one the tests run (Proposed).
5. Given the packs `default`, `quick` and `thorough`, when the contract suite runs, then each runs on every registered adapter through its stand-in executable, and a pack that passes on one adapter and fails on another is reported as a defect of the pack or of the adapter.
6. Given a pack that needs a capability (`headless`, `structured-output`, `hooks`), when it is run on a tool that lacks it, then the lack is reported ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)) and the run does not start if the lack is `headless`.
7. Given a project that sets none of the new keys, when it runs, then it behaves as today and its existing tests pass unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Shipped packs that name a provider, a tool or a model: 0. Adapters on which a shipped pack fails its stand-in run: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[T6 Orchestrator](../../../03-technical/t06-orchestrator/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md).

## 🧪 Tests

`tests/contract/ai/pack/` renders the agent pack for each adapter and runs the three shipped packs through each stand-in executable, and `workflow check` is given a pack with a model name. Run on the three systems ([P5](../../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md), ticket T5.17).

## ❓ Open questions

None.

---

⬅️ [REQ-T05-08 Antigravity CLI](req-t05-08-antigravity-cli.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T05-10 One model catalogue per provider](req-t05-10-one-model-catalogue-per-provider.md)
