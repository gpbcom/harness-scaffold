🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F10-03 Mock-up

# 🗃️ E-F10-03 Mock-up

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A mock-up is one self-contained HTML file that shows one state of one screen, for one device (and one persona when personas see it differently), filled with fictional data and styled with the interface's design tokens. People review it in a browser, and the screenshots are taken from it ([BR-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md)).

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `path` | Path | Yes | `<gui.mockups.folder>/<owner>/states/[<persona>/]<screen-stem>-<state>-<device>.html` (Proposed) | `.../f06/states/s-f6-01-pipeline-empty-desktop.html` |
| `screen`, `state` | ID, name | Yes | Match a row of [E-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md) | `S-F6-01`, `empty` |
| `device` | Device name | Yes | A device name of the interface | `desktop` |
| `persona` | Persona ID | No | Set when the persona sees the state differently | `U05` |
| `sources` | Fingerprint | Yes | Hash of the screen page, entity pages, persona page and design tokens it was drawn from, in a `<meta name="hscaffold-sources">` tag (Proposed) | `sha256:9f2c...` |
| `generated-by` | Text | Yes | The command and engine version, in a `<meta>` tag | `hscaffold 0.1.0` |
| `data` | Fictional values | Yes | Drawn from the entities, no real personal data ([BR-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md), [BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)) | `Alex Example` |

## 🧬 Relations

- Drawn from one [E-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md) state of one [E-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md) interface.
- Rendered into one [E-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md) screenshot per theme (the mock-up holds both themes through the tokens).

## ♻️ Lifecycle

| State | Meaning | Moved by |
| --- | --- | --- |
| Missing | The state is listed and no file exists | [UC-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md) |
| Fresh | The file exists and its fingerprint matches its sources | [UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md) |
| Stale | A source changed since the fingerprint | A change to a source |
| Orphaned | The state or screen is no longer listed | A page edit |

## 📍 Where it is stored

In the project, under `gui.mockups.folder`, versioned with the code. Nothing is stored in the user's scope. A mock-up is a generated file but not a managed file of the manifest ([D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md)): it is written by the generation, and a hand edit is lost at the next redraw (Proposed).

## 🛂 Format and validation

HTML 5, with its styles and fonts in the file or in a shared assets folder beside the mock-ups, no script that reaches the network, and no external URL. The check opens it in a headless browser: an error in the console or a request that fails is reported with the file ([REQ-T12-01](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md)).

## 🔗 Used by

[UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), [UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md), [UC-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md).

## ❓ Open questions

None.

---

⬅️ [E-F10-02 Screen state](e-f10-02-screen-state.md) · ⬆️ [Up](README.md) · ➡️ [E-F10-04 Screenshot](e-f10-04-screenshot.md)
