# 🎫 T3.10: HTML mock-ups of every screen state from the screen, entity and persona specifications

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F10-03](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md)
- [🗃️ E-F10-03](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md)
- [📌 REQ-T12-01](../../specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md)
- [📏 BR-F10-06](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)
- [📏 BR-F10-02 Every state of every screen has its mock-up](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md)
- [📏 BR-F10-03 Mock-ups show fictional data from the entities, as each persona sees it](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md)
- [📏 BR-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.10 builds `hscaffold spec gui mockups`. The command draws one HTML mock-up per state of each screen page (UC-F10-03, BR-F10-02, BR-F10-03, E-F10-03). It checks each file in a headless Chromium driven by Playwright (REQ-T12-01) and scans the visible text for real-looking personal data (BR-F10-06). It exits 0 with nothing written when no interface is declared (BR-F10-01).

The plan has 24 tasks.
- Wave 1: ten test-writer tasks, one per behaviour: the two model groups, the errors and the screen-state reader, sources and file, privacy scan, browser, generation and skeleton (with a stand-in AI tool), report, the flow's acceptance criteria, and the command.
- Next: the models (K11, then K12), the error family (K13) and the conf data (K14: app.yaml privacy catalogue, agent brief and skeleton templates).
- Then six module tasks run in parallel: state reader, sources and file, privacy scan, browser plus the playwright dependency and the CI step, generation and skeleton, and report.
- Then the flow SpecMockups (K21), then the command class and its registration in SpecCommand (K22).
- Last, two doc-writer tasks own the four non-container READMEs and their graphs: module/spec, model/module/spec, command and conf.

Every test-writer and its implementer share one interface text, written out in full in each task.

Collision: the plan has to touch files T3.37 still holds: `src/hscaffold/command/spec/spec.py`, the only place a `spec` sub-command is registered, and the READMEs and graphs of `src/hscaffold/command`, `src/hscaffold/module/spec` and `src/hscaffold/model/module/spec`. check_plan.py requires a task to own those READMEs. So under the start rule, T3.10 waits for T3.37, which is in its last run.

The relayed message "Yes, claim and plan all 15" was addressed to the coordinator, not to this planner, so nothing in this plan changes because of it.

## 🧐 Assumptions

- The command name `hscaffold spec gui mockups`, its options, the folder of the mock-ups (`gui.mockups.folder`), the `gui.privacy` keys and the reserved test domains are Proposed in the specifications; the ticket takes them as written there, to be confirmed by the owner.
- The roadmap row names `src/hscaffold/command/spec/mockups.py` for the command; the use case's name is taken as the Proposed one.
- The generation by an agent task runs through the AI coding tool adapter; the cost limits of agent runs wait for [Q11](../../specs/07-questions/q11-cost-limits-of-agent-runs.md), so the ticket sets none.
- When no AI coding tool is configured, the skeleton mock-up of the alternative flow 5a is taken as the most conservative option, marked as Proposed in UC-F10-03.
- T3.09 is taken as merged, since the ticket graph names the sprint before this one for its prerequisites.
- The command name `hscaffold spec gui mockups`, its options, the folder of the mock-ups (`gui.mockups.folder`), the `gui.privacy` keys and the reserved test domains are Proposed in the specifications; the ticket takes them as written there, to be confirmed by the owner.
- The roadmap row names `src/hscaffold/command/spec/mockups.py` for the command; the use case's name is taken as the Proposed one.
- The generation by an agent task runs through the AI coding tool adapter; the cost limits of agent runs wait for [Q11](../../specs/07-questions/q11-cost-limits-of-agent-runs.md), so the ticket sets none.
- When no AI coding tool is configured, the skeleton mock-up of the alternative flow 5a is taken as the most conservative option, marked as Proposed in UC-F10-03.
- T3.09 is taken as merged, since the ticket graph names the sprint before this one for its prerequisites.
- The relayed message "Yes, claim and plan all 15" was addressed to the coordinator, not to this planner (TKT-19). The plan changes nothing because of it.
- Some files T3.37 holds cannot be avoided. `src/hscaffold/command/spec/spec.py` is the only place a `spec` sub-command is registered. The READMEs and `.graphify/` of `src/hscaffold/command`, `src/hscaffold/module/spec` and `src/hscaffold/model/module/spec` must have an owning task, or check_plan.py refuses the plan (TKT-29). So under the start rule, T3.10 waits for T3.37 to be done (TKT-16). No file T7.01 or T5.26 holds is touched.
- Playwright for Python becomes a runtime dependency in `pyproject.toml` and `uv.lock`, following REQ-T12-01's Proposed driver. The browser is not bundled. The main CI matrix job gets one step, `uv run playwright install --with-deps chromium`, so the browser tests run in CI. Locally, those tests skip with a clear reason when Chromium is missing.
- The generation agent gets read-only tools and returns the whole HTML under the key `html` of its structured answer. The engine stages, checks and writes the file. This is stricter than UC-F10-03's Proposed "no write tool outside the mock-ups folder".
- The agent kind is FRONTEND_IMPLEMENTER (mid tier). The agent timeout is 1800 s, the same as TicketAgent. The render timeout is 30 s, as a constant (REQ-T12-01 criterion 8), not the Proposed `gui.capture.timeout-s` key. No cost limit is set, since Q11 is open.
- The Proposed `gui.privacy` and `gui.fictional-data` keys are not added to GuiConfig. That file sits under `model/core/config`, whose README T3.37 holds. The reserved domains of BR-F10-06 (example.com, example.org, example.net, .test, .invalid) go in a `spec-mockup.privacy` section of `conf/app.yaml`.
- Phone and card patterns err towards refusing. An international number (`+` then 8 to 15 digits) is refused unless its digits start with 155501, the North American fictional range 555-0100 to 555-0199. A 13 to 19 digit run passing Luhn is refused.
- Mock-up path: the `<owner>` segment of E-F10-03's Proposed path is the capability code of the folder holding the screen page (`f06`). The default folder is `<specs folder>/04-ux/mockups` (E-F10-01) when `gui.mockups.folder` is unset.
- Personas: a States row with one persona gives one mock-up per device, with no persona folder. A row with several personas gives one per persona and device, in a `<persona>/` folder.
- Interfaces: a screen belongs to the interface whose `screens-owner` names its capability, else to the first interface with no `screens-owner`.
- The browser is checked before the states are listed, as the UC-F10-03 flowchart does, so exit 2 with REQ-T12-01's message comes first. A blocked remote request counts as an unclean render, since E-F10-03 allows no external URL. An unclean render is retried once (Proposed 7a), but a privacy finding is not retried.
- A skeleton mock-up (alternative flow 5a) carries `<meta name="hscaffold-skeleton" content="true">`. It is drawn again by an agent once an AI coding tool is configured, even if its sources have not changed.
- The meta tags are `hscaffold-sources` (`sha256:` of the screen, entity and persona pages and the design tokens, line ends normalised for criterion 7 of UC-F10-03) and `hscaffold-generated-by`, valued `hscaffold spec gui mockups (hscaffold <version>)`.
- The report reads `<outcome>  <path>` per file, `skipped  <problem>` per skipped screen, then `Mock-ups: <w> written, <k> kept, <s> skeleton, <f> failed.`. The JSON form holds `mockups` and `problems`. S-F10-01 was not read to pin its exact text.
- The command class is `SpecMockupsCommand` in `command/spec/mockups.py`, the file the roadmap names. It registers a `gui` group under `spec` holding `mockups`. T3.11 will add its screenshots command to that group. Its tests sit in `tests/command/spec/mockup/`, since `tests/command/spec/` already holds five files.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | 8 of 10 |
| 2 | [K11](#k11), [K13](#k13), [K14](#k14) | 3 of 3 |
| 3 | [K12](#k12), [K15](#k15), [K16](#k16), [K19](#k19), [K20](#k20) | 5 of 5 |
| 4 | [K17](#k17), [K18](#k18) | 2 of 2 |
| 5 | [K21](#k21) | 1 of 1 |
| 6 | [K22](#k22), [K23](#k23) | 2 of 2 |
| 7 | [K24](#k24) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the mock-up, screen-state and result models | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K02](#k02) Tests of the render, privacy catalogue and privacy finding models | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K03](#k03) Tests of the mock-up error family and the screen-state reader | 🧪 test-writer | none | [K13](#k13), [K15](#k15) |
| 1 | [K04](#k04) Tests of the source fingerprint and the mock-up file | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K05](#k05) Tests of the privacy scan of the visible text | 🧪 test-writer | none | [K14](#k14), [K17](#k17) |
| 1 | [K06](#k06) Tests of the headless browser runnable and its factory | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K07](#k07) Tests of the agent generation and the skeleton mock-up, with a stand-in AI tool | 🧪 test-writer | none | [K14](#k14), [K19](#k19) |
| 1 | [K08](#k08) Tests of the mock-up report | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K09](#k09) Acceptance tests of the mock-up flow on a sample project | 🧪 test-writer | none | [K21](#k21) |
| 1 | [K10](#k10) Tests of the spec gui mockups command | 🧪 test-writer | none | [K22](#k22) |
| 2 | [K11](#k11) Mock-up, screen-state and result models | 🐍 implementer | [K01](#k01) | [K12](#k12), [K15](#k15), [K16](#k16), [K19](#k19), [K20](#k20) |
| 2 | [K13](#k13) Error family of the mock-up module | 🐍 implementer | [K03](#k03) | [K15](#k15), [K16](#k16), [K19](#k19), [K17](#k17), [K18](#k18) |
| 2 | [K14](#k14) Privacy catalogue, agent brief and skeleton templates in conf/ | 🐍 implementer | [K05](#k05), [K07](#k07) | [K19](#k19), [K17](#k17), [K24](#k24) |
| 3 | [K12](#k12) Render, privacy catalogue and privacy finding models | 🐍 implementer | [K02](#k02), [K11](#k11) | [K17](#k17), [K18](#k18), [K23](#k23) |
| 3 | [K15](#k15) Screen-state reader of the screen pages | 🐍 implementer | [K03](#k03), [K11](#k11), [K13](#k13) | [K21](#k21) |
| 3 | [K16](#k16) Source fingerprint and mock-up file | 🐍 implementer | [K04](#k04), [K11](#k11), [K13](#k13) | [K21](#k21) |
| 3 | [K19](#k19) Agent generation of a mock-up and the skeleton mock-up | 🐍 implementer | [K07](#k07), [K11](#k11), [K13](#k13), [K14](#k14) | [K21](#k21) |
| 3 | [K20](#k20) Mock-up report | 🐍 implementer | [K08](#k08), [K11](#k11) | [K21](#k21) |
| 4 | [K17](#k17) Privacy scan of the visible text | 🐍 implementer | [K05](#k05), [K12](#k12), [K13](#k13), [K14](#k14) | [K21](#k21) |
| 4 | [K18](#k18) Headless browser runnable, its factory, the playwright dependency and the CI browser | 🐍 implementer | [K06](#k06), [K12](#k12), [K13](#k13) | [K21](#k21) |
| 5 | [K21](#k21) SpecMockups flow: list, fingerprint, generate, check and write every screen state | 🐍 implementer | [K09](#k09), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20) | [K22](#k22), [K23](#k23) |
| 6 | [K22](#k22) The spec gui mockups command and its registration | 🐍 implementer | [K10](#k10), [K21](#k21) | [K24](#k24) |
| 6 | [K23](#k23) READMEs of the specifications module and its models | 📝 doc-writer | [K12](#k12), [K21](#k21) | none |
| 7 | [K24](#k24) READMEs of the commands and of conf/ | 📝 doc-writer | [K14](#k14), [K22](#k22) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the mock-up, screen-state and result models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the render, privacy catalogue and privacy finding models"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the mock-up error family and the screen-state reader"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the source fingerprint and the mock-up file"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the privacy scan of the visible text"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the headless browser runnable and its factory"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the agent generation and the skeleton mock-up, with a stand-in AI tool"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the mock-up report"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Acceptance tests of the mock-up flow on a sample project"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests of the spec gui mockups command"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Mock-up, screen-state and result models"]:::implementer
    K13["K13 · 🐍 implementer<br/>Error family of the mock-up module"]:::implementer
    K14["K14 · 🐍 implementer<br/>Privacy catalogue, agent brief and skeleton templates in conf/"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K12["K12 · 🐍 implementer<br/>Render, privacy catalogue and privacy finding models"]:::implementer
    K15["K15 · 🐍 implementer<br/>Screen-state reader of the screen pages"]:::implementer
    K16["K16 · 🐍 implementer<br/>Source fingerprint and mock-up file"]:::implementer
    K19["K19 · 🐍 implementer<br/>Agent generation of a mock-up and the skeleton mock-up"]:::implementer
    K20["K20 · 🐍 implementer<br/>Mock-up report"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K17["K17 · 🐍 implementer<br/>Privacy scan of the visible text"]:::implementer
    K18["K18 · 🐍 implementer<br/>Headless browser runnable, its factory, the playwright dependency and the CI browser"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K21["K21 · 🐍 implementer<br/>SpecMockups flow: list, fingerprint, generate, check and write every screen state"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K22["K22 · 🐍 implementer<br/>The spec gui mockups command and its registration"]:::implementer
    K23["K23 · 📝 doc-writer<br/>READMEs of the specifications module and its models"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K24["K24 · 📝 doc-writer<br/>READMEs of the commands and of conf/"]:::doc_writer
  end
  K01 --> K11
  K03 --> K13
  K05 --> K14
  K07 --> K14
  K02 --> K12
  K11 --> K12
  K03 --> K15
  K11 --> K15
  K13 --> K15
  K04 --> K16
  K11 --> K16
  K13 --> K16
  K07 --> K19
  K11 --> K19
  K13 --> K19
  K14 --> K19
  K08 --> K20
  K11 --> K20
  K05 --> K17
  K12 --> K17
  K13 --> K17
  K14 --> K17
  K06 --> K18
  K12 --> K18
  K13 --> K18
  K09 --> K21
  K15 --> K21
  K16 --> K21
  K17 --> K21
  K18 --> K21
  K19 --> K21
  K20 --> K21
  K10 --> K22
  K21 --> K22
  K12 --> K23
  K21 --> K23
  K14 --> K24
  K22 --> K24
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the mock-up, screen-state and result models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/model/module/spec/mockup/test_enums.py`
- `tests/model/module/spec/mockup/test_mockup.py`
- `tests/model/module/spec/mockup/state/test_state.py`
- `tests/model/module/spec/mockup/result/test_result.py`

**Done when:** The four files exist and `uv run ruff check` and `uv run ruff format --check` pass on them. `uv run pytest tests/model/module/spec/mockup -n 2` runs and fails only because `hscaffold.model.module.spec.mockup` does not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests for the models of `hscaffold.model.module.spec.mockup`. These are the enums MockupOutcome and MockupReportFormat, plus ScreenState (one row of a screen page's States section), Mockup (one mock-up to draw) and MockupResult (what a run did with one mock-up). The code does not exist yet: write against the interface below and nothing else.

Specifications:
- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md (fields path, screen, state, device, persona, sources, generated-by)
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md
- BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md (a state marked `none: <reason>` has no mock-up)
- Repository layout docs/specs/03-technical/repository-layout.md

Rules (AGENT.md, Tests):
- Each model gets one `Test<Model>` class with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised, asserting the specific SE exception of each field), test_rejects_unknown_keys and test_round_trip.
- Also test the properties `ScreenState.stem` and `ScreenState.has_images`.
- `test_enums.py` holds one TestEnums class that checks every member's value.
- No `__init__.py` in tests, no unittest.mock, tests named as sentences, exceptions imported from their exception package.

Interface (the tests and the code meet on it): Models of hscaffold.model.module.spec.mockup (src/hscaffold/model/module/spec/mockup/), written to D37:
- Each model is a pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True).
- Every field has Field(description=...) and a @field_validator(&lt;field>, mode="before") named validate_&lt;field>, with no @classmethod. The validator raises the field's own exception, built with (cause, action) like the existing model exceptions.
- Strings are stripped and empty ones refused. bool is refused where an int is expected. None becomes the default where the field has one.
- Each SEInvalid&lt;Model>Exception subclasses SEInvalidModelException of hscaffold.core.exception and opens its grouped file, the others follow sorted by name. Each exception package's __init__.py re-exports them in a sorted __all__.

1. hscaffold.model.module.spec.mockup.enums
   - @unique class MockupOutcome(StrEnum): FAILED = "failed", KEPT = "kept", SKELETON = "skeleton", WRITTEN = "written".
   - @unique class MockupReportFormat(StrEnum): JSON = "json", TEXT = "text".
2. hscaffold.model.module.spec.mockup.state.state: class ScreenState(BaseModel), one row of the States section of a screen page (E-F10-02).
   - LINE_MIN: ClassVar[int] = 1
   - screen: str, pattern ^S-F[1-9][0-9]*-[0-9]{2,}$ ("S-F6-01")
   - owner: str, pattern ^f[0-9]+$ ("f06")
   - state: str, pattern ^[A-Za-z0-9-]+$
   - personas: List[str], at least one, each ^U[0-9]+$
   - entities: List[str] = [], each ^E-F[1-9][0-9]*-[0-9]{2,}$
   - links: List[str] = []. Each is a relative path with / separators: no leading /, no drive letter, no backslash, no .. segment.
   - devices: List[str], at least one, each ^[A-Za-z0-9-]+$
   - images: str = "generated". Either "generated", or "none: &lt;reason>" with a non-empty reason.
   - page: str, a relative path as for links, ending with ".md"
   - line: int >= LINE_MIN
   - @property stem -> str: the file name of page without ".md"
   - @property has_images -> bool: False when images starts with "none"
   - Exceptions: package hscaffold.model.module.spec.mockup.state.exception, file screen_state_exceptions.py. SEInvalidScreenStateException first, then SEScreenStateInvalidDevices, SEScreenStateInvalidEntities, SEScreenStateInvalidImages, SEScreenStateInvalidLine, SEScreenStateInvalidLinks, SEScreenStateInvalidOwner, SEScreenStateInvalidPage, SEScreenStateInvalidPersonas, SEScreenStateInvalidScreen, SEScreenStateInvalidState, each subclassing SEInvalidScreenStateException.
3. hscaffold.model.module.spec.mockup.mockup: class Mockup(BaseModel), one mock-up to draw (E-F10-03).
   - path: str, a relative path as above, ending with ".html"
   - screen: str (pattern of ScreenState.screen); state: str (pattern of ScreenState.state)
   - interface: str, ^[A-Za-z0-9-]+$; device: str, ^[A-Za-z0-9-]+$
   - persona: Optional[str] = None, ^U[0-9]+$
   - sources: str, ^sha256:[0-9a-f]{64}$
   - generated_by: str, non-empty
   - Exceptions: package hscaffold.model.module.spec.mockup.exception, file mockup_exceptions.py. SEInvalidMockupException first, then SEMockupInvalidDevice, SEMockupInvalidGeneratedBy, SEMockupInvalidInterface, SEMockupInvalidPath, SEMockupInvalidPersona, SEMockupInvalidScreen, SEMockupInvalidSources, SEMockupInvalidState.
4. hscaffold.model.module.spec.mockup.result.result: class MockupResult(BaseModel), what one run did with one mock-up.
   - path: str, screen: str, state: str, device: str, each non-empty
   - persona: Optional[str] = None
   - outcome: MockupOutcome (a member or its value)
   - message: Optional[str] = None (stripped, empty becomes None)
   - Exceptions: package hscaffold.model.module.spec.mockup.result.exception, file mockup_result_exceptions.py. SEInvalidMockupResultException first, then SEMockupResultInvalidDevice, SEMockupResultInvalidMessage, SEMockupResultInvalidOutcome, SEMockupResultInvalidPath, SEMockupResultInvalidPersona, SEMockupResultInvalidScreen, SEMockupResultInvalidState.

### <a id="k02"></a>K02: Tests of the render, privacy catalogue and privacy finding models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/model/module/spec/mockup/render/test_render.py`
- `tests/model/module/spec/mockup/privacy/test_privacy.py`
- `tests/model/module/spec/mockup/privacy/test_enums.py`
- `tests/model/module/spec/mockup/privacy/finding/test_finding.py`

**Done when:** The four files exist and `uv run ruff check` and `uv run ruff format --check` pass on them. `uv run pytest tests/model/module/spec/mockup/render tests/model/module/spec/mockup/privacy -n 2` runs and fails only because the modules do not exist yet.

**Brief:**

Write the tests for the models MockupRender (what the headless browser saw when it opened one mock-up), MockupPrivacy (the catalogue of reserved test domains and fictional phone prefixes) and PrivacyFinding (one real-looking personal datum), and for the enum PrivacyKind. The code does not exist yet: write against the interface below.

Specifications:
- REQ-T12-01 docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md (console errors, failed and blocked requests)
- BR-F10-06 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md (reserved domains example.com, example.org, example.net, .test, .invalid; e-mail, phone and card patterns)
- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md

Rules (AGENT.md, Tests):
- One `Test<Model>` class per model with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised, specific SE exception), test_rejects_unknown_keys and test_round_trip.
- Test `MockupRender.is_clean`.
- MockupPrivacy is built from the kebab-case keys (`reserved-domains`, `reserved-tlds`, `fictional-phone-prefixes`) and also by field name.
- `privacy/test_enums.py` holds one TestEnums class.
- No `__init__.py`, no unittest.mock.

Interface (the tests and the code meet on it): Models of hscaffold.model.module.spec.mockup (src/hscaffold/model/module/spec/mockup/), written to D37:
- Each model is a pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True), plus populate_by_name=True where aliases are used.
- Every field has Field(description=...) and a @field_validator(&lt;field>, mode="before") named validate_&lt;field>, with no @classmethod, raising the field's own exception built with (cause, action).
- Strings are stripped and empty ones refused. None becomes the default where there is one.
- Each SEInvalid&lt;Model>Exception subclasses SEInvalidModelException of hscaffold.core.exception and opens its grouped file, the others follow sorted by name. Each exception package's __init__.py re-exports them in a sorted __all__.

1. hscaffold.model.module.spec.mockup.render.render: class MockupRender(BaseModel), what the headless browser saw when it opened one file (REQ-T12-01).
   - path: str, non-empty
   - console_errors: List[str] = []
   - failed_requests: List[str] = []
   - blocked_requests: List[str] = []
   - Each list item is a non-empty stripped string, and None becomes [].
   - @property is_clean -> bool: True when the three lists are empty.
   - Exceptions: package hscaffold.model.module.spec.mockup.render.exception, file mockup_render_exceptions.py. SEInvalidMockupRenderException first, then SEMockupRenderInvalidBlockedRequests, SEMockupRenderInvalidConsoleErrors, SEMockupRenderInvalidFailedRequests, SEMockupRenderInvalidPath.
2. hscaffold.model.module.spec.mockup.privacy.enums: @unique class PrivacyKind(StrEnum): CARD = "card", EMAIL = "email", PHONE = "phone".
3. hscaffold.model.module.spec.mockup.privacy.privacy: class MockupPrivacy(BaseModel), the privacy catalogue read from the section spec-mockup.privacy of src/hscaffold/conf/app.yaml, with D38 kebab-case keys.
   - model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)
   - reserved_domains: List[str] = Field(alias="reserved-domains"). At least one. Each is stripped, lower-cased, and a domain of [a-z0-9-]+ labels with at least one dot.
   - reserved_tlds: List[str] = Field(alias="reserved-tlds"). At least one. Each is stripped, lower-cased, and one [a-z0-9-]+ label with no dot.
   - fictional_phone_prefixes: List[str] = Field(default=[], alias="fictional-phone-prefixes"), each a non-empty string of digits only.
   - Exceptions: package hscaffold.model.module.spec.mockup.privacy.exception, file mockup_privacy_exceptions.py. SEInvalidMockupPrivacyException first, then SEMockupPrivacyInvalidFictionalPhonePrefixes, SEMockupPrivacyInvalidReservedDomains, SEMockupPrivacyInvalidReservedTlds.
4. hscaffold.model.module.spec.mockup.privacy.finding.finding: class PrivacyFinding(BaseModel), one real-looking personal datum found in the visible text of a mock-up.
   - kind: PrivacyKind (a member or its value)
   - text: str, non-empty, stripped
   - Exceptions: package hscaffold.model.module.spec.mockup.privacy.finding.exception, file privacy_finding_exceptions.py. SEInvalidPrivacyFindingException first, then SEPrivacyFindingInvalidKind, SEPrivacyFindingInvalidText.

### <a id="k03"></a>K03: Tests of the mock-up error family and the screen-state reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/mockup/exception/test_mockup_errors.py`
- `tests/module/spec/mockup/state/test_state.py`

**Done when:** Both files exist and `uv run ruff check` and `uv run ruff format --check` pass on them. `uv run pytest tests/module/spec/mockup/exception tests/module/spec/mockup/state -n 2` runs and fails only because the modules do not exist yet.

**Brief:**

Write the tests for two things. First, the error family of the mock-up module: each class, its base and its EXIT_CODE. Second, ScreenStateReader, which lists the states of every screen page with their personas, entities, devices and images, and names the page and line of a screen it skips (UC-F10-03 main flow step 3 and error flow 3a). Build sample specification folders in tmp_path: screen pages `s-f6-01-*.md` below `02-functional/f06-*/screens/`, with a `## States` table in the column order of the GUI screen template (src/hscaffold/conf/templates/spec/pages/gui-screen.md), and persona and entity pages they link.

Cases to cover:
- Two screens of three states give six ScreenState in path order, with screen, owner, personas, entities, links, devices, images, page and line.
- A row with `none: <reason>` in Images is read with has_images False.
- A page with no States section, a row whose state is not in the names given, and a row linking a missing page each give one problem `<page>:<line>: <reason>` and leave that whole screen out, while the other screens are read.
- A non-UTF-8 page raises SESpecPageUnreadable.

Specifications:
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md
- BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md
- E-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md

Rules: one `Test<Subject>` class per file, no `__init__.py`, no unittest.mock, sentence names, specific exceptions.

Interface (the tests and the code meet on it): 1. hscaffold.module.spec.mockup.exception: package src/hscaffold/module/spec/mockup/exception/, file mockup_errors.py, re-exported by __init__.py in a sorted __all__.
   - class SESpecMockupError(SESpecError) [SESpecError from hscaffold.module.spec.exception], EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE [ExitCode from hscaffold.core.exception.enums]
   - Then, each subclassing SESpecMockupError and built with (cause: str, action: str) like the other SESpecError classes:
     - SESpecMockupAgentFailed, EXIT_CODE = ExitCode.FAILURE
     - SESpecMockupBrowserMissing, EXIT_CODE = ExitCode.USAGE
     - SESpecMockupPrivacyUnreadable, EXIT_CODE = ExitCode.FAILURE
     - SESpecMockupRenderFailed, EXIT_CODE = ExitCode.FAILURE
     - SESpecMockupUnwritable, EXIT_CODE = ExitCode.FAILURE
2. hscaffold.module.spec.mockup.state.state: class ScreenStateReader.
   - Uses ScreenState of hscaffold.model.module.spec.mockup.state.state, with the fields screen, owner, state, personas, entities, links, devices, images, page, line and the properties stem and has_images.
   - SCREEN_PATTERN: ClassVar[str] = r"^s-f[1-9][0-9]*-[0-9]{2,}-.*\.md$"
   - HEADING: ClassVar[str] = "## States"
   - def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None. root is the project root. folder is the specifications folder relative to root, with / separators.
   - def states(self, names: Sequence[str]) -> Tuple[List[ScreenState], List[str]]
     - Reads every file below root/folder whose name matches SCREEN_PATTERN, in sorted path order.
     - Each data row of the Markdown table under HEADING becomes one ScreenState. The header is State | What it shows | Personas | Entities | Entity states | Devices | Images | Source.
     - screen: the page ID, the first three dash-separated parts of the file name upper-cased (s-f6-01-x.md gives S-F6-01).
     - owner: the f&lt;digits> code before the first dash of the nearest parent folder named f&lt;digits>-... (f06-pipeline gives f06).
     - state: the State cell.
     - personas: every U&lt;digits> ID of the Personas cell, in order.
     - entities: every E-F&lt;n>-&lt;nn> ID of the Entities cell.
     - links: the targets of the Markdown links of the Personas and Entities cells, resolved against the page's folder, relative to root with / separators.
     - devices: the comma-separated names of the Devices cell.
     - images: "generated", or the cell's "none: &lt;reason>".
     - page: relative to root. line: the 1-based line of the row.
     - Returns (states, problems). A problem is "&lt;page>:&lt;line>: &lt;reason>". Every row of a page is left out when the page has no HEADING (the line of the title), when a row names a state not in names, when a linked page does not exist, or when a row cannot be read into a ScreenState.
     - Raises SESpecPageUnreadable (hscaffold.module.spec.exception) when a page is not UTF-8.

### <a id="k04"></a>K04: Tests of the source fingerprint and the mock-up file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/mockup/source/test_source.py`
- `tests/module/spec/mockup/file/test_file.py`

**Done when:** Both files exist and `uv run ruff check` and `uv run ruff format --check` pass on them. `uv run pytest tests/module/spec/mockup/source tests/module/spec/mockup/file -n 2` runs and fails only because the modules do not exist yet.

**Brief:**

Write the tests for two classes. MockupSources lists the sources of one mock-up (screen page, entity pages, persona page, design tokens) and computes their fingerprint (UC-F10-03 step 4, E-F10-03 `sources`). MockupFile reads the fingerprint back from a mock-up, stamps the `<meta>` tags, and writes a mock-up whole or not at all (TICKET criterion 7).

MockupSources cases:
- The same inputs give the same `sha256:` value.
- Changing one byte of any source changes it.
- CRLF and LF copies of a page give the same value.
- A persona set keeps only that persona's page.
- Tokens are included when given.

MockupFile cases:
- sources() of a missing file or of a file with no tag is None.
- stamp() inserts the three tags after &lt;head>, or adds a &lt;head>, and is idempotent.
- is_skeleton().
- staging_path().
- write() creates the parent folders.
- Writing the same text twice leaves the bytes and mtime unchanged.
- A write that cannot be done leaves no file and no temporary file and raises SESpecMockupUnwritable. Make the target a folder, or a path below a file.

Specifications:
- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md (postconditions: written whole or not at all, a second run changes no file)

Rules: one class per test file, no `__init__.py`, no mocks, real files in tmp_path.

Interface (the tests and the code meet on it): Uses:
- ScreenState of hscaffold.model.module.spec.mockup.state.state, with the fields page, links (relative to the project root) and personas.
- SESpecMockupUnwritable of hscaffold.module.spec.mockup.exception, a SESpecError with (cause, action) and EXIT_CODE ExitCode.FAILURE.

1. hscaffold.module.spec.mockup.source.source: class MockupSources
   - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
   - def paths(self, state: ScreenState, persona: Optional[str], tokens: Optional[str]) -> List[Path]
     - Returns the absolute paths of the sources of one mock-up, sorted, with no duplicates.
     - They are: root/state.page; every link of state.links whose file name does not start with "u"; and the persona pages of state.links.
     - Persona pages are links whose file name starts with "u&lt;digits>-". When persona is set, only the one starting with persona.lower() + "-" is kept. Otherwise all of them are kept.
     - Also root/tokens when tokens (the interface's design tokens file) is set.
   - def fingerprint(self, paths: Sequence[Path]) -> str
     - Returns "sha256:" + the hex SHA-256 digest computed over each path, in order of its posix path relative to root.
     - For each path the digest takes: that relative path in UTF-8, a NUL byte, the file's bytes with "\r\n" and "\r" turned into "\n" (no bytes for a missing file), and a NUL byte.
2. hscaffold.module.spec.mockup.file.file: class MockupFile
   - SOURCES_META: ClassVar[str] = "hscaffold-sources"
   - GENERATED_BY_META: ClassVar[str] = "hscaffold-generated-by"
   - SKELETON_META: ClassVar[str] = "hscaffold-skeleton"
   - STAGING_SUFFIX: ClassVar[str] = ".staging.html"
   - def __init__(self, logger: Optional[Logger] = None) -> None
   - def sources(self, path: Path) -> Optional[str]: the content of &lt;meta name="hscaffold-sources" content="..."> of an existing file. None when the file or the tag is missing, or the file is not UTF-8.
   - def is_skeleton(self, path: Path) -> bool: True when the file exists and holds &lt;meta name="hscaffold-skeleton" content="true">.
   - def stamp(self, html: str, sources: str, generated_by: str, skeleton: bool = False) -> str
     - Removes any previous hscaffold-* meta tag.
     - Inserts &lt;meta name="hscaffold-sources" content="{sources}">, &lt;meta name="hscaffold-generated-by" content="{generated_by}">, and &lt;meta name="hscaffold-skeleton" content="true"> when skeleton, right after the opening &lt;head ...> tag.
     - Without a &lt;head>, a &lt;head> holding them is inserted right after the opening &lt;html ...> tag, or at the start.
     - Values are HTML-escaped. Stamping a stamped text with the same values returns the same text.
   - def staging_path(self, path: Path) -> Path: path.parent / ("." + path.stem + STAGING_SUFFIX)
   - def write(self, path: Path, html: str) -> None
     - Writes UTF-8 with "\n" line ends, whole or not at all.
     - Creates the parent folders, writes a temporary file in the same folder, then os.replace() onto path.
     - On OSError it removes the temporary file and raises SESpecMockupUnwritable.
     - When path already holds exactly these bytes it leaves the file untouched.
   - def remove(self, path: Path) -> None: removes the file if it exists, and does nothing otherwise.

### <a id="k05"></a>K05: Tests of the privacy scan of the visible text

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/mockup/privacy/test_privacy.py`

**Done when:** The file exists and `uv run ruff check` and `uv run ruff format --check` pass on it. `uv run pytest tests/module/spec/mockup/privacy -n 2` runs and fails only because the module does not exist yet.

**Brief:**

Write the tests for PrivacyScan, which finds real-looking personal data in the visible text of a mock-up (BR-F10-06, TICKET criteria 3 and 4).

Cases:
- `alex@example.test` passes (criterion 4).
- `jane.doe@acme-corp.com` gives one EMAIL finding with that text (criterion 3).
- Sub-domains of example.com, example.org and example.net, and the TLDs .test and .invalid, pass.
- An address hidden in a &lt;script>, &lt;style> or &lt;head> is not visible, but one in an alt, title, placeholder, value or aria-label attribute is.
- An international phone number that does not start with a fictional prefix gives PHONE, and `+1 555 0123` passes.
- A 16-digit number passing Luhn (with spaces or hyphens) gives CARD, and one failing Luhn passes.
- Findings come in order of appearance.
- Without a catalogue the default one is read from conf/app.yaml (section spec-mockup.privacy).
- An invalid catalogue section raises SESpecMockupPrivacyUnreadable. Build a MockupPrivacy for the custom cases instead of patching files.

Specifications:
- BR-F10-06 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md (error flow 7b)

Rules: one TestPrivacyScan class, parametrize the cases of one behaviour, no mocks.

Interface (the tests and the code meet on it): Uses:
- MockupPrivacy of hscaffold.model.module.spec.mockup.privacy.privacy, with the fields reserved_domains (alias reserved-domains), reserved_tlds (alias reserved-tlds) and fictional_phone_prefixes (alias fictional-phone-prefixes).
- PrivacyFinding of hscaffold.model.module.spec.mockup.privacy.finding.finding (kind: PrivacyKind, text: str).
- PrivacyKind of hscaffold.model.module.spec.mockup.privacy.enums (CARD, EMAIL, PHONE).
- SESpecMockupPrivacyUnreadable of hscaffold.module.spec.mockup.exception.

hscaffold.module.spec.mockup.privacy.privacy: class PrivacyScan
- SECTION: ClassVar[Tuple[str, str]] = ("spec-mockup", "privacy")
- HIDDEN_TAGS: ClassVar[FrozenSet[str]] = frozenset({"head", "script", "style", "template", "noscript"})
- VISIBLE_ATTRIBUTES: ClassVar[Tuple[str, ...]] = ("alt", "title", "placeholder", "value", "aria-label")
- def __init__(self, catalog: Optional[MockupPrivacy] = None, logger: Optional[Logger] = None) -> None
- def privacy_catalog(self) -> MockupPrivacy: the catalogue given. Otherwise it reads AppConfigFile().section(*SECTION) (hscaffold.core.config.app.file) once, validates it as MockupPrivacy and caches it. Raises SESpecMockupPrivacyUnreadable when the section is missing, unreadable or invalid.
- def visible_text(self, html: str) -> str: the text nodes outside HIDDEN_TAGS and the values of VISIBLE_ATTRIBUTES, in document order, joined by "\n" (html.parser).
- def is_reserved(self, domain: str) -> bool: case-insensitive. True when domain equals or is a sub-domain of a reserved domain, or its last label is a reserved TLD.
- def scan(self, html: str) -> List[PrivacyFinding]: the findings of visible_text(html), in order of appearance.
  - EMAIL for each e-mail address whose domain is not reserved.
  - PHONE for each international number: "+" then 8 to 15 digits, with single spaces, hyphens, dots or brackets allowed between them, whose digits do not start with a fictional prefix.
  - CARD for each run of 13 to 19 digits, with single spaces or hyphens allowed between groups, that passes the Luhn check.
  - The text of a finding is the matched text, stripped.
- Default catalogue in src/hscaffold/conf/app.yaml:
  spec-mockup:
    privacy:
      reserved-domains: [example.com, example.org, example.net]
      reserved-tlds: [test, invalid]
      fictional-phone-prefixes: ["155501"]

### <a id="k06"></a>K06: Tests of the headless browser runnable and its factory

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/mockup/browser/test_browser.py`
- `tests/module/spec/mockup/browser/conftest.py`
- `tests/module/spec/mockup/browser/factory/test_factory.py`

**Done when:** The three files exist and `uv run ruff check` and `uv run ruff format --check` pass on them. `uv run pytest tests/module/spec/mockup/browser -n 2` runs and fails only because the modules or the playwright package do not exist yet.

**Brief:**

Write the tests for MockupBrowser, the AsyncRunnable that opens mock-up files in a headless Chromium through Playwright with no network, and for MockupBrowserFactory (REQ-T12-01, UC-F10-03 step 7 and error flow 7c).

Cases:
- A clean local HTML file gives one MockupRender with is_clean True.
- A file whose script calls console.error or throws gives console_errors.
- A file that links a remote script or image (https://example.com/x.js) gives that URL in blocked_requests, and the render goes on.
- A missing local asset gives failed_requests.
- Several paths give one render each, in order.
- An executable path that does not exist raises SESpecMockupBrowserMissing with MISSING_CAUSE and MISSING_ACTION, and close() is safe after it.
- The factory's create() returns a new, not initialised MockupBrowser each time.

Run coroutines with asyncio.run (convention async-test: no async test functions). In conftest.py add a fixture that skips the tests needing Chromium with a clear reason when Playwright's Chromium is not installed. The missing-executable test must not need Chromium.

Specifications:
- REQ-T12-01 docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md

Rules: AGENT.md Lifecycle (initialize, run, close, execute), no mocks.

Interface (the tests and the code meet on it): Uses:
- MockupRender of hscaffold.model.module.spec.mockup.render.render (path, console_errors, failed_requests, blocked_requests, is_clean).
- SESpecMockupBrowserMissing of hscaffold.module.spec.mockup.exception (EXIT_CODE ExitCode.USAGE).

1. hscaffold.module.spec.mockup.browser.browser: class MockupBrowser(AsyncRunnable) [hscaffold.core.runnable.asynchronous.AsyncRunnable]
   - TIMEOUT_S: ClassVar[int] = 30
   - LOCAL_SCHEMES: ClassVar[Tuple[str, ...]] = ("file", "data", "about", "blob")
   - MISSING_CAUSE: ClassVar[str] = "No browser found for the capture."
   - MISSING_ACTION: ClassVar[str] = "Run `hscaffold doctor` to see how to install it."
   - def __init__(self, paths: Sequence[Path], executable: Optional[str] = None, logger: Optional[Logger] = None) -> None. Attributes: paths: List[Path], executable: Optional[str], renders: List[MockupRender] = [] until run() ends.
   - async def initialize(self) -> None: starts Playwright (playwright.async_api.async_playwright) and launches headless Chromium, with executable_path=executable when given. Raises SESpecMockupBrowserMissing(MISSING_CAUSE, MISSING_ACTION) when executable is given and does not exist, or when Playwright cannot launch Chromium because it is not installed.
   - async def run(self) -> None: for each path in order, opens path.resolve().as_uri() in a new browser context.
     - Every request whose URL scheme is not in LOCAL_SCHEMES is aborted, and its URL is appended to blocked_requests.
     - Console messages of type "error" and page errors go to console_errors.
     - Failed local requests go to failed_requests (not the aborted ones).
     - It waits for "load" up to TIMEOUT_S. A timeout appends "Timed out after 30 s." to console_errors and goes on to the next path.
     - Appends one MockupRender(path=str(path), ...) per path to renders.
   - async def close(self) -> None: closes the contexts, the browser and Playwright. Safe after a failed or partial initialize, and when called twice.
   - execute() is inherited: initialize, run, then close whatever happens.
2. hscaffold.module.spec.mockup.browser.factory.factory: class MockupBrowserFactory(RunnableFactory[MockupBrowser]) [hscaffold.core.runnable.factory.factory.RunnableFactory]
   - def __init__(self, paths: Sequence[Path], executable: Optional[str] = None, logger: Optional[Logger] = None) -> None
   - def create(self) -> MockupBrowser: a new browser over the paths, not initialised.
3. Dependency: the Python package playwright, in [project].dependencies of pyproject.toml.

### <a id="k07"></a>K07: Tests of the agent generation and the skeleton mock-up, with a stand-in AI tool

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/mockup/generation/test_generation.py`
- `tests/module/spec/mockup/generation/stand_in_tool.py`
- `tests/module/spec/mockup/generation/stand_in_agent.py`
- `tests/module/spec/mockup/skeleton/test_skeleton.py`

**Done when:** The four files exist and `uv run ruff check` and `uv run ruff format --check` pass on them. `uv run pytest tests/module/spec/mockup/generation tests/module/spec/mockup/skeleton -n 2` runs and fails only because the modules or templates under test do not exist yet.

**Brief:**

Write the tests for MockupGeneration and MockupSkeleton. MockupGeneration picks the AI coding tool, builds the brief of one mock-up and runs one agent through the AI coding tool adapter that answers its HTML (UC-F10-03 steps 5 and 6, BR-F10-03). MockupSkeleton writes the skeleton mock-up of alternative flow 5a when no AI tool is configured.

Also write the stand-in AI tool other tests reuse:
- `stand_in_tool.py` holds StandInMockupTool, a subclass of FakeAiToolAdapter (tests/contract/ai/fake/tool.py). Its headless command runs sys.executable on `stand_in_agent.py` and it is always installed and headless. Read tests/extension/adapter/ai/open/agent/stand_in_tool.py for a model, read-only.
- `stand_in_agent.py` prints the structured answer the adapter's read_output() reads.

MockupGeneration cases:
- tool_for() returns the adapter given, else None when ai-tools is empty.
- brief() fills every placeholder: screen, state, device, persona, interface, language, the source paths, the target path and the answer key.
- generate() returns the stand-in's HTML.
- A failing stand-in, or an answer with no `html`, raises SESpecMockupAgentFailed.

MockupSkeleton cases:
- fields() reads the first column of an entity page's `## Fields` table, backticks stripped. For an entity with name, email and status this gives those three (TICKET criterion 5).
- render() gives HTML 5 holding the screen, state, device and a table whose columns are those fields with placeholder cells marked data-placeholder="true".
- It holds no &lt;script> and no http(s) URL.

Specifications:
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md
- BR-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md
- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md

Rules:
- Coroutines run through asyncio.run.
- One class per file. The stand-in files are helper classes, so each holds one class.
- No unittest.mock.

Interface (the tests and the code meet on it): Uses:
- Mockup of hscaffold.model.module.spec.mockup.mockup (path, screen, state, interface, device, persona, sources, generated_by).
- ScreenState of hscaffold.model.module.spec.mockup.state.state (screen, owner, state, personas, entities, links, devices, images, page, line).
- SESpecMockupAgentFailed of hscaffold.module.spec.mockup.exception.
- AiToolAdapter of hscaffold.extension.adapter.ai.tool and AdapterLookup of hscaffold.extension.adapter.lookup.lookup.
- HarnessConfig of hscaffold.model.core.config.harness.config.config.
- AgentRunFactory of hscaffold.engine.orchestrator.run.agent.factory.factory and AgentRunRequestBuilder of hscaffold.engine.orchestrator.run.agent.request.
- AgentKind and AgentStatus of hscaffold.model.extension.adapter.ai.run.enums.

1. hscaffold.module.spec.mockup.generation.generation: class MockupGeneration
   - TIMEOUT_S: ClassVar[int] = 1800
   - ANSWER_KEY: ClassVar[str] = "html"
   - TEMPLATE: ClassVar[str] = "spec/mockup/brief.md" (below src/hscaffold/conf/templates/)
   - def __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None
   - def tool_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]: the adapter given, else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT), else None (no AI coding tool: skeleton path).
   - def brief(self, mockup: Mockup, state: ScreenState, sources: Sequence[Path], language: str) -> str
     - Returns the template filled by TemplateRenderer().fill(path, values) (hscaffold.engine.managed.file.template.template).
     - Placeholders: {{screen}}, {{state}}, {{device}}, {{persona}} (the persona ID, or "every persona of the row" when None), {{interface}}, {{language}}, {{sources}} (one path relative to root per line), {{path}} and {{answer_key}}.
   - async def generate(self, adapter: AiToolAdapter, mockup: Mockup, brief: str) -> str
     - Builds the request with AgentRunRequestBuilder().build(task_id, AgentKind.FRONTEND_IMPLEMENTER, brief, str(root), TIMEOUT_S), with its tools replaced by the builder's READ_ONLY_TOOLS. task_id is "mockup-&lt;screen>-&lt;state>-&lt;device>", plus "-&lt;persona>" when set, lower-cased.
     - Runs it with AgentRunFactory(adapter, request).create().execute().
     - Returns the non-empty string under ANSWER_KEY of the structured answer.
     - Raises SESpecMockupAgentFailed when the result is missing, its status is not AgentStatus.DONE, or the answer holds no non-empty string under ANSWER_KEY. Also when the run raises SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable (hscaffold.engine.orchestrator.run.agent.exception), kept as the cause.
2. hscaffold.module.spec.mockup.skeleton.skeleton: class MockupSkeleton
   - TEMPLATE: ClassVar[str] = "spec/mockup/skeleton.html" (below src/hscaffold/conf/templates/)
   - def __init__(self, logger: Optional[Logger] = None) -> None
   - def fields(self, entity_page: Path) -> List[str]: the first-column values of the table under "## Fields" of an entity page, backticks stripped, header row left out. [] when there is no such section.
   - def render(self, mockup: Mockup, state: ScreenState, fields: Sequence[str], tokens: Optional[str]) -> str
     - Returns HTML 5 filled from the template, every value HTML-escaped.
     - The template's placeholders are {{title}} ("&lt;screen> &lt;state> &lt;device>"), {{screen}}, {{state}}, {{device}}, {{persona}}, {{tokens}} (the design tokens file, or "none"), {{header}} (one &lt;th> per field) and {{cells}} (one &lt;td data-placeholder="true">[field]&lt;/td> per field).
     - No &lt;script>, no external URL. It opens in a browser with no console error.
3. Test helper tests/module/spec/mockup/generation/stand_in_tool.py: class StandInMockupTool(FakeAiToolAdapter) [tests.contract.ai.fake.tool.FakeAiToolAdapter]
   - def __init__(self, html: str, fail: bool = False) -> None
   - Each run of its headless command (sys.executable tests/module/spec/mockup/generation/stand_in_agent.py, the HTML passed through the command's environment) answers {"status": "done", "html": html}. With fail=True it exits non-zero with no answer.
   - check_available() reports installed and headless.

### <a id="k08"></a>K08: Tests of the mock-up report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/mockup/report/test_report.py`

**Done when:** The file exists and `uv run ruff check` and `uv run ruff format --check` pass on it. `uv run pytest tests/module/spec/mockup/report -n 2` runs and fails only because the module does not exist yet.

**Brief:**

Write the tests for MockupReport, which prints the files written, kept, drawn as skeletons and failed, and the screens skipped (UC-F10-03 step 8, the report of S-F10-01), in text or JSON.

Text cases:
- One `<outcome>  <path>` line per result.
- A `  <message>` line after a result with a message.
- One `skipped  <problem>` line per problem.
- The summary line `Mock-ups: <w> written, <k> kept, <s> skeleton, <f> failed.`
- SKELETON_NOTE only when there is a skeleton.

JSON case: one object with `mockups` (path, screen, state, device, persona, outcome, message) and `problems`, parsed back with json.loads.

Capture the output through a real TerminalConsole writing to a stream, as the tests of SpecCheck's report do (look at tests/module/spec/check/).

Specifications:
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md
- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md

Rules: one TestMockupReport class, no mocks.

Interface (the tests and the code meet on it): Uses:
- MockupResult of hscaffold.model.module.spec.mockup.result.result (path, screen, state, device, persona, outcome, message).
- MockupOutcome and MockupReportFormat of hscaffold.model.module.spec.mockup.enums.
- TerminalConsole of hscaffold.core.terminal.output.console.console.

hscaffold.module.spec.mockup.report.report: class MockupReport
- SKELETON_NOTE: ClassVar[str] = "An AI coding tool is needed to fill the skeleton mock-ups: add one to ai-tools in harness.yaml."
- def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
- def write_results(self, results: Sequence[MockupResult], problems: Sequence[str], report_format: MockupReportFormat) -> None. Writes through the console, as SpecCheck.write_report and write_json do.
  - TEXT:
    - One line "&lt;outcome value>  &lt;path>" per result, in order.
    - For a result with a message, the next line is "  &lt;message>".
    - Then one line "skipped  &lt;problem>" per problem.
    - Then "Mock-ups: &lt;w> written, &lt;k> kept, &lt;s> skeleton, &lt;f> failed."
    - Then SKELETON_NOTE when s > 0.
  - JSON: one JSON object {"mockups": [{"path", "screen", "state", "device", "persona", "outcome", "message"}, ...], "problems": [...]}.

### <a id="k09"></a>K09: Acceptance tests of the mock-up flow on a sample project

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/mockup/test_mockup.py`
- `tests/module/spec/mockup/helpers.py`
- `tests/module/spec/mockup/conftest.py`

**Done when:** The three files exist and `uv run ruff check` and `uv run ruff format --check` pass on them. `uv run pytest tests/module/spec/mockup/test_mockup.py -n 2` runs and fails only because `hscaffold.module.spec.mockup.mockup` (or the stand-in helper of the same wave) does not exist yet.

**Brief:**

Write the acceptance tests of SpecMockups, the flow of `hscaffold spec gui mockups`, on sample projects built in tmp_path. Each sample has a harness.yaml with modules.specs on and a gui section with one web interface and its devices, plus screen pages `s-f6-01-*.md` and `s-f6-02-*.md` with three states each, and the persona and entity pages they link.

- `helpers.py` holds the builder of the sample project. Write harness.yaml as the tests of tests/module/spec/screen/ do.
- `conftest.py` holds a fixture that skips, with a clear reason, the tests needing Playwright's Chromium when it is not installed.
- Inject StandInMockupTool from tests/module/spec/mockup/generation/stand_in_tool.py as the adapter. Another task of this same wave writes that helper: import it by the signature pinned below, `StandInMockupTool(html: str, fail: bool = False)`, and do not create or change that file.

One TestSpecMockups class covers the TICKET criteria:
1. Two screens of three states give six files at `<specs>/04-ux/mockups/f06/states/<stem>-<state>-<device>.html`, each opening in MockupBrowser with is_clean True, and the exit is SUCCESS.
2. A second run changes no file (same bytes and mtimes), and every result is KEPT.
3. A stand-in answering HTML with `jane.doe@acme-corp.com` keeps no file and no staging file, the report names the screen and state, and the exit is FAILURE.
5. With no adapter and no ai-tools, the skeleton of a screen whose entity has the fields name, email and status shows those columns, and the outcome is SKELETON with the note.
6. With no gui section, or no interface, OFF_MESSAGE is printed, the exit is SUCCESS and nothing is written. browser_path pointing to a missing file proves no browser is looked for.
7. Each file carries the hscaffold-sources and hscaffold-generated-by meta tags, and generated_by is "hscaffold spec gui mockups (hscaffold &lt;version>)".

Also cover:
- A state with `none: <reason>` in Images gets no file.
- `--force` redraws.
- A screen filter draws one screen.
- A page with no States section is reported as `skipped` and the others are drawn.
- A missing browser (browser_path to a missing file, with an interface declared) raises SESpecMockupBrowserMissing.
- A persona page change redraws only that persona's mock-ups.

Specifications:
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md
- BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md
- BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md
- BR-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md
- BR-F10-06 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md
- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md
- REQ-T12-01 docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md

Rules: coroutines through asyncio.run, no mocks, sentence names.

Interface (the tests and the code meet on it): Uses:
- ScopeRoots of hscaffold.model.module.lifecycle.root.roots and TerminalConsole of hscaffold.core.terminal.output.console.console.
- ExitCode of hscaffold.core.exception.enums.
- AiToolAdapter of hscaffold.extension.adapter.ai.tool.
- MockupReportFormat and MockupOutcome of hscaffold.model.module.spec.mockup.enums, and MockupResult of hscaffold.model.module.spec.mockup.result.result.
- MockupFile of hscaffold.module.spec.mockup.file.file (SOURCES_META, GENERATED_BY_META, sources(path), staging_path(path)).
- MockupBrowserFactory of hscaffold.module.spec.mockup.browser.factory.factory.
- MockupReport.SKELETON_NOTE of hscaffold.module.spec.mockup.report.report.
- SESpecMockupBrowserMissing of hscaffold.module.spec.mockup.exception.
- Test helper StandInMockupTool(html: str, fail: bool = False) of tests.module.spec.mockup.generation.stand_in_tool.

hscaffold.module.spec.mockup.mockup: class SpecMockups(SpecFlow) [hscaffold.module.spec.flow.SpecFlow]
- COMMAND: ClassVar[str] = "hscaffold spec gui mockups"
- DEFAULT_MOCKUPS: ClassVar[str] = "04-ux/mockups" (below the specifications folder, E-F10-01)
- OFF_MESSAGE: ClassVar[str] = "Mock-ups: off, no graphical interface is declared in harness.yaml."
- def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, screen: Optional[str] = None, state: Optional[str] = None, persona: Optional[str] = None, interface: Optional[str] = None, force: bool = False, report_format: MockupReportFormat = MockupReportFormat.TEXT, adapter: Optional[AiToolAdapter] = None, browser_path: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
- def generated_by(self) -> str: "hscaffold spec gui mockups (hscaffold &lt;engine_version>)"
- def mockups_folder(self, config: HarnessConfig) -> str: config.gui.mockups.folder when set, else "&lt;folder>/" + DEFAULT_MOCKUPS.
- def targets(self, config: HarnessConfig, states: Sequence[ScreenState]) -> Tuple[List[Tuple[Mockup, ScreenState]], List[str]]: the mock-ups to draw and the problems.
  - Keeps the states with has_images, filtered by screen (ID, case-insensitive), state, persona and interface.
  - The interface of a state is the declared one whose screens_owner is the owner's capability (f06 gives F6). Otherwise it is the first one with no screens_owner. When there is none, a problem is reported and the state is skipped.
  - A row with two or more personas gives one Mockup per persona (persona set). A row with one persona gives one Mockup with persona None.
  - Each Mockup is drawn per device of the row. A device the interface does not have gives a problem "&lt;page>:&lt;line>: ...".
  - path = "&lt;mockups_folder>/&lt;owner>/states/" + ("&lt;persona lower>/" when persona) + "&lt;stem>-&lt;state>-&lt;device>.html".
  - sources = MockupSources(root).fingerprint(paths(state, persona, interface.design_tokens)).
- def mockups(self) -> ExitCode:
  1. Reads harness.yaml through _spec_config().
  2. When config.gui is None or not declared: prints OFF_MESSAGE and returns ExitCode.SUCCESS, with nothing written and no browser started.
  3. Executes MockupBrowserFactory([], browser_path).create(). SESpecMockupBrowserMissing propagates (exit 2).
  4. ScreenStateReader(root, folder).states(config.gui.states), then targets().
  5. A mock-up is fresh (KEPT, untouched) when not force, MockupFile.sources(path) equals its sources, and it is not a skeleton while an AI tool is available.
  6. The rest get their HTML.
     - With MockupGeneration.tool_for(config) None, MockupSkeleton renders them (SKELETON).
     - Otherwise MockupGeneration.generate() runs them in parallel, up to config.orchestrator.max_agents (OrchestratorConfig's default when unset). An agent failure gives FAILED with the old file kept.
  7. Each HTML is stamped with MockupFile.stamp(html, sources, generated_by(), skeleton) and written to staging_path(path). All staged files are opened by one MockupBrowser execute(), and PrivacyScan().scan(html) runs on each.
     - A privacy finding gives FAILED, with the message naming the screen, the state and the text. There is no retry, and the old file is kept.
     - An unclean render is generated once more and checked again. If it is still unclean it gives FAILED with the console messages. A skeleton is never retried.
     - A clean one gets MockupFile.write(path) and WRITTEN (or SKELETON).
     - Staging files are always removed.
  8. MockupReport(console).write_results(results, problems, report_format).
  9. Returns ExitCode.FAILURE when any result is FAILED, else ExitCode.SUCCESS. Problems alone do not change the exit code.

### <a id="k10"></a>K10: Tests of the spec gui mockups command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/command/spec/mockup/test_command.py`

**Done when:** The file exists and `uv run ruff check` and `uv run ruff format --check` pass on it. `uv run pytest tests/command/spec/mockup -n 2` runs and fails only because the command is not registered yet.

**Brief:**

Write the tests for the command `hscaffold spec gui mockups`, run through the whole Typer application as tests/command/spec/test_check.py and tests/command/spec/impact/test_command.py do. tests/command/spec/ is at five files, so this file sits in its own sub-folder.

Cases:
- `hscaffold spec gui --help` lists `mockups`.
- `hscaffold spec gui mockups --help` lists --screen, --state, --persona, --interface, --force, --format and --folder.
- In a project whose harness.yaml declares no graphical interface, the command prints "Mock-ups: off, no graphical interface is declared in harness.yaml.", exits 0 and writes nothing (BR-F10-01, TICKET criterion 6).
- With an interface declared and no usable browser, the command exits 2. Use a project whose browser cannot be found: drive this through the HscaffoldCommand error guard as other command tests do. If the test cannot point the command at a missing browser without an option, cover the exit code through SESpecMockupBrowserMissing.EXIT_CODE instead.
- The command class holds no logic: check it calls SpecMockups by running it, not by inspecting it.

Specifications:
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md (command and options)
- BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md
- Repository layout docs/specs/03-technical/repository-layout.md (command/ holds no logic)

Rules: one TestSpecMockupsCommand class, no mocks.

Interface (the tests and the code meet on it): Uses:
- SpecMockups of hscaffold.module.spec.mockup.mockup: SpecMockups(roots, engine_version, folder, screen, state, persona, interface, force, report_format).mockups() -> ExitCode, and OFF_MESSAGE.
- MockupReportFormat of hscaffold.model.module.spec.mockup.enums.
- PackageVersion of hscaffold.core.terminal.version.version.

hscaffold.command.spec.mockups: class SpecMockupsCommand(LifecycleCommand) [hscaffold.command.lifecycle.lifecycle.LifecycleCommand]
- NAME: ClassVar[str] = "gui"
- HELP: ClassVar[str] = "Draw the mock-ups of the graphical interfaces."
- MOCKUPS_HELP, SCREEN_HELP, STATE_HELP, PERSONA_HELP, INTERFACE_HELP, FORCE_HELP, FORMAT_HELP, FOLDER_HELP: ClassVar[str]
- def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None (self.version = version or PackageVersion())
- def callback(self) -> Callable[..., None]: returns self.mockups
- def register(self, app: typer.Typer) -> None: group = typer.Typer(name="gui", help=HELP, no_args_is_help=True); group.command(name="mockups", help=MOCKUPS_HELP)(self.mockups); app.add_typer(group, name="gui", help=HELP)
- def mockups(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option("--screen")] = None, state: Annotated[Optional[str], typer.Option("--state")] = None, persona: Annotated[Optional[str], typer.Option("--persona")] = None, interface: Annotated[Optional[str], typer.Option("--interface")] = None, force: Annotated[bool, typer.Option("--force")] = False, report_format: Annotated[MockupReportFormat, typer.Option("--format")] = MockupReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option("--folder")] = None) -> None
  - Holds no logic: code = SpecMockups(self._roots(), self.version.read(), folder, screen, state, persona, interface, force, report_format).mockups(); self._leave(ctx, code)
- hscaffold.command.spec.spec.SpecCommand.register() calls SpecMockupsCommand(version=self.version).register(group) after RetroCommand().register(group), so the full path is `hscaffold spec gui mockups`.

### <a id="k11"></a>K11: Mock-up, screen-state and result models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K12](#k12), [K15](#k15), [K16](#k16), [K19](#k19), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/mockup/__init__.py`
- `src/hscaffold/model/module/spec/mockup/enums.py`
- `src/hscaffold/model/module/spec/mockup/mockup.py`
- `src/hscaffold/model/module/spec/mockup/exception/__init__.py`
- `src/hscaffold/model/module/spec/mockup/exception/mockup_exceptions.py`
- `src/hscaffold/model/module/spec/mockup/state/__init__.py`
- `src/hscaffold/model/module/spec/mockup/state/state.py`
- `src/hscaffold/model/module/spec/mockup/state/exception/__init__.py`
- `src/hscaffold/model/module/spec/mockup/state/exception/screen_state_exceptions.py`
- `src/hscaffold/model/module/spec/mockup/result/__init__.py`
- `src/hscaffold/model/module/spec/mockup/result/result.py`
- `src/hscaffold/model/module/spec/mockup/result/exception/__init__.py`
- `src/hscaffold/model/module/spec/mockup/result/exception/mockup_result_exceptions.py`

**Done when:** `uv run pytest tests/model/module/spec/mockup/test_enums.py tests/model/module/spec/mockup/test_mockup.py tests/model/module/spec/mockup/state tests/model/module/spec/mockup/result -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude "^tests/(harness|ci)/"` pass. `uv run ruff check` passes on the files.

**Brief:**

Implement the models MockupOutcome, MockupReportFormat, ScreenState, Mockup and MockupResult, with their exceptions, exactly as the interface pins them, so that the tests of K01 in tests/model/module/spec/mockup/ pass.

Models import only hscaffold.model and hscaffold.core.exception, and never log (D37, AGENT.md Models). Every validator has its Google docstring with Args, Returns and Raises. Messages read `Invalid <field>: {value!r}.` then `Must be ...`, one sentence per line, the first with `# noqa: E501`.

Specifications:
- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md
- E-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md
- BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md
- Repository layout docs/specs/03-technical/repository-layout.md

Do not change the tests. If one contradicts the interface, report it in blocked_by (TKT-19).

Interface (the tests and the code meet on it): Models of hscaffold.model.module.spec.mockup (src/hscaffold/model/module/spec/mockup/), written to D37:
- Each model is a pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True).
- Every field has Field(description=...) and a @field_validator(&lt;field>, mode="before") named validate_&lt;field>, with no @classmethod. The validator raises the field's own exception, built with (cause, action) like the existing model exceptions.
- Strings are stripped and empty ones refused. bool is refused where an int is expected. None becomes the default where the field has one.
- Each SEInvalid&lt;Model>Exception subclasses SEInvalidModelException of hscaffold.core.exception and opens its grouped file, the others follow sorted by name. Each exception package's __init__.py re-exports them in a sorted __all__.

1. hscaffold.model.module.spec.mockup.enums
   - @unique class MockupOutcome(StrEnum): FAILED = "failed", KEPT = "kept", SKELETON = "skeleton", WRITTEN = "written".
   - @unique class MockupReportFormat(StrEnum): JSON = "json", TEXT = "text".
2. hscaffold.model.module.spec.mockup.state.state: class ScreenState(BaseModel), one row of the States section of a screen page (E-F10-02).
   - LINE_MIN: ClassVar[int] = 1
   - screen: str, pattern ^S-F[1-9][0-9]*-[0-9]{2,}$ ("S-F6-01")
   - owner: str, pattern ^f[0-9]+$ ("f06")
   - state: str, pattern ^[A-Za-z0-9-]+$
   - personas: List[str], at least one, each ^U[0-9]+$
   - entities: List[str] = [], each ^E-F[1-9][0-9]*-[0-9]{2,}$
   - links: List[str] = []. Each is a relative path with / separators: no leading /, no drive letter, no backslash, no .. segment.
   - devices: List[str], at least one, each ^[A-Za-z0-9-]+$
   - images: str = "generated". Either "generated", or "none: &lt;reason>" with a non-empty reason.
   - page: str, a relative path as for links, ending with ".md"
   - line: int >= LINE_MIN
   - @property stem -> str: the file name of page without ".md"
   - @property has_images -> bool: False when images starts with "none"
   - Exceptions: package hscaffold.model.module.spec.mockup.state.exception, file screen_state_exceptions.py. SEInvalidScreenStateException first, then SEScreenStateInvalidDevices, SEScreenStateInvalidEntities, SEScreenStateInvalidImages, SEScreenStateInvalidLine, SEScreenStateInvalidLinks, SEScreenStateInvalidOwner, SEScreenStateInvalidPage, SEScreenStateInvalidPersonas, SEScreenStateInvalidScreen, SEScreenStateInvalidState, each subclassing SEInvalidScreenStateException.
3. hscaffold.model.module.spec.mockup.mockup: class Mockup(BaseModel), one mock-up to draw (E-F10-03).
   - path: str, a relative path as above, ending with ".html"
   - screen: str (pattern of ScreenState.screen); state: str (pattern of ScreenState.state)
   - interface: str, ^[A-Za-z0-9-]+$; device: str, ^[A-Za-z0-9-]+$
   - persona: Optional[str] = None, ^U[0-9]+$
   - sources: str, ^sha256:[0-9a-f]{64}$
   - generated_by: str, non-empty
   - Exceptions: package hscaffold.model.module.spec.mockup.exception, file mockup_exceptions.py. SEInvalidMockupException first, then SEMockupInvalidDevice, SEMockupInvalidGeneratedBy, SEMockupInvalidInterface, SEMockupInvalidPath, SEMockupInvalidPersona, SEMockupInvalidScreen, SEMockupInvalidSources, SEMockupInvalidState.
4. hscaffold.model.module.spec.mockup.result.result: class MockupResult(BaseModel), what one run did with one mock-up.
   - path: str, screen: str, state: str, device: str, each non-empty
   - persona: Optional[str] = None
   - outcome: MockupOutcome (a member or its value)
   - message: Optional[str] = None (stripped, empty becomes None)
   - Exceptions: package hscaffold.model.module.spec.mockup.result.exception, file mockup_result_exceptions.py. SEInvalidMockupResultException first, then SEMockupResultInvalidDevice, SEMockupResultInvalidMessage, SEMockupResultInvalidOutcome, SEMockupResultInvalidPath, SEMockupResultInvalidPersona, SEMockupResultInvalidScreen, SEMockupResultInvalidState.

### <a id="k13"></a>K13: Error family of the mock-up module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K15](#k15), [K16](#k16), [K19](#k19), [K17](#k17), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/mockup/__init__.py`
- `src/hscaffold/module/spec/mockup/exception/__init__.py`
- `src/hscaffold/module/spec/mockup/exception/mockup_errors.py`
- `src/hscaffold/module/spec/mockup/exception/spec_mockup_errors.py`

**Done when:** `uv run pytest tests/module/spec/mockup/exception -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude "^tests/(harness|ci)/"` pass.

**Brief:**

Create the package hscaffold.module.spec.mockup (its `__init__.py` only) and its error family in `exception/mockup_errors.py`, re-exported by `exception/__init__.py` in a sorted `__all__`. The base comes first, then the others sorted by name, each with its Google docstring (`Raised when ...`) and its EXIT_CODE under Attributes. Implement only part 1 of the interface. Part 2 (ScreenStateReader) is K15's.

Specifications:
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md (error flows 5b, 7a, 7b, 7c)
- REQ-T12-01 docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md (exit code 2 with no browser)
- Repository layout docs/specs/03-technical/repository-layout.md

AGENT.md Exceptions: grouped in `<domain>_errors.py`, base class first, names starting with SE.

Interface (the tests and the code meet on it): 1. hscaffold.module.spec.mockup.exception: package src/hscaffold/module/spec/mockup/exception/, file mockup_errors.py, re-exported by __init__.py in a sorted __all__.
   - class SESpecMockupError(SESpecError) [SESpecError from hscaffold.module.spec.exception], EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE [ExitCode from hscaffold.core.exception.enums]
   - Then, each subclassing SESpecMockupError and built with (cause: str, action: str) like the other SESpecError classes:
     - SESpecMockupAgentFailed, EXIT_CODE = ExitCode.FAILURE
     - SESpecMockupBrowserMissing, EXIT_CODE = ExitCode.USAGE
     - SESpecMockupPrivacyUnreadable, EXIT_CODE = ExitCode.FAILURE
     - SESpecMockupRenderFailed, EXIT_CODE = ExitCode.FAILURE
     - SESpecMockupUnwritable, EXIT_CODE = ExitCode.FAILURE
2. hscaffold.module.spec.mockup.state.state: class ScreenStateReader.
   - Uses ScreenState of hscaffold.model.module.spec.mockup.state.state, with the fields screen, owner, state, personas, entities, links, devices, images, page, line and the properties stem and has_images.
   - SCREEN_PATTERN: ClassVar[str] = r"^s-f[1-9][0-9]*-[0-9]{2,}-.*\.md$"
   - HEADING: ClassVar[str] = "## States"
   - def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None. root is the project root. folder is the specifications folder relative to root, with / separators.
   - def states(self, names: Sequence[str]) -> Tuple[List[ScreenState], List[str]]
     - Reads every file below root/folder whose name matches SCREEN_PATTERN, in sorted path order.
     - Each data row of the Markdown table under HEADING becomes one ScreenState. The header is State | What it shows | Personas | Entities | Entity states | Devices | Images | Source.
     - screen: the page ID, the first three dash-separated parts of the file name upper-cased (s-f6-01-x.md gives S-F6-01).
     - owner: the f&lt;digits> code before the first dash of the nearest parent folder named f&lt;digits>-... (f06-pipeline gives f06).
     - state: the State cell.
     - personas: every U&lt;digits> ID of the Personas cell, in order.
     - entities: every E-F&lt;n>-&lt;nn> ID of the Entities cell.
     - links: the targets of the Markdown links of the Personas and Entities cells, resolved against the page's folder, relative to root with / separators.
     - devices: the comma-separated names of the Devices cell.
     - images: "generated", or the cell's "none: &lt;reason>".
     - page: relative to root. line: the 1-based line of the row.
     - Returns (states, problems). A problem is "&lt;page>:&lt;line>: &lt;reason>". Every row of a page is left out when the page has no HEADING (the line of the title), when a row names a state not in names, when a linked page does not exist, or when a row cannot be read into a ScreenState.
     - Raises SESpecPageUnreadable (hscaffold.module.spec.exception) when a page is not UTF-8.

### <a id="k14"></a>K14: Privacy catalogue, agent brief and skeleton templates in conf/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05), [K07](#k07) | [K19](#k19), [K17](#k17), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/app.yaml`
- `src/hscaffold/conf/templates/spec/mockup/brief.md`
- `src/hscaffold/conf/templates/spec/mockup/skeleton.html`

**Done when:** `uv run python -c "from hscaffold.core.config.app.file import AppConfigFile; print(AppConfigFile().section('spec-mockup', 'privacy'))"` prints the three keys. Both template files exist. `uv run pytest tests/convention -n 2` passes (data-placement, kebab-case-files), and `uv run pytest tests/conf -n 2` passes if that folder exists.

**Brief:**

Add the data the mock-up module reads (AGENT.md: YAML only in conf/, Markdown only in conf/templates/&lt;owner>/, kebab-case keys and file names, D38). The tests of K05 (the default privacy catalogue read from app.yaml) and K07 (the brief and skeleton templates filled by the code) rely on this data: read them to see what they expect.

1. In src/hscaffold/conf/app.yaml, add a section `spec-mockup` holding `privacy` with:
   - reserved-domains: [example.com, example.org, example.net]
   - reserved-tlds: [test, invalid]
   - fictional-phone-prefixes: ["155501"]
   These are the reserved domains of BR-F10-06, and the phone prefix is the North American fictional range 555-0100 to 555-0199. Do not touch any other section.

2. src/hscaffold/conf/templates/spec/mockup/brief.md is the brief of the generation agent. Its placeholders are {{screen}}, {{state}}, {{device}}, {{persona}}, {{interface}}, {{language}}, {{sources}}, {{path}} and {{answer_key}}, filled by TemplateRenderer. It tells the agent to:
   - read the screen page, the entity pages, the persona page and the design tokens listed in {{sources}}, and nothing else;
   - draw one self-contained HTML 5 file for the state, the device and the persona;
   - make the columns the entity's fields, read-only where the persona's role may not change them, with labels and sample data in the persona's language, else {{language}} (BR-F10-03);
   - use fictional data only: e-mail addresses on example.com, example.org, example.net, .test or .invalid, and phone numbers in +1 555 01xx (BR-F10-06);
   - invent no field, state or persona (BR-F4-04);
   - put styles in the file, with the tokens as CSS variables;
   - write no script that reaches the network and no external URL (E-F10-03);
   - write no file, and answer one JSON object {"status": "done", "{{answer_key}}": "&lt;the whole HTML>"}.

3. src/hscaffold/conf/templates/spec/mockup/skeleton.html is the skeleton of alternative flow 5a. It is HTML 5 with &lt;meta charset="utf-8">, &lt;title>{{title}}&lt;/title>, a heading with {{screen}} {{state}} {{device}} {{persona}}, the tokens file {{tokens}}, and a &lt;table> with &lt;thead>&lt;tr>{{header}}&lt;/tr>&lt;/thead>&lt;tbody>&lt;tr>{{cells}}&lt;/tr>&lt;/tbody>. It has inline CSS only, no &lt;script> and no external URL. It carries a visible note that an agent is needed to fill the marked placeholders.

Check how other templates of conf/templates/spec/ are found (TemplateRenderer and the conf paths) so the two files are found the same way. If a test of tests/conf/ lists the sections of app.yaml or the template files, run it.

Specifications:
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md
- BR-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md
- BR-F10-06 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md
- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md

Do not change the tests (TKT-19).

### <a id="k12"></a>K12: Render, privacy catalogue and privacy finding models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K11](#k11) | [K17](#k17), [K18](#k18), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/mockup/render/__init__.py`
- `src/hscaffold/model/module/spec/mockup/render/render.py`
- `src/hscaffold/model/module/spec/mockup/render/exception/__init__.py`
- `src/hscaffold/model/module/spec/mockup/render/exception/mockup_render_exceptions.py`
- `src/hscaffold/model/module/spec/mockup/privacy/__init__.py`
- `src/hscaffold/model/module/spec/mockup/privacy/enums.py`
- `src/hscaffold/model/module/spec/mockup/privacy/privacy.py`
- `src/hscaffold/model/module/spec/mockup/privacy/exception/__init__.py`
- `src/hscaffold/model/module/spec/mockup/privacy/exception/mockup_privacy_exceptions.py`
- `src/hscaffold/model/module/spec/mockup/privacy/finding/__init__.py`
- `src/hscaffold/model/module/spec/mockup/privacy/finding/finding.py`
- `src/hscaffold/model/module/spec/mockup/privacy/finding/exception/__init__.py`
- `src/hscaffold/model/module/spec/mockup/privacy/finding/exception/privacy_finding_exceptions.py`

**Done when:** `uv run pytest tests/model/module/spec/mockup -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude "^tests/(harness|ci)/"` pass.

**Brief:**

Implement MockupRender, PrivacyKind, MockupPrivacy and PrivacyFinding with their exceptions, as the interface pins them, so that the tests of K02 pass. They sit inside the package hscaffold.model.module.spec.mockup that K11 created: do not change its files.

Models import only hscaffold.model and hscaffold.core.exception, and never log (D37). Google docstrings on every class and validator. Messages follow AGENT.md Messages.

Specifications:
- REQ-T12-01 docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md
- BR-F10-06 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md
- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md

Do not change the tests (TKT-19).

Interface (the tests and the code meet on it): Models of hscaffold.model.module.spec.mockup (src/hscaffold/model/module/spec/mockup/), written to D37:
- Each model is a pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True), plus populate_by_name=True where aliases are used.
- Every field has Field(description=...) and a @field_validator(&lt;field>, mode="before") named validate_&lt;field>, with no @classmethod, raising the field's own exception built with (cause, action).
- Strings are stripped and empty ones refused. None becomes the default where there is one.
- Each SEInvalid&lt;Model>Exception subclasses SEInvalidModelException of hscaffold.core.exception and opens its grouped file, the others follow sorted by name. Each exception package's __init__.py re-exports them in a sorted __all__.

1. hscaffold.model.module.spec.mockup.render.render: class MockupRender(BaseModel), what the headless browser saw when it opened one file (REQ-T12-01).
   - path: str, non-empty
   - console_errors: List[str] = []
   - failed_requests: List[str] = []
   - blocked_requests: List[str] = []
   - Each list item is a non-empty stripped string, and None becomes [].
   - @property is_clean -> bool: True when the three lists are empty.
   - Exceptions: package hscaffold.model.module.spec.mockup.render.exception, file mockup_render_exceptions.py. SEInvalidMockupRenderException first, then SEMockupRenderInvalidBlockedRequests, SEMockupRenderInvalidConsoleErrors, SEMockupRenderInvalidFailedRequests, SEMockupRenderInvalidPath.
2. hscaffold.model.module.spec.mockup.privacy.enums: @unique class PrivacyKind(StrEnum): CARD = "card", EMAIL = "email", PHONE = "phone".
3. hscaffold.model.module.spec.mockup.privacy.privacy: class MockupPrivacy(BaseModel), the privacy catalogue read from the section spec-mockup.privacy of src/hscaffold/conf/app.yaml, with D38 kebab-case keys.
   - model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)
   - reserved_domains: List[str] = Field(alias="reserved-domains"). At least one. Each is stripped, lower-cased, and a domain of [a-z0-9-]+ labels with at least one dot.
   - reserved_tlds: List[str] = Field(alias="reserved-tlds"). At least one. Each is stripped, lower-cased, and one [a-z0-9-]+ label with no dot.
   - fictional_phone_prefixes: List[str] = Field(default=[], alias="fictional-phone-prefixes"), each a non-empty string of digits only.
   - Exceptions: package hscaffold.model.module.spec.mockup.privacy.exception, file mockup_privacy_exceptions.py. SEInvalidMockupPrivacyException first, then SEMockupPrivacyInvalidFictionalPhonePrefixes, SEMockupPrivacyInvalidReservedDomains, SEMockupPrivacyInvalidReservedTlds.
4. hscaffold.model.module.spec.mockup.privacy.finding.finding: class PrivacyFinding(BaseModel), one real-looking personal datum found in the visible text of a mock-up.
   - kind: PrivacyKind (a member or its value)
   - text: str, non-empty, stripped
   - Exceptions: package hscaffold.model.module.spec.mockup.privacy.finding.exception, file privacy_finding_exceptions.py. SEInvalidPrivacyFindingException first, then SEPrivacyFindingInvalidKind, SEPrivacyFindingInvalidText.

### <a id="k15"></a>K15: Screen-state reader of the screen pages

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K11](#k11), [K13](#k13) | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/mockup/state/__init__.py`
- `src/hscaffold/module/spec/mockup/state/state.py`

**Done when:** `uv run pytest tests/module/spec/mockup/state tests/module/spec/mockup/exception -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude "^tests/(harness|ci)/"` pass.

**Brief:**

Implement ScreenStateReader (part 2 of the interface) so that tests/module/spec/mockup/state/test_state.py passes. It lists the states of every screen page with their personas, entities, devices and images, and names the page and line of a screen it skips (UC-F10-03 step 3, error flow 3a). Part 1, the error family, is already written by K13: import it, do not change it.

Rules (AGENT.md):
- Logging through self.logger with lazy arguments: DEBUG for decisions, WARNING for each skipped screen, ERROR before a raise.
- Open files with encoding="utf-8".
- Google docstrings, banners, sync before async, no module-level code, typing from `typing`, no `|` unions.

Specifications:
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md
- BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md
- E-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md
- The GUI screen template src/hscaffold/conf/templates/spec/pages/gui-screen.md (the column order)

Do not change the tests (TKT-19).

Interface (the tests and the code meet on it): 1. hscaffold.module.spec.mockup.exception: package src/hscaffold/module/spec/mockup/exception/, file mockup_errors.py, re-exported by __init__.py in a sorted __all__.
   - class SESpecMockupError(SESpecError) [SESpecError from hscaffold.module.spec.exception], EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE [ExitCode from hscaffold.core.exception.enums]
   - Then, each subclassing SESpecMockupError and built with (cause: str, action: str) like the other SESpecError classes:
     - SESpecMockupAgentFailed, EXIT_CODE = ExitCode.FAILURE
     - SESpecMockupBrowserMissing, EXIT_CODE = ExitCode.USAGE
     - SESpecMockupPrivacyUnreadable, EXIT_CODE = ExitCode.FAILURE
     - SESpecMockupRenderFailed, EXIT_CODE = ExitCode.FAILURE
     - SESpecMockupUnwritable, EXIT_CODE = ExitCode.FAILURE
2. hscaffold.module.spec.mockup.state.state: class ScreenStateReader.
   - Uses ScreenState of hscaffold.model.module.spec.mockup.state.state, with the fields screen, owner, state, personas, entities, links, devices, images, page, line and the properties stem and has_images.
   - SCREEN_PATTERN: ClassVar[str] = r"^s-f[1-9][0-9]*-[0-9]{2,}-.*\.md$"
   - HEADING: ClassVar[str] = "## States"
   - def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None. root is the project root. folder is the specifications folder relative to root, with / separators.
   - def states(self, names: Sequence[str]) -> Tuple[List[ScreenState], List[str]]
     - Reads every file below root/folder whose name matches SCREEN_PATTERN, in sorted path order.
     - Each data row of the Markdown table under HEADING becomes one ScreenState. The header is State | What it shows | Personas | Entities | Entity states | Devices | Images | Source.
     - screen: the page ID, the first three dash-separated parts of the file name upper-cased (s-f6-01-x.md gives S-F6-01).
     - owner: the f&lt;digits> code before the first dash of the nearest parent folder named f&lt;digits>-... (f06-pipeline gives f06).
     - state: the State cell.
     - personas: every U&lt;digits> ID of the Personas cell, in order.
     - entities: every E-F&lt;n>-&lt;nn> ID of the Entities cell.
     - links: the targets of the Markdown links of the Personas and Entities cells, resolved against the page's folder, relative to root with / separators.
     - devices: the comma-separated names of the Devices cell.
     - images: "generated", or the cell's "none: &lt;reason>".
     - page: relative to root. line: the 1-based line of the row.
     - Returns (states, problems). A problem is "&lt;page>:&lt;line>: &lt;reason>". Every row of a page is left out when the page has no HEADING (the line of the title), when a row names a state not in names, when a linked page does not exist, or when a row cannot be read into a ScreenState.
     - Raises SESpecPageUnreadable (hscaffold.module.spec.exception) when a page is not UTF-8.

### <a id="k16"></a>K16: Source fingerprint and mock-up file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K11](#k11), [K13](#k13) | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/mockup/source/__init__.py`
- `src/hscaffold/module/spec/mockup/source/source.py`
- `src/hscaffold/module/spec/mockup/file/__init__.py`
- `src/hscaffold/module/spec/mockup/file/file.py`

**Done when:** `uv run pytest tests/module/spec/mockup/source tests/module/spec/mockup/file -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude "^tests/(harness|ci)/"` pass.

**Brief:**

Implement two classes so that tests/module/spec/mockup/source/ and tests/module/spec/mockup/file/ pass:
- MockupSources lists the sources of one mock-up and computes their fingerprint. The same bytes give the same value on Windows, macOS and Linux, because line ends are normalised.
- MockupFile reads the fingerprint back from a file, stamps the `<meta>` tags, and writes a mock-up whole or not at all: a temporary file in the same folder, then os.replace. Writing identical bytes leaves the file untouched, so a second run changes no file (TICKET criteria 2 and 7).

One class per file, one entity per folder. MockupFile is the one class for every operation on a mock-up file. Parse meta tags with html.parser or a precise regex, never by hand-splitting. Log at DEBUG for decisions, INFO for each file written, ERROR before raising SESpecMockupUnwritable, with the OSError kept as the cause. Open files with encoding="utf-8".

Specifications:
- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md

Do not change the tests (TKT-19).

Interface (the tests and the code meet on it): Uses:
- ScreenState of hscaffold.model.module.spec.mockup.state.state, with the fields page, links (relative to the project root) and personas.
- SESpecMockupUnwritable of hscaffold.module.spec.mockup.exception, a SESpecError with (cause, action) and EXIT_CODE ExitCode.FAILURE.

1. hscaffold.module.spec.mockup.source.source: class MockupSources
   - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
   - def paths(self, state: ScreenState, persona: Optional[str], tokens: Optional[str]) -> List[Path]
     - Returns the absolute paths of the sources of one mock-up, sorted, with no duplicates.
     - They are: root/state.page; every link of state.links whose file name does not start with "u"; and the persona pages of state.links.
     - Persona pages are links whose file name starts with "u&lt;digits>-". When persona is set, only the one starting with persona.lower() + "-" is kept. Otherwise all of them are kept.
     - Also root/tokens when tokens (the interface's design tokens file) is set.
   - def fingerprint(self, paths: Sequence[Path]) -> str
     - Returns "sha256:" + the hex SHA-256 digest computed over each path, in order of its posix path relative to root.
     - For each path the digest takes: that relative path in UTF-8, a NUL byte, the file's bytes with "\r\n" and "\r" turned into "\n" (no bytes for a missing file), and a NUL byte.
2. hscaffold.module.spec.mockup.file.file: class MockupFile
   - SOURCES_META: ClassVar[str] = "hscaffold-sources"
   - GENERATED_BY_META: ClassVar[str] = "hscaffold-generated-by"
   - SKELETON_META: ClassVar[str] = "hscaffold-skeleton"
   - STAGING_SUFFIX: ClassVar[str] = ".staging.html"
   - def __init__(self, logger: Optional[Logger] = None) -> None
   - def sources(self, path: Path) -> Optional[str]: the content of &lt;meta name="hscaffold-sources" content="..."> of an existing file. None when the file or the tag is missing, or the file is not UTF-8.
   - def is_skeleton(self, path: Path) -> bool: True when the file exists and holds &lt;meta name="hscaffold-skeleton" content="true">.
   - def stamp(self, html: str, sources: str, generated_by: str, skeleton: bool = False) -> str
     - Removes any previous hscaffold-* meta tag.
     - Inserts &lt;meta name="hscaffold-sources" content="{sources}">, &lt;meta name="hscaffold-generated-by" content="{generated_by}">, and &lt;meta name="hscaffold-skeleton" content="true"> when skeleton, right after the opening &lt;head ...> tag.
     - Without a &lt;head>, a &lt;head> holding them is inserted right after the opening &lt;html ...> tag, or at the start.
     - Values are HTML-escaped. Stamping a stamped text with the same values returns the same text.
   - def staging_path(self, path: Path) -> Path: path.parent / ("." + path.stem + STAGING_SUFFIX)
   - def write(self, path: Path, html: str) -> None
     - Writes UTF-8 with "\n" line ends, whole or not at all.
     - Creates the parent folders, writes a temporary file in the same folder, then os.replace() onto path.
     - On OSError it removes the temporary file and raises SESpecMockupUnwritable.
     - When path already holds exactly these bytes it leaves the file untouched.
   - def remove(self, path: Path) -> None: removes the file if it exists, and does nothing otherwise.

### <a id="k19"></a>K19: Agent generation of a mock-up and the skeleton mock-up

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K07](#k07), [K11](#k11), [K13](#k13), [K14](#k14) | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/mockup/generation/__init__.py`
- `src/hscaffold/module/spec/mockup/generation/generation.py`
- `src/hscaffold/module/spec/mockup/skeleton/__init__.py`
- `src/hscaffold/module/spec/mockup/skeleton/skeleton.py`

**Done when:** `uv run pytest tests/module/spec/mockup/generation tests/module/spec/mockup/skeleton -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude "^tests/(harness|ci)/"` pass.

**Brief:**

Implement MockupGeneration and MockupSkeleton so that tests/module/spec/mockup/generation/ and tests/module/spec/mockup/skeleton/ pass.
- MockupGeneration picks the AI coding tool of the project and fills the brief template conf/templates/spec/mockup/brief.md (written by K14). It runs one agent through AgentRunFactory with read-only tools, and returns the HTML of the structured answer. The engine, not the agent, writes the file (UC-F10-03 steps 5 and 6, AI involvement; REQ-T06-02 through the adapter).
- MockupSkeleton reads the fields of an entity page and fills conf/templates/spec/mockup/skeleton.html for alternative flow 5a.

Follow TicketAgent (src/hscaffold/module/ticket/agent/agent.py) for how an agent run is built and read.

**Never log the brief, the prompt or the HTML**: log the task id, the adapter and the status only. Log ERROR before raising SESpecMockupAgentFailed, with the cause kept. Runnables are only built through their factory.

Specifications:
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md
- BR-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md
- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md

Do not change the tests or the stand-in tool (TKT-19).

Interface (the tests and the code meet on it): Uses:
- Mockup of hscaffold.model.module.spec.mockup.mockup (path, screen, state, interface, device, persona, sources, generated_by).
- ScreenState of hscaffold.model.module.spec.mockup.state.state (screen, owner, state, personas, entities, links, devices, images, page, line).
- SESpecMockupAgentFailed of hscaffold.module.spec.mockup.exception.
- AiToolAdapter of hscaffold.extension.adapter.ai.tool and AdapterLookup of hscaffold.extension.adapter.lookup.lookup.
- HarnessConfig of hscaffold.model.core.config.harness.config.config.
- AgentRunFactory of hscaffold.engine.orchestrator.run.agent.factory.factory and AgentRunRequestBuilder of hscaffold.engine.orchestrator.run.agent.request.
- AgentKind and AgentStatus of hscaffold.model.extension.adapter.ai.run.enums.

1. hscaffold.module.spec.mockup.generation.generation: class MockupGeneration
   - TIMEOUT_S: ClassVar[int] = 1800
   - ANSWER_KEY: ClassVar[str] = "html"
   - TEMPLATE: ClassVar[str] = "spec/mockup/brief.md" (below src/hscaffold/conf/templates/)
   - def __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None
   - def tool_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]: the adapter given, else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT), else None (no AI coding tool: skeleton path).
   - def brief(self, mockup: Mockup, state: ScreenState, sources: Sequence[Path], language: str) -> str
     - Returns the template filled by TemplateRenderer().fill(path, values) (hscaffold.engine.managed.file.template.template).
     - Placeholders: {{screen}}, {{state}}, {{device}}, {{persona}} (the persona ID, or "every persona of the row" when None), {{interface}}, {{language}}, {{sources}} (one path relative to root per line), {{path}} and {{answer_key}}.
   - async def generate(self, adapter: AiToolAdapter, mockup: Mockup, brief: str) -> str
     - Builds the request with AgentRunRequestBuilder().build(task_id, AgentKind.FRONTEND_IMPLEMENTER, brief, str(root), TIMEOUT_S), with its tools replaced by the builder's READ_ONLY_TOOLS. task_id is "mockup-&lt;screen>-&lt;state>-&lt;device>", plus "-&lt;persona>" when set, lower-cased.
     - Runs it with AgentRunFactory(adapter, request).create().execute().
     - Returns the non-empty string under ANSWER_KEY of the structured answer.
     - Raises SESpecMockupAgentFailed when the result is missing, its status is not AgentStatus.DONE, or the answer holds no non-empty string under ANSWER_KEY. Also when the run raises SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable (hscaffold.engine.orchestrator.run.agent.exception), kept as the cause.
2. hscaffold.module.spec.mockup.skeleton.skeleton: class MockupSkeleton
   - TEMPLATE: ClassVar[str] = "spec/mockup/skeleton.html" (below src/hscaffold/conf/templates/)
   - def __init__(self, logger: Optional[Logger] = None) -> None
   - def fields(self, entity_page: Path) -> List[str]: the first-column values of the table under "## Fields" of an entity page, backticks stripped, header row left out. [] when there is no such section.
   - def render(self, mockup: Mockup, state: ScreenState, fields: Sequence[str], tokens: Optional[str]) -> str
     - Returns HTML 5 filled from the template, every value HTML-escaped.
     - The template's placeholders are {{title}} ("&lt;screen> &lt;state> &lt;device>"), {{screen}}, {{state}}, {{device}}, {{persona}}, {{tokens}} (the design tokens file, or "none"), {{header}} (one &lt;th> per field) and {{cells}} (one &lt;td data-placeholder="true">[field]&lt;/td> per field).
     - No &lt;script>, no external URL. It opens in a browser with no console error.
3. Test helper tests/module/spec/mockup/generation/stand_in_tool.py: class StandInMockupTool(FakeAiToolAdapter) [tests.contract.ai.fake.tool.FakeAiToolAdapter]
   - def __init__(self, html: str, fail: bool = False) -> None
   - Each run of its headless command (sys.executable tests/module/spec/mockup/generation/stand_in_agent.py, the HTML passed through the command's environment) answers {"status": "done", "html": html}. With fail=True it exits non-zero with no answer.
   - check_available() reports installed and headless.

### <a id="k20"></a>K20: Mock-up report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K08](#k08), [K11](#k11) | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/mockup/report/__init__.py`
- `src/hscaffold/module/spec/mockup/report/report.py`

**Done when:** `uv run pytest tests/module/spec/mockup/report -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude "^tests/(harness|ci)/"` pass.

**Brief:**

Implement MockupReport so that tests/module/spec/mockup/report/test_report.py passes. It prints the files written, kept, drawn as skeletons and failed, the screens skipped, and the summary line, in text or JSON (UC-F10-03 step 8, the report of S-F10-01).

Write through TerminalConsole the way SpecCheck.write_report and write_json do (src/hscaffold/module/spec/check/check.py). Never use print. Log at INFO what was reported (the counts).

Specifications:
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md
- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md

Do not change the tests (TKT-19).

Interface (the tests and the code meet on it): Uses:
- MockupResult of hscaffold.model.module.spec.mockup.result.result (path, screen, state, device, persona, outcome, message).
- MockupOutcome and MockupReportFormat of hscaffold.model.module.spec.mockup.enums.
- TerminalConsole of hscaffold.core.terminal.output.console.console.

hscaffold.module.spec.mockup.report.report: class MockupReport
- SKELETON_NOTE: ClassVar[str] = "An AI coding tool is needed to fill the skeleton mock-ups: add one to ai-tools in harness.yaml."
- def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
- def write_results(self, results: Sequence[MockupResult], problems: Sequence[str], report_format: MockupReportFormat) -> None. Writes through the console, as SpecCheck.write_report and write_json do.
  - TEXT:
    - One line "&lt;outcome value>  &lt;path>" per result, in order.
    - For a result with a message, the next line is "  &lt;message>".
    - Then one line "skipped  &lt;problem>" per problem.
    - Then "Mock-ups: &lt;w> written, &lt;k> kept, &lt;s> skeleton, &lt;f> failed."
    - Then SKELETON_NOTE when s > 0.
  - JSON: one JSON object {"mockups": [{"path", "screen", "state", "device", "persona", "outcome", "message"}, ...], "problems": [...]}.

### <a id="k17"></a>K17: Privacy scan of the visible text

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K12](#k12), [K13](#k13), [K14](#k14) | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/mockup/privacy/__init__.py`
- `src/hscaffold/module/spec/mockup/privacy/privacy.py`

**Done when:** `uv run pytest tests/module/spec/mockup/privacy -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude "^tests/(harness|ci)/"` pass.

**Brief:**

Implement PrivacyScan so that tests/module/spec/mockup/privacy/test_privacy.py passes. It extracts the visible text of a mock-up and finds the e-mail addresses on real domains, the international phone numbers outside the fictional prefixes, and the card numbers passing Luhn (BR-F10-06, UC-F10-03 error flow 7b, TICKET criteria 3 and 4).

The reserved domains come from the `spec-mockup.privacy` section of conf/app.yaml (written by K14), read through AppConfigFile and validated as MockupPrivacy. Never hard-code them. The regular expressions are ClassVar constants.

**Never log the text found**: log the kind and the count only (AGENT.md: never log a typed value).

Other rules (AGENT.md):
- ERROR before raising SESpecMockupPrivacyUnreadable, with the cause kept.
- Google docstrings, no module-level code.

Specifications:
- BR-F10-06 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md

Do not change the tests (TKT-19).

Interface (the tests and the code meet on it): Uses:
- MockupPrivacy of hscaffold.model.module.spec.mockup.privacy.privacy, with the fields reserved_domains (alias reserved-domains), reserved_tlds (alias reserved-tlds) and fictional_phone_prefixes (alias fictional-phone-prefixes).
- PrivacyFinding of hscaffold.model.module.spec.mockup.privacy.finding.finding (kind: PrivacyKind, text: str).
- PrivacyKind of hscaffold.model.module.spec.mockup.privacy.enums (CARD, EMAIL, PHONE).
- SESpecMockupPrivacyUnreadable of hscaffold.module.spec.mockup.exception.

hscaffold.module.spec.mockup.privacy.privacy: class PrivacyScan
- SECTION: ClassVar[Tuple[str, str]] = ("spec-mockup", "privacy")
- HIDDEN_TAGS: ClassVar[FrozenSet[str]] = frozenset({"head", "script", "style", "template", "noscript"})
- VISIBLE_ATTRIBUTES: ClassVar[Tuple[str, ...]] = ("alt", "title", "placeholder", "value", "aria-label")
- def __init__(self, catalog: Optional[MockupPrivacy] = None, logger: Optional[Logger] = None) -> None
- def privacy_catalog(self) -> MockupPrivacy: the catalogue given. Otherwise it reads AppConfigFile().section(*SECTION) (hscaffold.core.config.app.file) once, validates it as MockupPrivacy and caches it. Raises SESpecMockupPrivacyUnreadable when the section is missing, unreadable or invalid.
- def visible_text(self, html: str) -> str: the text nodes outside HIDDEN_TAGS and the values of VISIBLE_ATTRIBUTES, in document order, joined by "\n" (html.parser).
- def is_reserved(self, domain: str) -> bool: case-insensitive. True when domain equals or is a sub-domain of a reserved domain, or its last label is a reserved TLD.
- def scan(self, html: str) -> List[PrivacyFinding]: the findings of visible_text(html), in order of appearance.
  - EMAIL for each e-mail address whose domain is not reserved.
  - PHONE for each international number: "+" then 8 to 15 digits, with single spaces, hyphens, dots or brackets allowed between them, whose digits do not start with a fictional prefix.
  - CARD for each run of 13 to 19 digits, with single spaces or hyphens allowed between groups, that passes the Luhn check.
  - The text of a finding is the matched text, stripped.
- Default catalogue in src/hscaffold/conf/app.yaml:
  spec-mockup:
    privacy:
      reserved-domains: [example.com, example.org, example.net]
      reserved-tlds: [test, invalid]
      fictional-phone-prefixes: ["155501"]

### <a id="k18"></a>K18: Headless browser runnable, its factory, the playwright dependency and the CI browser

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K12](#k12), [K13](#k13) | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/mockup/browser/__init__.py`
- `src/hscaffold/module/spec/mockup/browser/browser.py`
- `src/hscaffold/module/spec/mockup/browser/factory/__init__.py`
- `src/hscaffold/module/spec/mockup/browser/factory/factory.py`
- `pyproject.toml`
- `uv.lock`
- `.github/workflows/ci.yml`

**Done when:** After `uv sync` and `uv run playwright install chromium`, `uv run pytest tests/module/spec/mockup/browser -n 2` passes with no skipped test. `uv lock --check` passes. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude "^tests/(harness|ci)/"` pass.

**Brief:**

Implement MockupBrowser, an AsyncRunnable built only by MockupBrowserFactory (AGENT.md Lifecycle, D36). It opens mock-up files from the local file system in a headless Chromium through Playwright for Python. Requests leaving the machine are blocked and named. It collects console errors and failed requests, and removes the browser process whatever happens (REQ-T12-01, UC-F10-03 step 7 and error flow 7c). The tests of K06 in tests/module/spec/mockup/browser/ must pass.

Dependency and CI:
- Add `playwright` to [project].dependencies of pyproject.toml and regenerate uv.lock with `uv lock`. Do both in this task (LV-P0-02), and change nothing else in them.
- The browser is not bundled (REQ-T12-01 criterion 5).
- In .github/workflows/ci.yml, add a step before "Tests" of the main matrix job that runs `uv run playwright install --with-deps chromium`, so that the browser tests run in CI on the three systems. Change no other job.

Rules (AGENT.md):
- Only an AsyncRunnable, one per run, starts a process.
- initialize, run and close take no arguments.
- close is safe after a partial initialize.
- Log DEBUG per file, INFO per render, WARNING per blocked or failed request (the URL is not a secret), and ERROR before raising SESpecMockupBrowserMissing with MISSING_CAUSE and MISSING_ACTION.
- No `Any` or `object` annotations: type the Playwright handles with their classes.

Specifications:
- REQ-T12-01 docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md
- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md (no external URL)

Do not change the tests (TKT-19).

Interface (the tests and the code meet on it): Uses:
- MockupRender of hscaffold.model.module.spec.mockup.render.render (path, console_errors, failed_requests, blocked_requests, is_clean).
- SESpecMockupBrowserMissing of hscaffold.module.spec.mockup.exception (EXIT_CODE ExitCode.USAGE).

1. hscaffold.module.spec.mockup.browser.browser: class MockupBrowser(AsyncRunnable) [hscaffold.core.runnable.asynchronous.AsyncRunnable]
   - TIMEOUT_S: ClassVar[int] = 30
   - LOCAL_SCHEMES: ClassVar[Tuple[str, ...]] = ("file", "data", "about", "blob")
   - MISSING_CAUSE: ClassVar[str] = "No browser found for the capture."
   - MISSING_ACTION: ClassVar[str] = "Run `hscaffold doctor` to see how to install it."
   - def __init__(self, paths: Sequence[Path], executable: Optional[str] = None, logger: Optional[Logger] = None) -> None. Attributes: paths: List[Path], executable: Optional[str], renders: List[MockupRender] = [] until run() ends.
   - async def initialize(self) -> None: starts Playwright (playwright.async_api.async_playwright) and launches headless Chromium, with executable_path=executable when given. Raises SESpecMockupBrowserMissing(MISSING_CAUSE, MISSING_ACTION) when executable is given and does not exist, or when Playwright cannot launch Chromium because it is not installed.
   - async def run(self) -> None: for each path in order, opens path.resolve().as_uri() in a new browser context.
     - Every request whose URL scheme is not in LOCAL_SCHEMES is aborted, and its URL is appended to blocked_requests.
     - Console messages of type "error" and page errors go to console_errors.
     - Failed local requests go to failed_requests (not the aborted ones).
     - It waits for "load" up to TIMEOUT_S. A timeout appends "Timed out after 30 s." to console_errors and goes on to the next path.
     - Appends one MockupRender(path=str(path), ...) per path to renders.
   - async def close(self) -> None: closes the contexts, the browser and Playwright. Safe after a failed or partial initialize, and when called twice.
   - execute() is inherited: initialize, run, then close whatever happens.
2. hscaffold.module.spec.mockup.browser.factory.factory: class MockupBrowserFactory(RunnableFactory[MockupBrowser]) [hscaffold.core.runnable.factory.factory.RunnableFactory]
   - def __init__(self, paths: Sequence[Path], executable: Optional[str] = None, logger: Optional[Logger] = None) -> None
   - def create(self) -> MockupBrowser: a new browser over the paths, not initialised.
3. Dependency: the Python package playwright, in [project].dependencies of pyproject.toml.

### <a id="k21"></a>K21: SpecMockups flow: list, fingerprint, generate, check and write every screen state

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K09](#k09), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20) | [K22](#k22), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/mockup/mockup.py`

**Done when:** With Chromium installed (`uv run playwright install chromium`), `uv run pytest tests/module/spec/mockup -n 2` passes with no skipped test. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude "^tests/(harness|ci)/"` pass.

**Brief:**

Implement SpecMockups, the flow of `hscaffold spec gui mockups`, so that tests/module/spec/mockup/test_mockup.py passes. It covers every TICKET criterion:
- the capability off (BR-F10-01);
- six files for two screens of three states (BR-F10-02);
- a second run that changes nothing;
- a real-looking e-mail address that drops the file, names the state and exits 1 (BR-F10-06);
- the skeleton with the entity's fields as columns (BR-F10-03);
- the meta tags and the whole-or-nothing write (E-F10-03).

Write only the orchestration. Every rule lives in the classes already written:
- ScreenStateReader, MockupSources, MockupFile, PrivacyScan, MockupGeneration, MockupSkeleton and MockupReport;
- MockupBrowser, built only through MockupBrowserFactory.

The agents run in parallel up to the orchestrator's max_agents, with an asyncio.Semaphore inside one asyncio.run. Staging files are removed in a finally. Branch with match/case on MockupOutcome where it applies. Log INFO per mock-up written, kept or failed, WARNING for each failed state and each skipped screen, and DEBUG for decisions. **Never log the HTML or a finding's text.**

Specifications:
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md
- BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md
- BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md
- BR-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md
- BR-F10-06 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md
- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md
- REQ-T12-01 docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md
- Repository layout docs/specs/03-technical/repository-layout.md

Do not change the tests (TKT-19).

Interface (the tests and the code meet on it): Uses:
- ScopeRoots of hscaffold.model.module.lifecycle.root.roots and TerminalConsole of hscaffold.core.terminal.output.console.console.
- ExitCode of hscaffold.core.exception.enums.
- AiToolAdapter of hscaffold.extension.adapter.ai.tool.
- MockupReportFormat and MockupOutcome of hscaffold.model.module.spec.mockup.enums, and MockupResult of hscaffold.model.module.spec.mockup.result.result.
- MockupFile of hscaffold.module.spec.mockup.file.file (SOURCES_META, GENERATED_BY_META, sources(path), staging_path(path)).
- MockupBrowserFactory of hscaffold.module.spec.mockup.browser.factory.factory.
- MockupReport.SKELETON_NOTE of hscaffold.module.spec.mockup.report.report.
- SESpecMockupBrowserMissing of hscaffold.module.spec.mockup.exception.
- Test helper StandInMockupTool(html: str, fail: bool = False) of tests.module.spec.mockup.generation.stand_in_tool.

hscaffold.module.spec.mockup.mockup: class SpecMockups(SpecFlow) [hscaffold.module.spec.flow.SpecFlow]
- COMMAND: ClassVar[str] = "hscaffold spec gui mockups"
- DEFAULT_MOCKUPS: ClassVar[str] = "04-ux/mockups" (below the specifications folder, E-F10-01)
- OFF_MESSAGE: ClassVar[str] = "Mock-ups: off, no graphical interface is declared in harness.yaml."
- def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, screen: Optional[str] = None, state: Optional[str] = None, persona: Optional[str] = None, interface: Optional[str] = None, force: bool = False, report_format: MockupReportFormat = MockupReportFormat.TEXT, adapter: Optional[AiToolAdapter] = None, browser_path: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
- def generated_by(self) -> str: "hscaffold spec gui mockups (hscaffold &lt;engine_version>)"
- def mockups_folder(self, config: HarnessConfig) -> str: config.gui.mockups.folder when set, else "&lt;folder>/" + DEFAULT_MOCKUPS.
- def targets(self, config: HarnessConfig, states: Sequence[ScreenState]) -> Tuple[List[Tuple[Mockup, ScreenState]], List[str]]: the mock-ups to draw and the problems.
  - Keeps the states with has_images, filtered by screen (ID, case-insensitive), state, persona and interface.
  - The interface of a state is the declared one whose screens_owner is the owner's capability (f06 gives F6). Otherwise it is the first one with no screens_owner. When there is none, a problem is reported and the state is skipped.
  - A row with two or more personas gives one Mockup per persona (persona set). A row with one persona gives one Mockup with persona None.
  - Each Mockup is drawn per device of the row. A device the interface does not have gives a problem "&lt;page>:&lt;line>: ...".
  - path = "&lt;mockups_folder>/&lt;owner>/states/" + ("&lt;persona lower>/" when persona) + "&lt;stem>-&lt;state>-&lt;device>.html".
  - sources = MockupSources(root).fingerprint(paths(state, persona, interface.design_tokens)).
- def mockups(self) -> ExitCode:
  1. Reads harness.yaml through _spec_config().
  2. When config.gui is None or not declared: prints OFF_MESSAGE and returns ExitCode.SUCCESS, with nothing written and no browser started.
  3. Executes MockupBrowserFactory([], browser_path).create(). SESpecMockupBrowserMissing propagates (exit 2).
  4. ScreenStateReader(root, folder).states(config.gui.states), then targets().
  5. A mock-up is fresh (KEPT, untouched) when not force, MockupFile.sources(path) equals its sources, and it is not a skeleton while an AI tool is available.
  6. The rest get their HTML.
     - With MockupGeneration.tool_for(config) None, MockupSkeleton renders them (SKELETON).
     - Otherwise MockupGeneration.generate() runs them in parallel, up to config.orchestrator.max_agents (OrchestratorConfig's default when unset). An agent failure gives FAILED with the old file kept.
  7. Each HTML is stamped with MockupFile.stamp(html, sources, generated_by(), skeleton) and written to staging_path(path). All staged files are opened by one MockupBrowser execute(), and PrivacyScan().scan(html) runs on each.
     - A privacy finding gives FAILED, with the message naming the screen, the state and the text. There is no retry, and the old file is kept.
     - An unclean render is generated once more and checked again. If it is still unclean it gives FAILED with the console messages. A skeleton is never retried.
     - A clean one gets MockupFile.write(path) and WRITTEN (or SKELETON).
     - Staging files are always removed.
  8. MockupReport(console).write_results(results, problems, report_format).
  9. Returns ExitCode.FAILURE when any result is FAILED, else ExitCode.SUCCESS. Problems alone do not change the exit code.

### <a id="k22"></a>K22: The spec gui mockups command and its registration

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K10](#k10), [K21](#k21) | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/spec/mockups.py`
- `src/hscaffold/command/spec/spec.py`
- `tests/command/spec/test_spec.py`

**Done when:** `uv run pytest tests/command/spec -n 2` passes. `uv run hscaffold spec gui mockups --help` lists the seven options. `uv run pytest tests/convention -n 2` passes (command-logic, command-line-library) and `uv run mypy src tests --exclude "^tests/(harness|ci)/"` passes.

**Brief:**

Create src/hscaffold/command/spec/mockups.py with SpecMockupsCommand. Its `register()` adds the Typer group `gui`, with the sub-command `mockups`, to the `spec` group. Its `mockups()` method holds no logic (no branch, loop, try, with or comprehension) and calls SpecMockups, as SpecImpactCommand does in command/spec/impact.py (repository layout, AGENT.md: Typer only in command/). In src/hscaffold/command/spec/spec.py, add `SpecMockupsCommand(version=self.version).register(group)` after `RetroCommand().register(group)` in SpecCommand.register, with its import and the docstring updated. Change nothing else in spec.py.

The docstring of `mockups` holds, under Notes:
- the usage `hscaffold spec gui mockups [--screen <ID>] [--state <state>] [--persona <ID>] [--interface <name>] [--force] [--format text|json] [--folder <path>]`;
- the exit codes: 0 when every mock-up is written or kept, or the capability is off; 1 for a failed state or real-looking personal data; 2 for no browser, no usable harness.yaml or a usage error.

The help texts are plain British English.

This ticket waits for T3.37, which holds spec.py, to be done (TKT-16).

Specifications:
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md
- BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md
- Repository layout docs/specs/03-technical/repository-layout.md

Do not change the tests (TKT-19).

Interface (the tests and the code meet on it): Uses:
- SpecMockups of hscaffold.module.spec.mockup.mockup: SpecMockups(roots, engine_version, folder, screen, state, persona, interface, force, report_format).mockups() -> ExitCode, and OFF_MESSAGE.
- MockupReportFormat of hscaffold.model.module.spec.mockup.enums.
- PackageVersion of hscaffold.core.terminal.version.version.

hscaffold.command.spec.mockups: class SpecMockupsCommand(LifecycleCommand) [hscaffold.command.lifecycle.lifecycle.LifecycleCommand]
- NAME: ClassVar[str] = "gui"
- HELP: ClassVar[str] = "Draw the mock-ups of the graphical interfaces."
- MOCKUPS_HELP, SCREEN_HELP, STATE_HELP, PERSONA_HELP, INTERFACE_HELP, FORCE_HELP, FORMAT_HELP, FOLDER_HELP: ClassVar[str]
- def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None (self.version = version or PackageVersion())
- def callback(self) -> Callable[..., None]: returns self.mockups
- def register(self, app: typer.Typer) -> None: group = typer.Typer(name="gui", help=HELP, no_args_is_help=True); group.command(name="mockups", help=MOCKUPS_HELP)(self.mockups); app.add_typer(group, name="gui", help=HELP)
- def mockups(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option("--screen")] = None, state: Annotated[Optional[str], typer.Option("--state")] = None, persona: Annotated[Optional[str], typer.Option("--persona")] = None, interface: Annotated[Optional[str], typer.Option("--interface")] = None, force: Annotated[bool, typer.Option("--force")] = False, report_format: Annotated[MockupReportFormat, typer.Option("--format")] = MockupReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option("--folder")] = None) -> None
  - Holds no logic: code = SpecMockups(self._roots(), self.version.read(), folder, screen, state, persona, interface, force, report_format).mockups(); self._leave(ctx, code)
- hscaffold.command.spec.spec.SpecCommand.register() calls SpecMockupsCommand(version=self.version).register(group) after RetroCommand().register(group), so the full path is `hscaffold spec gui mockups`.

### <a id="k23"></a>K23: READMEs of the specifications module and its models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K12](#k12), [K21](#k21) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/README.md`
- `src/hscaffold/module/spec/.graphify/`
- `src/hscaffold/model/module/spec/README.md`
- `src/hscaffold/model/module/spec/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` print nothing.

**Brief:**

Update the READMEs of src/hscaffold/module/spec and src/hscaffold/model/module/spec for the new mock-up generation (TKT-29, the `readme` skill in .claude/skills/readme/), keeping the root README's shape and every section already there.

In module/spec/README.md describe the package mockup/:
- the flow SpecMockups;
- ScreenStateReader, MockupSources and the fingerprint;
- MockupFile and the meta tags, written whole or not at all;
- PrivacyScan and the reserved domains of conf/app.yaml;
- MockupBrowser and its factory: headless Chromium through Playwright, no network;
- MockupGeneration through the AI coding tool adapter, with read-only tools;
- MockupSkeleton when no AI tool is configured, and MockupReport;
- the SESpecMockupError family with its exit codes;
- the capability off when no interface is declared.

Add them to the Mermaid diagram and to the file tree.

In model/module/spec/README.md describe the models of mockup/: ScreenState, Mockup, MockupResult, MockupRender, MockupPrivacy, PrivacyFinding and the enums.

Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Leave the container READMEs (src/hscaffold, src/hscaffold/module, src/hscaffold/model) alone. They belong to no task.

This ticket waits for T3.37, which holds these two READMEs, to be done (TKT-16).

Link, as relative paths:
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md
- BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md
- BR-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md
- BR-F10-06 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md
- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md
- REQ-T12-01 docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md

### <a id="k24"></a>K24: READMEs of the commands and of conf/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K14](#k14), [K22](#k22) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/`
- `src/hscaffold/conf/README.md`
- `src/hscaffold/conf/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.

**Brief:**

Update the READMEs of src/hscaffold/command and src/hscaffold/conf (TKT-29, the `readme` skill in .claude/skills/readme/), keeping the root README's shape and the sections already there.

In command/README.md:
- add the `gui` group and its `mockups` sub-command, registered by SpecCommand.register() through SpecMockupsCommand in spec/mockups.py;
- give its options --screen, --state, --persona, --interface, --force, --format and --folder, and its exit codes 0, 1 and 2;
- show that it holds no logic and calls SpecMockups;
- add it to the Mermaid diagram, the class table and the file tree.

In conf/README.md:
- add the `spec-mockup.privacy` section of app.yaml (reserved domains and TLDs, fictional phone prefixes);
- add the templates spec/mockup/brief.md (the brief of the generation agent) and spec/mockup/skeleton.html (the skeleton mock-up).

Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Leave the container READMEs alone.

This ticket waits for T3.37, which holds command/README.md, to be done (TKT-16).

Link, as relative paths:
- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md
- BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md
- BR-F10-06 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md
- Repository layout docs/specs/03-technical/repository-layout.md

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the mock-up, screen-state and result models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/spec/mockup/test_enums.py",
      "tests/model/module/spec/mockup/test_mockup.py",
      "tests/model/module/spec/mockup/state/test_state.py",
      "tests/model/module/spec/mockup/result/test_result.py"
    ],
    "brief": "Write the tests for the models of `hscaffold.model.module.spec.mockup`. These are the enums MockupOutcome and MockupReportFormat, plus ScreenState (one row of a screen page's States section), Mockup (one mock-up to draw) and MockupResult (what a run did with one mock-up). The code does not exist yet: write against the interface below and nothing else.\n\nSpecifications:\n- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md (fields path, screen, state, device, persona, sources, generated-by)\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md\n- BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md (a state marked `none: <reason>` has no mock-up)\n- Repository layout docs/specs/03-technical/repository-layout.md\n\nRules (AGENT.md, Tests):\n- Each model gets one `Test<Model>` class with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised, asserting the specific SE exception of each field), test_rejects_unknown_keys and test_round_trip.\n- Also test the properties `ScreenState.stem` and `ScreenState.has_images`.\n- `test_enums.py` holds one TestEnums class that checks every member's value.\n- No `__init__.py` in tests, no unittest.mock, tests named as sentences, exceptions imported from their exception package.\n\nInterface (the tests and the code meet on it): Models of hscaffold.model.module.spec.mockup (src/hscaffold/model/module/spec/mockup/), written to D37:\n- Each model is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True).\n- Every field has Field(description=...) and a @field_validator(<field>, mode=\"before\") named validate_<field>, with no @classmethod. The validator raises the field's own exception, built with (cause, action) like the existing model exceptions.\n- Strings are stripped and empty ones refused. bool is refused where an int is expected. None becomes the default where the field has one.\n- Each SEInvalid<Model>Exception subclasses SEInvalidModelException of hscaffold.core.exception and opens its grouped file, the others follow sorted by name. Each exception package's __init__.py re-exports them in a sorted __all__.\n\n1. hscaffold.model.module.spec.mockup.enums\n   - @unique class MockupOutcome(StrEnum): FAILED = \"failed\", KEPT = \"kept\", SKELETON = \"skeleton\", WRITTEN = \"written\".\n   - @unique class MockupReportFormat(StrEnum): JSON = \"json\", TEXT = \"text\".\n2. hscaffold.model.module.spec.mockup.state.state: class ScreenState(BaseModel), one row of the States section of a screen page (E-F10-02).\n   - LINE_MIN: ClassVar[int] = 1\n   - screen: str, pattern ^S-F[1-9][0-9]*-[0-9]{2,}$ (\"S-F6-01\")\n   - owner: str, pattern ^f[0-9]+$ (\"f06\")\n   - state: str, pattern ^[A-Za-z0-9-]+$\n   - personas: List[str], at least one, each ^U[0-9]+$\n   - entities: List[str] = [], each ^E-F[1-9][0-9]*-[0-9]{2,}$\n   - links: List[str] = []. Each is a relative path with / separators: no leading /, no drive letter, no backslash, no .. segment.\n   - devices: List[str], at least one, each ^[A-Za-z0-9-]+$\n   - images: str = \"generated\". Either \"generated\", or \"none: <reason>\" with a non-empty reason.\n   - page: str, a relative path as for links, ending with \".md\"\n   - line: int >= LINE_MIN\n   - @property stem -> str: the file name of page without \".md\"\n   - @property has_images -> bool: False when images starts with \"none\"\n   - Exceptions: package hscaffold.model.module.spec.mockup.state.exception, file screen_state_exceptions.py. SEInvalidScreenStateException first, then SEScreenStateInvalidDevices, SEScreenStateInvalidEntities, SEScreenStateInvalidImages, SEScreenStateInvalidLine, SEScreenStateInvalidLinks, SEScreenStateInvalidOwner, SEScreenStateInvalidPage, SEScreenStateInvalidPersonas, SEScreenStateInvalidScreen, SEScreenStateInvalidState, each subclassing SEInvalidScreenStateException.\n3. hscaffold.model.module.spec.mockup.mockup: class Mockup(BaseModel), one mock-up to draw (E-F10-03).\n   - path: str, a relative path as above, ending with \".html\"\n   - screen: str (pattern of ScreenState.screen); state: str (pattern of ScreenState.state)\n   - interface: str, ^[A-Za-z0-9-]+$; device: str, ^[A-Za-z0-9-]+$\n   - persona: Optional[str] = None, ^U[0-9]+$\n   - sources: str, ^sha256:[0-9a-f]{64}$\n   - generated_by: str, non-empty\n   - Exceptions: package hscaffold.model.module.spec.mockup.exception, file mockup_exceptions.py. SEInvalidMockupException first, then SEMockupInvalidDevice, SEMockupInvalidGeneratedBy, SEMockupInvalidInterface, SEMockupInvalidPath, SEMockupInvalidPersona, SEMockupInvalidScreen, SEMockupInvalidSources, SEMockupInvalidState.\n4. hscaffold.model.module.spec.mockup.result.result: class MockupResult(BaseModel), what one run did with one mock-up.\n   - path: str, screen: str, state: str, device: str, each non-empty\n   - persona: Optional[str] = None\n   - outcome: MockupOutcome (a member or its value)\n   - message: Optional[str] = None (stripped, empty becomes None)\n   - Exceptions: package hscaffold.model.module.spec.mockup.result.exception, file mockup_result_exceptions.py. SEInvalidMockupResultException first, then SEMockupResultInvalidDevice, SEMockupResultInvalidMessage, SEMockupResultInvalidOutcome, SEMockupResultInvalidPath, SEMockupResultInvalidPersona, SEMockupResultInvalidScreen, SEMockupResultInvalidState.",
    "done_when": "The four files exist and `uv run ruff check` and `uv run ruff format --check` pass on them. `uv run pytest tests/model/module/spec/mockup -n 2` runs and fails only because `hscaffold.model.module.spec.mockup` does not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Models of hscaffold.model.module.spec.mockup (src/hscaffold/model/module/spec/mockup/), written to D37:\n- Each model is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True).\n- Every field has Field(description=...) and a @field_validator(<field>, mode=\"before\") named validate_<field>, with no @classmethod. The validator raises the field's own exception, built with (cause, action) like the existing model exceptions.\n- Strings are stripped and empty ones refused. bool is refused where an int is expected. None becomes the default where the field has one.\n- Each SEInvalid<Model>Exception subclasses SEInvalidModelException of hscaffold.core.exception and opens its grouped file, the others follow sorted by name. Each exception package's __init__.py re-exports them in a sorted __all__.\n\n1. hscaffold.model.module.spec.mockup.enums\n   - @unique class MockupOutcome(StrEnum): FAILED = \"failed\", KEPT = \"kept\", SKELETON = \"skeleton\", WRITTEN = \"written\".\n   - @unique class MockupReportFormat(StrEnum): JSON = \"json\", TEXT = \"text\".\n2. hscaffold.model.module.spec.mockup.state.state: class ScreenState(BaseModel), one row of the States section of a screen page (E-F10-02).\n   - LINE_MIN: ClassVar[int] = 1\n   - screen: str, pattern ^S-F[1-9][0-9]*-[0-9]{2,}$ (\"S-F6-01\")\n   - owner: str, pattern ^f[0-9]+$ (\"f06\")\n   - state: str, pattern ^[A-Za-z0-9-]+$\n   - personas: List[str], at least one, each ^U[0-9]+$\n   - entities: List[str] = [], each ^E-F[1-9][0-9]*-[0-9]{2,}$\n   - links: List[str] = []. Each is a relative path with / separators: no leading /, no drive letter, no backslash, no .. segment.\n   - devices: List[str], at least one, each ^[A-Za-z0-9-]+$\n   - images: str = \"generated\". Either \"generated\", or \"none: <reason>\" with a non-empty reason.\n   - page: str, a relative path as for links, ending with \".md\"\n   - line: int >= LINE_MIN\n   - @property stem -> str: the file name of page without \".md\"\n   - @property has_images -> bool: False when images starts with \"none\"\n   - Exceptions: package hscaffold.model.module.spec.mockup.state.exception, file screen_state_exceptions.py. SEInvalidScreenStateException first, then SEScreenStateInvalidDevices, SEScreenStateInvalidEntities, SEScreenStateInvalidImages, SEScreenStateInvalidLine, SEScreenStateInvalidLinks, SEScreenStateInvalidOwner, SEScreenStateInvalidPage, SEScreenStateInvalidPersonas, SEScreenStateInvalidScreen, SEScreenStateInvalidState, each subclassing SEInvalidScreenStateException.\n3. hscaffold.model.module.spec.mockup.mockup: class Mockup(BaseModel), one mock-up to draw (E-F10-03).\n   - path: str, a relative path as above, ending with \".html\"\n   - screen: str (pattern of ScreenState.screen); state: str (pattern of ScreenState.state)\n   - interface: str, ^[A-Za-z0-9-]+$; device: str, ^[A-Za-z0-9-]+$\n   - persona: Optional[str] = None, ^U[0-9]+$\n   - sources: str, ^sha256:[0-9a-f]{64}$\n   - generated_by: str, non-empty\n   - Exceptions: package hscaffold.model.module.spec.mockup.exception, file mockup_exceptions.py. SEInvalidMockupException first, then SEMockupInvalidDevice, SEMockupInvalidGeneratedBy, SEMockupInvalidInterface, SEMockupInvalidPath, SEMockupInvalidPersona, SEMockupInvalidScreen, SEMockupInvalidSources, SEMockupInvalidState.\n4. hscaffold.model.module.spec.mockup.result.result: class MockupResult(BaseModel), what one run did with one mock-up.\n   - path: str, screen: str, state: str, device: str, each non-empty\n   - persona: Optional[str] = None\n   - outcome: MockupOutcome (a member or its value)\n   - message: Optional[str] = None (stripped, empty becomes None)\n   - Exceptions: package hscaffold.model.module.spec.mockup.result.exception, file mockup_result_exceptions.py. SEInvalidMockupResultException first, then SEMockupResultInvalidDevice, SEMockupResultInvalidMessage, SEMockupResultInvalidOutcome, SEMockupResultInvalidPath, SEMockupResultInvalidPersona, SEMockupResultInvalidScreen, SEMockupResultInvalidState.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the render, privacy catalogue and privacy finding models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/spec/mockup/render/test_render.py",
      "tests/model/module/spec/mockup/privacy/test_privacy.py",
      "tests/model/module/spec/mockup/privacy/test_enums.py",
      "tests/model/module/spec/mockup/privacy/finding/test_finding.py"
    ],
    "brief": "Write the tests for the models MockupRender (what the headless browser saw when it opened one mock-up), MockupPrivacy (the catalogue of reserved test domains and fictional phone prefixes) and PrivacyFinding (one real-looking personal datum), and for the enum PrivacyKind. The code does not exist yet: write against the interface below.\n\nSpecifications:\n- REQ-T12-01 docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md (console errors, failed and blocked requests)\n- BR-F10-06 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md (reserved domains example.com, example.org, example.net, .test, .invalid; e-mail, phone and card patterns)\n- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md\n\nRules (AGENT.md, Tests):\n- One `Test<Model>` class per model with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised, specific SE exception), test_rejects_unknown_keys and test_round_trip.\n- Test `MockupRender.is_clean`.\n- MockupPrivacy is built from the kebab-case keys (`reserved-domains`, `reserved-tlds`, `fictional-phone-prefixes`) and also by field name.\n- `privacy/test_enums.py` holds one TestEnums class.\n- No `__init__.py`, no unittest.mock.\n\nInterface (the tests and the code meet on it): Models of hscaffold.model.module.spec.mockup (src/hscaffold/model/module/spec/mockup/), written to D37:\n- Each model is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True), plus populate_by_name=True where aliases are used.\n- Every field has Field(description=...) and a @field_validator(<field>, mode=\"before\") named validate_<field>, with no @classmethod, raising the field's own exception built with (cause, action).\n- Strings are stripped and empty ones refused. None becomes the default where there is one.\n- Each SEInvalid<Model>Exception subclasses SEInvalidModelException of hscaffold.core.exception and opens its grouped file, the others follow sorted by name. Each exception package's __init__.py re-exports them in a sorted __all__.\n\n1. hscaffold.model.module.spec.mockup.render.render: class MockupRender(BaseModel), what the headless browser saw when it opened one file (REQ-T12-01).\n   - path: str, non-empty\n   - console_errors: List[str] = []\n   - failed_requests: List[str] = []\n   - blocked_requests: List[str] = []\n   - Each list item is a non-empty stripped string, and None becomes [].\n   - @property is_clean -> bool: True when the three lists are empty.\n   - Exceptions: package hscaffold.model.module.spec.mockup.render.exception, file mockup_render_exceptions.py. SEInvalidMockupRenderException first, then SEMockupRenderInvalidBlockedRequests, SEMockupRenderInvalidConsoleErrors, SEMockupRenderInvalidFailedRequests, SEMockupRenderInvalidPath.\n2. hscaffold.model.module.spec.mockup.privacy.enums: @unique class PrivacyKind(StrEnum): CARD = \"card\", EMAIL = \"email\", PHONE = \"phone\".\n3. hscaffold.model.module.spec.mockup.privacy.privacy: class MockupPrivacy(BaseModel), the privacy catalogue read from the section spec-mockup.privacy of src/hscaffold/conf/app.yaml, with D38 kebab-case keys.\n   - model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True)\n   - reserved_domains: List[str] = Field(alias=\"reserved-domains\"). At least one. Each is stripped, lower-cased, and a domain of [a-z0-9-]+ labels with at least one dot.\n   - reserved_tlds: List[str] = Field(alias=\"reserved-tlds\"). At least one. Each is stripped, lower-cased, and one [a-z0-9-]+ label with no dot.\n   - fictional_phone_prefixes: List[str] = Field(default=[], alias=\"fictional-phone-prefixes\"), each a non-empty string of digits only.\n   - Exceptions: package hscaffold.model.module.spec.mockup.privacy.exception, file mockup_privacy_exceptions.py. SEInvalidMockupPrivacyException first, then SEMockupPrivacyInvalidFictionalPhonePrefixes, SEMockupPrivacyInvalidReservedDomains, SEMockupPrivacyInvalidReservedTlds.\n4. hscaffold.model.module.spec.mockup.privacy.finding.finding: class PrivacyFinding(BaseModel), one real-looking personal datum found in the visible text of a mock-up.\n   - kind: PrivacyKind (a member or its value)\n   - text: str, non-empty, stripped\n   - Exceptions: package hscaffold.model.module.spec.mockup.privacy.finding.exception, file privacy_finding_exceptions.py. SEInvalidPrivacyFindingException first, then SEPrivacyFindingInvalidKind, SEPrivacyFindingInvalidText.",
    "done_when": "The four files exist and `uv run ruff check` and `uv run ruff format --check` pass on them. `uv run pytest tests/model/module/spec/mockup/render tests/model/module/spec/mockup/privacy -n 2` runs and fails only because the modules do not exist yet.",
    "interface": "Models of hscaffold.model.module.spec.mockup (src/hscaffold/model/module/spec/mockup/), written to D37:\n- Each model is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True), plus populate_by_name=True where aliases are used.\n- Every field has Field(description=...) and a @field_validator(<field>, mode=\"before\") named validate_<field>, with no @classmethod, raising the field's own exception built with (cause, action).\n- Strings are stripped and empty ones refused. None becomes the default where there is one.\n- Each SEInvalid<Model>Exception subclasses SEInvalidModelException of hscaffold.core.exception and opens its grouped file, the others follow sorted by name. Each exception package's __init__.py re-exports them in a sorted __all__.\n\n1. hscaffold.model.module.spec.mockup.render.render: class MockupRender(BaseModel), what the headless browser saw when it opened one file (REQ-T12-01).\n   - path: str, non-empty\n   - console_errors: List[str] = []\n   - failed_requests: List[str] = []\n   - blocked_requests: List[str] = []\n   - Each list item is a non-empty stripped string, and None becomes [].\n   - @property is_clean -> bool: True when the three lists are empty.\n   - Exceptions: package hscaffold.model.module.spec.mockup.render.exception, file mockup_render_exceptions.py. SEInvalidMockupRenderException first, then SEMockupRenderInvalidBlockedRequests, SEMockupRenderInvalidConsoleErrors, SEMockupRenderInvalidFailedRequests, SEMockupRenderInvalidPath.\n2. hscaffold.model.module.spec.mockup.privacy.enums: @unique class PrivacyKind(StrEnum): CARD = \"card\", EMAIL = \"email\", PHONE = \"phone\".\n3. hscaffold.model.module.spec.mockup.privacy.privacy: class MockupPrivacy(BaseModel), the privacy catalogue read from the section spec-mockup.privacy of src/hscaffold/conf/app.yaml, with D38 kebab-case keys.\n   - model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True)\n   - reserved_domains: List[str] = Field(alias=\"reserved-domains\"). At least one. Each is stripped, lower-cased, and a domain of [a-z0-9-]+ labels with at least one dot.\n   - reserved_tlds: List[str] = Field(alias=\"reserved-tlds\"). At least one. Each is stripped, lower-cased, and one [a-z0-9-]+ label with no dot.\n   - fictional_phone_prefixes: List[str] = Field(default=[], alias=\"fictional-phone-prefixes\"), each a non-empty string of digits only.\n   - Exceptions: package hscaffold.model.module.spec.mockup.privacy.exception, file mockup_privacy_exceptions.py. SEInvalidMockupPrivacyException first, then SEMockupPrivacyInvalidFictionalPhonePrefixes, SEMockupPrivacyInvalidReservedDomains, SEMockupPrivacyInvalidReservedTlds.\n4. hscaffold.model.module.spec.mockup.privacy.finding.finding: class PrivacyFinding(BaseModel), one real-looking personal datum found in the visible text of a mock-up.\n   - kind: PrivacyKind (a member or its value)\n   - text: str, non-empty, stripped\n   - Exceptions: package hscaffold.model.module.spec.mockup.privacy.finding.exception, file privacy_finding_exceptions.py. SEInvalidPrivacyFindingException first, then SEPrivacyFindingInvalidKind, SEPrivacyFindingInvalidText.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the mock-up error family and the screen-state reader",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/mockup/exception/test_mockup_errors.py",
      "tests/module/spec/mockup/state/test_state.py"
    ],
    "brief": "Write the tests for two things. First, the error family of the mock-up module: each class, its base and its EXIT_CODE. Second, ScreenStateReader, which lists the states of every screen page with their personas, entities, devices and images, and names the page and line of a screen it skips (UC-F10-03 main flow step 3 and error flow 3a). Build sample specification folders in tmp_path: screen pages `s-f6-01-*.md` below `02-functional/f06-*/screens/`, with a `## States` table in the column order of the GUI screen template (src/hscaffold/conf/templates/spec/pages/gui-screen.md), and persona and entity pages they link.\n\nCases to cover:\n- Two screens of three states give six ScreenState in path order, with screen, owner, personas, entities, links, devices, images, page and line.\n- A row with `none: <reason>` in Images is read with has_images False.\n- A page with no States section, a row whose state is not in the names given, and a row linking a missing page each give one problem `<page>:<line>: <reason>` and leave that whole screen out, while the other screens are read.\n- A non-UTF-8 page raises SESpecPageUnreadable.\n\nSpecifications:\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md\n- BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md\n- E-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md\n\nRules: one `Test<Subject>` class per file, no `__init__.py`, no unittest.mock, sentence names, specific exceptions.\n\nInterface (the tests and the code meet on it): 1. hscaffold.module.spec.mockup.exception: package src/hscaffold/module/spec/mockup/exception/, file mockup_errors.py, re-exported by __init__.py in a sorted __all__.\n   - class SESpecMockupError(SESpecError) [SESpecError from hscaffold.module.spec.exception], EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE [ExitCode from hscaffold.core.exception.enums]\n   - Then, each subclassing SESpecMockupError and built with (cause: str, action: str) like the other SESpecError classes:\n     - SESpecMockupAgentFailed, EXIT_CODE = ExitCode.FAILURE\n     - SESpecMockupBrowserMissing, EXIT_CODE = ExitCode.USAGE\n     - SESpecMockupPrivacyUnreadable, EXIT_CODE = ExitCode.FAILURE\n     - SESpecMockupRenderFailed, EXIT_CODE = ExitCode.FAILURE\n     - SESpecMockupUnwritable, EXIT_CODE = ExitCode.FAILURE\n2. hscaffold.module.spec.mockup.state.state: class ScreenStateReader.\n   - Uses ScreenState of hscaffold.model.module.spec.mockup.state.state, with the fields screen, owner, state, personas, entities, links, devices, images, page, line and the properties stem and has_images.\n   - SCREEN_PATTERN: ClassVar[str] = r\"^s-f[1-9][0-9]*-[0-9]{2,}-.*\\.md$\"\n   - HEADING: ClassVar[str] = \"## States\"\n   - def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None. root is the project root. folder is the specifications folder relative to root, with / separators.\n   - def states(self, names: Sequence[str]) -> Tuple[List[ScreenState], List[str]]\n     - Reads every file below root/folder whose name matches SCREEN_PATTERN, in sorted path order.\n     - Each data row of the Markdown table under HEADING becomes one ScreenState. The header is State | What it shows | Personas | Entities | Entity states | Devices | Images | Source.\n     - screen: the page ID, the first three dash-separated parts of the file name upper-cased (s-f6-01-x.md gives S-F6-01).\n     - owner: the f<digits> code before the first dash of the nearest parent folder named f<digits>-... (f06-pipeline gives f06).\n     - state: the State cell.\n     - personas: every U<digits> ID of the Personas cell, in order.\n     - entities: every E-F<n>-<nn> ID of the Entities cell.\n     - links: the targets of the Markdown links of the Personas and Entities cells, resolved against the page's folder, relative to root with / separators.\n     - devices: the comma-separated names of the Devices cell.\n     - images: \"generated\", or the cell's \"none: <reason>\".\n     - page: relative to root. line: the 1-based line of the row.\n     - Returns (states, problems). A problem is \"<page>:<line>: <reason>\". Every row of a page is left out when the page has no HEADING (the line of the title), when a row names a state not in names, when a linked page does not exist, or when a row cannot be read into a ScreenState.\n     - Raises SESpecPageUnreadable (hscaffold.module.spec.exception) when a page is not UTF-8.",
    "done_when": "Both files exist and `uv run ruff check` and `uv run ruff format --check` pass on them. `uv run pytest tests/module/spec/mockup/exception tests/module/spec/mockup/state -n 2` runs and fails only because the modules do not exist yet.",
    "interface": "1. hscaffold.module.spec.mockup.exception: package src/hscaffold/module/spec/mockup/exception/, file mockup_errors.py, re-exported by __init__.py in a sorted __all__.\n   - class SESpecMockupError(SESpecError) [SESpecError from hscaffold.module.spec.exception], EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE [ExitCode from hscaffold.core.exception.enums]\n   - Then, each subclassing SESpecMockupError and built with (cause: str, action: str) like the other SESpecError classes:\n     - SESpecMockupAgentFailed, EXIT_CODE = ExitCode.FAILURE\n     - SESpecMockupBrowserMissing, EXIT_CODE = ExitCode.USAGE\n     - SESpecMockupPrivacyUnreadable, EXIT_CODE = ExitCode.FAILURE\n     - SESpecMockupRenderFailed, EXIT_CODE = ExitCode.FAILURE\n     - SESpecMockupUnwritable, EXIT_CODE = ExitCode.FAILURE\n2. hscaffold.module.spec.mockup.state.state: class ScreenStateReader.\n   - Uses ScreenState of hscaffold.model.module.spec.mockup.state.state, with the fields screen, owner, state, personas, entities, links, devices, images, page, line and the properties stem and has_images.\n   - SCREEN_PATTERN: ClassVar[str] = r\"^s-f[1-9][0-9]*-[0-9]{2,}-.*\\.md$\"\n   - HEADING: ClassVar[str] = \"## States\"\n   - def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None. root is the project root. folder is the specifications folder relative to root, with / separators.\n   - def states(self, names: Sequence[str]) -> Tuple[List[ScreenState], List[str]]\n     - Reads every file below root/folder whose name matches SCREEN_PATTERN, in sorted path order.\n     - Each data row of the Markdown table under HEADING becomes one ScreenState. The header is State | What it shows | Personas | Entities | Entity states | Devices | Images | Source.\n     - screen: the page ID, the first three dash-separated parts of the file name upper-cased (s-f6-01-x.md gives S-F6-01).\n     - owner: the f<digits> code before the first dash of the nearest parent folder named f<digits>-... (f06-pipeline gives f06).\n     - state: the State cell.\n     - personas: every U<digits> ID of the Personas cell, in order.\n     - entities: every E-F<n>-<nn> ID of the Entities cell.\n     - links: the targets of the Markdown links of the Personas and Entities cells, resolved against the page's folder, relative to root with / separators.\n     - devices: the comma-separated names of the Devices cell.\n     - images: \"generated\", or the cell's \"none: <reason>\".\n     - page: relative to root. line: the 1-based line of the row.\n     - Returns (states, problems). A problem is \"<page>:<line>: <reason>\". Every row of a page is left out when the page has no HEADING (the line of the title), when a row names a state not in names, when a linked page does not exist, or when a row cannot be read into a ScreenState.\n     - Raises SESpecPageUnreadable (hscaffold.module.spec.exception) when a page is not UTF-8.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the source fingerprint and the mock-up file",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/mockup/source/test_source.py",
      "tests/module/spec/mockup/file/test_file.py"
    ],
    "brief": "Write the tests for two classes. MockupSources lists the sources of one mock-up (screen page, entity pages, persona page, design tokens) and computes their fingerprint (UC-F10-03 step 4, E-F10-03 `sources`). MockupFile reads the fingerprint back from a mock-up, stamps the `<meta>` tags, and writes a mock-up whole or not at all (TICKET criterion 7).\n\nMockupSources cases:\n- The same inputs give the same `sha256:` value.\n- Changing one byte of any source changes it.\n- CRLF and LF copies of a page give the same value.\n- A persona set keeps only that persona's page.\n- Tokens are included when given.\n\nMockupFile cases:\n- sources() of a missing file or of a file with no tag is None.\n- stamp() inserts the three tags after <head>, or adds a <head>, and is idempotent.\n- is_skeleton().\n- staging_path().\n- write() creates the parent folders.\n- Writing the same text twice leaves the bytes and mtime unchanged.\n- A write that cannot be done leaves no file and no temporary file and raises SESpecMockupUnwritable. Make the target a folder, or a path below a file.\n\nSpecifications:\n- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md (postconditions: written whole or not at all, a second run changes no file)\n\nRules: one class per test file, no `__init__.py`, no mocks, real files in tmp_path.\n\nInterface (the tests and the code meet on it): Uses:\n- ScreenState of hscaffold.model.module.spec.mockup.state.state, with the fields page, links (relative to the project root) and personas.\n- SESpecMockupUnwritable of hscaffold.module.spec.mockup.exception, a SESpecError with (cause, action) and EXIT_CODE ExitCode.FAILURE.\n\n1. hscaffold.module.spec.mockup.source.source: class MockupSources\n   - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n   - def paths(self, state: ScreenState, persona: Optional[str], tokens: Optional[str]) -> List[Path]\n     - Returns the absolute paths of the sources of one mock-up, sorted, with no duplicates.\n     - They are: root/state.page; every link of state.links whose file name does not start with \"u\"; and the persona pages of state.links.\n     - Persona pages are links whose file name starts with \"u<digits>-\". When persona is set, only the one starting with persona.lower() + \"-\" is kept. Otherwise all of them are kept.\n     - Also root/tokens when tokens (the interface's design tokens file) is set.\n   - def fingerprint(self, paths: Sequence[Path]) -> str\n     - Returns \"sha256:\" + the hex SHA-256 digest computed over each path, in order of its posix path relative to root.\n     - For each path the digest takes: that relative path in UTF-8, a NUL byte, the file's bytes with \"\\r\\n\" and \"\\r\" turned into \"\\n\" (no bytes for a missing file), and a NUL byte.\n2. hscaffold.module.spec.mockup.file.file: class MockupFile\n   - SOURCES_META: ClassVar[str] = \"hscaffold-sources\"\n   - GENERATED_BY_META: ClassVar[str] = \"hscaffold-generated-by\"\n   - SKELETON_META: ClassVar[str] = \"hscaffold-skeleton\"\n   - STAGING_SUFFIX: ClassVar[str] = \".staging.html\"\n   - def __init__(self, logger: Optional[Logger] = None) -> None\n   - def sources(self, path: Path) -> Optional[str]: the content of <meta name=\"hscaffold-sources\" content=\"...\"> of an existing file. None when the file or the tag is missing, or the file is not UTF-8.\n   - def is_skeleton(self, path: Path) -> bool: True when the file exists and holds <meta name=\"hscaffold-skeleton\" content=\"true\">.\n   - def stamp(self, html: str, sources: str, generated_by: str, skeleton: bool = False) -> str\n     - Removes any previous hscaffold-* meta tag.\n     - Inserts <meta name=\"hscaffold-sources\" content=\"{sources}\">, <meta name=\"hscaffold-generated-by\" content=\"{generated_by}\">, and <meta name=\"hscaffold-skeleton\" content=\"true\"> when skeleton, right after the opening <head ...> tag.\n     - Without a <head>, a <head> holding them is inserted right after the opening <html ...> tag, or at the start.\n     - Values are HTML-escaped. Stamping a stamped text with the same values returns the same text.\n   - def staging_path(self, path: Path) -> Path: path.parent / (\".\" + path.stem + STAGING_SUFFIX)\n   - def write(self, path: Path, html: str) -> None\n     - Writes UTF-8 with \"\\n\" line ends, whole or not at all.\n     - Creates the parent folders, writes a temporary file in the same folder, then os.replace() onto path.\n     - On OSError it removes the temporary file and raises SESpecMockupUnwritable.\n     - When path already holds exactly these bytes it leaves the file untouched.\n   - def remove(self, path: Path) -> None: removes the file if it exists, and does nothing otherwise.",
    "done_when": "Both files exist and `uv run ruff check` and `uv run ruff format --check` pass on them. `uv run pytest tests/module/spec/mockup/source tests/module/spec/mockup/file -n 2` runs and fails only because the modules do not exist yet.",
    "interface": "Uses:\n- ScreenState of hscaffold.model.module.spec.mockup.state.state, with the fields page, links (relative to the project root) and personas.\n- SESpecMockupUnwritable of hscaffold.module.spec.mockup.exception, a SESpecError with (cause, action) and EXIT_CODE ExitCode.FAILURE.\n\n1. hscaffold.module.spec.mockup.source.source: class MockupSources\n   - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n   - def paths(self, state: ScreenState, persona: Optional[str], tokens: Optional[str]) -> List[Path]\n     - Returns the absolute paths of the sources of one mock-up, sorted, with no duplicates.\n     - They are: root/state.page; every link of state.links whose file name does not start with \"u\"; and the persona pages of state.links.\n     - Persona pages are links whose file name starts with \"u<digits>-\". When persona is set, only the one starting with persona.lower() + \"-\" is kept. Otherwise all of them are kept.\n     - Also root/tokens when tokens (the interface's design tokens file) is set.\n   - def fingerprint(self, paths: Sequence[Path]) -> str\n     - Returns \"sha256:\" + the hex SHA-256 digest computed over each path, in order of its posix path relative to root.\n     - For each path the digest takes: that relative path in UTF-8, a NUL byte, the file's bytes with \"\\r\\n\" and \"\\r\" turned into \"\\n\" (no bytes for a missing file), and a NUL byte.\n2. hscaffold.module.spec.mockup.file.file: class MockupFile\n   - SOURCES_META: ClassVar[str] = \"hscaffold-sources\"\n   - GENERATED_BY_META: ClassVar[str] = \"hscaffold-generated-by\"\n   - SKELETON_META: ClassVar[str] = \"hscaffold-skeleton\"\n   - STAGING_SUFFIX: ClassVar[str] = \".staging.html\"\n   - def __init__(self, logger: Optional[Logger] = None) -> None\n   - def sources(self, path: Path) -> Optional[str]: the content of <meta name=\"hscaffold-sources\" content=\"...\"> of an existing file. None when the file or the tag is missing, or the file is not UTF-8.\n   - def is_skeleton(self, path: Path) -> bool: True when the file exists and holds <meta name=\"hscaffold-skeleton\" content=\"true\">.\n   - def stamp(self, html: str, sources: str, generated_by: str, skeleton: bool = False) -> str\n     - Removes any previous hscaffold-* meta tag.\n     - Inserts <meta name=\"hscaffold-sources\" content=\"{sources}\">, <meta name=\"hscaffold-generated-by\" content=\"{generated_by}\">, and <meta name=\"hscaffold-skeleton\" content=\"true\"> when skeleton, right after the opening <head ...> tag.\n     - Without a <head>, a <head> holding them is inserted right after the opening <html ...> tag, or at the start.\n     - Values are HTML-escaped. Stamping a stamped text with the same values returns the same text.\n   - def staging_path(self, path: Path) -> Path: path.parent / (\".\" + path.stem + STAGING_SUFFIX)\n   - def write(self, path: Path, html: str) -> None\n     - Writes UTF-8 with \"\\n\" line ends, whole or not at all.\n     - Creates the parent folders, writes a temporary file in the same folder, then os.replace() onto path.\n     - On OSError it removes the temporary file and raises SESpecMockupUnwritable.\n     - When path already holds exactly these bytes it leaves the file untouched.\n   - def remove(self, path: Path) -> None: removes the file if it exists, and does nothing otherwise.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the privacy scan of the visible text",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/mockup/privacy/test_privacy.py"
    ],
    "brief": "Write the tests for PrivacyScan, which finds real-looking personal data in the visible text of a mock-up (BR-F10-06, TICKET criteria 3 and 4).\n\nCases:\n- `alex@example.test` passes (criterion 4).\n- `jane.doe@acme-corp.com` gives one EMAIL finding with that text (criterion 3).\n- Sub-domains of example.com, example.org and example.net, and the TLDs .test and .invalid, pass.\n- An address hidden in a <script>, <style> or <head> is not visible, but one in an alt, title, placeholder, value or aria-label attribute is.\n- An international phone number that does not start with a fictional prefix gives PHONE, and `+1 555 0123` passes.\n- A 16-digit number passing Luhn (with spaces or hyphens) gives CARD, and one failing Luhn passes.\n- Findings come in order of appearance.\n- Without a catalogue the default one is read from conf/app.yaml (section spec-mockup.privacy).\n- An invalid catalogue section raises SESpecMockupPrivacyUnreadable. Build a MockupPrivacy for the custom cases instead of patching files.\n\nSpecifications:\n- BR-F10-06 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md (error flow 7b)\n\nRules: one TestPrivacyScan class, parametrize the cases of one behaviour, no mocks.\n\nInterface (the tests and the code meet on it): Uses:\n- MockupPrivacy of hscaffold.model.module.spec.mockup.privacy.privacy, with the fields reserved_domains (alias reserved-domains), reserved_tlds (alias reserved-tlds) and fictional_phone_prefixes (alias fictional-phone-prefixes).\n- PrivacyFinding of hscaffold.model.module.spec.mockup.privacy.finding.finding (kind: PrivacyKind, text: str).\n- PrivacyKind of hscaffold.model.module.spec.mockup.privacy.enums (CARD, EMAIL, PHONE).\n- SESpecMockupPrivacyUnreadable of hscaffold.module.spec.mockup.exception.\n\nhscaffold.module.spec.mockup.privacy.privacy: class PrivacyScan\n- SECTION: ClassVar[Tuple[str, str]] = (\"spec-mockup\", \"privacy\")\n- HIDDEN_TAGS: ClassVar[FrozenSet[str]] = frozenset({\"head\", \"script\", \"style\", \"template\", \"noscript\"})\n- VISIBLE_ATTRIBUTES: ClassVar[Tuple[str, ...]] = (\"alt\", \"title\", \"placeholder\", \"value\", \"aria-label\")\n- def __init__(self, catalog: Optional[MockupPrivacy] = None, logger: Optional[Logger] = None) -> None\n- def privacy_catalog(self) -> MockupPrivacy: the catalogue given. Otherwise it reads AppConfigFile().section(*SECTION) (hscaffold.core.config.app.file) once, validates it as MockupPrivacy and caches it. Raises SESpecMockupPrivacyUnreadable when the section is missing, unreadable or invalid.\n- def visible_text(self, html: str) -> str: the text nodes outside HIDDEN_TAGS and the values of VISIBLE_ATTRIBUTES, in document order, joined by \"\\n\" (html.parser).\n- def is_reserved(self, domain: str) -> bool: case-insensitive. True when domain equals or is a sub-domain of a reserved domain, or its last label is a reserved TLD.\n- def scan(self, html: str) -> List[PrivacyFinding]: the findings of visible_text(html), in order of appearance.\n  - EMAIL for each e-mail address whose domain is not reserved.\n  - PHONE for each international number: \"+\" then 8 to 15 digits, with single spaces, hyphens, dots or brackets allowed between them, whose digits do not start with a fictional prefix.\n  - CARD for each run of 13 to 19 digits, with single spaces or hyphens allowed between groups, that passes the Luhn check.\n  - The text of a finding is the matched text, stripped.\n- Default catalogue in src/hscaffold/conf/app.yaml:\n  spec-mockup:\n    privacy:\n      reserved-domains: [example.com, example.org, example.net]\n      reserved-tlds: [test, invalid]\n      fictional-phone-prefixes: [\"155501\"]",
    "done_when": "The file exists and `uv run ruff check` and `uv run ruff format --check` pass on it. `uv run pytest tests/module/spec/mockup/privacy -n 2` runs and fails only because the module does not exist yet.",
    "interface": "Uses:\n- MockupPrivacy of hscaffold.model.module.spec.mockup.privacy.privacy, with the fields reserved_domains (alias reserved-domains), reserved_tlds (alias reserved-tlds) and fictional_phone_prefixes (alias fictional-phone-prefixes).\n- PrivacyFinding of hscaffold.model.module.spec.mockup.privacy.finding.finding (kind: PrivacyKind, text: str).\n- PrivacyKind of hscaffold.model.module.spec.mockup.privacy.enums (CARD, EMAIL, PHONE).\n- SESpecMockupPrivacyUnreadable of hscaffold.module.spec.mockup.exception.\n\nhscaffold.module.spec.mockup.privacy.privacy: class PrivacyScan\n- SECTION: ClassVar[Tuple[str, str]] = (\"spec-mockup\", \"privacy\")\n- HIDDEN_TAGS: ClassVar[FrozenSet[str]] = frozenset({\"head\", \"script\", \"style\", \"template\", \"noscript\"})\n- VISIBLE_ATTRIBUTES: ClassVar[Tuple[str, ...]] = (\"alt\", \"title\", \"placeholder\", \"value\", \"aria-label\")\n- def __init__(self, catalog: Optional[MockupPrivacy] = None, logger: Optional[Logger] = None) -> None\n- def privacy_catalog(self) -> MockupPrivacy: the catalogue given. Otherwise it reads AppConfigFile().section(*SECTION) (hscaffold.core.config.app.file) once, validates it as MockupPrivacy and caches it. Raises SESpecMockupPrivacyUnreadable when the section is missing, unreadable or invalid.\n- def visible_text(self, html: str) -> str: the text nodes outside HIDDEN_TAGS and the values of VISIBLE_ATTRIBUTES, in document order, joined by \"\\n\" (html.parser).\n- def is_reserved(self, domain: str) -> bool: case-insensitive. True when domain equals or is a sub-domain of a reserved domain, or its last label is a reserved TLD.\n- def scan(self, html: str) -> List[PrivacyFinding]: the findings of visible_text(html), in order of appearance.\n  - EMAIL for each e-mail address whose domain is not reserved.\n  - PHONE for each international number: \"+\" then 8 to 15 digits, with single spaces, hyphens, dots or brackets allowed between them, whose digits do not start with a fictional prefix.\n  - CARD for each run of 13 to 19 digits, with single spaces or hyphens allowed between groups, that passes the Luhn check.\n  - The text of a finding is the matched text, stripped.\n- Default catalogue in src/hscaffold/conf/app.yaml:\n  spec-mockup:\n    privacy:\n      reserved-domains: [example.com, example.org, example.net]\n      reserved-tlds: [test, invalid]\n      fictional-phone-prefixes: [\"155501\"]",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the headless browser runnable and its factory",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/mockup/browser/test_browser.py",
      "tests/module/spec/mockup/browser/conftest.py",
      "tests/module/spec/mockup/browser/factory/test_factory.py"
    ],
    "brief": "Write the tests for MockupBrowser, the AsyncRunnable that opens mock-up files in a headless Chromium through Playwright with no network, and for MockupBrowserFactory (REQ-T12-01, UC-F10-03 step 7 and error flow 7c).\n\nCases:\n- A clean local HTML file gives one MockupRender with is_clean True.\n- A file whose script calls console.error or throws gives console_errors.\n- A file that links a remote script or image (https://example.com/x.js) gives that URL in blocked_requests, and the render goes on.\n- A missing local asset gives failed_requests.\n- Several paths give one render each, in order.\n- An executable path that does not exist raises SESpecMockupBrowserMissing with MISSING_CAUSE and MISSING_ACTION, and close() is safe after it.\n- The factory's create() returns a new, not initialised MockupBrowser each time.\n\nRun coroutines with asyncio.run (convention async-test: no async test functions). In conftest.py add a fixture that skips the tests needing Chromium with a clear reason when Playwright's Chromium is not installed. The missing-executable test must not need Chromium.\n\nSpecifications:\n- REQ-T12-01 docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md\n\nRules: AGENT.md Lifecycle (initialize, run, close, execute), no mocks.\n\nInterface (the tests and the code meet on it): Uses:\n- MockupRender of hscaffold.model.module.spec.mockup.render.render (path, console_errors, failed_requests, blocked_requests, is_clean).\n- SESpecMockupBrowserMissing of hscaffold.module.spec.mockup.exception (EXIT_CODE ExitCode.USAGE).\n\n1. hscaffold.module.spec.mockup.browser.browser: class MockupBrowser(AsyncRunnable) [hscaffold.core.runnable.asynchronous.AsyncRunnable]\n   - TIMEOUT_S: ClassVar[int] = 30\n   - LOCAL_SCHEMES: ClassVar[Tuple[str, ...]] = (\"file\", \"data\", \"about\", \"blob\")\n   - MISSING_CAUSE: ClassVar[str] = \"No browser found for the capture.\"\n   - MISSING_ACTION: ClassVar[str] = \"Run `hscaffold doctor` to see how to install it.\"\n   - def __init__(self, paths: Sequence[Path], executable: Optional[str] = None, logger: Optional[Logger] = None) -> None. Attributes: paths: List[Path], executable: Optional[str], renders: List[MockupRender] = [] until run() ends.\n   - async def initialize(self) -> None: starts Playwright (playwright.async_api.async_playwright) and launches headless Chromium, with executable_path=executable when given. Raises SESpecMockupBrowserMissing(MISSING_CAUSE, MISSING_ACTION) when executable is given and does not exist, or when Playwright cannot launch Chromium because it is not installed.\n   - async def run(self) -> None: for each path in order, opens path.resolve().as_uri() in a new browser context.\n     - Every request whose URL scheme is not in LOCAL_SCHEMES is aborted, and its URL is appended to blocked_requests.\n     - Console messages of type \"error\" and page errors go to console_errors.\n     - Failed local requests go to failed_requests (not the aborted ones).\n     - It waits for \"load\" up to TIMEOUT_S. A timeout appends \"Timed out after 30 s.\" to console_errors and goes on to the next path.\n     - Appends one MockupRender(path=str(path), ...) per path to renders.\n   - async def close(self) -> None: closes the contexts, the browser and Playwright. Safe after a failed or partial initialize, and when called twice.\n   - execute() is inherited: initialize, run, then close whatever happens.\n2. hscaffold.module.spec.mockup.browser.factory.factory: class MockupBrowserFactory(RunnableFactory[MockupBrowser]) [hscaffold.core.runnable.factory.factory.RunnableFactory]\n   - def __init__(self, paths: Sequence[Path], executable: Optional[str] = None, logger: Optional[Logger] = None) -> None\n   - def create(self) -> MockupBrowser: a new browser over the paths, not initialised.\n3. Dependency: the Python package playwright, in [project].dependencies of pyproject.toml.",
    "done_when": "The three files exist and `uv run ruff check` and `uv run ruff format --check` pass on them. `uv run pytest tests/module/spec/mockup/browser -n 2` runs and fails only because the modules or the playwright package do not exist yet.",
    "interface": "Uses:\n- MockupRender of hscaffold.model.module.spec.mockup.render.render (path, console_errors, failed_requests, blocked_requests, is_clean).\n- SESpecMockupBrowserMissing of hscaffold.module.spec.mockup.exception (EXIT_CODE ExitCode.USAGE).\n\n1. hscaffold.module.spec.mockup.browser.browser: class MockupBrowser(AsyncRunnable) [hscaffold.core.runnable.asynchronous.AsyncRunnable]\n   - TIMEOUT_S: ClassVar[int] = 30\n   - LOCAL_SCHEMES: ClassVar[Tuple[str, ...]] = (\"file\", \"data\", \"about\", \"blob\")\n   - MISSING_CAUSE: ClassVar[str] = \"No browser found for the capture.\"\n   - MISSING_ACTION: ClassVar[str] = \"Run `hscaffold doctor` to see how to install it.\"\n   - def __init__(self, paths: Sequence[Path], executable: Optional[str] = None, logger: Optional[Logger] = None) -> None. Attributes: paths: List[Path], executable: Optional[str], renders: List[MockupRender] = [] until run() ends.\n   - async def initialize(self) -> None: starts Playwright (playwright.async_api.async_playwright) and launches headless Chromium, with executable_path=executable when given. Raises SESpecMockupBrowserMissing(MISSING_CAUSE, MISSING_ACTION) when executable is given and does not exist, or when Playwright cannot launch Chromium because it is not installed.\n   - async def run(self) -> None: for each path in order, opens path.resolve().as_uri() in a new browser context.\n     - Every request whose URL scheme is not in LOCAL_SCHEMES is aborted, and its URL is appended to blocked_requests.\n     - Console messages of type \"error\" and page errors go to console_errors.\n     - Failed local requests go to failed_requests (not the aborted ones).\n     - It waits for \"load\" up to TIMEOUT_S. A timeout appends \"Timed out after 30 s.\" to console_errors and goes on to the next path.\n     - Appends one MockupRender(path=str(path), ...) per path to renders.\n   - async def close(self) -> None: closes the contexts, the browser and Playwright. Safe after a failed or partial initialize, and when called twice.\n   - execute() is inherited: initialize, run, then close whatever happens.\n2. hscaffold.module.spec.mockup.browser.factory.factory: class MockupBrowserFactory(RunnableFactory[MockupBrowser]) [hscaffold.core.runnable.factory.factory.RunnableFactory]\n   - def __init__(self, paths: Sequence[Path], executable: Optional[str] = None, logger: Optional[Logger] = None) -> None\n   - def create(self) -> MockupBrowser: a new browser over the paths, not initialised.\n3. Dependency: the Python package playwright, in [project].dependencies of pyproject.toml.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the agent generation and the skeleton mock-up, with a stand-in AI tool",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/mockup/generation/test_generation.py",
      "tests/module/spec/mockup/generation/stand_in_tool.py",
      "tests/module/spec/mockup/generation/stand_in_agent.py",
      "tests/module/spec/mockup/skeleton/test_skeleton.py"
    ],
    "brief": "Write the tests for MockupGeneration and MockupSkeleton. MockupGeneration picks the AI coding tool, builds the brief of one mock-up and runs one agent through the AI coding tool adapter that answers its HTML (UC-F10-03 steps 5 and 6, BR-F10-03). MockupSkeleton writes the skeleton mock-up of alternative flow 5a when no AI tool is configured.\n\nAlso write the stand-in AI tool other tests reuse:\n- `stand_in_tool.py` holds StandInMockupTool, a subclass of FakeAiToolAdapter (tests/contract/ai/fake/tool.py). Its headless command runs sys.executable on `stand_in_agent.py` and it is always installed and headless. Read tests/extension/adapter/ai/open/agent/stand_in_tool.py for a model, read-only.\n- `stand_in_agent.py` prints the structured answer the adapter's read_output() reads.\n\nMockupGeneration cases:\n- tool_for() returns the adapter given, else None when ai-tools is empty.\n- brief() fills every placeholder: screen, state, device, persona, interface, language, the source paths, the target path and the answer key.\n- generate() returns the stand-in's HTML.\n- A failing stand-in, or an answer with no `html`, raises SESpecMockupAgentFailed.\n\nMockupSkeleton cases:\n- fields() reads the first column of an entity page's `## Fields` table, backticks stripped. For an entity with name, email and status this gives those three (TICKET criterion 5).\n- render() gives HTML 5 holding the screen, state, device and a table whose columns are those fields with placeholder cells marked data-placeholder=\"true\".\n- It holds no <script> and no http(s) URL.\n\nSpecifications:\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md\n- BR-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md\n- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md\n\nRules:\n- Coroutines run through asyncio.run.\n- One class per file. The stand-in files are helper classes, so each holds one class.\n- No unittest.mock.\n\nInterface (the tests and the code meet on it): Uses:\n- Mockup of hscaffold.model.module.spec.mockup.mockup (path, screen, state, interface, device, persona, sources, generated_by).\n- ScreenState of hscaffold.model.module.spec.mockup.state.state (screen, owner, state, personas, entities, links, devices, images, page, line).\n- SESpecMockupAgentFailed of hscaffold.module.spec.mockup.exception.\n- AiToolAdapter of hscaffold.extension.adapter.ai.tool and AdapterLookup of hscaffold.extension.adapter.lookup.lookup.\n- HarnessConfig of hscaffold.model.core.config.harness.config.config.\n- AgentRunFactory of hscaffold.engine.orchestrator.run.agent.factory.factory and AgentRunRequestBuilder of hscaffold.engine.orchestrator.run.agent.request.\n- AgentKind and AgentStatus of hscaffold.model.extension.adapter.ai.run.enums.\n\n1. hscaffold.module.spec.mockup.generation.generation: class MockupGeneration\n   - TIMEOUT_S: ClassVar[int] = 1800\n   - ANSWER_KEY: ClassVar[str] = \"html\"\n   - TEMPLATE: ClassVar[str] = \"spec/mockup/brief.md\" (below src/hscaffold/conf/templates/)\n   - def __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n   - def tool_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]: the adapter given, else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT), else None (no AI coding tool: skeleton path).\n   - def brief(self, mockup: Mockup, state: ScreenState, sources: Sequence[Path], language: str) -> str\n     - Returns the template filled by TemplateRenderer().fill(path, values) (hscaffold.engine.managed.file.template.template).\n     - Placeholders: {{screen}}, {{state}}, {{device}}, {{persona}} (the persona ID, or \"every persona of the row\" when None), {{interface}}, {{language}}, {{sources}} (one path relative to root per line), {{path}} and {{answer_key}}.\n   - async def generate(self, adapter: AiToolAdapter, mockup: Mockup, brief: str) -> str\n     - Builds the request with AgentRunRequestBuilder().build(task_id, AgentKind.FRONTEND_IMPLEMENTER, brief, str(root), TIMEOUT_S), with its tools replaced by the builder's READ_ONLY_TOOLS. task_id is \"mockup-<screen>-<state>-<device>\", plus \"-<persona>\" when set, lower-cased.\n     - Runs it with AgentRunFactory(adapter, request).create().execute().\n     - Returns the non-empty string under ANSWER_KEY of the structured answer.\n     - Raises SESpecMockupAgentFailed when the result is missing, its status is not AgentStatus.DONE, or the answer holds no non-empty string under ANSWER_KEY. Also when the run raises SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable (hscaffold.engine.orchestrator.run.agent.exception), kept as the cause.\n2. hscaffold.module.spec.mockup.skeleton.skeleton: class MockupSkeleton\n   - TEMPLATE: ClassVar[str] = \"spec/mockup/skeleton.html\" (below src/hscaffold/conf/templates/)\n   - def __init__(self, logger: Optional[Logger] = None) -> None\n   - def fields(self, entity_page: Path) -> List[str]: the first-column values of the table under \"## Fields\" of an entity page, backticks stripped, header row left out. [] when there is no such section.\n   - def render(self, mockup: Mockup, state: ScreenState, fields: Sequence[str], tokens: Optional[str]) -> str\n     - Returns HTML 5 filled from the template, every value HTML-escaped.\n     - The template's placeholders are {{title}} (\"<screen> <state> <device>\"), {{screen}}, {{state}}, {{device}}, {{persona}}, {{tokens}} (the design tokens file, or \"none\"), {{header}} (one <th> per field) and {{cells}} (one <td data-placeholder=\"true\">[field]</td> per field).\n     - No <script>, no external URL. It opens in a browser with no console error.\n3. Test helper tests/module/spec/mockup/generation/stand_in_tool.py: class StandInMockupTool(FakeAiToolAdapter) [tests.contract.ai.fake.tool.FakeAiToolAdapter]\n   - def __init__(self, html: str, fail: bool = False) -> None\n   - Each run of its headless command (sys.executable tests/module/spec/mockup/generation/stand_in_agent.py, the HTML passed through the command's environment) answers {\"status\": \"done\", \"html\": html}. With fail=True it exits non-zero with no answer.\n   - check_available() reports installed and headless.",
    "done_when": "The four files exist and `uv run ruff check` and `uv run ruff format --check` pass on them. `uv run pytest tests/module/spec/mockup/generation tests/module/spec/mockup/skeleton -n 2` runs and fails only because the modules or templates under test do not exist yet.",
    "interface": "Uses:\n- Mockup of hscaffold.model.module.spec.mockup.mockup (path, screen, state, interface, device, persona, sources, generated_by).\n- ScreenState of hscaffold.model.module.spec.mockup.state.state (screen, owner, state, personas, entities, links, devices, images, page, line).\n- SESpecMockupAgentFailed of hscaffold.module.spec.mockup.exception.\n- AiToolAdapter of hscaffold.extension.adapter.ai.tool and AdapterLookup of hscaffold.extension.adapter.lookup.lookup.\n- HarnessConfig of hscaffold.model.core.config.harness.config.config.\n- AgentRunFactory of hscaffold.engine.orchestrator.run.agent.factory.factory and AgentRunRequestBuilder of hscaffold.engine.orchestrator.run.agent.request.\n- AgentKind and AgentStatus of hscaffold.model.extension.adapter.ai.run.enums.\n\n1. hscaffold.module.spec.mockup.generation.generation: class MockupGeneration\n   - TIMEOUT_S: ClassVar[int] = 1800\n   - ANSWER_KEY: ClassVar[str] = \"html\"\n   - TEMPLATE: ClassVar[str] = \"spec/mockup/brief.md\" (below src/hscaffold/conf/templates/)\n   - def __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n   - def tool_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]: the adapter given, else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT), else None (no AI coding tool: skeleton path).\n   - def brief(self, mockup: Mockup, state: ScreenState, sources: Sequence[Path], language: str) -> str\n     - Returns the template filled by TemplateRenderer().fill(path, values) (hscaffold.engine.managed.file.template.template).\n     - Placeholders: {{screen}}, {{state}}, {{device}}, {{persona}} (the persona ID, or \"every persona of the row\" when None), {{interface}}, {{language}}, {{sources}} (one path relative to root per line), {{path}} and {{answer_key}}.\n   - async def generate(self, adapter: AiToolAdapter, mockup: Mockup, brief: str) -> str\n     - Builds the request with AgentRunRequestBuilder().build(task_id, AgentKind.FRONTEND_IMPLEMENTER, brief, str(root), TIMEOUT_S), with its tools replaced by the builder's READ_ONLY_TOOLS. task_id is \"mockup-<screen>-<state>-<device>\", plus \"-<persona>\" when set, lower-cased.\n     - Runs it with AgentRunFactory(adapter, request).create().execute().\n     - Returns the non-empty string under ANSWER_KEY of the structured answer.\n     - Raises SESpecMockupAgentFailed when the result is missing, its status is not AgentStatus.DONE, or the answer holds no non-empty string under ANSWER_KEY. Also when the run raises SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable (hscaffold.engine.orchestrator.run.agent.exception), kept as the cause.\n2. hscaffold.module.spec.mockup.skeleton.skeleton: class MockupSkeleton\n   - TEMPLATE: ClassVar[str] = \"spec/mockup/skeleton.html\" (below src/hscaffold/conf/templates/)\n   - def __init__(self, logger: Optional[Logger] = None) -> None\n   - def fields(self, entity_page: Path) -> List[str]: the first-column values of the table under \"## Fields\" of an entity page, backticks stripped, header row left out. [] when there is no such section.\n   - def render(self, mockup: Mockup, state: ScreenState, fields: Sequence[str], tokens: Optional[str]) -> str\n     - Returns HTML 5 filled from the template, every value HTML-escaped.\n     - The template's placeholders are {{title}} (\"<screen> <state> <device>\"), {{screen}}, {{state}}, {{device}}, {{persona}}, {{tokens}} (the design tokens file, or \"none\"), {{header}} (one <th> per field) and {{cells}} (one <td data-placeholder=\"true\">[field]</td> per field).\n     - No <script>, no external URL. It opens in a browser with no console error.\n3. Test helper tests/module/spec/mockup/generation/stand_in_tool.py: class StandInMockupTool(FakeAiToolAdapter) [tests.contract.ai.fake.tool.FakeAiToolAdapter]\n   - def __init__(self, html: str, fail: bool = False) -> None\n   - Each run of its headless command (sys.executable tests/module/spec/mockup/generation/stand_in_agent.py, the HTML passed through the command's environment) answers {\"status\": \"done\", \"html\": html}. With fail=True it exits non-zero with no answer.\n   - check_available() reports installed and headless.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the mock-up report",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/mockup/report/test_report.py"
    ],
    "brief": "Write the tests for MockupReport, which prints the files written, kept, drawn as skeletons and failed, and the screens skipped (UC-F10-03 step 8, the report of S-F10-01), in text or JSON.\n\nText cases:\n- One `<outcome>  <path>` line per result.\n- A `  <message>` line after a result with a message.\n- One `skipped  <problem>` line per problem.\n- The summary line `Mock-ups: <w> written, <k> kept, <s> skeleton, <f> failed.`\n- SKELETON_NOTE only when there is a skeleton.\n\nJSON case: one object with `mockups` (path, screen, state, device, persona, outcome, message) and `problems`, parsed back with json.loads.\n\nCapture the output through a real TerminalConsole writing to a stream, as the tests of SpecCheck's report do (look at tests/module/spec/check/).\n\nSpecifications:\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md\n- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md\n\nRules: one TestMockupReport class, no mocks.\n\nInterface (the tests and the code meet on it): Uses:\n- MockupResult of hscaffold.model.module.spec.mockup.result.result (path, screen, state, device, persona, outcome, message).\n- MockupOutcome and MockupReportFormat of hscaffold.model.module.spec.mockup.enums.\n- TerminalConsole of hscaffold.core.terminal.output.console.console.\n\nhscaffold.module.spec.mockup.report.report: class MockupReport\n- SKELETON_NOTE: ClassVar[str] = \"An AI coding tool is needed to fill the skeleton mock-ups: add one to ai-tools in harness.yaml.\"\n- def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n- def write_results(self, results: Sequence[MockupResult], problems: Sequence[str], report_format: MockupReportFormat) -> None. Writes through the console, as SpecCheck.write_report and write_json do.\n  - TEXT:\n    - One line \"<outcome value>  <path>\" per result, in order.\n    - For a result with a message, the next line is \"  <message>\".\n    - Then one line \"skipped  <problem>\" per problem.\n    - Then \"Mock-ups: <w> written, <k> kept, <s> skeleton, <f> failed.\"\n    - Then SKELETON_NOTE when s > 0.\n  - JSON: one JSON object {\"mockups\": [{\"path\", \"screen\", \"state\", \"device\", \"persona\", \"outcome\", \"message\"}, ...], \"problems\": [...]}.",
    "done_when": "The file exists and `uv run ruff check` and `uv run ruff format --check` pass on it. `uv run pytest tests/module/spec/mockup/report -n 2` runs and fails only because the module does not exist yet.",
    "interface": "Uses:\n- MockupResult of hscaffold.model.module.spec.mockup.result.result (path, screen, state, device, persona, outcome, message).\n- MockupOutcome and MockupReportFormat of hscaffold.model.module.spec.mockup.enums.\n- TerminalConsole of hscaffold.core.terminal.output.console.console.\n\nhscaffold.module.spec.mockup.report.report: class MockupReport\n- SKELETON_NOTE: ClassVar[str] = \"An AI coding tool is needed to fill the skeleton mock-ups: add one to ai-tools in harness.yaml.\"\n- def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n- def write_results(self, results: Sequence[MockupResult], problems: Sequence[str], report_format: MockupReportFormat) -> None. Writes through the console, as SpecCheck.write_report and write_json do.\n  - TEXT:\n    - One line \"<outcome value>  <path>\" per result, in order.\n    - For a result with a message, the next line is \"  <message>\".\n    - Then one line \"skipped  <problem>\" per problem.\n    - Then \"Mock-ups: <w> written, <k> kept, <s> skeleton, <f> failed.\"\n    - Then SKELETON_NOTE when s > 0.\n  - JSON: one JSON object {\"mockups\": [{\"path\", \"screen\", \"state\", \"device\", \"persona\", \"outcome\", \"message\"}, ...], \"problems\": [...]}.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Acceptance tests of the mock-up flow on a sample project",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/mockup/test_mockup.py",
      "tests/module/spec/mockup/helpers.py",
      "tests/module/spec/mockup/conftest.py"
    ],
    "brief": "Write the acceptance tests of SpecMockups, the flow of `hscaffold spec gui mockups`, on sample projects built in tmp_path. Each sample has a harness.yaml with modules.specs on and a gui section with one web interface and its devices, plus screen pages `s-f6-01-*.md` and `s-f6-02-*.md` with three states each, and the persona and entity pages they link.\n\n- `helpers.py` holds the builder of the sample project. Write harness.yaml as the tests of tests/module/spec/screen/ do.\n- `conftest.py` holds a fixture that skips, with a clear reason, the tests needing Playwright's Chromium when it is not installed.\n- Inject StandInMockupTool from tests/module/spec/mockup/generation/stand_in_tool.py as the adapter. Another task of this same wave writes that helper: import it by the signature pinned below, `StandInMockupTool(html: str, fail: bool = False)`, and do not create or change that file.\n\nOne TestSpecMockups class covers the TICKET criteria:\n1. Two screens of three states give six files at `<specs>/04-ux/mockups/f06/states/<stem>-<state>-<device>.html`, each opening in MockupBrowser with is_clean True, and the exit is SUCCESS.\n2. A second run changes no file (same bytes and mtimes), and every result is KEPT.\n3. A stand-in answering HTML with `jane.doe@acme-corp.com` keeps no file and no staging file, the report names the screen and state, and the exit is FAILURE.\n5. With no adapter and no ai-tools, the skeleton of a screen whose entity has the fields name, email and status shows those columns, and the outcome is SKELETON with the note.\n6. With no gui section, or no interface, OFF_MESSAGE is printed, the exit is SUCCESS and nothing is written. browser_path pointing to a missing file proves no browser is looked for.\n7. Each file carries the hscaffold-sources and hscaffold-generated-by meta tags, and generated_by is \"hscaffold spec gui mockups (hscaffold <version>)\".\n\nAlso cover:\n- A state with `none: <reason>` in Images gets no file.\n- `--force` redraws.\n- A screen filter draws one screen.\n- A page with no States section is reported as `skipped` and the others are drawn.\n- A missing browser (browser_path to a missing file, with an interface declared) raises SESpecMockupBrowserMissing.\n- A persona page change redraws only that persona's mock-ups.\n\nSpecifications:\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md\n- BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md\n- BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md\n- BR-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md\n- BR-F10-06 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md\n- REQ-T12-01 docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md\n\nRules: coroutines through asyncio.run, no mocks, sentence names.\n\nInterface (the tests and the code meet on it): Uses:\n- ScopeRoots of hscaffold.model.module.lifecycle.root.roots and TerminalConsole of hscaffold.core.terminal.output.console.console.\n- ExitCode of hscaffold.core.exception.enums.\n- AiToolAdapter of hscaffold.extension.adapter.ai.tool.\n- MockupReportFormat and MockupOutcome of hscaffold.model.module.spec.mockup.enums, and MockupResult of hscaffold.model.module.spec.mockup.result.result.\n- MockupFile of hscaffold.module.spec.mockup.file.file (SOURCES_META, GENERATED_BY_META, sources(path), staging_path(path)).\n- MockupBrowserFactory of hscaffold.module.spec.mockup.browser.factory.factory.\n- MockupReport.SKELETON_NOTE of hscaffold.module.spec.mockup.report.report.\n- SESpecMockupBrowserMissing of hscaffold.module.spec.mockup.exception.\n- Test helper StandInMockupTool(html: str, fail: bool = False) of tests.module.spec.mockup.generation.stand_in_tool.\n\nhscaffold.module.spec.mockup.mockup: class SpecMockups(SpecFlow) [hscaffold.module.spec.flow.SpecFlow]\n- COMMAND: ClassVar[str] = \"hscaffold spec gui mockups\"\n- DEFAULT_MOCKUPS: ClassVar[str] = \"04-ux/mockups\" (below the specifications folder, E-F10-01)\n- OFF_MESSAGE: ClassVar[str] = \"Mock-ups: off, no graphical interface is declared in harness.yaml.\"\n- def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, screen: Optional[str] = None, state: Optional[str] = None, persona: Optional[str] = None, interface: Optional[str] = None, force: bool = False, report_format: MockupReportFormat = MockupReportFormat.TEXT, adapter: Optional[AiToolAdapter] = None, browser_path: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n- def generated_by(self) -> str: \"hscaffold spec gui mockups (hscaffold <engine_version>)\"\n- def mockups_folder(self, config: HarnessConfig) -> str: config.gui.mockups.folder when set, else \"<folder>/\" + DEFAULT_MOCKUPS.\n- def targets(self, config: HarnessConfig, states: Sequence[ScreenState]) -> Tuple[List[Tuple[Mockup, ScreenState]], List[str]]: the mock-ups to draw and the problems.\n  - Keeps the states with has_images, filtered by screen (ID, case-insensitive), state, persona and interface.\n  - The interface of a state is the declared one whose screens_owner is the owner's capability (f06 gives F6). Otherwise it is the first one with no screens_owner. When there is none, a problem is reported and the state is skipped.\n  - A row with two or more personas gives one Mockup per persona (persona set). A row with one persona gives one Mockup with persona None.\n  - Each Mockup is drawn per device of the row. A device the interface does not have gives a problem \"<page>:<line>: ...\".\n  - path = \"<mockups_folder>/<owner>/states/\" + (\"<persona lower>/\" when persona) + \"<stem>-<state>-<device>.html\".\n  - sources = MockupSources(root).fingerprint(paths(state, persona, interface.design_tokens)).\n- def mockups(self) -> ExitCode:\n  1. Reads harness.yaml through _spec_config().\n  2. When config.gui is None or not declared: prints OFF_MESSAGE and returns ExitCode.SUCCESS, with nothing written and no browser started.\n  3. Executes MockupBrowserFactory([], browser_path).create(). SESpecMockupBrowserMissing propagates (exit 2).\n  4. ScreenStateReader(root, folder).states(config.gui.states), then targets().\n  5. A mock-up is fresh (KEPT, untouched) when not force, MockupFile.sources(path) equals its sources, and it is not a skeleton while an AI tool is available.\n  6. The rest get their HTML.\n     - With MockupGeneration.tool_for(config) None, MockupSkeleton renders them (SKELETON).\n     - Otherwise MockupGeneration.generate() runs them in parallel, up to config.orchestrator.max_agents (OrchestratorConfig's default when unset). An agent failure gives FAILED with the old file kept.\n  7. Each HTML is stamped with MockupFile.stamp(html, sources, generated_by(), skeleton) and written to staging_path(path). All staged files are opened by one MockupBrowser execute(), and PrivacyScan().scan(html) runs on each.\n     - A privacy finding gives FAILED, with the message naming the screen, the state and the text. There is no retry, and the old file is kept.\n     - An unclean render is generated once more and checked again. If it is still unclean it gives FAILED with the console messages. A skeleton is never retried.\n     - A clean one gets MockupFile.write(path) and WRITTEN (or SKELETON).\n     - Staging files are always removed.\n  8. MockupReport(console).write_results(results, problems, report_format).\n  9. Returns ExitCode.FAILURE when any result is FAILED, else ExitCode.SUCCESS. Problems alone do not change the exit code.",
    "done_when": "The three files exist and `uv run ruff check` and `uv run ruff format --check` pass on them. `uv run pytest tests/module/spec/mockup/test_mockup.py -n 2` runs and fails only because `hscaffold.module.spec.mockup.mockup` (or the stand-in helper of the same wave) does not exist yet.",
    "interface": "Uses:\n- ScopeRoots of hscaffold.model.module.lifecycle.root.roots and TerminalConsole of hscaffold.core.terminal.output.console.console.\n- ExitCode of hscaffold.core.exception.enums.\n- AiToolAdapter of hscaffold.extension.adapter.ai.tool.\n- MockupReportFormat and MockupOutcome of hscaffold.model.module.spec.mockup.enums, and MockupResult of hscaffold.model.module.spec.mockup.result.result.\n- MockupFile of hscaffold.module.spec.mockup.file.file (SOURCES_META, GENERATED_BY_META, sources(path), staging_path(path)).\n- MockupBrowserFactory of hscaffold.module.spec.mockup.browser.factory.factory.\n- MockupReport.SKELETON_NOTE of hscaffold.module.spec.mockup.report.report.\n- SESpecMockupBrowserMissing of hscaffold.module.spec.mockup.exception.\n- Test helper StandInMockupTool(html: str, fail: bool = False) of tests.module.spec.mockup.generation.stand_in_tool.\n\nhscaffold.module.spec.mockup.mockup: class SpecMockups(SpecFlow) [hscaffold.module.spec.flow.SpecFlow]\n- COMMAND: ClassVar[str] = \"hscaffold spec gui mockups\"\n- DEFAULT_MOCKUPS: ClassVar[str] = \"04-ux/mockups\" (below the specifications folder, E-F10-01)\n- OFF_MESSAGE: ClassVar[str] = \"Mock-ups: off, no graphical interface is declared in harness.yaml.\"\n- def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, screen: Optional[str] = None, state: Optional[str] = None, persona: Optional[str] = None, interface: Optional[str] = None, force: bool = False, report_format: MockupReportFormat = MockupReportFormat.TEXT, adapter: Optional[AiToolAdapter] = None, browser_path: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n- def generated_by(self) -> str: \"hscaffold spec gui mockups (hscaffold <engine_version>)\"\n- def mockups_folder(self, config: HarnessConfig) -> str: config.gui.mockups.folder when set, else \"<folder>/\" + DEFAULT_MOCKUPS.\n- def targets(self, config: HarnessConfig, states: Sequence[ScreenState]) -> Tuple[List[Tuple[Mockup, ScreenState]], List[str]]: the mock-ups to draw and the problems.\n  - Keeps the states with has_images, filtered by screen (ID, case-insensitive), state, persona and interface.\n  - The interface of a state is the declared one whose screens_owner is the owner's capability (f06 gives F6). Otherwise it is the first one with no screens_owner. When there is none, a problem is reported and the state is skipped.\n  - A row with two or more personas gives one Mockup per persona (persona set). A row with one persona gives one Mockup with persona None.\n  - Each Mockup is drawn per device of the row. A device the interface does not have gives a problem \"<page>:<line>: ...\".\n  - path = \"<mockups_folder>/<owner>/states/\" + (\"<persona lower>/\" when persona) + \"<stem>-<state>-<device>.html\".\n  - sources = MockupSources(root).fingerprint(paths(state, persona, interface.design_tokens)).\n- def mockups(self) -> ExitCode:\n  1. Reads harness.yaml through _spec_config().\n  2. When config.gui is None or not declared: prints OFF_MESSAGE and returns ExitCode.SUCCESS, with nothing written and no browser started.\n  3. Executes MockupBrowserFactory([], browser_path).create(). SESpecMockupBrowserMissing propagates (exit 2).\n  4. ScreenStateReader(root, folder).states(config.gui.states), then targets().\n  5. A mock-up is fresh (KEPT, untouched) when not force, MockupFile.sources(path) equals its sources, and it is not a skeleton while an AI tool is available.\n  6. The rest get their HTML.\n     - With MockupGeneration.tool_for(config) None, MockupSkeleton renders them (SKELETON).\n     - Otherwise MockupGeneration.generate() runs them in parallel, up to config.orchestrator.max_agents (OrchestratorConfig's default when unset). An agent failure gives FAILED with the old file kept.\n  7. Each HTML is stamped with MockupFile.stamp(html, sources, generated_by(), skeleton) and written to staging_path(path). All staged files are opened by one MockupBrowser execute(), and PrivacyScan().scan(html) runs on each.\n     - A privacy finding gives FAILED, with the message naming the screen, the state and the text. There is no retry, and the old file is kept.\n     - An unclean render is generated once more and checked again. If it is still unclean it gives FAILED with the console messages. A skeleton is never retried.\n     - A clean one gets MockupFile.write(path) and WRITTEN (or SKELETON).\n     - Staging files are always removed.\n  8. MockupReport(console).write_results(results, problems, report_format).\n  9. Returns ExitCode.FAILURE when any result is FAILED, else ExitCode.SUCCESS. Problems alone do not change the exit code.",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests of the spec gui mockups command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/spec/mockup/test_command.py"
    ],
    "brief": "Write the tests for the command `hscaffold spec gui mockups`, run through the whole Typer application as tests/command/spec/test_check.py and tests/command/spec/impact/test_command.py do. tests/command/spec/ is at five files, so this file sits in its own sub-folder.\n\nCases:\n- `hscaffold spec gui --help` lists `mockups`.\n- `hscaffold spec gui mockups --help` lists --screen, --state, --persona, --interface, --force, --format and --folder.\n- In a project whose harness.yaml declares no graphical interface, the command prints \"Mock-ups: off, no graphical interface is declared in harness.yaml.\", exits 0 and writes nothing (BR-F10-01, TICKET criterion 6).\n- With an interface declared and no usable browser, the command exits 2. Use a project whose browser cannot be found: drive this through the HscaffoldCommand error guard as other command tests do. If the test cannot point the command at a missing browser without an option, cover the exit code through SESpecMockupBrowserMissing.EXIT_CODE instead.\n- The command class holds no logic: check it calls SpecMockups by running it, not by inspecting it.\n\nSpecifications:\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md (command and options)\n- BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md\n- Repository layout docs/specs/03-technical/repository-layout.md (command/ holds no logic)\n\nRules: one TestSpecMockupsCommand class, no mocks.\n\nInterface (the tests and the code meet on it): Uses:\n- SpecMockups of hscaffold.module.spec.mockup.mockup: SpecMockups(roots, engine_version, folder, screen, state, persona, interface, force, report_format).mockups() -> ExitCode, and OFF_MESSAGE.\n- MockupReportFormat of hscaffold.model.module.spec.mockup.enums.\n- PackageVersion of hscaffold.core.terminal.version.version.\n\nhscaffold.command.spec.mockups: class SpecMockupsCommand(LifecycleCommand) [hscaffold.command.lifecycle.lifecycle.LifecycleCommand]\n- NAME: ClassVar[str] = \"gui\"\n- HELP: ClassVar[str] = \"Draw the mock-ups of the graphical interfaces.\"\n- MOCKUPS_HELP, SCREEN_HELP, STATE_HELP, PERSONA_HELP, INTERFACE_HELP, FORCE_HELP, FORMAT_HELP, FOLDER_HELP: ClassVar[str]\n- def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None (self.version = version or PackageVersion())\n- def callback(self) -> Callable[..., None]: returns self.mockups\n- def register(self, app: typer.Typer) -> None: group = typer.Typer(name=\"gui\", help=HELP, no_args_is_help=True); group.command(name=\"mockups\", help=MOCKUPS_HELP)(self.mockups); app.add_typer(group, name=\"gui\", help=HELP)\n- def mockups(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option(\"--screen\")] = None, state: Annotated[Optional[str], typer.Option(\"--state\")] = None, persona: Annotated[Optional[str], typer.Option(\"--persona\")] = None, interface: Annotated[Optional[str], typer.Option(\"--interface\")] = None, force: Annotated[bool, typer.Option(\"--force\")] = False, report_format: Annotated[MockupReportFormat, typer.Option(\"--format\")] = MockupReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option(\"--folder\")] = None) -> None\n  - Holds no logic: code = SpecMockups(self._roots(), self.version.read(), folder, screen, state, persona, interface, force, report_format).mockups(); self._leave(ctx, code)\n- hscaffold.command.spec.spec.SpecCommand.register() calls SpecMockupsCommand(version=self.version).register(group) after RetroCommand().register(group), so the full path is `hscaffold spec gui mockups`.",
    "done_when": "The file exists and `uv run ruff check` and `uv run ruff format --check` pass on it. `uv run pytest tests/command/spec/mockup -n 2` runs and fails only because the command is not registered yet.",
    "interface": "Uses:\n- SpecMockups of hscaffold.module.spec.mockup.mockup: SpecMockups(roots, engine_version, folder, screen, state, persona, interface, force, report_format).mockups() -> ExitCode, and OFF_MESSAGE.\n- MockupReportFormat of hscaffold.model.module.spec.mockup.enums.\n- PackageVersion of hscaffold.core.terminal.version.version.\n\nhscaffold.command.spec.mockups: class SpecMockupsCommand(LifecycleCommand) [hscaffold.command.lifecycle.lifecycle.LifecycleCommand]\n- NAME: ClassVar[str] = \"gui\"\n- HELP: ClassVar[str] = \"Draw the mock-ups of the graphical interfaces.\"\n- MOCKUPS_HELP, SCREEN_HELP, STATE_HELP, PERSONA_HELP, INTERFACE_HELP, FORCE_HELP, FORMAT_HELP, FOLDER_HELP: ClassVar[str]\n- def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None (self.version = version or PackageVersion())\n- def callback(self) -> Callable[..., None]: returns self.mockups\n- def register(self, app: typer.Typer) -> None: group = typer.Typer(name=\"gui\", help=HELP, no_args_is_help=True); group.command(name=\"mockups\", help=MOCKUPS_HELP)(self.mockups); app.add_typer(group, name=\"gui\", help=HELP)\n- def mockups(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option(\"--screen\")] = None, state: Annotated[Optional[str], typer.Option(\"--state\")] = None, persona: Annotated[Optional[str], typer.Option(\"--persona\")] = None, interface: Annotated[Optional[str], typer.Option(\"--interface\")] = None, force: Annotated[bool, typer.Option(\"--force\")] = False, report_format: Annotated[MockupReportFormat, typer.Option(\"--format\")] = MockupReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option(\"--folder\")] = None) -> None\n  - Holds no logic: code = SpecMockups(self._roots(), self.version.read(), folder, screen, state, persona, interface, force, report_format).mockups(); self._leave(ctx, code)\n- hscaffold.command.spec.spec.SpecCommand.register() calls SpecMockupsCommand(version=self.version).register(group) after RetroCommand().register(group), so the full path is `hscaffold spec gui mockups`.",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Mock-up, screen-state and result models",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/spec/mockup/__init__.py",
      "src/hscaffold/model/module/spec/mockup/enums.py",
      "src/hscaffold/model/module/spec/mockup/mockup.py",
      "src/hscaffold/model/module/spec/mockup/exception/__init__.py",
      "src/hscaffold/model/module/spec/mockup/exception/mockup_exceptions.py",
      "src/hscaffold/model/module/spec/mockup/state/__init__.py",
      "src/hscaffold/model/module/spec/mockup/state/state.py",
      "src/hscaffold/model/module/spec/mockup/state/exception/__init__.py",
      "src/hscaffold/model/module/spec/mockup/state/exception/screen_state_exceptions.py",
      "src/hscaffold/model/module/spec/mockup/result/__init__.py",
      "src/hscaffold/model/module/spec/mockup/result/result.py",
      "src/hscaffold/model/module/spec/mockup/result/exception/__init__.py",
      "src/hscaffold/model/module/spec/mockup/result/exception/mockup_result_exceptions.py"
    ],
    "brief": "Implement the models MockupOutcome, MockupReportFormat, ScreenState, Mockup and MockupResult, with their exceptions, exactly as the interface pins them, so that the tests of K01 in tests/model/module/spec/mockup/ pass.\n\nModels import only hscaffold.model and hscaffold.core.exception, and never log (D37, AGENT.md Models). Every validator has its Google docstring with Args, Returns and Raises. Messages read `Invalid <field>: {value!r}.` then `Must be ...`, one sentence per line, the first with `# noqa: E501`.\n\nSpecifications:\n- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md\n- E-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md\n- BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md\n- Repository layout docs/specs/03-technical/repository-layout.md\n\nDo not change the tests. If one contradicts the interface, report it in blocked_by (TKT-19).\n\nInterface (the tests and the code meet on it): Models of hscaffold.model.module.spec.mockup (src/hscaffold/model/module/spec/mockup/), written to D37:\n- Each model is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True).\n- Every field has Field(description=...) and a @field_validator(<field>, mode=\"before\") named validate_<field>, with no @classmethod. The validator raises the field's own exception, built with (cause, action) like the existing model exceptions.\n- Strings are stripped and empty ones refused. bool is refused where an int is expected. None becomes the default where the field has one.\n- Each SEInvalid<Model>Exception subclasses SEInvalidModelException of hscaffold.core.exception and opens its grouped file, the others follow sorted by name. Each exception package's __init__.py re-exports them in a sorted __all__.\n\n1. hscaffold.model.module.spec.mockup.enums\n   - @unique class MockupOutcome(StrEnum): FAILED = \"failed\", KEPT = \"kept\", SKELETON = \"skeleton\", WRITTEN = \"written\".\n   - @unique class MockupReportFormat(StrEnum): JSON = \"json\", TEXT = \"text\".\n2. hscaffold.model.module.spec.mockup.state.state: class ScreenState(BaseModel), one row of the States section of a screen page (E-F10-02).\n   - LINE_MIN: ClassVar[int] = 1\n   - screen: str, pattern ^S-F[1-9][0-9]*-[0-9]{2,}$ (\"S-F6-01\")\n   - owner: str, pattern ^f[0-9]+$ (\"f06\")\n   - state: str, pattern ^[A-Za-z0-9-]+$\n   - personas: List[str], at least one, each ^U[0-9]+$\n   - entities: List[str] = [], each ^E-F[1-9][0-9]*-[0-9]{2,}$\n   - links: List[str] = []. Each is a relative path with / separators: no leading /, no drive letter, no backslash, no .. segment.\n   - devices: List[str], at least one, each ^[A-Za-z0-9-]+$\n   - images: str = \"generated\". Either \"generated\", or \"none: <reason>\" with a non-empty reason.\n   - page: str, a relative path as for links, ending with \".md\"\n   - line: int >= LINE_MIN\n   - @property stem -> str: the file name of page without \".md\"\n   - @property has_images -> bool: False when images starts with \"none\"\n   - Exceptions: package hscaffold.model.module.spec.mockup.state.exception, file screen_state_exceptions.py. SEInvalidScreenStateException first, then SEScreenStateInvalidDevices, SEScreenStateInvalidEntities, SEScreenStateInvalidImages, SEScreenStateInvalidLine, SEScreenStateInvalidLinks, SEScreenStateInvalidOwner, SEScreenStateInvalidPage, SEScreenStateInvalidPersonas, SEScreenStateInvalidScreen, SEScreenStateInvalidState, each subclassing SEInvalidScreenStateException.\n3. hscaffold.model.module.spec.mockup.mockup: class Mockup(BaseModel), one mock-up to draw (E-F10-03).\n   - path: str, a relative path as above, ending with \".html\"\n   - screen: str (pattern of ScreenState.screen); state: str (pattern of ScreenState.state)\n   - interface: str, ^[A-Za-z0-9-]+$; device: str, ^[A-Za-z0-9-]+$\n   - persona: Optional[str] = None, ^U[0-9]+$\n   - sources: str, ^sha256:[0-9a-f]{64}$\n   - generated_by: str, non-empty\n   - Exceptions: package hscaffold.model.module.spec.mockup.exception, file mockup_exceptions.py. SEInvalidMockupException first, then SEMockupInvalidDevice, SEMockupInvalidGeneratedBy, SEMockupInvalidInterface, SEMockupInvalidPath, SEMockupInvalidPersona, SEMockupInvalidScreen, SEMockupInvalidSources, SEMockupInvalidState.\n4. hscaffold.model.module.spec.mockup.result.result: class MockupResult(BaseModel), what one run did with one mock-up.\n   - path: str, screen: str, state: str, device: str, each non-empty\n   - persona: Optional[str] = None\n   - outcome: MockupOutcome (a member or its value)\n   - message: Optional[str] = None (stripped, empty becomes None)\n   - Exceptions: package hscaffold.model.module.spec.mockup.result.exception, file mockup_result_exceptions.py. SEInvalidMockupResultException first, then SEMockupResultInvalidDevice, SEMockupResultInvalidMessage, SEMockupResultInvalidOutcome, SEMockupResultInvalidPath, SEMockupResultInvalidPersona, SEMockupResultInvalidScreen, SEMockupResultInvalidState.",
    "done_when": "`uv run pytest tests/model/module/spec/mockup/test_enums.py tests/model/module/spec/mockup/test_mockup.py tests/model/module/spec/mockup/state tests/model/module/spec/mockup/result -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"` pass. `uv run ruff check` passes on the files.",
    "interface": "Models of hscaffold.model.module.spec.mockup (src/hscaffold/model/module/spec/mockup/), written to D37:\n- Each model is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True).\n- Every field has Field(description=...) and a @field_validator(<field>, mode=\"before\") named validate_<field>, with no @classmethod. The validator raises the field's own exception, built with (cause, action) like the existing model exceptions.\n- Strings are stripped and empty ones refused. bool is refused where an int is expected. None becomes the default where the field has one.\n- Each SEInvalid<Model>Exception subclasses SEInvalidModelException of hscaffold.core.exception and opens its grouped file, the others follow sorted by name. Each exception package's __init__.py re-exports them in a sorted __all__.\n\n1. hscaffold.model.module.spec.mockup.enums\n   - @unique class MockupOutcome(StrEnum): FAILED = \"failed\", KEPT = \"kept\", SKELETON = \"skeleton\", WRITTEN = \"written\".\n   - @unique class MockupReportFormat(StrEnum): JSON = \"json\", TEXT = \"text\".\n2. hscaffold.model.module.spec.mockup.state.state: class ScreenState(BaseModel), one row of the States section of a screen page (E-F10-02).\n   - LINE_MIN: ClassVar[int] = 1\n   - screen: str, pattern ^S-F[1-9][0-9]*-[0-9]{2,}$ (\"S-F6-01\")\n   - owner: str, pattern ^f[0-9]+$ (\"f06\")\n   - state: str, pattern ^[A-Za-z0-9-]+$\n   - personas: List[str], at least one, each ^U[0-9]+$\n   - entities: List[str] = [], each ^E-F[1-9][0-9]*-[0-9]{2,}$\n   - links: List[str] = []. Each is a relative path with / separators: no leading /, no drive letter, no backslash, no .. segment.\n   - devices: List[str], at least one, each ^[A-Za-z0-9-]+$\n   - images: str = \"generated\". Either \"generated\", or \"none: <reason>\" with a non-empty reason.\n   - page: str, a relative path as for links, ending with \".md\"\n   - line: int >= LINE_MIN\n   - @property stem -> str: the file name of page without \".md\"\n   - @property has_images -> bool: False when images starts with \"none\"\n   - Exceptions: package hscaffold.model.module.spec.mockup.state.exception, file screen_state_exceptions.py. SEInvalidScreenStateException first, then SEScreenStateInvalidDevices, SEScreenStateInvalidEntities, SEScreenStateInvalidImages, SEScreenStateInvalidLine, SEScreenStateInvalidLinks, SEScreenStateInvalidOwner, SEScreenStateInvalidPage, SEScreenStateInvalidPersonas, SEScreenStateInvalidScreen, SEScreenStateInvalidState, each subclassing SEInvalidScreenStateException.\n3. hscaffold.model.module.spec.mockup.mockup: class Mockup(BaseModel), one mock-up to draw (E-F10-03).\n   - path: str, a relative path as above, ending with \".html\"\n   - screen: str (pattern of ScreenState.screen); state: str (pattern of ScreenState.state)\n   - interface: str, ^[A-Za-z0-9-]+$; device: str, ^[A-Za-z0-9-]+$\n   - persona: Optional[str] = None, ^U[0-9]+$\n   - sources: str, ^sha256:[0-9a-f]{64}$\n   - generated_by: str, non-empty\n   - Exceptions: package hscaffold.model.module.spec.mockup.exception, file mockup_exceptions.py. SEInvalidMockupException first, then SEMockupInvalidDevice, SEMockupInvalidGeneratedBy, SEMockupInvalidInterface, SEMockupInvalidPath, SEMockupInvalidPersona, SEMockupInvalidScreen, SEMockupInvalidSources, SEMockupInvalidState.\n4. hscaffold.model.module.spec.mockup.result.result: class MockupResult(BaseModel), what one run did with one mock-up.\n   - path: str, screen: str, state: str, device: str, each non-empty\n   - persona: Optional[str] = None\n   - outcome: MockupOutcome (a member or its value)\n   - message: Optional[str] = None (stripped, empty becomes None)\n   - Exceptions: package hscaffold.model.module.spec.mockup.result.exception, file mockup_result_exceptions.py. SEInvalidMockupResultException first, then SEMockupResultInvalidDevice, SEMockupResultInvalidMessage, SEMockupResultInvalidOutcome, SEMockupResultInvalidPath, SEMockupResultInvalidPersona, SEMockupResultInvalidScreen, SEMockupResultInvalidState.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "Error family of the mock-up module",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/module/spec/mockup/__init__.py",
      "src/hscaffold/module/spec/mockup/exception/__init__.py",
      "src/hscaffold/module/spec/mockup/exception/mockup_errors.py",
      "src/hscaffold/module/spec/mockup/exception/spec_mockup_errors.py"
    ],
    "brief": "Create the package hscaffold.module.spec.mockup (its `__init__.py` only) and its error family in `exception/mockup_errors.py`, re-exported by `exception/__init__.py` in a sorted `__all__`. The base comes first, then the others sorted by name, each with its Google docstring (`Raised when ...`) and its EXIT_CODE under Attributes. Implement only part 1 of the interface. Part 2 (ScreenStateReader) is K15's.\n\nSpecifications:\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md (error flows 5b, 7a, 7b, 7c)\n- REQ-T12-01 docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md (exit code 2 with no browser)\n- Repository layout docs/specs/03-technical/repository-layout.md\n\nAGENT.md Exceptions: grouped in `<domain>_errors.py`, base class first, names starting with SE.\n\nInterface (the tests and the code meet on it): 1. hscaffold.module.spec.mockup.exception: package src/hscaffold/module/spec/mockup/exception/, file mockup_errors.py, re-exported by __init__.py in a sorted __all__.\n   - class SESpecMockupError(SESpecError) [SESpecError from hscaffold.module.spec.exception], EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE [ExitCode from hscaffold.core.exception.enums]\n   - Then, each subclassing SESpecMockupError and built with (cause: str, action: str) like the other SESpecError classes:\n     - SESpecMockupAgentFailed, EXIT_CODE = ExitCode.FAILURE\n     - SESpecMockupBrowserMissing, EXIT_CODE = ExitCode.USAGE\n     - SESpecMockupPrivacyUnreadable, EXIT_CODE = ExitCode.FAILURE\n     - SESpecMockupRenderFailed, EXIT_CODE = ExitCode.FAILURE\n     - SESpecMockupUnwritable, EXIT_CODE = ExitCode.FAILURE\n2. hscaffold.module.spec.mockup.state.state: class ScreenStateReader.\n   - Uses ScreenState of hscaffold.model.module.spec.mockup.state.state, with the fields screen, owner, state, personas, entities, links, devices, images, page, line and the properties stem and has_images.\n   - SCREEN_PATTERN: ClassVar[str] = r\"^s-f[1-9][0-9]*-[0-9]{2,}-.*\\.md$\"\n   - HEADING: ClassVar[str] = \"## States\"\n   - def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None. root is the project root. folder is the specifications folder relative to root, with / separators.\n   - def states(self, names: Sequence[str]) -> Tuple[List[ScreenState], List[str]]\n     - Reads every file below root/folder whose name matches SCREEN_PATTERN, in sorted path order.\n     - Each data row of the Markdown table under HEADING becomes one ScreenState. The header is State | What it shows | Personas | Entities | Entity states | Devices | Images | Source.\n     - screen: the page ID, the first three dash-separated parts of the file name upper-cased (s-f6-01-x.md gives S-F6-01).\n     - owner: the f<digits> code before the first dash of the nearest parent folder named f<digits>-... (f06-pipeline gives f06).\n     - state: the State cell.\n     - personas: every U<digits> ID of the Personas cell, in order.\n     - entities: every E-F<n>-<nn> ID of the Entities cell.\n     - links: the targets of the Markdown links of the Personas and Entities cells, resolved against the page's folder, relative to root with / separators.\n     - devices: the comma-separated names of the Devices cell.\n     - images: \"generated\", or the cell's \"none: <reason>\".\n     - page: relative to root. line: the 1-based line of the row.\n     - Returns (states, problems). A problem is \"<page>:<line>: <reason>\". Every row of a page is left out when the page has no HEADING (the line of the title), when a row names a state not in names, when a linked page does not exist, or when a row cannot be read into a ScreenState.\n     - Raises SESpecPageUnreadable (hscaffold.module.spec.exception) when a page is not UTF-8.",
    "done_when": "`uv run pytest tests/module/spec/mockup/exception -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"` pass.",
    "interface": "1. hscaffold.module.spec.mockup.exception: package src/hscaffold/module/spec/mockup/exception/, file mockup_errors.py, re-exported by __init__.py in a sorted __all__.\n   - class SESpecMockupError(SESpecError) [SESpecError from hscaffold.module.spec.exception], EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE [ExitCode from hscaffold.core.exception.enums]\n   - Then, each subclassing SESpecMockupError and built with (cause: str, action: str) like the other SESpecError classes:\n     - SESpecMockupAgentFailed, EXIT_CODE = ExitCode.FAILURE\n     - SESpecMockupBrowserMissing, EXIT_CODE = ExitCode.USAGE\n     - SESpecMockupPrivacyUnreadable, EXIT_CODE = ExitCode.FAILURE\n     - SESpecMockupRenderFailed, EXIT_CODE = ExitCode.FAILURE\n     - SESpecMockupUnwritable, EXIT_CODE = ExitCode.FAILURE\n2. hscaffold.module.spec.mockup.state.state: class ScreenStateReader.\n   - Uses ScreenState of hscaffold.model.module.spec.mockup.state.state, with the fields screen, owner, state, personas, entities, links, devices, images, page, line and the properties stem and has_images.\n   - SCREEN_PATTERN: ClassVar[str] = r\"^s-f[1-9][0-9]*-[0-9]{2,}-.*\\.md$\"\n   - HEADING: ClassVar[str] = \"## States\"\n   - def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None. root is the project root. folder is the specifications folder relative to root, with / separators.\n   - def states(self, names: Sequence[str]) -> Tuple[List[ScreenState], List[str]]\n     - Reads every file below root/folder whose name matches SCREEN_PATTERN, in sorted path order.\n     - Each data row of the Markdown table under HEADING becomes one ScreenState. The header is State | What it shows | Personas | Entities | Entity states | Devices | Images | Source.\n     - screen: the page ID, the first three dash-separated parts of the file name upper-cased (s-f6-01-x.md gives S-F6-01).\n     - owner: the f<digits> code before the first dash of the nearest parent folder named f<digits>-... (f06-pipeline gives f06).\n     - state: the State cell.\n     - personas: every U<digits> ID of the Personas cell, in order.\n     - entities: every E-F<n>-<nn> ID of the Entities cell.\n     - links: the targets of the Markdown links of the Personas and Entities cells, resolved against the page's folder, relative to root with / separators.\n     - devices: the comma-separated names of the Devices cell.\n     - images: \"generated\", or the cell's \"none: <reason>\".\n     - page: relative to root. line: the 1-based line of the row.\n     - Returns (states, problems). A problem is \"<page>:<line>: <reason>\". Every row of a page is left out when the page has no HEADING (the line of the title), when a row names a state not in names, when a linked page does not exist, or when a row cannot be read into a ScreenState.\n     - Raises SESpecPageUnreadable (hscaffold.module.spec.exception) when a page is not UTF-8.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "Privacy catalogue, agent brief and skeleton templates in conf/",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K07"
    ],
    "files": [
      "src/hscaffold/conf/app.yaml",
      "src/hscaffold/conf/templates/spec/mockup/brief.md",
      "src/hscaffold/conf/templates/spec/mockup/skeleton.html"
    ],
    "brief": "Add the data the mock-up module reads (AGENT.md: YAML only in conf/, Markdown only in conf/templates/<owner>/, kebab-case keys and file names, D38). The tests of K05 (the default privacy catalogue read from app.yaml) and K07 (the brief and skeleton templates filled by the code) rely on this data: read them to see what they expect.\n\n1. In src/hscaffold/conf/app.yaml, add a section `spec-mockup` holding `privacy` with:\n   - reserved-domains: [example.com, example.org, example.net]\n   - reserved-tlds: [test, invalid]\n   - fictional-phone-prefixes: [\"155501\"]\n   These are the reserved domains of BR-F10-06, and the phone prefix is the North American fictional range 555-0100 to 555-0199. Do not touch any other section.\n\n2. src/hscaffold/conf/templates/spec/mockup/brief.md is the brief of the generation agent. Its placeholders are {{screen}}, {{state}}, {{device}}, {{persona}}, {{interface}}, {{language}}, {{sources}}, {{path}} and {{answer_key}}, filled by TemplateRenderer. It tells the agent to:\n   - read the screen page, the entity pages, the persona page and the design tokens listed in {{sources}}, and nothing else;\n   - draw one self-contained HTML 5 file for the state, the device and the persona;\n   - make the columns the entity's fields, read-only where the persona's role may not change them, with labels and sample data in the persona's language, else {{language}} (BR-F10-03);\n   - use fictional data only: e-mail addresses on example.com, example.org, example.net, .test or .invalid, and phone numbers in +1 555 01xx (BR-F10-06);\n   - invent no field, state or persona (BR-F4-04);\n   - put styles in the file, with the tokens as CSS variables;\n   - write no script that reaches the network and no external URL (E-F10-03);\n   - write no file, and answer one JSON object {\"status\": \"done\", \"{{answer_key}}\": \"<the whole HTML>\"}.\n\n3. src/hscaffold/conf/templates/spec/mockup/skeleton.html is the skeleton of alternative flow 5a. It is HTML 5 with <meta charset=\"utf-8\">, <title>{{title}}</title>, a heading with {{screen}} {{state}} {{device}} {{persona}}, the tokens file {{tokens}}, and a <table> with <thead><tr>{{header}}</tr></thead><tbody><tr>{{cells}}</tr></tbody>. It has inline CSS only, no <script> and no external URL. It carries a visible note that an agent is needed to fill the marked placeholders.\n\nCheck how other templates of conf/templates/spec/ are found (TemplateRenderer and the conf paths) so the two files are found the same way. If a test of tests/conf/ lists the sections of app.yaml or the template files, run it.\n\nSpecifications:\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md\n- BR-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md\n- BR-F10-06 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md\n\nDo not change the tests (TKT-19).",
    "done_when": "`uv run python -c \"from hscaffold.core.config.app.file import AppConfigFile; print(AppConfigFile().section('spec-mockup', 'privacy'))\"` prints the three keys. Both template files exist. `uv run pytest tests/convention -n 2` passes (data-placement, kebab-case-files), and `uv run pytest tests/conf -n 2` passes if that folder exists.",
    "interface": "",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "Render, privacy catalogue and privacy finding models",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K11"
    ],
    "files": [
      "src/hscaffold/model/module/spec/mockup/render/__init__.py",
      "src/hscaffold/model/module/spec/mockup/render/render.py",
      "src/hscaffold/model/module/spec/mockup/render/exception/__init__.py",
      "src/hscaffold/model/module/spec/mockup/render/exception/mockup_render_exceptions.py",
      "src/hscaffold/model/module/spec/mockup/privacy/__init__.py",
      "src/hscaffold/model/module/spec/mockup/privacy/enums.py",
      "src/hscaffold/model/module/spec/mockup/privacy/privacy.py",
      "src/hscaffold/model/module/spec/mockup/privacy/exception/__init__.py",
      "src/hscaffold/model/module/spec/mockup/privacy/exception/mockup_privacy_exceptions.py",
      "src/hscaffold/model/module/spec/mockup/privacy/finding/__init__.py",
      "src/hscaffold/model/module/spec/mockup/privacy/finding/finding.py",
      "src/hscaffold/model/module/spec/mockup/privacy/finding/exception/__init__.py",
      "src/hscaffold/model/module/spec/mockup/privacy/finding/exception/privacy_finding_exceptions.py"
    ],
    "brief": "Implement MockupRender, PrivacyKind, MockupPrivacy and PrivacyFinding with their exceptions, as the interface pins them, so that the tests of K02 pass. They sit inside the package hscaffold.model.module.spec.mockup that K11 created: do not change its files.\n\nModels import only hscaffold.model and hscaffold.core.exception, and never log (D37). Google docstrings on every class and validator. Messages follow AGENT.md Messages.\n\nSpecifications:\n- REQ-T12-01 docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md\n- BR-F10-06 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md\n\nDo not change the tests (TKT-19).\n\nInterface (the tests and the code meet on it): Models of hscaffold.model.module.spec.mockup (src/hscaffold/model/module/spec/mockup/), written to D37:\n- Each model is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True), plus populate_by_name=True where aliases are used.\n- Every field has Field(description=...) and a @field_validator(<field>, mode=\"before\") named validate_<field>, with no @classmethod, raising the field's own exception built with (cause, action).\n- Strings are stripped and empty ones refused. None becomes the default where there is one.\n- Each SEInvalid<Model>Exception subclasses SEInvalidModelException of hscaffold.core.exception and opens its grouped file, the others follow sorted by name. Each exception package's __init__.py re-exports them in a sorted __all__.\n\n1. hscaffold.model.module.spec.mockup.render.render: class MockupRender(BaseModel), what the headless browser saw when it opened one file (REQ-T12-01).\n   - path: str, non-empty\n   - console_errors: List[str] = []\n   - failed_requests: List[str] = []\n   - blocked_requests: List[str] = []\n   - Each list item is a non-empty stripped string, and None becomes [].\n   - @property is_clean -> bool: True when the three lists are empty.\n   - Exceptions: package hscaffold.model.module.spec.mockup.render.exception, file mockup_render_exceptions.py. SEInvalidMockupRenderException first, then SEMockupRenderInvalidBlockedRequests, SEMockupRenderInvalidConsoleErrors, SEMockupRenderInvalidFailedRequests, SEMockupRenderInvalidPath.\n2. hscaffold.model.module.spec.mockup.privacy.enums: @unique class PrivacyKind(StrEnum): CARD = \"card\", EMAIL = \"email\", PHONE = \"phone\".\n3. hscaffold.model.module.spec.mockup.privacy.privacy: class MockupPrivacy(BaseModel), the privacy catalogue read from the section spec-mockup.privacy of src/hscaffold/conf/app.yaml, with D38 kebab-case keys.\n   - model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True)\n   - reserved_domains: List[str] = Field(alias=\"reserved-domains\"). At least one. Each is stripped, lower-cased, and a domain of [a-z0-9-]+ labels with at least one dot.\n   - reserved_tlds: List[str] = Field(alias=\"reserved-tlds\"). At least one. Each is stripped, lower-cased, and one [a-z0-9-]+ label with no dot.\n   - fictional_phone_prefixes: List[str] = Field(default=[], alias=\"fictional-phone-prefixes\"), each a non-empty string of digits only.\n   - Exceptions: package hscaffold.model.module.spec.mockup.privacy.exception, file mockup_privacy_exceptions.py. SEInvalidMockupPrivacyException first, then SEMockupPrivacyInvalidFictionalPhonePrefixes, SEMockupPrivacyInvalidReservedDomains, SEMockupPrivacyInvalidReservedTlds.\n4. hscaffold.model.module.spec.mockup.privacy.finding.finding: class PrivacyFinding(BaseModel), one real-looking personal datum found in the visible text of a mock-up.\n   - kind: PrivacyKind (a member or its value)\n   - text: str, non-empty, stripped\n   - Exceptions: package hscaffold.model.module.spec.mockup.privacy.finding.exception, file privacy_finding_exceptions.py. SEInvalidPrivacyFindingException first, then SEPrivacyFindingInvalidKind, SEPrivacyFindingInvalidText.",
    "done_when": "`uv run pytest tests/model/module/spec/mockup -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"` pass.",
    "interface": "Models of hscaffold.model.module.spec.mockup (src/hscaffold/model/module/spec/mockup/), written to D37:\n- Each model is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True), plus populate_by_name=True where aliases are used.\n- Every field has Field(description=...) and a @field_validator(<field>, mode=\"before\") named validate_<field>, with no @classmethod, raising the field's own exception built with (cause, action).\n- Strings are stripped and empty ones refused. None becomes the default where there is one.\n- Each SEInvalid<Model>Exception subclasses SEInvalidModelException of hscaffold.core.exception and opens its grouped file, the others follow sorted by name. Each exception package's __init__.py re-exports them in a sorted __all__.\n\n1. hscaffold.model.module.spec.mockup.render.render: class MockupRender(BaseModel), what the headless browser saw when it opened one file (REQ-T12-01).\n   - path: str, non-empty\n   - console_errors: List[str] = []\n   - failed_requests: List[str] = []\n   - blocked_requests: List[str] = []\n   - Each list item is a non-empty stripped string, and None becomes [].\n   - @property is_clean -> bool: True when the three lists are empty.\n   - Exceptions: package hscaffold.model.module.spec.mockup.render.exception, file mockup_render_exceptions.py. SEInvalidMockupRenderException first, then SEMockupRenderInvalidBlockedRequests, SEMockupRenderInvalidConsoleErrors, SEMockupRenderInvalidFailedRequests, SEMockupRenderInvalidPath.\n2. hscaffold.model.module.spec.mockup.privacy.enums: @unique class PrivacyKind(StrEnum): CARD = \"card\", EMAIL = \"email\", PHONE = \"phone\".\n3. hscaffold.model.module.spec.mockup.privacy.privacy: class MockupPrivacy(BaseModel), the privacy catalogue read from the section spec-mockup.privacy of src/hscaffold/conf/app.yaml, with D38 kebab-case keys.\n   - model_config = ConfigDict(extra=\"forbid\", frozen=True, populate_by_name=True)\n   - reserved_domains: List[str] = Field(alias=\"reserved-domains\"). At least one. Each is stripped, lower-cased, and a domain of [a-z0-9-]+ labels with at least one dot.\n   - reserved_tlds: List[str] = Field(alias=\"reserved-tlds\"). At least one. Each is stripped, lower-cased, and one [a-z0-9-]+ label with no dot.\n   - fictional_phone_prefixes: List[str] = Field(default=[], alias=\"fictional-phone-prefixes\"), each a non-empty string of digits only.\n   - Exceptions: package hscaffold.model.module.spec.mockup.privacy.exception, file mockup_privacy_exceptions.py. SEInvalidMockupPrivacyException first, then SEMockupPrivacyInvalidFictionalPhonePrefixes, SEMockupPrivacyInvalidReservedDomains, SEMockupPrivacyInvalidReservedTlds.\n4. hscaffold.model.module.spec.mockup.privacy.finding.finding: class PrivacyFinding(BaseModel), one real-looking personal datum found in the visible text of a mock-up.\n   - kind: PrivacyKind (a member or its value)\n   - text: str, non-empty, stripped\n   - Exceptions: package hscaffold.model.module.spec.mockup.privacy.finding.exception, file privacy_finding_exceptions.py. SEInvalidPrivacyFindingException first, then SEPrivacyFindingInvalidKind, SEPrivacyFindingInvalidText.",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "Screen-state reader of the screen pages",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K11",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/spec/mockup/state/__init__.py",
      "src/hscaffold/module/spec/mockup/state/state.py"
    ],
    "brief": "Implement ScreenStateReader (part 2 of the interface) so that tests/module/spec/mockup/state/test_state.py passes. It lists the states of every screen page with their personas, entities, devices and images, and names the page and line of a screen it skips (UC-F10-03 step 3, error flow 3a). Part 1, the error family, is already written by K13: import it, do not change it.\n\nRules (AGENT.md):\n- Logging through self.logger with lazy arguments: DEBUG for decisions, WARNING for each skipped screen, ERROR before a raise.\n- Open files with encoding=\"utf-8\".\n- Google docstrings, banners, sync before async, no module-level code, typing from `typing`, no `|` unions.\n\nSpecifications:\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md\n- BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md\n- E-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md\n- The GUI screen template src/hscaffold/conf/templates/spec/pages/gui-screen.md (the column order)\n\nDo not change the tests (TKT-19).\n\nInterface (the tests and the code meet on it): 1. hscaffold.module.spec.mockup.exception: package src/hscaffold/module/spec/mockup/exception/, file mockup_errors.py, re-exported by __init__.py in a sorted __all__.\n   - class SESpecMockupError(SESpecError) [SESpecError from hscaffold.module.spec.exception], EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE [ExitCode from hscaffold.core.exception.enums]\n   - Then, each subclassing SESpecMockupError and built with (cause: str, action: str) like the other SESpecError classes:\n     - SESpecMockupAgentFailed, EXIT_CODE = ExitCode.FAILURE\n     - SESpecMockupBrowserMissing, EXIT_CODE = ExitCode.USAGE\n     - SESpecMockupPrivacyUnreadable, EXIT_CODE = ExitCode.FAILURE\n     - SESpecMockupRenderFailed, EXIT_CODE = ExitCode.FAILURE\n     - SESpecMockupUnwritable, EXIT_CODE = ExitCode.FAILURE\n2. hscaffold.module.spec.mockup.state.state: class ScreenStateReader.\n   - Uses ScreenState of hscaffold.model.module.spec.mockup.state.state, with the fields screen, owner, state, personas, entities, links, devices, images, page, line and the properties stem and has_images.\n   - SCREEN_PATTERN: ClassVar[str] = r\"^s-f[1-9][0-9]*-[0-9]{2,}-.*\\.md$\"\n   - HEADING: ClassVar[str] = \"## States\"\n   - def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None. root is the project root. folder is the specifications folder relative to root, with / separators.\n   - def states(self, names: Sequence[str]) -> Tuple[List[ScreenState], List[str]]\n     - Reads every file below root/folder whose name matches SCREEN_PATTERN, in sorted path order.\n     - Each data row of the Markdown table under HEADING becomes one ScreenState. The header is State | What it shows | Personas | Entities | Entity states | Devices | Images | Source.\n     - screen: the page ID, the first three dash-separated parts of the file name upper-cased (s-f6-01-x.md gives S-F6-01).\n     - owner: the f<digits> code before the first dash of the nearest parent folder named f<digits>-... (f06-pipeline gives f06).\n     - state: the State cell.\n     - personas: every U<digits> ID of the Personas cell, in order.\n     - entities: every E-F<n>-<nn> ID of the Entities cell.\n     - links: the targets of the Markdown links of the Personas and Entities cells, resolved against the page's folder, relative to root with / separators.\n     - devices: the comma-separated names of the Devices cell.\n     - images: \"generated\", or the cell's \"none: <reason>\".\n     - page: relative to root. line: the 1-based line of the row.\n     - Returns (states, problems). A problem is \"<page>:<line>: <reason>\". Every row of a page is left out when the page has no HEADING (the line of the title), when a row names a state not in names, when a linked page does not exist, or when a row cannot be read into a ScreenState.\n     - Raises SESpecPageUnreadable (hscaffold.module.spec.exception) when a page is not UTF-8.",
    "done_when": "`uv run pytest tests/module/spec/mockup/state tests/module/spec/mockup/exception -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"` pass.",
    "interface": "1. hscaffold.module.spec.mockup.exception: package src/hscaffold/module/spec/mockup/exception/, file mockup_errors.py, re-exported by __init__.py in a sorted __all__.\n   - class SESpecMockupError(SESpecError) [SESpecError from hscaffold.module.spec.exception], EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE [ExitCode from hscaffold.core.exception.enums]\n   - Then, each subclassing SESpecMockupError and built with (cause: str, action: str) like the other SESpecError classes:\n     - SESpecMockupAgentFailed, EXIT_CODE = ExitCode.FAILURE\n     - SESpecMockupBrowserMissing, EXIT_CODE = ExitCode.USAGE\n     - SESpecMockupPrivacyUnreadable, EXIT_CODE = ExitCode.FAILURE\n     - SESpecMockupRenderFailed, EXIT_CODE = ExitCode.FAILURE\n     - SESpecMockupUnwritable, EXIT_CODE = ExitCode.FAILURE\n2. hscaffold.module.spec.mockup.state.state: class ScreenStateReader.\n   - Uses ScreenState of hscaffold.model.module.spec.mockup.state.state, with the fields screen, owner, state, personas, entities, links, devices, images, page, line and the properties stem and has_images.\n   - SCREEN_PATTERN: ClassVar[str] = r\"^s-f[1-9][0-9]*-[0-9]{2,}-.*\\.md$\"\n   - HEADING: ClassVar[str] = \"## States\"\n   - def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None. root is the project root. folder is the specifications folder relative to root, with / separators.\n   - def states(self, names: Sequence[str]) -> Tuple[List[ScreenState], List[str]]\n     - Reads every file below root/folder whose name matches SCREEN_PATTERN, in sorted path order.\n     - Each data row of the Markdown table under HEADING becomes one ScreenState. The header is State | What it shows | Personas | Entities | Entity states | Devices | Images | Source.\n     - screen: the page ID, the first three dash-separated parts of the file name upper-cased (s-f6-01-x.md gives S-F6-01).\n     - owner: the f<digits> code before the first dash of the nearest parent folder named f<digits>-... (f06-pipeline gives f06).\n     - state: the State cell.\n     - personas: every U<digits> ID of the Personas cell, in order.\n     - entities: every E-F<n>-<nn> ID of the Entities cell.\n     - links: the targets of the Markdown links of the Personas and Entities cells, resolved against the page's folder, relative to root with / separators.\n     - devices: the comma-separated names of the Devices cell.\n     - images: \"generated\", or the cell's \"none: <reason>\".\n     - page: relative to root. line: the 1-based line of the row.\n     - Returns (states, problems). A problem is \"<page>:<line>: <reason>\". Every row of a page is left out when the page has no HEADING (the line of the title), when a row names a state not in names, when a linked page does not exist, or when a row cannot be read into a ScreenState.\n     - Raises SESpecPageUnreadable (hscaffold.module.spec.exception) when a page is not UTF-8.",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "Source fingerprint and mock-up file",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K11",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/spec/mockup/source/__init__.py",
      "src/hscaffold/module/spec/mockup/source/source.py",
      "src/hscaffold/module/spec/mockup/file/__init__.py",
      "src/hscaffold/module/spec/mockup/file/file.py"
    ],
    "brief": "Implement two classes so that tests/module/spec/mockup/source/ and tests/module/spec/mockup/file/ pass:\n- MockupSources lists the sources of one mock-up and computes their fingerprint. The same bytes give the same value on Windows, macOS and Linux, because line ends are normalised.\n- MockupFile reads the fingerprint back from a file, stamps the `<meta>` tags, and writes a mock-up whole or not at all: a temporary file in the same folder, then os.replace. Writing identical bytes leaves the file untouched, so a second run changes no file (TICKET criteria 2 and 7).\n\nOne class per file, one entity per folder. MockupFile is the one class for every operation on a mock-up file. Parse meta tags with html.parser or a precise regex, never by hand-splitting. Log at DEBUG for decisions, INFO for each file written, ERROR before raising SESpecMockupUnwritable, with the OSError kept as the cause. Open files with encoding=\"utf-8\".\n\nSpecifications:\n- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md\n\nDo not change the tests (TKT-19).\n\nInterface (the tests and the code meet on it): Uses:\n- ScreenState of hscaffold.model.module.spec.mockup.state.state, with the fields page, links (relative to the project root) and personas.\n- SESpecMockupUnwritable of hscaffold.module.spec.mockup.exception, a SESpecError with (cause, action) and EXIT_CODE ExitCode.FAILURE.\n\n1. hscaffold.module.spec.mockup.source.source: class MockupSources\n   - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n   - def paths(self, state: ScreenState, persona: Optional[str], tokens: Optional[str]) -> List[Path]\n     - Returns the absolute paths of the sources of one mock-up, sorted, with no duplicates.\n     - They are: root/state.page; every link of state.links whose file name does not start with \"u\"; and the persona pages of state.links.\n     - Persona pages are links whose file name starts with \"u<digits>-\". When persona is set, only the one starting with persona.lower() + \"-\" is kept. Otherwise all of them are kept.\n     - Also root/tokens when tokens (the interface's design tokens file) is set.\n   - def fingerprint(self, paths: Sequence[Path]) -> str\n     - Returns \"sha256:\" + the hex SHA-256 digest computed over each path, in order of its posix path relative to root.\n     - For each path the digest takes: that relative path in UTF-8, a NUL byte, the file's bytes with \"\\r\\n\" and \"\\r\" turned into \"\\n\" (no bytes for a missing file), and a NUL byte.\n2. hscaffold.module.spec.mockup.file.file: class MockupFile\n   - SOURCES_META: ClassVar[str] = \"hscaffold-sources\"\n   - GENERATED_BY_META: ClassVar[str] = \"hscaffold-generated-by\"\n   - SKELETON_META: ClassVar[str] = \"hscaffold-skeleton\"\n   - STAGING_SUFFIX: ClassVar[str] = \".staging.html\"\n   - def __init__(self, logger: Optional[Logger] = None) -> None\n   - def sources(self, path: Path) -> Optional[str]: the content of <meta name=\"hscaffold-sources\" content=\"...\"> of an existing file. None when the file or the tag is missing, or the file is not UTF-8.\n   - def is_skeleton(self, path: Path) -> bool: True when the file exists and holds <meta name=\"hscaffold-skeleton\" content=\"true\">.\n   - def stamp(self, html: str, sources: str, generated_by: str, skeleton: bool = False) -> str\n     - Removes any previous hscaffold-* meta tag.\n     - Inserts <meta name=\"hscaffold-sources\" content=\"{sources}\">, <meta name=\"hscaffold-generated-by\" content=\"{generated_by}\">, and <meta name=\"hscaffold-skeleton\" content=\"true\"> when skeleton, right after the opening <head ...> tag.\n     - Without a <head>, a <head> holding them is inserted right after the opening <html ...> tag, or at the start.\n     - Values are HTML-escaped. Stamping a stamped text with the same values returns the same text.\n   - def staging_path(self, path: Path) -> Path: path.parent / (\".\" + path.stem + STAGING_SUFFIX)\n   - def write(self, path: Path, html: str) -> None\n     - Writes UTF-8 with \"\\n\" line ends, whole or not at all.\n     - Creates the parent folders, writes a temporary file in the same folder, then os.replace() onto path.\n     - On OSError it removes the temporary file and raises SESpecMockupUnwritable.\n     - When path already holds exactly these bytes it leaves the file untouched.\n   - def remove(self, path: Path) -> None: removes the file if it exists, and does nothing otherwise.",
    "done_when": "`uv run pytest tests/module/spec/mockup/source tests/module/spec/mockup/file -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"` pass.",
    "interface": "Uses:\n- ScreenState of hscaffold.model.module.spec.mockup.state.state, with the fields page, links (relative to the project root) and personas.\n- SESpecMockupUnwritable of hscaffold.module.spec.mockup.exception, a SESpecError with (cause, action) and EXIT_CODE ExitCode.FAILURE.\n\n1. hscaffold.module.spec.mockup.source.source: class MockupSources\n   - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n   - def paths(self, state: ScreenState, persona: Optional[str], tokens: Optional[str]) -> List[Path]\n     - Returns the absolute paths of the sources of one mock-up, sorted, with no duplicates.\n     - They are: root/state.page; every link of state.links whose file name does not start with \"u\"; and the persona pages of state.links.\n     - Persona pages are links whose file name starts with \"u<digits>-\". When persona is set, only the one starting with persona.lower() + \"-\" is kept. Otherwise all of them are kept.\n     - Also root/tokens when tokens (the interface's design tokens file) is set.\n   - def fingerprint(self, paths: Sequence[Path]) -> str\n     - Returns \"sha256:\" + the hex SHA-256 digest computed over each path, in order of its posix path relative to root.\n     - For each path the digest takes: that relative path in UTF-8, a NUL byte, the file's bytes with \"\\r\\n\" and \"\\r\" turned into \"\\n\" (no bytes for a missing file), and a NUL byte.\n2. hscaffold.module.spec.mockup.file.file: class MockupFile\n   - SOURCES_META: ClassVar[str] = \"hscaffold-sources\"\n   - GENERATED_BY_META: ClassVar[str] = \"hscaffold-generated-by\"\n   - SKELETON_META: ClassVar[str] = \"hscaffold-skeleton\"\n   - STAGING_SUFFIX: ClassVar[str] = \".staging.html\"\n   - def __init__(self, logger: Optional[Logger] = None) -> None\n   - def sources(self, path: Path) -> Optional[str]: the content of <meta name=\"hscaffold-sources\" content=\"...\"> of an existing file. None when the file or the tag is missing, or the file is not UTF-8.\n   - def is_skeleton(self, path: Path) -> bool: True when the file exists and holds <meta name=\"hscaffold-skeleton\" content=\"true\">.\n   - def stamp(self, html: str, sources: str, generated_by: str, skeleton: bool = False) -> str\n     - Removes any previous hscaffold-* meta tag.\n     - Inserts <meta name=\"hscaffold-sources\" content=\"{sources}\">, <meta name=\"hscaffold-generated-by\" content=\"{generated_by}\">, and <meta name=\"hscaffold-skeleton\" content=\"true\"> when skeleton, right after the opening <head ...> tag.\n     - Without a <head>, a <head> holding them is inserted right after the opening <html ...> tag, or at the start.\n     - Values are HTML-escaped. Stamping a stamped text with the same values returns the same text.\n   - def staging_path(self, path: Path) -> Path: path.parent / (\".\" + path.stem + STAGING_SUFFIX)\n   - def write(self, path: Path, html: str) -> None\n     - Writes UTF-8 with \"\\n\" line ends, whole or not at all.\n     - Creates the parent folders, writes a temporary file in the same folder, then os.replace() onto path.\n     - On OSError it removes the temporary file and raises SESpecMockupUnwritable.\n     - When path already holds exactly these bytes it leaves the file untouched.\n   - def remove(self, path: Path) -> None: removes the file if it exists, and does nothing otherwise.",
    "wave": 3
  },
  {
    "id": "K19",
    "title": "Agent generation of a mock-up and the skeleton mock-up",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K11",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/spec/mockup/generation/__init__.py",
      "src/hscaffold/module/spec/mockup/generation/generation.py",
      "src/hscaffold/module/spec/mockup/skeleton/__init__.py",
      "src/hscaffold/module/spec/mockup/skeleton/skeleton.py"
    ],
    "brief": "Implement MockupGeneration and MockupSkeleton so that tests/module/spec/mockup/generation/ and tests/module/spec/mockup/skeleton/ pass.\n- MockupGeneration picks the AI coding tool of the project and fills the brief template conf/templates/spec/mockup/brief.md (written by K14). It runs one agent through AgentRunFactory with read-only tools, and returns the HTML of the structured answer. The engine, not the agent, writes the file (UC-F10-03 steps 5 and 6, AI involvement; REQ-T06-02 through the adapter).\n- MockupSkeleton reads the fields of an entity page and fills conf/templates/spec/mockup/skeleton.html for alternative flow 5a.\n\nFollow TicketAgent (src/hscaffold/module/ticket/agent/agent.py) for how an agent run is built and read.\n\n**Never log the brief, the prompt or the HTML**: log the task id, the adapter and the status only. Log ERROR before raising SESpecMockupAgentFailed, with the cause kept. Runnables are only built through their factory.\n\nSpecifications:\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md\n- BR-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md\n- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md\n\nDo not change the tests or the stand-in tool (TKT-19).\n\nInterface (the tests and the code meet on it): Uses:\n- Mockup of hscaffold.model.module.spec.mockup.mockup (path, screen, state, interface, device, persona, sources, generated_by).\n- ScreenState of hscaffold.model.module.spec.mockup.state.state (screen, owner, state, personas, entities, links, devices, images, page, line).\n- SESpecMockupAgentFailed of hscaffold.module.spec.mockup.exception.\n- AiToolAdapter of hscaffold.extension.adapter.ai.tool and AdapterLookup of hscaffold.extension.adapter.lookup.lookup.\n- HarnessConfig of hscaffold.model.core.config.harness.config.config.\n- AgentRunFactory of hscaffold.engine.orchestrator.run.agent.factory.factory and AgentRunRequestBuilder of hscaffold.engine.orchestrator.run.agent.request.\n- AgentKind and AgentStatus of hscaffold.model.extension.adapter.ai.run.enums.\n\n1. hscaffold.module.spec.mockup.generation.generation: class MockupGeneration\n   - TIMEOUT_S: ClassVar[int] = 1800\n   - ANSWER_KEY: ClassVar[str] = \"html\"\n   - TEMPLATE: ClassVar[str] = \"spec/mockup/brief.md\" (below src/hscaffold/conf/templates/)\n   - def __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n   - def tool_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]: the adapter given, else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT), else None (no AI coding tool: skeleton path).\n   - def brief(self, mockup: Mockup, state: ScreenState, sources: Sequence[Path], language: str) -> str\n     - Returns the template filled by TemplateRenderer().fill(path, values) (hscaffold.engine.managed.file.template.template).\n     - Placeholders: {{screen}}, {{state}}, {{device}}, {{persona}} (the persona ID, or \"every persona of the row\" when None), {{interface}}, {{language}}, {{sources}} (one path relative to root per line), {{path}} and {{answer_key}}.\n   - async def generate(self, adapter: AiToolAdapter, mockup: Mockup, brief: str) -> str\n     - Builds the request with AgentRunRequestBuilder().build(task_id, AgentKind.FRONTEND_IMPLEMENTER, brief, str(root), TIMEOUT_S), with its tools replaced by the builder's READ_ONLY_TOOLS. task_id is \"mockup-<screen>-<state>-<device>\", plus \"-<persona>\" when set, lower-cased.\n     - Runs it with AgentRunFactory(adapter, request).create().execute().\n     - Returns the non-empty string under ANSWER_KEY of the structured answer.\n     - Raises SESpecMockupAgentFailed when the result is missing, its status is not AgentStatus.DONE, or the answer holds no non-empty string under ANSWER_KEY. Also when the run raises SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable (hscaffold.engine.orchestrator.run.agent.exception), kept as the cause.\n2. hscaffold.module.spec.mockup.skeleton.skeleton: class MockupSkeleton\n   - TEMPLATE: ClassVar[str] = \"spec/mockup/skeleton.html\" (below src/hscaffold/conf/templates/)\n   - def __init__(self, logger: Optional[Logger] = None) -> None\n   - def fields(self, entity_page: Path) -> List[str]: the first-column values of the table under \"## Fields\" of an entity page, backticks stripped, header row left out. [] when there is no such section.\n   - def render(self, mockup: Mockup, state: ScreenState, fields: Sequence[str], tokens: Optional[str]) -> str\n     - Returns HTML 5 filled from the template, every value HTML-escaped.\n     - The template's placeholders are {{title}} (\"<screen> <state> <device>\"), {{screen}}, {{state}}, {{device}}, {{persona}}, {{tokens}} (the design tokens file, or \"none\"), {{header}} (one <th> per field) and {{cells}} (one <td data-placeholder=\"true\">[field]</td> per field).\n     - No <script>, no external URL. It opens in a browser with no console error.\n3. Test helper tests/module/spec/mockup/generation/stand_in_tool.py: class StandInMockupTool(FakeAiToolAdapter) [tests.contract.ai.fake.tool.FakeAiToolAdapter]\n   - def __init__(self, html: str, fail: bool = False) -> None\n   - Each run of its headless command (sys.executable tests/module/spec/mockup/generation/stand_in_agent.py, the HTML passed through the command's environment) answers {\"status\": \"done\", \"html\": html}. With fail=True it exits non-zero with no answer.\n   - check_available() reports installed and headless.",
    "done_when": "`uv run pytest tests/module/spec/mockup/generation tests/module/spec/mockup/skeleton -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"` pass.",
    "interface": "Uses:\n- Mockup of hscaffold.model.module.spec.mockup.mockup (path, screen, state, interface, device, persona, sources, generated_by).\n- ScreenState of hscaffold.model.module.spec.mockup.state.state (screen, owner, state, personas, entities, links, devices, images, page, line).\n- SESpecMockupAgentFailed of hscaffold.module.spec.mockup.exception.\n- AiToolAdapter of hscaffold.extension.adapter.ai.tool and AdapterLookup of hscaffold.extension.adapter.lookup.lookup.\n- HarnessConfig of hscaffold.model.core.config.harness.config.config.\n- AgentRunFactory of hscaffold.engine.orchestrator.run.agent.factory.factory and AgentRunRequestBuilder of hscaffold.engine.orchestrator.run.agent.request.\n- AgentKind and AgentStatus of hscaffold.model.extension.adapter.ai.run.enums.\n\n1. hscaffold.module.spec.mockup.generation.generation: class MockupGeneration\n   - TIMEOUT_S: ClassVar[int] = 1800\n   - ANSWER_KEY: ClassVar[str] = \"html\"\n   - TEMPLATE: ClassVar[str] = \"spec/mockup/brief.md\" (below src/hscaffold/conf/templates/)\n   - def __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n   - def tool_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]: the adapter given, else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT), else None (no AI coding tool: skeleton path).\n   - def brief(self, mockup: Mockup, state: ScreenState, sources: Sequence[Path], language: str) -> str\n     - Returns the template filled by TemplateRenderer().fill(path, values) (hscaffold.engine.managed.file.template.template).\n     - Placeholders: {{screen}}, {{state}}, {{device}}, {{persona}} (the persona ID, or \"every persona of the row\" when None), {{interface}}, {{language}}, {{sources}} (one path relative to root per line), {{path}} and {{answer_key}}.\n   - async def generate(self, adapter: AiToolAdapter, mockup: Mockup, brief: str) -> str\n     - Builds the request with AgentRunRequestBuilder().build(task_id, AgentKind.FRONTEND_IMPLEMENTER, brief, str(root), TIMEOUT_S), with its tools replaced by the builder's READ_ONLY_TOOLS. task_id is \"mockup-<screen>-<state>-<device>\", plus \"-<persona>\" when set, lower-cased.\n     - Runs it with AgentRunFactory(adapter, request).create().execute().\n     - Returns the non-empty string under ANSWER_KEY of the structured answer.\n     - Raises SESpecMockupAgentFailed when the result is missing, its status is not AgentStatus.DONE, or the answer holds no non-empty string under ANSWER_KEY. Also when the run raises SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable (hscaffold.engine.orchestrator.run.agent.exception), kept as the cause.\n2. hscaffold.module.spec.mockup.skeleton.skeleton: class MockupSkeleton\n   - TEMPLATE: ClassVar[str] = \"spec/mockup/skeleton.html\" (below src/hscaffold/conf/templates/)\n   - def __init__(self, logger: Optional[Logger] = None) -> None\n   - def fields(self, entity_page: Path) -> List[str]: the first-column values of the table under \"## Fields\" of an entity page, backticks stripped, header row left out. [] when there is no such section.\n   - def render(self, mockup: Mockup, state: ScreenState, fields: Sequence[str], tokens: Optional[str]) -> str\n     - Returns HTML 5 filled from the template, every value HTML-escaped.\n     - The template's placeholders are {{title}} (\"<screen> <state> <device>\"), {{screen}}, {{state}}, {{device}}, {{persona}}, {{tokens}} (the design tokens file, or \"none\"), {{header}} (one <th> per field) and {{cells}} (one <td data-placeholder=\"true\">[field]</td> per field).\n     - No <script>, no external URL. It opens in a browser with no console error.\n3. Test helper tests/module/spec/mockup/generation/stand_in_tool.py: class StandInMockupTool(FakeAiToolAdapter) [tests.contract.ai.fake.tool.FakeAiToolAdapter]\n   - def __init__(self, html: str, fail: bool = False) -> None\n   - Each run of its headless command (sys.executable tests/module/spec/mockup/generation/stand_in_agent.py, the HTML passed through the command's environment) answers {\"status\": \"done\", \"html\": html}. With fail=True it exits non-zero with no answer.\n   - check_available() reports installed and headless.",
    "wave": 3
  },
  {
    "id": "K20",
    "title": "Mock-up report",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/spec/mockup/report/__init__.py",
      "src/hscaffold/module/spec/mockup/report/report.py"
    ],
    "brief": "Implement MockupReport so that tests/module/spec/mockup/report/test_report.py passes. It prints the files written, kept, drawn as skeletons and failed, the screens skipped, and the summary line, in text or JSON (UC-F10-03 step 8, the report of S-F10-01).\n\nWrite through TerminalConsole the way SpecCheck.write_report and write_json do (src/hscaffold/module/spec/check/check.py). Never use print. Log at INFO what was reported (the counts).\n\nSpecifications:\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md\n- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md\n\nDo not change the tests (TKT-19).\n\nInterface (the tests and the code meet on it): Uses:\n- MockupResult of hscaffold.model.module.spec.mockup.result.result (path, screen, state, device, persona, outcome, message).\n- MockupOutcome and MockupReportFormat of hscaffold.model.module.spec.mockup.enums.\n- TerminalConsole of hscaffold.core.terminal.output.console.console.\n\nhscaffold.module.spec.mockup.report.report: class MockupReport\n- SKELETON_NOTE: ClassVar[str] = \"An AI coding tool is needed to fill the skeleton mock-ups: add one to ai-tools in harness.yaml.\"\n- def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n- def write_results(self, results: Sequence[MockupResult], problems: Sequence[str], report_format: MockupReportFormat) -> None. Writes through the console, as SpecCheck.write_report and write_json do.\n  - TEXT:\n    - One line \"<outcome value>  <path>\" per result, in order.\n    - For a result with a message, the next line is \"  <message>\".\n    - Then one line \"skipped  <problem>\" per problem.\n    - Then \"Mock-ups: <w> written, <k> kept, <s> skeleton, <f> failed.\"\n    - Then SKELETON_NOTE when s > 0.\n  - JSON: one JSON object {\"mockups\": [{\"path\", \"screen\", \"state\", \"device\", \"persona\", \"outcome\", \"message\"}, ...], \"problems\": [...]}.",
    "done_when": "`uv run pytest tests/module/spec/mockup/report -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"` pass.",
    "interface": "Uses:\n- MockupResult of hscaffold.model.module.spec.mockup.result.result (path, screen, state, device, persona, outcome, message).\n- MockupOutcome and MockupReportFormat of hscaffold.model.module.spec.mockup.enums.\n- TerminalConsole of hscaffold.core.terminal.output.console.console.\n\nhscaffold.module.spec.mockup.report.report: class MockupReport\n- SKELETON_NOTE: ClassVar[str] = \"An AI coding tool is needed to fill the skeleton mock-ups: add one to ai-tools in harness.yaml.\"\n- def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n- def write_results(self, results: Sequence[MockupResult], problems: Sequence[str], report_format: MockupReportFormat) -> None. Writes through the console, as SpecCheck.write_report and write_json do.\n  - TEXT:\n    - One line \"<outcome value>  <path>\" per result, in order.\n    - For a result with a message, the next line is \"  <message>\".\n    - Then one line \"skipped  <problem>\" per problem.\n    - Then \"Mock-ups: <w> written, <k> kept, <s> skeleton, <f> failed.\"\n    - Then SKELETON_NOTE when s > 0.\n  - JSON: one JSON object {\"mockups\": [{\"path\", \"screen\", \"state\", \"device\", \"persona\", \"outcome\", \"message\"}, ...], \"problems\": [...]}.",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "Privacy scan of the visible text",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K12",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/spec/mockup/privacy/__init__.py",
      "src/hscaffold/module/spec/mockup/privacy/privacy.py"
    ],
    "brief": "Implement PrivacyScan so that tests/module/spec/mockup/privacy/test_privacy.py passes. It extracts the visible text of a mock-up and finds the e-mail addresses on real domains, the international phone numbers outside the fictional prefixes, and the card numbers passing Luhn (BR-F10-06, UC-F10-03 error flow 7b, TICKET criteria 3 and 4).\n\nThe reserved domains come from the `spec-mockup.privacy` section of conf/app.yaml (written by K14), read through AppConfigFile and validated as MockupPrivacy. Never hard-code them. The regular expressions are ClassVar constants.\n\n**Never log the text found**: log the kind and the count only (AGENT.md: never log a typed value).\n\nOther rules (AGENT.md):\n- ERROR before raising SESpecMockupPrivacyUnreadable, with the cause kept.\n- Google docstrings, no module-level code.\n\nSpecifications:\n- BR-F10-06 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md\n\nDo not change the tests (TKT-19).\n\nInterface (the tests and the code meet on it): Uses:\n- MockupPrivacy of hscaffold.model.module.spec.mockup.privacy.privacy, with the fields reserved_domains (alias reserved-domains), reserved_tlds (alias reserved-tlds) and fictional_phone_prefixes (alias fictional-phone-prefixes).\n- PrivacyFinding of hscaffold.model.module.spec.mockup.privacy.finding.finding (kind: PrivacyKind, text: str).\n- PrivacyKind of hscaffold.model.module.spec.mockup.privacy.enums (CARD, EMAIL, PHONE).\n- SESpecMockupPrivacyUnreadable of hscaffold.module.spec.mockup.exception.\n\nhscaffold.module.spec.mockup.privacy.privacy: class PrivacyScan\n- SECTION: ClassVar[Tuple[str, str]] = (\"spec-mockup\", \"privacy\")\n- HIDDEN_TAGS: ClassVar[FrozenSet[str]] = frozenset({\"head\", \"script\", \"style\", \"template\", \"noscript\"})\n- VISIBLE_ATTRIBUTES: ClassVar[Tuple[str, ...]] = (\"alt\", \"title\", \"placeholder\", \"value\", \"aria-label\")\n- def __init__(self, catalog: Optional[MockupPrivacy] = None, logger: Optional[Logger] = None) -> None\n- def privacy_catalog(self) -> MockupPrivacy: the catalogue given. Otherwise it reads AppConfigFile().section(*SECTION) (hscaffold.core.config.app.file) once, validates it as MockupPrivacy and caches it. Raises SESpecMockupPrivacyUnreadable when the section is missing, unreadable or invalid.\n- def visible_text(self, html: str) -> str: the text nodes outside HIDDEN_TAGS and the values of VISIBLE_ATTRIBUTES, in document order, joined by \"\\n\" (html.parser).\n- def is_reserved(self, domain: str) -> bool: case-insensitive. True when domain equals or is a sub-domain of a reserved domain, or its last label is a reserved TLD.\n- def scan(self, html: str) -> List[PrivacyFinding]: the findings of visible_text(html), in order of appearance.\n  - EMAIL for each e-mail address whose domain is not reserved.\n  - PHONE for each international number: \"+\" then 8 to 15 digits, with single spaces, hyphens, dots or brackets allowed between them, whose digits do not start with a fictional prefix.\n  - CARD for each run of 13 to 19 digits, with single spaces or hyphens allowed between groups, that passes the Luhn check.\n  - The text of a finding is the matched text, stripped.\n- Default catalogue in src/hscaffold/conf/app.yaml:\n  spec-mockup:\n    privacy:\n      reserved-domains: [example.com, example.org, example.net]\n      reserved-tlds: [test, invalid]\n      fictional-phone-prefixes: [\"155501\"]",
    "done_when": "`uv run pytest tests/module/spec/mockup/privacy -n 2` passes. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"` pass.",
    "interface": "Uses:\n- MockupPrivacy of hscaffold.model.module.spec.mockup.privacy.privacy, with the fields reserved_domains (alias reserved-domains), reserved_tlds (alias reserved-tlds) and fictional_phone_prefixes (alias fictional-phone-prefixes).\n- PrivacyFinding of hscaffold.model.module.spec.mockup.privacy.finding.finding (kind: PrivacyKind, text: str).\n- PrivacyKind of hscaffold.model.module.spec.mockup.privacy.enums (CARD, EMAIL, PHONE).\n- SESpecMockupPrivacyUnreadable of hscaffold.module.spec.mockup.exception.\n\nhscaffold.module.spec.mockup.privacy.privacy: class PrivacyScan\n- SECTION: ClassVar[Tuple[str, str]] = (\"spec-mockup\", \"privacy\")\n- HIDDEN_TAGS: ClassVar[FrozenSet[str]] = frozenset({\"head\", \"script\", \"style\", \"template\", \"noscript\"})\n- VISIBLE_ATTRIBUTES: ClassVar[Tuple[str, ...]] = (\"alt\", \"title\", \"placeholder\", \"value\", \"aria-label\")\n- def __init__(self, catalog: Optional[MockupPrivacy] = None, logger: Optional[Logger] = None) -> None\n- def privacy_catalog(self) -> MockupPrivacy: the catalogue given. Otherwise it reads AppConfigFile().section(*SECTION) (hscaffold.core.config.app.file) once, validates it as MockupPrivacy and caches it. Raises SESpecMockupPrivacyUnreadable when the section is missing, unreadable or invalid.\n- def visible_text(self, html: str) -> str: the text nodes outside HIDDEN_TAGS and the values of VISIBLE_ATTRIBUTES, in document order, joined by \"\\n\" (html.parser).\n- def is_reserved(self, domain: str) -> bool: case-insensitive. True when domain equals or is a sub-domain of a reserved domain, or its last label is a reserved TLD.\n- def scan(self, html: str) -> List[PrivacyFinding]: the findings of visible_text(html), in order of appearance.\n  - EMAIL for each e-mail address whose domain is not reserved.\n  - PHONE for each international number: \"+\" then 8 to 15 digits, with single spaces, hyphens, dots or brackets allowed between them, whose digits do not start with a fictional prefix.\n  - CARD for each run of 13 to 19 digits, with single spaces or hyphens allowed between groups, that passes the Luhn check.\n  - The text of a finding is the matched text, stripped.\n- Default catalogue in src/hscaffold/conf/app.yaml:\n  spec-mockup:\n    privacy:\n      reserved-domains: [example.com, example.org, example.net]\n      reserved-tlds: [test, invalid]\n      fictional-phone-prefixes: [\"155501\"]",
    "wave": 4
  },
  {
    "id": "K18",
    "title": "Headless browser runnable, its factory, the playwright dependency and the CI browser",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/spec/mockup/browser/__init__.py",
      "src/hscaffold/module/spec/mockup/browser/browser.py",
      "src/hscaffold/module/spec/mockup/browser/factory/__init__.py",
      "src/hscaffold/module/spec/mockup/browser/factory/factory.py",
      "pyproject.toml",
      "uv.lock",
      ".github/workflows/ci.yml"
    ],
    "brief": "Implement MockupBrowser, an AsyncRunnable built only by MockupBrowserFactory (AGENT.md Lifecycle, D36). It opens mock-up files from the local file system in a headless Chromium through Playwright for Python. Requests leaving the machine are blocked and named. It collects console errors and failed requests, and removes the browser process whatever happens (REQ-T12-01, UC-F10-03 step 7 and error flow 7c). The tests of K06 in tests/module/spec/mockup/browser/ must pass.\n\nDependency and CI:\n- Add `playwright` to [project].dependencies of pyproject.toml and regenerate uv.lock with `uv lock`. Do both in this task (LV-P0-02), and change nothing else in them.\n- The browser is not bundled (REQ-T12-01 criterion 5).\n- In .github/workflows/ci.yml, add a step before \"Tests\" of the main matrix job that runs `uv run playwright install --with-deps chromium`, so that the browser tests run in CI on the three systems. Change no other job.\n\nRules (AGENT.md):\n- Only an AsyncRunnable, one per run, starts a process.\n- initialize, run and close take no arguments.\n- close is safe after a partial initialize.\n- Log DEBUG per file, INFO per render, WARNING per blocked or failed request (the URL is not a secret), and ERROR before raising SESpecMockupBrowserMissing with MISSING_CAUSE and MISSING_ACTION.\n- No `Any` or `object` annotations: type the Playwright handles with their classes.\n\nSpecifications:\n- REQ-T12-01 docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md\n- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md (no external URL)\n\nDo not change the tests (TKT-19).\n\nInterface (the tests and the code meet on it): Uses:\n- MockupRender of hscaffold.model.module.spec.mockup.render.render (path, console_errors, failed_requests, blocked_requests, is_clean).\n- SESpecMockupBrowserMissing of hscaffold.module.spec.mockup.exception (EXIT_CODE ExitCode.USAGE).\n\n1. hscaffold.module.spec.mockup.browser.browser: class MockupBrowser(AsyncRunnable) [hscaffold.core.runnable.asynchronous.AsyncRunnable]\n   - TIMEOUT_S: ClassVar[int] = 30\n   - LOCAL_SCHEMES: ClassVar[Tuple[str, ...]] = (\"file\", \"data\", \"about\", \"blob\")\n   - MISSING_CAUSE: ClassVar[str] = \"No browser found for the capture.\"\n   - MISSING_ACTION: ClassVar[str] = \"Run `hscaffold doctor` to see how to install it.\"\n   - def __init__(self, paths: Sequence[Path], executable: Optional[str] = None, logger: Optional[Logger] = None) -> None. Attributes: paths: List[Path], executable: Optional[str], renders: List[MockupRender] = [] until run() ends.\n   - async def initialize(self) -> None: starts Playwright (playwright.async_api.async_playwright) and launches headless Chromium, with executable_path=executable when given. Raises SESpecMockupBrowserMissing(MISSING_CAUSE, MISSING_ACTION) when executable is given and does not exist, or when Playwright cannot launch Chromium because it is not installed.\n   - async def run(self) -> None: for each path in order, opens path.resolve().as_uri() in a new browser context.\n     - Every request whose URL scheme is not in LOCAL_SCHEMES is aborted, and its URL is appended to blocked_requests.\n     - Console messages of type \"error\" and page errors go to console_errors.\n     - Failed local requests go to failed_requests (not the aborted ones).\n     - It waits for \"load\" up to TIMEOUT_S. A timeout appends \"Timed out after 30 s.\" to console_errors and goes on to the next path.\n     - Appends one MockupRender(path=str(path), ...) per path to renders.\n   - async def close(self) -> None: closes the contexts, the browser and Playwright. Safe after a failed or partial initialize, and when called twice.\n   - execute() is inherited: initialize, run, then close whatever happens.\n2. hscaffold.module.spec.mockup.browser.factory.factory: class MockupBrowserFactory(RunnableFactory[MockupBrowser]) [hscaffold.core.runnable.factory.factory.RunnableFactory]\n   - def __init__(self, paths: Sequence[Path], executable: Optional[str] = None, logger: Optional[Logger] = None) -> None\n   - def create(self) -> MockupBrowser: a new browser over the paths, not initialised.\n3. Dependency: the Python package playwright, in [project].dependencies of pyproject.toml.",
    "done_when": "After `uv sync` and `uv run playwright install chromium`, `uv run pytest tests/module/spec/mockup/browser -n 2` passes with no skipped test. `uv lock --check` passes. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"` pass.",
    "interface": "Uses:\n- MockupRender of hscaffold.model.module.spec.mockup.render.render (path, console_errors, failed_requests, blocked_requests, is_clean).\n- SESpecMockupBrowserMissing of hscaffold.module.spec.mockup.exception (EXIT_CODE ExitCode.USAGE).\n\n1. hscaffold.module.spec.mockup.browser.browser: class MockupBrowser(AsyncRunnable) [hscaffold.core.runnable.asynchronous.AsyncRunnable]\n   - TIMEOUT_S: ClassVar[int] = 30\n   - LOCAL_SCHEMES: ClassVar[Tuple[str, ...]] = (\"file\", \"data\", \"about\", \"blob\")\n   - MISSING_CAUSE: ClassVar[str] = \"No browser found for the capture.\"\n   - MISSING_ACTION: ClassVar[str] = \"Run `hscaffold doctor` to see how to install it.\"\n   - def __init__(self, paths: Sequence[Path], executable: Optional[str] = None, logger: Optional[Logger] = None) -> None. Attributes: paths: List[Path], executable: Optional[str], renders: List[MockupRender] = [] until run() ends.\n   - async def initialize(self) -> None: starts Playwright (playwright.async_api.async_playwright) and launches headless Chromium, with executable_path=executable when given. Raises SESpecMockupBrowserMissing(MISSING_CAUSE, MISSING_ACTION) when executable is given and does not exist, or when Playwright cannot launch Chromium because it is not installed.\n   - async def run(self) -> None: for each path in order, opens path.resolve().as_uri() in a new browser context.\n     - Every request whose URL scheme is not in LOCAL_SCHEMES is aborted, and its URL is appended to blocked_requests.\n     - Console messages of type \"error\" and page errors go to console_errors.\n     - Failed local requests go to failed_requests (not the aborted ones).\n     - It waits for \"load\" up to TIMEOUT_S. A timeout appends \"Timed out after 30 s.\" to console_errors and goes on to the next path.\n     - Appends one MockupRender(path=str(path), ...) per path to renders.\n   - async def close(self) -> None: closes the contexts, the browser and Playwright. Safe after a failed or partial initialize, and when called twice.\n   - execute() is inherited: initialize, run, then close whatever happens.\n2. hscaffold.module.spec.mockup.browser.factory.factory: class MockupBrowserFactory(RunnableFactory[MockupBrowser]) [hscaffold.core.runnable.factory.factory.RunnableFactory]\n   - def __init__(self, paths: Sequence[Path], executable: Optional[str] = None, logger: Optional[Logger] = None) -> None\n   - def create(self) -> MockupBrowser: a new browser over the paths, not initialised.\n3. Dependency: the Python package playwright, in [project].dependencies of pyproject.toml.",
    "wave": 4
  },
  {
    "id": "K21",
    "title": "SpecMockups flow: list, fingerprint, generate, check and write every screen state",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K15",
      "K16",
      "K17",
      "K18",
      "K19",
      "K20"
    ],
    "files": [
      "src/hscaffold/module/spec/mockup/mockup.py"
    ],
    "brief": "Implement SpecMockups, the flow of `hscaffold spec gui mockups`, so that tests/module/spec/mockup/test_mockup.py passes. It covers every TICKET criterion:\n- the capability off (BR-F10-01);\n- six files for two screens of three states (BR-F10-02);\n- a second run that changes nothing;\n- a real-looking e-mail address that drops the file, names the state and exits 1 (BR-F10-06);\n- the skeleton with the entity's fields as columns (BR-F10-03);\n- the meta tags and the whole-or-nothing write (E-F10-03).\n\nWrite only the orchestration. Every rule lives in the classes already written:\n- ScreenStateReader, MockupSources, MockupFile, PrivacyScan, MockupGeneration, MockupSkeleton and MockupReport;\n- MockupBrowser, built only through MockupBrowserFactory.\n\nThe agents run in parallel up to the orchestrator's max_agents, with an asyncio.Semaphore inside one asyncio.run. Staging files are removed in a finally. Branch with match/case on MockupOutcome where it applies. Log INFO per mock-up written, kept or failed, WARNING for each failed state and each skipped screen, and DEBUG for decisions. **Never log the HTML or a finding's text.**\n\nSpecifications:\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md\n- BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md\n- BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md\n- BR-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md\n- BR-F10-06 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md\n- REQ-T12-01 docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md\n- Repository layout docs/specs/03-technical/repository-layout.md\n\nDo not change the tests (TKT-19).\n\nInterface (the tests and the code meet on it): Uses:\n- ScopeRoots of hscaffold.model.module.lifecycle.root.roots and TerminalConsole of hscaffold.core.terminal.output.console.console.\n- ExitCode of hscaffold.core.exception.enums.\n- AiToolAdapter of hscaffold.extension.adapter.ai.tool.\n- MockupReportFormat and MockupOutcome of hscaffold.model.module.spec.mockup.enums, and MockupResult of hscaffold.model.module.spec.mockup.result.result.\n- MockupFile of hscaffold.module.spec.mockup.file.file (SOURCES_META, GENERATED_BY_META, sources(path), staging_path(path)).\n- MockupBrowserFactory of hscaffold.module.spec.mockup.browser.factory.factory.\n- MockupReport.SKELETON_NOTE of hscaffold.module.spec.mockup.report.report.\n- SESpecMockupBrowserMissing of hscaffold.module.spec.mockup.exception.\n- Test helper StandInMockupTool(html: str, fail: bool = False) of tests.module.spec.mockup.generation.stand_in_tool.\n\nhscaffold.module.spec.mockup.mockup: class SpecMockups(SpecFlow) [hscaffold.module.spec.flow.SpecFlow]\n- COMMAND: ClassVar[str] = \"hscaffold spec gui mockups\"\n- DEFAULT_MOCKUPS: ClassVar[str] = \"04-ux/mockups\" (below the specifications folder, E-F10-01)\n- OFF_MESSAGE: ClassVar[str] = \"Mock-ups: off, no graphical interface is declared in harness.yaml.\"\n- def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, screen: Optional[str] = None, state: Optional[str] = None, persona: Optional[str] = None, interface: Optional[str] = None, force: bool = False, report_format: MockupReportFormat = MockupReportFormat.TEXT, adapter: Optional[AiToolAdapter] = None, browser_path: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n- def generated_by(self) -> str: \"hscaffold spec gui mockups (hscaffold <engine_version>)\"\n- def mockups_folder(self, config: HarnessConfig) -> str: config.gui.mockups.folder when set, else \"<folder>/\" + DEFAULT_MOCKUPS.\n- def targets(self, config: HarnessConfig, states: Sequence[ScreenState]) -> Tuple[List[Tuple[Mockup, ScreenState]], List[str]]: the mock-ups to draw and the problems.\n  - Keeps the states with has_images, filtered by screen (ID, case-insensitive), state, persona and interface.\n  - The interface of a state is the declared one whose screens_owner is the owner's capability (f06 gives F6). Otherwise it is the first one with no screens_owner. When there is none, a problem is reported and the state is skipped.\n  - A row with two or more personas gives one Mockup per persona (persona set). A row with one persona gives one Mockup with persona None.\n  - Each Mockup is drawn per device of the row. A device the interface does not have gives a problem \"<page>:<line>: ...\".\n  - path = \"<mockups_folder>/<owner>/states/\" + (\"<persona lower>/\" when persona) + \"<stem>-<state>-<device>.html\".\n  - sources = MockupSources(root).fingerprint(paths(state, persona, interface.design_tokens)).\n- def mockups(self) -> ExitCode:\n  1. Reads harness.yaml through _spec_config().\n  2. When config.gui is None or not declared: prints OFF_MESSAGE and returns ExitCode.SUCCESS, with nothing written and no browser started.\n  3. Executes MockupBrowserFactory([], browser_path).create(). SESpecMockupBrowserMissing propagates (exit 2).\n  4. ScreenStateReader(root, folder).states(config.gui.states), then targets().\n  5. A mock-up is fresh (KEPT, untouched) when not force, MockupFile.sources(path) equals its sources, and it is not a skeleton while an AI tool is available.\n  6. The rest get their HTML.\n     - With MockupGeneration.tool_for(config) None, MockupSkeleton renders them (SKELETON).\n     - Otherwise MockupGeneration.generate() runs them in parallel, up to config.orchestrator.max_agents (OrchestratorConfig's default when unset). An agent failure gives FAILED with the old file kept.\n  7. Each HTML is stamped with MockupFile.stamp(html, sources, generated_by(), skeleton) and written to staging_path(path). All staged files are opened by one MockupBrowser execute(), and PrivacyScan().scan(html) runs on each.\n     - A privacy finding gives FAILED, with the message naming the screen, the state and the text. There is no retry, and the old file is kept.\n     - An unclean render is generated once more and checked again. If it is still unclean it gives FAILED with the console messages. A skeleton is never retried.\n     - A clean one gets MockupFile.write(path) and WRITTEN (or SKELETON).\n     - Staging files are always removed.\n  8. MockupReport(console).write_results(results, problems, report_format).\n  9. Returns ExitCode.FAILURE when any result is FAILED, else ExitCode.SUCCESS. Problems alone do not change the exit code.",
    "done_when": "With Chromium installed (`uv run playwright install chromium`), `uv run pytest tests/module/spec/mockup -n 2` passes with no skipped test. `uv run pytest tests/convention -n 2` and `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"` pass.",
    "interface": "Uses:\n- ScopeRoots of hscaffold.model.module.lifecycle.root.roots and TerminalConsole of hscaffold.core.terminal.output.console.console.\n- ExitCode of hscaffold.core.exception.enums.\n- AiToolAdapter of hscaffold.extension.adapter.ai.tool.\n- MockupReportFormat and MockupOutcome of hscaffold.model.module.spec.mockup.enums, and MockupResult of hscaffold.model.module.spec.mockup.result.result.\n- MockupFile of hscaffold.module.spec.mockup.file.file (SOURCES_META, GENERATED_BY_META, sources(path), staging_path(path)).\n- MockupBrowserFactory of hscaffold.module.spec.mockup.browser.factory.factory.\n- MockupReport.SKELETON_NOTE of hscaffold.module.spec.mockup.report.report.\n- SESpecMockupBrowserMissing of hscaffold.module.spec.mockup.exception.\n- Test helper StandInMockupTool(html: str, fail: bool = False) of tests.module.spec.mockup.generation.stand_in_tool.\n\nhscaffold.module.spec.mockup.mockup: class SpecMockups(SpecFlow) [hscaffold.module.spec.flow.SpecFlow]\n- COMMAND: ClassVar[str] = \"hscaffold spec gui mockups\"\n- DEFAULT_MOCKUPS: ClassVar[str] = \"04-ux/mockups\" (below the specifications folder, E-F10-01)\n- OFF_MESSAGE: ClassVar[str] = \"Mock-ups: off, no graphical interface is declared in harness.yaml.\"\n- def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, screen: Optional[str] = None, state: Optional[str] = None, persona: Optional[str] = None, interface: Optional[str] = None, force: bool = False, report_format: MockupReportFormat = MockupReportFormat.TEXT, adapter: Optional[AiToolAdapter] = None, browser_path: Optional[str] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n- def generated_by(self) -> str: \"hscaffold spec gui mockups (hscaffold <engine_version>)\"\n- def mockups_folder(self, config: HarnessConfig) -> str: config.gui.mockups.folder when set, else \"<folder>/\" + DEFAULT_MOCKUPS.\n- def targets(self, config: HarnessConfig, states: Sequence[ScreenState]) -> Tuple[List[Tuple[Mockup, ScreenState]], List[str]]: the mock-ups to draw and the problems.\n  - Keeps the states with has_images, filtered by screen (ID, case-insensitive), state, persona and interface.\n  - The interface of a state is the declared one whose screens_owner is the owner's capability (f06 gives F6). Otherwise it is the first one with no screens_owner. When there is none, a problem is reported and the state is skipped.\n  - A row with two or more personas gives one Mockup per persona (persona set). A row with one persona gives one Mockup with persona None.\n  - Each Mockup is drawn per device of the row. A device the interface does not have gives a problem \"<page>:<line>: ...\".\n  - path = \"<mockups_folder>/<owner>/states/\" + (\"<persona lower>/\" when persona) + \"<stem>-<state>-<device>.html\".\n  - sources = MockupSources(root).fingerprint(paths(state, persona, interface.design_tokens)).\n- def mockups(self) -> ExitCode:\n  1. Reads harness.yaml through _spec_config().\n  2. When config.gui is None or not declared: prints OFF_MESSAGE and returns ExitCode.SUCCESS, with nothing written and no browser started.\n  3. Executes MockupBrowserFactory([], browser_path).create(). SESpecMockupBrowserMissing propagates (exit 2).\n  4. ScreenStateReader(root, folder).states(config.gui.states), then targets().\n  5. A mock-up is fresh (KEPT, untouched) when not force, MockupFile.sources(path) equals its sources, and it is not a skeleton while an AI tool is available.\n  6. The rest get their HTML.\n     - With MockupGeneration.tool_for(config) None, MockupSkeleton renders them (SKELETON).\n     - Otherwise MockupGeneration.generate() runs them in parallel, up to config.orchestrator.max_agents (OrchestratorConfig's default when unset). An agent failure gives FAILED with the old file kept.\n  7. Each HTML is stamped with MockupFile.stamp(html, sources, generated_by(), skeleton) and written to staging_path(path). All staged files are opened by one MockupBrowser execute(), and PrivacyScan().scan(html) runs on each.\n     - A privacy finding gives FAILED, with the message naming the screen, the state and the text. There is no retry, and the old file is kept.\n     - An unclean render is generated once more and checked again. If it is still unclean it gives FAILED with the console messages. A skeleton is never retried.\n     - A clean one gets MockupFile.write(path) and WRITTEN (or SKELETON).\n     - Staging files are always removed.\n  8. MockupReport(console).write_results(results, problems, report_format).\n  9. Returns ExitCode.FAILURE when any result is FAILED, else ExitCode.SUCCESS. Problems alone do not change the exit code.",
    "wave": 5
  },
  {
    "id": "K22",
    "title": "The spec gui mockups command and its registration",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K21"
    ],
    "files": [
      "src/hscaffold/command/spec/mockups.py",
      "src/hscaffold/command/spec/spec.py",
      "tests/command/spec/test_spec.py"
    ],
    "brief": "Create src/hscaffold/command/spec/mockups.py with SpecMockupsCommand. Its `register()` adds the Typer group `gui`, with the sub-command `mockups`, to the `spec` group. Its `mockups()` method holds no logic (no branch, loop, try, with or comprehension) and calls SpecMockups, as SpecImpactCommand does in command/spec/impact.py (repository layout, AGENT.md: Typer only in command/). In src/hscaffold/command/spec/spec.py, add `SpecMockupsCommand(version=self.version).register(group)` after `RetroCommand().register(group)` in SpecCommand.register, with its import and the docstring updated. Change nothing else in spec.py.\n\nThe docstring of `mockups` holds, under Notes:\n- the usage `hscaffold spec gui mockups [--screen <ID>] [--state <state>] [--persona <ID>] [--interface <name>] [--force] [--format text|json] [--folder <path>]`;\n- the exit codes: 0 when every mock-up is written or kept, or the capability is off; 1 for a failed state or real-looking personal data; 2 for no browser, no usable harness.yaml or a usage error.\n\nThe help texts are plain British English.\n\nThis ticket waits for T3.37, which holds spec.py, to be done (TKT-16).\n\nSpecifications:\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md\n- BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md\n- Repository layout docs/specs/03-technical/repository-layout.md\n\nDo not change the tests (TKT-19).\n\nInterface (the tests and the code meet on it): Uses:\n- SpecMockups of hscaffold.module.spec.mockup.mockup: SpecMockups(roots, engine_version, folder, screen, state, persona, interface, force, report_format).mockups() -> ExitCode, and OFF_MESSAGE.\n- MockupReportFormat of hscaffold.model.module.spec.mockup.enums.\n- PackageVersion of hscaffold.core.terminal.version.version.\n\nhscaffold.command.spec.mockups: class SpecMockupsCommand(LifecycleCommand) [hscaffold.command.lifecycle.lifecycle.LifecycleCommand]\n- NAME: ClassVar[str] = \"gui\"\n- HELP: ClassVar[str] = \"Draw the mock-ups of the graphical interfaces.\"\n- MOCKUPS_HELP, SCREEN_HELP, STATE_HELP, PERSONA_HELP, INTERFACE_HELP, FORCE_HELP, FORMAT_HELP, FOLDER_HELP: ClassVar[str]\n- def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None (self.version = version or PackageVersion())\n- def callback(self) -> Callable[..., None]: returns self.mockups\n- def register(self, app: typer.Typer) -> None: group = typer.Typer(name=\"gui\", help=HELP, no_args_is_help=True); group.command(name=\"mockups\", help=MOCKUPS_HELP)(self.mockups); app.add_typer(group, name=\"gui\", help=HELP)\n- def mockups(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option(\"--screen\")] = None, state: Annotated[Optional[str], typer.Option(\"--state\")] = None, persona: Annotated[Optional[str], typer.Option(\"--persona\")] = None, interface: Annotated[Optional[str], typer.Option(\"--interface\")] = None, force: Annotated[bool, typer.Option(\"--force\")] = False, report_format: Annotated[MockupReportFormat, typer.Option(\"--format\")] = MockupReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option(\"--folder\")] = None) -> None\n  - Holds no logic: code = SpecMockups(self._roots(), self.version.read(), folder, screen, state, persona, interface, force, report_format).mockups(); self._leave(ctx, code)\n- hscaffold.command.spec.spec.SpecCommand.register() calls SpecMockupsCommand(version=self.version).register(group) after RetroCommand().register(group), so the full path is `hscaffold spec gui mockups`.",
    "done_when": "`uv run pytest tests/command/spec -n 2` passes. `uv run hscaffold spec gui mockups --help` lists the seven options. `uv run pytest tests/convention -n 2` passes (command-logic, command-line-library) and `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"` passes.",
    "interface": "Uses:\n- SpecMockups of hscaffold.module.spec.mockup.mockup: SpecMockups(roots, engine_version, folder, screen, state, persona, interface, force, report_format).mockups() -> ExitCode, and OFF_MESSAGE.\n- MockupReportFormat of hscaffold.model.module.spec.mockup.enums.\n- PackageVersion of hscaffold.core.terminal.version.version.\n\nhscaffold.command.spec.mockups: class SpecMockupsCommand(LifecycleCommand) [hscaffold.command.lifecycle.lifecycle.LifecycleCommand]\n- NAME: ClassVar[str] = \"gui\"\n- HELP: ClassVar[str] = \"Draw the mock-ups of the graphical interfaces.\"\n- MOCKUPS_HELP, SCREEN_HELP, STATE_HELP, PERSONA_HELP, INTERFACE_HELP, FORCE_HELP, FORMAT_HELP, FOLDER_HELP: ClassVar[str]\n- def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None (self.version = version or PackageVersion())\n- def callback(self) -> Callable[..., None]: returns self.mockups\n- def register(self, app: typer.Typer) -> None: group = typer.Typer(name=\"gui\", help=HELP, no_args_is_help=True); group.command(name=\"mockups\", help=MOCKUPS_HELP)(self.mockups); app.add_typer(group, name=\"gui\", help=HELP)\n- def mockups(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option(\"--screen\")] = None, state: Annotated[Optional[str], typer.Option(\"--state\")] = None, persona: Annotated[Optional[str], typer.Option(\"--persona\")] = None, interface: Annotated[Optional[str], typer.Option(\"--interface\")] = None, force: Annotated[bool, typer.Option(\"--force\")] = False, report_format: Annotated[MockupReportFormat, typer.Option(\"--format\")] = MockupReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option(\"--folder\")] = None) -> None\n  - Holds no logic: code = SpecMockups(self._roots(), self.version.read(), folder, screen, state, persona, interface, force, report_format).mockups(); self._leave(ctx, code)\n- hscaffold.command.spec.spec.SpecCommand.register() calls SpecMockupsCommand(version=self.version).register(group) after RetroCommand().register(group), so the full path is `hscaffold spec gui mockups`.",
    "wave": 6
  },
  {
    "id": "K23",
    "title": "READMEs of the specifications module and its models",
    "agent": "doc-writer",
    "depends_on": [
      "K12",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/spec/README.md",
      "src/hscaffold/module/spec/.graphify/",
      "src/hscaffold/model/module/spec/README.md",
      "src/hscaffold/model/module/spec/.graphify/"
    ],
    "brief": "Update the READMEs of src/hscaffold/module/spec and src/hscaffold/model/module/spec for the new mock-up generation (TKT-29, the `readme` skill in .claude/skills/readme/), keeping the root README's shape and every section already there.\n\nIn module/spec/README.md describe the package mockup/:\n- the flow SpecMockups;\n- ScreenStateReader, MockupSources and the fingerprint;\n- MockupFile and the meta tags, written whole or not at all;\n- PrivacyScan and the reserved domains of conf/app.yaml;\n- MockupBrowser and its factory: headless Chromium through Playwright, no network;\n- MockupGeneration through the AI coding tool adapter, with read-only tools;\n- MockupSkeleton when no AI tool is configured, and MockupReport;\n- the SESpecMockupError family with its exit codes;\n- the capability off when no interface is declared.\n\nAdd them to the Mermaid diagram and to the file tree.\n\nIn model/module/spec/README.md describe the models of mockup/: ScreenState, Mockup, MockupResult, MockupRender, MockupPrivacy, PrivacyFinding and the enums.\n\nRedraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Leave the container READMEs (src/hscaffold, src/hscaffold/module, src/hscaffold/model) alone. They belong to no task.\n\nThis ticket waits for T3.37, which holds these two READMEs, to be done (TKT-16).\n\nLink, as relative paths:\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md\n- BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md\n- BR-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-03-mock-ups-show-fictional-data-from-the-entities-as-each-persona-sees-it.md\n- BR-F10-06 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n- E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md\n- REQ-T12-01 docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` print nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K24",
    "title": "READMEs of the commands and of conf/",
    "agent": "doc-writer",
    "depends_on": [
      "K14",
      "K22"
    ],
    "files": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/",
      "src/hscaffold/conf/README.md",
      "src/hscaffold/conf/.graphify/"
    ],
    "brief": "Update the READMEs of src/hscaffold/command and src/hscaffold/conf (TKT-29, the `readme` skill in .claude/skills/readme/), keeping the root README's shape and the sections already there.\n\nIn command/README.md:\n- add the `gui` group and its `mockups` sub-command, registered by SpecCommand.register() through SpecMockupsCommand in spec/mockups.py;\n- give its options --screen, --state, --persona, --interface, --force, --format and --folder, and its exit codes 0, 1 and 2;\n- show that it holds no logic and calls SpecMockups;\n- add it to the Mermaid diagram, the class table and the file tree.\n\nIn conf/README.md:\n- add the `spec-mockup.privacy` section of app.yaml (reserved domains and TLDs, fictional phone prefixes);\n- add the templates spec/mockup/brief.md (the brief of the generation agent) and spec/mockup/skeleton.html (the skeleton mock-up).\n\nRedraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Leave the container READMEs alone.\n\nThis ticket waits for T3.37, which holds command/README.md, to be done (TKT-16).\n\nLink, as relative paths:\n- UC-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md\n- BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md\n- BR-F10-06 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md\n- Repository layout docs/specs/03-technical/repository-layout.md",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
