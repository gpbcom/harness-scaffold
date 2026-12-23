🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F4-01 One page per item, with its ID

# 📏 BR-F4-01 One page per item, with its ID

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every item of a project's specifications (a use case, flow, rule, entity, screen, requirement, interface, decision, question or persona) is one page, in its own file, with its own ID, and a page holds one item only.

## 💭 Why

One page per item lets the specifications be linked, checked and changed one item at a time: a use case can cite exactly one rule, a ticket can name exactly one page, and an agent never has to guess where an item ends. It is the format of SimpleERP's specifications that Harness-Scaffold carries to any project ([D9](../../../06-decisions/product/d9-modules-of-the-first-release.md), [D25](../../../06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| `br-f4-01-one-page-per-item-with-its-id.md` holds `BR-F4-01` only | Passes |
| One file holds `BR-F4-01` and `BR-F4-02` | Fails: two items in one page |
| A page with no ID in its file name or its title | Fails: no ID |
| A folder named after one entity holding its pages | Passes |
| An item created by hand, outside `hscaffold spec new`, with the right ID | Passes: the check judges the page, not how it was made |

## 📍 Applies to

[UC-F4-01](../../../02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md), [UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md), [UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), [UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md), [E-F4-01](../../../02-functional/f04-specifications/data/e-f4-01-specification-page.md), [E-F4-02](../../../02-functional/f04-specifications/data/e-f4-02-specification-id.md).

## 🚧 Exceptions

- The `README.md` of a folder is not an item: it lists its pages (its Contents) and is not given an ID.
- A new folder is a decision of the person: `hscaffold spec new` creates no folder.

## 🎛️ Configurable

No. The kinds of page a project has are the templates of its folder, and a project may add a kind through its own templates ([BR-F4-06](../../../02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md)), but a page is always one item with one ID.

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [BR-F4-02 IDs never change and are never reused](br-f4-02-ids-never-change-and-are-never-reused.md)
