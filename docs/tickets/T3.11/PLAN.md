# 🎫 T3.11: Screenshots of the mock-ups per device and theme

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md)
- [🗃️ E-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md)
- [📌 REQ-T12-06](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md)
- [📏 BR-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md)
- [🔌 I-T12-01](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md)
- [📏 BR-F10-01 Only a project with a graphical interface has mock-ups and screenshots](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)
- [📏 BR-F10-06 Screenshots never show real personal data](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)
- [📌 REQ-T12-01 Mock-ups rendered by a headless browser](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md)
- [📌 REQ-T12-02 Web screenshots at each device size](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md)
- [📌 REQ-T12-03 Mobile screenshots by emulation](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md)
- [📌 REQ-T12-04 Desktop screenshots](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md)
- [📌 REQ-T12-05 Light and dark themes](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md)
- [⚙️ T12 Rendering and capture](../../specs/03-technical/t12-rendering-and-capture/README.md)
- [🖥️ S-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md)
- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T3.11 takes the screenshots of the HTML mock-ups of T3.10, for each device and theme, with a headless browser behind the capture interface I-T12-01. The plan has 18 tasks in 4 waves:
- **Wave 1 (7 test-writers):**
  - the `harness.yaml` keys `gui.capture` and `gui.interfaces[].engine`;
  - the capture models (`CaptureCapabilities`, `CaptureRequest`, `CaptureResult`);
  - the screenshot models (`Screenshot`, `ScreenshotEntry`, `ScreenshotManifest`, `ScreenshotResult`);
  - the capture module (`Capture`, `BrowserCapture` and its factory, the `SECapture` errors);
  - the screenshot helpers (file, manifest, digest of the sources, report);
  - the `SpecScreenshots` flow, which carries acceptance criteria 1 to 5 and 7 to 10;
  - the `hscaffold spec gui screenshots` command.
- **Waves 2 to 4:** the implementers, in layer order: config models, then capture and screenshot models, then capture module and helpers, then flow, then command.
- **Last:** 4 doc-writers, one for each README the ticket's code falls under.

The ticket cannot start until T6.08 is done. It must update `src/hscaffold/command/README.md`, which T6.08 holds, because it adds a command (TKT-29). It also updates `src/hscaffold/model/core/config/README.md`, held by T6.08 too, because it adds the `gui.capture` and `engine` keys. No change to `pyproject.toml` or `uv.lock` is needed: Playwright is already a dependency (T3.10).

## 🧐 Assumptions

