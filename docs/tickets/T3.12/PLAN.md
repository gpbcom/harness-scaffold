# 🎫 T3.12: Mock-up and screenshot checks

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md)
- [📏 BR-F10-04](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md)
- [🖥️ S-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md)
- [📏 BR-F10-01 Only a project with a graphical interface has mock-ups and screenshots](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)
- [📏 BR-F10-02 Every state of every screen has its mock-up](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md)
- [🗃️ E-F10-02 Screen state](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md)
- [🗃️ E-F10-03 Mock-up](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md)
- [🗃️ E-F10-04 Screenshot](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md)
- [🔀 FL-F10-01 From specifications to screenshots](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-01-from-specifications-to-screenshots.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

Plan of T3.12, the mock-up and screenshot freshness check (UC-F10-05, BR-F10-01, BR-F10-02, BR-F10-04, S-F10-01). It is built on the code T3.10 and T3.11 left on develop, and starts no browser. SpecMockups.targets and SpecScreenshots.screenshot_targets give the mock-ups and screenshots every declared state calls for. MockupFile and MockupSources give the stamped fingerprint and the expected one, and ScreenshotManifestFile and ScreenshotSources do the same for the screenshots. SpecGateBase lists the files changed for --changed. Wave 1 has eight test-writer tasks, one per behaviour: the models, the mock-up judge, the screenshot judge, the orphan finder, the scope (--screen, --changed and the usage errors), the report, the flow and the command. The implementer tasks follow, one per class: K09 the models, K13 the errors and the scope, then K10 to K12 and K14 the judges, the orphan finder and the report. K15 builds the flow SpecFreshness, which owns the package __init__. K16 builds the command `hscaffold spec gui check`. The doc-writer task K17 updates the READMEs of module/spec, model/module/spec and command. The command lives in src/hscaffold/command/spec/gui/check.py and not in the command/spec/mockup_check.py that TICKET.md names: command/spec/ already holds five Python files, and T3.11 put `spec gui screenshots` in command/spec/gui/. The relayed request ("plan T3.12 and T7.08") was addressed to the coordinator: this plan covers T3.12 only and changes nothing for T7.08.

## 🧐 Assumptions

- The command name `hscaffold spec gui check` and its options are Proposed in UC-F10-05, and the cited pages of F10 are "proposed, waiting for the owner's confirmation"; the ticket takes them as written there.
- The roadmap says "a screenshot older than its specification"; the ticket judges this by fingerprints, not file times, as UC-F10-05 states.
- `--fix` (Proposed, flow 4a of UC-F10-05) is not built: the roadmap row asks for a check and its report, and the check then only reads.
- The "waiting for confirmation" lines of step 7 of UC-F10-05 are left to P7, since the phase page puts BR-F10-05 there.
- The ticket graph names T3.11 as the prerequisite; it has no ticket folder in this checkout, so the screenshot paths, the sizes and the manifest `gui-manifest.json` (all Proposed) are taken from E-F10-04, and are to be checked against what T3.11 builds.
- [❓ Q13](../../specs/07-questions/q13-capture-of-native-desktop-applications.md) is open: a native desktop screenshot is reported "not captured", never as a failure.
- The command class goes in src/hscaffold/command/spec/gui/check.py (SpecGuiCheckCommand), not the command/spec/mockup_check.py that TICKET.md names. command/spec/ already holds five Python files (retro, impact, change, mockups, spec), the files-per-folder limit, and T3.11 put `spec gui screenshots` in command/spec/gui/. It is registered by SpecMockupsCommand.register in command/spec/mockups.py, which owns the `gui` group. The planner facts counted no Python files in command/spec/, because they took the file path mockup_check.py for a folder.
- The command tests go in tests/command/spec/gui/test_check.py, because tests/command/spec/ already holds five test files.
- The models of the finding and its enums go in src/hscaffold/model/module/spec/freshness/ (D37), a folder TICKET.md does not list. No open ticket holds it.
- T3.11's code was read on develop through a sibling checkout (harness-scaffold-spec-usage), because the planner facts cut its interface short. The plan reuses SpecMockups.targets and mockups_folder (T3.10), and SpecScreenshots.screenshot_targets and screenshots_folder, ScreenshotSources.digest, ScreenshotManifestFile, MockupFile.sources and MockupSources (T3.10 and T3.11), so no path or fingerprint is computed twice.
- Only one fingerprint is stamped per mock-up, so a stale mock-up's message lists all of its sources and cannot single out the one that changed (S-F10-01 shows 'entity E-F6-04 changed').
- A stale mock-up makes each of its screenshots stale, and a missing mock-up makes them missing, once per theme. This follows acceptance criterion 3 ('the pictures of the screens that show the entity') and error flow 8a.
- The screenshot size is judged against the width and height recorded in gui-manifest.json, read from the PNG header with no image library. A file that is not a PNG is reported as unreadable.
- A screenshot is native, and so a NOTE 'not captured' (Q13), when its interface's engine is native, or when the interface is a desktop one with no engine.
- Orphans are listed only when the whole tree is checked, not with --screen or --changed. A PNG left after its mock-up was removed may show as a NOTE orphan beside the FAIL of the missing mock-up.
- --changed without --base, or --base without --changed, exits 2. So does a --screen ID that matches no screen page. When --screen and --changed are both given, the check covers their intersection.
- In plain mode the text report prints only the finding lines, and nothing when the project is clean. The 'Checking ...' header and the Result line print only on a terminal. No progress bar is drawn, and the lines name the screen ID but not its title or interface. Wrapping is left to TerminalConsole.
- With --format json, the report is one object {findings, failures, notes, off}. The capability-off case prints the same object with off true, so the output still parses as JSON.
- A skeleton mock-up, drawn when no AI tool is available, counts as present.
- As TICKET.md states, --fix, the WAIT lines for proposed statements (BR-F10-05, P7) and listing the check in specs.checks are not built.
- The relayed request, 'plan T3.12 and T7.08', was addressed to the coordinator. This planner covers T3.12 only and changes nothing for T7.08.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K13](#k13) | 2 of 2 |
| 3 | [K10](#k10), [K11](#k11), [K12](#k12), [K14](#k14) | 4 of 4 |
| 4 | [K15](#k15) | 1 of 1 |
| 5 | [K16](#k16) | 1 of 1 |
| 6 | [K17](#k17) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the freshness finding model and its enums | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of the mock-up freshness judge | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of the screenshot freshness judge | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of the orphan finder | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of the check's scope and its usage errors | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of the freshness report | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Tests of the freshness check flow on a real project | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K08](#k08) Tests of the hscaffold spec gui check command | 🧪 test-writer | none | [K16](#k16) |
| 2 | [K09](#k09) The freshness finding model and its enums | 🐍 implementer | [K01](#k01) | [K10](#k10), [K11](#k11), [K12](#k12), [K14](#k14), [K17](#k17) |
| 2 | [K13](#k13) The scope of the check and its usage errors | 🐍 implementer | [K05](#k05) | [K15](#k15) |
| 3 | [K10](#k10) The mock-up freshness judge | 🐍 implementer | [K02](#k02), [K09](#k09) | [K15](#k15) |
| 3 | [K11](#k11) The screenshot freshness judge | 🐍 implementer | [K03](#k03), [K09](#k09) | [K15](#k15) |
| 3 | [K12](#k12) The orphan finder | 🐍 implementer | [K04](#k04), [K09](#k09) | [K15](#k15) |
| 3 | [K14](#k14) The freshness report, text and JSON | 🐍 implementer | [K06](#k06), [K09](#k09) | [K15](#k15) |
| 4 | [K15](#k15) The freshness check flow SpecFreshness | 🐍 implementer | [K07](#k07), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | [K16](#k16), [K17](#k17) |
| 5 | [K16](#k16) The hscaffold spec gui check command and its registration | 🐍 implementer | [K08](#k08), [K15](#k15) | [K17](#k17) |
| 6 | [K17](#k17) READMEs of the specifications module, its models and the commands | 📝 doc-writer | [K09](#k09), [K15](#k15), [K16](#k16) | none |

## Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the freshness finding model and its enums"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the mock-up freshness judge"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the screenshot freshness judge"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the orphan finder"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the check's scope and its usage errors"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the freshness report"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the freshness check flow on a real project"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the hscaffold spec gui check command"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The freshness finding model and its enums"]:::implementer
    K13["K13 · 🐍 implementer<br/>The scope of the check and its usage errors"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>The mock-up freshness judge"]:::implementer
    K11["K11 · 🐍 implementer<br/>The screenshot freshness judge"]:::implementer
    K12["K12 · 🐍 implementer<br/>The orphan finder"]:::implementer
    K14["K14 · 🐍 implementer<br/>The freshness report, text and JSON"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K15["K15 · 🐍 implementer<br/>The freshness check flow SpecFreshness"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K16["K16 · 🐍 implementer<br/>The hscaffold spec gui check command and its registration"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K17["K17 · 📝 doc-writer<br/>READMEs of the specifications module, its models and the commands"]:::doc_writer
  end
  K01 --> K09
  K05 --> K13
  K02 --> K10
  K09 --> K10
  K03 --> K11
  K09 --> K11
  K04 --> K12
  K09 --> K12
  K06 --> K14
  K09 --> K14
  K07 --> K15
  K10 --> K15
  K11 --> K15
  K12 --> K15
  K13 --> K15
  K14 --> K15
  K08 --> K16
  K15 --> K16
  K09 --> K17
  K15 --> K17
  K16 --> K17
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## Tasks

### <a id="k01"></a>K01: Tests of the freshness finding model and its enums

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/spec/freshness/test_enums.py`
- `tests/model/module/spec/freshness/finding/test_finding.py`

**Done when:** Both files exist. `uv run ruff check tests/model/module/spec/freshness` passes and `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/model/module/spec/freshness -n 2` fails only because hscaffold.model.module.spec.freshness cannot be imported yet.

**Brief:**

Write the tests of the models of the freshness check, before the code. They are the finding of S-F10-01 and the JSON fields of acceptance criterion 11: screen, state, device, theme, check and message.

Specifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md, S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md, E-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md, E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md, E-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md. Rules: AGENT.md "Tests" (one Test&lt;Subject> class per file, the six model tests, pytest.raises on the precise exception, parametrize), D37 docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md and D38 docs/specs/06-decisions/technical/d38-kebab-case-data-names.md.

- tests/model/module/spec/freshness/test_enums.py: one TestEnums class. Check each enum's members and kebab-case values exactly as the interface lists them.
- tests/model/module/spec/freshness/finding/test_finding.py: one TestFreshnessFinding class with test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised: a bad value for each field raises that field's exception, bool and numbers included), test_rejects_unknown_keys and test_round_trip (model_dump(mode="json") then model_validate gives an equal model). Also check that the JSON dump has the keys screen, state, device, theme, check and message.

Import only the names of the interface. The tests fail now because the modules do not exist yet.

Interface (the tests and the code meet on it): Package hscaffold.model.module.spec.freshness (folder src/hscaffold/model/module/spec/freshness/).

hscaffold.model.module.spec.freshness.enums (enums.py: each enum is a @unique StrEnum, sorted by name, with kebab-case values):
- class FreshnessCheck(StrEnum): MANIFEST = "manifest"; MOCKUP = "mock-up"; PAGE = "page"; SCREENSHOT = "screenshot"
- class FreshnessProblem(StrEnum): INVALID = "invalid"; MISSING = "missing"; NOT_CAPTURED = "not-captured"; ORPHANED = "orphaned"; STALE = "stale"; UNREADABLE = "unreadable"; WRONG_SIZE = "wrong-size"
- class FreshnessReportFormat(StrEnum): JSON = "json"; TEXT = "text"
- class FreshnessStatus(StrEnum): FAIL = "fail"; NOTE = "note"

hscaffold.model.module.spec.freshness.finding.finding:
- class FreshnessFinding(pydantic.BaseModel) with model_config = ConfigDict(extra="forbid", frozen=True)
  ClassVars: SCREEN_PATTERN: ClassVar[str] = r"^S-F[1-9][0-9]*-[0-9]{2,}$"; WORD_PATTERN: ClassVar[str] = r"^[A-Za-z0-9-]+$"; PERSONA_PATTERN: ClassVar[str] = r"^U[0-9]+$"; DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"
  Each field has a Field(description=...) and a validate_&lt;field> validator in mode="before" that raises the field's exception:
  - status: FreshnessStatus, required: a member or its value, anything else raises SEFreshnessFindingInvalidStatus
  - check: FreshnessCheck, required, else SEFreshnessFindingInvalidCheck
  - problem: FreshnessProblem, required, else SEFreshnessFindingInvalidProblem
  - message: str, required, a str only, stripped and non-empty, else SEFreshnessFindingInvalidMessage
  - screen: Optional[str] = None, stripped, matching SCREEN_PATTERN, else SEFreshnessFindingInvalidScreen
  - state: Optional[str] = None, matching WORD_PATTERN, else SEFreshnessFindingInvalidState
  - persona: Optional[str] = None, matching PERSONA_PATTERN, else SEFreshnessFindingInvalidPersona
  - device: Optional[str] = None, matching WORD_PATTERN, else SEFreshnessFindingInvalidDevice
  - theme: Optional[str] = None, matching WORD_PATTERN, else SEFreshnessFindingInvalidTheme
  - path: Optional[str] = None, stripped and non-empty, a relative posix path (no backslash, no leading "/", no drive letter, no "." or ".." segment), else SEFreshnessFindingInvalidPath
  - hint: Optional[str] = None, stripped and non-empty, else SEFreshnessFindingInvalidHint
  None stays None for every optional field. A bool, a number, a list or a dict is refused with the field's exception.
  model_dump(mode="json") gives the keys status, check, problem, message, screen, state, persona, device, theme, path and hint, with the enum values as strings.

hscaffold.model.module.spec.freshness.finding.exception re-exports every exception in a sorted __all__. They are defined in finding/exception/freshness_finding_exceptions.py:
- class SEInvalidFreshnessFindingException(SEInvalidModelException), first in the file; SEInvalidModelException comes from hscaffold.core.exception.base_exceptions
- SEFreshnessFindingInvalidCheck, SEFreshnessFindingInvalidDevice, SEFreshnessFindingInvalidHint, SEFreshnessFindingInvalidMessage, SEFreshnessFindingInvalidPath, SEFreshnessFindingInvalidPersona, SEFreshnessFindingInvalidProblem, SEFreshnessFindingInvalidScreen, SEFreshnessFindingInvalidState, SEFreshnessFindingInvalidStatus and SEFreshnessFindingInvalidTheme, each a subclass of SEInvalidFreshnessFindingException, sorted by name after it.

### <a id="k02"></a>K02: Tests of the mock-up freshness judge

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/freshness/mockup/test_mockup.py`

**Done when:** The file exists and `uv run ruff check tests/module/spec/freshness/mockup` passes. `uv run pytest tests/module/spec/freshness/mockup -n 2` fails only because hscaffold.module.spec.freshness.mockup cannot be imported yet.

**Brief:**

Write the tests of MockupFreshness, before the code. It is the judge of steps 3 and 4 of UC-F10-05: every state that needs a mock-up has one, and its stamped fingerprint matches its sources.

Specifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md, BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md, BR-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md, E-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md, E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md. Rules: AGENT.md "Tests", with real files in tmp_path and no unittest.mock.

One class, TestMockupFreshness, in tests/module/spec/freshness/mockup/test_mockup.py. Build ScreenState, Mockup and InterfaceConfig models directly, and write the files to tmp_path. Stamp a mock-up with MockupFile().stamp(html, sources, generated_by), where sources is MockupSources(root).fingerprint(MockupSources(root).paths(state, persona, tokens)). Cover these cases:
- A missing mock-up file gives one FAIL / mock-up / missing finding. It names the screen, state, device and path, and its hint is `hscaffold spec gui mockups --screen <ID>`. Covers TICKET acceptance criterion 1.
- A file whose stamp differs gives a stale finding. So does a file with no stamp.
- An entity page changed after stamping makes stale only the mock-ups of the states that link that entity, and the message names the entity page. Covers acceptance criterion 3.
- A fresh mock-up gives no finding.
- A skeleton mock-up counts as present.
- Nothing is written in tmp_path.

Interface (the tests and the code meet on it): hscaffold.module.spec.freshness.mockup.mockup (src/hscaffold/module/spec/freshness/mockup/mockup.py):
class MockupFreshness:
  HINT: ClassVar[str] = "hscaffold spec gui mockups --screen {screen}"
  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  (stores self.root and its own logger)
  def judge(self, items: Sequence[Tuple[Mockup, ScreenState]], interfaces: Sequence[InterfaceConfig]) -> List[FreshnessFinding]
    For each (mockup, state), in order:
    - root / mockup.path is not a file: FreshnessFinding(status=FreshnessStatus.FAIL, check=FreshnessCheck.MOCKUP, problem=FreshnessProblem.MISSING, screen=mockup.screen, state=mockup.state, persona=mockup.persona, device=mockup.device, path=mockup.path, message=f"The mock-up {mockup.path} is missing.", hint=HINT.format(screen=mockup.screen)).
    - MockupFile().sources(root / mockup.path) != mockup.sources, a file with no stamp included: the same fields with problem=FreshnessProblem.STALE and message=f"The mock-up {mockup.path} is stale: one of its sources changed ({', '.join(sources)}).". Here sources is MockupSources(root).paths(state, mockup.persona, tokens), each made relative posix to root, and tokens is the design_tokens of the interface whose name is mockup.interface (None when no interface has that name).
    - Otherwise no finding. A skeleton mock-up counts as present.
    It never writes a file and never starts a browser.

Built on these names, which it never redefines:
- FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding), with the fields status, check, problem, message, screen, state, persona, device, theme, path and hint.
- FreshnessCheck (MANIFEST, MOCKUP, PAGE, SCREENSHOT), FreshnessProblem (INVALID, MISSING, NOT_CAPTURED, ORPHANED, STALE, UNREADABLE, WRONG_SIZE) and FreshnessStatus (FAIL, NOTE), from hscaffold.model.module.spec.freshness.enums.
- Mockup (hscaffold.model.module.spec.mockup.mockup): path, screen, state, interface, device, persona, sources, generated_by.
- ScreenState (hscaffold.model.module.spec.mockup.state.state): screen, owner, state, personas, entities, links, devices, images, page, line, and the property has_images.
- InterfaceConfig (hscaffold.model.core.config.interface.config): name, kind, devices, themes, design_tokens, screens_owner, engine.
- MockupFile (hscaffold.module.spec.mockup.file.file): sources(path) -> Optional[str], is_skeleton(path) -> bool, stamp(html, sources, generated_by, skeleton=False) -> str.
- MockupSources (hscaffold.module.spec.mockup.source.source): MockupSources(root).paths(state, persona, tokens) -> List[Path] and fingerprint(paths) -> str.

### <a id="k03"></a>K03: Tests of the screenshot freshness judge

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/freshness/screenshot/test_screenshot.py`

**Done when:** The file exists and `uv run ruff check tests/module/spec/freshness/screenshot` passes. `uv run pytest tests/module/spec/freshness/screenshot -n 2` fails only because hscaffold.module.spec.freshness.screenshot cannot be imported yet.

**Brief:**

Write the tests of ScreenshotFreshness, before the code. It is the judge of step 5 and error flows 5b, 5c and 8a of UC-F10-05: each mock-up has its screenshot per device and theme, fresh against its mock-up and the capture settings recorded in gui-manifest.json, and of the right size. It works with no browser.

Specifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md, BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md, BR-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md, E-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md, Q13 docs/specs/07-questions/q13-capture-of-native-desktop-applications.md. Rules: AGENT.md "Tests", with real files in tmp_path and no mocks.

One class, TestScreenshotFreshness, in tests/module/spec/freshness/screenshot/test_screenshot.py. Write the PNG bytes yourself: the signature, then an IHDR chunk with the width and height. Write the manifest with ScreenshotManifestFile().write(path, ScreenshotManifest(version=1, entries=[...])). Compute the sources with ScreenshotSources().digest(mockup, device, theme, capture), where capture is CaptureConfig.model_validate({}). Cover these cases:
- A missing dark screenshot gives FAIL / screenshot / missing, naming the screen, state, device and theme. Covers TICKET acceptance criterion 2.
- A changed mock-up gives stale.
- A mock-up path listed in `stale` gives stale. Covers acceptance criterion 3.
- A missing manifest and an unreadable manifest each give one manifest finding, which names the manifest, and every existing PNG reported stale. Covers acceptance criterion 8.
- A wrong size gives wrong-size, and a file that is not a PNG gives unreadable.
- An interface with engine native, or of kind desktop with no engine, gives only NOTE / not-captured findings and no FAIL. Covers acceptance criterion 10.
- missing() gives one finding per theme.
- size() reads the IHDR and returns None for a file that is not a PNG.
- A fresh screenshot gives no finding, and nothing is written.

Interface (the tests and the code meet on it): hscaffold.module.spec.freshness.screenshot.screenshot (src/hscaffold/module/spec/freshness/screenshot/screenshot.py):
class ScreenshotFreshness:
  PNG_SIGNATURE: ClassVar[bytes] = b"\x89PNG\r\n\x1a\n"
  NATIVE_MESSAGE: ClassVar[str] = "not captured: native toolkit, see Q13"
  HINT: ClassVar[str] = "hscaffold spec gui screenshots --screen {screen}"
  MANIFEST_HINT: ClassVar[str] = "hscaffold spec gui screenshots"
  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  (stores self.root and its own logger)
  def is_native(self, interface: InterfaceConfig) -> bool: True when interface.engine is InterfaceEngine.NATIVE, or when interface.engine is None and interface.kind is InterfaceKind.DESKTOP.
  def size(self, path: Path) -> Optional[Tuple[int, int]]: the (width, height) of a PNG, read big-endian from bytes 16 to 24 (the IHDR chunk). None when the file cannot be read, is shorter than 24 bytes or does not start with PNG_SIGNATURE.
  def missing(self, mockup: Mockup, interface: InterfaceConfig) -> List[FreshnessFinding]: for a mock-up that is missing, one finding per theme of interface.themes, in order. Each has screen, state, persona and device from the mock-up, the theme, and path None.
    - When is_native(interface): status NOTE, check SCREENSHOT, problem NOT_CAPTURED, message NATIVE_MESSAGE, no hint.
    - Otherwise: status FAIL, check SCREENSHOT, problem MISSING, message f"The screenshot of {mockup.path} in the {theme} theme is missing, as its mock-up is.", hint HINT.format(screen=mockup.screen).
  def judge(self, targets: Sequence[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], manifest: Path, stale: Sequence[str]) -> List[FreshnessFinding]
    - manifest is the absolute path of gui-manifest.json. rel is that path relative posix to root. stale holds the Mockup.path of each stale mock-up.
    - It reads the manifest once, with ScreenshotManifestFile().read(manifest), when manifest.is_file(). It catches SESpecScreenshotManifestUnreadable and never raises it.
    - When at least one target's interface is not native and the manifest is missing or unreadable, the first finding is about the manifest. It has status FAIL, check MANIFEST, path rel and hint MANIFEST_HINT. A missing manifest gives problem MISSING with message f"The manifest {rel} is missing.". An unreadable one gives problem UNREADABLE with message f"The manifest {rel} cannot be read.".
    - Then each target gets the first rule below that applies. Screen, state, persona, device, theme and path come from the Screenshot, and the FAIL findings have the hint HINT.format(screen=shot.screen):
      1. The interface is native: NOTE / SCREENSHOT / NOT_CAPTURED, message NATIVE_MESSAGE, no hint.
      2. root / shot.path is not a file: FAIL / SCREENSHOT / MISSING, message f"The screenshot {shot.path} is missing.".
      3. shot.mockup is in stale: FAIL / SCREENSHOT / STALE, message f"The screenshot {shot.path} is stale: its mock-up {shot.mockup} is stale.".
      4. The manifest is missing or unreadable: FAIL / SCREENSHOT / STALE, message f"The screenshot {shot.path} is stale: the manifest {rel} cannot be used.".
      5. The manifest has no entry for shot.path, or entry.sources != shot.sources: FAIL / SCREENSHOT / STALE, message f"The screenshot {shot.path} is stale: its mock-up or the capture settings changed.".
      6. size(root / shot.path) is None: FAIL / SCREENSHOT / UNREADABLE, message f"The screenshot {shot.path} is not a PNG file.".
      7. The size differs from (entry.width_px, entry.height_px): FAIL / SCREENSHOT / WRONG_SIZE, message f"The screenshot {shot.path} is {width}x{height} px, not {entry.width_px}x{entry.height_px}.".
      8. Otherwise no finding.
    - It never writes a file and never starts a browser.

Built on these names, which it never redefines:
- FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding).
- FreshnessCheck, FreshnessProblem and FreshnessStatus (hscaffold.model.module.spec.freshness.enums).
- Screenshot (hscaffold.model.module.spec.screenshot.screenshot): path, origin, screen, state, persona, interface, device, theme, mockup, sources.
- Mockup (hscaffold.model.module.spec.mockup.mockup).
- InterfaceConfig (hscaffold.model.core.config.interface.config).
- DeviceConfig (hscaffold.model.core.config.interface.device.config).
- InterfaceEngine and InterfaceKind (hscaffold.model.core.config.interface.enums).
- ScreenshotManifestFile (hscaffold.module.spec.screenshot.manifest.manifest): NAME = "gui-manifest.json", path(folder), read(path), write(path, manifest).
- ScreenshotManifest (hscaffold.model.module.spec.screenshot.manifest.manifest): version, entries, entry(path) -> Optional[ScreenshotEntry].
- ScreenshotEntry: path, screen, state, persona, device, theme, sources, width_px, height_px, digest, browser, system.
- SESpecScreenshotManifestUnreadable (hscaffold.module.spec.screenshot.exception).
- ScreenshotSources (hscaffold.module.spec.screenshot.source.source): digest(mockup, device, theme, capture).
- CaptureConfig (hscaffold.model.core.config.interface.capture.config).

### <a id="k04"></a>K04: Tests of the orphan finder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/freshness/orphan/test_orphan.py`

**Done when:** The file exists and `uv run ruff check tests/module/spec/freshness/orphan` passes. `uv run pytest tests/module/spec/freshness/orphan -n 2` fails only because hscaffold.module.spec.freshness.orphan cannot be imported yet.

**Brief:**

Write the tests of OrphanFinder, before the code. It covers step 6 of UC-F10-05: it lists the mock-ups and screenshots whose state, device or theme is no longer declared, as orphaned. They are NOTE findings, which never change the exit code (S-F10-01, TICKET acceptance criterion 10).

Specifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md, S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md, E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md (lifecycle Orphaned), E-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md (lifecycle Orphaned). Rules: AGENT.md "Tests", with real files in tmp_path.

One class, TestOrphanFinder, in tests/module/spec/freshness/orphan/test_orphan.py. Cover these cases:
- An html file under &lt;mockups>/&lt;owner>/states/ (also below a persona folder) that is not in expected gives one NOTE / mock-up / orphaned finding with its path.
- A png file under &lt;screenshots> that is not in expected gives a NOTE / screenshot / orphaned finding.
- An expected file gives no finding.
- A hidden staging file (a name starting with ".") and a file that is neither html nor png are left out.
- Missing folders give no finding.
- The findings are sorted by path, and the paths use "/" on every system.
- Nothing is written.

Interface (the tests and the code meet on it): hscaffold.module.spec.freshness.orphan.orphan (src/hscaffold/module/spec/freshness/orphan/orphan.py):
class OrphanFinder:
  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  (stores self.root and its own logger)
  def find(self, mockups: str, screenshots: str, expected: Sequence[str]) -> List[FreshnessFinding]
    - mockups and screenshots are the mock-ups folder and the screenshots folder, relative to root, with "/" separators. expected holds the relative posix paths of every mock-up and screenshot the declared states call for.
    - It looks at every "*.html" file below root / mockups / &lt;owner> / "states" (at any depth) and every "*.png" file below root / screenshots (at any depth), leaving out any file whose name starts with ".".
    - Each file whose relative posix path is not in expected gives one finding: FreshnessFinding(status=FreshnessStatus.NOTE, check=FreshnessCheck.MOCKUP or FreshnessCheck.SCREENSHOT, problem=FreshnessProblem.ORPHANED, path=&lt;relative posix path>, message=...), with screen, state, device, theme and hint left None.
    - The message is f"The mock-up {path} matches no declared screen, state or device." for an html file, and f"The screenshot {path} matches no declared screen, state, device or theme." for a png file.
    - The findings are sorted by path. A missing folder gives none. It never writes a file.

Built on these names, which it never redefines: FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding), and FreshnessCheck, FreshnessProblem and FreshnessStatus (hscaffold.model.module.spec.freshness.enums).

### <a id="k05"></a>K05: Tests of the check's scope and its usage errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/freshness/scope/test_scope.py`
- `tests/module/spec/freshness/exception/test_spec_freshness_errors.py`

**Done when:** Both files exist and `uv run ruff check tests/module/spec/freshness/scope tests/module/spec/freshness/exception` passes. `uv run pytest tests/module/spec/freshness/scope tests/module/spec/freshness/exception -n 2` fails only because the modules cannot be imported yet.

**Brief:**

Write the tests of FreshnessScope and of the freshness errors, before the code. They cover alternative flow 1a of UC-F10-05 and TICKET acceptance criterion 12: `--screen <ID>` checks only that screen, and `--changed --base <ref>` only the screens whose sources the change touches, everything else being resolved against the whole tree. A wrong use of the options exits 2.

Specifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md, BR-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md, S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md (exit code 2 when the check cannot run). Rules: AGENT.md "Tests"; a coroutine runs through asyncio.run, never in an async test (the async-test convention).

- tests/module/spec/freshness/exception/test_spec_freshness_errors.py: one TestSpecFreshnessErrors class. Check the bases, check the EXIT_CODE of each (FAILURE and USAGE), and check that both are importable from hscaffold.module.spec.freshness.exception.
- tests/module/spec/freshness/scope/test_scope.py: one TestFreshnessScope class. Cover these cases:
  - validate() refuses --changed without --base, and --base without --changed.
  - is_partial().
  - pages() returns None for the whole tree.
  - --screen selects that screen's page, case-insensitively, and refuses an unknown ID.
  - --changed selects a page when its entity page changed, when its design tokens or its mock-up file changed, or when the page itself changed, and leaves the others out.
  - Both options give the intersection.
  - changed_files() runs on a real Git repository made in tmp_path (git init, commit, change a file), returns the changed files, and raises SESpecBaseUnreadable for an unknown base.
  Build ScreenState, Mockup, Screenshot and InterfaceConfig models directly.

Interface (the tests and the code meet on it): hscaffold.module.spec.freshness.exception re-exports these errors in a sorted __all__. They are defined in src/hscaffold/module/spec/freshness/exception/spec_freshness_errors.py:
- class SESpecFreshnessError(SESpecError), first in the file; SESpecError comes from hscaffold.module.spec.exception. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (ExitCode from hscaffold.core.exception.enums).
- class SESpecFreshnessOptionsInvalid(SESpecFreshnessError), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. It is built like every SESpecError, from the message and the action: SESpecFreshnessOptionsInvalid("&lt;message>", "&lt;action>").

hscaffold.module.spec.freshness.scope.scope (src/hscaffold/module/spec/freshness/scope/scope.py):
class FreshnessScope:
  def __init__(self, root: Path, screen: Optional[str] = None, changed: bool = False, base: Optional[str] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None
    It stores self.root, self.screen, self.changed, self.base and self.git (a new GitProcess when None; GitProcess comes from hscaffold.core.git.process.process), and its own logger.
  def validate(self) -> None: raises SESpecFreshnessOptionsInvalid when changed is True and base is None or blank, or when base is given and changed is False.
  def is_partial(self) -> bool: True when screen is not None or changed is True.
  def pages(self, states: Sequence[ScreenState], items: Sequence[Tuple[Mockup, ScreenState]], shots: Sequence[Screenshot], interfaces: Sequence[InterfaceConfig], problems: Sequence[str], changed: Optional[Sequence[str]]) -> Optional[Set[str]]
    - It returns None when is_partial() is False: the whole tree is checked.
    - Otherwise it returns the set of screen page paths to check, relative posix, as in ScreenState.page. A problem has the form "&lt;page>:&lt;line>: &lt;reason>", and its page is the text before the first ":".
    - The screen filter (screen given) keeps the pages of the states whose screen equals self.screen, case-insensitively, and the problem pages whose file name starts with self.screen.lower() + "-". It raises SESpecFreshnessOptionsInvalid when nothing matches.
    - The change filter (changed is not None) keeps a state's page when a changed file is one of these: the page itself; a source of one of its mock-ups, that is MockupSources(root).paths(state, mockup.persona, tokens) made relative posix, where tokens is the design_tokens of the interface named mockup.interface; one of its mock-up files (Mockup.path); or one of the screenshot files (Screenshot.path) of a shot whose screen is that state's screen. It keeps a problem's page when the page itself is in changed.
    - When both filters are given, the result is their intersection.
  async def changed_files(self) -> Optional[List[str]]: None when changed is False. Otherwise base = SpecGateBase(self.root, self.git), commit = await base.resolve(self.base), and it returns await base.changed(commit). It raises SESpecBaseUnreadable (hscaffold.module.spec.exception) when the base cannot be read.
  The async method is declared after the sync ones.

Built on these names, which it never redefines:
- ScreenState (hscaffold.model.module.spec.mockup.state.state).
- Mockup (hscaffold.model.module.spec.mockup.mockup).
- Screenshot (hscaffold.model.module.spec.screenshot.screenshot).
- InterfaceConfig (hscaffold.model.core.config.interface.config).
- MockupSources (hscaffold.module.spec.mockup.source.source).
- SpecGateBase (hscaffold.module.spec.gate.base.base): async resolve(reference) -> str and async changed(commit) -> List[str].

### <a id="k06"></a>K06: Tests of the freshness report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/freshness/report/test_report.py`

**Done when:** The file exists and `uv run ruff check tests/module/spec/freshness/report` passes. `uv run pytest tests/module/spec/freshness/report -n 2` fails only because hscaffold.module.spec.freshness.report cannot be imported yet.

**Brief:**

Write the tests of FreshnessReport, before the code. It writes the S-F10-01 report: one line per gap, each starting with its status word. In plain mode it prints only the findings, and nothing at all when there are none. On a terminal it adds the header and the result line. --format json gives the same findings for CI.

Specifications: S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md, UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md (alternative flows 1b and 2a), BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md, NFR-PLAT-01 docs/specs/05-non-functional/platforms.md. Rules: AGENT.md "Tests".

One class, TestFreshnessReport, in tests/module/spec/freshness/report/test_report.py. Build a TerminalConsole in plain mode and one in terminal mode, writing to a stream you read. See how the T3.11 tests do it in tests/module/spec/screenshot/report/test_report.py and tests/module/spec/screenshot/conftest.py, and import from there where it fits, without editing them. Cover these cases:
- line() gives the exact text, with and without device, theme and hint.
- ordered() puts FAIL before NOTE, then sorts by screen and by state.
- Plain text with no finding prints nothing (TICKET acceptance criterion 5), and plain text with findings prints only their lines.
- Terminal text prints the header and `Result  FAIL: ...` with a FAIL finding, and `Result  ok` with only NOTE findings.
- JSON prints one object whose findings have screen, state, device, theme, check and message, with failures and notes counted. Covers acceptance criterion 11.
- write_off() prints the off message in text (acceptance criterion 6), and an object with off true in JSON.

Interface (the tests and the code meet on it): hscaffold.module.spec.freshness.report.report (src/hscaffold/module/spec/freshness/report/report.py):
class FreshnessReport:
  OFF_MESSAGE: ClassVar[str] = "No graphical interface declared: nothing to check."
  def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    It stores self.console (TerminalConsole from hscaffold.core.terminal.output.console.console) and its own logger. Plain mode is console.probe.is_plain().
  def ordered(self, findings: Sequence[FreshnessFinding]) -> List[FreshnessFinding]
    It sorts by the key (status is not FreshnessStatus.FAIL, screen or "", state or "", check rank, device or "", theme or "", path or ""). The check ranks are PAGE 0, MANIFEST 1, MOCKUP 2 and SCREENSHOT 3.
  def line(self, finding: FreshnessFinding) -> str
    It joins these parts with two spaces ("  ".join):
    - finding.status.value.upper()
    - screen or "-"
    - f"state {state or '-'}"
    - check.value
    - problem.value
    - when device is set: f"{device} {theme}" if theme is set, else device
    - message
    - when hint is set: f"run: {hint}"
  def write_off(self, report_format: FreshnessReportFormat) -> None
    TEXT writes OFF_MESSAGE. JSON writes json.dumps({"findings": [], "failures": 0, "notes": 0, "off": True}, sort_keys=True, indent=2, ensure_ascii=True).
  def write_findings(self, findings: Sequence[FreshnessFinding], report_format: FreshnessReportFormat, screens: int, states: int) -> None
    - JSON, in every mode: one console.write of json.dumps({"findings": [finding.model_dump(mode="json") for finding in findings], "failures": &lt;number of FAIL findings>, "notes": &lt;number of NOTE findings>, "off": False}, sort_keys=True, indent=2, ensure_ascii=True).
    - TEXT in plain mode: one console.write(self.line(finding)) per finding, in the order given, and nothing else, so nothing at all when there is no finding.
    - TEXT on a terminal: first f"Checking {screens} screens, {states} states", then the finding lines. Then, when a FAIL finding exists, f"Result  FAIL: {failures} gaps in {failed} screens. Exit code 1.", where failed is the number of distinct screens of the FAIL findings. Otherwise f"ok  {states} states, all complete and fresh" then "Result  ok".
    - It writes only through console.write. NOTE findings never make it print FAIL.

Built on these names, which it never redefines: FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding), and FreshnessCheck, FreshnessProblem, FreshnessReportFormat and FreshnessStatus (hscaffold.model.module.spec.freshness.enums).

### <a id="k07"></a>K07: Tests of the freshness check flow on a real project

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/freshness/freshness/conftest.py`
- `tests/module/spec/freshness/freshness/helpers.py`
- `tests/module/spec/freshness/freshness/test_missing.py`
- `tests/module/spec/freshness/freshness/test_stale.py`
- `tests/module/spec/freshness/freshness/test_clean.py`
- `tests/module/spec/freshness/freshness/test_partial.py`

**Done when:** The six files exist, the folder holds at most five Python files besides conftest.py, `uv run ruff check tests/module/spec/freshness/freshness` passes and `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/module/spec/freshness/freshness -n 2` fails only because hscaffold.module.spec.freshness.freshness cannot be imported yet.

**Brief:**

Write the end-to-end tests of SpecFreshness.check(), before the code. Each one runs on a real project written to tmp_path: harness.yaml with modules.specs true and a gui section, screen pages with their States section, entity and persona pages, mock-ups stamped with their fingerprint, PNG screenshots and gui-manifest.json. The flow starts no browser.

Specifications (each test names the criterion it covers): UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md, BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md, BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md, BR-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md, E-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md, E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md, E-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md, FL-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-01-from-specifications-to-screenshots.md, S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md, NFR-PLAT-01 docs/specs/05-non-functional/platforms.md. Rules: AGENT.md "Tests": the folder holds at most five Python files besides conftest.py; one Test&lt;Subject> class per file; helpers in helpers.py, imported by full path; fixtures in conftest.py; no mocks; a coroutine through asyncio.run.

Build the project the way the T3.11 tests do. Import their builders from tests/module/spec/screenshot/helpers.py and conftest.py where they fit, without editing them. Make the mock-ups and the manifest fresh with MockupSources, MockupFile.stamp, ScreenshotSources.digest and ScreenshotManifestFile.write.

- test_missing.py (TestMissing) covers these criteria:
  - 1: a screen page with three states and two mock-ups exits FAILURE and names the screen and the state with no mock-up.
  - 2: no dark screenshot names the screen, state, device and theme.
  - 7: a `none: <reason>` state asks for no mock-up.
  - 8a: a missing mock-up gives one missing mock-up and its missing screenshots.
  - 3a: a page with no States section is a page finding.
  - 11: with --format json, the findings have screen, state, device, theme, check and message, with the same exit code as the text report.
- test_stale.py (TestStale) covers these criteria:
  - 3: an entity page changed after the screenshots makes stale the pictures of the screens that show the entity, and no other.
  - 8: a manifest that is missing or unreadable makes every screenshot stale and names the manifest, with exit FAILURE.
- test_clean.py (TestClean) covers these criteria:
  - 5: a complete and fresh project prints nothing in plain mode and exits SUCCESS.
  - 4: a copy made with shutil.copytree and os.utime set to other times gives the same findings and exit code.
  - 6: no gui declared prints the off message, exits SUCCESS and changes no file.
  - 10: only an orphaned picture, or a native desktop interface, gives NOTE lines and exits SUCCESS.
  - In every case no file of the project changes: compare the bytes before and after.
- test_partial.py (TestPartial) covers criterion 12:
  - --screen checks only that screen.
  - --changed --base on a Git repository made in tmp_path checks only the screens whose sources the change touches.
  - --changed without --base raises SESpecFreshnessOptionsInvalid.
  - A missing harness.yaml raises SELifecycleConfigRefused (criterion 9).
  - A missing specifications folder raises SESpecFolderMissing.

Interface (the tests and the code meet on it): hscaffold.module.spec.freshness.freshness (src/hscaffold/module/spec/freshness/freshness.py; the package hscaffold.module.spec.freshness has an __init__.py):
class SpecFreshness(SpecFlow)  (SpecFlow from hscaffold.module.spec.flow)
  COMMAND: ClassVar[str] = "hscaffold spec gui check"
  def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, screen: Optional[str] = None, changed: bool = False, base: Optional[str] = None, report_format: FreshnessReportFormat = FreshnessReportFormat.TEXT, git: Optional[GitProcess] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    It calls super().__init__(roots, folder, console) and stores the options and its own logger. ScopeRoots comes from hscaffold.model.module.lifecycle.root.roots, GitProcess from hscaffold.core.git.process.process and TerminalConsole from hscaffold.core.terminal.output.console.console.
  def check(self) -> ExitCode
    1. scope = FreshnessScope(self.root, screen, changed, base, git), then scope.validate().
    2. config = self._spec_config(). When config.gui is None or not config.gui.is_declared: FreshnessReport(self.console).write_off(report_format), then return ExitCode.SUCCESS, having written no file.
    3. self.folder = self._normalised_folder(self.folder). Raise SESpecFolderMissing (hscaffold.module.spec.exception) when root / folder is not a folder.
    4. states, problems = ScreenStateReader(self.root, self.folder).states(config.gui.states).
    5. items, found = SpecMockups(self.roots, engine_version, self.folder).targets(config, states), then problems += found.
    6. shots = SpecScreenshots(self.roots, engine_version, self.folder).screenshot_targets(config, states)[0]. The problems it returns are left out, because the mock-up checks report them.
    7. changed_files = asyncio.run(scope.changed_files()), then pages = scope.pages(states, items, [shot for shot, _, _ in shots], config.gui.interfaces, problems, changed_files). When pages is not None, keep only the states, items, shots and problems of those pages.
    8. The findings are these:
       - each problem "&lt;page>:&lt;line>: &lt;reason>" gives a FreshnessFinding(status=FAIL, check=PAGE, problem=INVALID, message=&lt;the problem text>, path=&lt;page>);
       - MockupFreshness(self.root).judge(items, config.gui.interfaces);
       - ScreenshotFreshness(self.root).missing(mockup, interface) for each mock-up that judge found MISSING;
       - ScreenshotFreshness(self.root).judge(shots, self.root / &lt;screenshots folder> / ScreenshotManifestFile.NAME, &lt;the paths of the mock-ups found STALE>), where the screenshots folder is SpecScreenshots(...).screenshots_folder(config);
       - only when scope.is_partial() is False: OrphanFinder(self.root).find(&lt;mockups folder>, &lt;screenshots folder>, &lt;the Mockup.path of every item and the Screenshot.path of every shot>), where the mockups folder is SpecMockups(...).mockups_folder(config).
    9. report = FreshnessReport(self.console), then report.write_findings(report.ordered(findings), report_format, screens=&lt;the number of distinct pages of the states kept>, states=&lt;the number of states kept>).
    10. Return ExitCode.FAILURE when a finding has status FAIL, else ExitCode.SUCCESS. NOTE findings never change it.
    It raises SELifecycleConfigRefused (a missing, unreadable or invalid harness.yaml, an invalid gui key included), SESpecModuleOff, SESpecFolderInvalid, SESpecFolderMissing, SESpecPageUnreadable, SESpecBaseUnreadable and SESpecFreshnessOptionsInvalid.
    It writes no file, starts no browser and makes no network call. Git is used only for --changed.

The classes of this ticket it calls:
- FreshnessScope(root, screen, changed, base, git), from hscaffold.module.spec.freshness.scope.scope, with validate(), is_partial(), pages(...) and async changed_files().
- MockupFreshness(root).judge(items, interfaces), from hscaffold.module.spec.freshness.mockup.mockup.
- ScreenshotFreshness(root), from hscaffold.module.spec.freshness.screenshot.screenshot, with missing(mockup, interface) and judge(targets, manifest, stale).
- OrphanFinder(root).find(mockups, screenshots, expected), from hscaffold.module.spec.freshness.orphan.orphan.
- FreshnessReport(console), from hscaffold.module.spec.freshness.report.report, with ordered, line, write_off and write_findings.
- FreshnessFinding, from hscaffold.model.module.spec.freshness.finding.finding.
- FreshnessCheck, FreshnessProblem, FreshnessReportFormat and FreshnessStatus, from hscaffold.model.module.spec.freshness.enums.
- SESpecFreshnessOptionsInvalid, from hscaffold.module.spec.freshness.exception.

The prerequisites it calls, never redefined:
- ScreenStateReader(root, folder).states(names), from hscaffold.module.spec.mockup.state.state.
- SpecMockups(roots, engine_version, folder), from hscaffold.module.spec.mockup.mockup, with targets(config, states) -> Tuple[List[Tuple[Mockup, ScreenState]], List[str]] and mockups_folder(config) -> str.
- SpecScreenshots(roots, engine_version, folder), from hscaffold.module.spec.screenshot.screenshot, with screenshot_targets(config, states) -> Tuple[List[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], List[str]] and screenshots_folder(config) -> str.
- ScreenshotManifestFile.NAME = "gui-manifest.json".
- GuiConfig.is_declared, states and interfaces.
- ExitCode, from hscaffold.core.exception.enums.

### <a id="k08"></a>K08: Tests of the hscaffold spec gui check command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/command/spec/gui/test_check.py`

**Done when:** The file exists and `uv run ruff check tests/command/spec/gui` passes. `uv run pytest tests/command/spec/gui -n 2` fails only because hscaffold.command.spec.gui.check does not exist yet, or because `check` is not yet a command of the gui group.

**Brief:**

Write the tests of the command `hscaffold spec gui check`, before the code. Run it through Typer on the real application, as tests/command/spec/screenshot/test_command.py does for `spec gui screenshots` (read it and copy its way of building the app and the project). Each test checks the exit codes of S-F10-01: 0 clean or off, 1 with a gap, 2 when the check could not run.

Specifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md (Trigger, Commands and configuration, error flow 2b), S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md, BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md, the repository layout docs/specs/03-technical/repository-layout.md (a command holds no logic and calls a module). Rules: AGENT.md "Tests"; tests/command/spec/ already holds five test files, so this one goes in tests/command/spec/gui/.

One class, TestSpecGuiCheckCommand, in tests/command/spec/gui/test_check.py. Cover these cases:
- `spec gui --help` lists check.
- `spec gui check --help` lists --screen, --changed, --base, --format and --folder.
- No harness.yaml, and an invalid gui key, each exit 2 with a message saying so. Covers TICKET acceptance criterion 9.
- --changed without --base exits 2.
- A project with no gui declared exits 0 and prints the off message. Covers acceptance criterion 6.
- A project with a missing mock-up exits 1.
- The same project with --format json exits 1 and prints JSON that parses, with the findings fields. Covers acceptance criterion 11.

Interface (the tests and the code meet on it): hscaffold.command.spec.gui.check (src/hscaffold/command/spec/gui/check.py):
class SpecGuiCheckCommand(LifecycleCommand)  (LifecycleCommand from hscaffold.command.lifecycle.lifecycle)
  NAME: ClassVar[str] = "check". HELP, SCREEN_HELP, CHANGED_HELP, BASE_HELP, FORMAT_HELP and FOLDER_HELP are ClassVar[str] help texts.
  def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None
    It calls super().__init__(), then stores its own logger and self.version = version or PackageVersion(). PackageVersion comes from hscaffold.core.terminal.version.version.
  def callback(self) -> Callable[..., None]: returns self.check.
  def register(self, app: typer.Typer) -> None: app.command(name=self.NAME, help=self.HELP)(self.check).
  def check(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option("--screen", help=SpecGuiCheckCommand.SCREEN_HELP)] = None, changed: Annotated[bool, typer.Option("--changed", help=SpecGuiCheckCommand.CHANGED_HELP)] = False, base: Annotated[Optional[str], typer.Option("--base", help=SpecGuiCheckCommand.BASE_HELP)] = None, report_format: Annotated[FreshnessReportFormat, typer.Option("--format", help=SpecGuiCheckCommand.FORMAT_HELP)] = FreshnessReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option("--folder", help=SpecGuiCheckCommand.FOLDER_HELP)] = None) -> None
    Its body is code = SpecFreshness(self._roots(), self.version.read(), folder, screen, changed, base, report_format).check(), then self._leave(ctx, code). It holds no branch, loop, try, with or comprehension.
  The method names follow the existing commands (SpecScreenshotsCommand in hscaffold.command.spec.gui.screenshots).

hscaffold.command.spec.mockups.SpecMockupsCommand.register(app) adds SpecGuiCheckCommand(version=self.version).register(group) to the gui group, beside SpecScreenshotsCommand.

Command line: hscaffold spec gui check [--screen &lt;ID>] [--changed --base &lt;ref>] [--format text|json] [--folder &lt;path>].
Exit codes: 0 when clean or the capability is off; 1 with a FAIL finding; 2 when the check cannot run (SELifecycleConfigRefused, SESpecFolderMissing, SESpecFolderInvalid, SESpecBaseUnreadable, SESpecFreshnessOptionsInvalid).
SpecFreshness comes from hscaffold.module.spec.freshness.freshness, and FreshnessReportFormat (JSON = "json", TEXT = "text") from hscaffold.model.module.spec.freshness.enums.

### <a id="k09"></a>K09: The freshness finding model and its enums

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K11](#k11), [K12](#k12), [K14](#k14), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/freshness/__init__.py`
- `src/hscaffold/model/module/spec/freshness/enums.py`
- `src/hscaffold/model/module/spec/freshness/finding/__init__.py`
- `src/hscaffold/model/module/spec/freshness/finding/finding.py`
- `src/hscaffold/model/module/spec/freshness/finding/exception/__init__.py`
- `src/hscaffold/model/module/spec/freshness/finding/exception/freshness_finding_exceptions.py`

**Done when:** `uv run pytest tests/model/module/spec/freshness -n 2` passes and `uv run pytest tests/convention -n 2` passes. `uv run mypy src/hscaffold/model/module/spec/freshness` and `uv run ruff check src/hscaffold/model/module/spec/freshness` are clean.

**Brief:**

Write the models of the freshness check exactly as the interface pins them, so that the tests of K01 pass. FreshnessFinding is one finding of the S-F10-01 report, and the enums are its status, check, problem and report format.

Specifications: S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md, UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md, E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md, E-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md, D37 docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md, D38 docs/specs/06-decisions/technical/d38-kebab-case-data-names.md, repository layout docs/specs/03-technical/repository-layout.md.

Rules: AGENT.md sections "Models", "Pydantic models", "Exceptions", "Data and enums" and "Docstrings and comments". Concretely:
- Every field has a Field(description=...) and a validate_&lt;field> validator in mode="before", with no @classmethod.
- Strings are stripped and an empty one is refused. A bool is refused. None becomes the default.
- The model imports only hscaffold.model and hscaffold.core.exception, and never logs.
- Grouped exceptions come base first, and exception/__init__.py re-exports them in a sorted __all__.
- The enums are @unique, sorted, with their members under Attributes:.

Copy the shape of an existing model of the same layer: Mockup in src/hscaffold/model/module/spec/mockup/mockup.py and its exception package.

Interface (the tests and the code meet on it): Package hscaffold.model.module.spec.freshness (folder src/hscaffold/model/module/spec/freshness/).

hscaffold.model.module.spec.freshness.enums (enums.py: each enum is a @unique StrEnum, sorted by name, with kebab-case values):
- class FreshnessCheck(StrEnum): MANIFEST = "manifest"; MOCKUP = "mock-up"; PAGE = "page"; SCREENSHOT = "screenshot"
- class FreshnessProblem(StrEnum): INVALID = "invalid"; MISSING = "missing"; NOT_CAPTURED = "not-captured"; ORPHANED = "orphaned"; STALE = "stale"; UNREADABLE = "unreadable"; WRONG_SIZE = "wrong-size"
- class FreshnessReportFormat(StrEnum): JSON = "json"; TEXT = "text"
- class FreshnessStatus(StrEnum): FAIL = "fail"; NOTE = "note"

hscaffold.model.module.spec.freshness.finding.finding:
- class FreshnessFinding(pydantic.BaseModel) with model_config = ConfigDict(extra="forbid", frozen=True)
  ClassVars: SCREEN_PATTERN: ClassVar[str] = r"^S-F[1-9][0-9]*-[0-9]{2,}$"; WORD_PATTERN: ClassVar[str] = r"^[A-Za-z0-9-]+$"; PERSONA_PATTERN: ClassVar[str] = r"^U[0-9]+$"; DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"
  Each field has a Field(description=...) and a validate_&lt;field> validator in mode="before" that raises the field's exception:
  - status: FreshnessStatus, required: a member or its value, anything else raises SEFreshnessFindingInvalidStatus
  - check: FreshnessCheck, required, else SEFreshnessFindingInvalidCheck
  - problem: FreshnessProblem, required, else SEFreshnessFindingInvalidProblem
  - message: str, required, a str only, stripped and non-empty, else SEFreshnessFindingInvalidMessage
  - screen: Optional[str] = None, stripped, matching SCREEN_PATTERN, else SEFreshnessFindingInvalidScreen
  - state: Optional[str] = None, matching WORD_PATTERN, else SEFreshnessFindingInvalidState
  - persona: Optional[str] = None, matching PERSONA_PATTERN, else SEFreshnessFindingInvalidPersona
  - device: Optional[str] = None, matching WORD_PATTERN, else SEFreshnessFindingInvalidDevice
  - theme: Optional[str] = None, matching WORD_PATTERN, else SEFreshnessFindingInvalidTheme
  - path: Optional[str] = None, stripped and non-empty, a relative posix path (no backslash, no leading "/", no drive letter, no "." or ".." segment), else SEFreshnessFindingInvalidPath
  - hint: Optional[str] = None, stripped and non-empty, else SEFreshnessFindingInvalidHint
  None stays None for every optional field. A bool, a number, a list or a dict is refused with the field's exception.
  model_dump(mode="json") gives the keys status, check, problem, message, screen, state, persona, device, theme, path and hint, with the enum values as strings.

hscaffold.model.module.spec.freshness.finding.exception re-exports every exception in a sorted __all__. They are defined in finding/exception/freshness_finding_exceptions.py:
- class SEInvalidFreshnessFindingException(SEInvalidModelException), first in the file; SEInvalidModelException comes from hscaffold.core.exception.base_exceptions
- SEFreshnessFindingInvalidCheck, SEFreshnessFindingInvalidDevice, SEFreshnessFindingInvalidHint, SEFreshnessFindingInvalidMessage, SEFreshnessFindingInvalidPath, SEFreshnessFindingInvalidPersona, SEFreshnessFindingInvalidProblem, SEFreshnessFindingInvalidScreen, SEFreshnessFindingInvalidState, SEFreshnessFindingInvalidStatus and SEFreshnessFindingInvalidTheme, each a subclass of SEInvalidFreshnessFindingException, sorted by name after it.

### <a id="k13"></a>K13: The scope of the check and its usage errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/freshness/exception/__init__.py`
- `src/hscaffold/module/spec/freshness/exception/spec_freshness_errors.py`
- `src/hscaffold/module/spec/freshness/scope/__init__.py`
- `src/hscaffold/module/spec/freshness/scope/scope.py`

**Done when:** `uv run pytest tests/module/spec/freshness/scope tests/module/spec/freshness/exception -n 2` passes and `uv run pytest tests/convention -n 2` passes. `uv run mypy src/hscaffold/module/spec/freshness/scope src/hscaffold/module/spec/freshness/exception` and `uv run ruff check` on both folders are clean.

**Brief:**

Write the freshness errors and FreshnessScope exactly as the interface pins them, so that the tests of K05 pass. The scope narrows the check to `--screen <ID>`, or to the screens whose sources `--changed --base <ref>` touches, while the fingerprints stay resolved against the whole tree. It refuses a wrong use of the options with exit code 2.

Specifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md (alternative flow 1a, and "Git is used only for --changed"), BR-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md, S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md (exit code 2).

Reuse SpecGateBase (hscaffold.module.spec.gate.base.base) for the Git base and the changed files, and MockupSources for the sources of a mock-up. Never call Git another way.

Rules: AGENT.md "File shape" (async methods after the sync ones), "Exceptions" (one family in spec_freshness_errors.py, base first; the package's __init__.py re-exports them in a sorted __all__; log at ERROR just before each raise), "Messages" (use the exception-and-log-messages skill), "Logging", "Docstrings and comments", "Typing" and "Imports".

Interface (the tests and the code meet on it): hscaffold.module.spec.freshness.exception re-exports these errors in a sorted __all__. They are defined in src/hscaffold/module/spec/freshness/exception/spec_freshness_errors.py:
- class SESpecFreshnessError(SESpecError), first in the file; SESpecError comes from hscaffold.module.spec.exception. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (ExitCode from hscaffold.core.exception.enums).
- class SESpecFreshnessOptionsInvalid(SESpecFreshnessError), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. It is built like every SESpecError, from the message and the action: SESpecFreshnessOptionsInvalid("&lt;message>", "&lt;action>").

hscaffold.module.spec.freshness.scope.scope (src/hscaffold/module/spec/freshness/scope/scope.py):
class FreshnessScope:
  def __init__(self, root: Path, screen: Optional[str] = None, changed: bool = False, base: Optional[str] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None
    It stores self.root, self.screen, self.changed, self.base and self.git (a new GitProcess when None; GitProcess comes from hscaffold.core.git.process.process), and its own logger.
  def validate(self) -> None: raises SESpecFreshnessOptionsInvalid when changed is True and base is None or blank, or when base is given and changed is False.
  def is_partial(self) -> bool: True when screen is not None or changed is True.
  def pages(self, states: Sequence[ScreenState], items: Sequence[Tuple[Mockup, ScreenState]], shots: Sequence[Screenshot], interfaces: Sequence[InterfaceConfig], problems: Sequence[str], changed: Optional[Sequence[str]]) -> Optional[Set[str]]
    - It returns None when is_partial() is False: the whole tree is checked.
    - Otherwise it returns the set of screen page paths to check, relative posix, as in ScreenState.page. A problem has the form "&lt;page>:&lt;line>: &lt;reason>", and its page is the text before the first ":".
    - The screen filter (screen given) keeps the pages of the states whose screen equals self.screen, case-insensitively, and the problem pages whose file name starts with self.screen.lower() + "-". It raises SESpecFreshnessOptionsInvalid when nothing matches.
    - The change filter (changed is not None) keeps a state's page when a changed file is one of these: the page itself; a source of one of its mock-ups, that is MockupSources(root).paths(state, mockup.persona, tokens) made relative posix, where tokens is the design_tokens of the interface named mockup.interface; one of its mock-up files (Mockup.path); or one of the screenshot files (Screenshot.path) of a shot whose screen is that state's screen. It keeps a problem's page when the page itself is in changed.
    - When both filters are given, the result is their intersection.
  async def changed_files(self) -> Optional[List[str]]: None when changed is False. Otherwise base = SpecGateBase(self.root, self.git), commit = await base.resolve(self.base), and it returns await base.changed(commit). It raises SESpecBaseUnreadable (hscaffold.module.spec.exception) when the base cannot be read.
  The async method is declared after the sync ones.

Built on these names, which it never redefines:
- ScreenState (hscaffold.model.module.spec.mockup.state.state).
- Mockup (hscaffold.model.module.spec.mockup.mockup).
- Screenshot (hscaffold.model.module.spec.screenshot.screenshot).
- InterfaceConfig (hscaffold.model.core.config.interface.config).
- MockupSources (hscaffold.module.spec.mockup.source.source).
- SpecGateBase (hscaffold.module.spec.gate.base.base): async resolve(reference) -> str and async changed(commit) -> List[str].

### <a id="k10"></a>K10: The mock-up freshness judge

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K09](#k09) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/freshness/mockup/__init__.py`
- `src/hscaffold/module/spec/freshness/mockup/mockup.py`

**Done when:** `uv run pytest tests/module/spec/freshness/mockup -n 2` passes and `uv run pytest tests/convention -n 2` passes. `uv run mypy src/hscaffold/module/spec/freshness/mockup` and `uv run ruff check src/hscaffold/module/spec/freshness/mockup` are clean.

**Brief:**

Write MockupFreshness exactly as the interface pins it, so that the tests of K02 pass. For each mock-up the declared states call for, it reports a missing file, or a stamped fingerprint that differs from its sources (stale).

Specifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md (steps 3 and 4), BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md, BR-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md, E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md, repository layout docs/specs/03-technical/repository-layout.md (the module layer uses only the layers below it).

Reuse MockupFile and MockupSources of T3.10, and never rewrite their fingerprint logic. Rules: AGENT.md "File shape" (one class; banners; async after sync), "Logging" (the logger is the last argument and stored by the class itself; DEBUG for each decision, INFO for what was judged; lazy arguments), "Docstrings and comments", "Typing" and "Imports" (group comments, absolute imports). It reads only and never writes.

Interface (the tests and the code meet on it): hscaffold.module.spec.freshness.mockup.mockup (src/hscaffold/module/spec/freshness/mockup/mockup.py):
class MockupFreshness:
  HINT: ClassVar[str] = "hscaffold spec gui mockups --screen {screen}"
  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  (stores self.root and its own logger)
  def judge(self, items: Sequence[Tuple[Mockup, ScreenState]], interfaces: Sequence[InterfaceConfig]) -> List[FreshnessFinding]
    For each (mockup, state), in order:
    - root / mockup.path is not a file: FreshnessFinding(status=FreshnessStatus.FAIL, check=FreshnessCheck.MOCKUP, problem=FreshnessProblem.MISSING, screen=mockup.screen, state=mockup.state, persona=mockup.persona, device=mockup.device, path=mockup.path, message=f"The mock-up {mockup.path} is missing.", hint=HINT.format(screen=mockup.screen)).
    - MockupFile().sources(root / mockup.path) != mockup.sources, a file with no stamp included: the same fields with problem=FreshnessProblem.STALE and message=f"The mock-up {mockup.path} is stale: one of its sources changed ({', '.join(sources)}).". Here sources is MockupSources(root).paths(state, mockup.persona, tokens), each made relative posix to root, and tokens is the design_tokens of the interface whose name is mockup.interface (None when no interface has that name).
    - Otherwise no finding. A skeleton mock-up counts as present.
    It never writes a file and never starts a browser.

Built on these names, which it never redefines:
- FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding), with the fields status, check, problem, message, screen, state, persona, device, theme, path and hint.
- FreshnessCheck (MANIFEST, MOCKUP, PAGE, SCREENSHOT), FreshnessProblem (INVALID, MISSING, NOT_CAPTURED, ORPHANED, STALE, UNREADABLE, WRONG_SIZE) and FreshnessStatus (FAIL, NOTE), from hscaffold.model.module.spec.freshness.enums.
- Mockup (hscaffold.model.module.spec.mockup.mockup): path, screen, state, interface, device, persona, sources, generated_by.
- ScreenState (hscaffold.model.module.spec.mockup.state.state): screen, owner, state, personas, entities, links, devices, images, page, line, and the property has_images.
- InterfaceConfig (hscaffold.model.core.config.interface.config): name, kind, devices, themes, design_tokens, screens_owner, engine.
- MockupFile (hscaffold.module.spec.mockup.file.file): sources(path) -> Optional[str], is_skeleton(path) -> bool, stamp(html, sources, generated_by, skeleton=False) -> str.
- MockupSources (hscaffold.module.spec.mockup.source.source): MockupSources(root).paths(state, persona, tokens) -> List[Path] and fingerprint(paths) -> str.

### <a id="k11"></a>K11: The screenshot freshness judge

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K09](#k09) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/freshness/screenshot/__init__.py`
- `src/hscaffold/module/spec/freshness/screenshot/screenshot.py`

**Done when:** `uv run pytest tests/module/spec/freshness/screenshot -n 2` passes and `uv run pytest tests/convention -n 2` passes. `uv run mypy src/hscaffold/module/spec/freshness/screenshot` and `uv run ruff check src/hscaffold/module/spec/freshness/screenshot` are clean.

**Brief:**

Write ScreenshotFreshness exactly as the interface pins it, so that the tests of K03 pass. For each screenshot target, it reports a missing PNG, a stale one (its mock-up is stale, the manifest cannot be used, or its recorded sources differ), an unreadable PNG and a wrong size. It reports a missing or unreadable gui-manifest.json once, naming it. A native desktop screenshot is a NOTE "not captured" and never a failure.

Specifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md (step 5, error flows 5b, 5c and 8a), BR-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md, E-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md, Q13 docs/specs/07-questions/q13-capture-of-native-desktop-applications.md.

Read the PNG size from its IHDR bytes with the standard library only: no browser, no image library. Reuse ScreenshotManifestFile of T3.11 to read the manifest. Rules: AGENT.md "File shape", "Logging" (WARNING for each stale or unreadable input it recovers from; never log a file's content), "Docstrings and comments", "Typing", "Data and enums" (match/case on the enums) and "Imports". It reads only.

Interface (the tests and the code meet on it): hscaffold.module.spec.freshness.screenshot.screenshot (src/hscaffold/module/spec/freshness/screenshot/screenshot.py):
class ScreenshotFreshness:
  PNG_SIGNATURE: ClassVar[bytes] = b"\x89PNG\r\n\x1a\n"
  NATIVE_MESSAGE: ClassVar[str] = "not captured: native toolkit, see Q13"
  HINT: ClassVar[str] = "hscaffold spec gui screenshots --screen {screen}"
  MANIFEST_HINT: ClassVar[str] = "hscaffold spec gui screenshots"
  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  (stores self.root and its own logger)
  def is_native(self, interface: InterfaceConfig) -> bool: True when interface.engine is InterfaceEngine.NATIVE, or when interface.engine is None and interface.kind is InterfaceKind.DESKTOP.
  def size(self, path: Path) -> Optional[Tuple[int, int]]: the (width, height) of a PNG, read big-endian from bytes 16 to 24 (the IHDR chunk). None when the file cannot be read, is shorter than 24 bytes or does not start with PNG_SIGNATURE.
  def missing(self, mockup: Mockup, interface: InterfaceConfig) -> List[FreshnessFinding]: for a mock-up that is missing, one finding per theme of interface.themes, in order. Each has screen, state, persona and device from the mock-up, the theme, and path None.
    - When is_native(interface): status NOTE, check SCREENSHOT, problem NOT_CAPTURED, message NATIVE_MESSAGE, no hint.
    - Otherwise: status FAIL, check SCREENSHOT, problem MISSING, message f"The screenshot of {mockup.path} in the {theme} theme is missing, as its mock-up is.", hint HINT.format(screen=mockup.screen).
  def judge(self, targets: Sequence[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], manifest: Path, stale: Sequence[str]) -> List[FreshnessFinding]
    - manifest is the absolute path of gui-manifest.json. rel is that path relative posix to root. stale holds the Mockup.path of each stale mock-up.
    - It reads the manifest once, with ScreenshotManifestFile().read(manifest), when manifest.is_file(). It catches SESpecScreenshotManifestUnreadable and never raises it.
    - When at least one target's interface is not native and the manifest is missing or unreadable, the first finding is about the manifest. It has status FAIL, check MANIFEST, path rel and hint MANIFEST_HINT. A missing manifest gives problem MISSING with message f"The manifest {rel} is missing.". An unreadable one gives problem UNREADABLE with message f"The manifest {rel} cannot be read.".
    - Then each target gets the first rule below that applies. Screen, state, persona, device, theme and path come from the Screenshot, and the FAIL findings have the hint HINT.format(screen=shot.screen):
      1. The interface is native: NOTE / SCREENSHOT / NOT_CAPTURED, message NATIVE_MESSAGE, no hint.
      2. root / shot.path is not a file: FAIL / SCREENSHOT / MISSING, message f"The screenshot {shot.path} is missing.".
      3. shot.mockup is in stale: FAIL / SCREENSHOT / STALE, message f"The screenshot {shot.path} is stale: its mock-up {shot.mockup} is stale.".
      4. The manifest is missing or unreadable: FAIL / SCREENSHOT / STALE, message f"The screenshot {shot.path} is stale: the manifest {rel} cannot be used.".
      5. The manifest has no entry for shot.path, or entry.sources != shot.sources: FAIL / SCREENSHOT / STALE, message f"The screenshot {shot.path} is stale: its mock-up or the capture settings changed.".
      6. size(root / shot.path) is None: FAIL / SCREENSHOT / UNREADABLE, message f"The screenshot {shot.path} is not a PNG file.".
      7. The size differs from (entry.width_px, entry.height_px): FAIL / SCREENSHOT / WRONG_SIZE, message f"The screenshot {shot.path} is {width}x{height} px, not {entry.width_px}x{entry.height_px}.".
      8. Otherwise no finding.
    - It never writes a file and never starts a browser.

Built on these names, which it never redefines:
- FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding).
- FreshnessCheck, FreshnessProblem and FreshnessStatus (hscaffold.model.module.spec.freshness.enums).
- Screenshot (hscaffold.model.module.spec.screenshot.screenshot): path, origin, screen, state, persona, interface, device, theme, mockup, sources.
- Mockup (hscaffold.model.module.spec.mockup.mockup).
- InterfaceConfig (hscaffold.model.core.config.interface.config).
- DeviceConfig (hscaffold.model.core.config.interface.device.config).
- InterfaceEngine and InterfaceKind (hscaffold.model.core.config.interface.enums).
- ScreenshotManifestFile (hscaffold.module.spec.screenshot.manifest.manifest): NAME = "gui-manifest.json", path(folder), read(path), write(path, manifest).
- ScreenshotManifest (hscaffold.model.module.spec.screenshot.manifest.manifest): version, entries, entry(path) -> Optional[ScreenshotEntry].
- ScreenshotEntry: path, screen, state, persona, device, theme, sources, width_px, height_px, digest, browser, system.
- SESpecScreenshotManifestUnreadable (hscaffold.module.spec.screenshot.exception).
- ScreenshotSources (hscaffold.module.spec.screenshot.source.source): digest(mockup, device, theme, capture).
- CaptureConfig (hscaffold.model.core.config.interface.capture.config).

### <a id="k12"></a>K12: The orphan finder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K09](#k09) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/freshness/orphan/__init__.py`
- `src/hscaffold/module/spec/freshness/orphan/orphan.py`

**Done when:** `uv run pytest tests/module/spec/freshness/orphan -n 2` passes and `uv run pytest tests/convention -n 2` passes. `uv run mypy src/hscaffold/module/spec/freshness/orphan` and `uv run ruff check src/hscaffold/module/spec/freshness/orphan` are clean.

**Brief:**

Write OrphanFinder exactly as the interface pins it, so that the tests of K04 pass. It lists, as NOTE findings, the mock-up html files and screenshot png files that no declared screen, state, device or theme calls for.

Specifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md (step 6), S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md (NOTE for orphaned, never changing the exit code), E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md, E-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md, NFR-PLAT-01 docs/specs/05-non-functional/platforms.md (the same output on every system: posix paths, sorted).

Rules: AGENT.md "File shape", "Logging", "Docstrings and comments", "Typing" and "Imports". It reads only.

Interface (the tests and the code meet on it): hscaffold.module.spec.freshness.orphan.orphan (src/hscaffold/module/spec/freshness/orphan/orphan.py):
class OrphanFinder:
  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  (stores self.root and its own logger)
  def find(self, mockups: str, screenshots: str, expected: Sequence[str]) -> List[FreshnessFinding]
    - mockups and screenshots are the mock-ups folder and the screenshots folder, relative to root, with "/" separators. expected holds the relative posix paths of every mock-up and screenshot the declared states call for.
    - It looks at every "*.html" file below root / mockups / &lt;owner> / "states" (at any depth) and every "*.png" file below root / screenshots (at any depth), leaving out any file whose name starts with ".".
    - Each file whose relative posix path is not in expected gives one finding: FreshnessFinding(status=FreshnessStatus.NOTE, check=FreshnessCheck.MOCKUP or FreshnessCheck.SCREENSHOT, problem=FreshnessProblem.ORPHANED, path=&lt;relative posix path>, message=...), with screen, state, device, theme and hint left None.
    - The message is f"The mock-up {path} matches no declared screen, state or device." for an html file, and f"The screenshot {path} matches no declared screen, state, device or theme." for a png file.
    - The findings are sorted by path. A missing folder gives none. It never writes a file.

Built on these names, which it never redefines: FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding), and FreshnessCheck, FreshnessProblem and FreshnessStatus (hscaffold.model.module.spec.freshness.enums).

### <a id="k14"></a>K14: The freshness report, text and JSON

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K09](#k09) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/freshness/report/__init__.py`
- `src/hscaffold/module/spec/freshness/report/report.py`

**Done when:** `uv run pytest tests/module/spec/freshness/report -n 2` passes and `uv run pytest tests/convention -n 2` passes. `uv run mypy src/hscaffold/module/spec/freshness/report` and `uv run ruff check src/hscaffold/module/spec/freshness/report` are clean.

**Brief:**

Write FreshnessReport exactly as the interface pins it, so that the tests of K06 pass. It writes the S-F10-01 report. In plain mode it prints only the finding lines, each starting with its word, and nothing when the project is clean. On a terminal it adds the header and the result line. JSON gives the same findings. It also writes the capability-off message.

Specifications: S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md, UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md (postconditions, alternative flows 1b and 2a), BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md, NFR-PLAT-01 docs/specs/05-non-functional/platforms.md.

Write only through TerminalConsole.write, as ScreenshotReport (src/hscaffold/module/spec/screenshot/report/report.py) does, and read the plain mode from console.probe.is_plain(). Rules: AGENT.md "File shape", "Data and enums" (match/case on FreshnessReportFormat), "Logging" (INFO for what was reported), "Docstrings and comments", "Typing" (no Any or object: type the JSON with Dict, List and Union) and "Imports".

Interface (the tests and the code meet on it): hscaffold.module.spec.freshness.report.report (src/hscaffold/module/spec/freshness/report/report.py):
class FreshnessReport:
  OFF_MESSAGE: ClassVar[str] = "No graphical interface declared: nothing to check."
  def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    It stores self.console (TerminalConsole from hscaffold.core.terminal.output.console.console) and its own logger. Plain mode is console.probe.is_plain().
  def ordered(self, findings: Sequence[FreshnessFinding]) -> List[FreshnessFinding]
    It sorts by the key (status is not FreshnessStatus.FAIL, screen or "", state or "", check rank, device or "", theme or "", path or ""). The check ranks are PAGE 0, MANIFEST 1, MOCKUP 2 and SCREENSHOT 3.
  def line(self, finding: FreshnessFinding) -> str
    It joins these parts with two spaces ("  ".join):
    - finding.status.value.upper()
    - screen or "-"
    - f"state {state or '-'}"
    - check.value
    - problem.value
    - when device is set: f"{device} {theme}" if theme is set, else device
    - message
    - when hint is set: f"run: {hint}"
  def write_off(self, report_format: FreshnessReportFormat) -> None
    TEXT writes OFF_MESSAGE. JSON writes json.dumps({"findings": [], "failures": 0, "notes": 0, "off": True}, sort_keys=True, indent=2, ensure_ascii=True).
  def write_findings(self, findings: Sequence[FreshnessFinding], report_format: FreshnessReportFormat, screens: int, states: int) -> None
    - JSON, in every mode: one console.write of json.dumps({"findings": [finding.model_dump(mode="json") for finding in findings], "failures": &lt;number of FAIL findings>, "notes": &lt;number of NOTE findings>, "off": False}, sort_keys=True, indent=2, ensure_ascii=True).
    - TEXT in plain mode: one console.write(self.line(finding)) per finding, in the order given, and nothing else, so nothing at all when there is no finding.
    - TEXT on a terminal: first f"Checking {screens} screens, {states} states", then the finding lines. Then, when a FAIL finding exists, f"Result  FAIL: {failures} gaps in {failed} screens. Exit code 1.", where failed is the number of distinct screens of the FAIL findings. Otherwise f"ok  {states} states, all complete and fresh" then "Result  ok".
    - It writes only through console.write. NOTE findings never make it print FAIL.

Built on these names, which it never redefines: FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding), and FreshnessCheck, FreshnessProblem, FreshnessReportFormat and FreshnessStatus (hscaffold.model.module.spec.freshness.enums).

### <a id="k15"></a>K15: The freshness check flow SpecFreshness

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/freshness/__init__.py`
- `src/hscaffold/module/spec/freshness/freshness.py`

**Done when:** `uv run pytest tests/module/spec/freshness -n 2` passes and `uv run pytest tests/convention -n 2` passes. `uv run mypy src/hscaffold/module/spec/freshness` and `uv run ruff check src/hscaffold/module/spec/freshness` are clean.

**Brief:**

Write SpecFreshness, the flow of `hscaffold spec gui check`, exactly as the interface pins it, so that the tests of K07 pass. It is UC-F10-05 end to end, in the order of the interface:
1. It refuses wrong options.
2. It reads harness.yaml, and reports the capability off when no gui is declared.
3. It lists the states of every screen page.
4. It takes the mock-up and screenshot targets from SpecMockups.targets and SpecScreenshots.screenshot_targets of T3.10 and T3.11, never computing their paths or fingerprints a second time.
5. It narrows them to the scope.
6. It gathers the findings of the judges and the orphan finder.
7. It writes the report and returns the exit code.
It writes no file and starts no browser.

Specifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md, BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md, BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md, BR-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md, E-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md, E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md, E-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md, FL-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-01-from-specifications-to-screenshots.md, S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md, NFR-PLAT-01 docs/specs/05-non-functional/platforms.md, repository layout docs/specs/03-technical/repository-layout.md.

The package __init__.py of src/hscaffold/module/spec/freshness/ is yours. Rules: AGENT.md "File shape" (the flow only orchestrates; every rule lives in the classes it calls), "Lifecycle and factories" (asyncio.run for the one coroutine), "Logging" (INFO for the number of findings; log at ERROR before raising SESpecFolderMissing), "Messages", "Docstrings and comments" (Raises: lists every exception), "Typing" and "Imports".

Interface (the tests and the code meet on it): hscaffold.module.spec.freshness.freshness (src/hscaffold/module/spec/freshness/freshness.py; the package hscaffold.module.spec.freshness has an __init__.py):
class SpecFreshness(SpecFlow)  (SpecFlow from hscaffold.module.spec.flow)
  COMMAND: ClassVar[str] = "hscaffold spec gui check"
  def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, screen: Optional[str] = None, changed: bool = False, base: Optional[str] = None, report_format: FreshnessReportFormat = FreshnessReportFormat.TEXT, git: Optional[GitProcess] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    It calls super().__init__(roots, folder, console) and stores the options and its own logger. ScopeRoots comes from hscaffold.model.module.lifecycle.root.roots, GitProcess from hscaffold.core.git.process.process and TerminalConsole from hscaffold.core.terminal.output.console.console.
  def check(self) -> ExitCode
    1. scope = FreshnessScope(self.root, screen, changed, base, git), then scope.validate().
    2. config = self._spec_config(). When config.gui is None or not config.gui.is_declared: FreshnessReport(self.console).write_off(report_format), then return ExitCode.SUCCESS, having written no file.
    3. self.folder = self._normalised_folder(self.folder). Raise SESpecFolderMissing (hscaffold.module.spec.exception) when root / folder is not a folder.
    4. states, problems = ScreenStateReader(self.root, self.folder).states(config.gui.states).
    5. items, found = SpecMockups(self.roots, engine_version, self.folder).targets(config, states), then problems += found.
    6. shots = SpecScreenshots(self.roots, engine_version, self.folder).screenshot_targets(config, states)[0]. The problems it returns are left out, because the mock-up checks report them.
    7. changed_files = asyncio.run(scope.changed_files()), then pages = scope.pages(states, items, [shot for shot, _, _ in shots], config.gui.interfaces, problems, changed_files). When pages is not None, keep only the states, items, shots and problems of those pages.
    8. The findings are these:
       - each problem "&lt;page>:&lt;line>: &lt;reason>" gives a FreshnessFinding(status=FAIL, check=PAGE, problem=INVALID, message=&lt;the problem text>, path=&lt;page>);
       - MockupFreshness(self.root).judge(items, config.gui.interfaces);
       - ScreenshotFreshness(self.root).missing(mockup, interface) for each mock-up that judge found MISSING;
       - ScreenshotFreshness(self.root).judge(shots, self.root / &lt;screenshots folder> / ScreenshotManifestFile.NAME, &lt;the paths of the mock-ups found STALE>), where the screenshots folder is SpecScreenshots(...).screenshots_folder(config);
       - only when scope.is_partial() is False: OrphanFinder(self.root).find(&lt;mockups folder>, &lt;screenshots folder>, &lt;the Mockup.path of every item and the Screenshot.path of every shot>), where the mockups folder is SpecMockups(...).mockups_folder(config).
    9. report = FreshnessReport(self.console), then report.write_findings(report.ordered(findings), report_format, screens=&lt;the number of distinct pages of the states kept>, states=&lt;the number of states kept>).
    10. Return ExitCode.FAILURE when a finding has status FAIL, else ExitCode.SUCCESS. NOTE findings never change it.
    It raises SELifecycleConfigRefused (a missing, unreadable or invalid harness.yaml, an invalid gui key included), SESpecModuleOff, SESpecFolderInvalid, SESpecFolderMissing, SESpecPageUnreadable, SESpecBaseUnreadable and SESpecFreshnessOptionsInvalid.
    It writes no file, starts no browser and makes no network call. Git is used only for --changed.

The classes of this ticket it calls:
- FreshnessScope(root, screen, changed, base, git), from hscaffold.module.spec.freshness.scope.scope, with validate(), is_partial(), pages(...) and async changed_files().
- MockupFreshness(root).judge(items, interfaces), from hscaffold.module.spec.freshness.mockup.mockup.
- ScreenshotFreshness(root), from hscaffold.module.spec.freshness.screenshot.screenshot, with missing(mockup, interface) and judge(targets, manifest, stale).
- OrphanFinder(root).find(mockups, screenshots, expected), from hscaffold.module.spec.freshness.orphan.orphan.
- FreshnessReport(console), from hscaffold.module.spec.freshness.report.report, with ordered, line, write_off and write_findings.
- FreshnessFinding, from hscaffold.model.module.spec.freshness.finding.finding.
- FreshnessCheck, FreshnessProblem, FreshnessReportFormat and FreshnessStatus, from hscaffold.model.module.spec.freshness.enums.
- SESpecFreshnessOptionsInvalid, from hscaffold.module.spec.freshness.exception.

The prerequisites it calls, never redefined:
- ScreenStateReader(root, folder).states(names), from hscaffold.module.spec.mockup.state.state.
- SpecMockups(roots, engine_version, folder), from hscaffold.module.spec.mockup.mockup, with targets(config, states) -> Tuple[List[Tuple[Mockup, ScreenState]], List[str]] and mockups_folder(config) -> str.
- SpecScreenshots(roots, engine_version, folder), from hscaffold.module.spec.screenshot.screenshot, with screenshot_targets(config, states) -> Tuple[List[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], List[str]] and screenshots_folder(config) -> str.
- ScreenshotManifestFile.NAME = "gui-manifest.json".
- GuiConfig.is_declared, states and interfaces.
- ExitCode, from hscaffold.core.exception.enums.

### <a id="k16"></a>K16: The hscaffold spec gui check command and its registration

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K08](#k08), [K15](#k15) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/spec/gui/check.py`
- `src/hscaffold/command/spec/mockups.py`

**Done when:** `uv run pytest tests/command/spec -n 2` passes and `uv run pytest tests/convention -n 2` passes. `uv run mypy src/hscaffold/command/spec` and `uv run ruff check src/hscaffold/command/spec` are clean. `uv run hscaffold spec gui check --help` lists --screen, --changed, --base, --format and --folder.

**Brief:**

Write the command class of `hscaffold spec gui check` exactly as the interface pins it, so that the tests of K08 pass. Register it in the gui group of SpecMockupsCommand.register in src/hscaffold/command/spec/mockups.py, beside SpecScreenshotsCommand, and update that method's docstring.

The file goes in src/hscaffold/command/spec/gui/check.py, not the command/spec/mockup_check.py that TICKET.md names. command/spec/ already holds five Python files (retro, impact, change, mockups, spec), and T3.11 put `spec gui screenshots` in command/spec/gui/.

Specifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md (Trigger, Commands and configuration), S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md (options and exit codes), repository layout docs/specs/03-technical/repository-layout.md (a command holds no logic and calls a module; Typer only in command/).

Model it on SpecScreenshotsCommand (src/hscaffold/command/spec/gui/screenshots.py). Rules: the Harness-Scaffold section of AGENT.md (no branch, loop, try, with or comprehension in a command class; nothing reads sys.argv), "Docstrings and comments" (the usage and exit codes under Notes:), "Logging" and "Imports".

Interface (the tests and the code meet on it): hscaffold.command.spec.gui.check (src/hscaffold/command/spec/gui/check.py):
class SpecGuiCheckCommand(LifecycleCommand)  (LifecycleCommand from hscaffold.command.lifecycle.lifecycle)
  NAME: ClassVar[str] = "check". HELP, SCREEN_HELP, CHANGED_HELP, BASE_HELP, FORMAT_HELP and FOLDER_HELP are ClassVar[str] help texts.
  def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None
    It calls super().__init__(), then stores its own logger and self.version = version or PackageVersion(). PackageVersion comes from hscaffold.core.terminal.version.version.
  def callback(self) -> Callable[..., None]: returns self.check.
  def register(self, app: typer.Typer) -> None: app.command(name=self.NAME, help=self.HELP)(self.check).
  def check(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option("--screen", help=SpecGuiCheckCommand.SCREEN_HELP)] = None, changed: Annotated[bool, typer.Option("--changed", help=SpecGuiCheckCommand.CHANGED_HELP)] = False, base: Annotated[Optional[str], typer.Option("--base", help=SpecGuiCheckCommand.BASE_HELP)] = None, report_format: Annotated[FreshnessReportFormat, typer.Option("--format", help=SpecGuiCheckCommand.FORMAT_HELP)] = FreshnessReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option("--folder", help=SpecGuiCheckCommand.FOLDER_HELP)] = None) -> None
    Its body is code = SpecFreshness(self._roots(), self.version.read(), folder, screen, changed, base, report_format).check(), then self._leave(ctx, code). It holds no branch, loop, try, with or comprehension.
  The method names follow the existing commands (SpecScreenshotsCommand in hscaffold.command.spec.gui.screenshots).

hscaffold.command.spec.mockups.SpecMockupsCommand.register(app) adds SpecGuiCheckCommand(version=self.version).register(group) to the gui group, beside SpecScreenshotsCommand.

Command line: hscaffold spec gui check [--screen &lt;ID>] [--changed --base &lt;ref>] [--format text|json] [--folder &lt;path>].
Exit codes: 0 when clean or the capability is off; 1 with a FAIL finding; 2 when the check cannot run (SELifecycleConfigRefused, SESpecFolderMissing, SESpecFolderInvalid, SESpecBaseUnreadable, SESpecFreshnessOptionsInvalid).
SpecFreshness comes from hscaffold.module.spec.freshness.freshness, and FreshnessReportFormat (JSON = "json", TEXT = "text") from hscaffold.model.module.spec.freshness.enums.

### <a id="k17"></a>K17: READMEs of the specifications module, its models and the commands

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K09](#k09), [K15](#k15), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/README.md`
- `src/hscaffold/model/module/spec/README.md`
- `src/hscaffold/command/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` each print nothing.

**Brief:**

Update the three READMEs of the folders whose code this ticket changes, in the shape the readme skill (.claude/skills/readme/) gives (TKT-29: docs/harness/rules/tkt-29.md). Draw no graph and touch no .graphify/ folder.

- src/hscaffold/module/spec/README.md: add the freshness feature (src/hscaffold/module/spec/freshness/). Say in prose how the check works: the declared states, the mock-up and screenshot targets taken from SpecMockups and SpecScreenshots, the fingerprints compared with no browser and no network, the manifest, the native NOTE, the orphans, the scope of --screen and --changed --base, the report and the exit codes 0, 1 and 2. Extend its Mermaid diagram with the freshness classes.
- src/hscaffold/model/module/spec/README.md: add FreshnessFinding and the enums FreshnessCheck, FreshnessProblem, FreshnessReportFormat and FreshnessStatus.
- src/hscaffold/command/README.md: add `hscaffold spec gui check [--screen <ID>] [--changed --base <ref>] [--format text|json] [--folder <path>]`, its exit codes and one example, beside `spec gui mockups` and `spec gui screenshots`.

State nothing the specifications do not state. Specifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md, BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md, BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md, BR-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md, S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md, FL-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-01-from-specifications-to-screenshots.md, repository layout docs/specs/03-technical/repository-layout.md. Write in British English with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the freshness finding model and its enums",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/spec/freshness/test_enums.py",
      "tests/model/module/spec/freshness/finding/test_finding.py"
    ],
    "brief": "Write the tests of the models of the freshness check, before the code. They are the finding of S-F10-01 and the JSON fields of acceptance criterion 11: screen, state, device, theme, check and message.\n\nSpecifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md, S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md, E-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md, E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md, E-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md. Rules: AGENT.md \"Tests\" (one Test<Subject> class per file, the six model tests, pytest.raises on the precise exception, parametrize), D37 docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md and D38 docs/specs/06-decisions/technical/d38-kebab-case-data-names.md.\n\n- tests/model/module/spec/freshness/test_enums.py: one TestEnums class. Check each enum's members and kebab-case values exactly as the interface lists them.\n- tests/model/module/spec/freshness/finding/test_finding.py: one TestFreshnessFinding class with test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised: a bad value for each field raises that field's exception, bool and numbers included), test_rejects_unknown_keys and test_round_trip (model_dump(mode=\"json\") then model_validate gives an equal model). Also check that the JSON dump has the keys screen, state, device, theme, check and message.\n\nImport only the names of the interface. The tests fail now because the modules do not exist yet.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.spec.freshness (folder src/hscaffold/model/module/spec/freshness/).\n\nhscaffold.model.module.spec.freshness.enums (enums.py: each enum is a @unique StrEnum, sorted by name, with kebab-case values):\n- class FreshnessCheck(StrEnum): MANIFEST = \"manifest\"; MOCKUP = \"mock-up\"; PAGE = \"page\"; SCREENSHOT = \"screenshot\"\n- class FreshnessProblem(StrEnum): INVALID = \"invalid\"; MISSING = \"missing\"; NOT_CAPTURED = \"not-captured\"; ORPHANED = \"orphaned\"; STALE = \"stale\"; UNREADABLE = \"unreadable\"; WRONG_SIZE = \"wrong-size\"\n- class FreshnessReportFormat(StrEnum): JSON = \"json\"; TEXT = \"text\"\n- class FreshnessStatus(StrEnum): FAIL = \"fail\"; NOTE = \"note\"\n\nhscaffold.model.module.spec.freshness.finding.finding:\n- class FreshnessFinding(pydantic.BaseModel) with model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  ClassVars: SCREEN_PATTERN: ClassVar[str] = r\"^S-F[1-9][0-9]*-[0-9]{2,}$\"; WORD_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9-]+$\"; PERSONA_PATTERN: ClassVar[str] = r\"^U[0-9]+$\"; DRIVE_PATTERN: ClassVar[str] = r\"^[A-Za-z]:\"\n  Each field has a Field(description=...) and a validate_<field> validator in mode=\"before\" that raises the field's exception:\n  - status: FreshnessStatus, required: a member or its value, anything else raises SEFreshnessFindingInvalidStatus\n  - check: FreshnessCheck, required, else SEFreshnessFindingInvalidCheck\n  - problem: FreshnessProblem, required, else SEFreshnessFindingInvalidProblem\n  - message: str, required, a str only, stripped and non-empty, else SEFreshnessFindingInvalidMessage\n  - screen: Optional[str] = None, stripped, matching SCREEN_PATTERN, else SEFreshnessFindingInvalidScreen\n  - state: Optional[str] = None, matching WORD_PATTERN, else SEFreshnessFindingInvalidState\n  - persona: Optional[str] = None, matching PERSONA_PATTERN, else SEFreshnessFindingInvalidPersona\n  - device: Optional[str] = None, matching WORD_PATTERN, else SEFreshnessFindingInvalidDevice\n  - theme: Optional[str] = None, matching WORD_PATTERN, else SEFreshnessFindingInvalidTheme\n  - path: Optional[str] = None, stripped and non-empty, a relative posix path (no backslash, no leading \"/\", no drive letter, no \".\" or \"..\" segment), else SEFreshnessFindingInvalidPath\n  - hint: Optional[str] = None, stripped and non-empty, else SEFreshnessFindingInvalidHint\n  None stays None for every optional field. A bool, a number, a list or a dict is refused with the field's exception.\n  model_dump(mode=\"json\") gives the keys status, check, problem, message, screen, state, persona, device, theme, path and hint, with the enum values as strings.\n\nhscaffold.model.module.spec.freshness.finding.exception re-exports every exception in a sorted __all__. They are defined in finding/exception/freshness_finding_exceptions.py:\n- class SEInvalidFreshnessFindingException(SEInvalidModelException), first in the file; SEInvalidModelException comes from hscaffold.core.exception.base_exceptions\n- SEFreshnessFindingInvalidCheck, SEFreshnessFindingInvalidDevice, SEFreshnessFindingInvalidHint, SEFreshnessFindingInvalidMessage, SEFreshnessFindingInvalidPath, SEFreshnessFindingInvalidPersona, SEFreshnessFindingInvalidProblem, SEFreshnessFindingInvalidScreen, SEFreshnessFindingInvalidState, SEFreshnessFindingInvalidStatus and SEFreshnessFindingInvalidTheme, each a subclass of SEInvalidFreshnessFindingException, sorted by name after it.",
    "done_when": "Both files exist. `uv run ruff check tests/model/module/spec/freshness` passes and `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/model/module/spec/freshness -n 2` fails only because hscaffold.model.module.spec.freshness cannot be imported yet.",
    "interface": "Package hscaffold.model.module.spec.freshness (folder src/hscaffold/model/module/spec/freshness/).\n\nhscaffold.model.module.spec.freshness.enums (enums.py: each enum is a @unique StrEnum, sorted by name, with kebab-case values):\n- class FreshnessCheck(StrEnum): MANIFEST = \"manifest\"; MOCKUP = \"mock-up\"; PAGE = \"page\"; SCREENSHOT = \"screenshot\"\n- class FreshnessProblem(StrEnum): INVALID = \"invalid\"; MISSING = \"missing\"; NOT_CAPTURED = \"not-captured\"; ORPHANED = \"orphaned\"; STALE = \"stale\"; UNREADABLE = \"unreadable\"; WRONG_SIZE = \"wrong-size\"\n- class FreshnessReportFormat(StrEnum): JSON = \"json\"; TEXT = \"text\"\n- class FreshnessStatus(StrEnum): FAIL = \"fail\"; NOTE = \"note\"\n\nhscaffold.model.module.spec.freshness.finding.finding:\n- class FreshnessFinding(pydantic.BaseModel) with model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  ClassVars: SCREEN_PATTERN: ClassVar[str] = r\"^S-F[1-9][0-9]*-[0-9]{2,}$\"; WORD_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9-]+$\"; PERSONA_PATTERN: ClassVar[str] = r\"^U[0-9]+$\"; DRIVE_PATTERN: ClassVar[str] = r\"^[A-Za-z]:\"\n  Each field has a Field(description=...) and a validate_<field> validator in mode=\"before\" that raises the field's exception:\n  - status: FreshnessStatus, required: a member or its value, anything else raises SEFreshnessFindingInvalidStatus\n  - check: FreshnessCheck, required, else SEFreshnessFindingInvalidCheck\n  - problem: FreshnessProblem, required, else SEFreshnessFindingInvalidProblem\n  - message: str, required, a str only, stripped and non-empty, else SEFreshnessFindingInvalidMessage\n  - screen: Optional[str] = None, stripped, matching SCREEN_PATTERN, else SEFreshnessFindingInvalidScreen\n  - state: Optional[str] = None, matching WORD_PATTERN, else SEFreshnessFindingInvalidState\n  - persona: Optional[str] = None, matching PERSONA_PATTERN, else SEFreshnessFindingInvalidPersona\n  - device: Optional[str] = None, matching WORD_PATTERN, else SEFreshnessFindingInvalidDevice\n  - theme: Optional[str] = None, matching WORD_PATTERN, else SEFreshnessFindingInvalidTheme\n  - path: Optional[str] = None, stripped and non-empty, a relative posix path (no backslash, no leading \"/\", no drive letter, no \".\" or \"..\" segment), else SEFreshnessFindingInvalidPath\n  - hint: Optional[str] = None, stripped and non-empty, else SEFreshnessFindingInvalidHint\n  None stays None for every optional field. A bool, a number, a list or a dict is refused with the field's exception.\n  model_dump(mode=\"json\") gives the keys status, check, problem, message, screen, state, persona, device, theme, path and hint, with the enum values as strings.\n\nhscaffold.model.module.spec.freshness.finding.exception re-exports every exception in a sorted __all__. They are defined in finding/exception/freshness_finding_exceptions.py:\n- class SEInvalidFreshnessFindingException(SEInvalidModelException), first in the file; SEInvalidModelException comes from hscaffold.core.exception.base_exceptions\n- SEFreshnessFindingInvalidCheck, SEFreshnessFindingInvalidDevice, SEFreshnessFindingInvalidHint, SEFreshnessFindingInvalidMessage, SEFreshnessFindingInvalidPath, SEFreshnessFindingInvalidPersona, SEFreshnessFindingInvalidProblem, SEFreshnessFindingInvalidScreen, SEFreshnessFindingInvalidState, SEFreshnessFindingInvalidStatus and SEFreshnessFindingInvalidTheme, each a subclass of SEInvalidFreshnessFindingException, sorted by name after it.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the mock-up freshness judge",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/freshness/mockup/test_mockup.py"
    ],
    "brief": "Write the tests of MockupFreshness, before the code. It is the judge of steps 3 and 4 of UC-F10-05: every state that needs a mock-up has one, and its stamped fingerprint matches its sources.\n\nSpecifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md, BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md, BR-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md, E-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md, E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md. Rules: AGENT.md \"Tests\", with real files in tmp_path and no unittest.mock.\n\nOne class, TestMockupFreshness, in tests/module/spec/freshness/mockup/test_mockup.py. Build ScreenState, Mockup and InterfaceConfig models directly, and write the files to tmp_path. Stamp a mock-up with MockupFile().stamp(html, sources, generated_by), where sources is MockupSources(root).fingerprint(MockupSources(root).paths(state, persona, tokens)). Cover these cases:\n- A missing mock-up file gives one FAIL / mock-up / missing finding. It names the screen, state, device and path, and its hint is `hscaffold spec gui mockups --screen <ID>`. Covers TICKET acceptance criterion 1.\n- A file whose stamp differs gives a stale finding. So does a file with no stamp.\n- An entity page changed after stamping makes stale only the mock-ups of the states that link that entity, and the message names the entity page. Covers acceptance criterion 3.\n- A fresh mock-up gives no finding.\n- A skeleton mock-up counts as present.\n- Nothing is written in tmp_path.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.freshness.mockup.mockup (src/hscaffold/module/spec/freshness/mockup/mockup.py):\nclass MockupFreshness:\n  HINT: ClassVar[str] = \"hscaffold spec gui mockups --screen {screen}\"\n  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  (stores self.root and its own logger)\n  def judge(self, items: Sequence[Tuple[Mockup, ScreenState]], interfaces: Sequence[InterfaceConfig]) -> List[FreshnessFinding]\n    For each (mockup, state), in order:\n    - root / mockup.path is not a file: FreshnessFinding(status=FreshnessStatus.FAIL, check=FreshnessCheck.MOCKUP, problem=FreshnessProblem.MISSING, screen=mockup.screen, state=mockup.state, persona=mockup.persona, device=mockup.device, path=mockup.path, message=f\"The mock-up {mockup.path} is missing.\", hint=HINT.format(screen=mockup.screen)).\n    - MockupFile().sources(root / mockup.path) != mockup.sources, a file with no stamp included: the same fields with problem=FreshnessProblem.STALE and message=f\"The mock-up {mockup.path} is stale: one of its sources changed ({', '.join(sources)}).\". Here sources is MockupSources(root).paths(state, mockup.persona, tokens), each made relative posix to root, and tokens is the design_tokens of the interface whose name is mockup.interface (None when no interface has that name).\n    - Otherwise no finding. A skeleton mock-up counts as present.\n    It never writes a file and never starts a browser.\n\nBuilt on these names, which it never redefines:\n- FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding), with the fields status, check, problem, message, screen, state, persona, device, theme, path and hint.\n- FreshnessCheck (MANIFEST, MOCKUP, PAGE, SCREENSHOT), FreshnessProblem (INVALID, MISSING, NOT_CAPTURED, ORPHANED, STALE, UNREADABLE, WRONG_SIZE) and FreshnessStatus (FAIL, NOTE), from hscaffold.model.module.spec.freshness.enums.\n- Mockup (hscaffold.model.module.spec.mockup.mockup): path, screen, state, interface, device, persona, sources, generated_by.\n- ScreenState (hscaffold.model.module.spec.mockup.state.state): screen, owner, state, personas, entities, links, devices, images, page, line, and the property has_images.\n- InterfaceConfig (hscaffold.model.core.config.interface.config): name, kind, devices, themes, design_tokens, screens_owner, engine.\n- MockupFile (hscaffold.module.spec.mockup.file.file): sources(path) -> Optional[str], is_skeleton(path) -> bool, stamp(html, sources, generated_by, skeleton=False) -> str.\n- MockupSources (hscaffold.module.spec.mockup.source.source): MockupSources(root).paths(state, persona, tokens) -> List[Path] and fingerprint(paths) -> str.",
    "done_when": "The file exists and `uv run ruff check tests/module/spec/freshness/mockup` passes. `uv run pytest tests/module/spec/freshness/mockup -n 2` fails only because hscaffold.module.spec.freshness.mockup cannot be imported yet.",
    "interface": "hscaffold.module.spec.freshness.mockup.mockup (src/hscaffold/module/spec/freshness/mockup/mockup.py):\nclass MockupFreshness:\n  HINT: ClassVar[str] = \"hscaffold spec gui mockups --screen {screen}\"\n  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  (stores self.root and its own logger)\n  def judge(self, items: Sequence[Tuple[Mockup, ScreenState]], interfaces: Sequence[InterfaceConfig]) -> List[FreshnessFinding]\n    For each (mockup, state), in order:\n    - root / mockup.path is not a file: FreshnessFinding(status=FreshnessStatus.FAIL, check=FreshnessCheck.MOCKUP, problem=FreshnessProblem.MISSING, screen=mockup.screen, state=mockup.state, persona=mockup.persona, device=mockup.device, path=mockup.path, message=f\"The mock-up {mockup.path} is missing.\", hint=HINT.format(screen=mockup.screen)).\n    - MockupFile().sources(root / mockup.path) != mockup.sources, a file with no stamp included: the same fields with problem=FreshnessProblem.STALE and message=f\"The mock-up {mockup.path} is stale: one of its sources changed ({', '.join(sources)}).\". Here sources is MockupSources(root).paths(state, mockup.persona, tokens), each made relative posix to root, and tokens is the design_tokens of the interface whose name is mockup.interface (None when no interface has that name).\n    - Otherwise no finding. A skeleton mock-up counts as present.\n    It never writes a file and never starts a browser.\n\nBuilt on these names, which it never redefines:\n- FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding), with the fields status, check, problem, message, screen, state, persona, device, theme, path and hint.\n- FreshnessCheck (MANIFEST, MOCKUP, PAGE, SCREENSHOT), FreshnessProblem (INVALID, MISSING, NOT_CAPTURED, ORPHANED, STALE, UNREADABLE, WRONG_SIZE) and FreshnessStatus (FAIL, NOTE), from hscaffold.model.module.spec.freshness.enums.\n- Mockup (hscaffold.model.module.spec.mockup.mockup): path, screen, state, interface, device, persona, sources, generated_by.\n- ScreenState (hscaffold.model.module.spec.mockup.state.state): screen, owner, state, personas, entities, links, devices, images, page, line, and the property has_images.\n- InterfaceConfig (hscaffold.model.core.config.interface.config): name, kind, devices, themes, design_tokens, screens_owner, engine.\n- MockupFile (hscaffold.module.spec.mockup.file.file): sources(path) -> Optional[str], is_skeleton(path) -> bool, stamp(html, sources, generated_by, skeleton=False) -> str.\n- MockupSources (hscaffold.module.spec.mockup.source.source): MockupSources(root).paths(state, persona, tokens) -> List[Path] and fingerprint(paths) -> str.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the screenshot freshness judge",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/freshness/screenshot/test_screenshot.py"
    ],
    "brief": "Write the tests of ScreenshotFreshness, before the code. It is the judge of step 5 and error flows 5b, 5c and 8a of UC-F10-05: each mock-up has its screenshot per device and theme, fresh against its mock-up and the capture settings recorded in gui-manifest.json, and of the right size. It works with no browser.\n\nSpecifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md, BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md, BR-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md, E-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md, Q13 docs/specs/07-questions/q13-capture-of-native-desktop-applications.md. Rules: AGENT.md \"Tests\", with real files in tmp_path and no mocks.\n\nOne class, TestScreenshotFreshness, in tests/module/spec/freshness/screenshot/test_screenshot.py. Write the PNG bytes yourself: the signature, then an IHDR chunk with the width and height. Write the manifest with ScreenshotManifestFile().write(path, ScreenshotManifest(version=1, entries=[...])). Compute the sources with ScreenshotSources().digest(mockup, device, theme, capture), where capture is CaptureConfig.model_validate({}). Cover these cases:\n- A missing dark screenshot gives FAIL / screenshot / missing, naming the screen, state, device and theme. Covers TICKET acceptance criterion 2.\n- A changed mock-up gives stale.\n- A mock-up path listed in `stale` gives stale. Covers acceptance criterion 3.\n- A missing manifest and an unreadable manifest each give one manifest finding, which names the manifest, and every existing PNG reported stale. Covers acceptance criterion 8.\n- A wrong size gives wrong-size, and a file that is not a PNG gives unreadable.\n- An interface with engine native, or of kind desktop with no engine, gives only NOTE / not-captured findings and no FAIL. Covers acceptance criterion 10.\n- missing() gives one finding per theme.\n- size() reads the IHDR and returns None for a file that is not a PNG.\n- A fresh screenshot gives no finding, and nothing is written.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.freshness.screenshot.screenshot (src/hscaffold/module/spec/freshness/screenshot/screenshot.py):\nclass ScreenshotFreshness:\n  PNG_SIGNATURE: ClassVar[bytes] = b\"\\x89PNG\\r\\n\\x1a\\n\"\n  NATIVE_MESSAGE: ClassVar[str] = \"not captured: native toolkit, see Q13\"\n  HINT: ClassVar[str] = \"hscaffold spec gui screenshots --screen {screen}\"\n  MANIFEST_HINT: ClassVar[str] = \"hscaffold spec gui screenshots\"\n  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  (stores self.root and its own logger)\n  def is_native(self, interface: InterfaceConfig) -> bool: True when interface.engine is InterfaceEngine.NATIVE, or when interface.engine is None and interface.kind is InterfaceKind.DESKTOP.\n  def size(self, path: Path) -> Optional[Tuple[int, int]]: the (width, height) of a PNG, read big-endian from bytes 16 to 24 (the IHDR chunk). None when the file cannot be read, is shorter than 24 bytes or does not start with PNG_SIGNATURE.\n  def missing(self, mockup: Mockup, interface: InterfaceConfig) -> List[FreshnessFinding]: for a mock-up that is missing, one finding per theme of interface.themes, in order. Each has screen, state, persona and device from the mock-up, the theme, and path None.\n    - When is_native(interface): status NOTE, check SCREENSHOT, problem NOT_CAPTURED, message NATIVE_MESSAGE, no hint.\n    - Otherwise: status FAIL, check SCREENSHOT, problem MISSING, message f\"The screenshot of {mockup.path} in the {theme} theme is missing, as its mock-up is.\", hint HINT.format(screen=mockup.screen).\n  def judge(self, targets: Sequence[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], manifest: Path, stale: Sequence[str]) -> List[FreshnessFinding]\n    - manifest is the absolute path of gui-manifest.json. rel is that path relative posix to root. stale holds the Mockup.path of each stale mock-up.\n    - It reads the manifest once, with ScreenshotManifestFile().read(manifest), when manifest.is_file(). It catches SESpecScreenshotManifestUnreadable and never raises it.\n    - When at least one target's interface is not native and the manifest is missing or unreadable, the first finding is about the manifest. It has status FAIL, check MANIFEST, path rel and hint MANIFEST_HINT. A missing manifest gives problem MISSING with message f\"The manifest {rel} is missing.\". An unreadable one gives problem UNREADABLE with message f\"The manifest {rel} cannot be read.\".\n    - Then each target gets the first rule below that applies. Screen, state, persona, device, theme and path come from the Screenshot, and the FAIL findings have the hint HINT.format(screen=shot.screen):\n      1. The interface is native: NOTE / SCREENSHOT / NOT_CAPTURED, message NATIVE_MESSAGE, no hint.\n      2. root / shot.path is not a file: FAIL / SCREENSHOT / MISSING, message f\"The screenshot {shot.path} is missing.\".\n      3. shot.mockup is in stale: FAIL / SCREENSHOT / STALE, message f\"The screenshot {shot.path} is stale: its mock-up {shot.mockup} is stale.\".\n      4. The manifest is missing or unreadable: FAIL / SCREENSHOT / STALE, message f\"The screenshot {shot.path} is stale: the manifest {rel} cannot be used.\".\n      5. The manifest has no entry for shot.path, or entry.sources != shot.sources: FAIL / SCREENSHOT / STALE, message f\"The screenshot {shot.path} is stale: its mock-up or the capture settings changed.\".\n      6. size(root / shot.path) is None: FAIL / SCREENSHOT / UNREADABLE, message f\"The screenshot {shot.path} is not a PNG file.\".\n      7. The size differs from (entry.width_px, entry.height_px): FAIL / SCREENSHOT / WRONG_SIZE, message f\"The screenshot {shot.path} is {width}x{height} px, not {entry.width_px}x{entry.height_px}.\".\n      8. Otherwise no finding.\n    - It never writes a file and never starts a browser.\n\nBuilt on these names, which it never redefines:\n- FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding).\n- FreshnessCheck, FreshnessProblem and FreshnessStatus (hscaffold.model.module.spec.freshness.enums).\n- Screenshot (hscaffold.model.module.spec.screenshot.screenshot): path, origin, screen, state, persona, interface, device, theme, mockup, sources.\n- Mockup (hscaffold.model.module.spec.mockup.mockup).\n- InterfaceConfig (hscaffold.model.core.config.interface.config).\n- DeviceConfig (hscaffold.model.core.config.interface.device.config).\n- InterfaceEngine and InterfaceKind (hscaffold.model.core.config.interface.enums).\n- ScreenshotManifestFile (hscaffold.module.spec.screenshot.manifest.manifest): NAME = \"gui-manifest.json\", path(folder), read(path), write(path, manifest).\n- ScreenshotManifest (hscaffold.model.module.spec.screenshot.manifest.manifest): version, entries, entry(path) -> Optional[ScreenshotEntry].\n- ScreenshotEntry: path, screen, state, persona, device, theme, sources, width_px, height_px, digest, browser, system.\n- SESpecScreenshotManifestUnreadable (hscaffold.module.spec.screenshot.exception).\n- ScreenshotSources (hscaffold.module.spec.screenshot.source.source): digest(mockup, device, theme, capture).\n- CaptureConfig (hscaffold.model.core.config.interface.capture.config).",
    "done_when": "The file exists and `uv run ruff check tests/module/spec/freshness/screenshot` passes. `uv run pytest tests/module/spec/freshness/screenshot -n 2` fails only because hscaffold.module.spec.freshness.screenshot cannot be imported yet.",
    "interface": "hscaffold.module.spec.freshness.screenshot.screenshot (src/hscaffold/module/spec/freshness/screenshot/screenshot.py):\nclass ScreenshotFreshness:\n  PNG_SIGNATURE: ClassVar[bytes] = b\"\\x89PNG\\r\\n\\x1a\\n\"\n  NATIVE_MESSAGE: ClassVar[str] = \"not captured: native toolkit, see Q13\"\n  HINT: ClassVar[str] = \"hscaffold spec gui screenshots --screen {screen}\"\n  MANIFEST_HINT: ClassVar[str] = \"hscaffold spec gui screenshots\"\n  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  (stores self.root and its own logger)\n  def is_native(self, interface: InterfaceConfig) -> bool: True when interface.engine is InterfaceEngine.NATIVE, or when interface.engine is None and interface.kind is InterfaceKind.DESKTOP.\n  def size(self, path: Path) -> Optional[Tuple[int, int]]: the (width, height) of a PNG, read big-endian from bytes 16 to 24 (the IHDR chunk). None when the file cannot be read, is shorter than 24 bytes or does not start with PNG_SIGNATURE.\n  def missing(self, mockup: Mockup, interface: InterfaceConfig) -> List[FreshnessFinding]: for a mock-up that is missing, one finding per theme of interface.themes, in order. Each has screen, state, persona and device from the mock-up, the theme, and path None.\n    - When is_native(interface): status NOTE, check SCREENSHOT, problem NOT_CAPTURED, message NATIVE_MESSAGE, no hint.\n    - Otherwise: status FAIL, check SCREENSHOT, problem MISSING, message f\"The screenshot of {mockup.path} in the {theme} theme is missing, as its mock-up is.\", hint HINT.format(screen=mockup.screen).\n  def judge(self, targets: Sequence[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], manifest: Path, stale: Sequence[str]) -> List[FreshnessFinding]\n    - manifest is the absolute path of gui-manifest.json. rel is that path relative posix to root. stale holds the Mockup.path of each stale mock-up.\n    - It reads the manifest once, with ScreenshotManifestFile().read(manifest), when manifest.is_file(). It catches SESpecScreenshotManifestUnreadable and never raises it.\n    - When at least one target's interface is not native and the manifest is missing or unreadable, the first finding is about the manifest. It has status FAIL, check MANIFEST, path rel and hint MANIFEST_HINT. A missing manifest gives problem MISSING with message f\"The manifest {rel} is missing.\". An unreadable one gives problem UNREADABLE with message f\"The manifest {rel} cannot be read.\".\n    - Then each target gets the first rule below that applies. Screen, state, persona, device, theme and path come from the Screenshot, and the FAIL findings have the hint HINT.format(screen=shot.screen):\n      1. The interface is native: NOTE / SCREENSHOT / NOT_CAPTURED, message NATIVE_MESSAGE, no hint.\n      2. root / shot.path is not a file: FAIL / SCREENSHOT / MISSING, message f\"The screenshot {shot.path} is missing.\".\n      3. shot.mockup is in stale: FAIL / SCREENSHOT / STALE, message f\"The screenshot {shot.path} is stale: its mock-up {shot.mockup} is stale.\".\n      4. The manifest is missing or unreadable: FAIL / SCREENSHOT / STALE, message f\"The screenshot {shot.path} is stale: the manifest {rel} cannot be used.\".\n      5. The manifest has no entry for shot.path, or entry.sources != shot.sources: FAIL / SCREENSHOT / STALE, message f\"The screenshot {shot.path} is stale: its mock-up or the capture settings changed.\".\n      6. size(root / shot.path) is None: FAIL / SCREENSHOT / UNREADABLE, message f\"The screenshot {shot.path} is not a PNG file.\".\n      7. The size differs from (entry.width_px, entry.height_px): FAIL / SCREENSHOT / WRONG_SIZE, message f\"The screenshot {shot.path} is {width}x{height} px, not {entry.width_px}x{entry.height_px}.\".\n      8. Otherwise no finding.\n    - It never writes a file and never starts a browser.\n\nBuilt on these names, which it never redefines:\n- FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding).\n- FreshnessCheck, FreshnessProblem and FreshnessStatus (hscaffold.model.module.spec.freshness.enums).\n- Screenshot (hscaffold.model.module.spec.screenshot.screenshot): path, origin, screen, state, persona, interface, device, theme, mockup, sources.\n- Mockup (hscaffold.model.module.spec.mockup.mockup).\n- InterfaceConfig (hscaffold.model.core.config.interface.config).\n- DeviceConfig (hscaffold.model.core.config.interface.device.config).\n- InterfaceEngine and InterfaceKind (hscaffold.model.core.config.interface.enums).\n- ScreenshotManifestFile (hscaffold.module.spec.screenshot.manifest.manifest): NAME = \"gui-manifest.json\", path(folder), read(path), write(path, manifest).\n- ScreenshotManifest (hscaffold.model.module.spec.screenshot.manifest.manifest): version, entries, entry(path) -> Optional[ScreenshotEntry].\n- ScreenshotEntry: path, screen, state, persona, device, theme, sources, width_px, height_px, digest, browser, system.\n- SESpecScreenshotManifestUnreadable (hscaffold.module.spec.screenshot.exception).\n- ScreenshotSources (hscaffold.module.spec.screenshot.source.source): digest(mockup, device, theme, capture).\n- CaptureConfig (hscaffold.model.core.config.interface.capture.config).",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the orphan finder",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/freshness/orphan/test_orphan.py"
    ],
    "brief": "Write the tests of OrphanFinder, before the code. It covers step 6 of UC-F10-05: it lists the mock-ups and screenshots whose state, device or theme is no longer declared, as orphaned. They are NOTE findings, which never change the exit code (S-F10-01, TICKET acceptance criterion 10).\n\nSpecifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md, S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md, E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md (lifecycle Orphaned), E-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md (lifecycle Orphaned). Rules: AGENT.md \"Tests\", with real files in tmp_path.\n\nOne class, TestOrphanFinder, in tests/module/spec/freshness/orphan/test_orphan.py. Cover these cases:\n- An html file under <mockups>/<owner>/states/ (also below a persona folder) that is not in expected gives one NOTE / mock-up / orphaned finding with its path.\n- A png file under <screenshots> that is not in expected gives a NOTE / screenshot / orphaned finding.\n- An expected file gives no finding.\n- A hidden staging file (a name starting with \".\") and a file that is neither html nor png are left out.\n- Missing folders give no finding.\n- The findings are sorted by path, and the paths use \"/\" on every system.\n- Nothing is written.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.freshness.orphan.orphan (src/hscaffold/module/spec/freshness/orphan/orphan.py):\nclass OrphanFinder:\n  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  (stores self.root and its own logger)\n  def find(self, mockups: str, screenshots: str, expected: Sequence[str]) -> List[FreshnessFinding]\n    - mockups and screenshots are the mock-ups folder and the screenshots folder, relative to root, with \"/\" separators. expected holds the relative posix paths of every mock-up and screenshot the declared states call for.\n    - It looks at every \"*.html\" file below root / mockups / <owner> / \"states\" (at any depth) and every \"*.png\" file below root / screenshots (at any depth), leaving out any file whose name starts with \".\".\n    - Each file whose relative posix path is not in expected gives one finding: FreshnessFinding(status=FreshnessStatus.NOTE, check=FreshnessCheck.MOCKUP or FreshnessCheck.SCREENSHOT, problem=FreshnessProblem.ORPHANED, path=<relative posix path>, message=...), with screen, state, device, theme and hint left None.\n    - The message is f\"The mock-up {path} matches no declared screen, state or device.\" for an html file, and f\"The screenshot {path} matches no declared screen, state, device or theme.\" for a png file.\n    - The findings are sorted by path. A missing folder gives none. It never writes a file.\n\nBuilt on these names, which it never redefines: FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding), and FreshnessCheck, FreshnessProblem and FreshnessStatus (hscaffold.model.module.spec.freshness.enums).",
    "done_when": "The file exists and `uv run ruff check tests/module/spec/freshness/orphan` passes. `uv run pytest tests/module/spec/freshness/orphan -n 2` fails only because hscaffold.module.spec.freshness.orphan cannot be imported yet.",
    "interface": "hscaffold.module.spec.freshness.orphan.orphan (src/hscaffold/module/spec/freshness/orphan/orphan.py):\nclass OrphanFinder:\n  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  (stores self.root and its own logger)\n  def find(self, mockups: str, screenshots: str, expected: Sequence[str]) -> List[FreshnessFinding]\n    - mockups and screenshots are the mock-ups folder and the screenshots folder, relative to root, with \"/\" separators. expected holds the relative posix paths of every mock-up and screenshot the declared states call for.\n    - It looks at every \"*.html\" file below root / mockups / <owner> / \"states\" (at any depth) and every \"*.png\" file below root / screenshots (at any depth), leaving out any file whose name starts with \".\".\n    - Each file whose relative posix path is not in expected gives one finding: FreshnessFinding(status=FreshnessStatus.NOTE, check=FreshnessCheck.MOCKUP or FreshnessCheck.SCREENSHOT, problem=FreshnessProblem.ORPHANED, path=<relative posix path>, message=...), with screen, state, device, theme and hint left None.\n    - The message is f\"The mock-up {path} matches no declared screen, state or device.\" for an html file, and f\"The screenshot {path} matches no declared screen, state, device or theme.\" for a png file.\n    - The findings are sorted by path. A missing folder gives none. It never writes a file.\n\nBuilt on these names, which it never redefines: FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding), and FreshnessCheck, FreshnessProblem and FreshnessStatus (hscaffold.model.module.spec.freshness.enums).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the check's scope and its usage errors",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/freshness/scope/test_scope.py",
      "tests/module/spec/freshness/exception/test_spec_freshness_errors.py"
    ],
    "brief": "Write the tests of FreshnessScope and of the freshness errors, before the code. They cover alternative flow 1a of UC-F10-05 and TICKET acceptance criterion 12: `--screen <ID>` checks only that screen, and `--changed --base <ref>` only the screens whose sources the change touches, everything else being resolved against the whole tree. A wrong use of the options exits 2.\n\nSpecifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md, BR-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md, S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md (exit code 2 when the check cannot run). Rules: AGENT.md \"Tests\"; a coroutine runs through asyncio.run, never in an async test (the async-test convention).\n\n- tests/module/spec/freshness/exception/test_spec_freshness_errors.py: one TestSpecFreshnessErrors class. Check the bases, check the EXIT_CODE of each (FAILURE and USAGE), and check that both are importable from hscaffold.module.spec.freshness.exception.\n- tests/module/spec/freshness/scope/test_scope.py: one TestFreshnessScope class. Cover these cases:\n  - validate() refuses --changed without --base, and --base without --changed.\n  - is_partial().\n  - pages() returns None for the whole tree.\n  - --screen selects that screen's page, case-insensitively, and refuses an unknown ID.\n  - --changed selects a page when its entity page changed, when its design tokens or its mock-up file changed, or when the page itself changed, and leaves the others out.\n  - Both options give the intersection.\n  - changed_files() runs on a real Git repository made in tmp_path (git init, commit, change a file), returns the changed files, and raises SESpecBaseUnreadable for an unknown base.\n  Build ScreenState, Mockup, Screenshot and InterfaceConfig models directly.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.freshness.exception re-exports these errors in a sorted __all__. They are defined in src/hscaffold/module/spec/freshness/exception/spec_freshness_errors.py:\n- class SESpecFreshnessError(SESpecError), first in the file; SESpecError comes from hscaffold.module.spec.exception. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (ExitCode from hscaffold.core.exception.enums).\n- class SESpecFreshnessOptionsInvalid(SESpecFreshnessError), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. It is built like every SESpecError, from the message and the action: SESpecFreshnessOptionsInvalid(\"<message>\", \"<action>\").\n\nhscaffold.module.spec.freshness.scope.scope (src/hscaffold/module/spec/freshness/scope/scope.py):\nclass FreshnessScope:\n  def __init__(self, root: Path, screen: Optional[str] = None, changed: bool = False, base: Optional[str] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    It stores self.root, self.screen, self.changed, self.base and self.git (a new GitProcess when None; GitProcess comes from hscaffold.core.git.process.process), and its own logger.\n  def validate(self) -> None: raises SESpecFreshnessOptionsInvalid when changed is True and base is None or blank, or when base is given and changed is False.\n  def is_partial(self) -> bool: True when screen is not None or changed is True.\n  def pages(self, states: Sequence[ScreenState], items: Sequence[Tuple[Mockup, ScreenState]], shots: Sequence[Screenshot], interfaces: Sequence[InterfaceConfig], problems: Sequence[str], changed: Optional[Sequence[str]]) -> Optional[Set[str]]\n    - It returns None when is_partial() is False: the whole tree is checked.\n    - Otherwise it returns the set of screen page paths to check, relative posix, as in ScreenState.page. A problem has the form \"<page>:<line>: <reason>\", and its page is the text before the first \":\".\n    - The screen filter (screen given) keeps the pages of the states whose screen equals self.screen, case-insensitively, and the problem pages whose file name starts with self.screen.lower() + \"-\". It raises SESpecFreshnessOptionsInvalid when nothing matches.\n    - The change filter (changed is not None) keeps a state's page when a changed file is one of these: the page itself; a source of one of its mock-ups, that is MockupSources(root).paths(state, mockup.persona, tokens) made relative posix, where tokens is the design_tokens of the interface named mockup.interface; one of its mock-up files (Mockup.path); or one of the screenshot files (Screenshot.path) of a shot whose screen is that state's screen. It keeps a problem's page when the page itself is in changed.\n    - When both filters are given, the result is their intersection.\n  async def changed_files(self) -> Optional[List[str]]: None when changed is False. Otherwise base = SpecGateBase(self.root, self.git), commit = await base.resolve(self.base), and it returns await base.changed(commit). It raises SESpecBaseUnreadable (hscaffold.module.spec.exception) when the base cannot be read.\n  The async method is declared after the sync ones.\n\nBuilt on these names, which it never redefines:\n- ScreenState (hscaffold.model.module.spec.mockup.state.state).\n- Mockup (hscaffold.model.module.spec.mockup.mockup).\n- Screenshot (hscaffold.model.module.spec.screenshot.screenshot).\n- InterfaceConfig (hscaffold.model.core.config.interface.config).\n- MockupSources (hscaffold.module.spec.mockup.source.source).\n- SpecGateBase (hscaffold.module.spec.gate.base.base): async resolve(reference) -> str and async changed(commit) -> List[str].",
    "done_when": "Both files exist and `uv run ruff check tests/module/spec/freshness/scope tests/module/spec/freshness/exception` passes. `uv run pytest tests/module/spec/freshness/scope tests/module/spec/freshness/exception -n 2` fails only because the modules cannot be imported yet.",
    "interface": "hscaffold.module.spec.freshness.exception re-exports these errors in a sorted __all__. They are defined in src/hscaffold/module/spec/freshness/exception/spec_freshness_errors.py:\n- class SESpecFreshnessError(SESpecError), first in the file; SESpecError comes from hscaffold.module.spec.exception. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (ExitCode from hscaffold.core.exception.enums).\n- class SESpecFreshnessOptionsInvalid(SESpecFreshnessError), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. It is built like every SESpecError, from the message and the action: SESpecFreshnessOptionsInvalid(\"<message>\", \"<action>\").\n\nhscaffold.module.spec.freshness.scope.scope (src/hscaffold/module/spec/freshness/scope/scope.py):\nclass FreshnessScope:\n  def __init__(self, root: Path, screen: Optional[str] = None, changed: bool = False, base: Optional[str] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    It stores self.root, self.screen, self.changed, self.base and self.git (a new GitProcess when None; GitProcess comes from hscaffold.core.git.process.process), and its own logger.\n  def validate(self) -> None: raises SESpecFreshnessOptionsInvalid when changed is True and base is None or blank, or when base is given and changed is False.\n  def is_partial(self) -> bool: True when screen is not None or changed is True.\n  def pages(self, states: Sequence[ScreenState], items: Sequence[Tuple[Mockup, ScreenState]], shots: Sequence[Screenshot], interfaces: Sequence[InterfaceConfig], problems: Sequence[str], changed: Optional[Sequence[str]]) -> Optional[Set[str]]\n    - It returns None when is_partial() is False: the whole tree is checked.\n    - Otherwise it returns the set of screen page paths to check, relative posix, as in ScreenState.page. A problem has the form \"<page>:<line>: <reason>\", and its page is the text before the first \":\".\n    - The screen filter (screen given) keeps the pages of the states whose screen equals self.screen, case-insensitively, and the problem pages whose file name starts with self.screen.lower() + \"-\". It raises SESpecFreshnessOptionsInvalid when nothing matches.\n    - The change filter (changed is not None) keeps a state's page when a changed file is one of these: the page itself; a source of one of its mock-ups, that is MockupSources(root).paths(state, mockup.persona, tokens) made relative posix, where tokens is the design_tokens of the interface named mockup.interface; one of its mock-up files (Mockup.path); or one of the screenshot files (Screenshot.path) of a shot whose screen is that state's screen. It keeps a problem's page when the page itself is in changed.\n    - When both filters are given, the result is their intersection.\n  async def changed_files(self) -> Optional[List[str]]: None when changed is False. Otherwise base = SpecGateBase(self.root, self.git), commit = await base.resolve(self.base), and it returns await base.changed(commit). It raises SESpecBaseUnreadable (hscaffold.module.spec.exception) when the base cannot be read.\n  The async method is declared after the sync ones.\n\nBuilt on these names, which it never redefines:\n- ScreenState (hscaffold.model.module.spec.mockup.state.state).\n- Mockup (hscaffold.model.module.spec.mockup.mockup).\n- Screenshot (hscaffold.model.module.spec.screenshot.screenshot).\n- InterfaceConfig (hscaffold.model.core.config.interface.config).\n- MockupSources (hscaffold.module.spec.mockup.source.source).\n- SpecGateBase (hscaffold.module.spec.gate.base.base): async resolve(reference) -> str and async changed(commit) -> List[str].",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the freshness report",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/freshness/report/test_report.py"
    ],
    "brief": "Write the tests of FreshnessReport, before the code. It writes the S-F10-01 report: one line per gap, each starting with its status word. In plain mode it prints only the findings, and nothing at all when there are none. On a terminal it adds the header and the result line. --format json gives the same findings for CI.\n\nSpecifications: S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md, UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md (alternative flows 1b and 2a), BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md, NFR-PLAT-01 docs/specs/05-non-functional/platforms.md. Rules: AGENT.md \"Tests\".\n\nOne class, TestFreshnessReport, in tests/module/spec/freshness/report/test_report.py. Build a TerminalConsole in plain mode and one in terminal mode, writing to a stream you read. See how the T3.11 tests do it in tests/module/spec/screenshot/report/test_report.py and tests/module/spec/screenshot/conftest.py, and import from there where it fits, without editing them. Cover these cases:\n- line() gives the exact text, with and without device, theme and hint.\n- ordered() puts FAIL before NOTE, then sorts by screen and by state.\n- Plain text with no finding prints nothing (TICKET acceptance criterion 5), and plain text with findings prints only their lines.\n- Terminal text prints the header and `Result  FAIL: ...` with a FAIL finding, and `Result  ok` with only NOTE findings.\n- JSON prints one object whose findings have screen, state, device, theme, check and message, with failures and notes counted. Covers acceptance criterion 11.\n- write_off() prints the off message in text (acceptance criterion 6), and an object with off true in JSON.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.freshness.report.report (src/hscaffold/module/spec/freshness/report/report.py):\nclass FreshnessReport:\n  OFF_MESSAGE: ClassVar[str] = \"No graphical interface declared: nothing to check.\"\n  def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    It stores self.console (TerminalConsole from hscaffold.core.terminal.output.console.console) and its own logger. Plain mode is console.probe.is_plain().\n  def ordered(self, findings: Sequence[FreshnessFinding]) -> List[FreshnessFinding]\n    It sorts by the key (status is not FreshnessStatus.FAIL, screen or \"\", state or \"\", check rank, device or \"\", theme or \"\", path or \"\"). The check ranks are PAGE 0, MANIFEST 1, MOCKUP 2 and SCREENSHOT 3.\n  def line(self, finding: FreshnessFinding) -> str\n    It joins these parts with two spaces (\"  \".join):\n    - finding.status.value.upper()\n    - screen or \"-\"\n    - f\"state {state or '-'}\"\n    - check.value\n    - problem.value\n    - when device is set: f\"{device} {theme}\" if theme is set, else device\n    - message\n    - when hint is set: f\"run: {hint}\"\n  def write_off(self, report_format: FreshnessReportFormat) -> None\n    TEXT writes OFF_MESSAGE. JSON writes json.dumps({\"findings\": [], \"failures\": 0, \"notes\": 0, \"off\": True}, sort_keys=True, indent=2, ensure_ascii=True).\n  def write_findings(self, findings: Sequence[FreshnessFinding], report_format: FreshnessReportFormat, screens: int, states: int) -> None\n    - JSON, in every mode: one console.write of json.dumps({\"findings\": [finding.model_dump(mode=\"json\") for finding in findings], \"failures\": <number of FAIL findings>, \"notes\": <number of NOTE findings>, \"off\": False}, sort_keys=True, indent=2, ensure_ascii=True).\n    - TEXT in plain mode: one console.write(self.line(finding)) per finding, in the order given, and nothing else, so nothing at all when there is no finding.\n    - TEXT on a terminal: first f\"Checking {screens} screens, {states} states\", then the finding lines. Then, when a FAIL finding exists, f\"Result  FAIL: {failures} gaps in {failed} screens. Exit code 1.\", where failed is the number of distinct screens of the FAIL findings. Otherwise f\"ok  {states} states, all complete and fresh\" then \"Result  ok\".\n    - It writes only through console.write. NOTE findings never make it print FAIL.\n\nBuilt on these names, which it never redefines: FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding), and FreshnessCheck, FreshnessProblem, FreshnessReportFormat and FreshnessStatus (hscaffold.model.module.spec.freshness.enums).",
    "done_when": "The file exists and `uv run ruff check tests/module/spec/freshness/report` passes. `uv run pytest tests/module/spec/freshness/report -n 2` fails only because hscaffold.module.spec.freshness.report cannot be imported yet.",
    "interface": "hscaffold.module.spec.freshness.report.report (src/hscaffold/module/spec/freshness/report/report.py):\nclass FreshnessReport:\n  OFF_MESSAGE: ClassVar[str] = \"No graphical interface declared: nothing to check.\"\n  def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    It stores self.console (TerminalConsole from hscaffold.core.terminal.output.console.console) and its own logger. Plain mode is console.probe.is_plain().\n  def ordered(self, findings: Sequence[FreshnessFinding]) -> List[FreshnessFinding]\n    It sorts by the key (status is not FreshnessStatus.FAIL, screen or \"\", state or \"\", check rank, device or \"\", theme or \"\", path or \"\"). The check ranks are PAGE 0, MANIFEST 1, MOCKUP 2 and SCREENSHOT 3.\n  def line(self, finding: FreshnessFinding) -> str\n    It joins these parts with two spaces (\"  \".join):\n    - finding.status.value.upper()\n    - screen or \"-\"\n    - f\"state {state or '-'}\"\n    - check.value\n    - problem.value\n    - when device is set: f\"{device} {theme}\" if theme is set, else device\n    - message\n    - when hint is set: f\"run: {hint}\"\n  def write_off(self, report_format: FreshnessReportFormat) -> None\n    TEXT writes OFF_MESSAGE. JSON writes json.dumps({\"findings\": [], \"failures\": 0, \"notes\": 0, \"off\": True}, sort_keys=True, indent=2, ensure_ascii=True).\n  def write_findings(self, findings: Sequence[FreshnessFinding], report_format: FreshnessReportFormat, screens: int, states: int) -> None\n    - JSON, in every mode: one console.write of json.dumps({\"findings\": [finding.model_dump(mode=\"json\") for finding in findings], \"failures\": <number of FAIL findings>, \"notes\": <number of NOTE findings>, \"off\": False}, sort_keys=True, indent=2, ensure_ascii=True).\n    - TEXT in plain mode: one console.write(self.line(finding)) per finding, in the order given, and nothing else, so nothing at all when there is no finding.\n    - TEXT on a terminal: first f\"Checking {screens} screens, {states} states\", then the finding lines. Then, when a FAIL finding exists, f\"Result  FAIL: {failures} gaps in {failed} screens. Exit code 1.\", where failed is the number of distinct screens of the FAIL findings. Otherwise f\"ok  {states} states, all complete and fresh\" then \"Result  ok\".\n    - It writes only through console.write. NOTE findings never make it print FAIL.\n\nBuilt on these names, which it never redefines: FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding), and FreshnessCheck, FreshnessProblem, FreshnessReportFormat and FreshnessStatus (hscaffold.model.module.spec.freshness.enums).",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the freshness check flow on a real project",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/freshness/freshness/conftest.py",
      "tests/module/spec/freshness/freshness/helpers.py",
      "tests/module/spec/freshness/freshness/test_missing.py",
      "tests/module/spec/freshness/freshness/test_stale.py",
      "tests/module/spec/freshness/freshness/test_clean.py",
      "tests/module/spec/freshness/freshness/test_partial.py"
    ],
    "brief": "Write the end-to-end tests of SpecFreshness.check(), before the code. Each one runs on a real project written to tmp_path: harness.yaml with modules.specs true and a gui section, screen pages with their States section, entity and persona pages, mock-ups stamped with their fingerprint, PNG screenshots and gui-manifest.json. The flow starts no browser.\n\nSpecifications (each test names the criterion it covers): UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md, BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md, BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md, BR-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md, E-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md, E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md, E-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md, FL-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-01-from-specifications-to-screenshots.md, S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md, NFR-PLAT-01 docs/specs/05-non-functional/platforms.md. Rules: AGENT.md \"Tests\": the folder holds at most five Python files besides conftest.py; one Test<Subject> class per file; helpers in helpers.py, imported by full path; fixtures in conftest.py; no mocks; a coroutine through asyncio.run.\n\nBuild the project the way the T3.11 tests do. Import their builders from tests/module/spec/screenshot/helpers.py and conftest.py where they fit, without editing them. Make the mock-ups and the manifest fresh with MockupSources, MockupFile.stamp, ScreenshotSources.digest and ScreenshotManifestFile.write.\n\n- test_missing.py (TestMissing) covers these criteria:\n  - 1: a screen page with three states and two mock-ups exits FAILURE and names the screen and the state with no mock-up.\n  - 2: no dark screenshot names the screen, state, device and theme.\n  - 7: a `none: <reason>` state asks for no mock-up.\n  - 8a: a missing mock-up gives one missing mock-up and its missing screenshots.\n  - 3a: a page with no States section is a page finding.\n  - 11: with --format json, the findings have screen, state, device, theme, check and message, with the same exit code as the text report.\n- test_stale.py (TestStale) covers these criteria:\n  - 3: an entity page changed after the screenshots makes stale the pictures of the screens that show the entity, and no other.\n  - 8: a manifest that is missing or unreadable makes every screenshot stale and names the manifest, with exit FAILURE.\n- test_clean.py (TestClean) covers these criteria:\n  - 5: a complete and fresh project prints nothing in plain mode and exits SUCCESS.\n  - 4: a copy made with shutil.copytree and os.utime set to other times gives the same findings and exit code.\n  - 6: no gui declared prints the off message, exits SUCCESS and changes no file.\n  - 10: only an orphaned picture, or a native desktop interface, gives NOTE lines and exits SUCCESS.\n  - In every case no file of the project changes: compare the bytes before and after.\n- test_partial.py (TestPartial) covers criterion 12:\n  - --screen checks only that screen.\n  - --changed --base on a Git repository made in tmp_path checks only the screens whose sources the change touches.\n  - --changed without --base raises SESpecFreshnessOptionsInvalid.\n  - A missing harness.yaml raises SELifecycleConfigRefused (criterion 9).\n  - A missing specifications folder raises SESpecFolderMissing.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.freshness.freshness (src/hscaffold/module/spec/freshness/freshness.py; the package hscaffold.module.spec.freshness has an __init__.py):\nclass SpecFreshness(SpecFlow)  (SpecFlow from hscaffold.module.spec.flow)\n  COMMAND: ClassVar[str] = \"hscaffold spec gui check\"\n  def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, screen: Optional[str] = None, changed: bool = False, base: Optional[str] = None, report_format: FreshnessReportFormat = FreshnessReportFormat.TEXT, git: Optional[GitProcess] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    It calls super().__init__(roots, folder, console) and stores the options and its own logger. ScopeRoots comes from hscaffold.model.module.lifecycle.root.roots, GitProcess from hscaffold.core.git.process.process and TerminalConsole from hscaffold.core.terminal.output.console.console.\n  def check(self) -> ExitCode\n    1. scope = FreshnessScope(self.root, screen, changed, base, git), then scope.validate().\n    2. config = self._spec_config(). When config.gui is None or not config.gui.is_declared: FreshnessReport(self.console).write_off(report_format), then return ExitCode.SUCCESS, having written no file.\n    3. self.folder = self._normalised_folder(self.folder). Raise SESpecFolderMissing (hscaffold.module.spec.exception) when root / folder is not a folder.\n    4. states, problems = ScreenStateReader(self.root, self.folder).states(config.gui.states).\n    5. items, found = SpecMockups(self.roots, engine_version, self.folder).targets(config, states), then problems += found.\n    6. shots = SpecScreenshots(self.roots, engine_version, self.folder).screenshot_targets(config, states)[0]. The problems it returns are left out, because the mock-up checks report them.\n    7. changed_files = asyncio.run(scope.changed_files()), then pages = scope.pages(states, items, [shot for shot, _, _ in shots], config.gui.interfaces, problems, changed_files). When pages is not None, keep only the states, items, shots and problems of those pages.\n    8. The findings are these:\n       - each problem \"<page>:<line>: <reason>\" gives a FreshnessFinding(status=FAIL, check=PAGE, problem=INVALID, message=<the problem text>, path=<page>);\n       - MockupFreshness(self.root).judge(items, config.gui.interfaces);\n       - ScreenshotFreshness(self.root).missing(mockup, interface) for each mock-up that judge found MISSING;\n       - ScreenshotFreshness(self.root).judge(shots, self.root / <screenshots folder> / ScreenshotManifestFile.NAME, <the paths of the mock-ups found STALE>), where the screenshots folder is SpecScreenshots(...).screenshots_folder(config);\n       - only when scope.is_partial() is False: OrphanFinder(self.root).find(<mockups folder>, <screenshots folder>, <the Mockup.path of every item and the Screenshot.path of every shot>), where the mockups folder is SpecMockups(...).mockups_folder(config).\n    9. report = FreshnessReport(self.console), then report.write_findings(report.ordered(findings), report_format, screens=<the number of distinct pages of the states kept>, states=<the number of states kept>).\n    10. Return ExitCode.FAILURE when a finding has status FAIL, else ExitCode.SUCCESS. NOTE findings never change it.\n    It raises SELifecycleConfigRefused (a missing, unreadable or invalid harness.yaml, an invalid gui key included), SESpecModuleOff, SESpecFolderInvalid, SESpecFolderMissing, SESpecPageUnreadable, SESpecBaseUnreadable and SESpecFreshnessOptionsInvalid.\n    It writes no file, starts no browser and makes no network call. Git is used only for --changed.\n\nThe classes of this ticket it calls:\n- FreshnessScope(root, screen, changed, base, git), from hscaffold.module.spec.freshness.scope.scope, with validate(), is_partial(), pages(...) and async changed_files().\n- MockupFreshness(root).judge(items, interfaces), from hscaffold.module.spec.freshness.mockup.mockup.\n- ScreenshotFreshness(root), from hscaffold.module.spec.freshness.screenshot.screenshot, with missing(mockup, interface) and judge(targets, manifest, stale).\n- OrphanFinder(root).find(mockups, screenshots, expected), from hscaffold.module.spec.freshness.orphan.orphan.\n- FreshnessReport(console), from hscaffold.module.spec.freshness.report.report, with ordered, line, write_off and write_findings.\n- FreshnessFinding, from hscaffold.model.module.spec.freshness.finding.finding.\n- FreshnessCheck, FreshnessProblem, FreshnessReportFormat and FreshnessStatus, from hscaffold.model.module.spec.freshness.enums.\n- SESpecFreshnessOptionsInvalid, from hscaffold.module.spec.freshness.exception.\n\nThe prerequisites it calls, never redefined:\n- ScreenStateReader(root, folder).states(names), from hscaffold.module.spec.mockup.state.state.\n- SpecMockups(roots, engine_version, folder), from hscaffold.module.spec.mockup.mockup, with targets(config, states) -> Tuple[List[Tuple[Mockup, ScreenState]], List[str]] and mockups_folder(config) -> str.\n- SpecScreenshots(roots, engine_version, folder), from hscaffold.module.spec.screenshot.screenshot, with screenshot_targets(config, states) -> Tuple[List[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], List[str]] and screenshots_folder(config) -> str.\n- ScreenshotManifestFile.NAME = \"gui-manifest.json\".\n- GuiConfig.is_declared, states and interfaces.\n- ExitCode, from hscaffold.core.exception.enums.",
    "done_when": "The six files exist, the folder holds at most five Python files besides conftest.py, `uv run ruff check tests/module/spec/freshness/freshness` passes and `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/module/spec/freshness/freshness -n 2` fails only because hscaffold.module.spec.freshness.freshness cannot be imported yet.",
    "interface": "hscaffold.module.spec.freshness.freshness (src/hscaffold/module/spec/freshness/freshness.py; the package hscaffold.module.spec.freshness has an __init__.py):\nclass SpecFreshness(SpecFlow)  (SpecFlow from hscaffold.module.spec.flow)\n  COMMAND: ClassVar[str] = \"hscaffold spec gui check\"\n  def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, screen: Optional[str] = None, changed: bool = False, base: Optional[str] = None, report_format: FreshnessReportFormat = FreshnessReportFormat.TEXT, git: Optional[GitProcess] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    It calls super().__init__(roots, folder, console) and stores the options and its own logger. ScopeRoots comes from hscaffold.model.module.lifecycle.root.roots, GitProcess from hscaffold.core.git.process.process and TerminalConsole from hscaffold.core.terminal.output.console.console.\n  def check(self) -> ExitCode\n    1. scope = FreshnessScope(self.root, screen, changed, base, git), then scope.validate().\n    2. config = self._spec_config(). When config.gui is None or not config.gui.is_declared: FreshnessReport(self.console).write_off(report_format), then return ExitCode.SUCCESS, having written no file.\n    3. self.folder = self._normalised_folder(self.folder). Raise SESpecFolderMissing (hscaffold.module.spec.exception) when root / folder is not a folder.\n    4. states, problems = ScreenStateReader(self.root, self.folder).states(config.gui.states).\n    5. items, found = SpecMockups(self.roots, engine_version, self.folder).targets(config, states), then problems += found.\n    6. shots = SpecScreenshots(self.roots, engine_version, self.folder).screenshot_targets(config, states)[0]. The problems it returns are left out, because the mock-up checks report them.\n    7. changed_files = asyncio.run(scope.changed_files()), then pages = scope.pages(states, items, [shot for shot, _, _ in shots], config.gui.interfaces, problems, changed_files). When pages is not None, keep only the states, items, shots and problems of those pages.\n    8. The findings are these:\n       - each problem \"<page>:<line>: <reason>\" gives a FreshnessFinding(status=FAIL, check=PAGE, problem=INVALID, message=<the problem text>, path=<page>);\n       - MockupFreshness(self.root).judge(items, config.gui.interfaces);\n       - ScreenshotFreshness(self.root).missing(mockup, interface) for each mock-up that judge found MISSING;\n       - ScreenshotFreshness(self.root).judge(shots, self.root / <screenshots folder> / ScreenshotManifestFile.NAME, <the paths of the mock-ups found STALE>), where the screenshots folder is SpecScreenshots(...).screenshots_folder(config);\n       - only when scope.is_partial() is False: OrphanFinder(self.root).find(<mockups folder>, <screenshots folder>, <the Mockup.path of every item and the Screenshot.path of every shot>), where the mockups folder is SpecMockups(...).mockups_folder(config).\n    9. report = FreshnessReport(self.console), then report.write_findings(report.ordered(findings), report_format, screens=<the number of distinct pages of the states kept>, states=<the number of states kept>).\n    10. Return ExitCode.FAILURE when a finding has status FAIL, else ExitCode.SUCCESS. NOTE findings never change it.\n    It raises SELifecycleConfigRefused (a missing, unreadable or invalid harness.yaml, an invalid gui key included), SESpecModuleOff, SESpecFolderInvalid, SESpecFolderMissing, SESpecPageUnreadable, SESpecBaseUnreadable and SESpecFreshnessOptionsInvalid.\n    It writes no file, starts no browser and makes no network call. Git is used only for --changed.\n\nThe classes of this ticket it calls:\n- FreshnessScope(root, screen, changed, base, git), from hscaffold.module.spec.freshness.scope.scope, with validate(), is_partial(), pages(...) and async changed_files().\n- MockupFreshness(root).judge(items, interfaces), from hscaffold.module.spec.freshness.mockup.mockup.\n- ScreenshotFreshness(root), from hscaffold.module.spec.freshness.screenshot.screenshot, with missing(mockup, interface) and judge(targets, manifest, stale).\n- OrphanFinder(root).find(mockups, screenshots, expected), from hscaffold.module.spec.freshness.orphan.orphan.\n- FreshnessReport(console), from hscaffold.module.spec.freshness.report.report, with ordered, line, write_off and write_findings.\n- FreshnessFinding, from hscaffold.model.module.spec.freshness.finding.finding.\n- FreshnessCheck, FreshnessProblem, FreshnessReportFormat and FreshnessStatus, from hscaffold.model.module.spec.freshness.enums.\n- SESpecFreshnessOptionsInvalid, from hscaffold.module.spec.freshness.exception.\n\nThe prerequisites it calls, never redefined:\n- ScreenStateReader(root, folder).states(names), from hscaffold.module.spec.mockup.state.state.\n- SpecMockups(roots, engine_version, folder), from hscaffold.module.spec.mockup.mockup, with targets(config, states) -> Tuple[List[Tuple[Mockup, ScreenState]], List[str]] and mockups_folder(config) -> str.\n- SpecScreenshots(roots, engine_version, folder), from hscaffold.module.spec.screenshot.screenshot, with screenshot_targets(config, states) -> Tuple[List[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], List[str]] and screenshots_folder(config) -> str.\n- ScreenshotManifestFile.NAME = \"gui-manifest.json\".\n- GuiConfig.is_declared, states and interfaces.\n- ExitCode, from hscaffold.core.exception.enums.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the hscaffold spec gui check command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/spec/gui/test_check.py"
    ],
    "brief": "Write the tests of the command `hscaffold spec gui check`, before the code. Run it through Typer on the real application, as tests/command/spec/screenshot/test_command.py does for `spec gui screenshots` (read it and copy its way of building the app and the project). Each test checks the exit codes of S-F10-01: 0 clean or off, 1 with a gap, 2 when the check could not run.\n\nSpecifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md (Trigger, Commands and configuration, error flow 2b), S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md, BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md, the repository layout docs/specs/03-technical/repository-layout.md (a command holds no logic and calls a module). Rules: AGENT.md \"Tests\"; tests/command/spec/ already holds five test files, so this one goes in tests/command/spec/gui/.\n\nOne class, TestSpecGuiCheckCommand, in tests/command/spec/gui/test_check.py. Cover these cases:\n- `spec gui --help` lists check.\n- `spec gui check --help` lists --screen, --changed, --base, --format and --folder.\n- No harness.yaml, and an invalid gui key, each exit 2 with a message saying so. Covers TICKET acceptance criterion 9.\n- --changed without --base exits 2.\n- A project with no gui declared exits 0 and prints the off message. Covers acceptance criterion 6.\n- A project with a missing mock-up exits 1.\n- The same project with --format json exits 1 and prints JSON that parses, with the findings fields. Covers acceptance criterion 11.\n\nInterface (the tests and the code meet on it): hscaffold.command.spec.gui.check (src/hscaffold/command/spec/gui/check.py):\nclass SpecGuiCheckCommand(LifecycleCommand)  (LifecycleCommand from hscaffold.command.lifecycle.lifecycle)\n  NAME: ClassVar[str] = \"check\". HELP, SCREEN_HELP, CHANGED_HELP, BASE_HELP, FORMAT_HELP and FOLDER_HELP are ClassVar[str] help texts.\n  def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n    It calls super().__init__(), then stores its own logger and self.version = version or PackageVersion(). PackageVersion comes from hscaffold.core.terminal.version.version.\n  def callback(self) -> Callable[..., None]: returns self.check.\n  def register(self, app: typer.Typer) -> None: app.command(name=self.NAME, help=self.HELP)(self.check).\n  def check(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option(\"--screen\", help=SpecGuiCheckCommand.SCREEN_HELP)] = None, changed: Annotated[bool, typer.Option(\"--changed\", help=SpecGuiCheckCommand.CHANGED_HELP)] = False, base: Annotated[Optional[str], typer.Option(\"--base\", help=SpecGuiCheckCommand.BASE_HELP)] = None, report_format: Annotated[FreshnessReportFormat, typer.Option(\"--format\", help=SpecGuiCheckCommand.FORMAT_HELP)] = FreshnessReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecGuiCheckCommand.FOLDER_HELP)] = None) -> None\n    Its body is code = SpecFreshness(self._roots(), self.version.read(), folder, screen, changed, base, report_format).check(), then self._leave(ctx, code). It holds no branch, loop, try, with or comprehension.\n  The method names follow the existing commands (SpecScreenshotsCommand in hscaffold.command.spec.gui.screenshots).\n\nhscaffold.command.spec.mockups.SpecMockupsCommand.register(app) adds SpecGuiCheckCommand(version=self.version).register(group) to the gui group, beside SpecScreenshotsCommand.\n\nCommand line: hscaffold spec gui check [--screen <ID>] [--changed --base <ref>] [--format text|json] [--folder <path>].\nExit codes: 0 when clean or the capability is off; 1 with a FAIL finding; 2 when the check cannot run (SELifecycleConfigRefused, SESpecFolderMissing, SESpecFolderInvalid, SESpecBaseUnreadable, SESpecFreshnessOptionsInvalid).\nSpecFreshness comes from hscaffold.module.spec.freshness.freshness, and FreshnessReportFormat (JSON = \"json\", TEXT = \"text\") from hscaffold.model.module.spec.freshness.enums.",
    "done_when": "The file exists and `uv run ruff check tests/command/spec/gui` passes. `uv run pytest tests/command/spec/gui -n 2` fails only because hscaffold.command.spec.gui.check does not exist yet, or because `check` is not yet a command of the gui group.",
    "interface": "hscaffold.command.spec.gui.check (src/hscaffold/command/spec/gui/check.py):\nclass SpecGuiCheckCommand(LifecycleCommand)  (LifecycleCommand from hscaffold.command.lifecycle.lifecycle)\n  NAME: ClassVar[str] = \"check\". HELP, SCREEN_HELP, CHANGED_HELP, BASE_HELP, FORMAT_HELP and FOLDER_HELP are ClassVar[str] help texts.\n  def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n    It calls super().__init__(), then stores its own logger and self.version = version or PackageVersion(). PackageVersion comes from hscaffold.core.terminal.version.version.\n  def callback(self) -> Callable[..., None]: returns self.check.\n  def register(self, app: typer.Typer) -> None: app.command(name=self.NAME, help=self.HELP)(self.check).\n  def check(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option(\"--screen\", help=SpecGuiCheckCommand.SCREEN_HELP)] = None, changed: Annotated[bool, typer.Option(\"--changed\", help=SpecGuiCheckCommand.CHANGED_HELP)] = False, base: Annotated[Optional[str], typer.Option(\"--base\", help=SpecGuiCheckCommand.BASE_HELP)] = None, report_format: Annotated[FreshnessReportFormat, typer.Option(\"--format\", help=SpecGuiCheckCommand.FORMAT_HELP)] = FreshnessReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecGuiCheckCommand.FOLDER_HELP)] = None) -> None\n    Its body is code = SpecFreshness(self._roots(), self.version.read(), folder, screen, changed, base, report_format).check(), then self._leave(ctx, code). It holds no branch, loop, try, with or comprehension.\n  The method names follow the existing commands (SpecScreenshotsCommand in hscaffold.command.spec.gui.screenshots).\n\nhscaffold.command.spec.mockups.SpecMockupsCommand.register(app) adds SpecGuiCheckCommand(version=self.version).register(group) to the gui group, beside SpecScreenshotsCommand.\n\nCommand line: hscaffold spec gui check [--screen <ID>] [--changed --base <ref>] [--format text|json] [--folder <path>].\nExit codes: 0 when clean or the capability is off; 1 with a FAIL finding; 2 when the check cannot run (SELifecycleConfigRefused, SESpecFolderMissing, SESpecFolderInvalid, SESpecBaseUnreadable, SESpecFreshnessOptionsInvalid).\nSpecFreshness comes from hscaffold.module.spec.freshness.freshness, and FreshnessReportFormat (JSON = \"json\", TEXT = \"text\") from hscaffold.model.module.spec.freshness.enums.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "The freshness finding model and its enums",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/spec/freshness/__init__.py",
      "src/hscaffold/model/module/spec/freshness/enums.py",
      "src/hscaffold/model/module/spec/freshness/finding/__init__.py",
      "src/hscaffold/model/module/spec/freshness/finding/finding.py",
      "src/hscaffold/model/module/spec/freshness/finding/exception/__init__.py",
      "src/hscaffold/model/module/spec/freshness/finding/exception/freshness_finding_exceptions.py"
    ],
    "brief": "Write the models of the freshness check exactly as the interface pins them, so that the tests of K01 pass. FreshnessFinding is one finding of the S-F10-01 report, and the enums are its status, check, problem and report format.\n\nSpecifications: S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md, UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md, E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md, E-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md, D37 docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md, D38 docs/specs/06-decisions/technical/d38-kebab-case-data-names.md, repository layout docs/specs/03-technical/repository-layout.md.\n\nRules: AGENT.md sections \"Models\", \"Pydantic models\", \"Exceptions\", \"Data and enums\" and \"Docstrings and comments\". Concretely:\n- Every field has a Field(description=...) and a validate_<field> validator in mode=\"before\", with no @classmethod.\n- Strings are stripped and an empty one is refused. A bool is refused. None becomes the default.\n- The model imports only hscaffold.model and hscaffold.core.exception, and never logs.\n- Grouped exceptions come base first, and exception/__init__.py re-exports them in a sorted __all__.\n- The enums are @unique, sorted, with their members under Attributes:.\n\nCopy the shape of an existing model of the same layer: Mockup in src/hscaffold/model/module/spec/mockup/mockup.py and its exception package.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.spec.freshness (folder src/hscaffold/model/module/spec/freshness/).\n\nhscaffold.model.module.spec.freshness.enums (enums.py: each enum is a @unique StrEnum, sorted by name, with kebab-case values):\n- class FreshnessCheck(StrEnum): MANIFEST = \"manifest\"; MOCKUP = \"mock-up\"; PAGE = \"page\"; SCREENSHOT = \"screenshot\"\n- class FreshnessProblem(StrEnum): INVALID = \"invalid\"; MISSING = \"missing\"; NOT_CAPTURED = \"not-captured\"; ORPHANED = \"orphaned\"; STALE = \"stale\"; UNREADABLE = \"unreadable\"; WRONG_SIZE = \"wrong-size\"\n- class FreshnessReportFormat(StrEnum): JSON = \"json\"; TEXT = \"text\"\n- class FreshnessStatus(StrEnum): FAIL = \"fail\"; NOTE = \"note\"\n\nhscaffold.model.module.spec.freshness.finding.finding:\n- class FreshnessFinding(pydantic.BaseModel) with model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  ClassVars: SCREEN_PATTERN: ClassVar[str] = r\"^S-F[1-9][0-9]*-[0-9]{2,}$\"; WORD_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9-]+$\"; PERSONA_PATTERN: ClassVar[str] = r\"^U[0-9]+$\"; DRIVE_PATTERN: ClassVar[str] = r\"^[A-Za-z]:\"\n  Each field has a Field(description=...) and a validate_<field> validator in mode=\"before\" that raises the field's exception:\n  - status: FreshnessStatus, required: a member or its value, anything else raises SEFreshnessFindingInvalidStatus\n  - check: FreshnessCheck, required, else SEFreshnessFindingInvalidCheck\n  - problem: FreshnessProblem, required, else SEFreshnessFindingInvalidProblem\n  - message: str, required, a str only, stripped and non-empty, else SEFreshnessFindingInvalidMessage\n  - screen: Optional[str] = None, stripped, matching SCREEN_PATTERN, else SEFreshnessFindingInvalidScreen\n  - state: Optional[str] = None, matching WORD_PATTERN, else SEFreshnessFindingInvalidState\n  - persona: Optional[str] = None, matching PERSONA_PATTERN, else SEFreshnessFindingInvalidPersona\n  - device: Optional[str] = None, matching WORD_PATTERN, else SEFreshnessFindingInvalidDevice\n  - theme: Optional[str] = None, matching WORD_PATTERN, else SEFreshnessFindingInvalidTheme\n  - path: Optional[str] = None, stripped and non-empty, a relative posix path (no backslash, no leading \"/\", no drive letter, no \".\" or \"..\" segment), else SEFreshnessFindingInvalidPath\n  - hint: Optional[str] = None, stripped and non-empty, else SEFreshnessFindingInvalidHint\n  None stays None for every optional field. A bool, a number, a list or a dict is refused with the field's exception.\n  model_dump(mode=\"json\") gives the keys status, check, problem, message, screen, state, persona, device, theme, path and hint, with the enum values as strings.\n\nhscaffold.model.module.spec.freshness.finding.exception re-exports every exception in a sorted __all__. They are defined in finding/exception/freshness_finding_exceptions.py:\n- class SEInvalidFreshnessFindingException(SEInvalidModelException), first in the file; SEInvalidModelException comes from hscaffold.core.exception.base_exceptions\n- SEFreshnessFindingInvalidCheck, SEFreshnessFindingInvalidDevice, SEFreshnessFindingInvalidHint, SEFreshnessFindingInvalidMessage, SEFreshnessFindingInvalidPath, SEFreshnessFindingInvalidPersona, SEFreshnessFindingInvalidProblem, SEFreshnessFindingInvalidScreen, SEFreshnessFindingInvalidState, SEFreshnessFindingInvalidStatus and SEFreshnessFindingInvalidTheme, each a subclass of SEInvalidFreshnessFindingException, sorted by name after it.",
    "done_when": "`uv run pytest tests/model/module/spec/freshness -n 2` passes and `uv run pytest tests/convention -n 2` passes. `uv run mypy src/hscaffold/model/module/spec/freshness` and `uv run ruff check src/hscaffold/model/module/spec/freshness` are clean.",
    "interface": "Package hscaffold.model.module.spec.freshness (folder src/hscaffold/model/module/spec/freshness/).\n\nhscaffold.model.module.spec.freshness.enums (enums.py: each enum is a @unique StrEnum, sorted by name, with kebab-case values):\n- class FreshnessCheck(StrEnum): MANIFEST = \"manifest\"; MOCKUP = \"mock-up\"; PAGE = \"page\"; SCREENSHOT = \"screenshot\"\n- class FreshnessProblem(StrEnum): INVALID = \"invalid\"; MISSING = \"missing\"; NOT_CAPTURED = \"not-captured\"; ORPHANED = \"orphaned\"; STALE = \"stale\"; UNREADABLE = \"unreadable\"; WRONG_SIZE = \"wrong-size\"\n- class FreshnessReportFormat(StrEnum): JSON = \"json\"; TEXT = \"text\"\n- class FreshnessStatus(StrEnum): FAIL = \"fail\"; NOTE = \"note\"\n\nhscaffold.model.module.spec.freshness.finding.finding:\n- class FreshnessFinding(pydantic.BaseModel) with model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  ClassVars: SCREEN_PATTERN: ClassVar[str] = r\"^S-F[1-9][0-9]*-[0-9]{2,}$\"; WORD_PATTERN: ClassVar[str] = r\"^[A-Za-z0-9-]+$\"; PERSONA_PATTERN: ClassVar[str] = r\"^U[0-9]+$\"; DRIVE_PATTERN: ClassVar[str] = r\"^[A-Za-z]:\"\n  Each field has a Field(description=...) and a validate_<field> validator in mode=\"before\" that raises the field's exception:\n  - status: FreshnessStatus, required: a member or its value, anything else raises SEFreshnessFindingInvalidStatus\n  - check: FreshnessCheck, required, else SEFreshnessFindingInvalidCheck\n  - problem: FreshnessProblem, required, else SEFreshnessFindingInvalidProblem\n  - message: str, required, a str only, stripped and non-empty, else SEFreshnessFindingInvalidMessage\n  - screen: Optional[str] = None, stripped, matching SCREEN_PATTERN, else SEFreshnessFindingInvalidScreen\n  - state: Optional[str] = None, matching WORD_PATTERN, else SEFreshnessFindingInvalidState\n  - persona: Optional[str] = None, matching PERSONA_PATTERN, else SEFreshnessFindingInvalidPersona\n  - device: Optional[str] = None, matching WORD_PATTERN, else SEFreshnessFindingInvalidDevice\n  - theme: Optional[str] = None, matching WORD_PATTERN, else SEFreshnessFindingInvalidTheme\n  - path: Optional[str] = None, stripped and non-empty, a relative posix path (no backslash, no leading \"/\", no drive letter, no \".\" or \"..\" segment), else SEFreshnessFindingInvalidPath\n  - hint: Optional[str] = None, stripped and non-empty, else SEFreshnessFindingInvalidHint\n  None stays None for every optional field. A bool, a number, a list or a dict is refused with the field's exception.\n  model_dump(mode=\"json\") gives the keys status, check, problem, message, screen, state, persona, device, theme, path and hint, with the enum values as strings.\n\nhscaffold.model.module.spec.freshness.finding.exception re-exports every exception in a sorted __all__. They are defined in finding/exception/freshness_finding_exceptions.py:\n- class SEInvalidFreshnessFindingException(SEInvalidModelException), first in the file; SEInvalidModelException comes from hscaffold.core.exception.base_exceptions\n- SEFreshnessFindingInvalidCheck, SEFreshnessFindingInvalidDevice, SEFreshnessFindingInvalidHint, SEFreshnessFindingInvalidMessage, SEFreshnessFindingInvalidPath, SEFreshnessFindingInvalidPersona, SEFreshnessFindingInvalidProblem, SEFreshnessFindingInvalidScreen, SEFreshnessFindingInvalidState, SEFreshnessFindingInvalidStatus and SEFreshnessFindingInvalidTheme, each a subclass of SEInvalidFreshnessFindingException, sorted by name after it.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "The scope of the check and its usage errors",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/module/spec/freshness/exception/__init__.py",
      "src/hscaffold/module/spec/freshness/exception/spec_freshness_errors.py",
      "src/hscaffold/module/spec/freshness/scope/__init__.py",
      "src/hscaffold/module/spec/freshness/scope/scope.py"
    ],
    "brief": "Write the freshness errors and FreshnessScope exactly as the interface pins them, so that the tests of K05 pass. The scope narrows the check to `--screen <ID>`, or to the screens whose sources `--changed --base <ref>` touches, while the fingerprints stay resolved against the whole tree. It refuses a wrong use of the options with exit code 2.\n\nSpecifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md (alternative flow 1a, and \"Git is used only for --changed\"), BR-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md, S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md (exit code 2).\n\nReuse SpecGateBase (hscaffold.module.spec.gate.base.base) for the Git base and the changed files, and MockupSources for the sources of a mock-up. Never call Git another way.\n\nRules: AGENT.md \"File shape\" (async methods after the sync ones), \"Exceptions\" (one family in spec_freshness_errors.py, base first; the package's __init__.py re-exports them in a sorted __all__; log at ERROR just before each raise), \"Messages\" (use the exception-and-log-messages skill), \"Logging\", \"Docstrings and comments\", \"Typing\" and \"Imports\".\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.freshness.exception re-exports these errors in a sorted __all__. They are defined in src/hscaffold/module/spec/freshness/exception/spec_freshness_errors.py:\n- class SESpecFreshnessError(SESpecError), first in the file; SESpecError comes from hscaffold.module.spec.exception. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (ExitCode from hscaffold.core.exception.enums).\n- class SESpecFreshnessOptionsInvalid(SESpecFreshnessError), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. It is built like every SESpecError, from the message and the action: SESpecFreshnessOptionsInvalid(\"<message>\", \"<action>\").\n\nhscaffold.module.spec.freshness.scope.scope (src/hscaffold/module/spec/freshness/scope/scope.py):\nclass FreshnessScope:\n  def __init__(self, root: Path, screen: Optional[str] = None, changed: bool = False, base: Optional[str] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    It stores self.root, self.screen, self.changed, self.base and self.git (a new GitProcess when None; GitProcess comes from hscaffold.core.git.process.process), and its own logger.\n  def validate(self) -> None: raises SESpecFreshnessOptionsInvalid when changed is True and base is None or blank, or when base is given and changed is False.\n  def is_partial(self) -> bool: True when screen is not None or changed is True.\n  def pages(self, states: Sequence[ScreenState], items: Sequence[Tuple[Mockup, ScreenState]], shots: Sequence[Screenshot], interfaces: Sequence[InterfaceConfig], problems: Sequence[str], changed: Optional[Sequence[str]]) -> Optional[Set[str]]\n    - It returns None when is_partial() is False: the whole tree is checked.\n    - Otherwise it returns the set of screen page paths to check, relative posix, as in ScreenState.page. A problem has the form \"<page>:<line>: <reason>\", and its page is the text before the first \":\".\n    - The screen filter (screen given) keeps the pages of the states whose screen equals self.screen, case-insensitively, and the problem pages whose file name starts with self.screen.lower() + \"-\". It raises SESpecFreshnessOptionsInvalid when nothing matches.\n    - The change filter (changed is not None) keeps a state's page when a changed file is one of these: the page itself; a source of one of its mock-ups, that is MockupSources(root).paths(state, mockup.persona, tokens) made relative posix, where tokens is the design_tokens of the interface named mockup.interface; one of its mock-up files (Mockup.path); or one of the screenshot files (Screenshot.path) of a shot whose screen is that state's screen. It keeps a problem's page when the page itself is in changed.\n    - When both filters are given, the result is their intersection.\n  async def changed_files(self) -> Optional[List[str]]: None when changed is False. Otherwise base = SpecGateBase(self.root, self.git), commit = await base.resolve(self.base), and it returns await base.changed(commit). It raises SESpecBaseUnreadable (hscaffold.module.spec.exception) when the base cannot be read.\n  The async method is declared after the sync ones.\n\nBuilt on these names, which it never redefines:\n- ScreenState (hscaffold.model.module.spec.mockup.state.state).\n- Mockup (hscaffold.model.module.spec.mockup.mockup).\n- Screenshot (hscaffold.model.module.spec.screenshot.screenshot).\n- InterfaceConfig (hscaffold.model.core.config.interface.config).\n- MockupSources (hscaffold.module.spec.mockup.source.source).\n- SpecGateBase (hscaffold.module.spec.gate.base.base): async resolve(reference) -> str and async changed(commit) -> List[str].",
    "done_when": "`uv run pytest tests/module/spec/freshness/scope tests/module/spec/freshness/exception -n 2` passes and `uv run pytest tests/convention -n 2` passes. `uv run mypy src/hscaffold/module/spec/freshness/scope src/hscaffold/module/spec/freshness/exception` and `uv run ruff check` on both folders are clean.",
    "interface": "hscaffold.module.spec.freshness.exception re-exports these errors in a sorted __all__. They are defined in src/hscaffold/module/spec/freshness/exception/spec_freshness_errors.py:\n- class SESpecFreshnessError(SESpecError), first in the file; SESpecError comes from hscaffold.module.spec.exception. EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (ExitCode from hscaffold.core.exception.enums).\n- class SESpecFreshnessOptionsInvalid(SESpecFreshnessError), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. It is built like every SESpecError, from the message and the action: SESpecFreshnessOptionsInvalid(\"<message>\", \"<action>\").\n\nhscaffold.module.spec.freshness.scope.scope (src/hscaffold/module/spec/freshness/scope/scope.py):\nclass FreshnessScope:\n  def __init__(self, root: Path, screen: Optional[str] = None, changed: bool = False, base: Optional[str] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None\n    It stores self.root, self.screen, self.changed, self.base and self.git (a new GitProcess when None; GitProcess comes from hscaffold.core.git.process.process), and its own logger.\n  def validate(self) -> None: raises SESpecFreshnessOptionsInvalid when changed is True and base is None or blank, or when base is given and changed is False.\n  def is_partial(self) -> bool: True when screen is not None or changed is True.\n  def pages(self, states: Sequence[ScreenState], items: Sequence[Tuple[Mockup, ScreenState]], shots: Sequence[Screenshot], interfaces: Sequence[InterfaceConfig], problems: Sequence[str], changed: Optional[Sequence[str]]) -> Optional[Set[str]]\n    - It returns None when is_partial() is False: the whole tree is checked.\n    - Otherwise it returns the set of screen page paths to check, relative posix, as in ScreenState.page. A problem has the form \"<page>:<line>: <reason>\", and its page is the text before the first \":\".\n    - The screen filter (screen given) keeps the pages of the states whose screen equals self.screen, case-insensitively, and the problem pages whose file name starts with self.screen.lower() + \"-\". It raises SESpecFreshnessOptionsInvalid when nothing matches.\n    - The change filter (changed is not None) keeps a state's page when a changed file is one of these: the page itself; a source of one of its mock-ups, that is MockupSources(root).paths(state, mockup.persona, tokens) made relative posix, where tokens is the design_tokens of the interface named mockup.interface; one of its mock-up files (Mockup.path); or one of the screenshot files (Screenshot.path) of a shot whose screen is that state's screen. It keeps a problem's page when the page itself is in changed.\n    - When both filters are given, the result is their intersection.\n  async def changed_files(self) -> Optional[List[str]]: None when changed is False. Otherwise base = SpecGateBase(self.root, self.git), commit = await base.resolve(self.base), and it returns await base.changed(commit). It raises SESpecBaseUnreadable (hscaffold.module.spec.exception) when the base cannot be read.\n  The async method is declared after the sync ones.\n\nBuilt on these names, which it never redefines:\n- ScreenState (hscaffold.model.module.spec.mockup.state.state).\n- Mockup (hscaffold.model.module.spec.mockup.mockup).\n- Screenshot (hscaffold.model.module.spec.screenshot.screenshot).\n- InterfaceConfig (hscaffold.model.core.config.interface.config).\n- MockupSources (hscaffold.module.spec.mockup.source.source).\n- SpecGateBase (hscaffold.module.spec.gate.base.base): async resolve(reference) -> str and async changed(commit) -> List[str].",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "The mock-up freshness judge",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/spec/freshness/mockup/__init__.py",
      "src/hscaffold/module/spec/freshness/mockup/mockup.py"
    ],
    "brief": "Write MockupFreshness exactly as the interface pins it, so that the tests of K02 pass. For each mock-up the declared states call for, it reports a missing file, or a stamped fingerprint that differs from its sources (stale).\n\nSpecifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md (steps 3 and 4), BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md, BR-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md, E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md, repository layout docs/specs/03-technical/repository-layout.md (the module layer uses only the layers below it).\n\nReuse MockupFile and MockupSources of T3.10, and never rewrite their fingerprint logic. Rules: AGENT.md \"File shape\" (one class; banners; async after sync), \"Logging\" (the logger is the last argument and stored by the class itself; DEBUG for each decision, INFO for what was judged; lazy arguments), \"Docstrings and comments\", \"Typing\" and \"Imports\" (group comments, absolute imports). It reads only and never writes.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.freshness.mockup.mockup (src/hscaffold/module/spec/freshness/mockup/mockup.py):\nclass MockupFreshness:\n  HINT: ClassVar[str] = \"hscaffold spec gui mockups --screen {screen}\"\n  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  (stores self.root and its own logger)\n  def judge(self, items: Sequence[Tuple[Mockup, ScreenState]], interfaces: Sequence[InterfaceConfig]) -> List[FreshnessFinding]\n    For each (mockup, state), in order:\n    - root / mockup.path is not a file: FreshnessFinding(status=FreshnessStatus.FAIL, check=FreshnessCheck.MOCKUP, problem=FreshnessProblem.MISSING, screen=mockup.screen, state=mockup.state, persona=mockup.persona, device=mockup.device, path=mockup.path, message=f\"The mock-up {mockup.path} is missing.\", hint=HINT.format(screen=mockup.screen)).\n    - MockupFile().sources(root / mockup.path) != mockup.sources, a file with no stamp included: the same fields with problem=FreshnessProblem.STALE and message=f\"The mock-up {mockup.path} is stale: one of its sources changed ({', '.join(sources)}).\". Here sources is MockupSources(root).paths(state, mockup.persona, tokens), each made relative posix to root, and tokens is the design_tokens of the interface whose name is mockup.interface (None when no interface has that name).\n    - Otherwise no finding. A skeleton mock-up counts as present.\n    It never writes a file and never starts a browser.\n\nBuilt on these names, which it never redefines:\n- FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding), with the fields status, check, problem, message, screen, state, persona, device, theme, path and hint.\n- FreshnessCheck (MANIFEST, MOCKUP, PAGE, SCREENSHOT), FreshnessProblem (INVALID, MISSING, NOT_CAPTURED, ORPHANED, STALE, UNREADABLE, WRONG_SIZE) and FreshnessStatus (FAIL, NOTE), from hscaffold.model.module.spec.freshness.enums.\n- Mockup (hscaffold.model.module.spec.mockup.mockup): path, screen, state, interface, device, persona, sources, generated_by.\n- ScreenState (hscaffold.model.module.spec.mockup.state.state): screen, owner, state, personas, entities, links, devices, images, page, line, and the property has_images.\n- InterfaceConfig (hscaffold.model.core.config.interface.config): name, kind, devices, themes, design_tokens, screens_owner, engine.\n- MockupFile (hscaffold.module.spec.mockup.file.file): sources(path) -> Optional[str], is_skeleton(path) -> bool, stamp(html, sources, generated_by, skeleton=False) -> str.\n- MockupSources (hscaffold.module.spec.mockup.source.source): MockupSources(root).paths(state, persona, tokens) -> List[Path] and fingerprint(paths) -> str.",
    "done_when": "`uv run pytest tests/module/spec/freshness/mockup -n 2` passes and `uv run pytest tests/convention -n 2` passes. `uv run mypy src/hscaffold/module/spec/freshness/mockup` and `uv run ruff check src/hscaffold/module/spec/freshness/mockup` are clean.",
    "interface": "hscaffold.module.spec.freshness.mockup.mockup (src/hscaffold/module/spec/freshness/mockup/mockup.py):\nclass MockupFreshness:\n  HINT: ClassVar[str] = \"hscaffold spec gui mockups --screen {screen}\"\n  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  (stores self.root and its own logger)\n  def judge(self, items: Sequence[Tuple[Mockup, ScreenState]], interfaces: Sequence[InterfaceConfig]) -> List[FreshnessFinding]\n    For each (mockup, state), in order:\n    - root / mockup.path is not a file: FreshnessFinding(status=FreshnessStatus.FAIL, check=FreshnessCheck.MOCKUP, problem=FreshnessProblem.MISSING, screen=mockup.screen, state=mockup.state, persona=mockup.persona, device=mockup.device, path=mockup.path, message=f\"The mock-up {mockup.path} is missing.\", hint=HINT.format(screen=mockup.screen)).\n    - MockupFile().sources(root / mockup.path) != mockup.sources, a file with no stamp included: the same fields with problem=FreshnessProblem.STALE and message=f\"The mock-up {mockup.path} is stale: one of its sources changed ({', '.join(sources)}).\". Here sources is MockupSources(root).paths(state, mockup.persona, tokens), each made relative posix to root, and tokens is the design_tokens of the interface whose name is mockup.interface (None when no interface has that name).\n    - Otherwise no finding. A skeleton mock-up counts as present.\n    It never writes a file and never starts a browser.\n\nBuilt on these names, which it never redefines:\n- FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding), with the fields status, check, problem, message, screen, state, persona, device, theme, path and hint.\n- FreshnessCheck (MANIFEST, MOCKUP, PAGE, SCREENSHOT), FreshnessProblem (INVALID, MISSING, NOT_CAPTURED, ORPHANED, STALE, UNREADABLE, WRONG_SIZE) and FreshnessStatus (FAIL, NOTE), from hscaffold.model.module.spec.freshness.enums.\n- Mockup (hscaffold.model.module.spec.mockup.mockup): path, screen, state, interface, device, persona, sources, generated_by.\n- ScreenState (hscaffold.model.module.spec.mockup.state.state): screen, owner, state, personas, entities, links, devices, images, page, line, and the property has_images.\n- InterfaceConfig (hscaffold.model.core.config.interface.config): name, kind, devices, themes, design_tokens, screens_owner, engine.\n- MockupFile (hscaffold.module.spec.mockup.file.file): sources(path) -> Optional[str], is_skeleton(path) -> bool, stamp(html, sources, generated_by, skeleton=False) -> str.\n- MockupSources (hscaffold.module.spec.mockup.source.source): MockupSources(root).paths(state, persona, tokens) -> List[Path] and fingerprint(paths) -> str.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "The screenshot freshness judge",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/spec/freshness/screenshot/__init__.py",
      "src/hscaffold/module/spec/freshness/screenshot/screenshot.py"
    ],
    "brief": "Write ScreenshotFreshness exactly as the interface pins it, so that the tests of K03 pass. For each screenshot target, it reports a missing PNG, a stale one (its mock-up is stale, the manifest cannot be used, or its recorded sources differ), an unreadable PNG and a wrong size. It reports a missing or unreadable gui-manifest.json once, naming it. A native desktop screenshot is a NOTE \"not captured\" and never a failure.\n\nSpecifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md (step 5, error flows 5b, 5c and 8a), BR-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md, E-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md, Q13 docs/specs/07-questions/q13-capture-of-native-desktop-applications.md.\n\nRead the PNG size from its IHDR bytes with the standard library only: no browser, no image library. Reuse ScreenshotManifestFile of T3.11 to read the manifest. Rules: AGENT.md \"File shape\", \"Logging\" (WARNING for each stale or unreadable input it recovers from; never log a file's content), \"Docstrings and comments\", \"Typing\", \"Data and enums\" (match/case on the enums) and \"Imports\". It reads only.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.freshness.screenshot.screenshot (src/hscaffold/module/spec/freshness/screenshot/screenshot.py):\nclass ScreenshotFreshness:\n  PNG_SIGNATURE: ClassVar[bytes] = b\"\\x89PNG\\r\\n\\x1a\\n\"\n  NATIVE_MESSAGE: ClassVar[str] = \"not captured: native toolkit, see Q13\"\n  HINT: ClassVar[str] = \"hscaffold spec gui screenshots --screen {screen}\"\n  MANIFEST_HINT: ClassVar[str] = \"hscaffold spec gui screenshots\"\n  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  (stores self.root and its own logger)\n  def is_native(self, interface: InterfaceConfig) -> bool: True when interface.engine is InterfaceEngine.NATIVE, or when interface.engine is None and interface.kind is InterfaceKind.DESKTOP.\n  def size(self, path: Path) -> Optional[Tuple[int, int]]: the (width, height) of a PNG, read big-endian from bytes 16 to 24 (the IHDR chunk). None when the file cannot be read, is shorter than 24 bytes or does not start with PNG_SIGNATURE.\n  def missing(self, mockup: Mockup, interface: InterfaceConfig) -> List[FreshnessFinding]: for a mock-up that is missing, one finding per theme of interface.themes, in order. Each has screen, state, persona and device from the mock-up, the theme, and path None.\n    - When is_native(interface): status NOTE, check SCREENSHOT, problem NOT_CAPTURED, message NATIVE_MESSAGE, no hint.\n    - Otherwise: status FAIL, check SCREENSHOT, problem MISSING, message f\"The screenshot of {mockup.path} in the {theme} theme is missing, as its mock-up is.\", hint HINT.format(screen=mockup.screen).\n  def judge(self, targets: Sequence[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], manifest: Path, stale: Sequence[str]) -> List[FreshnessFinding]\n    - manifest is the absolute path of gui-manifest.json. rel is that path relative posix to root. stale holds the Mockup.path of each stale mock-up.\n    - It reads the manifest once, with ScreenshotManifestFile().read(manifest), when manifest.is_file(). It catches SESpecScreenshotManifestUnreadable and never raises it.\n    - When at least one target's interface is not native and the manifest is missing or unreadable, the first finding is about the manifest. It has status FAIL, check MANIFEST, path rel and hint MANIFEST_HINT. A missing manifest gives problem MISSING with message f\"The manifest {rel} is missing.\". An unreadable one gives problem UNREADABLE with message f\"The manifest {rel} cannot be read.\".\n    - Then each target gets the first rule below that applies. Screen, state, persona, device, theme and path come from the Screenshot, and the FAIL findings have the hint HINT.format(screen=shot.screen):\n      1. The interface is native: NOTE / SCREENSHOT / NOT_CAPTURED, message NATIVE_MESSAGE, no hint.\n      2. root / shot.path is not a file: FAIL / SCREENSHOT / MISSING, message f\"The screenshot {shot.path} is missing.\".\n      3. shot.mockup is in stale: FAIL / SCREENSHOT / STALE, message f\"The screenshot {shot.path} is stale: its mock-up {shot.mockup} is stale.\".\n      4. The manifest is missing or unreadable: FAIL / SCREENSHOT / STALE, message f\"The screenshot {shot.path} is stale: the manifest {rel} cannot be used.\".\n      5. The manifest has no entry for shot.path, or entry.sources != shot.sources: FAIL / SCREENSHOT / STALE, message f\"The screenshot {shot.path} is stale: its mock-up or the capture settings changed.\".\n      6. size(root / shot.path) is None: FAIL / SCREENSHOT / UNREADABLE, message f\"The screenshot {shot.path} is not a PNG file.\".\n      7. The size differs from (entry.width_px, entry.height_px): FAIL / SCREENSHOT / WRONG_SIZE, message f\"The screenshot {shot.path} is {width}x{height} px, not {entry.width_px}x{entry.height_px}.\".\n      8. Otherwise no finding.\n    - It never writes a file and never starts a browser.\n\nBuilt on these names, which it never redefines:\n- FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding).\n- FreshnessCheck, FreshnessProblem and FreshnessStatus (hscaffold.model.module.spec.freshness.enums).\n- Screenshot (hscaffold.model.module.spec.screenshot.screenshot): path, origin, screen, state, persona, interface, device, theme, mockup, sources.\n- Mockup (hscaffold.model.module.spec.mockup.mockup).\n- InterfaceConfig (hscaffold.model.core.config.interface.config).\n- DeviceConfig (hscaffold.model.core.config.interface.device.config).\n- InterfaceEngine and InterfaceKind (hscaffold.model.core.config.interface.enums).\n- ScreenshotManifestFile (hscaffold.module.spec.screenshot.manifest.manifest): NAME = \"gui-manifest.json\", path(folder), read(path), write(path, manifest).\n- ScreenshotManifest (hscaffold.model.module.spec.screenshot.manifest.manifest): version, entries, entry(path) -> Optional[ScreenshotEntry].\n- ScreenshotEntry: path, screen, state, persona, device, theme, sources, width_px, height_px, digest, browser, system.\n- SESpecScreenshotManifestUnreadable (hscaffold.module.spec.screenshot.exception).\n- ScreenshotSources (hscaffold.module.spec.screenshot.source.source): digest(mockup, device, theme, capture).\n- CaptureConfig (hscaffold.model.core.config.interface.capture.config).",
    "done_when": "`uv run pytest tests/module/spec/freshness/screenshot -n 2` passes and `uv run pytest tests/convention -n 2` passes. `uv run mypy src/hscaffold/module/spec/freshness/screenshot` and `uv run ruff check src/hscaffold/module/spec/freshness/screenshot` are clean.",
    "interface": "hscaffold.module.spec.freshness.screenshot.screenshot (src/hscaffold/module/spec/freshness/screenshot/screenshot.py):\nclass ScreenshotFreshness:\n  PNG_SIGNATURE: ClassVar[bytes] = b\"\\x89PNG\\r\\n\\x1a\\n\"\n  NATIVE_MESSAGE: ClassVar[str] = \"not captured: native toolkit, see Q13\"\n  HINT: ClassVar[str] = \"hscaffold spec gui screenshots --screen {screen}\"\n  MANIFEST_HINT: ClassVar[str] = \"hscaffold spec gui screenshots\"\n  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  (stores self.root and its own logger)\n  def is_native(self, interface: InterfaceConfig) -> bool: True when interface.engine is InterfaceEngine.NATIVE, or when interface.engine is None and interface.kind is InterfaceKind.DESKTOP.\n  def size(self, path: Path) -> Optional[Tuple[int, int]]: the (width, height) of a PNG, read big-endian from bytes 16 to 24 (the IHDR chunk). None when the file cannot be read, is shorter than 24 bytes or does not start with PNG_SIGNATURE.\n  def missing(self, mockup: Mockup, interface: InterfaceConfig) -> List[FreshnessFinding]: for a mock-up that is missing, one finding per theme of interface.themes, in order. Each has screen, state, persona and device from the mock-up, the theme, and path None.\n    - When is_native(interface): status NOTE, check SCREENSHOT, problem NOT_CAPTURED, message NATIVE_MESSAGE, no hint.\n    - Otherwise: status FAIL, check SCREENSHOT, problem MISSING, message f\"The screenshot of {mockup.path} in the {theme} theme is missing, as its mock-up is.\", hint HINT.format(screen=mockup.screen).\n  def judge(self, targets: Sequence[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], manifest: Path, stale: Sequence[str]) -> List[FreshnessFinding]\n    - manifest is the absolute path of gui-manifest.json. rel is that path relative posix to root. stale holds the Mockup.path of each stale mock-up.\n    - It reads the manifest once, with ScreenshotManifestFile().read(manifest), when manifest.is_file(). It catches SESpecScreenshotManifestUnreadable and never raises it.\n    - When at least one target's interface is not native and the manifest is missing or unreadable, the first finding is about the manifest. It has status FAIL, check MANIFEST, path rel and hint MANIFEST_HINT. A missing manifest gives problem MISSING with message f\"The manifest {rel} is missing.\". An unreadable one gives problem UNREADABLE with message f\"The manifest {rel} cannot be read.\".\n    - Then each target gets the first rule below that applies. Screen, state, persona, device, theme and path come from the Screenshot, and the FAIL findings have the hint HINT.format(screen=shot.screen):\n      1. The interface is native: NOTE / SCREENSHOT / NOT_CAPTURED, message NATIVE_MESSAGE, no hint.\n      2. root / shot.path is not a file: FAIL / SCREENSHOT / MISSING, message f\"The screenshot {shot.path} is missing.\".\n      3. shot.mockup is in stale: FAIL / SCREENSHOT / STALE, message f\"The screenshot {shot.path} is stale: its mock-up {shot.mockup} is stale.\".\n      4. The manifest is missing or unreadable: FAIL / SCREENSHOT / STALE, message f\"The screenshot {shot.path} is stale: the manifest {rel} cannot be used.\".\n      5. The manifest has no entry for shot.path, or entry.sources != shot.sources: FAIL / SCREENSHOT / STALE, message f\"The screenshot {shot.path} is stale: its mock-up or the capture settings changed.\".\n      6. size(root / shot.path) is None: FAIL / SCREENSHOT / UNREADABLE, message f\"The screenshot {shot.path} is not a PNG file.\".\n      7. The size differs from (entry.width_px, entry.height_px): FAIL / SCREENSHOT / WRONG_SIZE, message f\"The screenshot {shot.path} is {width}x{height} px, not {entry.width_px}x{entry.height_px}.\".\n      8. Otherwise no finding.\n    - It never writes a file and never starts a browser.\n\nBuilt on these names, which it never redefines:\n- FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding).\n- FreshnessCheck, FreshnessProblem and FreshnessStatus (hscaffold.model.module.spec.freshness.enums).\n- Screenshot (hscaffold.model.module.spec.screenshot.screenshot): path, origin, screen, state, persona, interface, device, theme, mockup, sources.\n- Mockup (hscaffold.model.module.spec.mockup.mockup).\n- InterfaceConfig (hscaffold.model.core.config.interface.config).\n- DeviceConfig (hscaffold.model.core.config.interface.device.config).\n- InterfaceEngine and InterfaceKind (hscaffold.model.core.config.interface.enums).\n- ScreenshotManifestFile (hscaffold.module.spec.screenshot.manifest.manifest): NAME = \"gui-manifest.json\", path(folder), read(path), write(path, manifest).\n- ScreenshotManifest (hscaffold.model.module.spec.screenshot.manifest.manifest): version, entries, entry(path) -> Optional[ScreenshotEntry].\n- ScreenshotEntry: path, screen, state, persona, device, theme, sources, width_px, height_px, digest, browser, system.\n- SESpecScreenshotManifestUnreadable (hscaffold.module.spec.screenshot.exception).\n- ScreenshotSources (hscaffold.module.spec.screenshot.source.source): digest(mockup, device, theme, capture).\n- CaptureConfig (hscaffold.model.core.config.interface.capture.config).",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "The orphan finder",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/spec/freshness/orphan/__init__.py",
      "src/hscaffold/module/spec/freshness/orphan/orphan.py"
    ],
    "brief": "Write OrphanFinder exactly as the interface pins it, so that the tests of K04 pass. It lists, as NOTE findings, the mock-up html files and screenshot png files that no declared screen, state, device or theme calls for.\n\nSpecifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md (step 6), S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md (NOTE for orphaned, never changing the exit code), E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md, E-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md, NFR-PLAT-01 docs/specs/05-non-functional/platforms.md (the same output on every system: posix paths, sorted).\n\nRules: AGENT.md \"File shape\", \"Logging\", \"Docstrings and comments\", \"Typing\" and \"Imports\". It reads only.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.freshness.orphan.orphan (src/hscaffold/module/spec/freshness/orphan/orphan.py):\nclass OrphanFinder:\n  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  (stores self.root and its own logger)\n  def find(self, mockups: str, screenshots: str, expected: Sequence[str]) -> List[FreshnessFinding]\n    - mockups and screenshots are the mock-ups folder and the screenshots folder, relative to root, with \"/\" separators. expected holds the relative posix paths of every mock-up and screenshot the declared states call for.\n    - It looks at every \"*.html\" file below root / mockups / <owner> / \"states\" (at any depth) and every \"*.png\" file below root / screenshots (at any depth), leaving out any file whose name starts with \".\".\n    - Each file whose relative posix path is not in expected gives one finding: FreshnessFinding(status=FreshnessStatus.NOTE, check=FreshnessCheck.MOCKUP or FreshnessCheck.SCREENSHOT, problem=FreshnessProblem.ORPHANED, path=<relative posix path>, message=...), with screen, state, device, theme and hint left None.\n    - The message is f\"The mock-up {path} matches no declared screen, state or device.\" for an html file, and f\"The screenshot {path} matches no declared screen, state, device or theme.\" for a png file.\n    - The findings are sorted by path. A missing folder gives none. It never writes a file.\n\nBuilt on these names, which it never redefines: FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding), and FreshnessCheck, FreshnessProblem and FreshnessStatus (hscaffold.model.module.spec.freshness.enums).",
    "done_when": "`uv run pytest tests/module/spec/freshness/orphan -n 2` passes and `uv run pytest tests/convention -n 2` passes. `uv run mypy src/hscaffold/module/spec/freshness/orphan` and `uv run ruff check src/hscaffold/module/spec/freshness/orphan` are clean.",
    "interface": "hscaffold.module.spec.freshness.orphan.orphan (src/hscaffold/module/spec/freshness/orphan/orphan.py):\nclass OrphanFinder:\n  def __init__(self, root: Path, logger: Optional[Logger] = None) -> None  (stores self.root and its own logger)\n  def find(self, mockups: str, screenshots: str, expected: Sequence[str]) -> List[FreshnessFinding]\n    - mockups and screenshots are the mock-ups folder and the screenshots folder, relative to root, with \"/\" separators. expected holds the relative posix paths of every mock-up and screenshot the declared states call for.\n    - It looks at every \"*.html\" file below root / mockups / <owner> / \"states\" (at any depth) and every \"*.png\" file below root / screenshots (at any depth), leaving out any file whose name starts with \".\".\n    - Each file whose relative posix path is not in expected gives one finding: FreshnessFinding(status=FreshnessStatus.NOTE, check=FreshnessCheck.MOCKUP or FreshnessCheck.SCREENSHOT, problem=FreshnessProblem.ORPHANED, path=<relative posix path>, message=...), with screen, state, device, theme and hint left None.\n    - The message is f\"The mock-up {path} matches no declared screen, state or device.\" for an html file, and f\"The screenshot {path} matches no declared screen, state, device or theme.\" for a png file.\n    - The findings are sorted by path. A missing folder gives none. It never writes a file.\n\nBuilt on these names, which it never redefines: FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding), and FreshnessCheck, FreshnessProblem and FreshnessStatus (hscaffold.model.module.spec.freshness.enums).",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "The freshness report, text and JSON",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/spec/freshness/report/__init__.py",
      "src/hscaffold/module/spec/freshness/report/report.py"
    ],
    "brief": "Write FreshnessReport exactly as the interface pins it, so that the tests of K06 pass. It writes the S-F10-01 report. In plain mode it prints only the finding lines, each starting with its word, and nothing when the project is clean. On a terminal it adds the header and the result line. JSON gives the same findings. It also writes the capability-off message.\n\nSpecifications: S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md, UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md (postconditions, alternative flows 1b and 2a), BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md, NFR-PLAT-01 docs/specs/05-non-functional/platforms.md.\n\nWrite only through TerminalConsole.write, as ScreenshotReport (src/hscaffold/module/spec/screenshot/report/report.py) does, and read the plain mode from console.probe.is_plain(). Rules: AGENT.md \"File shape\", \"Data and enums\" (match/case on FreshnessReportFormat), \"Logging\" (INFO for what was reported), \"Docstrings and comments\", \"Typing\" (no Any or object: type the JSON with Dict, List and Union) and \"Imports\".\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.freshness.report.report (src/hscaffold/module/spec/freshness/report/report.py):\nclass FreshnessReport:\n  OFF_MESSAGE: ClassVar[str] = \"No graphical interface declared: nothing to check.\"\n  def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    It stores self.console (TerminalConsole from hscaffold.core.terminal.output.console.console) and its own logger. Plain mode is console.probe.is_plain().\n  def ordered(self, findings: Sequence[FreshnessFinding]) -> List[FreshnessFinding]\n    It sorts by the key (status is not FreshnessStatus.FAIL, screen or \"\", state or \"\", check rank, device or \"\", theme or \"\", path or \"\"). The check ranks are PAGE 0, MANIFEST 1, MOCKUP 2 and SCREENSHOT 3.\n  def line(self, finding: FreshnessFinding) -> str\n    It joins these parts with two spaces (\"  \".join):\n    - finding.status.value.upper()\n    - screen or \"-\"\n    - f\"state {state or '-'}\"\n    - check.value\n    - problem.value\n    - when device is set: f\"{device} {theme}\" if theme is set, else device\n    - message\n    - when hint is set: f\"run: {hint}\"\n  def write_off(self, report_format: FreshnessReportFormat) -> None\n    TEXT writes OFF_MESSAGE. JSON writes json.dumps({\"findings\": [], \"failures\": 0, \"notes\": 0, \"off\": True}, sort_keys=True, indent=2, ensure_ascii=True).\n  def write_findings(self, findings: Sequence[FreshnessFinding], report_format: FreshnessReportFormat, screens: int, states: int) -> None\n    - JSON, in every mode: one console.write of json.dumps({\"findings\": [finding.model_dump(mode=\"json\") for finding in findings], \"failures\": <number of FAIL findings>, \"notes\": <number of NOTE findings>, \"off\": False}, sort_keys=True, indent=2, ensure_ascii=True).\n    - TEXT in plain mode: one console.write(self.line(finding)) per finding, in the order given, and nothing else, so nothing at all when there is no finding.\n    - TEXT on a terminal: first f\"Checking {screens} screens, {states} states\", then the finding lines. Then, when a FAIL finding exists, f\"Result  FAIL: {failures} gaps in {failed} screens. Exit code 1.\", where failed is the number of distinct screens of the FAIL findings. Otherwise f\"ok  {states} states, all complete and fresh\" then \"Result  ok\".\n    - It writes only through console.write. NOTE findings never make it print FAIL.\n\nBuilt on these names, which it never redefines: FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding), and FreshnessCheck, FreshnessProblem, FreshnessReportFormat and FreshnessStatus (hscaffold.model.module.spec.freshness.enums).",
    "done_when": "`uv run pytest tests/module/spec/freshness/report -n 2` passes and `uv run pytest tests/convention -n 2` passes. `uv run mypy src/hscaffold/module/spec/freshness/report` and `uv run ruff check src/hscaffold/module/spec/freshness/report` are clean.",
    "interface": "hscaffold.module.spec.freshness.report.report (src/hscaffold/module/spec/freshness/report/report.py):\nclass FreshnessReport:\n  OFF_MESSAGE: ClassVar[str] = \"No graphical interface declared: nothing to check.\"\n  def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    It stores self.console (TerminalConsole from hscaffold.core.terminal.output.console.console) and its own logger. Plain mode is console.probe.is_plain().\n  def ordered(self, findings: Sequence[FreshnessFinding]) -> List[FreshnessFinding]\n    It sorts by the key (status is not FreshnessStatus.FAIL, screen or \"\", state or \"\", check rank, device or \"\", theme or \"\", path or \"\"). The check ranks are PAGE 0, MANIFEST 1, MOCKUP 2 and SCREENSHOT 3.\n  def line(self, finding: FreshnessFinding) -> str\n    It joins these parts with two spaces (\"  \".join):\n    - finding.status.value.upper()\n    - screen or \"-\"\n    - f\"state {state or '-'}\"\n    - check.value\n    - problem.value\n    - when device is set: f\"{device} {theme}\" if theme is set, else device\n    - message\n    - when hint is set: f\"run: {hint}\"\n  def write_off(self, report_format: FreshnessReportFormat) -> None\n    TEXT writes OFF_MESSAGE. JSON writes json.dumps({\"findings\": [], \"failures\": 0, \"notes\": 0, \"off\": True}, sort_keys=True, indent=2, ensure_ascii=True).\n  def write_findings(self, findings: Sequence[FreshnessFinding], report_format: FreshnessReportFormat, screens: int, states: int) -> None\n    - JSON, in every mode: one console.write of json.dumps({\"findings\": [finding.model_dump(mode=\"json\") for finding in findings], \"failures\": <number of FAIL findings>, \"notes\": <number of NOTE findings>, \"off\": False}, sort_keys=True, indent=2, ensure_ascii=True).\n    - TEXT in plain mode: one console.write(self.line(finding)) per finding, in the order given, and nothing else, so nothing at all when there is no finding.\n    - TEXT on a terminal: first f\"Checking {screens} screens, {states} states\", then the finding lines. Then, when a FAIL finding exists, f\"Result  FAIL: {failures} gaps in {failed} screens. Exit code 1.\", where failed is the number of distinct screens of the FAIL findings. Otherwise f\"ok  {states} states, all complete and fresh\" then \"Result  ok\".\n    - It writes only through console.write. NOTE findings never make it print FAIL.\n\nBuilt on these names, which it never redefines: FreshnessFinding (hscaffold.model.module.spec.freshness.finding.finding), and FreshnessCheck, FreshnessProblem, FreshnessReportFormat and FreshnessStatus (hscaffold.model.module.spec.freshness.enums).",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "The freshness check flow SpecFreshness",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K10",
      "K11",
      "K12",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/spec/freshness/__init__.py",
      "src/hscaffold/module/spec/freshness/freshness.py"
    ],
    "brief": "Write SpecFreshness, the flow of `hscaffold spec gui check`, exactly as the interface pins it, so that the tests of K07 pass. It is UC-F10-05 end to end, in the order of the interface:\n1. It refuses wrong options.\n2. It reads harness.yaml, and reports the capability off when no gui is declared.\n3. It lists the states of every screen page.\n4. It takes the mock-up and screenshot targets from SpecMockups.targets and SpecScreenshots.screenshot_targets of T3.10 and T3.11, never computing their paths or fingerprints a second time.\n5. It narrows them to the scope.\n6. It gathers the findings of the judges and the orphan finder.\n7. It writes the report and returns the exit code.\nIt writes no file and starts no browser.\n\nSpecifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md, BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md, BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md, BR-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md, E-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md, E-F10-03 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-03-mock-up.md, E-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md, FL-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-01-from-specifications-to-screenshots.md, S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md, NFR-PLAT-01 docs/specs/05-non-functional/platforms.md, repository layout docs/specs/03-technical/repository-layout.md.\n\nThe package __init__.py of src/hscaffold/module/spec/freshness/ is yours. Rules: AGENT.md \"File shape\" (the flow only orchestrates; every rule lives in the classes it calls), \"Lifecycle and factories\" (asyncio.run for the one coroutine), \"Logging\" (INFO for the number of findings; log at ERROR before raising SESpecFolderMissing), \"Messages\", \"Docstrings and comments\" (Raises: lists every exception), \"Typing\" and \"Imports\".\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.freshness.freshness (src/hscaffold/module/spec/freshness/freshness.py; the package hscaffold.module.spec.freshness has an __init__.py):\nclass SpecFreshness(SpecFlow)  (SpecFlow from hscaffold.module.spec.flow)\n  COMMAND: ClassVar[str] = \"hscaffold spec gui check\"\n  def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, screen: Optional[str] = None, changed: bool = False, base: Optional[str] = None, report_format: FreshnessReportFormat = FreshnessReportFormat.TEXT, git: Optional[GitProcess] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    It calls super().__init__(roots, folder, console) and stores the options and its own logger. ScopeRoots comes from hscaffold.model.module.lifecycle.root.roots, GitProcess from hscaffold.core.git.process.process and TerminalConsole from hscaffold.core.terminal.output.console.console.\n  def check(self) -> ExitCode\n    1. scope = FreshnessScope(self.root, screen, changed, base, git), then scope.validate().\n    2. config = self._spec_config(). When config.gui is None or not config.gui.is_declared: FreshnessReport(self.console).write_off(report_format), then return ExitCode.SUCCESS, having written no file.\n    3. self.folder = self._normalised_folder(self.folder). Raise SESpecFolderMissing (hscaffold.module.spec.exception) when root / folder is not a folder.\n    4. states, problems = ScreenStateReader(self.root, self.folder).states(config.gui.states).\n    5. items, found = SpecMockups(self.roots, engine_version, self.folder).targets(config, states), then problems += found.\n    6. shots = SpecScreenshots(self.roots, engine_version, self.folder).screenshot_targets(config, states)[0]. The problems it returns are left out, because the mock-up checks report them.\n    7. changed_files = asyncio.run(scope.changed_files()), then pages = scope.pages(states, items, [shot for shot, _, _ in shots], config.gui.interfaces, problems, changed_files). When pages is not None, keep only the states, items, shots and problems of those pages.\n    8. The findings are these:\n       - each problem \"<page>:<line>: <reason>\" gives a FreshnessFinding(status=FAIL, check=PAGE, problem=INVALID, message=<the problem text>, path=<page>);\n       - MockupFreshness(self.root).judge(items, config.gui.interfaces);\n       - ScreenshotFreshness(self.root).missing(mockup, interface) for each mock-up that judge found MISSING;\n       - ScreenshotFreshness(self.root).judge(shots, self.root / <screenshots folder> / ScreenshotManifestFile.NAME, <the paths of the mock-ups found STALE>), where the screenshots folder is SpecScreenshots(...).screenshots_folder(config);\n       - only when scope.is_partial() is False: OrphanFinder(self.root).find(<mockups folder>, <screenshots folder>, <the Mockup.path of every item and the Screenshot.path of every shot>), where the mockups folder is SpecMockups(...).mockups_folder(config).\n    9. report = FreshnessReport(self.console), then report.write_findings(report.ordered(findings), report_format, screens=<the number of distinct pages of the states kept>, states=<the number of states kept>).\n    10. Return ExitCode.FAILURE when a finding has status FAIL, else ExitCode.SUCCESS. NOTE findings never change it.\n    It raises SELifecycleConfigRefused (a missing, unreadable or invalid harness.yaml, an invalid gui key included), SESpecModuleOff, SESpecFolderInvalid, SESpecFolderMissing, SESpecPageUnreadable, SESpecBaseUnreadable and SESpecFreshnessOptionsInvalid.\n    It writes no file, starts no browser and makes no network call. Git is used only for --changed.\n\nThe classes of this ticket it calls:\n- FreshnessScope(root, screen, changed, base, git), from hscaffold.module.spec.freshness.scope.scope, with validate(), is_partial(), pages(...) and async changed_files().\n- MockupFreshness(root).judge(items, interfaces), from hscaffold.module.spec.freshness.mockup.mockup.\n- ScreenshotFreshness(root), from hscaffold.module.spec.freshness.screenshot.screenshot, with missing(mockup, interface) and judge(targets, manifest, stale).\n- OrphanFinder(root).find(mockups, screenshots, expected), from hscaffold.module.spec.freshness.orphan.orphan.\n- FreshnessReport(console), from hscaffold.module.spec.freshness.report.report, with ordered, line, write_off and write_findings.\n- FreshnessFinding, from hscaffold.model.module.spec.freshness.finding.finding.\n- FreshnessCheck, FreshnessProblem, FreshnessReportFormat and FreshnessStatus, from hscaffold.model.module.spec.freshness.enums.\n- SESpecFreshnessOptionsInvalid, from hscaffold.module.spec.freshness.exception.\n\nThe prerequisites it calls, never redefined:\n- ScreenStateReader(root, folder).states(names), from hscaffold.module.spec.mockup.state.state.\n- SpecMockups(roots, engine_version, folder), from hscaffold.module.spec.mockup.mockup, with targets(config, states) -> Tuple[List[Tuple[Mockup, ScreenState]], List[str]] and mockups_folder(config) -> str.\n- SpecScreenshots(roots, engine_version, folder), from hscaffold.module.spec.screenshot.screenshot, with screenshot_targets(config, states) -> Tuple[List[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], List[str]] and screenshots_folder(config) -> str.\n- ScreenshotManifestFile.NAME = \"gui-manifest.json\".\n- GuiConfig.is_declared, states and interfaces.\n- ExitCode, from hscaffold.core.exception.enums.",
    "done_when": "`uv run pytest tests/module/spec/freshness -n 2` passes and `uv run pytest tests/convention -n 2` passes. `uv run mypy src/hscaffold/module/spec/freshness` and `uv run ruff check src/hscaffold/module/spec/freshness` are clean.",
    "interface": "hscaffold.module.spec.freshness.freshness (src/hscaffold/module/spec/freshness/freshness.py; the package hscaffold.module.spec.freshness has an __init__.py):\nclass SpecFreshness(SpecFlow)  (SpecFlow from hscaffold.module.spec.flow)\n  COMMAND: ClassVar[str] = \"hscaffold spec gui check\"\n  def __init__(self, roots: ScopeRoots, engine_version: str, folder: Optional[str] = None, screen: Optional[str] = None, changed: bool = False, base: Optional[str] = None, report_format: FreshnessReportFormat = FreshnessReportFormat.TEXT, git: Optional[GitProcess] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    It calls super().__init__(roots, folder, console) and stores the options and its own logger. ScopeRoots comes from hscaffold.model.module.lifecycle.root.roots, GitProcess from hscaffold.core.git.process.process and TerminalConsole from hscaffold.core.terminal.output.console.console.\n  def check(self) -> ExitCode\n    1. scope = FreshnessScope(self.root, screen, changed, base, git), then scope.validate().\n    2. config = self._spec_config(). When config.gui is None or not config.gui.is_declared: FreshnessReport(self.console).write_off(report_format), then return ExitCode.SUCCESS, having written no file.\n    3. self.folder = self._normalised_folder(self.folder). Raise SESpecFolderMissing (hscaffold.module.spec.exception) when root / folder is not a folder.\n    4. states, problems = ScreenStateReader(self.root, self.folder).states(config.gui.states).\n    5. items, found = SpecMockups(self.roots, engine_version, self.folder).targets(config, states), then problems += found.\n    6. shots = SpecScreenshots(self.roots, engine_version, self.folder).screenshot_targets(config, states)[0]. The problems it returns are left out, because the mock-up checks report them.\n    7. changed_files = asyncio.run(scope.changed_files()), then pages = scope.pages(states, items, [shot for shot, _, _ in shots], config.gui.interfaces, problems, changed_files). When pages is not None, keep only the states, items, shots and problems of those pages.\n    8. The findings are these:\n       - each problem \"<page>:<line>: <reason>\" gives a FreshnessFinding(status=FAIL, check=PAGE, problem=INVALID, message=<the problem text>, path=<page>);\n       - MockupFreshness(self.root).judge(items, config.gui.interfaces);\n       - ScreenshotFreshness(self.root).missing(mockup, interface) for each mock-up that judge found MISSING;\n       - ScreenshotFreshness(self.root).judge(shots, self.root / <screenshots folder> / ScreenshotManifestFile.NAME, <the paths of the mock-ups found STALE>), where the screenshots folder is SpecScreenshots(...).screenshots_folder(config);\n       - only when scope.is_partial() is False: OrphanFinder(self.root).find(<mockups folder>, <screenshots folder>, <the Mockup.path of every item and the Screenshot.path of every shot>), where the mockups folder is SpecMockups(...).mockups_folder(config).\n    9. report = FreshnessReport(self.console), then report.write_findings(report.ordered(findings), report_format, screens=<the number of distinct pages of the states kept>, states=<the number of states kept>).\n    10. Return ExitCode.FAILURE when a finding has status FAIL, else ExitCode.SUCCESS. NOTE findings never change it.\n    It raises SELifecycleConfigRefused (a missing, unreadable or invalid harness.yaml, an invalid gui key included), SESpecModuleOff, SESpecFolderInvalid, SESpecFolderMissing, SESpecPageUnreadable, SESpecBaseUnreadable and SESpecFreshnessOptionsInvalid.\n    It writes no file, starts no browser and makes no network call. Git is used only for --changed.\n\nThe classes of this ticket it calls:\n- FreshnessScope(root, screen, changed, base, git), from hscaffold.module.spec.freshness.scope.scope, with validate(), is_partial(), pages(...) and async changed_files().\n- MockupFreshness(root).judge(items, interfaces), from hscaffold.module.spec.freshness.mockup.mockup.\n- ScreenshotFreshness(root), from hscaffold.module.spec.freshness.screenshot.screenshot, with missing(mockup, interface) and judge(targets, manifest, stale).\n- OrphanFinder(root).find(mockups, screenshots, expected), from hscaffold.module.spec.freshness.orphan.orphan.\n- FreshnessReport(console), from hscaffold.module.spec.freshness.report.report, with ordered, line, write_off and write_findings.\n- FreshnessFinding, from hscaffold.model.module.spec.freshness.finding.finding.\n- FreshnessCheck, FreshnessProblem, FreshnessReportFormat and FreshnessStatus, from hscaffold.model.module.spec.freshness.enums.\n- SESpecFreshnessOptionsInvalid, from hscaffold.module.spec.freshness.exception.\n\nThe prerequisites it calls, never redefined:\n- ScreenStateReader(root, folder).states(names), from hscaffold.module.spec.mockup.state.state.\n- SpecMockups(roots, engine_version, folder), from hscaffold.module.spec.mockup.mockup, with targets(config, states) -> Tuple[List[Tuple[Mockup, ScreenState]], List[str]] and mockups_folder(config) -> str.\n- SpecScreenshots(roots, engine_version, folder), from hscaffold.module.spec.screenshot.screenshot, with screenshot_targets(config, states) -> Tuple[List[Tuple[Screenshot, InterfaceConfig, DeviceConfig]], List[str]] and screenshots_folder(config) -> str.\n- ScreenshotManifestFile.NAME = \"gui-manifest.json\".\n- GuiConfig.is_declared, states and interfaces.\n- ExitCode, from hscaffold.core.exception.enums.",
    "wave": 4
  },
  {
    "id": "K16",
    "title": "The hscaffold spec gui check command and its registration",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K15"
    ],
    "files": [
      "src/hscaffold/command/spec/gui/check.py",
      "src/hscaffold/command/spec/mockups.py"
    ],
    "brief": "Write the command class of `hscaffold spec gui check` exactly as the interface pins it, so that the tests of K08 pass. Register it in the gui group of SpecMockupsCommand.register in src/hscaffold/command/spec/mockups.py, beside SpecScreenshotsCommand, and update that method's docstring.\n\nThe file goes in src/hscaffold/command/spec/gui/check.py, not the command/spec/mockup_check.py that TICKET.md names. command/spec/ already holds five Python files (retro, impact, change, mockups, spec), and T3.11 put `spec gui screenshots` in command/spec/gui/.\n\nSpecifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md (Trigger, Commands and configuration), S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md (options and exit codes), repository layout docs/specs/03-technical/repository-layout.md (a command holds no logic and calls a module; Typer only in command/).\n\nModel it on SpecScreenshotsCommand (src/hscaffold/command/spec/gui/screenshots.py). Rules: the Harness-Scaffold section of AGENT.md (no branch, loop, try, with or comprehension in a command class; nothing reads sys.argv), \"Docstrings and comments\" (the usage and exit codes under Notes:), \"Logging\" and \"Imports\".\n\nInterface (the tests and the code meet on it): hscaffold.command.spec.gui.check (src/hscaffold/command/spec/gui/check.py):\nclass SpecGuiCheckCommand(LifecycleCommand)  (LifecycleCommand from hscaffold.command.lifecycle.lifecycle)\n  NAME: ClassVar[str] = \"check\". HELP, SCREEN_HELP, CHANGED_HELP, BASE_HELP, FORMAT_HELP and FOLDER_HELP are ClassVar[str] help texts.\n  def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n    It calls super().__init__(), then stores its own logger and self.version = version or PackageVersion(). PackageVersion comes from hscaffold.core.terminal.version.version.\n  def callback(self) -> Callable[..., None]: returns self.check.\n  def register(self, app: typer.Typer) -> None: app.command(name=self.NAME, help=self.HELP)(self.check).\n  def check(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option(\"--screen\", help=SpecGuiCheckCommand.SCREEN_HELP)] = None, changed: Annotated[bool, typer.Option(\"--changed\", help=SpecGuiCheckCommand.CHANGED_HELP)] = False, base: Annotated[Optional[str], typer.Option(\"--base\", help=SpecGuiCheckCommand.BASE_HELP)] = None, report_format: Annotated[FreshnessReportFormat, typer.Option(\"--format\", help=SpecGuiCheckCommand.FORMAT_HELP)] = FreshnessReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecGuiCheckCommand.FOLDER_HELP)] = None) -> None\n    Its body is code = SpecFreshness(self._roots(), self.version.read(), folder, screen, changed, base, report_format).check(), then self._leave(ctx, code). It holds no branch, loop, try, with or comprehension.\n  The method names follow the existing commands (SpecScreenshotsCommand in hscaffold.command.spec.gui.screenshots).\n\nhscaffold.command.spec.mockups.SpecMockupsCommand.register(app) adds SpecGuiCheckCommand(version=self.version).register(group) to the gui group, beside SpecScreenshotsCommand.\n\nCommand line: hscaffold spec gui check [--screen <ID>] [--changed --base <ref>] [--format text|json] [--folder <path>].\nExit codes: 0 when clean or the capability is off; 1 with a FAIL finding; 2 when the check cannot run (SELifecycleConfigRefused, SESpecFolderMissing, SESpecFolderInvalid, SESpecBaseUnreadable, SESpecFreshnessOptionsInvalid).\nSpecFreshness comes from hscaffold.module.spec.freshness.freshness, and FreshnessReportFormat (JSON = \"json\", TEXT = \"text\") from hscaffold.model.module.spec.freshness.enums.",
    "done_when": "`uv run pytest tests/command/spec -n 2` passes and `uv run pytest tests/convention -n 2` passes. `uv run mypy src/hscaffold/command/spec` and `uv run ruff check src/hscaffold/command/spec` are clean. `uv run hscaffold spec gui check --help` lists --screen, --changed, --base, --format and --folder.",
    "interface": "hscaffold.command.spec.gui.check (src/hscaffold/command/spec/gui/check.py):\nclass SpecGuiCheckCommand(LifecycleCommand)  (LifecycleCommand from hscaffold.command.lifecycle.lifecycle)\n  NAME: ClassVar[str] = \"check\". HELP, SCREEN_HELP, CHANGED_HELP, BASE_HELP, FORMAT_HELP and FOLDER_HELP are ClassVar[str] help texts.\n  def __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None\n    It calls super().__init__(), then stores its own logger and self.version = version or PackageVersion(). PackageVersion comes from hscaffold.core.terminal.version.version.\n  def callback(self) -> Callable[..., None]: returns self.check.\n  def register(self, app: typer.Typer) -> None: app.command(name=self.NAME, help=self.HELP)(self.check).\n  def check(self, ctx: typer.Context, screen: Annotated[Optional[str], typer.Option(\"--screen\", help=SpecGuiCheckCommand.SCREEN_HELP)] = None, changed: Annotated[bool, typer.Option(\"--changed\", help=SpecGuiCheckCommand.CHANGED_HELP)] = False, base: Annotated[Optional[str], typer.Option(\"--base\", help=SpecGuiCheckCommand.BASE_HELP)] = None, report_format: Annotated[FreshnessReportFormat, typer.Option(\"--format\", help=SpecGuiCheckCommand.FORMAT_HELP)] = FreshnessReportFormat.TEXT, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecGuiCheckCommand.FOLDER_HELP)] = None) -> None\n    Its body is code = SpecFreshness(self._roots(), self.version.read(), folder, screen, changed, base, report_format).check(), then self._leave(ctx, code). It holds no branch, loop, try, with or comprehension.\n  The method names follow the existing commands (SpecScreenshotsCommand in hscaffold.command.spec.gui.screenshots).\n\nhscaffold.command.spec.mockups.SpecMockupsCommand.register(app) adds SpecGuiCheckCommand(version=self.version).register(group) to the gui group, beside SpecScreenshotsCommand.\n\nCommand line: hscaffold spec gui check [--screen <ID>] [--changed --base <ref>] [--format text|json] [--folder <path>].\nExit codes: 0 when clean or the capability is off; 1 with a FAIL finding; 2 when the check cannot run (SELifecycleConfigRefused, SESpecFolderMissing, SESpecFolderInvalid, SESpecBaseUnreadable, SESpecFreshnessOptionsInvalid).\nSpecFreshness comes from hscaffold.module.spec.freshness.freshness, and FreshnessReportFormat (JSON = \"json\", TEXT = \"text\") from hscaffold.model.module.spec.freshness.enums.",
    "wave": 5
  },
  {
    "id": "K17",
    "title": "READMEs of the specifications module, its models and the commands",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/spec/README.md",
      "src/hscaffold/model/module/spec/README.md",
      "src/hscaffold/command/README.md"
    ],
    "brief": "Update the three READMEs of the folders whose code this ticket changes, in the shape the readme skill (.claude/skills/readme/) gives (TKT-29: docs/harness/rules/tkt-29.md). Draw no graph and touch no .graphify/ folder.\n\n- src/hscaffold/module/spec/README.md: add the freshness feature (src/hscaffold/module/spec/freshness/). Say in prose how the check works: the declared states, the mock-up and screenshot targets taken from SpecMockups and SpecScreenshots, the fingerprints compared with no browser and no network, the manifest, the native NOTE, the orphans, the scope of --screen and --changed --base, the report and the exit codes 0, 1 and 2. Extend its Mermaid diagram with the freshness classes.\n- src/hscaffold/model/module/spec/README.md: add FreshnessFinding and the enums FreshnessCheck, FreshnessProblem, FreshnessReportFormat and FreshnessStatus.\n- src/hscaffold/command/README.md: add `hscaffold spec gui check [--screen <ID>] [--changed --base <ref>] [--format text|json] [--folder <path>]`, its exit codes and one example, beside `spec gui mockups` and `spec gui screenshots`.\n\nState nothing the specifications do not state. Specifications: UC-F10-05 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md, BR-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md, BR-F10-02 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-02-every-state-of-every-screen-has-its-mock-up.md, BR-F10-04 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-04-a-screenshot-is-redrawn-when-a-specification-it-comes-from-changes.md, S-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md, FL-F10-01 docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-01-from-specifications-to-screenshots.md, repository layout docs/specs/03-technical/repository-layout.md. Write in British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` each print nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
