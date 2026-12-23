🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🕸️ [T6 Orchestrator](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T06-15 The `quick` and `thorough` packs beside the default

# 📌 REQ-T06-15 The `quick` and `thorough` packs beside the default

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must ship two more workflow packs beside `default`: `quick` for a small ticket, and `thorough` for a risky one, each chosen per ticket, `default` staying the choice of a ticket that names none.

## 💭 Why

The benchmark of BMAD and OpenSpec (2026-12-03) found the harness heavy for a small change, where its rivals have a light path ([D46](../../../06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)). A fast lane must keep the person's controls ([BR-F5-12](../../../02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)), so it is a pack and not a switch.

## ☑️ Acceptance criteria

1. Given the pack `quick`, when a ticket runs, then one implementing agent writes the tests and the code, the project's checks run, the person approves the plan and reviews the code, and no control of [BR-F5-12](../../../02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md) is skipped.
2. Given the pack `thorough`, when a ticket runs, then it adds review lenses ([REQ-T06-17](../../../03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)), a second planner's reading of the plan and a third fix round to `default`.
3. Given a ticket, when its size is read, then the engine proposes a pack and the person confirms or chooses another ([UC-F5-12](../../../02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md)).
4. Given a ticket with no pack named, when it runs, then it runs `default`.
5. Given the packs, when the contract suite runs, then each passes on every adapter ([REQ-T05-09](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md)), and a quick ticket's measured tokens and time are recorded for the head-to-head ([REQ-T11-06](../../../03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md)).
6. Given a project that sets none of the new keys, when it runs, then it behaves as today and its existing tests pass unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Controls of [BR-F5-12](../../../02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md) skipped by `quick` or `thorough`: 0. Tickets that change pack without the person's confirmation: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md).

## 🧪 Tests

`tests/engine/orchestrator/pack/shipped/` runs each pack through a stand-in runner on a small and on a risky sample ticket, on the three systems ([P5](../../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md), ticket T5.18).

## ❓ Open questions

None.

---

⬅️ [REQ-T06-14 The engine runs versioned workflow packs](req-t06-14-the-engine-runs-versioned-workflow-packs.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T06-16 Agent kinds routed to several AI coding tools](req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)
