🏠 [Harness-Scaffold specifications](../../README.md) › 🧩 [Functional capabilities](../README.md) › 📚 F4 Specifications

# 📚 F4 Specifications

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

Phase: P3 of the [roadmap](../../00-vision/roadmap/README.md).

## Summary

A project is specified first, in the format of SimpleERP's specifications: one page per item with its ID, from templates, checked so that every section is filled, every ID resolves and every link works. Code written before its specification is specified from the code (retro-specs), and the done check refuses a change that adds an unspecified route, job, event, state or screen.

## Scope

- **Folder and templates:** the specifications folder created from the templates, which a project may override.
- **Pages:** each page created with its next free ID, its breadcrumb, its footer and its row in its folder's Contents.
- **Checks:** sections, IDs, links and navigation, and a Mermaid flowchart in every use case and flow (D29).
- **Retro-specs:** inventory of the code per language pack, coverage files, pages drawn from the code, findings, and the gate of the done check (SimpleERP's TKT-34).

## Personas

[U05 Product owner](../../01-users/personas/u05-product-owner.md), [U03 Maintainer of an existing project](../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U02 Developer](../../01-users/personas/u02-developer.md).

## Out of scope

- Writing the code: F5.

## Technical capabilities used

- [T2 Language packs](../../03-technical/t02-language-packs/README.md)
- [T6 Orchestrator](../../03-technical/t06-orchestrator/README.md)
- [T7 Templates and managed files](../../03-technical/t07-templates-and-managed-files/README.md)

## Decisions

[D9](../../06-decisions/product/d9-modules-of-the-first-release.md), [D25](../../06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md), [D29](../../06-decisions/product/d29-flowcharts-are-mandatory.md)

## Contents

| | ID | Page | Status |
|---|---|---|---|
| 📝 |  | [Use cases](use-cases/README.md) | 🔄 |
| 🔀 |  | [Flows](flows/README.md) | 🔄 |
| 📏 |  | [Business rules](business-rules/README.md) | 🔄 |
| 🗃️ |  | [Data](data/README.md) | 🔄 |
| 🖥️ |  | [Terminal screens](screens/README.md) | 🔄 |

---

⬅️ [F3 Harness lifecycle](../f03-harness-lifecycle/README.md) · ⬆️ [Up](../README.md) · ➡️ [F5 Tickets](../f05-tickets/README.md)
