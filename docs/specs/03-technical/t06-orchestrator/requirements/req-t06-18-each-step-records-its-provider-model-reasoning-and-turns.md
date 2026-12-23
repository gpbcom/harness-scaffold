🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-18 Each step records its provider, model, reasoning level and turns

# 📌 REQ-T06-18 Each step records its provider, model, reasoning level and turns

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The orchestrator must record, for each step of a run, the provider, the model, the reasoning level and the turns used, must end each agent's instructions with its turn limit tied to its setting by a test, and the efficiency reports must compare them and compute the cost from the catalogue's prices.

## 💭 Why

A new model or a new pack is tried, not assumed: it is run on the next tickets and its efficiency report compared with the current pin's ([D43](../../../06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [REQ-T06-07](../../../03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)). The comparison is fair only if every provider is measured on the same scale.

## ☑️ Acceptance criteria

1. Given a step, when it ends, then the journal holds its provider, model, reasoning level, turns used and tokens, each `not known` when it cannot be read.
2. Given an agent's instructions, when they are rendered, then they end with the turn limit of its setting, and a test fails when the two differ.
3. Given an efficiency report, when it is written, then it compares each role at each level with the current pin on time, tokens, rework and review findings, and computes the cost from the prices of the provider's catalogue ([REQ-T05-10](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)).
4. Given the protocol, when a candidate is tried, then one role changes at a time and the report keeps the change only if it wins (Proposed).
5. Given a run recorded before this requirement, when it is read, then it is shown as before ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Steps without a recorded provider and model: 0. Agents whose instructions state a limit that differs from their setting: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md) (the efficiency reports).

## 🧪 Tests

A stand-in run through two adapters and a test that reads each agent's instructions against its setting, on the three systems ([P5](../../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md), ticket T5.25).

## ❓ Open questions

None.

---

⬅️ [REQ-T06-17 Review lenses run in parallel](req-t06-17-review-lenses-run-in-parallel.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-19 The engine does everything the bootstrap does before replacing it](req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md)
