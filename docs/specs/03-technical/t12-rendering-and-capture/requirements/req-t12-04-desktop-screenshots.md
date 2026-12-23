🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📸 [T12 Rendering and capture](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T12-04 Desktop screenshots

# 📌 REQ-T12-04 Desktop screenshots

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must capture the screens of a desktop application through its web engine where it has one (Electron and Tauri, in the first version), with the same devices, themes and stability rules as a web interface, and must report a native desktop toolkit as not captured.

## 💭 Why

[D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md) includes desktop interfaces. An Electron or Tauri application is a web application in a window, so the browser capture applies. Qt, WinUI, Cocoa and GTK need operating-system automation that differs on each platform, which is the open [Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md). The proposed answer, which this page follows, is web-engine applications first and native toolkits later through a capture adapter per platform.

## ☑️ Acceptance criteria

1. Given a desktop interface declared with `kind: desktop` and `engine: electron` (Proposed), when its screens are captured, then the application is started under the capture driver, a window of the declared size is opened, and each state is captured ([REQ-T12-07](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md)).
2. Given a Tauri application (`engine: tauri`, Proposed), when its screens are captured, then its front end is served and captured in the headless browser at the window size, and the report says it is captured through the browser, not through the system webview (Proposed).
3. Given a desktop interface with `engine: native` or a toolkit with no web engine, when a capture is asked, then the command reports "not captured: native toolkit, see Q13", names the interface, writes no image, and exits with code 1 for that interface only (Proposed), and the other interfaces are captured.
4. Given a desktop capture, when it runs, then the same themes, stability rules and file names as [REQ-T12-02](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md), [REQ-T12-05](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md) and [REQ-T12-06](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md) apply.
5. Given an application that cannot be started (a missing build, a missing display on Linux), when the capture runs, then the cause and the action are reported ([REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)), and a virtual display is started where Linux needs one (Proposed).
6. Given the capture ends, when the application is still running, then it is stopped, and its temporary files are removed.
7. Given the capture interface of [I-T12-01](../../../03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md), when a native capture adapter is installed later, then it registers like any adapter and no engine change is needed ([REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).

## 📊 Measure

Electron and Tauri sample applications: screenshots for every state, 100 %. Native toolkits: reported not captured, 100 % of the time, never an invented image.

## 🚦 Priority

Must for Electron and Tauri. Could for native toolkits, which wait for [Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md).

## 🔗 Capabilities served

[T12 Rendering and capture](../../../03-technical/t12-rendering-and-capture/README.md) is the capability. It is used by [F10 UI mock-ups and screenshots](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md) ([UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md), [UC-F10-07](../../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md)).

## 🧪 Tests

- A test on a minimal Electron sample application on the three systems, with a virtual display on Linux.
- A test on a minimal Tauri sample front end.
- A test with a declared native interface that expects the report and no file.

## ❓ Open questions

[Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md): how native desktop toolkits are captured. The page proposes web engines first and a capture adapter per platform later.

---

⬅️ [REQ-T12-03 Mobile screenshots by emulation](req-t12-03-mobile-screenshots-by-emulation.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T12-05 Light and dark themes](req-t12-05-light-and-dark-themes.md)
