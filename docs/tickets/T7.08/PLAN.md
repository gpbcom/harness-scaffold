# 🎫 T7.08: Screens of a running application found

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md)
- [🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [📌 REQ-T12-07](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md)
- [🗃️ E-F4-03](../../specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md)
- [🔀 FL-F10-02](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md)
- [📏 BR-F10-01 Only a project with a graphical interface has mock-ups and screenshots](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)
- [📏 BR-F10-05 Reverse-engineered screens stay "(Proposed)" until confirmed](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md)
- [📏 BR-F10-06 Screenshots never show real personal data](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)
- [🗃️ E-F10-01 Graphical interface](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md)
- [🗃️ E-F10-02 Screen state](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md)
- [📜 D28 Mock-ups and screenshots of graphical interfaces, and their reverse engineering](../../specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md)
- [🔌 I-T12-01 Capture interface](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [Security](../../specs/05-non-functional/security.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T7.08 finds the screens of a running application. The plan has 17 tasks: 8 test-writer tasks in wave 1, then 8 implementer tasks and 1 doc-writer task. The pieces are:
- the Proposed `gui.adopt` keys: `AdoptConfig` and `AccountConfig`, the `AccountKind` enum, and `GuiConfig.adopt`;
- the inventory models (`FoundScreen`, `ScreenMiss`, `ScreenInventory`, `ScreenOrigin`) and a new `AdoptStage.SCREEN` member;
- a route scanner per pack, in `extension/pack/python/route/` and `extension/pack/typescript/route/`, wired into each pack's existing code-item scanner, so that `LanguagePack.scan` returns SCREEN items next to their ROUTE items;
- the `module/adoption/screen/` package: errors, the test-account check and secret lookup, the route finder over the packs, a link follower, the inventory file and the coverage rows under `specs.retro.folder`, the view, `RunningApplication` (an AsyncRunnable with its factory that starts the command through the shell and stops its whole process tree), the drive through the capture interface of I-T12-01, and `ScreenStep`, which the adoption step registry finds by its stage.

Each implementer task depends on its tests and pins the same interface text, built on the prerequisites' names (`Capture`, `CaptureRequest`, `CaptureOrigin`, `SECapture*`, `GuiConfig`, `InterfaceConfig`, `CodeItem`, `CodeItemKind`, `LanguagePack.scan`, `SpecCoverageFile`, `SpecInventoryItem`, `AdoptStep`, `CredentialStore.SERVICE`). The README of `extension/pack/python/` is given to the doc-writer task K17, as TKT-29 requires for a folder whose code the plan changes. T5.29, now in its finish step, still holds that README, so the start rule holds T7.08 until T5.29 has merged. The README of `extension/pack/` also belongs to T5.29 and is left to the run. Nothing changes `pyproject.toml` or `uv.lock`, since the code uses only the standard library and dependencies already installed.

## 🧐 Assumptions

- The keys under `gui.adopt` are Proposed: the roadmap row and REQ-T12-07 leave this ticket to set them. The `gui` configuration model holds none of them today, so the ticket adds them, although the row names no folder of `model/`.
- `hscaffold spec gui discover`, its `--base-url` and `--format` options (Proposed names in UC-F10-06) are not built: the roadmap row names the step of the adoption and no command file.
- The application is driven through I-T12-01 with its headless browser, which this ticket takes from the capture of P3 and does not build. The P7 phase page says the capture is built in P3 (T3.11), and the roadmap gives the screenshots of the running application to T7.09.
- UC-F10-06 asks for coverage rows and T7.10 also adds one for each page: this ticket writes the screen rows as UC-F10-06 states, under `specs.retro.folder` (Proposed).
- Links followed from the pages add screens within `gui.adopt.max-screens` (Proposed); the specifications give no default for it, so the plan takes the most conservative one and records it.
- The agent that UC-F10-06 may ask to suggest the next link (Proposed) is not built: the roadmap row names no agent.
- The fallback of UC-F10-06 for a language with no route scanner, following links from the first page, is Proposed and kept as proposed.
- The sample web application with three routes and the sample command-line project are test fixtures of this ticket.
- The pages of F10, T12 and T2 linked here are Proposed; the ticket builds them as the roadmap row says.
- The keys under `gui.adopt` are Proposed: the roadmap row and REQ-T12-07 leave this ticket to set them. The `gui` configuration model holds none of them today, so the ticket adds them, although the row names no folder of `model/`.
- `hscaffold spec gui discover`, its `--base-url` and `--format` options (Proposed names in UC-F10-06) are not built: the roadmap row names the step of the adoption and no command file.
- The application is driven through I-T12-01 with its headless browser, which this ticket takes from the capture of P3 and does not build. The P7 phase page says the capture is built in P3 (T3.11), and the roadmap gives the screenshots of the running application to T7.09.
- UC-F10-06 asks for coverage rows and T7.10 also adds one for each page: this ticket writes the screen rows as UC-F10-06 states, under `specs.retro.folder` (Proposed).
- Links followed from the pages add screens within `gui.adopt.max-screens` (Proposed); the specifications give no default for it, so the plan takes the most conservative one and records it.
- The agent that UC-F10-06 may ask to suggest the next link (Proposed) is not built: the roadmap row names no agent.
- The fallback of UC-F10-06 for a language with no route scanner, following links from the first page, is Proposed and kept as proposed.
- The sample web application with three routes and the sample command-line project are test fixtures of this ticket.
- The pages of F10, T12 and T2 linked here are Proposed; the ticket builds them as the roadmap row says.
- The running application is driven through the capture interface of I-T12-01 (`Capture`, `CaptureRequest` with origin `application`), and this ticket does not build or change that interface. The headless browser capture of P3 (`BrowserCapture`) declares only the mock-up origin today. With it, the states of a real application are listed "not captured" with their cause until a capture declares the application origin. The tests use a stand-in capture that answers by HTTP. This is the most conservative reading of the TICKET's assumption that the capture is taken from P3.
- I-T12-01 v1.0 carries no account in `CaptureRequest`, so the sign-in through the capture is not built. An account is "signed in" when its secret resolves from the environment variable or keyring entry its credential-key names. An account whose secret does not resolve is named, never its secret, and its screens are listed "not reached" with a sign-in cause. With no account declared, the application is driven once, without an account.
- An account whose `kind` is absent is accepted by the configuration model, so that the step can refuse it by name (AC3) instead of failing the whole configuration load. The step refuses every account whose kind is not `test`.
- `gui.adopt.max-screens` defaults to 50 and bounds the total screens of the inventory. Routes found from the code are always kept, and screens reached by following links are added only while the total stays below the limit. The specifications give no default.
- A page route of the Python pack is a GET route of FastAPI or Starlette with an HTML response or a template, or a Flask route that calls `render_template`. The TypeScript pack adds the file-system routes of `pages/` folders (Next.js pages router, Nuxt) and of the Next.js `app/` router, beside the router-file routes it already finds. UC-F10-06 leaves the frameworks Proposed.
- The route scanners reach the engine through `LanguagePack.scan` only. They are wired into each pack's code-item scanner (`python/code/item/scanner.py`, `typescript/code/scanner.py`), because `pack.py` and `python/python.py` are held by T5.29. A screen is a SCREEN item paired with the ROUTE item of the same file and line.
- The fallback of UC-F10-06 3a (a language with no route scanner) is kept Proposed and not built. Such a language gives no route screen, and only the links from the first page are followed.
- The step reads the project's `harness.yaml`. A project with no `harness.yaml`, or with no graphical interface declared, prints that there is no graphical interface, writes nothing and exits 0 (BR-F10-01). The setup wizard's answer is not read during `adopt`.
- The inventory is written as `screen-inventory.json` (a kebab-case name, D38), with the screen rows of the coverage file, under `specs.retro.folder` (default `docs/harness/retro-specs`). The rows go through `SpecCoverageFile` of T3.08, with the owner set to the interface's `screens-owner` or its name. Screens reached only by links have no file or line, so they get no coverage row. AC8 ("nothing in the application's folder has changed") is checked on the project's files with that folder left out, since UC-F10-06 writes the inventory there.
- The stage `screen` is placed after `install` and before `importer` in `AdoptStage`, so that the step writes its files only after the adoption has been confirmed (BR-F2-01). FL-F2-01 names no position for it.
- `hscaffold spec gui discover` and the `--base-url` option are not built, as the TICKET says. The agent that suggests the next link is not built either.
- The images the capture writes go to a temporary folder outside the project, which the step removes on every exit path (AC7). The screenshots themselves belong to T7.09.
- The README of `src/hscaffold/extension/pack/python/` is held by T5.29, which is in its finish step. TKT-29 and `check_plan.py` require a task to own it, since K11 changes that folder's code, so K17 owns it. The start rule (TKT-16) therefore holds T7.08 until T5.29 has merged. The README of `src/hscaffold/extension/pack/` is also held by T5.29, and no task owns it: if the README check asks for it, it is given to K17 at run time, once T5.29 has merged.
- The user request relayed to this planner ("Resume and plan: plan T3.12 and T7.08") was addressed to the coordinator. This planner acted only on its brief, the plan of T7.08 (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | 4 of 4 |
| 3 | [K13](#k13) | 1 of 1 |
| 4 | [K14](#k14), [K15](#k15) | 2 of 2 |
| 5 | [K16](#k16) | 1 of 1 |
| 6 | [K17](#k17) | 1 of 1 |
| 7 | [K18](#k18) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the gui.adopt configuration models | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of the screen inventory models and the screen stage | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of the Python route scanner | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of the TypeScript route scanner | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of the screen errors, the test accounts and the route finder | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of the link follower, the inventory file, the coverage rows and the view | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Tests of the running application and its factory | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K08](#k08) Tests of the drive through the capture interface and of the screen step | 🧪 test-writer | none | [K16](#k16) |
| 2 | [K09](#k09) The gui.adopt configuration models | 🐍 implementer | [K01](#k01) | [K13](#k13), [K16](#k16), [K17](#k17) |
| 2 | [K10](#k10) The screen inventory models and the screen stage | 🐍 implementer | [K02](#k02) | [K13](#k13), [K14](#k14), [K16](#k16), [K17](#k17) |
| 2 | [K11](#k11) The Python route scanner, wired into the Python pack | 🐍 implementer | [K03](#k03) | [K13](#k13), [K16](#k16), [K17](#k17), [K18](#k18) |
| 2 | [K12](#k12) The TypeScript route scanner, wired into the TypeScript pack | 🐍 implementer | [K04](#k04) | [K17](#k17) |
| 3 | [K13](#k13) Screen errors, test accounts and the route finder | 🐍 implementer | [K05](#k05), [K09](#k09), [K10](#k10), [K11](#k11) | [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) |
| 4 | [K14](#k14) Link follower, inventory file, coverage rows and view | 🐍 implementer | [K06](#k06), [K10](#k10), [K13](#k13) | [K16](#k16), [K17](#k17) |
| 4 | [K15](#k15) The running application and its factory | 🐍 implementer | [K07](#k07), [K13](#k13) | [K16](#k16), [K17](#k17) |
| 5 | [K16](#k16) The drive through the capture interface and the screen step of adopt | 🐍 implementer | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K13](#k13), [K14](#k14), [K15](#k15) | [K17](#k17) |
| 6 | [K17](#k17) READMEs of the adoption, configuration, Python pack and TypeScript pack folders | 📝 doc-writer | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16) | none |
| 7 | [K18](#k18) The spec inventory test expects the screen kind of the Python pack | 🐍 implementer | [K11](#k11) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the gui.adopt configuration models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the screen inventory models and the screen stage"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the Python route scanner"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the TypeScript route scanner"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the screen errors, the test accounts and the route finder"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the link follower, the inventory file, the coverage rows and the view"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the running application and its factory"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the drive through the capture interface and of the screen step"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The gui.adopt configuration models"]:::implementer
    K10["K10 · 🐍 implementer<br/>The screen inventory models and the screen stage"]:::implementer
    K11["K11 · 🐍 implementer<br/>The Python route scanner, wired into the Python pack"]:::implementer
    K12["K12 · 🐍 implementer<br/>The TypeScript route scanner, wired into the TypeScript pack"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K13["K13 · 🐍 implementer<br/>Screen errors, test accounts and the route finder"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Link follower, inventory file, coverage rows and view"]:::implementer
    K15["K15 · 🐍 implementer<br/>The running application and its factory"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K16["K16 · 🐍 implementer<br/>The drive through the capture interface and the screen step of adopt"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K17["K17 · 📝 doc-writer<br/>READMEs of the adoption, configuration, Python pack and TypeScript pack folders"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K18["K18 · 🐍 implementer<br/>The spec inventory test expects the screen kind of the Python pack"]:::implementer
  end
  K01 --> K09
  K02 --> K10
  K03 --> K11
  K04 --> K12
  K05 --> K13
  K09 --> K13
  K10 --> K13
  K11 --> K13
  K06 --> K14
  K10 --> K14
  K13 --> K14
  K07 --> K15
  K13 --> K15
  K08 --> K16
  K09 --> K16
  K10 --> K16
  K11 --> K16
  K13 --> K16
  K14 --> K16
  K15 --> K16
  K09 --> K17
  K10 --> K17
  K11 --> K17
  K12 --> K17
  K13 --> K17
  K14 --> K17
  K15 --> K17
  K16 --> K17
  K11 --> K18
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the gui.adopt configuration models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/interface/adopt/test_config.py`
- `tests/model/core/config/interface/adopt/account/test_config.py`
- `tests/model/core/config/interface/adopt/account/test_enums.py`
- `tests/model/core/config/interface/gui/test_adopt.py`
- `tests/model/core/config/harness/config/test_config.py`
- `tests/model/core/config/interface/gui/test_config.py`

**Done when:** `uv run pytest tests/model/core/config/interface/adopt tests/model/core/config/interface/gui/test_adopt.py -n 2` collects the four files and fails only because the modules of the interface do not exist yet. `uv run pytest tests/convention -n 2` passes on these files.

**Brief:**

Write the tests of the Proposed adoption keys of harness.yaml: `gui.adopt.start-command`, `gui.adopt.base-url`, `gui.adopt.accounts[]` (`name`, `role`, `kind`, `credential-key`), `gui.adopt.max-screens` and `gui.adopt.start-timeout-s` (default 120), as UC-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md, section Commands and configuration) and REQ-T12-07 (docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md, criteria 1 and 4) list them. BR-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md) says only test accounts are used. REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) says a credential-key names an entry and is never a secret.

- `test_config.py` in `adopt/` holds one `TestAdoptConfig` class with the six model tests of AGENT.md (Tests): `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` (parametrised over every field's exception, `bool` given for the integers included), `test_rejects_unknown_keys` and `test_round_trip` (by alias, kebab-case keys). Add a test that two accounts with the same name raise `SEAdoptConfigInvalidAccounts`.
- `account/test_config.py` holds `TestAccountConfig` with the same six tests, plus `is_test` for each kind (`test`, `real`, absent).
- `account/test_enums.py` holds `TestEnums` for `AccountKind`.
- `gui/test_adopt.py` holds `TestGuiConfigAdopt`: `GuiConfig` takes an `adopt` mapping and gives an `AdoptConfig`, `adopt` is None by default, and a bad `adopt` raises the `AdoptConfig` exception.

Model the tests on the existing tests of `CaptureConfig` and `GuiConfig` in `tests/model/core/config/interface/`. Assert the specific exception classes. Write the tests only, never the code (BR-F5-02).

Interface (the tests and the code meet on it): Module hscaffold.model.core.config.interface.adopt.account.enums
- @unique class AccountKind(StrEnum): REAL = "real" (an account marked real), TEST = "test" (a test account).

Module hscaffold.model.core.config.interface.adopt.account.exception (re-exports, sorted __all__) of account_config_exceptions.py:
- class SEInvalidAccountConfigException(SEInvalidHarnessConfigException), first; then SEAccountConfigInvalidCredentialKey, SEAccountConfigInvalidKind, SEAccountConfigInvalidName, SEAccountConfigInvalidRole, each a subclass of SEInvalidAccountConfigException. SEInvalidHarnessConfigException is the base CaptureConfig's exceptions use.

Module hscaffold.model.core.config.interface.adopt.account.config
- class AccountConfig(HarnessSection), with the same base, model_config and kebab-case aliases as CaptureConfig (hscaffold.model.core.config.interface.capture.config):
  SECTION: ClassVar[str] = "gui.adopt.accounts"
  NAME_PATTERN: ClassVar[str] = r"^[A-Za-z0-9][A-Za-z0-9_.-]*$"
  name: str, required. Stripped, and must match NAME_PATTERN, else SEAccountConfigInvalidName.
  role: Optional[str] = None. A stripped non-empty string or None, else SEAccountConfigInvalidRole.
  kind: Optional[AccountKind] = None. An AccountKind or its value. None is kept, so that the step can refuse the account by name. Anything else raises SEAccountConfigInvalidKind.
  credential_key: str, key "credential-key", required. A stripped non-empty string with no whitespace, else SEAccountConfigInvalidCredentialKey. It names a keyring entry or an environment variable, never a secret.
  @property def is_test(self) -> bool: True only when kind is AccountKind.TEST.

Module hscaffold.model.core.config.interface.adopt.exception (re-exports, sorted __all__) of adopt_config_exceptions.py:
- class SEInvalidAdoptConfigException(SEInvalidHarnessConfigException), first; then SEAdoptConfigInvalidAccounts, SEAdoptConfigInvalidBaseUrl, SEAdoptConfigInvalidMaxScreens, SEAdoptConfigInvalidStartCommand, SEAdoptConfigInvalidStartTimeoutS, each a subclass of SEInvalidAdoptConfigException.

Module hscaffold.model.core.config.interface.adopt.config
- class AdoptConfig(HarnessSection), configured like CaptureConfig:
  SECTION: ClassVar[str] = "gui.adopt"
  MAX_SCREENS_MIN: ClassVar[int] = 1
  START_TIMEOUT_S_MIN: ClassVar[int] = 1
  start_command: Optional[str] = None, key "start-command". A stripped non-empty string or None, else SEAdoptConfigInvalidStartCommand.
  base_url: Optional[str] = None, key "base-url". None, or an http:// or https:// address with a host, its trailing "/" removed. Anything else raises SEAdoptConfigInvalidBaseUrl.
  accounts: List[AccountConfig] = []. None becomes []. Takes a list of mappings or AccountConfig, else SEAdoptConfigInvalidAccounts. Two accounts with the same name also raise SEAdoptConfigInvalidAccounts.
  max_screens: int = 50, key "max-screens". An int >= MAX_SCREENS_MIN, bool refused, else SEAdoptConfigInvalidMaxScreens.
  start_timeout_s: int = 120, key "start-timeout-s". An int >= START_TIMEOUT_S_MIN, bool refused, else SEAdoptConfigInvalidStartTimeoutS.

Module hscaffold.model.core.config.interface.gui.config
- GuiConfig gains the field adopt: Optional[AdoptConfig] = None ("The adoption settings, absent unless written."), validated like its capture field. Nothing else of GuiConfig changes.

### <a id="k02"></a>K02: Tests of the screen inventory models and the screen stage

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/module/adoption/screen/test_enums.py`
- `tests/model/module/adoption/screen/found/test_found.py`
- `tests/model/module/adoption/screen/miss/test_miss.py`
- `tests/model/module/adoption/screen/inventory/test_inventory.py`
- `tests/model/module/adoption/step/test_enums.py`

**Done when:** `uv run pytest tests/model/module/adoption/screen tests/model/module/adoption/step -n 2` collects the files and fails only because the modules or members of the interface do not exist yet. `uv run pytest tests/convention -n 2` passes on these files.

**Brief:**

Write the tests of the inventory of the screens found. Each screen has its interface, kind, route, file, line, pack, the accounts and states it reached, and is always marked Proposed. Each screen or state not reached is a miss with its cause. The inventory also lists the interfaces not captured. This follows UC-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md, Postconditions and step 8), BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), E-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md), E-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md) and REQ-T12-07 (docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md, criteria 3 and 6).

- `screen/test_enums.py` holds `TestEnums` for `ScreenOrigin`.
- `found/test_found.py` holds `TestFoundScreen` with the six model tests of AGENT.md (Tests), plus:
  - the source rule: route needs file, line and pack, link has none, else `SEFoundScreenNoSource`;
  - `proposed` False refused;
  - `with_state` keeps states and accounts sorted and unique.
- `miss/test_miss.py` holds `TestScreenMiss` with the six tests.
- `inventory/test_inventory.py` holds `TestScreenInventory` with the six tests, plus:
  - a duplicate screen refused;
  - `ordered()` gives the same result whatever the input order;
  - `screen()`, `from_routes()` and `from_links()`.
- Update `tests/model/module/adoption/step/test_enums.py` (`TestEnums`, created if it is missing) so that it asserts `AdoptStage.SCREEN == "screen"`, sitting right after INSTALL and before IMPORTER in the members' order. Keep its existing assertions.

Model the tests on the tests of `AdoptState` and of `model/module/adoption/scan/`. Write the tests only (BR-F5-02).

Interface (the tests and the code meet on it): Module hscaffold.model.module.adoption.step.enums
- AdoptStage gains SCREEN = "screen" ("Find the screens of a running application."), placed after INSTALL and before IMPORTER. Its docstring's Attributes list it.

Module hscaffold.model.module.adoption.screen.enums
- @unique class ScreenOrigin(StrEnum): LINK = "link" (reached by following a link from a page), ROUTE = "route" (found from a route a language pack scanned).

Module hscaffold.model.module.adoption.screen.found.found
- class FoundScreen(BaseModel). model_config: extra="forbid", frozen=True, alias_generator replacing "_" with "-", validate_by_alias, validate_by_name, serialize_by_alias, as in AdoptState.
  LINE_MIN: ClassVar[int] = 1
  interface: str. Stripped non-empty, else SEFoundScreenInvalidInterface.
  kind: InterfaceKind (hscaffold.model.core.config.interface.enums). An InterfaceKind or its value, else SEFoundScreenInvalidKind.
  route: str. Stripped, starting with "/", else SEFoundScreenInvalidRoute.
  origin: ScreenOrigin. A ScreenOrigin or its value, else SEFoundScreenInvalidOrigin.
  file: Optional[str] = None. A relative POSIX path: no backslash, no leading "/", no drive, no ".." segment. Else SEFoundScreenInvalidFile.
  line: Optional[int] = None. An int >= LINE_MIN, bool refused, else SEFoundScreenInvalidLine.
  pack: Optional[str] = None. The id of the pack that found the route: a stripped non-empty string or None, else SEFoundScreenInvalidPack.
  accounts: List[str] = []. The names of the test accounts that reached it, kept sorted and unique. None becomes []. Else SEFoundScreenInvalidAccounts.
  states: List[str] = []. The states reached, kept sorted and unique. None becomes []. Else SEFoundScreenInvalidStates.
  proposed: bool = True. Must be True (BR-F10-05), else SEFoundScreenInvalidProposed.
  @model_validator(mode="after"): origin ROUTE needs file, line and pack; origin LINK has none of them. Else SEFoundScreenNoSource.
  def with_state(self, state: str, account: Optional[str]) -> FoundScreen: a copy with the state added, and the account too when given, both lists kept sorted and unique.
- Exceptions in found/exception/found_screen_exceptions.py, re-exported by hscaffold.model.module.adoption.screen.found.exception (sorted __all__). SEInvalidFoundScreenException(SEInvalidModelException) comes first, then SEFoundScreenInvalidAccounts, SEFoundScreenInvalidFile, SEFoundScreenInvalidInterface, SEFoundScreenInvalidKind, SEFoundScreenInvalidLine, SEFoundScreenInvalidOrigin, SEFoundScreenInvalidPack, SEFoundScreenInvalidProposed, SEFoundScreenInvalidRoute, SEFoundScreenInvalidStates and SEFoundScreenNoSource, each a subclass of SEInvalidFoundScreenException.

Module hscaffold.model.module.adoption.screen.miss.miss
- class ScreenMiss(BaseModel), with the same model_config as FoundScreen:
  interface: str. Stripped non-empty, else SEScreenMissInvalidInterface.
  route: str. Stripped, starting with "/", else SEScreenMissInvalidRoute.
  state: Optional[str] = None. None means the whole screen was not reached. Else a stripped non-empty string, or SEScreenMissInvalidState.
  account: Optional[str] = None. A stripped non-empty string or None, else SEScreenMissInvalidAccount.
  cause: str. Stripped non-empty, else SEScreenMissInvalidCause.
- Exceptions in miss/exception/screen_miss_exceptions.py, re-exported by hscaffold.model.module.adoption.screen.miss.exception. SEInvalidScreenMissException(SEInvalidModelException) comes first, then SEScreenMissInvalidAccount, SEScreenMissInvalidCause, SEScreenMissInvalidInterface, SEScreenMissInvalidRoute and SEScreenMissInvalidState.

Module hscaffold.model.module.adoption.screen.inventory.inventory
- class ScreenInventory(BaseModel), with the same model_config as FoundScreen:
  VERSION_MIN: ClassVar[int] = 1
  version: int = 1. An int >= VERSION_MIN, bool refused, else SEScreenInventoryInvalidVersion.
  screens: List[FoundScreen] = []. None becomes []. Not a list of FoundScreen or mappings: SEScreenInventoryInvalidScreens. Two screens with the same interface and route: SEScreenInventoryDuplicateScreen.
  misses: List[ScreenMiss] = []. None becomes []. Else SEScreenInventoryInvalidMisses.
  not_captured: List[str] = [], key "not-captured". The names of the interfaces not captured, kept sorted and unique, else SEScreenInventoryInvalidNotCaptured.
  def ordered(self) -> ScreenInventory: a copy with the screens sorted by (ROUTE before LINK, interface, route) and the misses by (interface, route, state or "", account or "", cause).
  def screen(self, interface: str, route: str) -> Optional[FoundScreen]
  def from_routes(self) -> List[FoundScreen]: the screens of origin ROUTE, in order.
  def from_links(self) -> List[FoundScreen]: the screens of origin LINK, in order.
- Exceptions in inventory/exception/screen_inventory_exceptions.py, re-exported by hscaffold.model.module.adoption.screen.inventory.exception. SEInvalidScreenInventoryException(SEInvalidModelException) comes first, then SEScreenInventoryDuplicateScreen, SEScreenInventoryInvalidMisses, SEScreenInventoryInvalidNotCaptured, SEScreenInventoryInvalidScreens and SEScreenInventoryInvalidVersion.

Every model exception takes a message and an action, as in AdoptState: SEFoundScreenInvalidRoute(f"Invalid route: {value!r}.", "Must start with /.").

### <a id="k03"></a>K03: Tests of the Python route scanner

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/extension/pack/python/route/test_route.py`
- `tests/extension/pack/python/route/test_pack.py`

**Done when:** `uv run pytest tests/extension/pack/python/route -n 2` collects both files and fails only because `hscaffold.extension.pack.python.route.route` does not exist yet or `PythonCodeItemScanner` does not return SCREEN items yet. `uv run pytest tests/convention -n 2` passes on these files.

**Brief:**

Write the tests of the Python pack's route scanner. It finds the routes that serve a page, so that the engine gets the screens from `LanguagePack.scan(path, source)`, as I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) and UC-F10-06 step 3 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) state. Each item has its file and line.

- `test_route.py` holds `TestPythonRouteScanner`. Cover:
  - a FastAPI `@router.get("/users", response_class=HTMLResponse)`;
  - a FastAPI handler that returns `templates.TemplateResponse(...)`;
  - a Flask `@app.route("/")` that calls `render_template`, and one with `methods=["POST"]`, which gives nothing;
  - an API route returning a dict, which gives nothing;
  - a non-Python path, which gives [];
  - source that does not parse, which gives one GAP item and never raises.
  For each screen route, assert the ROUTE item (`GET <path>`) and the SCREEN item (the function's name) at the decorator's line, with last_line the function's end, and the order of the items. Use `pytest.mark.parametrize` for cases of one behaviour.
- `test_pack.py` holds `TestPythonPackScreens`:
  - `PythonPack().scanned_kinds()` lists `CodeItemKind.SCREEN`;
  - `PythonPack().scan(path, source)` on a FastAPI page module returns its SCREEN items and its ROUTE item once, with no duplicate;
  - a module with only API routes returns the same ROUTE items as before and no SCREEN item.

Sources are written inline as strings in the tests. Write the tests only (BR-F5-02).

Interface (the tests and the code meet on it): Module hscaffold.extension.pack.python.route.route
- class PythonRouteScanner(CodeItemScanner). The base is hscaffold.extension.pack.scanner.CodeItemScanner; CodeItem is hscaffold.model.extension.pack.code.item.item.CodeItem; CodeItemKind is hscaffold.model.extension.pack.enums.CodeItemKind.
  KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (CodeItemKind.ROUTE, CodeItemKind.SCREEN)
  EXTENSIONS: ClassVar[Tuple[str, ...]] = (".py",)
  PAGE_CALLS: ClassVar[Tuple[str, ...]] = ("TemplateResponse", "HTMLResponse", "render_template")
  PAGE_DECORATORS: ClassVar[Tuple[str, ...]] = ("get", "route")
  def __init__(self, logger: Optional[Logger] = None) -> None
  def items_of(self, path: str, source: str) -> List[CodeItem]
- Behaviour:
  - A screen route is a function or async function decorated by &lt;name>.get("/path") or &lt;name>.route("/path"). For route, methods= is absent or holds "GET". The path may be the first argument or path=. Its decorator also has response_class=HTMLResponse, or its body calls one of PAGE_CALLS, as a name or as an attribute.
  - Each screen route gives CodeItem(kind=CodeItemKind.ROUTE, name="GET &lt;path>", file=path, line=&lt;decorator line>, last_line=&lt;function end line>) and CodeItem(kind=CodeItemKind.SCREEN, name=&lt;function name>, with the same file, line and last_line).
  - Nothing else is returned: API routes, jobs and classes give no item.
  - A path whose suffix is not in EXTENSIONS gives [].
  - A source that does not parse gives one CodeItem(kind=CodeItemKind.GAP, name=&lt;the reason>, file=path, line=1), and the scanner never raises.
  - Items are sorted by (line, kind value, name).

Module hscaffold.extension.pack.python.code.item.scanner
- PythonCodeItemScanner.KINDS gains CodeItemKind.SCREEN.
- items_of(path, source) also returns the items of PythonRouteScanner for the same file, merged with its own. An identical CodeItem is kept once, a GAP at most once, and the order is (line, kind value, name). Its other items do not change.
- So PythonPack().scan(path, source) returns the SCREEN items, and PythonPack().scanned_kinds() lists CodeItemKind.SCREEN.

### <a id="k04"></a>K04: Tests of the TypeScript route scanner

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/extension/pack/typescript/route/test_route.py`
- `tests/extension/pack/typescript/route/test_pack.py`

**Done when:** `uv run pytest tests/extension/pack/typescript/route -n 2` collects both files and fails only because `hscaffold.extension.pack.typescript.route.route` does not exist yet or the pack does not return its items yet. `uv run pytest tests/convention -n 2` passes on these files.

**Brief:**

Write the tests of the TypeScript pack's route scanner. It finds the file-system routes of the pages folders (Next.js pages router, Nuxt) and of the Next.js app router, so that `LanguagePack.scan(path, source)` gives the screens with their files, as I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) and UC-F10-06 step 3 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) state.

- `test_route.py` holds `TestTypeScriptRouteScanner`, parametrised over these paths:
  - `pages/index.vue` gives `/`;
  - `src/pages/users/[id].tsx` gives `/users/[id]`;
  - `pages/users/index.tsx` gives `/users`;
  - `app/page.tsx` gives `/`;
  - `app/(shop)/cart/page.tsx` gives `/cart`;
  - `pages/_app.tsx`, `pages/api/items.ts`, `src/components/Button.vue`, `app/layout.tsx` and `README.md` give [].
  Assert the ROUTE item and the SCREEN item, both named by the route at line 1, and that the source is never parsed: an unparsable source still gives the items.
- `test_pack.py` holds `TestTypeScriptPackScreens`:
  - `TypeScriptPack().scan("src/pages/about.vue", source)` includes the ROUTE and SCREEN items of `/about`;
  - a router file (`src/router/index.ts` with `{ path: '/a', component: A }`) still returns its existing ROUTE and SCREEN items unchanged, with no duplicate.

Write the tests only (BR-F5-02).

Interface (the tests and the code meet on it): Module hscaffold.extension.pack.typescript.route.route
- class TypeScriptRouteScanner(CodeItemScanner). The base is hscaffold.extension.pack.scanner.CodeItemScanner; CodeItem is hscaffold.model.extension.pack.code.item.item.CodeItem; CodeItemKind is hscaffold.model.extension.pack.enums.CodeItemKind.
  KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (CodeItemKind.ROUTE, CodeItemKind.SCREEN)
  EXTENSIONS: ClassVar[Tuple[str, ...]] = (".tsx", ".jsx", ".ts", ".js", ".vue")
  PAGES_FOLDER: ClassVar[str] = "pages"
  APP_FOLDER: ClassVar[str] = "app"
  PAGE_FILE: ClassVar[str] = "page"
  INDEX_FILE: ClassVar[str] = "index"
  SKIPPED: ClassVar[Tuple[str, ...]] = ("_app", "_document", "_error", "api")
  def __init__(self, logger: Optional[Logger] = None) -> None
  def items_of(self, path: str, source: str) -> List[CodeItem]
- Behaviour (from the POSIX path only, the source never parsed, never raises):
  - A file below a "pages" folder segment, with a suffix of EXTENSIONS, gives a route when neither its stem nor a folder after "pages" is in SKIPPED or starts with "_". The route is "/" joined with the segments after "pages", the suffix removed and a last "index" dropped: "pages/index.vue" gives "/", "src/pages/users/[id].tsx" gives "/users/[id]", "pages/users/index.tsx" gives "/users".
  - A file named page.&lt;ext> below an "app" folder segment gives "/" joined with the segments between "app" and the file, route groups "(name)" left out: "app/page.tsx" gives "/", "app/(shop)/cart/page.tsx" gives "/cart".
  - Each route gives two items, in this order: CodeItem(kind=CodeItemKind.ROUTE, name=&lt;route>, file=path, line=1) and CodeItem(kind=CodeItemKind.SCREEN, name=&lt;route>, file=path, line=1).
  - Any other file gives [].

Module hscaffold.extension.pack.typescript.code.scanner
- TypeScriptCodeItemScanner.items_of(path, source) also returns the items of TypeScriptRouteScanner for the same file, merged with its own without duplicates (an identical CodeItem kept once), sorted by (line, kind value, name).
- The items it returned before are unchanged.
- So TypeScriptPack().scan(path, source) returns them.

### <a id="k05"></a>K05: Tests of the screen errors, the test accounts and the route finder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/screen/exception/test_screen_errors.py`
- `tests/module/adoption/screen/account/test_account.py`
- `tests/module/adoption/screen/route/test_route.py`
- `tests/module/adoption/screen/route/stand_in_pack.py`

**Done when:** `uv run pytest tests/module/adoption/screen/exception tests/module/adoption/screen/account tests/module/adoption/screen/route -n 2` collects the files and fails only because the modules of the interface do not exist yet. `uv run pytest tests/convention -n 2` passes on these files.

**Brief:**

Write the tests of three pieces of `module/adoption/screen/`.

**The errors.** `test_screen_errors.py` holds `TestScreenErrors`. Each error subclasses `SEScreenError`, which subclasses `SEAdoptionError`, and has the exit code of the interface.

**The accounts check.** `account/test_account.py` holds `TestScreenAccounts`. BR-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md) and UC-F10-06 error flow 5d (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) apply.
- `check()` passes when every account is kind test.
- An account with no kind, or kind real, raises `SEScreenAccountRefusedError`, whose message names the account.
- `secret()` reads the environment variable named by credential-key (pass `environment=`).
- An empty or missing variable falls back to the keyring and gives None when nothing is found. Use a keyring backend set for the test the way the existing tests of `hscaffold.core.credential` do, never the system keyring.
- No secret appears in the caplog text or in the exception messages (REQ-T08-03, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md; security budget docs/specs/05-non-functional/security.md).

**The route finder.** `route/test_route.py` holds `TestScreenRouteFinder`. I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) and UC-F10-06 step 3 apply.
- Build a project in `tmp_path` with a FastAPI page module of three page routes and one API route, and a `node_modules/` and a skipped folder that also hold pages.
- `ScreenRouteFinder(tmp_path, [("python", PythonPack())], skipped=["docs/harness/retro-specs"]).find(interface)` gives three FoundScreen, sorted by route, origin ROUTE, with file (forward slashes on every system, platforms budget docs/specs/05-non-functional/platforms.md), line, pack "python", interface name and kind. The API route is not one of them.
- `has_scanner()` is True with PythonPack and False with a pack that scans no SCREEN. Use the generic pack of `hscaffold.extension.pack.generic`, or a small `LanguagePack` subclass in a stand-in file. If you need a stand-in, name it `tests/module/adoption/screen/route/stand_in_pack.py` and report it.
- The project's files are unchanged after `find` (compare their hashes).

Build InterfaceConfig with `InterfaceConfig(name="web", kind="web")` or whatever minimum its tests use. Write the tests only (BR-F5-02).

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.exception (re-exports, sorted __all__) of screen_errors.py:
- class SEScreenError(SEAdoptionError), with SEAdoptionError from hscaffold.module.adoption.exception. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums). Built like SEAdoptionError, with a message and an action: SEScreenError("&lt;message>", "&lt;action>").
- class SEScreenAccountRefusedError(SEScreenError), EXIT_CODE = ExitCode.USAGE. An account is not marked kind: test, or is marked real. Its message names the account.
- class SEScreenConfigMissingError(SEScreenError), EXIT_CODE = ExitCode.USAGE. gui.adopt, gui.adopt.start-command or gui.adopt.base-url is not given.
- class SEScreenInventoryUnwritableError(SEScreenError), EXIT_CODE = ExitCode.FAILURE. The inventory file cannot be read or written.
- class SEScreenStartError(SEScreenError), EXIT_CODE = ExitCode.FAILURE. The start command ended before the address answered.
- class SEScreenStartTimeoutError(SEScreenError), EXIT_CODE = ExitCode.FAILURE. The address did not answer within gui.adopt.start-timeout-s.

Module hscaffold.module.adoption.screen.account.account
- class ScreenAccounts:
  def __init__(self, accounts: Sequence[AccountConfig], environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None. AccountConfig is hscaffold.model.core.config.interface.adopt.account.config.AccountConfig. environment defaults to os.environ.
  def check(self) -> None: raises SEScreenAccountRefusedError for the first account, in the order given, whose is_test is False. The message names the account and its kind ("none" when absent), never a credential.
  def secret(self, account: AccountConfig) -> Optional[str]: the value of the environment variable named account.credential_key, when it is set and non-empty. Else the keyring entry keyring.get_password(CredentialStore.SERVICE, account.credential_key), with CredentialStore from hscaffold.core.credential.store. Else None. A keyring error gives None, with a WARNING that names the account and type(error).__name__ only. The secret appears nowhere but in the return value: no log, no message.

Module hscaffold.module.adoption.screen.route.route
- class ScreenRouteFinder:
  SKIPPED_FOLDERS: ClassVar[Tuple[str, ...]] = (".git", "node_modules", ".venv", "__pycache__", "dist", "build")
  def __init__(self, root: Path, packs: Sequence[Tuple[str, LanguagePack]], skipped: Sequence[str] = (), logger: Optional[Logger] = None) -> None
    - packs: pairs of (pack id, pack), with LanguagePack from hscaffold.extension.pack.pack.
    - skipped: more relative POSIX folders to leave out, such as specs.retro.folder.
  def has_scanner(self) -> bool: True when the scanned_kinds() of one of the packs holds CodeItemKind.SCREEN.
  def find(self, interface: InterfaceConfig) -> List[FoundScreen]:
    - InterfaceConfig is hscaffold.model.core.config.interface.config.InterfaceConfig; FoundScreen is hscaffold.model.module.adoption.screen.found.found.FoundScreen.
    - Walks every file below root in sorted order, leaving out hidden folders, SKIPPED_FOLDERS and skipped. Each file is read as UTF-8; an unreadable file is skipped with a WARNING.
    - Calls pack.scan(&lt;relative POSIX path>, source) of every pack whose scanned_kinds() holds CodeItemKind.SCREEN.
    - Pairs each SCREEN item with the ROUTE item of the same file and line. The route is the last space-separated word of the ROUTE item's name ("GET /a" gives "/a").
    - Leaves out a SCREEN item with no ROUTE item beside it, a route that does not start with "/", GAP items and other kinds.
    - Each pair gives FoundScreen(interface=interface.name, kind=interface.kind, route=&lt;route>, origin=ScreenOrigin.ROUTE, file=&lt;relative POSIX path>, line=&lt;line>, pack=&lt;pack id>).
    - Keeps one screen per route, the first by (file, line), and sorts them by route.
    - Reads only and writes nothing.

### <a id="k06"></a>K06: Tests of the link follower, the inventory file, the coverage rows and the view

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/screen/link/test_link.py`
- `tests/module/adoption/screen/link/stand_in_site.py`
- `tests/module/adoption/screen/inventory/test_inventory.py`
- `tests/module/adoption/screen/coverage/test_coverage.py`
- `tests/module/adoption/screen/view/test_view.py`

**Done when:** `uv run pytest tests/module/adoption/screen/link tests/module/adoption/screen/inventory tests/module/adoption/screen/coverage tests/module/adoption/screen/view -n 2` collects the files and fails only because the modules of the interface do not exist yet. `uv run pytest tests/convention -n 2` passes on these files.

**Brief:**

Write the tests of four pieces of `module/adoption/screen/`. They follow UC-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md, steps 6 to 8, Files written), E-F4-03 (docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md) and BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md).

**The stand-in site.** `link/stand_in_site.py` holds one class, `StandInSite`: a real local HTTP server of the standard library (`http.server.ThreadingHTTPServer` on 127.0.0.1, port 0, in a thread), started and stopped by the tests. It serves HTML pages from a dict of path to body, and one non-HTML path.

**The links.** `link/test_link.py` holds `TestScreenLinks`:
- `links_of("/")` gives the same-origin paths, sorted and unique, with query and fragment removed and relative links resolved;
- a link to another host or port is left out;
- a 404, a refused connection and a non-HTML body each give [];
- no request carries an Authorization header.

**The inventory file.** `inventory/test_inventory.py` holds `TestScreenInventoryFile`:
- `write` creates `<folder>/screen-inventory.json` with kebab-case keys, sorted keys and "\n" line ends;
- a second write of the same inventory returns False and leaves the file's bytes and mtime unchanged (AC9);
- `read` gives back the ordered inventory, or None when the file is absent;
- an unparsable file raises `SEScreenInventoryUnwritableError`.

**The coverage rows.** `coverage/test_coverage.py` holds `TestScreenCoverage`:
- `items` gives one SCREEN `SpecInventoryItem` per route screen, named `<route> (Proposed)`, by owner (screens_owner, else the interface name), and none for link screens;
- `write` writes the rows to the coverage file of `SpecCoverageFile` under the folder, and a second write gives the same file content.

**The view.** `view/test_view.py` holds `TestScreenView`. Build `TerminalConsole` the way the tests of `module/adoption/linter/view/` do, and assert that the output lists:
- the route screens with file:line in forward slashes and "(Proposed)";
- the link screens under their own heading;
- every miss as "not reached" with its cause;
- the interfaces not captured;
- for `no_interface`, its `NO_INTERFACE` text;
- for `failure`, the error's message, its action and the last output lines.

Write the tests only (BR-F5-02).

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.link.link
- class ScreenLinks:
  def __init__(self, base_url: str, timeout_s: int, logger: Optional[Logger] = None) -> None
  def links_of(self, route: str) -> List[str]:
    - GETs base_url + route with urllib.request, with timeout timeout_s and no credential or Authorization header.
    - Parses the HTML with html.parser and returns the paths of the &lt;a href> links of the same scheme, host and port. Relative links are resolved against the page, query and fragment removed. Each path starts with "/", sorted and unique.
    - A URL or HTTP error, or a Content-Type that is not text/html, gives [] with a WARNING.

Module hscaffold.module.adoption.screen.inventory.inventory
- class ScreenInventoryFile:
  NAME: ClassVar[str] = "screen-inventory.json"
  def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None. folder is specs.retro.folder, relative to root.
  @property def path(self) -> Path: root / folder / NAME.
  def read(self) -> Optional[ScreenInventory]:
    - ScreenInventory is hscaffold.model.module.adoption.screen.inventory.inventory.ScreenInventory.
    - Returns None when the file does not exist.
    - Raises SEScreenInventoryUnwritableError (hscaffold.module.adoption.screen.exception) when the file cannot be read or parsed.
  def write(self, inventory: ScreenInventory) -> bool:
    - Writes inventory.ordered() as JSON: by alias, keys sorted, indent 2, UTF-8, "\n" line ends and a final newline. Creates the folder when needed.
    - Returns False, and does not touch the file, when its content is already the same.
    - Raises SEScreenInventoryUnwritableError on an OSError.

Module hscaffold.module.adoption.screen.coverage.coverage
- class ScreenCoverage:
  PROPOSED: ClassVar[str] = " (Proposed)"
  def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None
  def items(self, inventory: ScreenInventory, interfaces: Sequence[InterfaceConfig]) -> Dict[str, List[SpecInventoryItem]]:
    - SpecInventoryItem is hscaffold.model.module.spec.inventory.item.item.SpecInventoryItem; InterfaceConfig is hscaffold.model.core.config.interface.config.InterfaceConfig.
    - Groups by owner: the interface's screens_owner, else its name.
    - Gives one SpecInventoryItem(kind=CodeItemKind.SCREEN, name=&lt;route> + PROPOSED, file=&lt;file>, line=&lt;line>, owner=&lt;owner>, pack=&lt;pack>) per screen of origin ROUTE, sorted by (file, line, name).
    - Screens of origin LINK have no file and give no item.
  def write(self, inventory: ScreenInventory, interfaces: Sequence[InterfaceConfig]) -> int: for each owner, calls SpecCoverageFile(root, folder, owner).write(items, [CodeItemKind.SCREEN]) (hscaffold.module.spec.coverage.file.file.SpecCoverageFile), and returns the sum of the counts it returns.

Module hscaffold.module.adoption.screen.view.view
- class ScreenView:
  NO_INTERFACE: ClassVar[str] = "No graphical interface: no screen to find, nothing written."
  def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None. TerminalConsole is hscaffold.core.terminal.output.console.console.TerminalConsole.
  def no_interface(self) -> None: prints NO_INTERFACE.
  def display(self, inventory: ScreenInventory) -> None: prints, in this order:
    - the screens found from the routes: route, file:line with forward slashes, states reached, and "(Proposed)";
    - under a heading of their own, the screens found by following links;
    - each miss as "not reached", with its route, state, account and cause;
    - each interface not captured.
  def failure(self, error: SEScreenError, output: Sequence[str]) -> None: prints the error's message and its action, then the last lines of the application's output when given.

### <a id="k07"></a>K07: Tests of the running application and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/screen/application/test_application.py`
- `tests/module/adoption/screen/application/helpers.py`
- `tests/module/adoption/screen/application/factory/test_factory.py`

**Done when:** `uv run pytest tests/module/adoption/screen/application -n 2` collects the files and fails only because the modules of the interface do not exist yet. `uv run pytest tests/convention -n 2` passes on these files.

**Brief:**

Write the tests of `RunningApplication`. It starts the application with the start command through the system's shell, waits until the base address answers within the time-out, and stops it with all its child processes. This follows REQ-T12-07 criteria 1, 2 and 7 (docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md), UC-F10-06 error flows 4a and 7a (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md), the platforms budget (docs/specs/05-non-functional/platforms.md) and TICKET acceptance criteria 5 and 7.

**helpers.py.** It writes small Python scripts of the standard library into `tmp_path` and builds their start commands: `"<sys.executable>" serve.py <port>`, quoted for the shell of each system. Keep the sources as values the functions return; no module-level constant, if the convention tests refuse one. The scripts are:
- a server that answers on its port;
- one that also starts a child process which keeps running;
- one that prints lines then never listens;
- one that exits at once.
Find a free port with a bound socket on port 0.

**test_application.py** holds `TestRunningApplication`. Drive coroutines with `asyncio.run`, never async tests (async-test rule).
- `initialize` returns once the address answers, `answered` is True and `pid` is set.
- `close` stops the process and its child: their pids are gone, checked with `os.kill(pid, 0)` on POSIX and `tasklist` on Windows.
- A script that never listens raises `SEScreenStartTimeoutError` after `start_timeout_s=2`. `output` holds its last printed lines, at most `OUTPUT_LINES`. No process is left.
- A script that exits raises `SEScreenStartError`.
- `close` after a failed `initialize`, and `close` twice, raise nothing.
- The application's folder holds the same files after the run (AC8).
- The tests run on Linux, macOS and Windows. Skip nothing by system unless the stdlib lacks the call.

**factory/test_factory.py** holds `TestRunningApplicationFactory`: `create()` gives a new `RunningApplication` with the given settings, not started.

Write the tests only (BR-F5-02).

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.application.application
- class RunningApplication(AsyncRunnable), with AsyncRunnable from hscaffold.core.runnable.asynchronous:
  OUTPUT_LINES: ClassVar[int] = 20
  POLL_INTERVAL_MS: ClassVar[int] = 250
  STOP_TIMEOUT_S: ClassVar[int] = 10
  def __init__(self, command: str, base_url: str, folder: Path, start_timeout_s: int, logger: Optional[Logger] = None) -> None
  Attributes, read after the run:
    - output (List[str]): the last OUTPUT_LINES lines the command printed, stdout and stderr merged;
    - answered (bool);
    - killed (bool): True when close had to kill it after STOP_TIMEOUT_S;
    - pid (Optional[int]).
  async def initialize(self) -> None:
    - Starts command through the system shell (asyncio.create_subprocess_shell) with folder as working folder.
    - Gives it its own process group: start_new_session=True on POSIX, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP on Windows.
    - Closes its stdin and reads its output into output.
    - Polls base_url with an HTTP GET every POLL_INTERVAL_MS until it answers. Any HTTP status counts as an answer, and the GET runs in a thread.
    - Raises SEScreenStartError when the process ends first, and SEScreenStartTimeoutError after start_timeout_s, both from hscaffold.module.adoption.screen.exception. Both name the command, say what to do, and stop the process tree before they are raised.
  async def run(self) -> None: waits until the application's process ends.
  async def close(self) -> None:
    - Stops the process and every child of it: on POSIX, os.killpg with SIGTERM, then SIGKILL after STOP_TIMEOUT_S; on Windows, taskkill /T /F /PID &lt;pid>.
    - Sets killed when it had to force it.
    - Never raises, and is safe after a failed or partial initialize and when called twice.
    - Writes nothing in folder.

Module hscaffold.module.adoption.screen.application.factory.factory
- class RunningApplicationFactory(RunnableFactory[RunningApplication]), with RunnableFactory from hscaffold.core.runnable.factory.factory:
  def __init__(self, command: str, base_url: str, folder: Path, start_timeout_s: int, logger: Optional[Logger] = None) -> None
  def create(self) -> RunningApplication: a new application with these settings, not started.

Errors used, from hscaffold.module.adoption.screen.exception: SEScreenError(SEAdoptionError) with EXIT_CODE ExitCode.FAILURE; SEScreenStartError(SEScreenError) and SEScreenStartTimeoutError(SEScreenError), both with EXIT_CODE ExitCode.FAILURE, each built with a message and an action.

### <a id="k08"></a>K08: Tests of the drive through the capture interface and of the screen step

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/screen/stand_in_capture.py`
- `tests/module/adoption/screen/drive/test_drive.py`
- `tests/module/adoption/screen/step/conftest.py`
- `tests/module/adoption/screen/step/helpers.py`
- `tests/module/adoption/screen/step/test_found.py`
- `tests/module/adoption/screen/step/test_refusal.py`
- `tests/module/adoption/screen/step/test_failure.py`
- `tests/module/adoption/screen/step/test_cleanup.py`

**Done when:** `uv run pytest tests/module/adoption/screen/drive tests/module/adoption/screen/step -n 2` collects the files and fails only because the modules of the interface do not exist yet. `uv run pytest tests/convention -n 2` passes on these files.

**Brief:**

Write the tests of `ScreenDrive` and of `ScreenStep`, the step of `hscaffold adopt` that finds the screens of a running application. They follow UC-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md, the main, alternative and error flows), FL-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md), BR-F10-01, BR-F10-05 and BR-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/), REQ-T12-07 (docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md), I-T12-01 (docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) and TICKET acceptance criteria 1 to 9.

**stand_in_capture.py** holds one class, `StandInCapture(Capture)`, a real implementation of the capture interface for the tests, with no browser:
- `capabilities()` fits kind web, engine browser and origin application;
- `capture(request)` GETs `request.target` with urllib in a thread;
- for state `normal` it writes a small file at `request.output` and returns a `CaptureResult`: size from the device, SHA-256 digest of the file, browser `stand-in`, the system name, duration 0, no blocked request, no warning;
- for any other state it raises `SECaptureStateNotReachedError`;
- an HTTP or URL error raises `SECaptureTargetUnreachableError`.

**drive/test_drive.py** holds `TestScreenDrive`:
- `requests()` gives one request per screen and state, in order, with origin application, target base-url + route, the first device and theme, and outputs in the given folder;
- `drive()` against a running stand-in server returns the screens with state `normal` and the account, and a miss with its cause for state `empty`;
- an unsupported interface gives misses whose cause holds "not captured".

**step/helpers.py and conftest.py** build a sample project in `tmp_path`:
- a FastAPI page module with three page routes (`/`, `/users`, `/settings`, each returning HTMLResponse), scanned only and never run;
- a stdlib `serve.py` that serves those three paths with links between them, plus a fourth page `/help` reached only by a link;
- a full valid `harness.yaml` written the way the existing tests of the configuration file write one. It sets `gui.interfaces` (one web interface), `gui.states: [normal, empty]`, `specs.retro.folder`, and `gui.adopt` (start-command `"<sys.executable>" serve.py <port>`, base-url `http://127.0.0.1:<port>`, start-timeout-s, accounts as each test needs);
- the step itself: `ScreenStep(AdoptState(root=tmp_path), console, registry, capture=StandInCapture, environment={...})`, run with `asyncio.run(step.execute())`. Use the registry, console and `AdoptState` the way the tests of `module/adoption/linter/step/` do;
- a command-line sample, with no gui section;
- a hash of the project's files, the retro folder left out.

**Four test classes, one per file:**
- `test_found.py`, `TestScreenStepFound`:
  - AC1: the inventory file has three route screens, each with its route, file, line and state `normal`, each proposed; `/help` is listed apart as a link screen;
  - AC6: state `empty` is a miss "not reached" with its cause, and no screen is invented;
  - AC9: two runs give byte-identical inventory files;
  - the coverage file holds the three rows `<route> (Proposed)`;
  - `AdoptStepRegistry().steps()` includes `ScreenStep`.
- `test_refusal.py`, `TestScreenStepRefusal`:
  - AC2: a project with no `harness.yaml`, or with no interface declared, prints `ScreenView.NO_INTERFACE`, writes nothing and leaves `exit_code` SUCCESS;
  - AC3: an account without kind, or kind real, gives `exit_code` USAGE and an output that names the account, and nothing is started or written;
  - a missing start-command gives USAGE.
- `test_failure.py`, `TestScreenStepFailure`:
  - AC4: an account whose credential-key resolves to nothing is named, its secret never appears in the output, the logs or the files, and its screens are listed "not reached" with a sign-in cause;
  - AC5: a command that never listens, with start-timeout-s 2, gives `exit_code` FAILURE, prints the command, its last output lines and the action, writes no inventory and leaves no process.
- `test_cleanup.py`, `TestScreenStepCleanup`:
  - AC7: after a run that ends and after one that fails, the application's process and its children are gone, and the folder given for the captures is removed;
  - AC8: the project's files, the retro folder left out, are unchanged.

Drive coroutines with `asyncio.run`. Write the tests only (BR-F5-02).

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.drive.drive
- class ScreenDrive:
  def __init__(self, gui: GuiConfig, interface: InterfaceConfig, base_url: str, output: Path, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, logger: Optional[Logger] = None) -> None
    - GuiConfig: hscaffold.model.core.config.interface.gui.config; InterfaceConfig: hscaffold.model.core.config.interface.config; CaptureRequest: hscaffold.model.module.spec.capture.request.request; Capture: hscaffold.module.spec.capture.capture.
    - capture builds the capture of I-T12-01 for a list of requests. A Capture subclass itself fits, since Capture(requests) is its constructor. When None, it is BrowserCaptureFactory(requests).create(), from hscaffold.module.spec.capture.browser.factory.factory.
    - output is a folder the caller owns, for the images; never the application's folder.
  def requests(self, screens: Sequence[FoundScreen]) -> List[CaptureRequest]: one request per screen and per state of gui.states, screens first then states, with:
    - interface=interface.name, kind=interface.kind;
    - engine=interface.engine, or InterfaceEngine.BROWSER when None;
    - origin=CaptureOrigin.APPLICATION (hscaffold.model.module.spec.capture.enums);
    - target=base_url + route, screen=route, state=&lt;state>;
    - device=interface.devices[0], theme=interface.themes[0];
    - locale, timezone, clock and timeout_s from gui.capture, or CaptureConfig() defaults when it is None;
    - output=str(output / f"{index}.png"), with index counting from 0.
  async def drive(self, screens: Sequence[FoundScreen], account: Optional[str]) -> Tuple[List[FoundScreen], List[ScreenMiss]]:
    - Builds the capture over requests(screens), runs await capture.execute(), and reads capture.outcomes in request order.
    - A CaptureResult adds its state, and the account, to its screen with FoundScreen.with_state.
    - SECaptureUnsupportedInterfaceError gives ScreenMiss(interface, route, state, account, cause="not captured: " + &lt;message>).
    - Any other SECaptureError gives ScreenMiss(interface, route, state, account, cause=&lt;the error's class name>: &lt;message>).
    - SECaptureUnavailableError (hscaffold.module.spec.capture.exception) is raised.
    - Returns the screens in the order given, and the misses.

Module hscaffold.module.adoption.screen.step.step
- class ScreenStep(AdoptStep), with AdoptStep from hscaffold.module.adoption.step.step:
  STAGE: ClassVar[AdoptStage] = AdoptStage.SCREEN
  def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None
  inventory (Optional[ScreenInventory]): None until a run builds one. exit_code (ExitCode): from AdoptStep.
  async def perform(self) -> None, in this order:
    1. Reads &lt;state.root>/harness.yaml with the engine's reader of harness.yaml. No file, gui None, or gui.is_declared False: ScreenView.no_interface(), exit_code SUCCESS, nothing written (BR-F10-01).
    2. gui.adopt None, or no start_command or base_url: SEScreenConfigMissingError.
    3. ScreenAccounts(gui.adopt.accounts, environment).check(): SEScreenAccountRefusedError, before anything starts.
    4. Scans each interface whose kind is web or mobile with ScreenRouteFinder over the registry's language packs, leaving out specs.retro.folder. Any other kind is added to not_captured.
    5. Starts the application with RunningApplicationFactory(start_command, base_url, state.root, start_timeout_s).create() and await initialize(). SEScreenStartError or SEScreenStartTimeoutError: ScreenView.failure(error, application.output), exit_code FAILURE, no inventory written.
    6. Follows links from "/" and each route screen with ScreenLinks, run in a thread. Adds new paths as FoundScreen origin LINK, sorted, while the total stays below gui.adopt.max_screens.
    7. Drives the screens in a temporary folder outside state.root, which it removes, with ScreenDrive. It drives once with account None when there is no account. Otherwise it drives once per account whose ScreenAccounts.secret() is not None, and an account with no secret gives one ScreenMiss per screen, with account=&lt;name> and cause "sign-in failed: no credential found for the account".
    8. In a finally, closes the application. A forced kill logs a WARNING and the view says so.
    9. Writes ScreenInventory(...).ordered() with ScreenInventoryFile(state.root, specs.retro.folder).write, and the coverage rows with ScreenCoverage.write.
    10. Prints the inventory with ScreenView.display.
    Every SEScreenError, and SECaptureUnavailableError, is caught: logged at ERROR, printed with ScreenView.failure, exit_code = error.EXIT_CODE. No secret is ever printed, logged or written.

Names used by the tests and pinned elsewhere in this plan: FoundScreen, ScreenMiss and ScreenInventory (with ordered, from_routes, from_links) of hscaffold.model.module.adoption.screen; AdoptStage.SCREEN; AccountConfig of hscaffold.model.core.config.interface.adopt.account.config; AdoptConfig of hscaffold.model.core.config.interface.adopt.config and GuiConfig.adopt; ScreenView.NO_INTERFACE of hscaffold.module.adoption.screen.view.view; ScreenInventoryFile.NAME = "screen-inventory.json" of hscaffold.module.adoption.screen.inventory.inventory; SEScreenAccountRefusedError and SEScreenConfigMissingError (EXIT_CODE USAGE), and SEScreenStartTimeoutError (FAILURE), of hscaffold.module.adoption.screen.exception.

### <a id="k09"></a>K09: The gui.adopt configuration models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K13](#k13), [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/interface/adopt/__init__.py`
- `src/hscaffold/model/core/config/interface/adopt/config.py`
- `src/hscaffold/model/core/config/interface/adopt/exception/__init__.py`
- `src/hscaffold/model/core/config/interface/adopt/exception/adopt_config_exceptions.py`
- `src/hscaffold/model/core/config/interface/adopt/account/__init__.py`
- `src/hscaffold/model/core/config/interface/adopt/account/config.py`
- `src/hscaffold/model/core/config/interface/adopt/account/enums.py`
- `src/hscaffold/model/core/config/interface/adopt/account/exception/__init__.py`
- `src/hscaffold/model/core/config/interface/adopt/account/exception/account_config_exceptions.py`
- `src/hscaffold/model/core/config/interface/gui/config.py`

**Done when:** `uv run pytest tests/model/core/config/interface -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/model/core/config/interface` and `uv run mypy src/hscaffold/model/core/config/interface` print no error.

**Brief:**

Build the Proposed adoption keys of harness.yaml as Pydantic configuration sections: `AdoptConfig` with its `AccountConfig` entries and the `AccountKind` enum, and add `adopt` to `GuiConfig`. They follow UC-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md, Commands and configuration), REQ-T12-07 criteria 1 and 4 (docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md), BR-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md) and REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md).

Write them like `CaptureConfig` in `src/hscaffold/model/core/config/interface/capture/`, which is on develop: same base, model_config, aliases and validators. Models import only `hscaffold.model` and `hscaffold.core.exception` and never log (D37). Each field has a `Field(description=...)` and a `validate_<field>` (mode="before") that raises its own exception. Write messages as `Invalid <field>: {value!r}.` then `Must ...`. Every exception package re-exports its file in a sorted `__all__`. Follow AGENT.md (File shape, Pydantic models, Exceptions, Docstrings). Make the tests of K01 pass and change no test.

Interface (the tests and the code meet on it): Module hscaffold.model.core.config.interface.adopt.account.enums
- @unique class AccountKind(StrEnum): REAL = "real" (an account marked real), TEST = "test" (a test account).

Module hscaffold.model.core.config.interface.adopt.account.exception (re-exports, sorted __all__) of account_config_exceptions.py:
- class SEInvalidAccountConfigException(SEInvalidHarnessConfigException), first; then SEAccountConfigInvalidCredentialKey, SEAccountConfigInvalidKind, SEAccountConfigInvalidName, SEAccountConfigInvalidRole, each a subclass of SEInvalidAccountConfigException. SEInvalidHarnessConfigException is the base CaptureConfig's exceptions use.

Module hscaffold.model.core.config.interface.adopt.account.config
- class AccountConfig(HarnessSection), with the same base, model_config and kebab-case aliases as CaptureConfig (hscaffold.model.core.config.interface.capture.config):
  SECTION: ClassVar[str] = "gui.adopt.accounts"
  NAME_PATTERN: ClassVar[str] = r"^[A-Za-z0-9][A-Za-z0-9_.-]*$"
  name: str, required. Stripped, and must match NAME_PATTERN, else SEAccountConfigInvalidName.
  role: Optional[str] = None. A stripped non-empty string or None, else SEAccountConfigInvalidRole.
  kind: Optional[AccountKind] = None. An AccountKind or its value. None is kept, so that the step can refuse the account by name. Anything else raises SEAccountConfigInvalidKind.
  credential_key: str, key "credential-key", required. A stripped non-empty string with no whitespace, else SEAccountConfigInvalidCredentialKey. It names a keyring entry or an environment variable, never a secret.
  @property def is_test(self) -> bool: True only when kind is AccountKind.TEST.

Module hscaffold.model.core.config.interface.adopt.exception (re-exports, sorted __all__) of adopt_config_exceptions.py:
- class SEInvalidAdoptConfigException(SEInvalidHarnessConfigException), first; then SEAdoptConfigInvalidAccounts, SEAdoptConfigInvalidBaseUrl, SEAdoptConfigInvalidMaxScreens, SEAdoptConfigInvalidStartCommand, SEAdoptConfigInvalidStartTimeoutS, each a subclass of SEInvalidAdoptConfigException.

Module hscaffold.model.core.config.interface.adopt.config
- class AdoptConfig(HarnessSection), configured like CaptureConfig:
  SECTION: ClassVar[str] = "gui.adopt"
  MAX_SCREENS_MIN: ClassVar[int] = 1
  START_TIMEOUT_S_MIN: ClassVar[int] = 1
  start_command: Optional[str] = None, key "start-command". A stripped non-empty string or None, else SEAdoptConfigInvalidStartCommand.
  base_url: Optional[str] = None, key "base-url". None, or an http:// or https:// address with a host, its trailing "/" removed. Anything else raises SEAdoptConfigInvalidBaseUrl.
  accounts: List[AccountConfig] = []. None becomes []. Takes a list of mappings or AccountConfig, else SEAdoptConfigInvalidAccounts. Two accounts with the same name also raise SEAdoptConfigInvalidAccounts.
  max_screens: int = 50, key "max-screens". An int >= MAX_SCREENS_MIN, bool refused, else SEAdoptConfigInvalidMaxScreens.
  start_timeout_s: int = 120, key "start-timeout-s". An int >= START_TIMEOUT_S_MIN, bool refused, else SEAdoptConfigInvalidStartTimeoutS.

Module hscaffold.model.core.config.interface.gui.config
- GuiConfig gains the field adopt: Optional[AdoptConfig] = None ("The adoption settings, absent unless written."), validated like its capture field. Nothing else of GuiConfig changes.

### <a id="k10"></a>K10: The screen inventory models and the screen stage

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K13](#k13), [K14](#k14), [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/adoption/step/enums.py`
- `src/hscaffold/model/module/adoption/screen/__init__.py`
- `src/hscaffold/model/module/adoption/screen/enums.py`
- `src/hscaffold/model/module/adoption/screen/found/__init__.py`
- `src/hscaffold/model/module/adoption/screen/found/found.py`
- `src/hscaffold/model/module/adoption/screen/found/exception/__init__.py`
- `src/hscaffold/model/module/adoption/screen/found/exception/found_screen_exceptions.py`
- `src/hscaffold/model/module/adoption/screen/miss/__init__.py`
- `src/hscaffold/model/module/adoption/screen/miss/miss.py`
- `src/hscaffold/model/module/adoption/screen/miss/exception/__init__.py`
- `src/hscaffold/model/module/adoption/screen/miss/exception/screen_miss_exceptions.py`
- `src/hscaffold/model/module/adoption/screen/inventory/__init__.py`
- `src/hscaffold/model/module/adoption/screen/inventory/inventory.py`
- `src/hscaffold/model/module/adoption/screen/inventory/exception/__init__.py`
- `src/hscaffold/model/module/adoption/screen/inventory/exception/screen_inventory_exceptions.py`

**Done when:** `uv run pytest tests/model/module/adoption -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/model/module/adoption` and `uv run mypy src/hscaffold/model/module/adoption` print no error.

**Brief:**

Build the models of the screen inventory and add the stage `SCREEN` to `AdoptStage`, so that the step registry finds `hscaffold.module.adoption.screen.step.step`. They follow:
- UC-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md): the inventory with route, file, kind and states found;
- BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md): every screen marked Proposed;
- E-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md) and E-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md);
- REQ-T12-07 criterion 6 (docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md): a screen or state not reached is listed with its cause and never invented.

Write them like `AdoptState` and the models of `model/module/adoption/scan/`. Use Pydantic, never dataclasses, and import only `hscaffold.model` and `hscaffold.core.exception`, with no log (D37). Each field has its description and its validator. The enums sit in `enums.py`, sorted, with `@unique`. The exceptions are grouped with their base first and re-exported in a sorted `__all__`. Keep the members of `AdoptStage` in their order, SCREEN placed after INSTALL and before IMPORTER, and update its docstring (Attributes and Notes). Follow AGENT.md. Make the tests of K02 pass and change no test.

Interface (the tests and the code meet on it): Module hscaffold.model.module.adoption.step.enums
- AdoptStage gains SCREEN = "screen" ("Find the screens of a running application."), placed after INSTALL and before IMPORTER. Its docstring's Attributes list it.

Module hscaffold.model.module.adoption.screen.enums
- @unique class ScreenOrigin(StrEnum): LINK = "link" (reached by following a link from a page), ROUTE = "route" (found from a route a language pack scanned).

Module hscaffold.model.module.adoption.screen.found.found
- class FoundScreen(BaseModel). model_config: extra="forbid", frozen=True, alias_generator replacing "_" with "-", validate_by_alias, validate_by_name, serialize_by_alias, as in AdoptState.
  LINE_MIN: ClassVar[int] = 1
  interface: str. Stripped non-empty, else SEFoundScreenInvalidInterface.
  kind: InterfaceKind (hscaffold.model.core.config.interface.enums). An InterfaceKind or its value, else SEFoundScreenInvalidKind.
  route: str. Stripped, starting with "/", else SEFoundScreenInvalidRoute.
  origin: ScreenOrigin. A ScreenOrigin or its value, else SEFoundScreenInvalidOrigin.
  file: Optional[str] = None. A relative POSIX path: no backslash, no leading "/", no drive, no ".." segment. Else SEFoundScreenInvalidFile.
  line: Optional[int] = None. An int >= LINE_MIN, bool refused, else SEFoundScreenInvalidLine.
  pack: Optional[str] = None. The id of the pack that found the route: a stripped non-empty string or None, else SEFoundScreenInvalidPack.
  accounts: List[str] = []. The names of the test accounts that reached it, kept sorted and unique. None becomes []. Else SEFoundScreenInvalidAccounts.
  states: List[str] = []. The states reached, kept sorted and unique. None becomes []. Else SEFoundScreenInvalidStates.
  proposed: bool = True. Must be True (BR-F10-05), else SEFoundScreenInvalidProposed.
  @model_validator(mode="after"): origin ROUTE needs file, line and pack; origin LINK has none of them. Else SEFoundScreenNoSource.
  def with_state(self, state: str, account: Optional[str]) -> FoundScreen: a copy with the state added, and the account too when given, both lists kept sorted and unique.
- Exceptions in found/exception/found_screen_exceptions.py, re-exported by hscaffold.model.module.adoption.screen.found.exception (sorted __all__). SEInvalidFoundScreenException(SEInvalidModelException) comes first, then SEFoundScreenInvalidAccounts, SEFoundScreenInvalidFile, SEFoundScreenInvalidInterface, SEFoundScreenInvalidKind, SEFoundScreenInvalidLine, SEFoundScreenInvalidOrigin, SEFoundScreenInvalidPack, SEFoundScreenInvalidProposed, SEFoundScreenInvalidRoute, SEFoundScreenInvalidStates and SEFoundScreenNoSource, each a subclass of SEInvalidFoundScreenException.

Module hscaffold.model.module.adoption.screen.miss.miss
- class ScreenMiss(BaseModel), with the same model_config as FoundScreen:
  interface: str. Stripped non-empty, else SEScreenMissInvalidInterface.
  route: str. Stripped, starting with "/", else SEScreenMissInvalidRoute.
  state: Optional[str] = None. None means the whole screen was not reached. Else a stripped non-empty string, or SEScreenMissInvalidState.
  account: Optional[str] = None. A stripped non-empty string or None, else SEScreenMissInvalidAccount.
  cause: str. Stripped non-empty, else SEScreenMissInvalidCause.
- Exceptions in miss/exception/screen_miss_exceptions.py, re-exported by hscaffold.model.module.adoption.screen.miss.exception. SEInvalidScreenMissException(SEInvalidModelException) comes first, then SEScreenMissInvalidAccount, SEScreenMissInvalidCause, SEScreenMissInvalidInterface, SEScreenMissInvalidRoute and SEScreenMissInvalidState.

Module hscaffold.model.module.adoption.screen.inventory.inventory
- class ScreenInventory(BaseModel), with the same model_config as FoundScreen:
  VERSION_MIN: ClassVar[int] = 1
  version: int = 1. An int >= VERSION_MIN, bool refused, else SEScreenInventoryInvalidVersion.
  screens: List[FoundScreen] = []. None becomes []. Not a list of FoundScreen or mappings: SEScreenInventoryInvalidScreens. Two screens with the same interface and route: SEScreenInventoryDuplicateScreen.
  misses: List[ScreenMiss] = []. None becomes []. Else SEScreenInventoryInvalidMisses.
  not_captured: List[str] = [], key "not-captured". The names of the interfaces not captured, kept sorted and unique, else SEScreenInventoryInvalidNotCaptured.
  def ordered(self) -> ScreenInventory: a copy with the screens sorted by (ROUTE before LINK, interface, route) and the misses by (interface, route, state or "", account or "", cause).
  def screen(self, interface: str, route: str) -> Optional[FoundScreen]
  def from_routes(self) -> List[FoundScreen]: the screens of origin ROUTE, in order.
  def from_links(self) -> List[FoundScreen]: the screens of origin LINK, in order.
- Exceptions in inventory/exception/screen_inventory_exceptions.py, re-exported by hscaffold.model.module.adoption.screen.inventory.exception. SEInvalidScreenInventoryException(SEInvalidModelException) comes first, then SEScreenInventoryDuplicateScreen, SEScreenInventoryInvalidMisses, SEScreenInventoryInvalidNotCaptured, SEScreenInventoryInvalidScreens and SEScreenInventoryInvalidVersion.

Every model exception takes a message and an action, as in AdoptState: SEFoundScreenInvalidRoute(f"Invalid route: {value!r}.", "Must start with /.").

### <a id="k11"></a>K11: The Python route scanner, wired into the Python pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K13](#k13), [K16](#k16), [K17](#k17), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/python/route/__init__.py`
- `src/hscaffold/extension/pack/python/route/route.py`
- `src/hscaffold/extension/pack/python/code/item/scanner.py`
- `tests/extension/pack/python/code/item/test_scanner.py`
- `tests/extension/pack/python/test_other_operations.py`

**Done when:** `uv run pytest tests/extension/pack/python -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/extension/pack/python` and `uv run mypy src/hscaffold/extension/pack/python` print no error.

**Brief:**

Build `PythonRouteScanner` in `extension/pack/python/route/`. It finds the Python routes that serve a page (FastAPI and Starlette HTML responses and templates, Flask `render_template`). Wire it into `PythonCodeItemScanner` so that `PythonPack.scan(path, source)` returns the screens as SCREEN items beside their ROUTE items, with file and line, as I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md: `scan(path, source)`, a file it cannot parse reported as a gap) and UC-F10-06 step 3 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) state. The repository layout (docs/specs/03-technical/repository-layout.md) places the readers of a language in its pack.

- Parse with `ast`, like the existing scanner.
- Do not change `src/hscaffold/extension/pack/python/python.py` or `pack.py`: ticket T5.29 holds them, and the wiring goes through the scanner only.
- The pack imports only the engine's interfaces, never another pack or adapter.
- Every class subclasses `CodeItemScanner`, since they share `items_of`.
- Constants are `ClassVar`s.
- Follow AGENT.md: docstrings, logging (DEBUG for decisions, never an f-string), no module-level code.
- Make the tests of K03 pass, and keep the existing tests of `tests/extension/pack/python/` passing. Report in `blocked_by` any existing test that expects the old `KINDS` of `PythonCodeItemScanner`, rather than changing it.

Interface (the tests and the code meet on it): Module hscaffold.extension.pack.python.route.route
- class PythonRouteScanner(CodeItemScanner). The base is hscaffold.extension.pack.scanner.CodeItemScanner; CodeItem is hscaffold.model.extension.pack.code.item.item.CodeItem; CodeItemKind is hscaffold.model.extension.pack.enums.CodeItemKind.
  KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (CodeItemKind.ROUTE, CodeItemKind.SCREEN)
  EXTENSIONS: ClassVar[Tuple[str, ...]] = (".py",)
  PAGE_CALLS: ClassVar[Tuple[str, ...]] = ("TemplateResponse", "HTMLResponse", "render_template")
  PAGE_DECORATORS: ClassVar[Tuple[str, ...]] = ("get", "route")
  def __init__(self, logger: Optional[Logger] = None) -> None
  def items_of(self, path: str, source: str) -> List[CodeItem]
- Behaviour:
  - A screen route is a function or async function decorated by &lt;name>.get("/path") or &lt;name>.route("/path"). For route, methods= is absent or holds "GET". The path may be the first argument or path=. Its decorator also has response_class=HTMLResponse, or its body calls one of PAGE_CALLS, as a name or as an attribute.
  - Each screen route gives CodeItem(kind=CodeItemKind.ROUTE, name="GET &lt;path>", file=path, line=&lt;decorator line>, last_line=&lt;function end line>) and CodeItem(kind=CodeItemKind.SCREEN, name=&lt;function name>, with the same file, line and last_line).
  - Nothing else is returned: API routes, jobs and classes give no item.
  - A path whose suffix is not in EXTENSIONS gives [].
  - A source that does not parse gives one CodeItem(kind=CodeItemKind.GAP, name=&lt;the reason>, file=path, line=1), and the scanner never raises.
  - Items are sorted by (line, kind value, name).

Module hscaffold.extension.pack.python.code.item.scanner
- PythonCodeItemScanner.KINDS gains CodeItemKind.SCREEN.
- items_of(path, source) also returns the items of PythonRouteScanner for the same file, merged with its own. An identical CodeItem is kept once, a GAP at most once, and the order is (line, kind value, name). Its other items do not change.
- So PythonPack().scan(path, source) returns the SCREEN items, and PythonPack().scanned_kinds() lists CodeItemKind.SCREEN.

### <a id="k12"></a>K12: The TypeScript route scanner, wired into the TypeScript pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/typescript/route/__init__.py`
- `src/hscaffold/extension/pack/typescript/route/route.py`
- `src/hscaffold/extension/pack/typescript/code/scanner.py`

**Done when:** `uv run pytest tests/extension/pack/typescript -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/extension/pack/typescript` and `uv run mypy src/hscaffold/extension/pack/typescript` print no error.

**Brief:**

Build `TypeScriptRouteScanner` in `extension/pack/typescript/route/`. It finds the file-system routes of `pages/` folders (Next.js pages router, Nuxt) and of the Next.js `app/` router from the file's path, and gives a ROUTE and a SCREEN item for each. Wire it into `TypeScriptCodeItemScanner.items_of`, so that `TypeScriptPack.scan(path, source)` returns them beside the router-file routes it finds already. This follows I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) and UC-F10-06 step 3 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md). The readers of a language sit in its pack (docs/specs/03-technical/repository-layout.md).

- Paths are POSIX.
- The scanner never reads the source and never raises.
- Do not change `typescript.py`: the wiring goes through the scanner.
- The pack imports only the engine's interfaces.
- Constants are `ClassVar`s.
- Follow AGENT.md: docstrings, lazy logging, no module-level code.
- Make the tests of K04 pass and keep the existing tests of `tests/extension/pack/typescript/` passing. Report any existing test that conflicts in `blocked_by`.

Interface (the tests and the code meet on it): Module hscaffold.extension.pack.typescript.route.route
- class TypeScriptRouteScanner(CodeItemScanner). The base is hscaffold.extension.pack.scanner.CodeItemScanner; CodeItem is hscaffold.model.extension.pack.code.item.item.CodeItem; CodeItemKind is hscaffold.model.extension.pack.enums.CodeItemKind.
  KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (CodeItemKind.ROUTE, CodeItemKind.SCREEN)
  EXTENSIONS: ClassVar[Tuple[str, ...]] = (".tsx", ".jsx", ".ts", ".js", ".vue")
  PAGES_FOLDER: ClassVar[str] = "pages"
  APP_FOLDER: ClassVar[str] = "app"
  PAGE_FILE: ClassVar[str] = "page"
  INDEX_FILE: ClassVar[str] = "index"
  SKIPPED: ClassVar[Tuple[str, ...]] = ("_app", "_document", "_error", "api")
  def __init__(self, logger: Optional[Logger] = None) -> None
  def items_of(self, path: str, source: str) -> List[CodeItem]
- Behaviour (from the POSIX path only, the source never parsed, never raises):
  - A file below a "pages" folder segment, with a suffix of EXTENSIONS, gives a route when neither its stem nor a folder after "pages" is in SKIPPED or starts with "_". The route is "/" joined with the segments after "pages", the suffix removed and a last "index" dropped: "pages/index.vue" gives "/", "src/pages/users/[id].tsx" gives "/users/[id]", "pages/users/index.tsx" gives "/users".
  - A file named page.&lt;ext> below an "app" folder segment gives "/" joined with the segments between "app" and the file, route groups "(name)" left out: "app/page.tsx" gives "/", "app/(shop)/cart/page.tsx" gives "/cart".
  - Each route gives two items, in this order: CodeItem(kind=CodeItemKind.ROUTE, name=&lt;route>, file=path, line=1) and CodeItem(kind=CodeItemKind.SCREEN, name=&lt;route>, file=path, line=1).
  - Any other file gives [].

Module hscaffold.extension.pack.typescript.code.scanner
- TypeScriptCodeItemScanner.items_of(path, source) also returns the items of TypeScriptRouteScanner for the same file, merged with its own without duplicates (an identical CodeItem kept once), sorted by (line, kind value, name).
- The items it returned before are unchanged.
- So TypeScriptPack().scan(path, source) returns them.

### <a id="k13"></a>K13: Screen errors, test accounts and the route finder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K09](#k09), [K10](#k10), [K11](#k11) | [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/screen/__init__.py`
- `src/hscaffold/module/adoption/screen/exception/__init__.py`
- `src/hscaffold/module/adoption/screen/exception/screen_errors.py`
- `src/hscaffold/module/adoption/screen/account/__init__.py`
- `src/hscaffold/module/adoption/screen/account/account.py`
- `src/hscaffold/module/adoption/screen/route/__init__.py`
- `src/hscaffold/module/adoption/screen/route/route.py`

**Done when:** `uv run pytest tests/module/adoption/screen/exception tests/module/adoption/screen/account tests/module/adoption/screen/route -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/adoption/screen` and `uv run mypy src/hscaffold/module/adoption/screen` print no error.

**Brief:**

Create the package `src/hscaffold/module/adoption/screen/` (repository layout, docs/specs/03-technical/repository-layout.md: the code of `adopt` sits in `module/adoption/`). Build three pieces.

**The error family `SEScreenError`.** I-T12-01 (docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) gives the exit codes: a refusal 2, a failure 1.

**`ScreenAccounts`.** It refuses an account not marked `kind: test`, or marked real, before anything starts, and names it (BR-F10-06, docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md; UC-F10-06 error flow 5d, docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md). It resolves an account's secret from the environment variable, then the OS keyring, by its credential-key, and never logs it (REQ-T08-03, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md; security budget docs/specs/05-non-functional/security.md).

**`ScreenRouteFinder`.** It turns the SCREEN and ROUTE items of `LanguagePack.scan` into `FoundScreen` entries with file and line (I-T02-01, docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md; UC-F10-06 step 3). It reads only, and prints paths with forward slashes (platforms budget, docs/specs/05-non-functional/platforms.md).

Rules for all three:
- Exceptions follow the shape of `src/hscaffold/module/adoption/exception/adoption_errors.py`: family base first, the others sorted, re-exported in a sorted `__all__`.
- Log at ERROR just before each raise. Use the `exception-and-log-messages` skill for every message.
- Never pass a logger when creating a class.
- No module-level code.
- Make the tests of K05 pass and change no test.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.exception (re-exports, sorted __all__) of screen_errors.py:
- class SEScreenError(SEAdoptionError), with SEAdoptionError from hscaffold.module.adoption.exception. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums). Built like SEAdoptionError, with a message and an action: SEScreenError("&lt;message>", "&lt;action>").
- class SEScreenAccountRefusedError(SEScreenError), EXIT_CODE = ExitCode.USAGE. An account is not marked kind: test, or is marked real. Its message names the account.
- class SEScreenConfigMissingError(SEScreenError), EXIT_CODE = ExitCode.USAGE. gui.adopt, gui.adopt.start-command or gui.adopt.base-url is not given.
- class SEScreenInventoryUnwritableError(SEScreenError), EXIT_CODE = ExitCode.FAILURE. The inventory file cannot be read or written.
- class SEScreenStartError(SEScreenError), EXIT_CODE = ExitCode.FAILURE. The start command ended before the address answered.
- class SEScreenStartTimeoutError(SEScreenError), EXIT_CODE = ExitCode.FAILURE. The address did not answer within gui.adopt.start-timeout-s.

Module hscaffold.module.adoption.screen.account.account
- class ScreenAccounts:
  def __init__(self, accounts: Sequence[AccountConfig], environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None. AccountConfig is hscaffold.model.core.config.interface.adopt.account.config.AccountConfig. environment defaults to os.environ.
  def check(self) -> None: raises SEScreenAccountRefusedError for the first account, in the order given, whose is_test is False. The message names the account and its kind ("none" when absent), never a credential.
  def secret(self, account: AccountConfig) -> Optional[str]: the value of the environment variable named account.credential_key, when it is set and non-empty. Else the keyring entry keyring.get_password(CredentialStore.SERVICE, account.credential_key), with CredentialStore from hscaffold.core.credential.store. Else None. A keyring error gives None, with a WARNING that names the account and type(error).__name__ only. The secret appears nowhere but in the return value: no log, no message.

Module hscaffold.module.adoption.screen.route.route
- class ScreenRouteFinder:
  SKIPPED_FOLDERS: ClassVar[Tuple[str, ...]] = (".git", "node_modules", ".venv", "__pycache__", "dist", "build")
  def __init__(self, root: Path, packs: Sequence[Tuple[str, LanguagePack]], skipped: Sequence[str] = (), logger: Optional[Logger] = None) -> None
    - packs: pairs of (pack id, pack), with LanguagePack from hscaffold.extension.pack.pack.
    - skipped: more relative POSIX folders to leave out, such as specs.retro.folder.
  def has_scanner(self) -> bool: True when the scanned_kinds() of one of the packs holds CodeItemKind.SCREEN.
  def find(self, interface: InterfaceConfig) -> List[FoundScreen]:
    - InterfaceConfig is hscaffold.model.core.config.interface.config.InterfaceConfig; FoundScreen is hscaffold.model.module.adoption.screen.found.found.FoundScreen.
    - Walks every file below root in sorted order, leaving out hidden folders, SKIPPED_FOLDERS and skipped. Each file is read as UTF-8; an unreadable file is skipped with a WARNING.
    - Calls pack.scan(&lt;relative POSIX path>, source) of every pack whose scanned_kinds() holds CodeItemKind.SCREEN.
    - Pairs each SCREEN item with the ROUTE item of the same file and line. The route is the last space-separated word of the ROUTE item's name ("GET /a" gives "/a").
    - Leaves out a SCREEN item with no ROUTE item beside it, a route that does not start with "/", GAP items and other kinds.
    - Each pair gives FoundScreen(interface=interface.name, kind=interface.kind, route=&lt;route>, origin=ScreenOrigin.ROUTE, file=&lt;relative POSIX path>, line=&lt;line>, pack=&lt;pack id>).
    - Keeps one screen per route, the first by (file, line), and sorts them by route.
    - Reads only and writes nothing.

### <a id="k14"></a>K14: Link follower, inventory file, coverage rows and view

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K10](#k10), [K13](#k13) | [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/screen/link/__init__.py`
- `src/hscaffold/module/adoption/screen/link/link.py`
- `src/hscaffold/module/adoption/screen/inventory/__init__.py`
- `src/hscaffold/module/adoption/screen/inventory/inventory.py`
- `src/hscaffold/module/adoption/screen/coverage/__init__.py`
- `src/hscaffold/module/adoption/screen/coverage/coverage.py`
- `src/hscaffold/module/adoption/screen/view/__init__.py`
- `src/hscaffold/module/adoption/screen/view/view.py`
- `src/hscaffold/module/adoption/screen/link/anchor/__init__.py`
- `src/hscaffold/module/adoption/screen/link/anchor/anchor.py`

**Done when:** `uv run pytest tests/module/adoption/screen/link tests/module/adoption/screen/inventory tests/module/adoption/screen/coverage tests/module/adoption/screen/view -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/adoption/screen` and `uv run mypy src/hscaffold/module/adoption/screen` print no error.

**Brief:**

Build four pieces of `module/adoption/screen/`, following UC-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md, steps 6 to 8, Files written):
- `ScreenLinks`: follows the same-origin links of a page, with the standard library only (urllib, html.parser), and never sends a credential (step 6).
- `ScreenInventoryFile`: writes the inventory under `specs.retro.folder`, the same bytes on every run (TICKET AC9, REQ-T01-03 docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md). Open files with `encoding="utf-8"` and `newline="\n"`.
- `ScreenCoverage`: writes the screen rows of the coverage file (E-F4-03, docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md) through `SpecCoverageFile` of T3.08, each named with "(Proposed)" (BR-F10-05, docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md).
- `ScreenView`: prints the screens found, the ones found by following links listed apart, the ones not reached with their cause, the ones not captured, and failures with the command's last output and the action (REQ-T09-06, docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md). Use `TerminalConsole` the way `src/hscaffold/module/adoption/linter/view/view.py` and the other adoption views do, and print paths with forward slashes.

Follow AGENT.md: logging levels, ERROR before each raise, messages, docstrings, no module-level code, data names in kebab-case (D38). Make the tests of K06 pass and change no test.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.link.link
- class ScreenLinks:
  def __init__(self, base_url: str, timeout_s: int, logger: Optional[Logger] = None) -> None
  def links_of(self, route: str) -> List[str]:
    - GETs base_url + route with urllib.request, with timeout timeout_s and no credential or Authorization header.
    - Parses the HTML with html.parser and returns the paths of the &lt;a href> links of the same scheme, host and port. Relative links are resolved against the page, query and fragment removed. Each path starts with "/", sorted and unique.
    - A URL or HTTP error, or a Content-Type that is not text/html, gives [] with a WARNING.

Module hscaffold.module.adoption.screen.inventory.inventory
- class ScreenInventoryFile:
  NAME: ClassVar[str] = "screen-inventory.json"
  def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None. folder is specs.retro.folder, relative to root.
  @property def path(self) -> Path: root / folder / NAME.
  def read(self) -> Optional[ScreenInventory]:
    - ScreenInventory is hscaffold.model.module.adoption.screen.inventory.inventory.ScreenInventory.
    - Returns None when the file does not exist.
    - Raises SEScreenInventoryUnwritableError (hscaffold.module.adoption.screen.exception) when the file cannot be read or parsed.
  def write(self, inventory: ScreenInventory) -> bool:
    - Writes inventory.ordered() as JSON: by alias, keys sorted, indent 2, UTF-8, "\n" line ends and a final newline. Creates the folder when needed.
    - Returns False, and does not touch the file, when its content is already the same.
    - Raises SEScreenInventoryUnwritableError on an OSError.

Module hscaffold.module.adoption.screen.coverage.coverage
- class ScreenCoverage:
  PROPOSED: ClassVar[str] = " (Proposed)"
  def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None
  def items(self, inventory: ScreenInventory, interfaces: Sequence[InterfaceConfig]) -> Dict[str, List[SpecInventoryItem]]:
    - SpecInventoryItem is hscaffold.model.module.spec.inventory.item.item.SpecInventoryItem; InterfaceConfig is hscaffold.model.core.config.interface.config.InterfaceConfig.
    - Groups by owner: the interface's screens_owner, else its name.
    - Gives one SpecInventoryItem(kind=CodeItemKind.SCREEN, name=&lt;route> + PROPOSED, file=&lt;file>, line=&lt;line>, owner=&lt;owner>, pack=&lt;pack>) per screen of origin ROUTE, sorted by (file, line, name).
    - Screens of origin LINK have no file and give no item.
  def write(self, inventory: ScreenInventory, interfaces: Sequence[InterfaceConfig]) -> int: for each owner, calls SpecCoverageFile(root, folder, owner).write(items, [CodeItemKind.SCREEN]) (hscaffold.module.spec.coverage.file.file.SpecCoverageFile), and returns the sum of the counts it returns.

Module hscaffold.module.adoption.screen.view.view
- class ScreenView:
  NO_INTERFACE: ClassVar[str] = "No graphical interface: no screen to find, nothing written."
  def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None. TerminalConsole is hscaffold.core.terminal.output.console.console.TerminalConsole.
  def no_interface(self) -> None: prints NO_INTERFACE.
  def display(self, inventory: ScreenInventory) -> None: prints, in this order:
    - the screens found from the routes: route, file:line with forward slashes, states reached, and "(Proposed)";
    - under a heading of their own, the screens found by following links;
    - each miss as "not reached", with its route, state, account and cause;
    - each interface not captured.
  def failure(self, error: SEScreenError, output: Sequence[str]) -> None: prints the error's message and its action, then the last lines of the application's output when given.

### <a id="k15"></a>K15: The running application and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K13](#k13) | [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/screen/application/__init__.py`
- `src/hscaffold/module/adoption/screen/application/application.py`
- `src/hscaffold/module/adoption/screen/application/factory/__init__.py`
- `src/hscaffold/module/adoption/screen/application/factory/factory.py`

**Done when:** `uv run pytest tests/module/adoption/screen/application -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/adoption/screen/application` and `uv run mypy src/hscaffold/module/adoption/screen/application` print no error.

**Brief:**

Build `RunningApplication`, the one `AsyncRunnable` per run that starts the process (process-runnable and runnable-factory rules of AGENT.md, D36), and its `RunningApplicationFactory`. What it does:
- starts `gui.adopt.start-command` through the system's shell, in the project's folder;
- waits until `gui.adopt.base-url` answers, within `gui.adopt.start-timeout-s`;
- keeps the last lines of the command's output;
- stops the process and all its children on every exit path, on Windows, macOS and Linux.

This follows:
- REQ-T12-07 criteria 1, 2, 7 and 8 (docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md);
- UC-F10-06 error flows 4a and 7a and the Non-functional notes (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md);
- the platforms budget (docs/specs/05-non-functional/platforms.md);
- the error rule of REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md).

Rules:
- Use only the standard library: asyncio, subprocess flags, os.killpg and signal on POSIX, taskkill on Windows, urllib in a thread for the probe.
- Branch on the system once, in private helpers.
- `close` never raises.
- Log the command, never an environment value.
- Follow AGENT.md: lifecycle, async after sync in each banner section, logging, docstrings, no module-level code.
- Make the tests of K07 pass and change no test.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.application.application
- class RunningApplication(AsyncRunnable), with AsyncRunnable from hscaffold.core.runnable.asynchronous:
  OUTPUT_LINES: ClassVar[int] = 20
  POLL_INTERVAL_MS: ClassVar[int] = 250
  STOP_TIMEOUT_S: ClassVar[int] = 10
  def __init__(self, command: str, base_url: str, folder: Path, start_timeout_s: int, logger: Optional[Logger] = None) -> None
  Attributes, read after the run:
    - output (List[str]): the last OUTPUT_LINES lines the command printed, stdout and stderr merged;
    - answered (bool);
    - killed (bool): True when close had to kill it after STOP_TIMEOUT_S;
    - pid (Optional[int]).
  async def initialize(self) -> None:
    - Starts command through the system shell (asyncio.create_subprocess_shell) with folder as working folder.
    - Gives it its own process group: start_new_session=True on POSIX, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP on Windows.
    - Closes its stdin and reads its output into output.
    - Polls base_url with an HTTP GET every POLL_INTERVAL_MS until it answers. Any HTTP status counts as an answer, and the GET runs in a thread.
    - Raises SEScreenStartError when the process ends first, and SEScreenStartTimeoutError after start_timeout_s, both from hscaffold.module.adoption.screen.exception. Both name the command, say what to do, and stop the process tree before they are raised.
  async def run(self) -> None: waits until the application's process ends.
  async def close(self) -> None:
    - Stops the process and every child of it: on POSIX, os.killpg with SIGTERM, then SIGKILL after STOP_TIMEOUT_S; on Windows, taskkill /T /F /PID &lt;pid>.
    - Sets killed when it had to force it.
    - Never raises, and is safe after a failed or partial initialize and when called twice.
    - Writes nothing in folder.

Module hscaffold.module.adoption.screen.application.factory.factory
- class RunningApplicationFactory(RunnableFactory[RunningApplication]), with RunnableFactory from hscaffold.core.runnable.factory.factory:
  def __init__(self, command: str, base_url: str, folder: Path, start_timeout_s: int, logger: Optional[Logger] = None) -> None
  def create(self) -> RunningApplication: a new application with these settings, not started.

Errors used, from hscaffold.module.adoption.screen.exception: SEScreenError(SEAdoptionError) with EXIT_CODE ExitCode.FAILURE; SEScreenStartError(SEScreenError) and SEScreenStartTimeoutError(SEScreenError), both with EXIT_CODE ExitCode.FAILURE, each built with a message and an action.

### <a id="k16"></a>K16: The drive through the capture interface and the screen step of adopt

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K13](#k13), [K14](#k14), [K15](#k15) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/screen/drive/__init__.py`
- `src/hscaffold/module/adoption/screen/drive/drive.py`
- `src/hscaffold/module/adoption/screen/step/__init__.py`
- `src/hscaffold/module/adoption/screen/step/step.py`

**Done when:** `uv run pytest tests/module/adoption/screen -n 2`, `uv run pytest tests/module/adoption -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/adoption/screen` and `uv run mypy src/hscaffold/module/adoption/screen` print no error.

**Brief:**

Build `ScreenDrive` and `ScreenStep`.

**`ScreenDrive`** drives the running application to each route and state through the capture interface of P3 (I-T12-01, docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md: `Capture`, `CaptureRequest` with origin application, `SECapture*` errors; a failing step lists its state as not reached and the run goes on). It does not build or change the capture.

**`ScreenStep`** is the step of `hscaffold adopt` for the stage `SCREEN`. `AdoptStepRegistry` finds it at `hscaffold.module.adoption.screen.step.step`, with no change to the registry or the flow. It runs UC-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) in the order of the interface, within FL-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md), and keeps these rules:
- BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md): no interface means nothing written and exit 0;
- BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md): everything Proposed, nothing invented;
- BR-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md): only test accounts, the secret never shown;
- REQ-T12-07 (docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md) and D28 (docs/specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md).

How to build it:
- Read `harness.yaml` with the engine's existing reader of the configuration file, the class that owns `harness.yaml` in `hscaffold.core.config` (search `HarnessConfigFile`).
- Get the language packs from the registry the way `src/hscaffold/module/adoption/linter/step/step.py` does (`PluginRoll`, `RegistryKind.LANGUAGE_PACK`), keeping the ids of the languages of `state.scan` when there is a scan.
- Make the temporary capture folder with `tempfile` outside `state.root`, and remove it in a `finally`.
- Close the application in a `finally`.
- Call `ScreenLinks` with `asyncio.to_thread`.
- Write the inventory and the coverage rows only after a run whose application started.
- Catch each `SEScreenError` and `SECaptureUnavailableError`, log it at ERROR, print it with `ScreenView.failure`, and set `exit_code` from its `EXIT_CODE`.
- Follow AGENT.md: the step only builds the classes of this package through their constructors and factories, never passes a logger, keeps async methods after sync ones, and logs at INFO what it did.
- Make the tests of K08 pass and change no test.
- Then run `uv run pytest tests/module/adoption -n 2`. If an existing test of the adoption flow breaks because a new step now runs, report it in `blocked_by` with its file, rather than changing it.

Interface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.drive.drive
- class ScreenDrive:
  def __init__(self, gui: GuiConfig, interface: InterfaceConfig, base_url: str, output: Path, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, logger: Optional[Logger] = None) -> None
    - GuiConfig: hscaffold.model.core.config.interface.gui.config; InterfaceConfig: hscaffold.model.core.config.interface.config; CaptureRequest: hscaffold.model.module.spec.capture.request.request; Capture: hscaffold.module.spec.capture.capture.
    - capture builds the capture of I-T12-01 for a list of requests. A Capture subclass itself fits, since Capture(requests) is its constructor. When None, it is BrowserCaptureFactory(requests).create(), from hscaffold.module.spec.capture.browser.factory.factory.
    - output is a folder the caller owns, for the images; never the application's folder.
  def requests(self, screens: Sequence[FoundScreen]) -> List[CaptureRequest]: one request per screen and per state of gui.states, screens first then states, with:
    - interface=interface.name, kind=interface.kind;
    - engine=interface.engine, or InterfaceEngine.BROWSER when None;
    - origin=CaptureOrigin.APPLICATION (hscaffold.model.module.spec.capture.enums);
    - target=base_url + route, screen=route, state=&lt;state>;
    - device=interface.devices[0], theme=interface.themes[0];
    - locale, timezone, clock and timeout_s from gui.capture, or CaptureConfig() defaults when it is None;
    - output=str(output / f"{index}.png"), with index counting from 0.
  async def drive(self, screens: Sequence[FoundScreen], account: Optional[str]) -> Tuple[List[FoundScreen], List[ScreenMiss]]:
    - Builds the capture over requests(screens), runs await capture.execute(), and reads capture.outcomes in request order.
    - A CaptureResult adds its state, and the account, to its screen with FoundScreen.with_state.
    - SECaptureUnsupportedInterfaceError gives ScreenMiss(interface, route, state, account, cause="not captured: " + &lt;message>).
    - Any other SECaptureError gives ScreenMiss(interface, route, state, account, cause=&lt;the error's class name>: &lt;message>).
    - SECaptureUnavailableError (hscaffold.module.spec.capture.exception) is raised.
    - Returns the screens in the order given, and the misses.

Module hscaffold.module.adoption.screen.step.step
- class ScreenStep(AdoptStep), with AdoptStep from hscaffold.module.adoption.step.step:
  STAGE: ClassVar[AdoptStage] = AdoptStage.SCREEN
  def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None
  inventory (Optional[ScreenInventory]): None until a run builds one. exit_code (ExitCode): from AdoptStep.
  async def perform(self) -> None, in this order:
    1. Reads &lt;state.root>/harness.yaml with the engine's reader of harness.yaml. No file, gui None, or gui.is_declared False: ScreenView.no_interface(), exit_code SUCCESS, nothing written (BR-F10-01).
    2. gui.adopt None, or no start_command or base_url: SEScreenConfigMissingError.
    3. ScreenAccounts(gui.adopt.accounts, environment).check(): SEScreenAccountRefusedError, before anything starts.
    4. Scans each interface whose kind is web or mobile with ScreenRouteFinder over the registry's language packs, leaving out specs.retro.folder. Any other kind is added to not_captured.
    5. Starts the application with RunningApplicationFactory(start_command, base_url, state.root, start_timeout_s).create() and await initialize(). SEScreenStartError or SEScreenStartTimeoutError: ScreenView.failure(error, application.output), exit_code FAILURE, no inventory written.
    6. Follows links from "/" and each route screen with ScreenLinks, run in a thread. Adds new paths as FoundScreen origin LINK, sorted, while the total stays below gui.adopt.max_screens.
    7. Drives the screens in a temporary folder outside state.root, which it removes, with ScreenDrive. It drives once with account None when there is no account. Otherwise it drives once per account whose ScreenAccounts.secret() is not None, and an account with no secret gives one ScreenMiss per screen, with account=&lt;name> and cause "sign-in failed: no credential found for the account".
    8. In a finally, closes the application. A forced kill logs a WARNING and the view says so.
    9. Writes ScreenInventory(...).ordered() with ScreenInventoryFile(state.root, specs.retro.folder).write, and the coverage rows with ScreenCoverage.write.
    10. Prints the inventory with ScreenView.display.
    Every SEScreenError, and SECaptureUnavailableError, is caught: logged at ERROR, printed with ScreenView.failure, exit_code = error.EXIT_CODE. No secret is ever printed, logged or written.

Names used by the tests and pinned elsewhere in this plan: FoundScreen, ScreenMiss and ScreenInventory (with ordered, from_routes, from_links) of hscaffold.model.module.adoption.screen; AdoptStage.SCREEN; AccountConfig of hscaffold.model.core.config.interface.adopt.account.config; AdoptConfig of hscaffold.model.core.config.interface.adopt.config and GuiConfig.adopt; ScreenView.NO_INTERFACE of hscaffold.module.adoption.screen.view.view; ScreenInventoryFile.NAME = "screen-inventory.json" of hscaffold.module.adoption.screen.inventory.inventory; SEScreenAccountRefusedError and SEScreenConfigMissingError (EXIT_CODE USAGE), and SEScreenStartTimeoutError (FAILURE), of hscaffold.module.adoption.screen.exception.

### <a id="k17"></a>K17: READMEs of the adoption, configuration, Python pack and TypeScript pack folders

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/README.md`
- `src/hscaffold/model/module/adoption/README.md`
- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/extension/pack/python/README.md`
- `src/hscaffold/extension/pack/typescript/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/adoption`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/python` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/typescript` print nothing.

**Brief:**

Update the READMEs of the folders whose code this ticket changed (TKT-29), in the shape of the `readme` skill (`.claude/skills/readme/`). Each keeps the root README's header and its sections in order, with prose on how the folder works and an updated Mermaid diagram. Draw no graph: no task touches a `.graphify/` folder.

- **`src/hscaffold/module/adoption/README.md`.** Add the screen step of `adopt` (`module/adoption/screen/`), following UC-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) and FL-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md). Say:
  - it does nothing and exits 0 without a graphical interface (BR-F10-01);
  - it refuses an account not marked test (BR-F10-06);
  - it finds the routes through the packs (I-T02-01);
  - it starts and stops the application with its children on the three systems (REQ-T12-07);
  - it drives it through the capture interface (I-T12-01);
  - it follows links within `gui.adopt.max-screens`;
  - it writes `screen-inventory.json` and the screen rows of the coverage file under `specs.retro.folder`, all Proposed (BR-F10-05, E-F4-03), and nothing in the application's own files.
  Add the stage `screen` to the list of steps.
- **`src/hscaffold/model/module/adoption/README.md`.** Add the inventory models `FoundScreen`, `ScreenMiss`, `ScreenInventory` and `ScreenOrigin`, and the stage `SCREEN`.
- **`src/hscaffold/model/core/config/README.md`.** Add the Proposed `gui.adopt` keys (`start-command`, `base-url`, `accounts[]` with `name`, `role`, `kind`, `credential-key`, `max-screens` default 50, `start-timeout-s` default 120) and say that a credential-key names an entry, never a secret (REQ-T08-03).
- **`src/hscaffold/extension/pack/python/README.md`.** Add the route scanner of `route/`: the GET routes of FastAPI and Starlette that answer with HTML or a template, and the Flask routes that call `render_template`. Say how it feeds `scan` through `PythonCodeItemScanner` with SCREEN items beside their ROUTE items, each with its file and line, and how a file it cannot parse becomes a gap (I-T02-01, docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). Keep everything else T5.29 wrote in it.
- **`src/hscaffold/extension/pack/typescript/README.md`.** Add the route scanner of `route/` (file-system routes of `pages/` and `app/`) and how it feeds `scan`.

Ticket T5.29 held `src/hscaffold/extension/pack/python/README.md` when this plan was written. The start rule (TKT-16) holds T7.08 until T5.29 has merged. If the file still holds T5.29's lock, or is missing T5.29's text, when you start, report it in `blocked_by` and do not work around it (TKT-19). The README of `src/hscaffold/extension/pack/` is also T5.29's: do not edit it, and if `readmes.py check` asks for it, report it in `blocked_by`. Link the specification pages by their IDs, as paths relative to each README. Write in plain British English with no em dash.

### <a id="k18"></a>K18: The spec inventory test expects the screen kind of the Python pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K11](#k11) | none |

**Files** (only this task may change them in its wave):

- `tests/module/spec/inventory/test_inventory.py`

**Done when:** `uv run pytest tests/module/spec/inventory -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

K11 added `CodeItemKind.SCREEN` to the kinds the Python pack scans (`PythonCodeItemScanner.KINDS`), as I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) and UC-F10-06 step 3 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) state. `test_the_kinds_scanned_are_those_of_the_packs_of_the_project_in_the_order_of_kinds` in `tests/module/spec/inventory/test_inventory.py` (line 346) still expects the Python-only project to scan `["route", "job", "event", "state"]`, so it fails with one more item, `"screen"`.

- Change that assertion only, so that the Python-only project expects the kinds the Python pack now scans, in the order of `CodeItemKind`. Read the order from the code (`scanned_kinds`), never guess it.
- Keep the assertion on the project with both packs as it is, unless the test run shows it fails.
- Change no other test, no source file, no scanner of `tests/convention/`.
- Follow AGENT.md's test rules.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the gui.adopt configuration models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/interface/adopt/test_config.py",
      "tests/model/core/config/interface/adopt/account/test_config.py",
      "tests/model/core/config/interface/adopt/account/test_enums.py",
      "tests/model/core/config/interface/gui/test_adopt.py",
      "tests/model/core/config/harness/config/test_config.py",
      "tests/model/core/config/interface/gui/test_config.py"
    ],
    "brief": "Write the tests of the Proposed adoption keys of harness.yaml: `gui.adopt.start-command`, `gui.adopt.base-url`, `gui.adopt.accounts[]` (`name`, `role`, `kind`, `credential-key`), `gui.adopt.max-screens` and `gui.adopt.start-timeout-s` (default 120), as UC-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md, section Commands and configuration) and REQ-T12-07 (docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md, criteria 1 and 4) list them. BR-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md) says only test accounts are used. REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) says a credential-key names an entry and is never a secret.\n\n- `test_config.py` in `adopt/` holds one `TestAdoptConfig` class with the six model tests of AGENT.md (Tests): `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` (parametrised over every field's exception, `bool` given for the integers included), `test_rejects_unknown_keys` and `test_round_trip` (by alias, kebab-case keys). Add a test that two accounts with the same name raise `SEAdoptConfigInvalidAccounts`.\n- `account/test_config.py` holds `TestAccountConfig` with the same six tests, plus `is_test` for each kind (`test`, `real`, absent).\n- `account/test_enums.py` holds `TestEnums` for `AccountKind`.\n- `gui/test_adopt.py` holds `TestGuiConfigAdopt`: `GuiConfig` takes an `adopt` mapping and gives an `AdoptConfig`, `adopt` is None by default, and a bad `adopt` raises the `AdoptConfig` exception.\n\nModel the tests on the existing tests of `CaptureConfig` and `GuiConfig` in `tests/model/core/config/interface/`. Assert the specific exception classes. Write the tests only, never the code (BR-F5-02).\n\nInterface (the tests and the code meet on it): Module hscaffold.model.core.config.interface.adopt.account.enums\n- @unique class AccountKind(StrEnum): REAL = \"real\" (an account marked real), TEST = \"test\" (a test account).\n\nModule hscaffold.model.core.config.interface.adopt.account.exception (re-exports, sorted __all__) of account_config_exceptions.py:\n- class SEInvalidAccountConfigException(SEInvalidHarnessConfigException), first; then SEAccountConfigInvalidCredentialKey, SEAccountConfigInvalidKind, SEAccountConfigInvalidName, SEAccountConfigInvalidRole, each a subclass of SEInvalidAccountConfigException. SEInvalidHarnessConfigException is the base CaptureConfig's exceptions use.\n\nModule hscaffold.model.core.config.interface.adopt.account.config\n- class AccountConfig(HarnessSection), with the same base, model_config and kebab-case aliases as CaptureConfig (hscaffold.model.core.config.interface.capture.config):\n  SECTION: ClassVar[str] = \"gui.adopt.accounts\"\n  NAME_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9][A-Za-z0-9_.-]*$\"\n  name: str, required. Stripped, and must match NAME_PATTERN, else SEAccountConfigInvalidName.\n  role: Optional[str] = None. A stripped non-empty string or None, else SEAccountConfigInvalidRole.\n  kind: Optional[AccountKind] = None. An AccountKind or its value. None is kept, so that the step can refuse the account by name. Anything else raises SEAccountConfigInvalidKind.\n  credential_key: str, key \"credential-key\", required. A stripped non-empty string with no whitespace, else SEAccountConfigInvalidCredentialKey. It names a keyring entry or an environment variable, never a secret.\n  @property def is_test(self) -> bool: True only when kind is AccountKind.TEST.\n\nModule hscaffold.model.core.config.interface.adopt.exception (re-exports, sorted __all__) of adopt_config_exceptions.py:\n- class SEInvalidAdoptConfigException(SEInvalidHarnessConfigException), first; then SEAdoptConfigInvalidAccounts, SEAdoptConfigInvalidBaseUrl, SEAdoptConfigInvalidMaxScreens, SEAdoptConfigInvalidStartCommand, SEAdoptConfigInvalidStartTimeoutS, each a subclass of SEInvalidAdoptConfigException.\n\nModule hscaffold.model.core.config.interface.adopt.config\n- class AdoptConfig(HarnessSection), configured like CaptureConfig:\n  SECTION: ClassVar[str] = \"gui.adopt\"\n  MAX_SCREENS_MIN: ClassVar[int] = 1\n  START_TIMEOUT_S_MIN: ClassVar[int] = 1\n  start_command: Optional[str] = None, key \"start-command\". A stripped non-empty string or None, else SEAdoptConfigInvalidStartCommand.\n  base_url: Optional[str] = None, key \"base-url\". None, or an http:// or https:// address with a host, its trailing \"/\" removed. Anything else raises SEAdoptConfigInvalidBaseUrl.\n  accounts: List[AccountConfig] = []. None becomes []. Takes a list of mappings or AccountConfig, else SEAdoptConfigInvalidAccounts. Two accounts with the same name also raise SEAdoptConfigInvalidAccounts.\n  max_screens: int = 50, key \"max-screens\". An int >= MAX_SCREENS_MIN, bool refused, else SEAdoptConfigInvalidMaxScreens.\n  start_timeout_s: int = 120, key \"start-timeout-s\". An int >= START_TIMEOUT_S_MIN, bool refused, else SEAdoptConfigInvalidStartTimeoutS.\n\nModule hscaffold.model.core.config.interface.gui.config\n- GuiConfig gains the field adopt: Optional[AdoptConfig] = None (\"The adoption settings, absent unless written.\"), validated like its capture field. Nothing else of GuiConfig changes.",
    "done_when": "`uv run pytest tests/model/core/config/interface/adopt tests/model/core/config/interface/gui/test_adopt.py -n 2` collects the four files and fails only because the modules of the interface do not exist yet. `uv run pytest tests/convention -n 2` passes on these files.",
    "interface": "Module hscaffold.model.core.config.interface.adopt.account.enums\n- @unique class AccountKind(StrEnum): REAL = \"real\" (an account marked real), TEST = \"test\" (a test account).\n\nModule hscaffold.model.core.config.interface.adopt.account.exception (re-exports, sorted __all__) of account_config_exceptions.py:\n- class SEInvalidAccountConfigException(SEInvalidHarnessConfigException), first; then SEAccountConfigInvalidCredentialKey, SEAccountConfigInvalidKind, SEAccountConfigInvalidName, SEAccountConfigInvalidRole, each a subclass of SEInvalidAccountConfigException. SEInvalidHarnessConfigException is the base CaptureConfig's exceptions use.\n\nModule hscaffold.model.core.config.interface.adopt.account.config\n- class AccountConfig(HarnessSection), with the same base, model_config and kebab-case aliases as CaptureConfig (hscaffold.model.core.config.interface.capture.config):\n  SECTION: ClassVar[str] = \"gui.adopt.accounts\"\n  NAME_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9][A-Za-z0-9_.-]*$\"\n  name: str, required. Stripped, and must match NAME_PATTERN, else SEAccountConfigInvalidName.\n  role: Optional[str] = None. A stripped non-empty string or None, else SEAccountConfigInvalidRole.\n  kind: Optional[AccountKind] = None. An AccountKind or its value. None is kept, so that the step can refuse the account by name. Anything else raises SEAccountConfigInvalidKind.\n  credential_key: str, key \"credential-key\", required. A stripped non-empty string with no whitespace, else SEAccountConfigInvalidCredentialKey. It names a keyring entry or an environment variable, never a secret.\n  @property def is_test(self) -> bool: True only when kind is AccountKind.TEST.\n\nModule hscaffold.model.core.config.interface.adopt.exception (re-exports, sorted __all__) of adopt_config_exceptions.py:\n- class SEInvalidAdoptConfigException(SEInvalidHarnessConfigException), first; then SEAdoptConfigInvalidAccounts, SEAdoptConfigInvalidBaseUrl, SEAdoptConfigInvalidMaxScreens, SEAdoptConfigInvalidStartCommand, SEAdoptConfigInvalidStartTimeoutS, each a subclass of SEInvalidAdoptConfigException.\n\nModule hscaffold.model.core.config.interface.adopt.config\n- class AdoptConfig(HarnessSection), configured like CaptureConfig:\n  SECTION: ClassVar[str] = \"gui.adopt\"\n  MAX_SCREENS_MIN: ClassVar[int] = 1\n  START_TIMEOUT_S_MIN: ClassVar[int] = 1\n  start_command: Optional[str] = None, key \"start-command\". A stripped non-empty string or None, else SEAdoptConfigInvalidStartCommand.\n  base_url: Optional[str] = None, key \"base-url\". None, or an http:// or https:// address with a host, its trailing \"/\" removed. Anything else raises SEAdoptConfigInvalidBaseUrl.\n  accounts: List[AccountConfig] = []. None becomes []. Takes a list of mappings or AccountConfig, else SEAdoptConfigInvalidAccounts. Two accounts with the same name also raise SEAdoptConfigInvalidAccounts.\n  max_screens: int = 50, key \"max-screens\". An int >= MAX_SCREENS_MIN, bool refused, else SEAdoptConfigInvalidMaxScreens.\n  start_timeout_s: int = 120, key \"start-timeout-s\". An int >= START_TIMEOUT_S_MIN, bool refused, else SEAdoptConfigInvalidStartTimeoutS.\n\nModule hscaffold.model.core.config.interface.gui.config\n- GuiConfig gains the field adopt: Optional[AdoptConfig] = None (\"The adoption settings, absent unless written.\"), validated like its capture field. Nothing else of GuiConfig changes.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the screen inventory models and the screen stage",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/adoption/screen/test_enums.py",
      "tests/model/module/adoption/screen/found/test_found.py",
      "tests/model/module/adoption/screen/miss/test_miss.py",
      "tests/model/module/adoption/screen/inventory/test_inventory.py",
      "tests/model/module/adoption/step/test_enums.py"
    ],
    "brief": "Write the tests of the inventory of the screens found. Each screen has its interface, kind, route, file, line, pack, the accounts and states it reached, and is always marked Proposed. Each screen or state not reached is a miss with its cause. The inventory also lists the interfaces not captured. This follows UC-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md, Postconditions and step 8), BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), E-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md), E-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md) and REQ-T12-07 (docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md, criteria 3 and 6).\n\n- `screen/test_enums.py` holds `TestEnums` for `ScreenOrigin`.\n- `found/test_found.py` holds `TestFoundScreen` with the six model tests of AGENT.md (Tests), plus:\n  - the source rule: route needs file, line and pack, link has none, else `SEFoundScreenNoSource`;\n  - `proposed` False refused;\n  - `with_state` keeps states and accounts sorted and unique.\n- `miss/test_miss.py` holds `TestScreenMiss` with the six tests.\n- `inventory/test_inventory.py` holds `TestScreenInventory` with the six tests, plus:\n  - a duplicate screen refused;\n  - `ordered()` gives the same result whatever the input order;\n  - `screen()`, `from_routes()` and `from_links()`.\n- Update `tests/model/module/adoption/step/test_enums.py` (`TestEnums`, created if it is missing) so that it asserts `AdoptStage.SCREEN == \"screen\"`, sitting right after INSTALL and before IMPORTER in the members' order. Keep its existing assertions.\n\nModel the tests on the tests of `AdoptState` and of `model/module/adoption/scan/`. Write the tests only (BR-F5-02).\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.adoption.step.enums\n- AdoptStage gains SCREEN = \"screen\" (\"Find the screens of a running application.\"), placed after INSTALL and before IMPORTER. Its docstring's Attributes list it.\n\nModule hscaffold.model.module.adoption.screen.enums\n- @unique class ScreenOrigin(StrEnum): LINK = \"link\" (reached by following a link from a page), ROUTE = \"route\" (found from a route a language pack scanned).\n\nModule hscaffold.model.module.adoption.screen.found.found\n- class FoundScreen(BaseModel). model_config: extra=\"forbid\", frozen=True, alias_generator replacing \"_\" with \"-\", validate_by_alias, validate_by_name, serialize_by_alias, as in AdoptState.\n  LINE_MIN: ClassVar[int] = 1\n  interface: str. Stripped non-empty, else SEFoundScreenInvalidInterface.\n  kind: InterfaceKind (hscaffold.model.core.config.interface.enums). An InterfaceKind or its value, else SEFoundScreenInvalidKind.\n  route: str. Stripped, starting with \"/\", else SEFoundScreenInvalidRoute.\n  origin: ScreenOrigin. A ScreenOrigin or its value, else SEFoundScreenInvalidOrigin.\n  file: Optional[str] = None. A relative POSIX path: no backslash, no leading \"/\", no drive, no \"..\" segment. Else SEFoundScreenInvalidFile.\n  line: Optional[int] = None. An int >= LINE_MIN, bool refused, else SEFoundScreenInvalidLine.\n  pack: Optional[str] = None. The id of the pack that found the route: a stripped non-empty string or None, else SEFoundScreenInvalidPack.\n  accounts: List[str] = []. The names of the test accounts that reached it, kept sorted and unique. None becomes []. Else SEFoundScreenInvalidAccounts.\n  states: List[str] = []. The states reached, kept sorted and unique. None becomes []. Else SEFoundScreenInvalidStates.\n  proposed: bool = True. Must be True (BR-F10-05), else SEFoundScreenInvalidProposed.\n  @model_validator(mode=\"after\"): origin ROUTE needs file, line and pack; origin LINK has none of them. Else SEFoundScreenNoSource.\n  def with_state(self, state: str, account: Optional[str]) -> FoundScreen: a copy with the state added, and the account too when given, both lists kept sorted and unique.\n- Exceptions in found/exception/found_screen_exceptions.py, re-exported by hscaffold.model.module.adoption.screen.found.exception (sorted __all__). SEInvalidFoundScreenException(SEInvalidModelException) comes first, then SEFoundScreenInvalidAccounts, SEFoundScreenInvalidFile, SEFoundScreenInvalidInterface, SEFoundScreenInvalidKind, SEFoundScreenInvalidLine, SEFoundScreenInvalidOrigin, SEFoundScreenInvalidPack, SEFoundScreenInvalidProposed, SEFoundScreenInvalidRoute, SEFoundScreenInvalidStates and SEFoundScreenNoSource, each a subclass of SEInvalidFoundScreenException.\n\nModule hscaffold.model.module.adoption.screen.miss.miss\n- class ScreenMiss(BaseModel), with the same model_config as FoundScreen:\n  interface: str. Stripped non-empty, else SEScreenMissInvalidInterface.\n  route: str. Stripped, starting with \"/\", else SEScreenMissInvalidRoute.\n  state: Optional[str] = None. None means the whole screen was not reached. Else a stripped non-empty string, or SEScreenMissInvalidState.\n  account: Optional[str] = None. A stripped non-empty string or None, else SEScreenMissInvalidAccount.\n  cause: str. Stripped non-empty, else SEScreenMissInvalidCause.\n- Exceptions in miss/exception/screen_miss_exceptions.py, re-exported by hscaffold.model.module.adoption.screen.miss.exception. SEInvalidScreenMissException(SEInvalidModelException) comes first, then SEScreenMissInvalidAccount, SEScreenMissInvalidCause, SEScreenMissInvalidInterface, SEScreenMissInvalidRoute and SEScreenMissInvalidState.\n\nModule hscaffold.model.module.adoption.screen.inventory.inventory\n- class ScreenInventory(BaseModel), with the same model_config as FoundScreen:\n  VERSION_MIN: ClassVar[int] = 1\n  version: int = 1. An int >= VERSION_MIN, bool refused, else SEScreenInventoryInvalidVersion.\n  screens: List[FoundScreen] = []. None becomes []. Not a list of FoundScreen or mappings: SEScreenInventoryInvalidScreens. Two screens with the same interface and route: SEScreenInventoryDuplicateScreen.\n  misses: List[ScreenMiss] = []. None becomes []. Else SEScreenInventoryInvalidMisses.\n  not_captured: List[str] = [], key \"not-captured\". The names of the interfaces not captured, kept sorted and unique, else SEScreenInventoryInvalidNotCaptured.\n  def ordered(self) -> ScreenInventory: a copy with the screens sorted by (ROUTE before LINK, interface, route) and the misses by (interface, route, state or \"\", account or \"\", cause).\n  def screen(self, interface: str, route: str) -> Optional[FoundScreen]\n  def from_routes(self) -> List[FoundScreen]: the screens of origin ROUTE, in order.\n  def from_links(self) -> List[FoundScreen]: the screens of origin LINK, in order.\n- Exceptions in inventory/exception/screen_inventory_exceptions.py, re-exported by hscaffold.model.module.adoption.screen.inventory.exception. SEInvalidScreenInventoryException(SEInvalidModelException) comes first, then SEScreenInventoryDuplicateScreen, SEScreenInventoryInvalidMisses, SEScreenInventoryInvalidNotCaptured, SEScreenInventoryInvalidScreens and SEScreenInventoryInvalidVersion.\n\nEvery model exception takes a message and an action, as in AdoptState: SEFoundScreenInvalidRoute(f\"Invalid route: {value!r}.\", \"Must start with /.\").",
    "done_when": "`uv run pytest tests/model/module/adoption/screen tests/model/module/adoption/step -n 2` collects the files and fails only because the modules or members of the interface do not exist yet. `uv run pytest tests/convention -n 2` passes on these files.",
    "interface": "Module hscaffold.model.module.adoption.step.enums\n- AdoptStage gains SCREEN = \"screen\" (\"Find the screens of a running application.\"), placed after INSTALL and before IMPORTER. Its docstring's Attributes list it.\n\nModule hscaffold.model.module.adoption.screen.enums\n- @unique class ScreenOrigin(StrEnum): LINK = \"link\" (reached by following a link from a page), ROUTE = \"route\" (found from a route a language pack scanned).\n\nModule hscaffold.model.module.adoption.screen.found.found\n- class FoundScreen(BaseModel). model_config: extra=\"forbid\", frozen=True, alias_generator replacing \"_\" with \"-\", validate_by_alias, validate_by_name, serialize_by_alias, as in AdoptState.\n  LINE_MIN: ClassVar[int] = 1\n  interface: str. Stripped non-empty, else SEFoundScreenInvalidInterface.\n  kind: InterfaceKind (hscaffold.model.core.config.interface.enums). An InterfaceKind or its value, else SEFoundScreenInvalidKind.\n  route: str. Stripped, starting with \"/\", else SEFoundScreenInvalidRoute.\n  origin: ScreenOrigin. A ScreenOrigin or its value, else SEFoundScreenInvalidOrigin.\n  file: Optional[str] = None. A relative POSIX path: no backslash, no leading \"/\", no drive, no \"..\" segment. Else SEFoundScreenInvalidFile.\n  line: Optional[int] = None. An int >= LINE_MIN, bool refused, else SEFoundScreenInvalidLine.\n  pack: Optional[str] = None. The id of the pack that found the route: a stripped non-empty string or None, else SEFoundScreenInvalidPack.\n  accounts: List[str] = []. The names of the test accounts that reached it, kept sorted and unique. None becomes []. Else SEFoundScreenInvalidAccounts.\n  states: List[str] = []. The states reached, kept sorted and unique. None becomes []. Else SEFoundScreenInvalidStates.\n  proposed: bool = True. Must be True (BR-F10-05), else SEFoundScreenInvalidProposed.\n  @model_validator(mode=\"after\"): origin ROUTE needs file, line and pack; origin LINK has none of them. Else SEFoundScreenNoSource.\n  def with_state(self, state: str, account: Optional[str]) -> FoundScreen: a copy with the state added, and the account too when given, both lists kept sorted and unique.\n- Exceptions in found/exception/found_screen_exceptions.py, re-exported by hscaffold.model.module.adoption.screen.found.exception (sorted __all__). SEInvalidFoundScreenException(SEInvalidModelException) comes first, then SEFoundScreenInvalidAccounts, SEFoundScreenInvalidFile, SEFoundScreenInvalidInterface, SEFoundScreenInvalidKind, SEFoundScreenInvalidLine, SEFoundScreenInvalidOrigin, SEFoundScreenInvalidPack, SEFoundScreenInvalidProposed, SEFoundScreenInvalidRoute, SEFoundScreenInvalidStates and SEFoundScreenNoSource, each a subclass of SEInvalidFoundScreenException.\n\nModule hscaffold.model.module.adoption.screen.miss.miss\n- class ScreenMiss(BaseModel), with the same model_config as FoundScreen:\n  interface: str. Stripped non-empty, else SEScreenMissInvalidInterface.\n  route: str. Stripped, starting with \"/\", else SEScreenMissInvalidRoute.\n  state: Optional[str] = None. None means the whole screen was not reached. Else a stripped non-empty string, or SEScreenMissInvalidState.\n  account: Optional[str] = None. A stripped non-empty string or None, else SEScreenMissInvalidAccount.\n  cause: str. Stripped non-empty, else SEScreenMissInvalidCause.\n- Exceptions in miss/exception/screen_miss_exceptions.py, re-exported by hscaffold.model.module.adoption.screen.miss.exception. SEInvalidScreenMissException(SEInvalidModelException) comes first, then SEScreenMissInvalidAccount, SEScreenMissInvalidCause, SEScreenMissInvalidInterface, SEScreenMissInvalidRoute and SEScreenMissInvalidState.\n\nModule hscaffold.model.module.adoption.screen.inventory.inventory\n- class ScreenInventory(BaseModel), with the same model_config as FoundScreen:\n  VERSION_MIN: ClassVar[int] = 1\n  version: int = 1. An int >= VERSION_MIN, bool refused, else SEScreenInventoryInvalidVersion.\n  screens: List[FoundScreen] = []. None becomes []. Not a list of FoundScreen or mappings: SEScreenInventoryInvalidScreens. Two screens with the same interface and route: SEScreenInventoryDuplicateScreen.\n  misses: List[ScreenMiss] = []. None becomes []. Else SEScreenInventoryInvalidMisses.\n  not_captured: List[str] = [], key \"not-captured\". The names of the interfaces not captured, kept sorted and unique, else SEScreenInventoryInvalidNotCaptured.\n  def ordered(self) -> ScreenInventory: a copy with the screens sorted by (ROUTE before LINK, interface, route) and the misses by (interface, route, state or \"\", account or \"\", cause).\n  def screen(self, interface: str, route: str) -> Optional[FoundScreen]\n  def from_routes(self) -> List[FoundScreen]: the screens of origin ROUTE, in order.\n  def from_links(self) -> List[FoundScreen]: the screens of origin LINK, in order.\n- Exceptions in inventory/exception/screen_inventory_exceptions.py, re-exported by hscaffold.model.module.adoption.screen.inventory.exception. SEInvalidScreenInventoryException(SEInvalidModelException) comes first, then SEScreenInventoryDuplicateScreen, SEScreenInventoryInvalidMisses, SEScreenInventoryInvalidNotCaptured, SEScreenInventoryInvalidScreens and SEScreenInventoryInvalidVersion.\n\nEvery model exception takes a message and an action, as in AdoptState: SEFoundScreenInvalidRoute(f\"Invalid route: {value!r}.\", \"Must start with /.\").",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the Python route scanner",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/pack/python/route/test_route.py",
      "tests/extension/pack/python/route/test_pack.py"
    ],
    "brief": "Write the tests of the Python pack's route scanner. It finds the routes that serve a page, so that the engine gets the screens from `LanguagePack.scan(path, source)`, as I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) and UC-F10-06 step 3 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) state. Each item has its file and line.\n\n- `test_route.py` holds `TestPythonRouteScanner`. Cover:\n  - a FastAPI `@router.get(\"/users\", response_class=HTMLResponse)`;\n  - a FastAPI handler that returns `templates.TemplateResponse(...)`;\n  - a Flask `@app.route(\"/\")` that calls `render_template`, and one with `methods=[\"POST\"]`, which gives nothing;\n  - an API route returning a dict, which gives nothing;\n  - a non-Python path, which gives [];\n  - source that does not parse, which gives one GAP item and never raises.\n  For each screen route, assert the ROUTE item (`GET <path>`) and the SCREEN item (the function's name) at the decorator's line, with last_line the function's end, and the order of the items. Use `pytest.mark.parametrize` for cases of one behaviour.\n- `test_pack.py` holds `TestPythonPackScreens`:\n  - `PythonPack().scanned_kinds()` lists `CodeItemKind.SCREEN`;\n  - `PythonPack().scan(path, source)` on a FastAPI page module returns its SCREEN items and its ROUTE item once, with no duplicate;\n  - a module with only API routes returns the same ROUTE items as before and no SCREEN item.\n\nSources are written inline as strings in the tests. Write the tests only (BR-F5-02).\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.pack.python.route.route\n- class PythonRouteScanner(CodeItemScanner). The base is hscaffold.extension.pack.scanner.CodeItemScanner; CodeItem is hscaffold.model.extension.pack.code.item.item.CodeItem; CodeItemKind is hscaffold.model.extension.pack.enums.CodeItemKind.\n  KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (CodeItemKind.ROUTE, CodeItemKind.SCREEN)\n  EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".py\",)\n  PAGE_CALLS: ClassVar[Tuple[str, ...]] = (\"TemplateResponse\", \"HTMLResponse\", \"render_template\")\n  PAGE_DECORATORS: ClassVar[Tuple[str, ...]] = (\"get\", \"route\")\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def items_of(self, path: str, source: str) -> List[CodeItem]\n- Behaviour:\n  - A screen route is a function or async function decorated by <name>.get(\"/path\") or <name>.route(\"/path\"). For route, methods= is absent or holds \"GET\". The path may be the first argument or path=. Its decorator also has response_class=HTMLResponse, or its body calls one of PAGE_CALLS, as a name or as an attribute.\n  - Each screen route gives CodeItem(kind=CodeItemKind.ROUTE, name=\"GET <path>\", file=path, line=<decorator line>, last_line=<function end line>) and CodeItem(kind=CodeItemKind.SCREEN, name=<function name>, with the same file, line and last_line).\n  - Nothing else is returned: API routes, jobs and classes give no item.\n  - A path whose suffix is not in EXTENSIONS gives [].\n  - A source that does not parse gives one CodeItem(kind=CodeItemKind.GAP, name=<the reason>, file=path, line=1), and the scanner never raises.\n  - Items are sorted by (line, kind value, name).\n\nModule hscaffold.extension.pack.python.code.item.scanner\n- PythonCodeItemScanner.KINDS gains CodeItemKind.SCREEN.\n- items_of(path, source) also returns the items of PythonRouteScanner for the same file, merged with its own. An identical CodeItem is kept once, a GAP at most once, and the order is (line, kind value, name). Its other items do not change.\n- So PythonPack().scan(path, source) returns the SCREEN items, and PythonPack().scanned_kinds() lists CodeItemKind.SCREEN.",
    "done_when": "`uv run pytest tests/extension/pack/python/route -n 2` collects both files and fails only because `hscaffold.extension.pack.python.route.route` does not exist yet or `PythonCodeItemScanner` does not return SCREEN items yet. `uv run pytest tests/convention -n 2` passes on these files.",
    "interface": "Module hscaffold.extension.pack.python.route.route\n- class PythonRouteScanner(CodeItemScanner). The base is hscaffold.extension.pack.scanner.CodeItemScanner; CodeItem is hscaffold.model.extension.pack.code.item.item.CodeItem; CodeItemKind is hscaffold.model.extension.pack.enums.CodeItemKind.\n  KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (CodeItemKind.ROUTE, CodeItemKind.SCREEN)\n  EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".py\",)\n  PAGE_CALLS: ClassVar[Tuple[str, ...]] = (\"TemplateResponse\", \"HTMLResponse\", \"render_template\")\n  PAGE_DECORATORS: ClassVar[Tuple[str, ...]] = (\"get\", \"route\")\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def items_of(self, path: str, source: str) -> List[CodeItem]\n- Behaviour:\n  - A screen route is a function or async function decorated by <name>.get(\"/path\") or <name>.route(\"/path\"). For route, methods= is absent or holds \"GET\". The path may be the first argument or path=. Its decorator also has response_class=HTMLResponse, or its body calls one of PAGE_CALLS, as a name or as an attribute.\n  - Each screen route gives CodeItem(kind=CodeItemKind.ROUTE, name=\"GET <path>\", file=path, line=<decorator line>, last_line=<function end line>) and CodeItem(kind=CodeItemKind.SCREEN, name=<function name>, with the same file, line and last_line).\n  - Nothing else is returned: API routes, jobs and classes give no item.\n  - A path whose suffix is not in EXTENSIONS gives [].\n  - A source that does not parse gives one CodeItem(kind=CodeItemKind.GAP, name=<the reason>, file=path, line=1), and the scanner never raises.\n  - Items are sorted by (line, kind value, name).\n\nModule hscaffold.extension.pack.python.code.item.scanner\n- PythonCodeItemScanner.KINDS gains CodeItemKind.SCREEN.\n- items_of(path, source) also returns the items of PythonRouteScanner for the same file, merged with its own. An identical CodeItem is kept once, a GAP at most once, and the order is (line, kind value, name). Its other items do not change.\n- So PythonPack().scan(path, source) returns the SCREEN items, and PythonPack().scanned_kinds() lists CodeItemKind.SCREEN.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the TypeScript route scanner",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/pack/typescript/route/test_route.py",
      "tests/extension/pack/typescript/route/test_pack.py"
    ],
    "brief": "Write the tests of the TypeScript pack's route scanner. It finds the file-system routes of the pages folders (Next.js pages router, Nuxt) and of the Next.js app router, so that `LanguagePack.scan(path, source)` gives the screens with their files, as I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) and UC-F10-06 step 3 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) state.\n\n- `test_route.py` holds `TestTypeScriptRouteScanner`, parametrised over these paths:\n  - `pages/index.vue` gives `/`;\n  - `src/pages/users/[id].tsx` gives `/users/[id]`;\n  - `pages/users/index.tsx` gives `/users`;\n  - `app/page.tsx` gives `/`;\n  - `app/(shop)/cart/page.tsx` gives `/cart`;\n  - `pages/_app.tsx`, `pages/api/items.ts`, `src/components/Button.vue`, `app/layout.tsx` and `README.md` give [].\n  Assert the ROUTE item and the SCREEN item, both named by the route at line 1, and that the source is never parsed: an unparsable source still gives the items.\n- `test_pack.py` holds `TestTypeScriptPackScreens`:\n  - `TypeScriptPack().scan(\"src/pages/about.vue\", source)` includes the ROUTE and SCREEN items of `/about`;\n  - a router file (`src/router/index.ts` with `{ path: '/a', component: A }`) still returns its existing ROUTE and SCREEN items unchanged, with no duplicate.\n\nWrite the tests only (BR-F5-02).\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.pack.typescript.route.route\n- class TypeScriptRouteScanner(CodeItemScanner). The base is hscaffold.extension.pack.scanner.CodeItemScanner; CodeItem is hscaffold.model.extension.pack.code.item.item.CodeItem; CodeItemKind is hscaffold.model.extension.pack.enums.CodeItemKind.\n  KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (CodeItemKind.ROUTE, CodeItemKind.SCREEN)\n  EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".tsx\", \".jsx\", \".ts\", \".js\", \".vue\")\n  PAGES_FOLDER: ClassVar[str] = \"pages\"\n  APP_FOLDER: ClassVar[str] = \"app\"\n  PAGE_FILE: ClassVar[str] = \"page\"\n  INDEX_FILE: ClassVar[str] = \"index\"\n  SKIPPED: ClassVar[Tuple[str, ...]] = (\"_app\", \"_document\", \"_error\", \"api\")\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def items_of(self, path: str, source: str) -> List[CodeItem]\n- Behaviour (from the POSIX path only, the source never parsed, never raises):\n  - A file below a \"pages\" folder segment, with a suffix of EXTENSIONS, gives a route when neither its stem nor a folder after \"pages\" is in SKIPPED or starts with \"_\". The route is \"/\" joined with the segments after \"pages\", the suffix removed and a last \"index\" dropped: \"pages/index.vue\" gives \"/\", \"src/pages/users/[id].tsx\" gives \"/users/[id]\", \"pages/users/index.tsx\" gives \"/users\".\n  - A file named page.<ext> below an \"app\" folder segment gives \"/\" joined with the segments between \"app\" and the file, route groups \"(name)\" left out: \"app/page.tsx\" gives \"/\", \"app/(shop)/cart/page.tsx\" gives \"/cart\".\n  - Each route gives two items, in this order: CodeItem(kind=CodeItemKind.ROUTE, name=<route>, file=path, line=1) and CodeItem(kind=CodeItemKind.SCREEN, name=<route>, file=path, line=1).\n  - Any other file gives [].\n\nModule hscaffold.extension.pack.typescript.code.scanner\n- TypeScriptCodeItemScanner.items_of(path, source) also returns the items of TypeScriptRouteScanner for the same file, merged with its own without duplicates (an identical CodeItem kept once), sorted by (line, kind value, name).\n- The items it returned before are unchanged.\n- So TypeScriptPack().scan(path, source) returns them.",
    "done_when": "`uv run pytest tests/extension/pack/typescript/route -n 2` collects both files and fails only because `hscaffold.extension.pack.typescript.route.route` does not exist yet or the pack does not return its items yet. `uv run pytest tests/convention -n 2` passes on these files.",
    "interface": "Module hscaffold.extension.pack.typescript.route.route\n- class TypeScriptRouteScanner(CodeItemScanner). The base is hscaffold.extension.pack.scanner.CodeItemScanner; CodeItem is hscaffold.model.extension.pack.code.item.item.CodeItem; CodeItemKind is hscaffold.model.extension.pack.enums.CodeItemKind.\n  KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (CodeItemKind.ROUTE, CodeItemKind.SCREEN)\n  EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".tsx\", \".jsx\", \".ts\", \".js\", \".vue\")\n  PAGES_FOLDER: ClassVar[str] = \"pages\"\n  APP_FOLDER: ClassVar[str] = \"app\"\n  PAGE_FILE: ClassVar[str] = \"page\"\n  INDEX_FILE: ClassVar[str] = \"index\"\n  SKIPPED: ClassVar[Tuple[str, ...]] = (\"_app\", \"_document\", \"_error\", \"api\")\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def items_of(self, path: str, source: str) -> List[CodeItem]\n- Behaviour (from the POSIX path only, the source never parsed, never raises):\n  - A file below a \"pages\" folder segment, with a suffix of EXTENSIONS, gives a route when neither its stem nor a folder after \"pages\" is in SKIPPED or starts with \"_\". The route is \"/\" joined with the segments after \"pages\", the suffix removed and a last \"index\" dropped: \"pages/index.vue\" gives \"/\", \"src/pages/users/[id].tsx\" gives \"/users/[id]\", \"pages/users/index.tsx\" gives \"/users\".\n  - A file named page.<ext> below an \"app\" folder segment gives \"/\" joined with the segments between \"app\" and the file, route groups \"(name)\" left out: \"app/page.tsx\" gives \"/\", \"app/(shop)/cart/page.tsx\" gives \"/cart\".\n  - Each route gives two items, in this order: CodeItem(kind=CodeItemKind.ROUTE, name=<route>, file=path, line=1) and CodeItem(kind=CodeItemKind.SCREEN, name=<route>, file=path, line=1).\n  - Any other file gives [].\n\nModule hscaffold.extension.pack.typescript.code.scanner\n- TypeScriptCodeItemScanner.items_of(path, source) also returns the items of TypeScriptRouteScanner for the same file, merged with its own without duplicates (an identical CodeItem kept once), sorted by (line, kind value, name).\n- The items it returned before are unchanged.\n- So TypeScriptPack().scan(path, source) returns them.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the screen errors, the test accounts and the route finder",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/screen/exception/test_screen_errors.py",
      "tests/module/adoption/screen/account/test_account.py",
      "tests/module/adoption/screen/route/test_route.py",
      "tests/module/adoption/screen/route/stand_in_pack.py"
    ],
    "brief": "Write the tests of three pieces of `module/adoption/screen/`.\n\n**The errors.** `test_screen_errors.py` holds `TestScreenErrors`. Each error subclasses `SEScreenError`, which subclasses `SEAdoptionError`, and has the exit code of the interface.\n\n**The accounts check.** `account/test_account.py` holds `TestScreenAccounts`. BR-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md) and UC-F10-06 error flow 5d (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) apply.\n- `check()` passes when every account is kind test.\n- An account with no kind, or kind real, raises `SEScreenAccountRefusedError`, whose message names the account.\n- `secret()` reads the environment variable named by credential-key (pass `environment=`).\n- An empty or missing variable falls back to the keyring and gives None when nothing is found. Use a keyring backend set for the test the way the existing tests of `hscaffold.core.credential` do, never the system keyring.\n- No secret appears in the caplog text or in the exception messages (REQ-T08-03, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md; security budget docs/specs/05-non-functional/security.md).\n\n**The route finder.** `route/test_route.py` holds `TestScreenRouteFinder`. I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) and UC-F10-06 step 3 apply.\n- Build a project in `tmp_path` with a FastAPI page module of three page routes and one API route, and a `node_modules/` and a skipped folder that also hold pages.\n- `ScreenRouteFinder(tmp_path, [(\"python\", PythonPack())], skipped=[\"docs/harness/retro-specs\"]).find(interface)` gives three FoundScreen, sorted by route, origin ROUTE, with file (forward slashes on every system, platforms budget docs/specs/05-non-functional/platforms.md), line, pack \"python\", interface name and kind. The API route is not one of them.\n- `has_scanner()` is True with PythonPack and False with a pack that scans no SCREEN. Use the generic pack of `hscaffold.extension.pack.generic`, or a small `LanguagePack` subclass in a stand-in file. If you need a stand-in, name it `tests/module/adoption/screen/route/stand_in_pack.py` and report it.\n- The project's files are unchanged after `find` (compare their hashes).\n\nBuild InterfaceConfig with `InterfaceConfig(name=\"web\", kind=\"web\")` or whatever minimum its tests use. Write the tests only (BR-F5-02).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.exception (re-exports, sorted __all__) of screen_errors.py:\n- class SEScreenError(SEAdoptionError), with SEAdoptionError from hscaffold.module.adoption.exception. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums). Built like SEAdoptionError, with a message and an action: SEScreenError(\"<message>\", \"<action>\").\n- class SEScreenAccountRefusedError(SEScreenError), EXIT_CODE = ExitCode.USAGE. An account is not marked kind: test, or is marked real. Its message names the account.\n- class SEScreenConfigMissingError(SEScreenError), EXIT_CODE = ExitCode.USAGE. gui.adopt, gui.adopt.start-command or gui.adopt.base-url is not given.\n- class SEScreenInventoryUnwritableError(SEScreenError), EXIT_CODE = ExitCode.FAILURE. The inventory file cannot be read or written.\n- class SEScreenStartError(SEScreenError), EXIT_CODE = ExitCode.FAILURE. The start command ended before the address answered.\n- class SEScreenStartTimeoutError(SEScreenError), EXIT_CODE = ExitCode.FAILURE. The address did not answer within gui.adopt.start-timeout-s.\n\nModule hscaffold.module.adoption.screen.account.account\n- class ScreenAccounts:\n  def __init__(self, accounts: Sequence[AccountConfig], environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None. AccountConfig is hscaffold.model.core.config.interface.adopt.account.config.AccountConfig. environment defaults to os.environ.\n  def check(self) -> None: raises SEScreenAccountRefusedError for the first account, in the order given, whose is_test is False. The message names the account and its kind (\"none\" when absent), never a credential.\n  def secret(self, account: AccountConfig) -> Optional[str]: the value of the environment variable named account.credential_key, when it is set and non-empty. Else the keyring entry keyring.get_password(CredentialStore.SERVICE, account.credential_key), with CredentialStore from hscaffold.core.credential.store. Else None. A keyring error gives None, with a WARNING that names the account and type(error).__name__ only. The secret appears nowhere but in the return value: no log, no message.\n\nModule hscaffold.module.adoption.screen.route.route\n- class ScreenRouteFinder:\n  SKIPPED_FOLDERS: ClassVar[Tuple[str, ...]] = (\".git\", \"node_modules\", \".venv\", \"__pycache__\", \"dist\", \"build\")\n  def __init__(self, root: Path, packs: Sequence[Tuple[str, LanguagePack]], skipped: Sequence[str] = (), logger: Optional[Logger] = None) -> None\n    - packs: pairs of (pack id, pack), with LanguagePack from hscaffold.extension.pack.pack.\n    - skipped: more relative POSIX folders to leave out, such as specs.retro.folder.\n  def has_scanner(self) -> bool: True when the scanned_kinds() of one of the packs holds CodeItemKind.SCREEN.\n  def find(self, interface: InterfaceConfig) -> List[FoundScreen]:\n    - InterfaceConfig is hscaffold.model.core.config.interface.config.InterfaceConfig; FoundScreen is hscaffold.model.module.adoption.screen.found.found.FoundScreen.\n    - Walks every file below root in sorted order, leaving out hidden folders, SKIPPED_FOLDERS and skipped. Each file is read as UTF-8; an unreadable file is skipped with a WARNING.\n    - Calls pack.scan(<relative POSIX path>, source) of every pack whose scanned_kinds() holds CodeItemKind.SCREEN.\n    - Pairs each SCREEN item with the ROUTE item of the same file and line. The route is the last space-separated word of the ROUTE item's name (\"GET /a\" gives \"/a\").\n    - Leaves out a SCREEN item with no ROUTE item beside it, a route that does not start with \"/\", GAP items and other kinds.\n    - Each pair gives FoundScreen(interface=interface.name, kind=interface.kind, route=<route>, origin=ScreenOrigin.ROUTE, file=<relative POSIX path>, line=<line>, pack=<pack id>).\n    - Keeps one screen per route, the first by (file, line), and sorts them by route.\n    - Reads only and writes nothing.",
    "done_when": "`uv run pytest tests/module/adoption/screen/exception tests/module/adoption/screen/account tests/module/adoption/screen/route -n 2` collects the files and fails only because the modules of the interface do not exist yet. `uv run pytest tests/convention -n 2` passes on these files.",
    "interface": "Module hscaffold.module.adoption.screen.exception (re-exports, sorted __all__) of screen_errors.py:\n- class SEScreenError(SEAdoptionError), with SEAdoptionError from hscaffold.module.adoption.exception. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums). Built like SEAdoptionError, with a message and an action: SEScreenError(\"<message>\", \"<action>\").\n- class SEScreenAccountRefusedError(SEScreenError), EXIT_CODE = ExitCode.USAGE. An account is not marked kind: test, or is marked real. Its message names the account.\n- class SEScreenConfigMissingError(SEScreenError), EXIT_CODE = ExitCode.USAGE. gui.adopt, gui.adopt.start-command or gui.adopt.base-url is not given.\n- class SEScreenInventoryUnwritableError(SEScreenError), EXIT_CODE = ExitCode.FAILURE. The inventory file cannot be read or written.\n- class SEScreenStartError(SEScreenError), EXIT_CODE = ExitCode.FAILURE. The start command ended before the address answered.\n- class SEScreenStartTimeoutError(SEScreenError), EXIT_CODE = ExitCode.FAILURE. The address did not answer within gui.adopt.start-timeout-s.\n\nModule hscaffold.module.adoption.screen.account.account\n- class ScreenAccounts:\n  def __init__(self, accounts: Sequence[AccountConfig], environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None. AccountConfig is hscaffold.model.core.config.interface.adopt.account.config.AccountConfig. environment defaults to os.environ.\n  def check(self) -> None: raises SEScreenAccountRefusedError for the first account, in the order given, whose is_test is False. The message names the account and its kind (\"none\" when absent), never a credential.\n  def secret(self, account: AccountConfig) -> Optional[str]: the value of the environment variable named account.credential_key, when it is set and non-empty. Else the keyring entry keyring.get_password(CredentialStore.SERVICE, account.credential_key), with CredentialStore from hscaffold.core.credential.store. Else None. A keyring error gives None, with a WARNING that names the account and type(error).__name__ only. The secret appears nowhere but in the return value: no log, no message.\n\nModule hscaffold.module.adoption.screen.route.route\n- class ScreenRouteFinder:\n  SKIPPED_FOLDERS: ClassVar[Tuple[str, ...]] = (\".git\", \"node_modules\", \".venv\", \"__pycache__\", \"dist\", \"build\")\n  def __init__(self, root: Path, packs: Sequence[Tuple[str, LanguagePack]], skipped: Sequence[str] = (), logger: Optional[Logger] = None) -> None\n    - packs: pairs of (pack id, pack), with LanguagePack from hscaffold.extension.pack.pack.\n    - skipped: more relative POSIX folders to leave out, such as specs.retro.folder.\n  def has_scanner(self) -> bool: True when the scanned_kinds() of one of the packs holds CodeItemKind.SCREEN.\n  def find(self, interface: InterfaceConfig) -> List[FoundScreen]:\n    - InterfaceConfig is hscaffold.model.core.config.interface.config.InterfaceConfig; FoundScreen is hscaffold.model.module.adoption.screen.found.found.FoundScreen.\n    - Walks every file below root in sorted order, leaving out hidden folders, SKIPPED_FOLDERS and skipped. Each file is read as UTF-8; an unreadable file is skipped with a WARNING.\n    - Calls pack.scan(<relative POSIX path>, source) of every pack whose scanned_kinds() holds CodeItemKind.SCREEN.\n    - Pairs each SCREEN item with the ROUTE item of the same file and line. The route is the last space-separated word of the ROUTE item's name (\"GET /a\" gives \"/a\").\n    - Leaves out a SCREEN item with no ROUTE item beside it, a route that does not start with \"/\", GAP items and other kinds.\n    - Each pair gives FoundScreen(interface=interface.name, kind=interface.kind, route=<route>, origin=ScreenOrigin.ROUTE, file=<relative POSIX path>, line=<line>, pack=<pack id>).\n    - Keeps one screen per route, the first by (file, line), and sorts them by route.\n    - Reads only and writes nothing.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the link follower, the inventory file, the coverage rows and the view",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/screen/link/test_link.py",
      "tests/module/adoption/screen/link/stand_in_site.py",
      "tests/module/adoption/screen/inventory/test_inventory.py",
      "tests/module/adoption/screen/coverage/test_coverage.py",
      "tests/module/adoption/screen/view/test_view.py"
    ],
    "brief": "Write the tests of four pieces of `module/adoption/screen/`. They follow UC-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md, steps 6 to 8, Files written), E-F4-03 (docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md) and BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md).\n\n**The stand-in site.** `link/stand_in_site.py` holds one class, `StandInSite`: a real local HTTP server of the standard library (`http.server.ThreadingHTTPServer` on 127.0.0.1, port 0, in a thread), started and stopped by the tests. It serves HTML pages from a dict of path to body, and one non-HTML path.\n\n**The links.** `link/test_link.py` holds `TestScreenLinks`:\n- `links_of(\"/\")` gives the same-origin paths, sorted and unique, with query and fragment removed and relative links resolved;\n- a link to another host or port is left out;\n- a 404, a refused connection and a non-HTML body each give [];\n- no request carries an Authorization header.\n\n**The inventory file.** `inventory/test_inventory.py` holds `TestScreenInventoryFile`:\n- `write` creates `<folder>/screen-inventory.json` with kebab-case keys, sorted keys and \"\\n\" line ends;\n- a second write of the same inventory returns False and leaves the file's bytes and mtime unchanged (AC9);\n- `read` gives back the ordered inventory, or None when the file is absent;\n- an unparsable file raises `SEScreenInventoryUnwritableError`.\n\n**The coverage rows.** `coverage/test_coverage.py` holds `TestScreenCoverage`:\n- `items` gives one SCREEN `SpecInventoryItem` per route screen, named `<route> (Proposed)`, by owner (screens_owner, else the interface name), and none for link screens;\n- `write` writes the rows to the coverage file of `SpecCoverageFile` under the folder, and a second write gives the same file content.\n\n**The view.** `view/test_view.py` holds `TestScreenView`. Build `TerminalConsole` the way the tests of `module/adoption/linter/view/` do, and assert that the output lists:\n- the route screens with file:line in forward slashes and \"(Proposed)\";\n- the link screens under their own heading;\n- every miss as \"not reached\" with its cause;\n- the interfaces not captured;\n- for `no_interface`, its `NO_INTERFACE` text;\n- for `failure`, the error's message, its action and the last output lines.\n\nWrite the tests only (BR-F5-02).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.link.link\n- class ScreenLinks:\n  def __init__(self, base_url: str, timeout_s: int, logger: Optional[Logger] = None) -> None\n  def links_of(self, route: str) -> List[str]:\n    - GETs base_url + route with urllib.request, with timeout timeout_s and no credential or Authorization header.\n    - Parses the HTML with html.parser and returns the paths of the <a href> links of the same scheme, host and port. Relative links are resolved against the page, query and fragment removed. Each path starts with \"/\", sorted and unique.\n    - A URL or HTTP error, or a Content-Type that is not text/html, gives [] with a WARNING.\n\nModule hscaffold.module.adoption.screen.inventory.inventory\n- class ScreenInventoryFile:\n  NAME: ClassVar[str] = \"screen-inventory.json\"\n  def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None. folder is specs.retro.folder, relative to root.\n  @property def path(self) -> Path: root / folder / NAME.\n  def read(self) -> Optional[ScreenInventory]:\n    - ScreenInventory is hscaffold.model.module.adoption.screen.inventory.inventory.ScreenInventory.\n    - Returns None when the file does not exist.\n    - Raises SEScreenInventoryUnwritableError (hscaffold.module.adoption.screen.exception) when the file cannot be read or parsed.\n  def write(self, inventory: ScreenInventory) -> bool:\n    - Writes inventory.ordered() as JSON: by alias, keys sorted, indent 2, UTF-8, \"\\n\" line ends and a final newline. Creates the folder when needed.\n    - Returns False, and does not touch the file, when its content is already the same.\n    - Raises SEScreenInventoryUnwritableError on an OSError.\n\nModule hscaffold.module.adoption.screen.coverage.coverage\n- class ScreenCoverage:\n  PROPOSED: ClassVar[str] = \" (Proposed)\"\n  def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None\n  def items(self, inventory: ScreenInventory, interfaces: Sequence[InterfaceConfig]) -> Dict[str, List[SpecInventoryItem]]:\n    - SpecInventoryItem is hscaffold.model.module.spec.inventory.item.item.SpecInventoryItem; InterfaceConfig is hscaffold.model.core.config.interface.config.InterfaceConfig.\n    - Groups by owner: the interface's screens_owner, else its name.\n    - Gives one SpecInventoryItem(kind=CodeItemKind.SCREEN, name=<route> + PROPOSED, file=<file>, line=<line>, owner=<owner>, pack=<pack>) per screen of origin ROUTE, sorted by (file, line, name).\n    - Screens of origin LINK have no file and give no item.\n  def write(self, inventory: ScreenInventory, interfaces: Sequence[InterfaceConfig]) -> int: for each owner, calls SpecCoverageFile(root, folder, owner).write(items, [CodeItemKind.SCREEN]) (hscaffold.module.spec.coverage.file.file.SpecCoverageFile), and returns the sum of the counts it returns.\n\nModule hscaffold.module.adoption.screen.view.view\n- class ScreenView:\n  NO_INTERFACE: ClassVar[str] = \"No graphical interface: no screen to find, nothing written.\"\n  def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None. TerminalConsole is hscaffold.core.terminal.output.console.console.TerminalConsole.\n  def no_interface(self) -> None: prints NO_INTERFACE.\n  def display(self, inventory: ScreenInventory) -> None: prints, in this order:\n    - the screens found from the routes: route, file:line with forward slashes, states reached, and \"(Proposed)\";\n    - under a heading of their own, the screens found by following links;\n    - each miss as \"not reached\", with its route, state, account and cause;\n    - each interface not captured.\n  def failure(self, error: SEScreenError, output: Sequence[str]) -> None: prints the error's message and its action, then the last lines of the application's output when given.",
    "done_when": "`uv run pytest tests/module/adoption/screen/link tests/module/adoption/screen/inventory tests/module/adoption/screen/coverage tests/module/adoption/screen/view -n 2` collects the files and fails only because the modules of the interface do not exist yet. `uv run pytest tests/convention -n 2` passes on these files.",
    "interface": "Module hscaffold.module.adoption.screen.link.link\n- class ScreenLinks:\n  def __init__(self, base_url: str, timeout_s: int, logger: Optional[Logger] = None) -> None\n  def links_of(self, route: str) -> List[str]:\n    - GETs base_url + route with urllib.request, with timeout timeout_s and no credential or Authorization header.\n    - Parses the HTML with html.parser and returns the paths of the <a href> links of the same scheme, host and port. Relative links are resolved against the page, query and fragment removed. Each path starts with \"/\", sorted and unique.\n    - A URL or HTTP error, or a Content-Type that is not text/html, gives [] with a WARNING.\n\nModule hscaffold.module.adoption.screen.inventory.inventory\n- class ScreenInventoryFile:\n  NAME: ClassVar[str] = \"screen-inventory.json\"\n  def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None. folder is specs.retro.folder, relative to root.\n  @property def path(self) -> Path: root / folder / NAME.\n  def read(self) -> Optional[ScreenInventory]:\n    - ScreenInventory is hscaffold.model.module.adoption.screen.inventory.inventory.ScreenInventory.\n    - Returns None when the file does not exist.\n    - Raises SEScreenInventoryUnwritableError (hscaffold.module.adoption.screen.exception) when the file cannot be read or parsed.\n  def write(self, inventory: ScreenInventory) -> bool:\n    - Writes inventory.ordered() as JSON: by alias, keys sorted, indent 2, UTF-8, \"\\n\" line ends and a final newline. Creates the folder when needed.\n    - Returns False, and does not touch the file, when its content is already the same.\n    - Raises SEScreenInventoryUnwritableError on an OSError.\n\nModule hscaffold.module.adoption.screen.coverage.coverage\n- class ScreenCoverage:\n  PROPOSED: ClassVar[str] = \" (Proposed)\"\n  def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None\n  def items(self, inventory: ScreenInventory, interfaces: Sequence[InterfaceConfig]) -> Dict[str, List[SpecInventoryItem]]:\n    - SpecInventoryItem is hscaffold.model.module.spec.inventory.item.item.SpecInventoryItem; InterfaceConfig is hscaffold.model.core.config.interface.config.InterfaceConfig.\n    - Groups by owner: the interface's screens_owner, else its name.\n    - Gives one SpecInventoryItem(kind=CodeItemKind.SCREEN, name=<route> + PROPOSED, file=<file>, line=<line>, owner=<owner>, pack=<pack>) per screen of origin ROUTE, sorted by (file, line, name).\n    - Screens of origin LINK have no file and give no item.\n  def write(self, inventory: ScreenInventory, interfaces: Sequence[InterfaceConfig]) -> int: for each owner, calls SpecCoverageFile(root, folder, owner).write(items, [CodeItemKind.SCREEN]) (hscaffold.module.spec.coverage.file.file.SpecCoverageFile), and returns the sum of the counts it returns.\n\nModule hscaffold.module.adoption.screen.view.view\n- class ScreenView:\n  NO_INTERFACE: ClassVar[str] = \"No graphical interface: no screen to find, nothing written.\"\n  def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None. TerminalConsole is hscaffold.core.terminal.output.console.console.TerminalConsole.\n  def no_interface(self) -> None: prints NO_INTERFACE.\n  def display(self, inventory: ScreenInventory) -> None: prints, in this order:\n    - the screens found from the routes: route, file:line with forward slashes, states reached, and \"(Proposed)\";\n    - under a heading of their own, the screens found by following links;\n    - each miss as \"not reached\", with its route, state, account and cause;\n    - each interface not captured.\n  def failure(self, error: SEScreenError, output: Sequence[str]) -> None: prints the error's message and its action, then the last lines of the application's output when given.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the running application and its factory",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/screen/application/test_application.py",
      "tests/module/adoption/screen/application/helpers.py",
      "tests/module/adoption/screen/application/factory/test_factory.py"
    ],
    "brief": "Write the tests of `RunningApplication`. It starts the application with the start command through the system's shell, waits until the base address answers within the time-out, and stops it with all its child processes. This follows REQ-T12-07 criteria 1, 2 and 7 (docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md), UC-F10-06 error flows 4a and 7a (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md), the platforms budget (docs/specs/05-non-functional/platforms.md) and TICKET acceptance criteria 5 and 7.\n\n**helpers.py.** It writes small Python scripts of the standard library into `tmp_path` and builds their start commands: `\"<sys.executable>\" serve.py <port>`, quoted for the shell of each system. Keep the sources as values the functions return; no module-level constant, if the convention tests refuse one. The scripts are:\n- a server that answers on its port;\n- one that also starts a child process which keeps running;\n- one that prints lines then never listens;\n- one that exits at once.\nFind a free port with a bound socket on port 0.\n\n**test_application.py** holds `TestRunningApplication`. Drive coroutines with `asyncio.run`, never async tests (async-test rule).\n- `initialize` returns once the address answers, `answered` is True and `pid` is set.\n- `close` stops the process and its child: their pids are gone, checked with `os.kill(pid, 0)` on POSIX and `tasklist` on Windows.\n- A script that never listens raises `SEScreenStartTimeoutError` after `start_timeout_s=2`. `output` holds its last printed lines, at most `OUTPUT_LINES`. No process is left.\n- A script that exits raises `SEScreenStartError`.\n- `close` after a failed `initialize`, and `close` twice, raise nothing.\n- The application's folder holds the same files after the run (AC8).\n- The tests run on Linux, macOS and Windows. Skip nothing by system unless the stdlib lacks the call.\n\n**factory/test_factory.py** holds `TestRunningApplicationFactory`: `create()` gives a new `RunningApplication` with the given settings, not started.\n\nWrite the tests only (BR-F5-02).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.application.application\n- class RunningApplication(AsyncRunnable), with AsyncRunnable from hscaffold.core.runnable.asynchronous:\n  OUTPUT_LINES: ClassVar[int] = 20\n  POLL_INTERVAL_MS: ClassVar[int] = 250\n  STOP_TIMEOUT_S: ClassVar[int] = 10\n  def __init__(self, command: str, base_url: str, folder: Path, start_timeout_s: int, logger: Optional[Logger] = None) -> None\n  Attributes, read after the run:\n    - output (List[str]): the last OUTPUT_LINES lines the command printed, stdout and stderr merged;\n    - answered (bool);\n    - killed (bool): True when close had to kill it after STOP_TIMEOUT_S;\n    - pid (Optional[int]).\n  async def initialize(self) -> None:\n    - Starts command through the system shell (asyncio.create_subprocess_shell) with folder as working folder.\n    - Gives it its own process group: start_new_session=True on POSIX, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP on Windows.\n    - Closes its stdin and reads its output into output.\n    - Polls base_url with an HTTP GET every POLL_INTERVAL_MS until it answers. Any HTTP status counts as an answer, and the GET runs in a thread.\n    - Raises SEScreenStartError when the process ends first, and SEScreenStartTimeoutError after start_timeout_s, both from hscaffold.module.adoption.screen.exception. Both name the command, say what to do, and stop the process tree before they are raised.\n  async def run(self) -> None: waits until the application's process ends.\n  async def close(self) -> None:\n    - Stops the process and every child of it: on POSIX, os.killpg with SIGTERM, then SIGKILL after STOP_TIMEOUT_S; on Windows, taskkill /T /F /PID <pid>.\n    - Sets killed when it had to force it.\n    - Never raises, and is safe after a failed or partial initialize and when called twice.\n    - Writes nothing in folder.\n\nModule hscaffold.module.adoption.screen.application.factory.factory\n- class RunningApplicationFactory(RunnableFactory[RunningApplication]), with RunnableFactory from hscaffold.core.runnable.factory.factory:\n  def __init__(self, command: str, base_url: str, folder: Path, start_timeout_s: int, logger: Optional[Logger] = None) -> None\n  def create(self) -> RunningApplication: a new application with these settings, not started.\n\nErrors used, from hscaffold.module.adoption.screen.exception: SEScreenError(SEAdoptionError) with EXIT_CODE ExitCode.FAILURE; SEScreenStartError(SEScreenError) and SEScreenStartTimeoutError(SEScreenError), both with EXIT_CODE ExitCode.FAILURE, each built with a message and an action.",
    "done_when": "`uv run pytest tests/module/adoption/screen/application -n 2` collects the files and fails only because the modules of the interface do not exist yet. `uv run pytest tests/convention -n 2` passes on these files.",
    "interface": "Module hscaffold.module.adoption.screen.application.application\n- class RunningApplication(AsyncRunnable), with AsyncRunnable from hscaffold.core.runnable.asynchronous:\n  OUTPUT_LINES: ClassVar[int] = 20\n  POLL_INTERVAL_MS: ClassVar[int] = 250\n  STOP_TIMEOUT_S: ClassVar[int] = 10\n  def __init__(self, command: str, base_url: str, folder: Path, start_timeout_s: int, logger: Optional[Logger] = None) -> None\n  Attributes, read after the run:\n    - output (List[str]): the last OUTPUT_LINES lines the command printed, stdout and stderr merged;\n    - answered (bool);\n    - killed (bool): True when close had to kill it after STOP_TIMEOUT_S;\n    - pid (Optional[int]).\n  async def initialize(self) -> None:\n    - Starts command through the system shell (asyncio.create_subprocess_shell) with folder as working folder.\n    - Gives it its own process group: start_new_session=True on POSIX, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP on Windows.\n    - Closes its stdin and reads its output into output.\n    - Polls base_url with an HTTP GET every POLL_INTERVAL_MS until it answers. Any HTTP status counts as an answer, and the GET runs in a thread.\n    - Raises SEScreenStartError when the process ends first, and SEScreenStartTimeoutError after start_timeout_s, both from hscaffold.module.adoption.screen.exception. Both name the command, say what to do, and stop the process tree before they are raised.\n  async def run(self) -> None: waits until the application's process ends.\n  async def close(self) -> None:\n    - Stops the process and every child of it: on POSIX, os.killpg with SIGTERM, then SIGKILL after STOP_TIMEOUT_S; on Windows, taskkill /T /F /PID <pid>.\n    - Sets killed when it had to force it.\n    - Never raises, and is safe after a failed or partial initialize and when called twice.\n    - Writes nothing in folder.\n\nModule hscaffold.module.adoption.screen.application.factory.factory\n- class RunningApplicationFactory(RunnableFactory[RunningApplication]), with RunnableFactory from hscaffold.core.runnable.factory.factory:\n  def __init__(self, command: str, base_url: str, folder: Path, start_timeout_s: int, logger: Optional[Logger] = None) -> None\n  def create(self) -> RunningApplication: a new application with these settings, not started.\n\nErrors used, from hscaffold.module.adoption.screen.exception: SEScreenError(SEAdoptionError) with EXIT_CODE ExitCode.FAILURE; SEScreenStartError(SEScreenError) and SEScreenStartTimeoutError(SEScreenError), both with EXIT_CODE ExitCode.FAILURE, each built with a message and an action.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the drive through the capture interface and of the screen step",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/screen/stand_in_capture.py",
      "tests/module/adoption/screen/drive/test_drive.py",
      "tests/module/adoption/screen/step/conftest.py",
      "tests/module/adoption/screen/step/helpers.py",
      "tests/module/adoption/screen/step/test_found.py",
      "tests/module/adoption/screen/step/test_refusal.py",
      "tests/module/adoption/screen/step/test_failure.py",
      "tests/module/adoption/screen/step/test_cleanup.py"
    ],
    "brief": "Write the tests of `ScreenDrive` and of `ScreenStep`, the step of `hscaffold adopt` that finds the screens of a running application. They follow UC-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md, the main, alternative and error flows), FL-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md), BR-F10-01, BR-F10-05 and BR-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/), REQ-T12-07 (docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md), I-T12-01 (docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) and TICKET acceptance criteria 1 to 9.\n\n**stand_in_capture.py** holds one class, `StandInCapture(Capture)`, a real implementation of the capture interface for the tests, with no browser:\n- `capabilities()` fits kind web, engine browser and origin application;\n- `capture(request)` GETs `request.target` with urllib in a thread;\n- for state `normal` it writes a small file at `request.output` and returns a `CaptureResult`: size from the device, SHA-256 digest of the file, browser `stand-in`, the system name, duration 0, no blocked request, no warning;\n- for any other state it raises `SECaptureStateNotReachedError`;\n- an HTTP or URL error raises `SECaptureTargetUnreachableError`.\n\n**drive/test_drive.py** holds `TestScreenDrive`:\n- `requests()` gives one request per screen and state, in order, with origin application, target base-url + route, the first device and theme, and outputs in the given folder;\n- `drive()` against a running stand-in server returns the screens with state `normal` and the account, and a miss with its cause for state `empty`;\n- an unsupported interface gives misses whose cause holds \"not captured\".\n\n**step/helpers.py and conftest.py** build a sample project in `tmp_path`:\n- a FastAPI page module with three page routes (`/`, `/users`, `/settings`, each returning HTMLResponse), scanned only and never run;\n- a stdlib `serve.py` that serves those three paths with links between them, plus a fourth page `/help` reached only by a link;\n- a full valid `harness.yaml` written the way the existing tests of the configuration file write one. It sets `gui.interfaces` (one web interface), `gui.states: [normal, empty]`, `specs.retro.folder`, and `gui.adopt` (start-command `\"<sys.executable>\" serve.py <port>`, base-url `http://127.0.0.1:<port>`, start-timeout-s, accounts as each test needs);\n- the step itself: `ScreenStep(AdoptState(root=tmp_path), console, registry, capture=StandInCapture, environment={...})`, run with `asyncio.run(step.execute())`. Use the registry, console and `AdoptState` the way the tests of `module/adoption/linter/step/` do;\n- a command-line sample, with no gui section;\n- a hash of the project's files, the retro folder left out.\n\n**Four test classes, one per file:**\n- `test_found.py`, `TestScreenStepFound`:\n  - AC1: the inventory file has three route screens, each with its route, file, line and state `normal`, each proposed; `/help` is listed apart as a link screen;\n  - AC6: state `empty` is a miss \"not reached\" with its cause, and no screen is invented;\n  - AC9: two runs give byte-identical inventory files;\n  - the coverage file holds the three rows `<route> (Proposed)`;\n  - `AdoptStepRegistry().steps()` includes `ScreenStep`.\n- `test_refusal.py`, `TestScreenStepRefusal`:\n  - AC2: a project with no `harness.yaml`, or with no interface declared, prints `ScreenView.NO_INTERFACE`, writes nothing and leaves `exit_code` SUCCESS;\n  - AC3: an account without kind, or kind real, gives `exit_code` USAGE and an output that names the account, and nothing is started or written;\n  - a missing start-command gives USAGE.\n- `test_failure.py`, `TestScreenStepFailure`:\n  - AC4: an account whose credential-key resolves to nothing is named, its secret never appears in the output, the logs or the files, and its screens are listed \"not reached\" with a sign-in cause;\n  - AC5: a command that never listens, with start-timeout-s 2, gives `exit_code` FAILURE, prints the command, its last output lines and the action, writes no inventory and leaves no process.\n- `test_cleanup.py`, `TestScreenStepCleanup`:\n  - AC7: after a run that ends and after one that fails, the application's process and its children are gone, and the folder given for the captures is removed;\n  - AC8: the project's files, the retro folder left out, are unchanged.\n\nDrive coroutines with `asyncio.run`. Write the tests only (BR-F5-02).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.drive.drive\n- class ScreenDrive:\n  def __init__(self, gui: GuiConfig, interface: InterfaceConfig, base_url: str, output: Path, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, logger: Optional[Logger] = None) -> None\n    - GuiConfig: hscaffold.model.core.config.interface.gui.config; InterfaceConfig: hscaffold.model.core.config.interface.config; CaptureRequest: hscaffold.model.module.spec.capture.request.request; Capture: hscaffold.module.spec.capture.capture.\n    - capture builds the capture of I-T12-01 for a list of requests. A Capture subclass itself fits, since Capture(requests) is its constructor. When None, it is BrowserCaptureFactory(requests).create(), from hscaffold.module.spec.capture.browser.factory.factory.\n    - output is a folder the caller owns, for the images; never the application's folder.\n  def requests(self, screens: Sequence[FoundScreen]) -> List[CaptureRequest]: one request per screen and per state of gui.states, screens first then states, with:\n    - interface=interface.name, kind=interface.kind;\n    - engine=interface.engine, or InterfaceEngine.BROWSER when None;\n    - origin=CaptureOrigin.APPLICATION (hscaffold.model.module.spec.capture.enums);\n    - target=base_url + route, screen=route, state=<state>;\n    - device=interface.devices[0], theme=interface.themes[0];\n    - locale, timezone, clock and timeout_s from gui.capture, or CaptureConfig() defaults when it is None;\n    - output=str(output / f\"{index}.png\"), with index counting from 0.\n  async def drive(self, screens: Sequence[FoundScreen], account: Optional[str]) -> Tuple[List[FoundScreen], List[ScreenMiss]]:\n    - Builds the capture over requests(screens), runs await capture.execute(), and reads capture.outcomes in request order.\n    - A CaptureResult adds its state, and the account, to its screen with FoundScreen.with_state.\n    - SECaptureUnsupportedInterfaceError gives ScreenMiss(interface, route, state, account, cause=\"not captured: \" + <message>).\n    - Any other SECaptureError gives ScreenMiss(interface, route, state, account, cause=<the error's class name>: <message>).\n    - SECaptureUnavailableError (hscaffold.module.spec.capture.exception) is raised.\n    - Returns the screens in the order given, and the misses.\n\nModule hscaffold.module.adoption.screen.step.step\n- class ScreenStep(AdoptStep), with AdoptStep from hscaffold.module.adoption.step.step:\n  STAGE: ClassVar[AdoptStage] = AdoptStage.SCREEN\n  def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n  inventory (Optional[ScreenInventory]): None until a run builds one. exit_code (ExitCode): from AdoptStep.\n  async def perform(self) -> None, in this order:\n    1. Reads <state.root>/harness.yaml with the engine's reader of harness.yaml. No file, gui None, or gui.is_declared False: ScreenView.no_interface(), exit_code SUCCESS, nothing written (BR-F10-01).\n    2. gui.adopt None, or no start_command or base_url: SEScreenConfigMissingError.\n    3. ScreenAccounts(gui.adopt.accounts, environment).check(): SEScreenAccountRefusedError, before anything starts.\n    4. Scans each interface whose kind is web or mobile with ScreenRouteFinder over the registry's language packs, leaving out specs.retro.folder. Any other kind is added to not_captured.\n    5. Starts the application with RunningApplicationFactory(start_command, base_url, state.root, start_timeout_s).create() and await initialize(). SEScreenStartError or SEScreenStartTimeoutError: ScreenView.failure(error, application.output), exit_code FAILURE, no inventory written.\n    6. Follows links from \"/\" and each route screen with ScreenLinks, run in a thread. Adds new paths as FoundScreen origin LINK, sorted, while the total stays below gui.adopt.max_screens.\n    7. Drives the screens in a temporary folder outside state.root, which it removes, with ScreenDrive. It drives once with account None when there is no account. Otherwise it drives once per account whose ScreenAccounts.secret() is not None, and an account with no secret gives one ScreenMiss per screen, with account=<name> and cause \"sign-in failed: no credential found for the account\".\n    8. In a finally, closes the application. A forced kill logs a WARNING and the view says so.\n    9. Writes ScreenInventory(...).ordered() with ScreenInventoryFile(state.root, specs.retro.folder).write, and the coverage rows with ScreenCoverage.write.\n    10. Prints the inventory with ScreenView.display.\n    Every SEScreenError, and SECaptureUnavailableError, is caught: logged at ERROR, printed with ScreenView.failure, exit_code = error.EXIT_CODE. No secret is ever printed, logged or written.\n\nNames used by the tests and pinned elsewhere in this plan: FoundScreen, ScreenMiss and ScreenInventory (with ordered, from_routes, from_links) of hscaffold.model.module.adoption.screen; AdoptStage.SCREEN; AccountConfig of hscaffold.model.core.config.interface.adopt.account.config; AdoptConfig of hscaffold.model.core.config.interface.adopt.config and GuiConfig.adopt; ScreenView.NO_INTERFACE of hscaffold.module.adoption.screen.view.view; ScreenInventoryFile.NAME = \"screen-inventory.json\" of hscaffold.module.adoption.screen.inventory.inventory; SEScreenAccountRefusedError and SEScreenConfigMissingError (EXIT_CODE USAGE), and SEScreenStartTimeoutError (FAILURE), of hscaffold.module.adoption.screen.exception.",
    "done_when": "`uv run pytest tests/module/adoption/screen/drive tests/module/adoption/screen/step -n 2` collects the files and fails only because the modules of the interface do not exist yet. `uv run pytest tests/convention -n 2` passes on these files.",
    "interface": "Module hscaffold.module.adoption.screen.drive.drive\n- class ScreenDrive:\n  def __init__(self, gui: GuiConfig, interface: InterfaceConfig, base_url: str, output: Path, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, logger: Optional[Logger] = None) -> None\n    - GuiConfig: hscaffold.model.core.config.interface.gui.config; InterfaceConfig: hscaffold.model.core.config.interface.config; CaptureRequest: hscaffold.model.module.spec.capture.request.request; Capture: hscaffold.module.spec.capture.capture.\n    - capture builds the capture of I-T12-01 for a list of requests. A Capture subclass itself fits, since Capture(requests) is its constructor. When None, it is BrowserCaptureFactory(requests).create(), from hscaffold.module.spec.capture.browser.factory.factory.\n    - output is a folder the caller owns, for the images; never the application's folder.\n  def requests(self, screens: Sequence[FoundScreen]) -> List[CaptureRequest]: one request per screen and per state of gui.states, screens first then states, with:\n    - interface=interface.name, kind=interface.kind;\n    - engine=interface.engine, or InterfaceEngine.BROWSER when None;\n    - origin=CaptureOrigin.APPLICATION (hscaffold.model.module.spec.capture.enums);\n    - target=base_url + route, screen=route, state=<state>;\n    - device=interface.devices[0], theme=interface.themes[0];\n    - locale, timezone, clock and timeout_s from gui.capture, or CaptureConfig() defaults when it is None;\n    - output=str(output / f\"{index}.png\"), with index counting from 0.\n  async def drive(self, screens: Sequence[FoundScreen], account: Optional[str]) -> Tuple[List[FoundScreen], List[ScreenMiss]]:\n    - Builds the capture over requests(screens), runs await capture.execute(), and reads capture.outcomes in request order.\n    - A CaptureResult adds its state, and the account, to its screen with FoundScreen.with_state.\n    - SECaptureUnsupportedInterfaceError gives ScreenMiss(interface, route, state, account, cause=\"not captured: \" + <message>).\n    - Any other SECaptureError gives ScreenMiss(interface, route, state, account, cause=<the error's class name>: <message>).\n    - SECaptureUnavailableError (hscaffold.module.spec.capture.exception) is raised.\n    - Returns the screens in the order given, and the misses.\n\nModule hscaffold.module.adoption.screen.step.step\n- class ScreenStep(AdoptStep), with AdoptStep from hscaffold.module.adoption.step.step:\n  STAGE: ClassVar[AdoptStage] = AdoptStage.SCREEN\n  def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n  inventory (Optional[ScreenInventory]): None until a run builds one. exit_code (ExitCode): from AdoptStep.\n  async def perform(self) -> None, in this order:\n    1. Reads <state.root>/harness.yaml with the engine's reader of harness.yaml. No file, gui None, or gui.is_declared False: ScreenView.no_interface(), exit_code SUCCESS, nothing written (BR-F10-01).\n    2. gui.adopt None, or no start_command or base_url: SEScreenConfigMissingError.\n    3. ScreenAccounts(gui.adopt.accounts, environment).check(): SEScreenAccountRefusedError, before anything starts.\n    4. Scans each interface whose kind is web or mobile with ScreenRouteFinder over the registry's language packs, leaving out specs.retro.folder. Any other kind is added to not_captured.\n    5. Starts the application with RunningApplicationFactory(start_command, base_url, state.root, start_timeout_s).create() and await initialize(). SEScreenStartError or SEScreenStartTimeoutError: ScreenView.failure(error, application.output), exit_code FAILURE, no inventory written.\n    6. Follows links from \"/\" and each route screen with ScreenLinks, run in a thread. Adds new paths as FoundScreen origin LINK, sorted, while the total stays below gui.adopt.max_screens.\n    7. Drives the screens in a temporary folder outside state.root, which it removes, with ScreenDrive. It drives once with account None when there is no account. Otherwise it drives once per account whose ScreenAccounts.secret() is not None, and an account with no secret gives one ScreenMiss per screen, with account=<name> and cause \"sign-in failed: no credential found for the account\".\n    8. In a finally, closes the application. A forced kill logs a WARNING and the view says so.\n    9. Writes ScreenInventory(...).ordered() with ScreenInventoryFile(state.root, specs.retro.folder).write, and the coverage rows with ScreenCoverage.write.\n    10. Prints the inventory with ScreenView.display.\n    Every SEScreenError, and SECaptureUnavailableError, is caught: logged at ERROR, printed with ScreenView.failure, exit_code = error.EXIT_CODE. No secret is ever printed, logged or written.\n\nNames used by the tests and pinned elsewhere in this plan: FoundScreen, ScreenMiss and ScreenInventory (with ordered, from_routes, from_links) of hscaffold.model.module.adoption.screen; AdoptStage.SCREEN; AccountConfig of hscaffold.model.core.config.interface.adopt.account.config; AdoptConfig of hscaffold.model.core.config.interface.adopt.config and GuiConfig.adopt; ScreenView.NO_INTERFACE of hscaffold.module.adoption.screen.view.view; ScreenInventoryFile.NAME = \"screen-inventory.json\" of hscaffold.module.adoption.screen.inventory.inventory; SEScreenAccountRefusedError and SEScreenConfigMissingError (EXIT_CODE USAGE), and SEScreenStartTimeoutError (FAILURE), of hscaffold.module.adoption.screen.exception.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "The gui.adopt configuration models",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/core/config/interface/adopt/__init__.py",
      "src/hscaffold/model/core/config/interface/adopt/config.py",
      "src/hscaffold/model/core/config/interface/adopt/exception/__init__.py",
      "src/hscaffold/model/core/config/interface/adopt/exception/adopt_config_exceptions.py",
      "src/hscaffold/model/core/config/interface/adopt/account/__init__.py",
      "src/hscaffold/model/core/config/interface/adopt/account/config.py",
      "src/hscaffold/model/core/config/interface/adopt/account/enums.py",
      "src/hscaffold/model/core/config/interface/adopt/account/exception/__init__.py",
      "src/hscaffold/model/core/config/interface/adopt/account/exception/account_config_exceptions.py",
      "src/hscaffold/model/core/config/interface/gui/config.py"
    ],
    "brief": "Build the Proposed adoption keys of harness.yaml as Pydantic configuration sections: `AdoptConfig` with its `AccountConfig` entries and the `AccountKind` enum, and add `adopt` to `GuiConfig`. They follow UC-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md, Commands and configuration), REQ-T12-07 criteria 1 and 4 (docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md), BR-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md) and REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md).\n\nWrite them like `CaptureConfig` in `src/hscaffold/model/core/config/interface/capture/`, which is on develop: same base, model_config, aliases and validators. Models import only `hscaffold.model` and `hscaffold.core.exception` and never log (D37). Each field has a `Field(description=...)` and a `validate_<field>` (mode=\"before\") that raises its own exception. Write messages as `Invalid <field>: {value!r}.` then `Must ...`. Every exception package re-exports its file in a sorted `__all__`. Follow AGENT.md (File shape, Pydantic models, Exceptions, Docstrings). Make the tests of K01 pass and change no test.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.core.config.interface.adopt.account.enums\n- @unique class AccountKind(StrEnum): REAL = \"real\" (an account marked real), TEST = \"test\" (a test account).\n\nModule hscaffold.model.core.config.interface.adopt.account.exception (re-exports, sorted __all__) of account_config_exceptions.py:\n- class SEInvalidAccountConfigException(SEInvalidHarnessConfigException), first; then SEAccountConfigInvalidCredentialKey, SEAccountConfigInvalidKind, SEAccountConfigInvalidName, SEAccountConfigInvalidRole, each a subclass of SEInvalidAccountConfigException. SEInvalidHarnessConfigException is the base CaptureConfig's exceptions use.\n\nModule hscaffold.model.core.config.interface.adopt.account.config\n- class AccountConfig(HarnessSection), with the same base, model_config and kebab-case aliases as CaptureConfig (hscaffold.model.core.config.interface.capture.config):\n  SECTION: ClassVar[str] = \"gui.adopt.accounts\"\n  NAME_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9][A-Za-z0-9_.-]*$\"\n  name: str, required. Stripped, and must match NAME_PATTERN, else SEAccountConfigInvalidName.\n  role: Optional[str] = None. A stripped non-empty string or None, else SEAccountConfigInvalidRole.\n  kind: Optional[AccountKind] = None. An AccountKind or its value. None is kept, so that the step can refuse the account by name. Anything else raises SEAccountConfigInvalidKind.\n  credential_key: str, key \"credential-key\", required. A stripped non-empty string with no whitespace, else SEAccountConfigInvalidCredentialKey. It names a keyring entry or an environment variable, never a secret.\n  @property def is_test(self) -> bool: True only when kind is AccountKind.TEST.\n\nModule hscaffold.model.core.config.interface.adopt.exception (re-exports, sorted __all__) of adopt_config_exceptions.py:\n- class SEInvalidAdoptConfigException(SEInvalidHarnessConfigException), first; then SEAdoptConfigInvalidAccounts, SEAdoptConfigInvalidBaseUrl, SEAdoptConfigInvalidMaxScreens, SEAdoptConfigInvalidStartCommand, SEAdoptConfigInvalidStartTimeoutS, each a subclass of SEInvalidAdoptConfigException.\n\nModule hscaffold.model.core.config.interface.adopt.config\n- class AdoptConfig(HarnessSection), configured like CaptureConfig:\n  SECTION: ClassVar[str] = \"gui.adopt\"\n  MAX_SCREENS_MIN: ClassVar[int] = 1\n  START_TIMEOUT_S_MIN: ClassVar[int] = 1\n  start_command: Optional[str] = None, key \"start-command\". A stripped non-empty string or None, else SEAdoptConfigInvalidStartCommand.\n  base_url: Optional[str] = None, key \"base-url\". None, or an http:// or https:// address with a host, its trailing \"/\" removed. Anything else raises SEAdoptConfigInvalidBaseUrl.\n  accounts: List[AccountConfig] = []. None becomes []. Takes a list of mappings or AccountConfig, else SEAdoptConfigInvalidAccounts. Two accounts with the same name also raise SEAdoptConfigInvalidAccounts.\n  max_screens: int = 50, key \"max-screens\". An int >= MAX_SCREENS_MIN, bool refused, else SEAdoptConfigInvalidMaxScreens.\n  start_timeout_s: int = 120, key \"start-timeout-s\". An int >= START_TIMEOUT_S_MIN, bool refused, else SEAdoptConfigInvalidStartTimeoutS.\n\nModule hscaffold.model.core.config.interface.gui.config\n- GuiConfig gains the field adopt: Optional[AdoptConfig] = None (\"The adoption settings, absent unless written.\"), validated like its capture field. Nothing else of GuiConfig changes.",
    "done_when": "`uv run pytest tests/model/core/config/interface -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/model/core/config/interface` and `uv run mypy src/hscaffold/model/core/config/interface` print no error.",
    "interface": "Module hscaffold.model.core.config.interface.adopt.account.enums\n- @unique class AccountKind(StrEnum): REAL = \"real\" (an account marked real), TEST = \"test\" (a test account).\n\nModule hscaffold.model.core.config.interface.adopt.account.exception (re-exports, sorted __all__) of account_config_exceptions.py:\n- class SEInvalidAccountConfigException(SEInvalidHarnessConfigException), first; then SEAccountConfigInvalidCredentialKey, SEAccountConfigInvalidKind, SEAccountConfigInvalidName, SEAccountConfigInvalidRole, each a subclass of SEInvalidAccountConfigException. SEInvalidHarnessConfigException is the base CaptureConfig's exceptions use.\n\nModule hscaffold.model.core.config.interface.adopt.account.config\n- class AccountConfig(HarnessSection), with the same base, model_config and kebab-case aliases as CaptureConfig (hscaffold.model.core.config.interface.capture.config):\n  SECTION: ClassVar[str] = \"gui.adopt.accounts\"\n  NAME_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9][A-Za-z0-9_.-]*$\"\n  name: str, required. Stripped, and must match NAME_PATTERN, else SEAccountConfigInvalidName.\n  role: Optional[str] = None. A stripped non-empty string or None, else SEAccountConfigInvalidRole.\n  kind: Optional[AccountKind] = None. An AccountKind or its value. None is kept, so that the step can refuse the account by name. Anything else raises SEAccountConfigInvalidKind.\n  credential_key: str, key \"credential-key\", required. A stripped non-empty string with no whitespace, else SEAccountConfigInvalidCredentialKey. It names a keyring entry or an environment variable, never a secret.\n  @property def is_test(self) -> bool: True only when kind is AccountKind.TEST.\n\nModule hscaffold.model.core.config.interface.adopt.exception (re-exports, sorted __all__) of adopt_config_exceptions.py:\n- class SEInvalidAdoptConfigException(SEInvalidHarnessConfigException), first; then SEAdoptConfigInvalidAccounts, SEAdoptConfigInvalidBaseUrl, SEAdoptConfigInvalidMaxScreens, SEAdoptConfigInvalidStartCommand, SEAdoptConfigInvalidStartTimeoutS, each a subclass of SEInvalidAdoptConfigException.\n\nModule hscaffold.model.core.config.interface.adopt.config\n- class AdoptConfig(HarnessSection), configured like CaptureConfig:\n  SECTION: ClassVar[str] = \"gui.adopt\"\n  MAX_SCREENS_MIN: ClassVar[int] = 1\n  START_TIMEOUT_S_MIN: ClassVar[int] = 1\n  start_command: Optional[str] = None, key \"start-command\". A stripped non-empty string or None, else SEAdoptConfigInvalidStartCommand.\n  base_url: Optional[str] = None, key \"base-url\". None, or an http:// or https:// address with a host, its trailing \"/\" removed. Anything else raises SEAdoptConfigInvalidBaseUrl.\n  accounts: List[AccountConfig] = []. None becomes []. Takes a list of mappings or AccountConfig, else SEAdoptConfigInvalidAccounts. Two accounts with the same name also raise SEAdoptConfigInvalidAccounts.\n  max_screens: int = 50, key \"max-screens\". An int >= MAX_SCREENS_MIN, bool refused, else SEAdoptConfigInvalidMaxScreens.\n  start_timeout_s: int = 120, key \"start-timeout-s\". An int >= START_TIMEOUT_S_MIN, bool refused, else SEAdoptConfigInvalidStartTimeoutS.\n\nModule hscaffold.model.core.config.interface.gui.config\n- GuiConfig gains the field adopt: Optional[AdoptConfig] = None (\"The adoption settings, absent unless written.\"), validated like its capture field. Nothing else of GuiConfig changes.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "The screen inventory models and the screen stage",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/module/adoption/step/enums.py",
      "src/hscaffold/model/module/adoption/screen/__init__.py",
      "src/hscaffold/model/module/adoption/screen/enums.py",
      "src/hscaffold/model/module/adoption/screen/found/__init__.py",
      "src/hscaffold/model/module/adoption/screen/found/found.py",
      "src/hscaffold/model/module/adoption/screen/found/exception/__init__.py",
      "src/hscaffold/model/module/adoption/screen/found/exception/found_screen_exceptions.py",
      "src/hscaffold/model/module/adoption/screen/miss/__init__.py",
      "src/hscaffold/model/module/adoption/screen/miss/miss.py",
      "src/hscaffold/model/module/adoption/screen/miss/exception/__init__.py",
      "src/hscaffold/model/module/adoption/screen/miss/exception/screen_miss_exceptions.py",
      "src/hscaffold/model/module/adoption/screen/inventory/__init__.py",
      "src/hscaffold/model/module/adoption/screen/inventory/inventory.py",
      "src/hscaffold/model/module/adoption/screen/inventory/exception/__init__.py",
      "src/hscaffold/model/module/adoption/screen/inventory/exception/screen_inventory_exceptions.py"
    ],
    "brief": "Build the models of the screen inventory and add the stage `SCREEN` to `AdoptStage`, so that the step registry finds `hscaffold.module.adoption.screen.step.step`. They follow:\n- UC-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md): the inventory with route, file, kind and states found;\n- BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md): every screen marked Proposed;\n- E-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md) and E-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md);\n- REQ-T12-07 criterion 6 (docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md): a screen or state not reached is listed with its cause and never invented.\n\nWrite them like `AdoptState` and the models of `model/module/adoption/scan/`. Use Pydantic, never dataclasses, and import only `hscaffold.model` and `hscaffold.core.exception`, with no log (D37). Each field has its description and its validator. The enums sit in `enums.py`, sorted, with `@unique`. The exceptions are grouped with their base first and re-exported in a sorted `__all__`. Keep the members of `AdoptStage` in their order, SCREEN placed after INSTALL and before IMPORTER, and update its docstring (Attributes and Notes). Follow AGENT.md. Make the tests of K02 pass and change no test.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.adoption.step.enums\n- AdoptStage gains SCREEN = \"screen\" (\"Find the screens of a running application.\"), placed after INSTALL and before IMPORTER. Its docstring's Attributes list it.\n\nModule hscaffold.model.module.adoption.screen.enums\n- @unique class ScreenOrigin(StrEnum): LINK = \"link\" (reached by following a link from a page), ROUTE = \"route\" (found from a route a language pack scanned).\n\nModule hscaffold.model.module.adoption.screen.found.found\n- class FoundScreen(BaseModel). model_config: extra=\"forbid\", frozen=True, alias_generator replacing \"_\" with \"-\", validate_by_alias, validate_by_name, serialize_by_alias, as in AdoptState.\n  LINE_MIN: ClassVar[int] = 1\n  interface: str. Stripped non-empty, else SEFoundScreenInvalidInterface.\n  kind: InterfaceKind (hscaffold.model.core.config.interface.enums). An InterfaceKind or its value, else SEFoundScreenInvalidKind.\n  route: str. Stripped, starting with \"/\", else SEFoundScreenInvalidRoute.\n  origin: ScreenOrigin. A ScreenOrigin or its value, else SEFoundScreenInvalidOrigin.\n  file: Optional[str] = None. A relative POSIX path: no backslash, no leading \"/\", no drive, no \"..\" segment. Else SEFoundScreenInvalidFile.\n  line: Optional[int] = None. An int >= LINE_MIN, bool refused, else SEFoundScreenInvalidLine.\n  pack: Optional[str] = None. The id of the pack that found the route: a stripped non-empty string or None, else SEFoundScreenInvalidPack.\n  accounts: List[str] = []. The names of the test accounts that reached it, kept sorted and unique. None becomes []. Else SEFoundScreenInvalidAccounts.\n  states: List[str] = []. The states reached, kept sorted and unique. None becomes []. Else SEFoundScreenInvalidStates.\n  proposed: bool = True. Must be True (BR-F10-05), else SEFoundScreenInvalidProposed.\n  @model_validator(mode=\"after\"): origin ROUTE needs file, line and pack; origin LINK has none of them. Else SEFoundScreenNoSource.\n  def with_state(self, state: str, account: Optional[str]) -> FoundScreen: a copy with the state added, and the account too when given, both lists kept sorted and unique.\n- Exceptions in found/exception/found_screen_exceptions.py, re-exported by hscaffold.model.module.adoption.screen.found.exception (sorted __all__). SEInvalidFoundScreenException(SEInvalidModelException) comes first, then SEFoundScreenInvalidAccounts, SEFoundScreenInvalidFile, SEFoundScreenInvalidInterface, SEFoundScreenInvalidKind, SEFoundScreenInvalidLine, SEFoundScreenInvalidOrigin, SEFoundScreenInvalidPack, SEFoundScreenInvalidProposed, SEFoundScreenInvalidRoute, SEFoundScreenInvalidStates and SEFoundScreenNoSource, each a subclass of SEInvalidFoundScreenException.\n\nModule hscaffold.model.module.adoption.screen.miss.miss\n- class ScreenMiss(BaseModel), with the same model_config as FoundScreen:\n  interface: str. Stripped non-empty, else SEScreenMissInvalidInterface.\n  route: str. Stripped, starting with \"/\", else SEScreenMissInvalidRoute.\n  state: Optional[str] = None. None means the whole screen was not reached. Else a stripped non-empty string, or SEScreenMissInvalidState.\n  account: Optional[str] = None. A stripped non-empty string or None, else SEScreenMissInvalidAccount.\n  cause: str. Stripped non-empty, else SEScreenMissInvalidCause.\n- Exceptions in miss/exception/screen_miss_exceptions.py, re-exported by hscaffold.model.module.adoption.screen.miss.exception. SEInvalidScreenMissException(SEInvalidModelException) comes first, then SEScreenMissInvalidAccount, SEScreenMissInvalidCause, SEScreenMissInvalidInterface, SEScreenMissInvalidRoute and SEScreenMissInvalidState.\n\nModule hscaffold.model.module.adoption.screen.inventory.inventory\n- class ScreenInventory(BaseModel), with the same model_config as FoundScreen:\n  VERSION_MIN: ClassVar[int] = 1\n  version: int = 1. An int >= VERSION_MIN, bool refused, else SEScreenInventoryInvalidVersion.\n  screens: List[FoundScreen] = []. None becomes []. Not a list of FoundScreen or mappings: SEScreenInventoryInvalidScreens. Two screens with the same interface and route: SEScreenInventoryDuplicateScreen.\n  misses: List[ScreenMiss] = []. None becomes []. Else SEScreenInventoryInvalidMisses.\n  not_captured: List[str] = [], key \"not-captured\". The names of the interfaces not captured, kept sorted and unique, else SEScreenInventoryInvalidNotCaptured.\n  def ordered(self) -> ScreenInventory: a copy with the screens sorted by (ROUTE before LINK, interface, route) and the misses by (interface, route, state or \"\", account or \"\", cause).\n  def screen(self, interface: str, route: str) -> Optional[FoundScreen]\n  def from_routes(self) -> List[FoundScreen]: the screens of origin ROUTE, in order.\n  def from_links(self) -> List[FoundScreen]: the screens of origin LINK, in order.\n- Exceptions in inventory/exception/screen_inventory_exceptions.py, re-exported by hscaffold.model.module.adoption.screen.inventory.exception. SEInvalidScreenInventoryException(SEInvalidModelException) comes first, then SEScreenInventoryDuplicateScreen, SEScreenInventoryInvalidMisses, SEScreenInventoryInvalidNotCaptured, SEScreenInventoryInvalidScreens and SEScreenInventoryInvalidVersion.\n\nEvery model exception takes a message and an action, as in AdoptState: SEFoundScreenInvalidRoute(f\"Invalid route: {value!r}.\", \"Must start with /.\").",
    "done_when": "`uv run pytest tests/model/module/adoption -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/model/module/adoption` and `uv run mypy src/hscaffold/model/module/adoption` print no error.",
    "interface": "Module hscaffold.model.module.adoption.step.enums\n- AdoptStage gains SCREEN = \"screen\" (\"Find the screens of a running application.\"), placed after INSTALL and before IMPORTER. Its docstring's Attributes list it.\n\nModule hscaffold.model.module.adoption.screen.enums\n- @unique class ScreenOrigin(StrEnum): LINK = \"link\" (reached by following a link from a page), ROUTE = \"route\" (found from a route a language pack scanned).\n\nModule hscaffold.model.module.adoption.screen.found.found\n- class FoundScreen(BaseModel). model_config: extra=\"forbid\", frozen=True, alias_generator replacing \"_\" with \"-\", validate_by_alias, validate_by_name, serialize_by_alias, as in AdoptState.\n  LINE_MIN: ClassVar[int] = 1\n  interface: str. Stripped non-empty, else SEFoundScreenInvalidInterface.\n  kind: InterfaceKind (hscaffold.model.core.config.interface.enums). An InterfaceKind or its value, else SEFoundScreenInvalidKind.\n  route: str. Stripped, starting with \"/\", else SEFoundScreenInvalidRoute.\n  origin: ScreenOrigin. A ScreenOrigin or its value, else SEFoundScreenInvalidOrigin.\n  file: Optional[str] = None. A relative POSIX path: no backslash, no leading \"/\", no drive, no \"..\" segment. Else SEFoundScreenInvalidFile.\n  line: Optional[int] = None. An int >= LINE_MIN, bool refused, else SEFoundScreenInvalidLine.\n  pack: Optional[str] = None. The id of the pack that found the route: a stripped non-empty string or None, else SEFoundScreenInvalidPack.\n  accounts: List[str] = []. The names of the test accounts that reached it, kept sorted and unique. None becomes []. Else SEFoundScreenInvalidAccounts.\n  states: List[str] = []. The states reached, kept sorted and unique. None becomes []. Else SEFoundScreenInvalidStates.\n  proposed: bool = True. Must be True (BR-F10-05), else SEFoundScreenInvalidProposed.\n  @model_validator(mode=\"after\"): origin ROUTE needs file, line and pack; origin LINK has none of them. Else SEFoundScreenNoSource.\n  def with_state(self, state: str, account: Optional[str]) -> FoundScreen: a copy with the state added, and the account too when given, both lists kept sorted and unique.\n- Exceptions in found/exception/found_screen_exceptions.py, re-exported by hscaffold.model.module.adoption.screen.found.exception (sorted __all__). SEInvalidFoundScreenException(SEInvalidModelException) comes first, then SEFoundScreenInvalidAccounts, SEFoundScreenInvalidFile, SEFoundScreenInvalidInterface, SEFoundScreenInvalidKind, SEFoundScreenInvalidLine, SEFoundScreenInvalidOrigin, SEFoundScreenInvalidPack, SEFoundScreenInvalidProposed, SEFoundScreenInvalidRoute, SEFoundScreenInvalidStates and SEFoundScreenNoSource, each a subclass of SEInvalidFoundScreenException.\n\nModule hscaffold.model.module.adoption.screen.miss.miss\n- class ScreenMiss(BaseModel), with the same model_config as FoundScreen:\n  interface: str. Stripped non-empty, else SEScreenMissInvalidInterface.\n  route: str. Stripped, starting with \"/\", else SEScreenMissInvalidRoute.\n  state: Optional[str] = None. None means the whole screen was not reached. Else a stripped non-empty string, or SEScreenMissInvalidState.\n  account: Optional[str] = None. A stripped non-empty string or None, else SEScreenMissInvalidAccount.\n  cause: str. Stripped non-empty, else SEScreenMissInvalidCause.\n- Exceptions in miss/exception/screen_miss_exceptions.py, re-exported by hscaffold.model.module.adoption.screen.miss.exception. SEInvalidScreenMissException(SEInvalidModelException) comes first, then SEScreenMissInvalidAccount, SEScreenMissInvalidCause, SEScreenMissInvalidInterface, SEScreenMissInvalidRoute and SEScreenMissInvalidState.\n\nModule hscaffold.model.module.adoption.screen.inventory.inventory\n- class ScreenInventory(BaseModel), with the same model_config as FoundScreen:\n  VERSION_MIN: ClassVar[int] = 1\n  version: int = 1. An int >= VERSION_MIN, bool refused, else SEScreenInventoryInvalidVersion.\n  screens: List[FoundScreen] = []. None becomes []. Not a list of FoundScreen or mappings: SEScreenInventoryInvalidScreens. Two screens with the same interface and route: SEScreenInventoryDuplicateScreen.\n  misses: List[ScreenMiss] = []. None becomes []. Else SEScreenInventoryInvalidMisses.\n  not_captured: List[str] = [], key \"not-captured\". The names of the interfaces not captured, kept sorted and unique, else SEScreenInventoryInvalidNotCaptured.\n  def ordered(self) -> ScreenInventory: a copy with the screens sorted by (ROUTE before LINK, interface, route) and the misses by (interface, route, state or \"\", account or \"\", cause).\n  def screen(self, interface: str, route: str) -> Optional[FoundScreen]\n  def from_routes(self) -> List[FoundScreen]: the screens of origin ROUTE, in order.\n  def from_links(self) -> List[FoundScreen]: the screens of origin LINK, in order.\n- Exceptions in inventory/exception/screen_inventory_exceptions.py, re-exported by hscaffold.model.module.adoption.screen.inventory.exception. SEInvalidScreenInventoryException(SEInvalidModelException) comes first, then SEScreenInventoryDuplicateScreen, SEScreenInventoryInvalidMisses, SEScreenInventoryInvalidNotCaptured, SEScreenInventoryInvalidScreens and SEScreenInventoryInvalidVersion.\n\nEvery model exception takes a message and an action, as in AdoptState: SEFoundScreenInvalidRoute(f\"Invalid route: {value!r}.\", \"Must start with /.\").",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "The Python route scanner, wired into the Python pack",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/extension/pack/python/route/__init__.py",
      "src/hscaffold/extension/pack/python/route/route.py",
      "src/hscaffold/extension/pack/python/code/item/scanner.py",
      "tests/extension/pack/python/code/item/test_scanner.py",
      "tests/extension/pack/python/test_other_operations.py"
    ],
    "brief": "Build `PythonRouteScanner` in `extension/pack/python/route/`. It finds the Python routes that serve a page (FastAPI and Starlette HTML responses and templates, Flask `render_template`). Wire it into `PythonCodeItemScanner` so that `PythonPack.scan(path, source)` returns the screens as SCREEN items beside their ROUTE items, with file and line, as I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md: `scan(path, source)`, a file it cannot parse reported as a gap) and UC-F10-06 step 3 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) state. The repository layout (docs/specs/03-technical/repository-layout.md) places the readers of a language in its pack.\n\n- Parse with `ast`, like the existing scanner.\n- Do not change `src/hscaffold/extension/pack/python/python.py` or `pack.py`: ticket T5.29 holds them, and the wiring goes through the scanner only.\n- The pack imports only the engine's interfaces, never another pack or adapter.\n- Every class subclasses `CodeItemScanner`, since they share `items_of`.\n- Constants are `ClassVar`s.\n- Follow AGENT.md: docstrings, logging (DEBUG for decisions, never an f-string), no module-level code.\n- Make the tests of K03 pass, and keep the existing tests of `tests/extension/pack/python/` passing. Report in `blocked_by` any existing test that expects the old `KINDS` of `PythonCodeItemScanner`, rather than changing it.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.pack.python.route.route\n- class PythonRouteScanner(CodeItemScanner). The base is hscaffold.extension.pack.scanner.CodeItemScanner; CodeItem is hscaffold.model.extension.pack.code.item.item.CodeItem; CodeItemKind is hscaffold.model.extension.pack.enums.CodeItemKind.\n  KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (CodeItemKind.ROUTE, CodeItemKind.SCREEN)\n  EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".py\",)\n  PAGE_CALLS: ClassVar[Tuple[str, ...]] = (\"TemplateResponse\", \"HTMLResponse\", \"render_template\")\n  PAGE_DECORATORS: ClassVar[Tuple[str, ...]] = (\"get\", \"route\")\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def items_of(self, path: str, source: str) -> List[CodeItem]\n- Behaviour:\n  - A screen route is a function or async function decorated by <name>.get(\"/path\") or <name>.route(\"/path\"). For route, methods= is absent or holds \"GET\". The path may be the first argument or path=. Its decorator also has response_class=HTMLResponse, or its body calls one of PAGE_CALLS, as a name or as an attribute.\n  - Each screen route gives CodeItem(kind=CodeItemKind.ROUTE, name=\"GET <path>\", file=path, line=<decorator line>, last_line=<function end line>) and CodeItem(kind=CodeItemKind.SCREEN, name=<function name>, with the same file, line and last_line).\n  - Nothing else is returned: API routes, jobs and classes give no item.\n  - A path whose suffix is not in EXTENSIONS gives [].\n  - A source that does not parse gives one CodeItem(kind=CodeItemKind.GAP, name=<the reason>, file=path, line=1), and the scanner never raises.\n  - Items are sorted by (line, kind value, name).\n\nModule hscaffold.extension.pack.python.code.item.scanner\n- PythonCodeItemScanner.KINDS gains CodeItemKind.SCREEN.\n- items_of(path, source) also returns the items of PythonRouteScanner for the same file, merged with its own. An identical CodeItem is kept once, a GAP at most once, and the order is (line, kind value, name). Its other items do not change.\n- So PythonPack().scan(path, source) returns the SCREEN items, and PythonPack().scanned_kinds() lists CodeItemKind.SCREEN.",
    "done_when": "`uv run pytest tests/extension/pack/python -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/extension/pack/python` and `uv run mypy src/hscaffold/extension/pack/python` print no error.",
    "interface": "Module hscaffold.extension.pack.python.route.route\n- class PythonRouteScanner(CodeItemScanner). The base is hscaffold.extension.pack.scanner.CodeItemScanner; CodeItem is hscaffold.model.extension.pack.code.item.item.CodeItem; CodeItemKind is hscaffold.model.extension.pack.enums.CodeItemKind.\n  KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (CodeItemKind.ROUTE, CodeItemKind.SCREEN)\n  EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".py\",)\n  PAGE_CALLS: ClassVar[Tuple[str, ...]] = (\"TemplateResponse\", \"HTMLResponse\", \"render_template\")\n  PAGE_DECORATORS: ClassVar[Tuple[str, ...]] = (\"get\", \"route\")\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def items_of(self, path: str, source: str) -> List[CodeItem]\n- Behaviour:\n  - A screen route is a function or async function decorated by <name>.get(\"/path\") or <name>.route(\"/path\"). For route, methods= is absent or holds \"GET\". The path may be the first argument or path=. Its decorator also has response_class=HTMLResponse, or its body calls one of PAGE_CALLS, as a name or as an attribute.\n  - Each screen route gives CodeItem(kind=CodeItemKind.ROUTE, name=\"GET <path>\", file=path, line=<decorator line>, last_line=<function end line>) and CodeItem(kind=CodeItemKind.SCREEN, name=<function name>, with the same file, line and last_line).\n  - Nothing else is returned: API routes, jobs and classes give no item.\n  - A path whose suffix is not in EXTENSIONS gives [].\n  - A source that does not parse gives one CodeItem(kind=CodeItemKind.GAP, name=<the reason>, file=path, line=1), and the scanner never raises.\n  - Items are sorted by (line, kind value, name).\n\nModule hscaffold.extension.pack.python.code.item.scanner\n- PythonCodeItemScanner.KINDS gains CodeItemKind.SCREEN.\n- items_of(path, source) also returns the items of PythonRouteScanner for the same file, merged with its own. An identical CodeItem is kept once, a GAP at most once, and the order is (line, kind value, name). Its other items do not change.\n- So PythonPack().scan(path, source) returns the SCREEN items, and PythonPack().scanned_kinds() lists CodeItemKind.SCREEN.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "The TypeScript route scanner, wired into the TypeScript pack",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/extension/pack/typescript/route/__init__.py",
      "src/hscaffold/extension/pack/typescript/route/route.py",
      "src/hscaffold/extension/pack/typescript/code/scanner.py"
    ],
    "brief": "Build `TypeScriptRouteScanner` in `extension/pack/typescript/route/`. It finds the file-system routes of `pages/` folders (Next.js pages router, Nuxt) and of the Next.js `app/` router from the file's path, and gives a ROUTE and a SCREEN item for each. Wire it into `TypeScriptCodeItemScanner.items_of`, so that `TypeScriptPack.scan(path, source)` returns them beside the router-file routes it finds already. This follows I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) and UC-F10-06 step 3 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md). The readers of a language sit in its pack (docs/specs/03-technical/repository-layout.md).\n\n- Paths are POSIX.\n- The scanner never reads the source and never raises.\n- Do not change `typescript.py`: the wiring goes through the scanner.\n- The pack imports only the engine's interfaces.\n- Constants are `ClassVar`s.\n- Follow AGENT.md: docstrings, lazy logging, no module-level code.\n- Make the tests of K04 pass and keep the existing tests of `tests/extension/pack/typescript/` passing. Report any existing test that conflicts in `blocked_by`.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.pack.typescript.route.route\n- class TypeScriptRouteScanner(CodeItemScanner). The base is hscaffold.extension.pack.scanner.CodeItemScanner; CodeItem is hscaffold.model.extension.pack.code.item.item.CodeItem; CodeItemKind is hscaffold.model.extension.pack.enums.CodeItemKind.\n  KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (CodeItemKind.ROUTE, CodeItemKind.SCREEN)\n  EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".tsx\", \".jsx\", \".ts\", \".js\", \".vue\")\n  PAGES_FOLDER: ClassVar[str] = \"pages\"\n  APP_FOLDER: ClassVar[str] = \"app\"\n  PAGE_FILE: ClassVar[str] = \"page\"\n  INDEX_FILE: ClassVar[str] = \"index\"\n  SKIPPED: ClassVar[Tuple[str, ...]] = (\"_app\", \"_document\", \"_error\", \"api\")\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def items_of(self, path: str, source: str) -> List[CodeItem]\n- Behaviour (from the POSIX path only, the source never parsed, never raises):\n  - A file below a \"pages\" folder segment, with a suffix of EXTENSIONS, gives a route when neither its stem nor a folder after \"pages\" is in SKIPPED or starts with \"_\". The route is \"/\" joined with the segments after \"pages\", the suffix removed and a last \"index\" dropped: \"pages/index.vue\" gives \"/\", \"src/pages/users/[id].tsx\" gives \"/users/[id]\", \"pages/users/index.tsx\" gives \"/users\".\n  - A file named page.<ext> below an \"app\" folder segment gives \"/\" joined with the segments between \"app\" and the file, route groups \"(name)\" left out: \"app/page.tsx\" gives \"/\", \"app/(shop)/cart/page.tsx\" gives \"/cart\".\n  - Each route gives two items, in this order: CodeItem(kind=CodeItemKind.ROUTE, name=<route>, file=path, line=1) and CodeItem(kind=CodeItemKind.SCREEN, name=<route>, file=path, line=1).\n  - Any other file gives [].\n\nModule hscaffold.extension.pack.typescript.code.scanner\n- TypeScriptCodeItemScanner.items_of(path, source) also returns the items of TypeScriptRouteScanner for the same file, merged with its own without duplicates (an identical CodeItem kept once), sorted by (line, kind value, name).\n- The items it returned before are unchanged.\n- So TypeScriptPack().scan(path, source) returns them.",
    "done_when": "`uv run pytest tests/extension/pack/typescript -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/extension/pack/typescript` and `uv run mypy src/hscaffold/extension/pack/typescript` print no error.",
    "interface": "Module hscaffold.extension.pack.typescript.route.route\n- class TypeScriptRouteScanner(CodeItemScanner). The base is hscaffold.extension.pack.scanner.CodeItemScanner; CodeItem is hscaffold.model.extension.pack.code.item.item.CodeItem; CodeItemKind is hscaffold.model.extension.pack.enums.CodeItemKind.\n  KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (CodeItemKind.ROUTE, CodeItemKind.SCREEN)\n  EXTENSIONS: ClassVar[Tuple[str, ...]] = (\".tsx\", \".jsx\", \".ts\", \".js\", \".vue\")\n  PAGES_FOLDER: ClassVar[str] = \"pages\"\n  APP_FOLDER: ClassVar[str] = \"app\"\n  PAGE_FILE: ClassVar[str] = \"page\"\n  INDEX_FILE: ClassVar[str] = \"index\"\n  SKIPPED: ClassVar[Tuple[str, ...]] = (\"_app\", \"_document\", \"_error\", \"api\")\n  def __init__(self, logger: Optional[Logger] = None) -> None\n  def items_of(self, path: str, source: str) -> List[CodeItem]\n- Behaviour (from the POSIX path only, the source never parsed, never raises):\n  - A file below a \"pages\" folder segment, with a suffix of EXTENSIONS, gives a route when neither its stem nor a folder after \"pages\" is in SKIPPED or starts with \"_\". The route is \"/\" joined with the segments after \"pages\", the suffix removed and a last \"index\" dropped: \"pages/index.vue\" gives \"/\", \"src/pages/users/[id].tsx\" gives \"/users/[id]\", \"pages/users/index.tsx\" gives \"/users\".\n  - A file named page.<ext> below an \"app\" folder segment gives \"/\" joined with the segments between \"app\" and the file, route groups \"(name)\" left out: \"app/page.tsx\" gives \"/\", \"app/(shop)/cart/page.tsx\" gives \"/cart\".\n  - Each route gives two items, in this order: CodeItem(kind=CodeItemKind.ROUTE, name=<route>, file=path, line=1) and CodeItem(kind=CodeItemKind.SCREEN, name=<route>, file=path, line=1).\n  - Any other file gives [].\n\nModule hscaffold.extension.pack.typescript.code.scanner\n- TypeScriptCodeItemScanner.items_of(path, source) also returns the items of TypeScriptRouteScanner for the same file, merged with its own without duplicates (an identical CodeItem kept once), sorted by (line, kind value, name).\n- The items it returned before are unchanged.\n- So TypeScriptPack().scan(path, source) returns them.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "Screen errors, test accounts and the route finder",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09",
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/adoption/screen/__init__.py",
      "src/hscaffold/module/adoption/screen/exception/__init__.py",
      "src/hscaffold/module/adoption/screen/exception/screen_errors.py",
      "src/hscaffold/module/adoption/screen/account/__init__.py",
      "src/hscaffold/module/adoption/screen/account/account.py",
      "src/hscaffold/module/adoption/screen/route/__init__.py",
      "src/hscaffold/module/adoption/screen/route/route.py"
    ],
    "brief": "Create the package `src/hscaffold/module/adoption/screen/` (repository layout, docs/specs/03-technical/repository-layout.md: the code of `adopt` sits in `module/adoption/`). Build three pieces.\n\n**The error family `SEScreenError`.** I-T12-01 (docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) gives the exit codes: a refusal 2, a failure 1.\n\n**`ScreenAccounts`.** It refuses an account not marked `kind: test`, or marked real, before anything starts, and names it (BR-F10-06, docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md; UC-F10-06 error flow 5d, docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md). It resolves an account's secret from the environment variable, then the OS keyring, by its credential-key, and never logs it (REQ-T08-03, docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md; security budget docs/specs/05-non-functional/security.md).\n\n**`ScreenRouteFinder`.** It turns the SCREEN and ROUTE items of `LanguagePack.scan` into `FoundScreen` entries with file and line (I-T02-01, docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md; UC-F10-06 step 3). It reads only, and prints paths with forward slashes (platforms budget, docs/specs/05-non-functional/platforms.md).\n\nRules for all three:\n- Exceptions follow the shape of `src/hscaffold/module/adoption/exception/adoption_errors.py`: family base first, the others sorted, re-exported in a sorted `__all__`.\n- Log at ERROR just before each raise. Use the `exception-and-log-messages` skill for every message.\n- Never pass a logger when creating a class.\n- No module-level code.\n- Make the tests of K05 pass and change no test.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.exception (re-exports, sorted __all__) of screen_errors.py:\n- class SEScreenError(SEAdoptionError), with SEAdoptionError from hscaffold.module.adoption.exception. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums). Built like SEAdoptionError, with a message and an action: SEScreenError(\"<message>\", \"<action>\").\n- class SEScreenAccountRefusedError(SEScreenError), EXIT_CODE = ExitCode.USAGE. An account is not marked kind: test, or is marked real. Its message names the account.\n- class SEScreenConfigMissingError(SEScreenError), EXIT_CODE = ExitCode.USAGE. gui.adopt, gui.adopt.start-command or gui.adopt.base-url is not given.\n- class SEScreenInventoryUnwritableError(SEScreenError), EXIT_CODE = ExitCode.FAILURE. The inventory file cannot be read or written.\n- class SEScreenStartError(SEScreenError), EXIT_CODE = ExitCode.FAILURE. The start command ended before the address answered.\n- class SEScreenStartTimeoutError(SEScreenError), EXIT_CODE = ExitCode.FAILURE. The address did not answer within gui.adopt.start-timeout-s.\n\nModule hscaffold.module.adoption.screen.account.account\n- class ScreenAccounts:\n  def __init__(self, accounts: Sequence[AccountConfig], environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None. AccountConfig is hscaffold.model.core.config.interface.adopt.account.config.AccountConfig. environment defaults to os.environ.\n  def check(self) -> None: raises SEScreenAccountRefusedError for the first account, in the order given, whose is_test is False. The message names the account and its kind (\"none\" when absent), never a credential.\n  def secret(self, account: AccountConfig) -> Optional[str]: the value of the environment variable named account.credential_key, when it is set and non-empty. Else the keyring entry keyring.get_password(CredentialStore.SERVICE, account.credential_key), with CredentialStore from hscaffold.core.credential.store. Else None. A keyring error gives None, with a WARNING that names the account and type(error).__name__ only. The secret appears nowhere but in the return value: no log, no message.\n\nModule hscaffold.module.adoption.screen.route.route\n- class ScreenRouteFinder:\n  SKIPPED_FOLDERS: ClassVar[Tuple[str, ...]] = (\".git\", \"node_modules\", \".venv\", \"__pycache__\", \"dist\", \"build\")\n  def __init__(self, root: Path, packs: Sequence[Tuple[str, LanguagePack]], skipped: Sequence[str] = (), logger: Optional[Logger] = None) -> None\n    - packs: pairs of (pack id, pack), with LanguagePack from hscaffold.extension.pack.pack.\n    - skipped: more relative POSIX folders to leave out, such as specs.retro.folder.\n  def has_scanner(self) -> bool: True when the scanned_kinds() of one of the packs holds CodeItemKind.SCREEN.\n  def find(self, interface: InterfaceConfig) -> List[FoundScreen]:\n    - InterfaceConfig is hscaffold.model.core.config.interface.config.InterfaceConfig; FoundScreen is hscaffold.model.module.adoption.screen.found.found.FoundScreen.\n    - Walks every file below root in sorted order, leaving out hidden folders, SKIPPED_FOLDERS and skipped. Each file is read as UTF-8; an unreadable file is skipped with a WARNING.\n    - Calls pack.scan(<relative POSIX path>, source) of every pack whose scanned_kinds() holds CodeItemKind.SCREEN.\n    - Pairs each SCREEN item with the ROUTE item of the same file and line. The route is the last space-separated word of the ROUTE item's name (\"GET /a\" gives \"/a\").\n    - Leaves out a SCREEN item with no ROUTE item beside it, a route that does not start with \"/\", GAP items and other kinds.\n    - Each pair gives FoundScreen(interface=interface.name, kind=interface.kind, route=<route>, origin=ScreenOrigin.ROUTE, file=<relative POSIX path>, line=<line>, pack=<pack id>).\n    - Keeps one screen per route, the first by (file, line), and sorts them by route.\n    - Reads only and writes nothing.",
    "done_when": "`uv run pytest tests/module/adoption/screen/exception tests/module/adoption/screen/account tests/module/adoption/screen/route -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/adoption/screen` and `uv run mypy src/hscaffold/module/adoption/screen` print no error.",
    "interface": "Module hscaffold.module.adoption.screen.exception (re-exports, sorted __all__) of screen_errors.py:\n- class SEScreenError(SEAdoptionError), with SEAdoptionError from hscaffold.module.adoption.exception. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums). Built like SEAdoptionError, with a message and an action: SEScreenError(\"<message>\", \"<action>\").\n- class SEScreenAccountRefusedError(SEScreenError), EXIT_CODE = ExitCode.USAGE. An account is not marked kind: test, or is marked real. Its message names the account.\n- class SEScreenConfigMissingError(SEScreenError), EXIT_CODE = ExitCode.USAGE. gui.adopt, gui.adopt.start-command or gui.adopt.base-url is not given.\n- class SEScreenInventoryUnwritableError(SEScreenError), EXIT_CODE = ExitCode.FAILURE. The inventory file cannot be read or written.\n- class SEScreenStartError(SEScreenError), EXIT_CODE = ExitCode.FAILURE. The start command ended before the address answered.\n- class SEScreenStartTimeoutError(SEScreenError), EXIT_CODE = ExitCode.FAILURE. The address did not answer within gui.adopt.start-timeout-s.\n\nModule hscaffold.module.adoption.screen.account.account\n- class ScreenAccounts:\n  def __init__(self, accounts: Sequence[AccountConfig], environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None. AccountConfig is hscaffold.model.core.config.interface.adopt.account.config.AccountConfig. environment defaults to os.environ.\n  def check(self) -> None: raises SEScreenAccountRefusedError for the first account, in the order given, whose is_test is False. The message names the account and its kind (\"none\" when absent), never a credential.\n  def secret(self, account: AccountConfig) -> Optional[str]: the value of the environment variable named account.credential_key, when it is set and non-empty. Else the keyring entry keyring.get_password(CredentialStore.SERVICE, account.credential_key), with CredentialStore from hscaffold.core.credential.store. Else None. A keyring error gives None, with a WARNING that names the account and type(error).__name__ only. The secret appears nowhere but in the return value: no log, no message.\n\nModule hscaffold.module.adoption.screen.route.route\n- class ScreenRouteFinder:\n  SKIPPED_FOLDERS: ClassVar[Tuple[str, ...]] = (\".git\", \"node_modules\", \".venv\", \"__pycache__\", \"dist\", \"build\")\n  def __init__(self, root: Path, packs: Sequence[Tuple[str, LanguagePack]], skipped: Sequence[str] = (), logger: Optional[Logger] = None) -> None\n    - packs: pairs of (pack id, pack), with LanguagePack from hscaffold.extension.pack.pack.\n    - skipped: more relative POSIX folders to leave out, such as specs.retro.folder.\n  def has_scanner(self) -> bool: True when the scanned_kinds() of one of the packs holds CodeItemKind.SCREEN.\n  def find(self, interface: InterfaceConfig) -> List[FoundScreen]:\n    - InterfaceConfig is hscaffold.model.core.config.interface.config.InterfaceConfig; FoundScreen is hscaffold.model.module.adoption.screen.found.found.FoundScreen.\n    - Walks every file below root in sorted order, leaving out hidden folders, SKIPPED_FOLDERS and skipped. Each file is read as UTF-8; an unreadable file is skipped with a WARNING.\n    - Calls pack.scan(<relative POSIX path>, source) of every pack whose scanned_kinds() holds CodeItemKind.SCREEN.\n    - Pairs each SCREEN item with the ROUTE item of the same file and line. The route is the last space-separated word of the ROUTE item's name (\"GET /a\" gives \"/a\").\n    - Leaves out a SCREEN item with no ROUTE item beside it, a route that does not start with \"/\", GAP items and other kinds.\n    - Each pair gives FoundScreen(interface=interface.name, kind=interface.kind, route=<route>, origin=ScreenOrigin.ROUTE, file=<relative POSIX path>, line=<line>, pack=<pack id>).\n    - Keeps one screen per route, the first by (file, line), and sorts them by route.\n    - Reads only and writes nothing.",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "Link follower, inventory file, coverage rows and view",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K10",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/adoption/screen/link/__init__.py",
      "src/hscaffold/module/adoption/screen/link/link.py",
      "src/hscaffold/module/adoption/screen/inventory/__init__.py",
      "src/hscaffold/module/adoption/screen/inventory/inventory.py",
      "src/hscaffold/module/adoption/screen/coverage/__init__.py",
      "src/hscaffold/module/adoption/screen/coverage/coverage.py",
      "src/hscaffold/module/adoption/screen/view/__init__.py",
      "src/hscaffold/module/adoption/screen/view/view.py",
      "src/hscaffold/module/adoption/screen/link/anchor/__init__.py",
      "src/hscaffold/module/adoption/screen/link/anchor/anchor.py"
    ],
    "brief": "Build four pieces of `module/adoption/screen/`, following UC-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md, steps 6 to 8, Files written):\n- `ScreenLinks`: follows the same-origin links of a page, with the standard library only (urllib, html.parser), and never sends a credential (step 6).\n- `ScreenInventoryFile`: writes the inventory under `specs.retro.folder`, the same bytes on every run (TICKET AC9, REQ-T01-03 docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md). Open files with `encoding=\"utf-8\"` and `newline=\"\\n\"`.\n- `ScreenCoverage`: writes the screen rows of the coverage file (E-F4-03, docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md) through `SpecCoverageFile` of T3.08, each named with \"(Proposed)\" (BR-F10-05, docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md).\n- `ScreenView`: prints the screens found, the ones found by following links listed apart, the ones not reached with their cause, the ones not captured, and failures with the command's last output and the action (REQ-T09-06, docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md). Use `TerminalConsole` the way `src/hscaffold/module/adoption/linter/view/view.py` and the other adoption views do, and print paths with forward slashes.\n\nFollow AGENT.md: logging levels, ERROR before each raise, messages, docstrings, no module-level code, data names in kebab-case (D38). Make the tests of K06 pass and change no test.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.link.link\n- class ScreenLinks:\n  def __init__(self, base_url: str, timeout_s: int, logger: Optional[Logger] = None) -> None\n  def links_of(self, route: str) -> List[str]:\n    - GETs base_url + route with urllib.request, with timeout timeout_s and no credential or Authorization header.\n    - Parses the HTML with html.parser and returns the paths of the <a href> links of the same scheme, host and port. Relative links are resolved against the page, query and fragment removed. Each path starts with \"/\", sorted and unique.\n    - A URL or HTTP error, or a Content-Type that is not text/html, gives [] with a WARNING.\n\nModule hscaffold.module.adoption.screen.inventory.inventory\n- class ScreenInventoryFile:\n  NAME: ClassVar[str] = \"screen-inventory.json\"\n  def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None. folder is specs.retro.folder, relative to root.\n  @property def path(self) -> Path: root / folder / NAME.\n  def read(self) -> Optional[ScreenInventory]:\n    - ScreenInventory is hscaffold.model.module.adoption.screen.inventory.inventory.ScreenInventory.\n    - Returns None when the file does not exist.\n    - Raises SEScreenInventoryUnwritableError (hscaffold.module.adoption.screen.exception) when the file cannot be read or parsed.\n  def write(self, inventory: ScreenInventory) -> bool:\n    - Writes inventory.ordered() as JSON: by alias, keys sorted, indent 2, UTF-8, \"\\n\" line ends and a final newline. Creates the folder when needed.\n    - Returns False, and does not touch the file, when its content is already the same.\n    - Raises SEScreenInventoryUnwritableError on an OSError.\n\nModule hscaffold.module.adoption.screen.coverage.coverage\n- class ScreenCoverage:\n  PROPOSED: ClassVar[str] = \" (Proposed)\"\n  def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None\n  def items(self, inventory: ScreenInventory, interfaces: Sequence[InterfaceConfig]) -> Dict[str, List[SpecInventoryItem]]:\n    - SpecInventoryItem is hscaffold.model.module.spec.inventory.item.item.SpecInventoryItem; InterfaceConfig is hscaffold.model.core.config.interface.config.InterfaceConfig.\n    - Groups by owner: the interface's screens_owner, else its name.\n    - Gives one SpecInventoryItem(kind=CodeItemKind.SCREEN, name=<route> + PROPOSED, file=<file>, line=<line>, owner=<owner>, pack=<pack>) per screen of origin ROUTE, sorted by (file, line, name).\n    - Screens of origin LINK have no file and give no item.\n  def write(self, inventory: ScreenInventory, interfaces: Sequence[InterfaceConfig]) -> int: for each owner, calls SpecCoverageFile(root, folder, owner).write(items, [CodeItemKind.SCREEN]) (hscaffold.module.spec.coverage.file.file.SpecCoverageFile), and returns the sum of the counts it returns.\n\nModule hscaffold.module.adoption.screen.view.view\n- class ScreenView:\n  NO_INTERFACE: ClassVar[str] = \"No graphical interface: no screen to find, nothing written.\"\n  def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None. TerminalConsole is hscaffold.core.terminal.output.console.console.TerminalConsole.\n  def no_interface(self) -> None: prints NO_INTERFACE.\n  def display(self, inventory: ScreenInventory) -> None: prints, in this order:\n    - the screens found from the routes: route, file:line with forward slashes, states reached, and \"(Proposed)\";\n    - under a heading of their own, the screens found by following links;\n    - each miss as \"not reached\", with its route, state, account and cause;\n    - each interface not captured.\n  def failure(self, error: SEScreenError, output: Sequence[str]) -> None: prints the error's message and its action, then the last lines of the application's output when given.",
    "done_when": "`uv run pytest tests/module/adoption/screen/link tests/module/adoption/screen/inventory tests/module/adoption/screen/coverage tests/module/adoption/screen/view -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/adoption/screen` and `uv run mypy src/hscaffold/module/adoption/screen` print no error.",
    "interface": "Module hscaffold.module.adoption.screen.link.link\n- class ScreenLinks:\n  def __init__(self, base_url: str, timeout_s: int, logger: Optional[Logger] = None) -> None\n  def links_of(self, route: str) -> List[str]:\n    - GETs base_url + route with urllib.request, with timeout timeout_s and no credential or Authorization header.\n    - Parses the HTML with html.parser and returns the paths of the <a href> links of the same scheme, host and port. Relative links are resolved against the page, query and fragment removed. Each path starts with \"/\", sorted and unique.\n    - A URL or HTTP error, or a Content-Type that is not text/html, gives [] with a WARNING.\n\nModule hscaffold.module.adoption.screen.inventory.inventory\n- class ScreenInventoryFile:\n  NAME: ClassVar[str] = \"screen-inventory.json\"\n  def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None. folder is specs.retro.folder, relative to root.\n  @property def path(self) -> Path: root / folder / NAME.\n  def read(self) -> Optional[ScreenInventory]:\n    - ScreenInventory is hscaffold.model.module.adoption.screen.inventory.inventory.ScreenInventory.\n    - Returns None when the file does not exist.\n    - Raises SEScreenInventoryUnwritableError (hscaffold.module.adoption.screen.exception) when the file cannot be read or parsed.\n  def write(self, inventory: ScreenInventory) -> bool:\n    - Writes inventory.ordered() as JSON: by alias, keys sorted, indent 2, UTF-8, \"\\n\" line ends and a final newline. Creates the folder when needed.\n    - Returns False, and does not touch the file, when its content is already the same.\n    - Raises SEScreenInventoryUnwritableError on an OSError.\n\nModule hscaffold.module.adoption.screen.coverage.coverage\n- class ScreenCoverage:\n  PROPOSED: ClassVar[str] = \" (Proposed)\"\n  def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None\n  def items(self, inventory: ScreenInventory, interfaces: Sequence[InterfaceConfig]) -> Dict[str, List[SpecInventoryItem]]:\n    - SpecInventoryItem is hscaffold.model.module.spec.inventory.item.item.SpecInventoryItem; InterfaceConfig is hscaffold.model.core.config.interface.config.InterfaceConfig.\n    - Groups by owner: the interface's screens_owner, else its name.\n    - Gives one SpecInventoryItem(kind=CodeItemKind.SCREEN, name=<route> + PROPOSED, file=<file>, line=<line>, owner=<owner>, pack=<pack>) per screen of origin ROUTE, sorted by (file, line, name).\n    - Screens of origin LINK have no file and give no item.\n  def write(self, inventory: ScreenInventory, interfaces: Sequence[InterfaceConfig]) -> int: for each owner, calls SpecCoverageFile(root, folder, owner).write(items, [CodeItemKind.SCREEN]) (hscaffold.module.spec.coverage.file.file.SpecCoverageFile), and returns the sum of the counts it returns.\n\nModule hscaffold.module.adoption.screen.view.view\n- class ScreenView:\n  NO_INTERFACE: ClassVar[str] = \"No graphical interface: no screen to find, nothing written.\"\n  def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None. TerminalConsole is hscaffold.core.terminal.output.console.console.TerminalConsole.\n  def no_interface(self) -> None: prints NO_INTERFACE.\n  def display(self, inventory: ScreenInventory) -> None: prints, in this order:\n    - the screens found from the routes: route, file:line with forward slashes, states reached, and \"(Proposed)\";\n    - under a heading of their own, the screens found by following links;\n    - each miss as \"not reached\", with its route, state, account and cause;\n    - each interface not captured.\n  def failure(self, error: SEScreenError, output: Sequence[str]) -> None: prints the error's message and its action, then the last lines of the application's output when given.",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "The running application and its factory",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/adoption/screen/application/__init__.py",
      "src/hscaffold/module/adoption/screen/application/application.py",
      "src/hscaffold/module/adoption/screen/application/factory/__init__.py",
      "src/hscaffold/module/adoption/screen/application/factory/factory.py"
    ],
    "brief": "Build `RunningApplication`, the one `AsyncRunnable` per run that starts the process (process-runnable and runnable-factory rules of AGENT.md, D36), and its `RunningApplicationFactory`. What it does:\n- starts `gui.adopt.start-command` through the system's shell, in the project's folder;\n- waits until `gui.adopt.base-url` answers, within `gui.adopt.start-timeout-s`;\n- keeps the last lines of the command's output;\n- stops the process and all its children on every exit path, on Windows, macOS and Linux.\n\nThis follows:\n- REQ-T12-07 criteria 1, 2, 7 and 8 (docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md);\n- UC-F10-06 error flows 4a and 7a and the Non-functional notes (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md);\n- the platforms budget (docs/specs/05-non-functional/platforms.md);\n- the error rule of REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md).\n\nRules:\n- Use only the standard library: asyncio, subprocess flags, os.killpg and signal on POSIX, taskkill on Windows, urllib in a thread for the probe.\n- Branch on the system once, in private helpers.\n- `close` never raises.\n- Log the command, never an environment value.\n- Follow AGENT.md: lifecycle, async after sync in each banner section, logging, docstrings, no module-level code.\n- Make the tests of K07 pass and change no test.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.application.application\n- class RunningApplication(AsyncRunnable), with AsyncRunnable from hscaffold.core.runnable.asynchronous:\n  OUTPUT_LINES: ClassVar[int] = 20\n  POLL_INTERVAL_MS: ClassVar[int] = 250\n  STOP_TIMEOUT_S: ClassVar[int] = 10\n  def __init__(self, command: str, base_url: str, folder: Path, start_timeout_s: int, logger: Optional[Logger] = None) -> None\n  Attributes, read after the run:\n    - output (List[str]): the last OUTPUT_LINES lines the command printed, stdout and stderr merged;\n    - answered (bool);\n    - killed (bool): True when close had to kill it after STOP_TIMEOUT_S;\n    - pid (Optional[int]).\n  async def initialize(self) -> None:\n    - Starts command through the system shell (asyncio.create_subprocess_shell) with folder as working folder.\n    - Gives it its own process group: start_new_session=True on POSIX, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP on Windows.\n    - Closes its stdin and reads its output into output.\n    - Polls base_url with an HTTP GET every POLL_INTERVAL_MS until it answers. Any HTTP status counts as an answer, and the GET runs in a thread.\n    - Raises SEScreenStartError when the process ends first, and SEScreenStartTimeoutError after start_timeout_s, both from hscaffold.module.adoption.screen.exception. Both name the command, say what to do, and stop the process tree before they are raised.\n  async def run(self) -> None: waits until the application's process ends.\n  async def close(self) -> None:\n    - Stops the process and every child of it: on POSIX, os.killpg with SIGTERM, then SIGKILL after STOP_TIMEOUT_S; on Windows, taskkill /T /F /PID <pid>.\n    - Sets killed when it had to force it.\n    - Never raises, and is safe after a failed or partial initialize and when called twice.\n    - Writes nothing in folder.\n\nModule hscaffold.module.adoption.screen.application.factory.factory\n- class RunningApplicationFactory(RunnableFactory[RunningApplication]), with RunnableFactory from hscaffold.core.runnable.factory.factory:\n  def __init__(self, command: str, base_url: str, folder: Path, start_timeout_s: int, logger: Optional[Logger] = None) -> None\n  def create(self) -> RunningApplication: a new application with these settings, not started.\n\nErrors used, from hscaffold.module.adoption.screen.exception: SEScreenError(SEAdoptionError) with EXIT_CODE ExitCode.FAILURE; SEScreenStartError(SEScreenError) and SEScreenStartTimeoutError(SEScreenError), both with EXIT_CODE ExitCode.FAILURE, each built with a message and an action.",
    "done_when": "`uv run pytest tests/module/adoption/screen/application -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/adoption/screen/application` and `uv run mypy src/hscaffold/module/adoption/screen/application` print no error.",
    "interface": "Module hscaffold.module.adoption.screen.application.application\n- class RunningApplication(AsyncRunnable), with AsyncRunnable from hscaffold.core.runnable.asynchronous:\n  OUTPUT_LINES: ClassVar[int] = 20\n  POLL_INTERVAL_MS: ClassVar[int] = 250\n  STOP_TIMEOUT_S: ClassVar[int] = 10\n  def __init__(self, command: str, base_url: str, folder: Path, start_timeout_s: int, logger: Optional[Logger] = None) -> None\n  Attributes, read after the run:\n    - output (List[str]): the last OUTPUT_LINES lines the command printed, stdout and stderr merged;\n    - answered (bool);\n    - killed (bool): True when close had to kill it after STOP_TIMEOUT_S;\n    - pid (Optional[int]).\n  async def initialize(self) -> None:\n    - Starts command through the system shell (asyncio.create_subprocess_shell) with folder as working folder.\n    - Gives it its own process group: start_new_session=True on POSIX, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP on Windows.\n    - Closes its stdin and reads its output into output.\n    - Polls base_url with an HTTP GET every POLL_INTERVAL_MS until it answers. Any HTTP status counts as an answer, and the GET runs in a thread.\n    - Raises SEScreenStartError when the process ends first, and SEScreenStartTimeoutError after start_timeout_s, both from hscaffold.module.adoption.screen.exception. Both name the command, say what to do, and stop the process tree before they are raised.\n  async def run(self) -> None: waits until the application's process ends.\n  async def close(self) -> None:\n    - Stops the process and every child of it: on POSIX, os.killpg with SIGTERM, then SIGKILL after STOP_TIMEOUT_S; on Windows, taskkill /T /F /PID <pid>.\n    - Sets killed when it had to force it.\n    - Never raises, and is safe after a failed or partial initialize and when called twice.\n    - Writes nothing in folder.\n\nModule hscaffold.module.adoption.screen.application.factory.factory\n- class RunningApplicationFactory(RunnableFactory[RunningApplication]), with RunnableFactory from hscaffold.core.runnable.factory.factory:\n  def __init__(self, command: str, base_url: str, folder: Path, start_timeout_s: int, logger: Optional[Logger] = None) -> None\n  def create(self) -> RunningApplication: a new application with these settings, not started.\n\nErrors used, from hscaffold.module.adoption.screen.exception: SEScreenError(SEAdoptionError) with EXIT_CODE ExitCode.FAILURE; SEScreenStartError(SEScreenError) and SEScreenStartTimeoutError(SEScreenError), both with EXIT_CODE ExitCode.FAILURE, each built with a message and an action.",
    "wave": 4
  },
  {
    "id": "K16",
    "title": "The drive through the capture interface and the screen step of adopt",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K09",
      "K10",
      "K11",
      "K13",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/adoption/screen/drive/__init__.py",
      "src/hscaffold/module/adoption/screen/drive/drive.py",
      "src/hscaffold/module/adoption/screen/step/__init__.py",
      "src/hscaffold/module/adoption/screen/step/step.py"
    ],
    "brief": "Build `ScreenDrive` and `ScreenStep`.\n\n**`ScreenDrive`** drives the running application to each route and state through the capture interface of P3 (I-T12-01, docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md: `Capture`, `CaptureRequest` with origin application, `SECapture*` errors; a failing step lists its state as not reached and the run goes on). It does not build or change the capture.\n\n**`ScreenStep`** is the step of `hscaffold adopt` for the stage `SCREEN`. `AdoptStepRegistry` finds it at `hscaffold.module.adoption.screen.step.step`, with no change to the registry or the flow. It runs UC-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) in the order of the interface, within FL-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md), and keeps these rules:\n- BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md): no interface means nothing written and exit 0;\n- BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md): everything Proposed, nothing invented;\n- BR-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md): only test accounts, the secret never shown;\n- REQ-T12-07 (docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md) and D28 (docs/specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md).\n\nHow to build it:\n- Read `harness.yaml` with the engine's existing reader of the configuration file, the class that owns `harness.yaml` in `hscaffold.core.config` (search `HarnessConfigFile`).\n- Get the language packs from the registry the way `src/hscaffold/module/adoption/linter/step/step.py` does (`PluginRoll`, `RegistryKind.LANGUAGE_PACK`), keeping the ids of the languages of `state.scan` when there is a scan.\n- Make the temporary capture folder with `tempfile` outside `state.root`, and remove it in a `finally`.\n- Close the application in a `finally`.\n- Call `ScreenLinks` with `asyncio.to_thread`.\n- Write the inventory and the coverage rows only after a run whose application started.\n- Catch each `SEScreenError` and `SECaptureUnavailableError`, log it at ERROR, print it with `ScreenView.failure`, and set `exit_code` from its `EXIT_CODE`.\n- Follow AGENT.md: the step only builds the classes of this package through their constructors and factories, never passes a logger, keeps async methods after sync ones, and logs at INFO what it did.\n- Make the tests of K08 pass and change no test.\n- Then run `uv run pytest tests/module/adoption -n 2`. If an existing test of the adoption flow breaks because a new step now runs, report it in `blocked_by` with its file, rather than changing it.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.adoption.screen.drive.drive\n- class ScreenDrive:\n  def __init__(self, gui: GuiConfig, interface: InterfaceConfig, base_url: str, output: Path, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, logger: Optional[Logger] = None) -> None\n    - GuiConfig: hscaffold.model.core.config.interface.gui.config; InterfaceConfig: hscaffold.model.core.config.interface.config; CaptureRequest: hscaffold.model.module.spec.capture.request.request; Capture: hscaffold.module.spec.capture.capture.\n    - capture builds the capture of I-T12-01 for a list of requests. A Capture subclass itself fits, since Capture(requests) is its constructor. When None, it is BrowserCaptureFactory(requests).create(), from hscaffold.module.spec.capture.browser.factory.factory.\n    - output is a folder the caller owns, for the images; never the application's folder.\n  def requests(self, screens: Sequence[FoundScreen]) -> List[CaptureRequest]: one request per screen and per state of gui.states, screens first then states, with:\n    - interface=interface.name, kind=interface.kind;\n    - engine=interface.engine, or InterfaceEngine.BROWSER when None;\n    - origin=CaptureOrigin.APPLICATION (hscaffold.model.module.spec.capture.enums);\n    - target=base_url + route, screen=route, state=<state>;\n    - device=interface.devices[0], theme=interface.themes[0];\n    - locale, timezone, clock and timeout_s from gui.capture, or CaptureConfig() defaults when it is None;\n    - output=str(output / f\"{index}.png\"), with index counting from 0.\n  async def drive(self, screens: Sequence[FoundScreen], account: Optional[str]) -> Tuple[List[FoundScreen], List[ScreenMiss]]:\n    - Builds the capture over requests(screens), runs await capture.execute(), and reads capture.outcomes in request order.\n    - A CaptureResult adds its state, and the account, to its screen with FoundScreen.with_state.\n    - SECaptureUnsupportedInterfaceError gives ScreenMiss(interface, route, state, account, cause=\"not captured: \" + <message>).\n    - Any other SECaptureError gives ScreenMiss(interface, route, state, account, cause=<the error's class name>: <message>).\n    - SECaptureUnavailableError (hscaffold.module.spec.capture.exception) is raised.\n    - Returns the screens in the order given, and the misses.\n\nModule hscaffold.module.adoption.screen.step.step\n- class ScreenStep(AdoptStep), with AdoptStep from hscaffold.module.adoption.step.step:\n  STAGE: ClassVar[AdoptStage] = AdoptStage.SCREEN\n  def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n  inventory (Optional[ScreenInventory]): None until a run builds one. exit_code (ExitCode): from AdoptStep.\n  async def perform(self) -> None, in this order:\n    1. Reads <state.root>/harness.yaml with the engine's reader of harness.yaml. No file, gui None, or gui.is_declared False: ScreenView.no_interface(), exit_code SUCCESS, nothing written (BR-F10-01).\n    2. gui.adopt None, or no start_command or base_url: SEScreenConfigMissingError.\n    3. ScreenAccounts(gui.adopt.accounts, environment).check(): SEScreenAccountRefusedError, before anything starts.\n    4. Scans each interface whose kind is web or mobile with ScreenRouteFinder over the registry's language packs, leaving out specs.retro.folder. Any other kind is added to not_captured.\n    5. Starts the application with RunningApplicationFactory(start_command, base_url, state.root, start_timeout_s).create() and await initialize(). SEScreenStartError or SEScreenStartTimeoutError: ScreenView.failure(error, application.output), exit_code FAILURE, no inventory written.\n    6. Follows links from \"/\" and each route screen with ScreenLinks, run in a thread. Adds new paths as FoundScreen origin LINK, sorted, while the total stays below gui.adopt.max_screens.\n    7. Drives the screens in a temporary folder outside state.root, which it removes, with ScreenDrive. It drives once with account None when there is no account. Otherwise it drives once per account whose ScreenAccounts.secret() is not None, and an account with no secret gives one ScreenMiss per screen, with account=<name> and cause \"sign-in failed: no credential found for the account\".\n    8. In a finally, closes the application. A forced kill logs a WARNING and the view says so.\n    9. Writes ScreenInventory(...).ordered() with ScreenInventoryFile(state.root, specs.retro.folder).write, and the coverage rows with ScreenCoverage.write.\n    10. Prints the inventory with ScreenView.display.\n    Every SEScreenError, and SECaptureUnavailableError, is caught: logged at ERROR, printed with ScreenView.failure, exit_code = error.EXIT_CODE. No secret is ever printed, logged or written.\n\nNames used by the tests and pinned elsewhere in this plan: FoundScreen, ScreenMiss and ScreenInventory (with ordered, from_routes, from_links) of hscaffold.model.module.adoption.screen; AdoptStage.SCREEN; AccountConfig of hscaffold.model.core.config.interface.adopt.account.config; AdoptConfig of hscaffold.model.core.config.interface.adopt.config and GuiConfig.adopt; ScreenView.NO_INTERFACE of hscaffold.module.adoption.screen.view.view; ScreenInventoryFile.NAME = \"screen-inventory.json\" of hscaffold.module.adoption.screen.inventory.inventory; SEScreenAccountRefusedError and SEScreenConfigMissingError (EXIT_CODE USAGE), and SEScreenStartTimeoutError (FAILURE), of hscaffold.module.adoption.screen.exception.",
    "done_when": "`uv run pytest tests/module/adoption/screen -n 2`, `uv run pytest tests/module/adoption -n 2` and `uv run pytest tests/convention -n 2` pass. `uv run ruff check src/hscaffold/module/adoption/screen` and `uv run mypy src/hscaffold/module/adoption/screen` print no error.",
    "interface": "Module hscaffold.module.adoption.screen.drive.drive\n- class ScreenDrive:\n  def __init__(self, gui: GuiConfig, interface: InterfaceConfig, base_url: str, output: Path, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, logger: Optional[Logger] = None) -> None\n    - GuiConfig: hscaffold.model.core.config.interface.gui.config; InterfaceConfig: hscaffold.model.core.config.interface.config; CaptureRequest: hscaffold.model.module.spec.capture.request.request; Capture: hscaffold.module.spec.capture.capture.\n    - capture builds the capture of I-T12-01 for a list of requests. A Capture subclass itself fits, since Capture(requests) is its constructor. When None, it is BrowserCaptureFactory(requests).create(), from hscaffold.module.spec.capture.browser.factory.factory.\n    - output is a folder the caller owns, for the images; never the application's folder.\n  def requests(self, screens: Sequence[FoundScreen]) -> List[CaptureRequest]: one request per screen and per state of gui.states, screens first then states, with:\n    - interface=interface.name, kind=interface.kind;\n    - engine=interface.engine, or InterfaceEngine.BROWSER when None;\n    - origin=CaptureOrigin.APPLICATION (hscaffold.model.module.spec.capture.enums);\n    - target=base_url + route, screen=route, state=<state>;\n    - device=interface.devices[0], theme=interface.themes[0];\n    - locale, timezone, clock and timeout_s from gui.capture, or CaptureConfig() defaults when it is None;\n    - output=str(output / f\"{index}.png\"), with index counting from 0.\n  async def drive(self, screens: Sequence[FoundScreen], account: Optional[str]) -> Tuple[List[FoundScreen], List[ScreenMiss]]:\n    - Builds the capture over requests(screens), runs await capture.execute(), and reads capture.outcomes in request order.\n    - A CaptureResult adds its state, and the account, to its screen with FoundScreen.with_state.\n    - SECaptureUnsupportedInterfaceError gives ScreenMiss(interface, route, state, account, cause=\"not captured: \" + <message>).\n    - Any other SECaptureError gives ScreenMiss(interface, route, state, account, cause=<the error's class name>: <message>).\n    - SECaptureUnavailableError (hscaffold.module.spec.capture.exception) is raised.\n    - Returns the screens in the order given, and the misses.\n\nModule hscaffold.module.adoption.screen.step.step\n- class ScreenStep(AdoptStep), with AdoptStep from hscaffold.module.adoption.step.step:\n  STAGE: ClassVar[AdoptStage] = AdoptStage.SCREEN\n  def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n  inventory (Optional[ScreenInventory]): None until a run builds one. exit_code (ExitCode): from AdoptStep.\n  async def perform(self) -> None, in this order:\n    1. Reads <state.root>/harness.yaml with the engine's reader of harness.yaml. No file, gui None, or gui.is_declared False: ScreenView.no_interface(), exit_code SUCCESS, nothing written (BR-F10-01).\n    2. gui.adopt None, or no start_command or base_url: SEScreenConfigMissingError.\n    3. ScreenAccounts(gui.adopt.accounts, environment).check(): SEScreenAccountRefusedError, before anything starts.\n    4. Scans each interface whose kind is web or mobile with ScreenRouteFinder over the registry's language packs, leaving out specs.retro.folder. Any other kind is added to not_captured.\n    5. Starts the application with RunningApplicationFactory(start_command, base_url, state.root, start_timeout_s).create() and await initialize(). SEScreenStartError or SEScreenStartTimeoutError: ScreenView.failure(error, application.output), exit_code FAILURE, no inventory written.\n    6. Follows links from \"/\" and each route screen with ScreenLinks, run in a thread. Adds new paths as FoundScreen origin LINK, sorted, while the total stays below gui.adopt.max_screens.\n    7. Drives the screens in a temporary folder outside state.root, which it removes, with ScreenDrive. It drives once with account None when there is no account. Otherwise it drives once per account whose ScreenAccounts.secret() is not None, and an account with no secret gives one ScreenMiss per screen, with account=<name> and cause \"sign-in failed: no credential found for the account\".\n    8. In a finally, closes the application. A forced kill logs a WARNING and the view says so.\n    9. Writes ScreenInventory(...).ordered() with ScreenInventoryFile(state.root, specs.retro.folder).write, and the coverage rows with ScreenCoverage.write.\n    10. Prints the inventory with ScreenView.display.\n    Every SEScreenError, and SECaptureUnavailableError, is caught: logged at ERROR, printed with ScreenView.failure, exit_code = error.EXIT_CODE. No secret is ever printed, logged or written.\n\nNames used by the tests and pinned elsewhere in this plan: FoundScreen, ScreenMiss and ScreenInventory (with ordered, from_routes, from_links) of hscaffold.model.module.adoption.screen; AdoptStage.SCREEN; AccountConfig of hscaffold.model.core.config.interface.adopt.account.config; AdoptConfig of hscaffold.model.core.config.interface.adopt.config and GuiConfig.adopt; ScreenView.NO_INTERFACE of hscaffold.module.adoption.screen.view.view; ScreenInventoryFile.NAME = \"screen-inventory.json\" of hscaffold.module.adoption.screen.inventory.inventory; SEScreenAccountRefusedError and SEScreenConfigMissingError (EXIT_CODE USAGE), and SEScreenStartTimeoutError (FAILURE), of hscaffold.module.adoption.screen.exception.",
    "wave": 5
  },
  {
    "id": "K17",
    "title": "READMEs of the adoption, configuration, Python pack and TypeScript pack folders",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K10",
      "K11",
      "K12",
      "K13",
      "K14",
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/adoption/README.md",
      "src/hscaffold/model/module/adoption/README.md",
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/extension/pack/python/README.md",
      "src/hscaffold/extension/pack/typescript/README.md"
    ],
    "brief": "Update the READMEs of the folders whose code this ticket changed (TKT-29), in the shape of the `readme` skill (`.claude/skills/readme/`). Each keeps the root README's header and its sections in order, with prose on how the folder works and an updated Mermaid diagram. Draw no graph: no task touches a `.graphify/` folder.\n\n- **`src/hscaffold/module/adoption/README.md`.** Add the screen step of `adopt` (`module/adoption/screen/`), following UC-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) and FL-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md). Say:\n  - it does nothing and exits 0 without a graphical interface (BR-F10-01);\n  - it refuses an account not marked test (BR-F10-06);\n  - it finds the routes through the packs (I-T02-01);\n  - it starts and stops the application with its children on the three systems (REQ-T12-07);\n  - it drives it through the capture interface (I-T12-01);\n  - it follows links within `gui.adopt.max-screens`;\n  - it writes `screen-inventory.json` and the screen rows of the coverage file under `specs.retro.folder`, all Proposed (BR-F10-05, E-F4-03), and nothing in the application's own files.\n  Add the stage `screen` to the list of steps.\n- **`src/hscaffold/model/module/adoption/README.md`.** Add the inventory models `FoundScreen`, `ScreenMiss`, `ScreenInventory` and `ScreenOrigin`, and the stage `SCREEN`.\n- **`src/hscaffold/model/core/config/README.md`.** Add the Proposed `gui.adopt` keys (`start-command`, `base-url`, `accounts[]` with `name`, `role`, `kind`, `credential-key`, `max-screens` default 50, `start-timeout-s` default 120) and say that a credential-key names an entry, never a secret (REQ-T08-03).\n- **`src/hscaffold/extension/pack/python/README.md`.** Add the route scanner of `route/`: the GET routes of FastAPI and Starlette that answer with HTML or a template, and the Flask routes that call `render_template`. Say how it feeds `scan` through `PythonCodeItemScanner` with SCREEN items beside their ROUTE items, each with its file and line, and how a file it cannot parse becomes a gap (I-T02-01, docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). Keep everything else T5.29 wrote in it.\n- **`src/hscaffold/extension/pack/typescript/README.md`.** Add the route scanner of `route/` (file-system routes of `pages/` and `app/`) and how it feeds `scan`.\n\nTicket T5.29 held `src/hscaffold/extension/pack/python/README.md` when this plan was written. The start rule (TKT-16) holds T7.08 until T5.29 has merged. If the file still holds T5.29's lock, or is missing T5.29's text, when you start, report it in `blocked_by` and do not work around it (TKT-19). The README of `src/hscaffold/extension/pack/` is also T5.29's: do not edit it, and if `readmes.py check` asks for it, report it in `blocked_by`. Link the specification pages by their IDs, as paths relative to each README. Write in plain British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/adoption`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/python` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/typescript` print nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K18",
    "title": "The spec inventory test expects the screen kind of the Python pack",
    "agent": "implementer",
    "depends_on": [
      "K11"
    ],
    "files": [
      "tests/module/spec/inventory/test_inventory.py"
    ],
    "brief": "K11 added `CodeItemKind.SCREEN` to the kinds the Python pack scans (`PythonCodeItemScanner.KINDS`), as I-T02-01 (docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) and UC-F10-06 step 3 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md) state. `test_the_kinds_scanned_are_those_of_the_packs_of_the_project_in_the_order_of_kinds` in `tests/module/spec/inventory/test_inventory.py` (line 346) still expects the Python-only project to scan `[\"route\", \"job\", \"event\", \"state\"]`, so it fails with one more item, `\"screen\"`.\n\n- Change that assertion only, so that the Python-only project expects the kinds the Python pack now scans, in the order of `CodeItemKind`. Read the order from the code (`scanned_kinds`), never guess it.\n- Keep the assertion on the project with both packs as it is, unless the test run shows it fails.\n- Change no other test, no source file, no scanner of `tests/convention/`.\n- Follow AGENT.md's test rules.",
    "done_when": "`uv run pytest tests/module/spec/inventory -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "No new interface: a test file only. The kinds come from `scanned_kinds` of the spec inventory flow and `CodeItemKind` of hscaffold.model.extension.pack.enums.",
    "wave": 7
  }
]
```

</details>
