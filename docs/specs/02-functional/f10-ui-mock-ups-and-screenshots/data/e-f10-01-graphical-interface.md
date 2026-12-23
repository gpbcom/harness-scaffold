🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F10-01 Graphical interface

# 🗃️ E-F10-01 Graphical interface

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A graphical interface is one way a person reaches the project's product: a web application, a mobile application or a desktop application. Declaring it gives the tool the kind, the devices, the themes and the design tokens it needs to draw and capture screens, and it is the switch of the whole capability ([BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).

## 🏷️ Fields

All are keys of `harness.yaml`, under `gui` (Proposed).

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `gui.interfaces[].name` | Text | Yes | Unique in the project, letters, digits and dashes | `backoffice` |
| `gui.interfaces[].kind` | `web`, `mobile`, `desktop` | Yes | One of the three | `web` |
| `gui.interfaces[].devices[]` | List of objects `name`, `width-px`, `height-px`, `scale-factor`, `mobile` | No | Default: `mobile` 390x844, `tablet` 768x1024 and `desktop` 1440x900, scale factor 1; `mobile: true` sets mobile emulation, touch and user agent | `{name: mobile, width-px: 390, height-px: 844, mobile: true}` |
| `gui.interfaces[].themes` | List of theme names | No | Default `[light, dark]` | `[light, dark]` |
| `gui.interfaces[].design-tokens` | Path | No | A file of the project (JSON or YAML) with colours, fonts and spacing; if absent, the mock-ups use a neutral style and the check says so | `docs/design/tokens.json` |
| `gui.interfaces[].screens-owner` | `F<n>` or `T<nn>` | No | Capability whose folder holds the screen pages | `F6` |
| `gui.states` | List of state names | No | Default `normal`, `empty`, `loading`, `error`, `read-only`, `offline` | |
| `gui.capture.clock`, `gui.capture.locale`, `gui.capture.timezone`, `gui.capture.timeout-s` | ISO time, language code, zone, seconds | No | Defaults `2026-01-15T09:00:00Z`, `en`, `UTC`, 30 | |
| `gui.default-language` | Language code | No | Default `en` | `en` |
| `gui.mockups.folder` | Path | No | Default `<specs.folder>/04-ux/mockups` | |
| `gui.screenshots.folder` | Path | No | Default `<specs.folder>/04-ux/screenshots` | |
| `gui.adopt.start-command` | Text | Only to capture an existing application | The command that starts the application | `pnpm dev` |
| `gui.adopt.base-url` | URL | Only to capture an existing application | Where the started application answers | `http://localhost:5173` |

## 🧬 Relations

- Referenced by every screen page of its `screens-owner` ([E-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md)), and by the mock-ups and screenshots drawn for it ([E-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md), [E-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md)).
- Its settings are part of `harness.yaml` ([D12](../../../06-decisions/product/d12-wizard-and-configuration-file.md)), validated with the rest of the file.

## ♻️ Lifecycle

| State | Meaning | Moved by |
| --- | --- | --- |
| Declared | Listed in `gui.interfaces`, valid | [UC-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md) |
| Drawn | At least one mock-up exists for it | [UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md) |
| Captured | Its screenshots exist for every device and theme | [UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md) |
| Removed | No longer listed: its pictures are kept and no longer checked | The person edits `harness.yaml` |

## 📍 Where it is stored

In `harness.yaml`, at the root of the project, under the top-level key `gui`. Nothing is stored in the user's scope.

## 🛂 Format and validation

YAML. `hscaffold` validates the `gui` key with the rest of the file: an unknown kind, a device with no size, a duplicate name or a design-token path that does not exist is reported with the key and the line, and no command runs on an invalid `gui` key.

## 🔗 Used by

[UC-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), [UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), [UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md), [UC-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md), [UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md), [UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md).

## ❓ Open questions

Native desktop toolkits as a `kind: desktop` interface: [Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md).

---

⬆️ [Up](README.md) · ➡️ [E-F10-02 Screen state](e-f10-02-screen-state.md)
