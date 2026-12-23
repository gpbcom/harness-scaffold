# 🎫 T7.09: Screenshots of an existing application

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T7.09](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19) in [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Phase:** [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Sprint:** [S19](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19), no fixed dates (sprints are ordering groups): The scan, three deterministic extractors and the screens
- **Epic:** [E7.3 Screens of an existing application](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#epics): for a graphical interface only, the screens of a running application found, their screenshots with test data, and the screen specifications drawn from the code and the screenshots, as "(Proposed)"

## 🔭 What it delivers

- A screenshot of each screen and state found in the running application, per device and theme, taken through the capture of P3, as [🔌 I-T12-01 Capture interface](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) and [📌 REQ-T12-07 A running application driven to each screen and state](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md) state, in `src/hscaffold/module/adoption/capture/`.
- The test accounts and test data given in the adoption configuration (Proposed), never real ones: a run with an account marked as real refuses to start and says so, as [📏 BR-F10-06 Screenshots never show real personal data](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md) states.
- One PNG per screen, state, device and theme, the same files when taken twice, each with `origin: application` in the manifest and a capture log with no secret, as [📝 UC-F10-07 Take the screenshots of an existing application](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md) and [📌 REQ-T12-06 Stable screenshots](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md) state.
- No secret in the outputs of the run, as [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) states.
- The tests in `tests/module/adoption/capture/`.

## 📚 Features, use cases and business rules

- [📝 UC-F10-07 Take the screenshots of an existing application](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md)
- [🔀 FL-F10-02 From an existing application to screen specifications](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md)
- [📏 BR-F10-01 Only a project with a graphical interface has mock-ups and screenshots](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)
- [📏 BR-F10-04 A screenshot is redrawn when a specification it comes from changes](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md)
- [📏 BR-F10-06 Screenshots never show real personal data](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)
- [🗃️ E-F10-01 Graphical interface](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md)
- [🗃️ E-F10-04 Screenshot](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md)
- [📌 REQ-T12-02 Web screenshots at each device size](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md)
- [📌 REQ-T12-03 Mobile screenshots by emulation](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md)
- [📌 REQ-T12-04 Desktop screenshots](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md)
- [📌 REQ-T12-05 Light and dark themes](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md)
- [📌 REQ-T12-06 Stable screenshots](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md)
- [📌 REQ-T12-07 A running application driven to each screen and state](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [📜 D28 Mock-ups and screenshots of graphical interfaces, and their reverse engineering](../../specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T12-01 Capture interface](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md): the operations `capabilities`, `initialize`, `capture` and `close`, the `CaptureRequest` and `CaptureResult` data, the `SECapture` errors and the `BrowserCapture` implementation, which "drives a running application".
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/module/adoption/` holds `adopt` (F2), where the capture step sits.
- [🏗️ Configuration](../../technical/configuration.md#gui): the `gui` section, which "holds the graphical interfaces of the project", their devices and the folders of the screenshots.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes no front end (`frontend/`), and takes screenshots of the screens of the adopted application without building one. The terminal report [S-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md) shows the screenshots taken and failed, with an "application" origin.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): a second run changes no file (NFR-REL-01), and no temporary file is left (NFR-REL-08).
- [🔐 Security](../../specs/05-non-functional/security.md#measure): no secret in the output, the logs and the files of the run (NFR-SEC-02).
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the capture succeeds on Windows, macOS and Linux (NFR-PLAT-01).

## ☑️ Acceptance criteria

1. **Given** the sample application with the screens found, **when** the capture runs, **then** one screenshot exists per screen, state, device and theme. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-07](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md))
2. **Given** the screenshots of criterion 1 and an unchanged application, **when** the capture runs again, **then** the files are identical. ([📏 BR-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [📝 UC-F10-07](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md))
3. **Given** an account declared `kind: real` or with no kind, **when** the capture runs, **then** it refuses to start, names the account, and starts no application. ([📏 BR-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md), [📝 UC-F10-07](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md))
4. **Given** a page that shows an e-mail address on a real domain, **when** the capture runs, **then** no image of that page is saved, the page, the text and the account are named, and the run exits 1. ([📏 BR-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md), [📝 UC-F10-07](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md))
5. **Given** a run of the capture, **when** its output, its log files and the files it wrote are read, **then** they hold no password or token. ([📏 BR-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md), [📝 UC-F10-07](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md))
6. **Given** the capture ends, fails or is interrupted, **when** the processes are listed, **then** no application or browser process of the run remains. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-07](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md))
7. **Given** a screen or a state that cannot be reached, **when** the capture ends, **then** it is listed as "not reached" with the cause, no screen is invented, and the screenshots already taken stay. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-07](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md))
8. **Given** the application's folder, **when** the capture runs, **then** nothing is written in it. ([📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), [📝 UC-F10-07](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md))
9. **Given** a Windows, a macOS and a Linux machine, **when** the capture runs on the sample application, **then** it succeeds on each. ([📏 BR-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md), [📝 UC-F10-07](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md))

## 🚫 Out of scope

- Finding the screens of the running application, see [T7.08](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- Drawing the screen specifications from the code and the screenshots, see [T7.10](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20).
- The capture interface, the headless browser and the screenshots of the mock-ups, built in P3, see [T3.11](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s10).
- Native desktop toolkits, which wait for [Q13](../../specs/07-questions/q13-capture-of-native-desktop-applications.md).

## 🧐 Assumptions

- The keys of the start command and of the test accounts (`gui.adopt.*`) are Proposed in the specifications and set by T7.08 (REQ-T12-07); the ticket reads them as T7.08 builds them.
- The capture runs as a step of the `adopt` flow, through the registry of steps of T7.01. The command `hscaffold spec gui capture` and its options are Proposed names in UC-F10-07 and the roadmap row names no `command/` folder for them, so the ticket adds no command.
- T3.11, T3.12 and T7.08 are merged before this ticket runs, as the ticket graph names them as its prerequisites; the screen inventory it reads is the one T7.08 writes.
- How an account is "marked as real" is taken as BR-F10-06 states it: an account declared `kind: real`, or with no kind.
- Real-looking personal data is what the deterministic scan of BR-F10-06 recognises (e-mail addresses, phone numbers, card numbers, and the project's own `gui.privacy` patterns, Proposed); it is no proof that the data is fictional.
- The test data is loaded in the application's test environment by the project, not by the tool (UC-F10-07).
