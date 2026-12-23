🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F4-13 Every persona and every entity is used

# 📏 BR-F4-13 Every persona and every entity is used

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every persona page and every entity page is cited by at least one use case or business rule. A persona or an entity that no use case and no business rule cites is asked about: cite it where it is used, remove its page, or keep it as it is. While no option is picked, the finding refuses the change: `hscaffold spec check` fails ([D58](../../../06-decisions/product/d58-an-unclear-persona-or-entity-refuses-the-change.md)).

## 💭 Why

The owner's request of 2026-12-22. The IDs check already refuses a use case that cites a persona or an entity with no page ([UC-F4-03](../use-cases/uc-f4-03-check-the-specifications.md)). Nothing checked the reverse: a persona or an entity that nothing uses passed silently, so a page could describe a user or a record the product never serves, and the data model drawn from it ([UC-F11-09](../../f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md)) would carry it.

## 🔎 Examples

| Case | Result |
| --- | --- |
| A persona cited by two use cases | Passes |
| An entity cited only by a business rule | Passes |
| An entity cited only by another entity's Relations | One question: cite it from the use case or the business rule that uses it, remove its page, or keep it as it is |
| A persona that no use case and no business rule cites | One question with the same three options, the first one recommended |
| A persona cited only by a screen or a flow | One question: a screen or a flow is not a use or a rule, so the use case that leads to it is missing (Proposed) |
| The answer "keep as it is" | Recorded, and the same page is not asked about again until a page that cites it changes ([E-F4-06](../data/e-f4-06-clarification-question.md)) |
| No answer picked, or a free answer that picks no option | The change is refused: the finding is a failure of the report and `spec check` exits `1` ([D58](../../../06-decisions/product/d58-an-unclear-persona-or-entity-refuses-the-change.md)) |
| No terminal | An answer recorded by an earlier run is used. With none, the finding is a failure, never a warning, and `spec check` exits `1` |

## 📍 Applies to

[UC-F4-12](../use-cases/uc-f4-12-check-that-every-persona-and-entity-is-used-and-named-once.md), [BR-F4-08](br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), [D58](../../../06-decisions/product/d58-an-unclear-persona-or-entity-refuses-the-change.md), [E-F4-06](../data/e-f4-06-clarification-question.md), [E-F4-02](../data/e-f4-02-specification-id.md).

## 🚧 Exceptions

A project with no use case page yet is not asked: the check starts when the first use case exists (Proposed). The pages of a persona or an entity marked out of scope in their capability are not asked about.

## 🎛️ Configurable

The check can be switched off in `specs.checks` (Proposed). Switched on, it asks first and refuses the change while the answer is not clear, an exception to [BR-F4-08](br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md) decided by the owner ([D58](../../../06-decisions/product/d58-an-unclear-persona-or-entity-refuses-the-change.md)).

## ❓ Open questions

None.

---

⬅️ [BR-F4-12 The data model is enforced](br-f4-12-the-data-model-is-enforced.md) · ⬆️ [Up](README.md) · ➡️ [BR-F4-14 Two pages never describe one persona or one entity](br-f4-14-two-pages-never-describe-one-persona-or-one-entity.md)
