🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F10-03 Mock-ups show fictional data from the entities, as each persona sees it

# 📏 BR-F10-03 Mock-ups show fictional data from the entities, as each persona sees it

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A mock-up shows fictional data drawn from the entities the screen shows, as the persona who looks at it sees it: their role decides what is shown and what may be changed, their language decides the text, and the device decides the layout.

## 💭 Why

A mock-up with "Lorem ipsum" says nothing, and the same screen differs for a manager and a clerk. Drawing the data from the entity specifications keeps the mock-up in step with the fields, formats and states the entities define, and drawing it per persona is what makes the screen reviewable by the people who will use it ([D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md), [U08](../../../01-users/personas/u08-product-designer.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| The `Customer` entity has `name`, `email` and `status`, and the mock-up shows a table of them | Passes: the columns are the entity's fields, the rows are invented |
| A mock-up shows a column the entity does not have | Fails the review: the column is not drawn from an entity |
| The screen page says a clerk cannot edit prices | The clerk's mock-up shows the price read-only |
| The persona's language is French | The mock-up's labels and sample data are French (Proposed: from the persona page, else `gui.default-language`) |
| The fictional name is "Alex Example", the e-mail `alex@example.test` | Passes: reserved domain |

## 📍 Applies to

[UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), [UC-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), [E-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), [E-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md), [BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md).

## 🚧 Exceptions

A screen shown to every persona the same way has one mock-up per state, not one per persona. A screen that shows no entity (a dashboard of counters) draws its data from the screen page's own fields and says so.

## 🎛️ Configurable

The fictional data set (names, places, formats) is a project choice, `gui.fictional-data` (Proposed): a file of sample values the generation reads before it invents any. Fictional is not optional ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).

## ❓ Open questions

None.

---

⬅️ [BR-F10-02 Every state of every screen has its mock-up](br-f10-02-every-state-of-every-screen-has-its-mock-up.md) · ⬆️ [Up](README.md) · ➡️ [BR-F10-04 A screenshot is redrawn when a specification it comes from changes](br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md)
