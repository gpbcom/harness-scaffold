🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F5-10 Each agent kind runs on its tier

# 📏 BR-F5-10 Each agent kind runs on its tier

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## Statement

Each agent kind runs on its tier: the planner, the reviewer and the analyst on the strongest model, the coding agents on a mid tier, and mechanical work on the lightest. The adapter of each AI tool maps a tier to its models.

## Why

Errors in a plan or a review cost whole waves, while most coding work does not need the strongest model. Fixing the tiers keeps the cost predictable, and the same behaviour on every AI tool.

## Examples

| Case | Result |
|---|---|
| `planner`, `reviewer`, `efficiency-analyst` | Strongest tier |
| `implementer`, `test-writer`, `frontend-implementer`, `integrator`, `ticket-writer`, `explainer` | Mid tier |
| `doc-writer`, `scribe`, `verifier`, `runner` | Lightest tier |
| A fixed command | Run by the engine, no agent |
| A tool with one model only | All tiers map to it, and the report says so ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)) |

## Applies to

- [UC-F5-01](../../../02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md)
- [UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [UC-F5-06](../../../02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- [UC-F5-10](../../../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)

## Exceptions

A tool that cannot choose a model.

## Configurable

Yes, per AI tool, in `ai_tools.<tool>.tiers` (Proposed). The default mapping comes from each adapter.

## Open questions

None.

---

⬅️ [BR-F5-09 The machine is never saturated](br-f5-09-the-machine-is-never-saturated.md) · ⬆️ [Up](README.md)
