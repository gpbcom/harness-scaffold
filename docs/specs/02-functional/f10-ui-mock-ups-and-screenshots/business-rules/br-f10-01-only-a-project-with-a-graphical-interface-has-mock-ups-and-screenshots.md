🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🖼️ [F10 UI mock-ups and screenshots](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F10-01 Only a project with a graphical interface has mock-ups and screenshots

# 📏 BR-F10-01 Only a project with a graphical interface has mock-ups and screenshots

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Only a project that declares a graphical interface (web, mobile or desktop) in `harness.yaml` has screen templates, mock-ups, screenshots and their checks; a project that declares none has none of this capability, and no command of it changes a file.

## 💭 Why

The owner decided on 2026-12-03 that the capability is for projects with a graphical interface only ([D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md)). A command-line, library or back-end project has no screen to draw, and templates, empty folders or failing checks about screens would be noise. Declaring the interface is also what gives the tool the devices, themes and design tokens it needs.

## 🔎 Examples

| Case | Result |
| --- | --- |
| `gui.interfaces` lists one interface of kind `web` | The capability is on: templates, generation, capture and checks work |
| `harness.yaml` has no `gui` key, or `gui.interfaces` is empty | The capability is off: `hscaffold spec init` installs no screen template, and `hscaffold spec gui check` exits 0 reporting "off" |
| `gui.interfaces` lists a kind `terminal` | Refused: the kinds are `web`, `mobile` and `desktop` (Proposed list) |
| `hscaffold adopt` on a command-line project | Reports "no graphical interface" and writes nothing for screens |
| An interface is removed from `harness.yaml` later | Its mock-ups and screenshots are kept and no longer checked, and `hscaffold doctor` lists them as orphaned (Proposed) |

## 📍 Applies to

[UC-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), [UC-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), [UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), [UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md), [UC-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md), [UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md), [UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md), [UC-F10-08](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), [E-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md).

## 🚧 Exceptions

None: no override turns the capability on for a project that declares no interface. A project that wants it declares one.

## 🎛️ Configurable

The declaration is the switch: a project turns the capability on or off by adding or removing its interfaces in `gui.interfaces`. The kinds are fixed.

## ❓ Open questions

None for the rule. How native desktop applications are captured is [Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md).

---

⬆️ [Up](README.md) · ➡️ [BR-F10-02 Every state of every screen has its mock-up](br-f10-02-every-state-of-every-screen-has-its-mock-up.md)
