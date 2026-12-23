🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F10-02 Every state of every screen has its mock-up

# 📏 BR-F10-02 Every state of every screen has its mock-up

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every state listed in a screen specification has one HTML mock-up, and every mock-up has a screenshot for each device and theme of its interface; the check names any state, mock-up or screenshot that is missing.

## 💭 Why

SimpleERP specifies every screen state with an HTML mock-up, because the empty, loading, error and offline states are the ones a design forgets and a developer then invents. A state without a picture is a state nobody agreed on ([D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| A screen page lists `normal`, `empty` and `error`, and three mock-ups exist | Passes the mock-up check |
| A screen page lists `loading` and no mock-up has that state | Fails: `screen CUSTOMERS-LIST state loading has no mock-up` |
| A mock-up exists for a state the page no longer lists | Reported as orphaned, not as a failure (Proposed) |
| A mock-up has screenshots for `desktop` and `mobile` in light, and none in dark | Fails: the missing device and theme are named |
| A state marked `none: <reason>` in the page (a system state the user never sees) | Needs no mock-up |

## 📍 Applies to

[UC-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), [UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), [UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md), [UC-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md), [E-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), [E-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md), [E-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md).

## 🚧 Exceptions

A state the screen page marks `none: <reason>` has no mock-up. Nothing else is excused, and an agent never adds the mark to pass the check: a reviewer reads it.

## 🎛️ Configurable

The set of state names a page may list is a list of the project, `gui.states` (Proposed), with the SimpleERP set as its default: normal, empty, loading, error, read-only and offline (Proposed). Whether a screen needs a state is the page's choice, never the check's.

## ❓ Open questions

None.

---

⬅️ [BR-F10-01 Only a project with a graphical interface has mock-ups and screenshots](br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md) · ⬆️ [Up](README.md) · ➡️ [BR-F10-03 Mock-ups show fictional data from the entities, as each persona sees it](br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md)
