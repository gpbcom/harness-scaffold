🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F4-03 Coverage row

# 🗃️ E-F4-03 Coverage row

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A coverage row maps one item of the code (a route, job, event, state or screen) to the specification pages that cover it. The rows of an owner are its coverage file: they are how the tool tells specified code from unspecified code, and how the gate judges an added item.

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `kind` | `route`, `job`, `event`, `state`, `screen` | Yes | A kind some language pack scans; the pack may declare more kinds (Proposed) | `route` |
| `item` | Text | Yes | Name of the item as the scanner reads it | `POST /v1/imports` |
| `evidence` | Link | Yes | A link to the item's file and line, written by the tool | `src/api/imports.py#L42` |
| `covered-by` | IDs, a technical link or a decision | Yes, filled by a person or an agent | Spec IDs that exist; or `🛠️ technical: [page](link#anchor)` with an existing page and anchor; or `🚫 not specified: D<n>` with an existing decision | `UC-F3-04, BR-F3-02` |
| `owner` | `F<n>`, `T<nn>` or `unowned` | Yes | By the IDs the code cites most, else the longest folder of `specs.owners` above it, else `unowned` | `F3` |
| `pack` | Text | Yes | The language pack whose scanner found it | `python` |

## 🧬 Relations

- Cites [E-F4-02](../../../02-functional/f04-specifications/data/e-f4-02-specification-id.md) IDs and the pages ([E-F4-01](../../../02-functional/f04-specifications/data/e-f4-01-specification-page.md)) they name.
- Its file lists the kinds that were scanned and the kinds that were not (Proposed).

## ♻️ Lifecycle

| State | Meaning | Moved by |
| --- | --- | --- |
| Empty | Row written by the skeleton, **Covered by** blank | `skeleton` |
| Covered | Cell valid | The person or the agent |
| Invalid | Cell names an ID, page or decision that does not exist | A page deleted or renumbered |
| Stale | The item no longer exists in the code | The code changed |
| Missing | An item has no row | New code, or a row removed |

`check` prints each row that is empty, invalid, stale or missing.

## 📍 Where it is stored

`<specs.retro.folder>/coverage/<owner>.md` (default `docs/harness/retro-specs/coverage/<owner>.md`, Proposed), one file per owner, in the project. The skeleton is written once and never overwritten: filled rows stay.

## 🛂 Format and validation

A Markdown table with the columns `| Kind | Item | Evidence | Covered by |`. `hscaffold spec retro check` ([UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md)) reports the file, the row and the reason for each breach, and prints nothing when all is right.

## 🔗 Used by

[UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md), [UC-F4-06](../../../02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md), [UC-F4-07](../../../02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md).

## ❓ Open questions

None.

---

⬅️ [E-F4-02 Specification ID](e-f4-02-specification-id.md) · ⬆️ [Up](README.md) · ➡️ [E-F4-04 Glossary term](e-f4-04-glossary-term.md)
