<p align="center">
  <h1 align="center">📸 <code>capture/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Interface version 1.1" src="https://img.shields.io/badge/capture%20interface-1.1-6A1B9A">
  <img alt="Driver: Playwright" src="https://img.shields.io/badge/driver-Playwright-2EAD33?logo=playwright&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The capture interface</b> turns a screen of a project into a <b>screenshot</b>, without the engine knowing how the screen
  is shown. A <b>mock-up file</b> or a <b>running application</b> is photographed by a <b>driver</b> that a package registers
  under <code>hscaffold.captures</code>, so a company brings its own. A page that shows <b>real-looking personal data</b> is
  refused, and no image is written.
</p>

> [!NOTE]
> **Status:** built. The interface `Capture` is at version 1.1, which adds the optional operation `inspect`, and the first
> driver is [`playwright/`](playwright/README.md). The native desktop capture waits for the answer to
> [Q13](../../../../../docs/specs/07-questions/q13-capture-of-native-desktop-applications.md), and the drivers of Electron and
> Tauri are not written yet.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`capture/` is one kind of adapter of [`adapter/`](../README.md), the layer of what can be plugged in
([`extension/`](../../README.md)). It defines the interface of the screenshot tools, [`Capture`](capture.py), and the
structural contract of the privacy scan a driver is given, [`ContentScreen`](screen.py). The first-party driver,
[`playwright/`](playwright/README.md), is registered like any third party's. The layers above it are the module that
photographs the mock-ups, the engine that runs the capture and the command line; none of them names a driver.

| Delivers | Specification |
| --- | --- |
| The interface of the capture tools, with the optional `inspect` operation of version 1.1 | [I-T12-01](../../../../../docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) |
| A capture tool that a package adds without a change to the engine | [REQ-T12-08](../../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) |
| Screenshots that never show real personal data | [BR-F10-06](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md) |
| The third-party parts follow the same layout as the first-party ones | [D61](../../../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) |

### `Capture`

`Capture` ([`capture.py`](capture.py)) is an `AsyncRunnable` of the lifecycle of the engine: `initialize`, `run` and `close`.
Its constructor takes the requests in order, the `CaptureSettings` (its `limit` is how many captures run at once), an
optional `ContentScreen` and a logger. Its operations are:

| Operation | Kind | Does |
| --- | --- | --- |
| `capabilities()` | abstract | Describes the version, the kinds, the engines, the origins and the features the tool supports |
| `capture(request)` | abstract, async | Takes one screenshot of a `CaptureRequest` and returns its `CaptureResult` |
| `inspect(path, timeout_s)` | async, optional | Opens a mock-up file and reports its console errors and failed requests. The base class raises `SECaptureUnsupportedInterfaceError` |
| `run()` | async | Captures every request, at most `limit` at once, and keeps one outcome per request in the order of the requests |

`INTERFACE_VERSION` is `"1"`, `VERSION_MAJOR` is 1 and `VERSION_MINOR` is 1. The minor version grew with `inspect`: an older
driver without it keeps working for the other operations, and the engine calls `inspect` on the chosen driver for the mock-up render: a driver without it is refused with `SECaptureUnsupportedInterfaceError`. A change of major version
is refused by the registry, which names the version it needs.

### `ContentScreen`

`ContentScreen` ([`screen.py`](screen.py)) is a `Protocol` with one method, `scan(content)`, which returns the
`PrivacyFinding`s of a page's text and an empty list when the page is clean. The engine's privacy scan fits it structurally,
so the extension layer imports no module of the engine. A driver receives it at construction and refuses a page the scan
flags.

### The errors

Every capture error is a subclass of `SECaptureError`, of the `SE` family of the engine. They are declared in
[`model/extension/adapter/capture/exception/capture_errors.py`](../../../model/extension/adapter/capture/exception/capture_errors.py)
and each one carries a cause and an action.

| Error | Raised when | Ends the run |
| --- | --- | --- |
| `SECaptureUnavailableError` | No browser or engine can start | Yes: it is never kept as an outcome |
| `SECaptureTargetUnreachableError` | A mock-up file does not exist, or an address does not answer | No |
| `SECaptureStateNotReachedError` | A step that leads to a state fails | No |
| `SECaptureUnsupportedInterfaceError` | The kind, the engine or the origin is not in `capabilities()` | No |
| `SECaptureTimeoutError` | A capture takes longer than its time-out | No |
| `SECaptureRefusedError` | A page shows real-looking personal data | No |
| `SECaptureDriverUnknownError` | No installed package registers the name of `gui.capture.driver` | Before the run |
| `SECaptureDriverUnloadableError` | A registered driver cannot be imported or fails the contract | Before the run |

An error of the run is kept as the outcome of its request, so the report lists the screens that were not captured and the run
goes on. `SECaptureUnavailableError` is the exception: without a browser nothing can be captured.

