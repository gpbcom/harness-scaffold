🏠 [Harness-Scaffold specifications](../../README.md) › 🧩 [Functional capabilities](../README.md) › 🕵️ F8 QA persona fleet

# 🧩 F8 QA persona fleet

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

Phase: P8 of the [roadmap](../../00-vision/roadmap/README.md).

## 📑 Summary

A QA lead runs a fleet of AI agents that test the product black-box as its personas would: personas drawn from the specifications, scenarios planned for each release, runs in an isolated environment against the running product, verdicts from deterministic scripts, and bugs filed through the project-management adapter, each citing the specification it contradicts. It is designed from SimpleERP's QA fleet design (`qa/docs/SIMPLEERP-QA-FLEET.md`), whose later phases are built on this module.

## 🧺 Scope

- **Personas and scenarios:** from the specifications, enriched by research on how such people work.
- **Runs:** isolated, black-box: the specifications, the release manifest, the running interface and the public API, never the code.
- **Verdicts and reports:** deterministic scripts, reproducible bugs with their specification, replays.

## 👤 Personas

[U06 QA lead](../../01-users/personas/u06-qa-lead.md), [U05 Product owner](../../01-users/personas/u05-product-owner.md).

## 🚫 Out of scope

- Unit and end-to-end tests of the code: the language packs and F5.

## ⚙️ Technical capabilities used

- [⚙️ T4 Project-management adapters](../../03-technical/t04-project-management-adapters/README.md)
- [⚙️ T5 AI coding tool adapters](../../03-technical/t05-ai-coding-tool-adapters/README.md)
- [⚙️ T6 Orchestrator](../../03-technical/t06-orchestrator/README.md)

## 📜 Decisions

[D14](../../06-decisions/product/d14-qa-fleet-module-built-with-it.md)

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 📝 |  | [Use cases](use-cases/README.md) | 🔄 |
| 🔀 |  | [Flows](flows/README.md) | 🔄 |
| 📏 |  | [Business rules](business-rules/README.md) | 🔄 |
| 🗃️ |  | [Data](data/README.md) | 🔄 |
| 🖥️ |  | [Terminal screens](screens/README.md) | 🔄 |

---

⬅️ [F7 Rules and enforcement](../f07-rules-and-enforcement/README.md) · ⬆️ [Up](../README.md) · ➡️ [F9 Team collaboration](../f09-team-collaboration/README.md)
