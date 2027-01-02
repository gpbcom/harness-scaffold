🏠 [Harness-Scaffold specifications](../../README.md) › 🧩 [Functional capabilities](../README.md) › 📚 F4 Specifications

# 🧩 F4 Specifications

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

Phase: P3 of the [roadmap](../../00-vision/roadmap/README.md).

## 📑 Summary

A project is specified first, in the format of the source project's specifications: one page per item with its ID, from templates, checked so that every section is filled, every ID resolves and every link works. Code written before its specification is specified from the code (retro-specs), and the done check refuses a change that adds an unspecified route, job, event, state or screen.

## 🧺 Scope

- **Folder and templates:** the specifications folder created from the templates, which a project may override.
- **Pages:** each page created with its next free ID, its breadcrumb, its footer and its row in its folder's Contents.
- **Checks:** sections, IDs, links and navigation, and a Mermaid flowchart in every use case and flow (D29).
- **Semantic checks (V2):** wording, quality words, glossary, drift and contradictions, which only ask clarification questions and never change the result of the check ([BR-F4-08](business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)); what a change touches; change proposals as opt-in deltas; the data model enforced; personas and entities that nothing uses or that two pages describe, asked about first and refused while unanswered ([D58](../../06-decisions/product/d58-an-unclear-persona-or-entity-refuses-the-change.md)).
- **Pages that follow the code:** a page names only what the code has, the done check of each ticket failing on a name its tree lacks, the pages that name a moved file, folder or command rewritten in the ticket's change, and the statuses its merge makes true written with it ([BR-F4-15](business-rules/br-f4-15-the-specifications-name-only-what-the-code-has.md), [D68](../../06-decisions/product/d68-every-command-in-the-catalogue-and-specifications-that-follow-the-code.md)).
- **Retro-specs:** inventory of the code per language pack, coverage files, pages drawn from the code, findings, and the gate of the done check (the source project's TKT-34).

## 👤 Personas

[U05 Product owner](../../01-users/personas/u05-product-owner.md), [U03 Maintainer of an existing project](../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U02 Developer](../../01-users/personas/u02-developer.md).

## 🚫 Out of scope

- Writing the code: F5.

## ⚙️ Technical capabilities used

- [⚙️ T2 Language packs](../../03-technical/t02-language-packs/README.md)
- [⚙️ T6 Orchestrator](../../03-technical/t06-orchestrator/README.md)
- [⚙️ T7 Templates and managed files](../../03-technical/t07-templates-and-managed-files/README.md)

## 📜 Decisions

[D9](../../06-decisions/product/d9-modules-of-the-first-release.md), [D25](../../06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md), [D29](../../06-decisions/product/d29-flowcharts-are-mandatory.md), [D47](../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [D53](../../06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md), [D68](../../06-decisions/product/d68-every-command-in-the-catalogue-and-specifications-that-follow-the-code.md)

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 📝 |  | [Use cases](use-cases/README.md) | ✅ |
| 🔀 |  | [Flows](flows/README.md) | ✅ |
| 📏 |  | [Business rules](business-rules/README.md) | 🔄 |
| 🗃️ |  | [Data](data/README.md) | ✅ |
| 🖥️ |  | [Terminal screens](screens/README.md) | ✅ |

---

⬅️ [F3 Harness lifecycle](../f03-harness-lifecycle/README.md) · ⬆️ [Up](../README.md) · ➡️ [F5 Tickets](../f05-tickets/README.md)
