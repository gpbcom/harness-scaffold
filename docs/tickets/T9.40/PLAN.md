# 🎫 T9.40: Pluggable capture

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T12-08](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md)
- [🔌 I-T01-03](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations)
- [🔌 I-T12-01](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md)
- [🔌 I-T01-03: Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)
- [📌 REQ-T01-05: Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [📜 D61: Extensible at every level](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)
- [📌 REQ-T12-01: Mock-ups rendered by a headless browser](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md)
- [📝 UC-F10-03: Generate the mock-up of every screen state](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md)
- [📝 UC-F10-04: Take the screenshots of the mock-ups](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md)
- [📝 UC-F10-07: Take the screenshots of an existing application](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [⚙️ T12 Rendering and capture](../../specs/03-technical/t12-rendering-and-capture/README.md)
- [🔌 I-T01-02: `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)
- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [🔌 I-T01-03](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#errors)
- [📌 REQ-T12-04](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md)
<!-- /ticket:specs -->

## 📑 Summary

T9.40 makes capture pluggable. `capture` becomes a registry kind (`RegistryKind.CAPTURE`, entry-point group `hscaffold.captures`). `CaptureConfig` gains the key `gui.capture.driver`, which defaults to `playwright`. The capture error family and a new `CaptureSettings` model move to `model/extension/adapter/capture/`. The `Capture` interface (now 1.1, with an optional `inspect` operation for the mock-up render) and the `ContentScreen` protocol move to `extension/adapter/capture/`. The three Playwright classes (`BrowserCapture`, `ApplicationBrowserCapture`, `MockupBrowser`'s rendering) merge into one registered driver, `extension/adapter/capture/playwright/playwright.py:BrowserCapture`. In the module layer, `CaptureDriver` resolves the chosen name through the registry and reports an unknown or unloadable driver with the key, the installed drivers and the package to install; `CaptureFactory` builds any driver. The screenshots, the mock-up render and adoption's screen drive and application capture use only these two classes. `pyproject.toml` declares the driver under `hscaffold.captures` and moves Playwright to the optional extra `gui`; it also adds Playwright to the `dev` and `freeze` groups, so CI and the frozen binary keep it with no packaging or workflow change. A new Capture section of `hscaffold doctor`, written only for a project with a graphical interface, lists the drivers, their interface version, whether each passed, and the interfaces the chosen driver cannot capture. The wizard warns which extra to install when the driver cannot be loaded. The plan has 12 test-writer tasks in wave 1: models, interface, driver, the nine-test contract suite in `tests/contract/capture/`, the resolver, the three callers, the registry end-to-end and layout tests, doctor and wizard. Then 11 implementer tasks, one concern and one layer each, and 4 doc-writer tasks for the READMEs and `docs/technical/`.

## 🧐 Assumptions

- The roadmap row names no business rule, entity or flow; the use cases linked above are those of the three callers the requirement names.
- REQ-T12-08 is "proposed, waiting for the owner's confirmation of its (Proposed) items": the default `playwright`, the group `hscaffold.captures`, the extra `hscaffold[gui]` and the two folders under `src/hscaffold/extension/adapter/capture/` are followed as proposed.
- The requirement writes the extra as `hscaffold[gui]`, while the roadmap writes the MCP extra as `harness-scaffold[mcp]`. The plan takes the distribution name that `pyproject.toml` declares, with the extra `gui`.
- The requirement asks `doctor` and the wizard to report drivers and the missing extra, but the roadmap row lists neither module among its paths. The ticket keeps criteria 6 and 8, and the plan names the files.
- The requirement says the frozen binary and the installers include the Playwright driver, but the row lists no path of `packaging/`. The most conservative option is to change no packaging file unless the extra would otherwise remove the driver from a channel, and then only to keep it.
- The row lists no `conf/app.yaml` path, though `gui.capture.driver` is a new key; where its default is written is settled by the plan.
- No specification says whether `ElectronCapture` and `TauriCapture` exist in the engine today; the ticket moves the drivers that exist and builds no new one.
- Capture errors move to `src/hscaffold/model/extension/adapter/capture/exception/`, where the other adapters' families live (`model/extension/adapter/git/exception`). They cannot stay in `module/` (the extension layer imports no module), and they cannot go in a folder under `extension/adapter/capture/`, because the `pack-adapter-imports` scanner takes every such folder for an adapter. `SECaptureError` is rebased from `SESpecError` to `SEError`, and every exit code stays as it is.
- A Playwright class or a driver class counts as "named" (REQ-T12-08 criteria 3 and 4, and its Measure) when an engine Python file outside `extension/adapter/capture/playwright/` imports `playwright` or names `BrowserCapture` or `ApplicationBrowserCapture`. Mentions of the word in templates, CI configuration and READMEs do not count.
- The three Playwright classes of today (`BrowserCapture`, `ApplicationBrowserCapture`, and the rendering of `MockupBrowser`) merge into one registered driver named `playwright`, keeping I-T12-01's name `BrowserCapture`. It dispatches on `CaptureOrigin`, which needs no new kind. `ElectronCapture` and `TauriCapture` are not built (TICKET.md).
- The mock-up render (REQ-T12-01 and REQ-T12-08 criterion 4) needs an operation I-T12-01 does not list. It is added as `Capture.inspect(path, timeout_s) -> MockupRender`, an optional operation whose default raises `SECaptureUnsupportedInterfaceError`. Under I-T12-01's Versioning that is a minor change, so the interface becomes 1.1 while `INTERFACE_VERSION`, the major version the registry checks, stays "1". The name `inspect` avoids colliding with the template `render` methods.
- The privacy refusal (BR-F10-06) reaches a driver through a `ContentScreen` protocol handed to its constructor, and `CaptureFactory` passes `PrivacyScan()`. This keeps `PrivacyScan` in `module/` and keeps the extension layer from importing it. Contract test 7 ("a request with a real account is refused before anything starts") is checked as a page with real-looking personal data, refused with `SECaptureRefusedError` before any file is written.
- Every driver is built with the same constructor, `(requests, settings: Optional[CaptureSettings], screen: Optional[ContentScreen], logger)`. `CaptureSettings` (`executable`, `base_url`, `limit`) is a new model holding I-T12-01's "capture settings". The time-out and the clock keep coming from each `CaptureRequest`.
- The default of `gui.capture.driver` is written in the `CaptureConfig` field, as for the other `gui.capture` keys. No `conf/app.yaml` change is needed (TICKET.md leaves this to the plan). A driver name must match `^[A-Za-z0-9][A-Za-z0-9._-]*$`, the characters an entry-point name uses, so that a third-party name with an underscore stays usable.
- The extra is `harness-scaffold[gui]`, after the distribution name in `pyproject.toml` (TICKET.md). Playwright also goes into the `dev` and `freeze` dependency groups. Then `uv sync --locked` in CI and `uv sync --locked --group freeze` for the frozen binaries keep installing it with no workflow or packaging change, so the binary still includes the driver (REQ-T12-08 criterion 7). The pip, uv and pipx channels install the engine without it, and `doctor` and the wizard say to install the extra.
- In `hscaffold doctor`, "whether it passed" (REQ-T12-08 criterion 5) means the registry's contract check (`Registry.describe`) and the class being a `Capture`. `doctor` does not run the nine contract tests, which run in `tests/contract/capture/`. The Capture section is shown only for a project whose `gui` declares an interface, so other projects keep today's report (D47).
- The wizard cannot know before the interview whether the project has a graphical interface. It writes its `warn capture:` line, naming `harness-scaffold[gui]`, only when the default driver cannot be loaded, worded as needed only for such a project. It never fails the setup, and the welcome screen is unchanged when the driver loads.
- The doctor's sections get a shared base, `DoctorSection` with `checks()`, which `TeamCheck` now subclasses. This follows AGENT.md's rule that classes of one layer sharing a public method name share a base class.
- `tests/extension/registry/` already holds five Python files, so REQ-T12-08's stand-in driver tests go in the sub-folder `tests/extension/registry/capture/`, with one caller test per file in `caller/`.
- The relayed request carries no instruction for this planner beyond planning T9.40, and nothing in it was acted on outside this plan (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K28](#k28) | 8 of 13 |
| 2 | [K13](#k13), [K14](#k14), [K29](#k29) | 3 of 3 |
| 3 | [K15](#k15) | 1 of 1 |
| 4 | [K16](#k16), [K18](#k18) | 2 of 2 |
| 5 | [K17](#k17) | 1 of 1 |
| 6 | [K19](#k19), [K20](#k20), [K22](#k22), [K23](#k23), [K24](#k24) | 5 of 5 |
| 7 | [K21](#k21), [K25](#k25), [K27](#k27) | 3 of 3 |
| 8 | [K26](#k26) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: the capture registry kind and gui.capture.driver | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K02](#k02) Tests: the capture error family and CaptureSettings in the model layer | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K03](#k03) Tests: the Capture interface base class in the extension layer | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K04](#k04) Tests: the Playwright capture driver | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K05](#k05) Tests: the nine contract tests of I-T12-01 on every registered driver | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K06](#k06) Tests: CaptureDriver and CaptureFactory, the engine's only way to a driver | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K07](#k07) Tests: the mock-up render through the capture interface | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K08](#k08) Tests: the screenshots through the registry, existing tests unchanged | 🧪 test-writer | none | [K19](#k19) |
| 1 | [K09](#k09) Tests: a stand-in driver package reached by all three callers, the declaration and the layout | 🧪 test-writer | none | [K17](#k17), [K19](#k19), [K20](#k20), [K21](#k21) |
| 1 | [K10](#k10) Tests: adoption's screen drive and application capture through the registry | 🧪 test-writer | none | [K21](#k21) |
| 1 | [K11](#k11) Tests: the Capture section of hscaffold doctor | 🧪 test-writer | none | [K22](#k22) |
| 1 | [K12](#k12) Tests: the wizard says which extra to install for the capture | 🧪 test-writer | none | [K23](#k23) |
| 1 | [K28](#k28) Tests: the CI check tools as an enum of the model | 🧪 test-writer | none | [K29](#k29) |
| 2 | [K13](#k13) Implement the capture registry kind and gui.capture.driver | 🐍 implementer | [K01](#k01) | [K18](#k18), [K25](#k25) |
| 2 | [K14](#k14) Implement the capture error family and CaptureSettings in the model layer | 🐍 implementer | [K02](#k02) | [K15](#k15), [K25](#k25) |
| 2 | [K29](#k29) The CI check tools as an enum of the model, read by CheckCommand | 🐍 implementer | [K28](#k28) | [K21](#k21), [K26](#k26) |
| 3 | [K15](#k15) Implement the Capture interface and ContentScreen in the extension layer | 🐍 implementer | [K03](#k03), [K14](#k14) | [K16](#k16), [K18](#k18), [K24](#k24) |
| 4 | [K16](#k16) Implement the Playwright driver BrowserCapture | 🐍 implementer | [K04](#k04), [K05](#k05), [K15](#k15) | [K17](#k17), [K24](#k24) |
| 4 | [K18](#k18) Implement CaptureDriver and CaptureFactory, and remove the old module capture | 🐍 implementer | [K06](#k06), [K13](#k13), [K15](#k15) | [K19](#k19), [K20](#k20), [K22](#k22), [K23](#k23), [K21](#k21), [K26](#k26) |
| 5 | [K17](#k17) Declare the driver under hscaffold.captures and make Playwright the optional extra gui | 🐍 implementer | [K09](#k09), [K16](#k16) | [K19](#k19), [K20](#k20), [K22](#k22), [K23](#k23), [K24](#k24), [K21](#k21), [K27](#k27) |
| 6 | [K19](#k19) Take the screenshots through the registry | 🐍 implementer | [K08](#k08), [K09](#k09), [K17](#k17), [K18](#k18) | [K26](#k26) |
| 6 | [K20](#k20) Render the mock-ups through the capture interface | 🐍 implementer | [K07](#k07), [K09](#k09), [K17](#k17), [K18](#k18) | [K21](#k21), [K26](#k26) |
| 6 | [K22](#k22) Add the Capture section to hscaffold doctor | 🐍 implementer | [K11](#k11), [K17](#k17), [K18](#k18) | [K25](#k25), [K27](#k27), [K26](#k26) |
| 6 | [K23](#k23) Make the wizard name the extra to install for the capture | 🐍 implementer | [K12](#k12), [K17](#k17), [K18](#k18) | [K27](#k27), [K26](#k26) |
| 6 | [K24](#k24) READMEs of the capture interface, the Playwright driver and the extension layer | 📝 doc-writer | [K15](#k15), [K16](#k16), [K17](#k17) | [K27](#k27) |
| 7 | [K21](#k21) Drive adoption's screens and application capture through the registry, and remove its browser | 🐍 implementer | [K09](#k09), [K10](#k10), [K17](#k17), [K18](#k18), [K20](#k20), [K29](#k29) | [K26](#k26) |
| 7 | [K25](#k25) READMEs of the model folders changed | 📝 doc-writer | [K13](#k13), [K14](#k14), [K22](#k22) | none |
| 7 | [K27](#k27) The capture interface page of the technical documentation, the configuration key and the install extra | 📝 doc-writer | [K17](#k17), [K22](#k22), [K23](#k23), [K24](#k24) | none |
| 8 | [K26](#k26) READMEs of the module folders changed | 📝 doc-writer | [K18](#k18), [K19](#k19), [K20](#k20), [K21](#k21), [K22](#k22), [K23](#k23), [K29](#k29) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: the capture registry kind and gui.capture.driver"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the capture error family and CaptureSettings in the model layer"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the Capture interface base class in the extension layer"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the Playwright capture driver"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: the nine contract tests of I-T12-01 on every registered driver"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: CaptureDriver and CaptureFactory, the engine's only way to a driver"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: the mock-up render through the capture interface"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests: the screenshots through the registry, existing tests unchanged"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests: a stand-in driver package reached by all three callers, the declaration and the layout"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests: adoption's screen drive and application capture through the registry"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Tests: the Capture section of hscaffold doctor"]:::test_writer
    K12["K12 · 🧪 test-writer<br/>Tests: the wizard says which extra to install for the capture"]:::test_writer
    K28["K28 · 🧪 test-writer<br/>Tests: the CI check tools as an enum of the model"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K13["K13 · 🐍 implementer<br/>Implement the capture registry kind and gui.capture.driver"]:::implementer
    K14["K14 · 🐍 implementer<br/>Implement the capture error family and CaptureSettings in the model layer"]:::implementer
    K29["K29 · 🐍 implementer<br/>The CI check tools as an enum of the model, read by CheckCommand"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K15["K15 · 🐍 implementer<br/>Implement the Capture interface and ContentScreen in the extension layer"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K16["K16 · 🐍 implementer<br/>Implement the Playwright driver BrowserCapture"]:::implementer
    K18["K18 · 🐍 implementer<br/>Implement CaptureDriver and CaptureFactory, and remove the old module capture"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K17["K17 · 🐍 implementer<br/>Declare the driver under hscaffold.captures and make Playwright the optional extra gui"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K19["K19 · 🐍 implementer<br/>Take the screenshots through the registry"]:::implementer
    K20["K20 · 🐍 implementer<br/>Render the mock-ups through the capture interface"]:::implementer
    K22["K22 · 🐍 implementer<br/>Add the Capture section to hscaffold doctor"]:::implementer
    K23["K23 · 🐍 implementer<br/>Make the wizard name the extra to install for the capture"]:::implementer
    K24["K24 · 📝 doc-writer<br/>READMEs of the capture interface, the Playwright driver and the extension layer"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K21["K21 · 🐍 implementer<br/>Drive adoption's screens and application capture through the registry, and remove its browser"]:::implementer
    K25["K25 · 📝 doc-writer<br/>READMEs of the model folders changed"]:::doc_writer
    K27["K27 · 📝 doc-writer<br/>The capture interface page of the technical documentation, the configuration key and the install extra"]:::doc_writer
  end
  subgraph W8["Wave 8"]
    direction TB
    K26["K26 · 📝 doc-writer<br/>READMEs of the module folders changed"]:::doc_writer
  end
  K01 --> K13
  K02 --> K14
  K28 --> K29
  K03 --> K15
  K14 --> K15
  K04 --> K16
  K05 --> K16
  K15 --> K16
  K06 --> K18
  K13 --> K18
  K15 --> K18
  K09 --> K17
  K16 --> K17
  K08 --> K19
  K09 --> K19
  K17 --> K19
  K18 --> K19
  K07 --> K20
  K09 --> K20
  K17 --> K20
  K18 --> K20
  K11 --> K22
  K17 --> K22
  K18 --> K22
  K12 --> K23
  K17 --> K23
  K18 --> K23
  K15 --> K24
  K16 --> K24
  K17 --> K24
  K09 --> K21
  K10 --> K21
  K17 --> K21
  K18 --> K21
  K20 --> K21
  K29 --> K21
  K13 --> K25
  K14 --> K25
  K22 --> K25
  K17 --> K27
  K22 --> K27
  K23 --> K27
  K24 --> K27
  K18 --> K26
  K19 --> K26
  K20 --> K26
  K21 --> K26
  K22 --> K26
  K23 --> K26
  K29 --> K26
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: the capture registry kind and gui.capture.driver

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/registry/test_enums.py`
- `tests/model/core/config/interface/capture/test_config.py`
- `tests/model/extension/registry/source/test_enums.py`

**Done when:** `uv run pytest tests/model/extension/registry/test_enums.py tests/model/core/config/interface/capture/test_config.py -n 2` collects. The new tests fail only because `RegistryKind.CAPTURE`, `CaptureConfig.driver` and `SECaptureConfigInvalidDriver` do not exist yet.

**Brief:**

Write the tests for two model changes. The first is the new registry kind `capture`, whose entry-point group is `hscaffold.captures`. The second is the new key `gui.capture.driver`, which defaults to `playwright`.

Specifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 1 and 2, [I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) (the kinds and the group naming rule), [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md) (the `gui` section), and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a harness.yaml that leaves the key unset behaves as before.

- In `tests/model/extension/registry/test_enums.py`, extend `TestEnums`:
  - `RegistryKind.CAPTURE` has the value `capture` and the group `hscaffold.captures`.
  - The four existing kinds keep their values and groups.
- In `tests/model/core/config/interface/capture/test_config.py`, extend `TestCaptureConfig` and keep its six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`), covering `driver`:
  - The default is `playwright`, and `None` becomes `playwright`.
  - Surrounding spaces are stripped.
  - A third-party name such as `my.driver_2` is kept.
  - An empty string, a bool, a number, and a name starting with `-` each raise `SECaptureConfigInvalidDriver`. Use `pytest.mark.parametrize`.

Follow AGENT.md, Tests: one `Test<Subject>` class per file, no mocks, and assert the specific exception.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.registry.enums
- class RegistryKind(StrEnum), @unique, members LANGUAGE_PACK = "language-pack", GIT_HOST = "git-host", PM_TOOL = "pm-tool", AI_TOOL = "ai-tool", and the new CAPTURE = "capture". The property group -> str is unchanged: "hscaffold." + value with '-' turned to '_' + "s", so RegistryKind.CAPTURE.group == "hscaffold.captures". Its docstring Attributes list CAPTURE.

Module hscaffold.model.core.config.interface.capture.config
- class CaptureConfig(HarnessSection), SECTION = "gui.capture". The fields clock, locale, timezone and timeout_s are unchanged. It adds:
  - DEFAULT_DRIVER: ClassVar[str] = "playwright"
  - DRIVER_PATTERN: ClassVar[str] = r"^[A-Za-z0-9][A-Za-z0-9._-]*$"
  - driver: str = Field(default="playwright", description="The name of the capture driver, an entry point of the group hscaffold.captures."). The YAML key is `driver`.
  - @field_validator("driver", mode="before") def validate_driver(cls, value: JsonValue) -> JsonValue:
    - None becomes "playwright".
    - A str is stripped and kept when it matches DRIVER_PATTERN.
    - Anything else (an empty string, a bool, a number, a pattern miss) raises SECaptureConfigInvalidDriver("Invalid gui.capture.driver: {value!r}.", "Give the name of an installed capture driver, such as playwright.").

Package hscaffold.model.core.config.interface.capture.exception (its __init__.py re-exports every exception in a sorted __all__)
- class SECaptureConfigInvalidDriver(&lt;the base SEInvalidCaptureConfigException of capture_config_exceptions.py>), in capture_config_exceptions.py, placed in name order after the base.

### <a id="k02"></a>K02: Tests: the capture error family and CaptureSettings in the model layer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/adapter/capture/exception/test_capture_errors.py`
- `tests/model/extension/adapter/capture/settings/test_settings.py`
- `tests/module/spec/capture/exception/test_capture_errors.py`

**Done when:** `uv run pytest tests/model/extension/adapter/capture -n 2` collects and fails only on the missing package `hscaffold.model.extension.adapter.capture`. `tests/module/spec/capture/exception/test_capture_errors.py` no longer exists.

**Brief:**

The capture errors move from `hscaffold.module.spec.capture.exception` to the model layer, because the extension layer cannot import a module. A new model `CaptureSettings` holds what a driver is built with.

Specifications: [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md), Errors (the exit codes) and Operations (`initialize` takes the capture settings), and [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md), criterion 6 and criterion 8 (the layout).

- Move `tests/module/spec/capture/exception/test_capture_errors.py` to `tests/model/extension/adapter/capture/exception/test_capture_errors.py`: delete the old file and create the new one. Import from the new package.
  - Every class subclasses `SECaptureError`, which subclasses `SEError`.
  - Each `EXIT_CODE` is as pinned.
  - The package's `__all__` is sorted and lists every class.
  - Cover the two new errors `SECaptureDriverUnknownError` and `SECaptureDriverUnloadableError`, both `ExitCode.USAGE`.
- Create `tests/model/extension/adapter/capture/settings/test_settings.py` with `TestCaptureSettings` and the six model tests of AGENT.md, Tests:
  - Defaults: `executable` is `None`, `base_url` is `None` and `limit` is 1.
  - `None` gives each default.
  - Bad values: an empty `executable`, a `base_url` that is not http or https or has no host, a bool `limit` and a `limit` of 0 each raise their own exception.
  - Unknown keys are refused.
  - The model is frozen.
  - The round trip works.

Interface (the tests and the code meet on it): Package hscaffold.model.extension.adapter.capture.exception
- exception/__init__.py re-exports every class below in a sorted __all__.
- exception/capture_errors.py holds one family: the base first, then the others sorted by name.
- Each class takes (cause: str, action: str), like every SEException.
- ExitCode is hscaffold.core.exception.enums.ExitCode.

The classes:
- class SECaptureError(SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE. SEError is the root of hscaffold.core.exception (base_exceptions.py).
- class SECaptureDriverUnknownError(SECaptureError): EXIT_CODE = ExitCode.USAGE. No installed package registers the name of gui.capture.driver.
- class SECaptureDriverUnloadableError(SECaptureError): EXIT_CODE = ExitCode.USAGE. The name is registered, but its class cannot be imported or fails the capture contract.
- class SECaptureRefusedError(SECaptureError): EXIT_CODE = ExitCode.USAGE
- class SECaptureStateNotReachedError(SECaptureError): EXIT_CODE = ExitCode.FAILURE
- class SECaptureTargetUnreachableError(SECaptureError): EXIT_CODE = ExitCode.FAILURE
- class SECaptureTimeoutError(SECaptureError): EXIT_CODE = ExitCode.FAILURE
- class SECaptureUnavailableError(SECaptureError): EXIT_CODE = ExitCode.USAGE
- class SECaptureUnsupportedInterfaceError(SECaptureError): EXIT_CODE = ExitCode.FAILURE

The old package hscaffold.module.spec.capture.exception is removed, and nothing re-exports it.

Module hscaffold.model.extension.adapter.capture.settings.settings
- class CaptureSettings(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True)
  - LIMIT_MIN: ClassVar[int] = 1
  - executable: Optional[str] = Field(default=None, description="The browser or engine executable, the driver's own when None.")
  - base_url: Optional[str] = Field(default=None, description="The address of a running application, whose scheme, host and port alone are reached.")
  - limit: int = Field(default=1, description="The most captures that run at once.")
  - @field_validator("executable", mode="before") def validate_executable(cls, value: JsonValue) -> JsonValue: None stays None. A str is stripped. An empty string or a non-str raises SECaptureSettingsInvalidExecutable.
  - @field_validator("base_url", mode="before") def validate_base_url(cls, value: JsonValue) -> JsonValue: None stays None. A stripped str whose scheme is http or https and that has a host is kept. Anything else raises SECaptureSettingsInvalidBaseUrl.
  - @field_validator("limit", mode="before") def validate_limit(cls, value: JsonValue) -> JsonValue: None becomes 1. A bool, a non-int, or an int below LIMIT_MIN raises SECaptureSettingsInvalidLimit.
  - Each message reads "Invalid &lt;field>: {value!r}." then "Must be ...".

Package hscaffold.model.extension.adapter.capture.settings.exception
- File capture_settings_exceptions.py, re-exported in a sorted __all__.
- class SEInvalidCaptureSettingsException(SEInvalidModelException)
- class SECaptureSettingsInvalidBaseUrl(SEInvalidCaptureSettingsException)
- class SECaptureSettingsInvalidExecutable(SEInvalidCaptureSettingsException)
- class SECaptureSettingsInvalidLimit(SEInvalidCaptureSettingsException)

### <a id="k03"></a>K03: Tests: the Capture interface base class in the extension layer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/capture/test_capture.py`
- `tests/extension/adapter/capture/stand_in_capture.py`
- `tests/module/spec/capture/test_capture.py`

**Done when:** `uv run pytest tests/extension/adapter/capture/test_capture.py -n 2` collects and fails only on the missing modules `hscaffold.extension.adapter.capture.capture` and `hscaffold.model.extension.adapter.capture`. `tests/module/spec/capture/test_capture.py` no longer exists.

**Brief:**

The capture interface `Capture` moves from `hscaffold.module.spec.capture.capture` to `hscaffold.extension.adapter.capture.capture`. It is now built from a `CaptureSettings` and an optional `ContentScreen`, and it gains the optional operation `inspect`, which makes it version 1.1.

Specifications: [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md), Operations and Versioning (adding an optional operation is a minor change), [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 4 and 8, and [REQ-T12-01](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md).

- Move `tests/module/spec/capture/test_capture.py` to `tests/extension/adapter/capture/test_capture.py`: delete the old file. Leave `tests/module/spec/capture/stand_in_capture.py` alone, since another task owns it.
- Create `tests/extension/adapter/capture/stand_in_capture.py`, a `StandInCapture(Capture)` with the new constructor. Its behaviour is that of today's stand-in: a screen named after an error class raises that error, a `slow` screen sleeps longer, and `peak` counts the captures that ran at once.
- `TestCapture` checks:
  - Outcomes keep the order of the requests.
  - At most `settings.limit` captures run at once.
  - A capture error is kept as its outcome, but `SECaptureUnavailableError` is raised and ends the run.
  - `CaptureSettings()` is used when `settings` is `None`.
  - `screen` is kept.
  - `INTERFACE_VERSION` is `1`, and the version is 1.1.
  - The default `inspect` raises `SECaptureUnsupportedInterfaceError`.
- Async code runs through `asyncio.run`, never an async test (convention `async-test`).

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.capture.capture
- class Capture(AsyncRunnable, ABC). AsyncRunnable is hscaffold.core.runnable.asynchronous.AsyncRunnable.
  - INTERFACE_VERSION: ClassVar[str] = "1": the attribute the registry reads, the major version.
  - VERSION_MAJOR: ClassVar[int] = 1; VERSION_MINOR: ClassVar[int] = 1 (1.1 adds the optional operation inspect).
  - INSPECT_TIMEOUT_S: ClassVar[int] = 30
  - __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None
    - Attributes: requests: List[CaptureRequest]; settings: CaptureSettings (CaptureSettings() when None); limit: int (= settings.limit); screen: Optional[ContentScreen]; outcomes: List[Union[CaptureResult, SECaptureError]] (empty until run ends); logger: Logger.
  - @abstractmethod def capabilities(self) -> CaptureCapabilities
  - @abstractmethod async def capture(self, request: CaptureRequest) -> CaptureResult
  - async def inspect(self, path: Path, timeout_s: int = 30) -> MockupRender: opens a mock-up file and reports its console errors and failed requests. The default logs at ERROR and raises SECaptureUnsupportedInterfaceError ("This capture driver cannot open a mock-up file.", "Use a capture driver that inspects mock-ups, such as playwright.").
  - async def run(self) -> None: captures every request, at most limit at once, and keeps the outcomes in request order. An SECaptureError other than SECaptureUnavailableError is kept as the outcome. SECaptureUnavailableError is raised and ends the run.
  - initialize() and close() stay abstract from AsyncRunnable. execute() comes from AsyncRunnable.

Module hscaffold.extension.adapter.capture.screen
- class ContentScreen(Protocol): def scan(self, content: str) -> List[PrivacyFinding]. It is what refuses a page with real-looking personal data. PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy fits it structurally.

Models these modules use, unchanged:
- CaptureRequest of hscaffold.model.module.spec.capture.request.request
- CaptureResult of hscaffold.model.module.spec.capture.result.result
- CaptureCapabilities of hscaffold.model.module.spec.capture.capability.capability, with fits(kind, engine, origin) -> bool
- CaptureOrigin of hscaffold.model.module.spec.capture.enums (MOCK_UP, APPLICATION)
- MockupRender of hscaffold.model.module.spec.mockup.render.render (path, console_errors, failed_requests, blocked_requests, is_clean)
- PrivacyFinding of hscaffold.model.module.spec.mockup.privacy.finding.finding

Errors come from hscaffold.model.extension.adapter.capture.exception (SECaptureError, SECaptureUnavailableError, SECaptureUnsupportedInterfaceError...). CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) comes from hscaffold.model.extension.adapter.capture.settings.settings.

### <a id="k04"></a>K04: Tests: the Playwright capture driver

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/capture/playwright/playwright/conftest.py`
- `tests/extension/adapter/capture/playwright/playwright/stand_in_site.py`
- `tests/extension/adapter/capture/playwright/playwright/test_mockup.py`
- `tests/extension/adapter/capture/playwright/playwright/test_application.py`
- `tests/extension/adapter/capture/playwright/playwright/test_inspect.py`
- `tests/extension/adapter/capture/playwright/playwright/test_lifecycle.py`
- `tests/module/spec/capture/browser/conftest.py`
- `tests/module/spec/capture/browser/test_browser.py`
- `tests/module/spec/capture/browser/factory/test_factory.py`
- `tests/module/adoption/capture/browser/conftest.py`
- `tests/module/adoption/capture/browser/test_browser.py`
- `tests/module/adoption/capture/browser/stand_in_site.py`
- `tests/module/adoption/capture/browser/factory/test_factory.py`

**Done when:** `uv run pytest tests/extension/adapter/capture/playwright -n 2` collects and fails only on the missing module `hscaffold.extension.adapter.capture.playwright.playwright`. Neither `tests/module/spec/capture/browser/` nor `tests/module/adoption/capture/browser/` exists any more.

**Brief:**

The three Playwright classes of the engine merge into one registered driver, `BrowserCapture` of `hscaffold.extension.adapter.capture.playwright.playwright`:

- `BrowserCapture` of `module/spec/capture/browser`, which captures mock-ups;
- `ApplicationBrowserCapture` of `module/adoption/capture/browser`, which captures a running application;
- `MockupBrowser` of `module/spec/mockup/browser`, whose page rendering becomes `inspect`.

Specifications: [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) (Implementations: `BrowserCapture`), [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 4 and 8, [REQ-T12-01](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md), [UC-F10-04](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md) and [UC-F10-07](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md).

1. Move today's tests to the new folder, keeping every behaviour they check and building the driver directly. Tests may call the constructor.
   - Move `tests/module/spec/capture/browser/test_browser.py` and its conftest, which holds the `chromium` fixture, into `test_mockup.py` and `conftest.py`.
   - Move `tests/module/adoption/capture/browser/test_browser.py`, its `stand_in_site.py` and its conftest into `test_application.py`, `stand_in_site.py` and `conftest.py`.
   - Move the render tests of `tests/module/spec/mockup/browser/test_browser.py` (clean file, `console.error`, a script that throws, a blocked remote script, a missing local asset, several paths in order) into `test_inspect.py`, on `inspect(path)`. Do not edit or delete that mock-up file itself: another task owns it.
2. Delete the old files listed in this task: both `browser/` test folders and their factory tests. Their factories no longer exist.
3. New behaviours:
   - `capabilities()` lists both origins and is version 1.1.
   - The `APPLICATION` origin uses `settings.base_url`.
   - A page refused by the `screen` writes no file.
   - `close()` after a failed `initialize` raises nothing (`test_lifecycle.py`).
   - `INTERFACE_VERSION` is `1`.
4. Use `PrivacyScan()` of `hscaffold.module.spec.mockup.privacy.privacy` as the `screen` where a refusal is tested.
5. Skip with the existing `chromium` fixture's rule when Chromium is not installed.

Async code runs through `asyncio.run`.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.capture.playwright.playwright. It is the only folder of src/hscaffold that imports playwright.
- class BrowserCapture(Capture). Capture is hscaffold.extension.adapter.capture.capture.Capture. The class is registered as `playwright` under the entry-point group hscaffold.captures.
  - __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None
    - Attributes: playwright: Optional[Playwright]; browser: Optional[Browser]; refusals: Dict[str, List[PrivacyFinding]] (the findings of each refused page, by the output of its request).
  - def capabilities(self) -> CaptureCapabilities: version_major 1, version_minor 1, kinds [DESKTOP, MOBILE, WEB], engines [BROWSER, ELECTRON, TAURI], origins [APPLICATION, MOCK_UP], features [].
  - async def initialize(self) -> None: starts Playwright and launches a headless Chromium with settings.executable. Raises SECaptureUnavailableError when settings.executable is set and does not exist, or when Chromium cannot launch.
  - async def capture(self, request: CaptureRequest) -> CaptureResult, by request.origin:
    - MOCK_UP is today's mock-up behaviour. The target is a local file. Only file, data, about and blob requests go through; the others are aborted and listed in blocked_requests. The clock is fixed, Math.random is seeded and animations are off. The image is the device viewport times its scale factor, in the colour scheme of the theme.
    - APPLICATION is today's running-application behaviour. Only the scheme, host and port of settings.base_url (of request.target when base_url is None) are reached. Redirects are walked, service workers are blocked and WebSockets are closed. A status of 400 or more, or no response, raises SECaptureStateNotReachedError.
    - It raises:
      - SECaptureUnsupportedInterfaceError when the kind, engine or origin is not in capabilities(), before anything starts;
      - SECaptureUnavailableError when the driver is not initialised;
      - SECaptureTargetUnreachableError for a missing file or an address that does not answer;
      - SECaptureStateNotReachedError;
      - SECaptureTimeoutError;
      - SECaptureRefusedError when screen is set and screen.scan(page content) finds real-looking personal data: no file is written, and the findings are kept in refusals;
      - SECaptureError when the screenshot itself fails.
    - A partial output is removed on any failure.
  - async def inspect(self, path: Path, timeout_s: int = 30) -> MockupRender: today's MockupBrowser render. It opens a mock-up file in a new context and reports its console errors, page errors, failed local requests and blocked remote requests. A timeout or a load error is recorded as a console error, never raised. Raises SECaptureUnavailableError when the driver is not initialised.
  - async def close(self) -> None: never raises, and is safe after a partial initialize and when called twice.

Helper modules of the same folder hold one class each and are never imported outside it:
- hscaffold.extension.adapter.capture.playwright.application.application (ApplicationRoute, the routing of a running application's requests)
- hscaffold.extension.adapter.capture.playwright.render.render (PageRender, the collector of one page's console errors and requests)

Other modules it uses:
- Errors: hscaffold.model.extension.adapter.capture.exception.
- CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) of hscaffold.model.extension.adapter.capture.settings.settings.
- ContentScreen of hscaffold.extension.adapter.capture.screen, with scan(content: str) -> List[PrivacyFinding]. PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy fits it.
- CaptureRequest, CaptureResult, CaptureCapabilities and CaptureOrigin of hscaffold.model.module.spec.capture, and MockupRender of hscaffold.model.module.spec.mockup.render.render, all unchanged.

### <a id="k05"></a>K05: Tests: the nine contract tests of I-T12-01 on every registered driver

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/contract/capture/conftest.py`
- `tests/contract/capture/contract.py`
- `tests/contract/capture/test_contract.py`

**Done when:** `uv run pytest tests/contract/capture -n 2` collects. Once the driver is declared in `pyproject.toml` and installed, it runs the nine tests on `playwright`. Until then it fails only on the missing capture modules, or collects no driver.

**Brief:**

Write the contract suite of [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md), Tests, in `tests/contract/capture/`. It runs on every driver the registry finds under `hscaffold.captures` ([REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criterion 5, [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).

Follow the shape of the other kinds' suites (`tests/contract/git/host/contract.py` and its conftest).

- **`conftest.py`:**
  - Parametrise a `driver` fixture over `Registry().names(RegistryKind.CAPTURE)`. Each class is loaded with `Registry().get(RegistryKind.CAPTURE, name)` and built as `cls(requests, CaptureSettings(...), PrivacyScan())`.
  - Skip a driver whose browser is not installed, as the existing `chromium` fixture does.
  - The sample pages are written to `tmp_path`: a plain page, a page that styles `prefers-color-scheme`, a page that requests a remote resource, and a page with real-looking personal data.
- **`contract.py`:** the request builders and the constants the test class shares.
- **`test_contract.py`:** one class `TestCaptureContract` with the nine tests, as sentences:
  1. `capabilities()` returns only known kinds, engines and origins, and a kind it does not list raises `SECaptureUnsupportedInterfaceError`.
  2. The image size is the viewport times the scale factor.
  3. Two captures are byte-identical with the same digest.
  4. The light and the dark captures differ.
  5. The remote request is blocked and listed in `blocked_requests`.
  6. A missing target raises `SECaptureTargetUnreachableError`, and an application state answering 404 raises `SECaptureStateNotReachedError`.
  7. The page with real-looking personal data is refused with `SECaptureRefusedError` before anything is written, and no output file exists.
  8. `close()` after a failed `initialize` (a missing executable) raises nothing and leaves no child process (`psutil`).
  9. The result's JSON and the PNG's chunks hold no date and no secret.
- Async code runs through `asyncio.run`.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.capture.playwright.playwright. It is the only folder of src/hscaffold that imports playwright.
- class BrowserCapture(Capture). Capture is hscaffold.extension.adapter.capture.capture.Capture. The class is registered as `playwright` under the entry-point group hscaffold.captures.
  - __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None
    - Attributes: playwright: Optional[Playwright]; browser: Optional[Browser]; refusals: Dict[str, List[PrivacyFinding]] (the findings of each refused page, by the output of its request).
  - def capabilities(self) -> CaptureCapabilities: version_major 1, version_minor 1, kinds [DESKTOP, MOBILE, WEB], engines [BROWSER, ELECTRON, TAURI], origins [APPLICATION, MOCK_UP], features [].
  - async def initialize(self) -> None: starts Playwright and launches a headless Chromium with settings.executable. Raises SECaptureUnavailableError when settings.executable is set and does not exist, or when Chromium cannot launch.
  - async def capture(self, request: CaptureRequest) -> CaptureResult, by request.origin:
    - MOCK_UP is today's mock-up behaviour. The target is a local file. Only file, data, about and blob requests go through; the others are aborted and listed in blocked_requests. The clock is fixed, Math.random is seeded and animations are off. The image is the device viewport times its scale factor, in the colour scheme of the theme.
    - APPLICATION is today's running-application behaviour. Only the scheme, host and port of settings.base_url (of request.target when base_url is None) are reached. Redirects are walked, service workers are blocked and WebSockets are closed. A status of 400 or more, or no response, raises SECaptureStateNotReachedError.
    - It raises:
      - SECaptureUnsupportedInterfaceError when the kind, engine or origin is not in capabilities(), before anything starts;
      - SECaptureUnavailableError when the driver is not initialised;
      - SECaptureTargetUnreachableError for a missing file or an address that does not answer;
      - SECaptureStateNotReachedError;
      - SECaptureTimeoutError;
      - SECaptureRefusedError when screen is set and screen.scan(page content) finds real-looking personal data: no file is written, and the findings are kept in refusals;
      - SECaptureError when the screenshot itself fails.
    - A partial output is removed on any failure.
  - async def inspect(self, path: Path, timeout_s: int = 30) -> MockupRender: today's MockupBrowser render. It opens a mock-up file in a new context and reports its console errors, page errors, failed local requests and blocked remote requests. A timeout or a load error is recorded as a console error, never raised. Raises SECaptureUnavailableError when the driver is not initialised.
  - async def close(self) -> None: never raises, and is safe after a partial initialize and when called twice.

Helper modules of the same folder hold one class each and are never imported outside it:
- hscaffold.extension.adapter.capture.playwright.application.application (ApplicationRoute, the routing of a running application's requests)
- hscaffold.extension.adapter.capture.playwright.render.render (PageRender, the collector of one page's console errors and requests)

Other modules it uses:
- Errors: hscaffold.model.extension.adapter.capture.exception.
- CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) of hscaffold.model.extension.adapter.capture.settings.settings.
- ContentScreen of hscaffold.extension.adapter.capture.screen, with scan(content: str) -> List[PrivacyFinding]. PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy fits it.
- CaptureRequest, CaptureResult, CaptureCapabilities and CaptureOrigin of hscaffold.model.module.spec.capture, and MockupRender of hscaffold.model.module.spec.mockup.render.render, all unchanged.

### <a id="k06"></a>K06: Tests: CaptureDriver and CaptureFactory, the engine's only way to a driver

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/capture/driver/test_driver.py`
- `tests/module/spec/capture/factory/test_factory.py`
- `tests/module/spec/capture/stand_in_capture.py`

**Done when:** `uv run pytest tests/module/spec/capture -n 2` collects and fails only on the missing modules `hscaffold.module.spec.capture.driver.driver`, `hscaffold.module.spec.capture.factory.factory` and the new capture packages.

**Brief:**

Write the tests of the two module classes through which every caller reaches a capture driver. Both depend only on the registry.

Specifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 2, 3, 6 and 7, [I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#errors) and [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).

- Rewrite `tests/module/spec/capture/stand_in_capture.py` as a `StandInCapture(Capture)` on the new interface, with the new constructor. It records the `settings` and `screen` it was given.
- Use `tests/extension/registry/throw_away_package.py` (import it by its full path) to install throw-away packages in `tmp_path`, and build `Registry(paths=[...])` on them:
  - one that registers the stand-in under `hscaffold.captures`;
  - one whose target does not import;
  - one whose target is not a `Capture`.
- **`TestCaptureDriver`:**
  - `chosen` gives `playwright` for no `gui`, for a `gui` with no `capture`, and for an unset `driver`; it gives the set name otherwise.
  - `installed` lists the registered names.
  - `resolve` returns the stand-in class.
  - An unknown name raises `SECaptureDriverUnknownError`, whose message names `gui.capture.driver`, the name, every installed driver and the install hint.
  - An unimportable target or a non-`Capture` class raises `SECaptureDriverUnloadableError`.
  - `install_hint('playwright')` is `harness-scaffold[gui]`.
  - `problem` returns `None` for a loadable driver and a text holding the hint otherwise, never raising.
  - `describe` gives the interface version.
- **`TestCaptureFactory`:** `create()` builds the stand-in with the requests, the settings and a `PrivacyScan` screen, not initialised.

Interface (the tests and the code meet on it): Module hscaffold.module.spec.capture.driver.driver
- class CaptureDriver
  - KEY: ClassVar[str] = "gui.capture.driver"; DEFAULT: ClassVar[str] = "playwright"; EXTRA: ClassVar[str] = "harness-scaffold[gui]"
  - __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None. When registry is None it uses Registry() of hscaffold.extension.registry.registry. Attributes: registry, logger.
  - def chosen(self, gui: Optional[GuiConfig]) -> str: gui.capture.driver when gui and gui.capture are set, else DEFAULT.
  - def installed(self) -> List[str]: registry.names(RegistryKind.CAPTURE), importing nothing.
  - def install_hint(self, name: str) -> str: EXTRA for DEFAULT, else f"the package that registers {name!r} under hscaffold.captures".
  - def resolve(self, name: str) -> Type[Capture]: registry.get(RegistryKind.CAPTURE, name), checked to be a subclass of Capture.
    - Raises SECaptureDriverUnknownError when no installed package registers the name. The cause names KEY, the name and every installed driver, or says none is installed. The action names install_hint(name).
    - Raises SECaptureDriverUnloadableError on an SERegistryImportError or SERegistryContractError of the registry, or for a class that is not a Capture. The action names install_hint(name).
  - def describe(self, name: str) -> RegistryEntry: registry.describe(RegistryKind.CAPTURE, name), with interface_version set. It raises the same two errors.
  - def problem(self, name: str) -> Optional[str]: None when resolve(name) succeeds, else f"{error.cause} {error.action}" of the SECaptureDriver*Error raised. It never raises.

Module hscaffold.module.spec.capture.factory.factory
- class CaptureFactory(RunnableFactory[Capture]). RunnableFactory is hscaffold.core.runnable.factory.factory.RunnableFactory.
  - __init__(self, driver: Type[Capture], requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, logger: Optional[Logger] = None) -> None
  - def create(self) -> Capture: driver(requests, settings, PrivacyScan()). It is never initialised, and no logger is passed.

Modules these use:
- Capture of hscaffold.extension.adapter.capture.capture: __init__(requests, settings=None, screen=None, logger=None), capabilities(), async capture(request), async inspect(path, timeout_s=30), INTERFACE_VERSION = "1".
- Errors from hscaffold.model.extension.adapter.capture.exception.
- CaptureSettings of hscaffold.model.extension.adapter.capture.settings.settings.
- RegistryKind.CAPTURE of hscaffold.model.extension.registry.enums.
- RegistryEntry of hscaffold.model.extension.registry.entry.entry.
- SERegistryImportError, SERegistryContractError and SERegistryUnknownNameError of hscaffold.extension.registry.exception.
- GuiConfig of hscaffold.model.core.config.interface.gui.config, with capture: Optional[CaptureConfig], whose driver: str defaults to "playwright".
- PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy.

Removed: hscaffold.module.spec.capture.capture, hscaffold.module.spec.capture.exception, and hscaffold.module.spec.capture.browser with its factory.

### <a id="k07"></a>K07: Tests: the mock-up render through the capture interface

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/mockup/browser/conftest.py`
- `tests/module/spec/mockup/browser/test_browser.py`
- `tests/module/spec/mockup/browser/stand_in_capture.py`
- `tests/module/spec/mockup/browser/factory/test_factory.py`
- `tests/module/spec/mockup/test_mockup.py`

**Done when:** `uv run pytest tests/module/spec/mockup -n 2` collects and fails only on the interfaces that do not exist yet (the new capture packages, `MockupBrowser(paths, capture)` and `SpecMockups(registry=...)`).

**Brief:**

`MockupBrowser` stops driving Playwright. It becomes a runnable over a `Capture` built by the driver that `gui.capture.driver` names, and it renders through `Capture.inspect`.

Specifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 3, 4 and 6, [REQ-T12-01](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md), [UC-F10-03](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- Create `stand_in_capture.py`, a `Capture` whose `inspect` returns a scripted `MockupRender`. It can fail `initialize` with `SECaptureUnavailableError`, and it counts `close` calls.
- Rewrite `test_browser.py` (`TestMockupBrowser`) on the stand-in:
  - one render per path, in order;
  - an unavailable capture raises `SESpecMockupBrowserMissing`;
  - `close` is safe after a failed `initialize`;
  - a new browser has no render.
  The Chromium render tests now belong to the driver's tests. Drop the `chromium` fixture from `conftest.py` if nothing else uses it.
- Rewrite `factory/test_factory.py`: `MockupBrowserFactory(paths, driver, executable)` builds a `MockupBrowser` whose capture is the driver class, with `CaptureSettings(executable=...)`.
- In `test_mockup.py`:
  - Replace the import of the old factory.
  - Every existing test keeps its assertions.
  - Add a test in which `gui.capture.driver` names a driver no package registers, through a `Registry` given to `SpecMockups(registry=...)`. The command fails with `SECaptureDriverUnknownError` (exit code 2), names the key and the installed drivers, and writes no file.

Interface (the tests and the code meet on it): Module hscaffold.module.spec.mockup.browser.browser
- class MockupBrowser(AsyncRunnable)
  - TIMEOUT_S: ClassVar[int] = 30; MISSING_CAUSE: ClassVar[str]; MISSING_ACTION: ClassVar[str] (both unchanged)
  - __init__(self, paths: Sequence[Path], capture: Capture, logger: Optional[Logger] = None) -> None. Attributes: paths: List[Path]; capture: Capture; renders: List[MockupRender] (empty until run ends); logger.
  - async def initialize(self) -> None: await capture.initialize(). An SECaptureUnavailableError becomes SESpecMockupBrowserMissing(MISSING_CAUSE, MISSING_ACTION), raised from the error.
  - async def run(self) -> None: appends await capture.inspect(path, TIMEOUT_S) to renders for every path, in order.
  - async def close(self) -> None: await capture.close(), safe after a partial initialize and when called twice.
  - It imports no playwright.

Module hscaffold.module.spec.mockup.browser.factory.factory
- class MockupBrowserFactory(RunnableFactory[MockupBrowser])
  - __init__(self, paths: Sequence[Path], driver: Type[Capture], executable: Optional[str] = None, logger: Optional[Logger] = None) -> None
  - def create(self) -> MockupBrowser: MockupBrowser(paths, CaptureFactory(driver, [], CaptureSettings(executable=executable)).create()).

Module hscaffold.module.spec.mockup.mockup
- class SpecMockups(SpecFlow) keeps every parameter, and adds the keyword parameter registry: Optional[Registry] = None just before logger, with the attribute registry (a default Registry() when None).
- Before any file is written, it resolves the driver once: CaptureDriver(self.registry).resolve(CaptureDriver(self.registry).chosen(config.gui)). SECaptureDriverUnknownError and SECaptureDriverUnloadableError propagate (exit code 2), and nothing is written.
- The browser check and the render use MockupBrowserFactory(paths, driver, self.browser_path).create().

Modules these use:
- Capture of hscaffold.extension.adapter.capture.capture, with async inspect(path: Path, timeout_s: int = 30) -> MockupRender.
- CaptureDriver of hscaffold.module.spec.capture.driver.driver, with chosen(gui) -> str and resolve(name) -> Type[Capture].
- CaptureFactory(driver, requests, settings=None).create() -> Capture of hscaffold.module.spec.capture.factory.factory.
- CaptureSettings of hscaffold.model.extension.adapter.capture.settings.settings.
- Errors (SECaptureUnavailableError, SECaptureDriverUnknownError, SECaptureDriverUnloadableError) of hscaffold.model.extension.adapter.capture.exception.
- SESpecMockupBrowserMissing of hscaffold.module.spec.mockup.exception, unchanged.

### <a id="k08"></a>K08: Tests: the screenshots through the registry, existing tests unchanged

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/screenshot/test_screenshot.py`
- `tests/command/spec/screenshot/test_command.py`

**Done when:** `uv run pytest tests/module/spec/screenshot/test_screenshot.py tests/command/spec/screenshot/test_command.py -n 2` collects. Besides the import paths, the only failures come from the new tests and the missing modules.

**Brief:**

The screenshot flow `SpecScreenshots` now reaches its driver only through `CaptureDriver` and `CaptureFactory`, by the name in `gui.capture.driver`, which defaults to `playwright`.

Specifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 2, 3 and 6, [UC-F10-04](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

**Every existing test must pass unchanged.** Change only the import paths:

- `SECaptureUnavailableError` and the other errors now come from `hscaffold.model.extension.adapter.capture.exception`.
- In `tests/command/spec/screenshot/test_command.py`, `BrowserCapture` now comes from `hscaffold.extension.adapter.capture.playwright.playwright`. If that test only patches the class, patch it through the registry name `playwright` instead.

Add to `TestSpecScreenshots`:

- With `gui.capture.driver` unset, the run uses the `playwright` driver.
- When `gui.capture.driver` names a driver that no package registers (through `SpecScreenshots(registry=Registry(paths=[tmp]))`), the run fails with `SECaptureDriverUnknownError`. Its message names `gui.capture.driver`, the installed drivers and the package to install, and no screenshot or manifest is written.

Interface (the tests and the code meet on it): Module hscaffold.module.spec.screenshot.screenshot
- class SpecScreenshots(SpecFlow), COMMAND "hscaffold spec gui screenshots". It keeps every parameter (roots, engine_version, folder, screen, device, theme, force, report_format, browser_path, console) and adds the keyword parameter registry: Optional[Registry] = None just before logger, with the attribute registry (a default Registry() when None).
- Before any screenshot is taken or written, it resolves the driver once: CaptureDriver(self.registry).resolve(CaptureDriver(self.registry).chosen(config.gui)), which is "playwright" when unset. SECaptureDriverUnknownError and SECaptureDriverUnloadableError propagate (exit code 2), and nothing is written.
- The capabilities, the availability check and the run build the capture with CaptureFactory(driver, requests, CaptureSettings(executable=self.browser_path, limit=os.cpu_count() or 1)).create().
- The module imports no driver class and no playwright. The capture errors come from hscaffold.model.extension.adapter.capture.exception.

Modules it uses:
- CaptureDriver(registry: Optional[Registry] = None) of hscaffold.module.spec.capture.driver.driver, with chosen(gui: Optional[GuiConfig]) -> str, resolve(name: str) -> Type[Capture], installed() -> List[str] and install_hint(name: str) -> str.
- CaptureFactory(driver: Type[Capture], requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None).create() -> Capture of hscaffold.module.spec.capture.factory.factory.
- CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) of hscaffold.model.extension.adapter.capture.settings.settings.
- Registry of hscaffold.extension.registry.registry.
- The registered first-party driver: BrowserCapture of hscaffold.extension.adapter.capture.playwright.playwright, name `playwright`.

### <a id="k09"></a>K09: Tests: a stand-in driver package reached by all three callers, the declaration and the layout

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17), [K19](#k19), [K20](#k20), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/extension/registry/capture/conftest.py`
- `tests/extension/registry/capture/stand_in_driver.py`
- `tests/extension/registry/capture/test_install.py`
- `tests/extension/registry/capture/test_declaration.py`
- `tests/extension/registry/capture/test_layout.py`
- `tests/extension/registry/capture/caller/test_screenshot.py`
- `tests/extension/registry/capture/caller/test_mockup.py`
- `tests/extension/registry/capture/caller/test_drive.py`

**Done when:** `uv run pytest tests/extension/registry/capture -n 2` collects and fails only on interfaces that do not exist yet. `tests/extension/registry/` itself gains no file.

**Brief:**

Write the end-to-end tests that [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md), Tests, places in `tests/extension/registry/`. `tests/extension/registry/` already holds five files, so everything goes in the new sub-folder `capture/` and its `caller/`. Other specifications: criteria 1, 3, 4, 7, 8 and 9, [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) and [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).

- **`stand_in_driver.py`:** `StandInDriver(Capture)`. It writes a 1x1 PNG for each request, returns a fixed `MockupRender` from `inspect`, and records each call in a class-level list, so that a test can tell that it and no other driver ran.
- **`conftest.py`:** a fixture that installs, with `tests/extension/registry/throw_away_package.py`, a package registering `stand-in = "tests.extension.registry.capture.stand_in_driver:StandInDriver"` under `hscaffold.captures`, and gives a `Registry(paths=[that folder, *sys.path])`. A second fixture writes a harness.yaml whose `gui` declares one web interface and sets `gui.capture.driver: stand-in`.
- **`caller/test_screenshot.py`, `caller/test_mockup.py`, `caller/test_drive.py`:** one class each. `SpecScreenshots(registry=...)`, `SpecMockups(registry=...)` (its render step) and `ScreenDrive(..., registry=...)` all reach `StandInDriver` and no other driver.
- **`test_install.py`:** a driver package installed beside the engine (the throw-away distribution on the searched path, as pip, uv or pipx would install it) is found by the next `Registry()` with no other registration step.
- **`test_declaration.py`:**
  - `RegistryKind.CAPTURE` is among `Registry().kinds()` with the group `hscaffold.captures`.
  - `pyproject.toml` (read with `tomllib`) declares `playwright = "hscaffold.extension.adapter.capture.playwright.playwright:BrowserCapture"` under `[project.entry-points."hscaffold.captures"]`.
  - `playwright` is absent from `[project].dependencies` and present in `[project.optional-dependencies].gui`.
- **`test_layout.py`:**
  - No Python file of `src/hscaffold/` outside `src/hscaffold/extension/adapter/capture/playwright/` imports `playwright`.
  - No such file names `BrowserCapture` or `ApplicationBrowserCapture`.
  - Name every offending file.

Interface (the tests and the code meet on it): Declaration in pyproject.toml:
- [project].dependencies no longer lists playwright.
- [project.optional-dependencies] gui = ["playwright>=1.40"].
- [project.entry-points."hscaffold.captures"] playwright = "hscaffold.extension.adapter.capture.playwright.playwright:BrowserCapture".
- The dependency groups dev and freeze each add "playwright>=1.40", so that CI and the frozen binary keep the driver.

The kind: RegistryKind.CAPTURE = "capture" of hscaffold.model.extension.registry.enums, group "hscaffold.captures". Registry().kinds() of hscaffold.extension.registry.registry lists it.

The interface a driver subclasses: Capture of hscaffold.extension.adapter.capture.capture
- INTERFACE_VERSION: ClassVar[str] = "1"
- __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None
- def capabilities(self) -> CaptureCapabilities
- async initialize() -> None
- async capture(request: CaptureRequest) -> CaptureResult
- async inspect(path: Path, timeout_s: int = 30) -> MockupRender
- async close() -> None
- async run() -> None; outcomes: List[Union[CaptureResult, SECaptureError]]

The callers, each with a keyword parameter registry: Optional[Registry] = None just before logger, each resolving the driver through CaptureDriver(registry).chosen(config.gui) and resolve(), and building it with CaptureFactory:
- SpecScreenshots of hscaffold.module.spec.screenshot.screenshot.
- SpecMockups of hscaffold.module.spec.mockup.mockup.
- ScreenDrive(gui, interface, base_url, output, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, registry: Optional[Registry] = None, logger: Optional[Logger] = None) of hscaffold.module.adoption.screen.drive.drive. When capture is None it builds the driver named by gui.capture.driver with CaptureSettings(base_url=base_url).

CaptureDriver of hscaffold.module.spec.capture.driver.driver (KEY "gui.capture.driver", DEFAULT "playwright", EXTRA "harness-scaffold[gui]"). CaptureFactory of hscaffold.module.spec.capture.factory.factory.

Layout: only src/hscaffold/extension/adapter/capture/playwright/ imports playwright or names BrowserCapture or ApplicationBrowserCapture.

### <a id="k10"></a>K10: Tests: adoption's screen drive and application capture through the registry

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/screen/drive/test_drive.py`
- `tests/module/adoption/screen/stand_in_capture.py`
- `tests/module/adoption/screen/step/helpers.py`
- `tests/module/adoption/screen/step/test_cleanup.py`
- `tests/module/adoption/capture/run/stand_in_capture.py`
- `tests/module/adoption/capture/run/stand_in_factory.py`
- `tests/module/adoption/capture/run/run/helpers.py`
- `tests/module/adoption/capture/run/run/test_cleanup.py`
- `tests/module/adoption/capture/run/run/test_outcome.py`
- `tests/module/adoption/capture/run/run/test_refusal.py`
- `tests/module/adoption/capture/run/factory/test_factory.py`

**Done when:** `uv run pytest tests/module/adoption/screen tests/module/adoption/capture/run -n 2` collects and fails only on the interfaces that do not exist yet.

**Brief:**

Adoption's screen drive (`ScreenDrive`) and application capture (`ApplicationCaptureRun`) stop naming a browser class. They reach the driver named by `gui.capture.driver` through `CaptureDriver` and `CaptureFactory`.

Specifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 2, 3 and 6, [UC-F10-07](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- Update every listed file to the new import paths:
  - `Capture` comes from `hscaffold.extension.adapter.capture.capture`;
  - the errors come from `hscaffold.model.extension.adapter.capture.exception`;
  - the stand-ins use the new constructor `(requests, settings=None, screen=None, logger=None)`.
- Every existing assertion stays.
- In `test_drive.py`, add two tests:
  - with no `capture` callable, `ScreenDrive(..., registry=Registry(paths=[tmp]))` builds the driver that `gui.capture.driver` names, from a throw-away package made with `tests/extension/registry/throw_away_package.py`, with `CaptureSettings(base_url=...)`;
  - an unknown name raises `SECaptureDriverUnknownError` before any capture.
- In `run/factory/test_factory.py`, add: `ApplicationCaptureRunFactory(..., driver=StandIn)` passes the driver on, and with no `factory` the run builds the capture with `CaptureFactory(driver, requests, CaptureSettings(executable=..., base_url=...))`.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.drive.drive
- class ScreenDrive: __init__(self, gui: GuiConfig, interface: InterfaceConfig, base_url: str, output: Path, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None. The new attribute registry is a default Registry() when None.
- When capture is None, _capture builds CaptureFactory(CaptureDriver(self.registry).resolve(CaptureDriver(self.registry).chosen(self.gui)), requests, CaptureSettings(base_url=self.base_url)).create(). SECaptureDriverUnknownError and SECaptureDriverUnloadableError propagate before any capture.
- requests(screens) and drive(screens, account) are unchanged.

Module hscaffold.module.adoption.capture.run.run
- class ApplicationCaptureRun(AsyncRunnable): __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, factory: Optional[RunnableFactory[Capture]] = None, driver: Optional[Type[Capture]] = None, logger: Optional[Logger] = None) -> None.
- When factory is None, the capture is CaptureFactory(driver, requests, CaptureSettings(executable=executable, base_url=base_url)).create(). When driver is None it is CaptureDriver().resolve(CaptureDriver.DEFAULT).

Module hscaffold.module.adoption.capture.run.factory.factory
- class ApplicationCaptureRunFactory(RunnableFactory[ApplicationCaptureRun]) takes the same new parameter driver: Optional[Type[Capture]] = None just before logger, and passes it on.

Module hscaffold.module.adoption.capture.step.step: passes driver=CaptureDriver().resolve(CaptureDriver().chosen(gui)) to ApplicationCaptureRunFactory, where gui is the gui section of the loaded harness.yaml.

Module hscaffold.module.adoption.screen.step.step: passes its registry to ScreenDrive(registry=self.registry).

Removed: hscaffold.module.adoption.capture.browser (ApplicationBrowserCapture and its factory).

Modules these use:
- Capture of hscaffold.extension.adapter.capture.capture: __init__(requests, settings=None, screen=None, logger=None), capabilities(), async capture(request), async inspect(path, timeout_s=30), outcomes.
- Errors of hscaffold.model.extension.adapter.capture.exception.
- CaptureSettings of hscaffold.model.extension.adapter.capture.settings.settings.
- CaptureDriver(registry=None) of hscaffold.module.spec.capture.driver.driver, with chosen, resolve and DEFAULT.
- CaptureFactory(driver, requests, settings=None).create() of hscaffold.module.spec.capture.factory.factory.

### <a id="k11"></a>K11: Tests: the Capture section of hscaffold doctor

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/doctor/capture/test_capture.py`
- `tests/model/module/lifecycle/doctor/check/test_enums.py`
- `tests/module/lifecycle/doctor/capture/stand_in_capture.py`
- `tests/module/lifecycle/doctor/test_report.py`

**Done when:** `uv run pytest tests/module/lifecycle/doctor/capture tests/model/module/lifecycle/doctor/check/test_enums.py -n 2` collects and fails only on the missing `CheckSection.CAPTURE`, `CaptureCheck` and capture packages.

**Brief:**

`hscaffold doctor` gains a Capture section. It is shown only for a project that declares a graphical interface.

Specifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 5 and 7, [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project with no graphical interface keeps today's report.

- In `tests/model/module/lifecycle/doctor/check/test_enums.py`, add `CheckSection.CAPTURE` with the value `capture`.
- In `tests/module/lifecycle/doctor/capture/test_capture.py`, write `TestCaptureCheck`. Build `CaptureDriver(Registry(paths=[tmp]))` over throw-away packages (`tests/extension/registry/throw_away_package.py`) that register:
  - a stand-in `Capture` whose capabilities list only the web kind and the browser engine;
  - an unimportable driver.
  The tests:
  - Each installed driver gets one line with its name as subject. A good driver is `ok` and shows its interface version and package; an unloadable one is `fail` with a fix naming its package.
  - A chosen `gui.capture.driver` that no package registers gives a `fail` line on `gui.capture.driver` that names the installed drivers and the package to install.
  - When the chosen `playwright` cannot be imported, the line's fix names `harness-scaffold[gui]`.
  - A declared desktop interface on a native engine that the chosen driver's capabilities do not fit gives a `warn` line, with the interface name as subject, that names its kind and engine.
- If `tests/module/lifecycle/doctor/` has a test of the whole report, do not change it: a project with no graphical interface gets no Capture section.

Interface (the tests and the code meet on it): Module hscaffold.model.module.lifecycle.doctor.check.enums
- CheckSection gains CAPTURE = "capture" (members in name order).

Module hscaffold.module.lifecycle.doctor.section.section
- class DoctorSection(ABC): @abstractmethod def checks(self) -> List[DoctorCheck]. It is the shared base of the doctor's sections. TeamCheck of hscaffold.module.lifecycle.doctor.team.team now subclasses it, with no other change.

Module hscaffold.module.lifecycle.doctor.capture.capture
- class CaptureCheck(DoctorSection)
  - __init__(self, gui: GuiConfig, driver: Optional[CaptureDriver] = None, logger: Optional[Logger] = None) -> None. Attributes: gui; driver (CaptureDriver() when None); logger.
  - def checks(self) -> List[DoctorCheck]. Every line has section=CheckSection.CAPTURE.
    1. One line per name of driver.installed(), with the name as subject. It is OK when driver.describe(name) succeeds, with detail f"interface {entry.interface_version}, package {entry.package} {entry.package_version}, contract passed". Otherwise it is FAIL, with detail f"contract not passed: {error.cause}" and fix f"Install {driver.install_hint(name)}.".
    2. When driver.chosen(gui) is not installed or cannot be resolved: one FAIL line with subject "gui.capture.driver". The detail names the chosen name and the installed drivers (or none). The fix is f"Install {driver.install_hint(chosen)}, or set gui.capture.driver to an installed driver.".
    3. When the chosen driver resolves: for each interface of gui.interfaces whose kind and engine (the interface's engine; BROWSER for a web or mobile one with none; none for a desktop one with none) do not fit CaptureFactory(cls, []).create().capabilities().fits(kind, engine, CaptureOrigin.MOCK_UP), one WARN line with the interface name as subject and detail f"{chosen} cannot capture the {kind} interface on {engine or 'no engine'}".
  - It writes nothing and never raises.

Module hscaffold.module.lifecycle.doctor.doctor
- Doctor adds the keyword parameter capture: Optional[CaptureDriver] = None just before logger.
- SECTION_TITLES[CheckSection.CAPTURE] = "Capture".
- diagnose() adds CaptureCheck(config.gui, self.capture).checks() only when config.gui is not None and config.gui.is_declared.

Modules these use:
- CaptureDriver of hscaffold.module.spec.capture.driver.driver: KEY, DEFAULT, EXTRA = "harness-scaffold[gui]", chosen(gui) -> str, installed() -> List[str], install_hint(name) -> str, resolve(name) -> Type[Capture], describe(name) -> RegistryEntry, problem(name) -> Optional[str].
- CaptureFactory of hscaffold.module.spec.capture.factory.factory.
- DoctorCheck(section, status, subject, detail, fix=None) of hscaffold.model.module.lifecycle.doctor.check.check.
- CheckStatus (OK, WARN, FAIL, INFO).

### <a id="k12"></a>K12: Tests: the wizard says which extra to install for the capture

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `tests/module/setup/wizard/test_welcome.py`

**Done when:** `uv run pytest tests/module/setup/wizard/test_welcome.py -n 2` collects. The new tests fail only because the wizard does not write the line yet, or because the capture packages do not exist.

**Brief:**

The setup wizard tells the person which extra to install when the capture driver cannot be loaded.

Specifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criterion 7 and [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): Playwright is an optional extra. Under [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), the welcome screen is unchanged when the driver loads.

In `tests/module/setup/wizard/test_welcome.py`, add tests to its existing class:

- Give `SetupWizard(registry=Registry(paths=[tmp]))` a registry where `playwright` is either not registered or registered by a throw-away package (`tests/extension/registry/throw_away_package.py`) whose target does not import. The welcome screen then writes, after the folder check, one warning line that starts with `warn capture:` and contains `harness-scaffold[gui]`. The setup goes on.
- With a registry where `playwright` resolves to a stand-in `Capture`, no `capture` line is written.

Keep every existing test unchanged.

Interface (the tests and the code meet on it): Module hscaffold.module.setup.wizard.wizard
- class SetupWizard keeps its constructor.
- _welcome(), after show_folder and before wait, computes problem = CaptureDriver(self.registry).problem(CaptureDriver.DEFAULT).
  - When problem is not None, it writes one line: self.console.line(LineKind.WARNING, f"warn capture: {problem} Needed only for a project with a graphical interface.").
  - When problem is None, it writes nothing.
- It never raises for the capture and never fails the setup.

CaptureDriver of hscaffold.module.spec.capture.driver.driver:
- KEY "gui.capture.driver", DEFAULT "playwright", EXTRA "harness-scaffold[gui]".
- __init__(registry: Optional[Registry] = None, logger: Optional[Logger] = None).
- problem(name: str) -> Optional[str]: None when resolve(name) succeeds, else f"{error.cause} {error.action}" of the SECaptureDriverUnknownError or SECaptureDriverUnloadableError raised, a text that holds install_hint(name), which is "harness-scaffold[gui]" for "playwright". It never raises.

### <a id="k28"></a>K28: Tests: the CI check tools as an enum of the model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K29](#k29) |

**Files** (only this task may change them in its wave):

- `tests/model/module/adoption/pipeline/check/test_enums.py`

**Done when:** `uv run pytest tests/model/module/adoption/pipeline/check -n 2` collects and fails only because the enum does not exist yet.

**Brief:**

Write `tests/model/module/adoption/pipeline/check/test_enums.py`, one `TestEnums` class, in the shape of `tests/model/module/adoption/linter/file/test_enums.py`: the pinned values in order, a member built from its value, an unknown value refused, and kebab-case values.

Why: `tests/module/adoption/scan/test_neutrality.py` refuses any literal in `src/hscaffold/module/adoption/` that is the registered name of a pack or an adapter, and `playwright`, a CI check tool word of `pipeline/check/check.py`, is now also a capture driver's name. The tool words move to an enum of the model layer, outside the scanned folder, as AGENT.md's Data and enums section wants a string that selects behaviour to be a `StrEnum`.

Interface (the tests and the code meet on it): Module hscaffold.model.module.adoption.pipeline.check.enums
- @unique class CheckTool(StrEnum): the CI check tools adoption recognises in a shell command, its members sorted by name, each value its name in lower case: BLACK = "black", ESLINT = "eslint", FLAKE8 = "flake8", ISORT = "isort", JEST = "jest", MYPY = "mypy", PLAYWRIGHT = "playwright", PRETTIER = "prettier", PYLINT = "pylint", PYTEST = "pytest", REUSE = "reuse", RUFF = "ruff", TSC = "tsc", VITEST = "vitest". Its docstring lists every member under Attributes:.
Module hscaffold.module.adoption.pipeline.check.check
- class CheckCommand: TOOLS (ClassVar[Dict[str, str]]) = {tool.value: tool.value for tool in CheckTool}; nothing else changes.

### <a id="k13"></a>K13: Implement the capture registry kind and gui.capture.driver

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K18](#k18), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/registry/enums.py`
- `src/hscaffold/model/core/config/interface/capture/config.py`
- `src/hscaffold/model/core/config/interface/capture/exception/capture_config_exceptions.py`
- `src/hscaffold/model/core/config/interface/capture/exception/__init__.py`
- `tests/extension/registry/test_registry.py`

**Done when:** `uv run pytest tests/model/extension/registry tests/model/core/config/interface/capture tests/extension/registry -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Make `capture` a registry kind and add the key `gui.capture.driver`.

Specifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 1 and 2, [I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md), [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- Add `CAPTURE = "capture"` to `RegistryKind` and list it in the docstring's Attributes. Its group comes out as `hscaffold.captures` by the existing rule.
- `Registry` needs no change: `kinds()` and `_read()` iterate `RegistryKind`.
- Add `driver` to `CaptureConfig`, with its validator and the exception `SECaptureConfigInvalidDriver`, exported in the sorted `__all__`. The default is written in the field, like the other `gui.capture` keys; no YAML file changes.
- Follow AGENT.md: Pydantic models, Exceptions, Messages. The model layer never logs.

Interface (the tests and the code meet on it): Module hscaffold.model.extension.registry.enums
- class RegistryKind(StrEnum), @unique, members LANGUAGE_PACK = "language-pack", GIT_HOST = "git-host", PM_TOOL = "pm-tool", AI_TOOL = "ai-tool", and the new CAPTURE = "capture". The property group -> str is unchanged: "hscaffold." + value with '-' turned to '_' + "s", so RegistryKind.CAPTURE.group == "hscaffold.captures". Its docstring Attributes list CAPTURE.

Module hscaffold.model.core.config.interface.capture.config
- class CaptureConfig(HarnessSection), SECTION = "gui.capture". The fields clock, locale, timezone and timeout_s are unchanged. It adds:
  - DEFAULT_DRIVER: ClassVar[str] = "playwright"
  - DRIVER_PATTERN: ClassVar[str] = r"^[A-Za-z0-9][A-Za-z0-9._-]*$"
  - driver: str = Field(default="playwright", description="The name of the capture driver, an entry point of the group hscaffold.captures."). The YAML key is `driver`.
  - @field_validator("driver", mode="before") def validate_driver(cls, value: JsonValue) -> JsonValue:
    - None becomes "playwright".
    - A str is stripped and kept when it matches DRIVER_PATTERN.
    - Anything else (an empty string, a bool, a number, a pattern miss) raises SECaptureConfigInvalidDriver("Invalid gui.capture.driver: {value!r}.", "Give the name of an installed capture driver, such as playwright.").

Package hscaffold.model.core.config.interface.capture.exception (its __init__.py re-exports every exception in a sorted __all__)
- class SECaptureConfigInvalidDriver(&lt;the base SEInvalidCaptureConfigException of capture_config_exceptions.py>), in capture_config_exceptions.py, placed in name order after the base.

### <a id="k14"></a>K14: Implement the capture error family and CaptureSettings in the model layer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K15](#k15), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/adapter/capture/__init__.py`
- `src/hscaffold/model/extension/adapter/capture/exception/__init__.py`
- `src/hscaffold/model/extension/adapter/capture/exception/capture_errors.py`
- `src/hscaffold/model/extension/adapter/capture/settings/__init__.py`
- `src/hscaffold/model/extension/adapter/capture/settings/settings.py`
- `src/hscaffold/model/extension/adapter/capture/settings/exception/__init__.py`
- `src/hscaffold/model/extension/adapter/capture/settings/exception/capture_settings_exceptions.py`

**Done when:** `uv run pytest tests/model/extension/adapter/capture -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Create the capture error family and `CaptureSettings` in the model layer. This is where the adapters' families already sit (`hscaffold.model.extension.adapter.git.exception`), so that the extension-layer interface and its drivers can import them.

Specifications: [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) (Errors, with the exit codes, and Operations: the capture settings) and [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 6 and 8.

- Copy the seven existing classes and their docstrings from `src/hscaffold/module/spec/capture/exception/capture_errors.py`. Rebase `SECaptureError` on `SEError` of `hscaffold.core.exception`, and add the two driver errors.
- Do not delete the old module package: the task that rewrites `module/spec/capture` does.
- The model may import only `hscaffold.model` and `hscaffold.core.exception`, and never logs.
- Follow AGENT.md: Exceptions, Pydantic models (every field with a `Field(description=...)` and its own `validate_<field>`, `extra="forbid"`, `frozen=True`, bools rejected), Docstrings and Messages.

Interface (the tests and the code meet on it): Package hscaffold.model.extension.adapter.capture.exception
- exception/__init__.py re-exports every class below in a sorted __all__.
- exception/capture_errors.py holds one family: the base first, then the others sorted by name.
- Each class takes (cause: str, action: str), like every SEException.
- ExitCode is hscaffold.core.exception.enums.ExitCode.

The classes:
- class SECaptureError(SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE. SEError is the root of hscaffold.core.exception (base_exceptions.py).
- class SECaptureDriverUnknownError(SECaptureError): EXIT_CODE = ExitCode.USAGE. No installed package registers the name of gui.capture.driver.
- class SECaptureDriverUnloadableError(SECaptureError): EXIT_CODE = ExitCode.USAGE. The name is registered, but its class cannot be imported or fails the capture contract.
- class SECaptureRefusedError(SECaptureError): EXIT_CODE = ExitCode.USAGE
- class SECaptureStateNotReachedError(SECaptureError): EXIT_CODE = ExitCode.FAILURE
- class SECaptureTargetUnreachableError(SECaptureError): EXIT_CODE = ExitCode.FAILURE
- class SECaptureTimeoutError(SECaptureError): EXIT_CODE = ExitCode.FAILURE
- class SECaptureUnavailableError(SECaptureError): EXIT_CODE = ExitCode.USAGE
- class SECaptureUnsupportedInterfaceError(SECaptureError): EXIT_CODE = ExitCode.FAILURE

The old package hscaffold.module.spec.capture.exception is removed, and nothing re-exports it.

Module hscaffold.model.extension.adapter.capture.settings.settings
- class CaptureSettings(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True)
  - LIMIT_MIN: ClassVar[int] = 1
  - executable: Optional[str] = Field(default=None, description="The browser or engine executable, the driver's own when None.")
  - base_url: Optional[str] = Field(default=None, description="The address of a running application, whose scheme, host and port alone are reached.")
  - limit: int = Field(default=1, description="The most captures that run at once.")
  - @field_validator("executable", mode="before") def validate_executable(cls, value: JsonValue) -> JsonValue: None stays None. A str is stripped. An empty string or a non-str raises SECaptureSettingsInvalidExecutable.
  - @field_validator("base_url", mode="before") def validate_base_url(cls, value: JsonValue) -> JsonValue: None stays None. A stripped str whose scheme is http or https and that has a host is kept. Anything else raises SECaptureSettingsInvalidBaseUrl.
  - @field_validator("limit", mode="before") def validate_limit(cls, value: JsonValue) -> JsonValue: None becomes 1. A bool, a non-int, or an int below LIMIT_MIN raises SECaptureSettingsInvalidLimit.
  - Each message reads "Invalid &lt;field>: {value!r}." then "Must be ...".

Package hscaffold.model.extension.adapter.capture.settings.exception
- File capture_settings_exceptions.py, re-exported in a sorted __all__.
- class SEInvalidCaptureSettingsException(SEInvalidModelException)
- class SECaptureSettingsInvalidBaseUrl(SEInvalidCaptureSettingsException)
- class SECaptureSettingsInvalidExecutable(SEInvalidCaptureSettingsException)
- class SECaptureSettingsInvalidLimit(SEInvalidCaptureSettingsException)

### <a id="k29"></a>K29: The CI check tools as an enum of the model, read by CheckCommand

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K28](#k28) | [K21](#k21), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/adoption/pipeline/__init__.py`
- `src/hscaffold/model/module/adoption/pipeline/check/__init__.py`
- `src/hscaffold/model/module/adoption/pipeline/check/enums.py`
- `src/hscaffold/module/adoption/pipeline/check/check.py`

**Done when:** `uv run pytest tests/model/module/adoption/pipeline tests/module/adoption/pipeline tests/module/adoption/scan -n 2` passes, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Move the CI check tool words of `CheckCommand.TOOLS` into `CheckTool`, a `StrEnum` of `src/hscaffold/model/module/adoption/pipeline/check/enums.py`, and build `TOOLS` from it. The two `__init__.py` files are empty, as in the other folders of `model/module/adoption/`.

Why: the guard `tests/module/adoption/scan/test_neutrality.py` fails on the literal `playwright` of `check.py:38`, the registered name of the capture driver this ticket adds. The guard and `tests/module/adoption/pipeline/check/test_check.py` stay unchanged and must both pass. Never build the word at run time and never read it from the capture driver's default: CI check detection stays independent of the capture driver.

- Follow AGENT.md: Data and enums (`@unique`, members listed under `Attributes:`), File shape and Docstrings.

Interface (the tests and the code meet on it): Module hscaffold.model.module.adoption.pipeline.check.enums
- @unique class CheckTool(StrEnum): the CI check tools adoption recognises in a shell command, its members sorted by name, each value its name in lower case: BLACK = "black", ESLINT = "eslint", FLAKE8 = "flake8", ISORT = "isort", JEST = "jest", MYPY = "mypy", PLAYWRIGHT = "playwright", PRETTIER = "prettier", PYLINT = "pylint", PYTEST = "pytest", REUSE = "reuse", RUFF = "ruff", TSC = "tsc", VITEST = "vitest". Its docstring lists every member under Attributes:.
Module hscaffold.module.adoption.pipeline.check.check
- class CheckCommand: TOOLS (ClassVar[Dict[str, str]]) = {tool.value: tool.value for tool in CheckTool}; nothing else changes.

### <a id="k15"></a>K15: Implement the Capture interface and ContentScreen in the extension layer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K14](#k14) | [K16](#k16), [K18](#k18), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/capture/__init__.py`
- `src/hscaffold/extension/adapter/capture/capture.py`
- `src/hscaffold/extension/adapter/capture/screen.py`

**Done when:** `uv run pytest tests/extension/adapter/capture/test_capture.py -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Move the capture interface into the extension layer, as every registered kind's interface is.

Specifications: [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) (Operations, Versioning, Layout), [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 4 and 8, and [the repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

- Start from `src/hscaffold/module/spec/capture/capture.py`, but do not delete it: the module task does.
  - Add `INTERFACE_VERSION`, which the registry's contract reads (the default contract speaks `1`).
  - Make the version 1.1.
  - Use the constructor with `settings` and `screen`.
  - Add the default `inspect`, which logs at ERROR and then raises.
- `screen.py` holds the `ContentScreen` Protocol, so that the engine's privacy scan can be handed to any driver without the extension layer importing a module.
- No folder is created under `extension/adapter/capture/` here. The `pack-adapter-imports` scanner treats every such folder as an adapter.
- The extension layer imports only `extension`, `core` and `model`.
- Follow AGENT.md: File shape (banners, async after sync), Lifecycle, Docstrings, Logging.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.capture.capture
- class Capture(AsyncRunnable, ABC). AsyncRunnable is hscaffold.core.runnable.asynchronous.AsyncRunnable.
  - INTERFACE_VERSION: ClassVar[str] = "1": the attribute the registry reads, the major version.
  - VERSION_MAJOR: ClassVar[int] = 1; VERSION_MINOR: ClassVar[int] = 1 (1.1 adds the optional operation inspect).
  - INSPECT_TIMEOUT_S: ClassVar[int] = 30
  - __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None
    - Attributes: requests: List[CaptureRequest]; settings: CaptureSettings (CaptureSettings() when None); limit: int (= settings.limit); screen: Optional[ContentScreen]; outcomes: List[Union[CaptureResult, SECaptureError]] (empty until run ends); logger: Logger.
  - @abstractmethod def capabilities(self) -> CaptureCapabilities
  - @abstractmethod async def capture(self, request: CaptureRequest) -> CaptureResult
  - async def inspect(self, path: Path, timeout_s: int = 30) -> MockupRender: opens a mock-up file and reports its console errors and failed requests. The default logs at ERROR and raises SECaptureUnsupportedInterfaceError ("This capture driver cannot open a mock-up file.", "Use a capture driver that inspects mock-ups, such as playwright.").
  - async def run(self) -> None: captures every request, at most limit at once, and keeps the outcomes in request order. An SECaptureError other than SECaptureUnavailableError is kept as the outcome. SECaptureUnavailableError is raised and ends the run.
  - initialize() and close() stay abstract from AsyncRunnable. execute() comes from AsyncRunnable.

Module hscaffold.extension.adapter.capture.screen
- class ContentScreen(Protocol): def scan(self, content: str) -> List[PrivacyFinding]. It is what refuses a page with real-looking personal data. PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy fits it structurally.

Models these modules use, unchanged:
- CaptureRequest of hscaffold.model.module.spec.capture.request.request
- CaptureResult of hscaffold.model.module.spec.capture.result.result
- CaptureCapabilities of hscaffold.model.module.spec.capture.capability.capability, with fits(kind, engine, origin) -> bool
- CaptureOrigin of hscaffold.model.module.spec.capture.enums (MOCK_UP, APPLICATION)
- MockupRender of hscaffold.model.module.spec.mockup.render.render (path, console_errors, failed_requests, blocked_requests, is_clean)
- PrivacyFinding of hscaffold.model.module.spec.mockup.privacy.finding.finding

Errors come from hscaffold.model.extension.adapter.capture.exception (SECaptureError, SECaptureUnavailableError, SECaptureUnsupportedInterfaceError...). CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) comes from hscaffold.model.extension.adapter.capture.settings.settings.

### <a id="k16"></a>K16: Implement the Playwright driver BrowserCapture

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K05](#k05), [K15](#k15) | [K17](#k17), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/capture/playwright/__init__.py`
- `src/hscaffold/extension/adapter/capture/playwright/playwright.py`
- `src/hscaffold/extension/adapter/capture/playwright/application/__init__.py`
- `src/hscaffold/extension/adapter/capture/playwright/application/application.py`
- `src/hscaffold/extension/adapter/capture/playwright/render/__init__.py`
- `src/hscaffold/extension/adapter/capture/playwright/render/render.py`

**Done when:** `uv run pytest tests/extension/adapter/capture -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Build the one first-party driver in `src/hscaffold/extension/adapter/capture/playwright/`. It merges three classes:

- `BrowserCapture` of `module/spec/capture/browser/browser.py` (mock-ups);
- `ApplicationBrowserCapture` of `module/adoption/capture/browser/browser.py` (running applications), whose routing goes into `application/application.py` as `ApplicationRoute`;
- the page render of `MockupBrowser` in `module/spec/mockup/browser/browser.py`, which becomes `inspect`, with its collector in `render/render.py` as `PageRender`.

Do not delete the old files: their module tasks do.

Specifications: [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md), [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 4, 5 and 8, [REQ-T12-01](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md), [UC-F10-04](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md) and [UC-F10-07](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md).

- Keep every behaviour and message of the three classes.
- The privacy refusal goes through `self.screen` (a `ContentScreen`). The driver never imports `PrivacyScan` or any `hscaffold.module` module.
- Helper classes are not runnables, and their public method names never collide with each other's.
- At most five Python files per folder; one class per file.
- Follow AGENT.md: Lifecycle (`close` never raises), Logging (ERROR before each raise, lazy arguments), Docstrings, Typing (no `Any` or `object`; the forced `# type: ignore[arg-type]` of `new_context` stays as today).

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.capture.playwright.playwright. It is the only folder of src/hscaffold that imports playwright.
- class BrowserCapture(Capture). Capture is hscaffold.extension.adapter.capture.capture.Capture. The class is registered as `playwright` under the entry-point group hscaffold.captures.
  - __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None
    - Attributes: playwright: Optional[Playwright]; browser: Optional[Browser]; refusals: Dict[str, List[PrivacyFinding]] (the findings of each refused page, by the output of its request).
  - def capabilities(self) -> CaptureCapabilities: version_major 1, version_minor 1, kinds [DESKTOP, MOBILE, WEB], engines [BROWSER, ELECTRON, TAURI], origins [APPLICATION, MOCK_UP], features [].
  - async def initialize(self) -> None: starts Playwright and launches a headless Chromium with settings.executable. Raises SECaptureUnavailableError when settings.executable is set and does not exist, or when Chromium cannot launch.
  - async def capture(self, request: CaptureRequest) -> CaptureResult, by request.origin:
    - MOCK_UP is today's mock-up behaviour. The target is a local file. Only file, data, about and blob requests go through; the others are aborted and listed in blocked_requests. The clock is fixed, Math.random is seeded and animations are off. The image is the device viewport times its scale factor, in the colour scheme of the theme.
    - APPLICATION is today's running-application behaviour. Only the scheme, host and port of settings.base_url (of request.target when base_url is None) are reached. Redirects are walked, service workers are blocked and WebSockets are closed. A status of 400 or more, or no response, raises SECaptureStateNotReachedError.
    - It raises:
      - SECaptureUnsupportedInterfaceError when the kind, engine or origin is not in capabilities(), before anything starts;
      - SECaptureUnavailableError when the driver is not initialised;
      - SECaptureTargetUnreachableError for a missing file or an address that does not answer;
      - SECaptureStateNotReachedError;
      - SECaptureTimeoutError;
      - SECaptureRefusedError when screen is set and screen.scan(page content) finds real-looking personal data: no file is written, and the findings are kept in refusals;
      - SECaptureError when the screenshot itself fails.
    - A partial output is removed on any failure.
  - async def inspect(self, path: Path, timeout_s: int = 30) -> MockupRender: today's MockupBrowser render. It opens a mock-up file in a new context and reports its console errors, page errors, failed local requests and blocked remote requests. A timeout or a load error is recorded as a console error, never raised. Raises SECaptureUnavailableError when the driver is not initialised.
  - async def close(self) -> None: never raises, and is safe after a partial initialize and when called twice.

Helper modules of the same folder hold one class each and are never imported outside it:
- hscaffold.extension.adapter.capture.playwright.application.application (ApplicationRoute, the routing of a running application's requests)
- hscaffold.extension.adapter.capture.playwright.render.render (PageRender, the collector of one page's console errors and requests)

Other modules it uses:
- Errors: hscaffold.model.extension.adapter.capture.exception.
- CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) of hscaffold.model.extension.adapter.capture.settings.settings.
- ContentScreen of hscaffold.extension.adapter.capture.screen, with scan(content: str) -> List[PrivacyFinding]. PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy fits it.
- CaptureRequest, CaptureResult, CaptureCapabilities and CaptureOrigin of hscaffold.model.module.spec.capture, and MockupRender of hscaffold.model.module.spec.mockup.render.render, all unchanged.

### <a id="k18"></a>K18: Implement CaptureDriver and CaptureFactory, and remove the old module capture

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K13](#k13), [K15](#k15) | [K19](#k19), [K20](#k20), [K22](#k22), [K23](#k23), [K21](#k21), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/capture/driver/__init__.py`
- `src/hscaffold/module/spec/capture/driver/driver.py`
- `src/hscaffold/module/spec/capture/factory/__init__.py`
- `src/hscaffold/module/spec/capture/factory/factory.py`
- `src/hscaffold/module/spec/capture/capture.py`
- `src/hscaffold/module/spec/capture/exception/__init__.py`
- `src/hscaffold/module/spec/capture/exception/capture_errors.py`
- `src/hscaffold/module/spec/capture/browser/__init__.py`
- `src/hscaffold/module/spec/capture/browser/browser.py`
- `src/hscaffold/module/spec/capture/browser/factory/__init__.py`
- `src/hscaffold/module/spec/capture/browser/factory/factory.py`

**Done when:** `uv run pytest tests/module/spec/capture -n 2` and `uv run pytest tests/convention -n 2` pass. `src/hscaffold/module/spec/capture/` holds only `__init__.py`, `driver/` and `factory/`.

**Brief:**

Create the engine's only way to a capture driver. `CaptureDriver` resolves the name in `gui.capture.driver` through the registry. `CaptureFactory` builds any driver class with the privacy screen.

Then delete the old interface, errors and browser of `src/hscaffold/module/spec/capture/`: `capture.py`, `exception/` and `browser/` with its factory. They now live in `extension/adapter/capture/` and `model/extension/adapter/capture/`. Keep `module/spec/capture/__init__.py`.

Specifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 2, 3, 6, 7 and 8, [I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#errors) (the unknown-name error names the installed names and the package to install), [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- `CaptureFactory` is the only place that calls a driver's constructor (convention `runnable-factory`).
- The module names no driver class.
- Follow AGENT.md:
  - Messages: one sentence per line, the first ending with `# noqa: E501`.
  - Logging: ERROR before each raise, and the cause kept with `from error`.
  - Docstrings.

The callers (screenshots, mock-ups, adoption, doctor, wizard) are other tasks, and their tests are not this task's.

Interface (the tests and the code meet on it): Module hscaffold.module.spec.capture.driver.driver
- class CaptureDriver
  - KEY: ClassVar[str] = "gui.capture.driver"; DEFAULT: ClassVar[str] = "playwright"; EXTRA: ClassVar[str] = "harness-scaffold[gui]"
  - __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None. When registry is None it uses Registry() of hscaffold.extension.registry.registry. Attributes: registry, logger.
  - def chosen(self, gui: Optional[GuiConfig]) -> str: gui.capture.driver when gui and gui.capture are set, else DEFAULT.
  - def installed(self) -> List[str]: registry.names(RegistryKind.CAPTURE), importing nothing.
  - def install_hint(self, name: str) -> str: EXTRA for DEFAULT, else f"the package that registers {name!r} under hscaffold.captures".
  - def resolve(self, name: str) -> Type[Capture]: registry.get(RegistryKind.CAPTURE, name), checked to be a subclass of Capture.
    - Raises SECaptureDriverUnknownError when no installed package registers the name. The cause names KEY, the name and every installed driver, or says none is installed. The action names install_hint(name).
    - Raises SECaptureDriverUnloadableError on an SERegistryImportError or SERegistryContractError of the registry, or for a class that is not a Capture. The action names install_hint(name).
  - def describe(self, name: str) -> RegistryEntry: registry.describe(RegistryKind.CAPTURE, name), with interface_version set. It raises the same two errors.
  - def problem(self, name: str) -> Optional[str]: None when resolve(name) succeeds, else f"{error.cause} {error.action}" of the SECaptureDriver*Error raised. It never raises.

Module hscaffold.module.spec.capture.factory.factory
- class CaptureFactory(RunnableFactory[Capture]). RunnableFactory is hscaffold.core.runnable.factory.factory.RunnableFactory.
  - __init__(self, driver: Type[Capture], requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, logger: Optional[Logger] = None) -> None
  - def create(self) -> Capture: driver(requests, settings, PrivacyScan()). It is never initialised, and no logger is passed.

Modules these use:
- Capture of hscaffold.extension.adapter.capture.capture: __init__(requests, settings=None, screen=None, logger=None), capabilities(), async capture(request), async inspect(path, timeout_s=30), INTERFACE_VERSION = "1".
- Errors from hscaffold.model.extension.adapter.capture.exception.
- CaptureSettings of hscaffold.model.extension.adapter.capture.settings.settings.
- RegistryKind.CAPTURE of hscaffold.model.extension.registry.enums.
- RegistryEntry of hscaffold.model.extension.registry.entry.entry.
- SERegistryImportError, SERegistryContractError and SERegistryUnknownNameError of hscaffold.extension.registry.exception.
- GuiConfig of hscaffold.model.core.config.interface.gui.config, with capture: Optional[CaptureConfig], whose driver: str defaults to "playwright".
- PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy.

Removed: hscaffold.module.spec.capture.capture, hscaffold.module.spec.capture.exception, and hscaffold.module.spec.capture.browser with its factory.

### <a id="k17"></a>K17: Declare the driver under hscaffold.captures and make Playwright the optional extra gui

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K09](#k09), [K16](#k16) | [K19](#k19), [K20](#k20), [K22](#k22), [K23](#k23), [K24](#k24), [K21](#k21), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `pyproject.toml`
- `uv.lock`
- `tests/layout/documentation/test_site.py`
- `tests/packaging/freeze/test_registry_listing_entry.py`

**Done when:** These all pass:

- `uv lock --check`
- `uv run python -c "from importlib.metadata import entry_points; assert [e.name for e in entry_points(group='hscaffold.captures')] == ['playwright']"`
- `uv run pytest tests/extension/registry/capture/test_declaration.py tests/extension/registry/capture/test_install.py tests/contract/capture -n 2`

**Brief:**

Declare the first-party driver exactly as a third party would. Make Playwright an optional extra, so that an install without it works.

Specifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 1, 7 and 9, [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) and [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).

In `pyproject.toml`:

- Remove `playwright>=1.40` from `[project].dependencies`.
- Add `[project.optional-dependencies]` with `gui = ["playwright>=1.40"]`.
- Add `[project.entry-points."hscaffold.captures"]` with `playwright = "hscaffold.extension.adapter.capture.playwright.playwright:BrowserCapture"`, after the other entry-point groups.
- Add `"playwright>=1.40"` to the `dev` and `freeze` dependency groups. `uv sync --locked`, which CI runs, and `uv sync --locked --group freeze --no-editable`, which the binaries are built with, then still install it, so no workflow or packaging file changes.

Then run `uv lock` and `uv sync` so that the editable install's entry points list the driver. Change no other line.

Interface (the tests and the code meet on it): Declaration in pyproject.toml:
- [project].dependencies no longer lists playwright.
- [project.optional-dependencies] gui = ["playwright>=1.40"].
- [project.entry-points."hscaffold.captures"] playwright = "hscaffold.extension.adapter.capture.playwright.playwright:BrowserCapture".
- The dependency groups dev and freeze each add "playwright>=1.40", so that CI and the frozen binary keep the driver.

The kind: RegistryKind.CAPTURE = "capture" of hscaffold.model.extension.registry.enums, group "hscaffold.captures". Registry().kinds() of hscaffold.extension.registry.registry lists it.

The interface a driver subclasses: Capture of hscaffold.extension.adapter.capture.capture
- INTERFACE_VERSION: ClassVar[str] = "1"
- __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None
- def capabilities(self) -> CaptureCapabilities
- async initialize() -> None
- async capture(request: CaptureRequest) -> CaptureResult
- async inspect(path: Path, timeout_s: int = 30) -> MockupRender
- async close() -> None
- async run() -> None; outcomes: List[Union[CaptureResult, SECaptureError]]

The callers, each with a keyword parameter registry: Optional[Registry] = None just before logger, each resolving the driver through CaptureDriver(registry).chosen(config.gui) and resolve(), and building it with CaptureFactory:
- SpecScreenshots of hscaffold.module.spec.screenshot.screenshot.
- SpecMockups of hscaffold.module.spec.mockup.mockup.
- ScreenDrive(gui, interface, base_url, output, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, registry: Optional[Registry] = None, logger: Optional[Logger] = None) of hscaffold.module.adoption.screen.drive.drive. When capture is None it builds the driver named by gui.capture.driver with CaptureSettings(base_url=base_url).

CaptureDriver of hscaffold.module.spec.capture.driver.driver (KEY "gui.capture.driver", DEFAULT "playwright", EXTRA "harness-scaffold[gui]"). CaptureFactory of hscaffold.module.spec.capture.factory.factory.

Layout: only src/hscaffold/extension/adapter/capture/playwright/ imports playwright or names BrowserCapture or ApplicationBrowserCapture.

### <a id="k19"></a>K19: Take the screenshots through the registry

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K08](#k08), [K09](#k09), [K17](#k17), [K18](#k18) | [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/screenshot/screenshot.py`

**Done when:** These all pass:

- `uv run pytest tests/module/spec/screenshot tests/command/spec/screenshot tests/extension/registry/capture/caller/test_screenshot.py -n 2`
- `uv run pytest tests/convention -n 2`

**Brief:**

`SpecScreenshots` reaches its driver only through `CaptureDriver` and `CaptureFactory`, by the name in `gui.capture.driver`, which defaults to `playwright`.

Specifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 2, 3 and 6, [UC-F10-04](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- Replace the three uses of `BrowserCaptureFactory` (the capabilities in `_fits`, `_capture_all`, and the availability check) and the `BrowserCapture` type with `Capture`.
- Resolve the driver once per run, before anything is written, so that an unknown name writes nothing.
- The capture errors now come from `hscaffold.model.extension.adapter.capture.exception`. Before the change, `SECaptureError` subclassed `SESpecError`; it now subclasses `SEError`. If this flow, or its command in `src/hscaffold/command/`, caught it as an `SESpecError`, catch `SECaptureError` there too. Report a command file that needs it as `blocked_by` rather than editing it.
- Follow AGENT.md: Logging and Docstrings.

Interface (the tests and the code meet on it): Module hscaffold.module.spec.screenshot.screenshot
- class SpecScreenshots(SpecFlow), COMMAND "hscaffold spec gui screenshots". It keeps every parameter (roots, engine_version, folder, screen, device, theme, force, report_format, browser_path, console) and adds the keyword parameter registry: Optional[Registry] = None just before logger, with the attribute registry (a default Registry() when None).
- Before any screenshot is taken or written, it resolves the driver once: CaptureDriver(self.registry).resolve(CaptureDriver(self.registry).chosen(config.gui)), which is "playwright" when unset. SECaptureDriverUnknownError and SECaptureDriverUnloadableError propagate (exit code 2), and nothing is written.
- The capabilities, the availability check and the run build the capture with CaptureFactory(driver, requests, CaptureSettings(executable=self.browser_path, limit=os.cpu_count() or 1)).create().
- The module imports no driver class and no playwright. The capture errors come from hscaffold.model.extension.adapter.capture.exception.

Modules it uses:
- CaptureDriver(registry: Optional[Registry] = None) of hscaffold.module.spec.capture.driver.driver, with chosen(gui: Optional[GuiConfig]) -> str, resolve(name: str) -> Type[Capture], installed() -> List[str] and install_hint(name: str) -> str.
- CaptureFactory(driver: Type[Capture], requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None).create() -> Capture of hscaffold.module.spec.capture.factory.factory.
- CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) of hscaffold.model.extension.adapter.capture.settings.settings.
- Registry of hscaffold.extension.registry.registry.
- The registered first-party driver: BrowserCapture of hscaffold.extension.adapter.capture.playwright.playwright, name `playwright`.

### <a id="k20"></a>K20: Render the mock-ups through the capture interface

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K07](#k07), [K09](#k09), [K17](#k17), [K18](#k18) | [K21](#k21), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/mockup/mockup.py`
- `src/hscaffold/module/spec/mockup/browser/browser.py`
- `src/hscaffold/module/spec/mockup/browser/factory/factory.py`

**Done when:** These all pass:

- `uv run pytest tests/module/spec/mockup tests/extension/registry/capture/caller/test_mockup.py -n 2`
- `uv run pytest tests/convention -n 2`

**Brief:**

`MockupBrowser` stops driving Playwright. It becomes a runnable over a `Capture` and renders each file with `Capture.inspect`. `SpecMockups` resolves the driver named by `gui.capture.driver` through the registry.

Specifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 3, 4 and 6, [REQ-T12-01](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md), [UC-F10-03](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- Remove every `playwright` import, and the routing and listener helpers, from `browser.py`: they now live in the driver.
- Keep `SESpecMockupBrowserMissing` for an unavailable capture, so the command's messages stay as they are.
- In `mockup.py`, resolve the driver before any file is written. Pass it to both uses of `MockupBrowserFactory` (around the render step and the browser check).
- Follow AGENT.md: Lifecycle (a runnable is built only in its `factory/`), Logging and Docstrings.

Interface (the tests and the code meet on it): Module hscaffold.module.spec.mockup.browser.browser
- class MockupBrowser(AsyncRunnable)
  - TIMEOUT_S: ClassVar[int] = 30; MISSING_CAUSE: ClassVar[str]; MISSING_ACTION: ClassVar[str] (both unchanged)
  - __init__(self, paths: Sequence[Path], capture: Capture, logger: Optional[Logger] = None) -> None. Attributes: paths: List[Path]; capture: Capture; renders: List[MockupRender] (empty until run ends); logger.
  - async def initialize(self) -> None: await capture.initialize(). An SECaptureUnavailableError becomes SESpecMockupBrowserMissing(MISSING_CAUSE, MISSING_ACTION), raised from the error.
  - async def run(self) -> None: appends await capture.inspect(path, TIMEOUT_S) to renders for every path, in order.
  - async def close(self) -> None: await capture.close(), safe after a partial initialize and when called twice.
  - It imports no playwright.

Module hscaffold.module.spec.mockup.browser.factory.factory
- class MockupBrowserFactory(RunnableFactory[MockupBrowser])
  - __init__(self, paths: Sequence[Path], driver: Type[Capture], executable: Optional[str] = None, logger: Optional[Logger] = None) -> None
  - def create(self) -> MockupBrowser: MockupBrowser(paths, CaptureFactory(driver, [], CaptureSettings(executable=executable)).create()).

Module hscaffold.module.spec.mockup.mockup
- class SpecMockups(SpecFlow) keeps every parameter, and adds the keyword parameter registry: Optional[Registry] = None just before logger, with the attribute registry (a default Registry() when None).
- Before any file is written, it resolves the driver once: CaptureDriver(self.registry).resolve(CaptureDriver(self.registry).chosen(config.gui)). SECaptureDriverUnknownError and SECaptureDriverUnloadableError propagate (exit code 2), and nothing is written.
- The browser check and the render use MockupBrowserFactory(paths, driver, self.browser_path).create().

Modules these use:
- Capture of hscaffold.extension.adapter.capture.capture, with async inspect(path: Path, timeout_s: int = 30) -> MockupRender.
- CaptureDriver of hscaffold.module.spec.capture.driver.driver, with chosen(gui) -> str and resolve(name) -> Type[Capture].
- CaptureFactory(driver, requests, settings=None).create() -> Capture of hscaffold.module.spec.capture.factory.factory.
- CaptureSettings of hscaffold.model.extension.adapter.capture.settings.settings.
- Errors (SECaptureUnavailableError, SECaptureDriverUnknownError, SECaptureDriverUnloadableError) of hscaffold.model.extension.adapter.capture.exception.
- SESpecMockupBrowserMissing of hscaffold.module.spec.mockup.exception, unchanged.

### <a id="k22"></a>K22: Add the Capture section to hscaffold doctor

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K11](#k11), [K17](#k17), [K18](#k18) | [K25](#k25), [K27](#k27), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/lifecycle/doctor/check/enums.py`
- `src/hscaffold/module/lifecycle/doctor/section/__init__.py`
- `src/hscaffold/module/lifecycle/doctor/section/section.py`
- `src/hscaffold/module/lifecycle/doctor/team/team.py`
- `src/hscaffold/module/lifecycle/doctor/capture/__init__.py`
- `src/hscaffold/module/lifecycle/doctor/capture/capture.py`
- `src/hscaffold/module/lifecycle/doctor/doctor.py`

**Done when:** `uv run pytest tests/module/lifecycle/doctor tests/model/module/lifecycle/doctor -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

`hscaffold doctor` lists each installed capture driver, with its interface version and whether it passed. It reports the interfaces the chosen driver cannot capture, and which extra or package to install.

Specifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 5 and 7 (Measure: no driver shown as passed when it did not), [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project with no graphical interface keeps today's report.

- Add `CheckSection.CAPTURE`.
- Add the base `DoctorSection`, which `TeamCheck` now subclasses. This follows AGENT.md's rule that classes sharing a public method share a base class; `TeamCheck` changes in no other way.
- Add `CaptureCheck`, and wire it into `Doctor.diagnose()` and `SECTION_TITLES`.
- `CaptureCheck` names no driver class and never initialises a driver: it reads only `capabilities()`.
- Follow AGENT.md: File shape, Logging (`WARNING` for a degraded line), Docstrings. Log no secret.

Interface (the tests and the code meet on it): Module hscaffold.model.module.lifecycle.doctor.check.enums
- CheckSection gains CAPTURE = "capture" (members in name order).

Module hscaffold.module.lifecycle.doctor.section.section
- class DoctorSection(ABC): @abstractmethod def checks(self) -> List[DoctorCheck]. It is the shared base of the doctor's sections. TeamCheck of hscaffold.module.lifecycle.doctor.team.team now subclasses it, with no other change.

Module hscaffold.module.lifecycle.doctor.capture.capture
- class CaptureCheck(DoctorSection)
  - __init__(self, gui: GuiConfig, driver: Optional[CaptureDriver] = None, logger: Optional[Logger] = None) -> None. Attributes: gui; driver (CaptureDriver() when None); logger.
  - def checks(self) -> List[DoctorCheck]. Every line has section=CheckSection.CAPTURE.
    1. One line per name of driver.installed(), with the name as subject. It is OK when driver.describe(name) succeeds, with detail f"interface {entry.interface_version}, package {entry.package} {entry.package_version}, contract passed". Otherwise it is FAIL, with detail f"contract not passed: {error.cause}" and fix f"Install {driver.install_hint(name)}.".
    2. When driver.chosen(gui) is not installed or cannot be resolved: one FAIL line with subject "gui.capture.driver". The detail names the chosen name and the installed drivers (or none). The fix is f"Install {driver.install_hint(chosen)}, or set gui.capture.driver to an installed driver.".
    3. When the chosen driver resolves: for each interface of gui.interfaces whose kind and engine (the interface's engine; BROWSER for a web or mobile one with none; none for a desktop one with none) do not fit CaptureFactory(cls, []).create().capabilities().fits(kind, engine, CaptureOrigin.MOCK_UP), one WARN line with the interface name as subject and detail f"{chosen} cannot capture the {kind} interface on {engine or 'no engine'}".
  - It writes nothing and never raises.

Module hscaffold.module.lifecycle.doctor.doctor
- Doctor adds the keyword parameter capture: Optional[CaptureDriver] = None just before logger.
- SECTION_TITLES[CheckSection.CAPTURE] = "Capture".
- diagnose() adds CaptureCheck(config.gui, self.capture).checks() only when config.gui is not None and config.gui.is_declared.

Modules these use:
- CaptureDriver of hscaffold.module.spec.capture.driver.driver: KEY, DEFAULT, EXTRA = "harness-scaffold[gui]", chosen(gui) -> str, installed() -> List[str], install_hint(name) -> str, resolve(name) -> Type[Capture], describe(name) -> RegistryEntry, problem(name) -> Optional[str].
- CaptureFactory of hscaffold.module.spec.capture.factory.factory.
- DoctorCheck(section, status, subject, detail, fix=None) of hscaffold.model.module.lifecycle.doctor.check.check.
- CheckStatus (OK, WARN, FAIL, INFO).

### <a id="k23"></a>K23: Make the wizard name the extra to install for the capture

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K12](#k12), [K17](#k17), [K18](#k18) | [K27](#k27), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/wizard/wizard.py`

**Done when:** `uv run pytest tests/module/setup/wizard -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

On its welcome screen, the setup wizard writes one warning line when the default capture driver cannot be loaded, naming `harness-scaffold[gui]`. When the driver loads, it writes nothing new.

Specifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criterion 7, [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- Use the wizard's own `self.registry`.
- The line never fails or stops the setup.
- Follow AGENT.md: Logging (a `WARNING` log for the degraded case, lazy arguments) and Docstrings (update `_welcome`'s Notes).

Interface (the tests and the code meet on it): Module hscaffold.module.setup.wizard.wizard
- class SetupWizard keeps its constructor.
- _welcome(), after show_folder and before wait, computes problem = CaptureDriver(self.registry).problem(CaptureDriver.DEFAULT).
  - When problem is not None, it writes one line: self.console.line(LineKind.WARNING, f"warn capture: {problem} Needed only for a project with a graphical interface.").
  - When problem is None, it writes nothing.
- It never raises for the capture and never fails the setup.

CaptureDriver of hscaffold.module.spec.capture.driver.driver:
- KEY "gui.capture.driver", DEFAULT "playwright", EXTRA "harness-scaffold[gui]".
- __init__(registry: Optional[Registry] = None, logger: Optional[Logger] = None).
- problem(name: str) -> Optional[str]: None when resolve(name) succeeds, else f"{error.cause} {error.action}" of the SECaptureDriverUnknownError or SECaptureDriverUnloadableError raised, a text that holds install_hint(name), which is "harness-scaffold[gui]" for "playwright". It never raises.

### <a id="k24"></a>K24: READMEs of the capture interface, the Playwright driver and the extension layer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K15](#k15), [K16](#k16), [K17](#k17) | [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/capture/README.md`
- `src/hscaffold/extension/adapter/capture/playwright/README.md`
- `src/hscaffold/extension/adapter/README.md`
- `src/hscaffold/extension/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/capture`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/capture/playwright`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension` print nothing.

**Brief:**

Write the README of the new kind folder `src/hscaffold/extension/adapter/capture/` and of its driver folder `playwright/`, using the shape of the `readme` skill (`.claude/skills/readme/`) and that of their siblings (`extension/adapter/ai/README.md`, `extension/adapter/git/github/README.md`). Then update `extension/adapter/README.md` and `extension/README.md` to list the new kind.

Specifications: [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md), [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) and [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).

The READMEs explain, in prose and a Mermaid diagram:

- `Capture`, at version 1.1 with `inspect`;
- `ContentScreen`;
- the errors in `model/extension/adapter/capture/exception`;
- how a third party registers a driver under `hscaffold.captures`, and chooses it with `gui.capture.driver`;
- the extra `harness-scaffold[gui]`;
- for the driver: its two origins, the blocked requests, the privacy refusal and `inspect`.

Draw no graph and touch no `.graphify/` folder (TKT-29). Where the graph belongs, write `> No code graph: drawn when the phase ends.`, as the skill says.

### <a id="k21"></a>K21: Drive adoption's screens and application capture through the registry, and remove its browser

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K09](#k09), [K10](#k10), [K17](#k17), [K18](#k18), [K20](#k20), [K29](#k29) | [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/screen/drive/drive.py`
- `src/hscaffold/module/adoption/screen/step/step.py`
- `src/hscaffold/module/adoption/capture/run/run.py`
- `src/hscaffold/module/adoption/capture/run/factory/factory.py`
- `src/hscaffold/module/adoption/capture/step/step.py`
- `src/hscaffold/module/adoption/capture/browser/__init__.py`
- `src/hscaffold/module/adoption/capture/browser/browser.py`
- `src/hscaffold/module/adoption/capture/browser/factory/__init__.py`
- `src/hscaffold/module/adoption/capture/browser/factory/factory.py`

**Done when:** These all pass:

- `uv run pytest tests/module/adoption -n 2`
- `uv run pytest tests/extension/registry/capture -n 2` (the three callers, the declaration, the install and the layout)
- `uv run pytest tests/convention -n 2`

**Brief:**

Adoption's screen drive and application capture reach the driver named by `gui.capture.driver` only through `CaptureDriver` and `CaptureFactory`.

Specifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 3, 4 and 6, [UC-F10-07](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md) (no application or browser process remains) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- Delete `src/hscaffold/module/adoption/capture/browser/` and its factory. Its behaviour now lives in the Playwright driver's `APPLICATION` origin.
- Update every import:
  - `Capture` from `hscaffold.extension.adapter.capture.capture`;
  - the errors from `hscaffold.model.extension.adapter.capture.exception`.
- This task depends on the mock-up task, so that the layout test can pass once both are integrated: after this task, no Playwright class is left outside the driver's folder.
- Follow AGENT.md: Lifecycle (runnables built only in `factory/`), Logging and Docstrings.
- `pipeline/check/check.py` is K29's: it moves the check tool words into `CheckTool`, so the neutrality guard passes without this task touching it.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.drive.drive
- class ScreenDrive: __init__(self, gui: GuiConfig, interface: InterfaceConfig, base_url: str, output: Path, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None. The new attribute registry is a default Registry() when None.
- When capture is None, _capture builds CaptureFactory(CaptureDriver(self.registry).resolve(CaptureDriver(self.registry).chosen(self.gui)), requests, CaptureSettings(base_url=self.base_url)).create(). SECaptureDriverUnknownError and SECaptureDriverUnloadableError propagate before any capture.
- requests(screens) and drive(screens, account) are unchanged.

Module hscaffold.module.adoption.capture.run.run
- class ApplicationCaptureRun(AsyncRunnable): __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, factory: Optional[RunnableFactory[Capture]] = None, driver: Optional[Type[Capture]] = None, logger: Optional[Logger] = None) -> None.
- When factory is None, the capture is CaptureFactory(driver, requests, CaptureSettings(executable=executable, base_url=base_url)).create(). When driver is None it is CaptureDriver().resolve(CaptureDriver.DEFAULT).

Module hscaffold.module.adoption.capture.run.factory.factory
- class ApplicationCaptureRunFactory(RunnableFactory[ApplicationCaptureRun]) takes the same new parameter driver: Optional[Type[Capture]] = None just before logger, and passes it on.

Module hscaffold.module.adoption.capture.step.step: passes driver=CaptureDriver().resolve(CaptureDriver().chosen(gui)) to ApplicationCaptureRunFactory, where gui is the gui section of the loaded harness.yaml.

Module hscaffold.module.adoption.screen.step.step: passes its registry to ScreenDrive(registry=self.registry).

Removed: hscaffold.module.adoption.capture.browser (ApplicationBrowserCapture and its factory).

Modules these use:
- Capture of hscaffold.extension.adapter.capture.capture: __init__(requests, settings=None, screen=None, logger=None), capabilities(), async capture(request), async inspect(path, timeout_s=30), outcomes.
- Errors of hscaffold.model.extension.adapter.capture.exception.
- CaptureSettings of hscaffold.model.extension.adapter.capture.settings.settings.
- CaptureDriver(registry=None) of hscaffold.module.spec.capture.driver.driver, with chosen, resolve and DEFAULT.
- CaptureFactory(driver, requests, settings=None).create() of hscaffold.module.spec.capture.factory.factory.

### <a id="k25"></a>K25: READMEs of the model folders changed

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K13](#k13), [K14](#k14), [K22](#k22) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/model/module/lifecycle/README.md`
- `src/hscaffold/model/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/lifecycle` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model` print nothing.

**Brief:**

Update the READMEs of the model folders this ticket changes:

- `model/core/config/README.md`: the key `gui.capture.driver`, default `playwright`, with its validator and `SECaptureConfigInvalidDriver`.
- `model/module/lifecycle/README.md`: `CheckSection.CAPTURE`.
- `model/README.md`: the new `model/extension/adapter/capture/` with the capture error family and `CaptureSettings`, and `RegistryKind.CAPTURE` with the group `hscaffold.captures`.

Specifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md), [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md), [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md) and [I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md).

Keep the `readme` skill's shape, and update the class diagrams where they show these classes. Touch no `.graphify/` folder.

### <a id="k27"></a>K27: The capture interface page of the technical documentation, the configuration key and the install extra

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K17](#k17), [K22](#k22), [K23](#k23), [K24](#k24) | none |

**Files** (only this task may change them in its wave):

- `docs/technical/interfaces/capture.md`
- `docs/technical/configuration.md`
- `docs/technical/index.md`
- `docs/technical/README.md`
- `mkdocs.yml`
- `src/hscaffold/README.md`
- `README.md`

**Done when:** `docs/technical/interfaces/capture.md` exists and is linked from `docs/technical/index.md`, `docs/technical/README.md` and the `mkdocs.yml` nav. `uv run mkdocs build --strict` passes. `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold` prints nothing.

**Brief:**

Document the pluggable capture, as [REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md) asks for every interface change, and as [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) Versioning announces version 1.1.

- **Create `docs/technical/interfaces/capture.md`,** in the shape of `interfaces/git-host.md`:
  - the `Capture` class, its operations and errors, `CaptureSettings` and `ContentScreen`;
  - the versions (`INTERFACE_VERSION` 1; 1.1 adds `inspect`);
  - registration under `hscaffold.captures`;
  - the contract suite in `tests/contract/capture/`.
- **List the page** in `docs/technical/index.md`, `docs/technical/README.md` (the table, the tree and the prose list) and the `nav` of `mkdocs.yml`, beside the other interfaces.
- **In `docs/technical/configuration.md`,** add `gui.capture.driver`: default `playwright`, the entry-point names it accepts, and the error for a name no package registers.
- **In the root `README.md` and `src/hscaffold/README.md`:**
  - Playwright is the optional extra `harness-scaffold[gui]`, for example `pipx install 'harness-scaffold[gui]'`, needed only for a project with a graphical interface;
  - `hscaffold doctor` reports the drivers.

Specifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md), [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) and [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md). Write British English, and no em dash.

### <a id="k26"></a>K26: READMEs of the module folders changed

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K18](#k18), [K19](#k19), [K20](#k20), [K21](#k21), [K22](#k22), [K23](#k23), [K29](#k29) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/README.md`
- `src/hscaffold/module/adoption/README.md`
- `src/hscaffold/module/lifecycle/README.md`
- `src/hscaffold/module/setup/README.md`
- `src/hscaffold/module/README.md`
- `src/hscaffold/model/module/adoption/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module` print nothing.

**Brief:**

Update the READMEs of the module folders this ticket changes.

- **`module/spec/README.md`:**
  - `CaptureDriver` and `CaptureFactory` replace `BrowserCapture` and `MockupBrowserFactory([], browser_path)`.
  - The screenshots and the mock-up render reach their driver through the registry by `gui.capture.driver`.
  - An unknown driver writes nothing and names the key, the installed drivers and the package.
  - `MockupBrowser` now wraps `Capture.inspect`.
- **`model/module/adoption/README.md`:** the new `pipeline/check/` folder holds `CheckTool`, the CI check tools that adoption reads in a shell command.
- **`module/adoption/README.md`:** the screen drive and the application capture use the chosen driver, and `adoption/capture/browser` is gone.
- **`module/lifecycle/README.md`:** the doctor's Capture section and `DoctorSection`.
- **`module/setup/README.md`:** the wizard's `warn capture:` line.
- **`module/README.md`:** the layer overview.

Specifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md), [UC-F10-03](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), [UC-F10-04](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md) and [UC-F10-07](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md).

Keep the `readme` skill's shape and remove every mention of the deleted classes. Touch no `.graphify/` folder.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: the capture registry kind and gui.capture.driver",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/registry/test_enums.py",
      "tests/model/core/config/interface/capture/test_config.py",
      "tests/model/extension/registry/source/test_enums.py"
    ],
    "brief": "Write the tests for two model changes. The first is the new registry kind `capture`, whose entry-point group is `hscaffold.captures`. The second is the new key `gui.capture.driver`, which defaults to `playwright`.\n\nSpecifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 1 and 2, [I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) (the kinds and the group naming rule), [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md) (the `gui` section), and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a harness.yaml that leaves the key unset behaves as before.\n\n- In `tests/model/extension/registry/test_enums.py`, extend `TestEnums`:\n  - `RegistryKind.CAPTURE` has the value `capture` and the group `hscaffold.captures`.\n  - The four existing kinds keep their values and groups.\n- In `tests/model/core/config/interface/capture/test_config.py`, extend `TestCaptureConfig` and keep its six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`), covering `driver`:\n  - The default is `playwright`, and `None` becomes `playwright`.\n  - Surrounding spaces are stripped.\n  - A third-party name such as `my.driver_2` is kept.\n  - An empty string, a bool, a number, and a name starting with `-` each raise `SECaptureConfigInvalidDriver`. Use `pytest.mark.parametrize`.\n\nFollow AGENT.md, Tests: one `Test<Subject>` class per file, no mocks, and assert the specific exception.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.registry.enums\n- class RegistryKind(StrEnum), @unique, members LANGUAGE_PACK = \"language-pack\", GIT_HOST = \"git-host\", PM_TOOL = \"pm-tool\", AI_TOOL = \"ai-tool\", and the new CAPTURE = \"capture\". The property group -> str is unchanged: \"hscaffold.\" + value with '-' turned to '_' + \"s\", so RegistryKind.CAPTURE.group == \"hscaffold.captures\". Its docstring Attributes list CAPTURE.\n\nModule hscaffold.model.core.config.interface.capture.config\n- class CaptureConfig(HarnessSection), SECTION = \"gui.capture\". The fields clock, locale, timezone and timeout_s are unchanged. It adds:\n  - DEFAULT_DRIVER: ClassVar[str] = \"playwright\"\n  - DRIVER_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9][A-Za-z0-9._-]*$\"\n  - driver: str = Field(default=\"playwright\", description=\"The name of the capture driver, an entry point of the group hscaffold.captures.\"). The YAML key is `driver`.\n  - @field_validator(\"driver\", mode=\"before\") def validate_driver(cls, value: JsonValue) -> JsonValue:\n    - None becomes \"playwright\".\n    - A str is stripped and kept when it matches DRIVER_PATTERN.\n    - Anything else (an empty string, a bool, a number, a pattern miss) raises SECaptureConfigInvalidDriver(\"Invalid gui.capture.driver: {value!r}.\", \"Give the name of an installed capture driver, such as playwright.\").\n\nPackage hscaffold.model.core.config.interface.capture.exception (its __init__.py re-exports every exception in a sorted __all__)\n- class SECaptureConfigInvalidDriver(<the base SEInvalidCaptureConfigException of capture_config_exceptions.py>), in capture_config_exceptions.py, placed in name order after the base.",
    "done_when": "`uv run pytest tests/model/extension/registry/test_enums.py tests/model/core/config/interface/capture/test_config.py -n 2` collects. The new tests fail only because `RegistryKind.CAPTURE`, `CaptureConfig.driver` and `SECaptureConfigInvalidDriver` do not exist yet.",
    "interface": "Module hscaffold.model.extension.registry.enums\n- class RegistryKind(StrEnum), @unique, members LANGUAGE_PACK = \"language-pack\", GIT_HOST = \"git-host\", PM_TOOL = \"pm-tool\", AI_TOOL = \"ai-tool\", and the new CAPTURE = \"capture\". The property group -> str is unchanged: \"hscaffold.\" + value with '-' turned to '_' + \"s\", so RegistryKind.CAPTURE.group == \"hscaffold.captures\". Its docstring Attributes list CAPTURE.\n\nModule hscaffold.model.core.config.interface.capture.config\n- class CaptureConfig(HarnessSection), SECTION = \"gui.capture\". The fields clock, locale, timezone and timeout_s are unchanged. It adds:\n  - DEFAULT_DRIVER: ClassVar[str] = \"playwright\"\n  - DRIVER_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9][A-Za-z0-9._-]*$\"\n  - driver: str = Field(default=\"playwright\", description=\"The name of the capture driver, an entry point of the group hscaffold.captures.\"). The YAML key is `driver`.\n  - @field_validator(\"driver\", mode=\"before\") def validate_driver(cls, value: JsonValue) -> JsonValue:\n    - None becomes \"playwright\".\n    - A str is stripped and kept when it matches DRIVER_PATTERN.\n    - Anything else (an empty string, a bool, a number, a pattern miss) raises SECaptureConfigInvalidDriver(\"Invalid gui.capture.driver: {value!r}.\", \"Give the name of an installed capture driver, such as playwright.\").\n\nPackage hscaffold.model.core.config.interface.capture.exception (its __init__.py re-exports every exception in a sorted __all__)\n- class SECaptureConfigInvalidDriver(<the base SEInvalidCaptureConfigException of capture_config_exceptions.py>), in capture_config_exceptions.py, placed in name order after the base.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the capture error family and CaptureSettings in the model layer",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/adapter/capture/exception/test_capture_errors.py",
      "tests/model/extension/adapter/capture/settings/test_settings.py",
      "tests/module/spec/capture/exception/test_capture_errors.py"
    ],
    "brief": "The capture errors move from `hscaffold.module.spec.capture.exception` to the model layer, because the extension layer cannot import a module. A new model `CaptureSettings` holds what a driver is built with.\n\nSpecifications: [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md), Errors (the exit codes) and Operations (`initialize` takes the capture settings), and [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md), criterion 6 and criterion 8 (the layout).\n\n- Move `tests/module/spec/capture/exception/test_capture_errors.py` to `tests/model/extension/adapter/capture/exception/test_capture_errors.py`: delete the old file and create the new one. Import from the new package.\n  - Every class subclasses `SECaptureError`, which subclasses `SEError`.\n  - Each `EXIT_CODE` is as pinned.\n  - The package's `__all__` is sorted and lists every class.\n  - Cover the two new errors `SECaptureDriverUnknownError` and `SECaptureDriverUnloadableError`, both `ExitCode.USAGE`.\n- Create `tests/model/extension/adapter/capture/settings/test_settings.py` with `TestCaptureSettings` and the six model tests of AGENT.md, Tests:\n  - Defaults: `executable` is `None`, `base_url` is `None` and `limit` is 1.\n  - `None` gives each default.\n  - Bad values: an empty `executable`, a `base_url` that is not http or https or has no host, a bool `limit` and a `limit` of 0 each raise their own exception.\n  - Unknown keys are refused.\n  - The model is frozen.\n  - The round trip works.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.extension.adapter.capture.exception\n- exception/__init__.py re-exports every class below in a sorted __all__.\n- exception/capture_errors.py holds one family: the base first, then the others sorted by name.\n- Each class takes (cause: str, action: str), like every SEException.\n- ExitCode is hscaffold.core.exception.enums.ExitCode.\n\nThe classes:\n- class SECaptureError(SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE. SEError is the root of hscaffold.core.exception (base_exceptions.py).\n- class SECaptureDriverUnknownError(SECaptureError): EXIT_CODE = ExitCode.USAGE. No installed package registers the name of gui.capture.driver.\n- class SECaptureDriverUnloadableError(SECaptureError): EXIT_CODE = ExitCode.USAGE. The name is registered, but its class cannot be imported or fails the capture contract.\n- class SECaptureRefusedError(SECaptureError): EXIT_CODE = ExitCode.USAGE\n- class SECaptureStateNotReachedError(SECaptureError): EXIT_CODE = ExitCode.FAILURE\n- class SECaptureTargetUnreachableError(SECaptureError): EXIT_CODE = ExitCode.FAILURE\n- class SECaptureTimeoutError(SECaptureError): EXIT_CODE = ExitCode.FAILURE\n- class SECaptureUnavailableError(SECaptureError): EXIT_CODE = ExitCode.USAGE\n- class SECaptureUnsupportedInterfaceError(SECaptureError): EXIT_CODE = ExitCode.FAILURE\n\nThe old package hscaffold.module.spec.capture.exception is removed, and nothing re-exports it.\n\nModule hscaffold.model.extension.adapter.capture.settings.settings\n- class CaptureSettings(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  - LIMIT_MIN: ClassVar[int] = 1\n  - executable: Optional[str] = Field(default=None, description=\"The browser or engine executable, the driver's own when None.\")\n  - base_url: Optional[str] = Field(default=None, description=\"The address of a running application, whose scheme, host and port alone are reached.\")\n  - limit: int = Field(default=1, description=\"The most captures that run at once.\")\n  - @field_validator(\"executable\", mode=\"before\") def validate_executable(cls, value: JsonValue) -> JsonValue: None stays None. A str is stripped. An empty string or a non-str raises SECaptureSettingsInvalidExecutable.\n  - @field_validator(\"base_url\", mode=\"before\") def validate_base_url(cls, value: JsonValue) -> JsonValue: None stays None. A stripped str whose scheme is http or https and that has a host is kept. Anything else raises SECaptureSettingsInvalidBaseUrl.\n  - @field_validator(\"limit\", mode=\"before\") def validate_limit(cls, value: JsonValue) -> JsonValue: None becomes 1. A bool, a non-int, or an int below LIMIT_MIN raises SECaptureSettingsInvalidLimit.\n  - Each message reads \"Invalid <field>: {value!r}.\" then \"Must be ...\".\n\nPackage hscaffold.model.extension.adapter.capture.settings.exception\n- File capture_settings_exceptions.py, re-exported in a sorted __all__.\n- class SEInvalidCaptureSettingsException(SEInvalidModelException)\n- class SECaptureSettingsInvalidBaseUrl(SEInvalidCaptureSettingsException)\n- class SECaptureSettingsInvalidExecutable(SEInvalidCaptureSettingsException)\n- class SECaptureSettingsInvalidLimit(SEInvalidCaptureSettingsException)",
    "done_when": "`uv run pytest tests/model/extension/adapter/capture -n 2` collects and fails only on the missing package `hscaffold.model.extension.adapter.capture`. `tests/module/spec/capture/exception/test_capture_errors.py` no longer exists.",
    "interface": "Package hscaffold.model.extension.adapter.capture.exception\n- exception/__init__.py re-exports every class below in a sorted __all__.\n- exception/capture_errors.py holds one family: the base first, then the others sorted by name.\n- Each class takes (cause: str, action: str), like every SEException.\n- ExitCode is hscaffold.core.exception.enums.ExitCode.\n\nThe classes:\n- class SECaptureError(SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE. SEError is the root of hscaffold.core.exception (base_exceptions.py).\n- class SECaptureDriverUnknownError(SECaptureError): EXIT_CODE = ExitCode.USAGE. No installed package registers the name of gui.capture.driver.\n- class SECaptureDriverUnloadableError(SECaptureError): EXIT_CODE = ExitCode.USAGE. The name is registered, but its class cannot be imported or fails the capture contract.\n- class SECaptureRefusedError(SECaptureError): EXIT_CODE = ExitCode.USAGE\n- class SECaptureStateNotReachedError(SECaptureError): EXIT_CODE = ExitCode.FAILURE\n- class SECaptureTargetUnreachableError(SECaptureError): EXIT_CODE = ExitCode.FAILURE\n- class SECaptureTimeoutError(SECaptureError): EXIT_CODE = ExitCode.FAILURE\n- class SECaptureUnavailableError(SECaptureError): EXIT_CODE = ExitCode.USAGE\n- class SECaptureUnsupportedInterfaceError(SECaptureError): EXIT_CODE = ExitCode.FAILURE\n\nThe old package hscaffold.module.spec.capture.exception is removed, and nothing re-exports it.\n\nModule hscaffold.model.extension.adapter.capture.settings.settings\n- class CaptureSettings(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  - LIMIT_MIN: ClassVar[int] = 1\n  - executable: Optional[str] = Field(default=None, description=\"The browser or engine executable, the driver's own when None.\")\n  - base_url: Optional[str] = Field(default=None, description=\"The address of a running application, whose scheme, host and port alone are reached.\")\n  - limit: int = Field(default=1, description=\"The most captures that run at once.\")\n  - @field_validator(\"executable\", mode=\"before\") def validate_executable(cls, value: JsonValue) -> JsonValue: None stays None. A str is stripped. An empty string or a non-str raises SECaptureSettingsInvalidExecutable.\n  - @field_validator(\"base_url\", mode=\"before\") def validate_base_url(cls, value: JsonValue) -> JsonValue: None stays None. A stripped str whose scheme is http or https and that has a host is kept. Anything else raises SECaptureSettingsInvalidBaseUrl.\n  - @field_validator(\"limit\", mode=\"before\") def validate_limit(cls, value: JsonValue) -> JsonValue: None becomes 1. A bool, a non-int, or an int below LIMIT_MIN raises SECaptureSettingsInvalidLimit.\n  - Each message reads \"Invalid <field>: {value!r}.\" then \"Must be ...\".\n\nPackage hscaffold.model.extension.adapter.capture.settings.exception\n- File capture_settings_exceptions.py, re-exported in a sorted __all__.\n- class SEInvalidCaptureSettingsException(SEInvalidModelException)\n- class SECaptureSettingsInvalidBaseUrl(SEInvalidCaptureSettingsException)\n- class SECaptureSettingsInvalidExecutable(SEInvalidCaptureSettingsException)\n- class SECaptureSettingsInvalidLimit(SEInvalidCaptureSettingsException)",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the Capture interface base class in the extension layer",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/capture/test_capture.py",
      "tests/extension/adapter/capture/stand_in_capture.py",
      "tests/module/spec/capture/test_capture.py"
    ],
    "brief": "The capture interface `Capture` moves from `hscaffold.module.spec.capture.capture` to `hscaffold.extension.adapter.capture.capture`. It is now built from a `CaptureSettings` and an optional `ContentScreen`, and it gains the optional operation `inspect`, which makes it version 1.1.\n\nSpecifications: [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md), Operations and Versioning (adding an optional operation is a minor change), [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 4 and 8, and [REQ-T12-01](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md).\n\n- Move `tests/module/spec/capture/test_capture.py` to `tests/extension/adapter/capture/test_capture.py`: delete the old file. Leave `tests/module/spec/capture/stand_in_capture.py` alone, since another task owns it.\n- Create `tests/extension/adapter/capture/stand_in_capture.py`, a `StandInCapture(Capture)` with the new constructor. Its behaviour is that of today's stand-in: a screen named after an error class raises that error, a `slow` screen sleeps longer, and `peak` counts the captures that ran at once.\n- `TestCapture` checks:\n  - Outcomes keep the order of the requests.\n  - At most `settings.limit` captures run at once.\n  - A capture error is kept as its outcome, but `SECaptureUnavailableError` is raised and ends the run.\n  - `CaptureSettings()` is used when `settings` is `None`.\n  - `screen` is kept.\n  - `INTERFACE_VERSION` is `1`, and the version is 1.1.\n  - The default `inspect` raises `SECaptureUnsupportedInterfaceError`.\n- Async code runs through `asyncio.run`, never an async test (convention `async-test`).\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.capture.capture\n- class Capture(AsyncRunnable, ABC). AsyncRunnable is hscaffold.core.runnable.asynchronous.AsyncRunnable.\n  - INTERFACE_VERSION: ClassVar[str] = \"1\": the attribute the registry reads, the major version.\n  - VERSION_MAJOR: ClassVar[int] = 1; VERSION_MINOR: ClassVar[int] = 1 (1.1 adds the optional operation inspect).\n  - INSPECT_TIMEOUT_S: ClassVar[int] = 30\n  - __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None\n    - Attributes: requests: List[CaptureRequest]; settings: CaptureSettings (CaptureSettings() when None); limit: int (= settings.limit); screen: Optional[ContentScreen]; outcomes: List[Union[CaptureResult, SECaptureError]] (empty until run ends); logger: Logger.\n  - @abstractmethod def capabilities(self) -> CaptureCapabilities\n  - @abstractmethod async def capture(self, request: CaptureRequest) -> CaptureResult\n  - async def inspect(self, path: Path, timeout_s: int = 30) -> MockupRender: opens a mock-up file and reports its console errors and failed requests. The default logs at ERROR and raises SECaptureUnsupportedInterfaceError (\"This capture driver cannot open a mock-up file.\", \"Use a capture driver that inspects mock-ups, such as playwright.\").\n  - async def run(self) -> None: captures every request, at most limit at once, and keeps the outcomes in request order. An SECaptureError other than SECaptureUnavailableError is kept as the outcome. SECaptureUnavailableError is raised and ends the run.\n  - initialize() and close() stay abstract from AsyncRunnable. execute() comes from AsyncRunnable.\n\nModule hscaffold.extension.adapter.capture.screen\n- class ContentScreen(Protocol): def scan(self, content: str) -> List[PrivacyFinding]. It is what refuses a page with real-looking personal data. PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy fits it structurally.\n\nModels these modules use, unchanged:\n- CaptureRequest of hscaffold.model.module.spec.capture.request.request\n- CaptureResult of hscaffold.model.module.spec.capture.result.result\n- CaptureCapabilities of hscaffold.model.module.spec.capture.capability.capability, with fits(kind, engine, origin) -> bool\n- CaptureOrigin of hscaffold.model.module.spec.capture.enums (MOCK_UP, APPLICATION)\n- MockupRender of hscaffold.model.module.spec.mockup.render.render (path, console_errors, failed_requests, blocked_requests, is_clean)\n- PrivacyFinding of hscaffold.model.module.spec.mockup.privacy.finding.finding\n\nErrors come from hscaffold.model.extension.adapter.capture.exception (SECaptureError, SECaptureUnavailableError, SECaptureUnsupportedInterfaceError...). CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) comes from hscaffold.model.extension.adapter.capture.settings.settings.",
    "done_when": "`uv run pytest tests/extension/adapter/capture/test_capture.py -n 2` collects and fails only on the missing modules `hscaffold.extension.adapter.capture.capture` and `hscaffold.model.extension.adapter.capture`. `tests/module/spec/capture/test_capture.py` no longer exists.",
    "interface": "Module hscaffold.extension.adapter.capture.capture\n- class Capture(AsyncRunnable, ABC). AsyncRunnable is hscaffold.core.runnable.asynchronous.AsyncRunnable.\n  - INTERFACE_VERSION: ClassVar[str] = \"1\": the attribute the registry reads, the major version.\n  - VERSION_MAJOR: ClassVar[int] = 1; VERSION_MINOR: ClassVar[int] = 1 (1.1 adds the optional operation inspect).\n  - INSPECT_TIMEOUT_S: ClassVar[int] = 30\n  - __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None\n    - Attributes: requests: List[CaptureRequest]; settings: CaptureSettings (CaptureSettings() when None); limit: int (= settings.limit); screen: Optional[ContentScreen]; outcomes: List[Union[CaptureResult, SECaptureError]] (empty until run ends); logger: Logger.\n  - @abstractmethod def capabilities(self) -> CaptureCapabilities\n  - @abstractmethod async def capture(self, request: CaptureRequest) -> CaptureResult\n  - async def inspect(self, path: Path, timeout_s: int = 30) -> MockupRender: opens a mock-up file and reports its console errors and failed requests. The default logs at ERROR and raises SECaptureUnsupportedInterfaceError (\"This capture driver cannot open a mock-up file.\", \"Use a capture driver that inspects mock-ups, such as playwright.\").\n  - async def run(self) -> None: captures every request, at most limit at once, and keeps the outcomes in request order. An SECaptureError other than SECaptureUnavailableError is kept as the outcome. SECaptureUnavailableError is raised and ends the run.\n  - initialize() and close() stay abstract from AsyncRunnable. execute() comes from AsyncRunnable.\n\nModule hscaffold.extension.adapter.capture.screen\n- class ContentScreen(Protocol): def scan(self, content: str) -> List[PrivacyFinding]. It is what refuses a page with real-looking personal data. PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy fits it structurally.\n\nModels these modules use, unchanged:\n- CaptureRequest of hscaffold.model.module.spec.capture.request.request\n- CaptureResult of hscaffold.model.module.spec.capture.result.result\n- CaptureCapabilities of hscaffold.model.module.spec.capture.capability.capability, with fits(kind, engine, origin) -> bool\n- CaptureOrigin of hscaffold.model.module.spec.capture.enums (MOCK_UP, APPLICATION)\n- MockupRender of hscaffold.model.module.spec.mockup.render.render (path, console_errors, failed_requests, blocked_requests, is_clean)\n- PrivacyFinding of hscaffold.model.module.spec.mockup.privacy.finding.finding\n\nErrors come from hscaffold.model.extension.adapter.capture.exception (SECaptureError, SECaptureUnavailableError, SECaptureUnsupportedInterfaceError...). CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) comes from hscaffold.model.extension.adapter.capture.settings.settings.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the Playwright capture driver",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/capture/playwright/playwright/conftest.py",
      "tests/extension/adapter/capture/playwright/playwright/stand_in_site.py",
      "tests/extension/adapter/capture/playwright/playwright/test_mockup.py",
      "tests/extension/adapter/capture/playwright/playwright/test_application.py",
      "tests/extension/adapter/capture/playwright/playwright/test_inspect.py",
      "tests/extension/adapter/capture/playwright/playwright/test_lifecycle.py",
      "tests/module/spec/capture/browser/conftest.py",
      "tests/module/spec/capture/browser/test_browser.py",
      "tests/module/spec/capture/browser/factory/test_factory.py",
      "tests/module/adoption/capture/browser/conftest.py",
      "tests/module/adoption/capture/browser/test_browser.py",
      "tests/module/adoption/capture/browser/stand_in_site.py",
      "tests/module/adoption/capture/browser/factory/test_factory.py"
    ],
    "brief": "The three Playwright classes of the engine merge into one registered driver, `BrowserCapture` of `hscaffold.extension.adapter.capture.playwright.playwright`:\n\n- `BrowserCapture` of `module/spec/capture/browser`, which captures mock-ups;\n- `ApplicationBrowserCapture` of `module/adoption/capture/browser`, which captures a running application;\n- `MockupBrowser` of `module/spec/mockup/browser`, whose page rendering becomes `inspect`.\n\nSpecifications: [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) (Implementations: `BrowserCapture`), [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 4 and 8, [REQ-T12-01](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md), [UC-F10-04](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md) and [UC-F10-07](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md).\n\n1. Move today's tests to the new folder, keeping every behaviour they check and building the driver directly. Tests may call the constructor.\n   - Move `tests/module/spec/capture/browser/test_browser.py` and its conftest, which holds the `chromium` fixture, into `test_mockup.py` and `conftest.py`.\n   - Move `tests/module/adoption/capture/browser/test_browser.py`, its `stand_in_site.py` and its conftest into `test_application.py`, `stand_in_site.py` and `conftest.py`.\n   - Move the render tests of `tests/module/spec/mockup/browser/test_browser.py` (clean file, `console.error`, a script that throws, a blocked remote script, a missing local asset, several paths in order) into `test_inspect.py`, on `inspect(path)`. Do not edit or delete that mock-up file itself: another task owns it.\n2. Delete the old files listed in this task: both `browser/` test folders and their factory tests. Their factories no longer exist.\n3. New behaviours:\n   - `capabilities()` lists both origins and is version 1.1.\n   - The `APPLICATION` origin uses `settings.base_url`.\n   - A page refused by the `screen` writes no file.\n   - `close()` after a failed `initialize` raises nothing (`test_lifecycle.py`).\n   - `INTERFACE_VERSION` is `1`.\n4. Use `PrivacyScan()` of `hscaffold.module.spec.mockup.privacy.privacy` as the `screen` where a refusal is tested.\n5. Skip with the existing `chromium` fixture's rule when Chromium is not installed.\n\nAsync code runs through `asyncio.run`.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.capture.playwright.playwright. It is the only folder of src/hscaffold that imports playwright.\n- class BrowserCapture(Capture). Capture is hscaffold.extension.adapter.capture.capture.Capture. The class is registered as `playwright` under the entry-point group hscaffold.captures.\n  - __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None\n    - Attributes: playwright: Optional[Playwright]; browser: Optional[Browser]; refusals: Dict[str, List[PrivacyFinding]] (the findings of each refused page, by the output of its request).\n  - def capabilities(self) -> CaptureCapabilities: version_major 1, version_minor 1, kinds [DESKTOP, MOBILE, WEB], engines [BROWSER, ELECTRON, TAURI], origins [APPLICATION, MOCK_UP], features [].\n  - async def initialize(self) -> None: starts Playwright and launches a headless Chromium with settings.executable. Raises SECaptureUnavailableError when settings.executable is set and does not exist, or when Chromium cannot launch.\n  - async def capture(self, request: CaptureRequest) -> CaptureResult, by request.origin:\n    - MOCK_UP is today's mock-up behaviour. The target is a local file. Only file, data, about and blob requests go through; the others are aborted and listed in blocked_requests. The clock is fixed, Math.random is seeded and animations are off. The image is the device viewport times its scale factor, in the colour scheme of the theme.\n    - APPLICATION is today's running-application behaviour. Only the scheme, host and port of settings.base_url (of request.target when base_url is None) are reached. Redirects are walked, service workers are blocked and WebSockets are closed. A status of 400 or more, or no response, raises SECaptureStateNotReachedError.\n    - It raises:\n      - SECaptureUnsupportedInterfaceError when the kind, engine or origin is not in capabilities(), before anything starts;\n      - SECaptureUnavailableError when the driver is not initialised;\n      - SECaptureTargetUnreachableError for a missing file or an address that does not answer;\n      - SECaptureStateNotReachedError;\n      - SECaptureTimeoutError;\n      - SECaptureRefusedError when screen is set and screen.scan(page content) finds real-looking personal data: no file is written, and the findings are kept in refusals;\n      - SECaptureError when the screenshot itself fails.\n    - A partial output is removed on any failure.\n  - async def inspect(self, path: Path, timeout_s: int = 30) -> MockupRender: today's MockupBrowser render. It opens a mock-up file in a new context and reports its console errors, page errors, failed local requests and blocked remote requests. A timeout or a load error is recorded as a console error, never raised. Raises SECaptureUnavailableError when the driver is not initialised.\n  - async def close(self) -> None: never raises, and is safe after a partial initialize and when called twice.\n\nHelper modules of the same folder hold one class each and are never imported outside it:\n- hscaffold.extension.adapter.capture.playwright.application.application (ApplicationRoute, the routing of a running application's requests)\n- hscaffold.extension.adapter.capture.playwright.render.render (PageRender, the collector of one page's console errors and requests)\n\nOther modules it uses:\n- Errors: hscaffold.model.extension.adapter.capture.exception.\n- CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) of hscaffold.model.extension.adapter.capture.settings.settings.\n- ContentScreen of hscaffold.extension.adapter.capture.screen, with scan(content: str) -> List[PrivacyFinding]. PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy fits it.\n- CaptureRequest, CaptureResult, CaptureCapabilities and CaptureOrigin of hscaffold.model.module.spec.capture, and MockupRender of hscaffold.model.module.spec.mockup.render.render, all unchanged.",
    "done_when": "`uv run pytest tests/extension/adapter/capture/playwright -n 2` collects and fails only on the missing module `hscaffold.extension.adapter.capture.playwright.playwright`. Neither `tests/module/spec/capture/browser/` nor `tests/module/adoption/capture/browser/` exists any more.",
    "interface": "Module hscaffold.extension.adapter.capture.playwright.playwright. It is the only folder of src/hscaffold that imports playwright.\n- class BrowserCapture(Capture). Capture is hscaffold.extension.adapter.capture.capture.Capture. The class is registered as `playwright` under the entry-point group hscaffold.captures.\n  - __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None\n    - Attributes: playwright: Optional[Playwright]; browser: Optional[Browser]; refusals: Dict[str, List[PrivacyFinding]] (the findings of each refused page, by the output of its request).\n  - def capabilities(self) -> CaptureCapabilities: version_major 1, version_minor 1, kinds [DESKTOP, MOBILE, WEB], engines [BROWSER, ELECTRON, TAURI], origins [APPLICATION, MOCK_UP], features [].\n  - async def initialize(self) -> None: starts Playwright and launches a headless Chromium with settings.executable. Raises SECaptureUnavailableError when settings.executable is set and does not exist, or when Chromium cannot launch.\n  - async def capture(self, request: CaptureRequest) -> CaptureResult, by request.origin:\n    - MOCK_UP is today's mock-up behaviour. The target is a local file. Only file, data, about and blob requests go through; the others are aborted and listed in blocked_requests. The clock is fixed, Math.random is seeded and animations are off. The image is the device viewport times its scale factor, in the colour scheme of the theme.\n    - APPLICATION is today's running-application behaviour. Only the scheme, host and port of settings.base_url (of request.target when base_url is None) are reached. Redirects are walked, service workers are blocked and WebSockets are closed. A status of 400 or more, or no response, raises SECaptureStateNotReachedError.\n    - It raises:\n      - SECaptureUnsupportedInterfaceError when the kind, engine or origin is not in capabilities(), before anything starts;\n      - SECaptureUnavailableError when the driver is not initialised;\n      - SECaptureTargetUnreachableError for a missing file or an address that does not answer;\n      - SECaptureStateNotReachedError;\n      - SECaptureTimeoutError;\n      - SECaptureRefusedError when screen is set and screen.scan(page content) finds real-looking personal data: no file is written, and the findings are kept in refusals;\n      - SECaptureError when the screenshot itself fails.\n    - A partial output is removed on any failure.\n  - async def inspect(self, path: Path, timeout_s: int = 30) -> MockupRender: today's MockupBrowser render. It opens a mock-up file in a new context and reports its console errors, page errors, failed local requests and blocked remote requests. A timeout or a load error is recorded as a console error, never raised. Raises SECaptureUnavailableError when the driver is not initialised.\n  - async def close(self) -> None: never raises, and is safe after a partial initialize and when called twice.\n\nHelper modules of the same folder hold one class each and are never imported outside it:\n- hscaffold.extension.adapter.capture.playwright.application.application (ApplicationRoute, the routing of a running application's requests)\n- hscaffold.extension.adapter.capture.playwright.render.render (PageRender, the collector of one page's console errors and requests)\n\nOther modules it uses:\n- Errors: hscaffold.model.extension.adapter.capture.exception.\n- CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) of hscaffold.model.extension.adapter.capture.settings.settings.\n- ContentScreen of hscaffold.extension.adapter.capture.screen, with scan(content: str) -> List[PrivacyFinding]. PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy fits it.\n- CaptureRequest, CaptureResult, CaptureCapabilities and CaptureOrigin of hscaffold.model.module.spec.capture, and MockupRender of hscaffold.model.module.spec.mockup.render.render, all unchanged.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: the nine contract tests of I-T12-01 on every registered driver",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/capture/conftest.py",
      "tests/contract/capture/contract.py",
      "tests/contract/capture/test_contract.py"
    ],
    "brief": "Write the contract suite of [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md), Tests, in `tests/contract/capture/`. It runs on every driver the registry finds under `hscaffold.captures` ([REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criterion 5, [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).\n\nFollow the shape of the other kinds' suites (`tests/contract/git/host/contract.py` and its conftest).\n\n- **`conftest.py`:**\n  - Parametrise a `driver` fixture over `Registry().names(RegistryKind.CAPTURE)`. Each class is loaded with `Registry().get(RegistryKind.CAPTURE, name)` and built as `cls(requests, CaptureSettings(...), PrivacyScan())`.\n  - Skip a driver whose browser is not installed, as the existing `chromium` fixture does.\n  - The sample pages are written to `tmp_path`: a plain page, a page that styles `prefers-color-scheme`, a page that requests a remote resource, and a page with real-looking personal data.\n- **`contract.py`:** the request builders and the constants the test class shares.\n- **`test_contract.py`:** one class `TestCaptureContract` with the nine tests, as sentences:\n  1. `capabilities()` returns only known kinds, engines and origins, and a kind it does not list raises `SECaptureUnsupportedInterfaceError`.\n  2. The image size is the viewport times the scale factor.\n  3. Two captures are byte-identical with the same digest.\n  4. The light and the dark captures differ.\n  5. The remote request is blocked and listed in `blocked_requests`.\n  6. A missing target raises `SECaptureTargetUnreachableError`, and an application state answering 404 raises `SECaptureStateNotReachedError`.\n  7. The page with real-looking personal data is refused with `SECaptureRefusedError` before anything is written, and no output file exists.\n  8. `close()` after a failed `initialize` (a missing executable) raises nothing and leaves no child process (`psutil`).\n  9. The result's JSON and the PNG's chunks hold no date and no secret.\n- Async code runs through `asyncio.run`.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.capture.playwright.playwright. It is the only folder of src/hscaffold that imports playwright.\n- class BrowserCapture(Capture). Capture is hscaffold.extension.adapter.capture.capture.Capture. The class is registered as `playwright` under the entry-point group hscaffold.captures.\n  - __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None\n    - Attributes: playwright: Optional[Playwright]; browser: Optional[Browser]; refusals: Dict[str, List[PrivacyFinding]] (the findings of each refused page, by the output of its request).\n  - def capabilities(self) -> CaptureCapabilities: version_major 1, version_minor 1, kinds [DESKTOP, MOBILE, WEB], engines [BROWSER, ELECTRON, TAURI], origins [APPLICATION, MOCK_UP], features [].\n  - async def initialize(self) -> None: starts Playwright and launches a headless Chromium with settings.executable. Raises SECaptureUnavailableError when settings.executable is set and does not exist, or when Chromium cannot launch.\n  - async def capture(self, request: CaptureRequest) -> CaptureResult, by request.origin:\n    - MOCK_UP is today's mock-up behaviour. The target is a local file. Only file, data, about and blob requests go through; the others are aborted and listed in blocked_requests. The clock is fixed, Math.random is seeded and animations are off. The image is the device viewport times its scale factor, in the colour scheme of the theme.\n    - APPLICATION is today's running-application behaviour. Only the scheme, host and port of settings.base_url (of request.target when base_url is None) are reached. Redirects are walked, service workers are blocked and WebSockets are closed. A status of 400 or more, or no response, raises SECaptureStateNotReachedError.\n    - It raises:\n      - SECaptureUnsupportedInterfaceError when the kind, engine or origin is not in capabilities(), before anything starts;\n      - SECaptureUnavailableError when the driver is not initialised;\n      - SECaptureTargetUnreachableError for a missing file or an address that does not answer;\n      - SECaptureStateNotReachedError;\n      - SECaptureTimeoutError;\n      - SECaptureRefusedError when screen is set and screen.scan(page content) finds real-looking personal data: no file is written, and the findings are kept in refusals;\n      - SECaptureError when the screenshot itself fails.\n    - A partial output is removed on any failure.\n  - async def inspect(self, path: Path, timeout_s: int = 30) -> MockupRender: today's MockupBrowser render. It opens a mock-up file in a new context and reports its console errors, page errors, failed local requests and blocked remote requests. A timeout or a load error is recorded as a console error, never raised. Raises SECaptureUnavailableError when the driver is not initialised.\n  - async def close(self) -> None: never raises, and is safe after a partial initialize and when called twice.\n\nHelper modules of the same folder hold one class each and are never imported outside it:\n- hscaffold.extension.adapter.capture.playwright.application.application (ApplicationRoute, the routing of a running application's requests)\n- hscaffold.extension.adapter.capture.playwright.render.render (PageRender, the collector of one page's console errors and requests)\n\nOther modules it uses:\n- Errors: hscaffold.model.extension.adapter.capture.exception.\n- CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) of hscaffold.model.extension.adapter.capture.settings.settings.\n- ContentScreen of hscaffold.extension.adapter.capture.screen, with scan(content: str) -> List[PrivacyFinding]. PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy fits it.\n- CaptureRequest, CaptureResult, CaptureCapabilities and CaptureOrigin of hscaffold.model.module.spec.capture, and MockupRender of hscaffold.model.module.spec.mockup.render.render, all unchanged.",
    "done_when": "`uv run pytest tests/contract/capture -n 2` collects. Once the driver is declared in `pyproject.toml` and installed, it runs the nine tests on `playwright`. Until then it fails only on the missing capture modules, or collects no driver.",
    "interface": "Module hscaffold.extension.adapter.capture.playwright.playwright. It is the only folder of src/hscaffold that imports playwright.\n- class BrowserCapture(Capture). Capture is hscaffold.extension.adapter.capture.capture.Capture. The class is registered as `playwright` under the entry-point group hscaffold.captures.\n  - __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None\n    - Attributes: playwright: Optional[Playwright]; browser: Optional[Browser]; refusals: Dict[str, List[PrivacyFinding]] (the findings of each refused page, by the output of its request).\n  - def capabilities(self) -> CaptureCapabilities: version_major 1, version_minor 1, kinds [DESKTOP, MOBILE, WEB], engines [BROWSER, ELECTRON, TAURI], origins [APPLICATION, MOCK_UP], features [].\n  - async def initialize(self) -> None: starts Playwright and launches a headless Chromium with settings.executable. Raises SECaptureUnavailableError when settings.executable is set and does not exist, or when Chromium cannot launch.\n  - async def capture(self, request: CaptureRequest) -> CaptureResult, by request.origin:\n    - MOCK_UP is today's mock-up behaviour. The target is a local file. Only file, data, about and blob requests go through; the others are aborted and listed in blocked_requests. The clock is fixed, Math.random is seeded and animations are off. The image is the device viewport times its scale factor, in the colour scheme of the theme.\n    - APPLICATION is today's running-application behaviour. Only the scheme, host and port of settings.base_url (of request.target when base_url is None) are reached. Redirects are walked, service workers are blocked and WebSockets are closed. A status of 400 or more, or no response, raises SECaptureStateNotReachedError.\n    - It raises:\n      - SECaptureUnsupportedInterfaceError when the kind, engine or origin is not in capabilities(), before anything starts;\n      - SECaptureUnavailableError when the driver is not initialised;\n      - SECaptureTargetUnreachableError for a missing file or an address that does not answer;\n      - SECaptureStateNotReachedError;\n      - SECaptureTimeoutError;\n      - SECaptureRefusedError when screen is set and screen.scan(page content) finds real-looking personal data: no file is written, and the findings are kept in refusals;\n      - SECaptureError when the screenshot itself fails.\n    - A partial output is removed on any failure.\n  - async def inspect(self, path: Path, timeout_s: int = 30) -> MockupRender: today's MockupBrowser render. It opens a mock-up file in a new context and reports its console errors, page errors, failed local requests and blocked remote requests. A timeout or a load error is recorded as a console error, never raised. Raises SECaptureUnavailableError when the driver is not initialised.\n  - async def close(self) -> None: never raises, and is safe after a partial initialize and when called twice.\n\nHelper modules of the same folder hold one class each and are never imported outside it:\n- hscaffold.extension.adapter.capture.playwright.application.application (ApplicationRoute, the routing of a running application's requests)\n- hscaffold.extension.adapter.capture.playwright.render.render (PageRender, the collector of one page's console errors and requests)\n\nOther modules it uses:\n- Errors: hscaffold.model.extension.adapter.capture.exception.\n- CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) of hscaffold.model.extension.adapter.capture.settings.settings.\n- ContentScreen of hscaffold.extension.adapter.capture.screen, with scan(content: str) -> List[PrivacyFinding]. PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy fits it.\n- CaptureRequest, CaptureResult, CaptureCapabilities and CaptureOrigin of hscaffold.model.module.spec.capture, and MockupRender of hscaffold.model.module.spec.mockup.render.render, all unchanged.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: CaptureDriver and CaptureFactory, the engine's only way to a driver",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/capture/driver/test_driver.py",
      "tests/module/spec/capture/factory/test_factory.py",
      "tests/module/spec/capture/stand_in_capture.py"
    ],
    "brief": "Write the tests of the two module classes through which every caller reaches a capture driver. Both depend only on the registry.\n\nSpecifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 2, 3, 6 and 7, [I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#errors) and [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).\n\n- Rewrite `tests/module/spec/capture/stand_in_capture.py` as a `StandInCapture(Capture)` on the new interface, with the new constructor. It records the `settings` and `screen` it was given.\n- Use `tests/extension/registry/throw_away_package.py` (import it by its full path) to install throw-away packages in `tmp_path`, and build `Registry(paths=[...])` on them:\n  - one that registers the stand-in under `hscaffold.captures`;\n  - one whose target does not import;\n  - one whose target is not a `Capture`.\n- **`TestCaptureDriver`:**\n  - `chosen` gives `playwright` for no `gui`, for a `gui` with no `capture`, and for an unset `driver`; it gives the set name otherwise.\n  - `installed` lists the registered names.\n  - `resolve` returns the stand-in class.\n  - An unknown name raises `SECaptureDriverUnknownError`, whose message names `gui.capture.driver`, the name, every installed driver and the install hint.\n  - An unimportable target or a non-`Capture` class raises `SECaptureDriverUnloadableError`.\n  - `install_hint('playwright')` is `harness-scaffold[gui]`.\n  - `problem` returns `None` for a loadable driver and a text holding the hint otherwise, never raising.\n  - `describe` gives the interface version.\n- **`TestCaptureFactory`:** `create()` builds the stand-in with the requests, the settings and a `PrivacyScan` screen, not initialised.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.spec.capture.driver.driver\n- class CaptureDriver\n  - KEY: ClassVar[str] = \"gui.capture.driver\"; DEFAULT: ClassVar[str] = \"playwright\"; EXTRA: ClassVar[str] = \"harness-scaffold[gui]\"\n  - __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None. When registry is None it uses Registry() of hscaffold.extension.registry.registry. Attributes: registry, logger.\n  - def chosen(self, gui: Optional[GuiConfig]) -> str: gui.capture.driver when gui and gui.capture are set, else DEFAULT.\n  - def installed(self) -> List[str]: registry.names(RegistryKind.CAPTURE), importing nothing.\n  - def install_hint(self, name: str) -> str: EXTRA for DEFAULT, else f\"the package that registers {name!r} under hscaffold.captures\".\n  - def resolve(self, name: str) -> Type[Capture]: registry.get(RegistryKind.CAPTURE, name), checked to be a subclass of Capture.\n    - Raises SECaptureDriverUnknownError when no installed package registers the name. The cause names KEY, the name and every installed driver, or says none is installed. The action names install_hint(name).\n    - Raises SECaptureDriverUnloadableError on an SERegistryImportError or SERegistryContractError of the registry, or for a class that is not a Capture. The action names install_hint(name).\n  - def describe(self, name: str) -> RegistryEntry: registry.describe(RegistryKind.CAPTURE, name), with interface_version set. It raises the same two errors.\n  - def problem(self, name: str) -> Optional[str]: None when resolve(name) succeeds, else f\"{error.cause} {error.action}\" of the SECaptureDriver*Error raised. It never raises.\n\nModule hscaffold.module.spec.capture.factory.factory\n- class CaptureFactory(RunnableFactory[Capture]). RunnableFactory is hscaffold.core.runnable.factory.factory.RunnableFactory.\n  - __init__(self, driver: Type[Capture], requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, logger: Optional[Logger] = None) -> None\n  - def create(self) -> Capture: driver(requests, settings, PrivacyScan()). It is never initialised, and no logger is passed.\n\nModules these use:\n- Capture of hscaffold.extension.adapter.capture.capture: __init__(requests, settings=None, screen=None, logger=None), capabilities(), async capture(request), async inspect(path, timeout_s=30), INTERFACE_VERSION = \"1\".\n- Errors from hscaffold.model.extension.adapter.capture.exception.\n- CaptureSettings of hscaffold.model.extension.adapter.capture.settings.settings.\n- RegistryKind.CAPTURE of hscaffold.model.extension.registry.enums.\n- RegistryEntry of hscaffold.model.extension.registry.entry.entry.\n- SERegistryImportError, SERegistryContractError and SERegistryUnknownNameError of hscaffold.extension.registry.exception.\n- GuiConfig of hscaffold.model.core.config.interface.gui.config, with capture: Optional[CaptureConfig], whose driver: str defaults to \"playwright\".\n- PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy.\n\nRemoved: hscaffold.module.spec.capture.capture, hscaffold.module.spec.capture.exception, and hscaffold.module.spec.capture.browser with its factory.",
    "done_when": "`uv run pytest tests/module/spec/capture -n 2` collects and fails only on the missing modules `hscaffold.module.spec.capture.driver.driver`, `hscaffold.module.spec.capture.factory.factory` and the new capture packages.",
    "interface": "Module hscaffold.module.spec.capture.driver.driver\n- class CaptureDriver\n  - KEY: ClassVar[str] = \"gui.capture.driver\"; DEFAULT: ClassVar[str] = \"playwright\"; EXTRA: ClassVar[str] = \"harness-scaffold[gui]\"\n  - __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None. When registry is None it uses Registry() of hscaffold.extension.registry.registry. Attributes: registry, logger.\n  - def chosen(self, gui: Optional[GuiConfig]) -> str: gui.capture.driver when gui and gui.capture are set, else DEFAULT.\n  - def installed(self) -> List[str]: registry.names(RegistryKind.CAPTURE), importing nothing.\n  - def install_hint(self, name: str) -> str: EXTRA for DEFAULT, else f\"the package that registers {name!r} under hscaffold.captures\".\n  - def resolve(self, name: str) -> Type[Capture]: registry.get(RegistryKind.CAPTURE, name), checked to be a subclass of Capture.\n    - Raises SECaptureDriverUnknownError when no installed package registers the name. The cause names KEY, the name and every installed driver, or says none is installed. The action names install_hint(name).\n    - Raises SECaptureDriverUnloadableError on an SERegistryImportError or SERegistryContractError of the registry, or for a class that is not a Capture. The action names install_hint(name).\n  - def describe(self, name: str) -> RegistryEntry: registry.describe(RegistryKind.CAPTURE, name), with interface_version set. It raises the same two errors.\n  - def problem(self, name: str) -> Optional[str]: None when resolve(name) succeeds, else f\"{error.cause} {error.action}\" of the SECaptureDriver*Error raised. It never raises.\n\nModule hscaffold.module.spec.capture.factory.factory\n- class CaptureFactory(RunnableFactory[Capture]). RunnableFactory is hscaffold.core.runnable.factory.factory.RunnableFactory.\n  - __init__(self, driver: Type[Capture], requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, logger: Optional[Logger] = None) -> None\n  - def create(self) -> Capture: driver(requests, settings, PrivacyScan()). It is never initialised, and no logger is passed.\n\nModules these use:\n- Capture of hscaffold.extension.adapter.capture.capture: __init__(requests, settings=None, screen=None, logger=None), capabilities(), async capture(request), async inspect(path, timeout_s=30), INTERFACE_VERSION = \"1\".\n- Errors from hscaffold.model.extension.adapter.capture.exception.\n- CaptureSettings of hscaffold.model.extension.adapter.capture.settings.settings.\n- RegistryKind.CAPTURE of hscaffold.model.extension.registry.enums.\n- RegistryEntry of hscaffold.model.extension.registry.entry.entry.\n- SERegistryImportError, SERegistryContractError and SERegistryUnknownNameError of hscaffold.extension.registry.exception.\n- GuiConfig of hscaffold.model.core.config.interface.gui.config, with capture: Optional[CaptureConfig], whose driver: str defaults to \"playwright\".\n- PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy.\n\nRemoved: hscaffold.module.spec.capture.capture, hscaffold.module.spec.capture.exception, and hscaffold.module.spec.capture.browser with its factory.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: the mock-up render through the capture interface",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/mockup/browser/conftest.py",
      "tests/module/spec/mockup/browser/test_browser.py",
      "tests/module/spec/mockup/browser/stand_in_capture.py",
      "tests/module/spec/mockup/browser/factory/test_factory.py",
      "tests/module/spec/mockup/test_mockup.py"
    ],
    "brief": "`MockupBrowser` stops driving Playwright. It becomes a runnable over a `Capture` built by the driver that `gui.capture.driver` names, and it renders through `Capture.inspect`.\n\nSpecifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 3, 4 and 6, [REQ-T12-01](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md), [UC-F10-03](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- Create `stand_in_capture.py`, a `Capture` whose `inspect` returns a scripted `MockupRender`. It can fail `initialize` with `SECaptureUnavailableError`, and it counts `close` calls.\n- Rewrite `test_browser.py` (`TestMockupBrowser`) on the stand-in:\n  - one render per path, in order;\n  - an unavailable capture raises `SESpecMockupBrowserMissing`;\n  - `close` is safe after a failed `initialize`;\n  - a new browser has no render.\n  The Chromium render tests now belong to the driver's tests. Drop the `chromium` fixture from `conftest.py` if nothing else uses it.\n- Rewrite `factory/test_factory.py`: `MockupBrowserFactory(paths, driver, executable)` builds a `MockupBrowser` whose capture is the driver class, with `CaptureSettings(executable=...)`.\n- In `test_mockup.py`:\n  - Replace the import of the old factory.\n  - Every existing test keeps its assertions.\n  - Add a test in which `gui.capture.driver` names a driver no package registers, through a `Registry` given to `SpecMockups(registry=...)`. The command fails with `SECaptureDriverUnknownError` (exit code 2), names the key and the installed drivers, and writes no file.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.spec.mockup.browser.browser\n- class MockupBrowser(AsyncRunnable)\n  - TIMEOUT_S: ClassVar[int] = 30; MISSING_CAUSE: ClassVar[str]; MISSING_ACTION: ClassVar[str] (both unchanged)\n  - __init__(self, paths: Sequence[Path], capture: Capture, logger: Optional[Logger] = None) -> None. Attributes: paths: List[Path]; capture: Capture; renders: List[MockupRender] (empty until run ends); logger.\n  - async def initialize(self) -> None: await capture.initialize(). An SECaptureUnavailableError becomes SESpecMockupBrowserMissing(MISSING_CAUSE, MISSING_ACTION), raised from the error.\n  - async def run(self) -> None: appends await capture.inspect(path, TIMEOUT_S) to renders for every path, in order.\n  - async def close(self) -> None: await capture.close(), safe after a partial initialize and when called twice.\n  - It imports no playwright.\n\nModule hscaffold.module.spec.mockup.browser.factory.factory\n- class MockupBrowserFactory(RunnableFactory[MockupBrowser])\n  - __init__(self, paths: Sequence[Path], driver: Type[Capture], executable: Optional[str] = None, logger: Optional[Logger] = None) -> None\n  - def create(self) -> MockupBrowser: MockupBrowser(paths, CaptureFactory(driver, [], CaptureSettings(executable=executable)).create()).\n\nModule hscaffold.module.spec.mockup.mockup\n- class SpecMockups(SpecFlow) keeps every parameter, and adds the keyword parameter registry: Optional[Registry] = None just before logger, with the attribute registry (a default Registry() when None).\n- Before any file is written, it resolves the driver once: CaptureDriver(self.registry).resolve(CaptureDriver(self.registry).chosen(config.gui)). SECaptureDriverUnknownError and SECaptureDriverUnloadableError propagate (exit code 2), and nothing is written.\n- The browser check and the render use MockupBrowserFactory(paths, driver, self.browser_path).create().\n\nModules these use:\n- Capture of hscaffold.extension.adapter.capture.capture, with async inspect(path: Path, timeout_s: int = 30) -> MockupRender.\n- CaptureDriver of hscaffold.module.spec.capture.driver.driver, with chosen(gui) -> str and resolve(name) -> Type[Capture].\n- CaptureFactory(driver, requests, settings=None).create() -> Capture of hscaffold.module.spec.capture.factory.factory.\n- CaptureSettings of hscaffold.model.extension.adapter.capture.settings.settings.\n- Errors (SECaptureUnavailableError, SECaptureDriverUnknownError, SECaptureDriverUnloadableError) of hscaffold.model.extension.adapter.capture.exception.\n- SESpecMockupBrowserMissing of hscaffold.module.spec.mockup.exception, unchanged.",
    "done_when": "`uv run pytest tests/module/spec/mockup -n 2` collects and fails only on the interfaces that do not exist yet (the new capture packages, `MockupBrowser(paths, capture)` and `SpecMockups(registry=...)`).",
    "interface": "Module hscaffold.module.spec.mockup.browser.browser\n- class MockupBrowser(AsyncRunnable)\n  - TIMEOUT_S: ClassVar[int] = 30; MISSING_CAUSE: ClassVar[str]; MISSING_ACTION: ClassVar[str] (both unchanged)\n  - __init__(self, paths: Sequence[Path], capture: Capture, logger: Optional[Logger] = None) -> None. Attributes: paths: List[Path]; capture: Capture; renders: List[MockupRender] (empty until run ends); logger.\n  - async def initialize(self) -> None: await capture.initialize(). An SECaptureUnavailableError becomes SESpecMockupBrowserMissing(MISSING_CAUSE, MISSING_ACTION), raised from the error.\n  - async def run(self) -> None: appends await capture.inspect(path, TIMEOUT_S) to renders for every path, in order.\n  - async def close(self) -> None: await capture.close(), safe after a partial initialize and when called twice.\n  - It imports no playwright.\n\nModule hscaffold.module.spec.mockup.browser.factory.factory\n- class MockupBrowserFactory(RunnableFactory[MockupBrowser])\n  - __init__(self, paths: Sequence[Path], driver: Type[Capture], executable: Optional[str] = None, logger: Optional[Logger] = None) -> None\n  - def create(self) -> MockupBrowser: MockupBrowser(paths, CaptureFactory(driver, [], CaptureSettings(executable=executable)).create()).\n\nModule hscaffold.module.spec.mockup.mockup\n- class SpecMockups(SpecFlow) keeps every parameter, and adds the keyword parameter registry: Optional[Registry] = None just before logger, with the attribute registry (a default Registry() when None).\n- Before any file is written, it resolves the driver once: CaptureDriver(self.registry).resolve(CaptureDriver(self.registry).chosen(config.gui)). SECaptureDriverUnknownError and SECaptureDriverUnloadableError propagate (exit code 2), and nothing is written.\n- The browser check and the render use MockupBrowserFactory(paths, driver, self.browser_path).create().\n\nModules these use:\n- Capture of hscaffold.extension.adapter.capture.capture, with async inspect(path: Path, timeout_s: int = 30) -> MockupRender.\n- CaptureDriver of hscaffold.module.spec.capture.driver.driver, with chosen(gui) -> str and resolve(name) -> Type[Capture].\n- CaptureFactory(driver, requests, settings=None).create() -> Capture of hscaffold.module.spec.capture.factory.factory.\n- CaptureSettings of hscaffold.model.extension.adapter.capture.settings.settings.\n- Errors (SECaptureUnavailableError, SECaptureDriverUnknownError, SECaptureDriverUnloadableError) of hscaffold.model.extension.adapter.capture.exception.\n- SESpecMockupBrowserMissing of hscaffold.module.spec.mockup.exception, unchanged.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests: the screenshots through the registry, existing tests unchanged",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/screenshot/test_screenshot.py",
      "tests/command/spec/screenshot/test_command.py"
    ],
    "brief": "The screenshot flow `SpecScreenshots` now reaches its driver only through `CaptureDriver` and `CaptureFactory`, by the name in `gui.capture.driver`, which defaults to `playwright`.\n\nSpecifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 2, 3 and 6, [UC-F10-04](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n**Every existing test must pass unchanged.** Change only the import paths:\n\n- `SECaptureUnavailableError` and the other errors now come from `hscaffold.model.extension.adapter.capture.exception`.\n- In `tests/command/spec/screenshot/test_command.py`, `BrowserCapture` now comes from `hscaffold.extension.adapter.capture.playwright.playwright`. If that test only patches the class, patch it through the registry name `playwright` instead.\n\nAdd to `TestSpecScreenshots`:\n\n- With `gui.capture.driver` unset, the run uses the `playwright` driver.\n- When `gui.capture.driver` names a driver that no package registers (through `SpecScreenshots(registry=Registry(paths=[tmp]))`), the run fails with `SECaptureDriverUnknownError`. Its message names `gui.capture.driver`, the installed drivers and the package to install, and no screenshot or manifest is written.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.spec.screenshot.screenshot\n- class SpecScreenshots(SpecFlow), COMMAND \"hscaffold spec gui screenshots\". It keeps every parameter (roots, engine_version, folder, screen, device, theme, force, report_format, browser_path, console) and adds the keyword parameter registry: Optional[Registry] = None just before logger, with the attribute registry (a default Registry() when None).\n- Before any screenshot is taken or written, it resolves the driver once: CaptureDriver(self.registry).resolve(CaptureDriver(self.registry).chosen(config.gui)), which is \"playwright\" when unset. SECaptureDriverUnknownError and SECaptureDriverUnloadableError propagate (exit code 2), and nothing is written.\n- The capabilities, the availability check and the run build the capture with CaptureFactory(driver, requests, CaptureSettings(executable=self.browser_path, limit=os.cpu_count() or 1)).create().\n- The module imports no driver class and no playwright. The capture errors come from hscaffold.model.extension.adapter.capture.exception.\n\nModules it uses:\n- CaptureDriver(registry: Optional[Registry] = None) of hscaffold.module.spec.capture.driver.driver, with chosen(gui: Optional[GuiConfig]) -> str, resolve(name: str) -> Type[Capture], installed() -> List[str] and install_hint(name: str) -> str.\n- CaptureFactory(driver: Type[Capture], requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None).create() -> Capture of hscaffold.module.spec.capture.factory.factory.\n- CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) of hscaffold.model.extension.adapter.capture.settings.settings.\n- Registry of hscaffold.extension.registry.registry.\n- The registered first-party driver: BrowserCapture of hscaffold.extension.adapter.capture.playwright.playwright, name `playwright`.",
    "done_when": "`uv run pytest tests/module/spec/screenshot/test_screenshot.py tests/command/spec/screenshot/test_command.py -n 2` collects. Besides the import paths, the only failures come from the new tests and the missing modules.",
    "interface": "Module hscaffold.module.spec.screenshot.screenshot\n- class SpecScreenshots(SpecFlow), COMMAND \"hscaffold spec gui screenshots\". It keeps every parameter (roots, engine_version, folder, screen, device, theme, force, report_format, browser_path, console) and adds the keyword parameter registry: Optional[Registry] = None just before logger, with the attribute registry (a default Registry() when None).\n- Before any screenshot is taken or written, it resolves the driver once: CaptureDriver(self.registry).resolve(CaptureDriver(self.registry).chosen(config.gui)), which is \"playwright\" when unset. SECaptureDriverUnknownError and SECaptureDriverUnloadableError propagate (exit code 2), and nothing is written.\n- The capabilities, the availability check and the run build the capture with CaptureFactory(driver, requests, CaptureSettings(executable=self.browser_path, limit=os.cpu_count() or 1)).create().\n- The module imports no driver class and no playwright. The capture errors come from hscaffold.model.extension.adapter.capture.exception.\n\nModules it uses:\n- CaptureDriver(registry: Optional[Registry] = None) of hscaffold.module.spec.capture.driver.driver, with chosen(gui: Optional[GuiConfig]) -> str, resolve(name: str) -> Type[Capture], installed() -> List[str] and install_hint(name: str) -> str.\n- CaptureFactory(driver: Type[Capture], requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None).create() -> Capture of hscaffold.module.spec.capture.factory.factory.\n- CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) of hscaffold.model.extension.adapter.capture.settings.settings.\n- Registry of hscaffold.extension.registry.registry.\n- The registered first-party driver: BrowserCapture of hscaffold.extension.adapter.capture.playwright.playwright, name `playwright`.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests: a stand-in driver package reached by all three callers, the declaration and the layout",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/registry/capture/conftest.py",
      "tests/extension/registry/capture/stand_in_driver.py",
      "tests/extension/registry/capture/test_install.py",
      "tests/extension/registry/capture/test_declaration.py",
      "tests/extension/registry/capture/test_layout.py",
      "tests/extension/registry/capture/caller/test_screenshot.py",
      "tests/extension/registry/capture/caller/test_mockup.py",
      "tests/extension/registry/capture/caller/test_drive.py"
    ],
    "brief": "Write the end-to-end tests that [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md), Tests, places in `tests/extension/registry/`. `tests/extension/registry/` already holds five files, so everything goes in the new sub-folder `capture/` and its `caller/`. Other specifications: criteria 1, 3, 4, 7, 8 and 9, [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) and [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).\n\n- **`stand_in_driver.py`:** `StandInDriver(Capture)`. It writes a 1x1 PNG for each request, returns a fixed `MockupRender` from `inspect`, and records each call in a class-level list, so that a test can tell that it and no other driver ran.\n- **`conftest.py`:** a fixture that installs, with `tests/extension/registry/throw_away_package.py`, a package registering `stand-in = \"tests.extension.registry.capture.stand_in_driver:StandInDriver\"` under `hscaffold.captures`, and gives a `Registry(paths=[that folder, *sys.path])`. A second fixture writes a harness.yaml whose `gui` declares one web interface and sets `gui.capture.driver: stand-in`.\n- **`caller/test_screenshot.py`, `caller/test_mockup.py`, `caller/test_drive.py`:** one class each. `SpecScreenshots(registry=...)`, `SpecMockups(registry=...)` (its render step) and `ScreenDrive(..., registry=...)` all reach `StandInDriver` and no other driver.\n- **`test_install.py`:** a driver package installed beside the engine (the throw-away distribution on the searched path, as pip, uv or pipx would install it) is found by the next `Registry()` with no other registration step.\n- **`test_declaration.py`:**\n  - `RegistryKind.CAPTURE` is among `Registry().kinds()` with the group `hscaffold.captures`.\n  - `pyproject.toml` (read with `tomllib`) declares `playwright = \"hscaffold.extension.adapter.capture.playwright.playwright:BrowserCapture\"` under `[project.entry-points.\"hscaffold.captures\"]`.\n  - `playwright` is absent from `[project].dependencies` and present in `[project.optional-dependencies].gui`.\n- **`test_layout.py`:**\n  - No Python file of `src/hscaffold/` outside `src/hscaffold/extension/adapter/capture/playwright/` imports `playwright`.\n  - No such file names `BrowserCapture` or `ApplicationBrowserCapture`.\n  - Name every offending file.\n\nInterface (the tests and the code meet on it): Declaration in pyproject.toml:\n- [project].dependencies no longer lists playwright.\n- [project.optional-dependencies] gui = [\"playwright>=1.40\"].\n- [project.entry-points.\"hscaffold.captures\"] playwright = \"hscaffold.extension.adapter.capture.playwright.playwright:BrowserCapture\".\n- The dependency groups dev and freeze each add \"playwright>=1.40\", so that CI and the frozen binary keep the driver.\n\nThe kind: RegistryKind.CAPTURE = \"capture\" of hscaffold.model.extension.registry.enums, group \"hscaffold.captures\". Registry().kinds() of hscaffold.extension.registry.registry lists it.\n\nThe interface a driver subclasses: Capture of hscaffold.extension.adapter.capture.capture\n- INTERFACE_VERSION: ClassVar[str] = \"1\"\n- __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None\n- def capabilities(self) -> CaptureCapabilities\n- async initialize() -> None\n- async capture(request: CaptureRequest) -> CaptureResult\n- async inspect(path: Path, timeout_s: int = 30) -> MockupRender\n- async close() -> None\n- async run() -> None; outcomes: List[Union[CaptureResult, SECaptureError]]\n\nThe callers, each with a keyword parameter registry: Optional[Registry] = None just before logger, each resolving the driver through CaptureDriver(registry).chosen(config.gui) and resolve(), and building it with CaptureFactory:\n- SpecScreenshots of hscaffold.module.spec.screenshot.screenshot.\n- SpecMockups of hscaffold.module.spec.mockup.mockup.\n- ScreenDrive(gui, interface, base_url, output, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, registry: Optional[Registry] = None, logger: Optional[Logger] = None) of hscaffold.module.adoption.screen.drive.drive. When capture is None it builds the driver named by gui.capture.driver with CaptureSettings(base_url=base_url).\n\nCaptureDriver of hscaffold.module.spec.capture.driver.driver (KEY \"gui.capture.driver\", DEFAULT \"playwright\", EXTRA \"harness-scaffold[gui]\"). CaptureFactory of hscaffold.module.spec.capture.factory.factory.\n\nLayout: only src/hscaffold/extension/adapter/capture/playwright/ imports playwright or names BrowserCapture or ApplicationBrowserCapture.",
    "done_when": "`uv run pytest tests/extension/registry/capture -n 2` collects and fails only on interfaces that do not exist yet. `tests/extension/registry/` itself gains no file.",
    "interface": "Declaration in pyproject.toml:\n- [project].dependencies no longer lists playwright.\n- [project.optional-dependencies] gui = [\"playwright>=1.40\"].\n- [project.entry-points.\"hscaffold.captures\"] playwright = \"hscaffold.extension.adapter.capture.playwright.playwright:BrowserCapture\".\n- The dependency groups dev and freeze each add \"playwright>=1.40\", so that CI and the frozen binary keep the driver.\n\nThe kind: RegistryKind.CAPTURE = \"capture\" of hscaffold.model.extension.registry.enums, group \"hscaffold.captures\". Registry().kinds() of hscaffold.extension.registry.registry lists it.\n\nThe interface a driver subclasses: Capture of hscaffold.extension.adapter.capture.capture\n- INTERFACE_VERSION: ClassVar[str] = \"1\"\n- __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None\n- def capabilities(self) -> CaptureCapabilities\n- async initialize() -> None\n- async capture(request: CaptureRequest) -> CaptureResult\n- async inspect(path: Path, timeout_s: int = 30) -> MockupRender\n- async close() -> None\n- async run() -> None; outcomes: List[Union[CaptureResult, SECaptureError]]\n\nThe callers, each with a keyword parameter registry: Optional[Registry] = None just before logger, each resolving the driver through CaptureDriver(registry).chosen(config.gui) and resolve(), and building it with CaptureFactory:\n- SpecScreenshots of hscaffold.module.spec.screenshot.screenshot.\n- SpecMockups of hscaffold.module.spec.mockup.mockup.\n- ScreenDrive(gui, interface, base_url, output, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, registry: Optional[Registry] = None, logger: Optional[Logger] = None) of hscaffold.module.adoption.screen.drive.drive. When capture is None it builds the driver named by gui.capture.driver with CaptureSettings(base_url=base_url).\n\nCaptureDriver of hscaffold.module.spec.capture.driver.driver (KEY \"gui.capture.driver\", DEFAULT \"playwright\", EXTRA \"harness-scaffold[gui]\"). CaptureFactory of hscaffold.module.spec.capture.factory.factory.\n\nLayout: only src/hscaffold/extension/adapter/capture/playwright/ imports playwright or names BrowserCapture or ApplicationBrowserCapture.",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests: adoption's screen drive and application capture through the registry",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/screen/drive/test_drive.py",
      "tests/module/adoption/screen/stand_in_capture.py",
      "tests/module/adoption/screen/step/helpers.py",
      "tests/module/adoption/screen/step/test_cleanup.py",
      "tests/module/adoption/capture/run/stand_in_capture.py",
      "tests/module/adoption/capture/run/stand_in_factory.py",
      "tests/module/adoption/capture/run/run/helpers.py",
      "tests/module/adoption/capture/run/run/test_cleanup.py",
      "tests/module/adoption/capture/run/run/test_outcome.py",
      "tests/module/adoption/capture/run/run/test_refusal.py",
      "tests/module/adoption/capture/run/factory/test_factory.py"
    ],
    "brief": "Adoption's screen drive (`ScreenDrive`) and application capture (`ApplicationCaptureRun`) stop naming a browser class. They reach the driver named by `gui.capture.driver` through `CaptureDriver` and `CaptureFactory`.\n\nSpecifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 2, 3 and 6, [UC-F10-07](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- Update every listed file to the new import paths:\n  - `Capture` comes from `hscaffold.extension.adapter.capture.capture`;\n  - the errors come from `hscaffold.model.extension.adapter.capture.exception`;\n  - the stand-ins use the new constructor `(requests, settings=None, screen=None, logger=None)`.\n- Every existing assertion stays.\n- In `test_drive.py`, add two tests:\n  - with no `capture` callable, `ScreenDrive(..., registry=Registry(paths=[tmp]))` builds the driver that `gui.capture.driver` names, from a throw-away package made with `tests/extension/registry/throw_away_package.py`, with `CaptureSettings(base_url=...)`;\n  - an unknown name raises `SECaptureDriverUnknownError` before any capture.\n- In `run/factory/test_factory.py`, add: `ApplicationCaptureRunFactory(..., driver=StandIn)` passes the driver on, and with no `factory` the run builds the capture with `CaptureFactory(driver, requests, CaptureSettings(executable=..., base_url=...))`.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.drive.drive\n- class ScreenDrive: __init__(self, gui: GuiConfig, interface: InterfaceConfig, base_url: str, output: Path, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None. The new attribute registry is a default Registry() when None.\n- When capture is None, _capture builds CaptureFactory(CaptureDriver(self.registry).resolve(CaptureDriver(self.registry).chosen(self.gui)), requests, CaptureSettings(base_url=self.base_url)).create(). SECaptureDriverUnknownError and SECaptureDriverUnloadableError propagate before any capture.\n- requests(screens) and drive(screens, account) are unchanged.\n\nModule hscaffold.module.adoption.capture.run.run\n- class ApplicationCaptureRun(AsyncRunnable): __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, factory: Optional[RunnableFactory[Capture]] = None, driver: Optional[Type[Capture]] = None, logger: Optional[Logger] = None) -> None.\n- When factory is None, the capture is CaptureFactory(driver, requests, CaptureSettings(executable=executable, base_url=base_url)).create(). When driver is None it is CaptureDriver().resolve(CaptureDriver.DEFAULT).\n\nModule hscaffold.module.adoption.capture.run.factory.factory\n- class ApplicationCaptureRunFactory(RunnableFactory[ApplicationCaptureRun]) takes the same new parameter driver: Optional[Type[Capture]] = None just before logger, and passes it on.\n\nModule hscaffold.module.adoption.capture.step.step: passes driver=CaptureDriver().resolve(CaptureDriver().chosen(gui)) to ApplicationCaptureRunFactory, where gui is the gui section of the loaded harness.yaml.\n\nModule hscaffold.module.adoption.screen.step.step: passes its registry to ScreenDrive(registry=self.registry).\n\nRemoved: hscaffold.module.adoption.capture.browser (ApplicationBrowserCapture and its factory).\n\nModules these use:\n- Capture of hscaffold.extension.adapter.capture.capture: __init__(requests, settings=None, screen=None, logger=None), capabilities(), async capture(request), async inspect(path, timeout_s=30), outcomes.\n- Errors of hscaffold.model.extension.adapter.capture.exception.\n- CaptureSettings of hscaffold.model.extension.adapter.capture.settings.settings.\n- CaptureDriver(registry=None) of hscaffold.module.spec.capture.driver.driver, with chosen, resolve and DEFAULT.\n- CaptureFactory(driver, requests, settings=None).create() of hscaffold.module.spec.capture.factory.factory.",
    "done_when": "`uv run pytest tests/module/adoption/screen tests/module/adoption/capture/run -n 2` collects and fails only on the interfaces that do not exist yet.",
    "interface": "Module hscaffold.module.adoption.screen.drive.drive\n- class ScreenDrive: __init__(self, gui: GuiConfig, interface: InterfaceConfig, base_url: str, output: Path, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None. The new attribute registry is a default Registry() when None.\n- When capture is None, _capture builds CaptureFactory(CaptureDriver(self.registry).resolve(CaptureDriver(self.registry).chosen(self.gui)), requests, CaptureSettings(base_url=self.base_url)).create(). SECaptureDriverUnknownError and SECaptureDriverUnloadableError propagate before any capture.\n- requests(screens) and drive(screens, account) are unchanged.\n\nModule hscaffold.module.adoption.capture.run.run\n- class ApplicationCaptureRun(AsyncRunnable): __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, factory: Optional[RunnableFactory[Capture]] = None, driver: Optional[Type[Capture]] = None, logger: Optional[Logger] = None) -> None.\n- When factory is None, the capture is CaptureFactory(driver, requests, CaptureSettings(executable=executable, base_url=base_url)).create(). When driver is None it is CaptureDriver().resolve(CaptureDriver.DEFAULT).\n\nModule hscaffold.module.adoption.capture.run.factory.factory\n- class ApplicationCaptureRunFactory(RunnableFactory[ApplicationCaptureRun]) takes the same new parameter driver: Optional[Type[Capture]] = None just before logger, and passes it on.\n\nModule hscaffold.module.adoption.capture.step.step: passes driver=CaptureDriver().resolve(CaptureDriver().chosen(gui)) to ApplicationCaptureRunFactory, where gui is the gui section of the loaded harness.yaml.\n\nModule hscaffold.module.adoption.screen.step.step: passes its registry to ScreenDrive(registry=self.registry).\n\nRemoved: hscaffold.module.adoption.capture.browser (ApplicationBrowserCapture and its factory).\n\nModules these use:\n- Capture of hscaffold.extension.adapter.capture.capture: __init__(requests, settings=None, screen=None, logger=None), capabilities(), async capture(request), async inspect(path, timeout_s=30), outcomes.\n- Errors of hscaffold.model.extension.adapter.capture.exception.\n- CaptureSettings of hscaffold.model.extension.adapter.capture.settings.settings.\n- CaptureDriver(registry=None) of hscaffold.module.spec.capture.driver.driver, with chosen, resolve and DEFAULT.\n- CaptureFactory(driver, requests, settings=None).create() of hscaffold.module.spec.capture.factory.factory.",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Tests: the Capture section of hscaffold doctor",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/doctor/capture/test_capture.py",
      "tests/model/module/lifecycle/doctor/check/test_enums.py",
      "tests/module/lifecycle/doctor/capture/stand_in_capture.py",
      "tests/module/lifecycle/doctor/test_report.py"
    ],
    "brief": "`hscaffold doctor` gains a Capture section. It is shown only for a project that declares a graphical interface.\n\nSpecifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 5 and 7, [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project with no graphical interface keeps today's report.\n\n- In `tests/model/module/lifecycle/doctor/check/test_enums.py`, add `CheckSection.CAPTURE` with the value `capture`.\n- In `tests/module/lifecycle/doctor/capture/test_capture.py`, write `TestCaptureCheck`. Build `CaptureDriver(Registry(paths=[tmp]))` over throw-away packages (`tests/extension/registry/throw_away_package.py`) that register:\n  - a stand-in `Capture` whose capabilities list only the web kind and the browser engine;\n  - an unimportable driver.\n  The tests:\n  - Each installed driver gets one line with its name as subject. A good driver is `ok` and shows its interface version and package; an unloadable one is `fail` with a fix naming its package.\n  - A chosen `gui.capture.driver` that no package registers gives a `fail` line on `gui.capture.driver` that names the installed drivers and the package to install.\n  - When the chosen `playwright` cannot be imported, the line's fix names `harness-scaffold[gui]`.\n  - A declared desktop interface on a native engine that the chosen driver's capabilities do not fit gives a `warn` line, with the interface name as subject, that names its kind and engine.\n- If `tests/module/lifecycle/doctor/` has a test of the whole report, do not change it: a project with no graphical interface gets no Capture section.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.lifecycle.doctor.check.enums\n- CheckSection gains CAPTURE = \"capture\" (members in name order).\n\nModule hscaffold.module.lifecycle.doctor.section.section\n- class DoctorSection(ABC): @abstractmethod def checks(self) -> List[DoctorCheck]. It is the shared base of the doctor's sections. TeamCheck of hscaffold.module.lifecycle.doctor.team.team now subclasses it, with no other change.\n\nModule hscaffold.module.lifecycle.doctor.capture.capture\n- class CaptureCheck(DoctorSection)\n  - __init__(self, gui: GuiConfig, driver: Optional[CaptureDriver] = None, logger: Optional[Logger] = None) -> None. Attributes: gui; driver (CaptureDriver() when None); logger.\n  - def checks(self) -> List[DoctorCheck]. Every line has section=CheckSection.CAPTURE.\n    1. One line per name of driver.installed(), with the name as subject. It is OK when driver.describe(name) succeeds, with detail f\"interface {entry.interface_version}, package {entry.package} {entry.package_version}, contract passed\". Otherwise it is FAIL, with detail f\"contract not passed: {error.cause}\" and fix f\"Install {driver.install_hint(name)}.\".\n    2. When driver.chosen(gui) is not installed or cannot be resolved: one FAIL line with subject \"gui.capture.driver\". The detail names the chosen name and the installed drivers (or none). The fix is f\"Install {driver.install_hint(chosen)}, or set gui.capture.driver to an installed driver.\".\n    3. When the chosen driver resolves: for each interface of gui.interfaces whose kind and engine (the interface's engine; BROWSER for a web or mobile one with none; none for a desktop one with none) do not fit CaptureFactory(cls, []).create().capabilities().fits(kind, engine, CaptureOrigin.MOCK_UP), one WARN line with the interface name as subject and detail f\"{chosen} cannot capture the {kind} interface on {engine or 'no engine'}\".\n  - It writes nothing and never raises.\n\nModule hscaffold.module.lifecycle.doctor.doctor\n- Doctor adds the keyword parameter capture: Optional[CaptureDriver] = None just before logger.\n- SECTION_TITLES[CheckSection.CAPTURE] = \"Capture\".\n- diagnose() adds CaptureCheck(config.gui, self.capture).checks() only when config.gui is not None and config.gui.is_declared.\n\nModules these use:\n- CaptureDriver of hscaffold.module.spec.capture.driver.driver: KEY, DEFAULT, EXTRA = \"harness-scaffold[gui]\", chosen(gui) -> str, installed() -> List[str], install_hint(name) -> str, resolve(name) -> Type[Capture], describe(name) -> RegistryEntry, problem(name) -> Optional[str].\n- CaptureFactory of hscaffold.module.spec.capture.factory.factory.\n- DoctorCheck(section, status, subject, detail, fix=None) of hscaffold.model.module.lifecycle.doctor.check.check.\n- CheckStatus (OK, WARN, FAIL, INFO).",
    "done_when": "`uv run pytest tests/module/lifecycle/doctor/capture tests/model/module/lifecycle/doctor/check/test_enums.py -n 2` collects and fails only on the missing `CheckSection.CAPTURE`, `CaptureCheck` and capture packages.",
    "interface": "Module hscaffold.model.module.lifecycle.doctor.check.enums\n- CheckSection gains CAPTURE = \"capture\" (members in name order).\n\nModule hscaffold.module.lifecycle.doctor.section.section\n- class DoctorSection(ABC): @abstractmethod def checks(self) -> List[DoctorCheck]. It is the shared base of the doctor's sections. TeamCheck of hscaffold.module.lifecycle.doctor.team.team now subclasses it, with no other change.\n\nModule hscaffold.module.lifecycle.doctor.capture.capture\n- class CaptureCheck(DoctorSection)\n  - __init__(self, gui: GuiConfig, driver: Optional[CaptureDriver] = None, logger: Optional[Logger] = None) -> None. Attributes: gui; driver (CaptureDriver() when None); logger.\n  - def checks(self) -> List[DoctorCheck]. Every line has section=CheckSection.CAPTURE.\n    1. One line per name of driver.installed(), with the name as subject. It is OK when driver.describe(name) succeeds, with detail f\"interface {entry.interface_version}, package {entry.package} {entry.package_version}, contract passed\". Otherwise it is FAIL, with detail f\"contract not passed: {error.cause}\" and fix f\"Install {driver.install_hint(name)}.\".\n    2. When driver.chosen(gui) is not installed or cannot be resolved: one FAIL line with subject \"gui.capture.driver\". The detail names the chosen name and the installed drivers (or none). The fix is f\"Install {driver.install_hint(chosen)}, or set gui.capture.driver to an installed driver.\".\n    3. When the chosen driver resolves: for each interface of gui.interfaces whose kind and engine (the interface's engine; BROWSER for a web or mobile one with none; none for a desktop one with none) do not fit CaptureFactory(cls, []).create().capabilities().fits(kind, engine, CaptureOrigin.MOCK_UP), one WARN line with the interface name as subject and detail f\"{chosen} cannot capture the {kind} interface on {engine or 'no engine'}\".\n  - It writes nothing and never raises.\n\nModule hscaffold.module.lifecycle.doctor.doctor\n- Doctor adds the keyword parameter capture: Optional[CaptureDriver] = None just before logger.\n- SECTION_TITLES[CheckSection.CAPTURE] = \"Capture\".\n- diagnose() adds CaptureCheck(config.gui, self.capture).checks() only when config.gui is not None and config.gui.is_declared.\n\nModules these use:\n- CaptureDriver of hscaffold.module.spec.capture.driver.driver: KEY, DEFAULT, EXTRA = \"harness-scaffold[gui]\", chosen(gui) -> str, installed() -> List[str], install_hint(name) -> str, resolve(name) -> Type[Capture], describe(name) -> RegistryEntry, problem(name) -> Optional[str].\n- CaptureFactory of hscaffold.module.spec.capture.factory.factory.\n- DoctorCheck(section, status, subject, detail, fix=None) of hscaffold.model.module.lifecycle.doctor.check.check.\n- CheckStatus (OK, WARN, FAIL, INFO).",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "Tests: the wizard says which extra to install for the capture",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/setup/wizard/test_welcome.py"
    ],
    "brief": "The setup wizard tells the person which extra to install when the capture driver cannot be loaded.\n\nSpecifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criterion 7 and [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): Playwright is an optional extra. Under [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), the welcome screen is unchanged when the driver loads.\n\nIn `tests/module/setup/wizard/test_welcome.py`, add tests to its existing class:\n\n- Give `SetupWizard(registry=Registry(paths=[tmp]))` a registry where `playwright` is either not registered or registered by a throw-away package (`tests/extension/registry/throw_away_package.py`) whose target does not import. The welcome screen then writes, after the folder check, one warning line that starts with `warn capture:` and contains `harness-scaffold[gui]`. The setup goes on.\n- With a registry where `playwright` resolves to a stand-in `Capture`, no `capture` line is written.\n\nKeep every existing test unchanged.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.setup.wizard.wizard\n- class SetupWizard keeps its constructor.\n- _welcome(), after show_folder and before wait, computes problem = CaptureDriver(self.registry).problem(CaptureDriver.DEFAULT).\n  - When problem is not None, it writes one line: self.console.line(LineKind.WARNING, f\"warn capture: {problem} Needed only for a project with a graphical interface.\").\n  - When problem is None, it writes nothing.\n- It never raises for the capture and never fails the setup.\n\nCaptureDriver of hscaffold.module.spec.capture.driver.driver:\n- KEY \"gui.capture.driver\", DEFAULT \"playwright\", EXTRA \"harness-scaffold[gui]\".\n- __init__(registry: Optional[Registry] = None, logger: Optional[Logger] = None).\n- problem(name: str) -> Optional[str]: None when resolve(name) succeeds, else f\"{error.cause} {error.action}\" of the SECaptureDriverUnknownError or SECaptureDriverUnloadableError raised, a text that holds install_hint(name), which is \"harness-scaffold[gui]\" for \"playwright\". It never raises.",
    "done_when": "`uv run pytest tests/module/setup/wizard/test_welcome.py -n 2` collects. The new tests fail only because the wizard does not write the line yet, or because the capture packages do not exist.",
    "interface": "Module hscaffold.module.setup.wizard.wizard\n- class SetupWizard keeps its constructor.\n- _welcome(), after show_folder and before wait, computes problem = CaptureDriver(self.registry).problem(CaptureDriver.DEFAULT).\n  - When problem is not None, it writes one line: self.console.line(LineKind.WARNING, f\"warn capture: {problem} Needed only for a project with a graphical interface.\").\n  - When problem is None, it writes nothing.\n- It never raises for the capture and never fails the setup.\n\nCaptureDriver of hscaffold.module.spec.capture.driver.driver:\n- KEY \"gui.capture.driver\", DEFAULT \"playwright\", EXTRA \"harness-scaffold[gui]\".\n- __init__(registry: Optional[Registry] = None, logger: Optional[Logger] = None).\n- problem(name: str) -> Optional[str]: None when resolve(name) succeeds, else f\"{error.cause} {error.action}\" of the SECaptureDriverUnknownError or SECaptureDriverUnloadableError raised, a text that holds install_hint(name), which is \"harness-scaffold[gui]\" for \"playwright\". It never raises.",
    "wave": 1
  },
  {
    "id": "K28",
    "title": "Tests: the CI check tools as an enum of the model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/adoption/pipeline/check/test_enums.py"
    ],
    "brief": "Write `tests/model/module/adoption/pipeline/check/test_enums.py`, one `TestEnums` class, in the shape of `tests/model/module/adoption/linter/file/test_enums.py`: the pinned values in order, a member built from its value, an unknown value refused, and kebab-case values.\n\nWhy: `tests/module/adoption/scan/test_neutrality.py` refuses any literal in `src/hscaffold/module/adoption/` that is the registered name of a pack or an adapter, and `playwright`, a CI check tool word of `pipeline/check/check.py`, is now also a capture driver's name. The tool words move to an enum of the model layer, outside the scanned folder, as AGENT.md's Data and enums section wants a string that selects behaviour to be a `StrEnum`.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.adoption.pipeline.check.enums\n- @unique class CheckTool(StrEnum): the CI check tools adoption recognises in a shell command, its members sorted by name, each value its name in lower case: BLACK = \"black\", ESLINT = \"eslint\", FLAKE8 = \"flake8\", ISORT = \"isort\", JEST = \"jest\", MYPY = \"mypy\", PLAYWRIGHT = \"playwright\", PRETTIER = \"prettier\", PYLINT = \"pylint\", PYTEST = \"pytest\", REUSE = \"reuse\", RUFF = \"ruff\", TSC = \"tsc\", VITEST = \"vitest\". Its docstring lists every member under Attributes:.\nModule hscaffold.module.adoption.pipeline.check.check\n- class CheckCommand: TOOLS (ClassVar[Dict[str, str]]) = {tool.value: tool.value for tool in CheckTool}; nothing else changes.",
    "done_when": "`uv run pytest tests/model/module/adoption/pipeline/check -n 2` collects and fails only because the enum does not exist yet.",
    "interface": "Module hscaffold.model.module.adoption.pipeline.check.enums\n- @unique class CheckTool(StrEnum): the CI check tools adoption recognises in a shell command, its members sorted by name, each value its name in lower case: BLACK = \"black\", ESLINT = \"eslint\", FLAKE8 = \"flake8\", ISORT = \"isort\", JEST = \"jest\", MYPY = \"mypy\", PLAYWRIGHT = \"playwright\", PRETTIER = \"prettier\", PYLINT = \"pylint\", PYTEST = \"pytest\", REUSE = \"reuse\", RUFF = \"ruff\", TSC = \"tsc\", VITEST = \"vitest\". Its docstring lists every member under Attributes:.\nModule hscaffold.module.adoption.pipeline.check.check\n- class CheckCommand: TOOLS (ClassVar[Dict[str, str]]) = {tool.value: tool.value for tool in CheckTool}; nothing else changes.",
    "wave": 1
  },
  {
    "id": "K13",
    "title": "Implement the capture registry kind and gui.capture.driver",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/extension/registry/enums.py",
      "src/hscaffold/model/core/config/interface/capture/config.py",
      "src/hscaffold/model/core/config/interface/capture/exception/capture_config_exceptions.py",
      "src/hscaffold/model/core/config/interface/capture/exception/__init__.py",
      "tests/extension/registry/test_registry.py"
    ],
    "brief": "Make `capture` a registry kind and add the key `gui.capture.driver`.\n\nSpecifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 1 and 2, [I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md), [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- Add `CAPTURE = \"capture\"` to `RegistryKind` and list it in the docstring's Attributes. Its group comes out as `hscaffold.captures` by the existing rule.\n- `Registry` needs no change: `kinds()` and `_read()` iterate `RegistryKind`.\n- Add `driver` to `CaptureConfig`, with its validator and the exception `SECaptureConfigInvalidDriver`, exported in the sorted `__all__`. The default is written in the field, like the other `gui.capture` keys; no YAML file changes.\n- Follow AGENT.md: Pydantic models, Exceptions, Messages. The model layer never logs.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.extension.registry.enums\n- class RegistryKind(StrEnum), @unique, members LANGUAGE_PACK = \"language-pack\", GIT_HOST = \"git-host\", PM_TOOL = \"pm-tool\", AI_TOOL = \"ai-tool\", and the new CAPTURE = \"capture\". The property group -> str is unchanged: \"hscaffold.\" + value with '-' turned to '_' + \"s\", so RegistryKind.CAPTURE.group == \"hscaffold.captures\". Its docstring Attributes list CAPTURE.\n\nModule hscaffold.model.core.config.interface.capture.config\n- class CaptureConfig(HarnessSection), SECTION = \"gui.capture\". The fields clock, locale, timezone and timeout_s are unchanged. It adds:\n  - DEFAULT_DRIVER: ClassVar[str] = \"playwright\"\n  - DRIVER_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9][A-Za-z0-9._-]*$\"\n  - driver: str = Field(default=\"playwright\", description=\"The name of the capture driver, an entry point of the group hscaffold.captures.\"). The YAML key is `driver`.\n  - @field_validator(\"driver\", mode=\"before\") def validate_driver(cls, value: JsonValue) -> JsonValue:\n    - None becomes \"playwright\".\n    - A str is stripped and kept when it matches DRIVER_PATTERN.\n    - Anything else (an empty string, a bool, a number, a pattern miss) raises SECaptureConfigInvalidDriver(\"Invalid gui.capture.driver: {value!r}.\", \"Give the name of an installed capture driver, such as playwright.\").\n\nPackage hscaffold.model.core.config.interface.capture.exception (its __init__.py re-exports every exception in a sorted __all__)\n- class SECaptureConfigInvalidDriver(<the base SEInvalidCaptureConfigException of capture_config_exceptions.py>), in capture_config_exceptions.py, placed in name order after the base.",
    "done_when": "`uv run pytest tests/model/extension/registry tests/model/core/config/interface/capture tests/extension/registry -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.model.extension.registry.enums\n- class RegistryKind(StrEnum), @unique, members LANGUAGE_PACK = \"language-pack\", GIT_HOST = \"git-host\", PM_TOOL = \"pm-tool\", AI_TOOL = \"ai-tool\", and the new CAPTURE = \"capture\". The property group -> str is unchanged: \"hscaffold.\" + value with '-' turned to '_' + \"s\", so RegistryKind.CAPTURE.group == \"hscaffold.captures\". Its docstring Attributes list CAPTURE.\n\nModule hscaffold.model.core.config.interface.capture.config\n- class CaptureConfig(HarnessSection), SECTION = \"gui.capture\". The fields clock, locale, timezone and timeout_s are unchanged. It adds:\n  - DEFAULT_DRIVER: ClassVar[str] = \"playwright\"\n  - DRIVER_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9][A-Za-z0-9._-]*$\"\n  - driver: str = Field(default=\"playwright\", description=\"The name of the capture driver, an entry point of the group hscaffold.captures.\"). The YAML key is `driver`.\n  - @field_validator(\"driver\", mode=\"before\") def validate_driver(cls, value: JsonValue) -> JsonValue:\n    - None becomes \"playwright\".\n    - A str is stripped and kept when it matches DRIVER_PATTERN.\n    - Anything else (an empty string, a bool, a number, a pattern miss) raises SECaptureConfigInvalidDriver(\"Invalid gui.capture.driver: {value!r}.\", \"Give the name of an installed capture driver, such as playwright.\").\n\nPackage hscaffold.model.core.config.interface.capture.exception (its __init__.py re-exports every exception in a sorted __all__)\n- class SECaptureConfigInvalidDriver(<the base SEInvalidCaptureConfigException of capture_config_exceptions.py>), in capture_config_exceptions.py, placed in name order after the base.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "Implement the capture error family and CaptureSettings in the model layer",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/extension/adapter/capture/__init__.py",
      "src/hscaffold/model/extension/adapter/capture/exception/__init__.py",
      "src/hscaffold/model/extension/adapter/capture/exception/capture_errors.py",
      "src/hscaffold/model/extension/adapter/capture/settings/__init__.py",
      "src/hscaffold/model/extension/adapter/capture/settings/settings.py",
      "src/hscaffold/model/extension/adapter/capture/settings/exception/__init__.py",
      "src/hscaffold/model/extension/adapter/capture/settings/exception/capture_settings_exceptions.py"
    ],
    "brief": "Create the capture error family and `CaptureSettings` in the model layer. This is where the adapters' families already sit (`hscaffold.model.extension.adapter.git.exception`), so that the extension-layer interface and its drivers can import them.\n\nSpecifications: [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) (Errors, with the exit codes, and Operations: the capture settings) and [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 6 and 8.\n\n- Copy the seven existing classes and their docstrings from `src/hscaffold/module/spec/capture/exception/capture_errors.py`. Rebase `SECaptureError` on `SEError` of `hscaffold.core.exception`, and add the two driver errors.\n- Do not delete the old module package: the task that rewrites `module/spec/capture` does.\n- The model may import only `hscaffold.model` and `hscaffold.core.exception`, and never logs.\n- Follow AGENT.md: Exceptions, Pydantic models (every field with a `Field(description=...)` and its own `validate_<field>`, `extra=\"forbid\"`, `frozen=True`, bools rejected), Docstrings and Messages.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.extension.adapter.capture.exception\n- exception/__init__.py re-exports every class below in a sorted __all__.\n- exception/capture_errors.py holds one family: the base first, then the others sorted by name.\n- Each class takes (cause: str, action: str), like every SEException.\n- ExitCode is hscaffold.core.exception.enums.ExitCode.\n\nThe classes:\n- class SECaptureError(SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE. SEError is the root of hscaffold.core.exception (base_exceptions.py).\n- class SECaptureDriverUnknownError(SECaptureError): EXIT_CODE = ExitCode.USAGE. No installed package registers the name of gui.capture.driver.\n- class SECaptureDriverUnloadableError(SECaptureError): EXIT_CODE = ExitCode.USAGE. The name is registered, but its class cannot be imported or fails the capture contract.\n- class SECaptureRefusedError(SECaptureError): EXIT_CODE = ExitCode.USAGE\n- class SECaptureStateNotReachedError(SECaptureError): EXIT_CODE = ExitCode.FAILURE\n- class SECaptureTargetUnreachableError(SECaptureError): EXIT_CODE = ExitCode.FAILURE\n- class SECaptureTimeoutError(SECaptureError): EXIT_CODE = ExitCode.FAILURE\n- class SECaptureUnavailableError(SECaptureError): EXIT_CODE = ExitCode.USAGE\n- class SECaptureUnsupportedInterfaceError(SECaptureError): EXIT_CODE = ExitCode.FAILURE\n\nThe old package hscaffold.module.spec.capture.exception is removed, and nothing re-exports it.\n\nModule hscaffold.model.extension.adapter.capture.settings.settings\n- class CaptureSettings(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  - LIMIT_MIN: ClassVar[int] = 1\n  - executable: Optional[str] = Field(default=None, description=\"The browser or engine executable, the driver's own when None.\")\n  - base_url: Optional[str] = Field(default=None, description=\"The address of a running application, whose scheme, host and port alone are reached.\")\n  - limit: int = Field(default=1, description=\"The most captures that run at once.\")\n  - @field_validator(\"executable\", mode=\"before\") def validate_executable(cls, value: JsonValue) -> JsonValue: None stays None. A str is stripped. An empty string or a non-str raises SECaptureSettingsInvalidExecutable.\n  - @field_validator(\"base_url\", mode=\"before\") def validate_base_url(cls, value: JsonValue) -> JsonValue: None stays None. A stripped str whose scheme is http or https and that has a host is kept. Anything else raises SECaptureSettingsInvalidBaseUrl.\n  - @field_validator(\"limit\", mode=\"before\") def validate_limit(cls, value: JsonValue) -> JsonValue: None becomes 1. A bool, a non-int, or an int below LIMIT_MIN raises SECaptureSettingsInvalidLimit.\n  - Each message reads \"Invalid <field>: {value!r}.\" then \"Must be ...\".\n\nPackage hscaffold.model.extension.adapter.capture.settings.exception\n- File capture_settings_exceptions.py, re-exported in a sorted __all__.\n- class SEInvalidCaptureSettingsException(SEInvalidModelException)\n- class SECaptureSettingsInvalidBaseUrl(SEInvalidCaptureSettingsException)\n- class SECaptureSettingsInvalidExecutable(SEInvalidCaptureSettingsException)\n- class SECaptureSettingsInvalidLimit(SEInvalidCaptureSettingsException)",
    "done_when": "`uv run pytest tests/model/extension/adapter/capture -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Package hscaffold.model.extension.adapter.capture.exception\n- exception/__init__.py re-exports every class below in a sorted __all__.\n- exception/capture_errors.py holds one family: the base first, then the others sorted by name.\n- Each class takes (cause: str, action: str), like every SEException.\n- ExitCode is hscaffold.core.exception.enums.ExitCode.\n\nThe classes:\n- class SECaptureError(SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE. SEError is the root of hscaffold.core.exception (base_exceptions.py).\n- class SECaptureDriverUnknownError(SECaptureError): EXIT_CODE = ExitCode.USAGE. No installed package registers the name of gui.capture.driver.\n- class SECaptureDriverUnloadableError(SECaptureError): EXIT_CODE = ExitCode.USAGE. The name is registered, but its class cannot be imported or fails the capture contract.\n- class SECaptureRefusedError(SECaptureError): EXIT_CODE = ExitCode.USAGE\n- class SECaptureStateNotReachedError(SECaptureError): EXIT_CODE = ExitCode.FAILURE\n- class SECaptureTargetUnreachableError(SECaptureError): EXIT_CODE = ExitCode.FAILURE\n- class SECaptureTimeoutError(SECaptureError): EXIT_CODE = ExitCode.FAILURE\n- class SECaptureUnavailableError(SECaptureError): EXIT_CODE = ExitCode.USAGE\n- class SECaptureUnsupportedInterfaceError(SECaptureError): EXIT_CODE = ExitCode.FAILURE\n\nThe old package hscaffold.module.spec.capture.exception is removed, and nothing re-exports it.\n\nModule hscaffold.model.extension.adapter.capture.settings.settings\n- class CaptureSettings(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  - LIMIT_MIN: ClassVar[int] = 1\n  - executable: Optional[str] = Field(default=None, description=\"The browser or engine executable, the driver's own when None.\")\n  - base_url: Optional[str] = Field(default=None, description=\"The address of a running application, whose scheme, host and port alone are reached.\")\n  - limit: int = Field(default=1, description=\"The most captures that run at once.\")\n  - @field_validator(\"executable\", mode=\"before\") def validate_executable(cls, value: JsonValue) -> JsonValue: None stays None. A str is stripped. An empty string or a non-str raises SECaptureSettingsInvalidExecutable.\n  - @field_validator(\"base_url\", mode=\"before\") def validate_base_url(cls, value: JsonValue) -> JsonValue: None stays None. A stripped str whose scheme is http or https and that has a host is kept. Anything else raises SECaptureSettingsInvalidBaseUrl.\n  - @field_validator(\"limit\", mode=\"before\") def validate_limit(cls, value: JsonValue) -> JsonValue: None becomes 1. A bool, a non-int, or an int below LIMIT_MIN raises SECaptureSettingsInvalidLimit.\n  - Each message reads \"Invalid <field>: {value!r}.\" then \"Must be ...\".\n\nPackage hscaffold.model.extension.adapter.capture.settings.exception\n- File capture_settings_exceptions.py, re-exported in a sorted __all__.\n- class SEInvalidCaptureSettingsException(SEInvalidModelException)\n- class SECaptureSettingsInvalidBaseUrl(SEInvalidCaptureSettingsException)\n- class SECaptureSettingsInvalidExecutable(SEInvalidCaptureSettingsException)\n- class SECaptureSettingsInvalidLimit(SEInvalidCaptureSettingsException)",
    "wave": 2
  },
  {
    "id": "K29",
    "title": "The CI check tools as an enum of the model, read by CheckCommand",
    "agent": "implementer",
    "depends_on": [
      "K28"
    ],
    "files": [
      "src/hscaffold/model/module/adoption/pipeline/__init__.py",
      "src/hscaffold/model/module/adoption/pipeline/check/__init__.py",
      "src/hscaffold/model/module/adoption/pipeline/check/enums.py",
      "src/hscaffold/module/adoption/pipeline/check/check.py"
    ],
    "brief": "Move the CI check tool words of `CheckCommand.TOOLS` into `CheckTool`, a `StrEnum` of `src/hscaffold/model/module/adoption/pipeline/check/enums.py`, and build `TOOLS` from it. The two `__init__.py` files are empty, as in the other folders of `model/module/adoption/`.\n\nWhy: the guard `tests/module/adoption/scan/test_neutrality.py` fails on the literal `playwright` of `check.py:38`, the registered name of the capture driver this ticket adds. The guard and `tests/module/adoption/pipeline/check/test_check.py` stay unchanged and must both pass. Never build the word at run time and never read it from the capture driver's default: CI check detection stays independent of the capture driver.\n\n- Follow AGENT.md: Data and enums (`@unique`, members listed under `Attributes:`), File shape and Docstrings.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.adoption.pipeline.check.enums\n- @unique class CheckTool(StrEnum): the CI check tools adoption recognises in a shell command, its members sorted by name, each value its name in lower case: BLACK = \"black\", ESLINT = \"eslint\", FLAKE8 = \"flake8\", ISORT = \"isort\", JEST = \"jest\", MYPY = \"mypy\", PLAYWRIGHT = \"playwright\", PRETTIER = \"prettier\", PYLINT = \"pylint\", PYTEST = \"pytest\", REUSE = \"reuse\", RUFF = \"ruff\", TSC = \"tsc\", VITEST = \"vitest\". Its docstring lists every member under Attributes:.\nModule hscaffold.module.adoption.pipeline.check.check\n- class CheckCommand: TOOLS (ClassVar[Dict[str, str]]) = {tool.value: tool.value for tool in CheckTool}; nothing else changes.",
    "done_when": "`uv run pytest tests/model/module/adoption/pipeline tests/module/adoption/pipeline tests/module/adoption/scan -n 2` passes, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.model.module.adoption.pipeline.check.enums\n- @unique class CheckTool(StrEnum): the CI check tools adoption recognises in a shell command, its members sorted by name, each value its name in lower case: BLACK = \"black\", ESLINT = \"eslint\", FLAKE8 = \"flake8\", ISORT = \"isort\", JEST = \"jest\", MYPY = \"mypy\", PLAYWRIGHT = \"playwright\", PRETTIER = \"prettier\", PYLINT = \"pylint\", PYTEST = \"pytest\", REUSE = \"reuse\", RUFF = \"ruff\", TSC = \"tsc\", VITEST = \"vitest\". Its docstring lists every member under Attributes:.\nModule hscaffold.module.adoption.pipeline.check.check\n- class CheckCommand: TOOLS (ClassVar[Dict[str, str]]) = {tool.value: tool.value for tool in CheckTool}; nothing else changes.",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "Implement the Capture interface and ContentScreen in the extension layer",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K14"
    ],
    "files": [
      "src/hscaffold/extension/adapter/capture/__init__.py",
      "src/hscaffold/extension/adapter/capture/capture.py",
      "src/hscaffold/extension/adapter/capture/screen.py"
    ],
    "brief": "Move the capture interface into the extension layer, as every registered kind's interface is.\n\nSpecifications: [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) (Operations, Versioning, Layout), [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 4 and 8, and [the repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\n- Start from `src/hscaffold/module/spec/capture/capture.py`, but do not delete it: the module task does.\n  - Add `INTERFACE_VERSION`, which the registry's contract reads (the default contract speaks `1`).\n  - Make the version 1.1.\n  - Use the constructor with `settings` and `screen`.\n  - Add the default `inspect`, which logs at ERROR and then raises.\n- `screen.py` holds the `ContentScreen` Protocol, so that the engine's privacy scan can be handed to any driver without the extension layer importing a module.\n- No folder is created under `extension/adapter/capture/` here. The `pack-adapter-imports` scanner treats every such folder as an adapter.\n- The extension layer imports only `extension`, `core` and `model`.\n- Follow AGENT.md: File shape (banners, async after sync), Lifecycle, Docstrings, Logging.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.capture.capture\n- class Capture(AsyncRunnable, ABC). AsyncRunnable is hscaffold.core.runnable.asynchronous.AsyncRunnable.\n  - INTERFACE_VERSION: ClassVar[str] = \"1\": the attribute the registry reads, the major version.\n  - VERSION_MAJOR: ClassVar[int] = 1; VERSION_MINOR: ClassVar[int] = 1 (1.1 adds the optional operation inspect).\n  - INSPECT_TIMEOUT_S: ClassVar[int] = 30\n  - __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None\n    - Attributes: requests: List[CaptureRequest]; settings: CaptureSettings (CaptureSettings() when None); limit: int (= settings.limit); screen: Optional[ContentScreen]; outcomes: List[Union[CaptureResult, SECaptureError]] (empty until run ends); logger: Logger.\n  - @abstractmethod def capabilities(self) -> CaptureCapabilities\n  - @abstractmethod async def capture(self, request: CaptureRequest) -> CaptureResult\n  - async def inspect(self, path: Path, timeout_s: int = 30) -> MockupRender: opens a mock-up file and reports its console errors and failed requests. The default logs at ERROR and raises SECaptureUnsupportedInterfaceError (\"This capture driver cannot open a mock-up file.\", \"Use a capture driver that inspects mock-ups, such as playwright.\").\n  - async def run(self) -> None: captures every request, at most limit at once, and keeps the outcomes in request order. An SECaptureError other than SECaptureUnavailableError is kept as the outcome. SECaptureUnavailableError is raised and ends the run.\n  - initialize() and close() stay abstract from AsyncRunnable. execute() comes from AsyncRunnable.\n\nModule hscaffold.extension.adapter.capture.screen\n- class ContentScreen(Protocol): def scan(self, content: str) -> List[PrivacyFinding]. It is what refuses a page with real-looking personal data. PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy fits it structurally.\n\nModels these modules use, unchanged:\n- CaptureRequest of hscaffold.model.module.spec.capture.request.request\n- CaptureResult of hscaffold.model.module.spec.capture.result.result\n- CaptureCapabilities of hscaffold.model.module.spec.capture.capability.capability, with fits(kind, engine, origin) -> bool\n- CaptureOrigin of hscaffold.model.module.spec.capture.enums (MOCK_UP, APPLICATION)\n- MockupRender of hscaffold.model.module.spec.mockup.render.render (path, console_errors, failed_requests, blocked_requests, is_clean)\n- PrivacyFinding of hscaffold.model.module.spec.mockup.privacy.finding.finding\n\nErrors come from hscaffold.model.extension.adapter.capture.exception (SECaptureError, SECaptureUnavailableError, SECaptureUnsupportedInterfaceError...). CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) comes from hscaffold.model.extension.adapter.capture.settings.settings.",
    "done_when": "`uv run pytest tests/extension/adapter/capture/test_capture.py -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.extension.adapter.capture.capture\n- class Capture(AsyncRunnable, ABC). AsyncRunnable is hscaffold.core.runnable.asynchronous.AsyncRunnable.\n  - INTERFACE_VERSION: ClassVar[str] = \"1\": the attribute the registry reads, the major version.\n  - VERSION_MAJOR: ClassVar[int] = 1; VERSION_MINOR: ClassVar[int] = 1 (1.1 adds the optional operation inspect).\n  - INSPECT_TIMEOUT_S: ClassVar[int] = 30\n  - __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None\n    - Attributes: requests: List[CaptureRequest]; settings: CaptureSettings (CaptureSettings() when None); limit: int (= settings.limit); screen: Optional[ContentScreen]; outcomes: List[Union[CaptureResult, SECaptureError]] (empty until run ends); logger: Logger.\n  - @abstractmethod def capabilities(self) -> CaptureCapabilities\n  - @abstractmethod async def capture(self, request: CaptureRequest) -> CaptureResult\n  - async def inspect(self, path: Path, timeout_s: int = 30) -> MockupRender: opens a mock-up file and reports its console errors and failed requests. The default logs at ERROR and raises SECaptureUnsupportedInterfaceError (\"This capture driver cannot open a mock-up file.\", \"Use a capture driver that inspects mock-ups, such as playwright.\").\n  - async def run(self) -> None: captures every request, at most limit at once, and keeps the outcomes in request order. An SECaptureError other than SECaptureUnavailableError is kept as the outcome. SECaptureUnavailableError is raised and ends the run.\n  - initialize() and close() stay abstract from AsyncRunnable. execute() comes from AsyncRunnable.\n\nModule hscaffold.extension.adapter.capture.screen\n- class ContentScreen(Protocol): def scan(self, content: str) -> List[PrivacyFinding]. It is what refuses a page with real-looking personal data. PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy fits it structurally.\n\nModels these modules use, unchanged:\n- CaptureRequest of hscaffold.model.module.spec.capture.request.request\n- CaptureResult of hscaffold.model.module.spec.capture.result.result\n- CaptureCapabilities of hscaffold.model.module.spec.capture.capability.capability, with fits(kind, engine, origin) -> bool\n- CaptureOrigin of hscaffold.model.module.spec.capture.enums (MOCK_UP, APPLICATION)\n- MockupRender of hscaffold.model.module.spec.mockup.render.render (path, console_errors, failed_requests, blocked_requests, is_clean)\n- PrivacyFinding of hscaffold.model.module.spec.mockup.privacy.finding.finding\n\nErrors come from hscaffold.model.extension.adapter.capture.exception (SECaptureError, SECaptureUnavailableError, SECaptureUnsupportedInterfaceError...). CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) comes from hscaffold.model.extension.adapter.capture.settings.settings.",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "Implement the Playwright driver BrowserCapture",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K05",
      "K15"
    ],
    "files": [
      "src/hscaffold/extension/adapter/capture/playwright/__init__.py",
      "src/hscaffold/extension/adapter/capture/playwright/playwright.py",
      "src/hscaffold/extension/adapter/capture/playwright/application/__init__.py",
      "src/hscaffold/extension/adapter/capture/playwright/application/application.py",
      "src/hscaffold/extension/adapter/capture/playwright/render/__init__.py",
      "src/hscaffold/extension/adapter/capture/playwright/render/render.py"
    ],
    "brief": "Build the one first-party driver in `src/hscaffold/extension/adapter/capture/playwright/`. It merges three classes:\n\n- `BrowserCapture` of `module/spec/capture/browser/browser.py` (mock-ups);\n- `ApplicationBrowserCapture` of `module/adoption/capture/browser/browser.py` (running applications), whose routing goes into `application/application.py` as `ApplicationRoute`;\n- the page render of `MockupBrowser` in `module/spec/mockup/browser/browser.py`, which becomes `inspect`, with its collector in `render/render.py` as `PageRender`.\n\nDo not delete the old files: their module tasks do.\n\nSpecifications: [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md), [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 4, 5 and 8, [REQ-T12-01](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md), [UC-F10-04](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md) and [UC-F10-07](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md).\n\n- Keep every behaviour and message of the three classes.\n- The privacy refusal goes through `self.screen` (a `ContentScreen`). The driver never imports `PrivacyScan` or any `hscaffold.module` module.\n- Helper classes are not runnables, and their public method names never collide with each other's.\n- At most five Python files per folder; one class per file.\n- Follow AGENT.md: Lifecycle (`close` never raises), Logging (ERROR before each raise, lazy arguments), Docstrings, Typing (no `Any` or `object`; the forced `# type: ignore[arg-type]` of `new_context` stays as today).\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.capture.playwright.playwright. It is the only folder of src/hscaffold that imports playwright.\n- class BrowserCapture(Capture). Capture is hscaffold.extension.adapter.capture.capture.Capture. The class is registered as `playwright` under the entry-point group hscaffold.captures.\n  - __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None\n    - Attributes: playwright: Optional[Playwright]; browser: Optional[Browser]; refusals: Dict[str, List[PrivacyFinding]] (the findings of each refused page, by the output of its request).\n  - def capabilities(self) -> CaptureCapabilities: version_major 1, version_minor 1, kinds [DESKTOP, MOBILE, WEB], engines [BROWSER, ELECTRON, TAURI], origins [APPLICATION, MOCK_UP], features [].\n  - async def initialize(self) -> None: starts Playwright and launches a headless Chromium with settings.executable. Raises SECaptureUnavailableError when settings.executable is set and does not exist, or when Chromium cannot launch.\n  - async def capture(self, request: CaptureRequest) -> CaptureResult, by request.origin:\n    - MOCK_UP is today's mock-up behaviour. The target is a local file. Only file, data, about and blob requests go through; the others are aborted and listed in blocked_requests. The clock is fixed, Math.random is seeded and animations are off. The image is the device viewport times its scale factor, in the colour scheme of the theme.\n    - APPLICATION is today's running-application behaviour. Only the scheme, host and port of settings.base_url (of request.target when base_url is None) are reached. Redirects are walked, service workers are blocked and WebSockets are closed. A status of 400 or more, or no response, raises SECaptureStateNotReachedError.\n    - It raises:\n      - SECaptureUnsupportedInterfaceError when the kind, engine or origin is not in capabilities(), before anything starts;\n      - SECaptureUnavailableError when the driver is not initialised;\n      - SECaptureTargetUnreachableError for a missing file or an address that does not answer;\n      - SECaptureStateNotReachedError;\n      - SECaptureTimeoutError;\n      - SECaptureRefusedError when screen is set and screen.scan(page content) finds real-looking personal data: no file is written, and the findings are kept in refusals;\n      - SECaptureError when the screenshot itself fails.\n    - A partial output is removed on any failure.\n  - async def inspect(self, path: Path, timeout_s: int = 30) -> MockupRender: today's MockupBrowser render. It opens a mock-up file in a new context and reports its console errors, page errors, failed local requests and blocked remote requests. A timeout or a load error is recorded as a console error, never raised. Raises SECaptureUnavailableError when the driver is not initialised.\n  - async def close(self) -> None: never raises, and is safe after a partial initialize and when called twice.\n\nHelper modules of the same folder hold one class each and are never imported outside it:\n- hscaffold.extension.adapter.capture.playwright.application.application (ApplicationRoute, the routing of a running application's requests)\n- hscaffold.extension.adapter.capture.playwright.render.render (PageRender, the collector of one page's console errors and requests)\n\nOther modules it uses:\n- Errors: hscaffold.model.extension.adapter.capture.exception.\n- CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) of hscaffold.model.extension.adapter.capture.settings.settings.\n- ContentScreen of hscaffold.extension.adapter.capture.screen, with scan(content: str) -> List[PrivacyFinding]. PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy fits it.\n- CaptureRequest, CaptureResult, CaptureCapabilities and CaptureOrigin of hscaffold.model.module.spec.capture, and MockupRender of hscaffold.model.module.spec.mockup.render.render, all unchanged.",
    "done_when": "`uv run pytest tests/extension/adapter/capture -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.extension.adapter.capture.playwright.playwright. It is the only folder of src/hscaffold that imports playwright.\n- class BrowserCapture(Capture). Capture is hscaffold.extension.adapter.capture.capture.Capture. The class is registered as `playwright` under the entry-point group hscaffold.captures.\n  - __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None\n    - Attributes: playwright: Optional[Playwright]; browser: Optional[Browser]; refusals: Dict[str, List[PrivacyFinding]] (the findings of each refused page, by the output of its request).\n  - def capabilities(self) -> CaptureCapabilities: version_major 1, version_minor 1, kinds [DESKTOP, MOBILE, WEB], engines [BROWSER, ELECTRON, TAURI], origins [APPLICATION, MOCK_UP], features [].\n  - async def initialize(self) -> None: starts Playwright and launches a headless Chromium with settings.executable. Raises SECaptureUnavailableError when settings.executable is set and does not exist, or when Chromium cannot launch.\n  - async def capture(self, request: CaptureRequest) -> CaptureResult, by request.origin:\n    - MOCK_UP is today's mock-up behaviour. The target is a local file. Only file, data, about and blob requests go through; the others are aborted and listed in blocked_requests. The clock is fixed, Math.random is seeded and animations are off. The image is the device viewport times its scale factor, in the colour scheme of the theme.\n    - APPLICATION is today's running-application behaviour. Only the scheme, host and port of settings.base_url (of request.target when base_url is None) are reached. Redirects are walked, service workers are blocked and WebSockets are closed. A status of 400 or more, or no response, raises SECaptureStateNotReachedError.\n    - It raises:\n      - SECaptureUnsupportedInterfaceError when the kind, engine or origin is not in capabilities(), before anything starts;\n      - SECaptureUnavailableError when the driver is not initialised;\n      - SECaptureTargetUnreachableError for a missing file or an address that does not answer;\n      - SECaptureStateNotReachedError;\n      - SECaptureTimeoutError;\n      - SECaptureRefusedError when screen is set and screen.scan(page content) finds real-looking personal data: no file is written, and the findings are kept in refusals;\n      - SECaptureError when the screenshot itself fails.\n    - A partial output is removed on any failure.\n  - async def inspect(self, path: Path, timeout_s: int = 30) -> MockupRender: today's MockupBrowser render. It opens a mock-up file in a new context and reports its console errors, page errors, failed local requests and blocked remote requests. A timeout or a load error is recorded as a console error, never raised. Raises SECaptureUnavailableError when the driver is not initialised.\n  - async def close(self) -> None: never raises, and is safe after a partial initialize and when called twice.\n\nHelper modules of the same folder hold one class each and are never imported outside it:\n- hscaffold.extension.adapter.capture.playwright.application.application (ApplicationRoute, the routing of a running application's requests)\n- hscaffold.extension.adapter.capture.playwright.render.render (PageRender, the collector of one page's console errors and requests)\n\nOther modules it uses:\n- Errors: hscaffold.model.extension.adapter.capture.exception.\n- CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) of hscaffold.model.extension.adapter.capture.settings.settings.\n- ContentScreen of hscaffold.extension.adapter.capture.screen, with scan(content: str) -> List[PrivacyFinding]. PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy fits it.\n- CaptureRequest, CaptureResult, CaptureCapabilities and CaptureOrigin of hscaffold.model.module.spec.capture, and MockupRender of hscaffold.model.module.spec.mockup.render.render, all unchanged.",
    "wave": 4
  },
  {
    "id": "K18",
    "title": "Implement CaptureDriver and CaptureFactory, and remove the old module capture",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K13",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/spec/capture/driver/__init__.py",
      "src/hscaffold/module/spec/capture/driver/driver.py",
      "src/hscaffold/module/spec/capture/factory/__init__.py",
      "src/hscaffold/module/spec/capture/factory/factory.py",
      "src/hscaffold/module/spec/capture/capture.py",
      "src/hscaffold/module/spec/capture/exception/__init__.py",
      "src/hscaffold/module/spec/capture/exception/capture_errors.py",
      "src/hscaffold/module/spec/capture/browser/__init__.py",
      "src/hscaffold/module/spec/capture/browser/browser.py",
      "src/hscaffold/module/spec/capture/browser/factory/__init__.py",
      "src/hscaffold/module/spec/capture/browser/factory/factory.py"
    ],
    "brief": "Create the engine's only way to a capture driver. `CaptureDriver` resolves the name in `gui.capture.driver` through the registry. `CaptureFactory` builds any driver class with the privacy screen.\n\nThen delete the old interface, errors and browser of `src/hscaffold/module/spec/capture/`: `capture.py`, `exception/` and `browser/` with its factory. They now live in `extension/adapter/capture/` and `model/extension/adapter/capture/`. Keep `module/spec/capture/__init__.py`.\n\nSpecifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 2, 3, 6, 7 and 8, [I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#errors) (the unknown-name error names the installed names and the package to install), [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- `CaptureFactory` is the only place that calls a driver's constructor (convention `runnable-factory`).\n- The module names no driver class.\n- Follow AGENT.md:\n  - Messages: one sentence per line, the first ending with `# noqa: E501`.\n  - Logging: ERROR before each raise, and the cause kept with `from error`.\n  - Docstrings.\n\nThe callers (screenshots, mock-ups, adoption, doctor, wizard) are other tasks, and their tests are not this task's.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.spec.capture.driver.driver\n- class CaptureDriver\n  - KEY: ClassVar[str] = \"gui.capture.driver\"; DEFAULT: ClassVar[str] = \"playwright\"; EXTRA: ClassVar[str] = \"harness-scaffold[gui]\"\n  - __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None. When registry is None it uses Registry() of hscaffold.extension.registry.registry. Attributes: registry, logger.\n  - def chosen(self, gui: Optional[GuiConfig]) -> str: gui.capture.driver when gui and gui.capture are set, else DEFAULT.\n  - def installed(self) -> List[str]: registry.names(RegistryKind.CAPTURE), importing nothing.\n  - def install_hint(self, name: str) -> str: EXTRA for DEFAULT, else f\"the package that registers {name!r} under hscaffold.captures\".\n  - def resolve(self, name: str) -> Type[Capture]: registry.get(RegistryKind.CAPTURE, name), checked to be a subclass of Capture.\n    - Raises SECaptureDriverUnknownError when no installed package registers the name. The cause names KEY, the name and every installed driver, or says none is installed. The action names install_hint(name).\n    - Raises SECaptureDriverUnloadableError on an SERegistryImportError or SERegistryContractError of the registry, or for a class that is not a Capture. The action names install_hint(name).\n  - def describe(self, name: str) -> RegistryEntry: registry.describe(RegistryKind.CAPTURE, name), with interface_version set. It raises the same two errors.\n  - def problem(self, name: str) -> Optional[str]: None when resolve(name) succeeds, else f\"{error.cause} {error.action}\" of the SECaptureDriver*Error raised. It never raises.\n\nModule hscaffold.module.spec.capture.factory.factory\n- class CaptureFactory(RunnableFactory[Capture]). RunnableFactory is hscaffold.core.runnable.factory.factory.RunnableFactory.\n  - __init__(self, driver: Type[Capture], requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, logger: Optional[Logger] = None) -> None\n  - def create(self) -> Capture: driver(requests, settings, PrivacyScan()). It is never initialised, and no logger is passed.\n\nModules these use:\n- Capture of hscaffold.extension.adapter.capture.capture: __init__(requests, settings=None, screen=None, logger=None), capabilities(), async capture(request), async inspect(path, timeout_s=30), INTERFACE_VERSION = \"1\".\n- Errors from hscaffold.model.extension.adapter.capture.exception.\n- CaptureSettings of hscaffold.model.extension.adapter.capture.settings.settings.\n- RegistryKind.CAPTURE of hscaffold.model.extension.registry.enums.\n- RegistryEntry of hscaffold.model.extension.registry.entry.entry.\n- SERegistryImportError, SERegistryContractError and SERegistryUnknownNameError of hscaffold.extension.registry.exception.\n- GuiConfig of hscaffold.model.core.config.interface.gui.config, with capture: Optional[CaptureConfig], whose driver: str defaults to \"playwright\".\n- PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy.\n\nRemoved: hscaffold.module.spec.capture.capture, hscaffold.module.spec.capture.exception, and hscaffold.module.spec.capture.browser with its factory.",
    "done_when": "`uv run pytest tests/module/spec/capture -n 2` and `uv run pytest tests/convention -n 2` pass. `src/hscaffold/module/spec/capture/` holds only `__init__.py`, `driver/` and `factory/`.",
    "interface": "Module hscaffold.module.spec.capture.driver.driver\n- class CaptureDriver\n  - KEY: ClassVar[str] = \"gui.capture.driver\"; DEFAULT: ClassVar[str] = \"playwright\"; EXTRA: ClassVar[str] = \"harness-scaffold[gui]\"\n  - __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None. When registry is None it uses Registry() of hscaffold.extension.registry.registry. Attributes: registry, logger.\n  - def chosen(self, gui: Optional[GuiConfig]) -> str: gui.capture.driver when gui and gui.capture are set, else DEFAULT.\n  - def installed(self) -> List[str]: registry.names(RegistryKind.CAPTURE), importing nothing.\n  - def install_hint(self, name: str) -> str: EXTRA for DEFAULT, else f\"the package that registers {name!r} under hscaffold.captures\".\n  - def resolve(self, name: str) -> Type[Capture]: registry.get(RegistryKind.CAPTURE, name), checked to be a subclass of Capture.\n    - Raises SECaptureDriverUnknownError when no installed package registers the name. The cause names KEY, the name and every installed driver, or says none is installed. The action names install_hint(name).\n    - Raises SECaptureDriverUnloadableError on an SERegistryImportError or SERegistryContractError of the registry, or for a class that is not a Capture. The action names install_hint(name).\n  - def describe(self, name: str) -> RegistryEntry: registry.describe(RegistryKind.CAPTURE, name), with interface_version set. It raises the same two errors.\n  - def problem(self, name: str) -> Optional[str]: None when resolve(name) succeeds, else f\"{error.cause} {error.action}\" of the SECaptureDriver*Error raised. It never raises.\n\nModule hscaffold.module.spec.capture.factory.factory\n- class CaptureFactory(RunnableFactory[Capture]). RunnableFactory is hscaffold.core.runnable.factory.factory.RunnableFactory.\n  - __init__(self, driver: Type[Capture], requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, logger: Optional[Logger] = None) -> None\n  - def create(self) -> Capture: driver(requests, settings, PrivacyScan()). It is never initialised, and no logger is passed.\n\nModules these use:\n- Capture of hscaffold.extension.adapter.capture.capture: __init__(requests, settings=None, screen=None, logger=None), capabilities(), async capture(request), async inspect(path, timeout_s=30), INTERFACE_VERSION = \"1\".\n- Errors from hscaffold.model.extension.adapter.capture.exception.\n- CaptureSettings of hscaffold.model.extension.adapter.capture.settings.settings.\n- RegistryKind.CAPTURE of hscaffold.model.extension.registry.enums.\n- RegistryEntry of hscaffold.model.extension.registry.entry.entry.\n- SERegistryImportError, SERegistryContractError and SERegistryUnknownNameError of hscaffold.extension.registry.exception.\n- GuiConfig of hscaffold.model.core.config.interface.gui.config, with capture: Optional[CaptureConfig], whose driver: str defaults to \"playwright\".\n- PrivacyScan of hscaffold.module.spec.mockup.privacy.privacy.\n\nRemoved: hscaffold.module.spec.capture.capture, hscaffold.module.spec.capture.exception, and hscaffold.module.spec.capture.browser with its factory.",
    "wave": 4
  },
  {
    "id": "K17",
    "title": "Declare the driver under hscaffold.captures and make Playwright the optional extra gui",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K16"
    ],
    "files": [
      "pyproject.toml",
      "uv.lock",
      "tests/layout/documentation/test_site.py",
      "tests/packaging/freeze/test_registry_listing_entry.py"
    ],
    "brief": "Declare the first-party driver exactly as a third party would. Make Playwright an optional extra, so that an install without it works.\n\nSpecifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 1, 7 and 9, [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) and [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).\n\nIn `pyproject.toml`:\n\n- Remove `playwright>=1.40` from `[project].dependencies`.\n- Add `[project.optional-dependencies]` with `gui = [\"playwright>=1.40\"]`.\n- Add `[project.entry-points.\"hscaffold.captures\"]` with `playwright = \"hscaffold.extension.adapter.capture.playwright.playwright:BrowserCapture\"`, after the other entry-point groups.\n- Add `\"playwright>=1.40\"` to the `dev` and `freeze` dependency groups. `uv sync --locked`, which CI runs, and `uv sync --locked --group freeze --no-editable`, which the binaries are built with, then still install it, so no workflow or packaging file changes.\n\nThen run `uv lock` and `uv sync` so that the editable install's entry points list the driver. Change no other line.\n\nInterface (the tests and the code meet on it): Declaration in pyproject.toml:\n- [project].dependencies no longer lists playwright.\n- [project.optional-dependencies] gui = [\"playwright>=1.40\"].\n- [project.entry-points.\"hscaffold.captures\"] playwright = \"hscaffold.extension.adapter.capture.playwright.playwright:BrowserCapture\".\n- The dependency groups dev and freeze each add \"playwright>=1.40\", so that CI and the frozen binary keep the driver.\n\nThe kind: RegistryKind.CAPTURE = \"capture\" of hscaffold.model.extension.registry.enums, group \"hscaffold.captures\". Registry().kinds() of hscaffold.extension.registry.registry lists it.\n\nThe interface a driver subclasses: Capture of hscaffold.extension.adapter.capture.capture\n- INTERFACE_VERSION: ClassVar[str] = \"1\"\n- __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None\n- def capabilities(self) -> CaptureCapabilities\n- async initialize() -> None\n- async capture(request: CaptureRequest) -> CaptureResult\n- async inspect(path: Path, timeout_s: int = 30) -> MockupRender\n- async close() -> None\n- async run() -> None; outcomes: List[Union[CaptureResult, SECaptureError]]\n\nThe callers, each with a keyword parameter registry: Optional[Registry] = None just before logger, each resolving the driver through CaptureDriver(registry).chosen(config.gui) and resolve(), and building it with CaptureFactory:\n- SpecScreenshots of hscaffold.module.spec.screenshot.screenshot.\n- SpecMockups of hscaffold.module.spec.mockup.mockup.\n- ScreenDrive(gui, interface, base_url, output, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, registry: Optional[Registry] = None, logger: Optional[Logger] = None) of hscaffold.module.adoption.screen.drive.drive. When capture is None it builds the driver named by gui.capture.driver with CaptureSettings(base_url=base_url).\n\nCaptureDriver of hscaffold.module.spec.capture.driver.driver (KEY \"gui.capture.driver\", DEFAULT \"playwright\", EXTRA \"harness-scaffold[gui]\"). CaptureFactory of hscaffold.module.spec.capture.factory.factory.\n\nLayout: only src/hscaffold/extension/adapter/capture/playwright/ imports playwright or names BrowserCapture or ApplicationBrowserCapture.",
    "done_when": "These all pass:\n\n- `uv lock --check`\n- `uv run python -c \"from importlib.metadata import entry_points; assert [e.name for e in entry_points(group='hscaffold.captures')] == ['playwright']\"`\n- `uv run pytest tests/extension/registry/capture/test_declaration.py tests/extension/registry/capture/test_install.py tests/contract/capture -n 2`",
    "interface": "Declaration in pyproject.toml:\n- [project].dependencies no longer lists playwright.\n- [project.optional-dependencies] gui = [\"playwright>=1.40\"].\n- [project.entry-points.\"hscaffold.captures\"] playwright = \"hscaffold.extension.adapter.capture.playwright.playwright:BrowserCapture\".\n- The dependency groups dev and freeze each add \"playwright>=1.40\", so that CI and the frozen binary keep the driver.\n\nThe kind: RegistryKind.CAPTURE = \"capture\" of hscaffold.model.extension.registry.enums, group \"hscaffold.captures\". Registry().kinds() of hscaffold.extension.registry.registry lists it.\n\nThe interface a driver subclasses: Capture of hscaffold.extension.adapter.capture.capture\n- INTERFACE_VERSION: ClassVar[str] = \"1\"\n- __init__(self, requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None, screen: Optional[ContentScreen] = None, logger: Optional[Logger] = None) -> None\n- def capabilities(self) -> CaptureCapabilities\n- async initialize() -> None\n- async capture(request: CaptureRequest) -> CaptureResult\n- async inspect(path: Path, timeout_s: int = 30) -> MockupRender\n- async close() -> None\n- async run() -> None; outcomes: List[Union[CaptureResult, SECaptureError]]\n\nThe callers, each with a keyword parameter registry: Optional[Registry] = None just before logger, each resolving the driver through CaptureDriver(registry).chosen(config.gui) and resolve(), and building it with CaptureFactory:\n- SpecScreenshots of hscaffold.module.spec.screenshot.screenshot.\n- SpecMockups of hscaffold.module.spec.mockup.mockup.\n- ScreenDrive(gui, interface, base_url, output, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, registry: Optional[Registry] = None, logger: Optional[Logger] = None) of hscaffold.module.adoption.screen.drive.drive. When capture is None it builds the driver named by gui.capture.driver with CaptureSettings(base_url=base_url).\n\nCaptureDriver of hscaffold.module.spec.capture.driver.driver (KEY \"gui.capture.driver\", DEFAULT \"playwright\", EXTRA \"harness-scaffold[gui]\"). CaptureFactory of hscaffold.module.spec.capture.factory.factory.\n\nLayout: only src/hscaffold/extension/adapter/capture/playwright/ imports playwright or names BrowserCapture or ApplicationBrowserCapture.",
    "wave": 5
  },
  {
    "id": "K19",
    "title": "Take the screenshots through the registry",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K09",
      "K17",
      "K18"
    ],
    "files": [
      "src/hscaffold/module/spec/screenshot/screenshot.py"
    ],
    "brief": "`SpecScreenshots` reaches its driver only through `CaptureDriver` and `CaptureFactory`, by the name in `gui.capture.driver`, which defaults to `playwright`.\n\nSpecifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 2, 3 and 6, [UC-F10-04](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- Replace the three uses of `BrowserCaptureFactory` (the capabilities in `_fits`, `_capture_all`, and the availability check) and the `BrowserCapture` type with `Capture`.\n- Resolve the driver once per run, before anything is written, so that an unknown name writes nothing.\n- The capture errors now come from `hscaffold.model.extension.adapter.capture.exception`. Before the change, `SECaptureError` subclassed `SESpecError`; it now subclasses `SEError`. If this flow, or its command in `src/hscaffold/command/`, caught it as an `SESpecError`, catch `SECaptureError` there too. Report a command file that needs it as `blocked_by` rather than editing it.\n- Follow AGENT.md: Logging and Docstrings.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.spec.screenshot.screenshot\n- class SpecScreenshots(SpecFlow), COMMAND \"hscaffold spec gui screenshots\". It keeps every parameter (roots, engine_version, folder, screen, device, theme, force, report_format, browser_path, console) and adds the keyword parameter registry: Optional[Registry] = None just before logger, with the attribute registry (a default Registry() when None).\n- Before any screenshot is taken or written, it resolves the driver once: CaptureDriver(self.registry).resolve(CaptureDriver(self.registry).chosen(config.gui)), which is \"playwright\" when unset. SECaptureDriverUnknownError and SECaptureDriverUnloadableError propagate (exit code 2), and nothing is written.\n- The capabilities, the availability check and the run build the capture with CaptureFactory(driver, requests, CaptureSettings(executable=self.browser_path, limit=os.cpu_count() or 1)).create().\n- The module imports no driver class and no playwright. The capture errors come from hscaffold.model.extension.adapter.capture.exception.\n\nModules it uses:\n- CaptureDriver(registry: Optional[Registry] = None) of hscaffold.module.spec.capture.driver.driver, with chosen(gui: Optional[GuiConfig]) -> str, resolve(name: str) -> Type[Capture], installed() -> List[str] and install_hint(name: str) -> str.\n- CaptureFactory(driver: Type[Capture], requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None).create() -> Capture of hscaffold.module.spec.capture.factory.factory.\n- CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) of hscaffold.model.extension.adapter.capture.settings.settings.\n- Registry of hscaffold.extension.registry.registry.\n- The registered first-party driver: BrowserCapture of hscaffold.extension.adapter.capture.playwright.playwright, name `playwright`.",
    "done_when": "These all pass:\n\n- `uv run pytest tests/module/spec/screenshot tests/command/spec/screenshot tests/extension/registry/capture/caller/test_screenshot.py -n 2`\n- `uv run pytest tests/convention -n 2`",
    "interface": "Module hscaffold.module.spec.screenshot.screenshot\n- class SpecScreenshots(SpecFlow), COMMAND \"hscaffold spec gui screenshots\". It keeps every parameter (roots, engine_version, folder, screen, device, theme, force, report_format, browser_path, console) and adds the keyword parameter registry: Optional[Registry] = None just before logger, with the attribute registry (a default Registry() when None).\n- Before any screenshot is taken or written, it resolves the driver once: CaptureDriver(self.registry).resolve(CaptureDriver(self.registry).chosen(config.gui)), which is \"playwright\" when unset. SECaptureDriverUnknownError and SECaptureDriverUnloadableError propagate (exit code 2), and nothing is written.\n- The capabilities, the availability check and the run build the capture with CaptureFactory(driver, requests, CaptureSettings(executable=self.browser_path, limit=os.cpu_count() or 1)).create().\n- The module imports no driver class and no playwright. The capture errors come from hscaffold.model.extension.adapter.capture.exception.\n\nModules it uses:\n- CaptureDriver(registry: Optional[Registry] = None) of hscaffold.module.spec.capture.driver.driver, with chosen(gui: Optional[GuiConfig]) -> str, resolve(name: str) -> Type[Capture], installed() -> List[str] and install_hint(name: str) -> str.\n- CaptureFactory(driver: Type[Capture], requests: Sequence[CaptureRequest], settings: Optional[CaptureSettings] = None).create() -> Capture of hscaffold.module.spec.capture.factory.factory.\n- CaptureSettings(executable: Optional[str] = None, base_url: Optional[str] = None, limit: int = 1) of hscaffold.model.extension.adapter.capture.settings.settings.\n- Registry of hscaffold.extension.registry.registry.\n- The registered first-party driver: BrowserCapture of hscaffold.extension.adapter.capture.playwright.playwright, name `playwright`.",
    "wave": 6
  },
  {
    "id": "K20",
    "title": "Render the mock-ups through the capture interface",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K09",
      "K17",
      "K18"
    ],
    "files": [
      "src/hscaffold/module/spec/mockup/mockup.py",
      "src/hscaffold/module/spec/mockup/browser/browser.py",
      "src/hscaffold/module/spec/mockup/browser/factory/factory.py"
    ],
    "brief": "`MockupBrowser` stops driving Playwright. It becomes a runnable over a `Capture` and renders each file with `Capture.inspect`. `SpecMockups` resolves the driver named by `gui.capture.driver` through the registry.\n\nSpecifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 3, 4 and 6, [REQ-T12-01](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md), [UC-F10-03](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- Remove every `playwright` import, and the routing and listener helpers, from `browser.py`: they now live in the driver.\n- Keep `SESpecMockupBrowserMissing` for an unavailable capture, so the command's messages stay as they are.\n- In `mockup.py`, resolve the driver before any file is written. Pass it to both uses of `MockupBrowserFactory` (around the render step and the browser check).\n- Follow AGENT.md: Lifecycle (a runnable is built only in its `factory/`), Logging and Docstrings.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.spec.mockup.browser.browser\n- class MockupBrowser(AsyncRunnable)\n  - TIMEOUT_S: ClassVar[int] = 30; MISSING_CAUSE: ClassVar[str]; MISSING_ACTION: ClassVar[str] (both unchanged)\n  - __init__(self, paths: Sequence[Path], capture: Capture, logger: Optional[Logger] = None) -> None. Attributes: paths: List[Path]; capture: Capture; renders: List[MockupRender] (empty until run ends); logger.\n  - async def initialize(self) -> None: await capture.initialize(). An SECaptureUnavailableError becomes SESpecMockupBrowserMissing(MISSING_CAUSE, MISSING_ACTION), raised from the error.\n  - async def run(self) -> None: appends await capture.inspect(path, TIMEOUT_S) to renders for every path, in order.\n  - async def close(self) -> None: await capture.close(), safe after a partial initialize and when called twice.\n  - It imports no playwright.\n\nModule hscaffold.module.spec.mockup.browser.factory.factory\n- class MockupBrowserFactory(RunnableFactory[MockupBrowser])\n  - __init__(self, paths: Sequence[Path], driver: Type[Capture], executable: Optional[str] = None, logger: Optional[Logger] = None) -> None\n  - def create(self) -> MockupBrowser: MockupBrowser(paths, CaptureFactory(driver, [], CaptureSettings(executable=executable)).create()).\n\nModule hscaffold.module.spec.mockup.mockup\n- class SpecMockups(SpecFlow) keeps every parameter, and adds the keyword parameter registry: Optional[Registry] = None just before logger, with the attribute registry (a default Registry() when None).\n- Before any file is written, it resolves the driver once: CaptureDriver(self.registry).resolve(CaptureDriver(self.registry).chosen(config.gui)). SECaptureDriverUnknownError and SECaptureDriverUnloadableError propagate (exit code 2), and nothing is written.\n- The browser check and the render use MockupBrowserFactory(paths, driver, self.browser_path).create().\n\nModules these use:\n- Capture of hscaffold.extension.adapter.capture.capture, with async inspect(path: Path, timeout_s: int = 30) -> MockupRender.\n- CaptureDriver of hscaffold.module.spec.capture.driver.driver, with chosen(gui) -> str and resolve(name) -> Type[Capture].\n- CaptureFactory(driver, requests, settings=None).create() -> Capture of hscaffold.module.spec.capture.factory.factory.\n- CaptureSettings of hscaffold.model.extension.adapter.capture.settings.settings.\n- Errors (SECaptureUnavailableError, SECaptureDriverUnknownError, SECaptureDriverUnloadableError) of hscaffold.model.extension.adapter.capture.exception.\n- SESpecMockupBrowserMissing of hscaffold.module.spec.mockup.exception, unchanged.",
    "done_when": "These all pass:\n\n- `uv run pytest tests/module/spec/mockup tests/extension/registry/capture/caller/test_mockup.py -n 2`\n- `uv run pytest tests/convention -n 2`",
    "interface": "Module hscaffold.module.spec.mockup.browser.browser\n- class MockupBrowser(AsyncRunnable)\n  - TIMEOUT_S: ClassVar[int] = 30; MISSING_CAUSE: ClassVar[str]; MISSING_ACTION: ClassVar[str] (both unchanged)\n  - __init__(self, paths: Sequence[Path], capture: Capture, logger: Optional[Logger] = None) -> None. Attributes: paths: List[Path]; capture: Capture; renders: List[MockupRender] (empty until run ends); logger.\n  - async def initialize(self) -> None: await capture.initialize(). An SECaptureUnavailableError becomes SESpecMockupBrowserMissing(MISSING_CAUSE, MISSING_ACTION), raised from the error.\n  - async def run(self) -> None: appends await capture.inspect(path, TIMEOUT_S) to renders for every path, in order.\n  - async def close(self) -> None: await capture.close(), safe after a partial initialize and when called twice.\n  - It imports no playwright.\n\nModule hscaffold.module.spec.mockup.browser.factory.factory\n- class MockupBrowserFactory(RunnableFactory[MockupBrowser])\n  - __init__(self, paths: Sequence[Path], driver: Type[Capture], executable: Optional[str] = None, logger: Optional[Logger] = None) -> None\n  - def create(self) -> MockupBrowser: MockupBrowser(paths, CaptureFactory(driver, [], CaptureSettings(executable=executable)).create()).\n\nModule hscaffold.module.spec.mockup.mockup\n- class SpecMockups(SpecFlow) keeps every parameter, and adds the keyword parameter registry: Optional[Registry] = None just before logger, with the attribute registry (a default Registry() when None).\n- Before any file is written, it resolves the driver once: CaptureDriver(self.registry).resolve(CaptureDriver(self.registry).chosen(config.gui)). SECaptureDriverUnknownError and SECaptureDriverUnloadableError propagate (exit code 2), and nothing is written.\n- The browser check and the render use MockupBrowserFactory(paths, driver, self.browser_path).create().\n\nModules these use:\n- Capture of hscaffold.extension.adapter.capture.capture, with async inspect(path: Path, timeout_s: int = 30) -> MockupRender.\n- CaptureDriver of hscaffold.module.spec.capture.driver.driver, with chosen(gui) -> str and resolve(name) -> Type[Capture].\n- CaptureFactory(driver, requests, settings=None).create() -> Capture of hscaffold.module.spec.capture.factory.factory.\n- CaptureSettings of hscaffold.model.extension.adapter.capture.settings.settings.\n- Errors (SECaptureUnavailableError, SECaptureDriverUnknownError, SECaptureDriverUnloadableError) of hscaffold.model.extension.adapter.capture.exception.\n- SESpecMockupBrowserMissing of hscaffold.module.spec.mockup.exception, unchanged.",
    "wave": 6
  },
  {
    "id": "K22",
    "title": "Add the Capture section to hscaffold doctor",
    "agent": "implementer",
    "depends_on": [
      "K11",
      "K17",
      "K18"
    ],
    "files": [
      "src/hscaffold/model/module/lifecycle/doctor/check/enums.py",
      "src/hscaffold/module/lifecycle/doctor/section/__init__.py",
      "src/hscaffold/module/lifecycle/doctor/section/section.py",
      "src/hscaffold/module/lifecycle/doctor/team/team.py",
      "src/hscaffold/module/lifecycle/doctor/capture/__init__.py",
      "src/hscaffold/module/lifecycle/doctor/capture/capture.py",
      "src/hscaffold/module/lifecycle/doctor/doctor.py"
    ],
    "brief": "`hscaffold doctor` lists each installed capture driver, with its interface version and whether it passed. It reports the interfaces the chosen driver cannot capture, and which extra or package to install.\n\nSpecifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 5 and 7 (Measure: no driver shown as passed when it did not), [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project with no graphical interface keeps today's report.\n\n- Add `CheckSection.CAPTURE`.\n- Add the base `DoctorSection`, which `TeamCheck` now subclasses. This follows AGENT.md's rule that classes sharing a public method share a base class; `TeamCheck` changes in no other way.\n- Add `CaptureCheck`, and wire it into `Doctor.diagnose()` and `SECTION_TITLES`.\n- `CaptureCheck` names no driver class and never initialises a driver: it reads only `capabilities()`.\n- Follow AGENT.md: File shape, Logging (`WARNING` for a degraded line), Docstrings. Log no secret.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.lifecycle.doctor.check.enums\n- CheckSection gains CAPTURE = \"capture\" (members in name order).\n\nModule hscaffold.module.lifecycle.doctor.section.section\n- class DoctorSection(ABC): @abstractmethod def checks(self) -> List[DoctorCheck]. It is the shared base of the doctor's sections. TeamCheck of hscaffold.module.lifecycle.doctor.team.team now subclasses it, with no other change.\n\nModule hscaffold.module.lifecycle.doctor.capture.capture\n- class CaptureCheck(DoctorSection)\n  - __init__(self, gui: GuiConfig, driver: Optional[CaptureDriver] = None, logger: Optional[Logger] = None) -> None. Attributes: gui; driver (CaptureDriver() when None); logger.\n  - def checks(self) -> List[DoctorCheck]. Every line has section=CheckSection.CAPTURE.\n    1. One line per name of driver.installed(), with the name as subject. It is OK when driver.describe(name) succeeds, with detail f\"interface {entry.interface_version}, package {entry.package} {entry.package_version}, contract passed\". Otherwise it is FAIL, with detail f\"contract not passed: {error.cause}\" and fix f\"Install {driver.install_hint(name)}.\".\n    2. When driver.chosen(gui) is not installed or cannot be resolved: one FAIL line with subject \"gui.capture.driver\". The detail names the chosen name and the installed drivers (or none). The fix is f\"Install {driver.install_hint(chosen)}, or set gui.capture.driver to an installed driver.\".\n    3. When the chosen driver resolves: for each interface of gui.interfaces whose kind and engine (the interface's engine; BROWSER for a web or mobile one with none; none for a desktop one with none) do not fit CaptureFactory(cls, []).create().capabilities().fits(kind, engine, CaptureOrigin.MOCK_UP), one WARN line with the interface name as subject and detail f\"{chosen} cannot capture the {kind} interface on {engine or 'no engine'}\".\n  - It writes nothing and never raises.\n\nModule hscaffold.module.lifecycle.doctor.doctor\n- Doctor adds the keyword parameter capture: Optional[CaptureDriver] = None just before logger.\n- SECTION_TITLES[CheckSection.CAPTURE] = \"Capture\".\n- diagnose() adds CaptureCheck(config.gui, self.capture).checks() only when config.gui is not None and config.gui.is_declared.\n\nModules these use:\n- CaptureDriver of hscaffold.module.spec.capture.driver.driver: KEY, DEFAULT, EXTRA = \"harness-scaffold[gui]\", chosen(gui) -> str, installed() -> List[str], install_hint(name) -> str, resolve(name) -> Type[Capture], describe(name) -> RegistryEntry, problem(name) -> Optional[str].\n- CaptureFactory of hscaffold.module.spec.capture.factory.factory.\n- DoctorCheck(section, status, subject, detail, fix=None) of hscaffold.model.module.lifecycle.doctor.check.check.\n- CheckStatus (OK, WARN, FAIL, INFO).",
    "done_when": "`uv run pytest tests/module/lifecycle/doctor tests/model/module/lifecycle/doctor -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.model.module.lifecycle.doctor.check.enums\n- CheckSection gains CAPTURE = \"capture\" (members in name order).\n\nModule hscaffold.module.lifecycle.doctor.section.section\n- class DoctorSection(ABC): @abstractmethod def checks(self) -> List[DoctorCheck]. It is the shared base of the doctor's sections. TeamCheck of hscaffold.module.lifecycle.doctor.team.team now subclasses it, with no other change.\n\nModule hscaffold.module.lifecycle.doctor.capture.capture\n- class CaptureCheck(DoctorSection)\n  - __init__(self, gui: GuiConfig, driver: Optional[CaptureDriver] = None, logger: Optional[Logger] = None) -> None. Attributes: gui; driver (CaptureDriver() when None); logger.\n  - def checks(self) -> List[DoctorCheck]. Every line has section=CheckSection.CAPTURE.\n    1. One line per name of driver.installed(), with the name as subject. It is OK when driver.describe(name) succeeds, with detail f\"interface {entry.interface_version}, package {entry.package} {entry.package_version}, contract passed\". Otherwise it is FAIL, with detail f\"contract not passed: {error.cause}\" and fix f\"Install {driver.install_hint(name)}.\".\n    2. When driver.chosen(gui) is not installed or cannot be resolved: one FAIL line with subject \"gui.capture.driver\". The detail names the chosen name and the installed drivers (or none). The fix is f\"Install {driver.install_hint(chosen)}, or set gui.capture.driver to an installed driver.\".\n    3. When the chosen driver resolves: for each interface of gui.interfaces whose kind and engine (the interface's engine; BROWSER for a web or mobile one with none; none for a desktop one with none) do not fit CaptureFactory(cls, []).create().capabilities().fits(kind, engine, CaptureOrigin.MOCK_UP), one WARN line with the interface name as subject and detail f\"{chosen} cannot capture the {kind} interface on {engine or 'no engine'}\".\n  - It writes nothing and never raises.\n\nModule hscaffold.module.lifecycle.doctor.doctor\n- Doctor adds the keyword parameter capture: Optional[CaptureDriver] = None just before logger.\n- SECTION_TITLES[CheckSection.CAPTURE] = \"Capture\".\n- diagnose() adds CaptureCheck(config.gui, self.capture).checks() only when config.gui is not None and config.gui.is_declared.\n\nModules these use:\n- CaptureDriver of hscaffold.module.spec.capture.driver.driver: KEY, DEFAULT, EXTRA = \"harness-scaffold[gui]\", chosen(gui) -> str, installed() -> List[str], install_hint(name) -> str, resolve(name) -> Type[Capture], describe(name) -> RegistryEntry, problem(name) -> Optional[str].\n- CaptureFactory of hscaffold.module.spec.capture.factory.factory.\n- DoctorCheck(section, status, subject, detail, fix=None) of hscaffold.model.module.lifecycle.doctor.check.check.\n- CheckStatus (OK, WARN, FAIL, INFO).",
    "wave": 6
  },
  {
    "id": "K23",
    "title": "Make the wizard name the extra to install for the capture",
    "agent": "implementer",
    "depends_on": [
      "K12",
      "K17",
      "K18"
    ],
    "files": [
      "src/hscaffold/module/setup/wizard/wizard.py"
    ],
    "brief": "On its welcome screen, the setup wizard writes one warning line when the default capture driver cannot be loaded, naming `harness-scaffold[gui]`. When the driver loads, it writes nothing new.\n\nSpecifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criterion 7, [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- Use the wizard's own `self.registry`.\n- The line never fails or stops the setup.\n- Follow AGENT.md: Logging (a `WARNING` log for the degraded case, lazy arguments) and Docstrings (update `_welcome`'s Notes).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.setup.wizard.wizard\n- class SetupWizard keeps its constructor.\n- _welcome(), after show_folder and before wait, computes problem = CaptureDriver(self.registry).problem(CaptureDriver.DEFAULT).\n  - When problem is not None, it writes one line: self.console.line(LineKind.WARNING, f\"warn capture: {problem} Needed only for a project with a graphical interface.\").\n  - When problem is None, it writes nothing.\n- It never raises for the capture and never fails the setup.\n\nCaptureDriver of hscaffold.module.spec.capture.driver.driver:\n- KEY \"gui.capture.driver\", DEFAULT \"playwright\", EXTRA \"harness-scaffold[gui]\".\n- __init__(registry: Optional[Registry] = None, logger: Optional[Logger] = None).\n- problem(name: str) -> Optional[str]: None when resolve(name) succeeds, else f\"{error.cause} {error.action}\" of the SECaptureDriverUnknownError or SECaptureDriverUnloadableError raised, a text that holds install_hint(name), which is \"harness-scaffold[gui]\" for \"playwright\". It never raises.",
    "done_when": "`uv run pytest tests/module/setup/wizard -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.module.setup.wizard.wizard\n- class SetupWizard keeps its constructor.\n- _welcome(), after show_folder and before wait, computes problem = CaptureDriver(self.registry).problem(CaptureDriver.DEFAULT).\n  - When problem is not None, it writes one line: self.console.line(LineKind.WARNING, f\"warn capture: {problem} Needed only for a project with a graphical interface.\").\n  - When problem is None, it writes nothing.\n- It never raises for the capture and never fails the setup.\n\nCaptureDriver of hscaffold.module.spec.capture.driver.driver:\n- KEY \"gui.capture.driver\", DEFAULT \"playwright\", EXTRA \"harness-scaffold[gui]\".\n- __init__(registry: Optional[Registry] = None, logger: Optional[Logger] = None).\n- problem(name: str) -> Optional[str]: None when resolve(name) succeeds, else f\"{error.cause} {error.action}\" of the SECaptureDriverUnknownError or SECaptureDriverUnloadableError raised, a text that holds install_hint(name), which is \"harness-scaffold[gui]\" for \"playwright\". It never raises.",
    "wave": 6
  },
  {
    "id": "K24",
    "title": "READMEs of the capture interface, the Playwright driver and the extension layer",
    "agent": "doc-writer",
    "depends_on": [
      "K15",
      "K16",
      "K17"
    ],
    "files": [
      "src/hscaffold/extension/adapter/capture/README.md",
      "src/hscaffold/extension/adapter/capture/playwright/README.md",
      "src/hscaffold/extension/adapter/README.md",
      "src/hscaffold/extension/README.md"
    ],
    "brief": "Write the README of the new kind folder `src/hscaffold/extension/adapter/capture/` and of its driver folder `playwright/`, using the shape of the `readme` skill (`.claude/skills/readme/`) and that of their siblings (`extension/adapter/ai/README.md`, `extension/adapter/git/github/README.md`). Then update `extension/adapter/README.md` and `extension/README.md` to list the new kind.\n\nSpecifications: [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md), [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) and [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).\n\nThe READMEs explain, in prose and a Mermaid diagram:\n\n- `Capture`, at version 1.1 with `inspect`;\n- `ContentScreen`;\n- the errors in `model/extension/adapter/capture/exception`;\n- how a third party registers a driver under `hscaffold.captures`, and chooses it with `gui.capture.driver`;\n- the extra `harness-scaffold[gui]`;\n- for the driver: its two origins, the blocked requests, the privacy refusal and `inspect`.\n\nDraw no graph and touch no `.graphify/` folder (TKT-29). Where the graph belongs, write `> No code graph: drawn when the phase ends.`, as the skill says.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/capture`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/capture/playwright`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension` print nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K21",
    "title": "Drive adoption's screens and application capture through the registry, and remove its browser",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K10",
      "K17",
      "K18",
      "K20",
      "K29"
    ],
    "files": [
      "src/hscaffold/module/adoption/screen/drive/drive.py",
      "src/hscaffold/module/adoption/screen/step/step.py",
      "src/hscaffold/module/adoption/capture/run/run.py",
      "src/hscaffold/module/adoption/capture/run/factory/factory.py",
      "src/hscaffold/module/adoption/capture/step/step.py",
      "src/hscaffold/module/adoption/capture/browser/__init__.py",
      "src/hscaffold/module/adoption/capture/browser/browser.py",
      "src/hscaffold/module/adoption/capture/browser/factory/__init__.py",
      "src/hscaffold/module/adoption/capture/browser/factory/factory.py"
    ],
    "brief": "Adoption's screen drive and application capture reach the driver named by `gui.capture.driver` only through `CaptureDriver` and `CaptureFactory`.\n\nSpecifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md) criteria 3, 4 and 6, [UC-F10-07](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md) (no application or browser process remains) and [D47](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- Delete `src/hscaffold/module/adoption/capture/browser/` and its factory. Its behaviour now lives in the Playwright driver's `APPLICATION` origin.\n- Update every import:\n  - `Capture` from `hscaffold.extension.adapter.capture.capture`;\n  - the errors from `hscaffold.model.extension.adapter.capture.exception`.\n- This task depends on the mock-up task, so that the layout test can pass once both are integrated: after this task, no Playwright class is left outside the driver's folder.\n- Follow AGENT.md: Lifecycle (runnables built only in `factory/`), Logging and Docstrings.\n- `pipeline/check/check.py` is K29's: it moves the check tool words into `CheckTool`, so the neutrality guard passes without this task touching it.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.drive.drive\n- class ScreenDrive: __init__(self, gui: GuiConfig, interface: InterfaceConfig, base_url: str, output: Path, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None. The new attribute registry is a default Registry() when None.\n- When capture is None, _capture builds CaptureFactory(CaptureDriver(self.registry).resolve(CaptureDriver(self.registry).chosen(self.gui)), requests, CaptureSettings(base_url=self.base_url)).create(). SECaptureDriverUnknownError and SECaptureDriverUnloadableError propagate before any capture.\n- requests(screens) and drive(screens, account) are unchanged.\n\nModule hscaffold.module.adoption.capture.run.run\n- class ApplicationCaptureRun(AsyncRunnable): __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, factory: Optional[RunnableFactory[Capture]] = None, driver: Optional[Type[Capture]] = None, logger: Optional[Logger] = None) -> None.\n- When factory is None, the capture is CaptureFactory(driver, requests, CaptureSettings(executable=executable, base_url=base_url)).create(). When driver is None it is CaptureDriver().resolve(CaptureDriver.DEFAULT).\n\nModule hscaffold.module.adoption.capture.run.factory.factory\n- class ApplicationCaptureRunFactory(RunnableFactory[ApplicationCaptureRun]) takes the same new parameter driver: Optional[Type[Capture]] = None just before logger, and passes it on.\n\nModule hscaffold.module.adoption.capture.step.step: passes driver=CaptureDriver().resolve(CaptureDriver().chosen(gui)) to ApplicationCaptureRunFactory, where gui is the gui section of the loaded harness.yaml.\n\nModule hscaffold.module.adoption.screen.step.step: passes its registry to ScreenDrive(registry=self.registry).\n\nRemoved: hscaffold.module.adoption.capture.browser (ApplicationBrowserCapture and its factory).\n\nModules these use:\n- Capture of hscaffold.extension.adapter.capture.capture: __init__(requests, settings=None, screen=None, logger=None), capabilities(), async capture(request), async inspect(path, timeout_s=30), outcomes.\n- Errors of hscaffold.model.extension.adapter.capture.exception.\n- CaptureSettings of hscaffold.model.extension.adapter.capture.settings.settings.\n- CaptureDriver(registry=None) of hscaffold.module.spec.capture.driver.driver, with chosen, resolve and DEFAULT.\n- CaptureFactory(driver, requests, settings=None).create() of hscaffold.module.spec.capture.factory.factory.",
    "done_when": "These all pass:\n\n- `uv run pytest tests/module/adoption -n 2`\n- `uv run pytest tests/extension/registry/capture -n 2` (the three callers, the declaration, the install and the layout)\n- `uv run pytest tests/convention -n 2`",
    "interface": "Module hscaffold.module.adoption.screen.drive.drive\n- class ScreenDrive: __init__(self, gui: GuiConfig, interface: InterfaceConfig, base_url: str, output: Path, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None. The new attribute registry is a default Registry() when None.\n- When capture is None, _capture builds CaptureFactory(CaptureDriver(self.registry).resolve(CaptureDriver(self.registry).chosen(self.gui)), requests, CaptureSettings(base_url=self.base_url)).create(). SECaptureDriverUnknownError and SECaptureDriverUnloadableError propagate before any capture.\n- requests(screens) and drive(screens, account) are unchanged.\n\nModule hscaffold.module.adoption.capture.run.run\n- class ApplicationCaptureRun(AsyncRunnable): __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, factory: Optional[RunnableFactory[Capture]] = None, driver: Optional[Type[Capture]] = None, logger: Optional[Logger] = None) -> None.\n- When factory is None, the capture is CaptureFactory(driver, requests, CaptureSettings(executable=executable, base_url=base_url)).create(). When driver is None it is CaptureDriver().resolve(CaptureDriver.DEFAULT).\n\nModule hscaffold.module.adoption.capture.run.factory.factory\n- class ApplicationCaptureRunFactory(RunnableFactory[ApplicationCaptureRun]) takes the same new parameter driver: Optional[Type[Capture]] = None just before logger, and passes it on.\n\nModule hscaffold.module.adoption.capture.step.step: passes driver=CaptureDriver().resolve(CaptureDriver().chosen(gui)) to ApplicationCaptureRunFactory, where gui is the gui section of the loaded harness.yaml.\n\nModule hscaffold.module.adoption.screen.step.step: passes its registry to ScreenDrive(registry=self.registry).\n\nRemoved: hscaffold.module.adoption.capture.browser (ApplicationBrowserCapture and its factory).\n\nModules these use:\n- Capture of hscaffold.extension.adapter.capture.capture: __init__(requests, settings=None, screen=None, logger=None), capabilities(), async capture(request), async inspect(path, timeout_s=30), outcomes.\n- Errors of hscaffold.model.extension.adapter.capture.exception.\n- CaptureSettings of hscaffold.model.extension.adapter.capture.settings.settings.\n- CaptureDriver(registry=None) of hscaffold.module.spec.capture.driver.driver, with chosen, resolve and DEFAULT.\n- CaptureFactory(driver, requests, settings=None).create() of hscaffold.module.spec.capture.factory.factory.",
    "wave": 7
  },
  {
    "id": "K25",
    "title": "READMEs of the model folders changed",
    "agent": "doc-writer",
    "depends_on": [
      "K13",
      "K14",
      "K22"
    ],
    "files": [
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/model/module/lifecycle/README.md",
      "src/hscaffold/model/README.md"
    ],
    "brief": "Update the READMEs of the model folders this ticket changes:\n\n- `model/core/config/README.md`: the key `gui.capture.driver`, default `playwright`, with its validator and `SECaptureConfigInvalidDriver`.\n- `model/module/lifecycle/README.md`: `CheckSection.CAPTURE`.\n- `model/README.md`: the new `model/extension/adapter/capture/` with the capture error family and `CaptureSettings`, and `RegistryKind.CAPTURE` with the group `hscaffold.captures`.\n\nSpecifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md), [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md), [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md) and [I-T01-03](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md).\n\nKeep the `readme` skill's shape, and update the class diagrams where they show these classes. Touch no `.graphify/` folder.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/lifecycle` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model` print nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K27",
    "title": "The capture interface page of the technical documentation, the configuration key and the install extra",
    "agent": "doc-writer",
    "depends_on": [
      "K17",
      "K22",
      "K23",
      "K24"
    ],
    "files": [
      "docs/technical/interfaces/capture.md",
      "docs/technical/configuration.md",
      "docs/technical/index.md",
      "docs/technical/README.md",
      "mkdocs.yml",
      "src/hscaffold/README.md",
      "README.md"
    ],
    "brief": "Document the pluggable capture, as [REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md) asks for every interface change, and as [I-T12-01](docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) Versioning announces version 1.1.\n\n- **Create `docs/technical/interfaces/capture.md`,** in the shape of `interfaces/git-host.md`:\n  - the `Capture` class, its operations and errors, `CaptureSettings` and `ContentScreen`;\n  - the versions (`INTERFACE_VERSION` 1; 1.1 adds `inspect`);\n  - registration under `hscaffold.captures`;\n  - the contract suite in `tests/contract/capture/`.\n- **List the page** in `docs/technical/index.md`, `docs/technical/README.md` (the table, the tree and the prose list) and the `nav` of `mkdocs.yml`, beside the other interfaces.\n- **In `docs/technical/configuration.md`,** add `gui.capture.driver`: default `playwright`, the entry-point names it accepts, and the error for a name no package registers.\n- **In the root `README.md` and `src/hscaffold/README.md`:**\n  - Playwright is the optional extra `harness-scaffold[gui]`, for example `pipx install 'harness-scaffold[gui]'`, needed only for a project with a graphical interface;\n  - `hscaffold doctor` reports the drivers.\n\nSpecifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md), [D61](docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) and [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md). Write British English, and no em dash.",
    "done_when": "`docs/technical/interfaces/capture.md` exists and is linked from `docs/technical/index.md`, `docs/technical/README.md` and the `mkdocs.yml` nav. `uv run mkdocs build --strict` passes. `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold` prints nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K26",
    "title": "READMEs of the module folders changed",
    "agent": "doc-writer",
    "depends_on": [
      "K18",
      "K19",
      "K20",
      "K21",
      "K22",
      "K23",
      "K29"
    ],
    "files": [
      "src/hscaffold/module/spec/README.md",
      "src/hscaffold/module/adoption/README.md",
      "src/hscaffold/module/lifecycle/README.md",
      "src/hscaffold/module/setup/README.md",
      "src/hscaffold/module/README.md",
      "src/hscaffold/model/module/adoption/README.md"
    ],
    "brief": "Update the READMEs of the module folders this ticket changes.\n\n- **`module/spec/README.md`:**\n  - `CaptureDriver` and `CaptureFactory` replace `BrowserCapture` and `MockupBrowserFactory([], browser_path)`.\n  - The screenshots and the mock-up render reach their driver through the registry by `gui.capture.driver`.\n  - An unknown driver writes nothing and names the key, the installed drivers and the package.\n  - `MockupBrowser` now wraps `Capture.inspect`.\n- **`model/module/adoption/README.md`:** the new `pipeline/check/` folder holds `CheckTool`, the CI check tools that adoption reads in a shell command.\n- **`module/adoption/README.md`:** the screen drive and the application capture use the chosen driver, and `adoption/capture/browser` is gone.\n- **`module/lifecycle/README.md`:** the doctor's Capture section and `DoctorSection`.\n- **`module/setup/README.md`:** the wizard's `warn capture:` line.\n- **`module/README.md`:** the layer overview.\n\nSpecifications: [REQ-T12-08](docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md), [UC-F10-03](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md), [UC-F10-04](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md) and [UC-F10-07](docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md).\n\nKeep the `readme` skill's shape and remove every mention of the deleted classes. Touch no `.graphify/` folder.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module` print nothing.",
    "interface": "",
    "wave": 8
  }
]
```

</details>
