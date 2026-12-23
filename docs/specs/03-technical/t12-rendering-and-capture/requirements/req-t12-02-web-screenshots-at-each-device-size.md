🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📸 [T12 Rendering and capture](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T12-02 Web screenshots at each device size

# 📌 REQ-T12-02 Web screenshots at each device size

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must take a screenshot of every screen state of a web interface at each device size that the project declares, so that each screen is seen as a phone, a tablet and a desktop screen show it.

## 💭 Why

[D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md) asks for a screenshot per device. [E-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md) holds the interfaces and their devices, and [E-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md) holds the screenshot with its device and theme. SimpleERP's end-to-end tests set one viewport of 1440 by 900 in their Playwright configuration, and its mock-ups cover phone and desktop widths.

## ☑️ Acceptance criteria

1. Given `gui` in `harness.yaml`, when it declares a web interface with devices (Proposed shape: `gui.interfaces[].devices[]` with a `name`, a `width-px`, a `height-px`, a `scale-factor` and a `mobile` flag), then each device is a viewport of that size.
2. Given a device list that is not set, when a capture runs, then the defaults are `mobile` 390 by 844, `tablet` 768 by 1024 and `desktop` 1440 by 900 (Proposed).
3. Given a screen state, a device and a theme, when it is captured, then one PNG file is written, named `<screen-stem>-<state>-<device>-<theme>.png` (Proposed), under `<gui.screenshots.folder>/<owner>/[<persona>/]` (Proposed key `gui.screenshots.folder`, as in [E-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md)).
4. Given a captured image, when its size is read, then it equals the viewport times the device scale factor (Proposed: 1) for a viewport capture, or the viewport width and the page height for a full-page capture (Proposed: full page by default).
5. Given a device name that two interfaces share, when the files are named, then the interface name is part of the file name, so no file overwrites another.
6. Given a state that has been captured and whose sources have not changed, when the capture runs again, then the file is not rewritten ([BR-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
7. Given a capture of the web interface of an existing application ([UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md)), when it runs, then the same device list and file names apply ([REQ-T12-07](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md)).
8. Given the devices of the project, when `hscaffold doctor` or the report is shown, then each device appears with its size ([S-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md)).

## 📊 Measure

Screenshots written: one for each state, device and theme of the sample project (the count equals states x devices x themes). Files with a wrong size: 0. Files rewritten with no source change: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[T12 Rendering and capture](../../../03-technical/t12-rendering-and-capture/README.md) is the capability. It is used by [F10 UI mock-ups and screenshots](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md) ([UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md), [UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md)) and reads the declaration of [UC-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md).

## 🧪 Tests

- A test on the sample mock-ups with three devices and two themes that counts the files and reads each image header for its size.
- A test that captures twice and expects no write the second time.
- Run on the three systems (T3.11).

## ❓ Open questions

None.

---

⬅️ [REQ-T12-01 Mock-ups rendered by a headless browser](req-t12-01-mock-ups-rendered-by-a-headless-browser.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T12-03 Mobile screenshots by emulation](req-t12-03-mobile-screenshots-by-emulation.md)
