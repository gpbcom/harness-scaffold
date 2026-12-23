🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📸 [T12 Rendering and capture](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T12-03 Mobile screenshots by emulation

# 📌 REQ-T12-03 Mobile screenshots by emulation

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must take the screenshots of a mobile interface by device emulation in the headless browser, with the viewport, the pixel ratio, the touch input and the mobile user agent of the device, with no real device, simulator or emulator.

## 💭 Why

[D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md) names mobile interfaces. A phone or a tablet is not available in CI or on every developer's machine, and a mobile web page or a progressive web app is rendered by the same engine in emulation. Emulation also keeps the output stable ([REQ-T12-06](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md)).

## ☑️ Acceptance criteria

1. Given a mobile interface in `gui` (Proposed value `kind: mobile`), when its screens are captured, then the browser is set up with the device's width, height, device scale factor, `is_mobile` and touch support, and a mobile user agent.
2. Given a named device profile (Proposed: the profiles of the driver, for example a phone and a tablet), when it is declared, then its values are used and are written in the report ([S-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md)).
3. Given a device with a scale factor above 1, when a screenshot is taken, then its pixel size is the viewport times the factor, and the report says so.
4. Given a mobile interface, when a screen has a state that needs a gesture (a swipe, a long press), then the state is reached by the steps of its screen specification, or is reported as not reached ([REQ-T12-07](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md)).
5. Given a native mobile application that has no web view and no web build (Proposed: not covered), when it is declared, then the capture reports that it cannot be captured by emulation, and nothing is invented.
6. Given a mobile capture, when it runs on Windows, macOS and Linux, then it needs no operating-system component beyond the browser.
7. Given the same inputs, when it runs twice, then the files are identical on the same system ([REQ-T12-06](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md)).

## 📊 Measure

Mobile screenshots of the sample project exist for every state: 100 %. Real devices or simulators started: 0.

## 🚦 Priority

Must for mobile web and progressive web apps. Could for native mobile applications, which no page of the specifications puts in the first version.

## 🔗 Capabilities served

[T12 Rendering and capture](../../../03-technical/t12-rendering-and-capture/README.md) is the capability. It is used by [F10 UI mock-ups and screenshots](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md) ([UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md), [UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md)).

## 🧪 Tests

- A test that captures a sample page with a phone profile and asserts the size, the pixel ratio and that `(pointer: coarse)` matches.
- A test with a native-only interface that expects the "cannot be captured" report.

## ❓ Open questions

None. Native mobile applications are not named by [D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md) beyond "mobile" and are not an open question yet; criterion 5 is a proposal.

---

⬅️ [REQ-T12-02 Web screenshots at each device size](req-t12-02-web-screenshots-at-each-device-size.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T12-04 Desktop screenshots](req-t12-04-desktop-screenshots.md)
