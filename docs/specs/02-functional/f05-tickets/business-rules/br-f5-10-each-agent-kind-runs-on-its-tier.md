🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F5-10 Each agent kind runs on its tier

# 📏 BR-F5-10 Each agent kind runs on its tier

**Status:** ✅ specified

## 🗣️ Statement

Each agent kind runs on its tier: the planner, the reviewer and the analyst on the strongest model, the coding agents on a mid tier, and mechanical work on the lightest. The adapter of each AI tool maps a tier to its models. A tier (`strong`, `mid`, `light`) and a reasoning level (`low`, `medium`, `high`) are generic words: the catalogue of the tool's provider turns them into its model and its own setting ([D43](../../../06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [REQ-T05-10](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)).

## 💭 Why

Errors in a plan or a review cost whole waves, while most coding work does not need the strongest model. Fixing the tiers keeps the cost predictable, and the same behaviour on every AI tool.

## 🔎 Examples

| Case | Result |
|---|---|
| `planner`, `reviewer`, `efficiency-analyst`, `spec-reviewer` | Strongest tier |
| `implementer`, `test-writer`, `frontend-implementer`, `integrator`, `ticket-writer`, `explainer`, `screen-drawer`, `mockup-drawer`, `data-modeller`, `interviewer`, `persona-writer`, `scenario-writer`, `qa-triager`, `convention-analyst` | Mid tier |
| `doc-writer`, `scribe`, `verifier`, `runner`, `spec-writer`, `spec-judge` | Lightest tier |
| A fixed command | Run by the engine, no agent |
| A reasoning level `high` | The provider's own setting for it: an effort, a reasoning effort or a thinking budget. A provider with none is a lack, reported ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)) |
| A project that sets nothing | Today's tiers and today's models: the first catalogue of each provider is today's mapping |
| A tool with one model only | All tiers map to it, and the report says so ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)) |

## 📍 Applies to

- [📝 UC-F5-01](../../../02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md)
- [📝 UC-F5-02](../../../02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-04](../../../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [📝 UC-F5-06](../../../02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- [📝 UC-F5-10](../../../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)

## 🚧 Exceptions

A tool that cannot choose a model.

## 🎛️ Configurable

Yes, per AI tool, in `ai-tools.<tool>.tiers`. The default mapping comes from each adapter, as the first catalogue of its provider, which a project may pin and update apart from the engine ([UC-F3-08](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md)).

## ❓ Open questions

None.

---

⬅️ [BR-F5-09 The machine is never saturated](br-f5-09-the-machine-is-never-saturated.md) · ⬆️ [Up](README.md) · ➡️ [BR-F5-11 A verified assignee before a ticket is planned or run](br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
