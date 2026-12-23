# 🎫 T3.11: Screenshots of the mock-ups per device and theme

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.11](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10), no fixed dates (sprints are ordering groups): Checks, retro-specs, mock-ups, screenshots, the hook catalogue, rules in any language, the semantic checks and approvals
- **Epic:** [E3.3 UI mock-ups and screenshots](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): for graphical interfaces only, the declared interfaces and GUI screen specifications, the HTML mock-ups of every screen state, their screenshots per device and theme, and the checks

## 🔭 What it delivers

- The mock-ups rendered by a headless browser at each device size of the project, in the light and dark themes, mobile by emulation, desktop through its web engine where it has one, with the fonts, animations, clock and data fixed, as [UC-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md) and [E-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md) state, in `src/hscaffold/module/spec/screenshot/`.
- The command that takes them, in `src/hscaffold/command/spec/screenshots.py`, a command class that holds no logic and calls the module. The name `hscaffold spec gui screenshots` is Proposed in UC-F10-04.
- One screenshot per state, device and theme, taken twice with identical files, and only the screenshots whose sources changed redrawn, each recorded with the fingerprint of its sources in `gui-manifest.json` ([REQ-T12-06](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md), [BR-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md)).
- The capture interface [I-T12-01](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) with its first implementation, the headless browser, in one folder of the specs module (Proposed: `src/hscaffold/module/spec/capture/`).
- The tests in `tests/module/spec/screenshot/`.

## 📚 Features, use cases and business rules

- [📝 UC-F10-04 Take the screenshots of the mock-ups](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md)
- [📏 BR-F10-01 Only a project with a graphical interface has mock-ups and screenshots](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)
- [📏 BR-F10-04 A screenshot is redrawn when a specification it comes from changes](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md)
- [📏 BR-F10-06 Screenshots never show real personal data](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)
- [🗃️ E-F10-04 Screenshot](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md)
- [📌 REQ-T12-01 Mock-ups rendered by a headless browser](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md)
- [📌 REQ-T12-02 Web screenshots at each device size](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md)
- [📌 REQ-T12-03 Mobile screenshots by emulation](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md)
- [📌 REQ-T12-04 Desktop screenshots](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md)
- [📌 REQ-T12-05 Light and dark themes](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md)
- [📌 REQ-T12-06 Stable screenshots](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md)
- [🔌 I-T12-01 Capture interface](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T12-01 Capture interface](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md): the operations `capabilities`, `initialize`, `capture` and `close`, the `CaptureRequest` and `CaptureResult` data, the `SECapture` errors and the `BrowserCapture` first implementation.
- [⚙️ T12 Rendering and capture](../../specs/03-technical/t12-rendering-and-capture/README.md): the capability for projects with a graphical interface, with stable output so that a screenshot only changes when its screen does.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/module/spec/` holds the specifications (F4), and `command/` holds no logic, each command class calling a module.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes no front end (`frontend/`), and takes the screenshots of the screens of the projects the engine serves without building one itself. The terminal report [S-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md) belongs to T3.12.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): taking a screenshot twice gives identical files, as REQ-T12-06 measures.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the capture runs on the three systems (NFR-PLAT-01).

## ☑️ Acceptance criteria

1. **Given** sample mock-ups for two screens of three states, two devices and two themes, **when** the command runs, **then** 24 screenshots exist, one per state, device and theme. ([📏 BR-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [📝 UC-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md))
2. **Given** the screenshots of criterion 1, **when** the command runs again, **then** no file changes and the files are byte-identical. ([📏 BR-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [📝 UC-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md))
3. **Given** one mock-up changes, **when** the command runs, **then** only its screenshots are redrawn. ([📏 BR-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [📝 UC-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md))
4. **Given** the `mobile` device with `mobile: true`, **when** its screenshot is taken, **then** its width is the device's width. ([📏 BR-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [📝 UC-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md))
5. **Given** the dark theme, **when** a screenshot is taken, **then** the page is rendered with the dark tokens. ([📏 BR-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [📝 UC-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md))
6. **Given** the same sources, **when** the command runs on Windows, macOS and Linux, **then** it succeeds on each. ([📏 BR-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [📝 UC-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md))
7. **Given** a mock-up of a native desktop interface, **when** the command runs, **then** the state is reported "not captured" and the exit code is 0. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md))
8. **Given** a project with no declared interface, **when** the command runs, **then** the capability is off, nothing is written and the exit code is 0. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md))
9. **Given** a machine with no headless browser, **when** the command runs, **then** it names the browser, offers the install and exits 2. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md))
10. **Given** a page showing real-looking personal data, **when** it is captured, **then** the screenshot is not saved. ([📏 BR-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md), [📝 UC-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md))

## 🚫 Out of scope

- The declaration of the graphical interfaces and the GUI screen templates, see [T3.09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The HTML mock-ups themselves, see [T3.10](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The check that every state has a fresh mock-up and screenshot, see [T3.12](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- The capture of a running application, see [P7](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md).
- Native desktop toolkits, which wait for [Q13](../../specs/07-questions/q13-capture-of-native-desktop-applications.md).

## 🧐 Assumptions

- The command name `hscaffold spec gui screenshots`, its options, the `gui` keys (`gui.screenshots.folder`, `gui.capture.*`), the file names and the manifest `gui-manifest.json` are Proposed in the specifications; the ticket takes them as written there, to be confirmed by the owner.
- The folder `src/hscaffold/module/spec/capture/` for the capture classes is Proposed in I-T12-01; the roadmap row names `src/hscaffold/module/spec/screenshot/`, which the ticket uses for the module.
- The driver is Playwright with a Chromium-family browser, Proposed in REQ-T12-01 and I-T12-01.
- The frozen binary does not bundle a browser (Proposed in REQ-T12-01).
- Byte-identical files are required on one system and one browser version; bytes may differ between systems, and the manifest records the engine and browser version (Proposed in UC-F10-04).
- T3.09 and T3.10 are taken as merged, since the ticket graph names the sprint before this one for its prerequisites.
- The screens of the S-F10-01 report are built by T3.12, not here.
