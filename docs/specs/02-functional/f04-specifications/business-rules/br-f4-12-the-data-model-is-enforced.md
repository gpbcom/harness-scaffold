🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F4-12 The data model is enforced

# 📏 BR-F4-12 The data model is enforced

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A project's data model pages are checked against each other. Each language pack checks the code's models and migrations against them. A plan that changes storage without changing the data model page is asked about ([BR-F5-14](../../f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md)). The data model tests run when only an entity page changes. Each of these only asks and never refuses ([BR-F4-08](br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).

## 💭 Why

The owner's request of 2026-12-11. A data model that lives only in the code drifts from the pages, and the pages stop being what the team reads. Drawing the model from the personas and entities ([UC-F11-09](../../f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md)) is worth little if nothing keeps it true.

## 🔎 Examples

| Case | Result |
| --- | --- |
| Two entity pages give a field two types | One question, with both pages, and no refusal |
| A migration adds a column no entity page lists | One question: add it to the page, or say why not |
| A plan changes storage and no data model page | One question shown with the plan for the person's approval ([BR-F5-14](../../f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md)) |
| Only an entity page changed | The data model tests run for that page |
| No terminal | Each question is a warning, and the exit code is unchanged |

## 📍 Applies to

[UC-F11-09](../../f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md), [UC-F4-05](../use-cases/uc-f4-05-specify-existing-code-from-the-code.md), [BR-F5-14](../../f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md), [BR-F11-09](../../f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md), [E-F4-06](../data/e-f4-06-clarification-question.md).

## 🚧 Exceptions

A project with no data model pages is not asked. The check starts when the first entity page exists.

## 🎛️ Configurable

The checks can be switched off in `specs.checks` (Proposed). Phase P5 (T5.29).

## ❓ Open questions

None.

---

⬅️ [BR-F4-11 In-place editing stays the default](br-f4-11-in-place-editing-stays-the-default.md) · ⬆️ [Up](README.md) · ➡️ [BR-F4-13 Every persona and every entity is used](br-f4-13-every-persona-and-every-entity-is-used.md)
