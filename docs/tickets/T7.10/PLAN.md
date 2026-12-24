# 🎫 T7.10: Screen specifications drawn from the code and the screenshots

**Plan:** 🟢 Approved

**Push:** 🟢 Approved


<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F10-08 Draw the screen specifications from the code and the screenshots](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md)
- [📏 BR-F10-05 Reverse-engineered screens stay "(Proposed)" until confirmed](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md)
- [📌 REQ-T06-02 Agents started through the AI coding tool adapter](../../specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)
- [🔀 FL-F10-02 From an existing application to screen specifications](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md)
- [🗃️ E-F4-03 Coverage row](../../specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md)
- [🖥️ S-F10-01 Mock-up and screenshot report](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md)
- [📝 UC-F10-02 Specify a screen and its states](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md)
- [📏 BR-F10-01 Only a project with a graphical interface has mock-ups and screenshots](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)
- [📏 BR-F10-06 Screenshots never show real personal data](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md)
- [📏 BR-F4-03 A page keeps its template's sections, in order, none blank](../../specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md)
- [📏 BR-F4-04 Nothing is invented](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)
- [🗃️ E-F10-02 Screen state](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md)
- [🗃️ E-F10-04 Screenshot](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md)
- [📜 D28 Mock-ups and screenshots of graphical interfaces, and their reverse engineering](../../specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md)
- [🔌 I-T06-01 Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- [Configuration](../../technical/configuration.md#gui)
- [Configuration](../../technical/configuration.md#specs)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md)
- [🔐 Security](../../specs/05-non-functional/security.md#statement)
- [Platforms](../../specs/05-non-functional/platforms.md#statement)
- [🔀 FL-F10-01](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-01-from-specifications-to-screenshots.md)
<!-- /ticket:specs -->

## 📑 Summary

Plan for T7.10, which draws the screen specifications from the code and the screenshots. The work is a new drawing package in src/hscaffold/module/adoption/screen/spec/ (source, brief, record file, page, check, agent, drawing, report). It is backed by Pydantic models in src/hscaffold/model/module/adoption/screen/draft/, one new method on SpecCoverageFile (cover) to fill covered-by, a brief template in src/hscaffold/conf/templates/adoption/screen/brief.md, and an adopt step AdoptDrawStep under a new AdoptStage.DRAW. Wave 1 has eight test-writer tasks (K01-K08), each pinned to the same interface as its implementer. The implementers K09-K17 follow. Two doc-writer tasks come last and update the READMEs of module/adoption, model/module/adoption, module/spec and conf. No task touches a file held by T5.26 or T6.03, a .graphify folder or importers.yaml. Note: the relayed user message ("Plan the first batch.") was addressed to the coordinator. This plan covers only T7.10, as the brief asks, and changes nothing for the rest of the batch.

## 🧐 Assumptions

- The roadmap says the agent "has no write tool outside the specifications folder (Proposed)", while UC-F10-08 starts a read-only agent: the ticket takes the stricter one, a read-only agent whose answer the engine checks and writes.
- The drawing runs as a step of the `adopt` flow. `hscaffold spec gui draw` and its `--screen` and `--format` options are Proposed names in UC-F10-08 and the roadmap row names no `command/` folder, so the ticket adds no command.
- A page already drawn from unchanged sources is not drawn again, so that a second run changes no file; a new draft, when the sources changed, is written as a proposal beside the page (Proposed in UC-F10-08), and no confirmed statement is overwritten.
- The list of rejected statements (UC-F10-08, 8a, Proposed) is not built.
- A refused page is retried once by the agent (Proposed, UC-F10-08, 5a).
- T7.08 already writes screen coverage rows: this ticket fills `covered-by` on the screen's row and adds a row only when none exists.
- The pages go under the capability named by `gui.interfaces[].screens-owner` (Proposed); the specifications do not say where they go when it names none, so no page is written for such an interface and the run reports it.
- The pages cite the screenshots where T7.09 wrote them, under the `application` owner folder, and no screenshot is moved.
- [Q11](../../specs/07-questions/q11-cost-limits-of-agent-runs.md) is answered: the per-run and per-ticket cost limit is off by default (Proposed), and the roadmap row asks this ticket for none, so it adds none.
- A person confirms a statement by removing its mark in the page; the ticket builds no confirmation action.
- The relayed user message 'Plan the first batch.' was addressed to the coordinator. This plan covers only T7.10, as its brief asks, and changes nothing for the other tickets of the batch (TKT-19).
- The adopt step registry finds a stage's step only at hscaffold.module.adoption.<stage>.step.step. The drawing therefore gets a new stage, AdoptStage.DRAW = 'draw', after CAPTURE and before IMPORTER. Its thin step sits in src/hscaffold/module/adoption/draw/step/step.py, and the drawing code itself sits in src/hscaffold/module/adoption/screen/spec/ as TICKET.md says.
- The drawing fills Covered by through a new method SpecCoverageFile.cover in src/hscaffold/module/spec/coverage/file/file.py. That file is held by no open ticket, and AGENT.md gives every operation on the coverage file to that one class.
- Re-runs are decided by a record file, screen-drawing.json, beside screen-inventory.json in the retro-specs folder. It holds the page and a sha256 digest of the route file, the screenshots and the template for each screen. Same digest: no file is touched. Changed digest: the new draft is written as '<page stem>.proposal.md' beside the page, and the page and its confirmed statements are left unchanged. The specifications name no such record.
- A statement is any non-blank body line outside code fences that is no heading, no table header or separator row and no HTML comment. Its source is written as Source: `<path>#L<line>` or Source: `<screenshot path>`, with root-relative forward-slash paths in code spans rather than Markdown links, so that the P3 link check sees no new link.
- The route's source files given to the agent are the file of the screen's inventory row (FoundScreen.file). No new language pack operation is added. The brief names files and screenshots and never copies their contents, which is how NFR-SEC-02 and NFR-SEC-08 are met here.
- A screenshot belongs to a screen when its manifest entry has the screen's route. The allowed states of a page are the screen's inventory states plus the states of its screenshots (UC-F10-08 4a).
- The read-only agent runs as AgentKind.TICKET_WRITER (mid tier), with its tools cut to AgentRunRequestBuilder.READ_ONLY_TOOLS, as MockupGeneration does for its read-only agent. Its answer is one JSON object whose 'page' key holds the sections' Markdown, and the engine writes the page.
- A write outside the specifications folder is detected by comparing the size and mtime of every project file (but .git) before and after the agent run. Any change fails the run with SEDrawingWriteRefusedError. Pages are written only after every screen is drawn, so such a failure leaves every folder unchanged.
- The status line of a drawn page uses the icon of the proposed status (🔄) followed by 'drawn from the code'. A new page is created by SpecPageCreation with the title '<interface> screen <route>', so that the root route still gives an ASCII slug.
- A page refused after its one retry, or whose agent failed, is reported with its named statements and makes the step exit 1 (FAILURE), after the accepted pages are written. No inventory or no screenshots exits 2 (ExitCode.USAGE).
- The skeleton page written without an AI coding tool fills each template section with statements drawn from the inventory only (route, file, states), each marked '(Proposed)' and sourced to the route file and line, or to a state's screenshot, so that it passes the P3 specification check.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K20](#k20) | 8 of 9 |
| 2 | [K09](#k09), [K10](#k10) | 2 of 2 |
| 3 | [K11](#k11), [K12](#k12) | 2 of 2 |
| 4 | [K13](#k13), [K15](#k15), [K19](#k19) | 3 of 3 |
| 5 | [K14](#k14) | 1 of 1 |
| 6 | [K16](#k16) | 1 of 1 |
| 7 | [K17](#k17) | 1 of 1 |
| 8 | [K18](#k18) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the draft models: causes, outcomes, findings, results, record and entries | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of SpecCoverageFile.cover, which fills the covered-by cell of a row | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of the drawing inputs: errors, source, brief and record file | 🧪 test-writer | none | [K11](#k11), [K12](#k12) |
| 1 | [K04](#k04) Tests of DrawnPage: statements, waiting marks, skeleton body and page assembly | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K05](#k05) Tests of DraftCheck: sections, marks, sources and states checked by the engine | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K06](#k06) Tests of DrawingAgent: a read-only agent through the AI coding tool adapter | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K07](#k07) Acceptance tests of ScreenDrawing and DrawingReport on the sample application | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K08](#k08) Tests of the draw stage and its adopt step | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K20](#k20) Keep every process line the cleanup tests' watcher sees | 🧪 test-writer | none | none |
| 2 | [K09](#k09) Draft models: causes, outcomes, findings, results, record and entries | 🐍 implementer | [K01](#k01) | [K11](#k11), [K12](#k12), [K14](#k14), [K16](#k16), [K18](#k18) |
| 2 | [K10](#k10) SpecCoverageFile.cover fills the covered-by cell of a screen row | 🐍 implementer | [K02](#k02) | [K19](#k19), [K16](#k16) |
| 3 | [K11](#k11) Drawing errors, DrawingSource and DraftRecordFile | 🐍 implementer | [K03](#k03), [K09](#k09) | [K13](#k13), [K15](#k15), [K16](#k16) |
| 3 | [K12](#k12) DrawingBrief and the brief template of the drawing agent | 🐍 implementer | [K03](#k03), [K09](#k09) | [K15](#k15), [K19](#k19), [K16](#k16) |
| 4 | [K13](#k13) DrawnPage: statements, waiting marks, skeleton body and page assembly | 🐍 implementer | [K04](#k04), [K11](#k11) | [K14](#k14), [K16](#k16) |
| 4 | [K15](#k15) DrawingAgent: one read-only agent run per screen, with writes refused | 🐍 implementer | [K06](#k06), [K11](#k11), [K12](#k12) | [K16](#k16) |
| 4 | [K19](#k19) READMEs of the specification module and of conf for covered-by and the brief template | 📝 doc-writer | [K10](#k10), [K12](#k12) | none |
| 5 | [K14](#k14) DraftCheck: the engine checks sections, marks, sources and states | 🐍 implementer | [K05](#k05), [K09](#k09), [K13](#k13) | [K16](#k16) |
| 6 | [K16](#k16) ScreenDrawing and DrawingReport: one page per screen, coverage and counts | 🐍 implementer | [K07](#k07), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | [K17](#k17), [K18](#k18) |
| 7 | [K17](#k17) The draw stage of adopt and its step AdoptDrawStep | 🐍 implementer | [K08](#k08), [K16](#k16) | [K18](#k18) |
| 8 | [K18](#k18) READMEs of the adoption module and its models | 📝 doc-writer | [K09](#k09), [K16](#k16), [K17](#k17) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the draft models: causes, outcomes, findings, results, record and entries"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of SpecCoverageFile.cover, which fills the covered-by cell of a row"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the drawing inputs: errors, source, brief and record file"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of DrawnPage: statements, waiting marks, skeleton body and page assembly"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of DraftCheck: sections, marks, sources and states checked by the engine"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of DrawingAgent: a read-only agent through the AI coding tool adapter"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Acceptance tests of ScreenDrawing and DrawingReport on the sample application"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the draw stage and its adopt step"]:::test_writer
    K20["K20 · 🧪 test-writer<br/>Keep every process line the cleanup tests' watcher sees"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Draft models: causes, outcomes, findings, results, record and entries"]:::implementer
    K10["K10 · 🐍 implementer<br/>SpecCoverageFile.cover fills the covered-by cell of a screen row"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Drawing errors, DrawingSource and DraftRecordFile"]:::implementer
    K12["K12 · 🐍 implementer<br/>DrawingBrief and the brief template of the drawing agent"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K13["K13 · 🐍 implementer<br/>DrawnPage: statements, waiting marks, skeleton body and page assembly"]:::implementer
    K15["K15 · 🐍 implementer<br/>DrawingAgent: one read-only agent run per screen, with writes refused"]:::implementer
    K19["K19 · 📝 doc-writer<br/>READMEs of the specification module and of conf for covered-by and the brief template"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K14["K14 · 🐍 implementer<br/>DraftCheck: the engine checks sections, marks, sources and states"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K16["K16 · 🐍 implementer<br/>ScreenDrawing and DrawingReport: one page per screen, coverage and counts"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K17["K17 · 🐍 implementer<br/>The draw stage of adopt and its step AdoptDrawStep"]:::implementer
  end
  subgraph W8["Wave 8"]
    direction TB
    K18["K18 · 📝 doc-writer<br/>READMEs of the adoption module and its models"]:::doc_writer
  end
  K01 --> K09
  K02 --> K10
  K03 --> K11
  K09 --> K11
  K03 --> K12
  K09 --> K12
  K04 --> K13
  K11 --> K13
  K06 --> K15
  K11 --> K15
  K12 --> K15
  K10 --> K19
  K12 --> K19
  K05 --> K14
  K09 --> K14
  K13 --> K14
  K07 --> K16
  K09 --> K16
  K10 --> K16
  K11 --> K16
  K12 --> K16
  K13 --> K16
  K14 --> K16
  K15 --> K16
  K08 --> K17
  K16 --> K17
  K09 --> K18
  K16 --> K18
  K17 --> K18
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the draft models: causes, outcomes, findings, results, record and entries

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/adoption/screen/draft/test_enums.py`
- `tests/model/module/adoption/screen/draft/finding/test_finding.py`
- `tests/model/module/adoption/screen/draft/result/test_result.py`
- `tests/model/module/adoption/screen/draft/record/test_record.py`
- `tests/model/module/adoption/screen/draft/record/entry/test_entry.py`

**Done when:** The five files exist, `uv run ruff check tests/model/module/adoption/screen/draft` passes, and `uv run pytest tests/model/module/adoption/screen/draft -n 2` fails only because hscaffold.model.module.adoption.screen.draft does not exist yet.

**Brief:**

Write the tests of the new Pydantic models of the screen drawing, before the code exists, against the interface below exactly.

Specifications applied: UC-F10-08 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), S-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md), NFR-PLAT-03 forward slashes (docs/specs/05-non-functional/platforms.md), NFR-REL-01 (docs/specs/05-non-functional/reliability-and-repeatability.md).

What to write:
- test_enums.py: one TestEnums class covering every member and value of DraftCause and DraftOutcome (kebab-case values, unique).
- One Test&lt;Model> class per model (DraftFinding, DraftResult, DraftRecord, DraftEntry), each with the six tests AGENT.md requires: test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip. Use pytest.mark.parametrize for the bad values and assert the specific SE exception of each field (a bool for an int, an empty or blank string, a route without a leading slash, a page with a backslash, a leading slash, a drive letter or a '..' segment, a digest not matching DIGEST_PATTERN, a negative waiting count, a line below 1).
- DraftRecord: a duplicate (interface, route) raises SEDraftRecordDuplicateEntry; entry() finds an entry or gives None; with_entry() replaces the entry of the same screen, adds a new one, and keeps the entries sorted by (interface, route) without changing the original record (frozen). DraftRecord and DraftEntry round-trip through model_dump(mode="json", by_alias=True) with kebab-case keys.

Rules: AGENT.md "Tests" (no __init__.py, one Test class per file, sentence names, no mocks), import exceptions from their exception package. The modules do not exist yet, so the tests fail at import until K09 lands.

Interface (the tests and the code meet on it): Package hscaffold.model.module.adoption.screen.draft. All models are Pydantic v2 BaseModel with model_config extra="forbid" and frozen=True. DraftRecord and DraftEntry also use alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True and serialize_by_alias=True, as ScreenInventory does. Every field has Field(description=...) and a validate_&lt;field> validator in mode="before" that raises its own exception. None becomes the default where there is one. A bool is refused where an int is expected. Strings are stripped and an empty one is refused.

hscaffold.model.module.adoption.screen.draft.enums (both @unique StrEnum, sorted by name):
- class DraftCause(StrEnum): MISSING_SOURCE = "missing-source", NO_MARK = "no-mark", NO_SOURCE = "no-source", SECTION = "section", UNKNOWN_STATE = "unknown-state"
- class DraftOutcome(StrEnum): PROPOSAL = "proposal", REFUSED = "refused", SKELETON = "skeleton", UNCHANGED = "unchanged", UNOWNED = "unowned", WRITTEN = "written"

hscaffold.model.module.adoption.screen.draft.finding.finding:
- class DraftFinding(BaseModel): LINE_MIN: ClassVar[int] = 1; line: int (an int of at least LINE_MIN); statement: str (non-empty, stripped); cause: DraftCause (a member or its value)
hscaffold.model.module.adoption.screen.draft.finding.exception (re-exports with a sorted __all__, from draft_finding_exceptions.py):
- SEInvalidDraftFindingException(SEInvalidModelException), then SEDraftFindingInvalidCause, SEDraftFindingInvalidLine, SEDraftFindingInvalidStatement, each subclassing SEInvalidDraftFindingException

hscaffold.model.module.adoption.screen.draft.result.result:
- class DraftResult(BaseModel): WAITING_ITEMS_MIN: ClassVar[int] = 0; interface: str (non-empty); route: str (starts with "/"); outcome: DraftOutcome; page: Optional[str] = None (a root-relative POSIX path: no backslash, no leading "/", no drive letter, no ".." segment); waiting_items: int = 0 (at least WAITING_ITEMS_MIN: the statements still marked "(Proposed)"); findings: List[DraftFinding] = [] (None becomes [])
hscaffold.model.module.adoption.screen.draft.result.exception (from draft_result_exceptions.py):
- SEInvalidDraftResultException(SEInvalidModelException), then SEDraftResultInvalidFindings, SEDraftResultInvalidInterface, SEDraftResultInvalidOutcome, SEDraftResultInvalidPage, SEDraftResultInvalidRoute, SEDraftResultInvalidWaitingItems

hscaffold.model.module.adoption.screen.draft.record.entry.entry:
- class DraftEntry(BaseModel): DIGEST_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"; interface: str (non-empty); route: str (starts with "/"); page: str (root-relative POSIX path under the same rule as DraftResult.page, ending with ".md"); digest: str (matches DIGEST_PATTERN); skeleton: bool (a real bool only)
hscaffold.model.module.adoption.screen.draft.record.entry.exception (from draft_entry_exceptions.py):
- SEInvalidDraftEntryException(SEInvalidModelException), then SEDraftEntryInvalidDigest, SEDraftEntryInvalidInterface, SEDraftEntryInvalidPage, SEDraftEntryInvalidRoute, SEDraftEntryInvalidSkeleton

hscaffold.model.module.adoption.screen.draft.record.record:
- class DraftRecord(BaseModel): VERSION_MIN: ClassVar[int] = 1; version: int = 1 (None becomes VERSION_MIN; an int of at least VERSION_MIN); entries: List[DraftEntry] = [] (None becomes [])
  - @model_validator(mode="after") def validate_unique_entries(self) -> DraftRecord: raises SEDraftRecordDuplicateEntry when two entries share (interface, route)
  - def entry(self, interface: str, route: str) -> Optional[DraftEntry]
  - def with_entry(self, entry: DraftEntry) -> DraftRecord: a copy in which the entry with the same (interface, route) is replaced, or the entry is added, with the entries sorted by (interface, route)
hscaffold.model.module.adoption.screen.draft.record.exception (from draft_record_exceptions.py):
- SEInvalidDraftRecordException(SEInvalidModelException), then SEDraftRecordDuplicateEntry, SEDraftRecordInvalidEntries, SEDraftRecordInvalidVersion

SEInvalidModelException is imported from hscaffold.core.exception.

### <a id="k02"></a>K02: Tests of SpecCoverageFile.cover, which fills the covered-by cell of a row

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/coverage/file/test_file.py`

**Done when:** `uv run ruff check tests/module/spec/coverage/file/test_file.py` passes, the existing tests of the file still pass, and the new tests fail only because SpecCoverageFile has no attribute cover yet (`uv run pytest tests/module/spec/coverage/file -n 2`).

**Brief:**

Add tests to the existing TestSpecCoverageFile class in tests/module/spec/coverage/file/test_file.py for the new method SpecCoverageFile.cover. Keep the existing tests unchanged.

Specifications applied: E-F4-03 Coverage row (docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md), UC-F10-08 step 6 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), NFR-REL-01 (docs/specs/05-non-functional/reliability-and-repeatability.md).

Cases:
- A screen row with an empty Covered by cell gets the page ID, the method returns True, and every other line of the file is byte-for-byte unchanged.
- A second call with the same ID returns False and does not touch the file (same bytes, same mtime).
- A cell that already names something else (a person's choice) is never overwritten: the method returns False.
- No row of that kind and item, or no file at all, returns False and creates nothing.
- An unreadable file raises SESpecCoverageUnreadable.
Build the coverage file with SpecCoverageFile.write (the screen rows of T7.08 have kind CodeItemKind.SCREEN and item "&lt;route> (Proposed)"), as the existing tests do. Use tmp_path. No mocks.

Interface (the tests and the code meet on it): hscaffold.module.spec.coverage.file.file.SpecCoverageFile is an existing class. Its constructor is unchanged: SpecCoverageFile(root: Path, folder: str, owner: str, logger: Optional[Logger] = None), where folder is the retro-specs folder relative to the root. It gets one new public method:
- def cover(self, kind: CodeItemKind, item: str, page_id: str) -> bool
  It writes page_id (a specification ID such as "S-F1-01") into the Covered by cell of the row with that kind and item when the cell is empty, and leaves every other byte of the file unchanged.
  Returns: True when the file was written. False when the file does not exist, has no such row, or its cell is not empty (already page_id, or anything a person wrote, which is never overwritten).
  Raises: SESpecCoverageUnreadable (from hscaffold.module.spec.exception) when the file exists but cannot be read or parsed.
CodeItemKind comes from hscaffold.model.extension.pack.enums. The screen rows of T7.08 are kind CodeItemKind.SCREEN with item "&lt;route> (Proposed)" (ScreenCoverage.PROPOSED = " (Proposed)" in hscaffold.module.adoption.screen.coverage.coverage).

### <a id="k03"></a>K03: Tests of the drawing inputs: errors, source, brief and record file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/screen/spec/exception/test_drawing_errors.py`
- `tests/module/adoption/screen/spec/source/test_source.py`
- `tests/module/adoption/screen/spec/brief/test_brief.py`
- `tests/module/adoption/screen/spec/record/test_record.py`

**Done when:** The four files exist, `uv run ruff check tests/module/adoption/screen/spec` passes, and `uv run pytest tests/module/adoption/screen/spec/exception tests/module/adoption/screen/spec/source tests/module/adoption/screen/spec/brief tests/module/adoption/screen/spec/record -n 2` fails only because the hscaffold.module.adoption.screen.spec modules do not exist yet.

**Brief:**

Write the tests of the inputs of the screen drawing (the errors, DrawingSource, DrawingBrief and DraftRecordFile) against the interface below exactly, before the code exists.

Specifications applied: UC-F10-08 error flow 2a and steps 2-3 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), BR-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md), E-F10-04 Screenshot (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md), REQ-T06-02 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md), NFR-REL-01 and NFR-REL-07 (docs/specs/05-non-functional/reliability-and-repeatability.md), NFR-SEC-02 (docs/specs/05-non-functional/security.md), NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md), and the gui and specs sections of docs/technical/configuration.md.

Cases:
- test_drawing_errors.py: each error subclasses SEDrawingError and SEScreenError, has the EXIT_CODE pinned (SEDrawingInputMissingError is ExitCode.USAGE, equal to 2) and keeps its cause and action.
- test_source.py: a project with harness.yaml declaring a gui interface, the inventory written with ScreenInventoryFile and a screenshots manifest written with ScreenshotManifestFile. Cover: inventory() and manifest_entries() read them. A missing inventory and a missing or empty manifest each raise SEDrawingInputMissingError, whose action names the step to run first. entries_of() keeps the screen's route and sorts by path. specs_folder() and retro_folder() are POSIX. A project without gui gives interfaces() == []. See tests/module/adoption/capture/source/test_source.py and tests/module/adoption/screen/ for how such projects are built.
- test_brief.py: drawing_brief() names the route, the interface, every file and screenshot with forward slashes, the states, the template text, the answer key "page", the mark "(Proposed)" and the source syntax. It never holds the contents of a source file (write a file with a secret-looking value and assert the value is absent). retry_brief() appends one "Line &lt;n>: &lt;cause>: &lt;statement>" line per finding.
- test_record.py: read() of a missing file gives an empty DraftRecord. write() then read() round-trips. A second write() of the same record returns False and leaves the bytes unchanged. A corrupt file raises SEDrawingRecordUnreadableError. digest() is stable, changes when a path's bytes or the template change, starts with "sha256:", and treats a missing path as no bytes.

Rules: AGENT.md "Tests". A coroutine runs through asyncio.run, never as an async test. No mocks.

Interface (the tests and the code meet on it): Errors: hscaffold.module.adoption.screen.spec.exception re-exports, with a sorted __all__, the classes of drawing_errors.py:
- class SEDrawingError(SEScreenError), with SEScreenError from hscaffold.module.adoption.screen.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
- class SEDrawingAgentFailedError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE: the agent failed, timed out, did not finish or answered no page
- class SEDrawingInputMissingError(SEDrawingError); EXIT_CODE = ExitCode.USAGE (2): no inventory or no screenshots
- class SEDrawingRecordUnreadableError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE
- class SEDrawingWriteRefusedError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE: a file of the project changed while the read-only agent ran
Each is built as SEXxx(cause: str, action: str), like every SEError of the engine, and exposes .cause and .action. ExitCode comes from hscaffold.core.exception.enums.

hscaffold.module.adoption.screen.spec.source.source:
- class DrawingSource(CaptureSource), with CaptureSource from hscaffold.module.adoption.capture.source.source. It inherits interfaces() -> List[InterfaceConfig] ([] when gui is not declared), settings(), folder() (the screenshots folder, relative to the root), accounts(), base_url() and targets().
  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
  - def config(self) -> HarnessConfig: the validated harness.yaml of the root
  - def specs_folder(self) -> str: specs.folder of harness.yaml, else SpecFlow.DEFAULT_FOLDER, in POSIX form
  - def retro_folder(self) -> str: the retro-specs folder in which the screen step (T7.08) writes screen-inventory.json and the coverage files, in POSIX form
  - def inventory(self) -> ScreenInventory: raises SEDrawingInputMissingError when ScreenInventoryFile(root, retro_folder()).read() is None, its action naming the step that finds the screens (hscaffold adopt)
  - def manifest_entries(self) -> List[ScreenshotEntry]: the entries of the screenshots manifest (ScreenshotManifestFile, gui-manifest.json in folder()) written by the capture step (T7.09). Raises SEDrawingInputMissingError when the manifest is missing or holds no entry, its action naming the capture step
  - def entries_of(self, screen: FoundScreen, entries: Sequence[ScreenshotEntry]) -> List[ScreenshotEntry]: the entries whose route equals screen.route, sorted by path

hscaffold.module.adoption.screen.spec.record.record:
- class DraftRecordFile
  - NAME: ClassVar[str] = "screen-drawing.json"; INDENT_SPACES: ClassVar[int] = 2
  - def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None, where folder is the retro-specs folder relative to the root
  - @property def path(self) -> Path: root / folder / NAME
  - def read(self) -> DraftRecord: an empty DraftRecord when the file does not exist. Raises SEDrawingRecordUnreadableError when the file cannot be read or validated
  - def write(self, record: DraftRecord) -> bool: JSON with sort_keys=True, INDENT_SPACES and a final line feed, the entries sorted by (interface, route). Returns True when written, False when the file already held the same text. Raises SEDrawingRecordUnreadableError when the file cannot be written
  - def digest(self, paths: Sequence[Path], template: str) -> str: "sha256:" plus the hex SHA-256 of the bytes of each path in the given order, then of the UTF-8 template text. A missing path counts as no bytes

hscaffold.module.adoption.screen.spec.brief.brief:
- class DrawingBrief
  - TEMPLATE: ClassVar[str] = "adoption/screen/brief.md", below AppConfigFile().templates(), that is src/hscaffold/conf/templates/adoption/screen/brief.md
  - ANSWER_KEY: ClassVar[str] = "page"
  - def __init__(self, logger: Optional[Logger] = None) -> None
  - def drawing_brief(self, screen: FoundScreen, files: Sequence[str], screenshots: Sequence[str], template: str) -> str: the template filled through TemplateRenderer with the route, the interface, the files (root-relative POSIX, one per line), the states of the screen, the screenshots (root-relative POSIX, one per line), the text of the screen page template, the answer key, the mark "(Proposed)" and the source syntax. It names files and never copies their contents. Raises SETemplateVariableMissing when a placeholder has no value
  - def retry_brief(self, brief: str, findings: Sequence[DraftFinding]) -> str: the brief followed by one line per finding, "Line &lt;line>: &lt;cause value>: &lt;statement>"

Statement syntax (BR-F10-05, UC-F10-08 step 4): a drawn statement holds the mark "(Proposed)" and one source, either "Source: `<path>#L<line>`" for a code file and its line or "Source: `<path>`" for a screenshot. The path is root-relative with forward slashes.

Models used: DraftRecord and DraftEntry (hscaffold.model.module.adoption.screen.draft.record.record and record.entry.entry), DraftFinding (hscaffold.model.module.adoption.screen.draft.finding.finding), ScreenInventory and FoundScreen (hscaffold.model.module.adoption.screen.inventory.inventory and found.found), ScreenshotEntry (hscaffold.model.module.spec.screenshot.manifest.entry.entry).

### <a id="k04"></a>K04: Tests of DrawnPage: statements, waiting marks, skeleton body and page assembly

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/screen/spec/page/test_page.py`

**Done when:** The file exists, `uv run ruff check tests/module/adoption/screen/spec/page` passes, and `uv run pytest tests/module/adoption/screen/spec/page -n 2` fails only because hscaffold.module.adoption.screen.spec.page.page does not exist yet.

**Brief:**

Write the tests of DrawnPage against the interface below exactly, before the code exists.

Specifications applied: UC-F10-08 postconditions, step 4, alternative flow 3a and error flow 3b (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), UC-F10-02 screen page format (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), BR-F4-03 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), E-F10-02 Screen state (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md).

Cases:
- status_line() is "**Status:** 🔄 drawn from the code".
- statement_lines() skips headings, blank lines, code fences, table header and separator rows and HTML comments, and gives 1-based lines.
- state_rows() gives the first cell of each data row under "## States".
- waiting_count() counts only the statements still marked "(Proposed)": a confirmed statement, with its mark removed by a person, is not counted.
- statement_line() builds "&lt;text> (Proposed). Source: `<source>`".
- skeleton_body() on the shipped gui-screen template (read it with SpecScreenTemplate / SpecPageTemplate.text on a project that declares a gui, or from the template of src/hscaffold/conf named by spec-screen-templates in app.yaml) has every "## " section in order and none blank, one States row per state of the screen, and every statement marked with a source (the route file and line, or the screenshot of that state). It holds no backslash.
- assemble() keeps the breadcrumb, heading, rule and footer of a page built by SpecPageTemplate.page and replaces its status line and template body.
- proposal_of() gives "&lt;stem>.proposal.md" in the same folder.
Build FoundScreen and ScreenshotEntry values with model_validate. No mocks.

Interface (the tests and the code meet on it): Statement syntax (BR-F10-05, UC-F10-08 step 4): the body of a page runs from its first "## " heading to the line before its closing "---" rule, or to the end. A statement is a non-blank line of the body, outside code fences, that is not a heading, not a table header row (the row followed by a separator), not a table separator row ("| --- |") and not an HTML comment. A drawn statement holds the mark "(Proposed)" and one source, either "Source: `<path>#L<line>`" for a code file and its line or "Source: `<path>`" for a screenshot. The path is root-relative with forward slashes.

hscaffold.module.adoption.screen.spec.page.page:
- class DrawnPage
  - MARK: ClassVar[str] = "(Proposed)"
  - SOURCE_PATTERN: ClassVar[str] = r"Source: `(?P<path>[^`#]+)(?:#L(?P&lt;line>[0-9]+))?`"
  - STATUS_WORD: ClassVar[str] = "drawn from the code"
  - PROPOSAL_SUFFIX: ClassVar[str] = ".proposal.md"
  - STATES_HEADING: ClassVar[str] = "## States"
  - def __init__(self, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None, where DocumentIcons is the icon class that SpecFolder and SpecPageTemplate use, and a new one is made when None
  - def status_line(self) -> str: "**Status:** 🔄 drawn from the code", with the 🔄 icon of the proposed status, then STATUS_WORD
  - def body_of(self, text: str) -> str: the body as defined above
  - def statement_lines(self, text: str) -> List[Tuple[int, str]]: the 1-based line within text and the stripped line of every statement of text
  - def state_rows(self, text: str) -> List[Tuple[int, str]]: the 1-based line and the stripped first cell of every data row of the table under STATES_HEADING
  - def waiting_count(self, text: str) -> int: the number of statements that still hold MARK
  - def statement_line(self, statement: str, source: str) -> str: "<statement> (Proposed). Source: `&lt;source>`", with the statement's final full stop left out
  - def skeleton_body(self, template: str, screen: FoundScreen, screenshots: Sequence[ScreenshotEntry]) -> str: a body with every "## " section of the template, in order and none blank, drawn from the inventory only (the route, its file and its states). Every line is a statement made with statement_line(), sourced to "&lt;screen.file>#L&lt;screen.line>", or for a state to the screenshot of that state when there is one. There is one States row per state of the screen
  - def assemble(self, created: str, body: str) -> str: the page text created by SpecPageCreation, with its "**Status:**" line replaced by status_line() and its template sections replaced by body. The breadcrumb, the heading, the closing "---" rule and the footer are kept
  - def proposal_of(self, page: Path) -> Path: "&lt;page stem>.proposal.md" beside the page

Models used: FoundScreen (hscaffold.model.module.adoption.screen.found.found) and ScreenshotEntry (hscaffold.model.module.spec.screenshot.manifest.entry.entry).

### <a id="k05"></a>K05: Tests of DraftCheck: sections, marks, sources and states checked by the engine

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/screen/spec/check/test_check.py`

**Done when:** The file exists, `uv run ruff check tests/module/adoption/screen/spec/check` passes, and `uv run pytest tests/module/adoption/screen/spec/check -n 2` fails only because hscaffold.module.adoption.screen.spec.check.check does not exist yet.

**Brief:**

Write the tests of DraftCheck, the engine's check of a drawn page (not the agent's), against the interface below exactly, before the code exists.

Specifications applied: UC-F10-08 step 5 and error flows 5a and 5b (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), BR-F4-03 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), E-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), NFR-SEC-05 (docs/specs/05-non-functional/security.md).

Cases (use tmp_path as the root, with a real source file and a real png file):
- A body with the template's sections, every statement marked and sourced to an existing file and line or an existing screenshot, and only known states gives no problem.
- Each problem is named with its line and statement: a statement without the mark (NO_MARK), without a source (NO_SOURCE), with a missing file, a line past the end of the file, an absolute path, a backslash or a ".." segment (MISSING_SOURCE), a States row with a state not given (UNKNOWN_STATE), and a missing, reordered, extra or blank section (SECTION).
- problems() sorts by line then cause value.
- The check writes no file: the tree is unchanged after it.
Use pytest.mark.parametrize for the cases of one cause. No mocks.

Interface (the tests and the code meet on it): Statement syntax (BR-F10-05, UC-F10-08 step 4): the body of a page runs from its first "## " heading to the line before its closing "---" rule, or to the end. A statement is a non-blank line of the body, outside code fences, that is not a heading, not a table header row (the row followed by a separator), not a table separator row ("| --- |") and not an HTML comment. A drawn statement holds the mark "(Proposed)" and one source, either "Source: `<path>#L<line>`" for a code file and its line or "Source: `<path>`" for a screenshot. The path is root-relative with forward slashes. The States section is "## States", and the first cell of each of its data rows is the state.

hscaffold.module.adoption.screen.spec.check.check:
- class DraftCheck
  - def __init__(self, root: Path, page: Optional[DrawnPage] = None, template: Optional[SpecPageTemplate] = None, logger: Optional[Logger] = None) -> None, with DrawnPage from hscaffold.module.adoption.screen.spec.page.page and SpecPageTemplate from hscaffold.module.spec.page.template.template, new ones when None
  - def section_problems(self, body: str, template: str) -> List[DraftFinding]: one DraftCause.SECTION finding per "## " section of the template that is missing, out of order or blank in the body, and per extra "## " section of the body. Its line is the heading's line in the body, else 1, and its statement is the heading
  - def source_problems(self, body: str) -> List[DraftFinding]: DraftCause.NO_MARK for a statement without "(Proposed)"; DraftCause.NO_SOURCE for one without a source; DraftCause.MISSING_SOURCE for one whose path is absolute, holds a backslash or a ".." segment, is not a file below the root, or whose #L&lt;line> is past the end of the file
  - def state_problems(self, body: str, states: Sequence[str]) -> List[DraftFinding]: DraftCause.UNKNOWN_STATE for each States row whose state is not in states
  - def problems(self, body: str, template: str, states: Sequence[str]) -> List[DraftFinding]: the findings of all three, sorted by line then cause value. Empty when the draft may be written
  Lines are 1-based within body. The check only reads files and never writes.

Models used: DraftFinding (hscaffold.model.module.adoption.screen.draft.finding.finding: line: int, statement: str, cause: DraftCause) and DraftCause (hscaffold.model.module.adoption.screen.draft.enums: MISSING_SOURCE, NO_MARK, NO_SOURCE, SECTION, UNKNOWN_STATE).

### <a id="k06"></a>K06: Tests of DrawingAgent: a read-only agent through the AI coding tool adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/screen/spec/agent/test_agent.py`
- `tests/module/adoption/screen/spec/agent/stand_in_tool.py`

**Done when:** The two files exist, `uv run ruff check tests/module/adoption/screen/spec/agent` passes, and `uv run pytest tests/module/adoption/screen/spec/agent -n 2` fails only because hscaffold.module.adoption.screen.spec.agent.agent does not exist yet.

**Brief:**

Write the tests of DrawingAgent against the interface below exactly, with a stand-in AI coding tool, before the code exists.

Specifications applied: REQ-T06-02 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md), I-T06-01 Agent run contract (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), UC-F10-08 step 3, error flow 4b and AI involvement (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), NFR-SEC-02 and NFR-SEC-05 (docs/specs/05-non-functional/security.md).

stand_in_tool.py: one class, a subclass of AiToolAdapter, whose headless command runs a small Python script with sys.executable. Model it on tests/module/spec/mockup/generation/stand_in_tool.py and tests/engine/orchestrator/run/agent/retry/stand_in_tool.py. Make it configurable to: answer {"page": "&lt;markdown>"}; answer no page or an empty one; end with a status other than done; write a file in the project while it runs; and record the request (tier, tools) it was given.

Cases:
- draw() returns the stripped page text.
- The request holds only the read-only tools (AgentRunRequestBuilder.READ_ONLY_TOOLS) and the task ID given.
- A tool that writes or deletes a file of the project raises SEDrawingWriteRefusedError naming that path with forward slashes.
- No page, an empty page or a status other than done raises SEDrawingAgentFailedError.
- drawing_tool() gives the adapter passed in, and None for a configuration with no AI tool.
- The brief text is never written to the logs (caplog).
Coroutines run through asyncio.run, never as async tests. No unittest.mock.

Interface (the tests and the code meet on it): hscaffold.module.adoption.screen.spec.agent.agent:
- class DrawingAgent
  - TIMEOUT_S: ClassVar[int] = 1800
  - IGNORED: ClassVar[Tuple[str, ...]] = (".git",)
  - def __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None, with AiToolAdapter from hscaffold.extension.adapter.ai.tool and AdapterLookup from hscaffold.extension.adapter.lookup.lookup
  - def drawing_tool(self, config: HarnessConfig) -> Optional[AiToolAdapter]: the adapter given, else the first of AdapterLookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT), else None
  - async def draw(self, adapter: AiToolAdapter, task_id: str, brief: str) -> str: builds the request with AgentRunRequestBuilder().build(task_id, AgentKind.TICKET_WRITER, brief, str(root), TIMEOUT_S), with its tools replaced by list(AgentRunRequestBuilder.READ_ONLY_TOOLS). It records (size, mtime_ns) of every file below the root, but those under IGNORED, before and after the run, and runs AgentRunFactory(adapter, request).create().execute(). It returns the stripped string of the structured answer under DrawingBrief.ANSWER_KEY ("page").
    Raises SEDrawingWriteRefusedError when any file changed, appeared or vanished during the run, before the answer is read. Its cause names the first such path, root-relative POSIX.
    Raises SEDrawingAgentFailedError when the run raises SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable, ends with a status other than AgentStatus.DONE, or answers no non-empty string under "page".
  The brief, the prompt and the answer are never logged.
The errors come from hscaffold.module.adoption.screen.spec.exception: SEDrawingAgentFailedError and SEDrawingWriteRefusedError, both subclasses of SEDrawingError(SEScreenError), built as (cause, action). AgentRunRequestBuilder is in hscaffold.engine.orchestrator.run.agent.request and AgentRunFactory in hscaffold.engine.orchestrator.run.agent.factory.factory. AgentKind and AgentStatus come from hscaffold.model.extension.adapter.ai.run.enums. DrawingBrief.ANSWER_KEY = "page" (hscaffold.module.adoption.screen.spec.brief.brief).

### <a id="k07"></a>K07: Acceptance tests of ScreenDrawing and DrawingReport on the sample application

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/screen/spec/drawing/stand_in_tool.py`
- `tests/module/adoption/screen/spec/drawing/drawing/conftest.py`
- `tests/module/adoption/screen/spec/drawing/drawing/helpers.py`
- `tests/module/adoption/screen/spec/drawing/drawing/test_drawn.py`
- `tests/module/adoption/screen/spec/drawing/drawing/test_skeleton.py`
- `tests/module/adoption/screen/spec/drawing/drawing/test_refusal.py`
- `tests/module/adoption/screen/spec/drawing/drawing/test_again.py`
- `tests/module/adoption/screen/spec/report/test_report.py`

**Done when:** The eight files exist, `uv run ruff check tests/module/adoption/screen/spec/drawing tests/module/adoption/screen/spec/report` passes, and `uv run pytest tests/module/adoption/screen/spec/drawing tests/module/adoption/screen/spec/report -n 2` fails only because the drawing and report modules do not exist yet.

**Brief:**

Write the acceptance tests of T7.10 against ScreenDrawing and DrawingReport, using the interface below exactly, before the code exists.

Specifications applied: UC-F10-08 with its acceptance criteria (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), FL-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md), BR-F10-01, BR-F10-05 and BR-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/), BR-F4-03 and BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/), E-F4-03 (docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md), S-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md), REQ-T06-02 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md), and the budgets NFR-REL-01 and NFR-REL-07, NFR-SEC-02 and NFR-SEC-05, NFR-PLAT-01 and NFR-PLAT-03 (docs/specs/05-non-functional/).

helpers.py and conftest.py build the sample application in tmp_path. That means: harness.yaml declaring a gui interface with screens-owner set to an F capability; a specifications folder whose owner folder for screens has its README with a Contents table (build it the way the tests of SpecPageCreation and SpecFolder do); a route source file; screen-inventory.json written with ScreenInventoryFile (two screens with states); the screenshots manifest with png files written as T7.09 writes them (see tests/module/adoption/capture/step/step/helpers.py); and the coverage rows written with ScreenCoverage. The stand-in tool (one AiToolAdapter subclass, as in tests/module/spec/mockup/generation/stand_in_tool.py) answers {"page": ...} with a valid body built from the template, or a body with an unsourced statement (first answer only, or every answer), or writes a file outside the specifications folder.

Tests, one Test class per file:
- test_drawn.py: AC1, one page per screen with every statement marked and sourced (DrawnPage.statement_lines / waiting_count). AC2, SpecCheck on the specifications folder passes. AC6, each screen's coverage row names its page ID. AC9, no backslash in any written file and the sources and links use forward slashes. Results are WRITTEN with their page and waiting count.
- test_skeleton.py: AC7, with no AI tool configured, a SKELETON page per screen from the inventory only, which passes SpecCheck. The console output says an AI coding tool is needed.
- test_refusal.py: AC3, an unsourced or missing source is retried once, then the page is REFUSED and not written, the statement is named in the output and the exit code is FAILURE. A first bad draft followed by a good one is WRITTEN. AC4, an agent that writes outside the specifications folder makes draw_screens return FAILURE and leaves the specifications folder byte-for-byte unchanged. AC8, no inventory or no manifest returns ExitCode.USAGE (2), names the step to run first and writes no page. No gui declared returns SUCCESS and writes nothing.
- test_again.py: a second run on the same input changes no file (compare bytes and mtimes, results UNCHANGED). AC5, a page in which a person removed a mark keeps that statement after a run with changed sources: the new draft goes to the .proposal.md beside it (PROPOSAL) and the page is unchanged. An interface without screens-owner gives UNOWNED and no page.
- test_report.py: result_line, counts_line (the exact text pinned) and print_results, including AGENT_NEEDED only when agent_needed.
Coroutines run through asyncio.run. Capture the console as the capture-step tests do. No mocks.

Interface (the tests and the code meet on it): hscaffold.module.adoption.screen.spec.drawing.drawing:
- class ScreenDrawing
  - TITLE: ClassVar[str] = "{interface} screen {route}": the title of a new page, given to SpecPageCreation
  - TASK_PREFIX: ClassVar[str] = "screen-spec-"
  - RETRIES: ClassVar[int] = 1
  - results: List[DraftResult]: one per screen of the inventory, in inventory order, empty until draw_screens returns
  - def __init__(self, root: Path, console: TerminalConsole, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None
  - def owner_of(self, interface: InterfaceConfig) -> Optional[str]: interface.screens_owner when it matches SpecPageCreation.OWNER_PATTERN, else None
  - async def draw_screens(self) -> ExitCode
Behaviour of draw_screens:
  1. When no graphical interface is declared, it returns ExitCode.SUCCESS, writes nothing and leaves results empty (BR-F10-01).
  2. When there is no inventory or no screenshots (SEDrawingInputMissingError from DrawingSource), it prints the cause (LineKind.FAILED) and the action (LineKind.NEXT_STEP), writes nothing and returns ExitCode.USAGE (2).
  3. For each screen: owner None gives DraftOutcome.UNOWNED. When the DraftRecord entry has the same digest (DraftRecordFile.digest of the route file, the screenshots and the template) and the same skeleton flag, and the page exists, the outcome is UNCHANGED, waiting_items is counted from the page and no file is touched. Otherwise the body is either the skeleton (DrawnPage.skeleton_body, when no AI tool is configured) or the agent's draft (DrawingBrief.drawing_brief, then DrawingAgent.draw with task ID TASK_PREFIX plus the slug of the interface and route). The body is checked by DraftCheck.problems against the gui-screen template and the screen's states plus the states of its screenshots. A draft with problems is retried RETRIES time with DrawingBrief.retry_brief, then it is REFUSED with its findings. An SEDrawingAgentFailedError makes the screen REFUSED.
  4. SEDrawingWriteRefusedError: it prints the error, writes nothing at all and returns ExitCode.FAILURE.
  5. Writes happen only after every screen is drawn. A new page is created through SpecPageCreation.create_all([SpecPageRequest(kind="s", owner=owner, title=TITLE)]), then replaced by DrawnPage.assemble(created, body). Its outcome is WRITTEN, or SKELETON when no AI tool is configured. A screen that already has a record entry gets its new draft written to DrawnPage.proposal_of(page) and the page is left untouched (PROPOSAL). The record entry is saved with DraftRecordFile.write. ScreenCoverage(root, retro).write(inventory, interfaces) adds any missing screen row, then SpecCoverageFile(root, retro, owner).cover(CodeItemKind.SCREEN, route + ScreenCoverage.PROPOSED, page_id) fills Covered by.
  6. It calls DrawingReport(console).print_results(results, agent_needed=&lt;no AI tool>), then returns ExitCode.FAILURE when a page was refused, else ExitCode.SUCCESS.

hscaffold.module.adoption.screen.spec.report.report:
- class DrawingReport
  - LABELS: ClassVar[Dict[DraftOutcome, str]]: one label per outcome
  - AGENT_NEEDED: ClassVar[str] = "An AI coding tool is needed to draw the rest of each page."
  - def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
  - def result_line(self, result: DraftResult) -> str: the label of the outcome, the route, the page when there is one, and for a refused page each finding as "line &lt;n>: &lt;statement>"
  - def counts_line(self, results: Sequence[DraftResult]) -> str: "&lt;n> pages written, &lt;n> refused, &lt;n> statements waiting for confirmation.", where written counts WRITTEN, SKELETON and PROPOSAL, refused counts REFUSED, and waiting sums DraftResult.waiting_items
  - def print_results(self, results: Sequence[DraftResult], agent_needed: bool) -> None: one console line per result, then the counts line, then AGENT_NEEDED (LineKind.NEXT_STEP) when agent_needed

Statement syntax: a drawn statement holds "(Proposed)" and "Source: `<path>#L<line>`" or "Source: `<path>`", with a root-relative forward-slash path.
Models: DraftResult (hscaffold.model.module.adoption.screen.draft.result.result: interface, route, outcome, page, waiting_items, findings), DraftOutcome (hscaffold.model.module.adoption.screen.draft.enums: PROPOSAL, REFUSED, SKELETON, UNCHANGED, UNOWNED, WRITTEN). TerminalConsole comes from hscaffold.core.terminal.output.console.console, LineKind from hscaffold.core.terminal.output.theme.enums and ExitCode from hscaffold.core.exception.enums.

### <a id="k08"></a>K08: Tests of the draw stage and its adopt step

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/model/module/adoption/step/test_enums.py`
- `tests/module/adoption/draw/step/test_step.py`

**Done when:** `uv run ruff check tests/model/module/adoption/step tests/module/adoption/draw` passes, and `uv run pytest tests/model/module/adoption/step tests/module/adoption/draw -n 2` fails only on AdoptStage.DRAW and the missing hscaffold.module.adoption.draw.step.step module.

**Brief:**

Extend the existing TestEnums of tests/model/module/adoption/step/test_enums.py, keeping its current tests: AdoptStage.DRAW == "draw" comes right after CAPTURE and before IMPORTER, and AdoptStepRegistry().by_stage[AdoptStage.DRAW] is AdoptDrawStep. Write tests/module/adoption/draw/step/test_step.py with one TestAdoptDrawStep class: STAGE is AdoptStage.DRAW. On a project with no graphical interface the step's exit code is SUCCESS and nothing is written. On a project that declares a gui but has no screen inventory the exit code is ExitCode.USAGE (2) and the console names the step to run first. Build AdoptState, the console and the Registry the way tests/module/adoption/capture/step/step/conftest.py and helpers.py do, and run the step with asyncio.run(step.execute()).

Specifications applied: UC-F10-08 trigger and error flow 2a (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), FL-F10-02 step 4 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), Repository layout (docs/specs/03-technical/repository-layout.md).

Interface (the tests and the code meet on it): hscaffold.model.module.adoption.step.enums.AdoptStage gets a new member, DRAW = "draw", placed right after CAPTURE and before IMPORTER and documented under Attributes as "DRAW: Draw the screen specifications from the code and the screenshots." The other members and their order are unchanged.

hscaffold.module.adoption.draw.step.step:
- class AdoptDrawStep(AdoptStep), with AdoptStep from hscaffold.module.adoption.step.step
  - STAGE: ClassVar[AdoptStage] = AdoptStage.DRAW
  - results: List[DraftResult]: empty until perform ends
  - def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None
  - async def perform(self) -> None: sets self.exit_code to await ScreenDrawing(self.state.root, self.console).draw_screens() and copies the drawing's results into self.results
AdoptStepRegistry() finds AdoptDrawStep through its MODULE pattern (hscaffold.module.adoption.{stage}.step.step), with no change to the registry or the flow.
ScreenDrawing (hscaffold.module.adoption.screen.spec.drawing.drawing) returns ExitCode.SUCCESS and writes nothing when no gui is declared, and returns ExitCode.USAGE (2) after printing the step to run first when the screen inventory or the screenshots are missing.
AdoptState comes from hscaffold.model.module.adoption.state.state, Registry from hscaffold.extension.registry.registry, DraftResult from hscaffold.model.module.adoption.screen.draft.result.result and ExitCode from hscaffold.core.exception.enums.

### <a id="k20"></a>K20: Keep every process line the cleanup tests' watcher sees

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | none |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/capture/step/step/helpers.py`

**Done when:** uv run pytest tests/module/adoption/capture/step/step -n 2 passes, three times in a row; watched_processes() keeps, for each pid, every distinct line it saw, and its return type is unchanged; no file but tests/module/adoption/capture/step/step/helpers.py is changed

**Brief:**

Fix a race in the test helper watched_processes() of tests/module/adoption/capture/step/step/helpers.py, which makes tests/module/adoption/capture/step/step/test_cleanup.py::TestCleanup::test_a_cancelled_run_leaves_no_process_and_no_staging_file fail in the full suite (the assertion at test_cleanup.py:35, any(str(port) in description ...)).

Cause: sample() overwrites each process's description on every 10 ms sample. A process that is exiting can still give its name while cmdline() returns [], so the last sample drops the port and the assertion fails.

Change only sample(), inside watched_processes(): keep every distinct line seen for a pid. Before the `while` loop, add `lines: Dict[int, List[str]] = {}`. Replace the assignment in the `try` with: `line = " ".join([process.name(), *process.cmdline()]).lower()`; `known = lines.setdefault(process.pid, [])`; `if line not in known: known.append(line)`; `seen[process.pid] = (process, " ".join(known))`. The `except psutil.Error: continue` stays. Import List from typing if it is not imported yet.

The return type of watched_processes() is unchanged, so test_cleanup.py and test_refusal.py, which both use it, need no edit. Change no other file, no test assertion and no convention scanner. This file is a helper of T7.09, already merged; the fix is carried by T7.10 with the person's approval because T7.10's full-suite check failed on it.

### <a id="k09"></a>K09: Draft models: causes, outcomes, findings, results, record and entries

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K11](#k11), [K12](#k12), [K14](#k14), [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/adoption/screen/draft/__init__.py`
- `src/hscaffold/model/module/adoption/screen/draft/enums.py`
- `src/hscaffold/model/module/adoption/screen/draft/finding/__init__.py`
- `src/hscaffold/model/module/adoption/screen/draft/finding/finding.py`
- `src/hscaffold/model/module/adoption/screen/draft/finding/exception/__init__.py`
- `src/hscaffold/model/module/adoption/screen/draft/finding/exception/draft_finding_exceptions.py`
- `src/hscaffold/model/module/adoption/screen/draft/result/__init__.py`
- `src/hscaffold/model/module/adoption/screen/draft/result/result.py`
- `src/hscaffold/model/module/adoption/screen/draft/result/exception/__init__.py`
- `src/hscaffold/model/module/adoption/screen/draft/result/exception/draft_result_exceptions.py`
- `src/hscaffold/model/module/adoption/screen/draft/record/__init__.py`
- `src/hscaffold/model/module/adoption/screen/draft/record/record.py`
- `src/hscaffold/model/module/adoption/screen/draft/record/exception/__init__.py`
- `src/hscaffold/model/module/adoption/screen/draft/record/exception/draft_record_exceptions.py`
- `src/hscaffold/model/module/adoption/screen/draft/record/entry/__init__.py`
- `src/hscaffold/model/module/adoption/screen/draft/record/entry/entry.py`
- `src/hscaffold/model/module/adoption/screen/draft/record/entry/exception/__init__.py`
- `src/hscaffold/model/module/adoption/screen/draft/record/entry/exception/draft_entry_exceptions.py`
- `docs/tickets/T7.10/PLAN.md`

**Done when:** `uv run pytest tests/model/module/adoption/screen/draft -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/adoption/screen/draft` is clean.

**Brief:**

Write the Pydantic models of the screen drawing in src/hscaffold/model/module/adoption/screen/draft/, exactly as the interface below says, until the tests of K01 pass. Model them on ScreenInventory and FoundScreen (src/hscaffold/model/module/adoption/screen/), which show the validator, exception and alias style.

Specifications applied: UC-F10-08 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), S-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md), NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md).

Rules (AGENT.md, D37, D38): models import only hscaffold.model and hscaffold.core.exception and never log. No @classmethod. Enums are @unique in draft/enums.py, sorted by name, with their members under Attributes. The exceptions are grouped in &lt;model>_exceptions.py, base first, the others sorted, and re-exported by exception/__init__.py with a sorted __all__. Messages read "Invalid &lt;field>: {value!r}." then "Must be ...", one sentence per line, the first ending with # noqa: E501 when there are two. Google docstrings on every class and method.

Interface (the tests and the code meet on it): Package hscaffold.model.module.adoption.screen.draft. All models are Pydantic v2 BaseModel with model_config extra="forbid" and frozen=True. DraftRecord and DraftEntry also use alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True and serialize_by_alias=True, as ScreenInventory does. Every field has Field(description=...) and a validate_&lt;field> validator in mode="before" that raises its own exception. None becomes the default where there is one. A bool is refused where an int is expected. Strings are stripped and an empty one is refused.

hscaffold.model.module.adoption.screen.draft.enums (both @unique StrEnum, sorted by name):
- class DraftCause(StrEnum): MISSING_SOURCE = "missing-source", NO_MARK = "no-mark", NO_SOURCE = "no-source", SECTION = "section", UNKNOWN_STATE = "unknown-state"
- class DraftOutcome(StrEnum): PROPOSAL = "proposal", REFUSED = "refused", SKELETON = "skeleton", UNCHANGED = "unchanged", UNOWNED = "unowned", WRITTEN = "written"

hscaffold.model.module.adoption.screen.draft.finding.finding:
- class DraftFinding(BaseModel): LINE_MIN: ClassVar[int] = 1; line: int (an int of at least LINE_MIN); statement: str (non-empty, stripped); cause: DraftCause (a member or its value)
hscaffold.model.module.adoption.screen.draft.finding.exception (re-exports with a sorted __all__, from draft_finding_exceptions.py):
- SEInvalidDraftFindingException(SEInvalidModelException), then SEDraftFindingInvalidCause, SEDraftFindingInvalidLine, SEDraftFindingInvalidStatement, each subclassing SEInvalidDraftFindingException

hscaffold.model.module.adoption.screen.draft.result.result:
- class DraftResult(BaseModel): WAITING_ITEMS_MIN: ClassVar[int] = 0; interface: str (non-empty); route: str (starts with "/"); outcome: DraftOutcome; page: Optional[str] = None (a root-relative POSIX path: no backslash, no leading "/", no drive letter, no ".." segment); waiting_items: int = 0 (at least WAITING_ITEMS_MIN: the statements still marked "(Proposed)"); findings: List[DraftFinding] = [] (None becomes [])
hscaffold.model.module.adoption.screen.draft.result.exception (from draft_result_exceptions.py):
- SEInvalidDraftResultException(SEInvalidModelException), then SEDraftResultInvalidFindings, SEDraftResultInvalidInterface, SEDraftResultInvalidOutcome, SEDraftResultInvalidPage, SEDraftResultInvalidRoute, SEDraftResultInvalidWaitingItems

hscaffold.model.module.adoption.screen.draft.record.entry.entry:
- class DraftEntry(BaseModel): DIGEST_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"; interface: str (non-empty); route: str (starts with "/"); page: str (root-relative POSIX path under the same rule as DraftResult.page, ending with ".md"); digest: str (matches DIGEST_PATTERN); skeleton: bool (a real bool only)
hscaffold.model.module.adoption.screen.draft.record.entry.exception (from draft_entry_exceptions.py):
- SEInvalidDraftEntryException(SEInvalidModelException), then SEDraftEntryInvalidDigest, SEDraftEntryInvalidInterface, SEDraftEntryInvalidPage, SEDraftEntryInvalidRoute, SEDraftEntryInvalidSkeleton

hscaffold.model.module.adoption.screen.draft.record.record:
- class DraftRecord(BaseModel): VERSION_MIN: ClassVar[int] = 1; version: int = 1 (None becomes VERSION_MIN; an int of at least VERSION_MIN); entries: List[DraftEntry] = [] (None becomes [])
  - @model_validator(mode="after") def validate_unique_entries(self) -> DraftRecord: raises SEDraftRecordDuplicateEntry when two entries share (interface, route)
  - def entry(self, interface: str, route: str) -> Optional[DraftEntry]
  - def with_entry(self, entry: DraftEntry) -> DraftRecord: a copy in which the entry with the same (interface, route) is replaced, or the entry is added, with the entries sorted by (interface, route)
hscaffold.model.module.adoption.screen.draft.record.exception (from draft_record_exceptions.py):
- SEInvalidDraftRecordException(SEInvalidModelException), then SEDraftRecordDuplicateEntry, SEDraftRecordInvalidEntries, SEDraftRecordInvalidVersion

SEInvalidModelException is imported from hscaffold.core.exception.

### <a id="k10"></a>K10: SpecCoverageFile.cover fills the covered-by cell of a screen row

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K19](#k19), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/coverage/file/file.py`

**Done when:** `uv run pytest tests/module/spec/coverage -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/spec/coverage/file/file.py` is clean.

**Brief:**

Add the public method cover to SpecCoverageFile in src/hscaffold/module/spec/coverage/file/file.py, as the interface below says, until the tests that K02 added to tests/module/spec/coverage/file/test_file.py pass. This class is the only one that reads and writes a coverage file (AGENT.md: one class per entity), which is why the drawing fills Covered by through it. Reuse its parsing (_read, _parse, _cells, _escape) and write through its TextFile, so that every other byte of the file stays the same and an unchanged file is not touched.

Specifications applied: E-F4-03 Coverage row (docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md), UC-F10-08 step 6 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), NFR-REL-01 (docs/specs/05-non-functional/reliability-and-repeatability.md).

Rules: AGENT.md file shape (the method goes under "Publicly Exposed Methods", sync before async), logging (DEBUG for decisions, INFO for what was written, ERROR before a raise), and a Google docstring with Args, Returns and Raises.

Interface (the tests and the code meet on it): hscaffold.module.spec.coverage.file.file.SpecCoverageFile is an existing class. Its constructor is unchanged: SpecCoverageFile(root: Path, folder: str, owner: str, logger: Optional[Logger] = None), where folder is the retro-specs folder relative to the root. It gets one new public method:
- def cover(self, kind: CodeItemKind, item: str, page_id: str) -> bool
  It writes page_id (a specification ID such as "S-F1-01") into the Covered by cell of the row with that kind and item when the cell is empty, and leaves every other byte of the file unchanged.
  Returns: True when the file was written. False when the file does not exist, has no such row, or its cell is not empty (already page_id, or anything a person wrote, which is never overwritten).
  Raises: SESpecCoverageUnreadable (from hscaffold.module.spec.exception) when the file exists but cannot be read or parsed.
CodeItemKind comes from hscaffold.model.extension.pack.enums. The screen rows of T7.08 are kind CodeItemKind.SCREEN with item "&lt;route> (Proposed)" (ScreenCoverage.PROPOSED = " (Proposed)" in hscaffold.module.adoption.screen.coverage.coverage).

### <a id="k11"></a>K11: Drawing errors, DrawingSource and DraftRecordFile

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K09](#k09) | [K13](#k13), [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/screen/spec/__init__.py`
- `src/hscaffold/module/adoption/screen/spec/exception/__init__.py`
- `src/hscaffold/module/adoption/screen/spec/exception/drawing_errors.py`
- `src/hscaffold/module/adoption/screen/spec/source/__init__.py`
- `src/hscaffold/module/adoption/screen/spec/source/source.py`
- `src/hscaffold/module/adoption/screen/spec/record/__init__.py`
- `src/hscaffold/module/adoption/screen/spec/record/record.py`

**Done when:** `uv run pytest tests/module/adoption/screen/spec/exception tests/module/adoption/screen/spec/source tests/module/adoption/screen/spec/record -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/adoption/screen/spec` is clean.

**Brief:**

Create the package src/hscaffold/module/adoption/screen/spec/ with its error family, DrawingSource and DraftRecordFile, exactly as the interface below says, until tests/module/adoption/screen/spec/exception, source and record (written by K03) pass. The brief part of the interface belongs to K12: do not write it here.

Model the code on the existing classes:
- the errors on src/hscaffold/module/adoption/screen/exception/screen_errors.py;
- DrawingSource on src/hscaffold/module/adoption/capture/source/source.py, which it subclasses. Find the retro-specs folder the way src/hscaffold/module/adoption/screen/step/step.py does. Read the inventory with ScreenInventoryFile and the manifest with ScreenshotManifestFile (src/hscaffold/module/spec/screenshot/manifest/manifest.py), where the capture step of T7.09 writes it;
- DraftRecordFile on ScreenInventoryFile (src/hscaffold/module/adoption/screen/inventory/inventory.py), with TextFile.replace_text so that the same record gives the same bytes and an unchanged file is not touched.

Specifications applied: UC-F10-08 steps 2-3 and error flow 2a (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), E-F10-04 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md), the gui and specs sections of docs/technical/configuration.md, NFR-REL-01 and NFR-REL-07 (docs/specs/05-non-functional/reliability-and-repeatability.md), NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md).

Rules: AGENT.md (one class per file, the exceptions grouped in drawing_errors.py and re-exported with a sorted __all__, a logger stored by each class and never passed, ERROR logged before each raise, messages one sentence per line, open files with encoding="utf-8", Google docstrings), and the layers of D54: module may import engine, extension, core and model.

Interface (the tests and the code meet on it): Errors: hscaffold.module.adoption.screen.spec.exception re-exports, with a sorted __all__, the classes of drawing_errors.py:
- class SEDrawingError(SEScreenError), with SEScreenError from hscaffold.module.adoption.screen.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
- class SEDrawingAgentFailedError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE: the agent failed, timed out, did not finish or answered no page
- class SEDrawingInputMissingError(SEDrawingError); EXIT_CODE = ExitCode.USAGE (2): no inventory or no screenshots
- class SEDrawingRecordUnreadableError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE
- class SEDrawingWriteRefusedError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE: a file of the project changed while the read-only agent ran
Each is built as SEXxx(cause: str, action: str), like every SEError of the engine, and exposes .cause and .action. ExitCode comes from hscaffold.core.exception.enums.

hscaffold.module.adoption.screen.spec.source.source:
- class DrawingSource(CaptureSource), with CaptureSource from hscaffold.module.adoption.capture.source.source. It inherits interfaces() -> List[InterfaceConfig] ([] when gui is not declared), settings(), folder() (the screenshots folder, relative to the root), accounts(), base_url() and targets().
  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
  - def config(self) -> HarnessConfig: the validated harness.yaml of the root
  - def specs_folder(self) -> str: specs.folder of harness.yaml, else SpecFlow.DEFAULT_FOLDER, in POSIX form
  - def retro_folder(self) -> str: the retro-specs folder in which the screen step (T7.08) writes screen-inventory.json and the coverage files, in POSIX form
  - def inventory(self) -> ScreenInventory: raises SEDrawingInputMissingError when ScreenInventoryFile(root, retro_folder()).read() is None, its action naming the step that finds the screens (hscaffold adopt)
  - def manifest_entries(self) -> List[ScreenshotEntry]: the entries of the screenshots manifest (ScreenshotManifestFile, gui-manifest.json in folder()) written by the capture step (T7.09). Raises SEDrawingInputMissingError when the manifest is missing or holds no entry, its action naming the capture step
  - def entries_of(self, screen: FoundScreen, entries: Sequence[ScreenshotEntry]) -> List[ScreenshotEntry]: the entries whose route equals screen.route, sorted by path

hscaffold.module.adoption.screen.spec.record.record:
- class DraftRecordFile
  - NAME: ClassVar[str] = "screen-drawing.json"; INDENT_SPACES: ClassVar[int] = 2
  - def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None, where folder is the retro-specs folder relative to the root
  - @property def path(self) -> Path: root / folder / NAME
  - def read(self) -> DraftRecord: an empty DraftRecord when the file does not exist. Raises SEDrawingRecordUnreadableError when the file cannot be read or validated
  - def write(self, record: DraftRecord) -> bool: JSON with sort_keys=True, INDENT_SPACES and a final line feed, the entries sorted by (interface, route). Returns True when written, False when the file already held the same text. Raises SEDrawingRecordUnreadableError when the file cannot be written
  - def digest(self, paths: Sequence[Path], template: str) -> str: "sha256:" plus the hex SHA-256 of the bytes of each path in the given order, then of the UTF-8 template text. A missing path counts as no bytes

hscaffold.module.adoption.screen.spec.brief.brief:
- class DrawingBrief
  - TEMPLATE: ClassVar[str] = "adoption/screen/brief.md", below AppConfigFile().templates(), that is src/hscaffold/conf/templates/adoption/screen/brief.md
  - ANSWER_KEY: ClassVar[str] = "page"
  - def __init__(self, logger: Optional[Logger] = None) -> None
  - def drawing_brief(self, screen: FoundScreen, files: Sequence[str], screenshots: Sequence[str], template: str) -> str: the template filled through TemplateRenderer with the route, the interface, the files (root-relative POSIX, one per line), the states of the screen, the screenshots (root-relative POSIX, one per line), the text of the screen page template, the answer key, the mark "(Proposed)" and the source syntax. It names files and never copies their contents. Raises SETemplateVariableMissing when a placeholder has no value
  - def retry_brief(self, brief: str, findings: Sequence[DraftFinding]) -> str: the brief followed by one line per finding, "Line &lt;line>: &lt;cause value>: &lt;statement>"

Statement syntax (BR-F10-05, UC-F10-08 step 4): a drawn statement holds the mark "(Proposed)" and one source, either "Source: `<path>#L<line>`" for a code file and its line or "Source: `<path>`" for a screenshot. The path is root-relative with forward slashes.

Models used: DraftRecord and DraftEntry (hscaffold.model.module.adoption.screen.draft.record.record and record.entry.entry), DraftFinding (hscaffold.model.module.adoption.screen.draft.finding.finding), ScreenInventory and FoundScreen (hscaffold.model.module.adoption.screen.inventory.inventory and found.found), ScreenshotEntry (hscaffold.model.module.spec.screenshot.manifest.entry.entry).

### <a id="k12"></a>K12: DrawingBrief and the brief template of the drawing agent

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K09](#k09) | [K15](#k15), [K19](#k19), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/screen/spec/brief/__init__.py`
- `src/hscaffold/module/adoption/screen/spec/brief/brief.py`
- `src/hscaffold/conf/templates/adoption/screen/brief.md`

**Done when:** `uv run pytest tests/module/adoption/screen/spec/brief -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/adoption/screen/spec/brief` is clean.

**Brief:**

Write DrawingBrief and its template, src/hscaffold/conf/templates/adoption/screen/brief.md, as the brief part of the interface below says, until tests/module/adoption/screen/spec/brief (written by K03) passes. Model them on MockupGeneration.brief (src/hscaffold/module/spec/mockup/generation/generation.py) and its template src/hscaffold/conf/templates/spec/mockup/brief.md, which also asks a read-only agent for one JSON object. The renderer knows kebab-case names only, and the template holds no icon.

The template tells the agent the following (UC-F10-08 step 4 and AI involvement):
- It reads only the files and screenshots listed and the screen page template given, and writes nothing.
- It answers one JSON object whose key "page" holds the Markdown of the page's sections, from the first "## " heading on: the sections of the template, in order and none blank. These cover the purpose, the personas the accounts show, the fields and columns, the actions, and one States row per state reached.
- Every statement is marked "(Proposed)" and followed by "Source: `<path>#L<line>`" or "Source: `<screenshot path>`".
- It writes only what the code and the screenshots show, never what the application should do (BR-F4-04), never removes a mark, and never confirms a page (BR-F10-05).
The package __init__.py of screen/spec/ belongs to K11: do not create it.

Specifications applied: UC-F10-08 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-05 and BR-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/), BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), REQ-T06-02 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), NFR-SEC-02 and NFR-SEC-08 (docs/specs/05-non-functional/security.md): the brief names files and never copies their contents.

Rules: AGENT.md and D38 (Markdown only in conf/templates/&lt;owner>/, kebab-case placeholder names, British English, no em dash).

Interface (the tests and the code meet on it): Errors: hscaffold.module.adoption.screen.spec.exception re-exports, with a sorted __all__, the classes of drawing_errors.py:
- class SEDrawingError(SEScreenError), with SEScreenError from hscaffold.module.adoption.screen.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
- class SEDrawingAgentFailedError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE: the agent failed, timed out, did not finish or answered no page
- class SEDrawingInputMissingError(SEDrawingError); EXIT_CODE = ExitCode.USAGE (2): no inventory or no screenshots
- class SEDrawingRecordUnreadableError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE
- class SEDrawingWriteRefusedError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE: a file of the project changed while the read-only agent ran
Each is built as SEXxx(cause: str, action: str), like every SEError of the engine, and exposes .cause and .action. ExitCode comes from hscaffold.core.exception.enums.

hscaffold.module.adoption.screen.spec.source.source:
- class DrawingSource(CaptureSource), with CaptureSource from hscaffold.module.adoption.capture.source.source. It inherits interfaces() -> List[InterfaceConfig] ([] when gui is not declared), settings(), folder() (the screenshots folder, relative to the root), accounts(), base_url() and targets().
  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
  - def config(self) -> HarnessConfig: the validated harness.yaml of the root
  - def specs_folder(self) -> str: specs.folder of harness.yaml, else SpecFlow.DEFAULT_FOLDER, in POSIX form
  - def retro_folder(self) -> str: the retro-specs folder in which the screen step (T7.08) writes screen-inventory.json and the coverage files, in POSIX form
  - def inventory(self) -> ScreenInventory: raises SEDrawingInputMissingError when ScreenInventoryFile(root, retro_folder()).read() is None, its action naming the step that finds the screens (hscaffold adopt)
  - def manifest_entries(self) -> List[ScreenshotEntry]: the entries of the screenshots manifest (ScreenshotManifestFile, gui-manifest.json in folder()) written by the capture step (T7.09). Raises SEDrawingInputMissingError when the manifest is missing or holds no entry, its action naming the capture step
  - def entries_of(self, screen: FoundScreen, entries: Sequence[ScreenshotEntry]) -> List[ScreenshotEntry]: the entries whose route equals screen.route, sorted by path

hscaffold.module.adoption.screen.spec.record.record:
- class DraftRecordFile
  - NAME: ClassVar[str] = "screen-drawing.json"; INDENT_SPACES: ClassVar[int] = 2
  - def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None, where folder is the retro-specs folder relative to the root
  - @property def path(self) -> Path: root / folder / NAME
  - def read(self) -> DraftRecord: an empty DraftRecord when the file does not exist. Raises SEDrawingRecordUnreadableError when the file cannot be read or validated
  - def write(self, record: DraftRecord) -> bool: JSON with sort_keys=True, INDENT_SPACES and a final line feed, the entries sorted by (interface, route). Returns True when written, False when the file already held the same text. Raises SEDrawingRecordUnreadableError when the file cannot be written
  - def digest(self, paths: Sequence[Path], template: str) -> str: "sha256:" plus the hex SHA-256 of the bytes of each path in the given order, then of the UTF-8 template text. A missing path counts as no bytes

hscaffold.module.adoption.screen.spec.brief.brief:
- class DrawingBrief
  - TEMPLATE: ClassVar[str] = "adoption/screen/brief.md", below AppConfigFile().templates(), that is src/hscaffold/conf/templates/adoption/screen/brief.md
  - ANSWER_KEY: ClassVar[str] = "page"
  - def __init__(self, logger: Optional[Logger] = None) -> None
  - def drawing_brief(self, screen: FoundScreen, files: Sequence[str], screenshots: Sequence[str], template: str) -> str: the template filled through TemplateRenderer with the route, the interface, the files (root-relative POSIX, one per line), the states of the screen, the screenshots (root-relative POSIX, one per line), the text of the screen page template, the answer key, the mark "(Proposed)" and the source syntax. It names files and never copies their contents. Raises SETemplateVariableMissing when a placeholder has no value
  - def retry_brief(self, brief: str, findings: Sequence[DraftFinding]) -> str: the brief followed by one line per finding, "Line &lt;line>: &lt;cause value>: &lt;statement>"

Statement syntax (BR-F10-05, UC-F10-08 step 4): a drawn statement holds the mark "(Proposed)" and one source, either "Source: `<path>#L<line>`" for a code file and its line or "Source: `<path>`" for a screenshot. The path is root-relative with forward slashes.

Models used: DraftRecord and DraftEntry (hscaffold.model.module.adoption.screen.draft.record.record and record.entry.entry), DraftFinding (hscaffold.model.module.adoption.screen.draft.finding.finding), ScreenInventory and FoundScreen (hscaffold.model.module.adoption.screen.inventory.inventory and found.found), ScreenshotEntry (hscaffold.model.module.spec.screenshot.manifest.entry.entry).

### <a id="k13"></a>K13: DrawnPage: statements, waiting marks, skeleton body and page assembly

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K11](#k11) | [K14](#k14), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/screen/spec/page/__init__.py`
- `src/hscaffold/module/adoption/screen/spec/page/page.py`

**Done when:** `uv run pytest tests/module/adoption/screen/spec/page -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/adoption/screen/spec/page` is clean.

**Brief:**

Write DrawnPage, exactly as the interface below says, until tests/module/adoption/screen/spec/page (written by K04) passes. DrawnPage is the one place where the statement syntax of a drawn page is parsed, and DraftCheck (K14) and ScreenDrawing (K16) reuse it.

How to build it:
- Read the shipped gui-screen template (spec-screen-templates in src/hscaffold/conf/app.yaml, rendered by SpecScreenTemplate in src/hscaffold/module/spec/screen/screen.py) to see the layout of its States table.
- Build the status line with the icons class that SpecPageTemplate.status uses (src/hscaffold/module/spec/page/template/template.py), taking the 🔄 icon of the proposed status followed by "drawn from the code".
- assemble must keep what SpecPageTemplate.page builds around the body.
- skeleton_body must give a body that passes DraftCheck and SpecCheck.

Specifications applied: UC-F10-08 postconditions, step 4, alternative flows 3a and 4a and error flow 3b (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), BR-F4-03 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), E-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md).

Rules: AGENT.md (one class, constants as ClassVar under Attributes, a logger stored by the class, DEBUG for decisions, no module-level code, Google docstrings, British English).

Interface (the tests and the code meet on it): Statement syntax (BR-F10-05, UC-F10-08 step 4): the body of a page runs from its first "## " heading to the line before its closing "---" rule, or to the end. A statement is a non-blank line of the body, outside code fences, that is not a heading, not a table header row (the row followed by a separator), not a table separator row ("| --- |") and not an HTML comment. A drawn statement holds the mark "(Proposed)" and one source, either "Source: `<path>#L<line>`" for a code file and its line or "Source: `<path>`" for a screenshot. The path is root-relative with forward slashes.

hscaffold.module.adoption.screen.spec.page.page:
- class DrawnPage
  - MARK: ClassVar[str] = "(Proposed)"
  - SOURCE_PATTERN: ClassVar[str] = r"Source: `(?P<path>[^`#]+)(?:#L(?P&lt;line>[0-9]+))?`"
  - STATUS_WORD: ClassVar[str] = "drawn from the code"
  - PROPOSAL_SUFFIX: ClassVar[str] = ".proposal.md"
  - STATES_HEADING: ClassVar[str] = "## States"
  - def __init__(self, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None, where DocumentIcons is the icon class that SpecFolder and SpecPageTemplate use, and a new one is made when None
  - def status_line(self) -> str: "**Status:** 🔄 drawn from the code", with the 🔄 icon of the proposed status, then STATUS_WORD
  - def body_of(self, text: str) -> str: the body as defined above
  - def statement_lines(self, text: str) -> List[Tuple[int, str]]: the 1-based line within text and the stripped line of every statement of text
  - def state_rows(self, text: str) -> List[Tuple[int, str]]: the 1-based line and the stripped first cell of every data row of the table under STATES_HEADING
  - def waiting_count(self, text: str) -> int: the number of statements that still hold MARK
  - def statement_line(self, statement: str, source: str) -> str: "<statement> (Proposed). Source: `&lt;source>`", with the statement's final full stop left out
  - def skeleton_body(self, template: str, screen: FoundScreen, screenshots: Sequence[ScreenshotEntry]) -> str: a body with every "## " section of the template, in order and none blank, drawn from the inventory only (the route, its file and its states). Every line is a statement made with statement_line(), sourced to "&lt;screen.file>#L&lt;screen.line>", or for a state to the screenshot of that state when there is one. There is one States row per state of the screen
  - def assemble(self, created: str, body: str) -> str: the page text created by SpecPageCreation, with its "**Status:**" line replaced by status_line() and its template sections replaced by body. The breadcrumb, the heading, the closing "---" rule and the footer are kept
  - def proposal_of(self, page: Path) -> Path: "&lt;page stem>.proposal.md" beside the page

Models used: FoundScreen (hscaffold.model.module.adoption.screen.found.found) and ScreenshotEntry (hscaffold.model.module.spec.screenshot.manifest.entry.entry).

### <a id="k15"></a>K15: DrawingAgent: one read-only agent run per screen, with writes refused

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K11](#k11), [K12](#k12) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/screen/spec/agent/__init__.py`
- `src/hscaffold/module/adoption/screen/spec/agent/agent.py`

**Done when:** `uv run pytest tests/module/adoption/screen/spec/agent -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/adoption/screen/spec/agent` is clean.

**Brief:**

Write DrawingAgent, exactly as the interface below says, until tests/module/adoption/screen/spec/agent (written by K06) passes. Model it on MockupGeneration.tool_for and generate (src/hscaffold/module/spec/mockup/generation/generation.py): build the request through AgentRunRequestBuilder with the read-only tools, run it through AgentRunFactory (never the AgentRun constructor), and read the structured answer.

Take a snapshot of the project's files before and after the run: their root-relative POSIX path with (size, mtime_ns), skipping IGNORED. Any file changed, added or removed fails the run with SEDrawingWriteRefusedError, before the answer is used, so the engine writes nothing (UC-F10-08 error flow 4b, acceptance criterion 4). Never log the brief, the prompt or the answer: log only the task ID, the adapter ID and the status.

Specifications applied: REQ-T06-02 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), UC-F10-08 step 3 and error flow 4b (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), NFR-SEC-02 and NFR-SEC-05 (docs/specs/05-non-functional/security.md), NFR-PLAT-01 (docs/specs/05-non-functional/platforms.md).

Rules: AGENT.md (lifecycle: the run is built by its factory, async methods after sync ones, ERROR logged before each raise, the cause kept with raise ... from error, catch specific types).

Interface (the tests and the code meet on it): hscaffold.module.adoption.screen.spec.agent.agent:
- class DrawingAgent
  - TIMEOUT_S: ClassVar[int] = 1800
  - IGNORED: ClassVar[Tuple[str, ...]] = (".git",)
  - def __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None, with AiToolAdapter from hscaffold.extension.adapter.ai.tool and AdapterLookup from hscaffold.extension.adapter.lookup.lookup
  - def drawing_tool(self, config: HarnessConfig) -> Optional[AiToolAdapter]: the adapter given, else the first of AdapterLookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT), else None
  - async def draw(self, adapter: AiToolAdapter, task_id: str, brief: str) -> str: builds the request with AgentRunRequestBuilder().build(task_id, AgentKind.TICKET_WRITER, brief, str(root), TIMEOUT_S), with its tools replaced by list(AgentRunRequestBuilder.READ_ONLY_TOOLS). It records (size, mtime_ns) of every file below the root, but those under IGNORED, before and after the run, and runs AgentRunFactory(adapter, request).create().execute(). It returns the stripped string of the structured answer under DrawingBrief.ANSWER_KEY ("page").
    Raises SEDrawingWriteRefusedError when any file changed, appeared or vanished during the run, before the answer is read. Its cause names the first such path, root-relative POSIX.
    Raises SEDrawingAgentFailedError when the run raises SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable, ends with a status other than AgentStatus.DONE, or answers no non-empty string under "page".
  The brief, the prompt and the answer are never logged.
The errors come from hscaffold.module.adoption.screen.spec.exception: SEDrawingAgentFailedError and SEDrawingWriteRefusedError, both subclasses of SEDrawingError(SEScreenError), built as (cause, action). AgentRunRequestBuilder is in hscaffold.engine.orchestrator.run.agent.request and AgentRunFactory in hscaffold.engine.orchestrator.run.agent.factory.factory. AgentKind and AgentStatus come from hscaffold.model.extension.adapter.ai.run.enums. DrawingBrief.ANSWER_KEY = "page" (hscaffold.module.adoption.screen.spec.brief.brief).

### <a id="k19"></a>K19: READMEs of the specification module and of conf for covered-by and the brief template

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K10](#k10), [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/README.md`
- `src/hscaffold/conf/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.

**Brief:**

Update two READMEs for T7.10, following the readme skill (.claude/skills/readme/) and TKT-29. Draw no graph and do not touch any .graphify/ folder.
- src/hscaffold/module/spec/README.md: document the new SpecCoverageFile.cover in the coverage part. It fills an empty Covered by cell with a page ID, never overwrites what a person wrote, and leaves the rest of the file unchanged. Say that the screen drawing of module/adoption/screen/spec/ uses it.
- src/hscaffold/conf/README.md: add a row for templates/adoption/screen/brief.md to the templates table. It is the brief of the read-only agent that draws a screen page from the route's files and the screenshots, answering one JSON object under "page", and is read by module/adoption/screen/spec/brief/brief.py.

Link E-F4-03 (docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md), UC-F10-08 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md) and REQ-T06-02 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md) with paths relative to each README. Write in British English with no em dash.

### <a id="k14"></a>K14: DraftCheck: the engine checks sections, marks, sources and states

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K09](#k09), [K13](#k13) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/screen/spec/check/__init__.py`
- `src/hscaffold/module/adoption/screen/spec/check/check.py`

**Done when:** `uv run pytest tests/module/adoption/screen/spec/check -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/adoption/screen/spec/check` is clean.

**Brief:**

Write DraftCheck, exactly as the interface below says, until tests/module/adoption/screen/spec/check (written by K05) passes. It is the engine's check, not the agent's (UC-F10-08, AI involvement).

How to build it:
- Parse statements and States rows with DrawnPage (statement_lines, state_rows, MARK, SOURCE_PATTERN, src/hscaffold/module/adoption/screen/spec/page/page.py), never with a second parser.
- List the template's sections with SpecPageTemplate.sections (src/hscaffold/module/spec/page/template/template.py).
- Resolve a source path against the root and refuse anything that leaves it (NFR-SEC-05). Count a file's lines by reading it as UTF-8 with encoding="utf-8"; an unreadable file is a MISSING_SOURCE.
- The check never writes.

Specifications applied: UC-F10-08 step 5 and error flows 5a and 5b (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), BR-F4-03 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), E-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), NFR-SEC-05 (docs/specs/05-non-functional/security.md).

Rules: AGENT.md (logging levels, WARNING for a refused statement, Google docstrings).

Interface (the tests and the code meet on it): Statement syntax (BR-F10-05, UC-F10-08 step 4): the body of a page runs from its first "## " heading to the line before its closing "---" rule, or to the end. A statement is a non-blank line of the body, outside code fences, that is not a heading, not a table header row (the row followed by a separator), not a table separator row ("| --- |") and not an HTML comment. A drawn statement holds the mark "(Proposed)" and one source, either "Source: `<path>#L<line>`" for a code file and its line or "Source: `<path>`" for a screenshot. The path is root-relative with forward slashes. The States section is "## States", and the first cell of each of its data rows is the state.

hscaffold.module.adoption.screen.spec.check.check:
- class DraftCheck
  - def __init__(self, root: Path, page: Optional[DrawnPage] = None, template: Optional[SpecPageTemplate] = None, logger: Optional[Logger] = None) -> None, with DrawnPage from hscaffold.module.adoption.screen.spec.page.page and SpecPageTemplate from hscaffold.module.spec.page.template.template, new ones when None
  - def section_problems(self, body: str, template: str) -> List[DraftFinding]: one DraftCause.SECTION finding per "## " section of the template that is missing, out of order or blank in the body, and per extra "## " section of the body. Its line is the heading's line in the body, else 1, and its statement is the heading
  - def source_problems(self, body: str) -> List[DraftFinding]: DraftCause.NO_MARK for a statement without "(Proposed)"; DraftCause.NO_SOURCE for one without a source; DraftCause.MISSING_SOURCE for one whose path is absolute, holds a backslash or a ".." segment, is not a file below the root, or whose #L&lt;line> is past the end of the file
  - def state_problems(self, body: str, states: Sequence[str]) -> List[DraftFinding]: DraftCause.UNKNOWN_STATE for each States row whose state is not in states
  - def problems(self, body: str, template: str, states: Sequence[str]) -> List[DraftFinding]: the findings of all three, sorted by line then cause value. Empty when the draft may be written
  Lines are 1-based within body. The check only reads files and never writes.

Models used: DraftFinding (hscaffold.model.module.adoption.screen.draft.finding.finding: line: int, statement: str, cause: DraftCause) and DraftCause (hscaffold.model.module.adoption.screen.draft.enums: MISSING_SOURCE, NO_MARK, NO_SOURCE, SECTION, UNKNOWN_STATE).

### <a id="k16"></a>K16: ScreenDrawing and DrawingReport: one page per screen, coverage and counts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K07](#k07), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | [K17](#k17), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/screen/spec/drawing/__init__.py`
- `src/hscaffold/module/adoption/screen/spec/drawing/drawing.py`
- `src/hscaffold/module/adoption/screen/spec/report/__init__.py`
- `src/hscaffold/module/adoption/screen/spec/report/report.py`

**Done when:** `uv run pytest tests/module/adoption/screen/spec -n 2`, `uv run pytest tests/module/spec/coverage -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/adoption/screen/spec` is clean.

**Brief:**

Write ScreenDrawing, which orchestrates the drawing, and DrawingReport, the S-F10-01 counts, exactly as the interface below says, until tests/module/adoption/screen/spec/drawing and tests/module/adoption/screen/spec/report (written by K07) pass.

How to build it:
- Compose the classes of K10 to K15: DrawingSource, DraftRecordFile, DrawingBrief, DrawingAgent, DrawnPage, DraftCheck and SpecCoverageFile.cover.
- Use the existing SpecPageCreation (src/hscaffold/module/spec/page/creation.py) to create each new page with its next free ID, README Contents row, navigation and ID record under the ID lock. Then replace its text with DrawnPage.assemble through TextFile.
- Get the gui-screen template text with SpecScreenTemplate.kind_for and text, as SpecPageCreation._page_texts does.
- ScreenCoverage (src/hscaffold/module/adoption/screen/coverage/coverage.py) gives the owner of each screen's coverage row through items().
- Draw every screen before writing anything, so that a write refused by the agent leaves every folder unchanged (acceptance criterion 4).
- A refused page writes nothing and is printed with its named statements (NFR-REL-07).
- A screen already recorded with the same digest touches no file (NFR-REL-01).
- A changed screen gets its draft as the .proposal.md beside the page and never changes a confirmed statement (acceptance criterion 5).
- Read the report's wording from S-F10-01 and print through TerminalConsole.line with LineKind, as ApplicationCaptureReport does (src/hscaffold/module/adoption/capture/report/report.py).

Specifications applied: UC-F10-08 with its main, alternative and error flows (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), FL-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md), BR-F10-01, BR-F10-05 and BR-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/), BR-F4-03 and BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/), E-F4-03 (docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md), S-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md), REQ-T06-02 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md), D28 (docs/specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md), and NFR-REL-01, NFR-REL-07, NFR-SEC-02, NFR-SEC-05, NFR-PLAT-01 and NFR-PLAT-03 (docs/specs/05-non-functional/).

Rules: AGENT.md (no logic in data, match/case on DraftOutcome, a logger per class and never passed, no secret or page text logged, async after sync, Google docstrings). Do not change the files of K10 to K15: report a gap in them through blocked_by.

Interface (the tests and the code meet on it): hscaffold.module.adoption.screen.spec.drawing.drawing:
- class ScreenDrawing
  - TITLE: ClassVar[str] = "{interface} screen {route}": the title of a new page, given to SpecPageCreation
  - TASK_PREFIX: ClassVar[str] = "screen-spec-"
  - RETRIES: ClassVar[int] = 1
  - results: List[DraftResult]: one per screen of the inventory, in inventory order, empty until draw_screens returns
  - def __init__(self, root: Path, console: TerminalConsole, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None
  - def owner_of(self, interface: InterfaceConfig) -> Optional[str]: interface.screens_owner when it matches SpecPageCreation.OWNER_PATTERN, else None
  - async def draw_screens(self) -> ExitCode
Behaviour of draw_screens:
  1. When no graphical interface is declared, it returns ExitCode.SUCCESS, writes nothing and leaves results empty (BR-F10-01).
  2. When there is no inventory or no screenshots (SEDrawingInputMissingError from DrawingSource), it prints the cause (LineKind.FAILED) and the action (LineKind.NEXT_STEP), writes nothing and returns ExitCode.USAGE (2).
  3. For each screen: owner None gives DraftOutcome.UNOWNED. When the DraftRecord entry has the same digest (DraftRecordFile.digest of the route file, the screenshots and the template) and the same skeleton flag, and the page exists, the outcome is UNCHANGED, waiting_items is counted from the page and no file is touched. Otherwise the body is either the skeleton (DrawnPage.skeleton_body, when no AI tool is configured) or the agent's draft (DrawingBrief.drawing_brief, then DrawingAgent.draw with task ID TASK_PREFIX plus the slug of the interface and route). The body is checked by DraftCheck.problems against the gui-screen template and the screen's states plus the states of its screenshots. A draft with problems is retried RETRIES time with DrawingBrief.retry_brief, then it is REFUSED with its findings. An SEDrawingAgentFailedError makes the screen REFUSED.
  4. SEDrawingWriteRefusedError: it prints the error, writes nothing at all and returns ExitCode.FAILURE.
  5. Writes happen only after every screen is drawn. A new page is created through SpecPageCreation.create_all([SpecPageRequest(kind="s", owner=owner, title=TITLE)]), then replaced by DrawnPage.assemble(created, body). Its outcome is WRITTEN, or SKELETON when no AI tool is configured. A screen that already has a record entry gets its new draft written to DrawnPage.proposal_of(page) and the page is left untouched (PROPOSAL). The record entry is saved with DraftRecordFile.write. ScreenCoverage(root, retro).write(inventory, interfaces) adds any missing screen row, then SpecCoverageFile(root, retro, owner).cover(CodeItemKind.SCREEN, route + ScreenCoverage.PROPOSED, page_id) fills Covered by.
  6. It calls DrawingReport(console).print_results(results, agent_needed=&lt;no AI tool>), then returns ExitCode.FAILURE when a page was refused, else ExitCode.SUCCESS.

hscaffold.module.adoption.screen.spec.report.report:
- class DrawingReport
  - LABELS: ClassVar[Dict[DraftOutcome, str]]: one label per outcome
  - AGENT_NEEDED: ClassVar[str] = "An AI coding tool is needed to draw the rest of each page."
  - def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
  - def result_line(self, result: DraftResult) -> str: the label of the outcome, the route, the page when there is one, and for a refused page each finding as "line &lt;n>: &lt;statement>"
  - def counts_line(self, results: Sequence[DraftResult]) -> str: "&lt;n> pages written, &lt;n> refused, &lt;n> statements waiting for confirmation.", where written counts WRITTEN, SKELETON and PROPOSAL, refused counts REFUSED, and waiting sums DraftResult.waiting_items
  - def print_results(self, results: Sequence[DraftResult], agent_needed: bool) -> None: one console line per result, then the counts line, then AGENT_NEEDED (LineKind.NEXT_STEP) when agent_needed

Statement syntax: a drawn statement holds "(Proposed)" and "Source: `<path>#L<line>`" or "Source: `<path>`", with a root-relative forward-slash path.
Models: DraftResult (hscaffold.model.module.adoption.screen.draft.result.result: interface, route, outcome, page, waiting_items, findings), DraftOutcome (hscaffold.model.module.adoption.screen.draft.enums: PROPOSAL, REFUSED, SKELETON, UNCHANGED, UNOWNED, WRITTEN). TerminalConsole comes from hscaffold.core.terminal.output.console.console, LineKind from hscaffold.core.terminal.output.theme.enums and ExitCode from hscaffold.core.exception.enums.

### <a id="k17"></a>K17: The draw stage of adopt and its step AdoptDrawStep

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K08](#k08), [K16](#k16) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/adoption/step/enums.py`
- `src/hscaffold/module/adoption/draw/__init__.py`
- `src/hscaffold/module/adoption/draw/step/__init__.py`
- `src/hscaffold/module/adoption/draw/step/step.py`

**Done when:** `uv run pytest tests/model/module/adoption/step tests/module/adoption/draw -n 2`, `uv run pytest tests/module/adoption -n 2`, `uv run pytest tests/model/module/adoption -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/adoption/draw src/hscaffold/model/module/adoption/step` is clean.

**Brief:**

Add the member DRAW = "draw" to AdoptStage, right after CAPTURE and before IMPORTER, with its Attributes line. Keep the other members, their order and the Notes, adding a note that DRAW follows CAPTURE because it draws from the screenshots. Then write AdoptDrawStep in src/hscaffold/module/adoption/draw/step/step.py, so that AdoptStepRegistry finds it through its MODULE pattern with no change to the registry or the flow. The step is thin: it only calls ScreenDrawing and keeps its exit code and results. Model it on AdoptCaptureStep (src/hscaffold/module/adoption/capture/step/step.py). Make the tests of K08 pass without breaking the other adoption tests.

Specifications applied: UC-F10-08 trigger and error flow 2a (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), FL-F10-02 step 4 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), Repository layout (docs/specs/03-technical/repository-layout.md).

Rules: AGENT.md (lifecycle: a step is an AdoptStep, an AsyncRunnable, built by the step factory; a logger stored and never passed to super().__init__; Google docstrings).

Interface (the tests and the code meet on it): hscaffold.model.module.adoption.step.enums.AdoptStage gets a new member, DRAW = "draw", placed right after CAPTURE and before IMPORTER and documented under Attributes as "DRAW: Draw the screen specifications from the code and the screenshots." The other members and their order are unchanged.

hscaffold.module.adoption.draw.step.step:
- class AdoptDrawStep(AdoptStep), with AdoptStep from hscaffold.module.adoption.step.step
  - STAGE: ClassVar[AdoptStage] = AdoptStage.DRAW
  - results: List[DraftResult]: empty until perform ends
  - def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None
  - async def perform(self) -> None: sets self.exit_code to await ScreenDrawing(self.state.root, self.console).draw_screens() and copies the drawing's results into self.results
AdoptStepRegistry() finds AdoptDrawStep through its MODULE pattern (hscaffold.module.adoption.{stage}.step.step), with no change to the registry or the flow.
ScreenDrawing (hscaffold.module.adoption.screen.spec.drawing.drawing) returns ExitCode.SUCCESS and writes nothing when no gui is declared, and returns ExitCode.USAGE (2) after printing the step to run first when the screen inventory or the screenshots are missing.
AdoptState comes from hscaffold.model.module.adoption.state.state, Registry from hscaffold.extension.registry.registry, DraftResult from hscaffold.model.module.adoption.screen.draft.result.result and ExitCode from hscaffold.core.exception.enums.

### <a id="k18"></a>K18: READMEs of the adoption module and its models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K09](#k09), [K16](#k16), [K17](#k17) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/README.md`
- `src/hscaffold/model/module/adoption/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/adoption` print nothing.

**Brief:**

Update src/hscaffold/module/adoption/README.md and src/hscaffold/model/module/adoption/README.md for T7.10, following the readme skill (.claude/skills/readme/) and TKT-29. Draw no graph and do not touch any .graphify/ folder.

In module/adoption/README.md:
- Mark T7.10 as built in the status badge, the NOTE and the "What the roadmap delivers" table. The places are module/adoption/screen/spec/, model/module/adoption/screen/draft/ and module/adoption/draw/step/.
- Describe in "How it works", in prose, the draw step after the capture: the inputs (inventory and screenshots manifest, exit 2 when either is missing); the read-only agent and its brief; the engine's check of sections, marks, sources and states; the retry once; the skeleton without an AI tool; writing only after every screen is drawn; the proposal beside an already drawn page; the record screen-drawing.json; the coverage rows' Covered by; and the S-F10-01 counts.
- Update the Mermaid diagram and the Structure section.
In model/module/adoption/README.md, describe the draft models (DraftCause, DraftOutcome, DraftFinding, DraftResult, DraftRecord, DraftEntry) and the new AdoptStage.DRAW.

Link the specification pages by ID with paths relative to each README: UC-F10-08 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), FL-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md), BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), S-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md), REQ-T06-02 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md), D28 (docs/specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md). Write in British English with no em dash, and state only what the code does.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the draft models: causes, outcomes, findings, results, record and entries",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/adoption/screen/draft/test_enums.py",
      "tests/model/module/adoption/screen/draft/finding/test_finding.py",
      "tests/model/module/adoption/screen/draft/result/test_result.py",
      "tests/model/module/adoption/screen/draft/record/test_record.py",
      "tests/model/module/adoption/screen/draft/record/entry/test_entry.py"
    ],
    "brief": "Write the tests of the new Pydantic models of the screen drawing, before the code exists, against the interface below exactly.\n\nSpecifications applied: UC-F10-08 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), S-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md), NFR-PLAT-03 forward slashes (docs/specs/05-non-functional/platforms.md), NFR-REL-01 (docs/specs/05-non-functional/reliability-and-repeatability.md).\n\nWhat to write:\n- test_enums.py: one TestEnums class covering every member and value of DraftCause and DraftOutcome (kebab-case values, unique).\n- One Test<Model> class per model (DraftFinding, DraftResult, DraftRecord, DraftEntry), each with the six tests AGENT.md requires: test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip. Use pytest.mark.parametrize for the bad values and assert the specific SE exception of each field (a bool for an int, an empty or blank string, a route without a leading slash, a page with a backslash, a leading slash, a drive letter or a '..' segment, a digest not matching DIGEST_PATTERN, a negative waiting count, a line below 1).\n- DraftRecord: a duplicate (interface, route) raises SEDraftRecordDuplicateEntry; entry() finds an entry or gives None; with_entry() replaces the entry of the same screen, adds a new one, and keeps the entries sorted by (interface, route) without changing the original record (frozen). DraftRecord and DraftEntry round-trip through model_dump(mode=\"json\", by_alias=True) with kebab-case keys.\n\nRules: AGENT.md \"Tests\" (no __init__.py, one Test class per file, sentence names, no mocks), import exceptions from their exception package. The modules do not exist yet, so the tests fail at import until K09 lands.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.adoption.screen.draft. All models are Pydantic v2 BaseModel with model_config extra=\"forbid\" and frozen=True. DraftRecord and DraftEntry also use alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True and serialize_by_alias=True, as ScreenInventory does. Every field has Field(description=...) and a validate_<field> validator in mode=\"before\" that raises its own exception. None becomes the default where there is one. A bool is refused where an int is expected. Strings are stripped and an empty one is refused.\n\nhscaffold.model.module.adoption.screen.draft.enums (both @unique StrEnum, sorted by name):\n- class DraftCause(StrEnum): MISSING_SOURCE = \"missing-source\", NO_MARK = \"no-mark\", NO_SOURCE = \"no-source\", SECTION = \"section\", UNKNOWN_STATE = \"unknown-state\"\n- class DraftOutcome(StrEnum): PROPOSAL = \"proposal\", REFUSED = \"refused\", SKELETON = \"skeleton\", UNCHANGED = \"unchanged\", UNOWNED = \"unowned\", WRITTEN = \"written\"\n\nhscaffold.model.module.adoption.screen.draft.finding.finding:\n- class DraftFinding(BaseModel): LINE_MIN: ClassVar[int] = 1; line: int (an int of at least LINE_MIN); statement: str (non-empty, stripped); cause: DraftCause (a member or its value)\nhscaffold.model.module.adoption.screen.draft.finding.exception (re-exports with a sorted __all__, from draft_finding_exceptions.py):\n- SEInvalidDraftFindingException(SEInvalidModelException), then SEDraftFindingInvalidCause, SEDraftFindingInvalidLine, SEDraftFindingInvalidStatement, each subclassing SEInvalidDraftFindingException\n\nhscaffold.model.module.adoption.screen.draft.result.result:\n- class DraftResult(BaseModel): WAITING_ITEMS_MIN: ClassVar[int] = 0; interface: str (non-empty); route: str (starts with \"/\"); outcome: DraftOutcome; page: Optional[str] = None (a root-relative POSIX path: no backslash, no leading \"/\", no drive letter, no \"..\" segment); waiting_items: int = 0 (at least WAITING_ITEMS_MIN: the statements still marked \"(Proposed)\"); findings: List[DraftFinding] = [] (None becomes [])\nhscaffold.model.module.adoption.screen.draft.result.exception (from draft_result_exceptions.py):\n- SEInvalidDraftResultException(SEInvalidModelException), then SEDraftResultInvalidFindings, SEDraftResultInvalidInterface, SEDraftResultInvalidOutcome, SEDraftResultInvalidPage, SEDraftResultInvalidRoute, SEDraftResultInvalidWaitingItems\n\nhscaffold.model.module.adoption.screen.draft.record.entry.entry:\n- class DraftEntry(BaseModel): DIGEST_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"; interface: str (non-empty); route: str (starts with \"/\"); page: str (root-relative POSIX path under the same rule as DraftResult.page, ending with \".md\"); digest: str (matches DIGEST_PATTERN); skeleton: bool (a real bool only)\nhscaffold.model.module.adoption.screen.draft.record.entry.exception (from draft_entry_exceptions.py):\n- SEInvalidDraftEntryException(SEInvalidModelException), then SEDraftEntryInvalidDigest, SEDraftEntryInvalidInterface, SEDraftEntryInvalidPage, SEDraftEntryInvalidRoute, SEDraftEntryInvalidSkeleton\n\nhscaffold.model.module.adoption.screen.draft.record.record:\n- class DraftRecord(BaseModel): VERSION_MIN: ClassVar[int] = 1; version: int = 1 (None becomes VERSION_MIN; an int of at least VERSION_MIN); entries: List[DraftEntry] = [] (None becomes [])\n  - @model_validator(mode=\"after\") def validate_unique_entries(self) -> DraftRecord: raises SEDraftRecordDuplicateEntry when two entries share (interface, route)\n  - def entry(self, interface: str, route: str) -> Optional[DraftEntry]\n  - def with_entry(self, entry: DraftEntry) -> DraftRecord: a copy in which the entry with the same (interface, route) is replaced, or the entry is added, with the entries sorted by (interface, route)\nhscaffold.model.module.adoption.screen.draft.record.exception (from draft_record_exceptions.py):\n- SEInvalidDraftRecordException(SEInvalidModelException), then SEDraftRecordDuplicateEntry, SEDraftRecordInvalidEntries, SEDraftRecordInvalidVersion\n\nSEInvalidModelException is imported from hscaffold.core.exception.",
    "done_when": "The five files exist, `uv run ruff check tests/model/module/adoption/screen/draft` passes, and `uv run pytest tests/model/module/adoption/screen/draft -n 2` fails only because hscaffold.model.module.adoption.screen.draft does not exist yet.",
    "interface": "Package hscaffold.model.module.adoption.screen.draft. All models are Pydantic v2 BaseModel with model_config extra=\"forbid\" and frozen=True. DraftRecord and DraftEntry also use alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True and serialize_by_alias=True, as ScreenInventory does. Every field has Field(description=...) and a validate_<field> validator in mode=\"before\" that raises its own exception. None becomes the default where there is one. A bool is refused where an int is expected. Strings are stripped and an empty one is refused.\n\nhscaffold.model.module.adoption.screen.draft.enums (both @unique StrEnum, sorted by name):\n- class DraftCause(StrEnum): MISSING_SOURCE = \"missing-source\", NO_MARK = \"no-mark\", NO_SOURCE = \"no-source\", SECTION = \"section\", UNKNOWN_STATE = \"unknown-state\"\n- class DraftOutcome(StrEnum): PROPOSAL = \"proposal\", REFUSED = \"refused\", SKELETON = \"skeleton\", UNCHANGED = \"unchanged\", UNOWNED = \"unowned\", WRITTEN = \"written\"\n\nhscaffold.model.module.adoption.screen.draft.finding.finding:\n- class DraftFinding(BaseModel): LINE_MIN: ClassVar[int] = 1; line: int (an int of at least LINE_MIN); statement: str (non-empty, stripped); cause: DraftCause (a member or its value)\nhscaffold.model.module.adoption.screen.draft.finding.exception (re-exports with a sorted __all__, from draft_finding_exceptions.py):\n- SEInvalidDraftFindingException(SEInvalidModelException), then SEDraftFindingInvalidCause, SEDraftFindingInvalidLine, SEDraftFindingInvalidStatement, each subclassing SEInvalidDraftFindingException\n\nhscaffold.model.module.adoption.screen.draft.result.result:\n- class DraftResult(BaseModel): WAITING_ITEMS_MIN: ClassVar[int] = 0; interface: str (non-empty); route: str (starts with \"/\"); outcome: DraftOutcome; page: Optional[str] = None (a root-relative POSIX path: no backslash, no leading \"/\", no drive letter, no \"..\" segment); waiting_items: int = 0 (at least WAITING_ITEMS_MIN: the statements still marked \"(Proposed)\"); findings: List[DraftFinding] = [] (None becomes [])\nhscaffold.model.module.adoption.screen.draft.result.exception (from draft_result_exceptions.py):\n- SEInvalidDraftResultException(SEInvalidModelException), then SEDraftResultInvalidFindings, SEDraftResultInvalidInterface, SEDraftResultInvalidOutcome, SEDraftResultInvalidPage, SEDraftResultInvalidRoute, SEDraftResultInvalidWaitingItems\n\nhscaffold.model.module.adoption.screen.draft.record.entry.entry:\n- class DraftEntry(BaseModel): DIGEST_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"; interface: str (non-empty); route: str (starts with \"/\"); page: str (root-relative POSIX path under the same rule as DraftResult.page, ending with \".md\"); digest: str (matches DIGEST_PATTERN); skeleton: bool (a real bool only)\nhscaffold.model.module.adoption.screen.draft.record.entry.exception (from draft_entry_exceptions.py):\n- SEInvalidDraftEntryException(SEInvalidModelException), then SEDraftEntryInvalidDigest, SEDraftEntryInvalidInterface, SEDraftEntryInvalidPage, SEDraftEntryInvalidRoute, SEDraftEntryInvalidSkeleton\n\nhscaffold.model.module.adoption.screen.draft.record.record:\n- class DraftRecord(BaseModel): VERSION_MIN: ClassVar[int] = 1; version: int = 1 (None becomes VERSION_MIN; an int of at least VERSION_MIN); entries: List[DraftEntry] = [] (None becomes [])\n  - @model_validator(mode=\"after\") def validate_unique_entries(self) -> DraftRecord: raises SEDraftRecordDuplicateEntry when two entries share (interface, route)\n  - def entry(self, interface: str, route: str) -> Optional[DraftEntry]\n  - def with_entry(self, entry: DraftEntry) -> DraftRecord: a copy in which the entry with the same (interface, route) is replaced, or the entry is added, with the entries sorted by (interface, route)\nhscaffold.model.module.adoption.screen.draft.record.exception (from draft_record_exceptions.py):\n- SEInvalidDraftRecordException(SEInvalidModelException), then SEDraftRecordDuplicateEntry, SEDraftRecordInvalidEntries, SEDraftRecordInvalidVersion\n\nSEInvalidModelException is imported from hscaffold.core.exception.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of SpecCoverageFile.cover, which fills the covered-by cell of a row",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/coverage/file/test_file.py"
    ],
    "brief": "Add tests to the existing TestSpecCoverageFile class in tests/module/spec/coverage/file/test_file.py for the new method SpecCoverageFile.cover. Keep the existing tests unchanged.\n\nSpecifications applied: E-F4-03 Coverage row (docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md), UC-F10-08 step 6 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), NFR-REL-01 (docs/specs/05-non-functional/reliability-and-repeatability.md).\n\nCases:\n- A screen row with an empty Covered by cell gets the page ID, the method returns True, and every other line of the file is byte-for-byte unchanged.\n- A second call with the same ID returns False and does not touch the file (same bytes, same mtime).\n- A cell that already names something else (a person's choice) is never overwritten: the method returns False.\n- No row of that kind and item, or no file at all, returns False and creates nothing.\n- An unreadable file raises SESpecCoverageUnreadable.\nBuild the coverage file with SpecCoverageFile.write (the screen rows of T7.08 have kind CodeItemKind.SCREEN and item \"<route> (Proposed)\"), as the existing tests do. Use tmp_path. No mocks.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.coverage.file.file.SpecCoverageFile is an existing class. Its constructor is unchanged: SpecCoverageFile(root: Path, folder: str, owner: str, logger: Optional[Logger] = None), where folder is the retro-specs folder relative to the root. It gets one new public method:\n- def cover(self, kind: CodeItemKind, item: str, page_id: str) -> bool\n  It writes page_id (a specification ID such as \"S-F1-01\") into the Covered by cell of the row with that kind and item when the cell is empty, and leaves every other byte of the file unchanged.\n  Returns: True when the file was written. False when the file does not exist, has no such row, or its cell is not empty (already page_id, or anything a person wrote, which is never overwritten).\n  Raises: SESpecCoverageUnreadable (from hscaffold.module.spec.exception) when the file exists but cannot be read or parsed.\nCodeItemKind comes from hscaffold.model.extension.pack.enums. The screen rows of T7.08 are kind CodeItemKind.SCREEN with item \"<route> (Proposed)\" (ScreenCoverage.PROPOSED = \" (Proposed)\" in hscaffold.module.adoption.screen.coverage.coverage).",
    "done_when": "`uv run ruff check tests/module/spec/coverage/file/test_file.py` passes, the existing tests of the file still pass, and the new tests fail only because SpecCoverageFile has no attribute cover yet (`uv run pytest tests/module/spec/coverage/file -n 2`).",
    "interface": "hscaffold.module.spec.coverage.file.file.SpecCoverageFile is an existing class. Its constructor is unchanged: SpecCoverageFile(root: Path, folder: str, owner: str, logger: Optional[Logger] = None), where folder is the retro-specs folder relative to the root. It gets one new public method:\n- def cover(self, kind: CodeItemKind, item: str, page_id: str) -> bool\n  It writes page_id (a specification ID such as \"S-F1-01\") into the Covered by cell of the row with that kind and item when the cell is empty, and leaves every other byte of the file unchanged.\n  Returns: True when the file was written. False when the file does not exist, has no such row, or its cell is not empty (already page_id, or anything a person wrote, which is never overwritten).\n  Raises: SESpecCoverageUnreadable (from hscaffold.module.spec.exception) when the file exists but cannot be read or parsed.\nCodeItemKind comes from hscaffold.model.extension.pack.enums. The screen rows of T7.08 are kind CodeItemKind.SCREEN with item \"<route> (Proposed)\" (ScreenCoverage.PROPOSED = \" (Proposed)\" in hscaffold.module.adoption.screen.coverage.coverage).",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the drawing inputs: errors, source, brief and record file",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/screen/spec/exception/test_drawing_errors.py",
      "tests/module/adoption/screen/spec/source/test_source.py",
      "tests/module/adoption/screen/spec/brief/test_brief.py",
      "tests/module/adoption/screen/spec/record/test_record.py"
    ],
    "brief": "Write the tests of the inputs of the screen drawing (the errors, DrawingSource, DrawingBrief and DraftRecordFile) against the interface below exactly, before the code exists.\n\nSpecifications applied: UC-F10-08 error flow 2a and steps 2-3 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), BR-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-06-screenshots-never-show-real-personal-data.md), E-F10-04 Screenshot (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md), REQ-T06-02 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md), NFR-REL-01 and NFR-REL-07 (docs/specs/05-non-functional/reliability-and-repeatability.md), NFR-SEC-02 (docs/specs/05-non-functional/security.md), NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md), and the gui and specs sections of docs/technical/configuration.md.\n\nCases:\n- test_drawing_errors.py: each error subclasses SEDrawingError and SEScreenError, has the EXIT_CODE pinned (SEDrawingInputMissingError is ExitCode.USAGE, equal to 2) and keeps its cause and action.\n- test_source.py: a project with harness.yaml declaring a gui interface, the inventory written with ScreenInventoryFile and a screenshots manifest written with ScreenshotManifestFile. Cover: inventory() and manifest_entries() read them. A missing inventory and a missing or empty manifest each raise SEDrawingInputMissingError, whose action names the step to run first. entries_of() keeps the screen's route and sorts by path. specs_folder() and retro_folder() are POSIX. A project without gui gives interfaces() == []. See tests/module/adoption/capture/source/test_source.py and tests/module/adoption/screen/ for how such projects are built.\n- test_brief.py: drawing_brief() names the route, the interface, every file and screenshot with forward slashes, the states, the template text, the answer key \"page\", the mark \"(Proposed)\" and the source syntax. It never holds the contents of a source file (write a file with a secret-looking value and assert the value is absent). retry_brief() appends one \"Line <n>: <cause>: <statement>\" line per finding.\n- test_record.py: read() of a missing file gives an empty DraftRecord. write() then read() round-trips. A second write() of the same record returns False and leaves the bytes unchanged. A corrupt file raises SEDrawingRecordUnreadableError. digest() is stable, changes when a path's bytes or the template change, starts with \"sha256:\", and treats a missing path as no bytes.\n\nRules: AGENT.md \"Tests\". A coroutine runs through asyncio.run, never as an async test. No mocks.\n\nInterface (the tests and the code meet on it): Errors: hscaffold.module.adoption.screen.spec.exception re-exports, with a sorted __all__, the classes of drawing_errors.py:\n- class SEDrawingError(SEScreenError), with SEScreenError from hscaffold.module.adoption.screen.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n- class SEDrawingAgentFailedError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE: the agent failed, timed out, did not finish or answered no page\n- class SEDrawingInputMissingError(SEDrawingError); EXIT_CODE = ExitCode.USAGE (2): no inventory or no screenshots\n- class SEDrawingRecordUnreadableError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE\n- class SEDrawingWriteRefusedError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE: a file of the project changed while the read-only agent ran\nEach is built as SEXxx(cause: str, action: str), like every SEError of the engine, and exposes .cause and .action. ExitCode comes from hscaffold.core.exception.enums.\n\nhscaffold.module.adoption.screen.spec.source.source:\n- class DrawingSource(CaptureSource), with CaptureSource from hscaffold.module.adoption.capture.source.source. It inherits interfaces() -> List[InterfaceConfig] ([] when gui is not declared), settings(), folder() (the screenshots folder, relative to the root), accounts(), base_url() and targets().\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def config(self) -> HarnessConfig: the validated harness.yaml of the root\n  - def specs_folder(self) -> str: specs.folder of harness.yaml, else SpecFlow.DEFAULT_FOLDER, in POSIX form\n  - def retro_folder(self) -> str: the retro-specs folder in which the screen step (T7.08) writes screen-inventory.json and the coverage files, in POSIX form\n  - def inventory(self) -> ScreenInventory: raises SEDrawingInputMissingError when ScreenInventoryFile(root, retro_folder()).read() is None, its action naming the step that finds the screens (hscaffold adopt)\n  - def manifest_entries(self) -> List[ScreenshotEntry]: the entries of the screenshots manifest (ScreenshotManifestFile, gui-manifest.json in folder()) written by the capture step (T7.09). Raises SEDrawingInputMissingError when the manifest is missing or holds no entry, its action naming the capture step\n  - def entries_of(self, screen: FoundScreen, entries: Sequence[ScreenshotEntry]) -> List[ScreenshotEntry]: the entries whose route equals screen.route, sorted by path\n\nhscaffold.module.adoption.screen.spec.record.record:\n- class DraftRecordFile\n  - NAME: ClassVar[str] = \"screen-drawing.json\"; INDENT_SPACES: ClassVar[int] = 2\n  - def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None, where folder is the retro-specs folder relative to the root\n  - @property def path(self) -> Path: root / folder / NAME\n  - def read(self) -> DraftRecord: an empty DraftRecord when the file does not exist. Raises SEDrawingRecordUnreadableError when the file cannot be read or validated\n  - def write(self, record: DraftRecord) -> bool: JSON with sort_keys=True, INDENT_SPACES and a final line feed, the entries sorted by (interface, route). Returns True when written, False when the file already held the same text. Raises SEDrawingRecordUnreadableError when the file cannot be written\n  - def digest(self, paths: Sequence[Path], template: str) -> str: \"sha256:\" plus the hex SHA-256 of the bytes of each path in the given order, then of the UTF-8 template text. A missing path counts as no bytes\n\nhscaffold.module.adoption.screen.spec.brief.brief:\n- class DrawingBrief\n  - TEMPLATE: ClassVar[str] = \"adoption/screen/brief.md\", below AppConfigFile().templates(), that is src/hscaffold/conf/templates/adoption/screen/brief.md\n  - ANSWER_KEY: ClassVar[str] = \"page\"\n  - def __init__(self, logger: Optional[Logger] = None) -> None\n  - def drawing_brief(self, screen: FoundScreen, files: Sequence[str], screenshots: Sequence[str], template: str) -> str: the template filled through TemplateRenderer with the route, the interface, the files (root-relative POSIX, one per line), the states of the screen, the screenshots (root-relative POSIX, one per line), the text of the screen page template, the answer key, the mark \"(Proposed)\" and the source syntax. It names files and never copies their contents. Raises SETemplateVariableMissing when a placeholder has no value\n  - def retry_brief(self, brief: str, findings: Sequence[DraftFinding]) -> str: the brief followed by one line per finding, \"Line <line>: <cause value>: <statement>\"\n\nStatement syntax (BR-F10-05, UC-F10-08 step 4): a drawn statement holds the mark \"(Proposed)\" and one source, either \"Source: `<path>#L<line>`\" for a code file and its line or \"Source: `<path>`\" for a screenshot. The path is root-relative with forward slashes.\n\nModels used: DraftRecord and DraftEntry (hscaffold.model.module.adoption.screen.draft.record.record and record.entry.entry), DraftFinding (hscaffold.model.module.adoption.screen.draft.finding.finding), ScreenInventory and FoundScreen (hscaffold.model.module.adoption.screen.inventory.inventory and found.found), ScreenshotEntry (hscaffold.model.module.spec.screenshot.manifest.entry.entry).",
    "done_when": "The four files exist, `uv run ruff check tests/module/adoption/screen/spec` passes, and `uv run pytest tests/module/adoption/screen/spec/exception tests/module/adoption/screen/spec/source tests/module/adoption/screen/spec/brief tests/module/adoption/screen/spec/record -n 2` fails only because the hscaffold.module.adoption.screen.spec modules do not exist yet.",
    "interface": "Errors: hscaffold.module.adoption.screen.spec.exception re-exports, with a sorted __all__, the classes of drawing_errors.py:\n- class SEDrawingError(SEScreenError), with SEScreenError from hscaffold.module.adoption.screen.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n- class SEDrawingAgentFailedError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE: the agent failed, timed out, did not finish or answered no page\n- class SEDrawingInputMissingError(SEDrawingError); EXIT_CODE = ExitCode.USAGE (2): no inventory or no screenshots\n- class SEDrawingRecordUnreadableError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE\n- class SEDrawingWriteRefusedError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE: a file of the project changed while the read-only agent ran\nEach is built as SEXxx(cause: str, action: str), like every SEError of the engine, and exposes .cause and .action. ExitCode comes from hscaffold.core.exception.enums.\n\nhscaffold.module.adoption.screen.spec.source.source:\n- class DrawingSource(CaptureSource), with CaptureSource from hscaffold.module.adoption.capture.source.source. It inherits interfaces() -> List[InterfaceConfig] ([] when gui is not declared), settings(), folder() (the screenshots folder, relative to the root), accounts(), base_url() and targets().\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def config(self) -> HarnessConfig: the validated harness.yaml of the root\n  - def specs_folder(self) -> str: specs.folder of harness.yaml, else SpecFlow.DEFAULT_FOLDER, in POSIX form\n  - def retro_folder(self) -> str: the retro-specs folder in which the screen step (T7.08) writes screen-inventory.json and the coverage files, in POSIX form\n  - def inventory(self) -> ScreenInventory: raises SEDrawingInputMissingError when ScreenInventoryFile(root, retro_folder()).read() is None, its action naming the step that finds the screens (hscaffold adopt)\n  - def manifest_entries(self) -> List[ScreenshotEntry]: the entries of the screenshots manifest (ScreenshotManifestFile, gui-manifest.json in folder()) written by the capture step (T7.09). Raises SEDrawingInputMissingError when the manifest is missing or holds no entry, its action naming the capture step\n  - def entries_of(self, screen: FoundScreen, entries: Sequence[ScreenshotEntry]) -> List[ScreenshotEntry]: the entries whose route equals screen.route, sorted by path\n\nhscaffold.module.adoption.screen.spec.record.record:\n- class DraftRecordFile\n  - NAME: ClassVar[str] = \"screen-drawing.json\"; INDENT_SPACES: ClassVar[int] = 2\n  - def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None, where folder is the retro-specs folder relative to the root\n  - @property def path(self) -> Path: root / folder / NAME\n  - def read(self) -> DraftRecord: an empty DraftRecord when the file does not exist. Raises SEDrawingRecordUnreadableError when the file cannot be read or validated\n  - def write(self, record: DraftRecord) -> bool: JSON with sort_keys=True, INDENT_SPACES and a final line feed, the entries sorted by (interface, route). Returns True when written, False when the file already held the same text. Raises SEDrawingRecordUnreadableError when the file cannot be written\n  - def digest(self, paths: Sequence[Path], template: str) -> str: \"sha256:\" plus the hex SHA-256 of the bytes of each path in the given order, then of the UTF-8 template text. A missing path counts as no bytes\n\nhscaffold.module.adoption.screen.spec.brief.brief:\n- class DrawingBrief\n  - TEMPLATE: ClassVar[str] = \"adoption/screen/brief.md\", below AppConfigFile().templates(), that is src/hscaffold/conf/templates/adoption/screen/brief.md\n  - ANSWER_KEY: ClassVar[str] = \"page\"\n  - def __init__(self, logger: Optional[Logger] = None) -> None\n  - def drawing_brief(self, screen: FoundScreen, files: Sequence[str], screenshots: Sequence[str], template: str) -> str: the template filled through TemplateRenderer with the route, the interface, the files (root-relative POSIX, one per line), the states of the screen, the screenshots (root-relative POSIX, one per line), the text of the screen page template, the answer key, the mark \"(Proposed)\" and the source syntax. It names files and never copies their contents. Raises SETemplateVariableMissing when a placeholder has no value\n  - def retry_brief(self, brief: str, findings: Sequence[DraftFinding]) -> str: the brief followed by one line per finding, \"Line <line>: <cause value>: <statement>\"\n\nStatement syntax (BR-F10-05, UC-F10-08 step 4): a drawn statement holds the mark \"(Proposed)\" and one source, either \"Source: `<path>#L<line>`\" for a code file and its line or \"Source: `<path>`\" for a screenshot. The path is root-relative with forward slashes.\n\nModels used: DraftRecord and DraftEntry (hscaffold.model.module.adoption.screen.draft.record.record and record.entry.entry), DraftFinding (hscaffold.model.module.adoption.screen.draft.finding.finding), ScreenInventory and FoundScreen (hscaffold.model.module.adoption.screen.inventory.inventory and found.found), ScreenshotEntry (hscaffold.model.module.spec.screenshot.manifest.entry.entry).",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of DrawnPage: statements, waiting marks, skeleton body and page assembly",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/screen/spec/page/test_page.py"
    ],
    "brief": "Write the tests of DrawnPage against the interface below exactly, before the code exists.\n\nSpecifications applied: UC-F10-08 postconditions, step 4, alternative flow 3a and error flow 3b (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), UC-F10-02 screen page format (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), BR-F4-03 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), E-F10-02 Screen state (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md).\n\nCases:\n- status_line() is \"**Status:** 🔄 drawn from the code\".\n- statement_lines() skips headings, blank lines, code fences, table header and separator rows and HTML comments, and gives 1-based lines.\n- state_rows() gives the first cell of each data row under \"## States\".\n- waiting_count() counts only the statements still marked \"(Proposed)\": a confirmed statement, with its mark removed by a person, is not counted.\n- statement_line() builds \"<text> (Proposed). Source: `<source>`\".\n- skeleton_body() on the shipped gui-screen template (read it with SpecScreenTemplate / SpecPageTemplate.text on a project that declares a gui, or from the template of src/hscaffold/conf named by spec-screen-templates in app.yaml) has every \"## \" section in order and none blank, one States row per state of the screen, and every statement marked with a source (the route file and line, or the screenshot of that state). It holds no backslash.\n- assemble() keeps the breadcrumb, heading, rule and footer of a page built by SpecPageTemplate.page and replaces its status line and template body.\n- proposal_of() gives \"<stem>.proposal.md\" in the same folder.\nBuild FoundScreen and ScreenshotEntry values with model_validate. No mocks.\n\nInterface (the tests and the code meet on it): Statement syntax (BR-F10-05, UC-F10-08 step 4): the body of a page runs from its first \"## \" heading to the line before its closing \"---\" rule, or to the end. A statement is a non-blank line of the body, outside code fences, that is not a heading, not a table header row (the row followed by a separator), not a table separator row (\"| --- |\") and not an HTML comment. A drawn statement holds the mark \"(Proposed)\" and one source, either \"Source: `<path>#L<line>`\" for a code file and its line or \"Source: `<path>`\" for a screenshot. The path is root-relative with forward slashes.\n\nhscaffold.module.adoption.screen.spec.page.page:\n- class DrawnPage\n  - MARK: ClassVar[str] = \"(Proposed)\"\n  - SOURCE_PATTERN: ClassVar[str] = r\"Source: `(?P<path>[^`#]+)(?:#L(?P<line>[0-9]+))?`\"\n  - STATUS_WORD: ClassVar[str] = \"drawn from the code\"\n  - PROPOSAL_SUFFIX: ClassVar[str] = \".proposal.md\"\n  - STATES_HEADING: ClassVar[str] = \"## States\"\n  - def __init__(self, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None, where DocumentIcons is the icon class that SpecFolder and SpecPageTemplate use, and a new one is made when None\n  - def status_line(self) -> str: \"**Status:** 🔄 drawn from the code\", with the 🔄 icon of the proposed status, then STATUS_WORD\n  - def body_of(self, text: str) -> str: the body as defined above\n  - def statement_lines(self, text: str) -> List[Tuple[int, str]]: the 1-based line within text and the stripped line of every statement of text\n  - def state_rows(self, text: str) -> List[Tuple[int, str]]: the 1-based line and the stripped first cell of every data row of the table under STATES_HEADING\n  - def waiting_count(self, text: str) -> int: the number of statements that still hold MARK\n  - def statement_line(self, statement: str, source: str) -> str: \"<statement> (Proposed). Source: `<source>`\", with the statement's final full stop left out\n  - def skeleton_body(self, template: str, screen: FoundScreen, screenshots: Sequence[ScreenshotEntry]) -> str: a body with every \"## \" section of the template, in order and none blank, drawn from the inventory only (the route, its file and its states). Every line is a statement made with statement_line(), sourced to \"<screen.file>#L<screen.line>\", or for a state to the screenshot of that state when there is one. There is one States row per state of the screen\n  - def assemble(self, created: str, body: str) -> str: the page text created by SpecPageCreation, with its \"**Status:**\" line replaced by status_line() and its template sections replaced by body. The breadcrumb, the heading, the closing \"---\" rule and the footer are kept\n  - def proposal_of(self, page: Path) -> Path: \"<page stem>.proposal.md\" beside the page\n\nModels used: FoundScreen (hscaffold.model.module.adoption.screen.found.found) and ScreenshotEntry (hscaffold.model.module.spec.screenshot.manifest.entry.entry).",
    "done_when": "The file exists, `uv run ruff check tests/module/adoption/screen/spec/page` passes, and `uv run pytest tests/module/adoption/screen/spec/page -n 2` fails only because hscaffold.module.adoption.screen.spec.page.page does not exist yet.",
    "interface": "Statement syntax (BR-F10-05, UC-F10-08 step 4): the body of a page runs from its first \"## \" heading to the line before its closing \"---\" rule, or to the end. A statement is a non-blank line of the body, outside code fences, that is not a heading, not a table header row (the row followed by a separator), not a table separator row (\"| --- |\") and not an HTML comment. A drawn statement holds the mark \"(Proposed)\" and one source, either \"Source: `<path>#L<line>`\" for a code file and its line or \"Source: `<path>`\" for a screenshot. The path is root-relative with forward slashes.\n\nhscaffold.module.adoption.screen.spec.page.page:\n- class DrawnPage\n  - MARK: ClassVar[str] = \"(Proposed)\"\n  - SOURCE_PATTERN: ClassVar[str] = r\"Source: `(?P<path>[^`#]+)(?:#L(?P<line>[0-9]+))?`\"\n  - STATUS_WORD: ClassVar[str] = \"drawn from the code\"\n  - PROPOSAL_SUFFIX: ClassVar[str] = \".proposal.md\"\n  - STATES_HEADING: ClassVar[str] = \"## States\"\n  - def __init__(self, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None, where DocumentIcons is the icon class that SpecFolder and SpecPageTemplate use, and a new one is made when None\n  - def status_line(self) -> str: \"**Status:** 🔄 drawn from the code\", with the 🔄 icon of the proposed status, then STATUS_WORD\n  - def body_of(self, text: str) -> str: the body as defined above\n  - def statement_lines(self, text: str) -> List[Tuple[int, str]]: the 1-based line within text and the stripped line of every statement of text\n  - def state_rows(self, text: str) -> List[Tuple[int, str]]: the 1-based line and the stripped first cell of every data row of the table under STATES_HEADING\n  - def waiting_count(self, text: str) -> int: the number of statements that still hold MARK\n  - def statement_line(self, statement: str, source: str) -> str: \"<statement> (Proposed). Source: `<source>`\", with the statement's final full stop left out\n  - def skeleton_body(self, template: str, screen: FoundScreen, screenshots: Sequence[ScreenshotEntry]) -> str: a body with every \"## \" section of the template, in order and none blank, drawn from the inventory only (the route, its file and its states). Every line is a statement made with statement_line(), sourced to \"<screen.file>#L<screen.line>\", or for a state to the screenshot of that state when there is one. There is one States row per state of the screen\n  - def assemble(self, created: str, body: str) -> str: the page text created by SpecPageCreation, with its \"**Status:**\" line replaced by status_line() and its template sections replaced by body. The breadcrumb, the heading, the closing \"---\" rule and the footer are kept\n  - def proposal_of(self, page: Path) -> Path: \"<page stem>.proposal.md\" beside the page\n\nModels used: FoundScreen (hscaffold.model.module.adoption.screen.found.found) and ScreenshotEntry (hscaffold.model.module.spec.screenshot.manifest.entry.entry).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of DraftCheck: sections, marks, sources and states checked by the engine",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/screen/spec/check/test_check.py"
    ],
    "brief": "Write the tests of DraftCheck, the engine's check of a drawn page (not the agent's), against the interface below exactly, before the code exists.\n\nSpecifications applied: UC-F10-08 step 5 and error flows 5a and 5b (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), BR-F4-03 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), E-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), NFR-SEC-05 (docs/specs/05-non-functional/security.md).\n\nCases (use tmp_path as the root, with a real source file and a real png file):\n- A body with the template's sections, every statement marked and sourced to an existing file and line or an existing screenshot, and only known states gives no problem.\n- Each problem is named with its line and statement: a statement without the mark (NO_MARK), without a source (NO_SOURCE), with a missing file, a line past the end of the file, an absolute path, a backslash or a \"..\" segment (MISSING_SOURCE), a States row with a state not given (UNKNOWN_STATE), and a missing, reordered, extra or blank section (SECTION).\n- problems() sorts by line then cause value.\n- The check writes no file: the tree is unchanged after it.\nUse pytest.mark.parametrize for the cases of one cause. No mocks.\n\nInterface (the tests and the code meet on it): Statement syntax (BR-F10-05, UC-F10-08 step 4): the body of a page runs from its first \"## \" heading to the line before its closing \"---\" rule, or to the end. A statement is a non-blank line of the body, outside code fences, that is not a heading, not a table header row (the row followed by a separator), not a table separator row (\"| --- |\") and not an HTML comment. A drawn statement holds the mark \"(Proposed)\" and one source, either \"Source: `<path>#L<line>`\" for a code file and its line or \"Source: `<path>`\" for a screenshot. The path is root-relative with forward slashes. The States section is \"## States\", and the first cell of each of its data rows is the state.\n\nhscaffold.module.adoption.screen.spec.check.check:\n- class DraftCheck\n  - def __init__(self, root: Path, page: Optional[DrawnPage] = None, template: Optional[SpecPageTemplate] = None, logger: Optional[Logger] = None) -> None, with DrawnPage from hscaffold.module.adoption.screen.spec.page.page and SpecPageTemplate from hscaffold.module.spec.page.template.template, new ones when None\n  - def section_problems(self, body: str, template: str) -> List[DraftFinding]: one DraftCause.SECTION finding per \"## \" section of the template that is missing, out of order or blank in the body, and per extra \"## \" section of the body. Its line is the heading's line in the body, else 1, and its statement is the heading\n  - def source_problems(self, body: str) -> List[DraftFinding]: DraftCause.NO_MARK for a statement without \"(Proposed)\"; DraftCause.NO_SOURCE for one without a source; DraftCause.MISSING_SOURCE for one whose path is absolute, holds a backslash or a \"..\" segment, is not a file below the root, or whose #L<line> is past the end of the file\n  - def state_problems(self, body: str, states: Sequence[str]) -> List[DraftFinding]: DraftCause.UNKNOWN_STATE for each States row whose state is not in states\n  - def problems(self, body: str, template: str, states: Sequence[str]) -> List[DraftFinding]: the findings of all three, sorted by line then cause value. Empty when the draft may be written\n  Lines are 1-based within body. The check only reads files and never writes.\n\nModels used: DraftFinding (hscaffold.model.module.adoption.screen.draft.finding.finding: line: int, statement: str, cause: DraftCause) and DraftCause (hscaffold.model.module.adoption.screen.draft.enums: MISSING_SOURCE, NO_MARK, NO_SOURCE, SECTION, UNKNOWN_STATE).",
    "done_when": "The file exists, `uv run ruff check tests/module/adoption/screen/spec/check` passes, and `uv run pytest tests/module/adoption/screen/spec/check -n 2` fails only because hscaffold.module.adoption.screen.spec.check.check does not exist yet.",
    "interface": "Statement syntax (BR-F10-05, UC-F10-08 step 4): the body of a page runs from its first \"## \" heading to the line before its closing \"---\" rule, or to the end. A statement is a non-blank line of the body, outside code fences, that is not a heading, not a table header row (the row followed by a separator), not a table separator row (\"| --- |\") and not an HTML comment. A drawn statement holds the mark \"(Proposed)\" and one source, either \"Source: `<path>#L<line>`\" for a code file and its line or \"Source: `<path>`\" for a screenshot. The path is root-relative with forward slashes. The States section is \"## States\", and the first cell of each of its data rows is the state.\n\nhscaffold.module.adoption.screen.spec.check.check:\n- class DraftCheck\n  - def __init__(self, root: Path, page: Optional[DrawnPage] = None, template: Optional[SpecPageTemplate] = None, logger: Optional[Logger] = None) -> None, with DrawnPage from hscaffold.module.adoption.screen.spec.page.page and SpecPageTemplate from hscaffold.module.spec.page.template.template, new ones when None\n  - def section_problems(self, body: str, template: str) -> List[DraftFinding]: one DraftCause.SECTION finding per \"## \" section of the template that is missing, out of order or blank in the body, and per extra \"## \" section of the body. Its line is the heading's line in the body, else 1, and its statement is the heading\n  - def source_problems(self, body: str) -> List[DraftFinding]: DraftCause.NO_MARK for a statement without \"(Proposed)\"; DraftCause.NO_SOURCE for one without a source; DraftCause.MISSING_SOURCE for one whose path is absolute, holds a backslash or a \"..\" segment, is not a file below the root, or whose #L<line> is past the end of the file\n  - def state_problems(self, body: str, states: Sequence[str]) -> List[DraftFinding]: DraftCause.UNKNOWN_STATE for each States row whose state is not in states\n  - def problems(self, body: str, template: str, states: Sequence[str]) -> List[DraftFinding]: the findings of all three, sorted by line then cause value. Empty when the draft may be written\n  Lines are 1-based within body. The check only reads files and never writes.\n\nModels used: DraftFinding (hscaffold.model.module.adoption.screen.draft.finding.finding: line: int, statement: str, cause: DraftCause) and DraftCause (hscaffold.model.module.adoption.screen.draft.enums: MISSING_SOURCE, NO_MARK, NO_SOURCE, SECTION, UNKNOWN_STATE).",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of DrawingAgent: a read-only agent through the AI coding tool adapter",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/screen/spec/agent/test_agent.py",
      "tests/module/adoption/screen/spec/agent/stand_in_tool.py"
    ],
    "brief": "Write the tests of DrawingAgent against the interface below exactly, with a stand-in AI coding tool, before the code exists.\n\nSpecifications applied: REQ-T06-02 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md), I-T06-01 Agent run contract (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), UC-F10-08 step 3, error flow 4b and AI involvement (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), NFR-SEC-02 and NFR-SEC-05 (docs/specs/05-non-functional/security.md).\n\nstand_in_tool.py: one class, a subclass of AiToolAdapter, whose headless command runs a small Python script with sys.executable. Model it on tests/module/spec/mockup/generation/stand_in_tool.py and tests/engine/orchestrator/run/agent/retry/stand_in_tool.py. Make it configurable to: answer {\"page\": \"<markdown>\"}; answer no page or an empty one; end with a status other than done; write a file in the project while it runs; and record the request (tier, tools) it was given.\n\nCases:\n- draw() returns the stripped page text.\n- The request holds only the read-only tools (AgentRunRequestBuilder.READ_ONLY_TOOLS) and the task ID given.\n- A tool that writes or deletes a file of the project raises SEDrawingWriteRefusedError naming that path with forward slashes.\n- No page, an empty page or a status other than done raises SEDrawingAgentFailedError.\n- drawing_tool() gives the adapter passed in, and None for a configuration with no AI tool.\n- The brief text is never written to the logs (caplog).\nCoroutines run through asyncio.run, never as async tests. No unittest.mock.\n\nInterface (the tests and the code meet on it): hscaffold.module.adoption.screen.spec.agent.agent:\n- class DrawingAgent\n  - TIMEOUT_S: ClassVar[int] = 1800\n  - IGNORED: ClassVar[Tuple[str, ...]] = (\".git\",)\n  - def __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None, with AiToolAdapter from hscaffold.extension.adapter.ai.tool and AdapterLookup from hscaffold.extension.adapter.lookup.lookup\n  - def drawing_tool(self, config: HarnessConfig) -> Optional[AiToolAdapter]: the adapter given, else the first of AdapterLookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT), else None\n  - async def draw(self, adapter: AiToolAdapter, task_id: str, brief: str) -> str: builds the request with AgentRunRequestBuilder().build(task_id, AgentKind.TICKET_WRITER, brief, str(root), TIMEOUT_S), with its tools replaced by list(AgentRunRequestBuilder.READ_ONLY_TOOLS). It records (size, mtime_ns) of every file below the root, but those under IGNORED, before and after the run, and runs AgentRunFactory(adapter, request).create().execute(). It returns the stripped string of the structured answer under DrawingBrief.ANSWER_KEY (\"page\").\n    Raises SEDrawingWriteRefusedError when any file changed, appeared or vanished during the run, before the answer is read. Its cause names the first such path, root-relative POSIX.\n    Raises SEDrawingAgentFailedError when the run raises SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable, ends with a status other than AgentStatus.DONE, or answers no non-empty string under \"page\".\n  The brief, the prompt and the answer are never logged.\nThe errors come from hscaffold.module.adoption.screen.spec.exception: SEDrawingAgentFailedError and SEDrawingWriteRefusedError, both subclasses of SEDrawingError(SEScreenError), built as (cause, action). AgentRunRequestBuilder is in hscaffold.engine.orchestrator.run.agent.request and AgentRunFactory in hscaffold.engine.orchestrator.run.agent.factory.factory. AgentKind and AgentStatus come from hscaffold.model.extension.adapter.ai.run.enums. DrawingBrief.ANSWER_KEY = \"page\" (hscaffold.module.adoption.screen.spec.brief.brief).",
    "done_when": "The two files exist, `uv run ruff check tests/module/adoption/screen/spec/agent` passes, and `uv run pytest tests/module/adoption/screen/spec/agent -n 2` fails only because hscaffold.module.adoption.screen.spec.agent.agent does not exist yet.",
    "interface": "hscaffold.module.adoption.screen.spec.agent.agent:\n- class DrawingAgent\n  - TIMEOUT_S: ClassVar[int] = 1800\n  - IGNORED: ClassVar[Tuple[str, ...]] = (\".git\",)\n  - def __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None, with AiToolAdapter from hscaffold.extension.adapter.ai.tool and AdapterLookup from hscaffold.extension.adapter.lookup.lookup\n  - def drawing_tool(self, config: HarnessConfig) -> Optional[AiToolAdapter]: the adapter given, else the first of AdapterLookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT), else None\n  - async def draw(self, adapter: AiToolAdapter, task_id: str, brief: str) -> str: builds the request with AgentRunRequestBuilder().build(task_id, AgentKind.TICKET_WRITER, brief, str(root), TIMEOUT_S), with its tools replaced by list(AgentRunRequestBuilder.READ_ONLY_TOOLS). It records (size, mtime_ns) of every file below the root, but those under IGNORED, before and after the run, and runs AgentRunFactory(adapter, request).create().execute(). It returns the stripped string of the structured answer under DrawingBrief.ANSWER_KEY (\"page\").\n    Raises SEDrawingWriteRefusedError when any file changed, appeared or vanished during the run, before the answer is read. Its cause names the first such path, root-relative POSIX.\n    Raises SEDrawingAgentFailedError when the run raises SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable, ends with a status other than AgentStatus.DONE, or answers no non-empty string under \"page\".\n  The brief, the prompt and the answer are never logged.\nThe errors come from hscaffold.module.adoption.screen.spec.exception: SEDrawingAgentFailedError and SEDrawingWriteRefusedError, both subclasses of SEDrawingError(SEScreenError), built as (cause, action). AgentRunRequestBuilder is in hscaffold.engine.orchestrator.run.agent.request and AgentRunFactory in hscaffold.engine.orchestrator.run.agent.factory.factory. AgentKind and AgentStatus come from hscaffold.model.extension.adapter.ai.run.enums. DrawingBrief.ANSWER_KEY = \"page\" (hscaffold.module.adoption.screen.spec.brief.brief).",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Acceptance tests of ScreenDrawing and DrawingReport on the sample application",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/screen/spec/drawing/stand_in_tool.py",
      "tests/module/adoption/screen/spec/drawing/drawing/conftest.py",
      "tests/module/adoption/screen/spec/drawing/drawing/helpers.py",
      "tests/module/adoption/screen/spec/drawing/drawing/test_drawn.py",
      "tests/module/adoption/screen/spec/drawing/drawing/test_skeleton.py",
      "tests/module/adoption/screen/spec/drawing/drawing/test_refusal.py",
      "tests/module/adoption/screen/spec/drawing/drawing/test_again.py",
      "tests/module/adoption/screen/spec/report/test_report.py"
    ],
    "brief": "Write the acceptance tests of T7.10 against ScreenDrawing and DrawingReport, using the interface below exactly, before the code exists.\n\nSpecifications applied: UC-F10-08 with its acceptance criteria (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), FL-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md), BR-F10-01, BR-F10-05 and BR-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/), BR-F4-03 and BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/), E-F4-03 (docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md), S-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md), REQ-T06-02 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md), and the budgets NFR-REL-01 and NFR-REL-07, NFR-SEC-02 and NFR-SEC-05, NFR-PLAT-01 and NFR-PLAT-03 (docs/specs/05-non-functional/).\n\nhelpers.py and conftest.py build the sample application in tmp_path. That means: harness.yaml declaring a gui interface with screens-owner set to an F capability; a specifications folder whose owner folder for screens has its README with a Contents table (build it the way the tests of SpecPageCreation and SpecFolder do); a route source file; screen-inventory.json written with ScreenInventoryFile (two screens with states); the screenshots manifest with png files written as T7.09 writes them (see tests/module/adoption/capture/step/step/helpers.py); and the coverage rows written with ScreenCoverage. The stand-in tool (one AiToolAdapter subclass, as in tests/module/spec/mockup/generation/stand_in_tool.py) answers {\"page\": ...} with a valid body built from the template, or a body with an unsourced statement (first answer only, or every answer), or writes a file outside the specifications folder.\n\nTests, one Test class per file:\n- test_drawn.py: AC1, one page per screen with every statement marked and sourced (DrawnPage.statement_lines / waiting_count). AC2, SpecCheck on the specifications folder passes. AC6, each screen's coverage row names its page ID. AC9, no backslash in any written file and the sources and links use forward slashes. Results are WRITTEN with their page and waiting count.\n- test_skeleton.py: AC7, with no AI tool configured, a SKELETON page per screen from the inventory only, which passes SpecCheck. The console output says an AI coding tool is needed.\n- test_refusal.py: AC3, an unsourced or missing source is retried once, then the page is REFUSED and not written, the statement is named in the output and the exit code is FAILURE. A first bad draft followed by a good one is WRITTEN. AC4, an agent that writes outside the specifications folder makes draw_screens return FAILURE and leaves the specifications folder byte-for-byte unchanged. AC8, no inventory or no manifest returns ExitCode.USAGE (2), names the step to run first and writes no page. No gui declared returns SUCCESS and writes nothing.\n- test_again.py: a second run on the same input changes no file (compare bytes and mtimes, results UNCHANGED). AC5, a page in which a person removed a mark keeps that statement after a run with changed sources: the new draft goes to the .proposal.md beside it (PROPOSAL) and the page is unchanged. An interface without screens-owner gives UNOWNED and no page.\n- test_report.py: result_line, counts_line (the exact text pinned) and print_results, including AGENT_NEEDED only when agent_needed.\nCoroutines run through asyncio.run. Capture the console as the capture-step tests do. No mocks.\n\nInterface (the tests and the code meet on it): hscaffold.module.adoption.screen.spec.drawing.drawing:\n- class ScreenDrawing\n  - TITLE: ClassVar[str] = \"{interface} screen {route}\": the title of a new page, given to SpecPageCreation\n  - TASK_PREFIX: ClassVar[str] = \"screen-spec-\"\n  - RETRIES: ClassVar[int] = 1\n  - results: List[DraftResult]: one per screen of the inventory, in inventory order, empty until draw_screens returns\n  - def __init__(self, root: Path, console: TerminalConsole, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n  - def owner_of(self, interface: InterfaceConfig) -> Optional[str]: interface.screens_owner when it matches SpecPageCreation.OWNER_PATTERN, else None\n  - async def draw_screens(self) -> ExitCode\nBehaviour of draw_screens:\n  1. When no graphical interface is declared, it returns ExitCode.SUCCESS, writes nothing and leaves results empty (BR-F10-01).\n  2. When there is no inventory or no screenshots (SEDrawingInputMissingError from DrawingSource), it prints the cause (LineKind.FAILED) and the action (LineKind.NEXT_STEP), writes nothing and returns ExitCode.USAGE (2).\n  3. For each screen: owner None gives DraftOutcome.UNOWNED. When the DraftRecord entry has the same digest (DraftRecordFile.digest of the route file, the screenshots and the template) and the same skeleton flag, and the page exists, the outcome is UNCHANGED, waiting_items is counted from the page and no file is touched. Otherwise the body is either the skeleton (DrawnPage.skeleton_body, when no AI tool is configured) or the agent's draft (DrawingBrief.drawing_brief, then DrawingAgent.draw with task ID TASK_PREFIX plus the slug of the interface and route). The body is checked by DraftCheck.problems against the gui-screen template and the screen's states plus the states of its screenshots. A draft with problems is retried RETRIES time with DrawingBrief.retry_brief, then it is REFUSED with its findings. An SEDrawingAgentFailedError makes the screen REFUSED.\n  4. SEDrawingWriteRefusedError: it prints the error, writes nothing at all and returns ExitCode.FAILURE.\n  5. Writes happen only after every screen is drawn. A new page is created through SpecPageCreation.create_all([SpecPageRequest(kind=\"s\", owner=owner, title=TITLE)]), then replaced by DrawnPage.assemble(created, body). Its outcome is WRITTEN, or SKELETON when no AI tool is configured. A screen that already has a record entry gets its new draft written to DrawnPage.proposal_of(page) and the page is left untouched (PROPOSAL). The record entry is saved with DraftRecordFile.write. ScreenCoverage(root, retro).write(inventory, interfaces) adds any missing screen row, then SpecCoverageFile(root, retro, owner).cover(CodeItemKind.SCREEN, route + ScreenCoverage.PROPOSED, page_id) fills Covered by.\n  6. It calls DrawingReport(console).print_results(results, agent_needed=<no AI tool>), then returns ExitCode.FAILURE when a page was refused, else ExitCode.SUCCESS.\n\nhscaffold.module.adoption.screen.spec.report.report:\n- class DrawingReport\n  - LABELS: ClassVar[Dict[DraftOutcome, str]]: one label per outcome\n  - AGENT_NEEDED: ClassVar[str] = \"An AI coding tool is needed to draw the rest of each page.\"\n  - def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n  - def result_line(self, result: DraftResult) -> str: the label of the outcome, the route, the page when there is one, and for a refused page each finding as \"line <n>: <statement>\"\n  - def counts_line(self, results: Sequence[DraftResult]) -> str: \"<n> pages written, <n> refused, <n> statements waiting for confirmation.\", where written counts WRITTEN, SKELETON and PROPOSAL, refused counts REFUSED, and waiting sums DraftResult.waiting_items\n  - def print_results(self, results: Sequence[DraftResult], agent_needed: bool) -> None: one console line per result, then the counts line, then AGENT_NEEDED (LineKind.NEXT_STEP) when agent_needed\n\nStatement syntax: a drawn statement holds \"(Proposed)\" and \"Source: `<path>#L<line>`\" or \"Source: `<path>`\", with a root-relative forward-slash path.\nModels: DraftResult (hscaffold.model.module.adoption.screen.draft.result.result: interface, route, outcome, page, waiting_items, findings), DraftOutcome (hscaffold.model.module.adoption.screen.draft.enums: PROPOSAL, REFUSED, SKELETON, UNCHANGED, UNOWNED, WRITTEN). TerminalConsole comes from hscaffold.core.terminal.output.console.console, LineKind from hscaffold.core.terminal.output.theme.enums and ExitCode from hscaffold.core.exception.enums.",
    "done_when": "The eight files exist, `uv run ruff check tests/module/adoption/screen/spec/drawing tests/module/adoption/screen/spec/report` passes, and `uv run pytest tests/module/adoption/screen/spec/drawing tests/module/adoption/screen/spec/report -n 2` fails only because the drawing and report modules do not exist yet.",
    "interface": "hscaffold.module.adoption.screen.spec.drawing.drawing:\n- class ScreenDrawing\n  - TITLE: ClassVar[str] = \"{interface} screen {route}\": the title of a new page, given to SpecPageCreation\n  - TASK_PREFIX: ClassVar[str] = \"screen-spec-\"\n  - RETRIES: ClassVar[int] = 1\n  - results: List[DraftResult]: one per screen of the inventory, in inventory order, empty until draw_screens returns\n  - def __init__(self, root: Path, console: TerminalConsole, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n  - def owner_of(self, interface: InterfaceConfig) -> Optional[str]: interface.screens_owner when it matches SpecPageCreation.OWNER_PATTERN, else None\n  - async def draw_screens(self) -> ExitCode\nBehaviour of draw_screens:\n  1. When no graphical interface is declared, it returns ExitCode.SUCCESS, writes nothing and leaves results empty (BR-F10-01).\n  2. When there is no inventory or no screenshots (SEDrawingInputMissingError from DrawingSource), it prints the cause (LineKind.FAILED) and the action (LineKind.NEXT_STEP), writes nothing and returns ExitCode.USAGE (2).\n  3. For each screen: owner None gives DraftOutcome.UNOWNED. When the DraftRecord entry has the same digest (DraftRecordFile.digest of the route file, the screenshots and the template) and the same skeleton flag, and the page exists, the outcome is UNCHANGED, waiting_items is counted from the page and no file is touched. Otherwise the body is either the skeleton (DrawnPage.skeleton_body, when no AI tool is configured) or the agent's draft (DrawingBrief.drawing_brief, then DrawingAgent.draw with task ID TASK_PREFIX plus the slug of the interface and route). The body is checked by DraftCheck.problems against the gui-screen template and the screen's states plus the states of its screenshots. A draft with problems is retried RETRIES time with DrawingBrief.retry_brief, then it is REFUSED with its findings. An SEDrawingAgentFailedError makes the screen REFUSED.\n  4. SEDrawingWriteRefusedError: it prints the error, writes nothing at all and returns ExitCode.FAILURE.\n  5. Writes happen only after every screen is drawn. A new page is created through SpecPageCreation.create_all([SpecPageRequest(kind=\"s\", owner=owner, title=TITLE)]), then replaced by DrawnPage.assemble(created, body). Its outcome is WRITTEN, or SKELETON when no AI tool is configured. A screen that already has a record entry gets its new draft written to DrawnPage.proposal_of(page) and the page is left untouched (PROPOSAL). The record entry is saved with DraftRecordFile.write. ScreenCoverage(root, retro).write(inventory, interfaces) adds any missing screen row, then SpecCoverageFile(root, retro, owner).cover(CodeItemKind.SCREEN, route + ScreenCoverage.PROPOSED, page_id) fills Covered by.\n  6. It calls DrawingReport(console).print_results(results, agent_needed=<no AI tool>), then returns ExitCode.FAILURE when a page was refused, else ExitCode.SUCCESS.\n\nhscaffold.module.adoption.screen.spec.report.report:\n- class DrawingReport\n  - LABELS: ClassVar[Dict[DraftOutcome, str]]: one label per outcome\n  - AGENT_NEEDED: ClassVar[str] = \"An AI coding tool is needed to draw the rest of each page.\"\n  - def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n  - def result_line(self, result: DraftResult) -> str: the label of the outcome, the route, the page when there is one, and for a refused page each finding as \"line <n>: <statement>\"\n  - def counts_line(self, results: Sequence[DraftResult]) -> str: \"<n> pages written, <n> refused, <n> statements waiting for confirmation.\", where written counts WRITTEN, SKELETON and PROPOSAL, refused counts REFUSED, and waiting sums DraftResult.waiting_items\n  - def print_results(self, results: Sequence[DraftResult], agent_needed: bool) -> None: one console line per result, then the counts line, then AGENT_NEEDED (LineKind.NEXT_STEP) when agent_needed\n\nStatement syntax: a drawn statement holds \"(Proposed)\" and \"Source: `<path>#L<line>`\" or \"Source: `<path>`\", with a root-relative forward-slash path.\nModels: DraftResult (hscaffold.model.module.adoption.screen.draft.result.result: interface, route, outcome, page, waiting_items, findings), DraftOutcome (hscaffold.model.module.adoption.screen.draft.enums: PROPOSAL, REFUSED, SKELETON, UNCHANGED, UNOWNED, WRITTEN). TerminalConsole comes from hscaffold.core.terminal.output.console.console, LineKind from hscaffold.core.terminal.output.theme.enums and ExitCode from hscaffold.core.exception.enums.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the draw stage and its adopt step",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/adoption/step/test_enums.py",
      "tests/module/adoption/draw/step/test_step.py"
    ],
    "brief": "Extend the existing TestEnums of tests/model/module/adoption/step/test_enums.py, keeping its current tests: AdoptStage.DRAW == \"draw\" comes right after CAPTURE and before IMPORTER, and AdoptStepRegistry().by_stage[AdoptStage.DRAW] is AdoptDrawStep. Write tests/module/adoption/draw/step/test_step.py with one TestAdoptDrawStep class: STAGE is AdoptStage.DRAW. On a project with no graphical interface the step's exit code is SUCCESS and nothing is written. On a project that declares a gui but has no screen inventory the exit code is ExitCode.USAGE (2) and the console names the step to run first. Build AdoptState, the console and the Registry the way tests/module/adoption/capture/step/step/conftest.py and helpers.py do, and run the step with asyncio.run(step.execute()).\n\nSpecifications applied: UC-F10-08 trigger and error flow 2a (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), FL-F10-02 step 4 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), Repository layout (docs/specs/03-technical/repository-layout.md).\n\nInterface (the tests and the code meet on it): hscaffold.model.module.adoption.step.enums.AdoptStage gets a new member, DRAW = \"draw\", placed right after CAPTURE and before IMPORTER and documented under Attributes as \"DRAW: Draw the screen specifications from the code and the screenshots.\" The other members and their order are unchanged.\n\nhscaffold.module.adoption.draw.step.step:\n- class AdoptDrawStep(AdoptStep), with AdoptStep from hscaffold.module.adoption.step.step\n  - STAGE: ClassVar[AdoptStage] = AdoptStage.DRAW\n  - results: List[DraftResult]: empty until perform ends\n  - def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n  - async def perform(self) -> None: sets self.exit_code to await ScreenDrawing(self.state.root, self.console).draw_screens() and copies the drawing's results into self.results\nAdoptStepRegistry() finds AdoptDrawStep through its MODULE pattern (hscaffold.module.adoption.{stage}.step.step), with no change to the registry or the flow.\nScreenDrawing (hscaffold.module.adoption.screen.spec.drawing.drawing) returns ExitCode.SUCCESS and writes nothing when no gui is declared, and returns ExitCode.USAGE (2) after printing the step to run first when the screen inventory or the screenshots are missing.\nAdoptState comes from hscaffold.model.module.adoption.state.state, Registry from hscaffold.extension.registry.registry, DraftResult from hscaffold.model.module.adoption.screen.draft.result.result and ExitCode from hscaffold.core.exception.enums.",
    "done_when": "`uv run ruff check tests/model/module/adoption/step tests/module/adoption/draw` passes, and `uv run pytest tests/model/module/adoption/step tests/module/adoption/draw -n 2` fails only on AdoptStage.DRAW and the missing hscaffold.module.adoption.draw.step.step module.",
    "interface": "hscaffold.model.module.adoption.step.enums.AdoptStage gets a new member, DRAW = \"draw\", placed right after CAPTURE and before IMPORTER and documented under Attributes as \"DRAW: Draw the screen specifications from the code and the screenshots.\" The other members and their order are unchanged.\n\nhscaffold.module.adoption.draw.step.step:\n- class AdoptDrawStep(AdoptStep), with AdoptStep from hscaffold.module.adoption.step.step\n  - STAGE: ClassVar[AdoptStage] = AdoptStage.DRAW\n  - results: List[DraftResult]: empty until perform ends\n  - def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n  - async def perform(self) -> None: sets self.exit_code to await ScreenDrawing(self.state.root, self.console).draw_screens() and copies the drawing's results into self.results\nAdoptStepRegistry() finds AdoptDrawStep through its MODULE pattern (hscaffold.module.adoption.{stage}.step.step), with no change to the registry or the flow.\nScreenDrawing (hscaffold.module.adoption.screen.spec.drawing.drawing) returns ExitCode.SUCCESS and writes nothing when no gui is declared, and returns ExitCode.USAGE (2) after printing the step to run first when the screen inventory or the screenshots are missing.\nAdoptState comes from hscaffold.model.module.adoption.state.state, Registry from hscaffold.extension.registry.registry, DraftResult from hscaffold.model.module.adoption.screen.draft.result.result and ExitCode from hscaffold.core.exception.enums.",
    "wave": 1
  },
  {
    "id": "K20",
    "title": "Keep every process line the cleanup tests' watcher sees",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/capture/step/step/helpers.py"
    ],
    "brief": "Fix a race in the test helper watched_processes() of tests/module/adoption/capture/step/step/helpers.py, which makes tests/module/adoption/capture/step/step/test_cleanup.py::TestCleanup::test_a_cancelled_run_leaves_no_process_and_no_staging_file fail in the full suite (the assertion at test_cleanup.py:35, any(str(port) in description ...)).\n\nCause: sample() overwrites each process's description on every 10 ms sample. A process that is exiting can still give its name while cmdline() returns [], so the last sample drops the port and the assertion fails.\n\nChange only sample(), inside watched_processes(): keep every distinct line seen for a pid. Before the `while` loop, add `lines: Dict[int, List[str]] = {}`. Replace the assignment in the `try` with: `line = \" \".join([process.name(), *process.cmdline()]).lower()`; `known = lines.setdefault(process.pid, [])`; `if line not in known: known.append(line)`; `seen[process.pid] = (process, \" \".join(known))`. The `except psutil.Error: continue` stays. Import List from typing if it is not imported yet.\n\nThe return type of watched_processes() is unchanged, so test_cleanup.py and test_refusal.py, which both use it, need no edit. Change no other file, no test assertion and no convention scanner. This file is a helper of T7.09, already merged; the fix is carried by T7.10 with the person's approval because T7.10's full-suite check failed on it.",
    "done_when": "uv run pytest tests/module/adoption/capture/step/step -n 2 passes, three times in a row; watched_processes() keeps, for each pid, every distinct line it saw, and its return type is unchanged; no file but tests/module/adoption/capture/step/step/helpers.py is changed",
    "interface": "",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Draft models: causes, outcomes, findings, results, record and entries",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/adoption/screen/draft/__init__.py",
      "src/hscaffold/model/module/adoption/screen/draft/enums.py",
      "src/hscaffold/model/module/adoption/screen/draft/finding/__init__.py",
      "src/hscaffold/model/module/adoption/screen/draft/finding/finding.py",
      "src/hscaffold/model/module/adoption/screen/draft/finding/exception/__init__.py",
      "src/hscaffold/model/module/adoption/screen/draft/finding/exception/draft_finding_exceptions.py",
      "src/hscaffold/model/module/adoption/screen/draft/result/__init__.py",
      "src/hscaffold/model/module/adoption/screen/draft/result/result.py",
      "src/hscaffold/model/module/adoption/screen/draft/result/exception/__init__.py",
      "src/hscaffold/model/module/adoption/screen/draft/result/exception/draft_result_exceptions.py",
      "src/hscaffold/model/module/adoption/screen/draft/record/__init__.py",
      "src/hscaffold/model/module/adoption/screen/draft/record/record.py",
      "src/hscaffold/model/module/adoption/screen/draft/record/exception/__init__.py",
      "src/hscaffold/model/module/adoption/screen/draft/record/exception/draft_record_exceptions.py",
      "src/hscaffold/model/module/adoption/screen/draft/record/entry/__init__.py",
      "src/hscaffold/model/module/adoption/screen/draft/record/entry/entry.py",
      "src/hscaffold/model/module/adoption/screen/draft/record/entry/exception/__init__.py",
      "src/hscaffold/model/module/adoption/screen/draft/record/entry/exception/draft_entry_exceptions.py",
      "docs/tickets/T7.10/PLAN.md"
    ],
    "brief": "Write the Pydantic models of the screen drawing in src/hscaffold/model/module/adoption/screen/draft/, exactly as the interface below says, until the tests of K01 pass. Model them on ScreenInventory and FoundScreen (src/hscaffold/model/module/adoption/screen/), which show the validator, exception and alias style.\n\nSpecifications applied: UC-F10-08 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), S-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md), NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md).\n\nRules (AGENT.md, D37, D38): models import only hscaffold.model and hscaffold.core.exception and never log. No @classmethod. Enums are @unique in draft/enums.py, sorted by name, with their members under Attributes. The exceptions are grouped in <model>_exceptions.py, base first, the others sorted, and re-exported by exception/__init__.py with a sorted __all__. Messages read \"Invalid <field>: {value!r}.\" then \"Must be ...\", one sentence per line, the first ending with # noqa: E501 when there are two. Google docstrings on every class and method.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.adoption.screen.draft. All models are Pydantic v2 BaseModel with model_config extra=\"forbid\" and frozen=True. DraftRecord and DraftEntry also use alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True and serialize_by_alias=True, as ScreenInventory does. Every field has Field(description=...) and a validate_<field> validator in mode=\"before\" that raises its own exception. None becomes the default where there is one. A bool is refused where an int is expected. Strings are stripped and an empty one is refused.\n\nhscaffold.model.module.adoption.screen.draft.enums (both @unique StrEnum, sorted by name):\n- class DraftCause(StrEnum): MISSING_SOURCE = \"missing-source\", NO_MARK = \"no-mark\", NO_SOURCE = \"no-source\", SECTION = \"section\", UNKNOWN_STATE = \"unknown-state\"\n- class DraftOutcome(StrEnum): PROPOSAL = \"proposal\", REFUSED = \"refused\", SKELETON = \"skeleton\", UNCHANGED = \"unchanged\", UNOWNED = \"unowned\", WRITTEN = \"written\"\n\nhscaffold.model.module.adoption.screen.draft.finding.finding:\n- class DraftFinding(BaseModel): LINE_MIN: ClassVar[int] = 1; line: int (an int of at least LINE_MIN); statement: str (non-empty, stripped); cause: DraftCause (a member or its value)\nhscaffold.model.module.adoption.screen.draft.finding.exception (re-exports with a sorted __all__, from draft_finding_exceptions.py):\n- SEInvalidDraftFindingException(SEInvalidModelException), then SEDraftFindingInvalidCause, SEDraftFindingInvalidLine, SEDraftFindingInvalidStatement, each subclassing SEInvalidDraftFindingException\n\nhscaffold.model.module.adoption.screen.draft.result.result:\n- class DraftResult(BaseModel): WAITING_ITEMS_MIN: ClassVar[int] = 0; interface: str (non-empty); route: str (starts with \"/\"); outcome: DraftOutcome; page: Optional[str] = None (a root-relative POSIX path: no backslash, no leading \"/\", no drive letter, no \"..\" segment); waiting_items: int = 0 (at least WAITING_ITEMS_MIN: the statements still marked \"(Proposed)\"); findings: List[DraftFinding] = [] (None becomes [])\nhscaffold.model.module.adoption.screen.draft.result.exception (from draft_result_exceptions.py):\n- SEInvalidDraftResultException(SEInvalidModelException), then SEDraftResultInvalidFindings, SEDraftResultInvalidInterface, SEDraftResultInvalidOutcome, SEDraftResultInvalidPage, SEDraftResultInvalidRoute, SEDraftResultInvalidWaitingItems\n\nhscaffold.model.module.adoption.screen.draft.record.entry.entry:\n- class DraftEntry(BaseModel): DIGEST_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"; interface: str (non-empty); route: str (starts with \"/\"); page: str (root-relative POSIX path under the same rule as DraftResult.page, ending with \".md\"); digest: str (matches DIGEST_PATTERN); skeleton: bool (a real bool only)\nhscaffold.model.module.adoption.screen.draft.record.entry.exception (from draft_entry_exceptions.py):\n- SEInvalidDraftEntryException(SEInvalidModelException), then SEDraftEntryInvalidDigest, SEDraftEntryInvalidInterface, SEDraftEntryInvalidPage, SEDraftEntryInvalidRoute, SEDraftEntryInvalidSkeleton\n\nhscaffold.model.module.adoption.screen.draft.record.record:\n- class DraftRecord(BaseModel): VERSION_MIN: ClassVar[int] = 1; version: int = 1 (None becomes VERSION_MIN; an int of at least VERSION_MIN); entries: List[DraftEntry] = [] (None becomes [])\n  - @model_validator(mode=\"after\") def validate_unique_entries(self) -> DraftRecord: raises SEDraftRecordDuplicateEntry when two entries share (interface, route)\n  - def entry(self, interface: str, route: str) -> Optional[DraftEntry]\n  - def with_entry(self, entry: DraftEntry) -> DraftRecord: a copy in which the entry with the same (interface, route) is replaced, or the entry is added, with the entries sorted by (interface, route)\nhscaffold.model.module.adoption.screen.draft.record.exception (from draft_record_exceptions.py):\n- SEInvalidDraftRecordException(SEInvalidModelException), then SEDraftRecordDuplicateEntry, SEDraftRecordInvalidEntries, SEDraftRecordInvalidVersion\n\nSEInvalidModelException is imported from hscaffold.core.exception.",
    "done_when": "`uv run pytest tests/model/module/adoption/screen/draft -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/adoption/screen/draft` is clean.",
    "interface": "Package hscaffold.model.module.adoption.screen.draft. All models are Pydantic v2 BaseModel with model_config extra=\"forbid\" and frozen=True. DraftRecord and DraftEntry also use alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True and serialize_by_alias=True, as ScreenInventory does. Every field has Field(description=...) and a validate_<field> validator in mode=\"before\" that raises its own exception. None becomes the default where there is one. A bool is refused where an int is expected. Strings are stripped and an empty one is refused.\n\nhscaffold.model.module.adoption.screen.draft.enums (both @unique StrEnum, sorted by name):\n- class DraftCause(StrEnum): MISSING_SOURCE = \"missing-source\", NO_MARK = \"no-mark\", NO_SOURCE = \"no-source\", SECTION = \"section\", UNKNOWN_STATE = \"unknown-state\"\n- class DraftOutcome(StrEnum): PROPOSAL = \"proposal\", REFUSED = \"refused\", SKELETON = \"skeleton\", UNCHANGED = \"unchanged\", UNOWNED = \"unowned\", WRITTEN = \"written\"\n\nhscaffold.model.module.adoption.screen.draft.finding.finding:\n- class DraftFinding(BaseModel): LINE_MIN: ClassVar[int] = 1; line: int (an int of at least LINE_MIN); statement: str (non-empty, stripped); cause: DraftCause (a member or its value)\nhscaffold.model.module.adoption.screen.draft.finding.exception (re-exports with a sorted __all__, from draft_finding_exceptions.py):\n- SEInvalidDraftFindingException(SEInvalidModelException), then SEDraftFindingInvalidCause, SEDraftFindingInvalidLine, SEDraftFindingInvalidStatement, each subclassing SEInvalidDraftFindingException\n\nhscaffold.model.module.adoption.screen.draft.result.result:\n- class DraftResult(BaseModel): WAITING_ITEMS_MIN: ClassVar[int] = 0; interface: str (non-empty); route: str (starts with \"/\"); outcome: DraftOutcome; page: Optional[str] = None (a root-relative POSIX path: no backslash, no leading \"/\", no drive letter, no \"..\" segment); waiting_items: int = 0 (at least WAITING_ITEMS_MIN: the statements still marked \"(Proposed)\"); findings: List[DraftFinding] = [] (None becomes [])\nhscaffold.model.module.adoption.screen.draft.result.exception (from draft_result_exceptions.py):\n- SEInvalidDraftResultException(SEInvalidModelException), then SEDraftResultInvalidFindings, SEDraftResultInvalidInterface, SEDraftResultInvalidOutcome, SEDraftResultInvalidPage, SEDraftResultInvalidRoute, SEDraftResultInvalidWaitingItems\n\nhscaffold.model.module.adoption.screen.draft.record.entry.entry:\n- class DraftEntry(BaseModel): DIGEST_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"; interface: str (non-empty); route: str (starts with \"/\"); page: str (root-relative POSIX path under the same rule as DraftResult.page, ending with \".md\"); digest: str (matches DIGEST_PATTERN); skeleton: bool (a real bool only)\nhscaffold.model.module.adoption.screen.draft.record.entry.exception (from draft_entry_exceptions.py):\n- SEInvalidDraftEntryException(SEInvalidModelException), then SEDraftEntryInvalidDigest, SEDraftEntryInvalidInterface, SEDraftEntryInvalidPage, SEDraftEntryInvalidRoute, SEDraftEntryInvalidSkeleton\n\nhscaffold.model.module.adoption.screen.draft.record.record:\n- class DraftRecord(BaseModel): VERSION_MIN: ClassVar[int] = 1; version: int = 1 (None becomes VERSION_MIN; an int of at least VERSION_MIN); entries: List[DraftEntry] = [] (None becomes [])\n  - @model_validator(mode=\"after\") def validate_unique_entries(self) -> DraftRecord: raises SEDraftRecordDuplicateEntry when two entries share (interface, route)\n  - def entry(self, interface: str, route: str) -> Optional[DraftEntry]\n  - def with_entry(self, entry: DraftEntry) -> DraftRecord: a copy in which the entry with the same (interface, route) is replaced, or the entry is added, with the entries sorted by (interface, route)\nhscaffold.model.module.adoption.screen.draft.record.exception (from draft_record_exceptions.py):\n- SEInvalidDraftRecordException(SEInvalidModelException), then SEDraftRecordDuplicateEntry, SEDraftRecordInvalidEntries, SEDraftRecordInvalidVersion\n\nSEInvalidModelException is imported from hscaffold.core.exception.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "SpecCoverageFile.cover fills the covered-by cell of a screen row",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/module/spec/coverage/file/file.py"
    ],
    "brief": "Add the public method cover to SpecCoverageFile in src/hscaffold/module/spec/coverage/file/file.py, as the interface below says, until the tests that K02 added to tests/module/spec/coverage/file/test_file.py pass. This class is the only one that reads and writes a coverage file (AGENT.md: one class per entity), which is why the drawing fills Covered by through it. Reuse its parsing (_read, _parse, _cells, _escape) and write through its TextFile, so that every other byte of the file stays the same and an unchanged file is not touched.\n\nSpecifications applied: E-F4-03 Coverage row (docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md), UC-F10-08 step 6 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), NFR-REL-01 (docs/specs/05-non-functional/reliability-and-repeatability.md).\n\nRules: AGENT.md file shape (the method goes under \"Publicly Exposed Methods\", sync before async), logging (DEBUG for decisions, INFO for what was written, ERROR before a raise), and a Google docstring with Args, Returns and Raises.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.coverage.file.file.SpecCoverageFile is an existing class. Its constructor is unchanged: SpecCoverageFile(root: Path, folder: str, owner: str, logger: Optional[Logger] = None), where folder is the retro-specs folder relative to the root. It gets one new public method:\n- def cover(self, kind: CodeItemKind, item: str, page_id: str) -> bool\n  It writes page_id (a specification ID such as \"S-F1-01\") into the Covered by cell of the row with that kind and item when the cell is empty, and leaves every other byte of the file unchanged.\n  Returns: True when the file was written. False when the file does not exist, has no such row, or its cell is not empty (already page_id, or anything a person wrote, which is never overwritten).\n  Raises: SESpecCoverageUnreadable (from hscaffold.module.spec.exception) when the file exists but cannot be read or parsed.\nCodeItemKind comes from hscaffold.model.extension.pack.enums. The screen rows of T7.08 are kind CodeItemKind.SCREEN with item \"<route> (Proposed)\" (ScreenCoverage.PROPOSED = \" (Proposed)\" in hscaffold.module.adoption.screen.coverage.coverage).",
    "done_when": "`uv run pytest tests/module/spec/coverage -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/spec/coverage/file/file.py` is clean.",
    "interface": "hscaffold.module.spec.coverage.file.file.SpecCoverageFile is an existing class. Its constructor is unchanged: SpecCoverageFile(root: Path, folder: str, owner: str, logger: Optional[Logger] = None), where folder is the retro-specs folder relative to the root. It gets one new public method:\n- def cover(self, kind: CodeItemKind, item: str, page_id: str) -> bool\n  It writes page_id (a specification ID such as \"S-F1-01\") into the Covered by cell of the row with that kind and item when the cell is empty, and leaves every other byte of the file unchanged.\n  Returns: True when the file was written. False when the file does not exist, has no such row, or its cell is not empty (already page_id, or anything a person wrote, which is never overwritten).\n  Raises: SESpecCoverageUnreadable (from hscaffold.module.spec.exception) when the file exists but cannot be read or parsed.\nCodeItemKind comes from hscaffold.model.extension.pack.enums. The screen rows of T7.08 are kind CodeItemKind.SCREEN with item \"<route> (Proposed)\" (ScreenCoverage.PROPOSED = \" (Proposed)\" in hscaffold.module.adoption.screen.coverage.coverage).",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Drawing errors, DrawingSource and DraftRecordFile",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/adoption/screen/spec/__init__.py",
      "src/hscaffold/module/adoption/screen/spec/exception/__init__.py",
      "src/hscaffold/module/adoption/screen/spec/exception/drawing_errors.py",
      "src/hscaffold/module/adoption/screen/spec/source/__init__.py",
      "src/hscaffold/module/adoption/screen/spec/source/source.py",
      "src/hscaffold/module/adoption/screen/spec/record/__init__.py",
      "src/hscaffold/module/adoption/screen/spec/record/record.py"
    ],
    "brief": "Create the package src/hscaffold/module/adoption/screen/spec/ with its error family, DrawingSource and DraftRecordFile, exactly as the interface below says, until tests/module/adoption/screen/spec/exception, source and record (written by K03) pass. The brief part of the interface belongs to K12: do not write it here.\n\nModel the code on the existing classes:\n- the errors on src/hscaffold/module/adoption/screen/exception/screen_errors.py;\n- DrawingSource on src/hscaffold/module/adoption/capture/source/source.py, which it subclasses. Find the retro-specs folder the way src/hscaffold/module/adoption/screen/step/step.py does. Read the inventory with ScreenInventoryFile and the manifest with ScreenshotManifestFile (src/hscaffold/module/spec/screenshot/manifest/manifest.py), where the capture step of T7.09 writes it;\n- DraftRecordFile on ScreenInventoryFile (src/hscaffold/module/adoption/screen/inventory/inventory.py), with TextFile.replace_text so that the same record gives the same bytes and an unchanged file is not touched.\n\nSpecifications applied: UC-F10-08 steps 2-3 and error flow 2a (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), E-F10-04 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-04-screenshot.md), the gui and specs sections of docs/technical/configuration.md, NFR-REL-01 and NFR-REL-07 (docs/specs/05-non-functional/reliability-and-repeatability.md), NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md).\n\nRules: AGENT.md (one class per file, the exceptions grouped in drawing_errors.py and re-exported with a sorted __all__, a logger stored by each class and never passed, ERROR logged before each raise, messages one sentence per line, open files with encoding=\"utf-8\", Google docstrings), and the layers of D54: module may import engine, extension, core and model.\n\nInterface (the tests and the code meet on it): Errors: hscaffold.module.adoption.screen.spec.exception re-exports, with a sorted __all__, the classes of drawing_errors.py:\n- class SEDrawingError(SEScreenError), with SEScreenError from hscaffold.module.adoption.screen.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n- class SEDrawingAgentFailedError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE: the agent failed, timed out, did not finish or answered no page\n- class SEDrawingInputMissingError(SEDrawingError); EXIT_CODE = ExitCode.USAGE (2): no inventory or no screenshots\n- class SEDrawingRecordUnreadableError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE\n- class SEDrawingWriteRefusedError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE: a file of the project changed while the read-only agent ran\nEach is built as SEXxx(cause: str, action: str), like every SEError of the engine, and exposes .cause and .action. ExitCode comes from hscaffold.core.exception.enums.\n\nhscaffold.module.adoption.screen.spec.source.source:\n- class DrawingSource(CaptureSource), with CaptureSource from hscaffold.module.adoption.capture.source.source. It inherits interfaces() -> List[InterfaceConfig] ([] when gui is not declared), settings(), folder() (the screenshots folder, relative to the root), accounts(), base_url() and targets().\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def config(self) -> HarnessConfig: the validated harness.yaml of the root\n  - def specs_folder(self) -> str: specs.folder of harness.yaml, else SpecFlow.DEFAULT_FOLDER, in POSIX form\n  - def retro_folder(self) -> str: the retro-specs folder in which the screen step (T7.08) writes screen-inventory.json and the coverage files, in POSIX form\n  - def inventory(self) -> ScreenInventory: raises SEDrawingInputMissingError when ScreenInventoryFile(root, retro_folder()).read() is None, its action naming the step that finds the screens (hscaffold adopt)\n  - def manifest_entries(self) -> List[ScreenshotEntry]: the entries of the screenshots manifest (ScreenshotManifestFile, gui-manifest.json in folder()) written by the capture step (T7.09). Raises SEDrawingInputMissingError when the manifest is missing or holds no entry, its action naming the capture step\n  - def entries_of(self, screen: FoundScreen, entries: Sequence[ScreenshotEntry]) -> List[ScreenshotEntry]: the entries whose route equals screen.route, sorted by path\n\nhscaffold.module.adoption.screen.spec.record.record:\n- class DraftRecordFile\n  - NAME: ClassVar[str] = \"screen-drawing.json\"; INDENT_SPACES: ClassVar[int] = 2\n  - def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None, where folder is the retro-specs folder relative to the root\n  - @property def path(self) -> Path: root / folder / NAME\n  - def read(self) -> DraftRecord: an empty DraftRecord when the file does not exist. Raises SEDrawingRecordUnreadableError when the file cannot be read or validated\n  - def write(self, record: DraftRecord) -> bool: JSON with sort_keys=True, INDENT_SPACES and a final line feed, the entries sorted by (interface, route). Returns True when written, False when the file already held the same text. Raises SEDrawingRecordUnreadableError when the file cannot be written\n  - def digest(self, paths: Sequence[Path], template: str) -> str: \"sha256:\" plus the hex SHA-256 of the bytes of each path in the given order, then of the UTF-8 template text. A missing path counts as no bytes\n\nhscaffold.module.adoption.screen.spec.brief.brief:\n- class DrawingBrief\n  - TEMPLATE: ClassVar[str] = \"adoption/screen/brief.md\", below AppConfigFile().templates(), that is src/hscaffold/conf/templates/adoption/screen/brief.md\n  - ANSWER_KEY: ClassVar[str] = \"page\"\n  - def __init__(self, logger: Optional[Logger] = None) -> None\n  - def drawing_brief(self, screen: FoundScreen, files: Sequence[str], screenshots: Sequence[str], template: str) -> str: the template filled through TemplateRenderer with the route, the interface, the files (root-relative POSIX, one per line), the states of the screen, the screenshots (root-relative POSIX, one per line), the text of the screen page template, the answer key, the mark \"(Proposed)\" and the source syntax. It names files and never copies their contents. Raises SETemplateVariableMissing when a placeholder has no value\n  - def retry_brief(self, brief: str, findings: Sequence[DraftFinding]) -> str: the brief followed by one line per finding, \"Line <line>: <cause value>: <statement>\"\n\nStatement syntax (BR-F10-05, UC-F10-08 step 4): a drawn statement holds the mark \"(Proposed)\" and one source, either \"Source: `<path>#L<line>`\" for a code file and its line or \"Source: `<path>`\" for a screenshot. The path is root-relative with forward slashes.\n\nModels used: DraftRecord and DraftEntry (hscaffold.model.module.adoption.screen.draft.record.record and record.entry.entry), DraftFinding (hscaffold.model.module.adoption.screen.draft.finding.finding), ScreenInventory and FoundScreen (hscaffold.model.module.adoption.screen.inventory.inventory and found.found), ScreenshotEntry (hscaffold.model.module.spec.screenshot.manifest.entry.entry).",
    "done_when": "`uv run pytest tests/module/adoption/screen/spec/exception tests/module/adoption/screen/spec/source tests/module/adoption/screen/spec/record -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/adoption/screen/spec` is clean.",
    "interface": "Errors: hscaffold.module.adoption.screen.spec.exception re-exports, with a sorted __all__, the classes of drawing_errors.py:\n- class SEDrawingError(SEScreenError), with SEScreenError from hscaffold.module.adoption.screen.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n- class SEDrawingAgentFailedError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE: the agent failed, timed out, did not finish or answered no page\n- class SEDrawingInputMissingError(SEDrawingError); EXIT_CODE = ExitCode.USAGE (2): no inventory or no screenshots\n- class SEDrawingRecordUnreadableError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE\n- class SEDrawingWriteRefusedError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE: a file of the project changed while the read-only agent ran\nEach is built as SEXxx(cause: str, action: str), like every SEError of the engine, and exposes .cause and .action. ExitCode comes from hscaffold.core.exception.enums.\n\nhscaffold.module.adoption.screen.spec.source.source:\n- class DrawingSource(CaptureSource), with CaptureSource from hscaffold.module.adoption.capture.source.source. It inherits interfaces() -> List[InterfaceConfig] ([] when gui is not declared), settings(), folder() (the screenshots folder, relative to the root), accounts(), base_url() and targets().\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def config(self) -> HarnessConfig: the validated harness.yaml of the root\n  - def specs_folder(self) -> str: specs.folder of harness.yaml, else SpecFlow.DEFAULT_FOLDER, in POSIX form\n  - def retro_folder(self) -> str: the retro-specs folder in which the screen step (T7.08) writes screen-inventory.json and the coverage files, in POSIX form\n  - def inventory(self) -> ScreenInventory: raises SEDrawingInputMissingError when ScreenInventoryFile(root, retro_folder()).read() is None, its action naming the step that finds the screens (hscaffold adopt)\n  - def manifest_entries(self) -> List[ScreenshotEntry]: the entries of the screenshots manifest (ScreenshotManifestFile, gui-manifest.json in folder()) written by the capture step (T7.09). Raises SEDrawingInputMissingError when the manifest is missing or holds no entry, its action naming the capture step\n  - def entries_of(self, screen: FoundScreen, entries: Sequence[ScreenshotEntry]) -> List[ScreenshotEntry]: the entries whose route equals screen.route, sorted by path\n\nhscaffold.module.adoption.screen.spec.record.record:\n- class DraftRecordFile\n  - NAME: ClassVar[str] = \"screen-drawing.json\"; INDENT_SPACES: ClassVar[int] = 2\n  - def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None, where folder is the retro-specs folder relative to the root\n  - @property def path(self) -> Path: root / folder / NAME\n  - def read(self) -> DraftRecord: an empty DraftRecord when the file does not exist. Raises SEDrawingRecordUnreadableError when the file cannot be read or validated\n  - def write(self, record: DraftRecord) -> bool: JSON with sort_keys=True, INDENT_SPACES and a final line feed, the entries sorted by (interface, route). Returns True when written, False when the file already held the same text. Raises SEDrawingRecordUnreadableError when the file cannot be written\n  - def digest(self, paths: Sequence[Path], template: str) -> str: \"sha256:\" plus the hex SHA-256 of the bytes of each path in the given order, then of the UTF-8 template text. A missing path counts as no bytes\n\nhscaffold.module.adoption.screen.spec.brief.brief:\n- class DrawingBrief\n  - TEMPLATE: ClassVar[str] = \"adoption/screen/brief.md\", below AppConfigFile().templates(), that is src/hscaffold/conf/templates/adoption/screen/brief.md\n  - ANSWER_KEY: ClassVar[str] = \"page\"\n  - def __init__(self, logger: Optional[Logger] = None) -> None\n  - def drawing_brief(self, screen: FoundScreen, files: Sequence[str], screenshots: Sequence[str], template: str) -> str: the template filled through TemplateRenderer with the route, the interface, the files (root-relative POSIX, one per line), the states of the screen, the screenshots (root-relative POSIX, one per line), the text of the screen page template, the answer key, the mark \"(Proposed)\" and the source syntax. It names files and never copies their contents. Raises SETemplateVariableMissing when a placeholder has no value\n  - def retry_brief(self, brief: str, findings: Sequence[DraftFinding]) -> str: the brief followed by one line per finding, \"Line <line>: <cause value>: <statement>\"\n\nStatement syntax (BR-F10-05, UC-F10-08 step 4): a drawn statement holds the mark \"(Proposed)\" and one source, either \"Source: `<path>#L<line>`\" for a code file and its line or \"Source: `<path>`\" for a screenshot. The path is root-relative with forward slashes.\n\nModels used: DraftRecord and DraftEntry (hscaffold.model.module.adoption.screen.draft.record.record and record.entry.entry), DraftFinding (hscaffold.model.module.adoption.screen.draft.finding.finding), ScreenInventory and FoundScreen (hscaffold.model.module.adoption.screen.inventory.inventory and found.found), ScreenshotEntry (hscaffold.model.module.spec.screenshot.manifest.entry.entry).",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "DrawingBrief and the brief template of the drawing agent",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/adoption/screen/spec/brief/__init__.py",
      "src/hscaffold/module/adoption/screen/spec/brief/brief.py",
      "src/hscaffold/conf/templates/adoption/screen/brief.md"
    ],
    "brief": "Write DrawingBrief and its template, src/hscaffold/conf/templates/adoption/screen/brief.md, as the brief part of the interface below says, until tests/module/adoption/screen/spec/brief (written by K03) passes. Model them on MockupGeneration.brief (src/hscaffold/module/spec/mockup/generation/generation.py) and its template src/hscaffold/conf/templates/spec/mockup/brief.md, which also asks a read-only agent for one JSON object. The renderer knows kebab-case names only, and the template holds no icon.\n\nThe template tells the agent the following (UC-F10-08 step 4 and AI involvement):\n- It reads only the files and screenshots listed and the screen page template given, and writes nothing.\n- It answers one JSON object whose key \"page\" holds the Markdown of the page's sections, from the first \"## \" heading on: the sections of the template, in order and none blank. These cover the purpose, the personas the accounts show, the fields and columns, the actions, and one States row per state reached.\n- Every statement is marked \"(Proposed)\" and followed by \"Source: `<path>#L<line>`\" or \"Source: `<screenshot path>`\".\n- It writes only what the code and the screenshots show, never what the application should do (BR-F4-04), never removes a mark, and never confirms a page (BR-F10-05).\nThe package __init__.py of screen/spec/ belongs to K11: do not create it.\n\nSpecifications applied: UC-F10-08 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-05 and BR-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/), BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), REQ-T06-02 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), NFR-SEC-02 and NFR-SEC-08 (docs/specs/05-non-functional/security.md): the brief names files and never copies their contents.\n\nRules: AGENT.md and D38 (Markdown only in conf/templates/<owner>/, kebab-case placeholder names, British English, no em dash).\n\nInterface (the tests and the code meet on it): Errors: hscaffold.module.adoption.screen.spec.exception re-exports, with a sorted __all__, the classes of drawing_errors.py:\n- class SEDrawingError(SEScreenError), with SEScreenError from hscaffold.module.adoption.screen.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n- class SEDrawingAgentFailedError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE: the agent failed, timed out, did not finish or answered no page\n- class SEDrawingInputMissingError(SEDrawingError); EXIT_CODE = ExitCode.USAGE (2): no inventory or no screenshots\n- class SEDrawingRecordUnreadableError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE\n- class SEDrawingWriteRefusedError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE: a file of the project changed while the read-only agent ran\nEach is built as SEXxx(cause: str, action: str), like every SEError of the engine, and exposes .cause and .action. ExitCode comes from hscaffold.core.exception.enums.\n\nhscaffold.module.adoption.screen.spec.source.source:\n- class DrawingSource(CaptureSource), with CaptureSource from hscaffold.module.adoption.capture.source.source. It inherits interfaces() -> List[InterfaceConfig] ([] when gui is not declared), settings(), folder() (the screenshots folder, relative to the root), accounts(), base_url() and targets().\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def config(self) -> HarnessConfig: the validated harness.yaml of the root\n  - def specs_folder(self) -> str: specs.folder of harness.yaml, else SpecFlow.DEFAULT_FOLDER, in POSIX form\n  - def retro_folder(self) -> str: the retro-specs folder in which the screen step (T7.08) writes screen-inventory.json and the coverage files, in POSIX form\n  - def inventory(self) -> ScreenInventory: raises SEDrawingInputMissingError when ScreenInventoryFile(root, retro_folder()).read() is None, its action naming the step that finds the screens (hscaffold adopt)\n  - def manifest_entries(self) -> List[ScreenshotEntry]: the entries of the screenshots manifest (ScreenshotManifestFile, gui-manifest.json in folder()) written by the capture step (T7.09). Raises SEDrawingInputMissingError when the manifest is missing or holds no entry, its action naming the capture step\n  - def entries_of(self, screen: FoundScreen, entries: Sequence[ScreenshotEntry]) -> List[ScreenshotEntry]: the entries whose route equals screen.route, sorted by path\n\nhscaffold.module.adoption.screen.spec.record.record:\n- class DraftRecordFile\n  - NAME: ClassVar[str] = \"screen-drawing.json\"; INDENT_SPACES: ClassVar[int] = 2\n  - def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None, where folder is the retro-specs folder relative to the root\n  - @property def path(self) -> Path: root / folder / NAME\n  - def read(self) -> DraftRecord: an empty DraftRecord when the file does not exist. Raises SEDrawingRecordUnreadableError when the file cannot be read or validated\n  - def write(self, record: DraftRecord) -> bool: JSON with sort_keys=True, INDENT_SPACES and a final line feed, the entries sorted by (interface, route). Returns True when written, False when the file already held the same text. Raises SEDrawingRecordUnreadableError when the file cannot be written\n  - def digest(self, paths: Sequence[Path], template: str) -> str: \"sha256:\" plus the hex SHA-256 of the bytes of each path in the given order, then of the UTF-8 template text. A missing path counts as no bytes\n\nhscaffold.module.adoption.screen.spec.brief.brief:\n- class DrawingBrief\n  - TEMPLATE: ClassVar[str] = \"adoption/screen/brief.md\", below AppConfigFile().templates(), that is src/hscaffold/conf/templates/adoption/screen/brief.md\n  - ANSWER_KEY: ClassVar[str] = \"page\"\n  - def __init__(self, logger: Optional[Logger] = None) -> None\n  - def drawing_brief(self, screen: FoundScreen, files: Sequence[str], screenshots: Sequence[str], template: str) -> str: the template filled through TemplateRenderer with the route, the interface, the files (root-relative POSIX, one per line), the states of the screen, the screenshots (root-relative POSIX, one per line), the text of the screen page template, the answer key, the mark \"(Proposed)\" and the source syntax. It names files and never copies their contents. Raises SETemplateVariableMissing when a placeholder has no value\n  - def retry_brief(self, brief: str, findings: Sequence[DraftFinding]) -> str: the brief followed by one line per finding, \"Line <line>: <cause value>: <statement>\"\n\nStatement syntax (BR-F10-05, UC-F10-08 step 4): a drawn statement holds the mark \"(Proposed)\" and one source, either \"Source: `<path>#L<line>`\" for a code file and its line or \"Source: `<path>`\" for a screenshot. The path is root-relative with forward slashes.\n\nModels used: DraftRecord and DraftEntry (hscaffold.model.module.adoption.screen.draft.record.record and record.entry.entry), DraftFinding (hscaffold.model.module.adoption.screen.draft.finding.finding), ScreenInventory and FoundScreen (hscaffold.model.module.adoption.screen.inventory.inventory and found.found), ScreenshotEntry (hscaffold.model.module.spec.screenshot.manifest.entry.entry).",
    "done_when": "`uv run pytest tests/module/adoption/screen/spec/brief -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/adoption/screen/spec/brief` is clean.",
    "interface": "Errors: hscaffold.module.adoption.screen.spec.exception re-exports, with a sorted __all__, the classes of drawing_errors.py:\n- class SEDrawingError(SEScreenError), with SEScreenError from hscaffold.module.adoption.screen.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n- class SEDrawingAgentFailedError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE: the agent failed, timed out, did not finish or answered no page\n- class SEDrawingInputMissingError(SEDrawingError); EXIT_CODE = ExitCode.USAGE (2): no inventory or no screenshots\n- class SEDrawingRecordUnreadableError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE\n- class SEDrawingWriteRefusedError(SEDrawingError); EXIT_CODE = ExitCode.FAILURE: a file of the project changed while the read-only agent ran\nEach is built as SEXxx(cause: str, action: str), like every SEError of the engine, and exposes .cause and .action. ExitCode comes from hscaffold.core.exception.enums.\n\nhscaffold.module.adoption.screen.spec.source.source:\n- class DrawingSource(CaptureSource), with CaptureSource from hscaffold.module.adoption.capture.source.source. It inherits interfaces() -> List[InterfaceConfig] ([] when gui is not declared), settings(), folder() (the screenshots folder, relative to the root), accounts(), base_url() and targets().\n  - def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n  - def config(self) -> HarnessConfig: the validated harness.yaml of the root\n  - def specs_folder(self) -> str: specs.folder of harness.yaml, else SpecFlow.DEFAULT_FOLDER, in POSIX form\n  - def retro_folder(self) -> str: the retro-specs folder in which the screen step (T7.08) writes screen-inventory.json and the coverage files, in POSIX form\n  - def inventory(self) -> ScreenInventory: raises SEDrawingInputMissingError when ScreenInventoryFile(root, retro_folder()).read() is None, its action naming the step that finds the screens (hscaffold adopt)\n  - def manifest_entries(self) -> List[ScreenshotEntry]: the entries of the screenshots manifest (ScreenshotManifestFile, gui-manifest.json in folder()) written by the capture step (T7.09). Raises SEDrawingInputMissingError when the manifest is missing or holds no entry, its action naming the capture step\n  - def entries_of(self, screen: FoundScreen, entries: Sequence[ScreenshotEntry]) -> List[ScreenshotEntry]: the entries whose route equals screen.route, sorted by path\n\nhscaffold.module.adoption.screen.spec.record.record:\n- class DraftRecordFile\n  - NAME: ClassVar[str] = \"screen-drawing.json\"; INDENT_SPACES: ClassVar[int] = 2\n  - def __init__(self, root: Path, folder: str, logger: Optional[Logger] = None) -> None, where folder is the retro-specs folder relative to the root\n  - @property def path(self) -> Path: root / folder / NAME\n  - def read(self) -> DraftRecord: an empty DraftRecord when the file does not exist. Raises SEDrawingRecordUnreadableError when the file cannot be read or validated\n  - def write(self, record: DraftRecord) -> bool: JSON with sort_keys=True, INDENT_SPACES and a final line feed, the entries sorted by (interface, route). Returns True when written, False when the file already held the same text. Raises SEDrawingRecordUnreadableError when the file cannot be written\n  - def digest(self, paths: Sequence[Path], template: str) -> str: \"sha256:\" plus the hex SHA-256 of the bytes of each path in the given order, then of the UTF-8 template text. A missing path counts as no bytes\n\nhscaffold.module.adoption.screen.spec.brief.brief:\n- class DrawingBrief\n  - TEMPLATE: ClassVar[str] = \"adoption/screen/brief.md\", below AppConfigFile().templates(), that is src/hscaffold/conf/templates/adoption/screen/brief.md\n  - ANSWER_KEY: ClassVar[str] = \"page\"\n  - def __init__(self, logger: Optional[Logger] = None) -> None\n  - def drawing_brief(self, screen: FoundScreen, files: Sequence[str], screenshots: Sequence[str], template: str) -> str: the template filled through TemplateRenderer with the route, the interface, the files (root-relative POSIX, one per line), the states of the screen, the screenshots (root-relative POSIX, one per line), the text of the screen page template, the answer key, the mark \"(Proposed)\" and the source syntax. It names files and never copies their contents. Raises SETemplateVariableMissing when a placeholder has no value\n  - def retry_brief(self, brief: str, findings: Sequence[DraftFinding]) -> str: the brief followed by one line per finding, \"Line <line>: <cause value>: <statement>\"\n\nStatement syntax (BR-F10-05, UC-F10-08 step 4): a drawn statement holds the mark \"(Proposed)\" and one source, either \"Source: `<path>#L<line>`\" for a code file and its line or \"Source: `<path>`\" for a screenshot. The path is root-relative with forward slashes.\n\nModels used: DraftRecord and DraftEntry (hscaffold.model.module.adoption.screen.draft.record.record and record.entry.entry), DraftFinding (hscaffold.model.module.adoption.screen.draft.finding.finding), ScreenInventory and FoundScreen (hscaffold.model.module.adoption.screen.inventory.inventory and found.found), ScreenshotEntry (hscaffold.model.module.spec.screenshot.manifest.entry.entry).",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "DrawnPage: statements, waiting marks, skeleton body and page assembly",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/adoption/screen/spec/page/__init__.py",
      "src/hscaffold/module/adoption/screen/spec/page/page.py"
    ],
    "brief": "Write DrawnPage, exactly as the interface below says, until tests/module/adoption/screen/spec/page (written by K04) passes. DrawnPage is the one place where the statement syntax of a drawn page is parsed, and DraftCheck (K14) and ScreenDrawing (K16) reuse it.\n\nHow to build it:\n- Read the shipped gui-screen template (spec-screen-templates in src/hscaffold/conf/app.yaml, rendered by SpecScreenTemplate in src/hscaffold/module/spec/screen/screen.py) to see the layout of its States table.\n- Build the status line with the icons class that SpecPageTemplate.status uses (src/hscaffold/module/spec/page/template/template.py), taking the 🔄 icon of the proposed status followed by \"drawn from the code\".\n- assemble must keep what SpecPageTemplate.page builds around the body.\n- skeleton_body must give a body that passes DraftCheck and SpecCheck.\n\nSpecifications applied: UC-F10-08 postconditions, step 4, alternative flows 3a and 4a and error flow 3b (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), UC-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-02-specify-a-screen-and-its-states.md), BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), BR-F4-03 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), E-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), NFR-PLAT-03 (docs/specs/05-non-functional/platforms.md).\n\nRules: AGENT.md (one class, constants as ClassVar under Attributes, a logger stored by the class, DEBUG for decisions, no module-level code, Google docstrings, British English).\n\nInterface (the tests and the code meet on it): Statement syntax (BR-F10-05, UC-F10-08 step 4): the body of a page runs from its first \"## \" heading to the line before its closing \"---\" rule, or to the end. A statement is a non-blank line of the body, outside code fences, that is not a heading, not a table header row (the row followed by a separator), not a table separator row (\"| --- |\") and not an HTML comment. A drawn statement holds the mark \"(Proposed)\" and one source, either \"Source: `<path>#L<line>`\" for a code file and its line or \"Source: `<path>`\" for a screenshot. The path is root-relative with forward slashes.\n\nhscaffold.module.adoption.screen.spec.page.page:\n- class DrawnPage\n  - MARK: ClassVar[str] = \"(Proposed)\"\n  - SOURCE_PATTERN: ClassVar[str] = r\"Source: `(?P<path>[^`#]+)(?:#L(?P<line>[0-9]+))?`\"\n  - STATUS_WORD: ClassVar[str] = \"drawn from the code\"\n  - PROPOSAL_SUFFIX: ClassVar[str] = \".proposal.md\"\n  - STATES_HEADING: ClassVar[str] = \"## States\"\n  - def __init__(self, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None, where DocumentIcons is the icon class that SpecFolder and SpecPageTemplate use, and a new one is made when None\n  - def status_line(self) -> str: \"**Status:** 🔄 drawn from the code\", with the 🔄 icon of the proposed status, then STATUS_WORD\n  - def body_of(self, text: str) -> str: the body as defined above\n  - def statement_lines(self, text: str) -> List[Tuple[int, str]]: the 1-based line within text and the stripped line of every statement of text\n  - def state_rows(self, text: str) -> List[Tuple[int, str]]: the 1-based line and the stripped first cell of every data row of the table under STATES_HEADING\n  - def waiting_count(self, text: str) -> int: the number of statements that still hold MARK\n  - def statement_line(self, statement: str, source: str) -> str: \"<statement> (Proposed). Source: `<source>`\", with the statement's final full stop left out\n  - def skeleton_body(self, template: str, screen: FoundScreen, screenshots: Sequence[ScreenshotEntry]) -> str: a body with every \"## \" section of the template, in order and none blank, drawn from the inventory only (the route, its file and its states). Every line is a statement made with statement_line(), sourced to \"<screen.file>#L<screen.line>\", or for a state to the screenshot of that state when there is one. There is one States row per state of the screen\n  - def assemble(self, created: str, body: str) -> str: the page text created by SpecPageCreation, with its \"**Status:**\" line replaced by status_line() and its template sections replaced by body. The breadcrumb, the heading, the closing \"---\" rule and the footer are kept\n  - def proposal_of(self, page: Path) -> Path: \"<page stem>.proposal.md\" beside the page\n\nModels used: FoundScreen (hscaffold.model.module.adoption.screen.found.found) and ScreenshotEntry (hscaffold.model.module.spec.screenshot.manifest.entry.entry).",
    "done_when": "`uv run pytest tests/module/adoption/screen/spec/page -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/adoption/screen/spec/page` is clean.",
    "interface": "Statement syntax (BR-F10-05, UC-F10-08 step 4): the body of a page runs from its first \"## \" heading to the line before its closing \"---\" rule, or to the end. A statement is a non-blank line of the body, outside code fences, that is not a heading, not a table header row (the row followed by a separator), not a table separator row (\"| --- |\") and not an HTML comment. A drawn statement holds the mark \"(Proposed)\" and one source, either \"Source: `<path>#L<line>`\" for a code file and its line or \"Source: `<path>`\" for a screenshot. The path is root-relative with forward slashes.\n\nhscaffold.module.adoption.screen.spec.page.page:\n- class DrawnPage\n  - MARK: ClassVar[str] = \"(Proposed)\"\n  - SOURCE_PATTERN: ClassVar[str] = r\"Source: `(?P<path>[^`#]+)(?:#L(?P<line>[0-9]+))?`\"\n  - STATUS_WORD: ClassVar[str] = \"drawn from the code\"\n  - PROPOSAL_SUFFIX: ClassVar[str] = \".proposal.md\"\n  - STATES_HEADING: ClassVar[str] = \"## States\"\n  - def __init__(self, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None, where DocumentIcons is the icon class that SpecFolder and SpecPageTemplate use, and a new one is made when None\n  - def status_line(self) -> str: \"**Status:** 🔄 drawn from the code\", with the 🔄 icon of the proposed status, then STATUS_WORD\n  - def body_of(self, text: str) -> str: the body as defined above\n  - def statement_lines(self, text: str) -> List[Tuple[int, str]]: the 1-based line within text and the stripped line of every statement of text\n  - def state_rows(self, text: str) -> List[Tuple[int, str]]: the 1-based line and the stripped first cell of every data row of the table under STATES_HEADING\n  - def waiting_count(self, text: str) -> int: the number of statements that still hold MARK\n  - def statement_line(self, statement: str, source: str) -> str: \"<statement> (Proposed). Source: `<source>`\", with the statement's final full stop left out\n  - def skeleton_body(self, template: str, screen: FoundScreen, screenshots: Sequence[ScreenshotEntry]) -> str: a body with every \"## \" section of the template, in order and none blank, drawn from the inventory only (the route, its file and its states). Every line is a statement made with statement_line(), sourced to \"<screen.file>#L<screen.line>\", or for a state to the screenshot of that state when there is one. There is one States row per state of the screen\n  - def assemble(self, created: str, body: str) -> str: the page text created by SpecPageCreation, with its \"**Status:**\" line replaced by status_line() and its template sections replaced by body. The breadcrumb, the heading, the closing \"---\" rule and the footer are kept\n  - def proposal_of(self, page: Path) -> Path: \"<page stem>.proposal.md\" beside the page\n\nModels used: FoundScreen (hscaffold.model.module.adoption.screen.found.found) and ScreenshotEntry (hscaffold.model.module.spec.screenshot.manifest.entry.entry).",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "DrawingAgent: one read-only agent run per screen, with writes refused",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/adoption/screen/spec/agent/__init__.py",
      "src/hscaffold/module/adoption/screen/spec/agent/agent.py"
    ],
    "brief": "Write DrawingAgent, exactly as the interface below says, until tests/module/adoption/screen/spec/agent (written by K06) passes. Model it on MockupGeneration.tool_for and generate (src/hscaffold/module/spec/mockup/generation/generation.py): build the request through AgentRunRequestBuilder with the read-only tools, run it through AgentRunFactory (never the AgentRun constructor), and read the structured answer.\n\nTake a snapshot of the project's files before and after the run: their root-relative POSIX path with (size, mtime_ns), skipping IGNORED. Any file changed, added or removed fails the run with SEDrawingWriteRefusedError, before the answer is used, so the engine writes nothing (UC-F10-08 error flow 4b, acceptance criterion 4). Never log the brief, the prompt or the answer: log only the task ID, the adapter ID and the status.\n\nSpecifications applied: REQ-T06-02 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md), I-T06-01 (docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md), UC-F10-08 step 3 and error flow 4b (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), NFR-SEC-02 and NFR-SEC-05 (docs/specs/05-non-functional/security.md), NFR-PLAT-01 (docs/specs/05-non-functional/platforms.md).\n\nRules: AGENT.md (lifecycle: the run is built by its factory, async methods after sync ones, ERROR logged before each raise, the cause kept with raise ... from error, catch specific types).\n\nInterface (the tests and the code meet on it): hscaffold.module.adoption.screen.spec.agent.agent:\n- class DrawingAgent\n  - TIMEOUT_S: ClassVar[int] = 1800\n  - IGNORED: ClassVar[Tuple[str, ...]] = (\".git\",)\n  - def __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None, with AiToolAdapter from hscaffold.extension.adapter.ai.tool and AdapterLookup from hscaffold.extension.adapter.lookup.lookup\n  - def drawing_tool(self, config: HarnessConfig) -> Optional[AiToolAdapter]: the adapter given, else the first of AdapterLookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT), else None\n  - async def draw(self, adapter: AiToolAdapter, task_id: str, brief: str) -> str: builds the request with AgentRunRequestBuilder().build(task_id, AgentKind.TICKET_WRITER, brief, str(root), TIMEOUT_S), with its tools replaced by list(AgentRunRequestBuilder.READ_ONLY_TOOLS). It records (size, mtime_ns) of every file below the root, but those under IGNORED, before and after the run, and runs AgentRunFactory(adapter, request).create().execute(). It returns the stripped string of the structured answer under DrawingBrief.ANSWER_KEY (\"page\").\n    Raises SEDrawingWriteRefusedError when any file changed, appeared or vanished during the run, before the answer is read. Its cause names the first such path, root-relative POSIX.\n    Raises SEDrawingAgentFailedError when the run raises SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable, ends with a status other than AgentStatus.DONE, or answers no non-empty string under \"page\".\n  The brief, the prompt and the answer are never logged.\nThe errors come from hscaffold.module.adoption.screen.spec.exception: SEDrawingAgentFailedError and SEDrawingWriteRefusedError, both subclasses of SEDrawingError(SEScreenError), built as (cause, action). AgentRunRequestBuilder is in hscaffold.engine.orchestrator.run.agent.request and AgentRunFactory in hscaffold.engine.orchestrator.run.agent.factory.factory. AgentKind and AgentStatus come from hscaffold.model.extension.adapter.ai.run.enums. DrawingBrief.ANSWER_KEY = \"page\" (hscaffold.module.adoption.screen.spec.brief.brief).",
    "done_when": "`uv run pytest tests/module/adoption/screen/spec/agent -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/adoption/screen/spec/agent` is clean.",
    "interface": "hscaffold.module.adoption.screen.spec.agent.agent:\n- class DrawingAgent\n  - TIMEOUT_S: ClassVar[int] = 1800\n  - IGNORED: ClassVar[Tuple[str, ...]] = (\".git\",)\n  - def __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None, with AiToolAdapter from hscaffold.extension.adapter.ai.tool and AdapterLookup from hscaffold.extension.adapter.lookup.lookup\n  - def drawing_tool(self, config: HarnessConfig) -> Optional[AiToolAdapter]: the adapter given, else the first of AdapterLookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT), else None\n  - async def draw(self, adapter: AiToolAdapter, task_id: str, brief: str) -> str: builds the request with AgentRunRequestBuilder().build(task_id, AgentKind.TICKET_WRITER, brief, str(root), TIMEOUT_S), with its tools replaced by list(AgentRunRequestBuilder.READ_ONLY_TOOLS). It records (size, mtime_ns) of every file below the root, but those under IGNORED, before and after the run, and runs AgentRunFactory(adapter, request).create().execute(). It returns the stripped string of the structured answer under DrawingBrief.ANSWER_KEY (\"page\").\n    Raises SEDrawingWriteRefusedError when any file changed, appeared or vanished during the run, before the answer is read. Its cause names the first such path, root-relative POSIX.\n    Raises SEDrawingAgentFailedError when the run raises SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable, ends with a status other than AgentStatus.DONE, or answers no non-empty string under \"page\".\n  The brief, the prompt and the answer are never logged.\nThe errors come from hscaffold.module.adoption.screen.spec.exception: SEDrawingAgentFailedError and SEDrawingWriteRefusedError, both subclasses of SEDrawingError(SEScreenError), built as (cause, action). AgentRunRequestBuilder is in hscaffold.engine.orchestrator.run.agent.request and AgentRunFactory in hscaffold.engine.orchestrator.run.agent.factory.factory. AgentKind and AgentStatus come from hscaffold.model.extension.adapter.ai.run.enums. DrawingBrief.ANSWER_KEY = \"page\" (hscaffold.module.adoption.screen.spec.brief.brief).",
    "wave": 4
  },
  {
    "id": "K19",
    "title": "READMEs of the specification module and of conf for covered-by and the brief template",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/spec/README.md",
      "src/hscaffold/conf/README.md"
    ],
    "brief": "Update two READMEs for T7.10, following the readme skill (.claude/skills/readme/) and TKT-29. Draw no graph and do not touch any .graphify/ folder.\n- src/hscaffold/module/spec/README.md: document the new SpecCoverageFile.cover in the coverage part. It fills an empty Covered by cell with a page ID, never overwrites what a person wrote, and leaves the rest of the file unchanged. Say that the screen drawing of module/adoption/screen/spec/ uses it.\n- src/hscaffold/conf/README.md: add a row for templates/adoption/screen/brief.md to the templates table. It is the brief of the read-only agent that draws a screen page from the route's files and the screenshots, answering one JSON object under \"page\", and is read by module/adoption/screen/spec/brief/brief.py.\n\nLink E-F4-03 (docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md), UC-F10-08 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md) and REQ-T06-02 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md) with paths relative to each README. Write in British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "DraftCheck: the engine checks sections, marks, sources and states",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/adoption/screen/spec/check/__init__.py",
      "src/hscaffold/module/adoption/screen/spec/check/check.py"
    ],
    "brief": "Write DraftCheck, exactly as the interface below says, until tests/module/adoption/screen/spec/check (written by K05) passes. It is the engine's check, not the agent's (UC-F10-08, AI involvement).\n\nHow to build it:\n- Parse statements and States rows with DrawnPage (statement_lines, state_rows, MARK, SOURCE_PATTERN, src/hscaffold/module/adoption/screen/spec/page/page.py), never with a second parser.\n- List the template's sections with SpecPageTemplate.sections (src/hscaffold/module/spec/page/template/template.py).\n- Resolve a source path against the root and refuse anything that leaves it (NFR-SEC-05). Count a file's lines by reading it as UTF-8 with encoding=\"utf-8\"; an unreadable file is a MISSING_SOURCE.\n- The check never writes.\n\nSpecifications applied: UC-F10-08 step 5 and error flows 5a and 5b (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), BR-F4-03 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), E-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/data/e-f10-02-screen-state.md), NFR-SEC-05 (docs/specs/05-non-functional/security.md).\n\nRules: AGENT.md (logging levels, WARNING for a refused statement, Google docstrings).\n\nInterface (the tests and the code meet on it): Statement syntax (BR-F10-05, UC-F10-08 step 4): the body of a page runs from its first \"## \" heading to the line before its closing \"---\" rule, or to the end. A statement is a non-blank line of the body, outside code fences, that is not a heading, not a table header row (the row followed by a separator), not a table separator row (\"| --- |\") and not an HTML comment. A drawn statement holds the mark \"(Proposed)\" and one source, either \"Source: `<path>#L<line>`\" for a code file and its line or \"Source: `<path>`\" for a screenshot. The path is root-relative with forward slashes. The States section is \"## States\", and the first cell of each of its data rows is the state.\n\nhscaffold.module.adoption.screen.spec.check.check:\n- class DraftCheck\n  - def __init__(self, root: Path, page: Optional[DrawnPage] = None, template: Optional[SpecPageTemplate] = None, logger: Optional[Logger] = None) -> None, with DrawnPage from hscaffold.module.adoption.screen.spec.page.page and SpecPageTemplate from hscaffold.module.spec.page.template.template, new ones when None\n  - def section_problems(self, body: str, template: str) -> List[DraftFinding]: one DraftCause.SECTION finding per \"## \" section of the template that is missing, out of order or blank in the body, and per extra \"## \" section of the body. Its line is the heading's line in the body, else 1, and its statement is the heading\n  - def source_problems(self, body: str) -> List[DraftFinding]: DraftCause.NO_MARK for a statement without \"(Proposed)\"; DraftCause.NO_SOURCE for one without a source; DraftCause.MISSING_SOURCE for one whose path is absolute, holds a backslash or a \"..\" segment, is not a file below the root, or whose #L<line> is past the end of the file\n  - def state_problems(self, body: str, states: Sequence[str]) -> List[DraftFinding]: DraftCause.UNKNOWN_STATE for each States row whose state is not in states\n  - def problems(self, body: str, template: str, states: Sequence[str]) -> List[DraftFinding]: the findings of all three, sorted by line then cause value. Empty when the draft may be written\n  Lines are 1-based within body. The check only reads files and never writes.\n\nModels used: DraftFinding (hscaffold.model.module.adoption.screen.draft.finding.finding: line: int, statement: str, cause: DraftCause) and DraftCause (hscaffold.model.module.adoption.screen.draft.enums: MISSING_SOURCE, NO_MARK, NO_SOURCE, SECTION, UNKNOWN_STATE).",
    "done_when": "`uv run pytest tests/module/adoption/screen/spec/check -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/adoption/screen/spec/check` is clean.",
    "interface": "Statement syntax (BR-F10-05, UC-F10-08 step 4): the body of a page runs from its first \"## \" heading to the line before its closing \"---\" rule, or to the end. A statement is a non-blank line of the body, outside code fences, that is not a heading, not a table header row (the row followed by a separator), not a table separator row (\"| --- |\") and not an HTML comment. A drawn statement holds the mark \"(Proposed)\" and one source, either \"Source: `<path>#L<line>`\" for a code file and its line or \"Source: `<path>`\" for a screenshot. The path is root-relative with forward slashes. The States section is \"## States\", and the first cell of each of its data rows is the state.\n\nhscaffold.module.adoption.screen.spec.check.check:\n- class DraftCheck\n  - def __init__(self, root: Path, page: Optional[DrawnPage] = None, template: Optional[SpecPageTemplate] = None, logger: Optional[Logger] = None) -> None, with DrawnPage from hscaffold.module.adoption.screen.spec.page.page and SpecPageTemplate from hscaffold.module.spec.page.template.template, new ones when None\n  - def section_problems(self, body: str, template: str) -> List[DraftFinding]: one DraftCause.SECTION finding per \"## \" section of the template that is missing, out of order or blank in the body, and per extra \"## \" section of the body. Its line is the heading's line in the body, else 1, and its statement is the heading\n  - def source_problems(self, body: str) -> List[DraftFinding]: DraftCause.NO_MARK for a statement without \"(Proposed)\"; DraftCause.NO_SOURCE for one without a source; DraftCause.MISSING_SOURCE for one whose path is absolute, holds a backslash or a \"..\" segment, is not a file below the root, or whose #L<line> is past the end of the file\n  - def state_problems(self, body: str, states: Sequence[str]) -> List[DraftFinding]: DraftCause.UNKNOWN_STATE for each States row whose state is not in states\n  - def problems(self, body: str, template: str, states: Sequence[str]) -> List[DraftFinding]: the findings of all three, sorted by line then cause value. Empty when the draft may be written\n  Lines are 1-based within body. The check only reads files and never writes.\n\nModels used: DraftFinding (hscaffold.model.module.adoption.screen.draft.finding.finding: line: int, statement: str, cause: DraftCause) and DraftCause (hscaffold.model.module.adoption.screen.draft.enums: MISSING_SOURCE, NO_MARK, NO_SOURCE, SECTION, UNKNOWN_STATE).",
    "wave": 5
  },
  {
    "id": "K16",
    "title": "ScreenDrawing and DrawingReport: one page per screen, coverage and counts",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K09",
      "K10",
      "K11",
      "K12",
      "K13",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/adoption/screen/spec/drawing/__init__.py",
      "src/hscaffold/module/adoption/screen/spec/drawing/drawing.py",
      "src/hscaffold/module/adoption/screen/spec/report/__init__.py",
      "src/hscaffold/module/adoption/screen/spec/report/report.py"
    ],
    "brief": "Write ScreenDrawing, which orchestrates the drawing, and DrawingReport, the S-F10-01 counts, exactly as the interface below says, until tests/module/adoption/screen/spec/drawing and tests/module/adoption/screen/spec/report (written by K07) pass.\n\nHow to build it:\n- Compose the classes of K10 to K15: DrawingSource, DraftRecordFile, DrawingBrief, DrawingAgent, DrawnPage, DraftCheck and SpecCoverageFile.cover.\n- Use the existing SpecPageCreation (src/hscaffold/module/spec/page/creation.py) to create each new page with its next free ID, README Contents row, navigation and ID record under the ID lock. Then replace its text with DrawnPage.assemble through TextFile.\n- Get the gui-screen template text with SpecScreenTemplate.kind_for and text, as SpecPageCreation._page_texts does.\n- ScreenCoverage (src/hscaffold/module/adoption/screen/coverage/coverage.py) gives the owner of each screen's coverage row through items().\n- Draw every screen before writing anything, so that a write refused by the agent leaves every folder unchanged (acceptance criterion 4).\n- A refused page writes nothing and is printed with its named statements (NFR-REL-07).\n- A screen already recorded with the same digest touches no file (NFR-REL-01).\n- A changed screen gets its draft as the .proposal.md beside the page and never changes a confirmed statement (acceptance criterion 5).\n- Read the report's wording from S-F10-01 and print through TerminalConsole.line with LineKind, as ApplicationCaptureReport does (src/hscaffold/module/adoption/capture/report/report.py).\n\nSpecifications applied: UC-F10-08 with its main, alternative and error flows (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), FL-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md), BR-F10-01, BR-F10-05 and BR-F10-06 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/), BR-F4-03 and BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/), E-F4-03 (docs/specs/02-functional/f04-specifications/data/e-f4-03-coverage-row.md), S-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md), REQ-T06-02 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md), D28 (docs/specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md), and NFR-REL-01, NFR-REL-07, NFR-SEC-02, NFR-SEC-05, NFR-PLAT-01 and NFR-PLAT-03 (docs/specs/05-non-functional/).\n\nRules: AGENT.md (no logic in data, match/case on DraftOutcome, a logger per class and never passed, no secret or page text logged, async after sync, Google docstrings). Do not change the files of K10 to K15: report a gap in them through blocked_by.\n\nInterface (the tests and the code meet on it): hscaffold.module.adoption.screen.spec.drawing.drawing:\n- class ScreenDrawing\n  - TITLE: ClassVar[str] = \"{interface} screen {route}\": the title of a new page, given to SpecPageCreation\n  - TASK_PREFIX: ClassVar[str] = \"screen-spec-\"\n  - RETRIES: ClassVar[int] = 1\n  - results: List[DraftResult]: one per screen of the inventory, in inventory order, empty until draw_screens returns\n  - def __init__(self, root: Path, console: TerminalConsole, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n  - def owner_of(self, interface: InterfaceConfig) -> Optional[str]: interface.screens_owner when it matches SpecPageCreation.OWNER_PATTERN, else None\n  - async def draw_screens(self) -> ExitCode\nBehaviour of draw_screens:\n  1. When no graphical interface is declared, it returns ExitCode.SUCCESS, writes nothing and leaves results empty (BR-F10-01).\n  2. When there is no inventory or no screenshots (SEDrawingInputMissingError from DrawingSource), it prints the cause (LineKind.FAILED) and the action (LineKind.NEXT_STEP), writes nothing and returns ExitCode.USAGE (2).\n  3. For each screen: owner None gives DraftOutcome.UNOWNED. When the DraftRecord entry has the same digest (DraftRecordFile.digest of the route file, the screenshots and the template) and the same skeleton flag, and the page exists, the outcome is UNCHANGED, waiting_items is counted from the page and no file is touched. Otherwise the body is either the skeleton (DrawnPage.skeleton_body, when no AI tool is configured) or the agent's draft (DrawingBrief.drawing_brief, then DrawingAgent.draw with task ID TASK_PREFIX plus the slug of the interface and route). The body is checked by DraftCheck.problems against the gui-screen template and the screen's states plus the states of its screenshots. A draft with problems is retried RETRIES time with DrawingBrief.retry_brief, then it is REFUSED with its findings. An SEDrawingAgentFailedError makes the screen REFUSED.\n  4. SEDrawingWriteRefusedError: it prints the error, writes nothing at all and returns ExitCode.FAILURE.\n  5. Writes happen only after every screen is drawn. A new page is created through SpecPageCreation.create_all([SpecPageRequest(kind=\"s\", owner=owner, title=TITLE)]), then replaced by DrawnPage.assemble(created, body). Its outcome is WRITTEN, or SKELETON when no AI tool is configured. A screen that already has a record entry gets its new draft written to DrawnPage.proposal_of(page) and the page is left untouched (PROPOSAL). The record entry is saved with DraftRecordFile.write. ScreenCoverage(root, retro).write(inventory, interfaces) adds any missing screen row, then SpecCoverageFile(root, retro, owner).cover(CodeItemKind.SCREEN, route + ScreenCoverage.PROPOSED, page_id) fills Covered by.\n  6. It calls DrawingReport(console).print_results(results, agent_needed=<no AI tool>), then returns ExitCode.FAILURE when a page was refused, else ExitCode.SUCCESS.\n\nhscaffold.module.adoption.screen.spec.report.report:\n- class DrawingReport\n  - LABELS: ClassVar[Dict[DraftOutcome, str]]: one label per outcome\n  - AGENT_NEEDED: ClassVar[str] = \"An AI coding tool is needed to draw the rest of each page.\"\n  - def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n  - def result_line(self, result: DraftResult) -> str: the label of the outcome, the route, the page when there is one, and for a refused page each finding as \"line <n>: <statement>\"\n  - def counts_line(self, results: Sequence[DraftResult]) -> str: \"<n> pages written, <n> refused, <n> statements waiting for confirmation.\", where written counts WRITTEN, SKELETON and PROPOSAL, refused counts REFUSED, and waiting sums DraftResult.waiting_items\n  - def print_results(self, results: Sequence[DraftResult], agent_needed: bool) -> None: one console line per result, then the counts line, then AGENT_NEEDED (LineKind.NEXT_STEP) when agent_needed\n\nStatement syntax: a drawn statement holds \"(Proposed)\" and \"Source: `<path>#L<line>`\" or \"Source: `<path>`\", with a root-relative forward-slash path.\nModels: DraftResult (hscaffold.model.module.adoption.screen.draft.result.result: interface, route, outcome, page, waiting_items, findings), DraftOutcome (hscaffold.model.module.adoption.screen.draft.enums: PROPOSAL, REFUSED, SKELETON, UNCHANGED, UNOWNED, WRITTEN). TerminalConsole comes from hscaffold.core.terminal.output.console.console, LineKind from hscaffold.core.terminal.output.theme.enums and ExitCode from hscaffold.core.exception.enums.",
    "done_when": "`uv run pytest tests/module/adoption/screen/spec -n 2`, `uv run pytest tests/module/spec/coverage -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/adoption/screen/spec` is clean.",
    "interface": "hscaffold.module.adoption.screen.spec.drawing.drawing:\n- class ScreenDrawing\n  - TITLE: ClassVar[str] = \"{interface} screen {route}\": the title of a new page, given to SpecPageCreation\n  - TASK_PREFIX: ClassVar[str] = \"screen-spec-\"\n  - RETRIES: ClassVar[int] = 1\n  - results: List[DraftResult]: one per screen of the inventory, in inventory order, empty until draw_screens returns\n  - def __init__(self, root: Path, console: TerminalConsole, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n  - def owner_of(self, interface: InterfaceConfig) -> Optional[str]: interface.screens_owner when it matches SpecPageCreation.OWNER_PATTERN, else None\n  - async def draw_screens(self) -> ExitCode\nBehaviour of draw_screens:\n  1. When no graphical interface is declared, it returns ExitCode.SUCCESS, writes nothing and leaves results empty (BR-F10-01).\n  2. When there is no inventory or no screenshots (SEDrawingInputMissingError from DrawingSource), it prints the cause (LineKind.FAILED) and the action (LineKind.NEXT_STEP), writes nothing and returns ExitCode.USAGE (2).\n  3. For each screen: owner None gives DraftOutcome.UNOWNED. When the DraftRecord entry has the same digest (DraftRecordFile.digest of the route file, the screenshots and the template) and the same skeleton flag, and the page exists, the outcome is UNCHANGED, waiting_items is counted from the page and no file is touched. Otherwise the body is either the skeleton (DrawnPage.skeleton_body, when no AI tool is configured) or the agent's draft (DrawingBrief.drawing_brief, then DrawingAgent.draw with task ID TASK_PREFIX plus the slug of the interface and route). The body is checked by DraftCheck.problems against the gui-screen template and the screen's states plus the states of its screenshots. A draft with problems is retried RETRIES time with DrawingBrief.retry_brief, then it is REFUSED with its findings. An SEDrawingAgentFailedError makes the screen REFUSED.\n  4. SEDrawingWriteRefusedError: it prints the error, writes nothing at all and returns ExitCode.FAILURE.\n  5. Writes happen only after every screen is drawn. A new page is created through SpecPageCreation.create_all([SpecPageRequest(kind=\"s\", owner=owner, title=TITLE)]), then replaced by DrawnPage.assemble(created, body). Its outcome is WRITTEN, or SKELETON when no AI tool is configured. A screen that already has a record entry gets its new draft written to DrawnPage.proposal_of(page) and the page is left untouched (PROPOSAL). The record entry is saved with DraftRecordFile.write. ScreenCoverage(root, retro).write(inventory, interfaces) adds any missing screen row, then SpecCoverageFile(root, retro, owner).cover(CodeItemKind.SCREEN, route + ScreenCoverage.PROPOSED, page_id) fills Covered by.\n  6. It calls DrawingReport(console).print_results(results, agent_needed=<no AI tool>), then returns ExitCode.FAILURE when a page was refused, else ExitCode.SUCCESS.\n\nhscaffold.module.adoption.screen.spec.report.report:\n- class DrawingReport\n  - LABELS: ClassVar[Dict[DraftOutcome, str]]: one label per outcome\n  - AGENT_NEEDED: ClassVar[str] = \"An AI coding tool is needed to draw the rest of each page.\"\n  - def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n  - def result_line(self, result: DraftResult) -> str: the label of the outcome, the route, the page when there is one, and for a refused page each finding as \"line <n>: <statement>\"\n  - def counts_line(self, results: Sequence[DraftResult]) -> str: \"<n> pages written, <n> refused, <n> statements waiting for confirmation.\", where written counts WRITTEN, SKELETON and PROPOSAL, refused counts REFUSED, and waiting sums DraftResult.waiting_items\n  - def print_results(self, results: Sequence[DraftResult], agent_needed: bool) -> None: one console line per result, then the counts line, then AGENT_NEEDED (LineKind.NEXT_STEP) when agent_needed\n\nStatement syntax: a drawn statement holds \"(Proposed)\" and \"Source: `<path>#L<line>`\" or \"Source: `<path>`\", with a root-relative forward-slash path.\nModels: DraftResult (hscaffold.model.module.adoption.screen.draft.result.result: interface, route, outcome, page, waiting_items, findings), DraftOutcome (hscaffold.model.module.adoption.screen.draft.enums: PROPOSAL, REFUSED, SKELETON, UNCHANGED, UNOWNED, WRITTEN). TerminalConsole comes from hscaffold.core.terminal.output.console.console, LineKind from hscaffold.core.terminal.output.theme.enums and ExitCode from hscaffold.core.exception.enums.",
    "wave": 6
  },
  {
    "id": "K17",
    "title": "The draw stage of adopt and its step AdoptDrawStep",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K16"
    ],
    "files": [
      "src/hscaffold/model/module/adoption/step/enums.py",
      "src/hscaffold/module/adoption/draw/__init__.py",
      "src/hscaffold/module/adoption/draw/step/__init__.py",
      "src/hscaffold/module/adoption/draw/step/step.py"
    ],
    "brief": "Add the member DRAW = \"draw\" to AdoptStage, right after CAPTURE and before IMPORTER, with its Attributes line. Keep the other members, their order and the Notes, adding a note that DRAW follows CAPTURE because it draws from the screenshots. Then write AdoptDrawStep in src/hscaffold/module/adoption/draw/step/step.py, so that AdoptStepRegistry finds it through its MODULE pattern with no change to the registry or the flow. The step is thin: it only calls ScreenDrawing and keeps its exit code and results. Model it on AdoptCaptureStep (src/hscaffold/module/adoption/capture/step/step.py). Make the tests of K08 pass without breaking the other adoption tests.\n\nSpecifications applied: UC-F10-08 trigger and error flow 2a (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), FL-F10-02 step 4 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md), BR-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md), Repository layout (docs/specs/03-technical/repository-layout.md).\n\nRules: AGENT.md (lifecycle: a step is an AdoptStep, an AsyncRunnable, built by the step factory; a logger stored and never passed to super().__init__; Google docstrings).\n\nInterface (the tests and the code meet on it): hscaffold.model.module.adoption.step.enums.AdoptStage gets a new member, DRAW = \"draw\", placed right after CAPTURE and before IMPORTER and documented under Attributes as \"DRAW: Draw the screen specifications from the code and the screenshots.\" The other members and their order are unchanged.\n\nhscaffold.module.adoption.draw.step.step:\n- class AdoptDrawStep(AdoptStep), with AdoptStep from hscaffold.module.adoption.step.step\n  - STAGE: ClassVar[AdoptStage] = AdoptStage.DRAW\n  - results: List[DraftResult]: empty until perform ends\n  - def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n  - async def perform(self) -> None: sets self.exit_code to await ScreenDrawing(self.state.root, self.console).draw_screens() and copies the drawing's results into self.results\nAdoptStepRegistry() finds AdoptDrawStep through its MODULE pattern (hscaffold.module.adoption.{stage}.step.step), with no change to the registry or the flow.\nScreenDrawing (hscaffold.module.adoption.screen.spec.drawing.drawing) returns ExitCode.SUCCESS and writes nothing when no gui is declared, and returns ExitCode.USAGE (2) after printing the step to run first when the screen inventory or the screenshots are missing.\nAdoptState comes from hscaffold.model.module.adoption.state.state, Registry from hscaffold.extension.registry.registry, DraftResult from hscaffold.model.module.adoption.screen.draft.result.result and ExitCode from hscaffold.core.exception.enums.",
    "done_when": "`uv run pytest tests/model/module/adoption/step tests/module/adoption/draw -n 2`, `uv run pytest tests/module/adoption -n 2`, `uv run pytest tests/model/module/adoption -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/adoption/draw src/hscaffold/model/module/adoption/step` is clean.",
    "interface": "hscaffold.model.module.adoption.step.enums.AdoptStage gets a new member, DRAW = \"draw\", placed right after CAPTURE and before IMPORTER and documented under Attributes as \"DRAW: Draw the screen specifications from the code and the screenshots.\" The other members and their order are unchanged.\n\nhscaffold.module.adoption.draw.step.step:\n- class AdoptDrawStep(AdoptStep), with AdoptStep from hscaffold.module.adoption.step.step\n  - STAGE: ClassVar[AdoptStage] = AdoptStage.DRAW\n  - results: List[DraftResult]: empty until perform ends\n  - def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n  - async def perform(self) -> None: sets self.exit_code to await ScreenDrawing(self.state.root, self.console).draw_screens() and copies the drawing's results into self.results\nAdoptStepRegistry() finds AdoptDrawStep through its MODULE pattern (hscaffold.module.adoption.{stage}.step.step), with no change to the registry or the flow.\nScreenDrawing (hscaffold.module.adoption.screen.spec.drawing.drawing) returns ExitCode.SUCCESS and writes nothing when no gui is declared, and returns ExitCode.USAGE (2) after printing the step to run first when the screen inventory or the screenshots are missing.\nAdoptState comes from hscaffold.model.module.adoption.state.state, Registry from hscaffold.extension.registry.registry, DraftResult from hscaffold.model.module.adoption.screen.draft.result.result and ExitCode from hscaffold.core.exception.enums.",
    "wave": 7
  },
  {
    "id": "K18",
    "title": "READMEs of the adoption module and its models",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K16",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/adoption/README.md",
      "src/hscaffold/model/module/adoption/README.md"
    ],
    "brief": "Update src/hscaffold/module/adoption/README.md and src/hscaffold/model/module/adoption/README.md for T7.10, following the readme skill (.claude/skills/readme/) and TKT-29. Draw no graph and do not touch any .graphify/ folder.\n\nIn module/adoption/README.md:\n- Mark T7.10 as built in the status badge, the NOTE and the \"What the roadmap delivers\" table. The places are module/adoption/screen/spec/, model/module/adoption/screen/draft/ and module/adoption/draw/step/.\n- Describe in \"How it works\", in prose, the draw step after the capture: the inputs (inventory and screenshots manifest, exit 2 when either is missing); the read-only agent and its brief; the engine's check of sections, marks, sources and states; the retry once; the skeleton without an AI tool; writing only after every screen is drawn; the proposal beside an already drawn page; the record screen-drawing.json; the coverage rows' Covered by; and the S-F10-01 counts.\n- Update the Mermaid diagram and the Structure section.\nIn model/module/adoption/README.md, describe the draft models (DraftCause, DraftOutcome, DraftFinding, DraftResult, DraftRecord, DraftEntry) and the new AdoptStage.DRAW.\n\nLink the specification pages by ID with paths relative to each README: UC-F10-08 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md), FL-F10-02 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/flows/fl-f10-02-from-an-existing-application-to-screen-specifications.md), BR-F10-05 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), S-F10-01 (docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/screens/s-f10-01-mock-up-and-screenshot-report.md), REQ-T06-02 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md), D28 (docs/specs/06-decisions/product/d28-gui-mock-ups-and-screenshots.md). Write in British English with no em dash, and state only what the code does.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/adoption` print nothing.",
    "interface": "",
    "wave": 8
  }
]
```

</details>
