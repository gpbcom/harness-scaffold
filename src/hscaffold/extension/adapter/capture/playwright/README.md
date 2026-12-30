<p align="center">
  <h1 align="center">🎭 <code>capture/playwright/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Playwright 1.40+" src="https://img.shields.io/badge/Playwright-1.40%2B-2EAD33?logo=playwright&logoColor=white">
  <img alt="Chromium headless" src="https://img.shields.io/badge/browser-headless%20Chromium-4285F4?logo=googlechrome&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The Playwright driver</b> photographs the <b>mock-ups</b> of a project and its <b>running applications</b> in a
  <b>headless Chromium</b>, with <b>stable bytes</b>: the same input gives the same image. It is the first
  <b>capture driver</b> of <code>hscaffold</code>, registered as <code>playwright</code>, and it reaches nothing outside
  the application it is given.
</p>

> [!NOTE]
> **Status:** built, as `BrowserCapture`, at version 1.1 of the capture interface, with `inspect`. It lists the kinds
> web, mobile and desktop, the engines browser, Electron and Tauri, and both origins, mock-up and application. The Electron and
> Tauri engines are declared in its capabilities. The driver needs the `gui` extra of the package.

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

`playwright/` is the driver of the [capture interface](../README.md). It holds `BrowserCapture`, which subclasses
[`Capture`](../capture.py), and two helpers: `ApplicationRoute`, which routes the requests of a running application, and
`PageRender`, which collects the console errors and the requests of one page. It is the only package of the extension
layer that imports Playwright, and it reaches the interface and the models only, never another adapter
([D61](../../../../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).

The driver photographs two origins, declared in `capabilities()`:

| Origin | Target of a request | What it reaches |
| --- | --- | --- |
| `mock-up` (`CaptureOrigin.MOCK_UP`) | A mock-up file on the disk, which must exist | Only the local schemes `file`, `data`, `about` and `blob`: a request that leaves the machine is aborted |
| `application` (`CaptureOrigin.APPLICATION`) | The address of a running application | Only the scheme, host and port of the application, redirects included |

| Delivers | Specification |
| --- | --- |
| Mock-ups rendered by a headless browser | [REQ-T12-01](../../../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md) |
| Screenshots at each device size, and mobile screenshots by emulation | [REQ-T12-02](../../../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md), [REQ-T12-03](../../../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md) |
| Light and dark themes | [REQ-T12-05](../../../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md) |
| Stable screenshots | [REQ-T12-06](../../../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md) |
| A running application driven to each screen and state | [REQ-T12-07](../../../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md) |
| The interface it implements | [I-T12-01](../../../../../../docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) |

### `BrowserCapture`

`BrowserCapture` ([`playwright.py`](playwright.py)) is the class registered under `hscaffold.captures`. Its
`initialize()` starts Playwright and launches one headless Chromium. Each request gets a new browser context, so the captures
that run at once share nothing but the browser. `capture(request)` checks the request, opens its page, guards it, takes the
screenshot and returns the `CaptureResult`, with the SHA-256 of the file, its size in pixels and the requests that were
blocked. `inspect(path, timeout_s)` opens a mock-up in a new context and reports what the page says, its console errors and failed
requests, as a `MockupRender`. The time allowed defaults to `INSPECT_TIMEOUT_S`, 30 seconds. `close()` never raises and is safe after a partial
`initialize`.

### `ApplicationRoute`

[`ApplicationRoute`](application/application.py) is the route of one context. It lets a request through only when its scheme,
host and port are those of the application, and aborts and names any other. A redirect is not left to the browser: the route
walks the chain and asks each hop before the browser follows it, and a chain of more than 20 redirects raises
`SECaptureTargetUnreachableError`. A WebSocket never reaches a server: it is closed and named.

### `PageRender`

[`PageRender`](render/render.py) keeps, for one page, the console errors and uncaught errors, the local requests that failed and
the requests that were aborted before they left the machine. Its `report(path)` gives a `MockupRender`, and its `intercept` lets
a local request through and aborts any other.

### The errors it raises

It raises the `SECapture...Error` family of the [capture interface](../README.md#the-errors): `SECaptureUnavailableError` when
the browser cannot start, `SECaptureTargetUnreachableError` when a mock-up does not exist or an address does not answer,
`SECaptureUnsupportedInterfaceError` for a kind, engine or origin it does not list, `SECaptureTimeoutError`,
`SECaptureStateNotReachedError` and `SECaptureRefusedError`.

## 💼 Business logic

- **A mock-up is photographed without the network.** The page of a mock-up reaches only files on the machine. A font, an image or a
  script from the internet is aborted and named in the result, so the screenshot is the same on every machine
  ([REQ-T12-01](../../../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md)).
- **An application is reached only at its own address.** The screen of a running application is driven through its scheme, host and
  port, redirects included, so a capture never sends a request to a third party, nor a test account's data to one. Service workers
  are blocked, since they bypass the route, and WebSockets are closed.
- **Real-looking personal data is refused.** A page whose text the `ContentScreen` flags is not photographed: no file is written, the
  findings are kept for the report, and the error says what to do. A mock-up gets fictional data; an application gets test data
  only, loaded in its test environment ([BR-F10-06](../../../../../../docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)).
- **The same input gives the same image.** The clock, the random numbers, the fonts, the animations, the caret and the scroll are fixed,
  so that a changed image means a changed screen ([REQ-T12-06](../../../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md)).
- **A mock-up can be checked before its capture.** `inspect` opens the file and reports its console errors and its failed requests, so a
  broken mock-up is found before its screenshots are taken.

## ⚙️ How it works

```mermaid
flowchart TD
    req["CaptureRequest"] --> chk{"origin and kind in capabilities?"}
    chk -- no --> uns["SECaptureUnsupportedInterfaceError"]
    chk -- yes --> tgt{"mock-up file exists?"}
    tgt -- no --> nf["SECaptureTargetUnreachableError"]
    tgt -- yes --> ctx["New browser context: seeded, fixed clock, no service workers"]
    ctx --> route{"Route: request in the origin?"}
    route -- "mock-up: local scheme" --> ok["continue"]
    route -- "application: same scheme, host, port" --> ok
    route -- other --> blk["abort, named in blocked_requests"]
    ctx --> page["Open the page, wait for its state"]
    page --> scan{"ContentScreen.scan finds personal data?"}
    scan -- yes --> ref["SECaptureRefusedError, no file"]
    scan -- no --> shot["Screenshot, then CaptureResult with its SHA-256"]
```

1. **The request is checked.** `_refuse_unsupported` compares the kind, the engine and the origin with `capabilities()`, and
   `_refuse_missing_target` checks that a mock-up file exists ([`playwright.py`](playwright.py)).
2. **A context is opened with fixed options.** `_context_options` builds them from the request, with the colour scheme of its
   theme, and a mobile interface takes the `iPhone 13` descriptor. `LAUNCH_ARGS` fixes the font
   hinting. `SEED_SCRIPT` seeds `Math.random`, and `STYLE` turns the animations and transitions off.
3. **The route guards the requests.** `_guard` applies the rules of the origin to the requests of the page, and an application's
   service workers are blocked. [`application.py`](application/application.py) walks the redirects of an application;
   [`render.py`](render/render.py) aborts any request that leaves the machine.
4. **The page is opened and driven.** `_open` goes to the target and waits for the page to settle, and `_shoot` drives it to the state
   of the request and takes the screenshot. An unreached state raises `SECaptureStateNotReachedError`, and a slow page raises
   `SECaptureTimeoutError`.
5. **The content is judged before the file exists.** `_shoot` has `_refuse_personal_data` scan the text of the page with the
   `ContentScreen`. A finding raises `SECaptureRefusedError` and keeps the findings in `refusals`, by the output of the request, and
   no screenshot is written.
6. **The result is measured.** `capture` reads the PNG header for its size, hashes the file and reports the blocked requests in its
   `CaptureResult`. A partial output is removed by `_discard`.
7. **`inspect` opens a mock-up.** It opens the file in a new context, without a screenshot, and returns what the page reported as a
   `MockupRender`.

## 🕸️ Code graph

> No code graph: drawn when its phase ends (TKT-29).

## 📁 Structure

```text
playwright/
├── README.md          # This page
├── __init__.py        # Makes the package importable
├── playwright.py      # BrowserCapture: the driver registered as playwright, its lifecycle, capture and inspect
├── application/       # ApplicationRoute: the requests and redirects of a running application
└── render/            # PageRender: the console errors, failed and blocked requests of one page
```

## 🚀 Usage

The driver is chosen with `gui.capture.driver: playwright`, its default. Its extra and its browser are installed with:

```bash
pip install "harness-scaffold[gui]"
playwright install chromium
```

The time-out of a capture is `gui.capture.timeout-s`, and the time zone, the locale and the clock come from the same section
([`capture/README.md`](../README.md#usage)). Without the browser, a capture stops with `SECaptureUnavailableError` and the install
command as its action.

## ✅ Testing

The tests of the driver are in [`tests/extension/adapter/capture/playwright/playwright/`](../../../../../../tests/extension/adapter/capture/playwright/playwright),
one file for the mock-ups, the application, the lifecycle and `inspect`, with a stand-in site of their own. The contract that every
driver passes is in [`tests/contract/capture/`](../../../../../../tests/contract/capture/contract.py).

```bash
uv run pytest tests/extension/adapter/capture/playwright tests/contract/capture -n 2
```

## 📖 Related documentation

- [The capture interface](../README.md), [the adapters](../../README.md) and [the extension layer](../../../README.md).
- [I-T12-01, the capture interface](../../../../../../docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md)
  and [REQ-T12-08, capture is pluggable](../../../../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md).
- [D61, extensible at every level](../../../../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).

<p align="center"><sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
