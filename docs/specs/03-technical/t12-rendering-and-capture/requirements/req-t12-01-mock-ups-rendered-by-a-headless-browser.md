🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📸 [T12 Rendering and capture](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T12-01 Mock-ups rendered by a headless browser

# 📌 REQ-T12-01 Mock-ups rendered by a headless browser

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must render the HTML mock-ups of a project with a headless browser, from local files and with no network access, so that a mock-up is shown the way a browser shows it and its screenshot can be taken by a command.

## 💭 Why

[D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md) makes a mock-up and screenshots of every screen state part of a graphical project's specifications, as SimpleERP does with its HTML mock-ups (`docs/specs/04-ux/mockups/`). A mock-up is HTML, so only a browser shows it as the person will see it ([UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), [UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md), [E-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md)).

## ☑️ Acceptance criteria

1. Given a mock-up file, when it is rendered, then a headless Chromium-family browser loads it from the local file system or from a local static server started by the tool (Proposed: Playwright is the driver, as for SimpleERP's front-end tests), and no request leaves the machine.
2. Given a mock-up that asks for a remote resource (a web font, a script, an image), when it is rendered, then the request is blocked, the render goes on, and the report names the resource ([REQ-T12-06](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md)).
3. Given a machine with no browser installed, when a capture command runs, then it stops with the message "No browser found for the capture. Run `hscaffold doctor` to see how to install it." and exit code 2, and `hscaffold doctor` offers the install command for the pinned browser version (Proposed), per [REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md).
4. Given a project with no graphical interface, when any command runs, then no browser is looked for, downloaded or started ([BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).
5. Given the frozen binary of [REQ-T10-01](../../../03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), when a capture runs, then it uses the browser installed beside the tool or in the user's cache, and the binary does not bundle one (Proposed).
6. Given a render, when it ends or fails, then the browser process and its temporary profile are removed.
7. Given the same mock-up on Windows, macOS and Linux, when it is rendered, then the page loads and the state is reached on each; pixel identity across systems is not required ([REQ-T12-06](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md)).
8. Given a render that exceeds its time (Proposed: `gui.capture.timeout-s`, default 30), when it times out, then the command reports the screen and the state, and goes on to the next.

## 📊 Measure

Mock-ups rendered without error on the sample project: 100 %, on 3 systems. Network requests made during a render: 0. Time to render one mock-up, browser already started, is recorded (Proposed target: under 2 s on the CI runner).

## 🚦 Priority

Must for projects that declare a graphical interface; not applicable to the others.

## 🔗 Capabilities served

[T12 Rendering and capture](../../../03-technical/t12-rendering-and-capture/README.md) is the capability. It is used by [F10 UI mock-ups and screenshots](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md) ([UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), [UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md), [FL-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-01-from-specifications-to-screenshots.md)).

## 🧪 Tests

- A test that renders the sample mock-ups headless on the three systems and checks the page title and the size of the document.
- A test with a mock-up that links a remote script, which expects the block and the report line.
- A test with no browser on the path, which expects the message and exit code 2.

## ❓ Open questions

None. How the browser is installed in the frozen binary is a proposal of criterion 5 and is checked in P9.

---

⬆️ [Up](README.md) · ➡️ [REQ-T12-02 Web screenshots at each device size](req-t12-02-web-screenshots-at-each-device-size.md)
