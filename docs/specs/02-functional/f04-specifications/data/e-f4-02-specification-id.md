🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F4-02 Specification ID

# 🗃️ E-F4-02 Specification ID

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A specification ID names one item of the specifications for good. It is what pages, tickets, code and commits cite, and what the check resolves to a page.

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `kind` | Letters | Yes | The kind of the page: `UC`, `FL`, `BR`, `E`, `S`, `REQ`, `I`, `NFR`, `D`, `Q`, `U` | `UC` |
| `owner` | `F<n>` or `T<nn>` | Yes, but for `D`, `Q`, `U` | The capability that holds the page: functional `F1` to `F10`, technical `T01` to `T12` | `F4` |
| `number` | Integer, two digits at least | Yes | Highest of the kind and owner plus one, never reused ([BR-F4-02](../../../02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)) | `07` |
| `text` | Text | Yes | The kind, owner and number joined with dashes; decisions and questions are `D<n>` and `Q<n>`, personas `U<nn>` | `UC-F4-07`, `D29`, `Q6` |

## 🧬 Relations

- Is the `id` of one [E-F4-01](../../../02-functional/f04-specifications/data/e-f4-01-specification-page.md), and is cited by pages, tickets and code.
- A retro-spec item cites it, and a coverage row lists it ([E-F4-03](../../../02-functional/f04-specifications/data/e-f4-03-coverage-row.md)).

## ♻️ Lifecycle

Allocated at page creation under a lock ([UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md)), kept for the life of the page, kept as a gap when the page is withdrawn, and never reallocated.

## 📍 Where it is stored

In the file name and the title of its page, and in the Contents of its folder. A record of retired IDs, if the ticket T3.06 adds one, sits beside the folder README (Proposed).

## 🛂 Format and validation

The text matches the pattern of its kind. A page is refused when its ID is missing, duplicated or does not match its folder. A cited ID that resolves to no page is a breach of the IDs check ([UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)); the report prints the line and the ID as written.

## 🔗 Used by

[UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md), [UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), [UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md), [UC-F4-06](../../../02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md).

## ❓ Open questions

None.

---

⬅️ [E-F4-01 Specification page](e-f4-01-specification-page.md) · ⬆️ [Up](README.md) · ➡️ [E-F4-03 Coverage row](e-f4-03-coverage-row.md)
