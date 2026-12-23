🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F4-01 Specification page

# 🗃️ E-F4-01 Specification page

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A specification page is the unit of the specifications: one item of a project (a use case, a rule, an entity...) in one Markdown file, with its ID, its status, its breadcrumb, its sections and its footer. The tool needs it to create, check and link pages.

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `id` | Text | Yes | The ID of the page ([E-F4-02](../../../02-functional/f04-specifications/data/e-f4-02-specification-id.md)), also the start of its file name | `BR-F4-07` |
| `kind` | One of `UC`, `FL`, `BR`, `E`, `S`, `REQ`, `I`, `NFR`, `D`, `Q`, `U` (Proposed list) | Yes | Fixes the template and the folder | `BR` |
| `title` | Text | Yes | One line, starts with the kind's icon in the heading | `Every use case and every flow has its flowchart` |
| `path` | Path | Yes | Under `specs.folder`, in the folder of its kind and owner, named from the ID and the title | `02-functional/f04-specifications/business-rules/br-f4-07-...md` |
| `status` | Status | Yes | One of the statuses below | `🔄 proposed` |
| `breadcrumb` | Links | Yes | Home, section, folder, page; every link resolves | `🏠 ... › 📏 Business rules › BR-F4-07` |
| `sections` | Ordered list of headings | Yes | The `##` headings of its template, in order, none blank ([BR-F4-03](../../../02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md)) | `## Statement` |
| `footer` | Links | Yes | Previous, up and next page of its folder | `⬅️ ... · ⬆️ Up · ➡️ ...` |
| `contents-row` | Table row | Yes | A row in the Contents of its folder README with its ID, title and status | `\| 📏 \| BR-F4-07 \| ... \| 🔄 \|` |
| `origin` | `written` or `drawn from the code` | Yes | Set at creation; `drawn from the code` pages also carry that status until confirmed | `written` |

## 🧬 Relations

- Cites other pages by their IDs, and is cited by them, by tickets and by code ([E-F4-02](../../../02-functional/f04-specifications/data/e-f4-02-specification-id.md)).
- A page drawn from the code is covered by, and listed in, a row of the coverage file ([E-F4-03](../../../02-functional/f04-specifications/data/e-f4-03-coverage-row.md)).
- Its template is a managed file, or an override ([E-F3-02](../../../02-functional/f03-harness-lifecycle/data/e-f3-02-override.md)).

## ♻️ Lifecycle

| Status | Meaning | Moved by |
| --- | --- | --- |
| `⬜` to specify | Created, template not filled | `hscaffold spec new` |
| `🔄` proposed | Filled, waiting for the owner to confirm its "(Proposed)" items | The author |
| `🔄 drawn from the code` | Filled from the code ([BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)) | `hscaffold spec new` from the code |
| `✅` specified | Confirmed by the owner | The owner |
| `❓` open | An open question | The author |
| `🚫` out of scope or withdrawn | Dropped; its ID stays ([BR-F4-02](../../../02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)) | The owner |

## 📍 Where it is stored

In the project, under `specs.folder` (default `docs/specs`), in the folder of its capability and kind. Never in the user's scope ([BR-F3-05](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)).

## 🛂 Format and validation

Markdown, UTF-8, with the line endings of the project. `hscaffold spec check` ([UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)) validates sections, IDs, links, navigation and diagrams, and prints the page, the line and the reason of each breach ([S-F4-01](../../../02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md)).

## 🔗 Used by

[UC-F4-01](../../../02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md), [UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md), [UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), [UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md), [UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [E-F4-02 Specification ID](e-f4-02-specification-id.md)
