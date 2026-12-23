🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F4-02 IDs never change and are never reused

# 📏 BR-F4-02 IDs never change and are never reused

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A specification ID never changes and is never reused: a withdrawn page keeps its number as a gap, and a new page takes the number after the highest one of its kind and owner.

## 💭 Why

IDs are cited in code, in tickets, in commits and in other pages. Reusing one would make every old citation point to a different item and hide a drift between code and specification. It is a rule of SimpleERP's specifications that the tool keeps for every project.

## 🔎 Examples

| Case | Result |
| --- | --- |
| `BR-F4-07` is the highest rule of F4, a new rule is created | `BR-F4-08` |
| `BR-F4-03` is withdrawn, a new rule is created | `BR-F4-08`, and `BR-F4-03` stays a gap or a withdrawn page |
| A page is renamed but keeps its ID in the new file name | Passes, the ID is the same |
| `BR-F4-03` is renumbered `BR-F4-02` | Fails: an ID changed |
| Two pages hold `UC-F1-02` | Fails: not unique |

## 📍 Applies to

[UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md), [UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), [UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md), [E-F4-02](../../../02-functional/f04-specifications/data/e-f4-02-specification-id.md).

## 🚧 Exceptions

None. A page that is out of scope or withdrawn takes the status `🚫` and keeps its ID.

## 🎛️ Configurable

No.

## ❓ Open questions

None for the rule. How a withdrawn ID is remembered when its file is deleted from the tree is a choice of the ticket T3.06 (Proposed: a record of retired IDs beside the folder README).

---

⬅️ [BR-F4-01 One page per item, with its ID](br-f4-01-one-page-per-item-with-its-id.md) · ⬆️ [Up](README.md) · ➡️ [BR-F4-03 A page keeps its template's sections, in order, none blank](br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md)