- The command name `hscaffold spec gui screenshots`, its options, the `gui` keys (`gui.screenshots.folder`, `gui.capture.*`), the file names and the manifest `gui-manifest.json` are Proposed in the specifications; the ticket takes them as written there, to be confirmed by the owner.
- The folder `src/hscaffold/module/spec/capture/` for the capture classes is Proposed in I-T12-01; the roadmap row names `src/hscaffold/module/spec/screenshot/`, which the ticket uses for the module.
- The driver is Playwright with a Chromium-family browser, Proposed in REQ-T12-01 and I-T12-01.
- The frozen binary does not bundle a browser (Proposed in REQ-T12-01).
- Byte-identical files are required on one system and one browser version; bytes may differ between systems, and the manifest records the engine and browser version (Proposed in UC-F10-04).
- T3.09 and T3.10 are taken as merged, since the ticket graph names the sprint before this one for its prerequisites.
- The screens of the S-F10-01 report are built by T3.12, not here.
- The relayed user request ('Claim all the tickets. Only start planning those who will run simultaneously first.') is addressed to the coordinator, not to this planner (TKT-19). Nothing in this plan was changed for it. Note for the coordinator: T3.11 cannot run at the same time as T6.08 (see the next point).
- T3.11 must own `src/hscaffold/command/README.md` and `src/hscaffold/model/core/config/README.md`, which open ticket T6.08 holds. TKT-29 requires them: the ticket adds the command `src/hscaffold/command/spec/screenshots.py` and the `gui.capture` and `engine` keys of `harness.yaml`. The start rule (TKT-16) therefore holds T3.11 until T6.08 is done. No other held file is touched: `command/hscaffold.py`, `model/core/config/harness/config/config.py` and their tests stay as they are, and the `screenshots` sub-command is registered in the existing `gui` group of `command/spec/mockups.py`.
- The `engine` key of `gui.interfaces[]` (browser, electron, tauri, native) is taken from REQ-T12-04, where it is Proposed. With no engine, a web or mobile interface is captured with the browser. A desktop interface with no engine, or with `engine: native`, is reported 'not captured: native toolkit, see Q13'. It writes no image and the exit code stays 0: TICKET criterion 7 and UC-F10-04 flow 4c, not REQ-T12-04 criterion 3, which proposes exit 1.
- The `gui.capture` keys and their defaults (`clock` 2026-01-15T09:00:00Z, `locale` en, `timezone` UTC, `timeout-s` 30) are taken from E-F10-01, where they are Proposed. The section is optional: an absent one means the defaults.
- The digest of a screenshot's sources covers the mock-up's bytes, the device (name, size, scale, mobile), the theme and the capture clock, locale and time zone. It leaves out the engine version, so that another machine does not make every screenshot stale (REQ-T12-06 criterion 7). The manifest records the browser and the system of each screenshot instead. This choice settles a difference between E-F10-04 and REQ-T12-06.
- The manifest sits at `<gui.screenshots.folder>/gui-manifest.json`. The default folder is `<specs folder>/04-ux/screenshots` (E-F10-01). The file name is `<owner>/[<persona>/]<screen-stem>-<state>-<device>-<theme>.png` (E-F10-04). All are Proposed.
- Real-looking personal data (BR-F10-06) is checked by `BrowserCapture` on the loaded page's HTML, with T3.10's `PrivacyScan`, before the screenshot is taken. The check raises `SECaptureRefusedError` and nothing is saved. The flow reports the screenshot as failed and the run exits 1, as the mock-up command does for the same finding.
- A listed mock-up whose file is missing (UC-F10-04 flow 2b) is reported as a problem naming the state. The others are still taken, and the run exits 1.
- A theme maps to the browser's `prefers-color-scheme`: `light` to light, `dark` to dark, and any other name to no-preference (REQ-T12-05).
- T3.11 ships only `BrowserCapture`, chosen directly by the flow. Four things are left out: the registry entry point `hscaffold.capture`, the running-application capture of `ElectronCapture` and `TauriCapture` (P7), the theme-difference warning, and the parallel-page limit setting. Mock-ups of Electron and Tauri interfaces are HTML, so `BrowserCapture` renders them (UC-F10-04 flow 1b).
- The browser is checked before the mock-ups are listed, as UC-F10-04's flowchart shows. With no browser, the run exits 2 with the cause 'No browser found for the capture: the headless Chromium of Playwright.' and the action `playwright install chromium` (I-T12-01, criterion 9). Captures run in parallel pages, up to the number of CPU cores (UC-F10-04 flow 4a, Proposed).
- Following I-T12-01 (Proposed), the capture classes go in `src/hscaffold/module/spec/capture/` and the flow in `src/hscaffold/module/spec/screenshot/`, as the roadmap row says. The contract tests mirror the source in `tests/module/spec/capture/`, not in the `tests/contract/` that I-T12-01 proposes.
- Criterion 6 (Windows, macOS and Linux) is checked by CI running the same tests on the three systems. Byte-identical files are required on one system with one browser version only, as TICKET.md assumes.
- Playwright is already a dependency (T3.10), so neither `pyproject.toml` nor `uv.lock` changes. The tests that need Chromium skip when it is not installed, as T3.10's tests do.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08) | 1 of 1 |
| 3 | [K09](#k09), [K15](#k15) | 2 of 2 |
| 4 | [K10](#k10), [K11](#k11) | 2 of 2 |
| 5 | [K12](#k12), [K16](#k16) | 2 of 2 |
| 6 | [K13](#k13) | 1 of 1 |
| 7 | [K14](#k14), [K17](#k17) | 2 of 2 |
| 8 | [K18](#k18) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: gui.capture section and interface engine key | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests: capture models (capabilities, request, result) | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests: screenshot models (screenshot, manifest, entry, result) | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K04](#k04) Tests: capture interface and its headless-browser implementation | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K05](#k05) Tests: screenshot file, manifest file, source digest and report | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K06](#k06) Tests: SpecScreenshots flow, the acceptance criteria | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K07](#k07) Tests: the hscaffold spec gui screenshots command | 🧪 test-writer | none | [K14](#k14) |
| 2 | [K08](#k08) Implement gui.capture and the interface engine key | 🐍 implementer | [K01](#k01) | [K09](#k09), [K15](#k15), [K12](#k12) |
| 3 | [K09](#k09) Implement the capture models | 🐍 implementer | [K02](#k02), [K08](#k08) | [K10](#k10), [K11](#k11), [K16](#k16) |
| 3 | [K15](#k15) README of model/core/config: the gui.capture and engine keys | 📝 doc-writer | [K08](#k08) | none |
| 4 | [K10](#k10) Implement the screenshot models | 🐍 implementer | [K03](#k03), [K09](#k09) | [K12](#k12), [K16](#k16) |
| 4 | [K11](#k11) Implement the capture interface and BrowserCapture | 🐍 implementer | [K04](#k04), [K09](#k09) | [K13](#k13), [K17](#k17) |
| 5 | [K12](#k12) Implement the screenshot file, manifest file, source digest and report | 🐍 implementer | [K05](#k05), [K08](#k08), [K10](#k10) | [K13](#k13), [K17](#k17) |
| 5 | [K16](#k16) README of model/module/spec: capture and screenshot models | 📝 doc-writer | [K09](#k09), [K10](#k10) | none |
| 6 | [K13](#k13) Implement the SpecScreenshots flow | 🐍 implementer | [K06](#k06), [K11](#k11), [K12](#k12) | [K14](#k14), [K17](#k17) |
| 7 | [K14](#k14) Implement the hscaffold spec gui screenshots command | 🐍 implementer | [K07](#k07), [K13](#k13) | [K18](#k18) |
| 7 | [K17](#k17) README of module/spec: the capture interface and the screenshots flow | 📝 doc-writer | [K11](#k11), [K12](#k12), [K13](#k13) | none |
| 8 | [K18](#k18) README of command: hscaffold spec gui screenshots | 📝 doc-writer | [K14](#k14) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: gui.capture section and interface engine key"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: capture models (capabilities, request, result)"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: screenshot models (screenshot, manifest, entry, result)"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: capture interface and its headless-browser implementation"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: screenshot file, manifest file, source digest and report"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: SpecScreenshots flow, the acceptance criteria"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: the hscaffold spec gui screenshots command"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Implement gui.capture and the interface engine key"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Implement the capture models"]:::implementer
    K15["K15 · 📝 doc-writer<br/>README of model/core/config: the gui.capture and engine keys"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Implement the screenshot models"]:::implementer
    K11["K11 · 🐍 implementer<br/>Implement the capture interface and BrowserCapture"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K12["K12 · 🐍 implementer<br/>Implement the screenshot file, manifest file, source digest and report"]:::implementer
    K16["K16 · 📝 doc-writer<br/>README of model/module/spec: capture and screenshot models"]:::doc_writer
  end
  subgraph W6["Wave 6"]
    direction TB
    K13["K13 · 🐍 implementer<br/>Implement the SpecScreenshots flow"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Implement the hscaffold spec gui screenshots command"]:::implementer
    K17["K17 · 📝 doc-writer<br/>README of module/spec: the capture interface and the screenshots flow"]:::doc_writer
  end
  subgraph W8["Wave 8"]
    direction TB
    K18["K18 · 📝 doc-writer<br/>README of command: hscaffold spec gui screenshots"]:::doc_writer
  end
  K01 --> K08
  K02 --> K09
  K08 --> K09
  K08 --> K15
  K03 --> K10
  K09 --> K10
  K04 --> K11
  K09 --> K11
  K05 --> K12
  K08 --> K12
  K10 --> K12
  K09 --> K16
  K10 --> K16
  K06 --> K13
  K11 --> K13
  K12 --> K13
  K07 --> K14
  K13 --> K14
  K11 --> K17
  K12 --> K17
  K13 --> K17
  K14 --> K18
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: gui.capture section and interface engine key

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/interface/test_enums.py`
- `tests/model/core/config/interface/test_config.py`
- `tests/model/core/config/interface/capture/test_config.py`
- `tests/model/core/config/interface/gui/test_config.py`

**Done when:** `uv run pytest tests/model/core/config/interface -n 2` collects the new tests and they fail only because `InterfaceEngine`, `CaptureConfig`, `GuiConfig.capture` or `SEInterfaceConfigInvalidEngine` do not exist yet. The tests that existed before still pass. `uv run ruff check` and `uv run ruff format --check` pass on the four files.

**Brief:**

Write the tests of the two `harness.yaml` keys that T3.11 adds to the `gui` section: `gui.capture` (clock, locale, timezone, timeout-s) and `gui.interfaces[].engine` (browser, electron, tauri, native).

Specifications:
- E-F10-01 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md`: the `gui.capture.*` keys and their defaults `2026-01-15T09:00:00Z`, `en`, `UTC`, 30.
- REQ-T12-04 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md`: the `engine` key, Proposed.
- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`: the fixed clock, locale and time zone.
- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`, under "Commands and configuration".

What to write:
- Extend `tests/model/core/config/interface/test_enums.py` (`TestEnums`) for `InterfaceEngine`: its four kebab-case values and `@unique`.
- Extend `tests/model/core/config/interface/test_config.py` (`TestInterfaceConfig`):
  - `engine` defaults to `None`;
  - every value is accepted, as text and as a member;
  - an unknown string, a number or a bool raises `SEInterfaceConfigInvalidEngine`;
  - the round trip by alias keeps `engine`.
- Create `tests/model/core/config/interface/capture/test_config.py` with one `TestCaptureConfig` class and the six model tests of AGENT.md: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Use the kebab key `timeout-s`. Use `pytest.mark.parametrize` to cover each field's own exception: a clock that is not ISO UTC, a bad locale, an empty time zone, a timeout of 0, a bool and a string timeout.
- Extend `tests/model/core/config/interface/gui/test_config.py` (`TestGuiConfig`):
  - `capture` is `None` unless written;
  - a mapping becomes a `CaptureConfig`;
  - an unknown key under `gui.capture` is refused.

Rules:
- Follow AGENT.md, "Tests": no `__init__.py`, sentence test names, the specific exception, no mocks.
- Follow the shape of the neighbouring tests, such as `tests/model/core/config/interface/device/test_config.py`.
- Do not touch `tests/model/core/config/harness/config/test_config.py`: open ticket T6.08 holds it.

Interface (the tests and the code meet on it): Extends hscaffold.model.core.config.interface and adds hscaffold.model.core.config.interface.capture. Every exception is built as Exc(cause: str, action: str), like every SEInvalidModelException.

1. hscaffold.model.core.config.interface.enums: add, before InterfaceKind (sorted by name):
   @unique class InterfaceEngine(StrEnum): BROWSER = "browser"; ELECTRON = "electron"; NATIVE = "native"; TAURI = "tauri"
2. hscaffold.model.core.config.interface.config.InterfaceConfig(HarnessSection): new field
   engine: Optional[InterfaceEngine] = Field(default=None, description="The engine that shows its screens.")   (key `engine`)
   validator validate_engine(cls, value: JsonValue) -> JsonValue, mode="before": None stays None; a member, or a stripped string equal to a member's value, is accepted; anything else raises SEInterfaceConfigInvalidEngine.
3. hscaffold.model.core.config.interface.exception: new class SEInterfaceConfigInvalidEngine(SEInvalidInterfaceConfigException), in interface_config_exceptions.py in name order, re-exported in the sorted __all__.
4. hscaffold.model.core.config.interface.capture.config: class CaptureConfig(HarnessSection), the `gui.capture` section
   SECTION: ClassVar[str] = "gui.capture"
   CLOCK_PATTERN: ClassVar[str] = r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"
   LOCALE_PATTERN: ClassVar[str] = r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$"
   TIMEZONE_PATTERN: ClassVar[str] = r"^[A-Za-z][A-Za-z0-9_+-]*(/[A-Za-z0-9_+-]+)*$"
   TIMEOUT_S_MIN: ClassVar[int] = 1
   clock: str = "2026-01-15T09:00:00Z"   (key `clock`)
   locale: str = "en"   (key `locale`)
   timezone: str = "UTC"   (key `timezone`)
   timeout_s: int = 30   (key `timeout-s`)
   validators validate_clock, validate_locale, validate_timezone, validate_timeout_s (mode="before", (cls, value: JsonValue) -> JsonValue): None becomes the default; a string is stripped and must match its pattern; timeout_s is an int, never a bool, at least TIMEOUT_S_MIN. Each raises its own exception below.
5. hscaffold.model.core.config.interface.capture.exception (re-exports, sorted __all__), defined in capture_config_exceptions.py:
   SEInvalidCaptureConfigException(SEInvalidModelException) first, then SECaptureConfigInvalidClock, SECaptureConfigInvalidLocale, SECaptureConfigInvalidTimeoutS, SECaptureConfigInvalidTimezone, each a subclass of SEInvalidCaptureConfigException.
6. hscaffold.model.core.config.interface.gui.config.GuiConfig(HarnessSection): new field
   capture: Optional[CaptureConfig] = Field(default=None, description="The capture settings, absent unless written.")   (key `capture` under `gui`; a mapping is validated as CaptureConfig, an unknown key in it is refused like any HarnessSection)

### <a id="k02"></a>K02: Tests: capture models (capabilities, request, result)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/spec/capture/test_enums.py`
- `tests/model/module/spec/capture/capability/test_capability.py`
- `tests/model/module/spec/capture/request/test_request.py`
- `tests/model/module/spec/capture/result/test_result.py`

**Done when:** `uv run pytest tests/model/module/spec/capture -n 2` collects the tests and they fail only because `hscaffold.model.module.spec.capture` does not exist yet. `uv run ruff check` and `uv run ruff format --check` pass on the four files.

**Brief:**

Write the tests of the data that the capture interface exchanges.

Specifications:
- I-T12-01 `docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md`: the `capabilities()` output, `CaptureRequest` and `CaptureResult` under "Data exchanged", and "Versioning".
- E-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md`: the origin `mock-up` or `application`, and `size-px`.
- REQ-T12-03 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md`: the device with `mobile`.
- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`: the clock, locale and time zone.

What to write:
- `tests/model/module/spec/capture/test_enums.py`: one `TestEnums` class for `CaptureFeature` and `CaptureOrigin`, covering their values, which hold no underscore, and `@unique`.
- One `Test<Model>` class per model, each in its own file below: `TestCaptureCapabilities`, `TestCaptureRequest`, `TestCaptureResult`.
- Each class has the six tests of AGENT.md: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. The round trip goes by the kebab-case aliases (`width-px`, `timeout-s`, `blocked-requests`).
- Add the behaviour tests:
  - `CaptureCapabilities.fits` is True only when the kind, the engine and the origin are all listed;
  - repeated or empty lists are refused;
  - a `CaptureRequest` accepts a `DeviceConfig` or a mapping for `device`, and refuses a bool `timeout_s`;
  - `CaptureResult` refuses a digest that is not `sha256:` and 64 lowercase hex digits, a width of 0 and a negative duration.
- Assert each field's own exception with `pytest.raises`, and use parametrize.

Rules: follow AGENT.md, "Tests". Mirror `tests/model/module/spec/mockup/` for the shape.

Interface (the tests and the code meet on it): New package hscaffold.model.module.spec.capture. The rules of every model below:
- model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), populate_by_name=True);
- every field has a Field(description=...) and a validate_&lt;field>(cls, value: JsonValue) -> JsonValue validator, mode="before", that raises the field's own exception, built as Exc(cause: str, action: str);
- strings are stripped and an empty one is refused; a bool is refused where a number is expected; None becomes the default when the field has one.
Imports: InterfaceKind and InterfaceEngine from hscaffold.model.core.config.interface.enums, DeviceConfig from hscaffold.model.core.config.interface.device.config.

1. hscaffold.model.module.spec.capture.enums:
   @unique class CaptureFeature(StrEnum): FULL_PAGE = "full-page"; GESTURES = "gestures"
   @unique class CaptureOrigin(StrEnum): APPLICATION = "application"; MOCK_UP = "mock-up"
2. hscaffold.model.module.spec.capture.capability.capability: class CaptureCapabilities(BaseModel)
   VERSION_MAJOR_MIN: ClassVar[int] = 1
   VERSION_MINOR_MIN: ClassVar[int] = 0
   version_major: int
   version_minor: int
   kinds: List[InterfaceKind]   (non-empty, no repeat)
   engines: List[InterfaceEngine]   (non-empty, no repeat)
   origins: List[CaptureOrigin]   (non-empty, no repeat)
   features: List[CaptureFeature] = []   (no repeat, None -> [])
   def fits(self, kind: InterfaceKind, engine: InterfaceEngine, origin: CaptureOrigin) -> bool   (True when the kind, the engine and the origin are all listed)
   hscaffold.model.module.spec.capture.capability.exception (sorted __all__), defined in capture_capabilities_exceptions.py: SEInvalidCaptureCapabilitiesException(SEInvalidModelException), then SECaptureCapabilitiesInvalidEngines, SECaptureCapabilitiesInvalidFeatures, SECaptureCapabilitiesInvalidKinds, SECaptureCapabilitiesInvalidOrigins, SECaptureCapabilitiesInvalidVersionMajor, SECaptureCapabilitiesInvalidVersionMinor (subclasses of the first).
3. hscaffold.model.module.spec.capture.request.request: class CaptureRequest(BaseModel)
   TIMEOUT_S_MIN: ClassVar[int] = 1
   interface: str
   kind: InterfaceKind
   engine: InterfaceEngine
   origin: CaptureOrigin
   target: str   (the mock-up file to open)
   screen: str
   state: str
   device: DeviceConfig   (a DeviceConfig or a mapping)
   theme: str
   locale: str
   timezone: str
   clock: str
   output: str   (the PNG file to write)
   timeout_s: int   (an int, not a bool, at least TIMEOUT_S_MIN)
   hscaffold.model.module.spec.capture.request.exception (sorted __all__), defined in capture_request_exceptions.py: SEInvalidCaptureRequestException(SEInvalidModelException), then SECaptureRequestInvalidClock, SECaptureRequestInvalidDevice, SECaptureRequestInvalidEngine, SECaptureRequestInvalidInterface, SECaptureRequestInvalidKind, SECaptureRequestInvalidLocale, SECaptureRequestInvalidOrigin, SECaptureRequestInvalidOutput, SECaptureRequestInvalidScreen, SECaptureRequestInvalidState, SECaptureRequestInvalidTarget, SECaptureRequestInvalidTheme, SECaptureRequestInvalidTimeoutS, SECaptureRequestInvalidTimezone.
4. hscaffold.model.module.spec.capture.result.result: class CaptureResult(BaseModel)
   WIDTH_PX_MIN: ClassVar[int] = 1
   HEIGHT_PX_MIN: ClassVar[int] = 1
   DURATION_MS_MIN: ClassVar[int] = 0
   DIGEST_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
   output: str
   width_px: int
   height_px: int
   digest: str
   browser: str   (the browser's name and version)
   system: str   (the operating system, such as linux)
   duration_ms: int
   blocked_requests: List[str] = []
   warnings: List[str] = []
   hscaffold.model.module.spec.capture.result.exception (sorted __all__), defined in capture_result_exceptions.py: SEInvalidCaptureResultException(SEInvalidModelException), then SECaptureResultInvalidBlockedRequests, SECaptureResultInvalidBrowser, SECaptureResultInvalidDigest, SECaptureResultInvalidDurationMs, SECaptureResultInvalidHeightPx, SECaptureResultInvalidOutput, SECaptureResultInvalidSystem, SECaptureResultInvalidWarnings, SECaptureResultInvalidWidthPx.

### <a id="k03"></a>K03: Tests: screenshot models (screenshot, manifest, entry, result)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/module/spec/screenshot/test_enums.py`
- `tests/model/module/spec/screenshot/test_screenshot.py`
- `tests/model/module/spec/screenshot/manifest/test_manifest.py`
- `tests/model/module/spec/screenshot/manifest/entry/test_entry.py`
- `tests/model/module/spec/screenshot/result/test_result.py`

**Done when:** `uv run pytest tests/model/module/spec/screenshot -n 2` collects the tests and they fail only because `hscaffold.model.module.spec.screenshot` does not exist yet. `uv run ruff check` and `uv run ruff format --check` pass on the five files.

**Brief:**

Write the tests of the screenshot data models.

Specifications:
- E-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md`: the fields `path`, `origin`, `screen`, `state`, `device`, `theme`, `size-px` and `sources`, and the manifest `gui-manifest.json`.
- BR-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md`.
- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`, criterion 7: the manifest records the browser and the system.
- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`: written, kept, failed and "not captured".

What to write:
- `TestEnums` for `ScreenshotOutcome` and `ScreenshotReportFormat`.
- One class per model: `TestScreenshot`, `TestScreenshotManifest`, `TestScreenshotEntry`, `TestScreenshotResult`.
- Each class has the six tests of AGENT.md: defaults, full valid construction, None becomes the default, bad values, unknown keys, and the round trip by kebab-case alias (`width-px`).
- Add the behaviour tests:
  - `ScreenshotManifest` refuses two entries with the same path (`SEScreenshotManifestInvalidEntries`) and keeps its entries sorted by path;
  - `entry(path)` finds an entry or returns None;
  - `with_entries` replaces the entries of the same path, adds the new ones, sorts by path and leaves the original unchanged (frozen);
  - `sources` and `digest` must match `sha256:` and 64 lowercase hex digits;
  - `Screenshot.path` must end in `.png`.
- Assert each field's own exception, and use parametrize.

Rules: follow AGENT.md, "Tests". Mirror `tests/model/module/spec/mockup/`.

Interface (the tests and the code meet on it): New package hscaffold.model.module.spec.screenshot. The rules of every model below:
- model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), populate_by_name=True);
- every field has a Field(description=...) and a validate_&lt;field>(cls, value: JsonValue) -> JsonValue validator, mode="before", that raises the field's own exception, built as Exc(cause: str, action: str);
- strings are stripped and an empty one is refused; a bool is refused for a number; None becomes the default when the field has one.
Imports CaptureOrigin from hscaffold.model.module.spec.capture.enums.

1. hscaffold.model.module.spec.screenshot.enums:
   @unique class ScreenshotOutcome(StrEnum): FAILED = "failed"; KEPT = "kept"; NOT_CAPTURED = "not-captured"; WRITTEN = "written"
   @unique class ScreenshotReportFormat(StrEnum): JSON = "json"; TEXT = "text"
2. hscaffold.model.module.spec.screenshot.screenshot: class Screenshot(BaseModel), one PNG to take (E-F10-04)
   SOURCES_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
   path: str   (relative to the project root, with / separators, ending in .png)
   origin: CaptureOrigin
   screen: str
   state: str
   persona: Optional[str] = None
   interface: str
   device: str
   theme: str
   mockup: str   (the mock-up file, relative to the project root)
   sources: str   (the digest of its sources)
   hscaffold.model.module.spec.screenshot.exception (sorted __all__), defined in screenshot_exceptions.py: SEInvalidScreenshotException(SEInvalidModelException), then SEScreenshotInvalidDevice, SEScreenshotInvalidInterface, SEScreenshotInvalidMockup, SEScreenshotInvalidOrigin, SEScreenshotInvalidPath, SEScreenshotInvalidPersona, SEScreenshotInvalidScreen, SEScreenshotInvalidSources, SEScreenshotInvalidState, SEScreenshotInvalidTheme.
3. hscaffold.model.module.spec.screenshot.manifest.entry.entry: class ScreenshotEntry(BaseModel), one row of gui-manifest.json
   SOURCES_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
   DIGEST_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
   WIDTH_PX_MIN: ClassVar[int] = 1
   HEIGHT_PX_MIN: ClassVar[int] = 1
   path: str
   screen: str
   state: str
   persona: Optional[str] = None
   device: str
   theme: str
   sources: str
   width_px: int
   height_px: int
   digest: str
   browser: str
   system: str
   hscaffold.model.module.spec.screenshot.manifest.entry.exception (sorted __all__), defined in screenshot_entry_exceptions.py: SEInvalidScreenshotEntryException(SEInvalidModelException), then SEScreenshotEntryInvalidBrowser, SEScreenshotEntryInvalidDevice, SEScreenshotEntryInvalidDigest, SEScreenshotEntryInvalidHeightPx, SEScreenshotEntryInvalidPath, SEScreenshotEntryInvalidPersona, SEScreenshotEntryInvalidScreen, SEScreenshotEntryInvalidSources, SEScreenshotEntryInvalidState, SEScreenshotEntryInvalidSystem, SEScreenshotEntryInvalidTheme, SEScreenshotEntryInvalidWidthPx.
4. hscaffold.model.module.spec.screenshot.manifest.manifest: class ScreenshotManifest(BaseModel), the whole gui-manifest.json
   VERSION_MIN: ClassVar[int] = 1
   version: int = 1
   entries: List[ScreenshotEntry] = []   (None -> []; each path once, else SEScreenshotManifestInvalidEntries; kept sorted by path)
   def entry(self, path: str) -> Optional[ScreenshotEntry]
   def with_entries(self, entries: Sequence[ScreenshotEntry]) -> ScreenshotManifest   (a new manifest: the given entries replace the ones with the same path, the rest are kept, sorted by path)
   hscaffold.model.module.spec.screenshot.manifest.exception (sorted __all__), defined in screenshot_manifest_exceptions.py: SEInvalidScreenshotManifestException(SEInvalidModelException), then SEScreenshotManifestInvalidEntries, SEScreenshotManifestInvalidVersion.
5. hscaffold.model.module.spec.screenshot.result.result: class ScreenshotResult(BaseModel)
   path: str
   screen: str
   state: str
   persona: Optional[str] = None
   device: str
   theme: str
   outcome: ScreenshotOutcome
   message: Optional[str] = None
   hscaffold.model.module.spec.screenshot.result.exception (sorted __all__), defined in screenshot_result_exceptions.py: SEInvalidScreenshotResultException(SEInvalidModelException), then SEScreenshotResultInvalidDevice, SEScreenshotResultInvalidMessage, SEScreenshotResultInvalidOutcome, SEScreenshotResultInvalidPath, SEScreenshotResultInvalidPersona, SEScreenshotResultInvalidScreen, SEScreenshotResultInvalidState, SEScreenshotResultInvalidTheme.

### <a id="k04"></a>K04: Tests: capture interface and its headless-browser implementation

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/capture/test_capture.py`
- `tests/module/spec/capture/stand_in_capture.py`
- `tests/module/spec/capture/exception/test_capture_errors.py`
- `tests/module/spec/capture/browser/conftest.py`
- `tests/module/spec/capture/browser/test_browser.py`
- `tests/module/spec/capture/browser/factory/test_factory.py`

**Done when:** `uv run pytest tests/module/spec/capture -n 2` collects the tests and they fail only because `hscaffold.module.spec.capture` does not exist yet. `uv run ruff check` and `uv run ruff format --check` pass on the six files.

**Brief:**

Write the contract tests of the capture interface and of its first implementation, `BrowserCapture`.

Specifications:
- I-T12-01 `docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md`: the operations, the errors, and its contract tests 1 to 9 under "Tests".
- REQ-T12-01 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md`.
- REQ-T12-02 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md`.
- REQ-T12-03 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md`.
- REQ-T12-05 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md`.
- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`.
- BR-F10-06 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md`.

What to write:
- `tests/module/spec/capture/stand_in_capture.py`: a small `Capture` subclass that captures nothing. It returns a fixed `CaptureResult`, or raises the `SECaptureError` its request's `screen` names.
- `test_capture.py` (`TestCapture`): `run()` fills `outcomes` in the order of the requests, a result or the error each one raised. An `SECaptureUnavailableError` is never caught. `limit` bounds how many captures run at once.
- `exception/test_capture_errors.py` (`TestCaptureErrors`): the base classes, `EXIT_CODE` of each error, and the sorted `__all__`.
- `browser/conftest.py`: a `chromium` fixture that skips when Playwright or its Chromium is missing, copied from `tests/module/spec/mockup/browser/conftest.py`. Add the fixtures that write sample HTML pages in `tmp_path`.
- `browser/test_browser.py` (`TestBrowserCapture`), the I-T12-01 contract:
  1. `capabilities()` lists the kinds desktop, mobile and web, the engines browser, electron and tauri, the origin mock-up, and the version 1.0. A request with the engine `native` raises `SECaptureUnsupportedInterfaceError` before anything is opened.
  2. The PNG of a desktop device of 800x600 at scale 1 is 800x600. A `mobile: true` device of 390x844 gives a width of 390. A scale factor of 2 doubles the size. Read the size from the PNG header with `struct`.
  3. The same request captured twice gives byte-identical files and the same digest. Use a page with a CSS animation, a blinking caret in a focused input and `Date.now()` written into the page.
  4. A page that styles `prefers-color-scheme: dark` differs between the themes `light` and `dark`. The dark one is dark: decode its first pixel row with `zlib`.
  5. A page that loads `https://example.com/x.png` is captured, and the URL is listed in `blocked_requests`.
  6. A missing target raises `SECaptureTargetUnreachableError`.
  7. A page showing a real-looking email address (not a reserved domain) raises `SECaptureRefusedError`, and no file exists at `output`.
  8. `close()` after a failed `initialize`, given an `executable` that does not exist, raises nothing. That `initialize` raises `SECaptureUnavailableError`, whose cause names the browser.
  9. `CaptureResult` holds no date.
- `browser/factory/test_factory.py` (`TestBrowserCaptureFactory`): `create()` returns a new `BrowserCapture` holding the requests, the executable and the limit.

Rules:
- Follow AGENT.md, "Tests".
- Coroutines run through `asyncio.run`: no async test (convention `async-test`).
- One `Test<Subject>` class per file.
- No mocks: real Chromium, skipped when it is missing.
- Every sample page uses fictional data only, from reserved domains.

Interface (the tests and the code meet on it): New package hscaffold.module.spec.capture (I-T12-01). It uses these models, with their fields:
- CaptureCapabilities(version_major: int, version_minor: int, kinds: List[InterfaceKind], engines: List[InterfaceEngine], origins: List[CaptureOrigin], features: List[CaptureFeature] = []) with fits(kind, engine, origin) -> bool, from hscaffold.model.module.spec.capture.capability.capability;
- CaptureRequest(interface: str, kind: InterfaceKind, engine: InterfaceEngine, origin: CaptureOrigin, target: str, screen: str, state: str, device: DeviceConfig, theme: str, locale: str, timezone: str, clock: str, output: str, timeout_s: int), from hscaffold.model.module.spec.capture.request.request;
- CaptureResult(output: str, width_px: int, height_px: int, digest: str, browser: str, system: str, duration_ms: int, blocked_requests: List[str] = [], warnings: List[str] = []), from hscaffold.model.module.spec.capture.result.result;
- CaptureOrigin and CaptureFeature from hscaffold.model.module.spec.capture.enums, InterfaceKind and InterfaceEngine from hscaffold.model.core.config.interface.enums, DeviceConfig from hscaffold.model.core.config.interface.device.config.

1. hscaffold.module.spec.capture.exception (re-exports, sorted __all__), defined in capture_errors.py. Each error is built as Exc(cause: str, action: str):
   class SECaptureError(SESpecError)   (SESpecError from hscaffold.module.spec.exception), EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
   class SECaptureRefusedError(SECaptureError), EXIT_CODE = ExitCode.USAGE
   class SECaptureStateNotReachedError(SECaptureError), EXIT_CODE = ExitCode.FAILURE
   class SECaptureTargetUnreachableError(SECaptureError), EXIT_CODE = ExitCode.FAILURE
   class SECaptureTimeoutError(SECaptureError), EXIT_CODE = ExitCode.FAILURE
   class SECaptureUnavailableError(SECaptureError), EXIT_CODE = ExitCode.USAGE
   class SECaptureUnsupportedInterfaceError(SECaptureError), EXIT_CODE = ExitCode.FAILURE
2. hscaffold.module.spec.capture.capture: class Capture(AsyncRunnable, ABC), the capture interface   (AsyncRunnable from hscaffold.core.runnable.asynchronous)
   VERSION_MAJOR: ClassVar[int] = 1
   VERSION_MINOR: ClassVar[int] = 0
   def __init__(self, requests: Sequence[CaptureRequest], limit: int = 1, logger: Optional[Logger] = None) -> None   (self.requests: List[CaptureRequest]; self.limit: int, at least 1; self.outcomes: List[Union[CaptureResult, SECaptureError]] = [])
   @abstractmethod def capabilities(self) -> CaptureCapabilities
   @abstractmethod async def capture(self, request: CaptureRequest) -> CaptureResult
   async def run(self) -> None   (captures every request, at most `limit` at once; appends to self.outcomes, in the order of the requests, the CaptureResult or the SECaptureError it raised; an SECaptureUnavailableError is not caught and propagates)
   initialize() and close() stay abstract, from AsyncRunnable.
3. hscaffold.module.spec.capture.browser.browser: class BrowserCapture(Capture), a headless Chromium driven by Playwright
   LOCAL_SCHEMES: ClassVar[Tuple[str, ...]] = ("file", "data", "about", "blob")
   UNAVAILABLE_CAUSE: ClassVar[str] = "No browser found for the capture: the headless Chromium of Playwright."
   UNAVAILABLE_ACTION: ClassVar[str] = "Install it with `playwright install chromium`, or run `hscaffold doctor`."
   def __init__(self, requests: Sequence[CaptureRequest], executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None
   def capabilities(self) -> CaptureCapabilities   (version_major 1, version_minor 0; kinds [desktop, mobile, web]; engines [browser, electron, tauri]; origins [mock-up]; features [])
   async def initialize(self) -> None   (raises SECaptureUnavailableError(UNAVAILABLE_CAUSE, UNAVAILABLE_ACTION) when `executable` is given and does not exist, or Chromium cannot launch)
   async def capture(self, request: CaptureRequest) -> CaptureResult
     - raises SECaptureUnsupportedInterfaceError when capabilities().fits(request.kind, request.engine, request.origin) is False, before opening anything
     - raises SECaptureUnavailableError when called before initialize
     - raises SECaptureTargetUnreachableError when request.target does not exist
     - raises SECaptureTimeoutError when the page does not settle within request.timeout_s
     - raises SECaptureRefusedError when PrivacyScan().scan(&lt;the page HTML>) (hscaffold.module.spec.mockup.privacy.privacy) finds real-looking personal data; no file is written
     - sets up one new context per request: viewport of the device's width_px x height_px, device_scale_factor = device.scale_factor, is_mobile and has_touch = device.mobile, a mobile user agent when device.mobile, color_scheme "dark" for the theme "dark", "light" for "light", "no-preference" for any other, reduced_motion "reduce", locale = request.locale, timezone_id = request.timezone, the page clock fixed at request.clock, Math.random seeded, CSS animations and transitions off, the caret hidden; every request whose scheme is not in LOCAL_SCHEMES is aborted and listed in blocked_requests
     - writes the PNG to request.output (scale "device", animations "disabled", caret "hide"); digest is "sha256:" and the hex SHA-256 of the file; width_px and height_px come from the PNG header; browser is "chromium &lt;version>"; system is platform.system().lower()
   async def close(self) -> None   (never raises; safe after a failed or partial initialize, and when called twice)
4. hscaffold.module.spec.capture.browser.factory.factory: class BrowserCaptureFactory(RunnableFactory[BrowserCapture])   (the RunnableFactory that MockupBrowserFactory subclasses)
   def __init__(self, requests: Sequence[CaptureRequest], executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None
   def create(self) -> BrowserCapture

### <a id="k05"></a>K05: Tests: screenshot file, manifest file, source digest and report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/screenshot/exception/test_spec_screenshot_errors.py`
- `tests/module/spec/screenshot/file/test_file.py`
- `tests/module/spec/screenshot/manifest/test_manifest.py`
- `tests/module/spec/screenshot/source/test_source.py`
- `tests/module/spec/screenshot/report/test_report.py`

**Done when:** `uv run pytest tests/module/spec/screenshot/exception tests/module/spec/screenshot/file tests/module/spec/screenshot/manifest tests/module/spec/screenshot/source tests/module/spec/screenshot/report -n 2` collects the tests and they fail only because `hscaffold.module.spec.screenshot` does not exist yet. `uv run ruff check` and `uv run ruff format --check` pass on the five files.

**Brief:**

Write the tests of the helpers of the screenshot module: the whole-or-nothing PNG file, the manifest `gui-manifest.json`, the digest of a screenshot's sources, and the report.

Specifications:
- BR-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md`.
- E-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md`.
- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`, criteria 7 and 8: no date and no host, and the digest leaves out the engine version.
- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`: the postconditions, error flow 6a, and step 7, which prints the screenshots written, kept and failed.

What to write, one `Test<Subject>` class per file:
- `TestSpecScreenshotErrors`: the bases, `EXIT_CODE`, and the sorted `__all__`.
- `TestScreenshotFile`:
  - `staging` is a hidden sibling ending in `.staging.png`;
  - `publish` moves the staging file into place, creates missing folders and returns True;
  - when the final file already holds the same bytes, `publish` returns False, leaves the file untouched (same `st_mtime_ns`) and removes the staging file;
  - an unwritable target raises `SESpecScreenshotUnwritable` and leaves no staging file. Make it unwritable by placing a file where a folder is needed, so the test works on every system;
  - `discard` accepts a missing file.
- `TestScreenshotManifestFile`:
  - `path(folder)` ends in `gui-manifest.json`;
  - `read` of a missing file gives an empty manifest;
  - `read` of bad JSON or of an invalid manifest raises `SESpecScreenshotManifestUnreadable`;
  - `render` is stable: sorted kebab-case keys, entries sorted by path, a final newline, the same text twice;
  - `write` writes whole and returns True, and returns False with the file untouched when the text is unchanged;
  - an unwritable folder raises `SESpecScreenshotUnwritable` and leaves the old file unchanged.
- `TestScreenshotSources`:
  - `digest` is `sha256:` and 64 hex digits;
  - it is the same for the same inputs;
  - it changes when the mock-up's bytes, the device size, scale or mobile flag, the theme, or the capture clock, locale or time zone change;
  - it does not change with `timeout_s`;
  - a missing mock-up raises `SESpecScreenshotMockupMissing`.
- `TestScreenshotReport`:
  - the text lists each result and each problem, then the summary line `Screenshots: <n> written, <n> kept, <n> not captured, <n> failed.`;
  - the JSON is one document with the keys of the interface.
  - Use the stand-in console of `tests/module/spec/mockup/report/test_report.py`.

Rules: follow AGENT.md, "Tests". Use real files in `tmp_path` and no mocks.

Interface (the tests and the code meet on it): New package hscaffold.module.spec.screenshot, its helpers. It uses:
- ScreenshotManifest(version: int = 1, entries: List[ScreenshotEntry] = []) with entry(path) and with_entries(entries), from hscaffold.model.module.spec.screenshot.manifest.manifest;
- ScreenshotEntry(path, screen, state, persona: Optional[str] = None, device, theme, sources, width_px: int, height_px: int, digest, browser, system), from hscaffold.model.module.spec.screenshot.manifest.entry.entry;
- ScreenshotResult(path, screen, state, persona: Optional[str] = None, device, theme, outcome: ScreenshotOutcome, message: Optional[str] = None), from hscaffold.model.module.spec.screenshot.result.result;
- ScreenshotOutcome (FAILED "failed", KEPT "kept", NOT_CAPTURED "not-captured", WRITTEN "written") and ScreenshotReportFormat (JSON "json", TEXT "text"), from hscaffold.model.module.spec.screenshot.enums;
- DeviceConfig from hscaffold.model.core.config.interface.device.config;
- CaptureConfig(clock: str = "2026-01-15T09:00:00Z", locale: str = "en", timezone: str = "UTC", timeout_s: int = 30) from hscaffold.model.core.config.interface.capture.config;
- TerminalConsole from hscaffold.core.terminal.output.console.console.

1. hscaffold.module.spec.screenshot.exception (re-exports, sorted __all__), defined in spec_screenshot_errors.py. Each error is built as Exc(cause: str, action: str):
   class SESpecScreenshotError(SESpecError)   (SESpecError from hscaffold.module.spec.exception), EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
   class SESpecScreenshotManifestUnreadable(SESpecScreenshotError), EXIT_CODE = ExitCode.FAILURE
   class SESpecScreenshotMockupMissing(SESpecScreenshotError), EXIT_CODE = ExitCode.FAILURE
   class SESpecScreenshotUnwritable(SESpecScreenshotError), EXIT_CODE = ExitCode.FAILURE
2. hscaffold.module.spec.screenshot.file.file: class ScreenshotFile, a PNG written whole or not at all
   STAGING_SUFFIX: ClassVar[str] = ".staging.png"
   def __init__(self, logger: Optional[Logger] = None) -> None
   def staging(self, path: Path) -> Path   (path.parent / ("." + path.stem + STAGING_SUFFIX))
   def publish(self, staging: Path, path: Path) -> bool   (creates the parent folders; when `path` already holds the same bytes, removes `staging` and returns False; else moves `staging` onto `path` with os.replace and returns True; on OSError, removes `staging` and raises SESpecScreenshotUnwritable)
   def discard(self, path: Path) -> None   (removes the file; a missing file is fine)
3. hscaffold.module.spec.screenshot.manifest.manifest: class ScreenshotManifestFile, which reads and writes gui-manifest.json
   NAME: ClassVar[str] = "gui-manifest.json"
   def __init__(self, logger: Optional[Logger] = None) -> None
   def path(self, folder: Path) -> Path   (folder / NAME)
   def read(self, path: Path) -> ScreenshotManifest   (a missing file gives ScreenshotManifest(); unreadable or invalid JSON raises SESpecScreenshotManifestUnreadable)
   def render(self, manifest: ScreenshotManifest) -> str   (json.dumps of model_dump(mode="json", by_alias=True), sort_keys=True, indent=2, entries sorted by path, ending in "\n"; no date and no host)
   def write(self, path: Path, manifest: ScreenshotManifest) -> bool   (returns False and writes nothing when the file already holds the rendered text; else writes it whole through a staging file and os.replace, and returns True; raises SESpecScreenshotUnwritable, the old file unchanged)
4. hscaffold.module.spec.screenshot.source.source: class ScreenshotSources
   def __init__(self, logger: Optional[Logger] = None) -> None
   def digest(self, mockup: Path, device: DeviceConfig, theme: str, capture: CaptureConfig) -> str   ("sha256:" and the hex SHA-256 of the mock-up's bytes, the device's name, width_px, height_px, scale_factor and mobile, the theme, and capture.clock, capture.locale and capture.timezone; never timeout_s, the engine version, a date or the machine; raises SESpecScreenshotMockupMissing when `mockup` is not a file)
5. hscaffold.module.spec.screenshot.report.report: class ScreenshotReport
   def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
   def write_screenshots(self, results: Sequence[ScreenshotResult], problems: Sequence[str], report_format: ScreenshotReportFormat) -> None
     - TEXT: one line per result, "&lt;outcome value> &lt;path>", then ": &lt;message>" when there is one; one line per problem; then "Screenshots: &lt;n> written, &lt;n> kept, &lt;n> not captured, &lt;n> failed."
     - JSON: one document {"screenshots": [result.model_dump(mode="json", by_alias=True), ...], "problems": [...], "written": n, "kept": n, "not-captured": n, "failed": n}, sort_keys=True, indent=2

### <a id="k06"></a>K06: Tests: SpecScreenshots flow, the acceptance criteria

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/screenshot/conftest.py`
- `tests/module/spec/screenshot/helpers.py`
- `tests/module/spec/screenshot/test_screenshot.py`

**Done when:** `uv run pytest tests/module/spec/screenshot/test_screenshot.py -n 2` collects the tests and they fail only because `hscaffold.module.spec.screenshot.screenshot` does not exist yet. `uv run ruff check` and `uv run ruff format --check` pass on the three files.

**Brief:**

Write the end-to-end tests of the flow `SpecScreenshots`, which carries the acceptance criteria of T3.11.

Specifications:
- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`: the main, alternative and error flows.
- BR-F10-01 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md`.
- BR-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md`.
- BR-F10-06 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md`.
- E-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md`: the file name.
- REQ-T12-03 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md`.
- REQ-T12-04 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md`.
- REQ-T12-05 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md`.
- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`.

Set up the project as `tests/module/spec/mockup/conftest.py` and `tests/module/spec/mockup/helpers.py` do; import their helpers by full path where they fit. Put the rest in `tests/module/spec/screenshot/helpers.py` and `conftest.py`:
- a real project in `tmp_path` with `harness.yaml`, `modules.specs` true;
- a `gui` with one web interface, the devices `mobile` (`mobile: true`, 390x844) and `desktop` (800x600), the themes `light` and `dark`, and `gui.states` `[normal, empty, error]`;
- two screen pages with those three states;
- the 12 mock-up HTML files at the paths `SpecMockups.targets` gives. Each page styles `prefers-color-scheme: dark` and holds only fictional data;
- a `chromium` fixture that skips when Playwright or its Chromium is missing, as `tests/module/spec/mockup/browser/conftest.py` does.

In `TestSpecScreenshots` (`test_screenshot.py`), one test per criterion of `docs/tickets/T3.11/TICKET.md`:
1. 24 PNG files exist, at `<folder>/<owner>/<stem>-<state>-<device>-<theme>.png`, and the manifest holds 24 entries. The result is `SUCCESS`.
2. A second run changes no file: the same bytes and the same `st_mtime_ns` for the PNG files and `gui-manifest.json`. Every result is `kept`.
3. Changing one mock-up redraws only its 2 screenshots, one per theme: 2 `written`, 22 `kept`.
4. The mobile PNG is 390 pixels wide.
5. The dark PNG differs from the light one and its first pixel is dark. Decode it with `zlib`.
7. An interface `kind: desktop`, `engine: native` gives `not-captured` results, no PNG, and `SUCCESS`.
8. With no `gui` interface: the off message is printed, nothing is written, and the result is `SUCCESS`.
9. A `browser_path` that does not exist raises `SECaptureUnavailableError`, whose `EXIT_CODE` is `USAGE`. No Chromium is needed for this one.
10. A mock-up showing a real-looking email address gives a `failed` result for its screenshots, no PNG of it, and `FAILURE`.

Also cover:
- `--device` and `--theme` filters keep only those screenshots;
- `force` redraws every one;
- a missing mock-up file is a problem that names the state, the others are still taken, and the result is `FAILURE`;
- `gui.screenshots.folder` is honoured.

Criterion 6, the three systems, is covered by CI running these tests on Windows, macOS and Linux. Use `pathlib` and nothing specific to one system.

Rules:
- Follow AGENT.md, "Tests".
- No async test: coroutines run through `asyncio.run`.
- One test class in the file.
- No mocks.

Interface (the tests and the code meet on it): hscaffold.module.spec.screenshot.screenshot: class SpecScreenshots(SpecFlow), which takes the screenshot of every mock-up (UC-F10-04)   (SpecFlow from hscaffold.module.spec.flow)
   COMMAND: ClassVar[str] = "hscaffold spec gui screenshots"
   DEFAULT_SCREENSHOTS: ClassVar[str] = "04-ux/screenshots"
   OFF_MESSAGE: ClassVar[str] = "Screenshots: off, no graphical interface is declared in harness.yaml."
   NATIVE_MESSAGE: ClassVar[str] = "not captured: native toolkit, see Q13"
   def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, screen: Optional[str] = None, device: Optional[str] = None, theme: Optional[str] = None, force: bool = False, report_format: ScreenshotReportFormat = ScreenshotReportFormat.TEXT, browser_path: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
   def screenshots_folder(self, config: HarnessConfig) -> str   (gui.screenshots.folder when set, else f"{self.folder}/{DEFAULT_SCREENSHOTS}")
   def capture_config(self, config: HarnessConfig) -> CaptureConfig   (gui.capture when set, else CaptureConfig.model_validate({}))
   def screenshot_targets(self, config: HarnessConfig, states: Sequence[ScreenState]) -> Tuple[List[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], List[str]]
     - starts from SpecMockups(roots, engine_version, folder, screen=self.screen).targets(config, states) (hscaffold.module.spec.mockup.mockup) and keeps its problems
     - keeps a mock-up only when its device passes --device; takes each theme of its interface that passes --theme
     - path f"{screenshots_folder}/{state.owner}/{persona.lower() + '/' if persona else ''}{Path(state.page).stem}-{state.state}-{device}-{theme}.png"; origin CaptureOrigin.MOCK_UP; mockup = the mock-up's path; sources = ScreenshotSources().digest(root / mockup.path, device, theme, capture_config(config))
     - a mock-up whose file is missing adds the problem f"{state.page}:{state.line}: The mock-up {mockup.path} of {screen} {state} is missing." and gives no target
   def screenshots(self) -> ExitCode
     - gui absent or not declared: writes OFF_MESSAGE to the console, writes no file, returns ExitCode.SUCCESS
     - checks the browser first: asyncio.run(BrowserCaptureFactory([], browser_path).create().execute()); an SECaptureUnavailableError propagates (EXIT_CODE USAGE, exit 2)
     - reads the states with ScreenStateReader(root, folder).states(gui.states) and the manifest with ScreenshotManifestFile at &lt;screenshots folder>/gui-manifest.json
     - each target: KEPT when not force, its PNG exists and manifest.entry(path).sources equals its sources. NOT_CAPTURED, with NATIVE_MESSAGE, no file and no failure, when its interface is kind desktop with engine None or NATIVE, or when BrowserCapture.capabilities().fits(kind, engine, MOCK_UP) is False; the engine is `browser` for web and mobile with no engine. Every other target becomes a CaptureRequest (clock, locale, timezone and timeout_s from capture_config; output = ScreenshotFile().staging(final path)), all captured by one BrowserCaptureFactory(requests, browser_path, os.cpu_count() or 1).create().execute()
     - a CaptureResult is published with ScreenshotFile().publish(staging, final): WRITTEN when it returns True, KEPT when it returns False; its manifest entry is set from the result (width_px, height_px, digest, browser, system, sources). An SECaptureError outcome is FAILED with its cause as message, and its staging file is discarded
     - writes the manifest once at the end with ScreenshotManifestFile().write (nothing changes when nothing did)
     - ScreenshotReport(console).write_screenshots(results, problems, report_format)
     - returns ExitCode.FAILURE when a result is FAILED or a mock-up is missing, else ExitCode.SUCCESS
     - Raises: SELifecycleConfigRefused, SESpecModuleOff, SESpecFolderInvalid, SECaptureUnavailableError, SESpecScreenshotManifestUnreadable, SESpecScreenshotUnwritable (manifest)
Uses:
- ScreenshotOutcome and ScreenshotReportFormat (hscaffold.model.module.spec.screenshot.enums);
- Screenshot (hscaffold.model.module.spec.screenshot.screenshot);
- ScreenshotFile, ScreenshotManifestFile, ScreenshotSources and ScreenshotReport (hscaffold.module.spec.screenshot.file.file, .manifest.manifest, .source.source, .report.report);
- BrowserCapture and BrowserCaptureFactory (hscaffold.module.spec.capture.browser.browser and .browser.factory.factory);
- SECaptureUnavailableError (hscaffold.module.spec.capture.exception);
- CaptureConfig (hscaffold.model.core.config.interface.capture.config);
- InterfaceEngine (hscaffold.model.core.config.interface.enums).

### <a id="k07"></a>K07: Tests: the hscaffold spec gui screenshots command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/command/spec/screenshot/test_command.py`

**Done when:** `uv run pytest tests/command/spec/screenshot -n 2` collects the tests and they fail only because `hscaffold.command.spec.screenshots` and the `screenshots` sub-command do not exist yet. `uv run ruff check` and `uv run ruff format --check` pass on the file.

**Brief:**

Write the tests of the command `hscaffold spec gui screenshots`.

Specifications:
- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`: the trigger, "Commands and configuration", and error flow 4b.
- BR-F10-01 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md`.
- `docs/specs/03-technical/repository-layout.md`: a command class holds no logic and calls a module.

Mirror `tests/command/spec/mockup/test_command.py`: `CliRunner` on `HscaffoldCommand`, a `harness.yaml` written in `tmp_path`, and the same environment. Read `src/hscaffold/command/hscaffold.py` but do not change it.

In one class, `TestSpecScreenshotsCommand`:
- `hscaffold spec gui --help` lists `screenshots` beside `mockups`;
- `hscaffold spec gui screenshots --help` lists `--screen`, `--device`, `--theme`, `--force`, `--format` and `--folder`;
- with no `gui` interface it prints the off message and exits 0 (criterion 8);
- the options reach `SpecScreenshots`: patch `SpecScreenshots.screenshots` with `monkeypatch` to record `self.screen`, `self.device`, `self.theme`, `self.force` and `self.report_format`, and return `ExitCode.SUCCESS`, as the mock-up command test does;
- when `SpecScreenshots.screenshots` raises `SECaptureUnavailableError(BrowserCapture.UNAVAILABLE_CAUSE, BrowserCapture.UNAVAILABLE_ACTION)`, the command exits 2 and prints the cause, which names the browser, and the install action (criterion 9);
- `ExitCode.FAILURE` gives exit 1;
- `--format` refuses a value other than `text` or `json` with exit 2.

Rules: follow AGENT.md, "Tests". Patch with `monkeypatch` only, never `unittest.mock`.

Interface (the tests and the code meet on it): hscaffold.command.spec.screenshots: class SpecScreenshotsCommand(LifecycleCommand), the command class of `hscaffold spec gui screenshots`; it holds no logic and calls SpecScreenshots   (LifecycleCommand from hscaffold.command.lifecycle.lifecycle, PackageVersion from hscaffold.core.terminal.version.version)
   NAME: ClassVar[str] = "screenshots"
   HELP: ClassVar[str] = "Take the screenshot of every mock-up at each device and theme."
   SCREEN_HELP: ClassVar[str]
   DEVICE_HELP: ClassVar[str]
   THEME_HELP: ClassVar[str]
   FORCE_HELP: ClassVar[str]
   FORMAT_HELP: ClassVar[str]
   FOLDER_HELP: ClassVar[str]
   def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None
   def callback(self) -> Callable[..., None]   (returns self.screenshots)
   def register(self, app: typer.Typer) -> None   (app is the `gui` group: app.command(name=self.NAME, help=self.HELP)(self.screenshots))
   def screenshots(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option("--screen", help=SpecScreenshotsCommand.SCREEN_HELP)] = None, device: Annotated[Optional[str], typer.Option("--device", help=SpecScreenshotsCommand.DEVICE_HELP)] = None, theme: Annotated[Optional[str], typer.Option("--theme", help=SpecScreenshotsCommand.THEME_HELP)] = None, force: Annotated[bool, typer.Option("--force", help=SpecScreenshotsCommand.FORCE_HELP)] = False, report_format: Annotated[ScreenshotReportFormat, typer.Option("--format", help=SpecScreenshotsCommand.FORMAT_HELP)] = ScreenshotReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option("--folder", help=SpecScreenshotsCommand.FOLDER_HELP)] = None) -> None
     body: code = SpecScreenshots(self._roots(), self.version.read(), folder, screen, device, theme, force, report_format).screenshots(); self._leave(ctx, code)
     exit codes: 0 when every screenshot is written, kept or not captured, or the capability is off; 1 when one failed; 2 when there is no browser, harness.yaml cannot be used, or the usage is wrong
hscaffold.command.spec.mockups.SpecMockupsCommand.register(self, app: typer.Typer) -> None: unchanged signature; it also calls SpecScreenshotsCommand(version=self.version).register(group) on the `gui` group, so `hscaffold spec gui screenshots` runs.
Uses SpecScreenshots (hscaffold.module.spec.screenshot.screenshot), ScreenshotReportFormat (hscaffold.model.module.spec.screenshot.enums), and BrowserCapture.UNAVAILABLE_CAUSE / UNAVAILABLE_ACTION with SECaptureUnavailableError (hscaffold.module.spec.capture.browser.browser, hscaffold.module.spec.capture.exception).

### <a id="k08"></a>K08: Implement gui.capture and the interface engine key

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K09](#k09), [K15](#k15), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/interface/enums.py`
- `src/hscaffold/model/core/config/interface/config.py`
- `src/hscaffold/model/core/config/interface/exception/__init__.py`
- `src/hscaffold/model/core/config/interface/exception/interface_config_exceptions.py`
- `src/hscaffold/model/core/config/interface/capture/__init__.py`
- `src/hscaffold/model/core/config/interface/capture/config.py`
- `src/hscaffold/model/core/config/interface/capture/exception/__init__.py`
- `src/hscaffold/model/core/config/interface/capture/exception/capture_config_exceptions.py`
- `src/hscaffold/model/core/config/interface/gui/config.py`
- `tests/model/core/config/harness/config/test_config.py`

**Done when:** `uv run pytest tests/model/core/config -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/core/config/interface` and `uv run mypy src/hscaffold/model/core/config/interface` print no error.

**Brief:**

Add the `harness.yaml` keys `gui.capture` and `gui.interfaces[].engine` to the config models, exactly as the interface pins them, so that K01's tests pass.

Specifications:
- E-F10-01 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md`: the `gui.capture.*` keys and their defaults.
- REQ-T12-04 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md`: `engine`, Proposed.
- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`.
- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`.

What to do:
- Write `CaptureConfig` the way `DeviceConfig` (`interface/device/config.py`) and `PictureConfig` are written: a `HarnessSection`, kebab-case keys by alias, `Field(description=...)`, `validate_<field>` in `mode="before"`, and messages as `Invalid gui.capture.<key>: {value!r}.` plus an action.
- Keep the enums of `enums.py` sorted by name.
- Keep the exception file with its base first and the rest in name order, re-exported by a sorted `__all__`.

Rules:
- AGENT.md: models never log, no `@classmethod`, Google docstrings with `Attributes:` listing the constants, British English.
- Do not change `src/hscaffold/model/core/config/harness/config/config.py`: `GuiConfig` is all this task needs.
- In `tests/model/core/config/harness/config/test_config.py` (plan change approved by the person, now that T6.08 is merged), `test_the_gui_capture_and_adopt_keys_are_unknown_for_now` keeps only `adopt` as the unknown key, and a new test checks that `gui.capture` is accepted.

Interface (the tests and the code meet on it): Extends hscaffold.model.core.config.interface and adds hscaffold.model.core.config.interface.capture. Every exception is built as Exc(cause: str, action: str), like every SEInvalidModelException.

1. hscaffold.model.core.config.interface.enums: add, before InterfaceKind (sorted by name):
   @unique class InterfaceEngine(StrEnum): BROWSER = "browser"; ELECTRON = "electron"; NATIVE = "native"; TAURI = "tauri"
2. hscaffold.model.core.config.interface.config.InterfaceConfig(HarnessSection): new field
   engine: Optional[InterfaceEngine] = Field(default=None, description="The engine that shows its screens.")   (key `engine`)
   validator validate_engine(cls, value: JsonValue) -> JsonValue, mode="before": None stays None; a member, or a stripped string equal to a member's value, is accepted; anything else raises SEInterfaceConfigInvalidEngine.
3. hscaffold.model.core.config.interface.exception: new class SEInterfaceConfigInvalidEngine(SEInvalidInterfaceConfigException), in interface_config_exceptions.py in name order, re-exported in the sorted __all__.
4. hscaffold.model.core.config.interface.capture.config: class CaptureConfig(HarnessSection), the `gui.capture` section
   SECTION: ClassVar[str] = "gui.capture"
   CLOCK_PATTERN: ClassVar[str] = r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"
   LOCALE_PATTERN: ClassVar[str] = r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$"
   TIMEZONE_PATTERN: ClassVar[str] = r"^[A-Za-z][A-Za-z0-9_+-]*(/[A-Za-z0-9_+-]+)*$"
   TIMEOUT_S_MIN: ClassVar[int] = 1
   clock: str = "2026-01-15T09:00:00Z"   (key `clock`)
   locale: str = "en"   (key `locale`)
   timezone: str = "UTC"   (key `timezone`)
   timeout_s: int = 30   (key `timeout-s`)
   validators validate_clock, validate_locale, validate_timezone, validate_timeout_s (mode="before", (cls, value: JsonValue) -> JsonValue): None becomes the default; a string is stripped and must match its pattern; timeout_s is an int, never a bool, at least TIMEOUT_S_MIN. Each raises its own exception below.
5. hscaffold.model.core.config.interface.capture.exception (re-exports, sorted __all__), defined in capture_config_exceptions.py:
   SEInvalidCaptureConfigException(SEInvalidModelException) first, then SECaptureConfigInvalidClock, SECaptureConfigInvalidLocale, SECaptureConfigInvalidTimeoutS, SECaptureConfigInvalidTimezone, each a subclass of SEInvalidCaptureConfigException.
6. hscaffold.model.core.config.interface.gui.config.GuiConfig(HarnessSection): new field
   capture: Optional[CaptureConfig] = Field(default=None, description="The capture settings, absent unless written.")   (key `capture` under `gui`; a mapping is validated as CaptureConfig, an unknown key in it is refused like any HarnessSection)

### <a id="k09"></a>K09: Implement the capture models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K08](#k08) | [K10](#k10), [K11](#k11), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/capture/__init__.py`
- `src/hscaffold/model/module/spec/capture/enums.py`
- `src/hscaffold/model/module/spec/capture/capability/__init__.py`
- `src/hscaffold/model/module/spec/capture/capability/capability.py`
- `src/hscaffold/model/module/spec/capture/capability/exception/__init__.py`
- `src/hscaffold/model/module/spec/capture/capability/exception/capture_capabilities_exceptions.py`
- `src/hscaffold/model/module/spec/capture/request/__init__.py`
- `src/hscaffold/model/module/spec/capture/request/request.py`
- `src/hscaffold/model/module/spec/capture/request/exception/__init__.py`
- `src/hscaffold/model/module/spec/capture/request/exception/capture_request_exceptions.py`
- `src/hscaffold/model/module/spec/capture/result/__init__.py`
- `src/hscaffold/model/module/spec/capture/result/result.py`
- `src/hscaffold/model/module/spec/capture/result/exception/__init__.py`
- `src/hscaffold/model/module/spec/capture/result/exception/capture_result_exceptions.py`

**Done when:** `uv run pytest tests/model/module/spec/capture -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/module/spec/capture` and `uv run mypy src/hscaffold/model/module/spec/capture` print no error.

**Brief:**

Create the models of the data the capture interface exchanges, exactly as the interface pins them, so that K02's tests pass.

Specifications:
- I-T12-01 `docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md`: "Data exchanged" and "Versioning".
- E-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md`.
- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`.

What to do: write them like the models of `src/hscaffold/model/module/spec/mockup/`:
- one class per file, its exceptions in `<model>_exceptions.py` with the base first, then sorted, re-exported by a sorted `__all__`;
- `Field(description=...)` and `validate_<field>` in `mode="before"` on every field;
- messages as `Invalid <field>: {value!r}.` and then the action, one sentence per line, with `# noqa: E501` on the first;
- the enums of the folder in `enums.py`, sorted, `@unique`, their members under `Attributes:`.

Rules: AGENT.md "Pydantic models" and "Models (D37)". Models import only `hscaffold.model` and `hscaffold.core.exception`, never log, and use no `@classmethod`.

Interface (the tests and the code meet on it): New package hscaffold.model.module.spec.capture. The rules of every model below:
- model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), populate_by_name=True);
- every field has a Field(description=...) and a validate_&lt;field>(cls, value: JsonValue) -> JsonValue validator, mode="before", that raises the field's own exception, built as Exc(cause: str, action: str);
- strings are stripped and an empty one is refused; a bool is refused where a number is expected; None becomes the default when the field has one.
Imports: InterfaceKind and InterfaceEngine from hscaffold.model.core.config.interface.enums, DeviceConfig from hscaffold.model.core.config.interface.device.config.

1. hscaffold.model.module.spec.capture.enums:
   @unique class CaptureFeature(StrEnum): FULL_PAGE = "full-page"; GESTURES = "gestures"
   @unique class CaptureOrigin(StrEnum): APPLICATION = "application"; MOCK_UP = "mock-up"
2. hscaffold.model.module.spec.capture.capability.capability: class CaptureCapabilities(BaseModel)
   VERSION_MAJOR_MIN: ClassVar[int] = 1
   VERSION_MINOR_MIN: ClassVar[int] = 0
   version_major: int
   version_minor: int
   kinds: List[InterfaceKind]   (non-empty, no repeat)
   engines: List[InterfaceEngine]   (non-empty, no repeat)
   origins: List[CaptureOrigin]   (non-empty, no repeat)
   features: List[CaptureFeature] = []   (no repeat, None -> [])
   def fits(self, kind: InterfaceKind, engine: InterfaceEngine, origin: CaptureOrigin) -> bool   (True when the kind, the engine and the origin are all listed)
   hscaffold.model.module.spec.capture.capability.exception (sorted __all__), defined in capture_capabilities_exceptions.py: SEInvalidCaptureCapabilitiesException(SEInvalidModelException), then SECaptureCapabilitiesInvalidEngines, SECaptureCapabilitiesInvalidFeatures, SECaptureCapabilitiesInvalidKinds, SECaptureCapabilitiesInvalidOrigins, SECaptureCapabilitiesInvalidVersionMajor, SECaptureCapabilitiesInvalidVersionMinor (subclasses of the first).
3. hscaffold.model.module.spec.capture.request.request: class CaptureRequest(BaseModel)
   TIMEOUT_S_MIN: ClassVar[int] = 1
   interface: str
   kind: InterfaceKind
   engine: InterfaceEngine
   origin: CaptureOrigin
   target: str   (the mock-up file to open)
   screen: str
   state: str
   device: DeviceConfig   (a DeviceConfig or a mapping)
   theme: str
   locale: str
   timezone: str
   clock: str
   output: str   (the PNG file to write)
   timeout_s: int   (an int, not a bool, at least TIMEOUT_S_MIN)
   hscaffold.model.module.spec.capture.request.exception (sorted __all__), defined in capture_request_exceptions.py: SEInvalidCaptureRequestException(SEInvalidModelException), then SECaptureRequestInvalidClock, SECaptureRequestInvalidDevice, SECaptureRequestInvalidEngine, SECaptureRequestInvalidInterface, SECaptureRequestInvalidKind, SECaptureRequestInvalidLocale, SECaptureRequestInvalidOrigin, SECaptureRequestInvalidOutput, SECaptureRequestInvalidScreen, SECaptureRequestInvalidState, SECaptureRequestInvalidTarget, SECaptureRequestInvalidTheme, SECaptureRequestInvalidTimeoutS, SECaptureRequestInvalidTimezone.
4. hscaffold.model.module.spec.capture.result.result: class CaptureResult(BaseModel)
   WIDTH_PX_MIN: ClassVar[int] = 1
   HEIGHT_PX_MIN: ClassVar[int] = 1
   DURATION_MS_MIN: ClassVar[int] = 0
   DIGEST_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
   output: str
   width_px: int
   height_px: int
   digest: str
   browser: str   (the browser's name and version)
   system: str   (the operating system, such as linux)
   duration_ms: int
   blocked_requests: List[str] = []
   warnings: List[str] = []
   hscaffold.model.module.spec.capture.result.exception (sorted __all__), defined in capture_result_exceptions.py: SEInvalidCaptureResultException(SEInvalidModelException), then SECaptureResultInvalidBlockedRequests, SECaptureResultInvalidBrowser, SECaptureResultInvalidDigest, SECaptureResultInvalidDurationMs, SECaptureResultInvalidHeightPx, SECaptureResultInvalidOutput, SECaptureResultInvalidSystem, SECaptureResultInvalidWarnings, SECaptureResultInvalidWidthPx.

### <a id="k15"></a>K15: README of model/core/config: the gui.capture and engine keys

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K08](#k08) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` prints nothing.

**Brief:**

Update `src/hscaffold/model/core/config/README.md` for the config models K08 changed:
- the new `InterfaceEngine` enum and the `engine` key of `gui.interfaces[]`, with its four values;
- the new section `gui.capture` (`CaptureConfig`): `clock`, `locale`, `timezone`, `timeout-s`, their defaults and their exceptions;
- the new `capture` field of `GuiConfig`.

Add them to the tables, the tree and the Mermaid diagram where the README lists the `interface` models, and to the prose on how `gui` is validated.

Specifications:
- E-F10-01 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md`.
- REQ-T12-04 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md`: `engine`, Proposed.
- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`.
- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`.

Rules:
- TKT-29 and the `readme` skill (`.claude/skills/readme/`): keep the shape of the root README.
- Every link is relative and works.
- British English, no em dash.
- Draw no graph and do not touch `.graphify/`.

This file is held by open ticket T6.08: T3.11 starts only once T6.08 is done.

### <a id="k10"></a>K10: Implement the screenshot models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K09](#k09) | [K12](#k12), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/screenshot/__init__.py`
- `src/hscaffold/model/module/spec/screenshot/enums.py`
- `src/hscaffold/model/module/spec/screenshot/screenshot.py`
- `src/hscaffold/model/module/spec/screenshot/exception/__init__.py`
- `src/hscaffold/model/module/spec/screenshot/exception/screenshot_exceptions.py`
- `src/hscaffold/model/module/spec/screenshot/manifest/__init__.py`
- `src/hscaffold/model/module/spec/screenshot/manifest/manifest.py`
- `src/hscaffold/model/module/spec/screenshot/manifest/exception/__init__.py`
- `src/hscaffold/model/module/spec/screenshot/manifest/exception/screenshot_manifest_exceptions.py`
- `src/hscaffold/model/module/spec/screenshot/manifest/entry/__init__.py`
- `src/hscaffold/model/module/spec/screenshot/manifest/entry/entry.py`
- `src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/__init__.py`
- `src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/screenshot_entry_exceptions.py`
- `src/hscaffold/model/module/spec/screenshot/result/__init__.py`
- `src/hscaffold/model/module/spec/screenshot/result/result.py`
- `src/hscaffold/model/module/spec/screenshot/result/exception/__init__.py`
- `src/hscaffold/model/module/spec/screenshot/result/exception/screenshot_result_exceptions.py`

**Done when:** `uv run pytest tests/model/module/spec/screenshot -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/module/spec/screenshot` and `uv run mypy src/hscaffold/model/module/spec/screenshot` print no error.

**Brief:**

Create the screenshot models, exactly as the interface pins them, so that K03's tests pass.

Specifications:
- E-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md`: the fields and the manifest `gui-manifest.json`.
- BR-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md`.
- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`, criterion 7.
- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`.

What to do:
- Write them like `src/hscaffold/model/module/spec/mockup/` (`Mockup`, `MockupResult` and their exception files).
- `ScreenshotManifest.with_entries` returns a new frozen model built with `model_validate`.

Rules: AGENT.md "Pydantic models", "Exceptions", "Models (D37)". Models never log and import only `hscaffold.model` and `hscaffold.core.exception`.

Interface (the tests and the code meet on it): New package hscaffold.model.module.spec.screenshot. The rules of every model below:
- model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), populate_by_name=True);
- every field has a Field(description=...) and a validate_&lt;field>(cls, value: JsonValue) -> JsonValue validator, mode="before", that raises the field's own exception, built as Exc(cause: str, action: str);
- strings are stripped and an empty one is refused; a bool is refused for a number; None becomes the default when the field has one.
Imports CaptureOrigin from hscaffold.model.module.spec.capture.enums.

1. hscaffold.model.module.spec.screenshot.enums:
   @unique class ScreenshotOutcome(StrEnum): FAILED = "failed"; KEPT = "kept"; NOT_CAPTURED = "not-captured"; WRITTEN = "written"
   @unique class ScreenshotReportFormat(StrEnum): JSON = "json"; TEXT = "text"
2. hscaffold.model.module.spec.screenshot.screenshot: class Screenshot(BaseModel), one PNG to take (E-F10-04)
   SOURCES_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
   path: str   (relative to the project root, with / separators, ending in .png)
   origin: CaptureOrigin
   screen: str
   state: str
   persona: Optional[str] = None
   interface: str
   device: str
   theme: str
   mockup: str   (the mock-up file, relative to the project root)
   sources: str   (the digest of its sources)
   hscaffold.model.module.spec.screenshot.exception (sorted __all__), defined in screenshot_exceptions.py: SEInvalidScreenshotException(SEInvalidModelException), then SEScreenshotInvalidDevice, SEScreenshotInvalidInterface, SEScreenshotInvalidMockup, SEScreenshotInvalidOrigin, SEScreenshotInvalidPath, SEScreenshotInvalidPersona, SEScreenshotInvalidScreen, SEScreenshotInvalidSources, SEScreenshotInvalidState, SEScreenshotInvalidTheme.
3. hscaffold.model.module.spec.screenshot.manifest.entry.entry: class ScreenshotEntry(BaseModel), one row of gui-manifest.json
   SOURCES_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
   DIGEST_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
   WIDTH_PX_MIN: ClassVar[int] = 1
   HEIGHT_PX_MIN: ClassVar[int] = 1
   path: str
   screen: str
   state: str
   persona: Optional[str] = None
   device: str
   theme: str
   sources: str
   width_px: int
   height_px: int
   digest: str
   browser: str
   system: str
   hscaffold.model.module.spec.screenshot.manifest.entry.exception (sorted __all__), defined in screenshot_entry_exceptions.py: SEInvalidScreenshotEntryException(SEInvalidModelException), then SEScreenshotEntryInvalidBrowser, SEScreenshotEntryInvalidDevice, SEScreenshotEntryInvalidDigest, SEScreenshotEntryInvalidHeightPx, SEScreenshotEntryInvalidPath, SEScreenshotEntryInvalidPersona, SEScreenshotEntryInvalidScreen, SEScreenshotEntryInvalidSources, SEScreenshotEntryInvalidState, SEScreenshotEntryInvalidSystem, SEScreenshotEntryInvalidTheme, SEScreenshotEntryInvalidWidthPx.
4. hscaffold.model.module.spec.screenshot.manifest.manifest: class ScreenshotManifest(BaseModel), the whole gui-manifest.json
   VERSION_MIN: ClassVar[int] = 1
   version: int = 1
   entries: List[ScreenshotEntry] = []   (None -> []; each path once, else SEScreenshotManifestInvalidEntries; kept sorted by path)
   def entry(self, path: str) -> Optional[ScreenshotEntry]
   def with_entries(self, entries: Sequence[ScreenshotEntry]) -> ScreenshotManifest   (a new manifest: the given entries replace the ones with the same path, the rest are kept, sorted by path)
   hscaffold.model.module.spec.screenshot.manifest.exception (sorted __all__), defined in screenshot_manifest_exceptions.py: SEInvalidScreenshotManifestException(SEInvalidModelException), then SEScreenshotManifestInvalidEntries, SEScreenshotManifestInvalidVersion.
5. hscaffold.model.module.spec.screenshot.result.result: class ScreenshotResult(BaseModel)
   path: str
   screen: str
   state: str
   persona: Optional[str] = None
   device: str
   theme: str
   outcome: ScreenshotOutcome
   message: Optional[str] = None
   hscaffold.model.module.spec.screenshot.result.exception (sorted __all__), defined in screenshot_result_exceptions.py: SEInvalidScreenshotResultException(SEInvalidModelException), then SEScreenshotResultInvalidDevice, SEScreenshotResultInvalidMessage, SEScreenshotResultInvalidOutcome, SEScreenshotResultInvalidPath, SEScreenshotResultInvalidPersona, SEScreenshotResultInvalidScreen, SEScreenshotResultInvalidState, SEScreenshotResultInvalidTheme.

### <a id="k11"></a>K11: Implement the capture interface and BrowserCapture

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K09](#k09) | [K13](#k13), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/capture/__init__.py`
- `src/hscaffold/module/spec/capture/capture.py`
- `src/hscaffold/module/spec/capture/exception/__init__.py`
- `src/hscaffold/module/spec/capture/exception/capture_errors.py`
- `src/hscaffold/module/spec/capture/browser/__init__.py`
- `src/hscaffold/module/spec/capture/browser/browser.py`
- `src/hscaffold/module/spec/capture/browser/factory/__init__.py`
- `src/hscaffold/module/spec/capture/browser/factory/factory.py`

**Done when:** `uv run pytest tests/module/spec/capture -n 2` passes, the Chromium tests included when Playwright's Chromium is installed (`uv run playwright install chromium`). `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/spec/capture` and `uv run mypy src/hscaffold/module/spec/capture` print no error.

**Brief:**

Implement the capture interface I-T12-01 and its first implementation, a headless Chromium driven by Playwright, exactly as the interface pins them, so that K04's tests pass.

Specifications:
- I-T12-01 `docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md`.
- REQ-T12-01 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md`.
- REQ-T12-02 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md`.
- REQ-T12-03 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md`.
- REQ-T12-04 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md`.
- REQ-T12-05 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md`.
- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`.
- BR-F10-06 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md`.
- `docs/specs/03-technical/repository-layout.md`.

What to do:
- Build on `src/hscaffold/module/spec/mockup/browser/browser.py` (`MockupBrowser`) and its factory: the same launch, the same routing of local and remote requests, and the same safe `close`.
- For stable bytes:
  - launch Chromium with font hinting fixed (`--font-render-hinting=none`);
  - one new context per request;
  - `reduced_motion="reduce"`, `color_scheme` from the theme, and the locale and time zone of the request;
  - the clock fixed at `request.clock`, with Playwright's page clock or an init script;
  - an init script that seeds `Math.random`;
  - a style that turns off animations and transitions and hides the caret;
  - wait for `load` and `document.fonts.ready`;
  - `page.screenshot(path=output, type="png", scale="device", animations="disabled", caret="hide")`.
- Read the PNG size from its IHDR header with `struct`.
- Take the mobile user agent from Playwright's device descriptors rather than writing it by hand.
- Run the privacy check of BR-F10-06 on `await page.content()` before the screenshot, with `PrivacyScan` of `hscaffold.module.spec.mockup.privacy.privacy`. Real-looking personal data raises `SECaptureRefusedError`, and no file is written.
- Remove any partial output when `capture` fails.
- `Capture.run` keeps the order of the requests with `asyncio.Semaphore(limit)` and `asyncio.gather`.

Rules:
- AGENT.md "Lifecycle and factories": the runnable is built only by `BrowserCaptureFactory`; `close` never raises.
- Logging: a stored logger, never passed to `super().__init__`; lazy arguments; `ERROR` before each `raise`; never log page content or findings.
- Async methods come after the sync ones in each banner section.
- Messages follow the exception-and-log-messages skill.

Interface (the tests and the code meet on it): New package hscaffold.module.spec.capture (I-T12-01). It uses these models, with their fields:
- CaptureCapabilities(version_major: int, version_minor: int, kinds: List[InterfaceKind], engines: List[InterfaceEngine], origins: List[CaptureOrigin], features: List[CaptureFeature] = []) with fits(kind, engine, origin) -> bool, from hscaffold.model.module.spec.capture.capability.capability;
- CaptureRequest(interface: str, kind: InterfaceKind, engine: InterfaceEngine, origin: CaptureOrigin, target: str, screen: str, state: str, device: DeviceConfig, theme: str, locale: str, timezone: str, clock: str, output: str, timeout_s: int), from hscaffold.model.module.spec.capture.request.request;
- CaptureResult(output: str, width_px: int, height_px: int, digest: str, browser: str, system: str, duration_ms: int, blocked_requests: List[str] = [], warnings: List[str] = []), from hscaffold.model.module.spec.capture.result.result;
- CaptureOrigin and CaptureFeature from hscaffold.model.module.spec.capture.enums, InterfaceKind and InterfaceEngine from hscaffold.model.core.config.interface.enums, DeviceConfig from hscaffold.model.core.config.interface.device.config.

1. hscaffold.module.spec.capture.exception (re-exports, sorted __all__), defined in capture_errors.py. Each error is built as Exc(cause: str, action: str):
   class SECaptureError(SESpecError)   (SESpecError from hscaffold.module.spec.exception), EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
   class SECaptureRefusedError(SECaptureError), EXIT_CODE = ExitCode.USAGE
   class SECaptureStateNotReachedError(SECaptureError), EXIT_CODE = ExitCode.FAILURE
   class SECaptureTargetUnreachableError(SECaptureError), EXIT_CODE = ExitCode.FAILURE
   class SECaptureTimeoutError(SECaptureError), EXIT_CODE = ExitCode.FAILURE
   class SECaptureUnavailableError(SECaptureError), EXIT_CODE = ExitCode.USAGE
   class SECaptureUnsupportedInterfaceError(SECaptureError), EXIT_CODE = ExitCode.FAILURE
2. hscaffold.module.spec.capture.capture: class Capture(AsyncRunnable, ABC), the capture interface   (AsyncRunnable from hscaffold.core.runnable.asynchronous)
   VERSION_MAJOR: ClassVar[int] = 1
   VERSION_MINOR: ClassVar[int] = 0
   def __init__(self, requests: Sequence[CaptureRequest], limit: int = 1, logger: Optional[Logger] = None) -> None   (self.requests: List[CaptureRequest]; self.limit: int, at least 1; self.outcomes: List[Union[CaptureResult, SECaptureError]] = [])
   @abstractmethod def capabilities(self) -> CaptureCapabilities
   @abstractmethod async def capture(self, request: CaptureRequest) -> CaptureResult
   async def run(self) -> None   (captures every request, at most `limit` at once; appends to self.outcomes, in the order of the requests, the CaptureResult or the SECaptureError it raised; an SECaptureUnavailableError is not caught and propagates)
   initialize() and close() stay abstract, from AsyncRunnable.
3. hscaffold.module.spec.capture.browser.browser: class BrowserCapture(Capture), a headless Chromium driven by Playwright
   LOCAL_SCHEMES: ClassVar[Tuple[str, ...]] = ("file", "data", "about", "blob")
   UNAVAILABLE_CAUSE: ClassVar[str] = "No browser found for the capture: the headless Chromium of Playwright."
   UNAVAILABLE_ACTION: ClassVar[str] = "Install it with `playwright install chromium`, or run `hscaffold doctor`."
   def __init__(self, requests: Sequence[CaptureRequest], executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None
   def capabilities(self) -> CaptureCapabilities   (version_major 1, version_minor 0; kinds [desktop, mobile, web]; engines [browser, electron, tauri]; origins [mock-up]; features [])
   async def initialize(self) -> None   (raises SECaptureUnavailableError(UNAVAILABLE_CAUSE, UNAVAILABLE_ACTION) when `executable` is given and does not exist, or Chromium cannot launch)
   async def capture(self, request: CaptureRequest) -> CaptureResult
     - raises SECaptureUnsupportedInterfaceError when capabilities().fits(request.kind, request.engine, request.origin) is False, before opening anything
     - raises SECaptureUnavailableError when called before initialize
     - raises SECaptureTargetUnreachableError when request.target does not exist
     - raises SECaptureTimeoutError when the page does not settle within request.timeout_s
     - raises SECaptureRefusedError when PrivacyScan().scan(&lt;the page HTML>) (hscaffold.module.spec.mockup.privacy.privacy) finds real-looking personal data; no file is written
     - sets up one new context per request: viewport of the device's width_px x height_px, device_scale_factor = device.scale_factor, is_mobile and has_touch = device.mobile, a mobile user agent when device.mobile, color_scheme "dark" for the theme "dark", "light" for "light", "no-preference" for any other, reduced_motion "reduce", locale = request.locale, timezone_id = request.timezone, the page clock fixed at request.clock, Math.random seeded, CSS animations and transitions off, the caret hidden; every request whose scheme is not in LOCAL_SCHEMES is aborted and listed in blocked_requests
     - writes the PNG to request.output (scale "device", animations "disabled", caret "hide"); digest is "sha256:" and the hex SHA-256 of the file; width_px and height_px come from the PNG header; browser is "chromium &lt;version>"; system is platform.system().lower()
   async def close(self) -> None   (never raises; safe after a failed or partial initialize, and when called twice)
4. hscaffold.module.spec.capture.browser.factory.factory: class BrowserCaptureFactory(RunnableFactory[BrowserCapture])   (the RunnableFactory that MockupBrowserFactory subclasses)
   def __init__(self, requests: Sequence[CaptureRequest], executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None
   def create(self) -> BrowserCapture

### <a id="k12"></a>K12: Implement the screenshot file, manifest file, source digest and report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K08](#k08), [K10](#k10) | [K13](#k13), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/screenshot/__init__.py`
- `src/hscaffold/module/spec/screenshot/exception/__init__.py`
- `src/hscaffold/module/spec/screenshot/exception/spec_screenshot_errors.py`
- `src/hscaffold/module/spec/screenshot/file/__init__.py`
- `src/hscaffold/module/spec/screenshot/file/file.py`
- `src/hscaffold/module/spec/screenshot/manifest/__init__.py`
- `src/hscaffold/module/spec/screenshot/manifest/manifest.py`
- `src/hscaffold/module/spec/screenshot/source/__init__.py`
- `src/hscaffold/module/spec/screenshot/source/source.py`
- `src/hscaffold/module/spec/screenshot/report/__init__.py`
- `src/hscaffold/module/spec/screenshot/report/report.py`

**Done when:** `uv run pytest tests/module/spec/screenshot/exception tests/module/spec/screenshot/file tests/module/spec/screenshot/manifest tests/module/spec/screenshot/source tests/module/spec/screenshot/report -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/spec/screenshot` and `uv run mypy src/hscaffold/module/spec/screenshot` print no error.

**Brief:**

Implement the helpers of the screenshot module exactly as the interface pins them, so that K05's tests pass.

Specifications:
- BR-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md`.
- E-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md`.
- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`, criteria 7 and 8.
- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`: the postconditions, 6a, and step 7.

What to do:
- Model the code on `src/hscaffold/module/spec/mockup/file/file.py`, which writes whole or not at all, `src/hscaffold/module/spec/mockup/source/source.py`, for the digest, and `src/hscaffold/module/spec/mockup/report/report.py`.
- `ScreenshotManifestFile` is the one class that reads and writes `gui-manifest.json`.
- Make the digest input deterministic: hash the mock-up bytes, then a stable JSON (`sort_keys=True`) of the device, the theme and the capture fields.
- Open text files with `encoding="utf-8"`.

Rules:
- AGENT.md, "File shape": these names differ from the mock-up helpers' names on purpose, since classes that share a public method name share a base class.
- Logging, with `ERROR` before each `raise`.
- Messages; no `print`.
- Google docstrings in British English.

Interface (the tests and the code meet on it): New package hscaffold.module.spec.screenshot, its helpers. It uses:
- ScreenshotManifest(version: int = 1, entries: List[ScreenshotEntry] = []) with entry(path) and with_entries(entries), from hscaffold.model.module.spec.screenshot.manifest.manifest;
- ScreenshotEntry(path, screen, state, persona: Optional[str] = None, device, theme, sources, width_px: int, height_px: int, digest, browser, system), from hscaffold.model.module.spec.screenshot.manifest.entry.entry;
- ScreenshotResult(path, screen, state, persona: Optional[str] = None, device, theme, outcome: ScreenshotOutcome, message: Optional[str] = None), from hscaffold.model.module.spec.screenshot.result.result;
- ScreenshotOutcome (FAILED "failed", KEPT "kept", NOT_CAPTURED "not-captured", WRITTEN "written") and ScreenshotReportFormat (JSON "json", TEXT "text"), from hscaffold.model.module.spec.screenshot.enums;
- DeviceConfig from hscaffold.model.core.config.interface.device.config;
- CaptureConfig(clock: str = "2026-01-15T09:00:00Z", locale: str = "en", timezone: str = "UTC", timeout_s: int = 30) from hscaffold.model.core.config.interface.capture.config;
- TerminalConsole from hscaffold.core.terminal.output.console.console.

1. hscaffold.module.spec.screenshot.exception (re-exports, sorted __all__), defined in spec_screenshot_errors.py. Each error is built as Exc(cause: str, action: str):
   class SESpecScreenshotError(SESpecError)   (SESpecError from hscaffold.module.spec.exception), EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
   class SESpecScreenshotManifestUnreadable(SESpecScreenshotError), EXIT_CODE = ExitCode.FAILURE
   class SESpecScreenshotMockupMissing(SESpecScreenshotError), EXIT_CODE = ExitCode.FAILURE
   class SESpecScreenshotUnwritable(SESpecScreenshotError), EXIT_CODE = ExitCode.FAILURE
2. hscaffold.module.spec.screenshot.file.file: class ScreenshotFile, a PNG written whole or not at all
   STAGING_SUFFIX: ClassVar[str] = ".staging.png"
   def __init__(self, logger: Optional[Logger] = None) -> None
   def staging(self, path: Path) -> Path   (path.parent / ("." + path.stem + STAGING_SUFFIX))
   def publish(self, staging: Path, path: Path) -> bool   (creates the parent folders; when `path` already holds the same bytes, removes `staging` and returns False; else moves `staging` onto `path` with os.replace and returns True; on OSError, removes `staging` and raises SESpecScreenshotUnwritable)
   def discard(self, path: Path) -> None   (removes the file; a missing file is fine)
3. hscaffold.module.spec.screenshot.manifest.manifest: class ScreenshotManifestFile, which reads and writes gui-manifest.json
   NAME: ClassVar[str] = "gui-manifest.json"
   def __init__(self, logger: Optional[Logger] = None) -> None
   def path(self, folder: Path) -> Path   (folder / NAME)
   def read(self, path: Path) -> ScreenshotManifest   (a missing file gives ScreenshotManifest(); unreadable or invalid JSON raises SESpecScreenshotManifestUnreadable)
   def render(self, manifest: ScreenshotManifest) -> str   (json.dumps of model_dump(mode="json", by_alias=True), sort_keys=True, indent=2, entries sorted by path, ending in "\n"; no date and no host)
   def write(self, path: Path, manifest: ScreenshotManifest) -> bool   (returns False and writes nothing when the file already holds the rendered text; else writes it whole through a staging file and os.replace, and returns True; raises SESpecScreenshotUnwritable, the old file unchanged)
4. hscaffold.module.spec.screenshot.source.source: class ScreenshotSources
   def __init__(self, logger: Optional[Logger] = None) -> None
   def digest(self, mockup: Path, device: DeviceConfig, theme: str, capture: CaptureConfig) -> str   ("sha256:" and the hex SHA-256 of the mock-up's bytes, the device's name, width_px, height_px, scale_factor and mobile, the theme, and capture.clock, capture.locale and capture.timezone; never timeout_s, the engine version, a date or the machine; raises SESpecScreenshotMockupMissing when `mockup` is not a file)
5. hscaffold.module.spec.screenshot.report.report: class ScreenshotReport
   def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
   def write_screenshots(self, results: Sequence[ScreenshotResult], problems: Sequence[str], report_format: ScreenshotReportFormat) -> None
     - TEXT: one line per result, "&lt;outcome value> &lt;path>", then ": &lt;message>" when there is one; one line per problem; then "Screenshots: &lt;n> written, &lt;n> kept, &lt;n> not captured, &lt;n> failed."
     - JSON: one document {"screenshots": [result.model_dump(mode="json", by_alias=True), ...], "problems": [...], "written": n, "kept": n, "not-captured": n, "failed": n}, sort_keys=True, indent=2

### <a id="k16"></a>K16: README of model/module/spec: capture and screenshot models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K09](#k09), [K10](#k10) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` prints nothing.

**Brief:**

Update `src/hscaffold/model/module/spec/README.md` for the two new model packages:
- `capture/`: the enums `CaptureFeature` and `CaptureOrigin`, and `CaptureCapabilities` with `fits`, `CaptureRequest` and `CaptureResult`;
- `screenshot/`: the enums `ScreenshotOutcome` and `ScreenshotReportFormat`, and `Screenshot`, `ScreenshotManifest` with `entry` and `with_entries`, `ScreenshotEntry` and `ScreenshotResult`.

For each, give what it is, its fields, its exceptions file, and how the flow uses it. Show `gui-manifest.json` with a short JSON example of one entry, using kebab-case keys. Add them to the tree and the Mermaid diagram.

Specifications:
- I-T12-01 `docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md`.
- E-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md`.
- BR-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md`.
- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`.
- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`.

Rules:
- TKT-29 and the `readme` skill: the shape of the root README.
- Links are relative and working.
- British English, no em dash.
- No `.graphify/` change.

### <a id="k13"></a>K13: Implement the SpecScreenshots flow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K06](#k06), [K11](#k11), [K12](#k12) | [K14](#k14), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/screenshot/screenshot.py`

**Done when:** `uv run pytest tests/module/spec/screenshot -n 2` passes, the Chromium tests included when Playwright's Chromium is installed. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/spec/screenshot` and `uv run mypy src/hscaffold/module/spec/screenshot` print no error.

**Brief:**

Implement `SpecScreenshots` exactly as the interface pins it, so that K06's tests pass. It is the flow of UC-F10-04: list the mock-ups, devices and themes, skip the fresh screenshots, capture the rest through `BrowserCapture`, publish the PNG files whole, update `gui-manifest.json` and report.

Specifications:
- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`: the main flow, 1a, 3a, 4a, 2a, 2b, 4b, 4c, 5a, 5b, 6a, and the flowchart.
- BR-F10-01 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md`.
- BR-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md`.
- BR-F10-06 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md`.
- E-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md`.
- REQ-T12-04 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md`.
- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`.
- I-T12-01 `docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md`.

What to do:
- Model the flow on `SpecMockups` (`src/hscaffold/module/spec/mockup/mockup.py`): `_spec_config()`, `_normalised_folder`, the off message, the browser check first, `asyncio.run` on the runnable's `execute()`, and the results kept by index.
- Reuse `SpecMockups(...).targets(config, states)` for the mock-ups, so that their paths and filters are computed once.
- "Not captured" is no failure, as TICKET criterion 7 and UC-F10-04 4c say: the exit code stays 0.
- Leave every rule in the classes this flow calls: it only orchestrates.

Rules:
- AGENT.md: the logging levels, `ERROR` before a `raise`, lazy arguments, and never logging page content.
- `match`/`case` on `ScreenshotOutcome` where it branches.
- No module-level code.
- Docstrings with `Raises:`.

Interface (the tests and the code meet on it): hscaffold.module.spec.screenshot.screenshot: class SpecScreenshots(SpecFlow), which takes the screenshot of every mock-up (UC-F10-04)   (SpecFlow from hscaffold.module.spec.flow)
   COMMAND: ClassVar[str] = "hscaffold spec gui screenshots"
   DEFAULT_SCREENSHOTS: ClassVar[str] = "04-ux/screenshots"
   OFF_MESSAGE: ClassVar[str] = "Screenshots: off, no graphical interface is declared in harness.yaml."
   NATIVE_MESSAGE: ClassVar[str] = "not captured: native toolkit, see Q13"
   def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, screen: Optional[str] = None, device: Optional[str] = None, theme: Optional[str] = None, force: bool = False, report_format: ScreenshotReportFormat = ScreenshotReportFormat.TEXT, browser_path: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
   def screenshots_folder(self, config: HarnessConfig) -> str   (gui.screenshots.folder when set, else f"{self.folder}/{DEFAULT_SCREENSHOTS}")
   def capture_config(self, config: HarnessConfig) -> CaptureConfig   (gui.capture when set, else CaptureConfig.model_validate({}))
   def screenshot_targets(self, config: HarnessConfig, states: Sequence[ScreenState]) -> Tuple[List[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], List[str]]
     - starts from SpecMockups(roots, engine_version, folder, screen=self.screen).targets(config, states) (hscaffold.module.spec.mockup.mockup) and keeps its problems
     - keeps a mock-up only when its device passes --device; takes each theme of its interface that passes --theme
     - path f"{screenshots_folder}/{state.owner}/{persona.lower() + '/' if persona else ''}{Path(state.page).stem}-{state.state}-{device}-{theme}.png"; origin CaptureOrigin.MOCK_UP; mockup = the mock-up's path; sources = ScreenshotSources().digest(root / mockup.path, device, theme, capture_config(config))
     - a mock-up whose file is missing adds the problem f"{state.page}:{state.line}: The mock-up {mockup.path} of {screen} {state} is missing." and gives no target
   def screenshots(self) -> ExitCode
     - gui absent or not declared: writes OFF_MESSAGE to the console, writes no file, returns ExitCode.SUCCESS
     - checks the browser first: asyncio.run(BrowserCaptureFactory([], browser_path).create().execute()); an SECaptureUnavailableError propagates (EXIT_CODE USAGE, exit 2)
     - reads the states with ScreenStateReader(root, folder).states(gui.states) and the manifest with ScreenshotManifestFile at &lt;screenshots folder>/gui-manifest.json
     - each target: KEPT when not force, its PNG exists and manifest.entry(path).sources equals its sources. NOT_CAPTURED, with NATIVE_MESSAGE, no file and no failure, when its interface is kind desktop with engine None or NATIVE, or when BrowserCapture.capabilities().fits(kind, engine, MOCK_UP) is False; the engine is `browser` for web and mobile with no engine. Every other target becomes a CaptureRequest (clock, locale, timezone and timeout_s from capture_config; output = ScreenshotFile().staging(final path)), all captured by one BrowserCaptureFactory(requests, browser_path, os.cpu_count() or 1).create().execute()
     - a CaptureResult is published with ScreenshotFile().publish(staging, final): WRITTEN when it returns True, KEPT when it returns False; its manifest entry is set from the result (width_px, height_px, digest, browser, system, sources). An SECaptureError outcome is FAILED with its cause as message, and its staging file is discarded
     - writes the manifest once at the end with ScreenshotManifestFile().write (nothing changes when nothing did)
     - ScreenshotReport(console).write_screenshots(results, problems, report_format)
     - returns ExitCode.FAILURE when a result is FAILED or a mock-up is missing, else ExitCode.SUCCESS
     - Raises: SELifecycleConfigRefused, SESpecModuleOff, SESpecFolderInvalid, SECaptureUnavailableError, SESpecScreenshotManifestUnreadable, SESpecScreenshotUnwritable (manifest)
Uses:
- ScreenshotOutcome and ScreenshotReportFormat (hscaffold.model.module.spec.screenshot.enums);
- Screenshot (hscaffold.model.module.spec.screenshot.screenshot);
- ScreenshotFile, ScreenshotManifestFile, ScreenshotSources and ScreenshotReport (hscaffold.module.spec.screenshot.file.file, .manifest.manifest, .source.source, .report.report);
- BrowserCapture and BrowserCaptureFactory (hscaffold.module.spec.capture.browser.browser and .browser.factory.factory);
- SECaptureUnavailableError (hscaffold.module.spec.capture.exception);
- CaptureConfig (hscaffold.model.core.config.interface.capture.config);
- InterfaceEngine (hscaffold.model.core.config.interface.enums).

### <a id="k14"></a>K14: Implement the hscaffold spec gui screenshots command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K07](#k07), [K13](#k13) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/spec/screenshots.py`
- `src/hscaffold/command/spec/mockups.py`
- `src/hscaffold/command/spec/gui/__init__.py`
- `src/hscaffold/command/spec/gui/screenshots.py`

**Done when:** `uv run pytest tests/command/spec -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/command/spec` and `uv run mypy src/hscaffold/command/spec` print no error. `uv run hscaffold spec gui --help` lists `screenshots`.

**Brief:**

Add the command `hscaffold spec gui screenshots`, exactly as the interface pins it, so that K07's tests pass. Register it in the `gui` group that `SpecMockupsCommand.register` creates.

Specifications:
- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`: the trigger and "Commands and configuration". The name is Proposed.
- BR-F10-01 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md`.
- `docs/specs/03-technical/repository-layout.md`.

What to do:
- Write `src/hscaffold/command/spec/screenshots.py` the way `src/hscaffold/command/spec/mockups.py` is written. The command class holds no logic: no branch, loop, `try`, `with` or comprehension. It builds `SpecScreenshots` and calls `_leave`.
- Put the usage and the exit codes under `Notes:` of the `screenshots` docstring.
- In `mockups.py`, add one line to `register`, `SpecScreenshotsCommand(version=self.version).register(group)`, and update its docstring and `HELP` so that the group is about the mock-ups and their screenshots.
- Do not change `src/hscaffold/command/hscaffold.py`: open ticket T6.08 holds it, and `SpecCommand` already registers the `gui` group.

Rules: AGENT.md, Harness-Scaffold section: Typer only in `command/`, the convention `command-logic`, no `sys.argv`.

Interface (the tests and the code meet on it): hscaffold.command.spec.screenshots: class SpecScreenshotsCommand(LifecycleCommand), the command class of `hscaffold spec gui screenshots`; it holds no logic and calls SpecScreenshots   (LifecycleCommand from hscaffold.command.lifecycle.lifecycle, PackageVersion from hscaffold.core.terminal.version.version)
   NAME: ClassVar[str] = "screenshots"
   HELP: ClassVar[str] = "Take the screenshot of every mock-up at each device and theme."
   SCREEN_HELP: ClassVar[str]
   DEVICE_HELP: ClassVar[str]
   THEME_HELP: ClassVar[str]
   FORCE_HELP: ClassVar[str]
   FORMAT_HELP: ClassVar[str]
   FOLDER_HELP: ClassVar[str]
   def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None
   def callback(self) -> Callable[..., None]   (returns self.screenshots)
   def register(self, app: typer.Typer) -> None   (app is the `gui` group: app.command(name=self.NAME, help=self.HELP)(self.screenshots))
   def screenshots(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option("--screen", help=SpecScreenshotsCommand.SCREEN_HELP)] = None, device: Annotated[Optional[str], typer.Option("--device", help=SpecScreenshotsCommand.DEVICE_HELP)] = None, theme: Annotated[Optional[str], typer.Option("--theme", help=SpecScreenshotsCommand.THEME_HELP)] = None, force: Annotated[bool, typer.Option("--force", help=SpecScreenshotsCommand.FORCE_HELP)] = False, report_format: Annotated[ScreenshotReportFormat, typer.Option("--format", help=SpecScreenshotsCommand.FORMAT_HELP)] = ScreenshotReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option("--folder", help=SpecScreenshotsCommand.FOLDER_HELP)] = None) -> None
     body: code = SpecScreenshots(self._roots(), self.version.read(), folder, screen, device, theme, force, report_format).screenshots(); self._leave(ctx, code)
     exit codes: 0 when every screenshot is written, kept or not captured, or the capability is off; 1 when one failed; 2 when there is no browser, harness.yaml cannot be used, or the usage is wrong
hscaffold.command.spec.mockups.SpecMockupsCommand.register(self, app: typer.Typer) -> None: unchanged signature; it also calls SpecScreenshotsCommand(version=self.version).register(group) on the `gui` group, so `hscaffold spec gui screenshots` runs.
Uses SpecScreenshots (hscaffold.module.spec.screenshot.screenshot), ScreenshotReportFormat (hscaffold.model.module.spec.screenshot.enums), and BrowserCapture.UNAVAILABLE_CAUSE / UNAVAILABLE_ACTION with SECaptureUnavailableError (hscaffold.module.spec.capture.browser.browser, hscaffold.module.spec.capture.exception).

### <a id="k17"></a>K17: README of module/spec: the capture interface and the screenshots flow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K11](#k11), [K12](#k12), [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec` prints nothing.

**Brief:**

Update `src/hscaffold/module/spec/README.md` for the two new packages.

`capture/`, the interface I-T12-01:
- `Capture`, with `capabilities`, `initialize`, `capture`, `run`, `close` and its version;
- `BrowserCapture` and `BrowserCaptureFactory`;
- the `SECapture` errors and their exit codes;
- how a capture is made stable: fixed fonts, no animation, fixed clock, locale and time zone, seeded `Math.random`, remote requests blocked, and the privacy check.

`screenshot/`, the flow `SpecScreenshots` of UC-F10-04:
- the targets, built from the mock-ups, the devices and the themes;
- the digest of the sources;
- the fresh screenshots kept, with `gui-manifest.json`;
- "not captured" for a native desktop interface;
- the whole-or-nothing publish;
- the report and the exit codes.

Add a Mermaid sequence or flow diagram of one run and add both packages to the tree.

Specifications:
- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`.
- BR-F10-01 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md`.
- BR-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md`.
- BR-F10-06 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md`.
- I-T12-01 `docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md`.
- REQ-T12-01 to REQ-T12-06 in `docs/specs/03-technical/t12-rendering-and-capture/requirements/`.

Rules:
- TKT-29 and the `readme` skill.
- Links are relative and working.
- British English, no em dash.
- No `.graphify/` change.

### <a id="k18"></a>K18: README of command: hscaffold spec gui screenshots

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.

**Brief:**

Update `src/hscaffold/command/README.md` for the new sub-command `hscaffold spec gui screenshots`:
- add `SpecScreenshotsCommand` (`spec/screenshots.py`) to the class table and the tree;
- add `screenshots` to the Mermaid diagram under the `gui` group;
- describe the `gui` group as two sub-commands, `mockups` and `screenshots`, registered by `SpecMockupsCommand.register`;
- give its options `--screen`, `--device`, `--theme`, `--force`, `--format text|json` and `--folder`, and its exit codes: 0 when written, kept, not captured or off; 1 when one failed; 2 when there is no browser, harness.yaml cannot be used, or the usage is wrong.

Specifications:
- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`.
- BR-F10-01 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md`.
- `docs/specs/03-technical/repository-layout.md`.

Rules:
- TKT-29 and the `readme` skill.
- Links are relative and working.
- British English, no em dash.
- No `.graphify/` change.

This file is held by open ticket T6.08: T3.11 starts only once T6.08 is done.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: gui.capture section and interface engine key",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/interface/test_enums.py",
      "tests/model/core/config/interface/test_config.py",
      "tests/model/core/config/interface/capture/test_config.py",
      "tests/model/core/config/interface/gui/test_config.py"
    ],
    "brief": "Write the tests of the two `harness.yaml` keys that T3.11 adds to the `gui` section: `gui.capture` (clock, locale, timezone, timeout-s) and `gui.interfaces[].engine` (browser, electron, tauri, native).\n\nSpecifications:\n- E-F10-01 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md`: the `gui.capture.*` keys and their defaults `2026-01-15T09:00:00Z`, `en`, `UTC`, 30.\n- REQ-T12-04 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md`: the `engine` key, Proposed.\n- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`: the fixed clock, locale and time zone.\n- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`, under \"Commands and configuration\".\n\nWhat to write:\n- Extend `tests/model/core/config/interface/test_enums.py` (`TestEnums`) for `InterfaceEngine`: its four kebab-case values and `@unique`.\n- Extend `tests/model/core/config/interface/test_config.py` (`TestInterfaceConfig`):\n  - `engine` defaults to `None`;\n  - every value is accepted, as text and as a member;\n  - an unknown string, a number or a bool raises `SEInterfaceConfigInvalidEngine`;\n  - the round trip by alias keeps `engine`.\n- Create `tests/model/core/config/interface/capture/test_config.py` with one `TestCaptureConfig` class and the six model tests of AGENT.md: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Use the kebab key `timeout-s`. Use `pytest.mark.parametrize` to cover each field's own exception: a clock that is not ISO UTC, a bad locale, an empty time zone, a timeout of 0, a bool and a string timeout.\n- Extend `tests/model/core/config/interface/gui/test_config.py` (`TestGuiConfig`):\n  - `capture` is `None` unless written;\n  - a mapping becomes a `CaptureConfig`;\n  - an unknown key under `gui.capture` is refused.\n\nRules:\n- Follow AGENT.md, \"Tests\": no `__init__.py`, sentence test names, the specific exception, no mocks.\n- Follow the shape of the neighbouring tests, such as `tests/model/core/config/interface/device/test_config.py`.\n- Do not touch `tests/model/core/config/harness/config/test_config.py`: open ticket T6.08 holds it.\n\nInterface (the tests and the code meet on it): Extends hscaffold.model.core.config.interface and adds hscaffold.model.core.config.interface.capture. Every exception is built as Exc(cause: str, action: str), like every SEInvalidModelException.\n\n1. hscaffold.model.core.config.interface.enums: add, before InterfaceKind (sorted by name):\n   @unique class InterfaceEngine(StrEnum): BROWSER = \"browser\"; ELECTRON = \"electron\"; NATIVE = \"native\"; TAURI = \"tauri\"\n2. hscaffold.model.core.config.interface.config.InterfaceConfig(HarnessSection): new field\n   engine: Optional[InterfaceEngine] = Field(default=None, description=\"The engine that shows its screens.\")   (key `engine`)\n   validator validate_engine(cls, value: JsonValue) -> JsonValue, mode=\"before\": None stays None; a member, or a stripped string equal to a member's value, is accepted; anything else raises SEInterfaceConfigInvalidEngine.\n3. hscaffold.model.core.config.interface.exception: new class SEInterfaceConfigInvalidEngine(SEInvalidInterfaceConfigException), in interface_config_exceptions.py in name order, re-exported in the sorted __all__.\n4. hscaffold.model.core.config.interface.capture.config: class CaptureConfig(HarnessSection), the `gui.capture` section\n   SECTION: ClassVar[str] = \"gui.capture\"\n   CLOCK_PATTERN: ClassVar[str] = r\"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$\"\n   LOCALE_PATTERN: ClassVar[str] = r\"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$\"\n   TIMEZONE_PATTERN: ClassVar[str] = r\"^[A-Za-z][A-Za-z0-9_+-]*(/[A-Za-z0-9_+-]+)*$\"\n   TIMEOUT_S_MIN: ClassVar[int] = 1\n   clock: str = \"2026-01-15T09:00:00Z\"   (key `clock`)\n   locale: str = \"en\"   (key `locale`)\n   timezone: str = \"UTC\"   (key `timezone`)\n   timeout_s: int = 30   (key `timeout-s`)\n   validators validate_clock, validate_locale, validate_timezone, validate_timeout_s (mode=\"before\", (cls, value: JsonValue) -> JsonValue): None becomes the default; a string is stripped and must match its pattern; timeout_s is an int, never a bool, at least TIMEOUT_S_MIN. Each raises its own exception below.\n5. hscaffold.model.core.config.interface.capture.exception (re-exports, sorted __all__), defined in capture_config_exceptions.py:\n   SEInvalidCaptureConfigException(SEInvalidModelException) first, then SECaptureConfigInvalidClock, SECaptureConfigInvalidLocale, SECaptureConfigInvalidTimeoutS, SECaptureConfigInvalidTimezone, each a subclass of SEInvalidCaptureConfigException.\n6. hscaffold.model.core.config.interface.gui.config.GuiConfig(HarnessSection): new field\n   capture: Optional[CaptureConfig] = Field(default=None, description=\"The capture settings, absent unless written.\")   (key `capture` under `gui`; a mapping is validated as CaptureConfig, an unknown key in it is refused like any HarnessSection)",
    "done_when": "`uv run pytest tests/model/core/config/interface -n 2` collects the new tests and they fail only because `InterfaceEngine`, `CaptureConfig`, `GuiConfig.capture` or `SEInterfaceConfigInvalidEngine` do not exist yet. The tests that existed before still pass. `uv run ruff check` and `uv run ruff format --check` pass on the four files.",
    "interface": "Extends hscaffold.model.core.config.interface and adds hscaffold.model.core.config.interface.capture. Every exception is built as Exc(cause: str, action: str), like every SEInvalidModelException.\n\n1. hscaffold.model.core.config.interface.enums: add, before InterfaceKind (sorted by name):\n   @unique class InterfaceEngine(StrEnum): BROWSER = \"browser\"; ELECTRON = \"electron\"; NATIVE = \"native\"; TAURI = \"tauri\"\n2. hscaffold.model.core.config.interface.config.InterfaceConfig(HarnessSection): new field\n   engine: Optional[InterfaceEngine] = Field(default=None, description=\"The engine that shows its screens.\")   (key `engine`)\n   validator validate_engine(cls, value: JsonValue) -> JsonValue, mode=\"before\": None stays None; a member, or a stripped string equal to a member's value, is accepted; anything else raises SEInterfaceConfigInvalidEngine.\n3. hscaffold.model.core.config.interface.exception: new class SEInterfaceConfigInvalidEngine(SEInvalidInterfaceConfigException), in interface_config_exceptions.py in name order, re-exported in the sorted __all__.\n4. hscaffold.model.core.config.interface.capture.config: class CaptureConfig(HarnessSection), the `gui.capture` section\n   SECTION: ClassVar[str] = \"gui.capture\"\n   CLOCK_PATTERN: ClassVar[str] = r\"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$\"\n   LOCALE_PATTERN: ClassVar[str] = r\"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$\"\n   TIMEZONE_PATTERN: ClassVar[str] = r\"^[A-Za-z][A-Za-z0-9_+-]*(/[A-Za-z0-9_+-]+)*$\"\n   TIMEOUT_S_MIN: ClassVar[int] = 1\n   clock: str = \"2026-01-15T09:00:00Z\"   (key `clock`)\n   locale: str = \"en\"   (key `locale`)\n   timezone: str = \"UTC\"   (key `timezone`)\n   timeout_s: int = 30   (key `timeout-s`)\n   validators validate_clock, validate_locale, validate_timezone, validate_timeout_s (mode=\"before\", (cls, value: JsonValue) -> JsonValue): None becomes the default; a string is stripped and must match its pattern; timeout_s is an int, never a bool, at least TIMEOUT_S_MIN. Each raises its own exception below.\n5. hscaffold.model.core.config.interface.capture.exception (re-exports, sorted __all__), defined in capture_config_exceptions.py:\n   SEInvalidCaptureConfigException(SEInvalidModelException) first, then SECaptureConfigInvalidClock, SECaptureConfigInvalidLocale, SECaptureConfigInvalidTimeoutS, SECaptureConfigInvalidTimezone, each a subclass of SEInvalidCaptureConfigException.\n6. hscaffold.model.core.config.interface.gui.config.GuiConfig(HarnessSection): new field\n   capture: Optional[CaptureConfig] = Field(default=None, description=\"The capture settings, absent unless written.\")   (key `capture` under `gui`; a mapping is validated as CaptureConfig, an unknown key in it is refused like any HarnessSection)",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: capture models (capabilities, request, result)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/spec/capture/test_enums.py",
      "tests/model/module/spec/capture/capability/test_capability.py",
      "tests/model/module/spec/capture/request/test_request.py",
      "tests/model/module/spec/capture/result/test_result.py"
    ],
    "brief": "Write the tests of the data that the capture interface exchanges.\n\nSpecifications:\n- I-T12-01 `docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md`: the `capabilities()` output, `CaptureRequest` and `CaptureResult` under \"Data exchanged\", and \"Versioning\".\n- E-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md`: the origin `mock-up` or `application`, and `size-px`.\n- REQ-T12-03 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md`: the device with `mobile`.\n- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`: the clock, locale and time zone.\n\nWhat to write:\n- `tests/model/module/spec/capture/test_enums.py`: one `TestEnums` class for `CaptureFeature` and `CaptureOrigin`, covering their values, which hold no underscore, and `@unique`.\n- One `Test<Model>` class per model, each in its own file below: `TestCaptureCapabilities`, `TestCaptureRequest`, `TestCaptureResult`.\n- Each class has the six tests of AGENT.md: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. The round trip goes by the kebab-case aliases (`width-px`, `timeout-s`, `blocked-requests`).\n- Add the behaviour tests:\n  - `CaptureCapabilities.fits` is True only when the kind, the engine and the origin are all listed;\n  - repeated or empty lists are refused;\n  - a `CaptureRequest` accepts a `DeviceConfig` or a mapping for `device`, and refuses a bool `timeout_s`;\n  - `CaptureResult` refuses a digest that is not `sha256:` and 64 lowercase hex digits, a width of 0 and a negative duration.\n- Assert each field's own exception with `pytest.raises`, and use parametrize.\n\nRules: follow AGENT.md, \"Tests\". Mirror `tests/model/module/spec/mockup/` for the shape.\n\nInterface (the tests and the code meet on it): New package hscaffold.model.module.spec.capture. The rules of every model below:\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), populate_by_name=True);\n- every field has a Field(description=...) and a validate_<field>(cls, value: JsonValue) -> JsonValue validator, mode=\"before\", that raises the field's own exception, built as Exc(cause: str, action: str);\n- strings are stripped and an empty one is refused; a bool is refused where a number is expected; None becomes the default when the field has one.\nImports: InterfaceKind and InterfaceEngine from hscaffold.model.core.config.interface.enums, DeviceConfig from hscaffold.model.core.config.interface.device.config.\n\n1. hscaffold.model.module.spec.capture.enums:\n   @unique class CaptureFeature(StrEnum): FULL_PAGE = \"full-page\"; GESTURES = \"gestures\"\n   @unique class CaptureOrigin(StrEnum): APPLICATION = \"application\"; MOCK_UP = \"mock-up\"\n2. hscaffold.model.module.spec.capture.capability.capability: class CaptureCapabilities(BaseModel)\n   VERSION_MAJOR_MIN: ClassVar[int] = 1\n   VERSION_MINOR_MIN: ClassVar[int] = 0\n   version_major: int\n   version_minor: int\n   kinds: List[InterfaceKind]   (non-empty, no repeat)\n   engines: List[InterfaceEngine]   (non-empty, no repeat)\n   origins: List[CaptureOrigin]   (non-empty, no repeat)\n   features: List[CaptureFeature] = []   (no repeat, None -> [])\n   def fits(self, kind: InterfaceKind, engine: InterfaceEngine, origin: CaptureOrigin) -> bool   (True when the kind, the engine and the origin are all listed)\n   hscaffold.model.module.spec.capture.capability.exception (sorted __all__), defined in capture_capabilities_exceptions.py: SEInvalidCaptureCapabilitiesException(SEInvalidModelException), then SECaptureCapabilitiesInvalidEngines, SECaptureCapabilitiesInvalidFeatures, SECaptureCapabilitiesInvalidKinds, SECaptureCapabilitiesInvalidOrigins, SECaptureCapabilitiesInvalidVersionMajor, SECaptureCapabilitiesInvalidVersionMinor (subclasses of the first).\n3. hscaffold.model.module.spec.capture.request.request: class CaptureRequest(BaseModel)\n   TIMEOUT_S_MIN: ClassVar[int] = 1\n   interface: str\n   kind: InterfaceKind\n   engine: InterfaceEngine\n   origin: CaptureOrigin\n   target: str   (the mock-up file to open)\n   screen: str\n   state: str\n   device: DeviceConfig   (a DeviceConfig or a mapping)\n   theme: str\n   locale: str\n   timezone: str\n   clock: str\n   output: str   (the PNG file to write)\n   timeout_s: int   (an int, not a bool, at least TIMEOUT_S_MIN)\n   hscaffold.model.module.spec.capture.request.exception (sorted __all__), defined in capture_request_exceptions.py: SEInvalidCaptureRequestException(SEInvalidModelException), then SECaptureRequestInvalidClock, SECaptureRequestInvalidDevice, SECaptureRequestInvalidEngine, SECaptureRequestInvalidInterface, SECaptureRequestInvalidKind, SECaptureRequestInvalidLocale, SECaptureRequestInvalidOrigin, SECaptureRequestInvalidOutput, SECaptureRequestInvalidScreen, SECaptureRequestInvalidState, SECaptureRequestInvalidTarget, SECaptureRequestInvalidTheme, SECaptureRequestInvalidTimeoutS, SECaptureRequestInvalidTimezone.\n4. hscaffold.model.module.spec.capture.result.result: class CaptureResult(BaseModel)\n   WIDTH_PX_MIN: ClassVar[int] = 1\n   HEIGHT_PX_MIN: ClassVar[int] = 1\n   DURATION_MS_MIN: ClassVar[int] = 0\n   DIGEST_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n   output: str\n   width_px: int\n   height_px: int\n   digest: str\n   browser: str   (the browser's name and version)\n   system: str   (the operating system, such as linux)\n   duration_ms: int\n   blocked_requests: List[str] = []\n   warnings: List[str] = []\n   hscaffold.model.module.spec.capture.result.exception (sorted __all__), defined in capture_result_exceptions.py: SEInvalidCaptureResultException(SEInvalidModelException), then SECaptureResultInvalidBlockedRequests, SECaptureResultInvalidBrowser, SECaptureResultInvalidDigest, SECaptureResultInvalidDurationMs, SECaptureResultInvalidHeightPx, SECaptureResultInvalidOutput, SECaptureResultInvalidSystem, SECaptureResultInvalidWarnings, SECaptureResultInvalidWidthPx.",
    "done_when": "`uv run pytest tests/model/module/spec/capture -n 2` collects the tests and they fail only because `hscaffold.model.module.spec.capture` does not exist yet. `uv run ruff check` and `uv run ruff format --check` pass on the four files.",
    "interface": "New package hscaffold.model.module.spec.capture. The rules of every model below:\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), populate_by_name=True);\n- every field has a Field(description=...) and a validate_<field>(cls, value: JsonValue) -> JsonValue validator, mode=\"before\", that raises the field's own exception, built as Exc(cause: str, action: str);\n- strings are stripped and an empty one is refused; a bool is refused where a number is expected; None becomes the default when the field has one.\nImports: InterfaceKind and InterfaceEngine from hscaffold.model.core.config.interface.enums, DeviceConfig from hscaffold.model.core.config.interface.device.config.\n\n1. hscaffold.model.module.spec.capture.enums:\n   @unique class CaptureFeature(StrEnum): FULL_PAGE = \"full-page\"; GESTURES = \"gestures\"\n   @unique class CaptureOrigin(StrEnum): APPLICATION = \"application\"; MOCK_UP = \"mock-up\"\n2. hscaffold.model.module.spec.capture.capability.capability: class CaptureCapabilities(BaseModel)\n   VERSION_MAJOR_MIN: ClassVar[int] = 1\n   VERSION_MINOR_MIN: ClassVar[int] = 0\n   version_major: int\n   version_minor: int\n   kinds: List[InterfaceKind]   (non-empty, no repeat)\n   engines: List[InterfaceEngine]   (non-empty, no repeat)\n   origins: List[CaptureOrigin]   (non-empty, no repeat)\n   features: List[CaptureFeature] = []   (no repeat, None -> [])\n   def fits(self, kind: InterfaceKind, engine: InterfaceEngine, origin: CaptureOrigin) -> bool   (True when the kind, the engine and the origin are all listed)\n   hscaffold.model.module.spec.capture.capability.exception (sorted __all__), defined in capture_capabilities_exceptions.py: SEInvalidCaptureCapabilitiesException(SEInvalidModelException), then SECaptureCapabilitiesInvalidEngines, SECaptureCapabilitiesInvalidFeatures, SECaptureCapabilitiesInvalidKinds, SECaptureCapabilitiesInvalidOrigins, SECaptureCapabilitiesInvalidVersionMajor, SECaptureCapabilitiesInvalidVersionMinor (subclasses of the first).\n3. hscaffold.model.module.spec.capture.request.request: class CaptureRequest(BaseModel)\n   TIMEOUT_S_MIN: ClassVar[int] = 1\n   interface: str\n   kind: InterfaceKind\n   engine: InterfaceEngine\n   origin: CaptureOrigin\n   target: str   (the mock-up file to open)\n   screen: str\n   state: str\n   device: DeviceConfig   (a DeviceConfig or a mapping)\n   theme: str\n   locale: str\n   timezone: str\n   clock: str\n   output: str   (the PNG file to write)\n   timeout_s: int   (an int, not a bool, at least TIMEOUT_S_MIN)\n   hscaffold.model.module.spec.capture.request.exception (sorted __all__), defined in capture_request_exceptions.py: SEInvalidCaptureRequestException(SEInvalidModelException), then SECaptureRequestInvalidClock, SECaptureRequestInvalidDevice, SECaptureRequestInvalidEngine, SECaptureRequestInvalidInterface, SECaptureRequestInvalidKind, SECaptureRequestInvalidLocale, SECaptureRequestInvalidOrigin, SECaptureRequestInvalidOutput, SECaptureRequestInvalidScreen, SECaptureRequestInvalidState, SECaptureRequestInvalidTarget, SECaptureRequestInvalidTheme, SECaptureRequestInvalidTimeoutS, SECaptureRequestInvalidTimezone.\n4. hscaffold.model.module.spec.capture.result.result: class CaptureResult(BaseModel)\n   WIDTH_PX_MIN: ClassVar[int] = 1\n   HEIGHT_PX_MIN: ClassVar[int] = 1\n   DURATION_MS_MIN: ClassVar[int] = 0\n   DIGEST_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n   output: str\n   width_px: int\n   height_px: int\n   digest: str\n   browser: str   (the browser's name and version)\n   system: str   (the operating system, such as linux)\n   duration_ms: int\n   blocked_requests: List[str] = []\n   warnings: List[str] = []\n   hscaffold.model.module.spec.capture.result.exception (sorted __all__), defined in capture_result_exceptions.py: SEInvalidCaptureResultException(SEInvalidModelException), then SECaptureResultInvalidBlockedRequests, SECaptureResultInvalidBrowser, SECaptureResultInvalidDigest, SECaptureResultInvalidDurationMs, SECaptureResultInvalidHeightPx, SECaptureResultInvalidOutput, SECaptureResultInvalidSystem, SECaptureResultInvalidWarnings, SECaptureResultInvalidWidthPx.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: screenshot models (screenshot, manifest, entry, result)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/spec/screenshot/test_enums.py",
      "tests/model/module/spec/screenshot/test_screenshot.py",
      "tests/model/module/spec/screenshot/manifest/test_manifest.py",
      "tests/model/module/spec/screenshot/manifest/entry/test_entry.py",
      "tests/model/module/spec/screenshot/result/test_result.py"
    ],
    "brief": "Write the tests of the screenshot data models.\n\nSpecifications:\n- E-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md`: the fields `path`, `origin`, `screen`, `state`, `device`, `theme`, `size-px` and `sources`, and the manifest `gui-manifest.json`.\n- BR-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md`.\n- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`, criterion 7: the manifest records the browser and the system.\n- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`: written, kept, failed and \"not captured\".\n\nWhat to write:\n- `TestEnums` for `ScreenshotOutcome` and `ScreenshotReportFormat`.\n- One class per model: `TestScreenshot`, `TestScreenshotManifest`, `TestScreenshotEntry`, `TestScreenshotResult`.\n- Each class has the six tests of AGENT.md: defaults, full valid construction, None becomes the default, bad values, unknown keys, and the round trip by kebab-case alias (`width-px`).\n- Add the behaviour tests:\n  - `ScreenshotManifest` refuses two entries with the same path (`SEScreenshotManifestInvalidEntries`) and keeps its entries sorted by path;\n  - `entry(path)` finds an entry or returns None;\n  - `with_entries` replaces the entries of the same path, adds the new ones, sorts by path and leaves the original unchanged (frozen);\n  - `sources` and `digest` must match `sha256:` and 64 lowercase hex digits;\n  - `Screenshot.path` must end in `.png`.\n- Assert each field's own exception, and use parametrize.\n\nRules: follow AGENT.md, \"Tests\". Mirror `tests/model/module/spec/mockup/`.\n\nInterface (the tests and the code meet on it): New package hscaffold.model.module.spec.screenshot. The rules of every model below:\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), populate_by_name=True);\n- every field has a Field(description=...) and a validate_<field>(cls, value: JsonValue) -> JsonValue validator, mode=\"before\", that raises the field's own exception, built as Exc(cause: str, action: str);\n- strings are stripped and an empty one is refused; a bool is refused for a number; None becomes the default when the field has one.\nImports CaptureOrigin from hscaffold.model.module.spec.capture.enums.\n\n1. hscaffold.model.module.spec.screenshot.enums:\n   @unique class ScreenshotOutcome(StrEnum): FAILED = \"failed\"; KEPT = \"kept\"; NOT_CAPTURED = \"not-captured\"; WRITTEN = \"written\"\n   @unique class ScreenshotReportFormat(StrEnum): JSON = \"json\"; TEXT = \"text\"\n2. hscaffold.model.module.spec.screenshot.screenshot: class Screenshot(BaseModel), one PNG to take (E-F10-04)\n   SOURCES_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n   path: str   (relative to the project root, with / separators, ending in .png)\n   origin: CaptureOrigin\n   screen: str\n   state: str\n   persona: Optional[str] = None\n   interface: str\n   device: str\n   theme: str\n   mockup: str   (the mock-up file, relative to the project root)\n   sources: str   (the digest of its sources)\n   hscaffold.model.module.spec.screenshot.exception (sorted __all__), defined in screenshot_exceptions.py: SEInvalidScreenshotException(SEInvalidModelException), then SEScreenshotInvalidDevice, SEScreenshotInvalidInterface, SEScreenshotInvalidMockup, SEScreenshotInvalidOrigin, SEScreenshotInvalidPath, SEScreenshotInvalidPersona, SEScreenshotInvalidScreen, SEScreenshotInvalidSources, SEScreenshotInvalidState, SEScreenshotInvalidTheme.\n3. hscaffold.model.module.spec.screenshot.manifest.entry.entry: class ScreenshotEntry(BaseModel), one row of gui-manifest.json\n   SOURCES_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n   DIGEST_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n   WIDTH_PX_MIN: ClassVar[int] = 1\n   HEIGHT_PX_MIN: ClassVar[int] = 1\n   path: str\n   screen: str\n   state: str\n   persona: Optional[str] = None\n   device: str\n   theme: str\n   sources: str\n   width_px: int\n   height_px: int\n   digest: str\n   browser: str\n   system: str\n   hscaffold.model.module.spec.screenshot.manifest.entry.exception (sorted __all__), defined in screenshot_entry_exceptions.py: SEInvalidScreenshotEntryException(SEInvalidModelException), then SEScreenshotEntryInvalidBrowser, SEScreenshotEntryInvalidDevice, SEScreenshotEntryInvalidDigest, SEScreenshotEntryInvalidHeightPx, SEScreenshotEntryInvalidPath, SEScreenshotEntryInvalidPersona, SEScreenshotEntryInvalidScreen, SEScreenshotEntryInvalidSources, SEScreenshotEntryInvalidState, SEScreenshotEntryInvalidSystem, SEScreenshotEntryInvalidTheme, SEScreenshotEntryInvalidWidthPx.\n4. hscaffold.model.module.spec.screenshot.manifest.manifest: class ScreenshotManifest(BaseModel), the whole gui-manifest.json\n   VERSION_MIN: ClassVar[int] = 1\n   version: int = 1\n   entries: List[ScreenshotEntry] = []   (None -> []; each path once, else SEScreenshotManifestInvalidEntries; kept sorted by path)\n   def entry(self, path: str) -> Optional[ScreenshotEntry]\n   def with_entries(self, entries: Sequence[ScreenshotEntry]) -> ScreenshotManifest   (a new manifest: the given entries replace the ones with the same path, the rest are kept, sorted by path)\n   hscaffold.model.module.spec.screenshot.manifest.exception (sorted __all__), defined in screenshot_manifest_exceptions.py: SEInvalidScreenshotManifestException(SEInvalidModelException), then SEScreenshotManifestInvalidEntries, SEScreenshotManifestInvalidVersion.\n5. hscaffold.model.module.spec.screenshot.result.result: class ScreenshotResult(BaseModel)\n   path: str\n   screen: str\n   state: str\n   persona: Optional[str] = None\n   device: str\n   theme: str\n   outcome: ScreenshotOutcome\n   message: Optional[str] = None\n   hscaffold.model.module.spec.screenshot.result.exception (sorted __all__), defined in screenshot_result_exceptions.py: SEInvalidScreenshotResultException(SEInvalidModelException), then SEScreenshotResultInvalidDevice, SEScreenshotResultInvalidMessage, SEScreenshotResultInvalidOutcome, SEScreenshotResultInvalidPath, SEScreenshotResultInvalidPersona, SEScreenshotResultInvalidScreen, SEScreenshotResultInvalidState, SEScreenshotResultInvalidTheme.",
    "done_when": "`uv run pytest tests/model/module/spec/screenshot -n 2` collects the tests and they fail only because `hscaffold.model.module.spec.screenshot` does not exist yet. `uv run ruff check` and `uv run ruff format --check` pass on the five files.",
    "interface": "New package hscaffold.model.module.spec.screenshot. The rules of every model below:\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), populate_by_name=True);\n- every field has a Field(description=...) and a validate_<field>(cls, value: JsonValue) -> JsonValue validator, mode=\"before\", that raises the field's own exception, built as Exc(cause: str, action: str);\n- strings are stripped and an empty one is refused; a bool is refused for a number; None becomes the default when the field has one.\nImports CaptureOrigin from hscaffold.model.module.spec.capture.enums.\n\n1. hscaffold.model.module.spec.screenshot.enums:\n   @unique class ScreenshotOutcome(StrEnum): FAILED = \"failed\"; KEPT = \"kept\"; NOT_CAPTURED = \"not-captured\"; WRITTEN = \"written\"\n   @unique class ScreenshotReportFormat(StrEnum): JSON = \"json\"; TEXT = \"text\"\n2. hscaffold.model.module.spec.screenshot.screenshot: class Screenshot(BaseModel), one PNG to take (E-F10-04)\n   SOURCES_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n   path: str   (relative to the project root, with / separators, ending in .png)\n   origin: CaptureOrigin\n   screen: str\n   state: str\n   persona: Optional[str] = None\n   interface: str\n   device: str\n   theme: str\n   mockup: str   (the mock-up file, relative to the project root)\n   sources: str   (the digest of its sources)\n   hscaffold.model.module.spec.screenshot.exception (sorted __all__), defined in screenshot_exceptions.py: SEInvalidScreenshotException(SEInvalidModelException), then SEScreenshotInvalidDevice, SEScreenshotInvalidInterface, SEScreenshotInvalidMockup, SEScreenshotInvalidOrigin, SEScreenshotInvalidPath, SEScreenshotInvalidPersona, SEScreenshotInvalidScreen, SEScreenshotInvalidSources, SEScreenshotInvalidState, SEScreenshotInvalidTheme.\n3. hscaffold.model.module.spec.screenshot.manifest.entry.entry: class ScreenshotEntry(BaseModel), one row of gui-manifest.json\n   SOURCES_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n   DIGEST_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n   WIDTH_PX_MIN: ClassVar[int] = 1\n   HEIGHT_PX_MIN: ClassVar[int] = 1\n   path: str\n   screen: str\n   state: str\n   persona: Optional[str] = None\n   device: str\n   theme: str\n   sources: str\n   width_px: int\n   height_px: int\n   digest: str\n   browser: str\n   system: str\n   hscaffold.model.module.spec.screenshot.manifest.entry.exception (sorted __all__), defined in screenshot_entry_exceptions.py: SEInvalidScreenshotEntryException(SEInvalidModelException), then SEScreenshotEntryInvalidBrowser, SEScreenshotEntryInvalidDevice, SEScreenshotEntryInvalidDigest, SEScreenshotEntryInvalidHeightPx, SEScreenshotEntryInvalidPath, SEScreenshotEntryInvalidPersona, SEScreenshotEntryInvalidScreen, SEScreenshotEntryInvalidSources, SEScreenshotEntryInvalidState, SEScreenshotEntryInvalidSystem, SEScreenshotEntryInvalidTheme, SEScreenshotEntryInvalidWidthPx.\n4. hscaffold.model.module.spec.screenshot.manifest.manifest: class ScreenshotManifest(BaseModel), the whole gui-manifest.json\n   VERSION_MIN: ClassVar[int] = 1\n   version: int = 1\n   entries: List[ScreenshotEntry] = []   (None -> []; each path once, else SEScreenshotManifestInvalidEntries; kept sorted by path)\n   def entry(self, path: str) -> Optional[ScreenshotEntry]\n   def with_entries(self, entries: Sequence[ScreenshotEntry]) -> ScreenshotManifest   (a new manifest: the given entries replace the ones with the same path, the rest are kept, sorted by path)\n   hscaffold.model.module.spec.screenshot.manifest.exception (sorted __all__), defined in screenshot_manifest_exceptions.py: SEInvalidScreenshotManifestException(SEInvalidModelException), then SEScreenshotManifestInvalidEntries, SEScreenshotManifestInvalidVersion.\n5. hscaffold.model.module.spec.screenshot.result.result: class ScreenshotResult(BaseModel)\n   path: str\n   screen: str\n   state: str\n   persona: Optional[str] = None\n   device: str\n   theme: str\n   outcome: ScreenshotOutcome\n   message: Optional[str] = None\n   hscaffold.model.module.spec.screenshot.result.exception (sorted __all__), defined in screenshot_result_exceptions.py: SEInvalidScreenshotResultException(SEInvalidModelException), then SEScreenshotResultInvalidDevice, SEScreenshotResultInvalidMessage, SEScreenshotResultInvalidOutcome, SEScreenshotResultInvalidPath, SEScreenshotResultInvalidPersona, SEScreenshotResultInvalidScreen, SEScreenshotResultInvalidState, SEScreenshotResultInvalidTheme.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: capture interface and its headless-browser implementation",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/capture/test_capture.py",
      "tests/module/spec/capture/stand_in_capture.py",
      "tests/module/spec/capture/exception/test_capture_errors.py",
      "tests/module/spec/capture/browser/conftest.py",
      "tests/module/spec/capture/browser/test_browser.py",
      "tests/module/spec/capture/browser/factory/test_factory.py"
    ],
    "brief": "Write the contract tests of the capture interface and of its first implementation, `BrowserCapture`.\n\nSpecifications:\n- I-T12-01 `docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md`: the operations, the errors, and its contract tests 1 to 9 under \"Tests\".\n- REQ-T12-01 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md`.\n- REQ-T12-02 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md`.\n- REQ-T12-03 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md`.\n- REQ-T12-05 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md`.\n- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`.\n- BR-F10-06 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md`.\n\nWhat to write:\n- `tests/module/spec/capture/stand_in_capture.py`: a small `Capture` subclass that captures nothing. It returns a fixed `CaptureResult`, or raises the `SECaptureError` its request's `screen` names.\n- `test_capture.py` (`TestCapture`): `run()` fills `outcomes` in the order of the requests, a result or the error each one raised. An `SECaptureUnavailableError` is never caught. `limit` bounds how many captures run at once.\n- `exception/test_capture_errors.py` (`TestCaptureErrors`): the base classes, `EXIT_CODE` of each error, and the sorted `__all__`.\n- `browser/conftest.py`: a `chromium` fixture that skips when Playwright or its Chromium is missing, copied from `tests/module/spec/mockup/browser/conftest.py`. Add the fixtures that write sample HTML pages in `tmp_path`.\n- `browser/test_browser.py` (`TestBrowserCapture`), the I-T12-01 contract:\n  1. `capabilities()` lists the kinds desktop, mobile and web, the engines browser, electron and tauri, the origin mock-up, and the version 1.0. A request with the engine `native` raises `SECaptureUnsupportedInterfaceError` before anything is opened.\n  2. The PNG of a desktop device of 800x600 at scale 1 is 800x600. A `mobile: true` device of 390x844 gives a width of 390. A scale factor of 2 doubles the size. Read the size from the PNG header with `struct`.\n  3. The same request captured twice gives byte-identical files and the same digest. Use a page with a CSS animation, a blinking caret in a focused input and `Date.now()` written into the page.\n  4. A page that styles `prefers-color-scheme: dark` differs between the themes `light` and `dark`. The dark one is dark: decode its first pixel row with `zlib`.\n  5. A page that loads `https://example.com/x.png` is captured, and the URL is listed in `blocked_requests`.\n  6. A missing target raises `SECaptureTargetUnreachableError`.\n  7. A page showing a real-looking email address (not a reserved domain) raises `SECaptureRefusedError`, and no file exists at `output`.\n  8. `close()` after a failed `initialize`, given an `executable` that does not exist, raises nothing. That `initialize` raises `SECaptureUnavailableError`, whose cause names the browser.\n  9. `CaptureResult` holds no date.\n- `browser/factory/test_factory.py` (`TestBrowserCaptureFactory`): `create()` returns a new `BrowserCapture` holding the requests, the executable and the limit.\n\nRules:\n- Follow AGENT.md, \"Tests\".\n- Coroutines run through `asyncio.run`: no async test (convention `async-test`).\n- One `Test<Subject>` class per file.\n- No mocks: real Chromium, skipped when it is missing.\n- Every sample page uses fictional data only, from reserved domains.\n\nInterface (the tests and the code meet on it): New package hscaffold.module.spec.capture (I-T12-01). It uses these models, with their fields:\n- CaptureCapabilities(version_major: int, version_minor: int, kinds: List[InterfaceKind], engines: List[InterfaceEngine], origins: List[CaptureOrigin], features: List[CaptureFeature] = []) with fits(kind, engine, origin) -> bool, from hscaffold.model.module.spec.capture.capability.capability;\n- CaptureRequest(interface: str, kind: InterfaceKind, engine: InterfaceEngine, origin: CaptureOrigin, target: str, screen: str, state: str, device: DeviceConfig, theme: str, locale: str, timezone: str, clock: str, output: str, timeout_s: int), from hscaffold.model.module.spec.capture.request.request;\n- CaptureResult(output: str, width_px: int, height_px: int, digest: str, browser: str, system: str, duration_ms: int, blocked_requests: List[str] = [], warnings: List[str] = []), from hscaffold.model.module.spec.capture.result.result;\n- CaptureOrigin and CaptureFeature from hscaffold.model.module.spec.capture.enums, InterfaceKind and InterfaceEngine from hscaffold.model.core.config.interface.enums, DeviceConfig from hscaffold.model.core.config.interface.device.config.\n\n1. hscaffold.module.spec.capture.exception (re-exports, sorted __all__), defined in capture_errors.py. Each error is built as Exc(cause: str, action: str):\n   class SECaptureError(SESpecError)   (SESpecError from hscaffold.module.spec.exception), EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n   class SECaptureRefusedError(SECaptureError), EXIT_CODE = ExitCode.USAGE\n   class SECaptureStateNotReachedError(SECaptureError), EXIT_CODE = ExitCode.FAILURE\n   class SECaptureTargetUnreachableError(SECaptureError), EXIT_CODE = ExitCode.FAILURE\n   class SECaptureTimeoutError(SECaptureError), EXIT_CODE = ExitCode.FAILURE\n   class SECaptureUnavailableError(SECaptureError), EXIT_CODE = ExitCode.USAGE\n   class SECaptureUnsupportedInterfaceError(SECaptureError), EXIT_CODE = ExitCode.FAILURE\n2. hscaffold.module.spec.capture.capture: class Capture(AsyncRunnable, ABC), the capture interface   (AsyncRunnable from hscaffold.core.runnable.asynchronous)\n   VERSION_MAJOR: ClassVar[int] = 1\n   VERSION_MINOR: ClassVar[int] = 0\n   def __init__(self, requests: Sequence[CaptureRequest], limit: int = 1, logger: Optional[Logger] = None) -> None   (self.requests: List[CaptureRequest]; self.limit: int, at least 1; self.outcomes: List[Union[CaptureResult, SECaptureError]] = [])\n   @abstractmethod def capabilities(self) -> CaptureCapabilities\n   @abstractmethod async def capture(self, request: CaptureRequest) -> CaptureResult\n   async def run(self) -> None   (captures every request, at most `limit` at once; appends to self.outcomes, in the order of the requests, the CaptureResult or the SECaptureError it raised; an SECaptureUnavailableError is not caught and propagates)\n   initialize() and close() stay abstract, from AsyncRunnable.\n3. hscaffold.module.spec.capture.browser.browser: class BrowserCapture(Capture), a headless Chromium driven by Playwright\n   LOCAL_SCHEMES: ClassVar[Tuple[str, ...]] = (\"file\", \"data\", \"about\", \"blob\")\n   UNAVAILABLE_CAUSE: ClassVar[str] = \"No browser found for the capture: the headless Chromium of Playwright.\"\n   UNAVAILABLE_ACTION: ClassVar[str] = \"Install it with `playwright install chromium`, or run `hscaffold doctor`.\"\n   def __init__(self, requests: Sequence[CaptureRequest], executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None\n   def capabilities(self) -> CaptureCapabilities   (version_major 1, version_minor 0; kinds [desktop, mobile, web]; engines [browser, electron, tauri]; origins [mock-up]; features [])\n   async def initialize(self) -> None   (raises SECaptureUnavailableError(UNAVAILABLE_CAUSE, UNAVAILABLE_ACTION) when `executable` is given and does not exist, or Chromium cannot launch)\n   async def capture(self, request: CaptureRequest) -> CaptureResult\n     - raises SECaptureUnsupportedInterfaceError when capabilities().fits(request.kind, request.engine, request.origin) is False, before opening anything\n     - raises SECaptureUnavailableError when called before initialize\n     - raises SECaptureTargetUnreachableError when request.target does not exist\n     - raises SECaptureTimeoutError when the page does not settle within request.timeout_s\n     - raises SECaptureRefusedError when PrivacyScan().scan(<the page HTML>) (hscaffold.module.spec.mockup.privacy.privacy) finds real-looking personal data; no file is written\n     - sets up one new context per request: viewport of the device's width_px x height_px, device_scale_factor = device.scale_factor, is_mobile and has_touch = device.mobile, a mobile user agent when device.mobile, color_scheme \"dark\" for the theme \"dark\", \"light\" for \"light\", \"no-preference\" for any other, reduced_motion \"reduce\", locale = request.locale, timezone_id = request.timezone, the page clock fixed at request.clock, Math.random seeded, CSS animations and transitions off, the caret hidden; every request whose scheme is not in LOCAL_SCHEMES is aborted and listed in blocked_requests\n     - writes the PNG to request.output (scale \"device\", animations \"disabled\", caret \"hide\"); digest is \"sha256:\" and the hex SHA-256 of the file; width_px and height_px come from the PNG header; browser is \"chromium <version>\"; system is platform.system().lower()\n   async def close(self) -> None   (never raises; safe after a failed or partial initialize, and when called twice)\n4. hscaffold.module.spec.capture.browser.factory.factory: class BrowserCaptureFactory(RunnableFactory[BrowserCapture])   (the RunnableFactory that MockupBrowserFactory subclasses)\n   def __init__(self, requests: Sequence[CaptureRequest], executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None\n   def create(self) -> BrowserCapture",
    "done_when": "`uv run pytest tests/module/spec/capture -n 2` collects the tests and they fail only because `hscaffold.module.spec.capture` does not exist yet. `uv run ruff check` and `uv run ruff format --check` pass on the six files.",
    "interface": "New package hscaffold.module.spec.capture (I-T12-01). It uses these models, with their fields:\n- CaptureCapabilities(version_major: int, version_minor: int, kinds: List[InterfaceKind], engines: List[InterfaceEngine], origins: List[CaptureOrigin], features: List[CaptureFeature] = []) with fits(kind, engine, origin) -> bool, from hscaffold.model.module.spec.capture.capability.capability;\n- CaptureRequest(interface: str, kind: InterfaceKind, engine: InterfaceEngine, origin: CaptureOrigin, target: str, screen: str, state: str, device: DeviceConfig, theme: str, locale: str, timezone: str, clock: str, output: str, timeout_s: int), from hscaffold.model.module.spec.capture.request.request;\n- CaptureResult(output: str, width_px: int, height_px: int, digest: str, browser: str, system: str, duration_ms: int, blocked_requests: List[str] = [], warnings: List[str] = []), from hscaffold.model.module.spec.capture.result.result;\n- CaptureOrigin and CaptureFeature from hscaffold.model.module.spec.capture.enums, InterfaceKind and InterfaceEngine from hscaffold.model.core.config.interface.enums, DeviceConfig from hscaffold.model.core.config.interface.device.config.\n\n1. hscaffold.module.spec.capture.exception (re-exports, sorted __all__), defined in capture_errors.py. Each error is built as Exc(cause: str, action: str):\n   class SECaptureError(SESpecError)   (SESpecError from hscaffold.module.spec.exception), EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n   class SECaptureRefusedError(SECaptureError), EXIT_CODE = ExitCode.USAGE\n   class SECaptureStateNotReachedError(SECaptureError), EXIT_CODE = ExitCode.FAILURE\n   class SECaptureTargetUnreachableError(SECaptureError), EXIT_CODE = ExitCode.FAILURE\n   class SECaptureTimeoutError(SECaptureError), EXIT_CODE = ExitCode.FAILURE\n   class SECaptureUnavailableError(SECaptureError), EXIT_CODE = ExitCode.USAGE\n   class SECaptureUnsupportedInterfaceError(SECaptureError), EXIT_CODE = ExitCode.FAILURE\n2. hscaffold.module.spec.capture.capture: class Capture(AsyncRunnable, ABC), the capture interface   (AsyncRunnable from hscaffold.core.runnable.asynchronous)\n   VERSION_MAJOR: ClassVar[int] = 1\n   VERSION_MINOR: ClassVar[int] = 0\n   def __init__(self, requests: Sequence[CaptureRequest], limit: int = 1, logger: Optional[Logger] = None) -> None   (self.requests: List[CaptureRequest]; self.limit: int, at least 1; self.outcomes: List[Union[CaptureResult, SECaptureError]] = [])\n   @abstractmethod def capabilities(self) -> CaptureCapabilities\n   @abstractmethod async def capture(self, request: CaptureRequest) -> CaptureResult\n   async def run(self) -> None   (captures every request, at most `limit` at once; appends to self.outcomes, in the order of the requests, the CaptureResult or the SECaptureError it raised; an SECaptureUnavailableError is not caught and propagates)\n   initialize() and close() stay abstract, from AsyncRunnable.\n3. hscaffold.module.spec.capture.browser.browser: class BrowserCapture(Capture), a headless Chromium driven by Playwright\n   LOCAL_SCHEMES: ClassVar[Tuple[str, ...]] = (\"file\", \"data\", \"about\", \"blob\")\n   UNAVAILABLE_CAUSE: ClassVar[str] = \"No browser found for the capture: the headless Chromium of Playwright.\"\n   UNAVAILABLE_ACTION: ClassVar[str] = \"Install it with `playwright install chromium`, or run `hscaffold doctor`.\"\n   def __init__(self, requests: Sequence[CaptureRequest], executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None\n   def capabilities(self) -> CaptureCapabilities   (version_major 1, version_minor 0; kinds [desktop, mobile, web]; engines [browser, electron, tauri]; origins [mock-up]; features [])\n   async def initialize(self) -> None   (raises SECaptureUnavailableError(UNAVAILABLE_CAUSE, UNAVAILABLE_ACTION) when `executable` is given and does not exist, or Chromium cannot launch)\n   async def capture(self, request: CaptureRequest) -> CaptureResult\n     - raises SECaptureUnsupportedInterfaceError when capabilities().fits(request.kind, request.engine, request.origin) is False, before opening anything\n     - raises SECaptureUnavailableError when called before initialize\n     - raises SECaptureTargetUnreachableError when request.target does not exist\n     - raises SECaptureTimeoutError when the page does not settle within request.timeout_s\n     - raises SECaptureRefusedError when PrivacyScan().scan(<the page HTML>) (hscaffold.module.spec.mockup.privacy.privacy) finds real-looking personal data; no file is written\n     - sets up one new context per request: viewport of the device's width_px x height_px, device_scale_factor = device.scale_factor, is_mobile and has_touch = device.mobile, a mobile user agent when device.mobile, color_scheme \"dark\" for the theme \"dark\", \"light\" for \"light\", \"no-preference\" for any other, reduced_motion \"reduce\", locale = request.locale, timezone_id = request.timezone, the page clock fixed at request.clock, Math.random seeded, CSS animations and transitions off, the caret hidden; every request whose scheme is not in LOCAL_SCHEMES is aborted and listed in blocked_requests\n     - writes the PNG to request.output (scale \"device\", animations \"disabled\", caret \"hide\"); digest is \"sha256:\" and the hex SHA-256 of the file; width_px and height_px come from the PNG header; browser is \"chromium <version>\"; system is platform.system().lower()\n   async def close(self) -> None   (never raises; safe after a failed or partial initialize, and when called twice)\n4. hscaffold.module.spec.capture.browser.factory.factory: class BrowserCaptureFactory(RunnableFactory[BrowserCapture])   (the RunnableFactory that MockupBrowserFactory subclasses)\n   def __init__(self, requests: Sequence[CaptureRequest], executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None\n   def create(self) -> BrowserCapture",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: screenshot file, manifest file, source digest and report",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/screenshot/exception/test_spec_screenshot_errors.py",
      "tests/module/spec/screenshot/file/test_file.py",
      "tests/module/spec/screenshot/manifest/test_manifest.py",
      "tests/module/spec/screenshot/source/test_source.py",
      "tests/module/spec/screenshot/report/test_report.py"
    ],
    "brief": "Write the tests of the helpers of the screenshot module: the whole-or-nothing PNG file, the manifest `gui-manifest.json`, the digest of a screenshot's sources, and the report.\n\nSpecifications:\n- BR-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md`.\n- E-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md`.\n- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`, criteria 7 and 8: no date and no host, and the digest leaves out the engine version.\n- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`: the postconditions, error flow 6a, and step 7, which prints the screenshots written, kept and failed.\n\nWhat to write, one `Test<Subject>` class per file:\n- `TestSpecScreenshotErrors`: the bases, `EXIT_CODE`, and the sorted `__all__`.\n- `TestScreenshotFile`:\n  - `staging` is a hidden sibling ending in `.staging.png`;\n  - `publish` moves the staging file into place, creates missing folders and returns True;\n  - when the final file already holds the same bytes, `publish` returns False, leaves the file untouched (same `st_mtime_ns`) and removes the staging file;\n  - an unwritable target raises `SESpecScreenshotUnwritable` and leaves no staging file. Make it unwritable by placing a file where a folder is needed, so the test works on every system;\n  - `discard` accepts a missing file.\n- `TestScreenshotManifestFile`:\n  - `path(folder)` ends in `gui-manifest.json`;\n  - `read` of a missing file gives an empty manifest;\n  - `read` of bad JSON or of an invalid manifest raises `SESpecScreenshotManifestUnreadable`;\n  - `render` is stable: sorted kebab-case keys, entries sorted by path, a final newline, the same text twice;\n  - `write` writes whole and returns True, and returns False with the file untouched when the text is unchanged;\n  - an unwritable folder raises `SESpecScreenshotUnwritable` and leaves the old file unchanged.\n- `TestScreenshotSources`:\n  - `digest` is `sha256:` and 64 hex digits;\n  - it is the same for the same inputs;\n  - it changes when the mock-up's bytes, the device size, scale or mobile flag, the theme, or the capture clock, locale or time zone change;\n  - it does not change with `timeout_s`;\n  - a missing mock-up raises `SESpecScreenshotMockupMissing`.\n- `TestScreenshotReport`:\n  - the text lists each result and each problem, then the summary line `Screenshots: <n> written, <n> kept, <n> not captured, <n> failed.`;\n  - the JSON is one document with the keys of the interface.\n  - Use the stand-in console of `tests/module/spec/mockup/report/test_report.py`.\n\nRules: follow AGENT.md, \"Tests\". Use real files in `tmp_path` and no mocks.\n\nInterface (the tests and the code meet on it): New package hscaffold.module.spec.screenshot, its helpers. It uses:\n- ScreenshotManifest(version: int = 1, entries: List[ScreenshotEntry] = []) with entry(path) and with_entries(entries), from hscaffold.model.module.spec.screenshot.manifest.manifest;\n- ScreenshotEntry(path, screen, state, persona: Optional[str] = None, device, theme, sources, width_px: int, height_px: int, digest, browser, system), from hscaffold.model.module.spec.screenshot.manifest.entry.entry;\n- ScreenshotResult(path, screen, state, persona: Optional[str] = None, device, theme, outcome: ScreenshotOutcome, message: Optional[str] = None), from hscaffold.model.module.spec.screenshot.result.result;\n- ScreenshotOutcome (FAILED \"failed\", KEPT \"kept\", NOT_CAPTURED \"not-captured\", WRITTEN \"written\") and ScreenshotReportFormat (JSON \"json\", TEXT \"text\"), from hscaffold.model.module.spec.screenshot.enums;\n- DeviceConfig from hscaffold.model.core.config.interface.device.config;\n- CaptureConfig(clock: str = \"2026-01-15T09:00:00Z\", locale: str = \"en\", timezone: str = \"UTC\", timeout_s: int = 30) from hscaffold.model.core.config.interface.capture.config;\n- TerminalConsole from hscaffold.core.terminal.output.console.console.\n\n1. hscaffold.module.spec.screenshot.exception (re-exports, sorted __all__), defined in spec_screenshot_errors.py. Each error is built as Exc(cause: str, action: str):\n   class SESpecScreenshotError(SESpecError)   (SESpecError from hscaffold.module.spec.exception), EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n   class SESpecScreenshotManifestUnreadable(SESpecScreenshotError), EXIT_CODE = ExitCode.FAILURE\n   class SESpecScreenshotMockupMissing(SESpecScreenshotError), EXIT_CODE = ExitCode.FAILURE\n   class SESpecScreenshotUnwritable(SESpecScreenshotError), EXIT_CODE = ExitCode.FAILURE\n2. hscaffold.module.spec.screenshot.file.file: class ScreenshotFile, a PNG written whole or not at all\n   STAGING_SUFFIX: ClassVar[str] = \".staging.png\"\n   def __init__(self, logger: Optional[Logger] = None) -> None\n   def staging(self, path: Path) -> Path   (path.parent / (\".\" + path.stem + STAGING_SUFFIX))\n   def publish(self, staging: Path, path: Path) -> bool   (creates the parent folders; when `path` already holds the same bytes, removes `staging` and returns False; else moves `staging` onto `path` with os.replace and returns True; on OSError, removes `staging` and raises SESpecScreenshotUnwritable)\n   def discard(self, path: Path) -> None   (removes the file; a missing file is fine)\n3. hscaffold.module.spec.screenshot.manifest.manifest: class ScreenshotManifestFile, which reads and writes gui-manifest.json\n   NAME: ClassVar[str] = \"gui-manifest.json\"\n   def __init__(self, logger: Optional[Logger] = None) -> None\n   def path(self, folder: Path) -> Path   (folder / NAME)\n   def read(self, path: Path) -> ScreenshotManifest   (a missing file gives ScreenshotManifest(); unreadable or invalid JSON raises SESpecScreenshotManifestUnreadable)\n   def render(self, manifest: ScreenshotManifest) -> str   (json.dumps of model_dump(mode=\"json\", by_alias=True), sort_keys=True, indent=2, entries sorted by path, ending in \"\\n\"; no date and no host)\n   def write(self, path: Path, manifest: ScreenshotManifest) -> bool   (returns False and writes nothing when the file already holds the rendered text; else writes it whole through a staging file and os.replace, and returns True; raises SESpecScreenshotUnwritable, the old file unchanged)\n4. hscaffold.module.spec.screenshot.source.source: class ScreenshotSources\n   def __init__(self, logger: Optional[Logger] = None) -> None\n   def digest(self, mockup: Path, device: DeviceConfig, theme: str, capture: CaptureConfig) -> str   (\"sha256:\" and the hex SHA-256 of the mock-up's bytes, the device's name, width_px, height_px, scale_factor and mobile, the theme, and capture.clock, capture.locale and capture.timezone; never timeout_s, the engine version, a date or the machine; raises SESpecScreenshotMockupMissing when `mockup` is not a file)\n5. hscaffold.module.spec.screenshot.report.report: class ScreenshotReport\n   def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n   def write_screenshots(self, results: Sequence[ScreenshotResult], problems: Sequence[str], report_format: ScreenshotReportFormat) -> None\n     - TEXT: one line per result, \"<outcome value> <path>\", then \": <message>\" when there is one; one line per problem; then \"Screenshots: <n> written, <n> kept, <n> not captured, <n> failed.\"\n     - JSON: one document {\"screenshots\": [result.model_dump(mode=\"json\", by_alias=True), ...], \"problems\": [...], \"written\": n, \"kept\": n, \"not-captured\": n, \"failed\": n}, sort_keys=True, indent=2",
    "done_when": "`uv run pytest tests/module/spec/screenshot/exception tests/module/spec/screenshot/file tests/module/spec/screenshot/manifest tests/module/spec/screenshot/source tests/module/spec/screenshot/report -n 2` collects the tests and they fail only because `hscaffold.module.spec.screenshot` does not exist yet. `uv run ruff check` and `uv run ruff format --check` pass on the five files.",
    "interface": "New package hscaffold.module.spec.screenshot, its helpers. It uses:\n- ScreenshotManifest(version: int = 1, entries: List[ScreenshotEntry] = []) with entry(path) and with_entries(entries), from hscaffold.model.module.spec.screenshot.manifest.manifest;\n- ScreenshotEntry(path, screen, state, persona: Optional[str] = None, device, theme, sources, width_px: int, height_px: int, digest, browser, system), from hscaffold.model.module.spec.screenshot.manifest.entry.entry;\n- ScreenshotResult(path, screen, state, persona: Optional[str] = None, device, theme, outcome: ScreenshotOutcome, message: Optional[str] = None), from hscaffold.model.module.spec.screenshot.result.result;\n- ScreenshotOutcome (FAILED \"failed\", KEPT \"kept\", NOT_CAPTURED \"not-captured\", WRITTEN \"written\") and ScreenshotReportFormat (JSON \"json\", TEXT \"text\"), from hscaffold.model.module.spec.screenshot.enums;\n- DeviceConfig from hscaffold.model.core.config.interface.device.config;\n- CaptureConfig(clock: str = \"2026-01-15T09:00:00Z\", locale: str = \"en\", timezone: str = \"UTC\", timeout_s: int = 30) from hscaffold.model.core.config.interface.capture.config;\n- TerminalConsole from hscaffold.core.terminal.output.console.console.\n\n1. hscaffold.module.spec.screenshot.exception (re-exports, sorted __all__), defined in spec_screenshot_errors.py. Each error is built as Exc(cause: str, action: str):\n   class SESpecScreenshotError(SESpecError)   (SESpecError from hscaffold.module.spec.exception), EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n   class SESpecScreenshotManifestUnreadable(SESpecScreenshotError), EXIT_CODE = ExitCode.FAILURE\n   class SESpecScreenshotMockupMissing(SESpecScreenshotError), EXIT_CODE = ExitCode.FAILURE\n   class SESpecScreenshotUnwritable(SESpecScreenshotError), EXIT_CODE = ExitCode.FAILURE\n2. hscaffold.module.spec.screenshot.file.file: class ScreenshotFile, a PNG written whole or not at all\n   STAGING_SUFFIX: ClassVar[str] = \".staging.png\"\n   def __init__(self, logger: Optional[Logger] = None) -> None\n   def staging(self, path: Path) -> Path   (path.parent / (\".\" + path.stem + STAGING_SUFFIX))\n   def publish(self, staging: Path, path: Path) -> bool   (creates the parent folders; when `path` already holds the same bytes, removes `staging` and returns False; else moves `staging` onto `path` with os.replace and returns True; on OSError, removes `staging` and raises SESpecScreenshotUnwritable)\n   def discard(self, path: Path) -> None   (removes the file; a missing file is fine)\n3. hscaffold.module.spec.screenshot.manifest.manifest: class ScreenshotManifestFile, which reads and writes gui-manifest.json\n   NAME: ClassVar[str] = \"gui-manifest.json\"\n   def __init__(self, logger: Optional[Logger] = None) -> None\n   def path(self, folder: Path) -> Path   (folder / NAME)\n   def read(self, path: Path) -> ScreenshotManifest   (a missing file gives ScreenshotManifest(); unreadable or invalid JSON raises SESpecScreenshotManifestUnreadable)\n   def render(self, manifest: ScreenshotManifest) -> str   (json.dumps of model_dump(mode=\"json\", by_alias=True), sort_keys=True, indent=2, entries sorted by path, ending in \"\\n\"; no date and no host)\n   def write(self, path: Path, manifest: ScreenshotManifest) -> bool   (returns False and writes nothing when the file already holds the rendered text; else writes it whole through a staging file and os.replace, and returns True; raises SESpecScreenshotUnwritable, the old file unchanged)\n4. hscaffold.module.spec.screenshot.source.source: class ScreenshotSources\n   def __init__(self, logger: Optional[Logger] = None) -> None\n   def digest(self, mockup: Path, device: DeviceConfig, theme: str, capture: CaptureConfig) -> str   (\"sha256:\" and the hex SHA-256 of the mock-up's bytes, the device's name, width_px, height_px, scale_factor and mobile, the theme, and capture.clock, capture.locale and capture.timezone; never timeout_s, the engine version, a date or the machine; raises SESpecScreenshotMockupMissing when `mockup` is not a file)\n5. hscaffold.module.spec.screenshot.report.report: class ScreenshotReport\n   def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n   def write_screenshots(self, results: Sequence[ScreenshotResult], problems: Sequence[str], report_format: ScreenshotReportFormat) -> None\n     - TEXT: one line per result, \"<outcome value> <path>\", then \": <message>\" when there is one; one line per problem; then \"Screenshots: <n> written, <n> kept, <n> not captured, <n> failed.\"\n     - JSON: one document {\"screenshots\": [result.model_dump(mode=\"json\", by_alias=True), ...], \"problems\": [...], \"written\": n, \"kept\": n, \"not-captured\": n, \"failed\": n}, sort_keys=True, indent=2",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: SpecScreenshots flow, the acceptance criteria",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/screenshot/conftest.py",
      "tests/module/spec/screenshot/helpers.py",
      "tests/module/spec/screenshot/test_screenshot.py"
    ],
    "brief": "Write the end-to-end tests of the flow `SpecScreenshots`, which carries the acceptance criteria of T3.11.\n\nSpecifications:\n- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`: the main, alternative and error flows.\n- BR-F10-01 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md`.\n- BR-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md`.\n- BR-F10-06 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md`.\n- E-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md`: the file name.\n- REQ-T12-03 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md`.\n- REQ-T12-04 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md`.\n- REQ-T12-05 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md`.\n- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`.\n\nSet up the project as `tests/module/spec/mockup/conftest.py` and `tests/module/spec/mockup/helpers.py` do; import their helpers by full path where they fit. Put the rest in `tests/module/spec/screenshot/helpers.py` and `conftest.py`:\n- a real project in `tmp_path` with `harness.yaml`, `modules.specs` true;\n- a `gui` with one web interface, the devices `mobile` (`mobile: true`, 390x844) and `desktop` (800x600), the themes `light` and `dark`, and `gui.states` `[normal, empty, error]`;\n- two screen pages with those three states;\n- the 12 mock-up HTML files at the paths `SpecMockups.targets` gives. Each page styles `prefers-color-scheme: dark` and holds only fictional data;\n- a `chromium` fixture that skips when Playwright or its Chromium is missing, as `tests/module/spec/mockup/browser/conftest.py` does.\n\nIn `TestSpecScreenshots` (`test_screenshot.py`), one test per criterion of `docs/tickets/T3.11/TICKET.md`:\n1. 24 PNG files exist, at `<folder>/<owner>/<stem>-<state>-<device>-<theme>.png`, and the manifest holds 24 entries. The result is `SUCCESS`.\n2. A second run changes no file: the same bytes and the same `st_mtime_ns` for the PNG files and `gui-manifest.json`. Every result is `kept`.\n3. Changing one mock-up redraws only its 2 screenshots, one per theme: 2 `written`, 22 `kept`.\n4. The mobile PNG is 390 pixels wide.\n5. The dark PNG differs from the light one and its first pixel is dark. Decode it with `zlib`.\n7. An interface `kind: desktop`, `engine: native` gives `not-captured` results, no PNG, and `SUCCESS`.\n8. With no `gui` interface: the off message is printed, nothing is written, and the result is `SUCCESS`.\n9. A `browser_path` that does not exist raises `SECaptureUnavailableError`, whose `EXIT_CODE` is `USAGE`. No Chromium is needed for this one.\n10. A mock-up showing a real-looking email address gives a `failed` result for its screenshots, no PNG of it, and `FAILURE`.\n\nAlso cover:\n- `--device` and `--theme` filters keep only those screenshots;\n- `force` redraws every one;\n- a missing mock-up file is a problem that names the state, the others are still taken, and the result is `FAILURE`;\n- `gui.screenshots.folder` is honoured.\n\nCriterion 6, the three systems, is covered by CI running these tests on Windows, macOS and Linux. Use `pathlib` and nothing specific to one system.\n\nRules:\n- Follow AGENT.md, \"Tests\".\n- No async test: coroutines run through `asyncio.run`.\n- One test class in the file.\n- No mocks.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.screenshot.screenshot: class SpecScreenshots(SpecFlow), which takes the screenshot of every mock-up (UC-F10-04)   (SpecFlow from hscaffold.module.spec.flow)\n   COMMAND: ClassVar[str] = \"hscaffold spec gui screenshots\"\n   DEFAULT_SCREENSHOTS: ClassVar[str] = \"04-ux/screenshots\"\n   OFF_MESSAGE: ClassVar[str] = \"Screenshots: off, no graphical interface is declared in harness.yaml.\"\n   NATIVE_MESSAGE: ClassVar[str] = \"not captured: native toolkit, see Q13\"\n   def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, screen: Optional[str] = None, device: Optional[str] = None, theme: Optional[str] = None, force: bool = False, report_format: ScreenshotReportFormat = ScreenshotReportFormat.TEXT, browser_path: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n   def screenshots_folder(self, config: HarnessConfig) -> str   (gui.screenshots.folder when set, else f\"{self.folder}/{DEFAULT_SCREENSHOTS}\")\n   def capture_config(self, config: HarnessConfig) -> CaptureConfig   (gui.capture when set, else CaptureConfig.model_validate({}))\n   def screenshot_targets(self, config: HarnessConfig, states: Sequence[ScreenState]) -> Tuple[List[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], List[str]]\n     - starts from SpecMockups(roots, engine_version, folder, screen=self.screen).targets(config, states) (hscaffold.module.spec.mockup.mockup) and keeps its problems\n     - keeps a mock-up only when its device passes --device; takes each theme of its interface that passes --theme\n     - path f\"{screenshots_folder}/{state.owner}/{persona.lower() + '/' if persona else ''}{Path(state.page).stem}-{state.state}-{device}-{theme}.png\"; origin CaptureOrigin.MOCK_UP; mockup = the mock-up's path; sources = ScreenshotSources().digest(root / mockup.path, device, theme, capture_config(config))\n     - a mock-up whose file is missing adds the problem f\"{state.page}:{state.line}: The mock-up {mockup.path} of {screen} {state} is missing.\" and gives no target\n   def screenshots(self) -> ExitCode\n     - gui absent or not declared: writes OFF_MESSAGE to the console, writes no file, returns ExitCode.SUCCESS\n     - checks the browser first: asyncio.run(BrowserCaptureFactory([], browser_path).create().execute()); an SECaptureUnavailableError propagates (EXIT_CODE USAGE, exit 2)\n     - reads the states with ScreenStateReader(root, folder).states(gui.states) and the manifest with ScreenshotManifestFile at <screenshots folder>/gui-manifest.json\n     - each target: KEPT when not force, its PNG exists and manifest.entry(path).sources equals its sources. NOT_CAPTURED, with NATIVE_MESSAGE, no file and no failure, when its interface is kind desktop with engine None or NATIVE, or when BrowserCapture.capabilities().fits(kind, engine, MOCK_UP) is False; the engine is `browser` for web and mobile with no engine. Every other target becomes a CaptureRequest (clock, locale, timezone and timeout_s from capture_config; output = ScreenshotFile().staging(final path)), all captured by one BrowserCaptureFactory(requests, browser_path, os.cpu_count() or 1).create().execute()\n     - a CaptureResult is published with ScreenshotFile().publish(staging, final): WRITTEN when it returns True, KEPT when it returns False; its manifest entry is set from the result (width_px, height_px, digest, browser, system, sources). An SECaptureError outcome is FAILED with its cause as message, and its staging file is discarded\n     - writes the manifest once at the end with ScreenshotManifestFile().write (nothing changes when nothing did)\n     - ScreenshotReport(console).write_screenshots(results, problems, report_format)\n     - returns ExitCode.FAILURE when a result is FAILED or a mock-up is missing, else ExitCode.SUCCESS\n     - Raises: SELifecycleConfigRefused, SESpecModuleOff, SESpecFolderInvalid, SECaptureUnavailableError, SESpecScreenshotManifestUnreadable, SESpecScreenshotUnwritable (manifest)\nUses:\n- ScreenshotOutcome and ScreenshotReportFormat (hscaffold.model.module.spec.screenshot.enums);\n- Screenshot (hscaffold.model.module.spec.screenshot.screenshot);\n- ScreenshotFile, ScreenshotManifestFile, ScreenshotSources and ScreenshotReport (hscaffold.module.spec.screenshot.file.file, .manifest.manifest, .source.source, .report.report);\n- BrowserCapture and BrowserCaptureFactory (hscaffold.module.spec.capture.browser.browser and .browser.factory.factory);\n- SECaptureUnavailableError (hscaffold.module.spec.capture.exception);\n- CaptureConfig (hscaffold.model.core.config.interface.capture.config);\n- InterfaceEngine (hscaffold.model.core.config.interface.enums).",
    "done_when": "`uv run pytest tests/module/spec/screenshot/test_screenshot.py -n 2` collects the tests and they fail only because `hscaffold.module.spec.screenshot.screenshot` does not exist yet. `uv run ruff check` and `uv run ruff format --check` pass on the three files.",
    "interface": "hscaffold.module.spec.screenshot.screenshot: class SpecScreenshots(SpecFlow), which takes the screenshot of every mock-up (UC-F10-04)   (SpecFlow from hscaffold.module.spec.flow)\n   COMMAND: ClassVar[str] = \"hscaffold spec gui screenshots\"\n   DEFAULT_SCREENSHOTS: ClassVar[str] = \"04-ux/screenshots\"\n   OFF_MESSAGE: ClassVar[str] = \"Screenshots: off, no graphical interface is declared in harness.yaml.\"\n   NATIVE_MESSAGE: ClassVar[str] = \"not captured: native toolkit, see Q13\"\n   def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, screen: Optional[str] = None, device: Optional[str] = None, theme: Optional[str] = None, force: bool = False, report_format: ScreenshotReportFormat = ScreenshotReportFormat.TEXT, browser_path: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n   def screenshots_folder(self, config: HarnessConfig) -> str   (gui.screenshots.folder when set, else f\"{self.folder}/{DEFAULT_SCREENSHOTS}\")\n   def capture_config(self, config: HarnessConfig) -> CaptureConfig   (gui.capture when set, else CaptureConfig.model_validate({}))\n   def screenshot_targets(self, config: HarnessConfig, states: Sequence[ScreenState]) -> Tuple[List[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], List[str]]\n     - starts from SpecMockups(roots, engine_version, folder, screen=self.screen).targets(config, states) (hscaffold.module.spec.mockup.mockup) and keeps its problems\n     - keeps a mock-up only when its device passes --device; takes each theme of its interface that passes --theme\n     - path f\"{screenshots_folder}/{state.owner}/{persona.lower() + '/' if persona else ''}{Path(state.page).stem}-{state.state}-{device}-{theme}.png\"; origin CaptureOrigin.MOCK_UP; mockup = the mock-up's path; sources = ScreenshotSources().digest(root / mockup.path, device, theme, capture_config(config))\n     - a mock-up whose file is missing adds the problem f\"{state.page}:{state.line}: The mock-up {mockup.path} of {screen} {state} is missing.\" and gives no target\n   def screenshots(self) -> ExitCode\n     - gui absent or not declared: writes OFF_MESSAGE to the console, writes no file, returns ExitCode.SUCCESS\n     - checks the browser first: asyncio.run(BrowserCaptureFactory([], browser_path).create().execute()); an SECaptureUnavailableError propagates (EXIT_CODE USAGE, exit 2)\n     - reads the states with ScreenStateReader(root, folder).states(gui.states) and the manifest with ScreenshotManifestFile at <screenshots folder>/gui-manifest.json\n     - each target: KEPT when not force, its PNG exists and manifest.entry(path).sources equals its sources. NOT_CAPTURED, with NATIVE_MESSAGE, no file and no failure, when its interface is kind desktop with engine None or NATIVE, or when BrowserCapture.capabilities().fits(kind, engine, MOCK_UP) is False; the engine is `browser` for web and mobile with no engine. Every other target becomes a CaptureRequest (clock, locale, timezone and timeout_s from capture_config; output = ScreenshotFile().staging(final path)), all captured by one BrowserCaptureFactory(requests, browser_path, os.cpu_count() or 1).create().execute()\n     - a CaptureResult is published with ScreenshotFile().publish(staging, final): WRITTEN when it returns True, KEPT when it returns False; its manifest entry is set from the result (width_px, height_px, digest, browser, system, sources). An SECaptureError outcome is FAILED with its cause as message, and its staging file is discarded\n     - writes the manifest once at the end with ScreenshotManifestFile().write (nothing changes when nothing did)\n     - ScreenshotReport(console).write_screenshots(results, problems, report_format)\n     - returns ExitCode.FAILURE when a result is FAILED or a mock-up is missing, else ExitCode.SUCCESS\n     - Raises: SELifecycleConfigRefused, SESpecModuleOff, SESpecFolderInvalid, SECaptureUnavailableError, SESpecScreenshotManifestUnreadable, SESpecScreenshotUnwritable (manifest)\nUses:\n- ScreenshotOutcome and ScreenshotReportFormat (hscaffold.model.module.spec.screenshot.enums);\n- Screenshot (hscaffold.model.module.spec.screenshot.screenshot);\n- ScreenshotFile, ScreenshotManifestFile, ScreenshotSources and ScreenshotReport (hscaffold.module.spec.screenshot.file.file, .manifest.manifest, .source.source, .report.report);\n- BrowserCapture and BrowserCaptureFactory (hscaffold.module.spec.capture.browser.browser and .browser.factory.factory);\n- SECaptureUnavailableError (hscaffold.module.spec.capture.exception);\n- CaptureConfig (hscaffold.model.core.config.interface.capture.config);\n- InterfaceEngine (hscaffold.model.core.config.interface.enums).",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: the hscaffold spec gui screenshots command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/spec/screenshot/test_command.py"
    ],
    "brief": "Write the tests of the command `hscaffold spec gui screenshots`.\n\nSpecifications:\n- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`: the trigger, \"Commands and configuration\", and error flow 4b.\n- BR-F10-01 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md`.\n- `docs/specs/03-technical/repository-layout.md`: a command class holds no logic and calls a module.\n\nMirror `tests/command/spec/mockup/test_command.py`: `CliRunner` on `HscaffoldCommand`, a `harness.yaml` written in `tmp_path`, and the same environment. Read `src/hscaffold/command/hscaffold.py` but do not change it.\n\nIn one class, `TestSpecScreenshotsCommand`:\n- `hscaffold spec gui --help` lists `screenshots` beside `mockups`;\n- `hscaffold spec gui screenshots --help` lists `--screen`, `--device`, `--theme`, `--force`, `--format` and `--folder`;\n- with no `gui` interface it prints the off message and exits 0 (criterion 8);\n- the options reach `SpecScreenshots`: patch `SpecScreenshots.screenshots` with `monkeypatch` to record `self.screen`, `self.device`, `self.theme`, `self.force` and `self.report_format`, and return `ExitCode.SUCCESS`, as the mock-up command test does;\n- when `SpecScreenshots.screenshots` raises `SECaptureUnavailableError(BrowserCapture.UNAVAILABLE_CAUSE, BrowserCapture.UNAVAILABLE_ACTION)`, the command exits 2 and prints the cause, which names the browser, and the install action (criterion 9);\n- `ExitCode.FAILURE` gives exit 1;\n- `--format` refuses a value other than `text` or `json` with exit 2.\n\nRules: follow AGENT.md, \"Tests\". Patch with `monkeypatch` only, never `unittest.mock`.\n\nInterface (the tests and the code meet on it): hscaffold.command.spec.screenshots: class SpecScreenshotsCommand(LifecycleCommand), the command class of `hscaffold spec gui screenshots`; it holds no logic and calls SpecScreenshots   (LifecycleCommand from hscaffold.command.lifecycle.lifecycle, PackageVersion from hscaffold.core.terminal.version.version)\n   NAME: ClassVar[str] = \"screenshots\"\n   HELP: ClassVar[str] = \"Take the screenshot of every mock-up at each device and theme.\"\n   SCREEN_HELP: ClassVar[str]\n   DEVICE_HELP: ClassVar[str]\n   THEME_HELP: ClassVar[str]\n   FORCE_HELP: ClassVar[str]\n   FORMAT_HELP: ClassVar[str]\n   FOLDER_HELP: ClassVar[str]\n   def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n   def callback(self) -> Callable[..., None]   (returns self.screenshots)\n   def register(self, app: typer.Typer) -> None   (app is the `gui` group: app.command(name=self.NAME, help=self.HELP)(self.screenshots))\n   def screenshots(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option(\"--screen\", help=SpecScreenshotsCommand.SCREEN_HELP)] = None, device: Annotated[Optional[str], typer.Option(\"--device\", help=SpecScreenshotsCommand.DEVICE_HELP)] = None, theme: Annotated[Optional[str], typer.Option(\"--theme\", help=SpecScreenshotsCommand.THEME_HELP)] = None, force: Annotated[bool, typer.Option(\"--force\", help=SpecScreenshotsCommand.FORCE_HELP)] = False, report_format: Annotated[ScreenshotReportFormat, typer.Option(\"--format\", help=SpecScreenshotsCommand.FORMAT_HELP)] = ScreenshotReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecScreenshotsCommand.FOLDER_HELP)] = None) -> None\n     body: code = SpecScreenshots(self._roots(), self.version.read(), folder, screen, device, theme, force, report_format).screenshots(); self._leave(ctx, code)\n     exit codes: 0 when every screenshot is written, kept or not captured, or the capability is off; 1 when one failed; 2 when there is no browser, harness.yaml cannot be used, or the usage is wrong\nhscaffold.command.spec.mockups.SpecMockupsCommand.register(self, app: typer.Typer) -> None: unchanged signature; it also calls SpecScreenshotsCommand(version=self.version).register(group) on the `gui` group, so `hscaffold spec gui screenshots` runs.\nUses SpecScreenshots (hscaffold.module.spec.screenshot.screenshot), ScreenshotReportFormat (hscaffold.model.module.spec.screenshot.enums), and BrowserCapture.UNAVAILABLE_CAUSE / UNAVAILABLE_ACTION with SECaptureUnavailableError (hscaffold.module.spec.capture.browser.browser, hscaffold.module.spec.capture.exception).",
    "done_when": "`uv run pytest tests/command/spec/screenshot -n 2` collects the tests and they fail only because `hscaffold.command.spec.screenshots` and the `screenshots` sub-command do not exist yet. `uv run ruff check` and `uv run ruff format --check` pass on the file.",
    "interface": "hscaffold.command.spec.screenshots: class SpecScreenshotsCommand(LifecycleCommand), the command class of `hscaffold spec gui screenshots`; it holds no logic and calls SpecScreenshots   (LifecycleCommand from hscaffold.command.lifecycle.lifecycle, PackageVersion from hscaffold.core.terminal.version.version)\n   NAME: ClassVar[str] = \"screenshots\"\n   HELP: ClassVar[str] = \"Take the screenshot of every mock-up at each device and theme.\"\n   SCREEN_HELP: ClassVar[str]\n   DEVICE_HELP: ClassVar[str]\n   THEME_HELP: ClassVar[str]\n   FORCE_HELP: ClassVar[str]\n   FORMAT_HELP: ClassVar[str]\n   FOLDER_HELP: ClassVar[str]\n   def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n   def callback(self) -> Callable[..., None]   (returns self.screenshots)\n   def register(self, app: typer.Typer) -> None   (app is the `gui` group: app.command(name=self.NAME, help=self.HELP)(self.screenshots))\n   def screenshots(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option(\"--screen\", help=SpecScreenshotsCommand.SCREEN_HELP)] = None, device: Annotated[Optional[str], typer.Option(\"--device\", help=SpecScreenshotsCommand.DEVICE_HELP)] = None, theme: Annotated[Optional[str], typer.Option(\"--theme\", help=SpecScreenshotsCommand.THEME_HELP)] = None, force: Annotated[bool, typer.Option(\"--force\", help=SpecScreenshotsCommand.FORCE_HELP)] = False, report_format: Annotated[ScreenshotReportFormat, typer.Option(\"--format\", help=SpecScreenshotsCommand.FORMAT_HELP)] = ScreenshotReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecScreenshotsCommand.FOLDER_HELP)] = None) -> None\n     body: code = SpecScreenshots(self._roots(), self.version.read(), folder, screen, device, theme, force, report_format).screenshots(); self._leave(ctx, code)\n     exit codes: 0 when every screenshot is written, kept or not captured, or the capability is off; 1 when one failed; 2 when there is no browser, harness.yaml cannot be used, or the usage is wrong\nhscaffold.command.spec.mockups.SpecMockupsCommand.register(self, app: typer.Typer) -> None: unchanged signature; it also calls SpecScreenshotsCommand(version=self.version).register(group) on the `gui` group, so `hscaffold spec gui screenshots` runs.\nUses SpecScreenshots (hscaffold.module.spec.screenshot.screenshot), ScreenshotReportFormat (hscaffold.model.module.spec.screenshot.enums), and BrowserCapture.UNAVAILABLE_CAUSE / UNAVAILABLE_ACTION with SECaptureUnavailableError (hscaffold.module.spec.capture.browser.browser, hscaffold.module.spec.capture.exception).",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Implement gui.capture and the interface engine key",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/core/config/interface/enums.py",
      "src/hscaffold/model/core/config/interface/config.py",
      "src/hscaffold/model/core/config/interface/exception/__init__.py",
      "src/hscaffold/model/core/config/interface/exception/interface_config_exceptions.py",
      "src/hscaffold/model/core/config/interface/capture/__init__.py",
      "src/hscaffold/model/core/config/interface/capture/config.py",
      "src/hscaffold/model/core/config/interface/capture/exception/__init__.py",
      "src/hscaffold/model/core/config/interface/capture/exception/capture_config_exceptions.py",
      "src/hscaffold/model/core/config/interface/gui/config.py",
      "tests/model/core/config/harness/config/test_config.py"
    ],
    "brief": "Add the `harness.yaml` keys `gui.capture` and `gui.interfaces[].engine` to the config models, exactly as the interface pins them, so that K01's tests pass.\n\nSpecifications:\n- E-F10-01 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md`: the `gui.capture.*` keys and their defaults.\n- REQ-T12-04 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md`: `engine`, Proposed.\n- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`.\n- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`.\n\nWhat to do:\n- Write `CaptureConfig` the way `DeviceConfig` (`interface/device/config.py`) and `PictureConfig` are written: a `HarnessSection`, kebab-case keys by alias, `Field(description=...)`, `validate_<field>` in `mode=\"before\"`, and messages as `Invalid gui.capture.<key>: {value!r}.` plus an action.\n- Keep the enums of `enums.py` sorted by name.\n- Keep the exception file with its base first and the rest in name order, re-exported by a sorted `__all__`.\n\nRules:\n- AGENT.md: models never log, no `@classmethod`, Google docstrings with `Attributes:` listing the constants, British English.\n- Do not change `src/hscaffold/model/core/config/harness/config/config.py`: `GuiConfig` is all this task needs.\n- In `tests/model/core/config/harness/config/test_config.py` (plan change approved by the person, now that T6.08 is merged), `test_the_gui_capture_and_adopt_keys_are_unknown_for_now` keeps only `adopt` as the unknown key, and a new test checks that `gui.capture` is accepted.\n\nInterface (the tests and the code meet on it): Extends hscaffold.model.core.config.interface and adds hscaffold.model.core.config.interface.capture. Every exception is built as Exc(cause: str, action: str), like every SEInvalidModelException.\n\n1. hscaffold.model.core.config.interface.enums: add, before InterfaceKind (sorted by name):\n   @unique class InterfaceEngine(StrEnum): BROWSER = \"browser\"; ELECTRON = \"electron\"; NATIVE = \"native\"; TAURI = \"tauri\"\n2. hscaffold.model.core.config.interface.config.InterfaceConfig(HarnessSection): new field\n   engine: Optional[InterfaceEngine] = Field(default=None, description=\"The engine that shows its screens.\")   (key `engine`)\n   validator validate_engine(cls, value: JsonValue) -> JsonValue, mode=\"before\": None stays None; a member, or a stripped string equal to a member's value, is accepted; anything else raises SEInterfaceConfigInvalidEngine.\n3. hscaffold.model.core.config.interface.exception: new class SEInterfaceConfigInvalidEngine(SEInvalidInterfaceConfigException), in interface_config_exceptions.py in name order, re-exported in the sorted __all__.\n4. hscaffold.model.core.config.interface.capture.config: class CaptureConfig(HarnessSection), the `gui.capture` section\n   SECTION: ClassVar[str] = \"gui.capture\"\n   CLOCK_PATTERN: ClassVar[str] = r\"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$\"\n   LOCALE_PATTERN: ClassVar[str] = r\"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$\"\n   TIMEZONE_PATTERN: ClassVar[str] = r\"^[A-Za-z][A-Za-z0-9_+-]*(/[A-Za-z0-9_+-]+)*$\"\n   TIMEOUT_S_MIN: ClassVar[int] = 1\n   clock: str = \"2026-01-15T09:00:00Z\"   (key `clock`)\n   locale: str = \"en\"   (key `locale`)\n   timezone: str = \"UTC\"   (key `timezone`)\n   timeout_s: int = 30   (key `timeout-s`)\n   validators validate_clock, validate_locale, validate_timezone, validate_timeout_s (mode=\"before\", (cls, value: JsonValue) -> JsonValue): None becomes the default; a string is stripped and must match its pattern; timeout_s is an int, never a bool, at least TIMEOUT_S_MIN. Each raises its own exception below.\n5. hscaffold.model.core.config.interface.capture.exception (re-exports, sorted __all__), defined in capture_config_exceptions.py:\n   SEInvalidCaptureConfigException(SEInvalidModelException) first, then SECaptureConfigInvalidClock, SECaptureConfigInvalidLocale, SECaptureConfigInvalidTimeoutS, SECaptureConfigInvalidTimezone, each a subclass of SEInvalidCaptureConfigException.\n6. hscaffold.model.core.config.interface.gui.config.GuiConfig(HarnessSection): new field\n   capture: Optional[CaptureConfig] = Field(default=None, description=\"The capture settings, absent unless written.\")   (key `capture` under `gui`; a mapping is validated as CaptureConfig, an unknown key in it is refused like any HarnessSection)",
    "done_when": "`uv run pytest tests/model/core/config -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/core/config/interface` and `uv run mypy src/hscaffold/model/core/config/interface` print no error.",
    "interface": "Extends hscaffold.model.core.config.interface and adds hscaffold.model.core.config.interface.capture. Every exception is built as Exc(cause: str, action: str), like every SEInvalidModelException.\n\n1. hscaffold.model.core.config.interface.enums: add, before InterfaceKind (sorted by name):\n   @unique class InterfaceEngine(StrEnum): BROWSER = \"browser\"; ELECTRON = \"electron\"; NATIVE = \"native\"; TAURI = \"tauri\"\n2. hscaffold.model.core.config.interface.config.InterfaceConfig(HarnessSection): new field\n   engine: Optional[InterfaceEngine] = Field(default=None, description=\"The engine that shows its screens.\")   (key `engine`)\n   validator validate_engine(cls, value: JsonValue) -> JsonValue, mode=\"before\": None stays None; a member, or a stripped string equal to a member's value, is accepted; anything else raises SEInterfaceConfigInvalidEngine.\n3. hscaffold.model.core.config.interface.exception: new class SEInterfaceConfigInvalidEngine(SEInvalidInterfaceConfigException), in interface_config_exceptions.py in name order, re-exported in the sorted __all__.\n4. hscaffold.model.core.config.interface.capture.config: class CaptureConfig(HarnessSection), the `gui.capture` section\n   SECTION: ClassVar[str] = \"gui.capture\"\n   CLOCK_PATTERN: ClassVar[str] = r\"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$\"\n   LOCALE_PATTERN: ClassVar[str] = r\"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$\"\n   TIMEZONE_PATTERN: ClassVar[str] = r\"^[A-Za-z][A-Za-z0-9_+-]*(/[A-Za-z0-9_+-]+)*$\"\n   TIMEOUT_S_MIN: ClassVar[int] = 1\n   clock: str = \"2026-01-15T09:00:00Z\"   (key `clock`)\n   locale: str = \"en\"   (key `locale`)\n   timezone: str = \"UTC\"   (key `timezone`)\n   timeout_s: int = 30   (key `timeout-s`)\n   validators validate_clock, validate_locale, validate_timezone, validate_timeout_s (mode=\"before\", (cls, value: JsonValue) -> JsonValue): None becomes the default; a string is stripped and must match its pattern; timeout_s is an int, never a bool, at least TIMEOUT_S_MIN. Each raises its own exception below.\n5. hscaffold.model.core.config.interface.capture.exception (re-exports, sorted __all__), defined in capture_config_exceptions.py:\n   SEInvalidCaptureConfigException(SEInvalidModelException) first, then SECaptureConfigInvalidClock, SECaptureConfigInvalidLocale, SECaptureConfigInvalidTimeoutS, SECaptureConfigInvalidTimezone, each a subclass of SEInvalidCaptureConfigException.\n6. hscaffold.model.core.config.interface.gui.config.GuiConfig(HarnessSection): new field\n   capture: Optional[CaptureConfig] = Field(default=None, description=\"The capture settings, absent unless written.\")   (key `capture` under `gui`; a mapping is validated as CaptureConfig, an unknown key in it is refused like any HarnessSection)",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "Implement the capture models",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K08"
    ],
    "files": [
      "src/hscaffold/model/module/spec/capture/__init__.py",
      "src/hscaffold/model/module/spec/capture/enums.py",
      "src/hscaffold/model/module/spec/capture/capability/__init__.py",
      "src/hscaffold/model/module/spec/capture/capability/capability.py",
      "src/hscaffold/model/module/spec/capture/capability/exception/__init__.py",
      "src/hscaffold/model/module/spec/capture/capability/exception/capture_capabilities_exceptions.py",
      "src/hscaffold/model/module/spec/capture/request/__init__.py",
      "src/hscaffold/model/module/spec/capture/request/request.py",
      "src/hscaffold/model/module/spec/capture/request/exception/__init__.py",
      "src/hscaffold/model/module/spec/capture/request/exception/capture_request_exceptions.py",
      "src/hscaffold/model/module/spec/capture/result/__init__.py",
      "src/hscaffold/model/module/spec/capture/result/result.py",
      "src/hscaffold/model/module/spec/capture/result/exception/__init__.py",
      "src/hscaffold/model/module/spec/capture/result/exception/capture_result_exceptions.py"
    ],
    "brief": "Create the models of the data the capture interface exchanges, exactly as the interface pins them, so that K02's tests pass.\n\nSpecifications:\n- I-T12-01 `docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md`: \"Data exchanged\" and \"Versioning\".\n- E-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md`.\n- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`.\n\nWhat to do: write them like the models of `src/hscaffold/model/module/spec/mockup/`:\n- one class per file, its exceptions in `<model>_exceptions.py` with the base first, then sorted, re-exported by a sorted `__all__`;\n- `Field(description=...)` and `validate_<field>` in `mode=\"before\"` on every field;\n- messages as `Invalid <field>: {value!r}.` and then the action, one sentence per line, with `# noqa: E501` on the first;\n- the enums of the folder in `enums.py`, sorted, `@unique`, their members under `Attributes:`.\n\nRules: AGENT.md \"Pydantic models\" and \"Models (D37)\". Models import only `hscaffold.model` and `hscaffold.core.exception`, never log, and use no `@classmethod`.\n\nInterface (the tests and the code meet on it): New package hscaffold.model.module.spec.capture. The rules of every model below:\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), populate_by_name=True);\n- every field has a Field(description=...) and a validate_<field>(cls, value: JsonValue) -> JsonValue validator, mode=\"before\", that raises the field's own exception, built as Exc(cause: str, action: str);\n- strings are stripped and an empty one is refused; a bool is refused where a number is expected; None becomes the default when the field has one.\nImports: InterfaceKind and InterfaceEngine from hscaffold.model.core.config.interface.enums, DeviceConfig from hscaffold.model.core.config.interface.device.config.\n\n1. hscaffold.model.module.spec.capture.enums:\n   @unique class CaptureFeature(StrEnum): FULL_PAGE = \"full-page\"; GESTURES = \"gestures\"\n   @unique class CaptureOrigin(StrEnum): APPLICATION = \"application\"; MOCK_UP = \"mock-up\"\n2. hscaffold.model.module.spec.capture.capability.capability: class CaptureCapabilities(BaseModel)\n   VERSION_MAJOR_MIN: ClassVar[int] = 1\n   VERSION_MINOR_MIN: ClassVar[int] = 0\n   version_major: int\n   version_minor: int\n   kinds: List[InterfaceKind]   (non-empty, no repeat)\n   engines: List[InterfaceEngine]   (non-empty, no repeat)\n   origins: List[CaptureOrigin]   (non-empty, no repeat)\n   features: List[CaptureFeature] = []   (no repeat, None -> [])\n   def fits(self, kind: InterfaceKind, engine: InterfaceEngine, origin: CaptureOrigin) -> bool   (True when the kind, the engine and the origin are all listed)\n   hscaffold.model.module.spec.capture.capability.exception (sorted __all__), defined in capture_capabilities_exceptions.py: SEInvalidCaptureCapabilitiesException(SEInvalidModelException), then SECaptureCapabilitiesInvalidEngines, SECaptureCapabilitiesInvalidFeatures, SECaptureCapabilitiesInvalidKinds, SECaptureCapabilitiesInvalidOrigins, SECaptureCapabilitiesInvalidVersionMajor, SECaptureCapabilitiesInvalidVersionMinor (subclasses of the first).\n3. hscaffold.model.module.spec.capture.request.request: class CaptureRequest(BaseModel)\n   TIMEOUT_S_MIN: ClassVar[int] = 1\n   interface: str\n   kind: InterfaceKind\n   engine: InterfaceEngine\n   origin: CaptureOrigin\n   target: str   (the mock-up file to open)\n   screen: str\n   state: str\n   device: DeviceConfig   (a DeviceConfig or a mapping)\n   theme: str\n   locale: str\n   timezone: str\n   clock: str\n   output: str   (the PNG file to write)\n   timeout_s: int   (an int, not a bool, at least TIMEOUT_S_MIN)\n   hscaffold.model.module.spec.capture.request.exception (sorted __all__), defined in capture_request_exceptions.py: SEInvalidCaptureRequestException(SEInvalidModelException), then SECaptureRequestInvalidClock, SECaptureRequestInvalidDevice, SECaptureRequestInvalidEngine, SECaptureRequestInvalidInterface, SECaptureRequestInvalidKind, SECaptureRequestInvalidLocale, SECaptureRequestInvalidOrigin, SECaptureRequestInvalidOutput, SECaptureRequestInvalidScreen, SECaptureRequestInvalidState, SECaptureRequestInvalidTarget, SECaptureRequestInvalidTheme, SECaptureRequestInvalidTimeoutS, SECaptureRequestInvalidTimezone.\n4. hscaffold.model.module.spec.capture.result.result: class CaptureResult(BaseModel)\n   WIDTH_PX_MIN: ClassVar[int] = 1\n   HEIGHT_PX_MIN: ClassVar[int] = 1\n   DURATION_MS_MIN: ClassVar[int] = 0\n   DIGEST_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n   output: str\n   width_px: int\n   height_px: int\n   digest: str\n   browser: str   (the browser's name and version)\n   system: str   (the operating system, such as linux)\n   duration_ms: int\n   blocked_requests: List[str] = []\n   warnings: List[str] = []\n   hscaffold.model.module.spec.capture.result.exception (sorted __all__), defined in capture_result_exceptions.py: SEInvalidCaptureResultException(SEInvalidModelException), then SECaptureResultInvalidBlockedRequests, SECaptureResultInvalidBrowser, SECaptureResultInvalidDigest, SECaptureResultInvalidDurationMs, SECaptureResultInvalidHeightPx, SECaptureResultInvalidOutput, SECaptureResultInvalidSystem, SECaptureResultInvalidWarnings, SECaptureResultInvalidWidthPx.",
    "done_when": "`uv run pytest tests/model/module/spec/capture -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/module/spec/capture` and `uv run mypy src/hscaffold/model/module/spec/capture` print no error.",
    "interface": "New package hscaffold.model.module.spec.capture. The rules of every model below:\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), populate_by_name=True);\n- every field has a Field(description=...) and a validate_<field>(cls, value: JsonValue) -> JsonValue validator, mode=\"before\", that raises the field's own exception, built as Exc(cause: str, action: str);\n- strings are stripped and an empty one is refused; a bool is refused where a number is expected; None becomes the default when the field has one.\nImports: InterfaceKind and InterfaceEngine from hscaffold.model.core.config.interface.enums, DeviceConfig from hscaffold.model.core.config.interface.device.config.\n\n1. hscaffold.model.module.spec.capture.enums:\n   @unique class CaptureFeature(StrEnum): FULL_PAGE = \"full-page\"; GESTURES = \"gestures\"\n   @unique class CaptureOrigin(StrEnum): APPLICATION = \"application\"; MOCK_UP = \"mock-up\"\n2. hscaffold.model.module.spec.capture.capability.capability: class CaptureCapabilities(BaseModel)\n   VERSION_MAJOR_MIN: ClassVar[int] = 1\n   VERSION_MINOR_MIN: ClassVar[int] = 0\n   version_major: int\n   version_minor: int\n   kinds: List[InterfaceKind]   (non-empty, no repeat)\n   engines: List[InterfaceEngine]   (non-empty, no repeat)\n   origins: List[CaptureOrigin]   (non-empty, no repeat)\n   features: List[CaptureFeature] = []   (no repeat, None -> [])\n   def fits(self, kind: InterfaceKind, engine: InterfaceEngine, origin: CaptureOrigin) -> bool   (True when the kind, the engine and the origin are all listed)\n   hscaffold.model.module.spec.capture.capability.exception (sorted __all__), defined in capture_capabilities_exceptions.py: SEInvalidCaptureCapabilitiesException(SEInvalidModelException), then SECaptureCapabilitiesInvalidEngines, SECaptureCapabilitiesInvalidFeatures, SECaptureCapabilitiesInvalidKinds, SECaptureCapabilitiesInvalidOrigins, SECaptureCapabilitiesInvalidVersionMajor, SECaptureCapabilitiesInvalidVersionMinor (subclasses of the first).\n3. hscaffold.model.module.spec.capture.request.request: class CaptureRequest(BaseModel)\n   TIMEOUT_S_MIN: ClassVar[int] = 1\n   interface: str\n   kind: InterfaceKind\n   engine: InterfaceEngine\n   origin: CaptureOrigin\n   target: str   (the mock-up file to open)\n   screen: str\n   state: str\n   device: DeviceConfig   (a DeviceConfig or a mapping)\n   theme: str\n   locale: str\n   timezone: str\n   clock: str\n   output: str   (the PNG file to write)\n   timeout_s: int   (an int, not a bool, at least TIMEOUT_S_MIN)\n   hscaffold.model.module.spec.capture.request.exception (sorted __all__), defined in capture_request_exceptions.py: SEInvalidCaptureRequestException(SEInvalidModelException), then SECaptureRequestInvalidClock, SECaptureRequestInvalidDevice, SECaptureRequestInvalidEngine, SECaptureRequestInvalidInterface, SECaptureRequestInvalidKind, SECaptureRequestInvalidLocale, SECaptureRequestInvalidOrigin, SECaptureRequestInvalidOutput, SECaptureRequestInvalidScreen, SECaptureRequestInvalidState, SECaptureRequestInvalidTarget, SECaptureRequestInvalidTheme, SECaptureRequestInvalidTimeoutS, SECaptureRequestInvalidTimezone.\n4. hscaffold.model.module.spec.capture.result.result: class CaptureResult(BaseModel)\n   WIDTH_PX_MIN: ClassVar[int] = 1\n   HEIGHT_PX_MIN: ClassVar[int] = 1\n   DURATION_MS_MIN: ClassVar[int] = 0\n   DIGEST_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n   output: str\n   width_px: int\n   height_px: int\n   digest: str\n   browser: str   (the browser's name and version)\n   system: str   (the operating system, such as linux)\n   duration_ms: int\n   blocked_requests: List[str] = []\n   warnings: List[str] = []\n   hscaffold.model.module.spec.capture.result.exception (sorted __all__), defined in capture_result_exceptions.py: SEInvalidCaptureResultException(SEInvalidModelException), then SECaptureResultInvalidBlockedRequests, SECaptureResultInvalidBrowser, SECaptureResultInvalidDigest, SECaptureResultInvalidDurationMs, SECaptureResultInvalidHeightPx, SECaptureResultInvalidOutput, SECaptureResultInvalidSystem, SECaptureResultInvalidWarnings, SECaptureResultInvalidWidthPx.",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "README of model/core/config: the gui.capture and engine keys",
    "agent": "doc-writer",
    "depends_on": [
      "K08"
    ],
    "files": [
      "src/hscaffold/model/core/config/README.md"
    ],
    "brief": "Update `src/hscaffold/model/core/config/README.md` for the config models K08 changed:\n- the new `InterfaceEngine` enum and the `engine` key of `gui.interfaces[]`, with its four values;\n- the new section `gui.capture` (`CaptureConfig`): `clock`, `locale`, `timezone`, `timeout-s`, their defaults and their exceptions;\n- the new `capture` field of `GuiConfig`.\n\nAdd them to the tables, the tree and the Mermaid diagram where the README lists the `interface` models, and to the prose on how `gui` is validated.\n\nSpecifications:\n- E-F10-01 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md`.\n- REQ-T12-04 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md`: `engine`, Proposed.\n- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`.\n- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`.\n\nRules:\n- TKT-29 and the `readme` skill (`.claude/skills/readme/`): keep the shape of the root README.\n- Every link is relative and works.\n- British English, no em dash.\n- Draw no graph and do not touch `.graphify/`.\n\nThis file is held by open ticket T6.08: T3.11 starts only once T6.08 is done.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "Implement the screenshot models",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K09"
    ],
    "files": [
      "src/hscaffold/model/module/spec/screenshot/__init__.py",
      "src/hscaffold/model/module/spec/screenshot/enums.py",
      "src/hscaffold/model/module/spec/screenshot/screenshot.py",
      "src/hscaffold/model/module/spec/screenshot/exception/__init__.py",
      "src/hscaffold/model/module/spec/screenshot/exception/screenshot_exceptions.py",
      "src/hscaffold/model/module/spec/screenshot/manifest/__init__.py",
      "src/hscaffold/model/module/spec/screenshot/manifest/manifest.py",
      "src/hscaffold/model/module/spec/screenshot/manifest/exception/__init__.py",
      "src/hscaffold/model/module/spec/screenshot/manifest/exception/screenshot_manifest_exceptions.py",
      "src/hscaffold/model/module/spec/screenshot/manifest/entry/__init__.py",
      "src/hscaffold/model/module/spec/screenshot/manifest/entry/entry.py",
      "src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/__init__.py",
      "src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/screenshot_entry_exceptions.py",
      "src/hscaffold/model/module/spec/screenshot/result/__init__.py",
      "src/hscaffold/model/module/spec/screenshot/result/result.py",
      "src/hscaffold/model/module/spec/screenshot/result/exception/__init__.py",
      "src/hscaffold/model/module/spec/screenshot/result/exception/screenshot_result_exceptions.py"
    ],
    "brief": "Create the screenshot models, exactly as the interface pins them, so that K03's tests pass.\n\nSpecifications:\n- E-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md`: the fields and the manifest `gui-manifest.json`.\n- BR-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md`.\n- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`, criterion 7.\n- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`.\n\nWhat to do:\n- Write them like `src/hscaffold/model/module/spec/mockup/` (`Mockup`, `MockupResult` and their exception files).\n- `ScreenshotManifest.with_entries` returns a new frozen model built with `model_validate`.\n\nRules: AGENT.md \"Pydantic models\", \"Exceptions\", \"Models (D37)\". Models never log and import only `hscaffold.model` and `hscaffold.core.exception`.\n\nInterface (the tests and the code meet on it): New package hscaffold.model.module.spec.screenshot. The rules of every model below:\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), populate_by_name=True);\n- every field has a Field(description=...) and a validate_<field>(cls, value: JsonValue) -> JsonValue validator, mode=\"before\", that raises the field's own exception, built as Exc(cause: str, action: str);\n- strings are stripped and an empty one is refused; a bool is refused for a number; None becomes the default when the field has one.\nImports CaptureOrigin from hscaffold.model.module.spec.capture.enums.\n\n1. hscaffold.model.module.spec.screenshot.enums:\n   @unique class ScreenshotOutcome(StrEnum): FAILED = \"failed\"; KEPT = \"kept\"; NOT_CAPTURED = \"not-captured\"; WRITTEN = \"written\"\n   @unique class ScreenshotReportFormat(StrEnum): JSON = \"json\"; TEXT = \"text\"\n2. hscaffold.model.module.spec.screenshot.screenshot: class Screenshot(BaseModel), one PNG to take (E-F10-04)\n   SOURCES_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n   path: str   (relative to the project root, with / separators, ending in .png)\n   origin: CaptureOrigin\n   screen: str\n   state: str\n   persona: Optional[str] = None\n   interface: str\n   device: str\n   theme: str\n   mockup: str   (the mock-up file, relative to the project root)\n   sources: str   (the digest of its sources)\n   hscaffold.model.module.spec.screenshot.exception (sorted __all__), defined in screenshot_exceptions.py: SEInvalidScreenshotException(SEInvalidModelException), then SEScreenshotInvalidDevice, SEScreenshotInvalidInterface, SEScreenshotInvalidMockup, SEScreenshotInvalidOrigin, SEScreenshotInvalidPath, SEScreenshotInvalidPersona, SEScreenshotInvalidScreen, SEScreenshotInvalidSources, SEScreenshotInvalidState, SEScreenshotInvalidTheme.\n3. hscaffold.model.module.spec.screenshot.manifest.entry.entry: class ScreenshotEntry(BaseModel), one row of gui-manifest.json\n   SOURCES_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n   DIGEST_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n   WIDTH_PX_MIN: ClassVar[int] = 1\n   HEIGHT_PX_MIN: ClassVar[int] = 1\n   path: str\n   screen: str\n   state: str\n   persona: Optional[str] = None\n   device: str\n   theme: str\n   sources: str\n   width_px: int\n   height_px: int\n   digest: str\n   browser: str\n   system: str\n   hscaffold.model.module.spec.screenshot.manifest.entry.exception (sorted __all__), defined in screenshot_entry_exceptions.py: SEInvalidScreenshotEntryException(SEInvalidModelException), then SEScreenshotEntryInvalidBrowser, SEScreenshotEntryInvalidDevice, SEScreenshotEntryInvalidDigest, SEScreenshotEntryInvalidHeightPx, SEScreenshotEntryInvalidPath, SEScreenshotEntryInvalidPersona, SEScreenshotEntryInvalidScreen, SEScreenshotEntryInvalidSources, SEScreenshotEntryInvalidState, SEScreenshotEntryInvalidSystem, SEScreenshotEntryInvalidTheme, SEScreenshotEntryInvalidWidthPx.\n4. hscaffold.model.module.spec.screenshot.manifest.manifest: class ScreenshotManifest(BaseModel), the whole gui-manifest.json\n   VERSION_MIN: ClassVar[int] = 1\n   version: int = 1\n   entries: List[ScreenshotEntry] = []   (None -> []; each path once, else SEScreenshotManifestInvalidEntries; kept sorted by path)\n   def entry(self, path: str) -> Optional[ScreenshotEntry]\n   def with_entries(self, entries: Sequence[ScreenshotEntry]) -> ScreenshotManifest   (a new manifest: the given entries replace the ones with the same path, the rest are kept, sorted by path)\n   hscaffold.model.module.spec.screenshot.manifest.exception (sorted __all__), defined in screenshot_manifest_exceptions.py: SEInvalidScreenshotManifestException(SEInvalidModelException), then SEScreenshotManifestInvalidEntries, SEScreenshotManifestInvalidVersion.\n5. hscaffold.model.module.spec.screenshot.result.result: class ScreenshotResult(BaseModel)\n   path: str\n   screen: str\n   state: str\n   persona: Optional[str] = None\n   device: str\n   theme: str\n   outcome: ScreenshotOutcome\n   message: Optional[str] = None\n   hscaffold.model.module.spec.screenshot.result.exception (sorted __all__), defined in screenshot_result_exceptions.py: SEInvalidScreenshotResultException(SEInvalidModelException), then SEScreenshotResultInvalidDevice, SEScreenshotResultInvalidMessage, SEScreenshotResultInvalidOutcome, SEScreenshotResultInvalidPath, SEScreenshotResultInvalidPersona, SEScreenshotResultInvalidScreen, SEScreenshotResultInvalidState, SEScreenshotResultInvalidTheme.",
    "done_when": "`uv run pytest tests/model/module/spec/screenshot -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/module/spec/screenshot` and `uv run mypy src/hscaffold/model/module/spec/screenshot` print no error.",
    "interface": "New package hscaffold.model.module.spec.screenshot. The rules of every model below:\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), populate_by_name=True);\n- every field has a Field(description=...) and a validate_<field>(cls, value: JsonValue) -> JsonValue validator, mode=\"before\", that raises the field's own exception, built as Exc(cause: str, action: str);\n- strings are stripped and an empty one is refused; a bool is refused for a number; None becomes the default when the field has one.\nImports CaptureOrigin from hscaffold.model.module.spec.capture.enums.\n\n1. hscaffold.model.module.spec.screenshot.enums:\n   @unique class ScreenshotOutcome(StrEnum): FAILED = \"failed\"; KEPT = \"kept\"; NOT_CAPTURED = \"not-captured\"; WRITTEN = \"written\"\n   @unique class ScreenshotReportFormat(StrEnum): JSON = \"json\"; TEXT = \"text\"\n2. hscaffold.model.module.spec.screenshot.screenshot: class Screenshot(BaseModel), one PNG to take (E-F10-04)\n   SOURCES_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n   path: str   (relative to the project root, with / separators, ending in .png)\n   origin: CaptureOrigin\n   screen: str\n   state: str\n   persona: Optional[str] = None\n   interface: str\n   device: str\n   theme: str\n   mockup: str   (the mock-up file, relative to the project root)\n   sources: str   (the digest of its sources)\n   hscaffold.model.module.spec.screenshot.exception (sorted __all__), defined in screenshot_exceptions.py: SEInvalidScreenshotException(SEInvalidModelException), then SEScreenshotInvalidDevice, SEScreenshotInvalidInterface, SEScreenshotInvalidMockup, SEScreenshotInvalidOrigin, SEScreenshotInvalidPath, SEScreenshotInvalidPersona, SEScreenshotInvalidScreen, SEScreenshotInvalidSources, SEScreenshotInvalidState, SEScreenshotInvalidTheme.\n3. hscaffold.model.module.spec.screenshot.manifest.entry.entry: class ScreenshotEntry(BaseModel), one row of gui-manifest.json\n   SOURCES_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n   DIGEST_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n   WIDTH_PX_MIN: ClassVar[int] = 1\n   HEIGHT_PX_MIN: ClassVar[int] = 1\n   path: str\n   screen: str\n   state: str\n   persona: Optional[str] = None\n   device: str\n   theme: str\n   sources: str\n   width_px: int\n   height_px: int\n   digest: str\n   browser: str\n   system: str\n   hscaffold.model.module.spec.screenshot.manifest.entry.exception (sorted __all__), defined in screenshot_entry_exceptions.py: SEInvalidScreenshotEntryException(SEInvalidModelException), then SEScreenshotEntryInvalidBrowser, SEScreenshotEntryInvalidDevice, SEScreenshotEntryInvalidDigest, SEScreenshotEntryInvalidHeightPx, SEScreenshotEntryInvalidPath, SEScreenshotEntryInvalidPersona, SEScreenshotEntryInvalidScreen, SEScreenshotEntryInvalidSources, SEScreenshotEntryInvalidState, SEScreenshotEntryInvalidSystem, SEScreenshotEntryInvalidTheme, SEScreenshotEntryInvalidWidthPx.\n4. hscaffold.model.module.spec.screenshot.manifest.manifest: class ScreenshotManifest(BaseModel), the whole gui-manifest.json\n   VERSION_MIN: ClassVar[int] = 1\n   version: int = 1\n   entries: List[ScreenshotEntry] = []   (None -> []; each path once, else SEScreenshotManifestInvalidEntries; kept sorted by path)\n   def entry(self, path: str) -> Optional[ScreenshotEntry]\n   def with_entries(self, entries: Sequence[ScreenshotEntry]) -> ScreenshotManifest   (a new manifest: the given entries replace the ones with the same path, the rest are kept, sorted by path)\n   hscaffold.model.module.spec.screenshot.manifest.exception (sorted __all__), defined in screenshot_manifest_exceptions.py: SEInvalidScreenshotManifestException(SEInvalidModelException), then SEScreenshotManifestInvalidEntries, SEScreenshotManifestInvalidVersion.\n5. hscaffold.model.module.spec.screenshot.result.result: class ScreenshotResult(BaseModel)\n   path: str\n   screen: str\n   state: str\n   persona: Optional[str] = None\n   device: str\n   theme: str\n   outcome: ScreenshotOutcome\n   message: Optional[str] = None\n   hscaffold.model.module.spec.screenshot.result.exception (sorted __all__), defined in screenshot_result_exceptions.py: SEInvalidScreenshotResultException(SEInvalidModelException), then SEScreenshotResultInvalidDevice, SEScreenshotResultInvalidMessage, SEScreenshotResultInvalidOutcome, SEScreenshotResultInvalidPath, SEScreenshotResultInvalidPersona, SEScreenshotResultInvalidScreen, SEScreenshotResultInvalidState, SEScreenshotResultInvalidTheme.",
    "wave": 4
  },
  {
    "id": "K11",
    "title": "Implement the capture interface and BrowserCapture",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/spec/capture/__init__.py",
      "src/hscaffold/module/spec/capture/capture.py",
      "src/hscaffold/module/spec/capture/exception/__init__.py",
      "src/hscaffold/module/spec/capture/exception/capture_errors.py",
      "src/hscaffold/module/spec/capture/browser/__init__.py",
      "src/hscaffold/module/spec/capture/browser/browser.py",
      "src/hscaffold/module/spec/capture/browser/factory/__init__.py",
      "src/hscaffold/module/spec/capture/browser/factory/factory.py"
    ],
    "brief": "Implement the capture interface I-T12-01 and its first implementation, a headless Chromium driven by Playwright, exactly as the interface pins them, so that K04's tests pass.\n\nSpecifications:\n- I-T12-01 `docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md`.\n- REQ-T12-01 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md`.\n- REQ-T12-02 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md`.\n- REQ-T12-03 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md`.\n- REQ-T12-04 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md`.\n- REQ-T12-05 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md`.\n- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`.\n- BR-F10-06 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md`.\n- `docs/specs/03-technical/repository-layout.md`.\n\nWhat to do:\n- Build on `src/hscaffold/module/spec/mockup/browser/browser.py` (`MockupBrowser`) and its factory: the same launch, the same routing of local and remote requests, and the same safe `close`.\n- For stable bytes:\n  - launch Chromium with font hinting fixed (`--font-render-hinting=none`);\n  - one new context per request;\n  - `reduced_motion=\"reduce\"`, `color_scheme` from the theme, and the locale and time zone of the request;\n  - the clock fixed at `request.clock`, with Playwright's page clock or an init script;\n  - an init script that seeds `Math.random`;\n  - a style that turns off animations and transitions and hides the caret;\n  - wait for `load` and `document.fonts.ready`;\n  - `page.screenshot(path=output, type=\"png\", scale=\"device\", animations=\"disabled\", caret=\"hide\")`.\n- Read the PNG size from its IHDR header with `struct`.\n- Take the mobile user agent from Playwright's device descriptors rather than writing it by hand.\n- Run the privacy check of BR-F10-06 on `await page.content()` before the screenshot, with `PrivacyScan` of `hscaffold.module.spec.mockup.privacy.privacy`. Real-looking personal data raises `SECaptureRefusedError`, and no file is written.\n- Remove any partial output when `capture` fails.\n- `Capture.run` keeps the order of the requests with `asyncio.Semaphore(limit)` and `asyncio.gather`.\n\nRules:\n- AGENT.md \"Lifecycle and factories\": the runnable is built only by `BrowserCaptureFactory`; `close` never raises.\n- Logging: a stored logger, never passed to `super().__init__`; lazy arguments; `ERROR` before each `raise`; never log page content or findings.\n- Async methods come after the sync ones in each banner section.\n- Messages follow the exception-and-log-messages skill.\n\nInterface (the tests and the code meet on it): New package hscaffold.module.spec.capture (I-T12-01). It uses these models, with their fields:\n- CaptureCapabilities(version_major: int, version_minor: int, kinds: List[InterfaceKind], engines: List[InterfaceEngine], origins: List[CaptureOrigin], features: List[CaptureFeature] = []) with fits(kind, engine, origin) -> bool, from hscaffold.model.module.spec.capture.capability.capability;\n- CaptureRequest(interface: str, kind: InterfaceKind, engine: InterfaceEngine, origin: CaptureOrigin, target: str, screen: str, state: str, device: DeviceConfig, theme: str, locale: str, timezone: str, clock: str, output: str, timeout_s: int), from hscaffold.model.module.spec.capture.request.request;\n- CaptureResult(output: str, width_px: int, height_px: int, digest: str, browser: str, system: str, duration_ms: int, blocked_requests: List[str] = [], warnings: List[str] = []), from hscaffold.model.module.spec.capture.result.result;\n- CaptureOrigin and CaptureFeature from hscaffold.model.module.spec.capture.enums, InterfaceKind and InterfaceEngine from hscaffold.model.core.config.interface.enums, DeviceConfig from hscaffold.model.core.config.interface.device.config.\n\n1. hscaffold.module.spec.capture.exception (re-exports, sorted __all__), defined in capture_errors.py. Each error is built as Exc(cause: str, action: str):\n   class SECaptureError(SESpecError)   (SESpecError from hscaffold.module.spec.exception), EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n   class SECaptureRefusedError(SECaptureError), EXIT_CODE = ExitCode.USAGE\n   class SECaptureStateNotReachedError(SECaptureError), EXIT_CODE = ExitCode.FAILURE\n   class SECaptureTargetUnreachableError(SECaptureError), EXIT_CODE = ExitCode.FAILURE\n   class SECaptureTimeoutError(SECaptureError), EXIT_CODE = ExitCode.FAILURE\n   class SECaptureUnavailableError(SECaptureError), EXIT_CODE = ExitCode.USAGE\n   class SECaptureUnsupportedInterfaceError(SECaptureError), EXIT_CODE = ExitCode.FAILURE\n2. hscaffold.module.spec.capture.capture: class Capture(AsyncRunnable, ABC), the capture interface   (AsyncRunnable from hscaffold.core.runnable.asynchronous)\n   VERSION_MAJOR: ClassVar[int] = 1\n   VERSION_MINOR: ClassVar[int] = 0\n   def __init__(self, requests: Sequence[CaptureRequest], limit: int = 1, logger: Optional[Logger] = None) -> None   (self.requests: List[CaptureRequest]; self.limit: int, at least 1; self.outcomes: List[Union[CaptureResult, SECaptureError]] = [])\n   @abstractmethod def capabilities(self) -> CaptureCapabilities\n   @abstractmethod async def capture(self, request: CaptureRequest) -> CaptureResult\n   async def run(self) -> None   (captures every request, at most `limit` at once; appends to self.outcomes, in the order of the requests, the CaptureResult or the SECaptureError it raised; an SECaptureUnavailableError is not caught and propagates)\n   initialize() and close() stay abstract, from AsyncRunnable.\n3. hscaffold.module.spec.capture.browser.browser: class BrowserCapture(Capture), a headless Chromium driven by Playwright\n   LOCAL_SCHEMES: ClassVar[Tuple[str, ...]] = (\"file\", \"data\", \"about\", \"blob\")\n   UNAVAILABLE_CAUSE: ClassVar[str] = \"No browser found for the capture: the headless Chromium of Playwright.\"\n   UNAVAILABLE_ACTION: ClassVar[str] = \"Install it with `playwright install chromium`, or run `hscaffold doctor`.\"\n   def __init__(self, requests: Sequence[CaptureRequest], executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None\n   def capabilities(self) -> CaptureCapabilities   (version_major 1, version_minor 0; kinds [desktop, mobile, web]; engines [browser, electron, tauri]; origins [mock-up]; features [])\n   async def initialize(self) -> None   (raises SECaptureUnavailableError(UNAVAILABLE_CAUSE, UNAVAILABLE_ACTION) when `executable` is given and does not exist, or Chromium cannot launch)\n   async def capture(self, request: CaptureRequest) -> CaptureResult\n     - raises SECaptureUnsupportedInterfaceError when capabilities().fits(request.kind, request.engine, request.origin) is False, before opening anything\n     - raises SECaptureUnavailableError when called before initialize\n     - raises SECaptureTargetUnreachableError when request.target does not exist\n     - raises SECaptureTimeoutError when the page does not settle within request.timeout_s\n     - raises SECaptureRefusedError when PrivacyScan().scan(<the page HTML>) (hscaffold.module.spec.mockup.privacy.privacy) finds real-looking personal data; no file is written\n     - sets up one new context per request: viewport of the device's width_px x height_px, device_scale_factor = device.scale_factor, is_mobile and has_touch = device.mobile, a mobile user agent when device.mobile, color_scheme \"dark\" for the theme \"dark\", \"light\" for \"light\", \"no-preference\" for any other, reduced_motion \"reduce\", locale = request.locale, timezone_id = request.timezone, the page clock fixed at request.clock, Math.random seeded, CSS animations and transitions off, the caret hidden; every request whose scheme is not in LOCAL_SCHEMES is aborted and listed in blocked_requests\n     - writes the PNG to request.output (scale \"device\", animations \"disabled\", caret \"hide\"); digest is \"sha256:\" and the hex SHA-256 of the file; width_px and height_px come from the PNG header; browser is \"chromium <version>\"; system is platform.system().lower()\n   async def close(self) -> None   (never raises; safe after a failed or partial initialize, and when called twice)\n4. hscaffold.module.spec.capture.browser.factory.factory: class BrowserCaptureFactory(RunnableFactory[BrowserCapture])   (the RunnableFactory that MockupBrowserFactory subclasses)\n   def __init__(self, requests: Sequence[CaptureRequest], executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None\n   def create(self) -> BrowserCapture",
    "done_when": "`uv run pytest tests/module/spec/capture -n 2` passes, the Chromium tests included when Playwright's Chromium is installed (`uv run playwright install chromium`). `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/spec/capture` and `uv run mypy src/hscaffold/module/spec/capture` print no error.",
    "interface": "New package hscaffold.module.spec.capture (I-T12-01). It uses these models, with their fields:\n- CaptureCapabilities(version_major: int, version_minor: int, kinds: List[InterfaceKind], engines: List[InterfaceEngine], origins: List[CaptureOrigin], features: List[CaptureFeature] = []) with fits(kind, engine, origin) -> bool, from hscaffold.model.module.spec.capture.capability.capability;\n- CaptureRequest(interface: str, kind: InterfaceKind, engine: InterfaceEngine, origin: CaptureOrigin, target: str, screen: str, state: str, device: DeviceConfig, theme: str, locale: str, timezone: str, clock: str, output: str, timeout_s: int), from hscaffold.model.module.spec.capture.request.request;\n- CaptureResult(output: str, width_px: int, height_px: int, digest: str, browser: str, system: str, duration_ms: int, blocked_requests: List[str] = [], warnings: List[str] = []), from hscaffold.model.module.spec.capture.result.result;\n- CaptureOrigin and CaptureFeature from hscaffold.model.module.spec.capture.enums, InterfaceKind and InterfaceEngine from hscaffold.model.core.config.interface.enums, DeviceConfig from hscaffold.model.core.config.interface.device.config.\n\n1. hscaffold.module.spec.capture.exception (re-exports, sorted __all__), defined in capture_errors.py. Each error is built as Exc(cause: str, action: str):\n   class SECaptureError(SESpecError)   (SESpecError from hscaffold.module.spec.exception), EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n   class SECaptureRefusedError(SECaptureError), EXIT_CODE = ExitCode.USAGE\n   class SECaptureStateNotReachedError(SECaptureError), EXIT_CODE = ExitCode.FAILURE\n   class SECaptureTargetUnreachableError(SECaptureError), EXIT_CODE = ExitCode.FAILURE\n   class SECaptureTimeoutError(SECaptureError), EXIT_CODE = ExitCode.FAILURE\n   class SECaptureUnavailableError(SECaptureError), EXIT_CODE = ExitCode.USAGE\n   class SECaptureUnsupportedInterfaceError(SECaptureError), EXIT_CODE = ExitCode.FAILURE\n2. hscaffold.module.spec.capture.capture: class Capture(AsyncRunnable, ABC), the capture interface   (AsyncRunnable from hscaffold.core.runnable.asynchronous)\n   VERSION_MAJOR: ClassVar[int] = 1\n   VERSION_MINOR: ClassVar[int] = 0\n   def __init__(self, requests: Sequence[CaptureRequest], limit: int = 1, logger: Optional[Logger] = None) -> None   (self.requests: List[CaptureRequest]; self.limit: int, at least 1; self.outcomes: List[Union[CaptureResult, SECaptureError]] = [])\n   @abstractmethod def capabilities(self) -> CaptureCapabilities\n   @abstractmethod async def capture(self, request: CaptureRequest) -> CaptureResult\n   async def run(self) -> None   (captures every request, at most `limit` at once; appends to self.outcomes, in the order of the requests, the CaptureResult or the SECaptureError it raised; an SECaptureUnavailableError is not caught and propagates)\n   initialize() and close() stay abstract, from AsyncRunnable.\n3. hscaffold.module.spec.capture.browser.browser: class BrowserCapture(Capture), a headless Chromium driven by Playwright\n   LOCAL_SCHEMES: ClassVar[Tuple[str, ...]] = (\"file\", \"data\", \"about\", \"blob\")\n   UNAVAILABLE_CAUSE: ClassVar[str] = \"No browser found for the capture: the headless Chromium of Playwright.\"\n   UNAVAILABLE_ACTION: ClassVar[str] = \"Install it with `playwright install chromium`, or run `hscaffold doctor`.\"\n   def __init__(self, requests: Sequence[CaptureRequest], executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None\n   def capabilities(self) -> CaptureCapabilities   (version_major 1, version_minor 0; kinds [desktop, mobile, web]; engines [browser, electron, tauri]; origins [mock-up]; features [])\n   async def initialize(self) -> None   (raises SECaptureUnavailableError(UNAVAILABLE_CAUSE, UNAVAILABLE_ACTION) when `executable` is given and does not exist, or Chromium cannot launch)\n   async def capture(self, request: CaptureRequest) -> CaptureResult\n     - raises SECaptureUnsupportedInterfaceError when capabilities().fits(request.kind, request.engine, request.origin) is False, before opening anything\n     - raises SECaptureUnavailableError when called before initialize\n     - raises SECaptureTargetUnreachableError when request.target does not exist\n     - raises SECaptureTimeoutError when the page does not settle within request.timeout_s\n     - raises SECaptureRefusedError when PrivacyScan().scan(<the page HTML>) (hscaffold.module.spec.mockup.privacy.privacy) finds real-looking personal data; no file is written\n     - sets up one new context per request: viewport of the device's width_px x height_px, device_scale_factor = device.scale_factor, is_mobile and has_touch = device.mobile, a mobile user agent when device.mobile, color_scheme \"dark\" for the theme \"dark\", \"light\" for \"light\", \"no-preference\" for any other, reduced_motion \"reduce\", locale = request.locale, timezone_id = request.timezone, the page clock fixed at request.clock, Math.random seeded, CSS animations and transitions off, the caret hidden; every request whose scheme is not in LOCAL_SCHEMES is aborted and listed in blocked_requests\n     - writes the PNG to request.output (scale \"device\", animations \"disabled\", caret \"hide\"); digest is \"sha256:\" and the hex SHA-256 of the file; width_px and height_px come from the PNG header; browser is \"chromium <version>\"; system is platform.system().lower()\n   async def close(self) -> None   (never raises; safe after a failed or partial initialize, and when called twice)\n4. hscaffold.module.spec.capture.browser.factory.factory: class BrowserCaptureFactory(RunnableFactory[BrowserCapture])   (the RunnableFactory that MockupBrowserFactory subclasses)\n   def __init__(self, requests: Sequence[CaptureRequest], executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None\n   def create(self) -> BrowserCapture",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "Implement the screenshot file, manifest file, source digest and report",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K08",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/spec/screenshot/__init__.py",
      "src/hscaffold/module/spec/screenshot/exception/__init__.py",
      "src/hscaffold/module/spec/screenshot/exception/spec_screenshot_errors.py",
      "src/hscaffold/module/spec/screenshot/file/__init__.py",
      "src/hscaffold/module/spec/screenshot/file/file.py",
      "src/hscaffold/module/spec/screenshot/manifest/__init__.py",
      "src/hscaffold/module/spec/screenshot/manifest/manifest.py",
      "src/hscaffold/module/spec/screenshot/source/__init__.py",
      "src/hscaffold/module/spec/screenshot/source/source.py",
      "src/hscaffold/module/spec/screenshot/report/__init__.py",
      "src/hscaffold/module/spec/screenshot/report/report.py"
    ],
    "brief": "Implement the helpers of the screenshot module exactly as the interface pins them, so that K05's tests pass.\n\nSpecifications:\n- BR-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md`.\n- E-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md`.\n- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`, criteria 7 and 8.\n- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`: the postconditions, 6a, and step 7.\n\nWhat to do:\n- Model the code on `src/hscaffold/module/spec/mockup/file/file.py`, which writes whole or not at all, `src/hscaffold/module/spec/mockup/source/source.py`, for the digest, and `src/hscaffold/module/spec/mockup/report/report.py`.\n- `ScreenshotManifestFile` is the one class that reads and writes `gui-manifest.json`.\n- Make the digest input deterministic: hash the mock-up bytes, then a stable JSON (`sort_keys=True`) of the device, the theme and the capture fields.\n- Open text files with `encoding=\"utf-8\"`.\n\nRules:\n- AGENT.md, \"File shape\": these names differ from the mock-up helpers' names on purpose, since classes that share a public method name share a base class.\n- Logging, with `ERROR` before each `raise`.\n- Messages; no `print`.\n- Google docstrings in British English.\n\nInterface (the tests and the code meet on it): New package hscaffold.module.spec.screenshot, its helpers. It uses:\n- ScreenshotManifest(version: int = 1, entries: List[ScreenshotEntry] = []) with entry(path) and with_entries(entries), from hscaffold.model.module.spec.screenshot.manifest.manifest;\n- ScreenshotEntry(path, screen, state, persona: Optional[str] = None, device, theme, sources, width_px: int, height_px: int, digest, browser, system), from hscaffold.model.module.spec.screenshot.manifest.entry.entry;\n- ScreenshotResult(path, screen, state, persona: Optional[str] = None, device, theme, outcome: ScreenshotOutcome, message: Optional[str] = None), from hscaffold.model.module.spec.screenshot.result.result;\n- ScreenshotOutcome (FAILED \"failed\", KEPT \"kept\", NOT_CAPTURED \"not-captured\", WRITTEN \"written\") and ScreenshotReportFormat (JSON \"json\", TEXT \"text\"), from hscaffold.model.module.spec.screenshot.enums;\n- DeviceConfig from hscaffold.model.core.config.interface.device.config;\n- CaptureConfig(clock: str = \"2026-01-15T09:00:00Z\", locale: str = \"en\", timezone: str = \"UTC\", timeout_s: int = 30) from hscaffold.model.core.config.interface.capture.config;\n- TerminalConsole from hscaffold.core.terminal.output.console.console.\n\n1. hscaffold.module.spec.screenshot.exception (re-exports, sorted __all__), defined in spec_screenshot_errors.py. Each error is built as Exc(cause: str, action: str):\n   class SESpecScreenshotError(SESpecError)   (SESpecError from hscaffold.module.spec.exception), EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n   class SESpecScreenshotManifestUnreadable(SESpecScreenshotError), EXIT_CODE = ExitCode.FAILURE\n   class SESpecScreenshotMockupMissing(SESpecScreenshotError), EXIT_CODE = ExitCode.FAILURE\n   class SESpecScreenshotUnwritable(SESpecScreenshotError), EXIT_CODE = ExitCode.FAILURE\n2. hscaffold.module.spec.screenshot.file.file: class ScreenshotFile, a PNG written whole or not at all\n   STAGING_SUFFIX: ClassVar[str] = \".staging.png\"\n   def __init__(self, logger: Optional[Logger] = None) -> None\n   def staging(self, path: Path) -> Path   (path.parent / (\".\" + path.stem + STAGING_SUFFIX))\n   def publish(self, staging: Path, path: Path) -> bool   (creates the parent folders; when `path` already holds the same bytes, removes `staging` and returns False; else moves `staging` onto `path` with os.replace and returns True; on OSError, removes `staging` and raises SESpecScreenshotUnwritable)\n   def discard(self, path: Path) -> None   (removes the file; a missing file is fine)\n3. hscaffold.module.spec.screenshot.manifest.manifest: class ScreenshotManifestFile, which reads and writes gui-manifest.json\n   NAME: ClassVar[str] = \"gui-manifest.json\"\n   def __init__(self, logger: Optional[Logger] = None) -> None\n   def path(self, folder: Path) -> Path   (folder / NAME)\n   def read(self, path: Path) -> ScreenshotManifest   (a missing file gives ScreenshotManifest(); unreadable or invalid JSON raises SESpecScreenshotManifestUnreadable)\n   def render(self, manifest: ScreenshotManifest) -> str   (json.dumps of model_dump(mode=\"json\", by_alias=True), sort_keys=True, indent=2, entries sorted by path, ending in \"\\n\"; no date and no host)\n   def write(self, path: Path, manifest: ScreenshotManifest) -> bool   (returns False and writes nothing when the file already holds the rendered text; else writes it whole through a staging file and os.replace, and returns True; raises SESpecScreenshotUnwritable, the old file unchanged)\n4. hscaffold.module.spec.screenshot.source.source: class ScreenshotSources\n   def __init__(self, logger: Optional[Logger] = None) -> None\n   def digest(self, mockup: Path, device: DeviceConfig, theme: str, capture: CaptureConfig) -> str   (\"sha256:\" and the hex SHA-256 of the mock-up's bytes, the device's name, width_px, height_px, scale_factor and mobile, the theme, and capture.clock, capture.locale and capture.timezone; never timeout_s, the engine version, a date or the machine; raises SESpecScreenshotMockupMissing when `mockup` is not a file)\n5. hscaffold.module.spec.screenshot.report.report: class ScreenshotReport\n   def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n   def write_screenshots(self, results: Sequence[ScreenshotResult], problems: Sequence[str], report_format: ScreenshotReportFormat) -> None\n     - TEXT: one line per result, \"<outcome value> <path>\", then \": <message>\" when there is one; one line per problem; then \"Screenshots: <n> written, <n> kept, <n> not captured, <n> failed.\"\n     - JSON: one document {\"screenshots\": [result.model_dump(mode=\"json\", by_alias=True), ...], \"problems\": [...], \"written\": n, \"kept\": n, \"not-captured\": n, \"failed\": n}, sort_keys=True, indent=2",
    "done_when": "`uv run pytest tests/module/spec/screenshot/exception tests/module/spec/screenshot/file tests/module/spec/screenshot/manifest tests/module/spec/screenshot/source tests/module/spec/screenshot/report -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/spec/screenshot` and `uv run mypy src/hscaffold/module/spec/screenshot` print no error.",
    "interface": "New package hscaffold.module.spec.screenshot, its helpers. It uses:\n- ScreenshotManifest(version: int = 1, entries: List[ScreenshotEntry] = []) with entry(path) and with_entries(entries), from hscaffold.model.module.spec.screenshot.manifest.manifest;\n- ScreenshotEntry(path, screen, state, persona: Optional[str] = None, device, theme, sources, width_px: int, height_px: int, digest, browser, system), from hscaffold.model.module.spec.screenshot.manifest.entry.entry;\n- ScreenshotResult(path, screen, state, persona: Optional[str] = None, device, theme, outcome: ScreenshotOutcome, message: Optional[str] = None), from hscaffold.model.module.spec.screenshot.result.result;\n- ScreenshotOutcome (FAILED \"failed\", KEPT \"kept\", NOT_CAPTURED \"not-captured\", WRITTEN \"written\") and ScreenshotReportFormat (JSON \"json\", TEXT \"text\"), from hscaffold.model.module.spec.screenshot.enums;\n- DeviceConfig from hscaffold.model.core.config.interface.device.config;\n- CaptureConfig(clock: str = \"2026-01-15T09:00:00Z\", locale: str = \"en\", timezone: str = \"UTC\", timeout_s: int = 30) from hscaffold.model.core.config.interface.capture.config;\n- TerminalConsole from hscaffold.core.terminal.output.console.console.\n\n1. hscaffold.module.spec.screenshot.exception (re-exports, sorted __all__), defined in spec_screenshot_errors.py. Each error is built as Exc(cause: str, action: str):\n   class SESpecScreenshotError(SESpecError)   (SESpecError from hscaffold.module.spec.exception), EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n   class SESpecScreenshotManifestUnreadable(SESpecScreenshotError), EXIT_CODE = ExitCode.FAILURE\n   class SESpecScreenshotMockupMissing(SESpecScreenshotError), EXIT_CODE = ExitCode.FAILURE\n   class SESpecScreenshotUnwritable(SESpecScreenshotError), EXIT_CODE = ExitCode.FAILURE\n2. hscaffold.module.spec.screenshot.file.file: class ScreenshotFile, a PNG written whole or not at all\n   STAGING_SUFFIX: ClassVar[str] = \".staging.png\"\n   def __init__(self, logger: Optional[Logger] = None) -> None\n   def staging(self, path: Path) -> Path   (path.parent / (\".\" + path.stem + STAGING_SUFFIX))\n   def publish(self, staging: Path, path: Path) -> bool   (creates the parent folders; when `path` already holds the same bytes, removes `staging` and returns False; else moves `staging` onto `path` with os.replace and returns True; on OSError, removes `staging` and raises SESpecScreenshotUnwritable)\n   def discard(self, path: Path) -> None   (removes the file; a missing file is fine)\n3. hscaffold.module.spec.screenshot.manifest.manifest: class ScreenshotManifestFile, which reads and writes gui-manifest.json\n   NAME: ClassVar[str] = \"gui-manifest.json\"\n   def __init__(self, logger: Optional[Logger] = None) -> None\n   def path(self, folder: Path) -> Path   (folder / NAME)\n   def read(self, path: Path) -> ScreenshotManifest   (a missing file gives ScreenshotManifest(); unreadable or invalid JSON raises SESpecScreenshotManifestUnreadable)\n   def render(self, manifest: ScreenshotManifest) -> str   (json.dumps of model_dump(mode=\"json\", by_alias=True), sort_keys=True, indent=2, entries sorted by path, ending in \"\\n\"; no date and no host)\n   def write(self, path: Path, manifest: ScreenshotManifest) -> bool   (returns False and writes nothing when the file already holds the rendered text; else writes it whole through a staging file and os.replace, and returns True; raises SESpecScreenshotUnwritable, the old file unchanged)\n4. hscaffold.module.spec.screenshot.source.source: class ScreenshotSources\n   def __init__(self, logger: Optional[Logger] = None) -> None\n   def digest(self, mockup: Path, device: DeviceConfig, theme: str, capture: CaptureConfig) -> str   (\"sha256:\" and the hex SHA-256 of the mock-up's bytes, the device's name, width_px, height_px, scale_factor and mobile, the theme, and capture.clock, capture.locale and capture.timezone; never timeout_s, the engine version, a date or the machine; raises SESpecScreenshotMockupMissing when `mockup` is not a file)\n5. hscaffold.module.spec.screenshot.report.report: class ScreenshotReport\n   def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n   def write_screenshots(self, results: Sequence[ScreenshotResult], problems: Sequence[str], report_format: ScreenshotReportFormat) -> None\n     - TEXT: one line per result, \"<outcome value> <path>\", then \": <message>\" when there is one; one line per problem; then \"Screenshots: <n> written, <n> kept, <n> not captured, <n> failed.\"\n     - JSON: one document {\"screenshots\": [result.model_dump(mode=\"json\", by_alias=True), ...], \"problems\": [...], \"written\": n, \"kept\": n, \"not-captured\": n, \"failed\": n}, sort_keys=True, indent=2",
    "wave": 5
  },
  {
    "id": "K16",
    "title": "README of model/module/spec: capture and screenshot models",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/model/module/spec/README.md"
    ],
    "brief": "Update `src/hscaffold/model/module/spec/README.md` for the two new model packages:\n- `capture/`: the enums `CaptureFeature` and `CaptureOrigin`, and `CaptureCapabilities` with `fits`, `CaptureRequest` and `CaptureResult`;\n- `screenshot/`: the enums `ScreenshotOutcome` and `ScreenshotReportFormat`, and `Screenshot`, `ScreenshotManifest` with `entry` and `with_entries`, `ScreenshotEntry` and `ScreenshotResult`.\n\nFor each, give what it is, its fields, its exceptions file, and how the flow uses it. Show `gui-manifest.json` with a short JSON example of one entry, using kebab-case keys. Add them to the tree and the Mermaid diagram.\n\nSpecifications:\n- I-T12-01 `docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md`.\n- E-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md`.\n- BR-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md`.\n- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`.\n- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`.\n\nRules:\n- TKT-29 and the `readme` skill: the shape of the root README.\n- Links are relative and working.\n- British English, no em dash.\n- No `.graphify/` change.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` prints nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K13",
    "title": "Implement the SpecScreenshots flow",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/spec/screenshot/screenshot.py"
    ],
    "brief": "Implement `SpecScreenshots` exactly as the interface pins it, so that K06's tests pass. It is the flow of UC-F10-04: list the mock-ups, devices and themes, skip the fresh screenshots, capture the rest through `BrowserCapture`, publish the PNG files whole, update `gui-manifest.json` and report.\n\nSpecifications:\n- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`: the main flow, 1a, 3a, 4a, 2a, 2b, 4b, 4c, 5a, 5b, 6a, and the flowchart.\n- BR-F10-01 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md`.\n- BR-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md`.\n- BR-F10-06 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md`.\n- E-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md`.\n- REQ-T12-04 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md`.\n- REQ-T12-06 `docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md`.\n- I-T12-01 `docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md`.\n\nWhat to do:\n- Model the flow on `SpecMockups` (`src/hscaffold/module/spec/mockup/mockup.py`): `_spec_config()`, `_normalised_folder`, the off message, the browser check first, `asyncio.run` on the runnable's `execute()`, and the results kept by index.\n- Reuse `SpecMockups(...).targets(config, states)` for the mock-ups, so that their paths and filters are computed once.\n- \"Not captured\" is no failure, as TICKET criterion 7 and UC-F10-04 4c say: the exit code stays 0.\n- Leave every rule in the classes this flow calls: it only orchestrates.\n\nRules:\n- AGENT.md: the logging levels, `ERROR` before a `raise`, lazy arguments, and never logging page content.\n- `match`/`case` on `ScreenshotOutcome` where it branches.\n- No module-level code.\n- Docstrings with `Raises:`.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.screenshot.screenshot: class SpecScreenshots(SpecFlow), which takes the screenshot of every mock-up (UC-F10-04)   (SpecFlow from hscaffold.module.spec.flow)\n   COMMAND: ClassVar[str] = \"hscaffold spec gui screenshots\"\n   DEFAULT_SCREENSHOTS: ClassVar[str] = \"04-ux/screenshots\"\n   OFF_MESSAGE: ClassVar[str] = \"Screenshots: off, no graphical interface is declared in harness.yaml.\"\n   NATIVE_MESSAGE: ClassVar[str] = \"not captured: native toolkit, see Q13\"\n   def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, screen: Optional[str] = None, device: Optional[str] = None, theme: Optional[str] = None, force: bool = False, report_format: ScreenshotReportFormat = ScreenshotReportFormat.TEXT, browser_path: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n   def screenshots_folder(self, config: HarnessConfig) -> str   (gui.screenshots.folder when set, else f\"{self.folder}/{DEFAULT_SCREENSHOTS}\")\n   def capture_config(self, config: HarnessConfig) -> CaptureConfig   (gui.capture when set, else CaptureConfig.model_validate({}))\n   def screenshot_targets(self, config: HarnessConfig, states: Sequence[ScreenState]) -> Tuple[List[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], List[str]]\n     - starts from SpecMockups(roots, engine_version, folder, screen=self.screen).targets(config, states) (hscaffold.module.spec.mockup.mockup) and keeps its problems\n     - keeps a mock-up only when its device passes --device; takes each theme of its interface that passes --theme\n     - path f\"{screenshots_folder}/{state.owner}/{persona.lower() + '/' if persona else ''}{Path(state.page).stem}-{state.state}-{device}-{theme}.png\"; origin CaptureOrigin.MOCK_UP; mockup = the mock-up's path; sources = ScreenshotSources().digest(root / mockup.path, device, theme, capture_config(config))\n     - a mock-up whose file is missing adds the problem f\"{state.page}:{state.line}: The mock-up {mockup.path} of {screen} {state} is missing.\" and gives no target\n   def screenshots(self) -> ExitCode\n     - gui absent or not declared: writes OFF_MESSAGE to the console, writes no file, returns ExitCode.SUCCESS\n     - checks the browser first: asyncio.run(BrowserCaptureFactory([], browser_path).create().execute()); an SECaptureUnavailableError propagates (EXIT_CODE USAGE, exit 2)\n     - reads the states with ScreenStateReader(root, folder).states(gui.states) and the manifest with ScreenshotManifestFile at <screenshots folder>/gui-manifest.json\n     - each target: KEPT when not force, its PNG exists and manifest.entry(path).sources equals its sources. NOT_CAPTURED, with NATIVE_MESSAGE, no file and no failure, when its interface is kind desktop with engine None or NATIVE, or when BrowserCapture.capabilities().fits(kind, engine, MOCK_UP) is False; the engine is `browser` for web and mobile with no engine. Every other target becomes a CaptureRequest (clock, locale, timezone and timeout_s from capture_config; output = ScreenshotFile().staging(final path)), all captured by one BrowserCaptureFactory(requests, browser_path, os.cpu_count() or 1).create().execute()\n     - a CaptureResult is published with ScreenshotFile().publish(staging, final): WRITTEN when it returns True, KEPT when it returns False; its manifest entry is set from the result (width_px, height_px, digest, browser, system, sources). An SECaptureError outcome is FAILED with its cause as message, and its staging file is discarded\n     - writes the manifest once at the end with ScreenshotManifestFile().write (nothing changes when nothing did)\n     - ScreenshotReport(console).write_screenshots(results, problems, report_format)\n     - returns ExitCode.FAILURE when a result is FAILED or a mock-up is missing, else ExitCode.SUCCESS\n     - Raises: SELifecycleConfigRefused, SESpecModuleOff, SESpecFolderInvalid, SECaptureUnavailableError, SESpecScreenshotManifestUnreadable, SESpecScreenshotUnwritable (manifest)\nUses:\n- ScreenshotOutcome and ScreenshotReportFormat (hscaffold.model.module.spec.screenshot.enums);\n- Screenshot (hscaffold.model.module.spec.screenshot.screenshot);\n- ScreenshotFile, ScreenshotManifestFile, ScreenshotSources and ScreenshotReport (hscaffold.module.spec.screenshot.file.file, .manifest.manifest, .source.source, .report.report);\n- BrowserCapture and BrowserCaptureFactory (hscaffold.module.spec.capture.browser.browser and .browser.factory.factory);\n- SECaptureUnavailableError (hscaffold.module.spec.capture.exception);\n- CaptureConfig (hscaffold.model.core.config.interface.capture.config);\n- InterfaceEngine (hscaffold.model.core.config.interface.enums).",
    "done_when": "`uv run pytest tests/module/spec/screenshot -n 2` passes, the Chromium tests included when Playwright's Chromium is installed. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/spec/screenshot` and `uv run mypy src/hscaffold/module/spec/screenshot` print no error.",
    "interface": "hscaffold.module.spec.screenshot.screenshot: class SpecScreenshots(SpecFlow), which takes the screenshot of every mock-up (UC-F10-04)   (SpecFlow from hscaffold.module.spec.flow)\n   COMMAND: ClassVar[str] = \"hscaffold spec gui screenshots\"\n   DEFAULT_SCREENSHOTS: ClassVar[str] = \"04-ux/screenshots\"\n   OFF_MESSAGE: ClassVar[str] = \"Screenshots: off, no graphical interface is declared in harness.yaml.\"\n   NATIVE_MESSAGE: ClassVar[str] = \"not captured: native toolkit, see Q13\"\n   def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, screen: Optional[str] = None, device: Optional[str] = None, theme: Optional[str] = None, force: bool = False, report_format: ScreenshotReportFormat = ScreenshotReportFormat.TEXT, browser_path: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n   def screenshots_folder(self, config: HarnessConfig) -> str   (gui.screenshots.folder when set, else f\"{self.folder}/{DEFAULT_SCREENSHOTS}\")\n   def capture_config(self, config: HarnessConfig) -> CaptureConfig   (gui.capture when set, else CaptureConfig.model_validate({}))\n   def screenshot_targets(self, config: HarnessConfig, states: Sequence[ScreenState]) -> Tuple[List[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], List[str]]\n     - starts from SpecMockups(roots, engine_version, folder, screen=self.screen).targets(config, states) (hscaffold.module.spec.mockup.mockup) and keeps its problems\n     - keeps a mock-up only when its device passes --device; takes each theme of its interface that passes --theme\n     - path f\"{screenshots_folder}/{state.owner}/{persona.lower() + '/' if persona else ''}{Path(state.page).stem}-{state.state}-{device}-{theme}.png\"; origin CaptureOrigin.MOCK_UP; mockup = the mock-up's path; sources = ScreenshotSources().digest(root / mockup.path, device, theme, capture_config(config))\n     - a mock-up whose file is missing adds the problem f\"{state.page}:{state.line}: The mock-up {mockup.path} of {screen} {state} is missing.\" and gives no target\n   def screenshots(self) -> ExitCode\n     - gui absent or not declared: writes OFF_MESSAGE to the console, writes no file, returns ExitCode.SUCCESS\n     - checks the browser first: asyncio.run(BrowserCaptureFactory([], browser_path).create().execute()); an SECaptureUnavailableError propagates (EXIT_CODE USAGE, exit 2)\n     - reads the states with ScreenStateReader(root, folder).states(gui.states) and the manifest with ScreenshotManifestFile at <screenshots folder>/gui-manifest.json\n     - each target: KEPT when not force, its PNG exists and manifest.entry(path).sources equals its sources. NOT_CAPTURED, with NATIVE_MESSAGE, no file and no failure, when its interface is kind desktop with engine None or NATIVE, or when BrowserCapture.capabilities().fits(kind, engine, MOCK_UP) is False; the engine is `browser` for web and mobile with no engine. Every other target becomes a CaptureRequest (clock, locale, timezone and timeout_s from capture_config; output = ScreenshotFile().staging(final path)), all captured by one BrowserCaptureFactory(requests, browser_path, os.cpu_count() or 1).create().execute()\n     - a CaptureResult is published with ScreenshotFile().publish(staging, final): WRITTEN when it returns True, KEPT when it returns False; its manifest entry is set from the result (width_px, height_px, digest, browser, system, sources). An SECaptureError outcome is FAILED with its cause as message, and its staging file is discarded\n     - writes the manifest once at the end with ScreenshotManifestFile().write (nothing changes when nothing did)\n     - ScreenshotReport(console).write_screenshots(results, problems, report_format)\n     - returns ExitCode.FAILURE when a result is FAILED or a mock-up is missing, else ExitCode.SUCCESS\n     - Raises: SELifecycleConfigRefused, SESpecModuleOff, SESpecFolderInvalid, SECaptureUnavailableError, SESpecScreenshotManifestUnreadable, SESpecScreenshotUnwritable (manifest)\nUses:\n- ScreenshotOutcome and ScreenshotReportFormat (hscaffold.model.module.spec.screenshot.enums);\n- Screenshot (hscaffold.model.module.spec.screenshot.screenshot);\n- ScreenshotFile, ScreenshotManifestFile, ScreenshotSources and ScreenshotReport (hscaffold.module.spec.screenshot.file.file, .manifest.manifest, .source.source, .report.report);\n- BrowserCapture and BrowserCaptureFactory (hscaffold.module.spec.capture.browser.browser and .browser.factory.factory);\n- SECaptureUnavailableError (hscaffold.module.spec.capture.exception);\n- CaptureConfig (hscaffold.model.core.config.interface.capture.config);\n- InterfaceEngine (hscaffold.model.core.config.interface.enums).",
    "wave": 6
  },
  {
    "id": "K14",
    "title": "Implement the hscaffold spec gui screenshots command",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K13"
    ],
    "files": [
      "src/hscaffold/command/spec/screenshots.py",
      "src/hscaffold/command/spec/mockups.py",
      "src/hscaffold/command/spec/gui/__init__.py",
      "src/hscaffold/command/spec/gui/screenshots.py"
    ],
    "brief": "Add the command `hscaffold spec gui screenshots`, exactly as the interface pins it, so that K07's tests pass. Register it in the `gui` group that `SpecMockupsCommand.register` creates.\n\nSpecifications:\n- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`: the trigger and \"Commands and configuration\". The name is Proposed.\n- BR-F10-01 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md`.\n- `docs/specs/03-technical/repository-layout.md`.\n\nWhat to do:\n- Write `src/hscaffold/command/spec/screenshots.py` the way `src/hscaffold/command/spec/mockups.py` is written. The command class holds no logic: no branch, loop, `try`, `with` or comprehension. It builds `SpecScreenshots` and calls `_leave`.\n- Put the usage and the exit codes under `Notes:` of the `screenshots` docstring.\n- In `mockups.py`, add one line to `register`, `SpecScreenshotsCommand(version=self.version).register(group)`, and update its docstring and `HELP` so that the group is about the mock-ups and their screenshots.\n- Do not change `src/hscaffold/command/hscaffold.py`: open ticket T6.08 holds it, and `SpecCommand` already registers the `gui` group.\n\nRules: AGENT.md, Harness-Scaffold section: Typer only in `command/`, the convention `command-logic`, no `sys.argv`.\n\nInterface (the tests and the code meet on it): hscaffold.command.spec.screenshots: class SpecScreenshotsCommand(LifecycleCommand), the command class of `hscaffold spec gui screenshots`; it holds no logic and calls SpecScreenshots   (LifecycleCommand from hscaffold.command.lifecycle.lifecycle, PackageVersion from hscaffold.core.terminal.version.version)\n   NAME: ClassVar[str] = \"screenshots\"\n   HELP: ClassVar[str] = \"Take the screenshot of every mock-up at each device and theme.\"\n   SCREEN_HELP: ClassVar[str]\n   DEVICE_HELP: ClassVar[str]\n   THEME_HELP: ClassVar[str]\n   FORCE_HELP: ClassVar[str]\n   FORMAT_HELP: ClassVar[str]\n   FOLDER_HELP: ClassVar[str]\n   def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n   def callback(self) -> Callable[..., None]   (returns self.screenshots)\n   def register(self, app: typer.Typer) -> None   (app is the `gui` group: app.command(name=self.NAME, help=self.HELP)(self.screenshots))\n   def screenshots(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option(\"--screen\", help=SpecScreenshotsCommand.SCREEN_HELP)] = None, device: Annotated[Optional[str], typer.Option(\"--device\", help=SpecScreenshotsCommand.DEVICE_HELP)] = None, theme: Annotated[Optional[str], typer.Option(\"--theme\", help=SpecScreenshotsCommand.THEME_HELP)] = None, force: Annotated[bool, typer.Option(\"--force\", help=SpecScreenshotsCommand.FORCE_HELP)] = False, report_format: Annotated[ScreenshotReportFormat, typer.Option(\"--format\", help=SpecScreenshotsCommand.FORMAT_HELP)] = ScreenshotReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecScreenshotsCommand.FOLDER_HELP)] = None) -> None\n     body: code = SpecScreenshots(self._roots(), self.version.read(), folder, screen, device, theme, force, report_format).screenshots(); self._leave(ctx, code)\n     exit codes: 0 when every screenshot is written, kept or not captured, or the capability is off; 1 when one failed; 2 when there is no browser, harness.yaml cannot be used, or the usage is wrong\nhscaffold.command.spec.mockups.SpecMockupsCommand.register(self, app: typer.Typer) -> None: unchanged signature; it also calls SpecScreenshotsCommand(version=self.version).register(group) on the `gui` group, so `hscaffold spec gui screenshots` runs.\nUses SpecScreenshots (hscaffold.module.spec.screenshot.screenshot), ScreenshotReportFormat (hscaffold.model.module.spec.screenshot.enums), and BrowserCapture.UNAVAILABLE_CAUSE / UNAVAILABLE_ACTION with SECaptureUnavailableError (hscaffold.module.spec.capture.browser.browser, hscaffold.module.spec.capture.exception).",
    "done_when": "`uv run pytest tests/command/spec -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/command/spec` and `uv run mypy src/hscaffold/command/spec` print no error. `uv run hscaffold spec gui --help` lists `screenshots`.",
    "interface": "hscaffold.command.spec.screenshots: class SpecScreenshotsCommand(LifecycleCommand), the command class of `hscaffold spec gui screenshots`; it holds no logic and calls SpecScreenshots   (LifecycleCommand from hscaffold.command.lifecycle.lifecycle, PackageVersion from hscaffold.core.terminal.version.version)\n   NAME: ClassVar[str] = \"screenshots\"\n   HELP: ClassVar[str] = \"Take the screenshot of every mock-up at each device and theme.\"\n   SCREEN_HELP: ClassVar[str]\n   DEVICE_HELP: ClassVar[str]\n   THEME_HELP: ClassVar[str]\n   FORCE_HELP: ClassVar[str]\n   FORMAT_HELP: ClassVar[str]\n   FOLDER_HELP: ClassVar[str]\n   def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n   def callback(self) -> Callable[..., None]   (returns self.screenshots)\n   def register(self, app: typer.Typer) -> None   (app is the `gui` group: app.command(name=self.NAME, help=self.HELP)(self.screenshots))\n   def screenshots(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option(\"--screen\", help=SpecScreenshotsCommand.SCREEN_HELP)] = None, device: Annotated[Optional[str], typer.Option(\"--device\", help=SpecScreenshotsCommand.DEVICE_HELP)] = None, theme: Annotated[Optional[str], typer.Option(\"--theme\", help=SpecScreenshotsCommand.THEME_HELP)] = None, force: Annotated[bool, typer.Option(\"--force\", help=SpecScreenshotsCommand.FORCE_HELP)] = False, report_format: Annotated[ScreenshotReportFormat, typer.Option(\"--format\", help=SpecScreenshotsCommand.FORMAT_HELP)] = ScreenshotReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecScreenshotsCommand.FOLDER_HELP)] = None) -> None\n     body: code = SpecScreenshots(self._roots(), self.version.read(), folder, screen, device, theme, force, report_format).screenshots(); self._leave(ctx, code)\n     exit codes: 0 when every screenshot is written, kept or not captured, or the capability is off; 1 when one failed; 2 when there is no browser, harness.yaml cannot be used, or the usage is wrong\nhscaffold.command.spec.mockups.SpecMockupsCommand.register(self, app: typer.Typer) -> None: unchanged signature; it also calls SpecScreenshotsCommand(version=self.version).register(group) on the `gui` group, so `hscaffold spec gui screenshots` runs.\nUses SpecScreenshots (hscaffold.module.spec.screenshot.screenshot), ScreenshotReportFormat (hscaffold.model.module.spec.screenshot.enums), and BrowserCapture.UNAVAILABLE_CAUSE / UNAVAILABLE_ACTION with SECaptureUnavailableError (hscaffold.module.spec.capture.browser.browser, hscaffold.module.spec.capture.exception).",
    "wave": 7
  },
  {
    "id": "K17",
    "title": "README of module/spec: the capture interface and the screenshots flow",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/spec/README.md"
    ],
    "brief": "Update `src/hscaffold/module/spec/README.md` for the two new packages.\n\n`capture/`, the interface I-T12-01:\n- `Capture`, with `capabilities`, `initialize`, `capture`, `run`, `close` and its version;\n- `BrowserCapture` and `BrowserCaptureFactory`;\n- the `SECapture` errors and their exit codes;\n- how a capture is made stable: fixed fonts, no animation, fixed clock, locale and time zone, seeded `Math.random`, remote requests blocked, and the privacy check.\n\n`screenshot/`, the flow `SpecScreenshots` of UC-F10-04:\n- the targets, built from the mock-ups, the devices and the themes;\n- the digest of the sources;\n- the fresh screenshots kept, with `gui-manifest.json`;\n- \"not captured\" for a native desktop interface;\n- the whole-or-nothing publish;\n- the report and the exit codes.\n\nAdd a Mermaid sequence or flow diagram of one run and add both packages to the tree.\n\nSpecifications:\n- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`.\n- BR-F10-01 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md`.\n- BR-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md`.\n- BR-F10-06 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md`.\n- I-T12-01 `docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md`.\n- REQ-T12-01 to REQ-T12-06 in `docs/specs/03-technical/t12-rendering-and-capture/requirements/`.\n\nRules:\n- TKT-29 and the `readme` skill.\n- Links are relative and working.\n- British English, no em dash.\n- No `.graphify/` change.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec` prints nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K18",
    "title": "README of command: hscaffold spec gui screenshots",
    "agent": "doc-writer",
    "depends_on": [
      "K14"
    ],
    "files": [
      "src/hscaffold/command/README.md"
    ],
    "brief": "Update `src/hscaffold/command/README.md` for the new sub-command `hscaffold spec gui screenshots`:\n- add `SpecScreenshotsCommand` (`spec/screenshots.py`) to the class table and the tree;\n- add `screenshots` to the Mermaid diagram under the `gui` group;\n- describe the `gui` group as two sub-commands, `mockups` and `screenshots`, registered by `SpecMockupsCommand.register`;\n- give its options `--screen`, `--device`, `--theme`, `--force`, `--format text|json` and `--folder`, and its exit codes: 0 when written, kept, not captured or off; 1 when one failed; 2 when there is no browser, harness.yaml cannot be used, or the usage is wrong.\n\nSpecifications:\n- UC-F10-04 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md`.\n- BR-F10-01 `docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md`.\n- `docs/specs/03-technical/repository-layout.md`.\n\nRules:\n- TKT-29 and the `readme` skill.\n- Links are relative and working.\n- British English, no em dash.\n- No `.graphify/` change.\n\nThis file is held by open ticket T6.08: T3.11 starts only once T6.08 is done.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.",
    "interface": "",
    "wave": 8
  }
]
```

</details>
