🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F10-02 Screen state

# 🗃️ E-F10-02 Screen state

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A screen state is one situation of one screen: the empty list, the loading list, the error. It is the unit that gets a mock-up and screenshots, so listing every state in the screen page is how the project says what it must draw ([BR-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md)).

## 🏷️ Fields

A screen page is written from the GUI screen template (or the list-view template) added by [UC-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md). Its States section holds one row per state:

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `screen` | ID | Yes | The page's own ID, `S-F<n>-NN` | `S-F6-01` |
| `state` | Name | Yes | One of `gui.states` | `empty` |
| `what-shows` | Text | Yes | What the state shows and what is disabled | `No customer yet, with a "New customer" button` |
| `personas` | Links | Yes | The persona pages who see it, and what each sees differently | `U05` |
| `entities` | Links | No | The entity pages whose fields it shows | `E-F6-02` |
| `entity-states` | Table | No | Entity, state, what changes | `Customer, archived, badge and no edit` |
| `devices` | Names | Yes | Devices of the interface it is drawn for | `desktop, mobile` |
| `images` | `none: <reason>` or generated | Yes | `none` only for a system state the person never sees | `none: the loading state of a background job` |
| `source` | `specified` or `drawn` | Yes | `drawn` for a page of [UC-F10-08](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), whose statements are "(Proposed)" | `specified` |

## 🧬 Relations

- Belongs to a screen page ([E-F4-01](../../../02-functional/f04-specifications/data/e-f4-01-specification-page.md)) and to one graphical interface ([E-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md)).
- Has one mock-up ([E-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md)) per persona who sees it differently, and screenshots through it ([E-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md)).

## ♻️ Lifecycle

| State | Meaning | Moved by |
| --- | --- | --- |
| Listed | In the page, with no mock-up yet | [UC-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md) |
| Drawn | Its mock-up exists | [UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md) |
| Captured | Its screenshots exist | [UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md) |
| Stale | A source changed after the last drawing | A change to the page or an entity |
| Proposed | Drawn from an existing application, waiting for a person | [UC-F10-08](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), then the person |

## 📍 Where it is stored

In the `## States` section of the screen page, in the specifications folder of the project (`specs.folder`). It is not a file of its own.

## 🛂 Format and validation

Markdown table in the page. `hscaffold spec check` ([UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md)) reads the page like any other, and the mock-up check ([UC-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md)) parses the table: a row with an unknown state, no persona, or `images` left blank is reported with the page and the line.

## 🔗 Used by

[UC-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), [UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), [UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md), [UC-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md), [UC-F10-08](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md).

## ❓ Open questions

None.

---

⬅️ [E-F10-01 Graphical interface](e-f10-01-graphical-interface.md) · ⬆️ [Up](README.md) · ➡️ [E-F10-03 Mock-up](e-f10-03-mock-up.md)
