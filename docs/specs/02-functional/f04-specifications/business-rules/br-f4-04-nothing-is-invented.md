🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F4-04 Nothing is invented

# 📏 BR-F4-04 Nothing is invented

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Nothing is invented: a page states only what the owner, a decision, the specifications or the code of the project state, and everything else is written "(Proposed)" or is a question. The code is evidence of what exists, never a decision.

## 💭 Why

Agents write fluently, and a plausible invented fact is the worst defect in a specification, because a ticket is then built from it. SimpleERP's rule is that a question the specifications do not answer gets the most conservative option, recorded as an assumption, and checked by a reviewer. A page drawn from the code stays unconfirmed until the owner confirms it.

## 🔎 Examples

| Case | Result |
| --- | --- |
| A rule stated by the owner in `INTERVIEW.md`, written as its decision | Passes |
| A rule the code enforces and no page states, written "(Proposed)" | Passes |
| The same rule written as fact with no source | Fails at review: unsourced fact |
| A page drawn from the code with the status `✅ specified` before the owner confirmed it | Fails: it keeps `🔄 drawn from the code` until confirmed |
| A choice nobody made, linked to its open question | Passes |
| A code line quoted in a page | Fails: the code's evidence is in the coverage file, the page cites IDs |

## 📍 Applies to

[UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md), [UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md), [UC-F4-07](../../../02-functional/f04-specifications/use-cases/uc-f4-07-collect-the-findings-of-a-retro-spec-run.md), [FL-F4-02](../../../02-functional/f04-specifications/flows/fl-f4-02-specify-code-from-the-code.md), [E-F4-01](../../../02-functional/f04-specifications/data/e-f4-01-specification-page.md).

## 🚧 Exceptions

None. The owner may confirm a "(Proposed)" item, and the mark is then removed with the page's new status.

## 🎛️ Configurable

No. The check can only find the marks and the statuses, so a reviewer agent or a person judges whether a statement has a source (Proposed: the reviewer's brief lists the statements without a source).

## ❓ Open questions

None.

---

⬅️ [BR-F4-03 A page keeps its template's sections, in order, none blank](br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md) · ⬆️ [Up](README.md) · ➡️ [BR-F4-05 Every item the code adds is specified](br-f4-05-every-item-the-code-adds-is-specified.md)
