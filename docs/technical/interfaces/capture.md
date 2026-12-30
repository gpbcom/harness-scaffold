# Capture interface

The capture interface is the contract of a capture driver: the part of the engine that photographs a screen, whether a
mock-up file, a web address or a running application, without knowing how the screen is shown. It is the class
`Capture` of
[`capture.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/extension/adapter/capture/capture.py),
specified as [I-T12-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md).
The driver that implements it is documented beside it in the [Playwright driver](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/extension/adapter/capture/playwright/README.md),
the first-party driver, which is the default.

```mermaid
flowchart LR
    Engine[Engine] -->|requests and settings| Capture[Capture]
    Capture -->|capture one request| Driver[Driver: Playwright or a third-party one]
    Capture -->|screen check| Screen[ContentScreen]
    Screen -->|refused| Error[SE errors]
    Driver -->|result or error| Outcome[outcomes]
    Capture -->|inspect, version 1.1| Driver
```

## Operations

`Capture` is an `AsyncRunnable`, so it follows the lifecycle of the engine: `initialize`, `run` and `close`, with `close`
safe after a partial initialise. The operations a driver provides are these.

| Operation | What it does |
| --- | --- |
| `capabilities()` | Describes what the driver can photograph: its interface version, its kinds, its engines, its origins and its features. Abstract, so every driver writes it. |
| `capture(request)` | Takes one screenshot of a `CaptureRequest` and returns its `CaptureResult`. Abstract, and async. |
| `inspect(path, timeout_s)` | Opens a mock-up file and reports its console errors and failed requests as a `MockupRender`. Optional since version 1.1: the base class raises `SECaptureUnsupportedInterfaceError`, and a driver that inspects mock-ups overrides it. |
| `run()` | Captures every request, at most `limit` at once, and keeps the outcomes in the order of the requests. |
| `close()` | Releases what the driver started. It is safe after a failed `initialize`. |

`run()` keeps each `SECaptureError` as the outcome of its request, and logs it at `WARNING`, so the run goes on. An
`SECaptureUnavailableError` is never kept: it ends the run.

## Data exchanged

- **`CaptureRequest`:** what to photograph and how: the target, the device, the theme, the locale, the clock and the
  output path.
- **`CaptureResult`:** the file written and what is known of it, such as its size, its digest and the blocked requests.
- **`CaptureSettings`:** the settings of the capture (the time-out, the number of captures at once, the executable).
  They come from the `gui.capture` section of `harness.yaml`, as [configuration.md](../configuration.md) describes.
- **`ContentScreen`** (in
  [`screen.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/extension/adapter/capture/screen.py)):
  the check that refuses a page holding real-looking personal data, before anything is started.
- **`CaptureCapabilities`:** what `capabilities()` returns, checked by the engine before a driver is used.

The images hold fictional or test data only, so the result carries no secret.

## Errors

Each error is a subclass of `SECaptureError` of the engine's `SE` family, with its cause and its action.

| Error | Raised when |
| --- | --- |
| `SECaptureUnavailableError` | No browser or engine is available. It ends the run. |
| `SECaptureTargetUnreachableError` | The target does not exist or does not answer. |
| `SECaptureStateNotReachedError` | A step that reaches a screen state fails. |
| `SECaptureUnsupportedInterfaceError` | The driver cannot capture the interface kind or engine, or cannot inspect a mock-up. |
| `SECaptureTimeoutError` | The capture takes longer than its time-out. |
| `SECaptureRefusedError` | The request holds real-looking personal data. |
| `SECaptureDriverUnknownError` | No installed package registers the name of `gui.capture.driver`. |
| `SECaptureDriverUnloadableError` | A registered driver cannot be imported or fails the contract. |

## Versions

The interface has a major and a minor version, declared by the class as `INTERFACE_VERSION`, which is `"1"`, with
`VERSION_MAJOR` 1 and `VERSION_MINOR` 1.

- **Version 1** is the capture of a request, its capabilities and its outcomes.
- **Version 1.1 adds `inspect`**, an optional operation. An older driver keeps working, since the base class supplies the
  default that raises `SECaptureUnsupportedInterfaceError`. The engine refuses a driver of another major version.

## Registration

A driver is declared in its package's `pyproject.toml` under the entry-point group `hscaffold.captures`, and names its
class. The registry finds it with no change to the engine, as [I-T01-03](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)
describes. The project chooses the driver by the key `gui.capture.driver`, whose default is `playwright`: the name of the
entry point. `hscaffold doctor` lists each installed driver with its interface version, and whether it passed the
contract suite.

```toml
[project.entry-points."hscaffold.captures"]
playwright = "hscaffold.extension.adapter.capture.playwright.playwright:BrowserCapture"
```

## Signatures

The block is the class and each compared method of
[`capture.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/extension/adapter/capture/capture.py),
with its decorators and docstrings left out and each body `...`.

```python
class Capture(AsyncRunnable, ABC):
    INTERFACE_VERSION: ClassVar[str] = "1"
    VERSION_MAJOR: ClassVar[int] = 1
    VERSION_MINOR: ClassVar[int] = 1
    INSPECT_TIMEOUT_S: ClassVar[int] = 30

    def __init__(
        self,
        requests: Sequence[CaptureRequest],
        settings: Optional[CaptureSettings] = None,
        screen: Optional[ContentScreen] = None,
        logger: Optional[Logger] = None,
    ) -> None: ...
    def capabilities(self) -> CaptureCapabilities: ...
    async def capture(self, request: CaptureRequest) -> CaptureResult: ...
    async def inspect(self, path: Path, timeout_s: int = INSPECT_TIMEOUT_S) -> MockupRender: ...
    async def run(self) -> None: ...
```

## Tests

The contract suite of the interface is in
[`tests/contract/capture/`](https://github.com/gpbcom/harness-scaffold/blob/develop/tests/contract/capture/). Its
`contract.py` holds the checks that every driver must pass: `capabilities()` returns only values the engine knows, a
capture of the sample page has the size of its viewport times its scale factor, the same capture twice gives the same
digest, the light and the dark captures differ, a remote resource is blocked and listed, a missing target and a failing
state raise their errors, a real account is refused before anything starts, and `close()` after a failed `initialize`
raises nothing. `test_contract.py` runs that suite on each registered driver.

## Open questions

[Q13](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/07-questions/q13-capture-of-native-desktop-applications.md):
how native desktop toolkits are captured. Until it is answered, `SECaptureUnsupportedInterfaceError` is the answer for
them.

