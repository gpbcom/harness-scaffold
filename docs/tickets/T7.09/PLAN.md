# 🎫 T7.09: Screenshots of an existing application

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🔌 I-T12-01 Capture interface](../../specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md)
- [📌 REQ-T12-07 A running application driven to each screen and state](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md)
- [📏 BR-F10-06 Screenshots never show real personal data](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)
- [📝 UC-F10-07 Take the screenshots of an existing application](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md)
- [📌 REQ-T12-06 Stable screenshots](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [🔀 FL-F10-02 From an existing application to screen specifications](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md)
- [📏 BR-F10-01 Only a project with a graphical interface has mock-ups and screenshots](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)
- [📏 BR-F10-04 A screenshot is redrawn when a specification it comes from changes](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md)
- [🗃️ E-F10-01 Graphical interface](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md)
- [🗃️ E-F10-04 Screenshot](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md)
- [📌 REQ-T12-02 Web screenshots at each device size](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md)
- [📌 REQ-T12-03 Mobile screenshots by emulation](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md)
- [📌 REQ-T12-04 Desktop screenshots](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md)
- [📌 REQ-T12-05 Light and dark themes](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md)
- [📜 D28 Mock-ups and screenshots of graphical interfaces, and their reverse engineering](../../specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md)
- [Configuration](../../technical/configuration.md#gui)
- [🖥️ S-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [🔐 Security](../../specs/05-non-functional/security.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T7.09 adds the screenshots of a running application to `adopt`. The plan has 19 tasks in 5 waves. Wave 1 has eight test-writer tasks. The later waves hold the implementers and one doc-writer.

- **Models** are the target, shot and result models with their outcome enum, in `src/hscaffold/model/module/adoption/capture/`. Today's `ScreenshotEntry` has no `origin`, `account` or `route` field, so it gains them as E-F10-04 asks. `AdoptStage` gains `CAPTURE`.
- **The capture package** in `src/hscaffold/module/adoption/capture/` holds:
  - its errors, and a guard that refuses any account that is not `kind: test` before anything starts (BR-F10-06);
  - a planner that makes one shot per screen, state, device and theme, and a builder for its capture request;
  - `ApplicationBrowserCapture`, a subclass of T3.11's `BrowserCapture` for the `application` origin. It blocks requests outside the application's address, maps HTTP errors to "not reached", and refuses a page with personal data before any file is written;
  - `ApplicationCaptureRun`, the runnable that captures the shots one by one. It keeps unchanged PNG files byte for byte, stops at the first refused page, writes rows with `origin: application` to `gui-manifest.json`, and removes its staging files;
  - the S-F10-01 report;
  - `CaptureSource`, which reads T7.08's configuration and screen inventory;
  - `AdoptCaptureStep`, which the step registry of T7.01 finds. It checks the accounts, starts T7.08's application, captures, and always stops the application.
- **The interfaces from T7.08 are unknown.** T7.08 has not been committed on `origin/develop` or `feature/tickets`, so the planner facts give no interface for it. Only `CaptureSource`, `AdoptCaptureStep` and their tests (K07, K08, K17, K18) touch T7.08's code. Their briefs say to read T7.08's merged code at run time, and to report `blocked_by` T7.08 if it is still not merged. Every other module is pinned on T3.11's interfaces, which the facts give.
- **Held files** (the plan breaks the planner rule here, and `check_plan.py` may refuse it):
  - T7.08 holds `src/hscaffold/model/module/adoption/step/enums.py`, its test, `src/hscaffold/module/adoption/README.md` and `src/hscaffold/model/module/adoption/README.md`.
  - T3.12 holds `src/hscaffold/model/module/spec/README.md`.
  - The planner rule says never to give a task a file another ticket holds, yet tasks K08, K11 and K19 are given these.
  - Both holders are prerequisites, so their locks end before this ticket can start. If `check_plan.py` refuses this, the stage member and those README updates have to be decided another way, so you will need to choose.

## 🧐 Assumptions

- The keys of the start command and of the test accounts (`gui.adopt.*`) are Proposed in the specifications and set by T7.08 (REQ-T12-07); the ticket reads them as T7.08 builds them.
- The capture runs as a step of the `adopt` flow, through the registry of steps of T7.01. The command `hscaffold spec gui capture` and its options are Proposed names in UC-F10-07 and the roadmap row names no `command/` folder for them, so the ticket adds no command.
- T3.11, T3.12 and T7.08 are merged before this ticket runs, as the ticket graph names them as its prerequisites; the screen inventory it reads is the one T7.08 writes.
- How an account is "marked as real" is taken as BR-F10-06 states it: an account declared `kind: real`, or with no kind.
- Real-looking personal data is what the deterministic scan of BR-F10-06 recognises (e-mail addresses, phone numbers, card numbers, and the project's own `gui.privacy` patterns, Proposed); it is no proof that the data is fictional.
- The test data is loaded in the application's test environment by the project, not by the tool (UC-F10-07).
- T7.08 was not committed on origin/develop or feature/tickets when this plan was written, so its interface is not known. The tasks that touch it (K07, K08, K17, K18) read its merged code at run time. If it is still not merged they report blocked_by T7.08, and no task invents its names. The only T7.08 paths used are the ones its file list in the planner facts gives.
- The planner rule says never to give a task a file another ticket holds, yet this plan gives held files to K08, K11 and K19. T7.08 holds src/hscaffold/model/module/adoption/step/enums.py, its test and the READMEs src/hscaffold/module/adoption/README.md and src/hscaffold/model/module/adoption/README.md. T3.12 holds src/hscaffold/model/module/spec/README.md. Both holders are prerequisites that must be merged before this ticket starts (TICKET.md assumption, TKT-16), so their locks end before the run. If check_plan.py refuses this, the person decides how the CAPTURE stage and those README updates are delivered.
- The capture runs as the step of a new stage AdoptStage.CAPTURE, placed directly after T7.08's screen stage. The registry of T7.01 finds it at hscaffold.module.adoption.capture.step.step. No command is added (TICKET.md assumption).
- E-F10-04 requires origin, and account for the application, in each row of gui-manifest.json. UC-F10-07 step 6 asks for the route. T3.11's ScreenshotEntry has none of these, so it gains origin (default mock-up), account and route. Mock-up manifests then also carry the origin key.
- Signing in with a test account and starting the application are done the way T7.08 does them, through its application runnable and factory. This ticket writes no sign-in and no process start of its own, and never reads a credential's value.
- The personal data scan reuses T3.11's PrivacyScan and its app.yaml catalogue (reserved domains, phone prefixes, cards). gui.privacy (Proposed) is not read, because src/hscaffold/model/core/config/interface/gui/config.py is held by T7.08 and src/hscaffold/conf/app.yaml by T5.15. UC-F10-07 error flow 6a (a secret shown on the page) gets no detector of its own beyond PrivacyScan.
- At the first page with real-looking personal data, the run stops capturing. This is the more conservative reading of REQ-T12-07 criterion 5 against UC-F10-07 5a. No image of that page is saved, the later shots are listed as not captured, the earlier screenshots stay, and the step exits 1.
- Exit codes: a refused account exits 2 (USAGE), and a refused page or a failed shot exits 1. Not reached and not captured are reported but are not failures (REQ-T12-07 criterion 6, UC-F10-07 4d). A project with no graphical interface, or no inventory, starts nothing, prints nothing and exits 0, because T7.08's screen step already reports that there is no interface.
- An application screenshot's path is <screenshots folder>/application/[<account>/]<stem(screen)>-<stem(state)>-<device>-<theme>.png. E-F10-04 gives the <owner> level, but no owner exists for an adopted application's screens before T7.10 draws their specifications, so the folder is named application. Its sources digest covers the route, state, account, interface, device, theme, locale, timezone and clock.
- A state is reached by opening its route, as T7.08's inventory gives it. A route answering 400 or more is not reached, and an address that does not answer is unreachable. Both are listed as not reached with their cause, and no screen is invented.
- Requests outside the application's own scheme, host and port are blocked and listed, as T3.11 does for mock-ups, so that the screenshots are stable (REQ-T12-06).
- Criterion 8 (nothing written in the application's folder) is tested with the sample application in its own folder, separate from the project's screenshots folder, as T7.08 states the same rule. Criterion 9 (Windows, macOS, Linux) is covered by the CI matrix that runs these tests, not by a task of its own.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K15](#k15) | 5 of 5 |
| 3 | [K13](#k13), [K14](#k14), [K16](#k16), [K17](#k17) | 4 of 4 |
| 4 | [K18](#k18) | 1 of 1 |
| 5 | [K19](#k19) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the capture models: target, shot, result and outcome enum | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of the origin, account and route of a screenshot manifest entry | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of the capture errors and the test-account guard | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K04](#k04) Tests of the shot plan, the capture request builder and the report | 🧪 test-writer | none | [K13](#k13), [K14](#k14) |
| 1 | [K05](#k05) Tests of the browser capture of a running application and its factory | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K06](#k06) Tests of the capture run and its factory | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K07](#k07) Tests of the capture source read from T7.08's configuration and inventory | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K08](#k08) Tests of the CAPTURE stage and the adopt capture step end to end | 🧪 test-writer | none | [K11](#k11), [K18](#k18) |
| 2 | [K09](#k09) Capture models: target, shot, result and outcome enum | 🐍 implementer | [K01](#k01) | [K13](#k13), [K14](#k14), [K16](#k16), [K17](#k17) |
| 2 | [K10](#k10) Origin, account and route in a screenshot manifest entry | 🐍 implementer | [K02](#k02) | [K16](#k16), [K19](#k19) |
| 2 | [K11](#k11) The CAPTURE stage of adopt | 🐍 implementer | [K08](#k08) | [K18](#k18), [K19](#k19) |
| 2 | [K12](#k12) Capture errors and the test-account guard | 🐍 implementer | [K03](#k03) | [K13](#k13), [K16](#k16), [K17](#k17), [K18](#k18) |
| 2 | [K15](#k15) Browser capture of a running application and its factory | 🐍 implementer | [K05](#k05) | [K16](#k16) |
| 3 | [K13](#k13) Shot plan and capture request builder | 🐍 implementer | [K04](#k04), [K09](#k09), [K12](#k12) | [K18](#k18) |
| 3 | [K14](#k14) Terminal report of the application screenshots | 🐍 implementer | [K04](#k04), [K09](#k09) | [K18](#k18) |
| 3 | [K16](#k16) Capture run and its factory | 🐍 implementer | [K06](#k06), [K09](#k09), [K10](#k10), [K12](#k12), [K15](#k15) | [K18](#k18) |
| 3 | [K17](#k17) Capture source read from T7.08's configuration and inventory | 🐍 implementer | [K07](#k07), [K09](#k09), [K12](#k12) | [K18](#k18) |
| 4 | [K18](#k18) The capture step of adopt | 🐍 implementer | [K08](#k08), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K16](#k16), [K17](#k17) | [K19](#k19) |
| 5 | [K19](#k19) READMEs of the adoption module, the adoption models and the spec models | 📝 doc-writer | [K10](#k10), [K11](#k11), [K18](#k18) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the capture models: target, shot, result and outcome enum"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the origin, account and route of a screenshot manifest entry"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the capture errors and the test-account guard"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the shot plan, the capture request builder and the report"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the browser capture of a running application and its factory"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the capture run and its factory"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the capture source read from T7.08's configuration and inventory"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the CAPTURE stage and the adopt capture step end to end"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Capture models: target, shot, result and outcome enum"]:::implementer
    K10["K10 · 🐍 implementer<br/>Origin, account and route in a screenshot manifest entry"]:::implementer
    K11["K11 · 🐍 implementer<br/>The CAPTURE stage of adopt"]:::implementer
    K12["K12 · 🐍 implementer<br/>Capture errors and the test-account guard"]:::implementer
    K15["K15 · 🐍 implementer<br/>Browser capture of a running application and its factory"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K13["K13 · 🐍 implementer<br/>Shot plan and capture request builder"]:::implementer
    K14["K14 · 🐍 implementer<br/>Terminal report of the application screenshots"]:::implementer
    K16["K16 · 🐍 implementer<br/>Capture run and its factory"]:::implementer
    K17["K17 · 🐍 implementer<br/>Capture source read from T7.08's configuration and inventory"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K18["K18 · 🐍 implementer<br/>The capture step of adopt"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K19["K19 · 📝 doc-writer<br/>READMEs of the adoption module, the adoption models and the spec models"]:::doc_writer
  end
  K01 --> K09
  K02 --> K10
  K08 --> K11
  K03 --> K12
  K05 --> K15
  K04 --> K13
  K09 --> K13
  K12 --> K13
  K04 --> K14
  K09 --> K14
  K06 --> K16
  K09 --> K16
  K10 --> K16
  K12 --> K16
  K15 --> K16
  K07 --> K17
  K09 --> K17
  K12 --> K17
  K08 --> K18
  K11 --> K18
  K12 --> K18
  K13 --> K18
  K14 --> K18
  K16 --> K18
  K17 --> K18
  K10 --> K19
  K11 --> K19
  K18 --> K19
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the capture models: target, shot, result and outcome enum

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/adoption/capture/test_enums.py`
- `tests/model/module/adoption/capture/target/test_target.py`
- `tests/model/module/adoption/capture/shot/test_shot.py`
- `tests/model/module/adoption/capture/result/test_result.py`

**Done when:** `python3 -m py_compile` succeeds on each file. `uv run ruff check tests/model/module/adoption/capture` passes. `uv run pytest tests/convention -n 2` passes. The tests fail only because the `hscaffold.model.module.adoption.capture` modules do not exist yet.

**Brief:**

Write the tests of the new Pydantic models of the capture of a running application, before the code exists. They follow the interface below exactly.

Specifications applied:
- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md
- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md (path, account only for the application, sources)
- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md (the 'not reached' outcome with its cause)
- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md (the 'refused' outcome)

Rules (AGENT.md, Tests):
- `test_enums.py` holds one `TestEnums` class. It checks each member's value, `@unique`, and that no value holds an underscore.
- Each model has one `Test<Model>` class with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Use `pytest.mark.parametrize` for the bad values, and assert the specific exception of each field.
- Also test the kebab-case keys (`model_dump(by_alias=True)`) and `frozen`.
- For `ApplicationShotResult`, test the cross-field rule: a cause is needed unless the outcome is taken or unchanged.
- For `ApplicationShot.path`, test refusals of a leading `/`, a drive letter, a `..` segment, a backslash and a missing `.png`.
- No `__init__.py`, no `unittest.mock`, and tests named as sentences.

Interface (the tests and the code meet on it): Package hscaffold.model.module.adoption.capture. Every model is a pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), populate_by_name=True). Every field has Field(description=...) and a @field_validator(&lt;field>, mode="before") named validate_&lt;field> that raises the field's own exception. Strings are stripped and an empty string is refused. None becomes the default where the field has one. A bool is refused where a string or enum is expected. Every exception is built as Exc(cause: str, action: str), e.g. Exc(f"Invalid route: {value!r}.", "Must start with /."). The exceptions derive from SEInvalidModelException of hscaffold.core.exception.base_exceptions.

- hscaffold.model.module.adoption.capture.enums:
  @unique class ApplicationShotOutcome(StrEnum): FAILED = "failed"; NOT_CAPTURED = "not-captured"; NOT_REACHED = "not-reached"; REFUSED = "refused"; TAKEN = "taken"; UNCHANGED = "unchanged".

- hscaffold.model.module.adoption.capture.target.target: class ApplicationTarget(BaseModel). One screen and state of the running application to photograph.
  screen: str (the screen's name in T7.08's inventory, non-empty)
  route: str (non-empty, starts with "/")
  state: str (non-empty)
  account: Optional[str] = None (the name of the test account to sign in with, non-empty when given)
  interface: str (the name of the gui interface, non-empty)
  Exceptions are in target/exception/application_target_exceptions.py and re-exported in a sorted __all__ by hscaffold.model.module.adoption.capture.target.exception: SEInvalidApplicationTargetException(SEInvalidModelException); SEApplicationTargetInvalidAccount, SEApplicationTargetInvalidInterface, SEApplicationTargetInvalidRoute, SEApplicationTargetInvalidScreen and SEApplicationTargetInvalidState, each a subclass of SEInvalidApplicationTargetException.

- hscaffold.model.module.adoption.capture.shot.shot: class ApplicationShot(BaseModel). One PNG to take of the running application.
  SOURCES_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
  path: str (relative path with forward slashes, ending in ".png"; refused: a leading "/", a drive letter, a backslash, a ".." segment)
  screen: str; route: str (starts with "/"); state: str
  account: Optional[str] = None
  interface: str; device: str; theme: str (all non-empty)
  sources: str (matches SOURCES_PATTERN)
  Exceptions are in shot/exception/application_shot_exceptions.py and re-exported by hscaffold.model.module.adoption.capture.shot.exception: SEInvalidApplicationShotException(SEInvalidModelException); SEApplicationShotInvalidAccount, SEApplicationShotInvalidDevice, SEApplicationShotInvalidInterface, SEApplicationShotInvalidPath, SEApplicationShotInvalidRoute, SEApplicationShotInvalidScreen, SEApplicationShotInvalidSources, SEApplicationShotInvalidState and SEApplicationShotInvalidTheme, each a subclass of SEInvalidApplicationShotException.

- hscaffold.model.module.adoption.capture.result.result: class ApplicationShotResult(BaseModel). What a run did with one shot.
  path: str; screen: str; route: str (starts with "/"); state: str
  account: Optional[str] = None
  device: str; theme: str
  outcome: ApplicationShotOutcome (the enum or its value; anything else is refused)
  cause: Optional[str] = None (non-empty when given)
  @model_validator(mode="after") validate_cause: raises SEApplicationShotResultInvalidCause when outcome is neither TAKEN nor UNCHANGED and cause is None.
  Exceptions are in result/exception/application_shot_result_exceptions.py and re-exported by hscaffold.model.module.adoption.capture.result.exception: SEInvalidApplicationShotResultException(SEInvalidModelException); SEApplicationShotResultInvalidAccount, SEApplicationShotResultInvalidCause, SEApplicationShotResultInvalidDevice, SEApplicationShotResultInvalidOutcome, SEApplicationShotResultInvalidPath, SEApplicationShotResultInvalidRoute, SEApplicationShotResultInvalidScreen, SEApplicationShotResultInvalidState and SEApplicationShotResultInvalidTheme, each a subclass of SEInvalidApplicationShotResultException.

### <a id="k02"></a>K02: Tests of the origin, account and route of a screenshot manifest entry

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/module/spec/screenshot/manifest/entry/test_entry.py`
- `tests/model/module/spec/screenshot/manifest/test_manifest.py`
- `tests/module/spec/screenshot/manifest/test_manifest.py`

**Done when:** `python3 -m py_compile` succeeds on the three files. `uv run ruff check` on them passes. `uv run pytest tests/convention -n 2` passes. The new tests fail only on the missing fields and exceptions.

**Brief:**

E-F10-04 asks for `origin` (mock-up or application) and, for the application only, `account` in each row of `gui-manifest.json`. UC-F10-07 asks for the application's route in the row too. The `ScreenshotEntry` of T3.11 has none of these fields yet.

Extend the existing tests of `ScreenshotEntry` (`tests/model/module/spec/screenshot/manifest/entry/test_entry.py`) to the interface below:
- `origin` defaults to `mock-up`, and None becomes `mock-up`;
- the enum and its value are accepted, and other values are refused with `SEScreenshotEntryInvalidOrigin`;
- `account` and `route` are optional, stripped and refused when empty;
- `route` must start with `/`;
- an account or a route with the `mock-up` origin is refused (`SEScreenshotEntryInvalidAccount`, `SEScreenshotEntryInvalidRoute`);
- a full `application` entry round-trips with the keys `origin`, `account` and `route`.

Then read the two manifest tests (`tests/model/module/spec/screenshot/manifest/test_manifest.py` and `tests/module/spec/screenshot/manifest/test_manifest.py`). Where one pins the exact rendered JSON or the exact keys of an entry, update its expectation to the new keys, so that T3.11's mock-up manifests still render deterministically. Add one test there that a manifest holding a mock-up row and an application row renders sorted by path, and is the same text when rendered twice (REQ-T12-06).

Keep every existing test that still holds.

Specifications:
- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md
- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md
- REQ-T12-06: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md
- BR-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md

Use `pytest.raises` with the specific exception, and no mocks.

Interface (the tests and the code meet on it): hscaffold.model.module.spec.screenshot.manifest.entry.entry.ScreenshotEntry (T3.11) keeps every existing field, validator and exception. It gains three fields, declared after `system`:
  origin: CaptureOrigin = CaptureOrigin.MOCK_UP (CaptureOrigin of hscaffold.model.module.spec.capture.enums; accepts the enum or its value "mock-up"/"application"; None becomes MOCK_UP; anything else raises SEScreenshotEntryInvalidOrigin; validator validate_origin)
  account: Optional[str] = None (the test account's name; stripped; empty or non-string raises SEScreenshotEntryInvalidAccount; validator validate_account)
  route: Optional[str] = None (the application's route; stripped; must start with "/", else SEScreenshotEntryInvalidRoute; validator validate_route)
  @model_validator(mode="after") validate_origin_fields: with origin MOCK_UP, an account raises SEScreenshotEntryInvalidAccount and a route raises SEScreenshotEntryInvalidRoute.
  Serialised keys (by_alias): "origin", "account", "route".
New exceptions in hscaffold/model/module/spec/screenshot/manifest/entry/exception/screenshot_entry_exceptions.py, each a subclass of SEInvalidScreenshotEntryException, sorted by name after the base class and built as Exc(cause: str, action: str): SEScreenshotEntryInvalidAccount, SEScreenshotEntryInvalidOrigin, SEScreenshotEntryInvalidRoute. They are re-exported, with the existing ones, in the sorted __all__ of hscaffold.model.module.spec.screenshot.manifest.entry.exception.
ScreenshotManifest, ScreenshotManifestFile and their methods are unchanged (render sorts the entries by path and dumps by alias).

### <a id="k03"></a>K03: Tests of the capture errors and the test-account guard

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/capture/exception/test_adoption_capture_errors.py`
- `tests/module/adoption/capture/account/test_account.py`

**Done when:** `python3 -m py_compile` succeeds on both files. `uv run ruff check tests/module/adoption/capture/exception tests/module/adoption/capture/account` passes. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the error family of the capture step and of the guard that refuses to start with an account that is not a test account.

`test_adoption_capture_errors.py` (one `TestAdoptionCaptureErrors` class):
- each class's base and `EXIT_CODE`;
- the cause and action are kept;
- the package re-exports a sorted `__all__`.

`test_account.py` (one `TestCaptureAccountGuard` class):
- an empty list and a list of `test` accounts pass and return None;
- an account with kind `real`, with no kind (None), or with any other kind raises `SEAdoptionCaptureRealAccountError`;
- its cause names every such account, in input order, and only those;
- its `EXIT_CODE` is `ExitCode.USAGE`;
- the cause names no credential key (pass pairs only, as in the interface).

This is acceptance criterion 3 of TICKET.md. That the application is not started is tested by the step's tests.

Specifications:
- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md
- UC-F10-07 (error flow 2b): docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md
- REQ-T12-07 (criterion 4): docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md

No mocks. Use parametrize for the refused kinds.

Interface (the tests and the code meet on it): - hscaffold.module.adoption.capture.exception re-exports, in a sorted __all__, the classes of hscaffold/module/adoption/capture/exception/adoption_capture_errors.py. Each is built as Exc(cause: str, action: str) and keeps .cause and .action like every SEError:
  class SEAdoptionCaptureError(SEAdoptionError) (SEAdoptionError of hscaffold.module.adoption.exception): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  class SEAdoptionCaptureRealAccountError(SEAdoptionCaptureError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE
  class SEAdoptionCaptureSourceError(SEAdoptionCaptureError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  (ExitCode of hscaffold.core.exception.enums)

- hscaffold.module.adoption.capture.account.account:
  class CaptureAccountGuard:
    TEST_KIND: ClassVar[str] = "test"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def refuse_real(self, accounts: Sequence[Tuple[str, Optional[str]]]) -> None
      accounts: (name, kind) pairs, where kind is the declared value or None when the account has no kind.
      Returns None for an empty sequence or when every kind equals TEST_KIND exactly.
      Raises SEAdoptionCaptureRealAccountError when any kind is not TEST_KIND (None, "real", any other). The cause names every such account in input order, one sentence per account, e.g. "The account clerk-real is not a test account." The action asks to declare it kind: test or remove it. The error is logged at ERROR before the raise, naming the count only.

### <a id="k04"></a>K04: Tests of the shot plan, the capture request builder and the report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/capture/plan/test_plan.py`
- `tests/module/adoption/capture/request/test_request.py`
- `tests/module/adoption/capture/report/test_report.py`

**Done when:** `python3 -m py_compile` succeeds on the three files. `uv run ruff check` on them passes. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of three pure classes of the capture package.

`test_plan.py` (`TestApplicationShotPlan`). This covers acceptance criterion 1 of TICKET.md, one shot per screen, state, device and theme. Test that:
- `shots` gives one `ApplicationShot` per target, device of its interface and theme of its interface, in order;
- paths follow `<folder>/application/[<account>/]<stem(screen)>-<stem(state)>-<device>-<theme>.png`;
- the `screen`, `device` and `theme` filters narrow the shots;
- a target whose interface is not declared is left out, and a duplicate path keeps the first;
- `stem` lowercases and dashes;
- `sources` is the same for the same inputs and differs when the route, state, account, device, theme, locale, timezone or clock changes.

Build `InterfaceConfig`, `DeviceConfig` and `CaptureConfig` from T3.11's models, the way `tests/module/spec/screenshot/` builds them.

`test_request.py` (`TestApplicationRequestBuilder`). Test that:
- `target` joins the base URL and the route with one `/`;
- `request` sets the `application` origin, the interface's kind and engine (`browser` when None), the device whose name matches, the theme, and the locale, timezone, clock and `timeout_s` of the capture settings;
- the output is the staging file `ScreenshotFile().staging(root / shot.path)`;
- an unknown device raises `SEAdoptionCaptureSourceError`.

`test_report.py` (`TestApplicationCaptureReport`). Test that:
- `describe` gives each outcome's label, the path, the origin `application` and the account, with the cause;
- `summary` counts each outcome;
- `write_results` writes the summary then one line per result that is neither taken nor unchanged, through a `TerminalConsole`. Capture the console output the way the tests of `src/hscaffold/module/spec/screenshot/report/report.py` do.

Specifications:
- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md
- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md
- REQ-T12-02: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md
- REQ-T12-05: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md
- REQ-T12-06: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md
- S-F10-01: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md
- I-T12-01: docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md

Interface (the tests and the code meet on it): - hscaffold.module.adoption.capture.plan.plan:
  class ApplicationShotPlan:
    OWNER: ClassVar[str] = "application"
    def __init__(self, screen: Optional[str] = None, device: Optional[str] = None, theme: Optional[str] = None, logger: Optional[Logger] = None) -> None (filters: only this screen (compared with ApplicationTarget.screen), device name, theme)
    def stem(self, name: str) -> str: lowercases the name and turns each run of characters other than a-z and 0-9 into one "-", trimmed of "-" at both ends. Gives "screen" when nothing is left.
    def sources(self, target: ApplicationTarget, device: DeviceConfig, theme: str, capture: CaptureConfig) -> str: "sha256:" + the hex SHA-256 of json.dumps(sort_keys=True) of {route, state, account, interface, device: device.model_dump(mode="json"), theme, locale, timezone, clock}. The same inputs always give the same digest.
    def shots(self, targets: Sequence[ApplicationTarget], interfaces: Sequence[InterfaceConfig], folder: str, capture: CaptureConfig) -> List[ApplicationShot]: one ApplicationShot per target, per device of the InterfaceConfig whose name equals target.interface (interface.devices order), per theme (interface.themes order). Targets with no such interface are left out, and the filters apply. path = f"{folder.rstrip('/')}/{OWNER}/" + (f"{account}/" if account else "") + f"{stem(screen)}-{stem(state)}-{device.name}-{theme}.png". Shots are ordered by target, then device, then theme. A duplicate path keeps the first.
- hscaffold.module.adoption.capture.request.request:
  class ApplicationRequestBuilder:
    def __init__(self, root: Path, base_url: str, logger: Optional[Logger] = None) -> None
    def target(self, route: str) -> str: base_url.rstrip("/") + route.
    def request(self, shot: ApplicationShot, interface: InterfaceConfig, capture: CaptureConfig) -> CaptureRequest: interface=interface.name, kind=interface.kind, engine=interface.engine or InterfaceEngine.BROWSER, origin=CaptureOrigin.APPLICATION, target=self.target(shot.route), screen=shot.screen, state=shot.state, device=the DeviceConfig of interface.devices whose name equals shot.device, theme=shot.theme, locale=capture.locale, timezone=capture.timezone, clock=capture.clock, timeout_s=capture.timeout_s, output=str(ScreenshotFile().staging(root / shot.path)). Raises SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception) when no device of the interface has that name.
- hscaffold.module.adoption.capture.report.report:
  class ApplicationCaptureReport:
    ORIGIN: ClassVar[str] = "application"
    LABELS: ClassVar[Dict[ApplicationShotOutcome, str]] = {TAKEN: "taken", UNCHANGED: "unchanged", FAILED: "failed", NOT_REACHED: "not reached", REFUSED: "refused", NOT_CAPTURED: "not captured"}
    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    def describe(self, result: ApplicationShotResult) -> str: f"{LABELS[outcome]}: {path} (origin {ORIGIN}, account {account or 'none'})" + (f". {cause}" if cause else "").
    def summary(self, results: Sequence[ApplicationShotResult]) -> str: "Screenshots of the application: {n} taken, {n} unchanged, {n} failed, {n} not reached, {n} refused, {n} not captured."
    def write_results(self, results: Sequence[ApplicationShotResult]) -> None: writes summary(results), then describe(result) for each result whose outcome is neither TAKEN nor UNCHANGED, in order, through the console.
- Types used:
  ApplicationTarget (hscaffold.model.module.adoption.capture.target.target: screen, route, state, account: Optional[str], interface)
  ApplicationShot (hscaffold.model.module.adoption.capture.shot.shot: path, screen, route, state, account, interface, device, theme, sources)
  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result: path, screen, route, state, account, device, theme, outcome, cause)
  ApplicationShotOutcome (hscaffold.model.module.adoption.capture.enums)
  InterfaceConfig (hscaffold.model.core.config.interface.config)
  DeviceConfig (hscaffold.model.core.config.interface.device.config)
  CaptureConfig (hscaffold.model.core.config.interface.capture.config)
  InterfaceEngine (hscaffold.model.core.config.interface.enums)
  CaptureOrigin (hscaffold.model.module.spec.capture.enums)
  CaptureRequest (hscaffold.model.module.spec.capture.request.request)
  ScreenshotFile (hscaffold.module.spec.screenshot.file.file)
  TerminalConsole (hscaffold.core.terminal.output.console.console)

### <a id="k05"></a>K05: Tests of the browser capture of a running application and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/capture/browser/conftest.py`
- `tests/module/adoption/capture/browser/stand_in_site.py`
- `tests/module/adoption/capture/browser/test_browser.py`
- `tests/module/adoption/capture/browser/factory/test_factory.py`

**Done when:** `python3 -m py_compile` succeeds on the four files. `uv run ruff check tests/module/adoption/capture/browser` passes. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `ApplicationBrowserCapture`, the capture interface I-T12-01 for the `application` origin. It is built on T3.11's `BrowserCapture` (`src/hscaffold/module/spec/capture/browser/browser.py`).

`stand_in_site.py` holds one class: a local HTTP server on 127.0.0.1 and a free port, serving pages given as a dict of path to (status, HTML), started and stopped by the tests. Use `http.server` and `threading`, with nothing at module level.

In `conftest.py`, skip the browser tests when Playwright's Chromium is missing, exactly as `tests/module/spec/capture/browser/conftest.py` does.

`test_browser.py` (`TestApplicationBrowserCapture`). Run every coroutine through `asyncio.run`, never an async test. Test that:
- `capabilities()` lists only the `application` origin, and a mock-up request is refused with `SECaptureUnsupportedInterfaceError`;
- a page of the stand-in site is captured to `request.output` at the device size times its scale factor;
- the same page captured twice gives byte-identical files and digests (REQ-T12-06, criterion 2 of TICKET.md);
- light and dark differ on a page that styles `prefers-color-scheme` (REQ-T12-05);
- a mobile device is emulated (REQ-T12-03);
- a request to another host is blocked and listed in `blocked_requests`;
- a 404 raises `SECaptureStateNotReachedError` naming the status;
- a port that does not answer raises `SECaptureTargetUnreachableError`;
- a page showing `jane.doe@acme-corp.com` raises `SECaptureRefusedError` whose cause names the address and the text, with no file at `request.output` and the findings in `refusals[request.output]`. A page with `alex@example.test` passes (BR-F10-06, criterion 4);
- capture before `initialize` raises `SECaptureUnavailableError`;
- `close()` after a failed or partial initialise and twice raises nothing, and no Chromium process of the test remains (criterion 6).

Build the requests with T3.11's `CaptureRequest` and `DeviceConfig`.

`factory/test_factory.py` (`TestApplicationBrowserCaptureFactory`) checks that `create()` returns a new, not-initialised `ApplicationBrowserCapture` holding the requests, `base_url`, executable and limit.

Specifications:
- I-T12-01: docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md
- REQ-T12-02: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md
- REQ-T12-03: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md
- REQ-T12-04: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md
- REQ-T12-05: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md
- REQ-T12-06: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md
- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md
- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md
- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md

Interface (the tests and the code meet on it): - hscaffold.module.adoption.capture.browser.browser:
  class ApplicationBrowserCapture(BrowserCapture) (BrowserCapture of hscaffold.module.spec.capture.browser.browser, itself a Capture and an AsyncRunnable)
    REFUSED_ACTION: ClassVar[str] = "Load test data only in the application's test environment, then run the capture again."
    def __init__(self, requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None
    attributes: base_url: str; refusals: Dict[str, List[PrivacyFinding]] (by request.output, the findings of each refused page; empty at first); plus those of BrowserCapture (requests, limit, outcomes, executable, playwright, browser).
    def capabilities(self) -> CaptureCapabilities: version_major=Capture.VERSION_MAJOR, version_minor=Capture.VERSION_MINOR, kinds=[DESKTOP, MOBILE, WEB], engines=[BROWSER, ELECTRON, TAURI], origins=[CaptureOrigin.APPLICATION], features=[].
    async def initialize(self) -> None and async def close(self) -> None: inherited from BrowserCapture. close never raises and is safe after a partial initialize and twice.
    async def capture(self, request: CaptureRequest) -> CaptureResult:
      - Raises SECaptureUnsupportedInterfaceError when capabilities().fits(kind, engine, origin) is false (a mock-up origin, a native toolkit).
      - Raises SECaptureUnavailableError when the browser is not launched.
      - Opens request.target, an http or https URL, in a new context with BrowserCapture's device, theme, locale, timezone, fixed clock, seeded random and animation-free style. A request whose scheme, host and port equal base_url's, or whose scheme is in LOCAL_SCHEMES, goes through. Any other is aborted and listed in CaptureResult.blocked_requests.
      - Raises SECaptureTargetUnreachableError when the address does not answer (connection refused, DNS failure).
      - Raises SECaptureStateNotReachedError when the main response is missing or has a status of 400 or more. The cause names the status and the address.
      - Raises SECaptureTimeoutError when the page does not settle within request.timeout_s.
      - Raises SECaptureRefusedError when PrivacyScan().scan(await page.content()) (hscaffold.module.spec.mockup.privacy.privacy) finds anything. No file is left at request.output, refusals[request.output] holds the findings, the cause names the address, the kind and the text of the first finding, and the action is REFUSED_ACTION. The text is never logged.
      - Otherwise writes the PNG at request.output and returns the CaptureResult as BrowserCapture does (output, width_px, height_px, digest "sha256:...", browser, system, duration_ms, blocked_requests, warnings).
      - The partial file is removed on any failure.
- hscaffold.module.adoption.capture.browser.factory.factory:
  class ApplicationBrowserCaptureFactory(RunnableFactory[ApplicationBrowserCapture]) (RunnableFactory of hscaffold.core.runnable.factory.factory)
    def __init__(self, requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None
    def create(self) -> ApplicationBrowserCapture (a new, not-initialised capture over those values; passes no logger)
- Types used: CaptureRequest and CaptureResult (hscaffold.model.module.spec.capture.request.request, .result.result), CaptureCapabilities (hscaffold.model.module.spec.capture.capability.capability), CaptureOrigin (hscaffold.model.module.spec.capture.enums), InterfaceKind and InterfaceEngine (hscaffold.model.core.config.interface.enums), PrivacyFinding (hscaffold.model.module.spec.mockup.privacy.finding.finding), and the errors SECaptureRefusedError, SECaptureStateNotReachedError, SECaptureTargetUnreachableError, SECaptureTimeoutError, SECaptureUnavailableError and SECaptureUnsupportedInterfaceError of hscaffold.module.spec.capture.exception.

### <a id="k06"></a>K06: Tests of the capture run and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/capture/run/stand_in_capture.py`
- `tests/module/adoption/capture/run/run/conftest.py`
- `tests/module/adoption/capture/run/run/helpers.py`
- `tests/module/adoption/capture/run/run/test_outcome.py`
- `tests/module/adoption/capture/run/run/test_refusal.py`
- `tests/module/adoption/capture/run/run/test_cleanup.py`
- `tests/module/adoption/capture/run/factory/test_factory.py`
- `tests/module/adoption/capture/run/stand_in_factory.py`

**Done when:** `python3 -m py_compile` succeeds on the seven files. `uv run ruff check tests/module/adoption/capture/run` passes. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `ApplicationCaptureRun`, the runnable that captures every shot of the application, publishes the PNG files, writes the manifest rows and reports each outcome.

The tests use no browser. `stand_in_capture.py` holds one class, a `Capture` subclass. It is given, per `request.output`, either PNG bytes to write (returning a `CaptureResult` with its size and digest) or an `SECaptureError` to raise. It counts its `initialize` and `close` calls and has a factory hook: the tests pass a small `RunnableFactory[Capture]` that returns it (in the same file, or as a second class in its own file under `run/`). Write fixtures in `conftest.py` and shared builders of shots and requests in `helpers.py`, with an `ApplicationShot` and its `CaptureRequest` whose output is the staging file of `root / shot.path`.

`test_outcome.py` (`TestOutcome`). Test that:
- a capture is TAKEN and its PNG is at `root / shot.path`;
- a second run with the same bytes is UNCHANGED, leaves the file's bytes and modification time as they were, and leaves the manifest unchanged (criterion 2, REQ-T12-06);
- the manifest `gui-manifest.json` in `root / folder` holds one row per published shot with `origin: application`, the account and the route;
- `SECaptureStateNotReachedError` and `SECaptureTargetUnreachableError` give NOT_REACHED with their cause, the run goes on, and the shots already taken stay (criterion 7);
- `SECaptureUnsupportedInterfaceError` gives NOT_CAPTURED;
- `SECaptureTimeoutError` gives FAILED and exit code FAILURE;
- with no failure or refusal, `exit_code` is SUCCESS.

`test_refusal.py` (`TestRefusal`). Test that `SECaptureRefusedError` gives REFUSED with a cause naming the page text and the account, writes no image of that page, gives every later shot NOT_CAPTURED with `STOPPED_CAUSE`, keeps the earlier PNG files, and sets `exit_code` to FAILURE (criterion 4).

`test_cleanup.py` (`TestCleanup`). Test that:
- `SECaptureUnavailableError` propagates from `execute()`;
- `close` is called once even when `run` raises, is safe after a failed `initialize` and twice, and closes the capture;
- no staging file (`.<stem>.staging.png`) is left in the folder after success, failure or refusal (NFR-REL-08).

`factory/test_factory.py` (`TestApplicationCaptureRunFactory`) checks that `create()` gives a new run holding the given values.

Specifications:
- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md
- REQ-T12-06: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md
- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md
- BR-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md
- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md
- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md
- I-T12-01: docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md

Run coroutines with `asyncio.run`, and use no mocks.

Interface (the tests and the code meet on it): - hscaffold.module.adoption.capture.run.run:
  class ApplicationCaptureRun(AsyncRunnable) (AsyncRunnable of hscaffold.core.runnable.asynchronous)
    STOPPED_CAUSE: ClassVar[str] = "Not captured: the run stopped at a page with real-looking personal data."
    def __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, factory: Optional[RunnableFactory[Capture]] = None, logger: Optional[Logger] = None) -> None
      root: the project folder. folder: the screenshots folder, relative to root. shots and requests: in the same order, one request per shot, with request.output the staging file ScreenshotFile().staging(root / shot.path). factory: builds the capture; ApplicationBrowserCaptureFactory(requests, base_url, executable) of hscaffold.module.adoption.capture.browser.factory.factory when None.
    attributes: root, folder, shots: List[ApplicationShot], requests: List[CaptureRequest], base_url, results: List[ApplicationShotResult] (one per shot, in order, filled by run), exit_code: ExitCode (ExitCode.SUCCESS until run sets it), capture: Optional[Capture] (None until initialize).
    async def initialize(self) -> None: builds the capture through the factory and awaits its initialize(). SECaptureUnavailableError propagates.
    async def run(self) -> None: captures the requests one after the other with await self.capture.capture(request):
      - CaptureResult: ScreenshotFile().publish(staging, root / shot.path) gives TAKEN when written and UNCHANGED when the bytes were the same. Either way a ScreenshotEntry is kept with path, screen, state, persona=None, device, theme, sources=shot.sources, width_px, height_px, digest, browser and system from the result, origin=CaptureOrigin.APPLICATION, account=shot.account and route=shot.route. An SESpecScreenshotUnwritable gives FAILED with its cause.
      - SECaptureRefusedError: the staging file is discarded. REFUSED with cause = error.cause + f" Account: {shot.account or 'none'}." Every later shot is NOT_CAPTURED with STOPPED_CAUSE and is not captured. exit_code is ExitCode.FAILURE.
      - SECaptureStateNotReachedError or SECaptureTargetUnreachableError: NOT_REACHED with error.cause. The run goes on.
      - SECaptureUnsupportedInterfaceError: NOT_CAPTURED with error.cause. The run goes on.
      - SECaptureTimeoutError or any other SECaptureError: FAILED with error.cause. The run goes on and exit_code is ExitCode.FAILURE.
      - SECaptureUnavailableError: propagates.
      Then, when at least one entry was kept: manifest = ScreenshotManifestFile().path(root / folder); ScreenshotManifestFile().write(manifest, read(manifest).with_entries(kept)). A write that changes nothing leaves the file untouched.
    async def close(self) -> None: awaits capture.close() when a capture exists, never raises, and is safe after a failed initialize and twice. It removes every staging file of the requests still on disk.
    Only error types and counts are logged, never a page's text or a credential.
- hscaffold.module.adoption.capture.run.factory.factory:
  class ApplicationCaptureRunFactory(RunnableFactory[ApplicationCaptureRun]) (RunnableFactory of hscaffold.core.runnable.factory.factory)
    def __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, factory: Optional[RunnableFactory[Capture]] = None, logger: Optional[Logger] = None) -> None
    def create(self) -> ApplicationCaptureRun (a new run over those values; passes no logger)
- Types used:
  ApplicationShot (hscaffold.model.module.adoption.capture.shot.shot: path, screen, route, state, account, interface, device, theme, sources)
  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result: path, screen, route, state, account, device, theme, outcome, cause)
  ApplicationShotOutcome (hscaffold.model.module.adoption.capture.enums: FAILED, NOT_CAPTURED, NOT_REACHED, REFUSED, TAKEN, UNCHANGED)
  Capture (hscaffold.module.spec.capture.capture)
  CaptureRequest and CaptureResult (hscaffold.model.module.spec.capture.request.request, .result.result)
  ScreenshotEntry with origin, account and route (hscaffold.model.module.spec.screenshot.manifest.entry.entry)
  ScreenshotFile (hscaffold.module.spec.screenshot.file.file: staging, publish, discard)
  ScreenshotManifestFile (hscaffold.module.spec.screenshot.manifest.manifest: path, read, write)
  SESpecScreenshotUnwritable (hscaffold.module.spec.screenshot.exception)
  the SECapture* errors (hscaffold.module.spec.capture.exception)
  ExitCode (hscaffold.core.exception.enums)

### <a id="k07"></a>K07: Tests of the capture source read from T7.08's configuration and inventory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/capture/source/test_source.py`

**Done when:** `python3 -m py_compile tests/module/adoption/capture/source/test_source.py` succeeds. `uv run ruff check` on it passes. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `CaptureSource`. It is the one class of the capture that reads what T7.08 delivers: the `gui` section of the project's `harness.yaml` with `gui.adopt.*` (base URL, accounts), and the screen inventory T7.08 writes.

**T7.08 was not committed when this plan was written.** Before writing, read its merged code on `origin/develop` and use its real names and files to build the fixtures in `tmp_path`:
- `src/hscaffold/model/core/config/interface/adopt/`, including `account/config.py` and `account/enums.py`;
- `src/hscaffold/model/core/config/interface/gui/config.py`;
- `src/hscaffold/model/module/adoption/screen/inventory/` and `found/`;
- `src/hscaffold/module/adoption/screen/inventory/inventory.py`.

If T7.08 is still not merged, stop and report `blocked_by` T7.08 (TKT-19). Never invent its classes.

In one `TestCaptureSource` class, test that:
- with no `harness.yaml`, or one that declares no graphical interface, `interfaces()` is empty and `targets()` is empty (BR-F10-01);
- `interfaces()`, `settings()` (defaults when `gui.capture` is absent) and `folder()` (T3.11's default when `gui.screenshots` is absent) are read;
- `accounts()` gives (name, kind value) pairs in order, with None for an account with no kind, and `kind: real` kept as `real` so the guard can name it (criterion 3);
- `base_url()` gives `gui.adopt.base-url`;
- `targets()` gives one `ApplicationTarget` per screen and state of the inventory, with its route, its account and its interface;
- an unreadable `harness.yaml` or inventory raises `SEAdoptionCaptureSourceError`;
- no credential value is ever returned: set the environment variable a `credential-key` names to a known token and check it appears in no returned value (REQ-T08-03).

Specifications:
- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md
- FL-F10-02: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md
- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md
- BR-F10-01: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md
- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md
- E-F10-01: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md

Interface (the tests and the code meet on it): - hscaffold.module.adoption.capture.source.source:
  class CaptureSource:
    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None (root: the absolute folder of the adopted project, AdoptState.root)
    def interfaces(self) -> List[InterfaceConfig]: the gui.interfaces of the project's harness.yaml, read with the same file class and models T7.08's screen step uses. Gives [] when there is no harness.yaml or GuiConfig.is_declared is false.
    def settings(self) -> CaptureConfig: gui.capture, or CaptureConfig() with its defaults when absent.
    def folder(self) -> str: the screenshots folder relative to root, by the same rule as SpecScreenshots.screenshots_folder of hscaffold.module.spec.screenshot.screenshot (gui.screenshots folder, else T3.11's default).
    def accounts(self) -> List[Tuple[str, Optional[str]]]: (name, kind) of each account of gui.adopt.accounts, in order. kind is the declared value as a string, or None when the account declares none. Never a credential key's value.
    def base_url(self) -> str: gui.adopt.base-url.
    def targets(self) -> List[ApplicationTarget]: one per screen and state of T7.08's screen inventory, in inventory order. route is the screen's route, account is the account the inventory names for it or None, and interface is the interface the inventory names or else the first declared interface. Gives [] when there is no inventory.
    Raises SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception) when harness.yaml or the inventory exists but cannot be read or validated. The error is logged at ERROR with type(error).__name__ only.
- Types used: ApplicationTarget (hscaffold.model.module.adoption.capture.target.target: screen, route, state, account: Optional[str], interface), InterfaceConfig (hscaffold.model.core.config.interface.config), CaptureConfig (hscaffold.model.core.config.interface.capture.config), and T7.08's adopt configuration and screen inventory models, by their merged names.

### <a id="k08"></a>K08: Tests of the CAPTURE stage and the adopt capture step end to end

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/model/module/adoption/step/test_enums.py`
- `tests/module/adoption/capture/step/step/conftest.py`
- `tests/module/adoption/capture/step/step/helpers.py`
- `tests/module/adoption/capture/step/step/test_refusal.py`
- `tests/module/adoption/capture/step/step/test_capture.py`
- `tests/module/adoption/capture/step/step/test_secret.py`
- `tests/module/adoption/capture/step/step/test_cleanup.py`

**Done when:** `python3 -m py_compile` succeeds on the seven files. `uv run ruff check tests/module/adoption/capture/step tests/model/module/adoption/step` passes. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the step of `adopt` that photographs the running application, and of its stage.

In `tests/model/module/adoption/step/test_enums.py`, keep the existing tests. Add that `AdoptStage.CAPTURE` has the value `capture` and comes directly after the stage of T7.08's screen step. Check also that `AdoptStepRegistry()` finds `AdoptCaptureStep` for it, at `hscaffold.module.adoption.capture.step.step`.

**T7.08 was not committed when this plan was written.** Read its merged code on `origin/develop` before writing, and build the fixtures with its real names:
- `gui.adopt.*` in `src/hscaffold/model/core/config/interface/adopt/`;
- the screen inventory file and models in `src/hscaffold/model/module/adoption/screen/inventory/` and `src/hscaffold/module/adoption/screen/inventory/inventory.py`;
- the application start in `src/hscaffold/module/adoption/screen/application/`.

If T7.08 is still not merged, report `blocked_by` T7.08 and stop (TKT-19).

The sample application is static HTML written by `helpers.py` into `tmp_path / "app"`: three routes, and on demand a page showing `jane.doe@acme-corp.com`. It is served by a start command that runs `sys.executable -m http.server <free port> --directory <app>`. `helpers.py` also writes `harness.yaml` with one web interface, two devices and the themes light and dark, `gui.adopt` with the start command, base URL and test accounts whose credential keys name environment variables, and T7.08's inventory. Skip like `tests/module/spec/capture/browser/conftest.py` when Chromium is missing. Run each step through `asyncio.run(step.execute())`, built with `AdoptState(root=...)`, a `TerminalConsole` that captures its output, and the registry the other step tests use.

The test files:
- `test_capture.py` (`TestCapture`), criteria 1, 2 and 8 of TICKET.md: one PNG per screen, state, device and theme, each with an `origin: application` row in `gui-manifest.json`. A second run leaves every file byte-identical and the manifest unchanged. The hash of the application's folder is the same before and after. A project with no graphical interface or no inventory starts nothing, writes nothing and exits success (BR-F10-01).
- `test_refusal.py` (`TestRefusal`), criteria 3 and 4: an account with `kind: real`, or with no kind, gives exit code 2 (`ExitCode.USAGE`), names the account in the output, and starts no application: the port never answers and no process is left. A page with a real e-mail address saves no image of that page, names the page, the text and the account, and gives exit code 1. The screenshots taken before it stay.
- `test_secret.py` (`TestSecret`), criterion 5: with the credential environment variable set to a known password and token, neither appears in the console output, the log records (caplog), `gui-manifest.json` or any file written under the project.
- `test_cleanup.py` (`TestCleanup`), criteria 6 and 7: after success, failure or a cancelled run, no process of the start command and no Chromium launched by the run remains (check with `psutil` if it is a dependency, else `os.kill(pid, 0)` on the pids recorded). A route answering 404 is listed `not reached` with its cause, and no screen is invented. No staging file remains.

Specifications:
- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md
- FL-F10-02: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md
- BR-F10-01: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md
- BR-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md
- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md
- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md
- REQ-T12-06: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md
- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- D28: docs/specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md
- Repository layout: docs/specs/03-technical/repository-layout.md

No mocks, no async tests.

Interface (the tests and the code meet on it): - hscaffold.model.module.adoption.step.enums.AdoptStage (StrEnum, @unique) gains CAPTURE = "capture", placed directly after the member T7.08 adds for its screen step (the stage whose module is hscaffold.module.adoption.screen.step.step). Its docstring's Attributes gains "CAPTURE: Take the screenshots of the running application." Every other member, its value and its order are unchanged.
- hscaffold.module.adoption.capture.step.step:
  class AdoptCaptureStep(AdoptStep) (AdoptStep of hscaffold.module.adoption.step.step)
    STAGE: ClassVar[AdoptStage] = AdoptStage.CAPTURE
    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None
    attributes: results: List[ApplicationShotResult] (empty until perform ends), exit_code: ExitCode (inherited, ExitCode.SUCCESS by default)
    async def perform(self) -> None, in this order:
      1. source = CaptureSource(state.root). When source.interfaces() or source.targets() is empty: no application, no browser, no file, nothing printed, exit_code SUCCESS.
      2. CaptureAccountGuard().refuse_real(source.accounts()). On SEAdoptionCaptureRealAccountError: print its cause and action through the console, exit_code = ExitCode.USAGE, return before anything is started.
      3. shots = ApplicationShotPlan().shots(targets, interfaces, source.folder(), source.settings()). requests = [ApplicationRequestBuilder(state.root, source.base_url()).request(shot, its interface, source.settings())].
      4. Start the application with T7.08's application runnable, built through its factory (hscaffold.module.adoption.screen.application), signing in the way T7.08 does. If it fails to start, print T7.08's error cause and action and set exit_code to its EXIT_CODE.
      5. run = ApplicationCaptureRunFactory(state.root, source.folder(), shots, requests, source.base_url()).create(); await run.execute(). On SECaptureUnavailableError: print cause and action, exit_code = ExitCode.USAGE.
      6. In a finally block, the application is always closed, with its child processes, on success, failure, KeyboardInterrupt or asyncio.CancelledError (re-raised after the close).
      7. results = run.results; ApplicationCaptureReport(console).write_results(results); exit_code = run.exit_code (FAILURE when a page was refused or a shot failed).
      SEAdoptionCaptureSourceError: print cause and action, exit_code = ExitCode.FAILURE.
      No credential, page text or token is logged.
- Types used:
  AdoptState (hscaffold.model.module.adoption.state.state)
  TerminalConsole (hscaffold.core.terminal.output.console.console)
  Registry (hscaffold.extension.registry.registry)
  ExitCode (hscaffold.core.exception.enums)
  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result)
  CaptureSource (hscaffold.module.adoption.capture.source.source)
  CaptureAccountGuard (hscaffold.module.adoption.capture.account.account)
  ApplicationShotPlan (hscaffold.module.adoption.capture.plan.plan)
  ApplicationRequestBuilder (hscaffold.module.adoption.capture.request.request)
  ApplicationCaptureRunFactory (hscaffold.module.adoption.capture.run.factory.factory)
  ApplicationCaptureReport (hscaffold.module.adoption.capture.report.report)
  SEAdoptionCaptureRealAccountError and SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception)
  SECaptureUnavailableError (hscaffold.module.spec.capture.exception)
  AdoptStepRegistry (hscaffold.module.adoption.step.registry.registry)

### <a id="k09"></a>K09: Capture models: target, shot, result and outcome enum

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K13](#k13), [K14](#k14), [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/adoption/capture/__init__.py`
- `src/hscaffold/model/module/adoption/capture/enums.py`
- `src/hscaffold/model/module/adoption/capture/target/__init__.py`
- `src/hscaffold/model/module/adoption/capture/target/target.py`
- `src/hscaffold/model/module/adoption/capture/target/exception/__init__.py`
- `src/hscaffold/model/module/adoption/capture/target/exception/application_target_exceptions.py`
- `src/hscaffold/model/module/adoption/capture/shot/__init__.py`
- `src/hscaffold/model/module/adoption/capture/shot/shot.py`
- `src/hscaffold/model/module/adoption/capture/shot/exception/__init__.py`
- `src/hscaffold/model/module/adoption/capture/shot/exception/application_shot_exceptions.py`
- `src/hscaffold/model/module/adoption/capture/result/__init__.py`
- `src/hscaffold/model/module/adoption/capture/result/result.py`
- `src/hscaffold/model/module/adoption/capture/result/exception/__init__.py`
- `src/hscaffold/model/module/adoption/capture/result/exception/application_shot_result_exceptions.py`

**Done when:** `uv run pytest tests/model/module/adoption/capture -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/module/adoption/capture` and `uv run mypy src/hscaffold/model/module/adoption/capture` pass.

**Brief:**

Create the Pydantic models of the capture of a running application, so that the tests of K01 pass.

Models (D37):
- they import only `hscaffold.model` and `hscaffold.core.exception`, and never log;
- no `@classmethod`;
- validators `validate_<field>` with `mode="before"`, each raising its own exception with a message `Invalid <field>: {value!r}.` then `Must ...` (the exception-and-log-messages skill);
- `Attributes:` lists every field and `model_config`.

Model the shape on `src/hscaffold/model/module/spec/screenshot/screenshot.py` (path checks, kebab aliases, frozen) and its exception package. Each `exception/__init__.py` re-exports a sorted `__all__`. Each grouped exceptions file opens with its `SEInvalid<Model>Exception`, the others sorted by name. Enum members are listed under `Attributes:`.

Specifications:
- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md
- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md
- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md
- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md

Interface (the tests and the code meet on it): Package hscaffold.model.module.adoption.capture. Every model is a pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), populate_by_name=True). Every field has Field(description=...) and a @field_validator(&lt;field>, mode="before") named validate_&lt;field> that raises the field's own exception. Strings are stripped and an empty string is refused. None becomes the default where the field has one. A bool is refused where a string or enum is expected. Every exception is built as Exc(cause: str, action: str), e.g. Exc(f"Invalid route: {value!r}.", "Must start with /."). The exceptions derive from SEInvalidModelException of hscaffold.core.exception.base_exceptions.

- hscaffold.model.module.adoption.capture.enums:
  @unique class ApplicationShotOutcome(StrEnum): FAILED = "failed"; NOT_CAPTURED = "not-captured"; NOT_REACHED = "not-reached"; REFUSED = "refused"; TAKEN = "taken"; UNCHANGED = "unchanged".

- hscaffold.model.module.adoption.capture.target.target: class ApplicationTarget(BaseModel). One screen and state of the running application to photograph.
  screen: str (the screen's name in T7.08's inventory, non-empty)
  route: str (non-empty, starts with "/")
  state: str (non-empty)
  account: Optional[str] = None (the name of the test account to sign in with, non-empty when given)
  interface: str (the name of the gui interface, non-empty)
  Exceptions are in target/exception/application_target_exceptions.py and re-exported in a sorted __all__ by hscaffold.model.module.adoption.capture.target.exception: SEInvalidApplicationTargetException(SEInvalidModelException); SEApplicationTargetInvalidAccount, SEApplicationTargetInvalidInterface, SEApplicationTargetInvalidRoute, SEApplicationTargetInvalidScreen and SEApplicationTargetInvalidState, each a subclass of SEInvalidApplicationTargetException.

- hscaffold.model.module.adoption.capture.shot.shot: class ApplicationShot(BaseModel). One PNG to take of the running application.
  SOURCES_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
  path: str (relative path with forward slashes, ending in ".png"; refused: a leading "/", a drive letter, a backslash, a ".." segment)
  screen: str; route: str (starts with "/"); state: str
  account: Optional[str] = None
  interface: str; device: str; theme: str (all non-empty)
  sources: str (matches SOURCES_PATTERN)
  Exceptions are in shot/exception/application_shot_exceptions.py and re-exported by hscaffold.model.module.adoption.capture.shot.exception: SEInvalidApplicationShotException(SEInvalidModelException); SEApplicationShotInvalidAccount, SEApplicationShotInvalidDevice, SEApplicationShotInvalidInterface, SEApplicationShotInvalidPath, SEApplicationShotInvalidRoute, SEApplicationShotInvalidScreen, SEApplicationShotInvalidSources, SEApplicationShotInvalidState and SEApplicationShotInvalidTheme, each a subclass of SEInvalidApplicationShotException.

- hscaffold.model.module.adoption.capture.result.result: class ApplicationShotResult(BaseModel). What a run did with one shot.
  path: str; screen: str; route: str (starts with "/"); state: str
  account: Optional[str] = None
  device: str; theme: str
  outcome: ApplicationShotOutcome (the enum or its value; anything else is refused)
  cause: Optional[str] = None (non-empty when given)
  @model_validator(mode="after") validate_cause: raises SEApplicationShotResultInvalidCause when outcome is neither TAKEN nor UNCHANGED and cause is None.
  Exceptions are in result/exception/application_shot_result_exceptions.py and re-exported by hscaffold.model.module.adoption.capture.result.exception: SEInvalidApplicationShotResultException(SEInvalidModelException); SEApplicationShotResultInvalidAccount, SEApplicationShotResultInvalidCause, SEApplicationShotResultInvalidDevice, SEApplicationShotResultInvalidOutcome, SEApplicationShotResultInvalidPath, SEApplicationShotResultInvalidRoute, SEApplicationShotResultInvalidScreen, SEApplicationShotResultInvalidState and SEApplicationShotResultInvalidTheme, each a subclass of SEInvalidApplicationShotResultException.

### <a id="k10"></a>K10: Origin, account and route in a screenshot manifest entry

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K16](#k16), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/screenshot/manifest/entry/entry.py`
- `src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/__init__.py`
- `src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/screenshot_entry_exceptions.py`

**Done when:** `uv run pytest tests/model/module/spec/screenshot tests/module/spec/screenshot tests/module/spec/freshness -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/module/spec/screenshot` and `uv run mypy src/hscaffold/model/module/spec/screenshot` pass.

**Brief:**

Add the fields `origin`, `account` and `route` to T3.11's `ScreenshotEntry`, so that a row of `gui-manifest.json` says whether it pictures a mock-up or the running application, and with which test account and route (E-F10-04, UC-F10-07 step 6). The tests of K02 must pass.

Follow the existing validators of the file. Add the three exceptions to the grouped file in name order after the base, and to the sorted `__all__`. Update the class's `Attributes:`. Change no other field or behaviour: T3.11's mock-up rows keep the default `origin` `mock-up`.

Then run T3.11's and T3.12's tests, which read manifests: `tests/model/module/spec`, `tests/module/spec/screenshot` and `tests/module/spec/freshness`. If one outside your files fails because of the new keys, report it in `blocked_by` and never change it (TKT-19).

Specifications:
- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md
- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md
- BR-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md
- REQ-T12-06: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md

Interface (the tests and the code meet on it): hscaffold.model.module.spec.screenshot.manifest.entry.entry.ScreenshotEntry (T3.11) keeps every existing field, validator and exception. It gains three fields, declared after `system`:
  origin: CaptureOrigin = CaptureOrigin.MOCK_UP (CaptureOrigin of hscaffold.model.module.spec.capture.enums; accepts the enum or its value "mock-up"/"application"; None becomes MOCK_UP; anything else raises SEScreenshotEntryInvalidOrigin; validator validate_origin)
  account: Optional[str] = None (the test account's name; stripped; empty or non-string raises SEScreenshotEntryInvalidAccount; validator validate_account)
  route: Optional[str] = None (the application's route; stripped; must start with "/", else SEScreenshotEntryInvalidRoute; validator validate_route)
  @model_validator(mode="after") validate_origin_fields: with origin MOCK_UP, an account raises SEScreenshotEntryInvalidAccount and a route raises SEScreenshotEntryInvalidRoute.
  Serialised keys (by_alias): "origin", "account", "route".
New exceptions in hscaffold/model/module/spec/screenshot/manifest/entry/exception/screenshot_entry_exceptions.py, each a subclass of SEInvalidScreenshotEntryException, sorted by name after the base class and built as Exc(cause: str, action: str): SEScreenshotEntryInvalidAccount, SEScreenshotEntryInvalidOrigin, SEScreenshotEntryInvalidRoute. They are re-exported, with the existing ones, in the sorted __all__ of hscaffold.model.module.spec.screenshot.manifest.entry.exception.
ScreenshotManifest, ScreenshotManifestFile and their methods are unchanged (render sorts the entries by path and dumps by alias).

### <a id="k11"></a>K11: The CAPTURE stage of adopt

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K08](#k08) | [K18](#k18), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/adoption/step/enums.py`

**Done when:** `uv run pytest tests/model/module/adoption/step/test_enums.py -n 2 -k "not registry"` passes, as do `uv run pytest tests/module/adoption/step tests/module/adoption/flow -n 2` and `uv run pytest tests/convention -n 2`.

**Brief:**

Add the member `CAPTURE = "capture"` to `AdoptStage`, so that the registry of steps of T7.01 (`src/hscaffold/module/adoption/step/registry/registry.py`) finds the capture step at `hscaffold.module.adoption.capture.step.step` and runs it after the screens are found.

T7.08, a prerequisite merged before this ticket runs, adds its own member for its screen step to this file. Put `CAPTURE` directly after that member, and add its line to `Attributes:`. Keep every other member, value and order. If T7.08's member is not on `origin/develop`, report `blocked_by` T7.08.

The registry's Notes say the members' order is the steps' order (FL-F2-01).

Specifications:
- UC-F10-07 (trigger: `hscaffold adopt` after the screens are found): docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md
- FL-F10-02: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md
- Repository layout: docs/specs/03-technical/repository-layout.md

The registry test of K08 needs the step of K18, so only the enum tests are this task's gate.

Interface (the tests and the code meet on it): - hscaffold.model.module.adoption.step.enums.AdoptStage (StrEnum, @unique) gains CAPTURE = "capture", placed directly after the member T7.08 adds for its screen step (the stage whose module is hscaffold.module.adoption.screen.step.step). Its docstring's Attributes gains "CAPTURE: Take the screenshots of the running application." Every other member, its value and its order are unchanged.
- hscaffold.module.adoption.capture.step.step:
  class AdoptCaptureStep(AdoptStep) (AdoptStep of hscaffold.module.adoption.step.step)
    STAGE: ClassVar[AdoptStage] = AdoptStage.CAPTURE
    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None
    attributes: results: List[ApplicationShotResult] (empty until perform ends), exit_code: ExitCode (inherited, ExitCode.SUCCESS by default)
    async def perform(self) -> None, in this order:
      1. source = CaptureSource(state.root). When source.interfaces() or source.targets() is empty: no application, no browser, no file, nothing printed, exit_code SUCCESS.
      2. CaptureAccountGuard().refuse_real(source.accounts()). On SEAdoptionCaptureRealAccountError: print its cause and action through the console, exit_code = ExitCode.USAGE, return before anything is started.
      3. shots = ApplicationShotPlan().shots(targets, interfaces, source.folder(), source.settings()). requests = [ApplicationRequestBuilder(state.root, source.base_url()).request(shot, its interface, source.settings())].
      4. Start the application with T7.08's application runnable, built through its factory (hscaffold.module.adoption.screen.application), signing in the way T7.08 does. If it fails to start, print T7.08's error cause and action and set exit_code to its EXIT_CODE.
      5. run = ApplicationCaptureRunFactory(state.root, source.folder(), shots, requests, source.base_url()).create(); await run.execute(). On SECaptureUnavailableError: print cause and action, exit_code = ExitCode.USAGE.
      6. In a finally block, the application is always closed, with its child processes, on success, failure, KeyboardInterrupt or asyncio.CancelledError (re-raised after the close).
      7. results = run.results; ApplicationCaptureReport(console).write_results(results); exit_code = run.exit_code (FAILURE when a page was refused or a shot failed).
      SEAdoptionCaptureSourceError: print cause and action, exit_code = ExitCode.FAILURE.
      No credential, page text or token is logged.
- Types used:
  AdoptState (hscaffold.model.module.adoption.state.state)
  TerminalConsole (hscaffold.core.terminal.output.console.console)
  Registry (hscaffold.extension.registry.registry)
  ExitCode (hscaffold.core.exception.enums)
  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result)
  CaptureSource (hscaffold.module.adoption.capture.source.source)
  CaptureAccountGuard (hscaffold.module.adoption.capture.account.account)
  ApplicationShotPlan (hscaffold.module.adoption.capture.plan.plan)
  ApplicationRequestBuilder (hscaffold.module.adoption.capture.request.request)
  ApplicationCaptureRunFactory (hscaffold.module.adoption.capture.run.factory.factory)
  ApplicationCaptureReport (hscaffold.module.adoption.capture.report.report)
  SEAdoptionCaptureRealAccountError and SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception)
  SECaptureUnavailableError (hscaffold.module.spec.capture.exception)
  AdoptStepRegistry (hscaffold.module.adoption.step.registry.registry)

### <a id="k12"></a>K12: Capture errors and the test-account guard

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K13](#k13), [K16](#k16), [K17](#k17), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/capture/__init__.py`
- `src/hscaffold/module/adoption/capture/exception/__init__.py`
- `src/hscaffold/module/adoption/capture/exception/adoption_capture_errors.py`
- `src/hscaffold/module/adoption/capture/account/__init__.py`
- `src/hscaffold/module/adoption/capture/account/account.py`

**Done when:** `uv run pytest tests/module/adoption/capture/exception tests/module/adoption/capture/account -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/adoption/capture` and `uv run mypy src/hscaffold/module/adoption/capture` pass.

**Brief:**

Create the package `hscaffold.module.adoption.capture`, its error family, and `CaptureAccountGuard`. The guard refuses to start a capture with any account not declared `kind: test`, and names each one (BR-F10-06, UC-F10-07 error flow 2b). The tests of K03 must pass.

The error family follows `src/hscaffold/module/adoption/exception/adoption_errors.py`: one family per file, the base first, a docstring and `EXIT_CODE` per class, re-exported in a sorted `__all__`.

The guard:
- stores its own logger (`self.logger = logger if logger else getLogger(__name__)`);
- logs at DEBUG how many accounts it judges;
- logs at ERROR, just before the raise, the count of refused accounts;
- never logs or prints a credential key or a secret (REQ-T08-03).

The message has one sentence per line, the first ending with `# noqa: E501` (the exception-and-log-messages skill). Banners, Google docstrings, `Optional`, `List` and `Tuple` come from `typing`.

Specifications:
- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md
- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md
- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md

Interface (the tests and the code meet on it): - hscaffold.module.adoption.capture.exception re-exports, in a sorted __all__, the classes of hscaffold/module/adoption/capture/exception/adoption_capture_errors.py. Each is built as Exc(cause: str, action: str) and keeps .cause and .action like every SEError:
  class SEAdoptionCaptureError(SEAdoptionError) (SEAdoptionError of hscaffold.module.adoption.exception): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  class SEAdoptionCaptureRealAccountError(SEAdoptionCaptureError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE
  class SEAdoptionCaptureSourceError(SEAdoptionCaptureError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  (ExitCode of hscaffold.core.exception.enums)

- hscaffold.module.adoption.capture.account.account:
  class CaptureAccountGuard:
    TEST_KIND: ClassVar[str] = "test"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def refuse_real(self, accounts: Sequence[Tuple[str, Optional[str]]]) -> None
      accounts: (name, kind) pairs, where kind is the declared value or None when the account has no kind.
      Returns None for an empty sequence or when every kind equals TEST_KIND exactly.
      Raises SEAdoptionCaptureRealAccountError when any kind is not TEST_KIND (None, "real", any other). The cause names every such account in input order, one sentence per account, e.g. "The account clerk-real is not a test account." The action asks to declare it kind: test or remove it. The error is logged at ERROR before the raise, naming the count only.

### <a id="k15"></a>K15: Browser capture of a running application and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/capture/browser/__init__.py`
- `src/hscaffold/module/adoption/capture/browser/browser.py`
- `src/hscaffold/module/adoption/capture/browser/factory/__init__.py`
- `src/hscaffold/module/adoption/capture/browser/factory/factory.py`

**Done when:** `uv run pytest tests/module/adoption/capture/browser -n 2` passes. `uv run pytest tests/module/spec/capture -n 2` still passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/adoption/capture/browser` and `uv run mypy src/hscaffold/module/adoption/capture/browser` pass.

**Brief:**

Write `ApplicationBrowserCapture`, the capture interface I-T12-01 for the `application` origin, with its factory. The tests of K05 must pass.

Subclass T3.11's `BrowserCapture` (`src/hscaffold/module/spec/capture/browser/browser.py`). Keep its context options (device, mobile emulation, theme, locale, timezone, fixed clock, seeded random, no animation), `initialize` and `close`. Override only:
- `capabilities`, which gives the `application` origin;
- the private helpers that decide which requests pass (the base URL's scheme, host and port, plus `LOCAL_SCHEMES`), open an http(s) URL with its response status, and refuse a page with personal data;
- `capture`, which drops the file-target check and keeps the same `CaptureResult`.

On refusal:
- keep the `PrivacyScan` findings in `refusals[request.output]`;
- write no file;
- name the address, the kind and the text in the cause, never in a log (BR-F10-06, UC-F10-07 5a).

Log error types only (`type(error).__name__`), at ERROR just before each raise and WARNING for each blocked request. Never log a page's content (REQ-T08-03).

The factory subclasses `RunnableFactory[ApplicationBrowserCapture]` like `BrowserCaptureFactory`, and passes no logger. Follow the class layout of AGENT.md: banners, sync before async in each section, Google docstrings with `Raises:`, and no `|` unions.

Specifications:
- I-T12-01: docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md
- REQ-T12-02: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md
- REQ-T12-03: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md
- REQ-T12-04: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md
- REQ-T12-05: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md
- REQ-T12-06: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md
- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md
- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md
- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md

Interface (the tests and the code meet on it): - hscaffold.module.adoption.capture.browser.browser:
  class ApplicationBrowserCapture(BrowserCapture) (BrowserCapture of hscaffold.module.spec.capture.browser.browser, itself a Capture and an AsyncRunnable)
    REFUSED_ACTION: ClassVar[str] = "Load test data only in the application's test environment, then run the capture again."
    def __init__(self, requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None
    attributes: base_url: str; refusals: Dict[str, List[PrivacyFinding]] (by request.output, the findings of each refused page; empty at first); plus those of BrowserCapture (requests, limit, outcomes, executable, playwright, browser).
    def capabilities(self) -> CaptureCapabilities: version_major=Capture.VERSION_MAJOR, version_minor=Capture.VERSION_MINOR, kinds=[DESKTOP, MOBILE, WEB], engines=[BROWSER, ELECTRON, TAURI], origins=[CaptureOrigin.APPLICATION], features=[].
    async def initialize(self) -> None and async def close(self) -> None: inherited from BrowserCapture. close never raises and is safe after a partial initialize and twice.
    async def capture(self, request: CaptureRequest) -> CaptureResult:
      - Raises SECaptureUnsupportedInterfaceError when capabilities().fits(kind, engine, origin) is false (a mock-up origin, a native toolkit).
      - Raises SECaptureUnavailableError when the browser is not launched.
      - Opens request.target, an http or https URL, in a new context with BrowserCapture's device, theme, locale, timezone, fixed clock, seeded random and animation-free style. A request whose scheme, host and port equal base_url's, or whose scheme is in LOCAL_SCHEMES, goes through. Any other is aborted and listed in CaptureResult.blocked_requests.
      - Raises SECaptureTargetUnreachableError when the address does not answer (connection refused, DNS failure).
      - Raises SECaptureStateNotReachedError when the main response is missing or has a status of 400 or more. The cause names the status and the address.
      - Raises SECaptureTimeoutError when the page does not settle within request.timeout_s.
      - Raises SECaptureRefusedError when PrivacyScan().scan(await page.content()) (hscaffold.module.spec.mockup.privacy.privacy) finds anything. No file is left at request.output, refusals[request.output] holds the findings, the cause names the address, the kind and the text of the first finding, and the action is REFUSED_ACTION. The text is never logged.
      - Otherwise writes the PNG at request.output and returns the CaptureResult as BrowserCapture does (output, width_px, height_px, digest "sha256:...", browser, system, duration_ms, blocked_requests, warnings).
      - The partial file is removed on any failure.
- hscaffold.module.adoption.capture.browser.factory.factory:
  class ApplicationBrowserCaptureFactory(RunnableFactory[ApplicationBrowserCapture]) (RunnableFactory of hscaffold.core.runnable.factory.factory)
    def __init__(self, requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None
    def create(self) -> ApplicationBrowserCapture (a new, not-initialised capture over those values; passes no logger)
- Types used: CaptureRequest and CaptureResult (hscaffold.model.module.spec.capture.request.request, .result.result), CaptureCapabilities (hscaffold.model.module.spec.capture.capability.capability), CaptureOrigin (hscaffold.model.module.spec.capture.enums), InterfaceKind and InterfaceEngine (hscaffold.model.core.config.interface.enums), PrivacyFinding (hscaffold.model.module.spec.mockup.privacy.finding.finding), and the errors SECaptureRefusedError, SECaptureStateNotReachedError, SECaptureTargetUnreachableError, SECaptureTimeoutError, SECaptureUnavailableError and SECaptureUnsupportedInterfaceError of hscaffold.module.spec.capture.exception.

### <a id="k13"></a>K13: Shot plan and capture request builder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K09](#k09), [K12](#k12) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/capture/plan/__init__.py`
- `src/hscaffold/module/adoption/capture/plan/plan.py`
- `src/hscaffold/module/adoption/capture/request/__init__.py`
- `src/hscaffold/module/adoption/capture/request/request.py`

**Done when:** `uv run pytest tests/module/adoption/capture/plan tests/module/adoption/capture/request -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check` and `uv run mypy` on `src/hscaffold/module/adoption/capture/plan` and `src/hscaffold/module/adoption/capture/request` pass.

**Brief:**

Write `ApplicationShotPlan`, which turns the targets found into one shot per screen, state, device and theme, with a stable path and a sources digest. Write `ApplicationRequestBuilder`, which turns a shot into T3.11's `CaptureRequest` with the `application` origin and a staging output beside the PNG.

Model both on `_request` and `screenshot_targets` of `src/hscaffold/module/spec/screenshot/screenshot.py`. Each class stores its own logger and logs:
- DEBUG for decisions: filters, skipped targets, a duplicate path;
- INFO for the count of shots built;
- ERROR just before raising `SEAdoptionCaptureSourceError`.

There is no module-level code. Constants are ClassVars listed under `Attributes:`. Match the interface exactly. The tests of `test_plan.py` and `test_request.py` from K04 must pass. `test_report.py` is K14's.

Specifications:
- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md
- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md
- REQ-T12-02: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md
- REQ-T12-05: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md
- REQ-T12-06: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md
- I-T12-01: docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md

Interface (the tests and the code meet on it): - hscaffold.module.adoption.capture.plan.plan:
  class ApplicationShotPlan:
    OWNER: ClassVar[str] = "application"
    def __init__(self, screen: Optional[str] = None, device: Optional[str] = None, theme: Optional[str] = None, logger: Optional[Logger] = None) -> None (filters: only this screen (compared with ApplicationTarget.screen), device name, theme)
    def stem(self, name: str) -> str: lowercases the name and turns each run of characters other than a-z and 0-9 into one "-", trimmed of "-" at both ends. Gives "screen" when nothing is left.
    def sources(self, target: ApplicationTarget, device: DeviceConfig, theme: str, capture: CaptureConfig) -> str: "sha256:" + the hex SHA-256 of json.dumps(sort_keys=True) of {route, state, account, interface, device: device.model_dump(mode="json"), theme, locale, timezone, clock}. The same inputs always give the same digest.
    def shots(self, targets: Sequence[ApplicationTarget], interfaces: Sequence[InterfaceConfig], folder: str, capture: CaptureConfig) -> List[ApplicationShot]: one ApplicationShot per target, per device of the InterfaceConfig whose name equals target.interface (interface.devices order), per theme (interface.themes order). Targets with no such interface are left out, and the filters apply. path = f"{folder.rstrip('/')}/{OWNER}/" + (f"{account}/" if account else "") + f"{stem(screen)}-{stem(state)}-{device.name}-{theme}.png". Shots are ordered by target, then device, then theme. A duplicate path keeps the first.
- hscaffold.module.adoption.capture.request.request:
  class ApplicationRequestBuilder:
    def __init__(self, root: Path, base_url: str, logger: Optional[Logger] = None) -> None
    def target(self, route: str) -> str: base_url.rstrip("/") + route.
    def request(self, shot: ApplicationShot, interface: InterfaceConfig, capture: CaptureConfig) -> CaptureRequest: interface=interface.name, kind=interface.kind, engine=interface.engine or InterfaceEngine.BROWSER, origin=CaptureOrigin.APPLICATION, target=self.target(shot.route), screen=shot.screen, state=shot.state, device=the DeviceConfig of interface.devices whose name equals shot.device, theme=shot.theme, locale=capture.locale, timezone=capture.timezone, clock=capture.clock, timeout_s=capture.timeout_s, output=str(ScreenshotFile().staging(root / shot.path)). Raises SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception) when no device of the interface has that name.
- hscaffold.module.adoption.capture.report.report:
  class ApplicationCaptureReport:
    ORIGIN: ClassVar[str] = "application"
    LABELS: ClassVar[Dict[ApplicationShotOutcome, str]] = {TAKEN: "taken", UNCHANGED: "unchanged", FAILED: "failed", NOT_REACHED: "not reached", REFUSED: "refused", NOT_CAPTURED: "not captured"}
    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    def describe(self, result: ApplicationShotResult) -> str: f"{LABELS[outcome]}: {path} (origin {ORIGIN}, account {account or 'none'})" + (f". {cause}" if cause else "").
    def summary(self, results: Sequence[ApplicationShotResult]) -> str: "Screenshots of the application: {n} taken, {n} unchanged, {n} failed, {n} not reached, {n} refused, {n} not captured."
    def write_results(self, results: Sequence[ApplicationShotResult]) -> None: writes summary(results), then describe(result) for each result whose outcome is neither TAKEN nor UNCHANGED, in order, through the console.
- Types used:
  ApplicationTarget (hscaffold.model.module.adoption.capture.target.target: screen, route, state, account: Optional[str], interface)
  ApplicationShot (hscaffold.model.module.adoption.capture.shot.shot: path, screen, route, state, account, interface, device, theme, sources)
  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result: path, screen, route, state, account, device, theme, outcome, cause)
  ApplicationShotOutcome (hscaffold.model.module.adoption.capture.enums)
  InterfaceConfig (hscaffold.model.core.config.interface.config)
  DeviceConfig (hscaffold.model.core.config.interface.device.config)
  CaptureConfig (hscaffold.model.core.config.interface.capture.config)
  InterfaceEngine (hscaffold.model.core.config.interface.enums)
  CaptureOrigin (hscaffold.model.module.spec.capture.enums)
  CaptureRequest (hscaffold.model.module.spec.capture.request.request)
  ScreenshotFile (hscaffold.module.spec.screenshot.file.file)
  TerminalConsole (hscaffold.core.terminal.output.console.console)

### <a id="k14"></a>K14: Terminal report of the application screenshots

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K09](#k09) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/capture/report/__init__.py`
- `src/hscaffold/module/adoption/capture/report/report.py`

**Done when:** `uv run pytest tests/module/adoption/capture/report -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/adoption/capture/report` and `uv run mypy src/hscaffold/module/adoption/capture/report` pass.

**Brief:**

Write `ApplicationCaptureReport`, which prints S-F10-01 for the application screenshots: the counts of shots taken, unchanged, failed, not reached, refused and not captured, then one line per shot that was not taken or unchanged, with its path, the origin `application`, its account and its cause.

Use `TerminalConsole` the way `src/hscaffold/module/spec/screenshot/report/report.py` does. The class:
- stores its own logger;
- logs at INFO how many lines it wrote;
- never logs a cause, which may quote a page's text;
- never writes a credential (REQ-T08-03).

Match the interface exactly. The tests in `tests/module/adoption/capture/report/test_report.py` from K04 must pass. The plan and request tests are K13's.

Specifications:
- S-F10-01: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md
- UC-F10-07 (step 7): docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md
- REQ-T12-07 (criterion 6, not reached): docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md
- I-T12-01: docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md

Interface (the tests and the code meet on it): - hscaffold.module.adoption.capture.plan.plan:
  class ApplicationShotPlan:
    OWNER: ClassVar[str] = "application"
    def __init__(self, screen: Optional[str] = None, device: Optional[str] = None, theme: Optional[str] = None, logger: Optional[Logger] = None) -> None (filters: only this screen (compared with ApplicationTarget.screen), device name, theme)
    def stem(self, name: str) -> str: lowercases the name and turns each run of characters other than a-z and 0-9 into one "-", trimmed of "-" at both ends. Gives "screen" when nothing is left.
    def sources(self, target: ApplicationTarget, device: DeviceConfig, theme: str, capture: CaptureConfig) -> str: "sha256:" + the hex SHA-256 of json.dumps(sort_keys=True) of {route, state, account, interface, device: device.model_dump(mode="json"), theme, locale, timezone, clock}. The same inputs always give the same digest.
    def shots(self, targets: Sequence[ApplicationTarget], interfaces: Sequence[InterfaceConfig], folder: str, capture: CaptureConfig) -> List[ApplicationShot]: one ApplicationShot per target, per device of the InterfaceConfig whose name equals target.interface (interface.devices order), per theme (interface.themes order). Targets with no such interface are left out, and the filters apply. path = f"{folder.rstrip('/')}/{OWNER}/" + (f"{account}/" if account else "") + f"{stem(screen)}-{stem(state)}-{device.name}-{theme}.png". Shots are ordered by target, then device, then theme. A duplicate path keeps the first.
- hscaffold.module.adoption.capture.request.request:
  class ApplicationRequestBuilder:
    def __init__(self, root: Path, base_url: str, logger: Optional[Logger] = None) -> None
    def target(self, route: str) -> str: base_url.rstrip("/") + route.
    def request(self, shot: ApplicationShot, interface: InterfaceConfig, capture: CaptureConfig) -> CaptureRequest: interface=interface.name, kind=interface.kind, engine=interface.engine or InterfaceEngine.BROWSER, origin=CaptureOrigin.APPLICATION, target=self.target(shot.route), screen=shot.screen, state=shot.state, device=the DeviceConfig of interface.devices whose name equals shot.device, theme=shot.theme, locale=capture.locale, timezone=capture.timezone, clock=capture.clock, timeout_s=capture.timeout_s, output=str(ScreenshotFile().staging(root / shot.path)). Raises SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception) when no device of the interface has that name.
- hscaffold.module.adoption.capture.report.report:
  class ApplicationCaptureReport:
    ORIGIN: ClassVar[str] = "application"
    LABELS: ClassVar[Dict[ApplicationShotOutcome, str]] = {TAKEN: "taken", UNCHANGED: "unchanged", FAILED: "failed", NOT_REACHED: "not reached", REFUSED: "refused", NOT_CAPTURED: "not captured"}
    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    def describe(self, result: ApplicationShotResult) -> str: f"{LABELS[outcome]}: {path} (origin {ORIGIN}, account {account or 'none'})" + (f". {cause}" if cause else "").
    def summary(self, results: Sequence[ApplicationShotResult]) -> str: "Screenshots of the application: {n} taken, {n} unchanged, {n} failed, {n} not reached, {n} refused, {n} not captured."
    def write_results(self, results: Sequence[ApplicationShotResult]) -> None: writes summary(results), then describe(result) for each result whose outcome is neither TAKEN nor UNCHANGED, in order, through the console.
- Types used:
  ApplicationTarget (hscaffold.model.module.adoption.capture.target.target: screen, route, state, account: Optional[str], interface)
  ApplicationShot (hscaffold.model.module.adoption.capture.shot.shot: path, screen, route, state, account, interface, device, theme, sources)
  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result: path, screen, route, state, account, device, theme, outcome, cause)
  ApplicationShotOutcome (hscaffold.model.module.adoption.capture.enums)
  InterfaceConfig (hscaffold.model.core.config.interface.config)
  DeviceConfig (hscaffold.model.core.config.interface.device.config)
  CaptureConfig (hscaffold.model.core.config.interface.capture.config)
  InterfaceEngine (hscaffold.model.core.config.interface.enums)
  CaptureOrigin (hscaffold.model.module.spec.capture.enums)
  CaptureRequest (hscaffold.model.module.spec.capture.request.request)
  ScreenshotFile (hscaffold.module.spec.screenshot.file.file)
  TerminalConsole (hscaffold.core.terminal.output.console.console)

### <a id="k16"></a>K16: Capture run and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K09](#k09), [K10](#k10), [K12](#k12), [K15](#k15) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/capture/run/__init__.py`
- `src/hscaffold/module/adoption/capture/run/run.py`
- `src/hscaffold/module/adoption/capture/run/factory/__init__.py`
- `src/hscaffold/module/adoption/capture/run/factory/factory.py`

**Done when:** `uv run pytest tests/module/adoption/capture/run -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/adoption/capture/run` and `uv run mypy src/hscaffold/module/adoption/capture/run` pass.

**Brief:**

Write `ApplicationCaptureRun`, the `AsyncRunnable` that captures the shots one after the other, and its factory. The tests of K06 must pass.

The run:
- publishes each PNG from its staging file, so an unchanged page leaves the file untouched (REQ-T12-06, BR-F10-04);
- turns each capture error into an `ApplicationShotResult`;
- stops at the first refused page (BR-F10-06, REQ-T12-07 criterion 5);
- writes the manifest rows with `origin: application`, the account and the route (E-F10-04);
- always closes the capture and removes its staging files (NFR-REL-08).

Reuse T3.11's `ScreenshotFile` and `ScreenshotManifestFile` (`src/hscaffold/module/spec/screenshot/`) as `SpecScreenshots._settle` does. Branch on the error types with `match`/`case`.

Follow the lifecycle of AGENT.md: `initialize`, `run` and `close` take no arguments, results are read from attributes, and the capture is built only through a factory. Logging:
- the class stores its own logger;
- INFO for the counts by outcome;
- WARNING for each shot not taken, with the error type only;
- ERROR before a re-raise;
- never a cause or a page's text, which may quote personal data (REQ-T08-03).

The factory subclasses `RunnableFactory[ApplicationCaptureRun]` and passes no logger.

Specifications:
- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md
- REQ-T12-06: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md
- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md
- BR-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md
- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md
- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md
- I-T12-01: docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md

Interface (the tests and the code meet on it): - hscaffold.module.adoption.capture.run.run:
  class ApplicationCaptureRun(AsyncRunnable) (AsyncRunnable of hscaffold.core.runnable.asynchronous)
    STOPPED_CAUSE: ClassVar[str] = "Not captured: the run stopped at a page with real-looking personal data."
    def __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, factory: Optional[RunnableFactory[Capture]] = None, logger: Optional[Logger] = None) -> None
      root: the project folder. folder: the screenshots folder, relative to root. shots and requests: in the same order, one request per shot, with request.output the staging file ScreenshotFile().staging(root / shot.path). factory: builds the capture; ApplicationBrowserCaptureFactory(requests, base_url, executable) of hscaffold.module.adoption.capture.browser.factory.factory when None.
    attributes: root, folder, shots: List[ApplicationShot], requests: List[CaptureRequest], base_url, results: List[ApplicationShotResult] (one per shot, in order, filled by run), exit_code: ExitCode (ExitCode.SUCCESS until run sets it), capture: Optional[Capture] (None until initialize).
    async def initialize(self) -> None: builds the capture through the factory and awaits its initialize(). SECaptureUnavailableError propagates.
    async def run(self) -> None: captures the requests one after the other with await self.capture.capture(request):
      - CaptureResult: ScreenshotFile().publish(staging, root / shot.path) gives TAKEN when written and UNCHANGED when the bytes were the same. Either way a ScreenshotEntry is kept with path, screen, state, persona=None, device, theme, sources=shot.sources, width_px, height_px, digest, browser and system from the result, origin=CaptureOrigin.APPLICATION, account=shot.account and route=shot.route. An SESpecScreenshotUnwritable gives FAILED with its cause.
      - SECaptureRefusedError: the staging file is discarded. REFUSED with cause = error.cause + f" Account: {shot.account or 'none'}." Every later shot is NOT_CAPTURED with STOPPED_CAUSE and is not captured. exit_code is ExitCode.FAILURE.
      - SECaptureStateNotReachedError or SECaptureTargetUnreachableError: NOT_REACHED with error.cause. The run goes on.
      - SECaptureUnsupportedInterfaceError: NOT_CAPTURED with error.cause. The run goes on.
      - SECaptureTimeoutError or any other SECaptureError: FAILED with error.cause. The run goes on and exit_code is ExitCode.FAILURE.
      - SECaptureUnavailableError: propagates.
      Then, when at least one entry was kept: manifest = ScreenshotManifestFile().path(root / folder); ScreenshotManifestFile().write(manifest, read(manifest).with_entries(kept)). A write that changes nothing leaves the file untouched.
    async def close(self) -> None: awaits capture.close() when a capture exists, never raises, and is safe after a failed initialize and twice. It removes every staging file of the requests still on disk.
    Only error types and counts are logged, never a page's text or a credential.
- hscaffold.module.adoption.capture.run.factory.factory:
  class ApplicationCaptureRunFactory(RunnableFactory[ApplicationCaptureRun]) (RunnableFactory of hscaffold.core.runnable.factory.factory)
    def __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, factory: Optional[RunnableFactory[Capture]] = None, logger: Optional[Logger] = None) -> None
    def create(self) -> ApplicationCaptureRun (a new run over those values; passes no logger)
- Types used:
  ApplicationShot (hscaffold.model.module.adoption.capture.shot.shot: path, screen, route, state, account, interface, device, theme, sources)
  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result: path, screen, route, state, account, device, theme, outcome, cause)
  ApplicationShotOutcome (hscaffold.model.module.adoption.capture.enums: FAILED, NOT_CAPTURED, NOT_REACHED, REFUSED, TAKEN, UNCHANGED)
  Capture (hscaffold.module.spec.capture.capture)
  CaptureRequest and CaptureResult (hscaffold.model.module.spec.capture.request.request, .result.result)
  ScreenshotEntry with origin, account and route (hscaffold.model.module.spec.screenshot.manifest.entry.entry)
  ScreenshotFile (hscaffold.module.spec.screenshot.file.file: staging, publish, discard)
  ScreenshotManifestFile (hscaffold.module.spec.screenshot.manifest.manifest: path, read, write)
  SESpecScreenshotUnwritable (hscaffold.module.spec.screenshot.exception)
  the SECapture* errors (hscaffold.module.spec.capture.exception)
  ExitCode (hscaffold.core.exception.enums)

### <a id="k17"></a>K17: Capture source read from T7.08's configuration and inventory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K07](#k07), [K09](#k09), [K12](#k12) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/capture/source/__init__.py`
- `src/hscaffold/module/adoption/capture/source/source.py`

**Done when:** `uv run pytest tests/module/adoption/capture/source -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/adoption/capture/source` and `uv run mypy src/hscaffold/module/adoption/capture/source` pass.

**Brief:**

Write `CaptureSource`, the one class of the capture that reads what T7.08 delivers: the declared graphical interfaces, the capture settings, the screenshots folder, the test accounts and the base URL from the `gui` section, and the screens and states from T7.08's screen inventory. The tests of K07 must pass.

**T7.08 was not committed when this plan was written.** Read its merged code on `origin/develop` before writing:
- the adopt configuration models in `src/hscaffold/model/core/config/interface/adopt/`;
- the `gui` model it changed, `src/hscaffold/model/core/config/interface/gui/config.py`;
- its inventory models and file class, `src/hscaffold/model/module/adoption/screen/` and `src/hscaffold/module/adoption/screen/inventory/inventory.py`;
- how its screen step reads `harness.yaml`.

Reuse those classes. Duplicate none of them and change none of T7.08's files. If T7.08 is still not merged, report `blocked_by` T7.08 (TKT-19).

Read `folder()` by the same rule as `SpecScreenshots.screenshots_folder` (`src/hscaffold/module/spec/screenshot/screenshot.py`). `accounts()` must keep an account with no kind, or `kind: real`, so that the guard can name it (BR-F10-06). If T7.08's model already refuses such an account while loading, map that error to the account's name and kind, and record how in a `Notes:` bullet.

Never read or return a credential's value (REQ-T08-03). Logging:
- DEBUG for what was read;
- INFO for the counts;
- ERROR with `type(error).__name__` only, just before raising `SEAdoptionCaptureSourceError` from the cause.

Specifications:
- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md
- FL-F10-02: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md
- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md
- BR-F10-01: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md
- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md
- E-F10-01: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md

Interface (the tests and the code meet on it): - hscaffold.module.adoption.capture.source.source:
  class CaptureSource:
    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None (root: the absolute folder of the adopted project, AdoptState.root)
    def interfaces(self) -> List[InterfaceConfig]: the gui.interfaces of the project's harness.yaml, read with the same file class and models T7.08's screen step uses. Gives [] when there is no harness.yaml or GuiConfig.is_declared is false.
    def settings(self) -> CaptureConfig: gui.capture, or CaptureConfig() with its defaults when absent.
    def folder(self) -> str: the screenshots folder relative to root, by the same rule as SpecScreenshots.screenshots_folder of hscaffold.module.spec.screenshot.screenshot (gui.screenshots folder, else T3.11's default).
    def accounts(self) -> List[Tuple[str, Optional[str]]]: (name, kind) of each account of gui.adopt.accounts, in order. kind is the declared value as a string, or None when the account declares none. Never a credential key's value.
    def base_url(self) -> str: gui.adopt.base-url.
    def targets(self) -> List[ApplicationTarget]: one per screen and state of T7.08's screen inventory, in inventory order. route is the screen's route, account is the account the inventory names for it or None, and interface is the interface the inventory names or else the first declared interface. Gives [] when there is no inventory.
    Raises SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception) when harness.yaml or the inventory exists but cannot be read or validated. The error is logged at ERROR with type(error).__name__ only.
- Types used: ApplicationTarget (hscaffold.model.module.adoption.capture.target.target: screen, route, state, account: Optional[str], interface), InterfaceConfig (hscaffold.model.core.config.interface.config), CaptureConfig (hscaffold.model.core.config.interface.capture.config), and T7.08's adopt configuration and screen inventory models, by their merged names.

### <a id="k18"></a>K18: The capture step of adopt

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K08](#k08), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K16](#k16), [K17](#k17) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/capture/step/__init__.py`
- `src/hscaffold/module/adoption/capture/step/step.py`

**Done when:** `uv run pytest tests/module/adoption/capture tests/model/module/adoption -n 2` passes. `uv run pytest tests/module/adoption/flow tests/module/adoption/step -n 2` still passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/adoption/capture` and `uv run mypy src/hscaffold/module/adoption/capture` pass.

**Brief:**

Write `AdoptCaptureStep`, the step of `adopt` for the stage `CAPTURE`, which the registry finds at `hscaffold.module.adoption.capture.step.step`. The tests of K08 must pass.

It ties the capture together in the order of the interface:
1. the source, then nothing at all without a graphical interface or an inventory (BR-F10-01);
2. the account guard before anything starts (BR-F10-06);
3. the shot plan and requests;
4. T7.08's application started through its factory and closed in a `finally`, even on cancellation (TICKET criterion 6);
5. the capture run through its factory;
6. the report and the exit code.

**T7.08 was not committed when this plan was written.** Read its merged application runnable and factory (`src/hscaffold/module/adoption/screen/application/`), its sign-in and its errors on `origin/develop`, and use them as its own screen step does. Start nothing of your own and change none of T7.08's files. If T7.08 is still not merged, report `blocked_by` T7.08 (TKT-19).

Model the step on `src/hscaffold/module/adoption/linter/step/step.py`:
- `STAGE` and `Attributes:`;
- a `Notes:` bullet with the order above;
- logging at DEBUG for decisions, INFO for what was done and ERROR before a re-raise;
- never a credential, a token or a page's text (REQ-T08-03).

Branch on outcomes with `match`/`case`. Nothing is written in the application's folder: the PNG files go to the screenshots folder of `CaptureSource.folder()`.

Specifications:
- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md
- FL-F10-02: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md
- BR-F10-01: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md
- BR-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md
- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md
- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- I-T12-01: docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md
- D28: docs/specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md
- Repository layout: docs/specs/03-technical/repository-layout.md

Interface (the tests and the code meet on it): - hscaffold.model.module.adoption.step.enums.AdoptStage (StrEnum, @unique) gains CAPTURE = "capture", placed directly after the member T7.08 adds for its screen step (the stage whose module is hscaffold.module.adoption.screen.step.step). Its docstring's Attributes gains "CAPTURE: Take the screenshots of the running application." Every other member, its value and its order are unchanged.
- hscaffold.module.adoption.capture.step.step:
  class AdoptCaptureStep(AdoptStep) (AdoptStep of hscaffold.module.adoption.step.step)
    STAGE: ClassVar[AdoptStage] = AdoptStage.CAPTURE
    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None
    attributes: results: List[ApplicationShotResult] (empty until perform ends), exit_code: ExitCode (inherited, ExitCode.SUCCESS by default)
    async def perform(self) -> None, in this order:
      1. source = CaptureSource(state.root). When source.interfaces() or source.targets() is empty: no application, no browser, no file, nothing printed, exit_code SUCCESS.
      2. CaptureAccountGuard().refuse_real(source.accounts()). On SEAdoptionCaptureRealAccountError: print its cause and action through the console, exit_code = ExitCode.USAGE, return before anything is started.
      3. shots = ApplicationShotPlan().shots(targets, interfaces, source.folder(), source.settings()). requests = [ApplicationRequestBuilder(state.root, source.base_url()).request(shot, its interface, source.settings())].
      4. Start the application with T7.08's application runnable, built through its factory (hscaffold.module.adoption.screen.application), signing in the way T7.08 does. If it fails to start, print T7.08's error cause and action and set exit_code to its EXIT_CODE.
      5. run = ApplicationCaptureRunFactory(state.root, source.folder(), shots, requests, source.base_url()).create(); await run.execute(). On SECaptureUnavailableError: print cause and action, exit_code = ExitCode.USAGE.
      6. In a finally block, the application is always closed, with its child processes, on success, failure, KeyboardInterrupt or asyncio.CancelledError (re-raised after the close).
      7. results = run.results; ApplicationCaptureReport(console).write_results(results); exit_code = run.exit_code (FAILURE when a page was refused or a shot failed).
      SEAdoptionCaptureSourceError: print cause and action, exit_code = ExitCode.FAILURE.
      No credential, page text or token is logged.
- Types used:
  AdoptState (hscaffold.model.module.adoption.state.state)
  TerminalConsole (hscaffold.core.terminal.output.console.console)
  Registry (hscaffold.extension.registry.registry)
  ExitCode (hscaffold.core.exception.enums)
  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result)
  CaptureSource (hscaffold.module.adoption.capture.source.source)
  CaptureAccountGuard (hscaffold.module.adoption.capture.account.account)
  ApplicationShotPlan (hscaffold.module.adoption.capture.plan.plan)
  ApplicationRequestBuilder (hscaffold.module.adoption.capture.request.request)
  ApplicationCaptureRunFactory (hscaffold.module.adoption.capture.run.factory.factory)
  ApplicationCaptureReport (hscaffold.module.adoption.capture.report.report)
  SEAdoptionCaptureRealAccountError and SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception)
  SECaptureUnavailableError (hscaffold.module.spec.capture.exception)
  AdoptStepRegistry (hscaffold.module.adoption.step.registry.registry)

### <a id="k19"></a>K19: READMEs of the adoption module, the adoption models and the spec models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K10](#k10), [K11](#k11), [K18](#k18) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/README.md`
- `src/hscaffold/model/module/adoption/README.md`
- `src/hscaffold/model/module/spec/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/adoption` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` each print nothing.

**Brief:**

Update the READMEs of the folders whose code this ticket changed (TKT-29), following the `readme` skill (`.claude/skills/readme/`): the root README's header, the sections in order, prose on how it works, and a Mermaid diagram.

- `src/hscaffold/module/adoption/README.md`: add the `capture/` package and the `CAPTURE` step that runs after T7.08's screens are found. Cover the source, the account guard that refuses any account not `kind: test` before anything starts, the shot plan and requests, `ApplicationBrowserCapture` with its blocked requests, the not-reached state and the refusal of personal data, the run with its stable PNG files and manifest rows, the report, and the application always stopped. Extend the Mermaid diagram with the capture step.
- `src/hscaffold/model/module/adoption/README.md`: add `capture/` (`ApplicationTarget`, `ApplicationShot`, `ApplicationShotResult`, `ApplicationShotOutcome`) and the new stage `CAPTURE`.
- `src/hscaffold/model/module/spec/README.md`: add the `origin`, `account` and `route` of a manifest entry.

Keep what the previous owners (T7.08, T3.12) wrote. Write in British English, with no em dash. Draw no graph, touch no `.graphify/` folder, and do not touch `backend/models/importers.yaml`. Leave the container READMEs (`src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`) to the run.

Specifications to cite by ID and link:
- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md
- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md
- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md
- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md
- I-T12-01: docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md
- Repository layout: docs/specs/03-technical/repository-layout.md

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the capture models: target, shot, result and outcome enum",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/adoption/capture/test_enums.py",
      "tests/model/module/adoption/capture/target/test_target.py",
      "tests/model/module/adoption/capture/shot/test_shot.py",
      "tests/model/module/adoption/capture/result/test_result.py"
    ],
    "brief": "Write the tests of the new Pydantic models of the capture of a running application, before the code exists. They follow the interface below exactly.\n\nSpecifications applied:\n- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md\n- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md (path, account only for the application, sources)\n- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md (the 'not reached' outcome with its cause)\n- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md (the 'refused' outcome)\n\nRules (AGENT.md, Tests):\n- `test_enums.py` holds one `TestEnums` class. It checks each member's value, `@unique`, and that no value holds an underscore.\n- Each model has one `Test<Model>` class with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Use `pytest.mark.parametrize` for the bad values, and assert the specific exception of each field.\n- Also test the kebab-case keys (`model_dump(by_alias=True)`) and `frozen`.\n- For `ApplicationShotResult`, test the cross-field rule: a cause is needed unless the outcome is taken or unchanged.\n- For `ApplicationShot.path`, test refusals of a leading `/`, a drive letter, a `..` segment, a backslash and a missing `.png`.\n- No `__init__.py`, no `unittest.mock`, and tests named as sentences.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.adoption.capture. Every model is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), populate_by_name=True). Every field has Field(description=...) and a @field_validator(<field>, mode=\"before\") named validate_<field> that raises the field's own exception. Strings are stripped and an empty string is refused. None becomes the default where the field has one. A bool is refused where a string or enum is expected. Every exception is built as Exc(cause: str, action: str), e.g. Exc(f\"Invalid route: {value!r}.\", \"Must start with /.\"). The exceptions derive from SEInvalidModelException of hscaffold.core.exception.base_exceptions.\n\n- hscaffold.model.module.adoption.capture.enums:\n  @unique class ApplicationShotOutcome(StrEnum): FAILED = \"failed\"; NOT_CAPTURED = \"not-captured\"; NOT_REACHED = \"not-reached\"; REFUSED = \"refused\"; TAKEN = \"taken\"; UNCHANGED = \"unchanged\".\n\n- hscaffold.model.module.adoption.capture.target.target: class ApplicationTarget(BaseModel). One screen and state of the running application to photograph.\n  screen: str (the screen's name in T7.08's inventory, non-empty)\n  route: str (non-empty, starts with \"/\")\n  state: str (non-empty)\n  account: Optional[str] = None (the name of the test account to sign in with, non-empty when given)\n  interface: str (the name of the gui interface, non-empty)\n  Exceptions are in target/exception/application_target_exceptions.py and re-exported in a sorted __all__ by hscaffold.model.module.adoption.capture.target.exception: SEInvalidApplicationTargetException(SEInvalidModelException); SEApplicationTargetInvalidAccount, SEApplicationTargetInvalidInterface, SEApplicationTargetInvalidRoute, SEApplicationTargetInvalidScreen and SEApplicationTargetInvalidState, each a subclass of SEInvalidApplicationTargetException.\n\n- hscaffold.model.module.adoption.capture.shot.shot: class ApplicationShot(BaseModel). One PNG to take of the running application.\n  SOURCES_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n  path: str (relative path with forward slashes, ending in \".png\"; refused: a leading \"/\", a drive letter, a backslash, a \"..\" segment)\n  screen: str; route: str (starts with \"/\"); state: str\n  account: Optional[str] = None\n  interface: str; device: str; theme: str (all non-empty)\n  sources: str (matches SOURCES_PATTERN)\n  Exceptions are in shot/exception/application_shot_exceptions.py and re-exported by hscaffold.model.module.adoption.capture.shot.exception: SEInvalidApplicationShotException(SEInvalidModelException); SEApplicationShotInvalidAccount, SEApplicationShotInvalidDevice, SEApplicationShotInvalidInterface, SEApplicationShotInvalidPath, SEApplicationShotInvalidRoute, SEApplicationShotInvalidScreen, SEApplicationShotInvalidSources, SEApplicationShotInvalidState and SEApplicationShotInvalidTheme, each a subclass of SEInvalidApplicationShotException.\n\n- hscaffold.model.module.adoption.capture.result.result: class ApplicationShotResult(BaseModel). What a run did with one shot.\n  path: str; screen: str; route: str (starts with \"/\"); state: str\n  account: Optional[str] = None\n  device: str; theme: str\n  outcome: ApplicationShotOutcome (the enum or its value; anything else is refused)\n  cause: Optional[str] = None (non-empty when given)\n  @model_validator(mode=\"after\") validate_cause: raises SEApplicationShotResultInvalidCause when outcome is neither TAKEN nor UNCHANGED and cause is None.\n  Exceptions are in result/exception/application_shot_result_exceptions.py and re-exported by hscaffold.model.module.adoption.capture.result.exception: SEInvalidApplicationShotResultException(SEInvalidModelException); SEApplicationShotResultInvalidAccount, SEApplicationShotResultInvalidCause, SEApplicationShotResultInvalidDevice, SEApplicationShotResultInvalidOutcome, SEApplicationShotResultInvalidPath, SEApplicationShotResultInvalidRoute, SEApplicationShotResultInvalidScreen, SEApplicationShotResultInvalidState and SEApplicationShotResultInvalidTheme, each a subclass of SEInvalidApplicationShotResultException.",
    "done_when": "`python3 -m py_compile` succeeds on each file. `uv run ruff check tests/model/module/adoption/capture` passes. `uv run pytest tests/convention -n 2` passes. The tests fail only because the `hscaffold.model.module.adoption.capture` modules do not exist yet.",
    "interface": "Package hscaffold.model.module.adoption.capture. Every model is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), populate_by_name=True). Every field has Field(description=...) and a @field_validator(<field>, mode=\"before\") named validate_<field> that raises the field's own exception. Strings are stripped and an empty string is refused. None becomes the default where the field has one. A bool is refused where a string or enum is expected. Every exception is built as Exc(cause: str, action: str), e.g. Exc(f\"Invalid route: {value!r}.\", \"Must start with /.\"). The exceptions derive from SEInvalidModelException of hscaffold.core.exception.base_exceptions.\n\n- hscaffold.model.module.adoption.capture.enums:\n  @unique class ApplicationShotOutcome(StrEnum): FAILED = \"failed\"; NOT_CAPTURED = \"not-captured\"; NOT_REACHED = \"not-reached\"; REFUSED = \"refused\"; TAKEN = \"taken\"; UNCHANGED = \"unchanged\".\n\n- hscaffold.model.module.adoption.capture.target.target: class ApplicationTarget(BaseModel). One screen and state of the running application to photograph.\n  screen: str (the screen's name in T7.08's inventory, non-empty)\n  route: str (non-empty, starts with \"/\")\n  state: str (non-empty)\n  account: Optional[str] = None (the name of the test account to sign in with, non-empty when given)\n  interface: str (the name of the gui interface, non-empty)\n  Exceptions are in target/exception/application_target_exceptions.py and re-exported in a sorted __all__ by hscaffold.model.module.adoption.capture.target.exception: SEInvalidApplicationTargetException(SEInvalidModelException); SEApplicationTargetInvalidAccount, SEApplicationTargetInvalidInterface, SEApplicationTargetInvalidRoute, SEApplicationTargetInvalidScreen and SEApplicationTargetInvalidState, each a subclass of SEInvalidApplicationTargetException.\n\n- hscaffold.model.module.adoption.capture.shot.shot: class ApplicationShot(BaseModel). One PNG to take of the running application.\n  SOURCES_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n  path: str (relative path with forward slashes, ending in \".png\"; refused: a leading \"/\", a drive letter, a backslash, a \"..\" segment)\n  screen: str; route: str (starts with \"/\"); state: str\n  account: Optional[str] = None\n  interface: str; device: str; theme: str (all non-empty)\n  sources: str (matches SOURCES_PATTERN)\n  Exceptions are in shot/exception/application_shot_exceptions.py and re-exported by hscaffold.model.module.adoption.capture.shot.exception: SEInvalidApplicationShotException(SEInvalidModelException); SEApplicationShotInvalidAccount, SEApplicationShotInvalidDevice, SEApplicationShotInvalidInterface, SEApplicationShotInvalidPath, SEApplicationShotInvalidRoute, SEApplicationShotInvalidScreen, SEApplicationShotInvalidSources, SEApplicationShotInvalidState and SEApplicationShotInvalidTheme, each a subclass of SEInvalidApplicationShotException.\n\n- hscaffold.model.module.adoption.capture.result.result: class ApplicationShotResult(BaseModel). What a run did with one shot.\n  path: str; screen: str; route: str (starts with \"/\"); state: str\n  account: Optional[str] = None\n  device: str; theme: str\n  outcome: ApplicationShotOutcome (the enum or its value; anything else is refused)\n  cause: Optional[str] = None (non-empty when given)\n  @model_validator(mode=\"after\") validate_cause: raises SEApplicationShotResultInvalidCause when outcome is neither TAKEN nor UNCHANGED and cause is None.\n  Exceptions are in result/exception/application_shot_result_exceptions.py and re-exported by hscaffold.model.module.adoption.capture.result.exception: SEInvalidApplicationShotResultException(SEInvalidModelException); SEApplicationShotResultInvalidAccount, SEApplicationShotResultInvalidCause, SEApplicationShotResultInvalidDevice, SEApplicationShotResultInvalidOutcome, SEApplicationShotResultInvalidPath, SEApplicationShotResultInvalidRoute, SEApplicationShotResultInvalidScreen, SEApplicationShotResultInvalidState and SEApplicationShotResultInvalidTheme, each a subclass of SEInvalidApplicationShotResultException.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the origin, account and route of a screenshot manifest entry",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/spec/screenshot/manifest/entry/test_entry.py",
      "tests/model/module/spec/screenshot/manifest/test_manifest.py",
      "tests/module/spec/screenshot/manifest/test_manifest.py"
    ],
    "brief": "E-F10-04 asks for `origin` (mock-up or application) and, for the application only, `account` in each row of `gui-manifest.json`. UC-F10-07 asks for the application's route in the row too. The `ScreenshotEntry` of T3.11 has none of these fields yet.\n\nExtend the existing tests of `ScreenshotEntry` (`tests/model/module/spec/screenshot/manifest/entry/test_entry.py`) to the interface below:\n- `origin` defaults to `mock-up`, and None becomes `mock-up`;\n- the enum and its value are accepted, and other values are refused with `SEScreenshotEntryInvalidOrigin`;\n- `account` and `route` are optional, stripped and refused when empty;\n- `route` must start with `/`;\n- an account or a route with the `mock-up` origin is refused (`SEScreenshotEntryInvalidAccount`, `SEScreenshotEntryInvalidRoute`);\n- a full `application` entry round-trips with the keys `origin`, `account` and `route`.\n\nThen read the two manifest tests (`tests/model/module/spec/screenshot/manifest/test_manifest.py` and `tests/module/spec/screenshot/manifest/test_manifest.py`). Where one pins the exact rendered JSON or the exact keys of an entry, update its expectation to the new keys, so that T3.11's mock-up manifests still render deterministically. Add one test there that a manifest holding a mock-up row and an application row renders sorted by path, and is the same text when rendered twice (REQ-T12-06).\n\nKeep every existing test that still holds.\n\nSpecifications:\n- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md\n- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md\n- REQ-T12-06: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md\n- BR-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md\n\nUse `pytest.raises` with the specific exception, and no mocks.\n\nInterface (the tests and the code meet on it): hscaffold.model.module.spec.screenshot.manifest.entry.entry.ScreenshotEntry (T3.11) keeps every existing field, validator and exception. It gains three fields, declared after `system`:\n  origin: CaptureOrigin = CaptureOrigin.MOCK_UP (CaptureOrigin of hscaffold.model.module.spec.capture.enums; accepts the enum or its value \"mock-up\"/\"application\"; None becomes MOCK_UP; anything else raises SEScreenshotEntryInvalidOrigin; validator validate_origin)\n  account: Optional[str] = None (the test account's name; stripped; empty or non-string raises SEScreenshotEntryInvalidAccount; validator validate_account)\n  route: Optional[str] = None (the application's route; stripped; must start with \"/\", else SEScreenshotEntryInvalidRoute; validator validate_route)\n  @model_validator(mode=\"after\") validate_origin_fields: with origin MOCK_UP, an account raises SEScreenshotEntryInvalidAccount and a route raises SEScreenshotEntryInvalidRoute.\n  Serialised keys (by_alias): \"origin\", \"account\", \"route\".\nNew exceptions in hscaffold/model/module/spec/screenshot/manifest/entry/exception/screenshot_entry_exceptions.py, each a subclass of SEInvalidScreenshotEntryException, sorted by name after the base class and built as Exc(cause: str, action: str): SEScreenshotEntryInvalidAccount, SEScreenshotEntryInvalidOrigin, SEScreenshotEntryInvalidRoute. They are re-exported, with the existing ones, in the sorted __all__ of hscaffold.model.module.spec.screenshot.manifest.entry.exception.\nScreenshotManifest, ScreenshotManifestFile and their methods are unchanged (render sorts the entries by path and dumps by alias).",
    "done_when": "`python3 -m py_compile` succeeds on the three files. `uv run ruff check` on them passes. `uv run pytest tests/convention -n 2` passes. The new tests fail only on the missing fields and exceptions.",
    "interface": "hscaffold.model.module.spec.screenshot.manifest.entry.entry.ScreenshotEntry (T3.11) keeps every existing field, validator and exception. It gains three fields, declared after `system`:\n  origin: CaptureOrigin = CaptureOrigin.MOCK_UP (CaptureOrigin of hscaffold.model.module.spec.capture.enums; accepts the enum or its value \"mock-up\"/\"application\"; None becomes MOCK_UP; anything else raises SEScreenshotEntryInvalidOrigin; validator validate_origin)\n  account: Optional[str] = None (the test account's name; stripped; empty or non-string raises SEScreenshotEntryInvalidAccount; validator validate_account)\n  route: Optional[str] = None (the application's route; stripped; must start with \"/\", else SEScreenshotEntryInvalidRoute; validator validate_route)\n  @model_validator(mode=\"after\") validate_origin_fields: with origin MOCK_UP, an account raises SEScreenshotEntryInvalidAccount and a route raises SEScreenshotEntryInvalidRoute.\n  Serialised keys (by_alias): \"origin\", \"account\", \"route\".\nNew exceptions in hscaffold/model/module/spec/screenshot/manifest/entry/exception/screenshot_entry_exceptions.py, each a subclass of SEInvalidScreenshotEntryException, sorted by name after the base class and built as Exc(cause: str, action: str): SEScreenshotEntryInvalidAccount, SEScreenshotEntryInvalidOrigin, SEScreenshotEntryInvalidRoute. They are re-exported, with the existing ones, in the sorted __all__ of hscaffold.model.module.spec.screenshot.manifest.entry.exception.\nScreenshotManifest, ScreenshotManifestFile and their methods are unchanged (render sorts the entries by path and dumps by alias).",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the capture errors and the test-account guard",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/capture/exception/test_adoption_capture_errors.py",
      "tests/module/adoption/capture/account/test_account.py"
    ],
    "brief": "Write the tests of the error family of the capture step and of the guard that refuses to start with an account that is not a test account.\n\n`test_adoption_capture_errors.py` (one `TestAdoptionCaptureErrors` class):\n- each class's base and `EXIT_CODE`;\n- the cause and action are kept;\n- the package re-exports a sorted `__all__`.\n\n`test_account.py` (one `TestCaptureAccountGuard` class):\n- an empty list and a list of `test` accounts pass and return None;\n- an account with kind `real`, with no kind (None), or with any other kind raises `SEAdoptionCaptureRealAccountError`;\n- its cause names every such account, in input order, and only those;\n- its `EXIT_CODE` is `ExitCode.USAGE`;\n- the cause names no credential key (pass pairs only, as in the interface).\n\nThis is acceptance criterion 3 of TICKET.md. That the application is not started is tested by the step's tests.\n\nSpecifications:\n- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n- UC-F10-07 (error flow 2b): docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md\n- REQ-T12-07 (criterion 4): docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n\nNo mocks. Use parametrize for the refused kinds.\n\nInterface (the tests and the code meet on it): - hscaffold.module.adoption.capture.exception re-exports, in a sorted __all__, the classes of hscaffold/module/adoption/capture/exception/adoption_capture_errors.py. Each is built as Exc(cause: str, action: str) and keeps .cause and .action like every SEError:\n  class SEAdoptionCaptureError(SEAdoptionError) (SEAdoptionError of hscaffold.module.adoption.exception): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SEAdoptionCaptureRealAccountError(SEAdoptionCaptureError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE\n  class SEAdoptionCaptureSourceError(SEAdoptionCaptureError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  (ExitCode of hscaffold.core.exception.enums)\n\n- hscaffold.module.adoption.capture.account.account:\n  class CaptureAccountGuard:\n    TEST_KIND: ClassVar[str] = \"test\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def refuse_real(self, accounts: Sequence[Tuple[str, Optional[str]]]) -> None\n      accounts: (name, kind) pairs, where kind is the declared value or None when the account has no kind.\n      Returns None for an empty sequence or when every kind equals TEST_KIND exactly.\n      Raises SEAdoptionCaptureRealAccountError when any kind is not TEST_KIND (None, \"real\", any other). The cause names every such account in input order, one sentence per account, e.g. \"The account clerk-real is not a test account.\" The action asks to declare it kind: test or remove it. The error is logged at ERROR before the raise, naming the count only.",
    "done_when": "`python3 -m py_compile` succeeds on both files. `uv run ruff check tests/module/adoption/capture/exception tests/module/adoption/capture/account` passes. `uv run pytest tests/convention -n 2` passes.",
    "interface": "- hscaffold.module.adoption.capture.exception re-exports, in a sorted __all__, the classes of hscaffold/module/adoption/capture/exception/adoption_capture_errors.py. Each is built as Exc(cause: str, action: str) and keeps .cause and .action like every SEError:\n  class SEAdoptionCaptureError(SEAdoptionError) (SEAdoptionError of hscaffold.module.adoption.exception): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SEAdoptionCaptureRealAccountError(SEAdoptionCaptureError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE\n  class SEAdoptionCaptureSourceError(SEAdoptionCaptureError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  (ExitCode of hscaffold.core.exception.enums)\n\n- hscaffold.module.adoption.capture.account.account:\n  class CaptureAccountGuard:\n    TEST_KIND: ClassVar[str] = \"test\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def refuse_real(self, accounts: Sequence[Tuple[str, Optional[str]]]) -> None\n      accounts: (name, kind) pairs, where kind is the declared value or None when the account has no kind.\n      Returns None for an empty sequence or when every kind equals TEST_KIND exactly.\n      Raises SEAdoptionCaptureRealAccountError when any kind is not TEST_KIND (None, \"real\", any other). The cause names every such account in input order, one sentence per account, e.g. \"The account clerk-real is not a test account.\" The action asks to declare it kind: test or remove it. The error is logged at ERROR before the raise, naming the count only.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the shot plan, the capture request builder and the report",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/capture/plan/test_plan.py",
      "tests/module/adoption/capture/request/test_request.py",
      "tests/module/adoption/capture/report/test_report.py"
    ],
    "brief": "Write the tests of three pure classes of the capture package.\n\n`test_plan.py` (`TestApplicationShotPlan`). This covers acceptance criterion 1 of TICKET.md, one shot per screen, state, device and theme. Test that:\n- `shots` gives one `ApplicationShot` per target, device of its interface and theme of its interface, in order;\n- paths follow `<folder>/application/[<account>/]<stem(screen)>-<stem(state)>-<device>-<theme>.png`;\n- the `screen`, `device` and `theme` filters narrow the shots;\n- a target whose interface is not declared is left out, and a duplicate path keeps the first;\n- `stem` lowercases and dashes;\n- `sources` is the same for the same inputs and differs when the route, state, account, device, theme, locale, timezone or clock changes.\n\nBuild `InterfaceConfig`, `DeviceConfig` and `CaptureConfig` from T3.11's models, the way `tests/module/spec/screenshot/` builds them.\n\n`test_request.py` (`TestApplicationRequestBuilder`). Test that:\n- `target` joins the base URL and the route with one `/`;\n- `request` sets the `application` origin, the interface's kind and engine (`browser` when None), the device whose name matches, the theme, and the locale, timezone, clock and `timeout_s` of the capture settings;\n- the output is the staging file `ScreenshotFile().staging(root / shot.path)`;\n- an unknown device raises `SEAdoptionCaptureSourceError`.\n\n`test_report.py` (`TestApplicationCaptureReport`). Test that:\n- `describe` gives each outcome's label, the path, the origin `application` and the account, with the cause;\n- `summary` counts each outcome;\n- `write_results` writes the summary then one line per result that is neither taken nor unchanged, through a `TerminalConsole`. Capture the console output the way the tests of `src/hscaffold/module/spec/screenshot/report/report.py` do.\n\nSpecifications:\n- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md\n- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md\n- REQ-T12-02: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md\n- REQ-T12-05: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md\n- REQ-T12-06: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md\n- S-F10-01: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md\n- I-T12-01: docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md\n\nInterface (the tests and the code meet on it): - hscaffold.module.adoption.capture.plan.plan:\n  class ApplicationShotPlan:\n    OWNER: ClassVar[str] = \"application\"\n    def __init__(self, screen: Optional[str] = None, device: Optional[str] = None, theme: Optional[str] = None, logger: Optional[Logger] = None) -> None (filters: only this screen (compared with ApplicationTarget.screen), device name, theme)\n    def stem(self, name: str) -> str: lowercases the name and turns each run of characters other than a-z and 0-9 into one \"-\", trimmed of \"-\" at both ends. Gives \"screen\" when nothing is left.\n    def sources(self, target: ApplicationTarget, device: DeviceConfig, theme: str, capture: CaptureConfig) -> str: \"sha256:\" + the hex SHA-256 of json.dumps(sort_keys=True) of {route, state, account, interface, device: device.model_dump(mode=\"json\"), theme, locale, timezone, clock}. The same inputs always give the same digest.\n    def shots(self, targets: Sequence[ApplicationTarget], interfaces: Sequence[InterfaceConfig], folder: str, capture: CaptureConfig) -> List[ApplicationShot]: one ApplicationShot per target, per device of the InterfaceConfig whose name equals target.interface (interface.devices order), per theme (interface.themes order). Targets with no such interface are left out, and the filters apply. path = f\"{folder.rstrip('/')}/{OWNER}/\" + (f\"{account}/\" if account else \"\") + f\"{stem(screen)}-{stem(state)}-{device.name}-{theme}.png\". Shots are ordered by target, then device, then theme. A duplicate path keeps the first.\n- hscaffold.module.adoption.capture.request.request:\n  class ApplicationRequestBuilder:\n    def __init__(self, root: Path, base_url: str, logger: Optional[Logger] = None) -> None\n    def target(self, route: str) -> str: base_url.rstrip(\"/\") + route.\n    def request(self, shot: ApplicationShot, interface: InterfaceConfig, capture: CaptureConfig) -> CaptureRequest: interface=interface.name, kind=interface.kind, engine=interface.engine or InterfaceEngine.BROWSER, origin=CaptureOrigin.APPLICATION, target=self.target(shot.route), screen=shot.screen, state=shot.state, device=the DeviceConfig of interface.devices whose name equals shot.device, theme=shot.theme, locale=capture.locale, timezone=capture.timezone, clock=capture.clock, timeout_s=capture.timeout_s, output=str(ScreenshotFile().staging(root / shot.path)). Raises SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception) when no device of the interface has that name.\n- hscaffold.module.adoption.capture.report.report:\n  class ApplicationCaptureReport:\n    ORIGIN: ClassVar[str] = \"application\"\n    LABELS: ClassVar[Dict[ApplicationShotOutcome, str]] = {TAKEN: \"taken\", UNCHANGED: \"unchanged\", FAILED: \"failed\", NOT_REACHED: \"not reached\", REFUSED: \"refused\", NOT_CAPTURED: \"not captured\"}\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def describe(self, result: ApplicationShotResult) -> str: f\"{LABELS[outcome]}: {path} (origin {ORIGIN}, account {account or 'none'})\" + (f\". {cause}\" if cause else \"\").\n    def summary(self, results: Sequence[ApplicationShotResult]) -> str: \"Screenshots of the application: {n} taken, {n} unchanged, {n} failed, {n} not reached, {n} refused, {n} not captured.\"\n    def write_results(self, results: Sequence[ApplicationShotResult]) -> None: writes summary(results), then describe(result) for each result whose outcome is neither TAKEN nor UNCHANGED, in order, through the console.\n- Types used:\n  ApplicationTarget (hscaffold.model.module.adoption.capture.target.target: screen, route, state, account: Optional[str], interface)\n  ApplicationShot (hscaffold.model.module.adoption.capture.shot.shot: path, screen, route, state, account, interface, device, theme, sources)\n  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result: path, screen, route, state, account, device, theme, outcome, cause)\n  ApplicationShotOutcome (hscaffold.model.module.adoption.capture.enums)\n  InterfaceConfig (hscaffold.model.core.config.interface.config)\n  DeviceConfig (hscaffold.model.core.config.interface.device.config)\n  CaptureConfig (hscaffold.model.core.config.interface.capture.config)\n  InterfaceEngine (hscaffold.model.core.config.interface.enums)\n  CaptureOrigin (hscaffold.model.module.spec.capture.enums)\n  CaptureRequest (hscaffold.model.module.spec.capture.request.request)\n  ScreenshotFile (hscaffold.module.spec.screenshot.file.file)\n  TerminalConsole (hscaffold.core.terminal.output.console.console)",
    "done_when": "`python3 -m py_compile` succeeds on the three files. `uv run ruff check` on them passes. `uv run pytest tests/convention -n 2` passes.",
    "interface": "- hscaffold.module.adoption.capture.plan.plan:\n  class ApplicationShotPlan:\n    OWNER: ClassVar[str] = \"application\"\n    def __init__(self, screen: Optional[str] = None, device: Optional[str] = None, theme: Optional[str] = None, logger: Optional[Logger] = None) -> None (filters: only this screen (compared with ApplicationTarget.screen), device name, theme)\n    def stem(self, name: str) -> str: lowercases the name and turns each run of characters other than a-z and 0-9 into one \"-\", trimmed of \"-\" at both ends. Gives \"screen\" when nothing is left.\n    def sources(self, target: ApplicationTarget, device: DeviceConfig, theme: str, capture: CaptureConfig) -> str: \"sha256:\" + the hex SHA-256 of json.dumps(sort_keys=True) of {route, state, account, interface, device: device.model_dump(mode=\"json\"), theme, locale, timezone, clock}. The same inputs always give the same digest.\n    def shots(self, targets: Sequence[ApplicationTarget], interfaces: Sequence[InterfaceConfig], folder: str, capture: CaptureConfig) -> List[ApplicationShot]: one ApplicationShot per target, per device of the InterfaceConfig whose name equals target.interface (interface.devices order), per theme (interface.themes order). Targets with no such interface are left out, and the filters apply. path = f\"{folder.rstrip('/')}/{OWNER}/\" + (f\"{account}/\" if account else \"\") + f\"{stem(screen)}-{stem(state)}-{device.name}-{theme}.png\". Shots are ordered by target, then device, then theme. A duplicate path keeps the first.\n- hscaffold.module.adoption.capture.request.request:\n  class ApplicationRequestBuilder:\n    def __init__(self, root: Path, base_url: str, logger: Optional[Logger] = None) -> None\n    def target(self, route: str) -> str: base_url.rstrip(\"/\") + route.\n    def request(self, shot: ApplicationShot, interface: InterfaceConfig, capture: CaptureConfig) -> CaptureRequest: interface=interface.name, kind=interface.kind, engine=interface.engine or InterfaceEngine.BROWSER, origin=CaptureOrigin.APPLICATION, target=self.target(shot.route), screen=shot.screen, state=shot.state, device=the DeviceConfig of interface.devices whose name equals shot.device, theme=shot.theme, locale=capture.locale, timezone=capture.timezone, clock=capture.clock, timeout_s=capture.timeout_s, output=str(ScreenshotFile().staging(root / shot.path)). Raises SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception) when no device of the interface has that name.\n- hscaffold.module.adoption.capture.report.report:\n  class ApplicationCaptureReport:\n    ORIGIN: ClassVar[str] = \"application\"\n    LABELS: ClassVar[Dict[ApplicationShotOutcome, str]] = {TAKEN: \"taken\", UNCHANGED: \"unchanged\", FAILED: \"failed\", NOT_REACHED: \"not reached\", REFUSED: \"refused\", NOT_CAPTURED: \"not captured\"}\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def describe(self, result: ApplicationShotResult) -> str: f\"{LABELS[outcome]}: {path} (origin {ORIGIN}, account {account or 'none'})\" + (f\". {cause}\" if cause else \"\").\n    def summary(self, results: Sequence[ApplicationShotResult]) -> str: \"Screenshots of the application: {n} taken, {n} unchanged, {n} failed, {n} not reached, {n} refused, {n} not captured.\"\n    def write_results(self, results: Sequence[ApplicationShotResult]) -> None: writes summary(results), then describe(result) for each result whose outcome is neither TAKEN nor UNCHANGED, in order, through the console.\n- Types used:\n  ApplicationTarget (hscaffold.model.module.adoption.capture.target.target: screen, route, state, account: Optional[str], interface)\n  ApplicationShot (hscaffold.model.module.adoption.capture.shot.shot: path, screen, route, state, account, interface, device, theme, sources)\n  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result: path, screen, route, state, account, device, theme, outcome, cause)\n  ApplicationShotOutcome (hscaffold.model.module.adoption.capture.enums)\n  InterfaceConfig (hscaffold.model.core.config.interface.config)\n  DeviceConfig (hscaffold.model.core.config.interface.device.config)\n  CaptureConfig (hscaffold.model.core.config.interface.capture.config)\n  InterfaceEngine (hscaffold.model.core.config.interface.enums)\n  CaptureOrigin (hscaffold.model.module.spec.capture.enums)\n  CaptureRequest (hscaffold.model.module.spec.capture.request.request)\n  ScreenshotFile (hscaffold.module.spec.screenshot.file.file)\n  TerminalConsole (hscaffold.core.terminal.output.console.console)",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the browser capture of a running application and its factory",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/capture/browser/conftest.py",
      "tests/module/adoption/capture/browser/stand_in_site.py",
      "tests/module/adoption/capture/browser/test_browser.py",
      "tests/module/adoption/capture/browser/factory/test_factory.py"
    ],
    "brief": "Write the tests of `ApplicationBrowserCapture`, the capture interface I-T12-01 for the `application` origin. It is built on T3.11's `BrowserCapture` (`src/hscaffold/module/spec/capture/browser/browser.py`).\n\n`stand_in_site.py` holds one class: a local HTTP server on 127.0.0.1 and a free port, serving pages given as a dict of path to (status, HTML), started and stopped by the tests. Use `http.server` and `threading`, with nothing at module level.\n\nIn `conftest.py`, skip the browser tests when Playwright's Chromium is missing, exactly as `tests/module/spec/capture/browser/conftest.py` does.\n\n`test_browser.py` (`TestApplicationBrowserCapture`). Run every coroutine through `asyncio.run`, never an async test. Test that:\n- `capabilities()` lists only the `application` origin, and a mock-up request is refused with `SECaptureUnsupportedInterfaceError`;\n- a page of the stand-in site is captured to `request.output` at the device size times its scale factor;\n- the same page captured twice gives byte-identical files and digests (REQ-T12-06, criterion 2 of TICKET.md);\n- light and dark differ on a page that styles `prefers-color-scheme` (REQ-T12-05);\n- a mobile device is emulated (REQ-T12-03);\n- a request to another host is blocked and listed in `blocked_requests`;\n- a 404 raises `SECaptureStateNotReachedError` naming the status;\n- a port that does not answer raises `SECaptureTargetUnreachableError`;\n- a page showing `jane.doe@acme-corp.com` raises `SECaptureRefusedError` whose cause names the address and the text, with no file at `request.output` and the findings in `refusals[request.output]`. A page with `alex@example.test` passes (BR-F10-06, criterion 4);\n- capture before `initialize` raises `SECaptureUnavailableError`;\n- `close()` after a failed or partial initialise and twice raises nothing, and no Chromium process of the test remains (criterion 6).\n\nBuild the requests with T3.11's `CaptureRequest` and `DeviceConfig`.\n\n`factory/test_factory.py` (`TestApplicationBrowserCaptureFactory`) checks that `create()` returns a new, not-initialised `ApplicationBrowserCapture` holding the requests, `base_url`, executable and limit.\n\nSpecifications:\n- I-T12-01: docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md\n- REQ-T12-02: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md\n- REQ-T12-03: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md\n- REQ-T12-04: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md\n- REQ-T12-05: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md\n- REQ-T12-06: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md\n- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md\n- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md\n\nInterface (the tests and the code meet on it): - hscaffold.module.adoption.capture.browser.browser:\n  class ApplicationBrowserCapture(BrowserCapture) (BrowserCapture of hscaffold.module.spec.capture.browser.browser, itself a Capture and an AsyncRunnable)\n    REFUSED_ACTION: ClassVar[str] = \"Load test data only in the application's test environment, then run the capture again.\"\n    def __init__(self, requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None\n    attributes: base_url: str; refusals: Dict[str, List[PrivacyFinding]] (by request.output, the findings of each refused page; empty at first); plus those of BrowserCapture (requests, limit, outcomes, executable, playwright, browser).\n    def capabilities(self) -> CaptureCapabilities: version_major=Capture.VERSION_MAJOR, version_minor=Capture.VERSION_MINOR, kinds=[DESKTOP, MOBILE, WEB], engines=[BROWSER, ELECTRON, TAURI], origins=[CaptureOrigin.APPLICATION], features=[].\n    async def initialize(self) -> None and async def close(self) -> None: inherited from BrowserCapture. close never raises and is safe after a partial initialize and twice.\n    async def capture(self, request: CaptureRequest) -> CaptureResult:\n      - Raises SECaptureUnsupportedInterfaceError when capabilities().fits(kind, engine, origin) is false (a mock-up origin, a native toolkit).\n      - Raises SECaptureUnavailableError when the browser is not launched.\n      - Opens request.target, an http or https URL, in a new context with BrowserCapture's device, theme, locale, timezone, fixed clock, seeded random and animation-free style. A request whose scheme, host and port equal base_url's, or whose scheme is in LOCAL_SCHEMES, goes through. Any other is aborted and listed in CaptureResult.blocked_requests.\n      - Raises SECaptureTargetUnreachableError when the address does not answer (connection refused, DNS failure).\n      - Raises SECaptureStateNotReachedError when the main response is missing or has a status of 400 or more. The cause names the status and the address.\n      - Raises SECaptureTimeoutError when the page does not settle within request.timeout_s.\n      - Raises SECaptureRefusedError when PrivacyScan().scan(await page.content()) (hscaffold.module.spec.mockup.privacy.privacy) finds anything. No file is left at request.output, refusals[request.output] holds the findings, the cause names the address, the kind and the text of the first finding, and the action is REFUSED_ACTION. The text is never logged.\n      - Otherwise writes the PNG at request.output and returns the CaptureResult as BrowserCapture does (output, width_px, height_px, digest \"sha256:...\", browser, system, duration_ms, blocked_requests, warnings).\n      - The partial file is removed on any failure.\n- hscaffold.module.adoption.capture.browser.factory.factory:\n  class ApplicationBrowserCaptureFactory(RunnableFactory[ApplicationBrowserCapture]) (RunnableFactory of hscaffold.core.runnable.factory.factory)\n    def __init__(self, requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None\n    def create(self) -> ApplicationBrowserCapture (a new, not-initialised capture over those values; passes no logger)\n- Types used: CaptureRequest and CaptureResult (hscaffold.model.module.spec.capture.request.request, .result.result), CaptureCapabilities (hscaffold.model.module.spec.capture.capability.capability), CaptureOrigin (hscaffold.model.module.spec.capture.enums), InterfaceKind and InterfaceEngine (hscaffold.model.core.config.interface.enums), PrivacyFinding (hscaffold.model.module.spec.mockup.privacy.finding.finding), and the errors SECaptureRefusedError, SECaptureStateNotReachedError, SECaptureTargetUnreachableError, SECaptureTimeoutError, SECaptureUnavailableError and SECaptureUnsupportedInterfaceError of hscaffold.module.spec.capture.exception.",
    "done_when": "`python3 -m py_compile` succeeds on the four files. `uv run ruff check tests/module/adoption/capture/browser` passes. `uv run pytest tests/convention -n 2` passes.",
    "interface": "- hscaffold.module.adoption.capture.browser.browser:\n  class ApplicationBrowserCapture(BrowserCapture) (BrowserCapture of hscaffold.module.spec.capture.browser.browser, itself a Capture and an AsyncRunnable)\n    REFUSED_ACTION: ClassVar[str] = \"Load test data only in the application's test environment, then run the capture again.\"\n    def __init__(self, requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None\n    attributes: base_url: str; refusals: Dict[str, List[PrivacyFinding]] (by request.output, the findings of each refused page; empty at first); plus those of BrowserCapture (requests, limit, outcomes, executable, playwright, browser).\n    def capabilities(self) -> CaptureCapabilities: version_major=Capture.VERSION_MAJOR, version_minor=Capture.VERSION_MINOR, kinds=[DESKTOP, MOBILE, WEB], engines=[BROWSER, ELECTRON, TAURI], origins=[CaptureOrigin.APPLICATION], features=[].\n    async def initialize(self) -> None and async def close(self) -> None: inherited from BrowserCapture. close never raises and is safe after a partial initialize and twice.\n    async def capture(self, request: CaptureRequest) -> CaptureResult:\n      - Raises SECaptureUnsupportedInterfaceError when capabilities().fits(kind, engine, origin) is false (a mock-up origin, a native toolkit).\n      - Raises SECaptureUnavailableError when the browser is not launched.\n      - Opens request.target, an http or https URL, in a new context with BrowserCapture's device, theme, locale, timezone, fixed clock, seeded random and animation-free style. A request whose scheme, host and port equal base_url's, or whose scheme is in LOCAL_SCHEMES, goes through. Any other is aborted and listed in CaptureResult.blocked_requests.\n      - Raises SECaptureTargetUnreachableError when the address does not answer (connection refused, DNS failure).\n      - Raises SECaptureStateNotReachedError when the main response is missing or has a status of 400 or more. The cause names the status and the address.\n      - Raises SECaptureTimeoutError when the page does not settle within request.timeout_s.\n      - Raises SECaptureRefusedError when PrivacyScan().scan(await page.content()) (hscaffold.module.spec.mockup.privacy.privacy) finds anything. No file is left at request.output, refusals[request.output] holds the findings, the cause names the address, the kind and the text of the first finding, and the action is REFUSED_ACTION. The text is never logged.\n      - Otherwise writes the PNG at request.output and returns the CaptureResult as BrowserCapture does (output, width_px, height_px, digest \"sha256:...\", browser, system, duration_ms, blocked_requests, warnings).\n      - The partial file is removed on any failure.\n- hscaffold.module.adoption.capture.browser.factory.factory:\n  class ApplicationBrowserCaptureFactory(RunnableFactory[ApplicationBrowserCapture]) (RunnableFactory of hscaffold.core.runnable.factory.factory)\n    def __init__(self, requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None\n    def create(self) -> ApplicationBrowserCapture (a new, not-initialised capture over those values; passes no logger)\n- Types used: CaptureRequest and CaptureResult (hscaffold.model.module.spec.capture.request.request, .result.result), CaptureCapabilities (hscaffold.model.module.spec.capture.capability.capability), CaptureOrigin (hscaffold.model.module.spec.capture.enums), InterfaceKind and InterfaceEngine (hscaffold.model.core.config.interface.enums), PrivacyFinding (hscaffold.model.module.spec.mockup.privacy.finding.finding), and the errors SECaptureRefusedError, SECaptureStateNotReachedError, SECaptureTargetUnreachableError, SECaptureTimeoutError, SECaptureUnavailableError and SECaptureUnsupportedInterfaceError of hscaffold.module.spec.capture.exception.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the capture run and its factory",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/capture/run/stand_in_capture.py",
      "tests/module/adoption/capture/run/run/conftest.py",
      "tests/module/adoption/capture/run/run/helpers.py",
      "tests/module/adoption/capture/run/run/test_outcome.py",
      "tests/module/adoption/capture/run/run/test_refusal.py",
      "tests/module/adoption/capture/run/run/test_cleanup.py",
      "tests/module/adoption/capture/run/factory/test_factory.py",
      "tests/module/adoption/capture/run/stand_in_factory.py"
    ],
    "brief": "Write the tests of `ApplicationCaptureRun`, the runnable that captures every shot of the application, publishes the PNG files, writes the manifest rows and reports each outcome.\n\nThe tests use no browser. `stand_in_capture.py` holds one class, a `Capture` subclass. It is given, per `request.output`, either PNG bytes to write (returning a `CaptureResult` with its size and digest) or an `SECaptureError` to raise. It counts its `initialize` and `close` calls and has a factory hook: the tests pass a small `RunnableFactory[Capture]` that returns it (in the same file, or as a second class in its own file under `run/`). Write fixtures in `conftest.py` and shared builders of shots and requests in `helpers.py`, with an `ApplicationShot` and its `CaptureRequest` whose output is the staging file of `root / shot.path`.\n\n`test_outcome.py` (`TestOutcome`). Test that:\n- a capture is TAKEN and its PNG is at `root / shot.path`;\n- a second run with the same bytes is UNCHANGED, leaves the file's bytes and modification time as they were, and leaves the manifest unchanged (criterion 2, REQ-T12-06);\n- the manifest `gui-manifest.json` in `root / folder` holds one row per published shot with `origin: application`, the account and the route;\n- `SECaptureStateNotReachedError` and `SECaptureTargetUnreachableError` give NOT_REACHED with their cause, the run goes on, and the shots already taken stay (criterion 7);\n- `SECaptureUnsupportedInterfaceError` gives NOT_CAPTURED;\n- `SECaptureTimeoutError` gives FAILED and exit code FAILURE;\n- with no failure or refusal, `exit_code` is SUCCESS.\n\n`test_refusal.py` (`TestRefusal`). Test that `SECaptureRefusedError` gives REFUSED with a cause naming the page text and the account, writes no image of that page, gives every later shot NOT_CAPTURED with `STOPPED_CAUSE`, keeps the earlier PNG files, and sets `exit_code` to FAILURE (criterion 4).\n\n`test_cleanup.py` (`TestCleanup`). Test that:\n- `SECaptureUnavailableError` propagates from `execute()`;\n- `close` is called once even when `run` raises, is safe after a failed `initialize` and twice, and closes the capture;\n- no staging file (`.<stem>.staging.png`) is left in the folder after success, failure or refusal (NFR-REL-08).\n\n`factory/test_factory.py` (`TestApplicationCaptureRunFactory`) checks that `create()` gives a new run holding the given values.\n\nSpecifications:\n- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md\n- REQ-T12-06: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md\n- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md\n- BR-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md\n- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md\n- I-T12-01: docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md\n\nRun coroutines with `asyncio.run`, and use no mocks.\n\nInterface (the tests and the code meet on it): - hscaffold.module.adoption.capture.run.run:\n  class ApplicationCaptureRun(AsyncRunnable) (AsyncRunnable of hscaffold.core.runnable.asynchronous)\n    STOPPED_CAUSE: ClassVar[str] = \"Not captured: the run stopped at a page with real-looking personal data.\"\n    def __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, factory: Optional[RunnableFactory[Capture]] = None, logger: Optional[Logger] = None) -> None\n      root: the project folder. folder: the screenshots folder, relative to root. shots and requests: in the same order, one request per shot, with request.output the staging file ScreenshotFile().staging(root / shot.path). factory: builds the capture; ApplicationBrowserCaptureFactory(requests, base_url, executable) of hscaffold.module.adoption.capture.browser.factory.factory when None.\n    attributes: root, folder, shots: List[ApplicationShot], requests: List[CaptureRequest], base_url, results: List[ApplicationShotResult] (one per shot, in order, filled by run), exit_code: ExitCode (ExitCode.SUCCESS until run sets it), capture: Optional[Capture] (None until initialize).\n    async def initialize(self) -> None: builds the capture through the factory and awaits its initialize(). SECaptureUnavailableError propagates.\n    async def run(self) -> None: captures the requests one after the other with await self.capture.capture(request):\n      - CaptureResult: ScreenshotFile().publish(staging, root / shot.path) gives TAKEN when written and UNCHANGED when the bytes were the same. Either way a ScreenshotEntry is kept with path, screen, state, persona=None, device, theme, sources=shot.sources, width_px, height_px, digest, browser and system from the result, origin=CaptureOrigin.APPLICATION, account=shot.account and route=shot.route. An SESpecScreenshotUnwritable gives FAILED with its cause.\n      - SECaptureRefusedError: the staging file is discarded. REFUSED with cause = error.cause + f\" Account: {shot.account or 'none'}.\" Every later shot is NOT_CAPTURED with STOPPED_CAUSE and is not captured. exit_code is ExitCode.FAILURE.\n      - SECaptureStateNotReachedError or SECaptureTargetUnreachableError: NOT_REACHED with error.cause. The run goes on.\n      - SECaptureUnsupportedInterfaceError: NOT_CAPTURED with error.cause. The run goes on.\n      - SECaptureTimeoutError or any other SECaptureError: FAILED with error.cause. The run goes on and exit_code is ExitCode.FAILURE.\n      - SECaptureUnavailableError: propagates.\n      Then, when at least one entry was kept: manifest = ScreenshotManifestFile().path(root / folder); ScreenshotManifestFile().write(manifest, read(manifest).with_entries(kept)). A write that changes nothing leaves the file untouched.\n    async def close(self) -> None: awaits capture.close() when a capture exists, never raises, and is safe after a failed initialize and twice. It removes every staging file of the requests still on disk.\n    Only error types and counts are logged, never a page's text or a credential.\n- hscaffold.module.adoption.capture.run.factory.factory:\n  class ApplicationCaptureRunFactory(RunnableFactory[ApplicationCaptureRun]) (RunnableFactory of hscaffold.core.runnable.factory.factory)\n    def __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, factory: Optional[RunnableFactory[Capture]] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> ApplicationCaptureRun (a new run over those values; passes no logger)\n- Types used:\n  ApplicationShot (hscaffold.model.module.adoption.capture.shot.shot: path, screen, route, state, account, interface, device, theme, sources)\n  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result: path, screen, route, state, account, device, theme, outcome, cause)\n  ApplicationShotOutcome (hscaffold.model.module.adoption.capture.enums: FAILED, NOT_CAPTURED, NOT_REACHED, REFUSED, TAKEN, UNCHANGED)\n  Capture (hscaffold.module.spec.capture.capture)\n  CaptureRequest and CaptureResult (hscaffold.model.module.spec.capture.request.request, .result.result)\n  ScreenshotEntry with origin, account and route (hscaffold.model.module.spec.screenshot.manifest.entry.entry)\n  ScreenshotFile (hscaffold.module.spec.screenshot.file.file: staging, publish, discard)\n  ScreenshotManifestFile (hscaffold.module.spec.screenshot.manifest.manifest: path, read, write)\n  SESpecScreenshotUnwritable (hscaffold.module.spec.screenshot.exception)\n  the SECapture* errors (hscaffold.module.spec.capture.exception)\n  ExitCode (hscaffold.core.exception.enums)",
    "done_when": "`python3 -m py_compile` succeeds on the seven files. `uv run ruff check tests/module/adoption/capture/run` passes. `uv run pytest tests/convention -n 2` passes.",
    "interface": "- hscaffold.module.adoption.capture.run.run:\n  class ApplicationCaptureRun(AsyncRunnable) (AsyncRunnable of hscaffold.core.runnable.asynchronous)\n    STOPPED_CAUSE: ClassVar[str] = \"Not captured: the run stopped at a page with real-looking personal data.\"\n    def __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, factory: Optional[RunnableFactory[Capture]] = None, logger: Optional[Logger] = None) -> None\n      root: the project folder. folder: the screenshots folder, relative to root. shots and requests: in the same order, one request per shot, with request.output the staging file ScreenshotFile().staging(root / shot.path). factory: builds the capture; ApplicationBrowserCaptureFactory(requests, base_url, executable) of hscaffold.module.adoption.capture.browser.factory.factory when None.\n    attributes: root, folder, shots: List[ApplicationShot], requests: List[CaptureRequest], base_url, results: List[ApplicationShotResult] (one per shot, in order, filled by run), exit_code: ExitCode (ExitCode.SUCCESS until run sets it), capture: Optional[Capture] (None until initialize).\n    async def initialize(self) -> None: builds the capture through the factory and awaits its initialize(). SECaptureUnavailableError propagates.\n    async def run(self) -> None: captures the requests one after the other with await self.capture.capture(request):\n      - CaptureResult: ScreenshotFile().publish(staging, root / shot.path) gives TAKEN when written and UNCHANGED when the bytes were the same. Either way a ScreenshotEntry is kept with path, screen, state, persona=None, device, theme, sources=shot.sources, width_px, height_px, digest, browser and system from the result, origin=CaptureOrigin.APPLICATION, account=shot.account and route=shot.route. An SESpecScreenshotUnwritable gives FAILED with its cause.\n      - SECaptureRefusedError: the staging file is discarded. REFUSED with cause = error.cause + f\" Account: {shot.account or 'none'}.\" Every later shot is NOT_CAPTURED with STOPPED_CAUSE and is not captured. exit_code is ExitCode.FAILURE.\n      - SECaptureStateNotReachedError or SECaptureTargetUnreachableError: NOT_REACHED with error.cause. The run goes on.\n      - SECaptureUnsupportedInterfaceError: NOT_CAPTURED with error.cause. The run goes on.\n      - SECaptureTimeoutError or any other SECaptureError: FAILED with error.cause. The run goes on and exit_code is ExitCode.FAILURE.\n      - SECaptureUnavailableError: propagates.\n      Then, when at least one entry was kept: manifest = ScreenshotManifestFile().path(root / folder); ScreenshotManifestFile().write(manifest, read(manifest).with_entries(kept)). A write that changes nothing leaves the file untouched.\n    async def close(self) -> None: awaits capture.close() when a capture exists, never raises, and is safe after a failed initialize and twice. It removes every staging file of the requests still on disk.\n    Only error types and counts are logged, never a page's text or a credential.\n- hscaffold.module.adoption.capture.run.factory.factory:\n  class ApplicationCaptureRunFactory(RunnableFactory[ApplicationCaptureRun]) (RunnableFactory of hscaffold.core.runnable.factory.factory)\n    def __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, factory: Optional[RunnableFactory[Capture]] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> ApplicationCaptureRun (a new run over those values; passes no logger)\n- Types used:\n  ApplicationShot (hscaffold.model.module.adoption.capture.shot.shot: path, screen, route, state, account, interface, device, theme, sources)\n  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result: path, screen, route, state, account, device, theme, outcome, cause)\n  ApplicationShotOutcome (hscaffold.model.module.adoption.capture.enums: FAILED, NOT_CAPTURED, NOT_REACHED, REFUSED, TAKEN, UNCHANGED)\n  Capture (hscaffold.module.spec.capture.capture)\n  CaptureRequest and CaptureResult (hscaffold.model.module.spec.capture.request.request, .result.result)\n  ScreenshotEntry with origin, account and route (hscaffold.model.module.spec.screenshot.manifest.entry.entry)\n  ScreenshotFile (hscaffold.module.spec.screenshot.file.file: staging, publish, discard)\n  ScreenshotManifestFile (hscaffold.module.spec.screenshot.manifest.manifest: path, read, write)\n  SESpecScreenshotUnwritable (hscaffold.module.spec.screenshot.exception)\n  the SECapture* errors (hscaffold.module.spec.capture.exception)\n  ExitCode (hscaffold.core.exception.enums)",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the capture source read from T7.08's configuration and inventory",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/capture/source/test_source.py"
    ],
    "brief": "Write the tests of `CaptureSource`. It is the one class of the capture that reads what T7.08 delivers: the `gui` section of the project's `harness.yaml` with `gui.adopt.*` (base URL, accounts), and the screen inventory T7.08 writes.\n\n**T7.08 was not committed when this plan was written.** Before writing, read its merged code on `origin/develop` and use its real names and files to build the fixtures in `tmp_path`:\n- `src/hscaffold/model/core/config/interface/adopt/`, including `account/config.py` and `account/enums.py`;\n- `src/hscaffold/model/core/config/interface/gui/config.py`;\n- `src/hscaffold/model/module/adoption/screen/inventory/` and `found/`;\n- `src/hscaffold/module/adoption/screen/inventory/inventory.py`.\n\nIf T7.08 is still not merged, stop and report `blocked_by` T7.08 (TKT-19). Never invent its classes.\n\nIn one `TestCaptureSource` class, test that:\n- with no `harness.yaml`, or one that declares no graphical interface, `interfaces()` is empty and `targets()` is empty (BR-F10-01);\n- `interfaces()`, `settings()` (defaults when `gui.capture` is absent) and `folder()` (T3.11's default when `gui.screenshots` is absent) are read;\n- `accounts()` gives (name, kind value) pairs in order, with None for an account with no kind, and `kind: real` kept as `real` so the guard can name it (criterion 3);\n- `base_url()` gives `gui.adopt.base-url`;\n- `targets()` gives one `ApplicationTarget` per screen and state of the inventory, with its route, its account and its interface;\n- an unreadable `harness.yaml` or inventory raises `SEAdoptionCaptureSourceError`;\n- no credential value is ever returned: set the environment variable a `credential-key` names to a known token and check it appears in no returned value (REQ-T08-03).\n\nSpecifications:\n- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md\n- FL-F10-02: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md\n- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md\n- BR-F10-01: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md\n- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n- E-F10-01: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n\nInterface (the tests and the code meet on it): - hscaffold.module.adoption.capture.source.source:\n  class CaptureSource:\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None (root: the absolute folder of the adopted project, AdoptState.root)\n    def interfaces(self) -> List[InterfaceConfig]: the gui.interfaces of the project's harness.yaml, read with the same file class and models T7.08's screen step uses. Gives [] when there is no harness.yaml or GuiConfig.is_declared is false.\n    def settings(self) -> CaptureConfig: gui.capture, or CaptureConfig() with its defaults when absent.\n    def folder(self) -> str: the screenshots folder relative to root, by the same rule as SpecScreenshots.screenshots_folder of hscaffold.module.spec.screenshot.screenshot (gui.screenshots folder, else T3.11's default).\n    def accounts(self) -> List[Tuple[str, Optional[str]]]: (name, kind) of each account of gui.adopt.accounts, in order. kind is the declared value as a string, or None when the account declares none. Never a credential key's value.\n    def base_url(self) -> str: gui.adopt.base-url.\n    def targets(self) -> List[ApplicationTarget]: one per screen and state of T7.08's screen inventory, in inventory order. route is the screen's route, account is the account the inventory names for it or None, and interface is the interface the inventory names or else the first declared interface. Gives [] when there is no inventory.\n    Raises SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception) when harness.yaml or the inventory exists but cannot be read or validated. The error is logged at ERROR with type(error).__name__ only.\n- Types used: ApplicationTarget (hscaffold.model.module.adoption.capture.target.target: screen, route, state, account: Optional[str], interface), InterfaceConfig (hscaffold.model.core.config.interface.config), CaptureConfig (hscaffold.model.core.config.interface.capture.config), and T7.08's adopt configuration and screen inventory models, by their merged names.",
    "done_when": "`python3 -m py_compile tests/module/adoption/capture/source/test_source.py` succeeds. `uv run ruff check` on it passes. `uv run pytest tests/convention -n 2` passes.",
    "interface": "- hscaffold.module.adoption.capture.source.source:\n  class CaptureSource:\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None (root: the absolute folder of the adopted project, AdoptState.root)\n    def interfaces(self) -> List[InterfaceConfig]: the gui.interfaces of the project's harness.yaml, read with the same file class and models T7.08's screen step uses. Gives [] when there is no harness.yaml or GuiConfig.is_declared is false.\n    def settings(self) -> CaptureConfig: gui.capture, or CaptureConfig() with its defaults when absent.\n    def folder(self) -> str: the screenshots folder relative to root, by the same rule as SpecScreenshots.screenshots_folder of hscaffold.module.spec.screenshot.screenshot (gui.screenshots folder, else T3.11's default).\n    def accounts(self) -> List[Tuple[str, Optional[str]]]: (name, kind) of each account of gui.adopt.accounts, in order. kind is the declared value as a string, or None when the account declares none. Never a credential key's value.\n    def base_url(self) -> str: gui.adopt.base-url.\n    def targets(self) -> List[ApplicationTarget]: one per screen and state of T7.08's screen inventory, in inventory order. route is the screen's route, account is the account the inventory names for it or None, and interface is the interface the inventory names or else the first declared interface. Gives [] when there is no inventory.\n    Raises SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception) when harness.yaml or the inventory exists but cannot be read or validated. The error is logged at ERROR with type(error).__name__ only.\n- Types used: ApplicationTarget (hscaffold.model.module.adoption.capture.target.target: screen, route, state, account: Optional[str], interface), InterfaceConfig (hscaffold.model.core.config.interface.config), CaptureConfig (hscaffold.model.core.config.interface.capture.config), and T7.08's adopt configuration and screen inventory models, by their merged names.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the CAPTURE stage and the adopt capture step end to end",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/adoption/step/test_enums.py",
      "tests/module/adoption/capture/step/step/conftest.py",
      "tests/module/adoption/capture/step/step/helpers.py",
      "tests/module/adoption/capture/step/step/test_refusal.py",
      "tests/module/adoption/capture/step/step/test_capture.py",
      "tests/module/adoption/capture/step/step/test_secret.py",
      "tests/module/adoption/capture/step/step/test_cleanup.py"
    ],
    "brief": "Write the tests of the step of `adopt` that photographs the running application, and of its stage.\n\nIn `tests/model/module/adoption/step/test_enums.py`, keep the existing tests. Add that `AdoptStage.CAPTURE` has the value `capture` and comes directly after the stage of T7.08's screen step. Check also that `AdoptStepRegistry()` finds `AdoptCaptureStep` for it, at `hscaffold.module.adoption.capture.step.step`.\n\n**T7.08 was not committed when this plan was written.** Read its merged code on `origin/develop` before writing, and build the fixtures with its real names:\n- `gui.adopt.*` in `src/hscaffold/model/core/config/interface/adopt/`;\n- the screen inventory file and models in `src/hscaffold/model/module/adoption/screen/inventory/` and `src/hscaffold/module/adoption/screen/inventory/inventory.py`;\n- the application start in `src/hscaffold/module/adoption/screen/application/`.\n\nIf T7.08 is still not merged, report `blocked_by` T7.08 and stop (TKT-19).\n\nThe sample application is static HTML written by `helpers.py` into `tmp_path / \"app\"`: three routes, and on demand a page showing `jane.doe@acme-corp.com`. It is served by a start command that runs `sys.executable -m http.server <free port> --directory <app>`. `helpers.py` also writes `harness.yaml` with one web interface, two devices and the themes light and dark, `gui.adopt` with the start command, base URL and test accounts whose credential keys name environment variables, and T7.08's inventory. Skip like `tests/module/spec/capture/browser/conftest.py` when Chromium is missing. Run each step through `asyncio.run(step.execute())`, built with `AdoptState(root=...)`, a `TerminalConsole` that captures its output, and the registry the other step tests use.\n\nThe test files:\n- `test_capture.py` (`TestCapture`), criteria 1, 2 and 8 of TICKET.md: one PNG per screen, state, device and theme, each with an `origin: application` row in `gui-manifest.json`. A second run leaves every file byte-identical and the manifest unchanged. The hash of the application's folder is the same before and after. A project with no graphical interface or no inventory starts nothing, writes nothing and exits success (BR-F10-01).\n- `test_refusal.py` (`TestRefusal`), criteria 3 and 4: an account with `kind: real`, or with no kind, gives exit code 2 (`ExitCode.USAGE`), names the account in the output, and starts no application: the port never answers and no process is left. A page with a real e-mail address saves no image of that page, names the page, the text and the account, and gives exit code 1. The screenshots taken before it stay.\n- `test_secret.py` (`TestSecret`), criterion 5: with the credential environment variable set to a known password and token, neither appears in the console output, the log records (caplog), `gui-manifest.json` or any file written under the project.\n- `test_cleanup.py` (`TestCleanup`), criteria 6 and 7: after success, failure or a cancelled run, no process of the start command and no Chromium launched by the run remains (check with `psutil` if it is a dependency, else `os.kill(pid, 0)` on the pids recorded). A route answering 404 is listed `not reached` with its cause, and no screen is invented. No staging file remains.\n\nSpecifications:\n- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md\n- FL-F10-02: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md\n- BR-F10-01: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md\n- BR-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md\n- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md\n- REQ-T12-06: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md\n- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- D28: docs/specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md\n- Repository layout: docs/specs/03-technical/repository-layout.md\n\nNo mocks, no async tests.\n\nInterface (the tests and the code meet on it): - hscaffold.model.module.adoption.step.enums.AdoptStage (StrEnum, @unique) gains CAPTURE = \"capture\", placed directly after the member T7.08 adds for its screen step (the stage whose module is hscaffold.module.adoption.screen.step.step). Its docstring's Attributes gains \"CAPTURE: Take the screenshots of the running application.\" Every other member, its value and its order are unchanged.\n- hscaffold.module.adoption.capture.step.step:\n  class AdoptCaptureStep(AdoptStep) (AdoptStep of hscaffold.module.adoption.step.step)\n    STAGE: ClassVar[AdoptStage] = AdoptStage.CAPTURE\n    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    attributes: results: List[ApplicationShotResult] (empty until perform ends), exit_code: ExitCode (inherited, ExitCode.SUCCESS by default)\n    async def perform(self) -> None, in this order:\n      1. source = CaptureSource(state.root). When source.interfaces() or source.targets() is empty: no application, no browser, no file, nothing printed, exit_code SUCCESS.\n      2. CaptureAccountGuard().refuse_real(source.accounts()). On SEAdoptionCaptureRealAccountError: print its cause and action through the console, exit_code = ExitCode.USAGE, return before anything is started.\n      3. shots = ApplicationShotPlan().shots(targets, interfaces, source.folder(), source.settings()). requests = [ApplicationRequestBuilder(state.root, source.base_url()).request(shot, its interface, source.settings())].\n      4. Start the application with T7.08's application runnable, built through its factory (hscaffold.module.adoption.screen.application), signing in the way T7.08 does. If it fails to start, print T7.08's error cause and action and set exit_code to its EXIT_CODE.\n      5. run = ApplicationCaptureRunFactory(state.root, source.folder(), shots, requests, source.base_url()).create(); await run.execute(). On SECaptureUnavailableError: print cause and action, exit_code = ExitCode.USAGE.\n      6. In a finally block, the application is always closed, with its child processes, on success, failure, KeyboardInterrupt or asyncio.CancelledError (re-raised after the close).\n      7. results = run.results; ApplicationCaptureReport(console).write_results(results); exit_code = run.exit_code (FAILURE when a page was refused or a shot failed).\n      SEAdoptionCaptureSourceError: print cause and action, exit_code = ExitCode.FAILURE.\n      No credential, page text or token is logged.\n- Types used:\n  AdoptState (hscaffold.model.module.adoption.state.state)\n  TerminalConsole (hscaffold.core.terminal.output.console.console)\n  Registry (hscaffold.extension.registry.registry)\n  ExitCode (hscaffold.core.exception.enums)\n  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result)\n  CaptureSource (hscaffold.module.adoption.capture.source.source)\n  CaptureAccountGuard (hscaffold.module.adoption.capture.account.account)\n  ApplicationShotPlan (hscaffold.module.adoption.capture.plan.plan)\n  ApplicationRequestBuilder (hscaffold.module.adoption.capture.request.request)\n  ApplicationCaptureRunFactory (hscaffold.module.adoption.capture.run.factory.factory)\n  ApplicationCaptureReport (hscaffold.module.adoption.capture.report.report)\n  SEAdoptionCaptureRealAccountError and SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception)\n  SECaptureUnavailableError (hscaffold.module.spec.capture.exception)\n  AdoptStepRegistry (hscaffold.module.adoption.step.registry.registry)",
    "done_when": "`python3 -m py_compile` succeeds on the seven files. `uv run ruff check tests/module/adoption/capture/step tests/model/module/adoption/step` passes. `uv run pytest tests/convention -n 2` passes.",
    "interface": "- hscaffold.model.module.adoption.step.enums.AdoptStage (StrEnum, @unique) gains CAPTURE = \"capture\", placed directly after the member T7.08 adds for its screen step (the stage whose module is hscaffold.module.adoption.screen.step.step). Its docstring's Attributes gains \"CAPTURE: Take the screenshots of the running application.\" Every other member, its value and its order are unchanged.\n- hscaffold.module.adoption.capture.step.step:\n  class AdoptCaptureStep(AdoptStep) (AdoptStep of hscaffold.module.adoption.step.step)\n    STAGE: ClassVar[AdoptStage] = AdoptStage.CAPTURE\n    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    attributes: results: List[ApplicationShotResult] (empty until perform ends), exit_code: ExitCode (inherited, ExitCode.SUCCESS by default)\n    async def perform(self) -> None, in this order:\n      1. source = CaptureSource(state.root). When source.interfaces() or source.targets() is empty: no application, no browser, no file, nothing printed, exit_code SUCCESS.\n      2. CaptureAccountGuard().refuse_real(source.accounts()). On SEAdoptionCaptureRealAccountError: print its cause and action through the console, exit_code = ExitCode.USAGE, return before anything is started.\n      3. shots = ApplicationShotPlan().shots(targets, interfaces, source.folder(), source.settings()). requests = [ApplicationRequestBuilder(state.root, source.base_url()).request(shot, its interface, source.settings())].\n      4. Start the application with T7.08's application runnable, built through its factory (hscaffold.module.adoption.screen.application), signing in the way T7.08 does. If it fails to start, print T7.08's error cause and action and set exit_code to its EXIT_CODE.\n      5. run = ApplicationCaptureRunFactory(state.root, source.folder(), shots, requests, source.base_url()).create(); await run.execute(). On SECaptureUnavailableError: print cause and action, exit_code = ExitCode.USAGE.\n      6. In a finally block, the application is always closed, with its child processes, on success, failure, KeyboardInterrupt or asyncio.CancelledError (re-raised after the close).\n      7. results = run.results; ApplicationCaptureReport(console).write_results(results); exit_code = run.exit_code (FAILURE when a page was refused or a shot failed).\n      SEAdoptionCaptureSourceError: print cause and action, exit_code = ExitCode.FAILURE.\n      No credential, page text or token is logged.\n- Types used:\n  AdoptState (hscaffold.model.module.adoption.state.state)\n  TerminalConsole (hscaffold.core.terminal.output.console.console)\n  Registry (hscaffold.extension.registry.registry)\n  ExitCode (hscaffold.core.exception.enums)\n  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result)\n  CaptureSource (hscaffold.module.adoption.capture.source.source)\n  CaptureAccountGuard (hscaffold.module.adoption.capture.account.account)\n  ApplicationShotPlan (hscaffold.module.adoption.capture.plan.plan)\n  ApplicationRequestBuilder (hscaffold.module.adoption.capture.request.request)\n  ApplicationCaptureRunFactory (hscaffold.module.adoption.capture.run.factory.factory)\n  ApplicationCaptureReport (hscaffold.module.adoption.capture.report.report)\n  SEAdoptionCaptureRealAccountError and SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception)\n  SECaptureUnavailableError (hscaffold.module.spec.capture.exception)\n  AdoptStepRegistry (hscaffold.module.adoption.step.registry.registry)",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Capture models: target, shot, result and outcome enum",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/adoption/capture/__init__.py",
      "src/hscaffold/model/module/adoption/capture/enums.py",
      "src/hscaffold/model/module/adoption/capture/target/__init__.py",
      "src/hscaffold/model/module/adoption/capture/target/target.py",
      "src/hscaffold/model/module/adoption/capture/target/exception/__init__.py",
      "src/hscaffold/model/module/adoption/capture/target/exception/application_target_exceptions.py",
      "src/hscaffold/model/module/adoption/capture/shot/__init__.py",
      "src/hscaffold/model/module/adoption/capture/shot/shot.py",
      "src/hscaffold/model/module/adoption/capture/shot/exception/__init__.py",
      "src/hscaffold/model/module/adoption/capture/shot/exception/application_shot_exceptions.py",
      "src/hscaffold/model/module/adoption/capture/result/__init__.py",
      "src/hscaffold/model/module/adoption/capture/result/result.py",
      "src/hscaffold/model/module/adoption/capture/result/exception/__init__.py",
      "src/hscaffold/model/module/adoption/capture/result/exception/application_shot_result_exceptions.py"
    ],
    "brief": "Create the Pydantic models of the capture of a running application, so that the tests of K01 pass.\n\nModels (D37):\n- they import only `hscaffold.model` and `hscaffold.core.exception`, and never log;\n- no `@classmethod`;\n- validators `validate_<field>` with `mode=\"before\"`, each raising its own exception with a message `Invalid <field>: {value!r}.` then `Must ...` (the exception-and-log-messages skill);\n- `Attributes:` lists every field and `model_config`.\n\nModel the shape on `src/hscaffold/model/module/spec/screenshot/screenshot.py` (path checks, kebab aliases, frozen) and its exception package. Each `exception/__init__.py` re-exports a sorted `__all__`. Each grouped exceptions file opens with its `SEInvalid<Model>Exception`, the others sorted by name. Enum members are listed under `Attributes:`.\n\nSpecifications:\n- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md\n- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md\n- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md\n- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.adoption.capture. Every model is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), populate_by_name=True). Every field has Field(description=...) and a @field_validator(<field>, mode=\"before\") named validate_<field> that raises the field's own exception. Strings are stripped and an empty string is refused. None becomes the default where the field has one. A bool is refused where a string or enum is expected. Every exception is built as Exc(cause: str, action: str), e.g. Exc(f\"Invalid route: {value!r}.\", \"Must start with /.\"). The exceptions derive from SEInvalidModelException of hscaffold.core.exception.base_exceptions.\n\n- hscaffold.model.module.adoption.capture.enums:\n  @unique class ApplicationShotOutcome(StrEnum): FAILED = \"failed\"; NOT_CAPTURED = \"not-captured\"; NOT_REACHED = \"not-reached\"; REFUSED = \"refused\"; TAKEN = \"taken\"; UNCHANGED = \"unchanged\".\n\n- hscaffold.model.module.adoption.capture.target.target: class ApplicationTarget(BaseModel). One screen and state of the running application to photograph.\n  screen: str (the screen's name in T7.08's inventory, non-empty)\n  route: str (non-empty, starts with \"/\")\n  state: str (non-empty)\n  account: Optional[str] = None (the name of the test account to sign in with, non-empty when given)\n  interface: str (the name of the gui interface, non-empty)\n  Exceptions are in target/exception/application_target_exceptions.py and re-exported in a sorted __all__ by hscaffold.model.module.adoption.capture.target.exception: SEInvalidApplicationTargetException(SEInvalidModelException); SEApplicationTargetInvalidAccount, SEApplicationTargetInvalidInterface, SEApplicationTargetInvalidRoute, SEApplicationTargetInvalidScreen and SEApplicationTargetInvalidState, each a subclass of SEInvalidApplicationTargetException.\n\n- hscaffold.model.module.adoption.capture.shot.shot: class ApplicationShot(BaseModel). One PNG to take of the running application.\n  SOURCES_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n  path: str (relative path with forward slashes, ending in \".png\"; refused: a leading \"/\", a drive letter, a backslash, a \"..\" segment)\n  screen: str; route: str (starts with \"/\"); state: str\n  account: Optional[str] = None\n  interface: str; device: str; theme: str (all non-empty)\n  sources: str (matches SOURCES_PATTERN)\n  Exceptions are in shot/exception/application_shot_exceptions.py and re-exported by hscaffold.model.module.adoption.capture.shot.exception: SEInvalidApplicationShotException(SEInvalidModelException); SEApplicationShotInvalidAccount, SEApplicationShotInvalidDevice, SEApplicationShotInvalidInterface, SEApplicationShotInvalidPath, SEApplicationShotInvalidRoute, SEApplicationShotInvalidScreen, SEApplicationShotInvalidSources, SEApplicationShotInvalidState and SEApplicationShotInvalidTheme, each a subclass of SEInvalidApplicationShotException.\n\n- hscaffold.model.module.adoption.capture.result.result: class ApplicationShotResult(BaseModel). What a run did with one shot.\n  path: str; screen: str; route: str (starts with \"/\"); state: str\n  account: Optional[str] = None\n  device: str; theme: str\n  outcome: ApplicationShotOutcome (the enum or its value; anything else is refused)\n  cause: Optional[str] = None (non-empty when given)\n  @model_validator(mode=\"after\") validate_cause: raises SEApplicationShotResultInvalidCause when outcome is neither TAKEN nor UNCHANGED and cause is None.\n  Exceptions are in result/exception/application_shot_result_exceptions.py and re-exported by hscaffold.model.module.adoption.capture.result.exception: SEInvalidApplicationShotResultException(SEInvalidModelException); SEApplicationShotResultInvalidAccount, SEApplicationShotResultInvalidCause, SEApplicationShotResultInvalidDevice, SEApplicationShotResultInvalidOutcome, SEApplicationShotResultInvalidPath, SEApplicationShotResultInvalidRoute, SEApplicationShotResultInvalidScreen, SEApplicationShotResultInvalidState and SEApplicationShotResultInvalidTheme, each a subclass of SEInvalidApplicationShotResultException.",
    "done_when": "`uv run pytest tests/model/module/adoption/capture -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/module/adoption/capture` and `uv run mypy src/hscaffold/model/module/adoption/capture` pass.",
    "interface": "Package hscaffold.model.module.adoption.capture. Every model is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), populate_by_name=True). Every field has Field(description=...) and a @field_validator(<field>, mode=\"before\") named validate_<field> that raises the field's own exception. Strings are stripped and an empty string is refused. None becomes the default where the field has one. A bool is refused where a string or enum is expected. Every exception is built as Exc(cause: str, action: str), e.g. Exc(f\"Invalid route: {value!r}.\", \"Must start with /.\"). The exceptions derive from SEInvalidModelException of hscaffold.core.exception.base_exceptions.\n\n- hscaffold.model.module.adoption.capture.enums:\n  @unique class ApplicationShotOutcome(StrEnum): FAILED = \"failed\"; NOT_CAPTURED = \"not-captured\"; NOT_REACHED = \"not-reached\"; REFUSED = \"refused\"; TAKEN = \"taken\"; UNCHANGED = \"unchanged\".\n\n- hscaffold.model.module.adoption.capture.target.target: class ApplicationTarget(BaseModel). One screen and state of the running application to photograph.\n  screen: str (the screen's name in T7.08's inventory, non-empty)\n  route: str (non-empty, starts with \"/\")\n  state: str (non-empty)\n  account: Optional[str] = None (the name of the test account to sign in with, non-empty when given)\n  interface: str (the name of the gui interface, non-empty)\n  Exceptions are in target/exception/application_target_exceptions.py and re-exported in a sorted __all__ by hscaffold.model.module.adoption.capture.target.exception: SEInvalidApplicationTargetException(SEInvalidModelException); SEApplicationTargetInvalidAccount, SEApplicationTargetInvalidInterface, SEApplicationTargetInvalidRoute, SEApplicationTargetInvalidScreen and SEApplicationTargetInvalidState, each a subclass of SEInvalidApplicationTargetException.\n\n- hscaffold.model.module.adoption.capture.shot.shot: class ApplicationShot(BaseModel). One PNG to take of the running application.\n  SOURCES_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n  path: str (relative path with forward slashes, ending in \".png\"; refused: a leading \"/\", a drive letter, a backslash, a \"..\" segment)\n  screen: str; route: str (starts with \"/\"); state: str\n  account: Optional[str] = None\n  interface: str; device: str; theme: str (all non-empty)\n  sources: str (matches SOURCES_PATTERN)\n  Exceptions are in shot/exception/application_shot_exceptions.py and re-exported by hscaffold.model.module.adoption.capture.shot.exception: SEInvalidApplicationShotException(SEInvalidModelException); SEApplicationShotInvalidAccount, SEApplicationShotInvalidDevice, SEApplicationShotInvalidInterface, SEApplicationShotInvalidPath, SEApplicationShotInvalidRoute, SEApplicationShotInvalidScreen, SEApplicationShotInvalidSources, SEApplicationShotInvalidState and SEApplicationShotInvalidTheme, each a subclass of SEInvalidApplicationShotException.\n\n- hscaffold.model.module.adoption.capture.result.result: class ApplicationShotResult(BaseModel). What a run did with one shot.\n  path: str; screen: str; route: str (starts with \"/\"); state: str\n  account: Optional[str] = None\n  device: str; theme: str\n  outcome: ApplicationShotOutcome (the enum or its value; anything else is refused)\n  cause: Optional[str] = None (non-empty when given)\n  @model_validator(mode=\"after\") validate_cause: raises SEApplicationShotResultInvalidCause when outcome is neither TAKEN nor UNCHANGED and cause is None.\n  Exceptions are in result/exception/application_shot_result_exceptions.py and re-exported by hscaffold.model.module.adoption.capture.result.exception: SEInvalidApplicationShotResultException(SEInvalidModelException); SEApplicationShotResultInvalidAccount, SEApplicationShotResultInvalidCause, SEApplicationShotResultInvalidDevice, SEApplicationShotResultInvalidOutcome, SEApplicationShotResultInvalidPath, SEApplicationShotResultInvalidRoute, SEApplicationShotResultInvalidScreen, SEApplicationShotResultInvalidState and SEApplicationShotResultInvalidTheme, each a subclass of SEInvalidApplicationShotResultException.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Origin, account and route in a screenshot manifest entry",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/module/spec/screenshot/manifest/entry/entry.py",
      "src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/__init__.py",
      "src/hscaffold/model/module/spec/screenshot/manifest/entry/exception/screenshot_entry_exceptions.py"
    ],
    "brief": "Add the fields `origin`, `account` and `route` to T3.11's `ScreenshotEntry`, so that a row of `gui-manifest.json` says whether it pictures a mock-up or the running application, and with which test account and route (E-F10-04, UC-F10-07 step 6). The tests of K02 must pass.\n\nFollow the existing validators of the file. Add the three exceptions to the grouped file in name order after the base, and to the sorted `__all__`. Update the class's `Attributes:`. Change no other field or behaviour: T3.11's mock-up rows keep the default `origin` `mock-up`.\n\nThen run T3.11's and T3.12's tests, which read manifests: `tests/model/module/spec`, `tests/module/spec/screenshot` and `tests/module/spec/freshness`. If one outside your files fails because of the new keys, report it in `blocked_by` and never change it (TKT-19).\n\nSpecifications:\n- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md\n- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md\n- BR-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md\n- REQ-T12-06: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md\n\nInterface (the tests and the code meet on it): hscaffold.model.module.spec.screenshot.manifest.entry.entry.ScreenshotEntry (T3.11) keeps every existing field, validator and exception. It gains three fields, declared after `system`:\n  origin: CaptureOrigin = CaptureOrigin.MOCK_UP (CaptureOrigin of hscaffold.model.module.spec.capture.enums; accepts the enum or its value \"mock-up\"/\"application\"; None becomes MOCK_UP; anything else raises SEScreenshotEntryInvalidOrigin; validator validate_origin)\n  account: Optional[str] = None (the test account's name; stripped; empty or non-string raises SEScreenshotEntryInvalidAccount; validator validate_account)\n  route: Optional[str] = None (the application's route; stripped; must start with \"/\", else SEScreenshotEntryInvalidRoute; validator validate_route)\n  @model_validator(mode=\"after\") validate_origin_fields: with origin MOCK_UP, an account raises SEScreenshotEntryInvalidAccount and a route raises SEScreenshotEntryInvalidRoute.\n  Serialised keys (by_alias): \"origin\", \"account\", \"route\".\nNew exceptions in hscaffold/model/module/spec/screenshot/manifest/entry/exception/screenshot_entry_exceptions.py, each a subclass of SEInvalidScreenshotEntryException, sorted by name after the base class and built as Exc(cause: str, action: str): SEScreenshotEntryInvalidAccount, SEScreenshotEntryInvalidOrigin, SEScreenshotEntryInvalidRoute. They are re-exported, with the existing ones, in the sorted __all__ of hscaffold.model.module.spec.screenshot.manifest.entry.exception.\nScreenshotManifest, ScreenshotManifestFile and their methods are unchanged (render sorts the entries by path and dumps by alias).",
    "done_when": "`uv run pytest tests/model/module/spec/screenshot tests/module/spec/screenshot tests/module/spec/freshness -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/module/spec/screenshot` and `uv run mypy src/hscaffold/model/module/spec/screenshot` pass.",
    "interface": "hscaffold.model.module.spec.screenshot.manifest.entry.entry.ScreenshotEntry (T3.11) keeps every existing field, validator and exception. It gains three fields, declared after `system`:\n  origin: CaptureOrigin = CaptureOrigin.MOCK_UP (CaptureOrigin of hscaffold.model.module.spec.capture.enums; accepts the enum or its value \"mock-up\"/\"application\"; None becomes MOCK_UP; anything else raises SEScreenshotEntryInvalidOrigin; validator validate_origin)\n  account: Optional[str] = None (the test account's name; stripped; empty or non-string raises SEScreenshotEntryInvalidAccount; validator validate_account)\n  route: Optional[str] = None (the application's route; stripped; must start with \"/\", else SEScreenshotEntryInvalidRoute; validator validate_route)\n  @model_validator(mode=\"after\") validate_origin_fields: with origin MOCK_UP, an account raises SEScreenshotEntryInvalidAccount and a route raises SEScreenshotEntryInvalidRoute.\n  Serialised keys (by_alias): \"origin\", \"account\", \"route\".\nNew exceptions in hscaffold/model/module/spec/screenshot/manifest/entry/exception/screenshot_entry_exceptions.py, each a subclass of SEInvalidScreenshotEntryException, sorted by name after the base class and built as Exc(cause: str, action: str): SEScreenshotEntryInvalidAccount, SEScreenshotEntryInvalidOrigin, SEScreenshotEntryInvalidRoute. They are re-exported, with the existing ones, in the sorted __all__ of hscaffold.model.module.spec.screenshot.manifest.entry.exception.\nScreenshotManifest, ScreenshotManifestFile and their methods are unchanged (render sorts the entries by path and dumps by alias).",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "The CAPTURE stage of adopt",
    "agent": "implementer",
    "depends_on": [
      "K08"
    ],
    "files": [
      "src/hscaffold/model/module/adoption/step/enums.py"
    ],
    "brief": "Add the member `CAPTURE = \"capture\"` to `AdoptStage`, so that the registry of steps of T7.01 (`src/hscaffold/module/adoption/step/registry/registry.py`) finds the capture step at `hscaffold.module.adoption.capture.step.step` and runs it after the screens are found.\n\nT7.08, a prerequisite merged before this ticket runs, adds its own member for its screen step to this file. Put `CAPTURE` directly after that member, and add its line to `Attributes:`. Keep every other member, value and order. If T7.08's member is not on `origin/develop`, report `blocked_by` T7.08.\n\nThe registry's Notes say the members' order is the steps' order (FL-F2-01).\n\nSpecifications:\n- UC-F10-07 (trigger: `hscaffold adopt` after the screens are found): docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md\n- FL-F10-02: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md\n- Repository layout: docs/specs/03-technical/repository-layout.md\n\nThe registry test of K08 needs the step of K18, so only the enum tests are this task's gate.\n\nInterface (the tests and the code meet on it): - hscaffold.model.module.adoption.step.enums.AdoptStage (StrEnum, @unique) gains CAPTURE = \"capture\", placed directly after the member T7.08 adds for its screen step (the stage whose module is hscaffold.module.adoption.screen.step.step). Its docstring's Attributes gains \"CAPTURE: Take the screenshots of the running application.\" Every other member, its value and its order are unchanged.\n- hscaffold.module.adoption.capture.step.step:\n  class AdoptCaptureStep(AdoptStep) (AdoptStep of hscaffold.module.adoption.step.step)\n    STAGE: ClassVar[AdoptStage] = AdoptStage.CAPTURE\n    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    attributes: results: List[ApplicationShotResult] (empty until perform ends), exit_code: ExitCode (inherited, ExitCode.SUCCESS by default)\n    async def perform(self) -> None, in this order:\n      1. source = CaptureSource(state.root). When source.interfaces() or source.targets() is empty: no application, no browser, no file, nothing printed, exit_code SUCCESS.\n      2. CaptureAccountGuard().refuse_real(source.accounts()). On SEAdoptionCaptureRealAccountError: print its cause and action through the console, exit_code = ExitCode.USAGE, return before anything is started.\n      3. shots = ApplicationShotPlan().shots(targets, interfaces, source.folder(), source.settings()). requests = [ApplicationRequestBuilder(state.root, source.base_url()).request(shot, its interface, source.settings())].\n      4. Start the application with T7.08's application runnable, built through its factory (hscaffold.module.adoption.screen.application), signing in the way T7.08 does. If it fails to start, print T7.08's error cause and action and set exit_code to its EXIT_CODE.\n      5. run = ApplicationCaptureRunFactory(state.root, source.folder(), shots, requests, source.base_url()).create(); await run.execute(). On SECaptureUnavailableError: print cause and action, exit_code = ExitCode.USAGE.\n      6. In a finally block, the application is always closed, with its child processes, on success, failure, KeyboardInterrupt or asyncio.CancelledError (re-raised after the close).\n      7. results = run.results; ApplicationCaptureReport(console).write_results(results); exit_code = run.exit_code (FAILURE when a page was refused or a shot failed).\n      SEAdoptionCaptureSourceError: print cause and action, exit_code = ExitCode.FAILURE.\n      No credential, page text or token is logged.\n- Types used:\n  AdoptState (hscaffold.model.module.adoption.state.state)\n  TerminalConsole (hscaffold.core.terminal.output.console.console)\n  Registry (hscaffold.extension.registry.registry)\n  ExitCode (hscaffold.core.exception.enums)\n  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result)\n  CaptureSource (hscaffold.module.adoption.capture.source.source)\n  CaptureAccountGuard (hscaffold.module.adoption.capture.account.account)\n  ApplicationShotPlan (hscaffold.module.adoption.capture.plan.plan)\n  ApplicationRequestBuilder (hscaffold.module.adoption.capture.request.request)\n  ApplicationCaptureRunFactory (hscaffold.module.adoption.capture.run.factory.factory)\n  ApplicationCaptureReport (hscaffold.module.adoption.capture.report.report)\n  SEAdoptionCaptureRealAccountError and SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception)\n  SECaptureUnavailableError (hscaffold.module.spec.capture.exception)\n  AdoptStepRegistry (hscaffold.module.adoption.step.registry.registry)",
    "done_when": "`uv run pytest tests/model/module/adoption/step/test_enums.py -n 2 -k \"not registry\"` passes, as do `uv run pytest tests/module/adoption/step tests/module/adoption/flow -n 2` and `uv run pytest tests/convention -n 2`.",
    "interface": "- hscaffold.model.module.adoption.step.enums.AdoptStage (StrEnum, @unique) gains CAPTURE = \"capture\", placed directly after the member T7.08 adds for its screen step (the stage whose module is hscaffold.module.adoption.screen.step.step). Its docstring's Attributes gains \"CAPTURE: Take the screenshots of the running application.\" Every other member, its value and its order are unchanged.\n- hscaffold.module.adoption.capture.step.step:\n  class AdoptCaptureStep(AdoptStep) (AdoptStep of hscaffold.module.adoption.step.step)\n    STAGE: ClassVar[AdoptStage] = AdoptStage.CAPTURE\n    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    attributes: results: List[ApplicationShotResult] (empty until perform ends), exit_code: ExitCode (inherited, ExitCode.SUCCESS by default)\n    async def perform(self) -> None, in this order:\n      1. source = CaptureSource(state.root). When source.interfaces() or source.targets() is empty: no application, no browser, no file, nothing printed, exit_code SUCCESS.\n      2. CaptureAccountGuard().refuse_real(source.accounts()). On SEAdoptionCaptureRealAccountError: print its cause and action through the console, exit_code = ExitCode.USAGE, return before anything is started.\n      3. shots = ApplicationShotPlan().shots(targets, interfaces, source.folder(), source.settings()). requests = [ApplicationRequestBuilder(state.root, source.base_url()).request(shot, its interface, source.settings())].\n      4. Start the application with T7.08's application runnable, built through its factory (hscaffold.module.adoption.screen.application), signing in the way T7.08 does. If it fails to start, print T7.08's error cause and action and set exit_code to its EXIT_CODE.\n      5. run = ApplicationCaptureRunFactory(state.root, source.folder(), shots, requests, source.base_url()).create(); await run.execute(). On SECaptureUnavailableError: print cause and action, exit_code = ExitCode.USAGE.\n      6. In a finally block, the application is always closed, with its child processes, on success, failure, KeyboardInterrupt or asyncio.CancelledError (re-raised after the close).\n      7. results = run.results; ApplicationCaptureReport(console).write_results(results); exit_code = run.exit_code (FAILURE when a page was refused or a shot failed).\n      SEAdoptionCaptureSourceError: print cause and action, exit_code = ExitCode.FAILURE.\n      No credential, page text or token is logged.\n- Types used:\n  AdoptState (hscaffold.model.module.adoption.state.state)\n  TerminalConsole (hscaffold.core.terminal.output.console.console)\n  Registry (hscaffold.extension.registry.registry)\n  ExitCode (hscaffold.core.exception.enums)\n  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result)\n  CaptureSource (hscaffold.module.adoption.capture.source.source)\n  CaptureAccountGuard (hscaffold.module.adoption.capture.account.account)\n  ApplicationShotPlan (hscaffold.module.adoption.capture.plan.plan)\n  ApplicationRequestBuilder (hscaffold.module.adoption.capture.request.request)\n  ApplicationCaptureRunFactory (hscaffold.module.adoption.capture.run.factory.factory)\n  ApplicationCaptureReport (hscaffold.module.adoption.capture.report.report)\n  SEAdoptionCaptureRealAccountError and SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception)\n  SECaptureUnavailableError (hscaffold.module.spec.capture.exception)\n  AdoptStepRegistry (hscaffold.module.adoption.step.registry.registry)",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "Capture errors and the test-account guard",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/module/adoption/capture/__init__.py",
      "src/hscaffold/module/adoption/capture/exception/__init__.py",
      "src/hscaffold/module/adoption/capture/exception/adoption_capture_errors.py",
      "src/hscaffold/module/adoption/capture/account/__init__.py",
      "src/hscaffold/module/adoption/capture/account/account.py"
    ],
    "brief": "Create the package `hscaffold.module.adoption.capture`, its error family, and `CaptureAccountGuard`. The guard refuses to start a capture with any account not declared `kind: test`, and names each one (BR-F10-06, UC-F10-07 error flow 2b). The tests of K03 must pass.\n\nThe error family follows `src/hscaffold/module/adoption/exception/adoption_errors.py`: one family per file, the base first, a docstring and `EXIT_CODE` per class, re-exported in a sorted `__all__`.\n\nThe guard:\n- stores its own logger (`self.logger = logger if logger else getLogger(__name__)`);\n- logs at DEBUG how many accounts it judges;\n- logs at ERROR, just before the raise, the count of refused accounts;\n- never logs or prints a credential key or a secret (REQ-T08-03).\n\nThe message has one sentence per line, the first ending with `# noqa: E501` (the exception-and-log-messages skill). Banners, Google docstrings, `Optional`, `List` and `Tuple` come from `typing`.\n\nSpecifications:\n- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md\n- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n\nInterface (the tests and the code meet on it): - hscaffold.module.adoption.capture.exception re-exports, in a sorted __all__, the classes of hscaffold/module/adoption/capture/exception/adoption_capture_errors.py. Each is built as Exc(cause: str, action: str) and keeps .cause and .action like every SEError:\n  class SEAdoptionCaptureError(SEAdoptionError) (SEAdoptionError of hscaffold.module.adoption.exception): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SEAdoptionCaptureRealAccountError(SEAdoptionCaptureError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE\n  class SEAdoptionCaptureSourceError(SEAdoptionCaptureError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  (ExitCode of hscaffold.core.exception.enums)\n\n- hscaffold.module.adoption.capture.account.account:\n  class CaptureAccountGuard:\n    TEST_KIND: ClassVar[str] = \"test\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def refuse_real(self, accounts: Sequence[Tuple[str, Optional[str]]]) -> None\n      accounts: (name, kind) pairs, where kind is the declared value or None when the account has no kind.\n      Returns None for an empty sequence or when every kind equals TEST_KIND exactly.\n      Raises SEAdoptionCaptureRealAccountError when any kind is not TEST_KIND (None, \"real\", any other). The cause names every such account in input order, one sentence per account, e.g. \"The account clerk-real is not a test account.\" The action asks to declare it kind: test or remove it. The error is logged at ERROR before the raise, naming the count only.",
    "done_when": "`uv run pytest tests/module/adoption/capture/exception tests/module/adoption/capture/account -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/adoption/capture` and `uv run mypy src/hscaffold/module/adoption/capture` pass.",
    "interface": "- hscaffold.module.adoption.capture.exception re-exports, in a sorted __all__, the classes of hscaffold/module/adoption/capture/exception/adoption_capture_errors.py. Each is built as Exc(cause: str, action: str) and keeps .cause and .action like every SEError:\n  class SEAdoptionCaptureError(SEAdoptionError) (SEAdoptionError of hscaffold.module.adoption.exception): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SEAdoptionCaptureRealAccountError(SEAdoptionCaptureError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE\n  class SEAdoptionCaptureSourceError(SEAdoptionCaptureError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  (ExitCode of hscaffold.core.exception.enums)\n\n- hscaffold.module.adoption.capture.account.account:\n  class CaptureAccountGuard:\n    TEST_KIND: ClassVar[str] = \"test\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def refuse_real(self, accounts: Sequence[Tuple[str, Optional[str]]]) -> None\n      accounts: (name, kind) pairs, where kind is the declared value or None when the account has no kind.\n      Returns None for an empty sequence or when every kind equals TEST_KIND exactly.\n      Raises SEAdoptionCaptureRealAccountError when any kind is not TEST_KIND (None, \"real\", any other). The cause names every such account in input order, one sentence per account, e.g. \"The account clerk-real is not a test account.\" The action asks to declare it kind: test or remove it. The error is logged at ERROR before the raise, naming the count only.",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "Browser capture of a running application and its factory",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/module/adoption/capture/browser/__init__.py",
      "src/hscaffold/module/adoption/capture/browser/browser.py",
      "src/hscaffold/module/adoption/capture/browser/factory/__init__.py",
      "src/hscaffold/module/adoption/capture/browser/factory/factory.py"
    ],
    "brief": "Write `ApplicationBrowserCapture`, the capture interface I-T12-01 for the `application` origin, with its factory. The tests of K05 must pass.\n\nSubclass T3.11's `BrowserCapture` (`src/hscaffold/module/spec/capture/browser/browser.py`). Keep its context options (device, mobile emulation, theme, locale, timezone, fixed clock, seeded random, no animation), `initialize` and `close`. Override only:\n- `capabilities`, which gives the `application` origin;\n- the private helpers that decide which requests pass (the base URL's scheme, host and port, plus `LOCAL_SCHEMES`), open an http(s) URL with its response status, and refuse a page with personal data;\n- `capture`, which drops the file-target check and keeps the same `CaptureResult`.\n\nOn refusal:\n- keep the `PrivacyScan` findings in `refusals[request.output]`;\n- write no file;\n- name the address, the kind and the text in the cause, never in a log (BR-F10-06, UC-F10-07 5a).\n\nLog error types only (`type(error).__name__`), at ERROR just before each raise and WARNING for each blocked request. Never log a page's content (REQ-T08-03).\n\nThe factory subclasses `RunnableFactory[ApplicationBrowserCapture]` like `BrowserCaptureFactory`, and passes no logger. Follow the class layout of AGENT.md: banners, sync before async in each section, Google docstrings with `Raises:`, and no `|` unions.\n\nSpecifications:\n- I-T12-01: docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md\n- REQ-T12-02: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md\n- REQ-T12-03: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-03-mobile-screenshots-by-emulation.md\n- REQ-T12-04: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-04-desktop-screenshots.md\n- REQ-T12-05: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md\n- REQ-T12-06: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md\n- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md\n- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md\n\nInterface (the tests and the code meet on it): - hscaffold.module.adoption.capture.browser.browser:\n  class ApplicationBrowserCapture(BrowserCapture) (BrowserCapture of hscaffold.module.spec.capture.browser.browser, itself a Capture and an AsyncRunnable)\n    REFUSED_ACTION: ClassVar[str] = \"Load test data only in the application's test environment, then run the capture again.\"\n    def __init__(self, requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None\n    attributes: base_url: str; refusals: Dict[str, List[PrivacyFinding]] (by request.output, the findings of each refused page; empty at first); plus those of BrowserCapture (requests, limit, outcomes, executable, playwright, browser).\n    def capabilities(self) -> CaptureCapabilities: version_major=Capture.VERSION_MAJOR, version_minor=Capture.VERSION_MINOR, kinds=[DESKTOP, MOBILE, WEB], engines=[BROWSER, ELECTRON, TAURI], origins=[CaptureOrigin.APPLICATION], features=[].\n    async def initialize(self) -> None and async def close(self) -> None: inherited from BrowserCapture. close never raises and is safe after a partial initialize and twice.\n    async def capture(self, request: CaptureRequest) -> CaptureResult:\n      - Raises SECaptureUnsupportedInterfaceError when capabilities().fits(kind, engine, origin) is false (a mock-up origin, a native toolkit).\n      - Raises SECaptureUnavailableError when the browser is not launched.\n      - Opens request.target, an http or https URL, in a new context with BrowserCapture's device, theme, locale, timezone, fixed clock, seeded random and animation-free style. A request whose scheme, host and port equal base_url's, or whose scheme is in LOCAL_SCHEMES, goes through. Any other is aborted and listed in CaptureResult.blocked_requests.\n      - Raises SECaptureTargetUnreachableError when the address does not answer (connection refused, DNS failure).\n      - Raises SECaptureStateNotReachedError when the main response is missing or has a status of 400 or more. The cause names the status and the address.\n      - Raises SECaptureTimeoutError when the page does not settle within request.timeout_s.\n      - Raises SECaptureRefusedError when PrivacyScan().scan(await page.content()) (hscaffold.module.spec.mockup.privacy.privacy) finds anything. No file is left at request.output, refusals[request.output] holds the findings, the cause names the address, the kind and the text of the first finding, and the action is REFUSED_ACTION. The text is never logged.\n      - Otherwise writes the PNG at request.output and returns the CaptureResult as BrowserCapture does (output, width_px, height_px, digest \"sha256:...\", browser, system, duration_ms, blocked_requests, warnings).\n      - The partial file is removed on any failure.\n- hscaffold.module.adoption.capture.browser.factory.factory:\n  class ApplicationBrowserCaptureFactory(RunnableFactory[ApplicationBrowserCapture]) (RunnableFactory of hscaffold.core.runnable.factory.factory)\n    def __init__(self, requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None\n    def create(self) -> ApplicationBrowserCapture (a new, not-initialised capture over those values; passes no logger)\n- Types used: CaptureRequest and CaptureResult (hscaffold.model.module.spec.capture.request.request, .result.result), CaptureCapabilities (hscaffold.model.module.spec.capture.capability.capability), CaptureOrigin (hscaffold.model.module.spec.capture.enums), InterfaceKind and InterfaceEngine (hscaffold.model.core.config.interface.enums), PrivacyFinding (hscaffold.model.module.spec.mockup.privacy.finding.finding), and the errors SECaptureRefusedError, SECaptureStateNotReachedError, SECaptureTargetUnreachableError, SECaptureTimeoutError, SECaptureUnavailableError and SECaptureUnsupportedInterfaceError of hscaffold.module.spec.capture.exception.",
    "done_when": "`uv run pytest tests/module/adoption/capture/browser -n 2` passes. `uv run pytest tests/module/spec/capture -n 2` still passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/adoption/capture/browser` and `uv run mypy src/hscaffold/module/adoption/capture/browser` pass.",
    "interface": "- hscaffold.module.adoption.capture.browser.browser:\n  class ApplicationBrowserCapture(BrowserCapture) (BrowserCapture of hscaffold.module.spec.capture.browser.browser, itself a Capture and an AsyncRunnable)\n    REFUSED_ACTION: ClassVar[str] = \"Load test data only in the application's test environment, then run the capture again.\"\n    def __init__(self, requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None\n    attributes: base_url: str; refusals: Dict[str, List[PrivacyFinding]] (by request.output, the findings of each refused page; empty at first); plus those of BrowserCapture (requests, limit, outcomes, executable, playwright, browser).\n    def capabilities(self) -> CaptureCapabilities: version_major=Capture.VERSION_MAJOR, version_minor=Capture.VERSION_MINOR, kinds=[DESKTOP, MOBILE, WEB], engines=[BROWSER, ELECTRON, TAURI], origins=[CaptureOrigin.APPLICATION], features=[].\n    async def initialize(self) -> None and async def close(self) -> None: inherited from BrowserCapture. close never raises and is safe after a partial initialize and twice.\n    async def capture(self, request: CaptureRequest) -> CaptureResult:\n      - Raises SECaptureUnsupportedInterfaceError when capabilities().fits(kind, engine, origin) is false (a mock-up origin, a native toolkit).\n      - Raises SECaptureUnavailableError when the browser is not launched.\n      - Opens request.target, an http or https URL, in a new context with BrowserCapture's device, theme, locale, timezone, fixed clock, seeded random and animation-free style. A request whose scheme, host and port equal base_url's, or whose scheme is in LOCAL_SCHEMES, goes through. Any other is aborted and listed in CaptureResult.blocked_requests.\n      - Raises SECaptureTargetUnreachableError when the address does not answer (connection refused, DNS failure).\n      - Raises SECaptureStateNotReachedError when the main response is missing or has a status of 400 or more. The cause names the status and the address.\n      - Raises SECaptureTimeoutError when the page does not settle within request.timeout_s.\n      - Raises SECaptureRefusedError when PrivacyScan().scan(await page.content()) (hscaffold.module.spec.mockup.privacy.privacy) finds anything. No file is left at request.output, refusals[request.output] holds the findings, the cause names the address, the kind and the text of the first finding, and the action is REFUSED_ACTION. The text is never logged.\n      - Otherwise writes the PNG at request.output and returns the CaptureResult as BrowserCapture does (output, width_px, height_px, digest \"sha256:...\", browser, system, duration_ms, blocked_requests, warnings).\n      - The partial file is removed on any failure.\n- hscaffold.module.adoption.capture.browser.factory.factory:\n  class ApplicationBrowserCaptureFactory(RunnableFactory[ApplicationBrowserCapture]) (RunnableFactory of hscaffold.core.runnable.factory.factory)\n    def __init__(self, requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, limit: int = 1, logger: Optional[Logger] = None) -> None\n    def create(self) -> ApplicationBrowserCapture (a new, not-initialised capture over those values; passes no logger)\n- Types used: CaptureRequest and CaptureResult (hscaffold.model.module.spec.capture.request.request, .result.result), CaptureCapabilities (hscaffold.model.module.spec.capture.capability.capability), CaptureOrigin (hscaffold.model.module.spec.capture.enums), InterfaceKind and InterfaceEngine (hscaffold.model.core.config.interface.enums), PrivacyFinding (hscaffold.model.module.spec.mockup.privacy.finding.finding), and the errors SECaptureRefusedError, SECaptureStateNotReachedError, SECaptureTargetUnreachableError, SECaptureTimeoutError, SECaptureUnavailableError and SECaptureUnsupportedInterfaceError of hscaffold.module.spec.capture.exception.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "Shot plan and capture request builder",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/adoption/capture/plan/__init__.py",
      "src/hscaffold/module/adoption/capture/plan/plan.py",
      "src/hscaffold/module/adoption/capture/request/__init__.py",
      "src/hscaffold/module/adoption/capture/request/request.py"
    ],
    "brief": "Write `ApplicationShotPlan`, which turns the targets found into one shot per screen, state, device and theme, with a stable path and a sources digest. Write `ApplicationRequestBuilder`, which turns a shot into T3.11's `CaptureRequest` with the `application` origin and a staging output beside the PNG.\n\nModel both on `_request` and `screenshot_targets` of `src/hscaffold/module/spec/screenshot/screenshot.py`. Each class stores its own logger and logs:\n- DEBUG for decisions: filters, skipped targets, a duplicate path;\n- INFO for the count of shots built;\n- ERROR just before raising `SEAdoptionCaptureSourceError`.\n\nThere is no module-level code. Constants are ClassVars listed under `Attributes:`. Match the interface exactly. The tests of `test_plan.py` and `test_request.py` from K04 must pass. `test_report.py` is K14's.\n\nSpecifications:\n- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md\n- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md\n- REQ-T12-02: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-02-web-screenshots-at-each-device-size.md\n- REQ-T12-05: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-05-light-and-dark-themes.md\n- REQ-T12-06: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md\n- I-T12-01: docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md\n\nInterface (the tests and the code meet on it): - hscaffold.module.adoption.capture.plan.plan:\n  class ApplicationShotPlan:\n    OWNER: ClassVar[str] = \"application\"\n    def __init__(self, screen: Optional[str] = None, device: Optional[str] = None, theme: Optional[str] = None, logger: Optional[Logger] = None) -> None (filters: only this screen (compared with ApplicationTarget.screen), device name, theme)\n    def stem(self, name: str) -> str: lowercases the name and turns each run of characters other than a-z and 0-9 into one \"-\", trimmed of \"-\" at both ends. Gives \"screen\" when nothing is left.\n    def sources(self, target: ApplicationTarget, device: DeviceConfig, theme: str, capture: CaptureConfig) -> str: \"sha256:\" + the hex SHA-256 of json.dumps(sort_keys=True) of {route, state, account, interface, device: device.model_dump(mode=\"json\"), theme, locale, timezone, clock}. The same inputs always give the same digest.\n    def shots(self, targets: Sequence[ApplicationTarget], interfaces: Sequence[InterfaceConfig], folder: str, capture: CaptureConfig) -> List[ApplicationShot]: one ApplicationShot per target, per device of the InterfaceConfig whose name equals target.interface (interface.devices order), per theme (interface.themes order). Targets with no such interface are left out, and the filters apply. path = f\"{folder.rstrip('/')}/{OWNER}/\" + (f\"{account}/\" if account else \"\") + f\"{stem(screen)}-{stem(state)}-{device.name}-{theme}.png\". Shots are ordered by target, then device, then theme. A duplicate path keeps the first.\n- hscaffold.module.adoption.capture.request.request:\n  class ApplicationRequestBuilder:\n    def __init__(self, root: Path, base_url: str, logger: Optional[Logger] = None) -> None\n    def target(self, route: str) -> str: base_url.rstrip(\"/\") + route.\n    def request(self, shot: ApplicationShot, interface: InterfaceConfig, capture: CaptureConfig) -> CaptureRequest: interface=interface.name, kind=interface.kind, engine=interface.engine or InterfaceEngine.BROWSER, origin=CaptureOrigin.APPLICATION, target=self.target(shot.route), screen=shot.screen, state=shot.state, device=the DeviceConfig of interface.devices whose name equals shot.device, theme=shot.theme, locale=capture.locale, timezone=capture.timezone, clock=capture.clock, timeout_s=capture.timeout_s, output=str(ScreenshotFile().staging(root / shot.path)). Raises SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception) when no device of the interface has that name.\n- hscaffold.module.adoption.capture.report.report:\n  class ApplicationCaptureReport:\n    ORIGIN: ClassVar[str] = \"application\"\n    LABELS: ClassVar[Dict[ApplicationShotOutcome, str]] = {TAKEN: \"taken\", UNCHANGED: \"unchanged\", FAILED: \"failed\", NOT_REACHED: \"not reached\", REFUSED: \"refused\", NOT_CAPTURED: \"not captured\"}\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def describe(self, result: ApplicationShotResult) -> str: f\"{LABELS[outcome]}: {path} (origin {ORIGIN}, account {account or 'none'})\" + (f\". {cause}\" if cause else \"\").\n    def summary(self, results: Sequence[ApplicationShotResult]) -> str: \"Screenshots of the application: {n} taken, {n} unchanged, {n} failed, {n} not reached, {n} refused, {n} not captured.\"\n    def write_results(self, results: Sequence[ApplicationShotResult]) -> None: writes summary(results), then describe(result) for each result whose outcome is neither TAKEN nor UNCHANGED, in order, through the console.\n- Types used:\n  ApplicationTarget (hscaffold.model.module.adoption.capture.target.target: screen, route, state, account: Optional[str], interface)\n  ApplicationShot (hscaffold.model.module.adoption.capture.shot.shot: path, screen, route, state, account, interface, device, theme, sources)\n  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result: path, screen, route, state, account, device, theme, outcome, cause)\n  ApplicationShotOutcome (hscaffold.model.module.adoption.capture.enums)\n  InterfaceConfig (hscaffold.model.core.config.interface.config)\n  DeviceConfig (hscaffold.model.core.config.interface.device.config)\n  CaptureConfig (hscaffold.model.core.config.interface.capture.config)\n  InterfaceEngine (hscaffold.model.core.config.interface.enums)\n  CaptureOrigin (hscaffold.model.module.spec.capture.enums)\n  CaptureRequest (hscaffold.model.module.spec.capture.request.request)\n  ScreenshotFile (hscaffold.module.spec.screenshot.file.file)\n  TerminalConsole (hscaffold.core.terminal.output.console.console)",
    "done_when": "`uv run pytest tests/module/adoption/capture/plan tests/module/adoption/capture/request -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check` and `uv run mypy` on `src/hscaffold/module/adoption/capture/plan` and `src/hscaffold/module/adoption/capture/request` pass.",
    "interface": "- hscaffold.module.adoption.capture.plan.plan:\n  class ApplicationShotPlan:\n    OWNER: ClassVar[str] = \"application\"\n    def __init__(self, screen: Optional[str] = None, device: Optional[str] = None, theme: Optional[str] = None, logger: Optional[Logger] = None) -> None (filters: only this screen (compared with ApplicationTarget.screen), device name, theme)\n    def stem(self, name: str) -> str: lowercases the name and turns each run of characters other than a-z and 0-9 into one \"-\", trimmed of \"-\" at both ends. Gives \"screen\" when nothing is left.\n    def sources(self, target: ApplicationTarget, device: DeviceConfig, theme: str, capture: CaptureConfig) -> str: \"sha256:\" + the hex SHA-256 of json.dumps(sort_keys=True) of {route, state, account, interface, device: device.model_dump(mode=\"json\"), theme, locale, timezone, clock}. The same inputs always give the same digest.\n    def shots(self, targets: Sequence[ApplicationTarget], interfaces: Sequence[InterfaceConfig], folder: str, capture: CaptureConfig) -> List[ApplicationShot]: one ApplicationShot per target, per device of the InterfaceConfig whose name equals target.interface (interface.devices order), per theme (interface.themes order). Targets with no such interface are left out, and the filters apply. path = f\"{folder.rstrip('/')}/{OWNER}/\" + (f\"{account}/\" if account else \"\") + f\"{stem(screen)}-{stem(state)}-{device.name}-{theme}.png\". Shots are ordered by target, then device, then theme. A duplicate path keeps the first.\n- hscaffold.module.adoption.capture.request.request:\n  class ApplicationRequestBuilder:\n    def __init__(self, root: Path, base_url: str, logger: Optional[Logger] = None) -> None\n    def target(self, route: str) -> str: base_url.rstrip(\"/\") + route.\n    def request(self, shot: ApplicationShot, interface: InterfaceConfig, capture: CaptureConfig) -> CaptureRequest: interface=interface.name, kind=interface.kind, engine=interface.engine or InterfaceEngine.BROWSER, origin=CaptureOrigin.APPLICATION, target=self.target(shot.route), screen=shot.screen, state=shot.state, device=the DeviceConfig of interface.devices whose name equals shot.device, theme=shot.theme, locale=capture.locale, timezone=capture.timezone, clock=capture.clock, timeout_s=capture.timeout_s, output=str(ScreenshotFile().staging(root / shot.path)). Raises SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception) when no device of the interface has that name.\n- hscaffold.module.adoption.capture.report.report:\n  class ApplicationCaptureReport:\n    ORIGIN: ClassVar[str] = \"application\"\n    LABELS: ClassVar[Dict[ApplicationShotOutcome, str]] = {TAKEN: \"taken\", UNCHANGED: \"unchanged\", FAILED: \"failed\", NOT_REACHED: \"not reached\", REFUSED: \"refused\", NOT_CAPTURED: \"not captured\"}\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def describe(self, result: ApplicationShotResult) -> str: f\"{LABELS[outcome]}: {path} (origin {ORIGIN}, account {account or 'none'})\" + (f\". {cause}\" if cause else \"\").\n    def summary(self, results: Sequence[ApplicationShotResult]) -> str: \"Screenshots of the application: {n} taken, {n} unchanged, {n} failed, {n} not reached, {n} refused, {n} not captured.\"\n    def write_results(self, results: Sequence[ApplicationShotResult]) -> None: writes summary(results), then describe(result) for each result whose outcome is neither TAKEN nor UNCHANGED, in order, through the console.\n- Types used:\n  ApplicationTarget (hscaffold.model.module.adoption.capture.target.target: screen, route, state, account: Optional[str], interface)\n  ApplicationShot (hscaffold.model.module.adoption.capture.shot.shot: path, screen, route, state, account, interface, device, theme, sources)\n  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result: path, screen, route, state, account, device, theme, outcome, cause)\n  ApplicationShotOutcome (hscaffold.model.module.adoption.capture.enums)\n  InterfaceConfig (hscaffold.model.core.config.interface.config)\n  DeviceConfig (hscaffold.model.core.config.interface.device.config)\n  CaptureConfig (hscaffold.model.core.config.interface.capture.config)\n  InterfaceEngine (hscaffold.model.core.config.interface.enums)\n  CaptureOrigin (hscaffold.model.module.spec.capture.enums)\n  CaptureRequest (hscaffold.model.module.spec.capture.request.request)\n  ScreenshotFile (hscaffold.module.spec.screenshot.file.file)\n  TerminalConsole (hscaffold.core.terminal.output.console.console)",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "Terminal report of the application screenshots",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/adoption/capture/report/__init__.py",
      "src/hscaffold/module/adoption/capture/report/report.py"
    ],
    "brief": "Write `ApplicationCaptureReport`, which prints S-F10-01 for the application screenshots: the counts of shots taken, unchanged, failed, not reached, refused and not captured, then one line per shot that was not taken or unchanged, with its path, the origin `application`, its account and its cause.\n\nUse `TerminalConsole` the way `src/hscaffold/module/spec/screenshot/report/report.py` does. The class:\n- stores its own logger;\n- logs at INFO how many lines it wrote;\n- never logs a cause, which may quote a page's text;\n- never writes a credential (REQ-T08-03).\n\nMatch the interface exactly. The tests in `tests/module/adoption/capture/report/test_report.py` from K04 must pass. The plan and request tests are K13's.\n\nSpecifications:\n- S-F10-01: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md\n- UC-F10-07 (step 7): docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md\n- REQ-T12-07 (criterion 6, not reached): docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md\n- I-T12-01: docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md\n\nInterface (the tests and the code meet on it): - hscaffold.module.adoption.capture.plan.plan:\n  class ApplicationShotPlan:\n    OWNER: ClassVar[str] = \"application\"\n    def __init__(self, screen: Optional[str] = None, device: Optional[str] = None, theme: Optional[str] = None, logger: Optional[Logger] = None) -> None (filters: only this screen (compared with ApplicationTarget.screen), device name, theme)\n    def stem(self, name: str) -> str: lowercases the name and turns each run of characters other than a-z and 0-9 into one \"-\", trimmed of \"-\" at both ends. Gives \"screen\" when nothing is left.\n    def sources(self, target: ApplicationTarget, device: DeviceConfig, theme: str, capture: CaptureConfig) -> str: \"sha256:\" + the hex SHA-256 of json.dumps(sort_keys=True) of {route, state, account, interface, device: device.model_dump(mode=\"json\"), theme, locale, timezone, clock}. The same inputs always give the same digest.\n    def shots(self, targets: Sequence[ApplicationTarget], interfaces: Sequence[InterfaceConfig], folder: str, capture: CaptureConfig) -> List[ApplicationShot]: one ApplicationShot per target, per device of the InterfaceConfig whose name equals target.interface (interface.devices order), per theme (interface.themes order). Targets with no such interface are left out, and the filters apply. path = f\"{folder.rstrip('/')}/{OWNER}/\" + (f\"{account}/\" if account else \"\") + f\"{stem(screen)}-{stem(state)}-{device.name}-{theme}.png\". Shots are ordered by target, then device, then theme. A duplicate path keeps the first.\n- hscaffold.module.adoption.capture.request.request:\n  class ApplicationRequestBuilder:\n    def __init__(self, root: Path, base_url: str, logger: Optional[Logger] = None) -> None\n    def target(self, route: str) -> str: base_url.rstrip(\"/\") + route.\n    def request(self, shot: ApplicationShot, interface: InterfaceConfig, capture: CaptureConfig) -> CaptureRequest: interface=interface.name, kind=interface.kind, engine=interface.engine or InterfaceEngine.BROWSER, origin=CaptureOrigin.APPLICATION, target=self.target(shot.route), screen=shot.screen, state=shot.state, device=the DeviceConfig of interface.devices whose name equals shot.device, theme=shot.theme, locale=capture.locale, timezone=capture.timezone, clock=capture.clock, timeout_s=capture.timeout_s, output=str(ScreenshotFile().staging(root / shot.path)). Raises SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception) when no device of the interface has that name.\n- hscaffold.module.adoption.capture.report.report:\n  class ApplicationCaptureReport:\n    ORIGIN: ClassVar[str] = \"application\"\n    LABELS: ClassVar[Dict[ApplicationShotOutcome, str]] = {TAKEN: \"taken\", UNCHANGED: \"unchanged\", FAILED: \"failed\", NOT_REACHED: \"not reached\", REFUSED: \"refused\", NOT_CAPTURED: \"not captured\"}\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def describe(self, result: ApplicationShotResult) -> str: f\"{LABELS[outcome]}: {path} (origin {ORIGIN}, account {account or 'none'})\" + (f\". {cause}\" if cause else \"\").\n    def summary(self, results: Sequence[ApplicationShotResult]) -> str: \"Screenshots of the application: {n} taken, {n} unchanged, {n} failed, {n} not reached, {n} refused, {n} not captured.\"\n    def write_results(self, results: Sequence[ApplicationShotResult]) -> None: writes summary(results), then describe(result) for each result whose outcome is neither TAKEN nor UNCHANGED, in order, through the console.\n- Types used:\n  ApplicationTarget (hscaffold.model.module.adoption.capture.target.target: screen, route, state, account: Optional[str], interface)\n  ApplicationShot (hscaffold.model.module.adoption.capture.shot.shot: path, screen, route, state, account, interface, device, theme, sources)\n  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result: path, screen, route, state, account, device, theme, outcome, cause)\n  ApplicationShotOutcome (hscaffold.model.module.adoption.capture.enums)\n  InterfaceConfig (hscaffold.model.core.config.interface.config)\n  DeviceConfig (hscaffold.model.core.config.interface.device.config)\n  CaptureConfig (hscaffold.model.core.config.interface.capture.config)\n  InterfaceEngine (hscaffold.model.core.config.interface.enums)\n  CaptureOrigin (hscaffold.model.module.spec.capture.enums)\n  CaptureRequest (hscaffold.model.module.spec.capture.request.request)\n  ScreenshotFile (hscaffold.module.spec.screenshot.file.file)\n  TerminalConsole (hscaffold.core.terminal.output.console.console)",
    "done_when": "`uv run pytest tests/module/adoption/capture/report -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/adoption/capture/report` and `uv run mypy src/hscaffold/module/adoption/capture/report` pass.",
    "interface": "- hscaffold.module.adoption.capture.plan.plan:\n  class ApplicationShotPlan:\n    OWNER: ClassVar[str] = \"application\"\n    def __init__(self, screen: Optional[str] = None, device: Optional[str] = None, theme: Optional[str] = None, logger: Optional[Logger] = None) -> None (filters: only this screen (compared with ApplicationTarget.screen), device name, theme)\n    def stem(self, name: str) -> str: lowercases the name and turns each run of characters other than a-z and 0-9 into one \"-\", trimmed of \"-\" at both ends. Gives \"screen\" when nothing is left.\n    def sources(self, target: ApplicationTarget, device: DeviceConfig, theme: str, capture: CaptureConfig) -> str: \"sha256:\" + the hex SHA-256 of json.dumps(sort_keys=True) of {route, state, account, interface, device: device.model_dump(mode=\"json\"), theme, locale, timezone, clock}. The same inputs always give the same digest.\n    def shots(self, targets: Sequence[ApplicationTarget], interfaces: Sequence[InterfaceConfig], folder: str, capture: CaptureConfig) -> List[ApplicationShot]: one ApplicationShot per target, per device of the InterfaceConfig whose name equals target.interface (interface.devices order), per theme (interface.themes order). Targets with no such interface are left out, and the filters apply. path = f\"{folder.rstrip('/')}/{OWNER}/\" + (f\"{account}/\" if account else \"\") + f\"{stem(screen)}-{stem(state)}-{device.name}-{theme}.png\". Shots are ordered by target, then device, then theme. A duplicate path keeps the first.\n- hscaffold.module.adoption.capture.request.request:\n  class ApplicationRequestBuilder:\n    def __init__(self, root: Path, base_url: str, logger: Optional[Logger] = None) -> None\n    def target(self, route: str) -> str: base_url.rstrip(\"/\") + route.\n    def request(self, shot: ApplicationShot, interface: InterfaceConfig, capture: CaptureConfig) -> CaptureRequest: interface=interface.name, kind=interface.kind, engine=interface.engine or InterfaceEngine.BROWSER, origin=CaptureOrigin.APPLICATION, target=self.target(shot.route), screen=shot.screen, state=shot.state, device=the DeviceConfig of interface.devices whose name equals shot.device, theme=shot.theme, locale=capture.locale, timezone=capture.timezone, clock=capture.clock, timeout_s=capture.timeout_s, output=str(ScreenshotFile().staging(root / shot.path)). Raises SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception) when no device of the interface has that name.\n- hscaffold.module.adoption.capture.report.report:\n  class ApplicationCaptureReport:\n    ORIGIN: ClassVar[str] = \"application\"\n    LABELS: ClassVar[Dict[ApplicationShotOutcome, str]] = {TAKEN: \"taken\", UNCHANGED: \"unchanged\", FAILED: \"failed\", NOT_REACHED: \"not reached\", REFUSED: \"refused\", NOT_CAPTURED: \"not captured\"}\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def describe(self, result: ApplicationShotResult) -> str: f\"{LABELS[outcome]}: {path} (origin {ORIGIN}, account {account or 'none'})\" + (f\". {cause}\" if cause else \"\").\n    def summary(self, results: Sequence[ApplicationShotResult]) -> str: \"Screenshots of the application: {n} taken, {n} unchanged, {n} failed, {n} not reached, {n} refused, {n} not captured.\"\n    def write_results(self, results: Sequence[ApplicationShotResult]) -> None: writes summary(results), then describe(result) for each result whose outcome is neither TAKEN nor UNCHANGED, in order, through the console.\n- Types used:\n  ApplicationTarget (hscaffold.model.module.adoption.capture.target.target: screen, route, state, account: Optional[str], interface)\n  ApplicationShot (hscaffold.model.module.adoption.capture.shot.shot: path, screen, route, state, account, interface, device, theme, sources)\n  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result: path, screen, route, state, account, device, theme, outcome, cause)\n  ApplicationShotOutcome (hscaffold.model.module.adoption.capture.enums)\n  InterfaceConfig (hscaffold.model.core.config.interface.config)\n  DeviceConfig (hscaffold.model.core.config.interface.device.config)\n  CaptureConfig (hscaffold.model.core.config.interface.capture.config)\n  InterfaceEngine (hscaffold.model.core.config.interface.enums)\n  CaptureOrigin (hscaffold.model.module.spec.capture.enums)\n  CaptureRequest (hscaffold.model.module.spec.capture.request.request)\n  ScreenshotFile (hscaffold.module.spec.screenshot.file.file)\n  TerminalConsole (hscaffold.core.terminal.output.console.console)",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "Capture run and its factory",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K09",
      "K10",
      "K12",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/adoption/capture/run/__init__.py",
      "src/hscaffold/module/adoption/capture/run/run.py",
      "src/hscaffold/module/adoption/capture/run/factory/__init__.py",
      "src/hscaffold/module/adoption/capture/run/factory/factory.py"
    ],
    "brief": "Write `ApplicationCaptureRun`, the `AsyncRunnable` that captures the shots one after the other, and its factory. The tests of K06 must pass.\n\nThe run:\n- publishes each PNG from its staging file, so an unchanged page leaves the file untouched (REQ-T12-06, BR-F10-04);\n- turns each capture error into an `ApplicationShotResult`;\n- stops at the first refused page (BR-F10-06, REQ-T12-07 criterion 5);\n- writes the manifest rows with `origin: application`, the account and the route (E-F10-04);\n- always closes the capture and removes its staging files (NFR-REL-08).\n\nReuse T3.11's `ScreenshotFile` and `ScreenshotManifestFile` (`src/hscaffold/module/spec/screenshot/`) as `SpecScreenshots._settle` does. Branch on the error types with `match`/`case`.\n\nFollow the lifecycle of AGENT.md: `initialize`, `run` and `close` take no arguments, results are read from attributes, and the capture is built only through a factory. Logging:\n- the class stores its own logger;\n- INFO for the counts by outcome;\n- WARNING for each shot not taken, with the error type only;\n- ERROR before a re-raise;\n- never a cause or a page's text, which may quote personal data (REQ-T08-03).\n\nThe factory subclasses `RunnableFactory[ApplicationCaptureRun]` and passes no logger.\n\nSpecifications:\n- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md\n- REQ-T12-06: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-06-stable-screenshots.md\n- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md\n- BR-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md\n- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md\n- I-T12-01: docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n\nInterface (the tests and the code meet on it): - hscaffold.module.adoption.capture.run.run:\n  class ApplicationCaptureRun(AsyncRunnable) (AsyncRunnable of hscaffold.core.runnable.asynchronous)\n    STOPPED_CAUSE: ClassVar[str] = \"Not captured: the run stopped at a page with real-looking personal data.\"\n    def __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, factory: Optional[RunnableFactory[Capture]] = None, logger: Optional[Logger] = None) -> None\n      root: the project folder. folder: the screenshots folder, relative to root. shots and requests: in the same order, one request per shot, with request.output the staging file ScreenshotFile().staging(root / shot.path). factory: builds the capture; ApplicationBrowserCaptureFactory(requests, base_url, executable) of hscaffold.module.adoption.capture.browser.factory.factory when None.\n    attributes: root, folder, shots: List[ApplicationShot], requests: List[CaptureRequest], base_url, results: List[ApplicationShotResult] (one per shot, in order, filled by run), exit_code: ExitCode (ExitCode.SUCCESS until run sets it), capture: Optional[Capture] (None until initialize).\n    async def initialize(self) -> None: builds the capture through the factory and awaits its initialize(). SECaptureUnavailableError propagates.\n    async def run(self) -> None: captures the requests one after the other with await self.capture.capture(request):\n      - CaptureResult: ScreenshotFile().publish(staging, root / shot.path) gives TAKEN when written and UNCHANGED when the bytes were the same. Either way a ScreenshotEntry is kept with path, screen, state, persona=None, device, theme, sources=shot.sources, width_px, height_px, digest, browser and system from the result, origin=CaptureOrigin.APPLICATION, account=shot.account and route=shot.route. An SESpecScreenshotUnwritable gives FAILED with its cause.\n      - SECaptureRefusedError: the staging file is discarded. REFUSED with cause = error.cause + f\" Account: {shot.account or 'none'}.\" Every later shot is NOT_CAPTURED with STOPPED_CAUSE and is not captured. exit_code is ExitCode.FAILURE.\n      - SECaptureStateNotReachedError or SECaptureTargetUnreachableError: NOT_REACHED with error.cause. The run goes on.\n      - SECaptureUnsupportedInterfaceError: NOT_CAPTURED with error.cause. The run goes on.\n      - SECaptureTimeoutError or any other SECaptureError: FAILED with error.cause. The run goes on and exit_code is ExitCode.FAILURE.\n      - SECaptureUnavailableError: propagates.\n      Then, when at least one entry was kept: manifest = ScreenshotManifestFile().path(root / folder); ScreenshotManifestFile().write(manifest, read(manifest).with_entries(kept)). A write that changes nothing leaves the file untouched.\n    async def close(self) -> None: awaits capture.close() when a capture exists, never raises, and is safe after a failed initialize and twice. It removes every staging file of the requests still on disk.\n    Only error types and counts are logged, never a page's text or a credential.\n- hscaffold.module.adoption.capture.run.factory.factory:\n  class ApplicationCaptureRunFactory(RunnableFactory[ApplicationCaptureRun]) (RunnableFactory of hscaffold.core.runnable.factory.factory)\n    def __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, factory: Optional[RunnableFactory[Capture]] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> ApplicationCaptureRun (a new run over those values; passes no logger)\n- Types used:\n  ApplicationShot (hscaffold.model.module.adoption.capture.shot.shot: path, screen, route, state, account, interface, device, theme, sources)\n  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result: path, screen, route, state, account, device, theme, outcome, cause)\n  ApplicationShotOutcome (hscaffold.model.module.adoption.capture.enums: FAILED, NOT_CAPTURED, NOT_REACHED, REFUSED, TAKEN, UNCHANGED)\n  Capture (hscaffold.module.spec.capture.capture)\n  CaptureRequest and CaptureResult (hscaffold.model.module.spec.capture.request.request, .result.result)\n  ScreenshotEntry with origin, account and route (hscaffold.model.module.spec.screenshot.manifest.entry.entry)\n  ScreenshotFile (hscaffold.module.spec.screenshot.file.file: staging, publish, discard)\n  ScreenshotManifestFile (hscaffold.module.spec.screenshot.manifest.manifest: path, read, write)\n  SESpecScreenshotUnwritable (hscaffold.module.spec.screenshot.exception)\n  the SECapture* errors (hscaffold.module.spec.capture.exception)\n  ExitCode (hscaffold.core.exception.enums)",
    "done_when": "`uv run pytest tests/module/adoption/capture/run -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/adoption/capture/run` and `uv run mypy src/hscaffold/module/adoption/capture/run` pass.",
    "interface": "- hscaffold.module.adoption.capture.run.run:\n  class ApplicationCaptureRun(AsyncRunnable) (AsyncRunnable of hscaffold.core.runnable.asynchronous)\n    STOPPED_CAUSE: ClassVar[str] = \"Not captured: the run stopped at a page with real-looking personal data.\"\n    def __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, factory: Optional[RunnableFactory[Capture]] = None, logger: Optional[Logger] = None) -> None\n      root: the project folder. folder: the screenshots folder, relative to root. shots and requests: in the same order, one request per shot, with request.output the staging file ScreenshotFile().staging(root / shot.path). factory: builds the capture; ApplicationBrowserCaptureFactory(requests, base_url, executable) of hscaffold.module.adoption.capture.browser.factory.factory when None.\n    attributes: root, folder, shots: List[ApplicationShot], requests: List[CaptureRequest], base_url, results: List[ApplicationShotResult] (one per shot, in order, filled by run), exit_code: ExitCode (ExitCode.SUCCESS until run sets it), capture: Optional[Capture] (None until initialize).\n    async def initialize(self) -> None: builds the capture through the factory and awaits its initialize(). SECaptureUnavailableError propagates.\n    async def run(self) -> None: captures the requests one after the other with await self.capture.capture(request):\n      - CaptureResult: ScreenshotFile().publish(staging, root / shot.path) gives TAKEN when written and UNCHANGED when the bytes were the same. Either way a ScreenshotEntry is kept with path, screen, state, persona=None, device, theme, sources=shot.sources, width_px, height_px, digest, browser and system from the result, origin=CaptureOrigin.APPLICATION, account=shot.account and route=shot.route. An SESpecScreenshotUnwritable gives FAILED with its cause.\n      - SECaptureRefusedError: the staging file is discarded. REFUSED with cause = error.cause + f\" Account: {shot.account or 'none'}.\" Every later shot is NOT_CAPTURED with STOPPED_CAUSE and is not captured. exit_code is ExitCode.FAILURE.\n      - SECaptureStateNotReachedError or SECaptureTargetUnreachableError: NOT_REACHED with error.cause. The run goes on.\n      - SECaptureUnsupportedInterfaceError: NOT_CAPTURED with error.cause. The run goes on.\n      - SECaptureTimeoutError or any other SECaptureError: FAILED with error.cause. The run goes on and exit_code is ExitCode.FAILURE.\n      - SECaptureUnavailableError: propagates.\n      Then, when at least one entry was kept: manifest = ScreenshotManifestFile().path(root / folder); ScreenshotManifestFile().write(manifest, read(manifest).with_entries(kept)). A write that changes nothing leaves the file untouched.\n    async def close(self) -> None: awaits capture.close() when a capture exists, never raises, and is safe after a failed initialize and twice. It removes every staging file of the requests still on disk.\n    Only error types and counts are logged, never a page's text or a credential.\n- hscaffold.module.adoption.capture.run.factory.factory:\n  class ApplicationCaptureRunFactory(RunnableFactory[ApplicationCaptureRun]) (RunnableFactory of hscaffold.core.runnable.factory.factory)\n    def __init__(self, root: Path, folder: str, shots: Sequence[ApplicationShot], requests: Sequence[CaptureRequest], base_url: str, executable: Optional[str] = None, factory: Optional[RunnableFactory[Capture]] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> ApplicationCaptureRun (a new run over those values; passes no logger)\n- Types used:\n  ApplicationShot (hscaffold.model.module.adoption.capture.shot.shot: path, screen, route, state, account, interface, device, theme, sources)\n  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result: path, screen, route, state, account, device, theme, outcome, cause)\n  ApplicationShotOutcome (hscaffold.model.module.adoption.capture.enums: FAILED, NOT_CAPTURED, NOT_REACHED, REFUSED, TAKEN, UNCHANGED)\n  Capture (hscaffold.module.spec.capture.capture)\n  CaptureRequest and CaptureResult (hscaffold.model.module.spec.capture.request.request, .result.result)\n  ScreenshotEntry with origin, account and route (hscaffold.model.module.spec.screenshot.manifest.entry.entry)\n  ScreenshotFile (hscaffold.module.spec.screenshot.file.file: staging, publish, discard)\n  ScreenshotManifestFile (hscaffold.module.spec.screenshot.manifest.manifest: path, read, write)\n  SESpecScreenshotUnwritable (hscaffold.module.spec.screenshot.exception)\n  the SECapture* errors (hscaffold.module.spec.capture.exception)\n  ExitCode (hscaffold.core.exception.enums)",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "Capture source read from T7.08's configuration and inventory",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K09",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/adoption/capture/source/__init__.py",
      "src/hscaffold/module/adoption/capture/source/source.py"
    ],
    "brief": "Write `CaptureSource`, the one class of the capture that reads what T7.08 delivers: the declared graphical interfaces, the capture settings, the screenshots folder, the test accounts and the base URL from the `gui` section, and the screens and states from T7.08's screen inventory. The tests of K07 must pass.\n\n**T7.08 was not committed when this plan was written.** Read its merged code on `origin/develop` before writing:\n- the adopt configuration models in `src/hscaffold/model/core/config/interface/adopt/`;\n- the `gui` model it changed, `src/hscaffold/model/core/config/interface/gui/config.py`;\n- its inventory models and file class, `src/hscaffold/model/module/adoption/screen/` and `src/hscaffold/module/adoption/screen/inventory/inventory.py`;\n- how its screen step reads `harness.yaml`.\n\nReuse those classes. Duplicate none of them and change none of T7.08's files. If T7.08 is still not merged, report `blocked_by` T7.08 (TKT-19).\n\nRead `folder()` by the same rule as `SpecScreenshots.screenshots_folder` (`src/hscaffold/module/spec/screenshot/screenshot.py`). `accounts()` must keep an account with no kind, or `kind: real`, so that the guard can name it (BR-F10-06). If T7.08's model already refuses such an account while loading, map that error to the account's name and kind, and record how in a `Notes:` bullet.\n\nNever read or return a credential's value (REQ-T08-03). Logging:\n- DEBUG for what was read;\n- INFO for the counts;\n- ERROR with `type(error).__name__` only, just before raising `SEAdoptionCaptureSourceError` from the cause.\n\nSpecifications:\n- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md\n- FL-F10-02: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md\n- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md\n- BR-F10-01: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md\n- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n- E-F10-01: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n\nInterface (the tests and the code meet on it): - hscaffold.module.adoption.capture.source.source:\n  class CaptureSource:\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None (root: the absolute folder of the adopted project, AdoptState.root)\n    def interfaces(self) -> List[InterfaceConfig]: the gui.interfaces of the project's harness.yaml, read with the same file class and models T7.08's screen step uses. Gives [] when there is no harness.yaml or GuiConfig.is_declared is false.\n    def settings(self) -> CaptureConfig: gui.capture, or CaptureConfig() with its defaults when absent.\n    def folder(self) -> str: the screenshots folder relative to root, by the same rule as SpecScreenshots.screenshots_folder of hscaffold.module.spec.screenshot.screenshot (gui.screenshots folder, else T3.11's default).\n    def accounts(self) -> List[Tuple[str, Optional[str]]]: (name, kind) of each account of gui.adopt.accounts, in order. kind is the declared value as a string, or None when the account declares none. Never a credential key's value.\n    def base_url(self) -> str: gui.adopt.base-url.\n    def targets(self) -> List[ApplicationTarget]: one per screen and state of T7.08's screen inventory, in inventory order. route is the screen's route, account is the account the inventory names for it or None, and interface is the interface the inventory names or else the first declared interface. Gives [] when there is no inventory.\n    Raises SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception) when harness.yaml or the inventory exists but cannot be read or validated. The error is logged at ERROR with type(error).__name__ only.\n- Types used: ApplicationTarget (hscaffold.model.module.adoption.capture.target.target: screen, route, state, account: Optional[str], interface), InterfaceConfig (hscaffold.model.core.config.interface.config), CaptureConfig (hscaffold.model.core.config.interface.capture.config), and T7.08's adopt configuration and screen inventory models, by their merged names.",
    "done_when": "`uv run pytest tests/module/adoption/capture/source -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/adoption/capture/source` and `uv run mypy src/hscaffold/module/adoption/capture/source` pass.",
    "interface": "- hscaffold.module.adoption.capture.source.source:\n  class CaptureSource:\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None (root: the absolute folder of the adopted project, AdoptState.root)\n    def interfaces(self) -> List[InterfaceConfig]: the gui.interfaces of the project's harness.yaml, read with the same file class and models T7.08's screen step uses. Gives [] when there is no harness.yaml or GuiConfig.is_declared is false.\n    def settings(self) -> CaptureConfig: gui.capture, or CaptureConfig() with its defaults when absent.\n    def folder(self) -> str: the screenshots folder relative to root, by the same rule as SpecScreenshots.screenshots_folder of hscaffold.module.spec.screenshot.screenshot (gui.screenshots folder, else T3.11's default).\n    def accounts(self) -> List[Tuple[str, Optional[str]]]: (name, kind) of each account of gui.adopt.accounts, in order. kind is the declared value as a string, or None when the account declares none. Never a credential key's value.\n    def base_url(self) -> str: gui.adopt.base-url.\n    def targets(self) -> List[ApplicationTarget]: one per screen and state of T7.08's screen inventory, in inventory order. route is the screen's route, account is the account the inventory names for it or None, and interface is the interface the inventory names or else the first declared interface. Gives [] when there is no inventory.\n    Raises SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception) when harness.yaml or the inventory exists but cannot be read or validated. The error is logged at ERROR with type(error).__name__ only.\n- Types used: ApplicationTarget (hscaffold.model.module.adoption.capture.target.target: screen, route, state, account: Optional[str], interface), InterfaceConfig (hscaffold.model.core.config.interface.config), CaptureConfig (hscaffold.model.core.config.interface.capture.config), and T7.08's adopt configuration and screen inventory models, by their merged names.",
    "wave": 3
  },
  {
    "id": "K18",
    "title": "The capture step of adopt",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K11",
      "K12",
      "K13",
      "K14",
      "K16",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/adoption/capture/step/__init__.py",
      "src/hscaffold/module/adoption/capture/step/step.py"
    ],
    "brief": "Write `AdoptCaptureStep`, the step of `adopt` for the stage `CAPTURE`, which the registry finds at `hscaffold.module.adoption.capture.step.step`. The tests of K08 must pass.\n\nIt ties the capture together in the order of the interface:\n1. the source, then nothing at all without a graphical interface or an inventory (BR-F10-01);\n2. the account guard before anything starts (BR-F10-06);\n3. the shot plan and requests;\n4. T7.08's application started through its factory and closed in a `finally`, even on cancellation (TICKET criterion 6);\n5. the capture run through its factory;\n6. the report and the exit code.\n\n**T7.08 was not committed when this plan was written.** Read its merged application runnable and factory (`src/hscaffold/module/adoption/screen/application/`), its sign-in and its errors on `origin/develop`, and use them as its own screen step does. Start nothing of your own and change none of T7.08's files. If T7.08 is still not merged, report `blocked_by` T7.08 (TKT-19).\n\nModel the step on `src/hscaffold/module/adoption/linter/step/step.py`:\n- `STAGE` and `Attributes:`;\n- a `Notes:` bullet with the order above;\n- logging at DEBUG for decisions, INFO for what was done and ERROR before a re-raise;\n- never a credential, a token or a page's text (REQ-T08-03).\n\nBranch on outcomes with `match`/`case`. Nothing is written in the application's folder: the PNG files go to the screenshots folder of `CaptureSource.folder()`.\n\nSpecifications:\n- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md\n- FL-F10-02: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md\n- BR-F10-01: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md\n- BR-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md\n- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- I-T12-01: docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md\n- D28: docs/specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md\n- Repository layout: docs/specs/03-technical/repository-layout.md\n\nInterface (the tests and the code meet on it): - hscaffold.model.module.adoption.step.enums.AdoptStage (StrEnum, @unique) gains CAPTURE = \"capture\", placed directly after the member T7.08 adds for its screen step (the stage whose module is hscaffold.module.adoption.screen.step.step). Its docstring's Attributes gains \"CAPTURE: Take the screenshots of the running application.\" Every other member, its value and its order are unchanged.\n- hscaffold.module.adoption.capture.step.step:\n  class AdoptCaptureStep(AdoptStep) (AdoptStep of hscaffold.module.adoption.step.step)\n    STAGE: ClassVar[AdoptStage] = AdoptStage.CAPTURE\n    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    attributes: results: List[ApplicationShotResult] (empty until perform ends), exit_code: ExitCode (inherited, ExitCode.SUCCESS by default)\n    async def perform(self) -> None, in this order:\n      1. source = CaptureSource(state.root). When source.interfaces() or source.targets() is empty: no application, no browser, no file, nothing printed, exit_code SUCCESS.\n      2. CaptureAccountGuard().refuse_real(source.accounts()). On SEAdoptionCaptureRealAccountError: print its cause and action through the console, exit_code = ExitCode.USAGE, return before anything is started.\n      3. shots = ApplicationShotPlan().shots(targets, interfaces, source.folder(), source.settings()). requests = [ApplicationRequestBuilder(state.root, source.base_url()).request(shot, its interface, source.settings())].\n      4. Start the application with T7.08's application runnable, built through its factory (hscaffold.module.adoption.screen.application), signing in the way T7.08 does. If it fails to start, print T7.08's error cause and action and set exit_code to its EXIT_CODE.\n      5. run = ApplicationCaptureRunFactory(state.root, source.folder(), shots, requests, source.base_url()).create(); await run.execute(). On SECaptureUnavailableError: print cause and action, exit_code = ExitCode.USAGE.\n      6. In a finally block, the application is always closed, with its child processes, on success, failure, KeyboardInterrupt or asyncio.CancelledError (re-raised after the close).\n      7. results = run.results; ApplicationCaptureReport(console).write_results(results); exit_code = run.exit_code (FAILURE when a page was refused or a shot failed).\n      SEAdoptionCaptureSourceError: print cause and action, exit_code = ExitCode.FAILURE.\n      No credential, page text or token is logged.\n- Types used:\n  AdoptState (hscaffold.model.module.adoption.state.state)\n  TerminalConsole (hscaffold.core.terminal.output.console.console)\n  Registry (hscaffold.extension.registry.registry)\n  ExitCode (hscaffold.core.exception.enums)\n  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result)\n  CaptureSource (hscaffold.module.adoption.capture.source.source)\n  CaptureAccountGuard (hscaffold.module.adoption.capture.account.account)\n  ApplicationShotPlan (hscaffold.module.adoption.capture.plan.plan)\n  ApplicationRequestBuilder (hscaffold.module.adoption.capture.request.request)\n  ApplicationCaptureRunFactory (hscaffold.module.adoption.capture.run.factory.factory)\n  ApplicationCaptureReport (hscaffold.module.adoption.capture.report.report)\n  SEAdoptionCaptureRealAccountError and SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception)\n  SECaptureUnavailableError (hscaffold.module.spec.capture.exception)\n  AdoptStepRegistry (hscaffold.module.adoption.step.registry.registry)",
    "done_when": "`uv run pytest tests/module/adoption/capture tests/model/module/adoption -n 2` passes. `uv run pytest tests/module/adoption/flow tests/module/adoption/step -n 2` still passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/adoption/capture` and `uv run mypy src/hscaffold/module/adoption/capture` pass.",
    "interface": "- hscaffold.model.module.adoption.step.enums.AdoptStage (StrEnum, @unique) gains CAPTURE = \"capture\", placed directly after the member T7.08 adds for its screen step (the stage whose module is hscaffold.module.adoption.screen.step.step). Its docstring's Attributes gains \"CAPTURE: Take the screenshots of the running application.\" Every other member, its value and its order are unchanged.\n- hscaffold.module.adoption.capture.step.step:\n  class AdoptCaptureStep(AdoptStep) (AdoptStep of hscaffold.module.adoption.step.step)\n    STAGE: ClassVar[AdoptStage] = AdoptStage.CAPTURE\n    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    attributes: results: List[ApplicationShotResult] (empty until perform ends), exit_code: ExitCode (inherited, ExitCode.SUCCESS by default)\n    async def perform(self) -> None, in this order:\n      1. source = CaptureSource(state.root). When source.interfaces() or source.targets() is empty: no application, no browser, no file, nothing printed, exit_code SUCCESS.\n      2. CaptureAccountGuard().refuse_real(source.accounts()). On SEAdoptionCaptureRealAccountError: print its cause and action through the console, exit_code = ExitCode.USAGE, return before anything is started.\n      3. shots = ApplicationShotPlan().shots(targets, interfaces, source.folder(), source.settings()). requests = [ApplicationRequestBuilder(state.root, source.base_url()).request(shot, its interface, source.settings())].\n      4. Start the application with T7.08's application runnable, built through its factory (hscaffold.module.adoption.screen.application), signing in the way T7.08 does. If it fails to start, print T7.08's error cause and action and set exit_code to its EXIT_CODE.\n      5. run = ApplicationCaptureRunFactory(state.root, source.folder(), shots, requests, source.base_url()).create(); await run.execute(). On SECaptureUnavailableError: print cause and action, exit_code = ExitCode.USAGE.\n      6. In a finally block, the application is always closed, with its child processes, on success, failure, KeyboardInterrupt or asyncio.CancelledError (re-raised after the close).\n      7. results = run.results; ApplicationCaptureReport(console).write_results(results); exit_code = run.exit_code (FAILURE when a page was refused or a shot failed).\n      SEAdoptionCaptureSourceError: print cause and action, exit_code = ExitCode.FAILURE.\n      No credential, page text or token is logged.\n- Types used:\n  AdoptState (hscaffold.model.module.adoption.state.state)\n  TerminalConsole (hscaffold.core.terminal.output.console.console)\n  Registry (hscaffold.extension.registry.registry)\n  ExitCode (hscaffold.core.exception.enums)\n  ApplicationShotResult (hscaffold.model.module.adoption.capture.result.result)\n  CaptureSource (hscaffold.module.adoption.capture.source.source)\n  CaptureAccountGuard (hscaffold.module.adoption.capture.account.account)\n  ApplicationShotPlan (hscaffold.module.adoption.capture.plan.plan)\n  ApplicationRequestBuilder (hscaffold.module.adoption.capture.request.request)\n  ApplicationCaptureRunFactory (hscaffold.module.adoption.capture.run.factory.factory)\n  ApplicationCaptureReport (hscaffold.module.adoption.capture.report.report)\n  SEAdoptionCaptureRealAccountError and SEAdoptionCaptureSourceError (hscaffold.module.adoption.capture.exception)\n  SECaptureUnavailableError (hscaffold.module.spec.capture.exception)\n  AdoptStepRegistry (hscaffold.module.adoption.step.registry.registry)",
    "wave": 4
  },
  {
    "id": "K19",
    "title": "READMEs of the adoption module, the adoption models and the spec models",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K11",
      "K18"
    ],
    "files": [
      "src/hscaffold/module/adoption/README.md",
      "src/hscaffold/model/module/adoption/README.md",
      "src/hscaffold/model/module/spec/README.md"
    ],
    "brief": "Update the READMEs of the folders whose code this ticket changed (TKT-29), following the `readme` skill (`.claude/skills/readme/`): the root README's header, the sections in order, prose on how it works, and a Mermaid diagram.\n\n- `src/hscaffold/module/adoption/README.md`: add the `capture/` package and the `CAPTURE` step that runs after T7.08's screens are found. Cover the source, the account guard that refuses any account not `kind: test` before anything starts, the shot plan and requests, `ApplicationBrowserCapture` with its blocked requests, the not-reached state and the refusal of personal data, the run with its stable PNG files and manifest rows, the report, and the application always stopped. Extend the Mermaid diagram with the capture step.\n- `src/hscaffold/model/module/adoption/README.md`: add `capture/` (`ApplicationTarget`, `ApplicationShot`, `ApplicationShotResult`, `ApplicationShotOutcome`) and the new stage `CAPTURE`.\n- `src/hscaffold/model/module/spec/README.md`: add the `origin`, `account` and `route` of a manifest entry.\n\nKeep what the previous owners (T7.08, T3.12) wrote. Write in British English, with no em dash. Draw no graph, touch no `.graphify/` folder, and do not touch `backend/models/importers.yaml`. Leave the container READMEs (`src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`) to the run.\n\nSpecifications to cite by ID and link:\n- UC-F10-07: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md\n- BR-F10-06: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n- E-F10-04: docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md\n- REQ-T12-07: docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-07-a-running-application-driven-to-each-screen-and-state.md\n- I-T12-01: docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md\n- Repository layout: docs/specs/03-technical/repository-layout.md",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/adoption` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` each print nothing.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
