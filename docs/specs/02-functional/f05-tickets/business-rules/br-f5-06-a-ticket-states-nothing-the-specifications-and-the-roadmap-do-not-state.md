🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F5-06 A ticket states nothing the specifications and the roadmap do not state

# 📏 BR-F5-06 A ticket states nothing the specifications and the roadmap do not state

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A ticket states nothing that the specifications and the roadmap do not state. A question they do not answer gets the most conservative option, recorded as an assumption in `PROGRESS.md` and checked by the reviewer.

## 💭 Why

The plan and the review are only as good as the ticket they start from, and the person approves the plan, not every detail. A silent guess becomes a defect nobody chose.

## 🔎 Examples

| Case | Result |
|---|---|
| A ticket row citing `UC-F9-99`, which does not exist | The ticket is not opened |
| A row naming no item and a section that settles it | The section is linked with one line quoting it |
| A detail no page settles | The most conservative option, listed as an assumption |
| The reviewer meets an assumption that contradicts a page | A blocking finding |

## 📍 Applies to

- [📝 UC-F5-01](../../../02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md)
- [📝 UC-F5-06](../../../02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- [🗃️ E-F5-01](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md)

## 🚧 Exceptions

None.

## 🎛️ Configurable

No.

## ❓ Open questions

None.

---

⬅️ [BR-F5-05 One commit per ticket, with only its own files](br-f5-05-one-commit-per-ticket-with-only-its-own-files.md) · ⬆️ [Up](README.md) · ➡️ [BR-F5-07 A person reviews the code before the push](br-f5-07-a-person-reviews-the-code-before-the-push.md)
