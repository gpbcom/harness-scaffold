# 🎫 T3.09: Graphical interfaces declared and GUI screen specifications

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🗃️ E-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md)
- [📝 UC-F10-02](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md)
- [📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)
- [📝 UC-F10-01 Declare the graphical interfaces of the project](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.09 adds the `gui` key to `harness.yaml` (interfaces, kinds, devices, themes, tokens, states), two page templates (GUI screen and list view) installed only when an interface is declared, and `hscaffold spec new s [--variant list]`, which uses them, or exits 2 when no interface is declared. `spec init` reports whether the capability is on or off, and `spec check` accepts the pages made from the new templates.

There are 18 tasks. Six test-writers run first. Then come the device and interface models, the `gui` section, the page variant, the screen templates, the folder, creation, check and command changes, and four README tasks.

The plan waits for two open tickets. T5.28 holds `app.yaml`, `conf/templates/spec/` and the READMEs of `conf/` and `module/spec/`. T5.07 holds the README of `command/`. D56, TKT-29 and the `--variant` option make these files unavoidable, so this ticket starts once both are merged.

## 🧐 Assumptions

- The names `hscaffold spec new`, `--variant list`, `hscaffold spec gui check` and the keys under `gui` are Proposed in UC-F10-01 and UC-F10-02; the ticket takes them as written there, to be confirmed by the owner.
- The roadmap row says T3.06 makes the pages and T3.05 holds the template set; both are taken as merged, since the ticket graph names sprint S09 before S10.
- The wizard step of `hscaffold init` and `hscaffold adopt` is not in the roadmap row; the ticket delivers the model and the templates, and the wizard is left to the ticket that builds it, the most conservative option.
- [❓ Q13](../../specs/07-questions/q13-capture-of-native-desktop-applications.md) is open: `kind: desktop` is validated as a kind, and how it is captured is not decided here.
- **Files held by open tickets.** The plan cannot avoid some of them, so the ticket starts only once T5.28 and T5.07 are merged. T5.28 holds `src/hscaffold/conf/app.yaml`, `src/hscaffold/conf/templates/spec/`, and the READMEs and graphs of `src/hscaffold/conf/` and `src/hscaffold/module/spec/`: D56 puts the templates and their list there, and TKT-29 asks for the READMEs. T5.07 holds the README and graph of `src/hscaffold/command/`, which the `--variant` option changes. No other planned file is held by an open ticket.
- The plan is written against the main checkout as it is now, with T5.28's uncommitted layout (`conf/app.yaml`, `AppConfigFile`, `SpecPageTemplate` reading a section). If T5.28 changes before it merges, check the interface of K10 again.
- The templates go in `src/hscaffold/conf/templates/spec/pages/` and their list in a new section `spec-screen-templates` of `app.yaml`, as D56 requires. `src/hscaffold/module/spec/screen/`, which the ticket names, holds only the class that reads them.
- `docs/specs/_templates/` in the ticket is read as the folder of the project the engine serves. This repository's own `docs/specs/` is read-only for tasks and is not changed.
- `hscaffold spec gui check` is not built here. The ticket names it only in its assumptions, not in what it delivers, and the roadmap gives the checks to T3.12. Acceptance criterion 2 (the capability is reported as off) is met by a line that `hscaffold spec init` prints.
- The `gui` key takes the keys UC-F10-01 lists: `interfaces`, `states`, `default-language`, `mockups.folder` and `screenshots.folder`. `gui.capture` (T3.11) and `gui.adopt` (P7) are refused as unknown keys until the tickets that read them add them.
- A refused `gui` value names the key, as every other refusal of `harness.yaml` does today, but not the line. E-F10-01 and UC-F10-01 also ask for the line, which the reader of `harness.yaml` gives for no key yet.
- The model checks only the form of `design-tokens`, not that the file exists. E-F10-01 says a missing file is reported and UC-F10-01 (2e) says it is only a warning and the key is still written. Nothing reports it in this ticket: the warning is left to the wizard and to `spec gui check`.
- A device may be written as a bare name, such as `devices: [desktop, mobile]`, as well as a mapping, as `languages` already allows. A default name takes its size when none is given. `mobile` is false unless written, even for the default device named `mobile`, as the specifications do not say otherwise.
- An empty list of devices, themes or states, and a repeated name in one of them, are refused. The specifications only ask for unique interface names.
- With no interface declared, `hscaffold spec new s` exits 2 even in a command-line project that would want a terminal screen page, as acceptance criterion 6 and BR-F10-01 say. The terminal `screen` template is still installed by `spec init`, as today.
- The GUI templates have the IDs `gui-screen` and `gui-list`. Their section names come from UC-F10-02 (steps 4 and 5, flow 1a), plus `Shown in` and `Open questions` from the terminal template. `## States` is required in an override, as T3.10 and T3.12 read it.
- Once an interface is declared, `spec check` judges a screen page against the GUI screen, list-view and terminal templates and keeps the one that fits best. A page does not say which template it came from, and pages written before the declaration should not start to fail.
- `--variant` accepts only `list`. It is refused with another kind, or together with `--batch`, and a batch object may hold its own `variant`.
- The README of `_templates/` that `spec init` writes does not list the GUI templates, since it is the same in every project and a link to a missing file would fail the link check.
- The wizard step of `hscaffold init` and `hscaffold adopt` is left out, as TICKET.md states. Q13 (native desktop capture) stays open: `desktop` is accepted as a kind only.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06) | 6 of 6 |
| 2 | [K07](#k07), [K09](#k09) | 2 of 2 |
| 3 | [K08](#k08) | 1 of 1 |
| 4 | [K10](#k10), [K15](#k15) | 2 of 2 |
| 5 | [K11](#k11), [K12](#k12), [K14](#k14), [K17](#k17) | 4 of 4 |
| 6 | [K13](#k13), [K16](#k16) | 2 of 2 |
| 7 | [K18](#k18) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the device and interface models | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K02](#k02) Tests of the gui section of harness.yaml | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K03](#k03) Tests of the variant of a page request | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K04](#k04) Tests of the GUI templates and of their installation | 🧪 test-writer | none | [K10](#k10), [K11](#k11) |
| 1 | [K05](#k05) Tests of spec new for a screen and its list variant | 🧪 test-writer | none | [K12](#k12), [K13](#k13) |
| 1 | [K06](#k06) Tests of spec check on GUI screen pages | 🧪 test-writer | none | [K14](#k14) |
| 2 | [K07](#k07) Device and interface models | 🐍 implementer | [K01](#k01) | [K08](#k08) |
| 2 | [K09](#k09) The variant of a page request | 🐍 implementer | [K03](#k03) | [K10](#k10), [K15](#k15) |
| 3 | [K08](#k08) The gui section in HarnessConfig | 🐍 implementer | [K02](#k02), [K07](#k07) | [K10](#k10), [K15](#k15) |
| 4 | [K10](#k10) The GUI screen and list-view templates | 🐍 implementer | [K04](#k04), [K08](#k08), [K09](#k09) | [K11](#k11), [K12](#k12), [K14](#k14), [K17](#k17) |
| 4 | [K15](#k15) READMEs of the configuration and specification models | 📝 doc-writer | [K08](#k08), [K09](#k09) | none |
| 5 | [K11](#k11) spec init installs the GUI templates and reports the capability | 🐍 implementer | [K04](#k04), [K10](#k10) | [K16](#k16) |
| 5 | [K12](#k12) spec new makes a GUI screen page | 🐍 implementer | [K05](#k05), [K10](#k10) | [K13](#k13), [K16](#k16) |
| 5 | [K14](#k14) spec check accepts the GUI screen pages | 🐍 implementer | [K06](#k06), [K10](#k10) | [K16](#k16) |
| 5 | [K17](#k17) README of the engine's data folder | 📝 doc-writer | [K10](#k10) | none |
| 6 | [K13](#k13) The --variant option of spec new | 🐍 implementer | [K05](#k05), [K12](#k12) | [K18](#k18) |
| 6 | [K16](#k16) README of the specifications module | 📝 doc-writer | [K11](#k11), [K12](#k12), [K14](#k14) | none |
| 7 | [K18](#k18) README of the command layer | 📝 doc-writer | [K13](#k13) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the device and interface models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the gui section of harness.yaml"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the variant of a page request"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the GUI templates and of their installation"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of spec new for a screen and its list variant"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of spec check on GUI screen pages"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K07["K07 · 🐍 implementer<br/>Device and interface models"]:::implementer
    K09["K09 · 🐍 implementer<br/>The variant of a page request"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K08["K08 · 🐍 implementer<br/>The gui section in HarnessConfig"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K10["K10 · 🐍 implementer<br/>The GUI screen and list-view templates"]:::implementer
    K15["K15 · 📝 doc-writer<br/>READMEs of the configuration and specification models"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K11["K11 · 🐍 implementer<br/>spec init installs the GUI templates and reports the capability"]:::implementer
    K12["K12 · 🐍 implementer<br/>spec new makes a GUI screen page"]:::implementer
    K14["K14 · 🐍 implementer<br/>spec check accepts the GUI screen pages"]:::implementer
    K17["K17 · 📝 doc-writer<br/>README of the engine's data folder"]:::doc_writer
  end
  subgraph W6["Wave 6"]
    direction TB
    K13["K13 · 🐍 implementer<br/>The --variant option of spec new"]:::implementer
    K16["K16 · 📝 doc-writer<br/>README of the specifications module"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K18["K18 · 📝 doc-writer<br/>README of the command layer"]:::doc_writer
  end
  K01 --> K07
  K03 --> K09
  K02 --> K08
  K07 --> K08
  K04 --> K10
  K08 --> K10
  K09 --> K10
  K08 --> K15
  K09 --> K15
  K04 --> K11
  K10 --> K11
  K05 --> K12
  K10 --> K12
  K06 --> K14
  K10 --> K14
  K10 --> K17
  K05 --> K13
  K12 --> K13
  K11 --> K16
  K12 --> K16
  K14 --> K16
  K13 --> K18
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the device and interface models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/interface/test_config.py`
- `tests/model/core/config/interface/test_enums.py`
- `tests/model/core/config/interface/device/test_config.py`

**Done when:** `uv run ruff check tests/model/core/config/interface` passes, and `uv run pytest tests/model/core/config/interface/test_config.py tests/model/core/config/interface/test_enums.py tests/model/core/config/interface/device -n 2` fails only because the modules of the interface do not exist yet.

**Brief:**

Write the tests of the two models that describe one graphical interface of harness.yaml, before the code exists. Pin only the interface given with this task.

Specifications: E-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md), UC-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md).
Rules: AGENT.md, sections Tests and Pydantic models (the six tests of every model: test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Follow tests/model/core/config/rule/test_config.py and tests/model/core/config/git/test_enums.py as examples.

Cover:
- test_enums.py, class TestEnums: the three values of InterfaceKind and their uniqueness.
- device/test_config.py, class TestDeviceConfig: the six tests; each default name gets its size when no size is given; a default name keeps a size given explicitly; a device with no width-px or no height-px whose name is not a default one raises SEDeviceConfigNoSize, whose message holds the device name; a bool, zero, a negative number or a string is refused as a size; the raw mapping passed in is not changed.
- test_config.py, class TestInterfaceConfig: the six tests; a web interface with the devices [desktop, mobile] holds both devices with their sizes (acceptance criterion 1); kind: terminal raises SEInterfaceConfigInvalidKind, whose message names gui.interfaces.kind and whose action names web, mobile and desktop (criterion 3); the key design-tokens is not refused as a credential; an absolute path, a path with .. or a backslash is refused as design-tokens; screens-owner accepts F6 and T01 and refuses X1; a repeated device name and an empty device list are refused.
Use the kebab-case keys of the file (width-px, design-tokens) in the raw data, since the models are read by alias.

Interface (the tests and the code meet on it): Base used as it is: `hscaffold.model.core.config.harness_section.HarnessSection` (frozen, extra forbidden, kebab-case aliases, raises SEHarnessConfigUnknownKey, SEHarnessConfigMissingKey, SEHarnessConfigInvalidSection). Every exception below derives from its family base, and each family base from `hscaffold.model.core.config.harness.config.exception.SEInvalidHarnessConfigException` (attributes `cause` and `action`).

`hscaffold.model.core.config.interface.enums`
- `@unique class InterfaceKind(StrEnum)`: DESKTOP = "desktop", MOBILE = "mobile", WEB = "web"

`hscaffold.model.core.config.interface.device.config`
- `class DeviceConfig(HarnessSection)`
  - `SECTION: ClassVar[str] = "gui.interfaces.devices"`
  - `NAME_PATTERN: ClassVar[str] = r"^[A-Za-z0-9-]+$"`
  - `DEFAULTS_PX: ClassVar[Dict[str, Tuple[int, int]]]`: mobile (390, 844), tablet (768, 1024), desktop (1440, 900), in that order
  - `WIDTH_PX_MIN: ClassVar[int] = 1`, `HEIGHT_PX_MIN: ClassVar[int] = 1`
  - `name: str` (required), `width_px: int` (required, filled from DEFAULTS_PX for a default name), `height_px: int` (same), `scale_factor: float = 1.0` (greater than 0), `mobile: bool = False`
  - a `model_validator(mode="before")` named `validate_size` fills each missing or None size of a default name in a copy of the mapping, and raises SEDeviceConfigNoSize, naming the device, for another name with a missing size
- `hscaffold.model.core.config.interface.device.exception` re-exports SEInvalidDeviceConfigException, SEDeviceConfigInvalidHeightPx, SEDeviceConfigInvalidMobile, SEDeviceConfigInvalidName, SEDeviceConfigInvalidScaleFactor, SEDeviceConfigInvalidWidthPx, SEDeviceConfigNoSize (file device_config_exceptions.py)

`hscaffold.model.core.config.interface.config`
- `class InterfaceConfig(HarnessSection)`
  - `SECTION: ClassVar[str] = "gui.interfaces"`
  - `NAME_PATTERN: ClassVar[str] = r"^[A-Za-z0-9-]+$"`, `OWNER_PATTERN: ClassVar[str] = r"^(F[1-9][0-9]*|T[0-9]{2})$"`, `UNSAFE_PATH: ClassVar[re.Pattern[str]]` as in RulesConfig
  - `name: str` (required), `kind: InterfaceKind` (required)
  - `devices: List[DeviceConfig]`, default the three devices of DEFAULTS_PX in their order; an item is a mapping, a DeviceConfig or a bare name such as `mobile`, read as `{name: mobile}`; None gives the default; a value that is no list, an empty list or a repeated name is refused
  - `themes: List[str]`, default ["light", "dark"]; None gives the default; each a name of NAME_PATTERN, at least one, each once
  - `design_tokens: Optional[str] = None` (key design-tokens), a relative path without `..` or backslash, its existence not checked
  - `screens_owner: Optional[str] = None` (key screens-owner)
- `hscaffold.model.core.config.interface.exception` re-exports SEInvalidInterfaceConfigException, SEInterfaceConfigInvalidDesignTokens, SEInterfaceConfigInvalidDevices, SEInterfaceConfigInvalidKind, SEInterfaceConfigInvalidName, SEInterfaceConfigInvalidScreensOwner, SEInterfaceConfigInvalidThemes (file interface_config_exceptions.py)
- The cause of SEInterfaceConfigInvalidKind starts `Invalid gui.interfaces.kind: 'terminal'.` and its action names desktop, mobile and web.

### <a id="k02"></a>K02: Tests of the gui section of harness.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/interface/gui/test_config.py`
- `tests/model/core/config/interface/picture/test_config.py`
- `tests/model/core/config/interface/picture/mockup/test_config.py`
- `tests/model/core/config/interface/picture/screenshot/test_config.py`
- `tests/model/core/config/harness/config/test_config.py`

**Done when:** `uv run ruff check tests/model/core/config` passes, and `uv run pytest tests/model/core/config/interface/gui tests/model/core/config/interface/picture tests/model/core/config/harness/config -n 2` fails only because the new modules and the field gui do not exist yet.

**Brief:**

Write the tests of the `gui` section as a whole and of its place in HarnessConfig, before the code exists. Pin only the interface given with this task.

Specifications: E-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md), UC-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), REQ-T01-02 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md), I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).
Rules: AGENT.md, sections Tests and Pydantic models (the six tests of every model).

Cover:
- gui/test_config.py, class TestGuiConfig: the six tests; is_declared is False for no interface and True for one; two interfaces with the same name are refused and the name is in the message; the default states in order; a bad language code is refused.
- picture/test_config.py (TestPictureConfig), picture/mockup/test_config.py (TestMockupConfig), picture/screenshot/test_config.py (TestScreenshotConfig): the folder rule on the base, and for each subclass its SECTION and that an invalid folder names that section in the message. The six model tests on each subclass.
- In the existing tests/model/core/config/harness/config/test_config.py, keep every test and: add `gui` last in test_the_fields_follow_the_order_of_the_file; a config without gui has gui None and dumps no gui key with exclude_none; a gui of one web interface with the devices [desktop, mobile] becomes a GuiConfig holding both (acceptance criterion 1); gui: null stays None; kind: terminal and a custom device with no size are refused with their own exceptions through HarnessConfig.model_validate (criterion 3); a config with gui survives a dump and a load.
The device and interface models are written by another task: use them only through raw mappings and these names: hscaffold.model.core.config.interface.config.InterfaceConfig, hscaffold.model.core.config.interface.exception.SEInterfaceConfigInvalidKind, hscaffold.model.core.config.interface.device.exception.SEDeviceConfigNoSize.

Interface (the tests and the code meet on it): Base used as it is: `hscaffold.model.core.config.harness_section.HarnessSection`. Every family base below derives from `hscaffold.model.core.config.harness.config.exception.SEInvalidHarnessConfigException` (attributes `cause` and `action`).

`hscaffold.model.core.config.interface.picture.config`
- `class PictureConfig(HarnessSection)`: `SECTION: ClassVar[str] = "gui"`, `UNSAFE_PATH: ClassVar[re.Pattern[str]]` as in RulesConfig, `folder: Optional[str] = None` (None means the default below the specifications folder); a relative path without `..` or backslash, stripped, not empty; the message names `cls.SECTION`, such as `Invalid gui.mockups.folder: '/x'.`
- `hscaffold.model.core.config.interface.picture.mockup.config`: `class MockupConfig(PictureConfig)`, `SECTION = "gui.mockups"`
- `hscaffold.model.core.config.interface.picture.screenshot.config`: `class ScreenshotConfig(PictureConfig)`, `SECTION = "gui.screenshots"`
- `hscaffold.model.core.config.interface.picture.exception` re-exports SEInvalidPictureConfigException, SEPictureConfigInvalidFolder (file picture_config_exceptions.py)

`hscaffold.model.core.config.interface.gui.config`
- `class GuiConfig(HarnessSection)`
  - `SECTION: ClassVar[str] = "gui"`, `STATE_PATTERN: ClassVar[str] = r"^[A-Za-z0-9-]+$"`, `LANGUAGE_PATTERN: ClassVar[str] = r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$"`
  - `interfaces: List[InterfaceConfig]`, default []; None gives []; a value that is no list, or two interfaces with the same name, raises SEGuiConfigInvalidInterfaces, the name in the message
  - `states: List[str]`, default ["normal", "empty", "loading", "error", "read-only", "offline"]; None gives the default; each a name of STATE_PATTERN, at least one, each once
  - `default_language: str = "en"` (key default-language); None gives the default
  - `mockups: Optional[MockupConfig] = None`, `screenshots: Optional[ScreenshotConfig] = None`
  - `@property def is_declared(self) -> bool`: True when interfaces is not empty
- `hscaffold.model.core.config.interface.gui.exception` re-exports SEInvalidGuiConfigException, SEGuiConfigInvalidDefaultLanguage, SEGuiConfigInvalidInterfaces, SEGuiConfigInvalidStates (file gui_config_exceptions.py)

`hscaffold.model.core.config.harness.config.config.HarnessConfig` gains, after `rules`: `gui: Optional[GuiConfig] = None`, with the validator `validate_gui` written like `validate_rules` (None stays None, any other value is left to GuiConfig). The keys `gui.capture` and `gui.adopt` are not fields yet and are refused as unknown keys.

### <a id="k03"></a>K03: Tests of the variant of a page request

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/spec/page/test_request.py`
- `tests/model/module/spec/page/test_enums.py`

**Done when:** `uv run ruff check tests/model/module/spec/page` passes, and `uv run pytest tests/model/module/spec/page -n 2` fails only because SpecPageVariant, the variant field and its exception do not exist yet.

**Brief:**

Write the tests of the new `variant` field of SpecPageRequest, before the code exists. Pin only the interface given with this task.

Specification: UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), alternative flows 1a (--variant list) and 1b (a batch file).
Rules: AGENT.md, sections Tests, Pydantic models, and Data and enums (each enums.py is mirrored by a test_enums.py with one TestEnums class).

- test_enums.py: the one value of SpecPageVariant.
- In the existing test_request.py, keep every test and extend the six model tests: the default is None, the text `list` and the member itself are accepted, the text is stripped, None stays None, and an unknown name, an empty string, a number and a bool raise SESpecPageRequestInvalidVariant, whose action names `list`. A request with a variant survives a round trip.

Interface (the tests and the code meet on it): `hscaffold.model.module.spec.page.enums`
- `@unique class SpecPageVariant(StrEnum)`: LIST = "list" (a list view)

`hscaffold.model.module.spec.page.request.SpecPageRequest` (exists, with kind, owner, title) gains, after `title`:
- `variant: Optional[SpecPageVariant] = None`, None for the kind's own template
- `validate_variant(cls, value: JsonValue) -> Optional[SpecPageVariant]`, mode before: None stays None, a member or its exact value stripped is accepted, anything else raises `SESpecPageRequestInvalidVariant`

`hscaffold.model.module.spec.page.exception` also re-exports `SESpecPageRequestInvalidVariant(SEInvalidSpecPageRequestException)`, in spec_page_request_exceptions.py, last by name.

### <a id="k04"></a>K04: Tests of the GUI templates and of their installation

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/screen/test_screen.py`
- `tests/module/spec/screen/test_folder.py`

**Done when:** `uv run ruff check tests/module/spec/screen` passes, and `uv run pytest tests/module/spec/screen/test_screen.py tests/module/spec/screen/test_folder.py -n 2` fails only because the module hscaffold.module.spec.screen and the gui key do not exist yet.

**Brief:**

~~~~text
Write the tests of the GUI screen templates and of their installation by `hscaffold spec init`, before the code exists. Pin only the interface given with this task. Keep the two files self-contained: no shared helpers.py, as other tasks write other files of this folder at the same time.

Specifications: UC-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), E-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), BR-F4-06 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md).
Rules: AGENT.md, section Tests. Examples: tests/module/spec/page/template/test_set.py, tests/module/spec/folder/test_render.py and test_init.py (TtyProbe of tests/module/lifecycle/tty.py, TerminalConsole(probe=probe)).

A harness.yaml with an interface is the minimal one of test_init.py plus:
```yaml
gui:
  interfaces:
  - name: backoffice
    kind: web
    devices: [desktop, mobile]
```

Cover:
- test_screen.py, class TestSpecScreenTemplate: the two entries in order with their id, file, target, kind and required sections; each shipped file exists and renders; the `## ` sections of each template, in order, are those of the interface; the States table header; no target and no id shared with SpecPageTemplate().entries(); is_declared, declared_entries and report for no gui key, an empty interfaces list and one interface; kinds; every branch of kind_for, with its exceptions and the exit code ExitCode.USAGE of SESpecInterfaceMissing.
- test_folder.py, class TestScreenFolder: with a web interface, spec init writes both GUI templates and records them in the manifest (acceptance criterion 1); with none, or an empty interfaces list, neither is written, the eighteen files of today are, and the output says the capability is off (criterion 2); with an override at .hscaffold/overrides/docs/specs/_templates/gui-screen.md that keeps `## States`, the override is written, and is still there after a second run (criterion 4); an override that drops `## States` raises SESpecTemplateSectionRemoved and writes nothing; a second run changes no file; removing the interface from harness.yaml then running again deletes no template file.

Interface (the tests and the code meet on it): Used as they are: `hscaffold.module.spec.page.template.template.SpecPageTemplate(folder: Optional[Path] = None, logger: Optional[Logger] = None)` with `entries() -> List[SpecTemplate]`, `templates() -> List[Template]`, `sections(text) -> List[str]`, `check_sections(template, text, source) -> None`, `text(root, specs_folder, kind, config) -> str`; `hscaffold.model.module.spec.kind.kind.SpecKind`; `hscaffold.model.core.config.harness.config.config.HarnessConfig`, whose new field `gui: Optional[GuiConfig]` has `interfaces: List[InterfaceConfig]` (each with `name: str` and `kind: InterfaceKind`) and the property `is_declared: bool`; `hscaffold.model.module.spec.page.enums.SpecPageVariant` (LIST = "list").

`hscaffold.module.spec.screen.screen`
- `class SpecScreenTemplate(SpecPageTemplate)`
  - `SECTION: ClassVar[str] = "spec-screen-templates"`, `KIND_CODE: ClassVar[str] = "s"`, `SCREEN_ID: ClassVar[str] = "gui-screen"`, `LIST_ID: ClassVar[str] = "gui-list"`
  - `def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`
  - `def is_declared(self, config: HarnessConfig) -> bool`: True when config.gui is set and declares an interface
  - `def declared_entries(self, config: HarnessConfig) -> List[SpecTemplate]`: entries() when declared, else []
  - `def report(self, config: HarnessConfig) -> str`: `Graphical interfaces: off, none is declared in harness.yaml.`, or `Graphical interfaces: backoffice (web), app (mobile). Make a screen page with hscaffold spec new s, and add --variant list for a list view.`
  - `def kinds(self, kind: SpecKind) -> List[SpecKind]`: two copies of the kind, its template being gui-screen then gui-list
  - `def kind_for(self, kind: SpecKind, variant: Optional[SpecPageVariant], config: HarnessConfig) -> SpecKind`: a kind other than `s` is returned unchanged with no variant, and raises SESpecPageRequestInvalid with one; the kind `s` raises SESpecInterfaceMissing when none is declared, else it is returned with the template gui-screen, or gui-list for SpecPageVariant.LIST

`hscaffold.module.spec.exception` also re-exports `SESpecInterfaceMissing(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`; its cause starts `No graphical interface declared` and its action names gui.interfaces in harness.yaml.

Section `spec-screen-templates` of app.yaml, two entries of version "1" and kind page, with required-sections ["## States"]:
- gui-screen: file pages/gui-screen.md, target _templates/gui-screen.md
- gui-list: file pages/gui-list.md, target _templates/gui-list.md

Sections of gui-screen, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Fields and columns, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.
Sections of gui-list, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Columns, ## Filters, ## Sorting, ## Bulk actions, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.
Both hold under ## States the table header `| State | What it shows | Personas | Entities | Entity states | Devices | Images | Source |`.

`hscaffold.module.spec.folder.folder.SpecFolder` keeps its constructor and gains the attribute `screen: SpecScreenTemplate`. `render(config)` also renders `screen.declared_entries(config)`, with the same override and section checks. `init()` prints `screen.report(config)` as an information line right after the preview, whether or not anything is left to write.
~~~~

### <a id="k05"></a>K05: Tests of spec new for a screen and its list variant

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/screen/test_creation.py`
- `tests/command/spec/test_variant.py`
- `tests/command/spec/variant/test_variant.py`

**Done when:** `uv run ruff check tests/module/spec/screen tests/command/spec` passes, and `uv run pytest tests/module/spec/screen/test_creation.py tests/command/spec/test_variant.py -n 2` fails only because the gui key, the GUI templates and the variant do not exist yet.

**Brief:**

~~~~text
Write the tests of the creation of a screen page, in the module and through the command line, before the code exists. Pin only the interface given with this task. Keep each file self-contained: no shared helpers.py, as other tasks write other files of these folders at the same time.

Specifications: UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), UC-F4-02 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md).
Rules: AGENT.md, section Tests. Examples: tests/module/spec/page/creation/helpers.py and tests/command/spec/test_new.py. The project of a test holds docs/specs/README.md, docs/specs/02-functional/README.md, docs/specs/02-functional/f06-customers/README.md and docs/specs/02-functional/f06-customers/screens/README.md, the last with a `## Contents` table (`| | ID | Page | Status |`).

A harness.yaml with an interface is the minimal one of those tests plus:
```yaml
gui:
  interfaces:
  - name: backoffice
    kind: web
```

Cover:
- test_creation.py, class TestScreenCreation: kind s, owner F6 gives S-F6-01, then S-F6-02, with the sections of the GUI screen template, `## States` included, and a Contents row (acceptance criterion 5); the list variant gives the sections of the list-view template and takes the next ID of the same series (criterion 7); with no interface, SESpecInterfaceMissing is raised, its exit code is USAGE, and a snapshot of the project is unchanged, the ID record included (criterion 6); the missing interface is reported before a missing owner folder; a variant with another kind raises SESpecPageRequestInvalid; a variant given with a batch file raises SESpecPageRequestInvalid; a batch object with "variant": "list" uses the list-view template; a project's override of _templates/gui-screen.md is used for the page; a business rule is still created in a project with no interface.
- test_variant.py, class TestSpecVariant: `spec new s --owner F6 --title "Customer list"` exits 0 and prints `S-F6-01 <path>` on one line; with no interface it exits 2, the output in lower case holds `no graphical interface declared`, and no file changes; `--variant list` gives a page with `## Columns`, `## Filters`, `## Sorting` and `## Bulk actions`; an unknown variant exits 2 and changes nothing; VARIANT_HELP is the pinned text.

Interface (the tests and the code meet on it): `hscaffold.model.module.spec.page.enums.SpecPageVariant(StrEnum)`: LIST = "list".
`hscaffold.model.module.spec.page.request.SpecPageRequest(kind: str, owner: Optional[str] = None, title: str, variant: Optional[SpecPageVariant] = None)`.
`hscaffold.module.spec.exception.SESpecInterfaceMissing(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`, its cause starting `No graphical interface declared`; `SESpecPageRequestInvalid` exists, with the exit code USAGE.

`hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)`: `KIND_CODE = "s"`, `kind_for(self, kind: SpecKind, variant: Optional[SpecPageVariant], config: HarnessConfig) -> SpecKind` (raises SESpecInterfaceMissing for `s` with no interface, SESpecPageRequestInvalid for a variant of another kind), and the inherited `text(root, specs_folder, kind, config) -> str`.

`hscaffold.module.spec.page.creation.SpecPageCreation` (exists; constructor unchanged) gains the attribute `screen: SpecScreenTemplate`, and:
- `create_all(self, requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]]`: for each request, before the lock, finds the kind, then calls `screen.kind_for(kind, request.variant, config)`, then `owner_folder`; a page of the kind `s` takes its text from `screen.text(...)`, every other kind from SpecPageTemplate as today
- `new(self, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str], variant: Optional[str] = None) -> ExitCode`: a variant given with a batch raises SESpecPageRequestInvalid, as an unknown variant does

`hscaffold.command.spec.spec.SpecCommand`:
- `VARIANT_HELP: ClassVar[str] = "Variant of a screen page: list for a list view."`
- `new(self, ctx, kind=None, owner=None, title=None, batch=None, folder=None, variant: Annotated[Optional[str], typer.Option("--variant", help=SpecCommand.VARIANT_HELP)] = None) -> None`, which passes the variant to SpecPageCreation.new

Sections of the screen page, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Fields and columns, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.
Sections of the list view, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Columns, ## Filters, ## Sorting, ## Bulk actions, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.
~~~~

### <a id="k06"></a>K06: Tests of spec check on GUI screen pages

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/screen/test_check.py`
- `tests/module/spec/check/structure/page/test_section.py`

**Done when:** `uv run ruff check tests/module/spec` passes, and `uv run pytest tests/module/spec/screen/test_check.py tests/module/spec/check/structure/page/test_section.py -n 2` fails only because the gui key, the GUI templates and the alternatives do not exist yet.

**Brief:**

~~~~text
Write the tests that a page made from a GUI template passes `hscaffold spec check`, before the code exists. Pin only the interface given with this task. Add no helpers.py in tests/module/spec/screen: other tasks write that folder at the same time.

Specifications: UC-F10-02, main flow step 6 and its acceptance criterion 6 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), UC-F4-03 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), BR-F4-03 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md).
Rules: AGENT.md, section Tests. Examples: tests/module/spec/check/helpers.py (CheckProject, which may be imported and whose `write` adds pages) and tests/module/spec/check/test_check.py.

A harness.yaml with an interface adds to the minimal one:
```yaml
gui:
  interfaces:
  - name: backoffice
    kind: web
```

Cover:
- In the existing test_section.py, keep every test and add: with alternatives, a page that fits an alternative has no finding; a page that fits none is judged against the headings that give the fewest findings, the first in order on a tie; a kind with no alternatives behaves as today.
- test_check.py, class TestScreenCheck: in a project with an interface, a filled GUI screen page and a filled list-view page pass the sections check; the same page without `## States` is reported as missing that section; a page that keeps the sections of the terminal screen template still passes; in a project with no interface, an S- page is judged by the terminal template only, so a GUI page is reported.

Interface (the tests and the code meet on it): `hscaffold.module.spec.check.structure.page.section.SpecSectionCheck` (exists):
- `def __init__(self, templates: Dict[str, List[str]], alternatives: Optional[Dict[str, List[List[str]]]] = None, logger: Optional[Logger] = None) -> None`: `alternatives` gives, by kind code, other lists of level-two headings a page of that kind may follow, {} when None
- `def check(self, tree: SpecTree) -> List[SpecFinding]`: a page is judged against `templates[code]` then each of `alternatives[code]`, and the findings kept are those of the list that gives the fewest, the first on a tie

`hscaffold.module.spec.check.check.SpecCheck` (exists; public methods and constructor unchanged) gains the attribute `screen: SpecScreenTemplate`. When `screen.is_declared(config)`, the kind `s` has the headings of gui-screen as its template, and those of gui-list then of the terminal template `screen` as its alternatives. Otherwise nothing changes.

`hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)`: `KIND_CODE = "s"`, `is_declared(self, config: HarnessConfig) -> bool`, `kinds(self, kind: SpecKind) -> List[SpecKind]` (the kind with the template gui-screen, then gui-list), and the inherited `text(root, specs_folder, kind, config) -> str` and `sections(text) -> List[str]`.

Sections of gui-screen, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Fields and columns, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.
Sections of gui-list, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Columns, ## Filters, ## Sorting, ## Bulk actions, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.
~~~~

### <a id="k07"></a>K07: Device and interface models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/interface/__init__.py`
- `src/hscaffold/model/core/config/interface/config.py`
- `src/hscaffold/model/core/config/interface/enums.py`
- `src/hscaffold/model/core/config/interface/exception/__init__.py`
- `src/hscaffold/model/core/config/interface/exception/interface_config_exceptions.py`
- `src/hscaffold/model/core/config/interface/device/__init__.py`
- `src/hscaffold/model/core/config/interface/device/config.py`
- `src/hscaffold/model/core/config/interface/device/exception/__init__.py`
- `src/hscaffold/model/core/config/interface/device/exception/device_config_exceptions.py`

**Done when:** `uv run pytest tests/model/core/config/interface/test_config.py tests/model/core/config/interface/test_enums.py tests/model/core/config/interface/device tests/convention -n 2`, `uv run ruff check src/hscaffold/model/core/config` and `uv run mypy src` pass.

**Brief:**

Write the models of one graphical interface and of one of its devices, with their enum and exceptions, exactly as the interface given with this task pins them. The tests exist in tests/model/core/config/interface/ (K01): make them pass without changing them.

Specifications: E-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md), UC-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), D38 (docs/specs/06-decisions/technical/d38-kebab-case-data-names.md).
Rules: AGENT.md, its first section (layers, models never log and import only hscaffold.model and hscaffold.core.exception, no @classmethod), Pydantic models, Exceptions, Messages, Docstrings. Follow src/hscaffold/model/core/config/rule/config.py and its exception/ package as the example.

Points to mind:
- HarnessSection.validate_keys, the before validator of the base, refuses a missing required key without naming the device, so validate_size must run first: a before model validator declared on the subclass does. Let a value that is no mapping, or a mapping with no text name, go through to the base checks.
- Never change the mapping given: copy it.
- Refuse a bool where a number is expected.
- The design-token path is checked for its form only: a model reads no file.

Interface (the tests and the code meet on it): Base used as it is: `hscaffold.model.core.config.harness_section.HarnessSection` (frozen, extra forbidden, kebab-case aliases, raises SEHarnessConfigUnknownKey, SEHarnessConfigMissingKey, SEHarnessConfigInvalidSection). Every exception below derives from its family base, and each family base from `hscaffold.model.core.config.harness.config.exception.SEInvalidHarnessConfigException` (attributes `cause` and `action`).

`hscaffold.model.core.config.interface.enums`
- `@unique class InterfaceKind(StrEnum)`: DESKTOP = "desktop", MOBILE = "mobile", WEB = "web"

`hscaffold.model.core.config.interface.device.config`
- `class DeviceConfig(HarnessSection)`
  - `SECTION: ClassVar[str] = "gui.interfaces.devices"`
  - `NAME_PATTERN: ClassVar[str] = r"^[A-Za-z0-9-]+$"`
  - `DEFAULTS_PX: ClassVar[Dict[str, Tuple[int, int]]]`: mobile (390, 844), tablet (768, 1024), desktop (1440, 900), in that order
  - `WIDTH_PX_MIN: ClassVar[int] = 1`, `HEIGHT_PX_MIN: ClassVar[int] = 1`
  - `name: str` (required), `width_px: int` (required, filled from DEFAULTS_PX for a default name), `height_px: int` (same), `scale_factor: float = 1.0` (greater than 0), `mobile: bool = False`
  - a `model_validator(mode="before")` named `validate_size` fills each missing or None size of a default name in a copy of the mapping, and raises SEDeviceConfigNoSize, naming the device, for another name with a missing size
- `hscaffold.model.core.config.interface.device.exception` re-exports SEInvalidDeviceConfigException, SEDeviceConfigInvalidHeightPx, SEDeviceConfigInvalidMobile, SEDeviceConfigInvalidName, SEDeviceConfigInvalidScaleFactor, SEDeviceConfigInvalidWidthPx, SEDeviceConfigNoSize (file device_config_exceptions.py)

`hscaffold.model.core.config.interface.config`
- `class InterfaceConfig(HarnessSection)`
  - `SECTION: ClassVar[str] = "gui.interfaces"`
  - `NAME_PATTERN: ClassVar[str] = r"^[A-Za-z0-9-]+$"`, `OWNER_PATTERN: ClassVar[str] = r"^(F[1-9][0-9]*|T[0-9]{2})$"`, `UNSAFE_PATH: ClassVar[re.Pattern[str]]` as in RulesConfig
  - `name: str` (required), `kind: InterfaceKind` (required)
  - `devices: List[DeviceConfig]`, default the three devices of DEFAULTS_PX in their order; an item is a mapping, a DeviceConfig or a bare name such as `mobile`, read as `{name: mobile}`; None gives the default; a value that is no list, an empty list or a repeated name is refused
  - `themes: List[str]`, default ["light", "dark"]; None gives the default; each a name of NAME_PATTERN, at least one, each once
  - `design_tokens: Optional[str] = None` (key design-tokens), a relative path without `..` or backslash, its existence not checked
  - `screens_owner: Optional[str] = None` (key screens-owner)
- `hscaffold.model.core.config.interface.exception` re-exports SEInvalidInterfaceConfigException, SEInterfaceConfigInvalidDesignTokens, SEInterfaceConfigInvalidDevices, SEInterfaceConfigInvalidKind, SEInterfaceConfigInvalidName, SEInterfaceConfigInvalidScreensOwner, SEInterfaceConfigInvalidThemes (file interface_config_exceptions.py)
- The cause of SEInterfaceConfigInvalidKind starts `Invalid gui.interfaces.kind: 'terminal'.` and its action names desktop, mobile and web.

### <a id="k09"></a>K09: The variant of a page request

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K10](#k10), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/page/enums.py`
- `src/hscaffold/model/module/spec/page/request.py`
- `src/hscaffold/model/module/spec/page/exception/__init__.py`
- `src/hscaffold/model/module/spec/page/exception/spec_page_request_exceptions.py`

**Done when:** `uv run pytest tests/model/module/spec tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/spec` and `uv run mypy src` pass.

**Brief:**

Add the optional variant to the page request model, with its enum and its exception, exactly as the interface given with this task pins them. The tests exist in tests/model/module/spec/page/ (K03): make them pass without changing them.

Specification: UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), alternative flows 1a and 1b.
Rules: AGENT.md, Pydantic models, Data and enums, Exceptions, Messages, Docstrings. Models never log. Add the field to the Attributes of the docstring of SpecPageRequest, and keep __all__ sorted. The model does not know which kind takes a variant: the module refuses that later.

Interface (the tests and the code meet on it): `hscaffold.model.module.spec.page.enums`
- `@unique class SpecPageVariant(StrEnum)`: LIST = "list" (a list view)

`hscaffold.model.module.spec.page.request.SpecPageRequest` (exists, with kind, owner, title) gains, after `title`:
- `variant: Optional[SpecPageVariant] = None`, None for the kind's own template
- `validate_variant(cls, value: JsonValue) -> Optional[SpecPageVariant]`, mode before: None stays None, a member or its exact value stripped is accepted, anything else raises `SESpecPageRequestInvalidVariant`

`hscaffold.model.module.spec.page.exception` also re-exports `SESpecPageRequestInvalidVariant(SEInvalidSpecPageRequestException)`, in spec_page_request_exceptions.py, last by name.

### <a id="k08"></a>K08: The gui section in HarnessConfig

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K07](#k07) | [K10](#k10), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/interface/gui/__init__.py`
- `src/hscaffold/model/core/config/interface/gui/config.py`
- `src/hscaffold/model/core/config/interface/gui/exception/__init__.py`
- `src/hscaffold/model/core/config/interface/gui/exception/gui_config_exceptions.py`
- `src/hscaffold/model/core/config/interface/picture/__init__.py`
- `src/hscaffold/model/core/config/interface/picture/config.py`
- `src/hscaffold/model/core/config/interface/picture/exception/__init__.py`
- `src/hscaffold/model/core/config/interface/picture/exception/picture_config_exceptions.py`
- `src/hscaffold/model/core/config/interface/picture/mockup/__init__.py`
- `src/hscaffold/model/core/config/interface/picture/mockup/config.py`
- `src/hscaffold/model/core/config/interface/picture/screenshot/__init__.py`
- `src/hscaffold/model/core/config/interface/picture/screenshot/config.py`
- `src/hscaffold/model/core/config/harness/config/config.py`

**Done when:** `uv run pytest tests/model/core/config tests/core/config tests/convention -n 2`, `uv run ruff check src/hscaffold/model/core/config` and `uv run mypy src` pass.

**Brief:**

Write the model of the `gui` section and of its picture folders, and add the section to HarnessConfig, exactly as the interface given with this task pins them. The tests exist in tests/model/core/config/interface/gui/, tests/model/core/config/interface/picture/ and tests/model/core/config/harness/config/ (K02): make them pass without changing them. InterfaceConfig and DeviceConfig exist (K07), in hscaffold.model.core.config.interface.config and hscaffold.model.core.config.interface.device.config.

Specifications: E-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md), UC-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), REQ-T01-02 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md).
Rules: AGENT.md, its first section, Pydantic models, Exceptions, Messages, Docstrings. Models never log. HarnessConfig.validate_rules and the `rules` field are the example of an optional section: update the Attributes of the HarnessConfig docstring too.
A harness.yaml with no gui key must load, dump and write back as it does today.

Interface (the tests and the code meet on it): Base used as it is: `hscaffold.model.core.config.harness_section.HarnessSection`. Every family base below derives from `hscaffold.model.core.config.harness.config.exception.SEInvalidHarnessConfigException` (attributes `cause` and `action`).

`hscaffold.model.core.config.interface.picture.config`
- `class PictureConfig(HarnessSection)`: `SECTION: ClassVar[str] = "gui"`, `UNSAFE_PATH: ClassVar[re.Pattern[str]]` as in RulesConfig, `folder: Optional[str] = None` (None means the default below the specifications folder); a relative path without `..` or backslash, stripped, not empty; the message names `cls.SECTION`, such as `Invalid gui.mockups.folder: '/x'.`
- `hscaffold.model.core.config.interface.picture.mockup.config`: `class MockupConfig(PictureConfig)`, `SECTION = "gui.mockups"`
- `hscaffold.model.core.config.interface.picture.screenshot.config`: `class ScreenshotConfig(PictureConfig)`, `SECTION = "gui.screenshots"`
- `hscaffold.model.core.config.interface.picture.exception` re-exports SEInvalidPictureConfigException, SEPictureConfigInvalidFolder (file picture_config_exceptions.py)

`hscaffold.model.core.config.interface.gui.config`
- `class GuiConfig(HarnessSection)`
  - `SECTION: ClassVar[str] = "gui"`, `STATE_PATTERN: ClassVar[str] = r"^[A-Za-z0-9-]+$"`, `LANGUAGE_PATTERN: ClassVar[str] = r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$"`
  - `interfaces: List[InterfaceConfig]`, default []; None gives []; a value that is no list, or two interfaces with the same name, raises SEGuiConfigInvalidInterfaces, the name in the message
  - `states: List[str]`, default ["normal", "empty", "loading", "error", "read-only", "offline"]; None gives the default; each a name of STATE_PATTERN, at least one, each once
  - `default_language: str = "en"` (key default-language); None gives the default
  - `mockups: Optional[MockupConfig] = None`, `screenshots: Optional[ScreenshotConfig] = None`
  - `@property def is_declared(self) -> bool`: True when interfaces is not empty
- `hscaffold.model.core.config.interface.gui.exception` re-exports SEInvalidGuiConfigException, SEGuiConfigInvalidDefaultLanguage, SEGuiConfigInvalidInterfaces, SEGuiConfigInvalidStates (file gui_config_exceptions.py)

`hscaffold.model.core.config.harness.config.config.HarnessConfig` gains, after `rules`: `gui: Optional[GuiConfig] = None`, with the validator `validate_gui` written like `validate_rules` (None stays None, any other value is left to GuiConfig). The keys `gui.capture` and `gui.adopt` are not fields yet and are refused as unknown keys.

### <a id="k10"></a>K10: The GUI screen and list-view templates

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K08](#k08), [K09](#k09) | [K11](#k11), [K12](#k12), [K14](#k14), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/app.yaml`
- `src/hscaffold/conf/templates/spec/pages/gui-screen.md`
- `src/hscaffold/conf/templates/spec/pages/gui-list.md`
- `src/hscaffold/module/spec/screen/__init__.py`
- `src/hscaffold/module/spec/screen/screen.py`
- `src/hscaffold/module/spec/exception/__init__.py`
- `src/hscaffold/module/spec/exception/spec_errors.py`

**Done when:** `uv run pytest tests/module/spec/screen/test_screen.py tests/module/spec/page/template tests/module/spec/page/kind tests/core/config/app tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec` and `uv run mypy src` pass.

**Brief:**

Ship the two GUI templates, list them in their own section of app.yaml, and write the class that reads them and says whether the project declares an interface. The tests exist in tests/module/spec/screen/test_screen.py (K04): make them pass without changing them. The change of SpecFolder in the interface is another task's: leave folder.py alone.

Specifications: UC-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), UC-F10-02, main flow steps 4 and 5 and flow 1a (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), E-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), D56 (docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md), I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md).
Rules: AGENT.md, its first section (layers, loggers: call super().__init__ without the logger and store your own), Logging, Exceptions, Messages, Docstrings.

- app.yaml: add the top-level section `spec-screen-templates` right after `spec-templates`, with a `templates` list. Change no other section: the eighteen entries of spec-templates stay as they are.
- The templates follow src/hscaffold/conf/templates/spec/pages/screen.md: a title, the status line, the paragraph on copying the file, then each section with one hint in italics. Under `## States`, put the table header, its separator row and one hint row, and say in the hint: one row per state of `gui.states`, the personas and what each sees differently, the devices, `images` as generated or `none: <reason>` only for a state a person never sees, and `source` as specified or drawn. No relative link, as the page is copied to another folder, and no double braces, which the renderer reads as a variable.
- SESpecInterfaceMissing goes in spec_errors.py in name order, and in the sorted __all__.
- kind_for makes its copies with model_copy, and logs at ERROR before each raise.

Interface (the tests and the code meet on it): Used as they are: `hscaffold.module.spec.page.template.template.SpecPageTemplate(folder: Optional[Path] = None, logger: Optional[Logger] = None)` with `entries() -> List[SpecTemplate]`, `templates() -> List[Template]`, `sections(text) -> List[str]`, `check_sections(template, text, source) -> None`, `text(root, specs_folder, kind, config) -> str`; `hscaffold.model.module.spec.kind.kind.SpecKind`; `hscaffold.model.core.config.harness.config.config.HarnessConfig`, whose new field `gui: Optional[GuiConfig]` has `interfaces: List[InterfaceConfig]` (each with `name: str` and `kind: InterfaceKind`) and the property `is_declared: bool`; `hscaffold.model.module.spec.page.enums.SpecPageVariant` (LIST = "list").

`hscaffold.module.spec.screen.screen`
- `class SpecScreenTemplate(SpecPageTemplate)`
  - `SECTION: ClassVar[str] = "spec-screen-templates"`, `KIND_CODE: ClassVar[str] = "s"`, `SCREEN_ID: ClassVar[str] = "gui-screen"`, `LIST_ID: ClassVar[str] = "gui-list"`
  - `def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`
  - `def is_declared(self, config: HarnessConfig) -> bool`: True when config.gui is set and declares an interface
  - `def declared_entries(self, config: HarnessConfig) -> List[SpecTemplate]`: entries() when declared, else []
  - `def report(self, config: HarnessConfig) -> str`: `Graphical interfaces: off, none is declared in harness.yaml.`, or `Graphical interfaces: backoffice (web), app (mobile). Make a screen page with hscaffold spec new s, and add --variant list for a list view.`
  - `def kinds(self, kind: SpecKind) -> List[SpecKind]`: two copies of the kind, its template being gui-screen then gui-list
  - `def kind_for(self, kind: SpecKind, variant: Optional[SpecPageVariant], config: HarnessConfig) -> SpecKind`: a kind other than `s` is returned unchanged with no variant, and raises SESpecPageRequestInvalid with one; the kind `s` raises SESpecInterfaceMissing when none is declared, else it is returned with the template gui-screen, or gui-list for SpecPageVariant.LIST

`hscaffold.module.spec.exception` also re-exports `SESpecInterfaceMissing(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`; its cause starts `No graphical interface declared` and its action names gui.interfaces in harness.yaml.

Section `spec-screen-templates` of app.yaml, two entries of version "1" and kind page, with required-sections ["## States"]:
- gui-screen: file pages/gui-screen.md, target _templates/gui-screen.md
- gui-list: file pages/gui-list.md, target _templates/gui-list.md

Sections of gui-screen, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Fields and columns, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.
Sections of gui-list, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Columns, ## Filters, ## Sorting, ## Bulk actions, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.
Both hold under ## States the table header `| State | What it shows | Personas | Entities | Entity states | Devices | Images | Source |`.

`hscaffold.module.spec.folder.folder.SpecFolder` keeps its constructor and gains the attribute `screen: SpecScreenTemplate`. `render(config)` also renders `screen.declared_entries(config)`, with the same override and section checks. `init()` prints `screen.report(config)` as an information line right after the preview, whether or not anything is left to write.

### <a id="k15"></a>K15: READMEs of the configuration and specification models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K08](#k08), [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/model/core/config/.graphify/`
- `src/hscaffold/model/module/spec/README.md`
- `src/hscaffold/model/module/spec/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` print nothing.

**Brief:**

Update two READMEs for the code this ticket adds, with the `readme` skill, and redraw their graphs (TKT-29, docs/harness/rules/tkt-29.md).

Specifications to link: E-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md), UC-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md).

- src/hscaffold/model/core/config/README.md: add the folder interface/ (InterfaceConfig, InterfaceKind), interface/device/, interface/gui/ and interface/picture/ to the entity table, the structure, the table of keys with their rules and defaults, the exceptions table and the diagram. Say that gui is optional, that declaring an interface is the switch of the capability, that a default device name takes its size from the model, and that gui.capture and gui.adopt are refused until the tickets that read them add them. Give a short YAML example.
- src/hscaffold/model/module/spec/README.md: add SpecPageVariant, the variant field of SpecPageRequest and its exception.
Read the code before you write: every name, default and message comes from it. Plain British English, no em dash.

### <a id="k11"></a>K11: spec init installs the GUI templates and reports the capability

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K04](#k04), [K10](#k10) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/folder/folder.py`

**Done when:** `uv run pytest tests/module/spec/screen/test_folder.py tests/module/spec/folder tests/command/spec/test_init.py tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/folder` and `uv run mypy src` pass.

**Brief:**

Make `hscaffold spec init` install the two GUI templates when an interface is declared, and say whether the capability is on or off. The tests exist in tests/module/spec/screen/test_folder.py (K04): make them pass without changing them, and keep those of tests/module/spec/folder/ passing. SpecScreenTemplate and the templates exist (K10).

Specifications: UC-F10-01, main flow steps 5 and 6 and flow 5a (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), BR-F4-06 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md), REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md).
Rules: AGENT.md, Logging, Docstrings, File shape.

- In render, the entries are those of the shipped set plus screen.declared_entries(config), and the renderer is given the templates of both sets, the GUI ones only when an interface is declared. The override, the section check and the sort then apply to all of them unchanged.
- In init, print screen.report(config) with console.line(LineKind.INFORMATION, ...) right after the preview is displayed, before the up-to-date return.
- Never delete a template when the interface is removed: it is left as it is.
- Update the class docstring's Attributes.

Interface (the tests and the code meet on it): Used as it is, `hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)`: `__init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`, `is_declared(self, config: HarnessConfig) -> bool`, `declared_entries(self, config: HarnessConfig) -> List[SpecTemplate]` (entries() when declared, else []), `report(self, config: HarnessConfig) -> str` (`Graphical interfaces: off, none is declared in harness.yaml.`, or `Graphical interfaces: backoffice (web), app (mobile). Make a screen page with hscaffold spec new s, and add --variant list for a list view.`), and the inherited `templates() -> List[Template]` and `check_sections(template, text, source) -> None`. Its two entries are gui-screen (target _templates/gui-screen.md) and gui-list (target _templates/gui-list.md), both with required-sections ["## States"].

`hscaffold.module.spec.folder.folder.SpecFolder(SpecFlow)`:
- `__init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, assume_yes: bool = False, template: Optional[SpecPageTemplate] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`, unchanged; it also sets the attribute `screen: SpecScreenTemplate`
- `render(self, config: HarnessConfig) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`: also renders `screen.declared_entries(config)`, with the same override and section checks; raises SESpecTemplateSectionRemoved for an override that drops `## States`
- `init(self) -> ExitCode`: prints `screen.report(config)` as an information line right after the preview, whether or not anything is left to write

### <a id="k12"></a>K12: spec new makes a GUI screen page

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K10](#k10) | [K13](#k13), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/page/creation.py`

**Done when:** `uv run pytest tests/module/spec/screen/test_creation.py tests/module/spec/page tests/command/spec/test_new.py tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/page` and `uv run mypy src` pass.

**Brief:**

Make SpecPageCreation use the GUI templates for the kind `s`, refuse it when no interface is declared, and take a variant. The tests exist in tests/module/spec/screen/test_creation.py (K05): make them pass without changing them, and keep those of tests/module/spec/page/creation/ passing. SpecScreenTemplate, SESpecInterfaceMissing and SpecPageVariant exist (K09, K10). The command line is another task's: leave command/ alone.

Specifications: UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), UC-F4-02 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md).
Rules: AGENT.md, Logging, Exceptions, Messages, Docstrings (Raises lists every exception, Attributes the new attribute).

- Every refusal stays before the lock, so that nothing is written and no ID is taken. The capability is checked before the owner folder (main flow step 2 before step 3).
- In _page_texts, the template is self.screen when the kind's code is SpecScreenTemplate.KIND_CODE, else a SpecPageTemplate, as today.
- In _requests, pass the variant to SpecPageRequest, whose refusal is already turned into SESpecPageRequestInvalid: have the action also name --variant list. SpecPageRequest.model_validate already reads a variant from a batch object.

Interface (the tests and the code meet on it): `hscaffold.model.module.spec.page.enums.SpecPageVariant(StrEnum)`: LIST = "list".
`hscaffold.model.module.spec.page.request.SpecPageRequest(kind: str, owner: Optional[str] = None, title: str, variant: Optional[SpecPageVariant] = None)`.
`hscaffold.module.spec.exception.SESpecInterfaceMissing(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`, its cause starting `No graphical interface declared`; `SESpecPageRequestInvalid` exists, with the exit code USAGE.

`hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)`: `KIND_CODE = "s"`, `kind_for(self, kind: SpecKind, variant: Optional[SpecPageVariant], config: HarnessConfig) -> SpecKind` (raises SESpecInterfaceMissing for `s` with no interface, SESpecPageRequestInvalid for a variant of another kind), and the inherited `text(root, specs_folder, kind, config) -> str`.

`hscaffold.module.spec.page.creation.SpecPageCreation` (exists; constructor unchanged) gains the attribute `screen: SpecScreenTemplate`, and:
- `create_all(self, requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]]`: for each request, before the lock, finds the kind, then calls `screen.kind_for(kind, request.variant, config)`, then `owner_folder`; a page of the kind `s` takes its text from `screen.text(...)`, every other kind from SpecPageTemplate as today
- `new(self, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str], variant: Optional[str] = None) -> ExitCode`: a variant given with a batch raises SESpecPageRequestInvalid, as an unknown variant does

`hscaffold.command.spec.spec.SpecCommand`:
- `VARIANT_HELP: ClassVar[str] = "Variant of a screen page: list for a list view."`
- `new(self, ctx, kind=None, owner=None, title=None, batch=None, folder=None, variant: Annotated[Optional[str], typer.Option("--variant", help=SpecCommand.VARIANT_HELP)] = None) -> None`, which passes the variant to SpecPageCreation.new

Sections of the screen page, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Fields and columns, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.
Sections of the list view, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Columns, ## Filters, ## Sorting, ## Bulk actions, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.

### <a id="k14"></a>K14: spec check accepts the GUI screen pages

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K10](#k10) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/check/check.py`
- `src/hscaffold/module/spec/check/structure/page/section.py`

**Done when:** `uv run pytest tests/module/spec/screen/test_check.py tests/module/spec/check tests/command/spec/test_check.py tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/check` and `uv run mypy src` pass.

**Brief:**

Make `hscaffold spec check` judge an S- page against the GUI templates when an interface is declared. The tests exist in tests/module/spec/screen/test_check.py and tests/module/spec/check/structure/page/test_section.py (K06): make them pass without changing them, and keep those of tests/module/spec/check/ passing. SpecScreenTemplate exists (K10).

Specifications: UC-F10-02, main flow step 6 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), UC-F4-03 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), BR-F4-03 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md).
Rules: AGENT.md, Logging, Docstrings, File shape.

