🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F10-04 Screenshot

# 🗃️ E-F10-04 Screenshot

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A screenshot is the image of a mock-up, or of a running application's screen, at one device size and one theme. It is what a person looks at in the documentation, in a pull request or in a review, and what the freshness check judges ([BR-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md)).

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `path` | Path | Yes | `<gui.screenshots.folder>/<owner>/[<persona>/]<screen-stem>-<state>-<device>-<theme>.png` (Proposed) | `.../f06/s-f6-01-pipeline-empty-desktop-dark.png` |
| `origin` | `mock-up` or `application` | Yes | `application` for [UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md) | `mock-up` |
| `screen`, `state` | ID, name | Yes | As [E-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md) | `S-F6-01`, `empty` |
| `device`, `theme` | Names | Yes | Keys of the interface | `desktop`, `dark` |
| `size-px` | Width and height | Yes | The device's size, as captured | `1440x900` |
| `sources` | Fingerprint | Yes | The mock-up's fingerprint and the capture settings (fonts, clock, locale, engine version), kept in the manifest `gui-manifest.json` beside the folder (Proposed) | `sha256:41ab...` |
| `account` | Test account name | Only if `origin` is `application` | Declared `kind: test` ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)) | `clerk-test` |

## 🧬 Relations

- Taken from one [E-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md) mock-up, or from a running application's screen found by [UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md).
- Counted by the report [S-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md).

## ♻️ Lifecycle

| State | Meaning | Moved by |
| --- | --- | --- |
| Missing | The mock-up exists and the image does not | [UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md) |
| Fresh | Exists and its fingerprint matches | [UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md), [UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md) |
| Stale | Its mock-up or capture settings changed | A source change |
| Orphaned | Its state, device or theme is no longer declared | An edit |

## 📍 Where it is stored

In the project, under `gui.screenshots.folder`, with the manifest `gui-manifest.json`. Images are committed unless the project's `.gitignore` excludes the folder, in which case the freshness check runs on the files it can read (Proposed).

## 🛂 Format and validation

PNG, one file per device and theme, the same bytes when taken twice on the same engine version ([REQ-T12-06](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md)). The check reports a file that does not open, a size that differs from its device, or a name that parses to an unknown device or theme.

## 🔗 Used by

[UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md), [UC-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md), [UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md), [UC-F10-08](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md).

## ❓ Open questions

None: images are committed by default (Proposed), and a project may exclude the folder.

---

⬅️ [E-F10-03 Mock-up](e-f10-03-mock-up.md) · ⬆️ [Up](README.md)
