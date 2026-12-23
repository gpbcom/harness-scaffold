🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📸 [T12 Rendering and capture](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T12-07 A running application driven to each screen and state

# 📌 REQ-T12-07 A running application driven to each screen and state

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must start a running application with the command the project gives, drive it to each screen and each state, and capture them, so that the screens of an existing application can be drawn into screenshots, and a screen that cannot be reached must be reported and never invented.

## 💭 Why

Reverse engineering of an existing application ([UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md), [UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md), [FL-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md)) needs the screens as the application shows them, with its own data and states. The routes that the language packs scan give the screens; only a running application shows each state. T7.08 starts the application with a command given in the adoption configuration.

## ☑️ Acceptance criteria

1. Given the command to start the application and its address (Proposed keys `gui.adopt.start-command` and `gui.adopt.base-url`, as in [UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md)), when the capture runs, then the application is started, and the tool waits until the address answers, within `gui.adopt.start-timeout-s` (Proposed, default 120).
2. Given the application does not start or does not answer, when the time is over, then the capture stops with the command, the last lines of its output and the action, and no screen is invented ([REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)).
3. Given the routes found by the packs ([UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md)), when the capture runs, then each route is opened and captured, and the screens reached by interaction (a click, a form, a tab) are captured by the steps of their screen specification, listed apart from the ones found from the routes.
4. Given a screen that needs a signed-in person, when it is captured, then the test accounts of the configuration are used (Proposed key `gui.adopt.accounts`, each with a `name`, a `role`, a `kind: test` and a `credential-key`, and the secret in the credential store of [T8 Credentials and safety](../../../03-technical/t08-credentials-and-safety/README.md), never in the file), and an account not marked as a test account, or marked real, makes the run refuse to start and say so ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
5. Given the application, when it is driven, then it holds only test data, and a run that detects real-looking personal data stops ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
6. Given a screen or a state that cannot be reached, when the capture ends, then it is listed as "not reached" with the cause, and no specification is drawn for it.
7. Given the capture, when it ends or fails, then the application is stopped, including its child processes, and what the tool created is removed, on the three systems.
8. Given the application's folder, when the capture runs, then nothing is written in it (the screenshots go to the project's own folder).
9. Given the captures, when they are taken, then the devices, themes and stability rules of [REQ-T12-02](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md), [REQ-T12-05](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md) and [REQ-T12-06](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md) apply.

## 📊 Measure

Screens of the sample web application with three routes: 3 found, each with its states. Applications left running after the capture: 0. Screens invented: 0.

## 🚦 Priority

Must for the adoption phase (P7); not used by the generation of mock-ups in P3.

## 🔗 Capabilities served

[T12 Rendering and capture](../../../03-technical/t12-rendering-and-capture/README.md) is the capability. It is used by [F10 UI mock-ups and screenshots](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md) ([UC-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md), [UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md), [UC-F10-08](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), [FL-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md)) and by [F2 Project adoption](../../../02-functional/f02-project-adoption/README.md), the adoption of an existing project.

## 🧪 Tests

- A test on a sample web application with three routes, started by its command, on the three systems.
- A test with a command that never answers, which expects the time-out report and no process left.
- A test with an account marked real, which expects the refusal, and one that plants real-looking data (T7.09).

## ❓ Open questions

None. The keys of the start command and of the test accounts are set by the ticket T7.08, and are proposals here.

---

⬅️ [REQ-T12-06 Stable screenshots](req-t12-06-stable-screenshots.md) · ⬆️ [Up](README.md)