A screen page does not say which template it was made from, and a screen and a list view share the ID series S-F&lt;n>-NN, so the check keeps the template that fits the page best. The terminal template stays an alternative, so that the screen pages written before the interface was declared still pass. The check parses no States table: that is T3.12.

Interface (the tests and the code meet on it): `hscaffold.module.spec.check.structure.page.section.SpecSectionCheck` (exists):
- `def __init__(self, templates: Dict[str, List[str]], alternatives: Optional[Dict[str, List[List[str]]]] = None, logger: Optional[Logger] = None) -> None`: `alternatives` gives, by kind code, other lists of level-two headings a page of that kind may follow, {} when None
- `def check(self, tree: SpecTree) -> List[SpecFinding]`: a page is judged against `templates[code]` then each of `alternatives[code]`, and the findings kept are those of the list that gives the fewest, the first on a tie

`hscaffold.module.spec.check.check.SpecCheck` (exists; public methods and constructor unchanged) gains the attribute `screen: SpecScreenTemplate`. When `screen.is_declared(config)`, the kind `s` has the headings of gui-screen as its template, and those of gui-list then of the terminal template `screen` as its alternatives. Otherwise nothing changes.

`hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)`: `KIND_CODE = "s"`, `is_declared(self, config: HarnessConfig) -> bool`, `kinds(self, kind: SpecKind) -> List[SpecKind]` (the kind with the template gui-screen, then gui-list), and the inherited `text(root, specs_folder, kind, config) -> str` and `sections(text) -> List[str]`.

