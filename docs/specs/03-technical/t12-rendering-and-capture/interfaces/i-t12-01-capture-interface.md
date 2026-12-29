🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📸 [T12 Rendering and capture](../README.md) › 🔌 [Interfaces](README.md) › 🔌 I-T12-01 Capture interface

# 🔌 I-T12-01 Capture interface

**Status:** ✅ specified

## 🧭 Purpose

The capture interface lets the engine turn a screen state into a screenshot without knowing how the screen is shown. The engine's [F10 UI mock-ups and screenshots](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md) module asks for a capture of a target (a mock-up file, a web address, an application window) at a device and a theme, and the implementation returns an image and a record of how it was made. An implementation is written for one way of showing screens: the headless browser (mock-ups, web, mobile emulation), the web engine of a desktop application, and later the capture of a native toolkit ([Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md)). The implementations of the first version are first-party and use the same registry as a third-party one ([REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).

## 🕹️ Operations

Each implementation follows the lifecycle of AGENT.md (`initialize`, `run`, `close`, safe after a partial initialise). The operations below are the ones the engine calls.

| Operation | Inputs | Output | Errors |
| --- | --- | --- | --- |
| `capabilities()` | None | The interface kinds (`web`, `mobile`, `desktop`, `mock-up`), the engines (`browser`, `electron`, `tauri`), the themes and the features it supports (full page, gestures) | None |
| `initialize()` (async) | The capture settings (browser path, time-out, clock), a logger | An implementation ready to capture | `SECaptureUnavailableError` |
| `capture(request)` (async) | A `CaptureRequest` | A `CaptureResult` | `SECaptureTargetUnreachableError`, `SECaptureStateNotReachedError`, `SECaptureUnsupportedInterfaceError`, `SECaptureTimeoutError`, `SECaptureRefusedError` |
| `close()` (async) | None | None | None: it never raises, and it stops what `initialize` started |

## 🏷️ Data exchanged

- **`CaptureRequest`:** the interface (an [E-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md)) with its kind and engine; the target (a file path, a base address, or a start command); the screen state ([E-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md)) with the steps that reach it; the device (name, width, height, scale factor, mobile, touch); the theme; the locale; the clock; the output path; the time-out in seconds.
- **`CaptureResult`:** the output path; the size in pixels; the SHA-256 of the file; the name and version of the browser or engine; the operating system; the duration in milliseconds; the list of blocked network requests; the warnings (for example "no visible theme difference").
- The data in the image is fictional or test data only ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)). The result is the content of a [E-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md) screenshot record, with the digest of its sources added by the module, not by the implementation.
- The settings come from the `gui` section of `harness.yaml` ([I-T01-02](../../../03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)).

## 🚨 Errors

Each error is a subclass of `SECaptureError` of the engine's `SE` family and is reported with its cause and its action ([REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)).

| Error | Raised when | The engine reports |
| --- | --- | --- |
| `SECaptureUnavailableError` | The browser or the engine is not installed or cannot start | "No browser found for the capture." and the install command, exit code 2 |
| `SECaptureTargetUnreachableError` | The file does not exist, or the address does not answer | The target and the last output of the application, exit code 1 |
| `SECaptureStateNotReachedError` | A step of the state fails | The screen, the state and the step; the state is listed as "not reached" and the run goes on ([REQ-T12-07](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md)) |
| `SECaptureUnsupportedInterfaceError` | The interface kind or engine is not in `capabilities()` (a native toolkit, [Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md)) | "not captured", the interface; no image; the run goes on |
| `SECaptureTimeoutError` | The capture takes longer than its time-out | The screen and the state; the run goes on |
| `SECaptureRefusedError` | The request holds a real account or real-looking personal data ([BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)) | The refusal, before anything is started, exit code 2 |

## 🪛 Implementations

- **`BrowserCapture` (first version):** a headless Chromium-family browser driven by Playwright. It captures mock-up files, web interfaces and mobile interfaces by emulation ([REQ-T12-01](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md), [REQ-T12-02](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md), [REQ-T12-03](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md)), in each theme ([REQ-T12-05](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md)), with the stability rules ([REQ-T12-06](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md)), and drives a running application ([REQ-T12-07](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md)).
- **`ElectronCapture` and `TauriCapture` (first version):** desktop applications through their web engine ([REQ-T12-04](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md)).
- **Native capture adapters (later):** one per platform, once [Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md) is answered.
- **Registration:** a package declares an entry point in the group `hscaffold.captures` (Proposed, the registry kind `capture` of [REQ-T12-08](../requirements/req-t12-08-capture-is-pluggable.md)) that names its class, the project chooses it by `gui.capture.driver` (default `playwright`), and the registry finds it with no change to the engine ([I-T01-03](../../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)). The engine picks the implementation whose `capabilities()` fit the interface, and reports an interface that none fits.
- **Layout:** the capture interface and each first-party driver sit in the extension layer, as every registered kind does (Proposed: `src/hscaffold/extension/adapter/capture/` and `src/hscaffold/extension/adapter/capture/playwright/`, [REQ-T12-08](../requirements/req-t12-08-capture-is-pluggable.md)), one class per file, as the coding rules say ([REQ-T01-06](../../../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)).

## 🔖 Versioning

- The interface has a version number (Proposed: `CAPTURE_INTERFACE_VERSION`, an integer major and minor), which an implementation declares in its `capabilities()`.
- Adding an optional field to `CaptureRequest` or `CaptureResult`, or an optional operation, is a minor change: an older implementation keeps working, and the engine does not send a field it does not declare.
- Removing or renaming a field or an operation, or changing the meaning of one, is a major change: the engine refuses an implementation of another major version and names the version it needs, so that it does not load a broken one.
- A change is announced in the changelog and in the technical documentation ([REQ-T11-04](../../../03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md)), and the contract tests of the old and the new version both run for one minor release.

## 🧪 Tests

Every implementation passes the same contract tests, in `tests/contract/`, on Windows, macOS and Linux where it applies:

1. `capabilities()` returns only values the engine knows, and an interface it does not list is refused with `SECaptureUnsupportedInterfaceError`.
2. A capture of the sample page returns an image whose size equals the device's viewport times its scale factor.
3. The same capture taken twice gives byte-identical files and the same digest ([REQ-T12-06](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md)).
4. The light and the dark capture of a sample page that styles the scheme differ ([REQ-T12-05](../../../03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md)).
5. A page that requests a remote resource is captured with the request blocked and listed in the result.
6. A target that does not exist raises `SECaptureTargetUnreachableError`, and a state with a failing step raises `SECaptureStateNotReachedError`.
7. A request with a real account is refused before anything starts.
8. `close()` after a failed `initialize` raises nothing and leaves no process.
9. The result and the image hold no secret and no date.

## ❓ Open questions

[Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md): how native desktop toolkits are captured. Until it is answered, the interface has no native implementation and `SECaptureUnsupportedInterfaceError` is the answer for one.

---

⬆️ [Up](README.md)
