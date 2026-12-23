🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F4-05 Change proposal

# 🗃️ E-F4-05 Change proposal

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A change proposal states a change of the specifications as items added, modified and removed, against the living pages, so that the change is read and checked apart and merged when its ticket is done ([UC-F4-11](../use-cases/uc-f4-11-propose-a-change-as-a-delta.md)).

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `ticket` | Ticket ID | Yes | A roadmap ticket | `T2.13` |
| `added` | List of items | No | Each with a new page's ID and kind, free per [BR-F4-02](../business-rules/br-f4-02-ids-never-change-and-are-never-reused.md) | `BR-F4-12` |
| `modified` | List of items | No | Each with an existing ID and its new text | `UC-F4-03` |
| `removed` | List of IDs | No | Each an existing ID, withdrawn and never reused | `BR-F4-99` |
| `state` | `open`, `merged` or `archived` | Yes | See the lifecycle | `open` |
| `merged-at` | Date | When merged | Written by the merge | `2026-12-11` |

The field names are Proposed. At least one of `added`, `modified` and `removed` is not empty.

## 🧬 Relations

- Targets the pages of [E-F4-01](e-f4-01-specification-page.md) by their IDs ([E-F4-02](e-f4-02-specification-id.md)).
- An OpenSpec change imported by [UC-F2-08](../../f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md) becomes one proposal.

## ♻️ Lifecycle

| State | Meaning | Moved by |
| --- | --- | --- |
| Open | Written and checked, not merged | `hscaffold spec change new`, `check` |
| Merged | Its items are in the living pages | `hscaffold spec change merge`, after the person's confirmation |
| Archived | Kept for the record | `hscaffold spec change archive` |

## 📍 Where it is stored

`docs/harness/changes/<ticket>.md` while open, and `docs/harness/changes/archive/<ticket>.md` afterwards (Proposed), in the project.

## 🛂 Format and validation

Markdown with the sections `## Added`, `## Modified` and `## Removed`, each a table of ID and text. `spec change check` reports an unknown or taken ID and names the item.

## 🔗 Used by

[UC-F4-11](../use-cases/uc-f4-11-propose-a-change-as-a-delta.md), [BR-F4-11](../business-rules/br-f4-11-in-place-editing-stays-the-default.md), [UC-F2-08](../../f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md).

## ❓ Open questions

None.

---

⬅️ [E-F4-04 Glossary term](e-f4-04-glossary-term.md) · ⬆️ [Up](README.md) · ➡️ [E-F4-06 Clarification question](e-f4-06-clarification-question.md)