Sections of gui-screen, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Fields and columns, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.
Sections of gui-list, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Columns, ## Filters, ## Sorting, ## Bulk actions, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.

### <a id="k17"></a>K17: README of the engine's data folder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K10](#k10) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/README.md`
- `src/hscaffold/conf/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` prints nothing.

**Brief:**

Update src/hscaffold/conf/README.md for the new section and templates, with the `readme` skill, and redraw its graph, or keep the line that says why there is none (TKT-29, docs/harness/rules/tkt-29.md).

Specifications to link: D56 (docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md), UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md).

Add the section `spec-screen-templates` of app.yaml to the table of the sections, after `spec-templates`, with its reader src/hscaffold/module/spec/screen/screen.py, and say that templates/spec/pages/gui-screen.md and gui-list.md are installed only in a project that declares a graphical interface. Correct any count of sections or templates the page gives. Plain British English, no em dash.

### <a id="k13"></a>K13: The --variant option of spec new

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K05](#k05), [K12](#k12) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/spec/spec.py`

**Done when:** `uv run pytest tests/command/spec tests/convention -n 2`, `uv run ruff check src/hscaffold/command/spec` and `uv run mypy src` pass.

**Brief:**

Add the option `--variant` to `hscaffold spec new` and pass it to SpecPageCreation.new, which takes it already (K12). The tests exist in tests/command/spec/test_variant.py (K05): make them pass without changing them, and keep the other tests of tests/command/spec/ passing.

Specifications: UC-F10-02, Trigger and Commands and configuration (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md).
Rules: AGENT.md, its first section: a command class holds no logic (no branch, loop, try, with or comprehension). Update the docstrings: the Attributes of the class, the Args of new, its usage line, and the exit code 2 for a screen with no graphical interface declared or an unknown variant. Leave the other help texts as they are, since tests pin them.

Interface (the tests and the code meet on it): `hscaffold.module.spec.page.creation.SpecPageCreation` (exists, constructor unchanged): `new(self, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str], variant: Optional[str] = None) -> ExitCode`. A variant given with a batch, an unknown variant, or a variant of a kind other than `s` raises SESpecPageRequestInvalid (exit code 2); the kind `s` with no interface declared raises SESpecInterfaceMissing (exit code 2), whose cause starts `No graphical interface declared`.

`hscaffold.command.spec.spec.SpecCommand`:
- `VARIANT_HELP: ClassVar[str] = "Variant of a screen page: list for a list view."`
- `new(self, ctx, kind=None, owner=None, title=None, batch=None, folder=None, variant: Annotated[Optional[str], typer.Option("--variant", help=SpecCommand.VARIANT_HELP)] = None) -> None`, which passes the variant to SpecPageCreation.new
- the sub-commands registered stay init, new and check, in that order

### <a id="k16"></a>K16: README of the specifications module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K11](#k11), [K12](#k12), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/README.md`
- `src/hscaffold/module/spec/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec` prints nothing.

**Brief:**

Update src/hscaffold/module/spec/README.md for the GUI screens, with the `readme` skill, and redraw its graph (TKT-29, docs/harness/rules/tkt-29.md).

Specifications to link: UC-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), E-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), BR-F4-06 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md).

