🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-16 Agent kinds routed to several AI coding tools

# 📌 REQ-T06-16 Agent kinds routed to several AI coding tools

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The orchestrator must be able to run each agent kind on any tool of `ai-tools`, so that one run uses several providers, the default being every kind on the first tool, and one credit budget is kept for each provider.

## 💭 Why

A team may want its reviewer on another provider than its implementers, which brings other blind spots to the review ([D43](../../../06-decisions/technical/d43-workflows-as-provider-neutral-data.md)). The credit check already holds one budget per provider ([REQ-T06-09](../../../03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)).

## ☑️ Acceptance criteria

1. Given `orchestrator.routing` (Proposed), when it maps an agent kind to a tool of `ai-tools`, then that kind runs through that tool's adapter, with the tier and level of its provider's catalogue ([REQ-T05-10](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)).
2. Given a routing that names a tool not in `ai-tools`, when `harness.yaml` is loaded, then it is refused with the names that are, as for any key ([REQ-T01-02](../../../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).
3. Given no `orchestrator.routing`, when a ticket runs, then every kind runs on the first tool of `ai-tools`, as today.
4. Given a run routed across two stand-in adapters, when it runs the `default` pack, then each kind goes to its tool and the journal records the tool of each step ([REQ-T06-18](../../../03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)).
5. Given two providers, when the credit check meters them, then each has its own budget and a 429 on one holds only that provider's agents ([REQ-T06-09](../../../03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)).
6. Given a routing, when a pack's controls are read, then none is removed or changed by it ([BR-F5-12](../../../02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)).
7. Given a project that sets none of the new keys, when it runs, then it behaves as today and its existing tests pass unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Agents started on a tool the routing does not name: 0. Runs that share one budget across two providers: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md).

## 🧪 Tests

`tests/engine/orchestrator/routing/` runs the `default` pack routed across two stand-in adapters and with no routing, on the three systems ([P5](../../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md), ticket T5.20).

## ❓ Open questions

None.

---

⬅️ [REQ-T06-15 The `quick` and `thorough` packs beside the default](req-t06-15-quick-and-thorough-packs-beside-the-default.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-17 Review lenses run in parallel](req-t06-17-review-lenses-run-in-parallel.md)