## 💼 Business logic

- **A screenshot never shows real personal data.** A page with real-looking personal data is refused, its findings are kept
  for the report, and no image is written. The mock-up must then use fictional data, and an application must load test data
  only ([BR-F10-06](../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
- **A company brings its own tool.** A package that implements `Capture` and registers it under `hscaffold.captures` is used
  by choosing its name in `gui.capture.driver`, with no change to the engine
  ([REQ-T12-08](../../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md)).
- **One failed screen does not stop the others.** Each failure is named against its screen, and the run goes on, except when no
  browser exists at all.
- **A tool says what it cannot photograph.** `capabilities()` lists the kinds, engines and origins a driver supports, and a
  request it does not list is refused with the replacement to use.
- **The same file gives the same image.** The driver fixes what varies between two runs, such as the clock, the fonts and the
  animations, so that a screenshot can be compared with the last one
  ([REQ-T12-06](../../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md)).

## ⚙️ How it works

```mermaid
flowchart TD
    cfg["harness.yaml, gui.capture.driver"] --> reg["Registry, group hscaffold.captures"]
    reg --> drv["Capture subclass: playwright or a third party"]
    req["CaptureRequest list"] --> run["Capture.run"]
    run --> sem["semaphore of settings.limit places"]
    sem --> cap["capture(request)"]
    cap --> scr["ContentScreen.scan: refuse personal data"]
    cap --> res["CaptureResult or SECaptureError, one per request"]
    drv -. implements .-> cap
    run --> out["outcomes, in the order of the requests"]
```

1. **The project names its driver.** `gui.capture.driver` is the registry name of the class, `playwright` by default. The
   name's pattern is checked when `gui.capture` is read, and a name no installed package registers is refused with
   `SECaptureDriverUnknownError` when a command resolves the driver.
2. **The registry loads the class.** It reads the entry points of the group `hscaffold.captures`, imports the class and checks
   the version it declares against `INTERFACE_VERSION`, so a driver of another major version is refused before any run.
3. **The run starts every request at once, within the limit.** `run()` gathers one `_attempt` per request behind a semaphore of
   `settings.limit` places. The outcomes are kept in the order of the requests, whatever the order they finish in.
4. **Each attempt captures or names its error.** `_attempt` calls `capture(request)`. A `SECaptureUnavailableError` ends the run,
   and any other `SECaptureError` becomes the outcome of its request, logged at `WARNING`.
5. **The driver refuses what it must.** The driver checks the request against its `capabilities()`, the target against the disk
   or the address, and the page against the `ContentScreen` before it writes a file.
6. **`inspect` is optional.** The engine calls `inspect` on the chosen driver for the mock-up render; a driver without it is refused with `SECaptureUnsupportedInterfaceError`, and the base class raises that error.

## 🕸️ Code graph

> No code graph: drawn when its phase ends (TKT-29).

## 📁 Structure

```text
capture/
├── README.md          # This page
├── __init__.py        # Makes the package importable
├── capture.py         # Capture: the interface, its version, run, inspect and the limit of the places
├── screen.py          # ContentScreen: the protocol of the privacy scan a driver is given
└── playwright/        # BrowserCapture, the first driver, in a headless Chromium driven by Playwright
```

## 🚀 Usage

A project chooses its driver in `harness.yaml`, under `gui.capture`:

```yaml
gui:
  capture:
    driver: playwright
    locale: en-GB
    timezone: Europe/London
    clock: 2026-01-15T09:00:00Z
    timeout-s: 30
```

The `playwright` driver needs its extra and a browser. Install the extra with `harness-scaffold[gui]`, then the browser with
`playwright install chromium`. Without it, the capture stops with `SECaptureUnavailableError` and the install command as its
action.

A third-party driver is a package with a class that subclasses `Capture`, and an entry point in the group `hscaffold.captures`:

```toml
[project.entry-points."hscaffold.captures"]
my-driver = "my_package.capture:MyCapture"
```

Its name, `my-driver`, is then the value of `gui.capture.driver`.

## ✅ Testing

The contract that every driver passes is in [`tests/contract/capture/`](../../../../../tests/contract/capture/contract.py), which
runs against the first-party driver. The tests of the interface are in
[`tests/extension/adapter/capture/`](../../../../../tests/extension/adapter/capture/test_capture.py), and the registration of a
driver in [`tests/extension/registry/capture/`](../../../../../tests/extension/registry/capture/test_declaration.py).

```bash
uv run pytest tests/extension/adapter/capture tests/extension/registry/capture tests/contract/capture -n 2
```

## 📖 Related documentation

- [I-T12-01, the capture interface](../../../../../docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md)
  and [REQ-T12-08, capture is pluggable](../../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md).
- [The extension layer](../../README.md), [the adapters](../README.md) and [the playwright driver](playwright/README.md).
- [D61, extensible at every level](../../../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