Cover: the status note (T3.09); the folder screen/ and SpecScreenTemplate in the structure and in the table of classes; the two templates and their sections in the table of the shipped set, installed only when gui.interfaces declares an interface; the line spec init prints on the capability; spec new s, its refusal with exit code 2 when no interface is declared, and --variant list, in the creation flow and its diagram; how spec check picks the template a screen page fits best; SESpecInterfaceMissing in the table of errors; the override of a GUI template, which must keep `## States`. Say that the mock-ups, the screenshots and their checks come with T3.10, T3.11 and T3.12.
Read the code before you write: every name, message and exit code comes from it. Plain British English, no em dash.

### <a id="k18"></a>K18: README of the command layer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.

**Brief:**

Update src/hscaffold/command/README.md for the option `--variant` of `hscaffold spec new`, with the `readme` skill, and redraw its graph (TKT-29, docs/harness/rules/tkt-29.md).

Specifications to link: UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md).

In the text on the `spec` group, its options, the usage examples and the exit codes of `spec new`, say: `hscaffold spec new s --owner F6 --title "Customer list" --variant list` makes a list view, `s` needs a graphical interface declared under gui.interfaces, and exit code 2 covers a missing interface and an unknown variant. Say that `spec init` also installs the GUI templates when an interface is declared. Read src/hscaffold/command/spec/spec.py before you write. Plain British English, no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the device and interface models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/interface/test_config.py",
      "tests/model/core/config/interface/test_enums.py",
      "tests/model/core/config/interface/device/test_config.py"
    ],
    "brief": "Write the tests of the two models that describe one graphical interface of harness.yaml, before the code exists. Pin only the interface given with this task.\n\nSpecifications: E-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md), UC-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md).\nRules: AGENT.md, sections Tests and Pydantic models (the six tests of every model: test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Follow tests/model/core/config/rule/test_config.py and tests/model/core/config/git/test_enums.py as examples.\n\nCover:\n- test_enums.py, class TestEnums: the three values of InterfaceKind and their uniqueness.\n- device/test_config.py, class TestDeviceConfig: the six tests; each default name gets its size when no size is given; a default name keeps a size given explicitly; a device with no width-px or no height-px whose name is not a default one raises SEDeviceConfigNoSize, whose message holds the device name; a bool, zero, a negative number or a string is refused as a size; the raw mapping passed in is not changed.\n- test_config.py, class TestInterfaceConfig: the six tests; a web interface with the devices [desktop, mobile] holds both devices with their sizes (acceptance criterion 1); kind: terminal raises SEInterfaceConfigInvalidKind, whose message names gui.interfaces.kind and whose action names web, mobile and desktop (criterion 3); the key design-tokens is not refused as a credential; an absolute path, a path with .. or a backslash is refused as design-tokens; screens-owner accepts F6 and T01 and refuses X1; a repeated device name and an empty device list are refused.\nUse the kebab-case keys of the file (width-px, design-tokens) in the raw data, since the models are read by alias.\n\nInterface (the tests and the code meet on it): Base used as it is: `hscaffold.model.core.config.harness_section.HarnessSection` (frozen, extra forbidden, kebab-case aliases, raises SEHarnessConfigUnknownKey, SEHarnessConfigMissingKey, SEHarnessConfigInvalidSection). Every exception below derives from its family base, and each family base from `hscaffold.model.core.config.harness.config.exception.SEInvalidHarnessConfigException` (attributes `cause` and `action`).\n\n`hscaffold.model.core.config.interface.enums`\n- `@unique class InterfaceKind(StrEnum)`: DESKTOP = \"desktop\", MOBILE = \"mobile\", WEB = \"web\"\n\n`hscaffold.model.core.config.interface.device.config`\n- `class DeviceConfig(HarnessSection)`\n  - `SECTION: ClassVar[str] = \"gui.interfaces.devices\"`\n  - `NAME_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9-]+$\"`\n  - `DEFAULTS_PX: ClassVar[Dict[str, Tuple[int, int]]]`: mobile (390, 844), tablet (768, 1024), desktop (1440, 900), in that order\n  - `WIDTH_PX_MIN: ClassVar[int] = 1`, `HEIGHT_PX_MIN: ClassVar[int] = 1`\n  - `name: str` (required), `width_px: int` (required, filled from DEFAULTS_PX for a default name), `height_px: int` (same), `scale_factor: float = 1.0` (greater than 0), `mobile: bool = False`\n  - a `model_validator(mode=\"before\")` named `validate_size` fills each missing or None size of a default name in a copy of the mapping, and raises SEDeviceConfigNoSize, naming the device, for another name with a missing size\n- `hscaffold.model.core.config.interface.device.exception` re-exports SEInvalidDeviceConfigException, SEDeviceConfigInvalidHeightPx, SEDeviceConfigInvalidMobile, SEDeviceConfigInvalidName, SEDeviceConfigInvalidScaleFactor, SEDeviceConfigInvalidWidthPx, SEDeviceConfigNoSize (file device_config_exceptions.py)\n\n`hscaffold.model.core.config.interface.config`\n- `class InterfaceConfig(HarnessSection)`\n  - `SECTION: ClassVar[str] = \"gui.interfaces\"`\n  - `NAME_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9-]+$\"`, `OWNER_PATTERN: ClassVar[str] = r\"^(F[1-9][0-9]*|T[0-9]{2})$\"`, `UNSAFE_PATH: ClassVar[re.Pattern[str]]` as in RulesConfig\n  - `name: str` (required), `kind: InterfaceKind` (required)\n  - `devices: List[DeviceConfig]`, default the three devices of DEFAULTS_PX in their order; an item is a mapping, a DeviceConfig or a bare name such as `mobile`, read as `{name: mobile}`; None gives the default; a value that is no list, an empty list or a repeated name is refused\n  - `themes: List[str]`, default [\"light\", \"dark\"]; None gives the default; each a name of NAME_PATTERN, at least one, each once\n  - `design_tokens: Optional[str] = None` (key design-tokens), a relative path without `..` or backslash, its existence not checked\n  - `screens_owner: Optional[str] = None` (key screens-owner)\n- `hscaffold.model.core.config.interface.exception` re-exports SEInvalidInterfaceConfigException, SEInterfaceConfigInvalidDesignTokens, SEInterfaceConfigInvalidDevices, SEInterfaceConfigInvalidKind, SEInterfaceConfigInvalidName, SEInterfaceConfigInvalidScreensOwner, SEInterfaceConfigInvalidThemes (file interface_config_exceptions.py)\n- The cause of SEInterfaceConfigInvalidKind starts `Invalid gui.interfaces.kind: 'terminal'.` and its action names desktop, mobile and web.",
    "done_when": "`uv run ruff check tests/model/core/config/interface` passes, and `uv run pytest tests/model/core/config/interface/test_config.py tests/model/core/config/interface/test_enums.py tests/model/core/config/interface/device -n 2` fails only because the modules of the interface do not exist yet.",
    "interface": "Base used as it is: `hscaffold.model.core.config.harness_section.HarnessSection` (frozen, extra forbidden, kebab-case aliases, raises SEHarnessConfigUnknownKey, SEHarnessConfigMissingKey, SEHarnessConfigInvalidSection). Every exception below derives from its family base, and each family base from `hscaffold.model.core.config.harness.config.exception.SEInvalidHarnessConfigException` (attributes `cause` and `action`).\n\n`hscaffold.model.core.config.interface.enums`\n- `@unique class InterfaceKind(StrEnum)`: DESKTOP = \"desktop\", MOBILE = \"mobile\", WEB = \"web\"\n\n`hscaffold.model.core.config.interface.device.config`\n- `class DeviceConfig(HarnessSection)`\n  - `SECTION: ClassVar[str] = \"gui.interfaces.devices\"`\n  - `NAME_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9-]+$\"`\n  - `DEFAULTS_PX: ClassVar[Dict[str, Tuple[int, int]]]`: mobile (390, 844), tablet (768, 1024), desktop (1440, 900), in that order\n  - `WIDTH_PX_MIN: ClassVar[int] = 1`, `HEIGHT_PX_MIN: ClassVar[int] = 1`\n  - `name: str` (required), `width_px: int` (required, filled from DEFAULTS_PX for a default name), `height_px: int` (same), `scale_factor: float = 1.0` (greater than 0), `mobile: bool = False`\n  - a `model_validator(mode=\"before\")` named `validate_size` fills each missing or None size of a default name in a copy of the mapping, and raises SEDeviceConfigNoSize, naming the device, for another name with a missing size\n- `hscaffold.model.core.config.interface.device.exception` re-exports SEInvalidDeviceConfigException, SEDeviceConfigInvalidHeightPx, SEDeviceConfigInvalidMobile, SEDeviceConfigInvalidName, SEDeviceConfigInvalidScaleFactor, SEDeviceConfigInvalidWidthPx, SEDeviceConfigNoSize (file device_config_exceptions.py)\n\n`hscaffold.model.core.config.interface.config`\n- `class InterfaceConfig(HarnessSection)`\n  - `SECTION: ClassVar[str] = \"gui.interfaces\"`\n  - `NAME_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9-]+$\"`, `OWNER_PATTERN: ClassVar[str] = r\"^(F[1-9][0-9]*|T[0-9]{2})$\"`, `UNSAFE_PATH: ClassVar[re.Pattern[str]]` as in RulesConfig\n  - `name: str` (required), `kind: InterfaceKind` (required)\n  - `devices: List[DeviceConfig]`, default the three devices of DEFAULTS_PX in their order; an item is a mapping, a DeviceConfig or a bare name such as `mobile`, read as `{name: mobile}`; None gives the default; a value that is no list, an empty list or a repeated name is refused\n  - `themes: List[str]`, default [\"light\", \"dark\"]; None gives the default; each a name of NAME_PATTERN, at least one, each once\n  - `design_tokens: Optional[str] = None` (key design-tokens), a relative path without `..` or backslash, its existence not checked\n  - `screens_owner: Optional[str] = None` (key screens-owner)\n- `hscaffold.model.core.config.interface.exception` re-exports SEInvalidInterfaceConfigException, SEInterfaceConfigInvalidDesignTokens, SEInterfaceConfigInvalidDevices, SEInterfaceConfigInvalidKind, SEInterfaceConfigInvalidName, SEInterfaceConfigInvalidScreensOwner, SEInterfaceConfigInvalidThemes (file interface_config_exceptions.py)\n- The cause of SEInterfaceConfigInvalidKind starts `Invalid gui.interfaces.kind: 'terminal'.` and its action names desktop, mobile and web.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the gui section of harness.yaml",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/interface/gui/test_config.py",
      "tests/model/core/config/interface/picture/test_config.py",
      "tests/model/core/config/interface/picture/mockup/test_config.py",
      "tests/model/core/config/interface/picture/screenshot/test_config.py",
      "tests/model/core/config/harness/config/test_config.py"
    ],
    "brief": "Write the tests of the `gui` section as a whole and of its place in HarnessConfig, before the code exists. Pin only the interface given with this task.\n\nSpecifications: E-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md), UC-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), REQ-T01-02 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md), I-T01-02 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).\nRules: AGENT.md, sections Tests and Pydantic models (the six tests of every model).\n\nCover:\n- gui/test_config.py, class TestGuiConfig: the six tests; is_declared is False for no interface and True for one; two interfaces with the same name are refused and the name is in the message; the default states in order; a bad language code is refused.\n- picture/test_config.py (TestPictureConfig), picture/mockup/test_config.py (TestMockupConfig), picture/screenshot/test_config.py (TestScreenshotConfig): the folder rule on the base, and for each subclass its SECTION and that an invalid folder names that section in the message. The six model tests on each subclass.\n- In the existing tests/model/core/config/harness/config/test_config.py, keep every test and: add `gui` last in test_the_fields_follow_the_order_of_the_file; a config without gui has gui None and dumps no gui key with exclude_none; a gui of one web interface with the devices [desktop, mobile] becomes a GuiConfig holding both (acceptance criterion 1); gui: null stays None; kind: terminal and a custom device with no size are refused with their own exceptions through HarnessConfig.model_validate (criterion 3); a config with gui survives a dump and a load.\nThe device and interface models are written by another task: use them only through raw mappings and these names: hscaffold.model.core.config.interface.config.InterfaceConfig, hscaffold.model.core.config.interface.exception.SEInterfaceConfigInvalidKind, hscaffold.model.core.config.interface.device.exception.SEDeviceConfigNoSize.\n\nInterface (the tests and the code meet on it): Base used as it is: `hscaffold.model.core.config.harness_section.HarnessSection`. Every family base below derives from `hscaffold.model.core.config.harness.config.exception.SEInvalidHarnessConfigException` (attributes `cause` and `action`).\n\n`hscaffold.model.core.config.interface.picture.config`\n- `class PictureConfig(HarnessSection)`: `SECTION: ClassVar[str] = \"gui\"`, `UNSAFE_PATH: ClassVar[re.Pattern[str]]` as in RulesConfig, `folder: Optional[str] = None` (None means the default below the specifications folder); a relative path without `..` or backslash, stripped, not empty; the message names `cls.SECTION`, such as `Invalid gui.mockups.folder: '/x'.`\n- `hscaffold.model.core.config.interface.picture.mockup.config`: `class MockupConfig(PictureConfig)`, `SECTION = \"gui.mockups\"`\n- `hscaffold.model.core.config.interface.picture.screenshot.config`: `class ScreenshotConfig(PictureConfig)`, `SECTION = \"gui.screenshots\"`\n- `hscaffold.model.core.config.interface.picture.exception` re-exports SEInvalidPictureConfigException, SEPictureConfigInvalidFolder (file picture_config_exceptions.py)\n\n`hscaffold.model.core.config.interface.gui.config`\n- `class GuiConfig(HarnessSection)`\n  - `SECTION: ClassVar[str] = \"gui\"`, `STATE_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9-]+$\"`, `LANGUAGE_PATTERN: ClassVar[str] = r\"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$\"`\n  - `interfaces: List[InterfaceConfig]`, default []; None gives []; a value that is no list, or two interfaces with the same name, raises SEGuiConfigInvalidInterfaces, the name in the message\n  - `states: List[str]`, default [\"normal\", \"empty\", \"loading\", \"error\", \"read-only\", \"offline\"]; None gives the default; each a name of STATE_PATTERN, at least one, each once\n  - `default_language: str = \"en\"` (key default-language); None gives the default\n  - `mockups: Optional[MockupConfig] = None`, `screenshots: Optional[ScreenshotConfig] = None`\n  - `@property def is_declared(self) -> bool`: True when interfaces is not empty\n- `hscaffold.model.core.config.interface.gui.exception` re-exports SEInvalidGuiConfigException, SEGuiConfigInvalidDefaultLanguage, SEGuiConfigInvalidInterfaces, SEGuiConfigInvalidStates (file gui_config_exceptions.py)\n\n`hscaffold.model.core.config.harness.config.config.HarnessConfig` gains, after `rules`: `gui: Optional[GuiConfig] = None`, with the validator `validate_gui` written like `validate_rules` (None stays None, any other value is left to GuiConfig). The keys `gui.capture` and `gui.adopt` are not fields yet and are refused as unknown keys.",
    "done_when": "`uv run ruff check tests/model/core/config` passes, and `uv run pytest tests/model/core/config/interface/gui tests/model/core/config/interface/picture tests/model/core/config/harness/config -n 2` fails only because the new modules and the field gui do not exist yet.",
    "interface": "Base used as it is: `hscaffold.model.core.config.harness_section.HarnessSection`. Every family base below derives from `hscaffold.model.core.config.harness.config.exception.SEInvalidHarnessConfigException` (attributes `cause` and `action`).\n\n`hscaffold.model.core.config.interface.picture.config`\n- `class PictureConfig(HarnessSection)`: `SECTION: ClassVar[str] = \"gui\"`, `UNSAFE_PATH: ClassVar[re.Pattern[str]]` as in RulesConfig, `folder: Optional[str] = None` (None means the default below the specifications folder); a relative path without `..` or backslash, stripped, not empty; the message names `cls.SECTION`, such as `Invalid gui.mockups.folder: '/x'.`\n- `hscaffold.model.core.config.interface.picture.mockup.config`: `class MockupConfig(PictureConfig)`, `SECTION = \"gui.mockups\"`\n- `hscaffold.model.core.config.interface.picture.screenshot.config`: `class ScreenshotConfig(PictureConfig)`, `SECTION = \"gui.screenshots\"`\n- `hscaffold.model.core.config.interface.picture.exception` re-exports SEInvalidPictureConfigException, SEPictureConfigInvalidFolder (file picture_config_exceptions.py)\n\n`hscaffold.model.core.config.interface.gui.config`\n- `class GuiConfig(HarnessSection)`\n  - `SECTION: ClassVar[str] = \"gui\"`, `STATE_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9-]+$\"`, `LANGUAGE_PATTERN: ClassVar[str] = r\"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$\"`\n  - `interfaces: List[InterfaceConfig]`, default []; None gives []; a value that is no list, or two interfaces with the same name, raises SEGuiConfigInvalidInterfaces, the name in the message\n  - `states: List[str]`, default [\"normal\", \"empty\", \"loading\", \"error\", \"read-only\", \"offline\"]; None gives the default; each a name of STATE_PATTERN, at least one, each once\n  - `default_language: str = \"en\"` (key default-language); None gives the default\n  - `mockups: Optional[MockupConfig] = None`, `screenshots: Optional[ScreenshotConfig] = None`\n  - `@property def is_declared(self) -> bool`: True when interfaces is not empty\n- `hscaffold.model.core.config.interface.gui.exception` re-exports SEInvalidGuiConfigException, SEGuiConfigInvalidDefaultLanguage, SEGuiConfigInvalidInterfaces, SEGuiConfigInvalidStates (file gui_config_exceptions.py)\n\n`hscaffold.model.core.config.harness.config.config.HarnessConfig` gains, after `rules`: `gui: Optional[GuiConfig] = None`, with the validator `validate_gui` written like `validate_rules` (None stays None, any other value is left to GuiConfig). The keys `gui.capture` and `gui.adopt` are not fields yet and are refused as unknown keys.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the variant of a page request",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/spec/page/test_request.py",
      "tests/model/module/spec/page/test_enums.py"
    ],
    "brief": "Write the tests of the new `variant` field of SpecPageRequest, before the code exists. Pin only the interface given with this task.\n\nSpecification: UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), alternative flows 1a (--variant list) and 1b (a batch file).\nRules: AGENT.md, sections Tests, Pydantic models, and Data and enums (each enums.py is mirrored by a test_enums.py with one TestEnums class).\n\n- test_enums.py: the one value of SpecPageVariant.\n- In the existing test_request.py, keep every test and extend the six model tests: the default is None, the text `list` and the member itself are accepted, the text is stripped, None stays None, and an unknown name, an empty string, a number and a bool raise SESpecPageRequestInvalidVariant, whose action names `list`. A request with a variant survives a round trip.\n\nInterface (the tests and the code meet on it): `hscaffold.model.module.spec.page.enums`\n- `@unique class SpecPageVariant(StrEnum)`: LIST = \"list\" (a list view)\n\n`hscaffold.model.module.spec.page.request.SpecPageRequest` (exists, with kind, owner, title) gains, after `title`:\n- `variant: Optional[SpecPageVariant] = None`, None for the kind's own template\n- `validate_variant(cls, value: JsonValue) -> Optional[SpecPageVariant]`, mode before: None stays None, a member or its exact value stripped is accepted, anything else raises `SESpecPageRequestInvalidVariant`\n\n`hscaffold.model.module.spec.page.exception` also re-exports `SESpecPageRequestInvalidVariant(SEInvalidSpecPageRequestException)`, in spec_page_request_exceptions.py, last by name.",
    "done_when": "`uv run ruff check tests/model/module/spec/page` passes, and `uv run pytest tests/model/module/spec/page -n 2` fails only because SpecPageVariant, the variant field and its exception do not exist yet.",
    "interface": "`hscaffold.model.module.spec.page.enums`\n- `@unique class SpecPageVariant(StrEnum)`: LIST = \"list\" (a list view)\n\n`hscaffold.model.module.spec.page.request.SpecPageRequest` (exists, with kind, owner, title) gains, after `title`:\n- `variant: Optional[SpecPageVariant] = None`, None for the kind's own template\n- `validate_variant(cls, value: JsonValue) -> Optional[SpecPageVariant]`, mode before: None stays None, a member or its exact value stripped is accepted, anything else raises `SESpecPageRequestInvalidVariant`\n\n`hscaffold.model.module.spec.page.exception` also re-exports `SESpecPageRequestInvalidVariant(SEInvalidSpecPageRequestException)`, in spec_page_request_exceptions.py, last by name.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the GUI templates and of their installation",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/screen/test_screen.py",
      "tests/module/spec/screen/test_folder.py"
    ],
    "brief": "Write the tests of the GUI screen templates and of their installation by `hscaffold spec init`, before the code exists. Pin only the interface given with this task. Keep the two files self-contained: no shared helpers.py, as other tasks write other files of this folder at the same time.\n\nSpecifications: UC-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), E-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), BR-F4-06 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md).\nRules: AGENT.md, section Tests. Examples: tests/module/spec/page/template/test_set.py, tests/module/spec/folder/test_render.py and test_init.py (TtyProbe of tests/module/lifecycle/tty.py, TerminalConsole(probe=probe)).\n\nA harness.yaml with an interface is the minimal one of test_init.py plus:\n```yaml\ngui:\n  interfaces:\n  - name: backoffice\n    kind: web\n    devices: [desktop, mobile]\n```\n\nCover:\n- test_screen.py, class TestSpecScreenTemplate: the two entries in order with their id, file, target, kind and required sections; each shipped file exists and renders; the `## ` sections of each template, in order, are those of the interface; the States table header; no target and no id shared with SpecPageTemplate().entries(); is_declared, declared_entries and report for no gui key, an empty interfaces list and one interface; kinds; every branch of kind_for, with its exceptions and the exit code ExitCode.USAGE of SESpecInterfaceMissing.\n- test_folder.py, class TestScreenFolder: with a web interface, spec init writes both GUI templates and records them in the manifest (acceptance criterion 1); with none, or an empty interfaces list, neither is written, the eighteen files of today are, and the output says the capability is off (criterion 2); with an override at .hscaffold/overrides/docs/specs/_templates/gui-screen.md that keeps `## States`, the override is written, and is still there after a second run (criterion 4); an override that drops `## States` raises SESpecTemplateSectionRemoved and writes nothing; a second run changes no file; removing the interface from harness.yaml then running again deletes no template file.\n\nInterface (the tests and the code meet on it): Used as they are: `hscaffold.module.spec.page.template.template.SpecPageTemplate(folder: Optional[Path] = None, logger: Optional[Logger] = None)` with `entries() -> List[SpecTemplate]`, `templates() -> List[Template]`, `sections(text) -> List[str]`, `check_sections(template, text, source) -> None`, `text(root, specs_folder, kind, config) -> str`; `hscaffold.model.module.spec.kind.kind.SpecKind`; `hscaffold.model.core.config.harness.config.config.HarnessConfig`, whose new field `gui: Optional[GuiConfig]` has `interfaces: List[InterfaceConfig]` (each with `name: str` and `kind: InterfaceKind`) and the property `is_declared: bool`; `hscaffold.model.module.spec.page.enums.SpecPageVariant` (LIST = \"list\").\n\n`hscaffold.module.spec.screen.screen`\n- `class SpecScreenTemplate(SpecPageTemplate)`\n  - `SECTION: ClassVar[str] = \"spec-screen-templates\"`, `KIND_CODE: ClassVar[str] = \"s\"`, `SCREEN_ID: ClassVar[str] = \"gui-screen\"`, `LIST_ID: ClassVar[str] = \"gui-list\"`\n  - `def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`\n  - `def is_declared(self, config: HarnessConfig) -> bool`: True when config.gui is set and declares an interface\n  - `def declared_entries(self, config: HarnessConfig) -> List[SpecTemplate]`: entries() when declared, else []\n  - `def report(self, config: HarnessConfig) -> str`: `Graphical interfaces: off, none is declared in harness.yaml.`, or `Graphical interfaces: backoffice (web), app (mobile). Make a screen page with hscaffold spec new s, and add --variant list for a list view.`\n  - `def kinds(self, kind: SpecKind) -> List[SpecKind]`: two copies of the kind, its template being gui-screen then gui-list\n  - `def kind_for(self, kind: SpecKind, variant: Optional[SpecPageVariant], config: HarnessConfig) -> SpecKind`: a kind other than `s` is returned unchanged with no variant, and raises SESpecPageRequestInvalid with one; the kind `s` raises SESpecInterfaceMissing when none is declared, else it is returned with the template gui-screen, or gui-list for SpecPageVariant.LIST\n\n`hscaffold.module.spec.exception` also re-exports `SESpecInterfaceMissing(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`; its cause starts `No graphical interface declared` and its action names gui.interfaces in harness.yaml.\n\nSection `spec-screen-templates` of app.yaml, two entries of version \"1\" and kind page, with required-sections [\"## States\"]:\n- gui-screen: file pages/gui-screen.md, target _templates/gui-screen.md\n- gui-list: file pages/gui-list.md, target _templates/gui-list.md\n\nSections of gui-screen, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Fields and columns, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.\nSections of gui-list, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Columns, ## Filters, ## Sorting, ## Bulk actions, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.\nBoth hold under ## States the table header `| State | What it shows | Personas | Entities | Entity states | Devices | Images | Source |`.\n\n`hscaffold.module.spec.folder.folder.SpecFolder` keeps its constructor and gains the attribute `screen: SpecScreenTemplate`. `render(config)` also renders `screen.declared_entries(config)`, with the same override and section checks. `init()` prints `screen.report(config)` as an information line right after the preview, whether or not anything is left to write.",
    "done_when": "`uv run ruff check tests/module/spec/screen` passes, and `uv run pytest tests/module/spec/screen/test_screen.py tests/module/spec/screen/test_folder.py -n 2` fails only because the module hscaffold.module.spec.screen and the gui key do not exist yet.",
    "interface": "Used as they are: `hscaffold.module.spec.page.template.template.SpecPageTemplate(folder: Optional[Path] = None, logger: Optional[Logger] = None)` with `entries() -> List[SpecTemplate]`, `templates() -> List[Template]`, `sections(text) -> List[str]`, `check_sections(template, text, source) -> None`, `text(root, specs_folder, kind, config) -> str`; `hscaffold.model.module.spec.kind.kind.SpecKind`; `hscaffold.model.core.config.harness.config.config.HarnessConfig`, whose new field `gui: Optional[GuiConfig]` has `interfaces: List[InterfaceConfig]` (each with `name: str` and `kind: InterfaceKind`) and the property `is_declared: bool`; `hscaffold.model.module.spec.page.enums.SpecPageVariant` (LIST = \"list\").\n\n`hscaffold.module.spec.screen.screen`\n- `class SpecScreenTemplate(SpecPageTemplate)`\n  - `SECTION: ClassVar[str] = \"spec-screen-templates\"`, `KIND_CODE: ClassVar[str] = \"s\"`, `SCREEN_ID: ClassVar[str] = \"gui-screen\"`, `LIST_ID: ClassVar[str] = \"gui-list\"`\n  - `def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`\n  - `def is_declared(self, config: HarnessConfig) -> bool`: True when config.gui is set and declares an interface\n  - `def declared_entries(self, config: HarnessConfig) -> List[SpecTemplate]`: entries() when declared, else []\n  - `def report(self, config: HarnessConfig) -> str`: `Graphical interfaces: off, none is declared in harness.yaml.`, or `Graphical interfaces: backoffice (web), app (mobile). Make a screen page with hscaffold spec new s, and add --variant list for a list view.`\n  - `def kinds(self, kind: SpecKind) -> List[SpecKind]`: two copies of the kind, its template being gui-screen then gui-list\n  - `def kind_for(self, kind: SpecKind, variant: Optional[SpecPageVariant], config: HarnessConfig) -> SpecKind`: a kind other than `s` is returned unchanged with no variant, and raises SESpecPageRequestInvalid with one; the kind `s` raises SESpecInterfaceMissing when none is declared, else it is returned with the template gui-screen, or gui-list for SpecPageVariant.LIST\n\n`hscaffold.module.spec.exception` also re-exports `SESpecInterfaceMissing(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`; its cause starts `No graphical interface declared` and its action names gui.interfaces in harness.yaml.\n\nSection `spec-screen-templates` of app.yaml, two entries of version \"1\" and kind page, with required-sections [\"## States\"]:\n- gui-screen: file pages/gui-screen.md, target _templates/gui-screen.md\n- gui-list: file pages/gui-list.md, target _templates/gui-list.md\n\nSections of gui-screen, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Fields and columns, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.\nSections of gui-list, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Columns, ## Filters, ## Sorting, ## Bulk actions, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.\nBoth hold under ## States the table header `| State | What it shows | Personas | Entities | Entity states | Devices | Images | Source |`.\n\n`hscaffold.module.spec.folder.folder.SpecFolder` keeps its constructor and gains the attribute `screen: SpecScreenTemplate`. `render(config)` also renders `screen.declared_entries(config)`, with the same override and section checks. `init()` prints `screen.report(config)` as an information line right after the preview, whether or not anything is left to write.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of spec new for a screen and its list variant",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/screen/test_creation.py",
      "tests/command/spec/test_variant.py",
      "tests/command/spec/variant/test_variant.py"
    ],
    "brief": "Write the tests of the creation of a screen page, in the module and through the command line, before the code exists. Pin only the interface given with this task. Keep each file self-contained: no shared helpers.py, as other tasks write other files of these folders at the same time.\n\nSpecifications: UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), UC-F4-02 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md).\nRules: AGENT.md, section Tests. Examples: tests/module/spec/page/creation/helpers.py and tests/command/spec/test_new.py. The project of a test holds docs/specs/README.md, docs/specs/02-functional/README.md, docs/specs/02-functional/f06-customers/README.md and docs/specs/02-functional/f06-customers/screens/README.md, the last with a `## Contents` table (`| | ID | Page | Status |`).\n\nA harness.yaml with an interface is the minimal one of those tests plus:\n```yaml\ngui:\n  interfaces:\n  - name: backoffice\n    kind: web\n```\n\nCover:\n- test_creation.py, class TestScreenCreation: kind s, owner F6 gives S-F6-01, then S-F6-02, with the sections of the GUI screen template, `## States` included, and a Contents row (acceptance criterion 5); the list variant gives the sections of the list-view template and takes the next ID of the same series (criterion 7); with no interface, SESpecInterfaceMissing is raised, its exit code is USAGE, and a snapshot of the project is unchanged, the ID record included (criterion 6); the missing interface is reported before a missing owner folder; a variant with another kind raises SESpecPageRequestInvalid; a variant given with a batch file raises SESpecPageRequestInvalid; a batch object with \"variant\": \"list\" uses the list-view template; a project's override of _templates/gui-screen.md is used for the page; a business rule is still created in a project with no interface.\n- test_variant.py, class TestSpecVariant: `spec new s --owner F6 --title \"Customer list\"` exits 0 and prints `S-F6-01 <path>` on one line; with no interface it exits 2, the output in lower case holds `no graphical interface declared`, and no file changes; `--variant list` gives a page with `## Columns`, `## Filters`, `## Sorting` and `## Bulk actions`; an unknown variant exits 2 and changes nothing; VARIANT_HELP is the pinned text.\n\nInterface (the tests and the code meet on it): `hscaffold.model.module.spec.page.enums.SpecPageVariant(StrEnum)`: LIST = \"list\".\n`hscaffold.model.module.spec.page.request.SpecPageRequest(kind: str, owner: Optional[str] = None, title: str, variant: Optional[SpecPageVariant] = None)`.\n`hscaffold.module.spec.exception.SESpecInterfaceMissing(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`, its cause starting `No graphical interface declared`; `SESpecPageRequestInvalid` exists, with the exit code USAGE.\n\n`hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)`: `KIND_CODE = \"s\"`, `kind_for(self, kind: SpecKind, variant: Optional[SpecPageVariant], config: HarnessConfig) -> SpecKind` (raises SESpecInterfaceMissing for `s` with no interface, SESpecPageRequestInvalid for a variant of another kind), and the inherited `text(root, specs_folder, kind, config) -> str`.\n\n`hscaffold.module.spec.page.creation.SpecPageCreation` (exists; constructor unchanged) gains the attribute `screen: SpecScreenTemplate`, and:\n- `create_all(self, requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]]`: for each request, before the lock, finds the kind, then calls `screen.kind_for(kind, request.variant, config)`, then `owner_folder`; a page of the kind `s` takes its text from `screen.text(...)`, every other kind from SpecPageTemplate as today\n- `new(self, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str], variant: Optional[str] = None) -> ExitCode`: a variant given with a batch raises SESpecPageRequestInvalid, as an unknown variant does\n\n`hscaffold.command.spec.spec.SpecCommand`:\n- `VARIANT_HELP: ClassVar[str] = \"Variant of a screen page: list for a list view.\"`\n- `new(self, ctx, kind=None, owner=None, title=None, batch=None, folder=None, variant: Annotated[Optional[str], typer.Option(\"--variant\", help=SpecCommand.VARIANT_HELP)] = None) -> None`, which passes the variant to SpecPageCreation.new\n\nSections of the screen page, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Fields and columns, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.\nSections of the list view, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Columns, ## Filters, ## Sorting, ## Bulk actions, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.",
    "done_when": "`uv run ruff check tests/module/spec/screen tests/command/spec` passes, and `uv run pytest tests/module/spec/screen/test_creation.py tests/command/spec/test_variant.py -n 2` fails only because the gui key, the GUI templates and the variant do not exist yet.",
    "interface": "`hscaffold.model.module.spec.page.enums.SpecPageVariant(StrEnum)`: LIST = \"list\".\n`hscaffold.model.module.spec.page.request.SpecPageRequest(kind: str, owner: Optional[str] = None, title: str, variant: Optional[SpecPageVariant] = None)`.\n`hscaffold.module.spec.exception.SESpecInterfaceMissing(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`, its cause starting `No graphical interface declared`; `SESpecPageRequestInvalid` exists, with the exit code USAGE.\n\n`hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)`: `KIND_CODE = \"s\"`, `kind_for(self, kind: SpecKind, variant: Optional[SpecPageVariant], config: HarnessConfig) -> SpecKind` (raises SESpecInterfaceMissing for `s` with no interface, SESpecPageRequestInvalid for a variant of another kind), and the inherited `text(root, specs_folder, kind, config) -> str`.\n\n`hscaffold.module.spec.page.creation.SpecPageCreation` (exists; constructor unchanged) gains the attribute `screen: SpecScreenTemplate`, and:\n- `create_all(self, requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]]`: for each request, before the lock, finds the kind, then calls `screen.kind_for(kind, request.variant, config)`, then `owner_folder`; a page of the kind `s` takes its text from `screen.text(...)`, every other kind from SpecPageTemplate as today\n- `new(self, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str], variant: Optional[str] = None) -> ExitCode`: a variant given with a batch raises SESpecPageRequestInvalid, as an unknown variant does\n\n`hscaffold.command.spec.spec.SpecCommand`:\n- `VARIANT_HELP: ClassVar[str] = \"Variant of a screen page: list for a list view.\"`\n- `new(self, ctx, kind=None, owner=None, title=None, batch=None, folder=None, variant: Annotated[Optional[str], typer.Option(\"--variant\", help=SpecCommand.VARIANT_HELP)] = None) -> None`, which passes the variant to SpecPageCreation.new\n\nSections of the screen page, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Fields and columns, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.\nSections of the list view, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Columns, ## Filters, ## Sorting, ## Bulk actions, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of spec check on GUI screen pages",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/screen/test_check.py",
      "tests/module/spec/check/structure/page/test_section.py"
    ],
    "brief": "Write the tests that a page made from a GUI template passes `hscaffold spec check`, before the code exists. Pin only the interface given with this task. Add no helpers.py in tests/module/spec/screen: other tasks write that folder at the same time.\n\nSpecifications: UC-F10-02, main flow step 6 and its acceptance criterion 6 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), UC-F4-03 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), BR-F4-03 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md).\nRules: AGENT.md, section Tests. Examples: tests/module/spec/check/helpers.py (CheckProject, which may be imported and whose `write` adds pages) and tests/module/spec/check/test_check.py.\n\nA harness.yaml with an interface adds to the minimal one:\n```yaml\ngui:\n  interfaces:\n  - name: backoffice\n    kind: web\n```\n\nCover:\n- In the existing test_section.py, keep every test and add: with alternatives, a page that fits an alternative has no finding; a page that fits none is judged against the headings that give the fewest findings, the first in order on a tie; a kind with no alternatives behaves as today.\n- test_check.py, class TestScreenCheck: in a project with an interface, a filled GUI screen page and a filled list-view page pass the sections check; the same page without `## States` is reported as missing that section; a page that keeps the sections of the terminal screen template still passes; in a project with no interface, an S- page is judged by the terminal template only, so a GUI page is reported.\n\nInterface (the tests and the code meet on it): `hscaffold.module.spec.check.structure.page.section.SpecSectionCheck` (exists):\n- `def __init__(self, templates: Dict[str, List[str]], alternatives: Optional[Dict[str, List[List[str]]]] = None, logger: Optional[Logger] = None) -> None`: `alternatives` gives, by kind code, other lists of level-two headings a page of that kind may follow, {} when None\n- `def check(self, tree: SpecTree) -> List[SpecFinding]`: a page is judged against `templates[code]` then each of `alternatives[code]`, and the findings kept are those of the list that gives the fewest, the first on a tie\n\n`hscaffold.module.spec.check.check.SpecCheck` (exists; public methods and constructor unchanged) gains the attribute `screen: SpecScreenTemplate`. When `screen.is_declared(config)`, the kind `s` has the headings of gui-screen as its template, and those of gui-list then of the terminal template `screen` as its alternatives. Otherwise nothing changes.\n\n`hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)`: `KIND_CODE = \"s\"`, `is_declared(self, config: HarnessConfig) -> bool`, `kinds(self, kind: SpecKind) -> List[SpecKind]` (the kind with the template gui-screen, then gui-list), and the inherited `text(root, specs_folder, kind, config) -> str` and `sections(text) -> List[str]`.\n\nSections of gui-screen, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Fields and columns, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.\nSections of gui-list, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Columns, ## Filters, ## Sorting, ## Bulk actions, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.",
    "done_when": "`uv run ruff check tests/module/spec` passes, and `uv run pytest tests/module/spec/screen/test_check.py tests/module/spec/check/structure/page/test_section.py -n 2` fails only because the gui key, the GUI templates and the alternatives do not exist yet.",
    "interface": "`hscaffold.module.spec.check.structure.page.section.SpecSectionCheck` (exists):\n- `def __init__(self, templates: Dict[str, List[str]], alternatives: Optional[Dict[str, List[List[str]]]] = None, logger: Optional[Logger] = None) -> None`: `alternatives` gives, by kind code, other lists of level-two headings a page of that kind may follow, {} when None\n- `def check(self, tree: SpecTree) -> List[SpecFinding]`: a page is judged against `templates[code]` then each of `alternatives[code]`, and the findings kept are those of the list that gives the fewest, the first on a tie\n\n`hscaffold.module.spec.check.check.SpecCheck` (exists; public methods and constructor unchanged) gains the attribute `screen: SpecScreenTemplate`. When `screen.is_declared(config)`, the kind `s` has the headings of gui-screen as its template, and those of gui-list then of the terminal template `screen` as its alternatives. Otherwise nothing changes.\n\n`hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)`: `KIND_CODE = \"s\"`, `is_declared(self, config: HarnessConfig) -> bool`, `kinds(self, kind: SpecKind) -> List[SpecKind]` (the kind with the template gui-screen, then gui-list), and the inherited `text(root, specs_folder, kind, config) -> str` and `sections(text) -> List[str]`.\n\nSections of gui-screen, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Fields and columns, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.\nSections of gui-list, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Columns, ## Filters, ## Sorting, ## Bulk actions, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Device and interface models",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/core/config/interface/__init__.py",
      "src/hscaffold/model/core/config/interface/config.py",
      "src/hscaffold/model/core/config/interface/enums.py",
      "src/hscaffold/model/core/config/interface/exception/__init__.py",
      "src/hscaffold/model/core/config/interface/exception/interface_config_exceptions.py",
      "src/hscaffold/model/core/config/interface/device/__init__.py",
      "src/hscaffold/model/core/config/interface/device/config.py",
      "src/hscaffold/model/core/config/interface/device/exception/__init__.py",
      "src/hscaffold/model/core/config/interface/device/exception/device_config_exceptions.py"
    ],
    "brief": "Write the models of one graphical interface and of one of its devices, with their enum and exceptions, exactly as the interface given with this task pins them. The tests exist in tests/model/core/config/interface/ (K01): make them pass without changing them.\n\nSpecifications: E-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md), UC-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), D38 (docs/specs/06-decisions/technical/d38-kebab-case-data-names.md).\nRules: AGENT.md, its first section (layers, models never log and import only hscaffold.model and hscaffold.core.exception, no @classmethod), Pydantic models, Exceptions, Messages, Docstrings. Follow src/hscaffold/model/core/config/rule/config.py and its exception/ package as the example.\n\nPoints to mind:\n- HarnessSection.validate_keys, the before validator of the base, refuses a missing required key without naming the device, so validate_size must run first: a before model validator declared on the subclass does. Let a value that is no mapping, or a mapping with no text name, go through to the base checks.\n- Never change the mapping given: copy it.\n- Refuse a bool where a number is expected.\n- The design-token path is checked for its form only: a model reads no file.\n\nInterface (the tests and the code meet on it): Base used as it is: `hscaffold.model.core.config.harness_section.HarnessSection` (frozen, extra forbidden, kebab-case aliases, raises SEHarnessConfigUnknownKey, SEHarnessConfigMissingKey, SEHarnessConfigInvalidSection). Every exception below derives from its family base, and each family base from `hscaffold.model.core.config.harness.config.exception.SEInvalidHarnessConfigException` (attributes `cause` and `action`).\n\n`hscaffold.model.core.config.interface.enums`\n- `@unique class InterfaceKind(StrEnum)`: DESKTOP = \"desktop\", MOBILE = \"mobile\", WEB = \"web\"\n\n`hscaffold.model.core.config.interface.device.config`\n- `class DeviceConfig(HarnessSection)`\n  - `SECTION: ClassVar[str] = \"gui.interfaces.devices\"`\n  - `NAME_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9-]+$\"`\n  - `DEFAULTS_PX: ClassVar[Dict[str, Tuple[int, int]]]`: mobile (390, 844), tablet (768, 1024), desktop (1440, 900), in that order\n  - `WIDTH_PX_MIN: ClassVar[int] = 1`, `HEIGHT_PX_MIN: ClassVar[int] = 1`\n  - `name: str` (required), `width_px: int` (required, filled from DEFAULTS_PX for a default name), `height_px: int` (same), `scale_factor: float = 1.0` (greater than 0), `mobile: bool = False`\n  - a `model_validator(mode=\"before\")` named `validate_size` fills each missing or None size of a default name in a copy of the mapping, and raises SEDeviceConfigNoSize, naming the device, for another name with a missing size\n- `hscaffold.model.core.config.interface.device.exception` re-exports SEInvalidDeviceConfigException, SEDeviceConfigInvalidHeightPx, SEDeviceConfigInvalidMobile, SEDeviceConfigInvalidName, SEDeviceConfigInvalidScaleFactor, SEDeviceConfigInvalidWidthPx, SEDeviceConfigNoSize (file device_config_exceptions.py)\n\n`hscaffold.model.core.config.interface.config`\n- `class InterfaceConfig(HarnessSection)`\n  - `SECTION: ClassVar[str] = \"gui.interfaces\"`\n  - `NAME_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9-]+$\"`, `OWNER_PATTERN: ClassVar[str] = r\"^(F[1-9][0-9]*|T[0-9]{2})$\"`, `UNSAFE_PATH: ClassVar[re.Pattern[str]]` as in RulesConfig\n  - `name: str` (required), `kind: InterfaceKind` (required)\n  - `devices: List[DeviceConfig]`, default the three devices of DEFAULTS_PX in their order; an item is a mapping, a DeviceConfig or a bare name such as `mobile`, read as `{name: mobile}`; None gives the default; a value that is no list, an empty list or a repeated name is refused\n  - `themes: List[str]`, default [\"light\", \"dark\"]; None gives the default; each a name of NAME_PATTERN, at least one, each once\n  - `design_tokens: Optional[str] = None` (key design-tokens), a relative path without `..` or backslash, its existence not checked\n  - `screens_owner: Optional[str] = None` (key screens-owner)\n- `hscaffold.model.core.config.interface.exception` re-exports SEInvalidInterfaceConfigException, SEInterfaceConfigInvalidDesignTokens, SEInterfaceConfigInvalidDevices, SEInterfaceConfigInvalidKind, SEInterfaceConfigInvalidName, SEInterfaceConfigInvalidScreensOwner, SEInterfaceConfigInvalidThemes (file interface_config_exceptions.py)\n- The cause of SEInterfaceConfigInvalidKind starts `Invalid gui.interfaces.kind: 'terminal'.` and its action names desktop, mobile and web.",
    "done_when": "`uv run pytest tests/model/core/config/interface/test_config.py tests/model/core/config/interface/test_enums.py tests/model/core/config/interface/device tests/convention -n 2`, `uv run ruff check src/hscaffold/model/core/config` and `uv run mypy src` pass.",
    "interface": "Base used as it is: `hscaffold.model.core.config.harness_section.HarnessSection` (frozen, extra forbidden, kebab-case aliases, raises SEHarnessConfigUnknownKey, SEHarnessConfigMissingKey, SEHarnessConfigInvalidSection). Every exception below derives from its family base, and each family base from `hscaffold.model.core.config.harness.config.exception.SEInvalidHarnessConfigException` (attributes `cause` and `action`).\n\n`hscaffold.model.core.config.interface.enums`\n- `@unique class InterfaceKind(StrEnum)`: DESKTOP = \"desktop\", MOBILE = \"mobile\", WEB = \"web\"\n\n`hscaffold.model.core.config.interface.device.config`\n- `class DeviceConfig(HarnessSection)`\n  - `SECTION: ClassVar[str] = \"gui.interfaces.devices\"`\n  - `NAME_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9-]+$\"`\n  - `DEFAULTS_PX: ClassVar[Dict[str, Tuple[int, int]]]`: mobile (390, 844), tablet (768, 1024), desktop (1440, 900), in that order\n  - `WIDTH_PX_MIN: ClassVar[int] = 1`, `HEIGHT_PX_MIN: ClassVar[int] = 1`\n  - `name: str` (required), `width_px: int` (required, filled from DEFAULTS_PX for a default name), `height_px: int` (same), `scale_factor: float = 1.0` (greater than 0), `mobile: bool = False`\n  - a `model_validator(mode=\"before\")` named `validate_size` fills each missing or None size of a default name in a copy of the mapping, and raises SEDeviceConfigNoSize, naming the device, for another name with a missing size\n- `hscaffold.model.core.config.interface.device.exception` re-exports SEInvalidDeviceConfigException, SEDeviceConfigInvalidHeightPx, SEDeviceConfigInvalidMobile, SEDeviceConfigInvalidName, SEDeviceConfigInvalidScaleFactor, SEDeviceConfigInvalidWidthPx, SEDeviceConfigNoSize (file device_config_exceptions.py)\n\n`hscaffold.model.core.config.interface.config`\n- `class InterfaceConfig(HarnessSection)`\n  - `SECTION: ClassVar[str] = \"gui.interfaces\"`\n  - `NAME_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9-]+$\"`, `OWNER_PATTERN: ClassVar[str] = r\"^(F[1-9][0-9]*|T[0-9]{2})$\"`, `UNSAFE_PATH: ClassVar[re.Pattern[str]]` as in RulesConfig\n  - `name: str` (required), `kind: InterfaceKind` (required)\n  - `devices: List[DeviceConfig]`, default the three devices of DEFAULTS_PX in their order; an item is a mapping, a DeviceConfig or a bare name such as `mobile`, read as `{name: mobile}`; None gives the default; a value that is no list, an empty list or a repeated name is refused\n  - `themes: List[str]`, default [\"light\", \"dark\"]; None gives the default; each a name of NAME_PATTERN, at least one, each once\n  - `design_tokens: Optional[str] = None` (key design-tokens), a relative path without `..` or backslash, its existence not checked\n  - `screens_owner: Optional[str] = None` (key screens-owner)\n- `hscaffold.model.core.config.interface.exception` re-exports SEInvalidInterfaceConfigException, SEInterfaceConfigInvalidDesignTokens, SEInterfaceConfigInvalidDevices, SEInterfaceConfigInvalidKind, SEInterfaceConfigInvalidName, SEInterfaceConfigInvalidScreensOwner, SEInterfaceConfigInvalidThemes (file interface_config_exceptions.py)\n- The cause of SEInterfaceConfigInvalidKind starts `Invalid gui.interfaces.kind: 'terminal'.` and its action names desktop, mobile and web.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "The variant of a page request",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/model/module/spec/page/enums.py",
      "src/hscaffold/model/module/spec/page/request.py",
      "src/hscaffold/model/module/spec/page/exception/__init__.py",
      "src/hscaffold/model/module/spec/page/exception/spec_page_request_exceptions.py"
    ],
    "brief": "Add the optional variant to the page request model, with its enum and its exception, exactly as the interface given with this task pins them. The tests exist in tests/model/module/spec/page/ (K03): make them pass without changing them.\n\nSpecification: UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), alternative flows 1a and 1b.\nRules: AGENT.md, Pydantic models, Data and enums, Exceptions, Messages, Docstrings. Models never log. Add the field to the Attributes of the docstring of SpecPageRequest, and keep __all__ sorted. The model does not know which kind takes a variant: the module refuses that later.\n\nInterface (the tests and the code meet on it): `hscaffold.model.module.spec.page.enums`\n- `@unique class SpecPageVariant(StrEnum)`: LIST = \"list\" (a list view)\n\n`hscaffold.model.module.spec.page.request.SpecPageRequest` (exists, with kind, owner, title) gains, after `title`:\n- `variant: Optional[SpecPageVariant] = None`, None for the kind's own template\n- `validate_variant(cls, value: JsonValue) -> Optional[SpecPageVariant]`, mode before: None stays None, a member or its exact value stripped is accepted, anything else raises `SESpecPageRequestInvalidVariant`\n\n`hscaffold.model.module.spec.page.exception` also re-exports `SESpecPageRequestInvalidVariant(SEInvalidSpecPageRequestException)`, in spec_page_request_exceptions.py, last by name.",
    "done_when": "`uv run pytest tests/model/module/spec tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/spec` and `uv run mypy src` pass.",
    "interface": "`hscaffold.model.module.spec.page.enums`\n- `@unique class SpecPageVariant(StrEnum)`: LIST = \"list\" (a list view)\n\n`hscaffold.model.module.spec.page.request.SpecPageRequest` (exists, with kind, owner, title) gains, after `title`:\n- `variant: Optional[SpecPageVariant] = None`, None for the kind's own template\n- `validate_variant(cls, value: JsonValue) -> Optional[SpecPageVariant]`, mode before: None stays None, a member or its exact value stripped is accepted, anything else raises `SESpecPageRequestInvalidVariant`\n\n`hscaffold.model.module.spec.page.exception` also re-exports `SESpecPageRequestInvalidVariant(SEInvalidSpecPageRequestException)`, in spec_page_request_exceptions.py, last by name.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "The gui section in HarnessConfig",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K07"
    ],
    "files": [
      "src/hscaffold/model/core/config/interface/gui/__init__.py",
      "src/hscaffold/model/core/config/interface/gui/config.py",
      "src/hscaffold/model/core/config/interface/gui/exception/__init__.py",
      "src/hscaffold/model/core/config/interface/gui/exception/gui_config_exceptions.py",
      "src/hscaffold/model/core/config/interface/picture/__init__.py",
      "src/hscaffold/model/core/config/interface/picture/config.py",
      "src/hscaffold/model/core/config/interface/picture/exception/__init__.py",
      "src/hscaffold/model/core/config/interface/picture/exception/picture_config_exceptions.py",
      "src/hscaffold/model/core/config/interface/picture/mockup/__init__.py",
      "src/hscaffold/model/core/config/interface/picture/mockup/config.py",
      "src/hscaffold/model/core/config/interface/picture/screenshot/__init__.py",
      "src/hscaffold/model/core/config/interface/picture/screenshot/config.py",
      "src/hscaffold/model/core/config/harness/config/config.py"
    ],
    "brief": "Write the model of the `gui` section and of its picture folders, and add the section to HarnessConfig, exactly as the interface given with this task pins them. The tests exist in tests/model/core/config/interface/gui/, tests/model/core/config/interface/picture/ and tests/model/core/config/harness/config/ (K02): make them pass without changing them. InterfaceConfig and DeviceConfig exist (K07), in hscaffold.model.core.config.interface.config and hscaffold.model.core.config.interface.device.config.\n\nSpecifications: E-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md), UC-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), REQ-T01-02 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md).\nRules: AGENT.md, its first section, Pydantic models, Exceptions, Messages, Docstrings. Models never log. HarnessConfig.validate_rules and the `rules` field are the example of an optional section: update the Attributes of the HarnessConfig docstring too.\nA harness.yaml with no gui key must load, dump and write back as it does today.\n\nInterface (the tests and the code meet on it): Base used as it is: `hscaffold.model.core.config.harness_section.HarnessSection`. Every family base below derives from `hscaffold.model.core.config.harness.config.exception.SEInvalidHarnessConfigException` (attributes `cause` and `action`).\n\n`hscaffold.model.core.config.interface.picture.config`\n- `class PictureConfig(HarnessSection)`: `SECTION: ClassVar[str] = \"gui\"`, `UNSAFE_PATH: ClassVar[re.Pattern[str]]` as in RulesConfig, `folder: Optional[str] = None` (None means the default below the specifications folder); a relative path without `..` or backslash, stripped, not empty; the message names `cls.SECTION`, such as `Invalid gui.mockups.folder: '/x'.`\n- `hscaffold.model.core.config.interface.picture.mockup.config`: `class MockupConfig(PictureConfig)`, `SECTION = \"gui.mockups\"`\n- `hscaffold.model.core.config.interface.picture.screenshot.config`: `class ScreenshotConfig(PictureConfig)`, `SECTION = \"gui.screenshots\"`\n- `hscaffold.model.core.config.interface.picture.exception` re-exports SEInvalidPictureConfigException, SEPictureConfigInvalidFolder (file picture_config_exceptions.py)\n\n`hscaffold.model.core.config.interface.gui.config`\n- `class GuiConfig(HarnessSection)`\n  - `SECTION: ClassVar[str] = \"gui\"`, `STATE_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9-]+$\"`, `LANGUAGE_PATTERN: ClassVar[str] = r\"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$\"`\n  - `interfaces: List[InterfaceConfig]`, default []; None gives []; a value that is no list, or two interfaces with the same name, raises SEGuiConfigInvalidInterfaces, the name in the message\n  - `states: List[str]`, default [\"normal\", \"empty\", \"loading\", \"error\", \"read-only\", \"offline\"]; None gives the default; each a name of STATE_PATTERN, at least one, each once\n  - `default_language: str = \"en\"` (key default-language); None gives the default\n  - `mockups: Optional[MockupConfig] = None`, `screenshots: Optional[ScreenshotConfig] = None`\n  - `@property def is_declared(self) -> bool`: True when interfaces is not empty\n- `hscaffold.model.core.config.interface.gui.exception` re-exports SEInvalidGuiConfigException, SEGuiConfigInvalidDefaultLanguage, SEGuiConfigInvalidInterfaces, SEGuiConfigInvalidStates (file gui_config_exceptions.py)\n\n`hscaffold.model.core.config.harness.config.config.HarnessConfig` gains, after `rules`: `gui: Optional[GuiConfig] = None`, with the validator `validate_gui` written like `validate_rules` (None stays None, any other value is left to GuiConfig). The keys `gui.capture` and `gui.adopt` are not fields yet and are refused as unknown keys.",
    "done_when": "`uv run pytest tests/model/core/config tests/core/config tests/convention -n 2`, `uv run ruff check src/hscaffold/model/core/config` and `uv run mypy src` pass.",
    "interface": "Base used as it is: `hscaffold.model.core.config.harness_section.HarnessSection`. Every family base below derives from `hscaffold.model.core.config.harness.config.exception.SEInvalidHarnessConfigException` (attributes `cause` and `action`).\n\n`hscaffold.model.core.config.interface.picture.config`\n- `class PictureConfig(HarnessSection)`: `SECTION: ClassVar[str] = \"gui\"`, `UNSAFE_PATH: ClassVar[re.Pattern[str]]` as in RulesConfig, `folder: Optional[str] = None` (None means the default below the specifications folder); a relative path without `..` or backslash, stripped, not empty; the message names `cls.SECTION`, such as `Invalid gui.mockups.folder: '/x'.`\n- `hscaffold.model.core.config.interface.picture.mockup.config`: `class MockupConfig(PictureConfig)`, `SECTION = \"gui.mockups\"`\n- `hscaffold.model.core.config.interface.picture.screenshot.config`: `class ScreenshotConfig(PictureConfig)`, `SECTION = \"gui.screenshots\"`\n- `hscaffold.model.core.config.interface.picture.exception` re-exports SEInvalidPictureConfigException, SEPictureConfigInvalidFolder (file picture_config_exceptions.py)\n\n`hscaffold.model.core.config.interface.gui.config`\n- `class GuiConfig(HarnessSection)`\n  - `SECTION: ClassVar[str] = \"gui\"`, `STATE_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9-]+$\"`, `LANGUAGE_PATTERN: ClassVar[str] = r\"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$\"`\n  - `interfaces: List[InterfaceConfig]`, default []; None gives []; a value that is no list, or two interfaces with the same name, raises SEGuiConfigInvalidInterfaces, the name in the message\n  - `states: List[str]`, default [\"normal\", \"empty\", \"loading\", \"error\", \"read-only\", \"offline\"]; None gives the default; each a name of STATE_PATTERN, at least one, each once\n  - `default_language: str = \"en\"` (key default-language); None gives the default\n  - `mockups: Optional[MockupConfig] = None`, `screenshots: Optional[ScreenshotConfig] = None`\n  - `@property def is_declared(self) -> bool`: True when interfaces is not empty\n- `hscaffold.model.core.config.interface.gui.exception` re-exports SEInvalidGuiConfigException, SEGuiConfigInvalidDefaultLanguage, SEGuiConfigInvalidInterfaces, SEGuiConfigInvalidStates (file gui_config_exceptions.py)\n\n`hscaffold.model.core.config.harness.config.config.HarnessConfig` gains, after `rules`: `gui: Optional[GuiConfig] = None`, with the validator `validate_gui` written like `validate_rules` (None stays None, any other value is left to GuiConfig). The keys `gui.capture` and `gui.adopt` are not fields yet and are refused as unknown keys.",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "The GUI screen and list-view templates",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K08",
      "K09"
    ],
    "files": [
      "src/hscaffold/conf/app.yaml",
      "src/hscaffold/conf/templates/spec/pages/gui-screen.md",
      "src/hscaffold/conf/templates/spec/pages/gui-list.md",
      "src/hscaffold/module/spec/screen/__init__.py",
      "src/hscaffold/module/spec/screen/screen.py",
      "src/hscaffold/module/spec/exception/__init__.py",
      "src/hscaffold/module/spec/exception/spec_errors.py"
    ],
    "brief": "Ship the two GUI templates, list them in their own section of app.yaml, and write the class that reads them and says whether the project declares an interface. The tests exist in tests/module/spec/screen/test_screen.py (K04): make them pass without changing them. The change of SpecFolder in the interface is another task's: leave folder.py alone.\n\nSpecifications: UC-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), UC-F10-02, main flow steps 4 and 5 and flow 1a (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), E-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), D56 (docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md), I-T07-01 (docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md).\nRules: AGENT.md, its first section (layers, loggers: call super().__init__ without the logger and store your own), Logging, Exceptions, Messages, Docstrings.\n\n- app.yaml: add the top-level section `spec-screen-templates` right after `spec-templates`, with a `templates` list. Change no other section: the eighteen entries of spec-templates stay as they are.\n- The templates follow src/hscaffold/conf/templates/spec/pages/screen.md: a title, the status line, the paragraph on copying the file, then each section with one hint in italics. Under `## States`, put the table header, its separator row and one hint row, and say in the hint: one row per state of `gui.states`, the personas and what each sees differently, the devices, `images` as generated or `none: <reason>` only for a state a person never sees, and `source` as specified or drawn. No relative link, as the page is copied to another folder, and no double braces, which the renderer reads as a variable.\n- SESpecInterfaceMissing goes in spec_errors.py in name order, and in the sorted __all__.\n- kind_for makes its copies with model_copy, and logs at ERROR before each raise.\n\nInterface (the tests and the code meet on it): Used as they are: `hscaffold.module.spec.page.template.template.SpecPageTemplate(folder: Optional[Path] = None, logger: Optional[Logger] = None)` with `entries() -> List[SpecTemplate]`, `templates() -> List[Template]`, `sections(text) -> List[str]`, `check_sections(template, text, source) -> None`, `text(root, specs_folder, kind, config) -> str`; `hscaffold.model.module.spec.kind.kind.SpecKind`; `hscaffold.model.core.config.harness.config.config.HarnessConfig`, whose new field `gui: Optional[GuiConfig]` has `interfaces: List[InterfaceConfig]` (each with `name: str` and `kind: InterfaceKind`) and the property `is_declared: bool`; `hscaffold.model.module.spec.page.enums.SpecPageVariant` (LIST = \"list\").\n\n`hscaffold.module.spec.screen.screen`\n- `class SpecScreenTemplate(SpecPageTemplate)`\n  - `SECTION: ClassVar[str] = \"spec-screen-templates\"`, `KIND_CODE: ClassVar[str] = \"s\"`, `SCREEN_ID: ClassVar[str] = \"gui-screen\"`, `LIST_ID: ClassVar[str] = \"gui-list\"`\n  - `def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`\n  - `def is_declared(self, config: HarnessConfig) -> bool`: True when config.gui is set and declares an interface\n  - `def declared_entries(self, config: HarnessConfig) -> List[SpecTemplate]`: entries() when declared, else []\n  - `def report(self, config: HarnessConfig) -> str`: `Graphical interfaces: off, none is declared in harness.yaml.`, or `Graphical interfaces: backoffice (web), app (mobile). Make a screen page with hscaffold spec new s, and add --variant list for a list view.`\n  - `def kinds(self, kind: SpecKind) -> List[SpecKind]`: two copies of the kind, its template being gui-screen then gui-list\n  - `def kind_for(self, kind: SpecKind, variant: Optional[SpecPageVariant], config: HarnessConfig) -> SpecKind`: a kind other than `s` is returned unchanged with no variant, and raises SESpecPageRequestInvalid with one; the kind `s` raises SESpecInterfaceMissing when none is declared, else it is returned with the template gui-screen, or gui-list for SpecPageVariant.LIST\n\n`hscaffold.module.spec.exception` also re-exports `SESpecInterfaceMissing(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`; its cause starts `No graphical interface declared` and its action names gui.interfaces in harness.yaml.\n\nSection `spec-screen-templates` of app.yaml, two entries of version \"1\" and kind page, with required-sections [\"## States\"]:\n- gui-screen: file pages/gui-screen.md, target _templates/gui-screen.md\n- gui-list: file pages/gui-list.md, target _templates/gui-list.md\n\nSections of gui-screen, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Fields and columns, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.\nSections of gui-list, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Columns, ## Filters, ## Sorting, ## Bulk actions, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.\nBoth hold under ## States the table header `| State | What it shows | Personas | Entities | Entity states | Devices | Images | Source |`.\n\n`hscaffold.module.spec.folder.folder.SpecFolder` keeps its constructor and gains the attribute `screen: SpecScreenTemplate`. `render(config)` also renders `screen.declared_entries(config)`, with the same override and section checks. `init()` prints `screen.report(config)` as an information line right after the preview, whether or not anything is left to write.",
    "done_when": "`uv run pytest tests/module/spec/screen/test_screen.py tests/module/spec/page/template tests/module/spec/page/kind tests/core/config/app tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec` and `uv run mypy src` pass.",
    "interface": "Used as they are: `hscaffold.module.spec.page.template.template.SpecPageTemplate(folder: Optional[Path] = None, logger: Optional[Logger] = None)` with `entries() -> List[SpecTemplate]`, `templates() -> List[Template]`, `sections(text) -> List[str]`, `check_sections(template, text, source) -> None`, `text(root, specs_folder, kind, config) -> str`; `hscaffold.model.module.spec.kind.kind.SpecKind`; `hscaffold.model.core.config.harness.config.config.HarnessConfig`, whose new field `gui: Optional[GuiConfig]` has `interfaces: List[InterfaceConfig]` (each with `name: str` and `kind: InterfaceKind`) and the property `is_declared: bool`; `hscaffold.model.module.spec.page.enums.SpecPageVariant` (LIST = \"list\").\n\n`hscaffold.module.spec.screen.screen`\n- `class SpecScreenTemplate(SpecPageTemplate)`\n  - `SECTION: ClassVar[str] = \"spec-screen-templates\"`, `KIND_CODE: ClassVar[str] = \"s\"`, `SCREEN_ID: ClassVar[str] = \"gui-screen\"`, `LIST_ID: ClassVar[str] = \"gui-list\"`\n  - `def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`\n  - `def is_declared(self, config: HarnessConfig) -> bool`: True when config.gui is set and declares an interface\n  - `def declared_entries(self, config: HarnessConfig) -> List[SpecTemplate]`: entries() when declared, else []\n  - `def report(self, config: HarnessConfig) -> str`: `Graphical interfaces: off, none is declared in harness.yaml.`, or `Graphical interfaces: backoffice (web), app (mobile). Make a screen page with hscaffold spec new s, and add --variant list for a list view.`\n  - `def kinds(self, kind: SpecKind) -> List[SpecKind]`: two copies of the kind, its template being gui-screen then gui-list\n  - `def kind_for(self, kind: SpecKind, variant: Optional[SpecPageVariant], config: HarnessConfig) -> SpecKind`: a kind other than `s` is returned unchanged with no variant, and raises SESpecPageRequestInvalid with one; the kind `s` raises SESpecInterfaceMissing when none is declared, else it is returned with the template gui-screen, or gui-list for SpecPageVariant.LIST\n\n`hscaffold.module.spec.exception` also re-exports `SESpecInterfaceMissing(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`; its cause starts `No graphical interface declared` and its action names gui.interfaces in harness.yaml.\n\nSection `spec-screen-templates` of app.yaml, two entries of version \"1\" and kind page, with required-sections [\"## States\"]:\n- gui-screen: file pages/gui-screen.md, target _templates/gui-screen.md\n- gui-list: file pages/gui-list.md, target _templates/gui-list.md\n\nSections of gui-screen, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Fields and columns, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.\nSections of gui-list, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Columns, ## Filters, ## Sorting, ## Bulk actions, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.\nBoth hold under ## States the table header `| State | What it shows | Personas | Entities | Entity states | Devices | Images | Source |`.\n\n`hscaffold.module.spec.folder.folder.SpecFolder` keeps its constructor and gains the attribute `screen: SpecScreenTemplate`. `render(config)` also renders `screen.declared_entries(config)`, with the same override and section checks. `init()` prints `screen.report(config)` as an information line right after the preview, whether or not anything is left to write.",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "READMEs of the configuration and specification models",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K09"
    ],
    "files": [
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/model/core/config/.graphify/",
      "src/hscaffold/model/module/spec/README.md",
      "src/hscaffold/model/module/spec/.graphify/"
    ],
    "brief": "Update two READMEs for the code this ticket adds, with the `readme` skill, and redraw their graphs (TKT-29, docs/harness/rules/tkt-29.md).\n\nSpecifications to link: E-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md), UC-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md).\n\n- src/hscaffold/model/core/config/README.md: add the folder interface/ (InterfaceConfig, InterfaceKind), interface/device/, interface/gui/ and interface/picture/ to the entity table, the structure, the table of keys with their rules and defaults, the exceptions table and the diagram. Say that gui is optional, that declaring an interface is the switch of the capability, that a default device name takes its size from the model, and that gui.capture and gui.adopt are refused until the tickets that read them add them. Give a short YAML example.\n- src/hscaffold/model/module/spec/README.md: add SpecPageVariant, the variant field of SpecPageRequest and its exception.\nRead the code before you write: every name, default and message comes from it. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` print nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K11",
    "title": "spec init installs the GUI templates and reports the capability",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/spec/folder/folder.py"
    ],
    "brief": "Make `hscaffold spec init` install the two GUI templates when an interface is declared, and say whether the capability is on or off. The tests exist in tests/module/spec/screen/test_folder.py (K04): make them pass without changing them, and keep those of tests/module/spec/folder/ passing. SpecScreenTemplate and the templates exist (K10).\n\nSpecifications: UC-F10-01, main flow steps 5 and 6 and flow 5a (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), BR-F4-06 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md), REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md).\nRules: AGENT.md, Logging, Docstrings, File shape.\n\n- In render, the entries are those of the shipped set plus screen.declared_entries(config), and the renderer is given the templates of both sets, the GUI ones only when an interface is declared. The override, the section check and the sort then apply to all of them unchanged.\n- In init, print screen.report(config) with console.line(LineKind.INFORMATION, ...) right after the preview is displayed, before the up-to-date return.\n- Never delete a template when the interface is removed: it is left as it is.\n- Update the class docstring's Attributes.\n\nInterface (the tests and the code meet on it): Used as it is, `hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)`: `__init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`, `is_declared(self, config: HarnessConfig) -> bool`, `declared_entries(self, config: HarnessConfig) -> List[SpecTemplate]` (entries() when declared, else []), `report(self, config: HarnessConfig) -> str` (`Graphical interfaces: off, none is declared in harness.yaml.`, or `Graphical interfaces: backoffice (web), app (mobile). Make a screen page with hscaffold spec new s, and add --variant list for a list view.`), and the inherited `templates() -> List[Template]` and `check_sections(template, text, source) -> None`. Its two entries are gui-screen (target _templates/gui-screen.md) and gui-list (target _templates/gui-list.md), both with required-sections [\"## States\"].\n\n`hscaffold.module.spec.folder.folder.SpecFolder(SpecFlow)`:\n- `__init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, assume_yes: bool = False, template: Optional[SpecPageTemplate] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`, unchanged; it also sets the attribute `screen: SpecScreenTemplate`\n- `render(self, config: HarnessConfig) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`: also renders `screen.declared_entries(config)`, with the same override and section checks; raises SESpecTemplateSectionRemoved for an override that drops `## States`\n- `init(self) -> ExitCode`: prints `screen.report(config)` as an information line right after the preview, whether or not anything is left to write",
    "done_when": "`uv run pytest tests/module/spec/screen/test_folder.py tests/module/spec/folder tests/command/spec/test_init.py tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/folder` and `uv run mypy src` pass.",
    "interface": "Used as it is, `hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)`: `__init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None`, `is_declared(self, config: HarnessConfig) -> bool`, `declared_entries(self, config: HarnessConfig) -> List[SpecTemplate]` (entries() when declared, else []), `report(self, config: HarnessConfig) -> str` (`Graphical interfaces: off, none is declared in harness.yaml.`, or `Graphical interfaces: backoffice (web), app (mobile). Make a screen page with hscaffold spec new s, and add --variant list for a list view.`), and the inherited `templates() -> List[Template]` and `check_sections(template, text, source) -> None`. Its two entries are gui-screen (target _templates/gui-screen.md) and gui-list (target _templates/gui-list.md), both with required-sections [\"## States\"].\n\n`hscaffold.module.spec.folder.folder.SpecFolder(SpecFlow)`:\n- `__init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, assume_yes: bool = False, template: Optional[SpecPageTemplate] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`, unchanged; it also sets the attribute `screen: SpecScreenTemplate`\n- `render(self, config: HarnessConfig) -> Tuple[List[Tuple[ManagedFile, bytes]], OverrideReport]`: also renders `screen.declared_entries(config)`, with the same override and section checks; raises SESpecTemplateSectionRemoved for an override that drops `## States`\n- `init(self) -> ExitCode`: prints `screen.report(config)` as an information line right after the preview, whether or not anything is left to write",
    "wave": 5
  },
  {
    "id": "K12",
    "title": "spec new makes a GUI screen page",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/spec/page/creation.py"
    ],
    "brief": "Make SpecPageCreation use the GUI templates for the kind `s`, refuse it when no interface is declared, and take a variant. The tests exist in tests/module/spec/screen/test_creation.py (K05): make them pass without changing them, and keep those of tests/module/spec/page/creation/ passing. SpecScreenTemplate, SESpecInterfaceMissing and SpecPageVariant exist (K09, K10). The command line is another task's: leave command/ alone.\n\nSpecifications: UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), UC-F4-02 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md).\nRules: AGENT.md, Logging, Exceptions, Messages, Docstrings (Raises lists every exception, Attributes the new attribute).\n\n- Every refusal stays before the lock, so that nothing is written and no ID is taken. The capability is checked before the owner folder (main flow step 2 before step 3).\n- In _page_texts, the template is self.screen when the kind's code is SpecScreenTemplate.KIND_CODE, else a SpecPageTemplate, as today.\n- In _requests, pass the variant to SpecPageRequest, whose refusal is already turned into SESpecPageRequestInvalid: have the action also name --variant list. SpecPageRequest.model_validate already reads a variant from a batch object.\n\nInterface (the tests and the code meet on it): `hscaffold.model.module.spec.page.enums.SpecPageVariant(StrEnum)`: LIST = \"list\".\n`hscaffold.model.module.spec.page.request.SpecPageRequest(kind: str, owner: Optional[str] = None, title: str, variant: Optional[SpecPageVariant] = None)`.\n`hscaffold.module.spec.exception.SESpecInterfaceMissing(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`, its cause starting `No graphical interface declared`; `SESpecPageRequestInvalid` exists, with the exit code USAGE.\n\n`hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)`: `KIND_CODE = \"s\"`, `kind_for(self, kind: SpecKind, variant: Optional[SpecPageVariant], config: HarnessConfig) -> SpecKind` (raises SESpecInterfaceMissing for `s` with no interface, SESpecPageRequestInvalid for a variant of another kind), and the inherited `text(root, specs_folder, kind, config) -> str`.\n\n`hscaffold.module.spec.page.creation.SpecPageCreation` (exists; constructor unchanged) gains the attribute `screen: SpecScreenTemplate`, and:\n- `create_all(self, requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]]`: for each request, before the lock, finds the kind, then calls `screen.kind_for(kind, request.variant, config)`, then `owner_folder`; a page of the kind `s` takes its text from `screen.text(...)`, every other kind from SpecPageTemplate as today\n- `new(self, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str], variant: Optional[str] = None) -> ExitCode`: a variant given with a batch raises SESpecPageRequestInvalid, as an unknown variant does\n\n`hscaffold.command.spec.spec.SpecCommand`:\n- `VARIANT_HELP: ClassVar[str] = \"Variant of a screen page: list for a list view.\"`\n- `new(self, ctx, kind=None, owner=None, title=None, batch=None, folder=None, variant: Annotated[Optional[str], typer.Option(\"--variant\", help=SpecCommand.VARIANT_HELP)] = None) -> None`, which passes the variant to SpecPageCreation.new\n\nSections of the screen page, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Fields and columns, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.\nSections of the list view, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Columns, ## Filters, ## Sorting, ## Bulk actions, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.",
    "done_when": "`uv run pytest tests/module/spec/screen/test_creation.py tests/module/spec/page tests/command/spec/test_new.py tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/page` and `uv run mypy src` pass.",
    "interface": "`hscaffold.model.module.spec.page.enums.SpecPageVariant(StrEnum)`: LIST = \"list\".\n`hscaffold.model.module.spec.page.request.SpecPageRequest(kind: str, owner: Optional[str] = None, title: str, variant: Optional[SpecPageVariant] = None)`.\n`hscaffold.module.spec.exception.SESpecInterfaceMissing(SESpecError)`, `EXIT_CODE = ExitCode.USAGE`, its cause starting `No graphical interface declared`; `SESpecPageRequestInvalid` exists, with the exit code USAGE.\n\n`hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)`: `KIND_CODE = \"s\"`, `kind_for(self, kind: SpecKind, variant: Optional[SpecPageVariant], config: HarnessConfig) -> SpecKind` (raises SESpecInterfaceMissing for `s` with no interface, SESpecPageRequestInvalid for a variant of another kind), and the inherited `text(root, specs_folder, kind, config) -> str`.\n\n`hscaffold.module.spec.page.creation.SpecPageCreation` (exists; constructor unchanged) gains the attribute `screen: SpecScreenTemplate`, and:\n- `create_all(self, requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]]`: for each request, before the lock, finds the kind, then calls `screen.kind_for(kind, request.variant, config)`, then `owner_folder`; a page of the kind `s` takes its text from `screen.text(...)`, every other kind from SpecPageTemplate as today\n- `new(self, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str], variant: Optional[str] = None) -> ExitCode`: a variant given with a batch raises SESpecPageRequestInvalid, as an unknown variant does\n\n`hscaffold.command.spec.spec.SpecCommand`:\n- `VARIANT_HELP: ClassVar[str] = \"Variant of a screen page: list for a list view.\"`\n- `new(self, ctx, kind=None, owner=None, title=None, batch=None, folder=None, variant: Annotated[Optional[str], typer.Option(\"--variant\", help=SpecCommand.VARIANT_HELP)] = None) -> None`, which passes the variant to SpecPageCreation.new\n\nSections of the screen page, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Fields and columns, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.\nSections of the list view, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Columns, ## Filters, ## Sorting, ## Bulk actions, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.",
    "wave": 5
  },
  {
    "id": "K14",
    "title": "spec check accepts the GUI screen pages",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/spec/check/check.py",
      "src/hscaffold/module/spec/check/structure/page/section.py"
    ],
    "brief": "Make `hscaffold spec check` judge an S- page against the GUI templates when an interface is declared. The tests exist in tests/module/spec/screen/test_check.py and tests/module/spec/check/structure/page/test_section.py (K06): make them pass without changing them, and keep those of tests/module/spec/check/ passing. SpecScreenTemplate exists (K10).\n\nSpecifications: UC-F10-02, main flow step 6 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), UC-F4-03 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), BR-F4-03 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md).\nRules: AGENT.md, Logging, Docstrings, File shape.\n\nA screen page does not say which template it was made from, and a screen and a list view share the ID series S-F<n>-NN, so the check keeps the template that fits the page best. The terminal template stays an alternative, so that the screen pages written before the interface was declared still pass. The check parses no States table: that is T3.12.\n\nInterface (the tests and the code meet on it): `hscaffold.module.spec.check.structure.page.section.SpecSectionCheck` (exists):\n- `def __init__(self, templates: Dict[str, List[str]], alternatives: Optional[Dict[str, List[List[str]]]] = None, logger: Optional[Logger] = None) -> None`: `alternatives` gives, by kind code, other lists of level-two headings a page of that kind may follow, {} when None\n- `def check(self, tree: SpecTree) -> List[SpecFinding]`: a page is judged against `templates[code]` then each of `alternatives[code]`, and the findings kept are those of the list that gives the fewest, the first on a tie\n\n`hscaffold.module.spec.check.check.SpecCheck` (exists; public methods and constructor unchanged) gains the attribute `screen: SpecScreenTemplate`. When `screen.is_declared(config)`, the kind `s` has the headings of gui-screen as its template, and those of gui-list then of the terminal template `screen` as its alternatives. Otherwise nothing changes.\n\n`hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)`: `KIND_CODE = \"s\"`, `is_declared(self, config: HarnessConfig) -> bool`, `kinds(self, kind: SpecKind) -> List[SpecKind]` (the kind with the template gui-screen, then gui-list), and the inherited `text(root, specs_folder, kind, config) -> str` and `sections(text) -> List[str]`.\n\nSections of gui-screen, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Fields and columns, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.\nSections of gui-list, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Columns, ## Filters, ## Sorting, ## Bulk actions, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.",
    "done_when": "`uv run pytest tests/module/spec/screen/test_check.py tests/module/spec/check tests/command/spec/test_check.py tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/check` and `uv run mypy src` pass.",
    "interface": "`hscaffold.module.spec.check.structure.page.section.SpecSectionCheck` (exists):\n- `def __init__(self, templates: Dict[str, List[str]], alternatives: Optional[Dict[str, List[List[str]]]] = None, logger: Optional[Logger] = None) -> None`: `alternatives` gives, by kind code, other lists of level-two headings a page of that kind may follow, {} when None\n- `def check(self, tree: SpecTree) -> List[SpecFinding]`: a page is judged against `templates[code]` then each of `alternatives[code]`, and the findings kept are those of the list that gives the fewest, the first on a tie\n\n`hscaffold.module.spec.check.check.SpecCheck` (exists; public methods and constructor unchanged) gains the attribute `screen: SpecScreenTemplate`. When `screen.is_declared(config)`, the kind `s` has the headings of gui-screen as its template, and those of gui-list then of the terminal template `screen` as its alternatives. Otherwise nothing changes.\n\n`hscaffold.module.spec.screen.screen.SpecScreenTemplate(SpecPageTemplate)`: `KIND_CODE = \"s\"`, `is_declared(self, config: HarnessConfig) -> bool`, `kinds(self, kind: SpecKind) -> List[SpecKind]` (the kind with the template gui-screen, then gui-list), and the inherited `text(root, specs_folder, kind, config) -> str` and `sections(text) -> List[str]`.\n\nSections of gui-screen, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Fields and columns, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.\nSections of gui-list, in order: ## Purpose, ## Personas, ## Entry points, ## Wireframe, ## Columns, ## Filters, ## Sorting, ## Bulk actions, ## Actions, ## States, ## Responsive behaviour, ## Accessibility, ## Components, ## Shown in, ## Open questions.",
    "wave": 5
  },
  {
    "id": "K17",
    "title": "README of the engine's data folder",
    "agent": "doc-writer",
    "depends_on": [
      "K10"
    ],
    "files": [
      "src/hscaffold/conf/README.md",
      "src/hscaffold/conf/.graphify/"
    ],
    "brief": "Update src/hscaffold/conf/README.md for the new section and templates, with the `readme` skill, and redraw its graph, or keep the line that says why there is none (TKT-29, docs/harness/rules/tkt-29.md).\n\nSpecifications to link: D56 (docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md), UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md).\n\nAdd the section `spec-screen-templates` of app.yaml to the table of the sections, after `spec-templates`, with its reader src/hscaffold/module/spec/screen/screen.py, and say that templates/spec/pages/gui-screen.md and gui-list.md are installed only in a project that declares a graphical interface. Correct any count of sections or templates the page gives. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` prints nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K13",
    "title": "The --variant option of spec new",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K12"
    ],
    "files": [
      "src/hscaffold/command/spec/spec.py"
    ],
    "brief": "Add the option `--variant` to `hscaffold spec new` and pass it to SpecPageCreation.new, which takes it already (K12). The tests exist in tests/command/spec/test_variant.py (K05): make them pass without changing them, and keep the other tests of tests/command/spec/ passing.\n\nSpecifications: UC-F10-02, Trigger and Commands and configuration (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md).\nRules: AGENT.md, its first section: a command class holds no logic (no branch, loop, try, with or comprehension). Update the docstrings: the Attributes of the class, the Args of new, its usage line, and the exit code 2 for a screen with no graphical interface declared or an unknown variant. Leave the other help texts as they are, since tests pin them.\n\nInterface (the tests and the code meet on it): `hscaffold.module.spec.page.creation.SpecPageCreation` (exists, constructor unchanged): `new(self, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str], variant: Optional[str] = None) -> ExitCode`. A variant given with a batch, an unknown variant, or a variant of a kind other than `s` raises SESpecPageRequestInvalid (exit code 2); the kind `s` with no interface declared raises SESpecInterfaceMissing (exit code 2), whose cause starts `No graphical interface declared`.\n\n`hscaffold.command.spec.spec.SpecCommand`:\n- `VARIANT_HELP: ClassVar[str] = \"Variant of a screen page: list for a list view.\"`\n- `new(self, ctx, kind=None, owner=None, title=None, batch=None, folder=None, variant: Annotated[Optional[str], typer.Option(\"--variant\", help=SpecCommand.VARIANT_HELP)] = None) -> None`, which passes the variant to SpecPageCreation.new\n- the sub-commands registered stay init, new and check, in that order",
    "done_when": "`uv run pytest tests/command/spec tests/convention -n 2`, `uv run ruff check src/hscaffold/command/spec` and `uv run mypy src` pass.",
    "interface": "`hscaffold.module.spec.page.creation.SpecPageCreation` (exists, constructor unchanged): `new(self, kind: Optional[str], owner: Optional[str], title: Optional[str], batch: Optional[str], variant: Optional[str] = None) -> ExitCode`. A variant given with a batch, an unknown variant, or a variant of a kind other than `s` raises SESpecPageRequestInvalid (exit code 2); the kind `s` with no interface declared raises SESpecInterfaceMissing (exit code 2), whose cause starts `No graphical interface declared`.\n\n`hscaffold.command.spec.spec.SpecCommand`:\n- `VARIANT_HELP: ClassVar[str] = \"Variant of a screen page: list for a list view.\"`\n- `new(self, ctx, kind=None, owner=None, title=None, batch=None, folder=None, variant: Annotated[Optional[str], typer.Option(\"--variant\", help=SpecCommand.VARIANT_HELP)] = None) -> None`, which passes the variant to SpecPageCreation.new\n- the sub-commands registered stay init, new and check, in that order",
    "wave": 6
  },
  {
    "id": "K16",
    "title": "README of the specifications module",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K12",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/spec/README.md",
      "src/hscaffold/module/spec/.graphify/"
    ],
    "brief": "Update src/hscaffold/module/spec/README.md for the GUI screens, with the `readme` skill, and redraw its graph (TKT-29, docs/harness/rules/tkt-29.md).\n\nSpecifications to link: UC-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md), UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), E-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), BR-F4-06 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md).\n\nCover: the status note (T3.09); the folder screen/ and SpecScreenTemplate in the structure and in the table of classes; the two templates and their sections in the table of the shipped set, installed only when gui.interfaces declares an interface; the line spec init prints on the capability; spec new s, its refusal with exit code 2 when no interface is declared, and --variant list, in the creation flow and its diagram; how spec check picks the template a screen page fits best; SESpecInterfaceMissing in the table of errors; the override of a GUI template, which must keep `## States`. Say that the mock-ups, the screenshots and their checks come with T3.10, T3.11 and T3.12.\nRead the code before you write: every name, message and exit code comes from it. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec` prints nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K18",
    "title": "README of the command layer",
    "agent": "doc-writer",
    "depends_on": [
      "K13"
    ],
    "files": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/"
    ],
    "brief": "Update src/hscaffold/command/README.md for the option `--variant` of `hscaffold spec new`, with the `readme` skill, and redraw its graph (TKT-29, docs/harness/rules/tkt-29.md).\n\nSpecifications to link: UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md).\n\nIn the text on the `spec` group, its options, the usage examples and the exit codes of `spec new`, say: `hscaffold spec new s --owner F6 --title \"Customer list\" --variant list` makes a list view, `s` needs a graphical interface declared under gui.interfaces, and exit code 2 covers a missing interface and an unknown variant. Say that `spec init` also installs the GUI templates when an interface is declared. Read src/hscaffold/command/spec/spec.py before you write. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
