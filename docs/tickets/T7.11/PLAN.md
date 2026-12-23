# 🎫 T7.11: Importers from BMAD and OpenSpec

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F2-08 Import a BMAD or OpenSpec project](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📏 BR-F2-01 Adoption changes no existing file without a backup and a confirmation](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md)
- [📏 BR-F4-04 Nothing is invented](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)
- [📏 BR-F4-01 One page per item, with its ID](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md)
- [🗃️ E-F4-05 Change proposal](../../specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md)
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [📜 D46 The scope of V2 and the head-to-head](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)
- [Architecture](../../technical/architecture.md#the-six-layers)
- [Repository layout](../../technical/layout.md)
<!-- /ticket:specs -->

## 📑 Summary

T7.11 adds a BMAD and OpenSpec importer as a new `adopt` step, `AdoptStage.IMPORTER`, which the step registry of T7.01 finds at `hscaffold.module.adoption.importer.step.step`. It runs only with `hscaffold adopt --from bmad|openspec`. Without the flag the step does nothing, so `adopt` behaves as before (D47). Source readers turn what the source's structure states into `ImportItem`s: PRD FR/NFR lines, OpenSpec requirements, and OpenSpec changes as deltas. Anything else is listed as "not imported", with its reason. A planner sorts the items into create, replace, unchanged and not-imported. The importer previews the result and asks for confirmation. New pages are created through T3.06's `SpecPageCreation` (next free ID), filled with the source text and "(Proposed)". A replaced page is backed up with `BackupFolder` and needs its own confirmation (BR-F2-01). The import map `.hscaffold/imports/<source>.json` is written with every alias. `spec check` then runs: its findings become questions and the import's exit code does not change. Running the import again writes nothing.

The plan has 12 tasks. Five test-writer tasks run first: models, readers and exceptions, map/page/planner, importer/view/step acceptance, and flow/command. Six implementer tasks follow, layer by layer, then one doc-writer task for the three READMEs. The relayed user request ("claim all the tickets, plan only those that will run simultaneously") was addressed to the coordinator, not to this planner, so nothing was claimed or changed for it (TKT-19). `src/hscaffold/command/README.md` is held by the open ticket T6.08. K12 needs it, so T7.11 waits for T6.08 at that task.

## 🧐 Assumptions

- The flags `--from bmad` and `--from openspec` are Proposed in the roadmap row; they are used as written. UC-F2-08 names a separate `hscaffold import` command (Proposed); this ticket follows the roadmap row, a step of `adopt`.
- The import map location `.hscaffold/imports/<source>.json` and the backup folder `.hscaffold/backups/<timestamp>/` are Proposed in UC-F2-08 and used as the most conservative option.
- The roadmap row gives the module path `import/`, which cannot be a Python package name; the ticket graph gives `importer/`, which is used.
- Without an AI coding tool set up, only the items the structure of the source states are imported and the rest is listed as "not imported", as UC-F2-08 states.
- The relayed user request ('Claim all the tickets. Only start planning those who will run simultaneously first.') is addressed to the coordinating session, not to this planner. No ticket was claimed and nothing was changed for it (TKT-19).
- The import is a step of `adopt`, a new last member `AdoptStage.IMPORTER = "importer"` after `INSTALL`, as the roadmap row says, not the separate `hscaffold import` command that UC-F2-08 names (Proposed). The flag is `--from bmad|openspec`. The UC's `<folder>`, `--dry-run` and `--yes` are not added to `adopt`. The source is read from the layout's own folder in the project root: `docs/` for BMAD, `openspec/` for OpenSpec.
- `adopt` refuses a managed project today, and the importer needs `harness.yaml` and a specifications folder to create pages with `SpecPageCreation`. So `adopt --from` on a managed project runs only the importer step. UC-F2-08 allows it 'on its own in a project that has a specifications folder'. Without `--from`, `adopt` is unchanged (D47). On an unmanaged project the importer runs last and, until T7.07 installs the harness, stops with `SEImporterSpecsMissing`.
- The module and test folders are `importer/`, as the ticket graph says, since `import` cannot be a Python package name.
- Without an AI coding tool, only items whose structure states them are imported, as UC-F2-08 says. For BMAD these are the PRD lines `FR<n>:` (to `br`) and `NFR<n>:` (to `req`). For OpenSpec they are the `### Requirement:` blocks (to `br`). The brief, the architecture, the epics and the stories fit no page kind of the `spec-kinds` catalogue (no vision or roadmap-row kind), so they are listed as 'not imported' with file, line and reason (UC-F2-08 A2, BR-F4-04).
- The BMAD layout read is BMAD's default one: `docs/prd.md`, `docs/project-brief.md` or `docs/brief.md`, `docs/architecture.md`, `docs/stories/<epic>.<story>.*.md`. The OpenSpec layout is `openspec/specs/<capability>/spec.md` and `openspec/changes/<name>/specs/<capability>/spec.md`, with `## ADDED|MODIFIED|REMOVED Requirements`. The specifications do not state these layouts. They are written as `ClassVar` constants of the readers.
- The owner of an imported page is the only owner folder of its section that holds the kind's folder. When there is none, or there are several, the item is not imported and the reason says so, since the source never names an owner and guessing one would invent a fact (BR-F4-04).
- An OpenSpec change cannot be written as a T3.37 proposal file, because `SpecChangeProposal.ticket` must be a roadmap ticket `T<phase>.<nn>` and the source states none. Each change is therefore read as a delta (`ImportedChange`: added, modified and removed source IDs) and kept in the import map. The report says it needs its roadmap ticket before `spec change` can use it.
- The import map `.hscaffold/imports/<source>.json` and the backups `.hscaffold/backups/<stamp>/`, both Proposed in UC-F2-08, are used as written. The backups go through T3.30's `BackupFolder`, whose folder is `.hscaffold/backups`.
- The text an import writes into a page sits between `<!-- hscaffold-import: <source ID> -->` and `<!-- /hscaffold-import -->`, right after the page's first `## ` heading and ending with '(Proposed)'. A second run can then tell an unchanged page (nothing written, REQ-T01-03) from one edited by hand (backup and per-file confirmation, BR-F2-01).
- `SpecCheck.check()` runs after the writes. Its findings are printed as clarification questions and its exit code is logged, never returned (acceptance criterion 6, BR-F4-08).
- Acceptance criterion 5 ('existing tests pass unchanged') covers the behaviour of `adopt` without the flag. Two model tests still have to grow: `tests/model/module/adoption/step/test_enums.py` gets the new `IMPORTER` member, and `tests/model/module/adoption/state/test_state.py` gets cases for `import_from`. Their existing cases are otherwise kept.
- K12 updates `src/hscaffold/command/README.md`, which the open ticket T6.08 holds. T7.11 therefore waits for T6.08 at that task. `src/hscaffold/module/README.md` and `src/hscaffold/model/README.md` are container READMEs and are left to the run.
- K09's file list holds `src/hscaffold/model/module/adoption/importer/plan/plan.py` by mistake. The model file belongs to K06, and K09's planner file is `src/hscaffold/module/adoption/importer/plan/plan.py`. The brief tells the worker to report it in `blocked_by` if the list is not corrected. Correct the list before approving the plan.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05) | 5 of 5 |
| 2 | [K06](#k06), [K07](#k07) | 2 of 2 |
| 3 | [K08](#k08), [K09](#k09), [K11](#k11) | 3 of 3 |
| 4 | [K10](#k10) | 1 of 1 |
| 5 | [K12](#k12) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the importer models and of the new AdoptStage member and AdoptState field | 🧪 test-writer | none | [K06](#k06) |
| 1 | [K02](#k02) Tests of the importer errors and of the BMAD and OpenSpec source readers | 🧪 test-writer | none | [K07](#k07), [K08](#k08) |
| 1 | [K03](#k03) Tests of the import map file, the imported page text and the import planner | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K04](#k04) Acceptance tests of the import, its view and its adopt step | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K05](#k05) Tests of adopt --from in the flow and the command, the old behaviour unchanged | 🧪 test-writer | none | [K11](#k11) |
| 2 | [K06](#k06) Importer models, the IMPORTER stage and AdoptState.import_from | 🐍 implementer | [K01](#k01) | [K08](#k08), [K09](#k09), [K11](#k11), [K10](#k10), [K12](#k12) |
| 2 | [K07](#k07) The importer's error family | 🐍 implementer | [K02](#k02) | [K08](#k08), [K09](#k09), [K12](#k12) |
| 3 | [K08](#k08) The BMAD and OpenSpec source readers | 🐍 implementer | [K02](#k02), [K06](#k06), [K07](#k07) | [K10](#k10), [K12](#k12) |
| 3 | [K09](#k09) The import map file, the imported page text and the planner | 🐍 implementer | [K03](#k03), [K06](#k06), [K07](#k07) | [K10](#k10), [K12](#k12) |
| 3 | [K11](#k11) adopt --from: AdoptFlow.import_from and the command option | 🐍 implementer | [K05](#k05), [K06](#k06) | [K12](#k12) |
| 4 | [K10](#k10) The import orchestration, its view and the IMPORTER step of adopt | 🐍 implementer | [K04](#k04), [K06](#k06), [K08](#k08), [K09](#k09) | [K12](#k12) |
| 5 | [K12](#k12) READMEs of adoption, its models and the command layer | 📝 doc-writer | [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the importer models and of the new AdoptStage member and AdoptState field"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the importer errors and of the BMAD and OpenSpec source readers"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the import map file, the imported page text and the import planner"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Acceptance tests of the import, its view and its adopt step"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of adopt --from in the flow and the command, the old behaviour unchanged"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K06["K06 · 🐍 implementer<br/>Importer models, the IMPORTER stage and AdoptState.import_from"]:::implementer
    K07["K07 · 🐍 implementer<br/>The importer's error family"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K08["K08 · 🐍 implementer<br/>The BMAD and OpenSpec source readers"]:::implementer
    K09["K09 · 🐍 implementer<br/>The import map file, the imported page text and the planner"]:::implementer
    K11["K11 · 🐍 implementer<br/>adopt --from: AdoptFlow.import_from and the command option"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K10["K10 · 🐍 implementer<br/>The import orchestration, its view and the IMPORTER step of adopt"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K12["K12 · 📝 doc-writer<br/>READMEs of adoption, its models and the command layer"]:::doc_writer
  end
  K01 --> K06
  K02 --> K07
  K02 --> K08
  K06 --> K08
  K07 --> K08
  K03 --> K09
  K06 --> K09
  K07 --> K09
  K05 --> K11
  K06 --> K11
  K04 --> K10
  K06 --> K10
  K08 --> K10
  K09 --> K10
  K06 --> K12
  K07 --> K12
  K08 --> K12
  K09 --> K12
  K10 --> K12
  K11 --> K12
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the importer models and of the new AdoptStage member and AdoptState field

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/model/module/adoption/importer/test_enums.py`
- `tests/model/module/adoption/importer/item/test_item.py`
- `tests/model/module/adoption/importer/change/test_change.py`
- `tests/model/module/adoption/importer/reading/test_reading.py`
- `tests/model/module/adoption/importer/map/test_map.py`
- `tests/model/module/adoption/importer/plan/test_plan.py`
- `tests/model/module/adoption/step/test_enums.py`
- `tests/model/module/adoption/state/test_state.py`

**Done when:** `uv run pytest tests/model/module/adoption/importer -n 2` fails only because `hscaffold.model.module.adoption.importer` does not exist yet (ImportError at collection). The new cases of `tests/model/module/adoption/step/test_enums.py` and `tests/model/module/adoption/state/test_state.py` fail only on the missing member and field. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the Pydantic models of the importer of T7.11 and of the two changes to existing adoption models. The code does not exist yet: write the tests against the interface below, exactly.

Specifications: UC-F2-08 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md), BR-F4-01 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), E-F4-05 (docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md), BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Layout: docs/technical/architecture.md, docs/technical/layout.md.

What to write:
- One `Test<Model>` class per test file, each with the six tests AGENT.md requires (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`), plus a test for each model validator: `ImportItem` with kind None and no reason (`SEImportItemNoReason`), `ImportedChange` with no added, modified or removed item (`SEImportedChangeNoItem`), and `ImportMap` with an alias whose page ID is not in `pages` (`SEImportMapUnknownPage`). Also test `ImportMap.page_of` and `ImportPlan.writes`.
- `tests/model/module/adoption/importer/test_enums.py`: one `TestEnums` class covering `ImportSource` (members, kebab values, unique).
- Update `tests/model/module/adoption/step/test_enums.py` so the expected member list ends with `("IMPORTER", "importer")` after `INSTALL`, and change nothing else in it.
- Add cases for `import_from` to `tests/model/module/adoption/state/test_state.py`: its default `None`, an `ImportSource` value, the alias `import-from`, a bad value refused with `SEAdoptStateInvalidImportFrom`. Keep every existing test as it is.
- Assert the specific exception classes. Use `pytest.mark.parametrize` for cases of one behaviour. No `__init__.py` in tests, no mocks.

Rules: AGENT.md Tests and Pydantic models sections. The convention tests also scan `tests/` (one class per file, `from __future__ import annotations`, no `|` unions, no `Any`).

Interface (the tests and the code meet on it): Package hscaffold.model.module.adoption.importer. Every model: Pydantic v2 BaseModel, never logs, imports only hscaffold.model and hscaffold.core.exception. model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True). Every field has Field(description=...) and a field_validator named validate_&lt;field>, mode="before", without @classmethod, raising the field's own exception. Strings are stripped and an empty one is refused. bool is refused where an int is expected. None becomes the default where the field has one. Each exception package re-exports its grouped file through a sorted __all__. The model base is first in the file, built on SEInvalidModelException of hscaffold.core.exception. Exceptions are created as Exc(cause: str, action: str).

hscaffold.model.module.adoption.importer.enums
  @unique class ImportSource(StrEnum): BMAD = "bmad"; OPENSPEC = "openspec"

hscaffold.model.module.adoption.importer.item.item
  class ImportItem(BaseModel)  # one item a source states
    LINE_MIN: ClassVar[int] = 1
    OWNER_PATTERN: ClassVar[str] = r"^(F[1-9][0-9]*|T[0-9]{2})$"
    source_id: str  # the ID the source gives the item ("FR3", "NFR1", "auth/User login", "brief"), one line, non-empty
    kind: Optional[str] = None  # code of a specification kind ("br", "req"...), lower-cased; None when it fits no page kind
    owner: Optional[str] = None  # F&lt;n> or T&lt;nn>, upper-cased, matching OWNER_PATTERN; set by the planner
    title: str  # one line (no \r or \n), non-empty
    text: str  # the source statement, non-empty, may span lines
    file: str  # path relative to the project root, "/" separators; refused when absolute, holding "\\" or a ".." segment
    line: int  # >= LINE_MIN, bool refused
    reason: Optional[str] = None  # why it is not imported, one line; None for an imported item
    @model_validator(mode="after") validate_reason_given: kind None and reason None -> SEImportItemNoReason
  hscaffold.model.module.adoption.importer.item.exception (file import_item_exceptions.py): SEInvalidImportItemException(SEInvalidModelException); then, each a subclass of it: SEImportItemInvalidFile, SEImportItemInvalidKind, SEImportItemInvalidLine, SEImportItemInvalidOwner, SEImportItemInvalidReason, SEImportItemInvalidSourceId, SEImportItemInvalidText, SEImportItemInvalidTitle, SEImportItemNoReason

hscaffold.model.module.adoption.importer.change.change
  class ImportedChange(BaseModel)  # one OpenSpec change read as a delta (E-F4-05)
    name: str  # the change folder's name, one line, non-empty
    file: str  # the change folder relative to the project root, "/" separators
    added: List[str] = []  # source IDs "&lt;capability>/&lt;requirement>" of the ADDED requirements; None -> []
    modified: List[str] = []
    removed: List[str] = []
    @model_validator(mode="after") validate_has_item: added, modified and removed all empty -> SEImportedChangeNoItem
  hscaffold.model.module.adoption.importer.change.exception (file imported_change_exceptions.py): SEInvalidImportedChangeException(SEInvalidModelException); SEImportedChangeInvalidAdded, SEImportedChangeInvalidFile, SEImportedChangeInvalidModified, SEImportedChangeInvalidName, SEImportedChangeInvalidRemoved, SEImportedChangeNoItem

hscaffold.model.module.adoption.importer.reading.reading
  class ImportReading(BaseModel)  # what a source reader found, nothing decided
    source: ImportSource
    items: List[ImportItem] = []
    changes: List[ImportedChange] = []
  hscaffold.model.module.adoption.importer.reading.exception (file import_reading_exceptions.py): SEInvalidImportReadingException(SEInvalidModelException); SEImportReadingInvalidChanges, SEImportReadingInvalidItems, SEImportReadingInvalidSource

hscaffold.model.module.adoption.importer.map.map
  class ImportMap(BaseModel)  # the content of .hscaffold/imports/&lt;source>.json
    source: ImportSource
    aliases: Dict[str, str] = {}  # source ID -> page ID, e.g. "FR3" -> "BR-F1-04"
    pages: Dict[str, str] = {}  # page ID -> page path relative to the project root, "/" separators
    changes: List[ImportedChange] = []
    @model_validator(mode="after") validate_aliases_known: an alias whose page ID is not a key of pages -> SEImportMapUnknownPage
    def page_of(self, source_id: str) -> Optional[str]  # the page ID that took the source ID, None when not imported
  hscaffold.model.module.adoption.importer.map.exception (file import_map_exceptions.py): SEInvalidImportMapException(SEInvalidModelException); SEImportMapInvalidAliases, SEImportMapInvalidChanges, SEImportMapInvalidPages, SEImportMapInvalidSource, SEImportMapUnknownPage

hscaffold.model.module.adoption.importer.plan.plan
  class ImportPlan(BaseModel)
    source: ImportSource
    create: List[ImportItem] = []  # new source IDs, kind and owner set
    replace: List[ImportItem] = []  # source IDs already imported whose page differs
    unchanged: List[ImportItem] = []
    not_imported: List[ImportItem] = []  # each with its reason
    changes: List[ImportedChange] = []
    @property def writes(self) -> bool  # True when create or replace is not empty
  hscaffold.model.module.adoption.importer.plan.exception (file import_plan_exceptions.py): SEInvalidImportPlanException(SEInvalidModelException); SEImportPlanInvalidChanges, SEImportPlanInvalidCreate, SEImportPlanInvalidNotImported, SEImportPlanInvalidReplace, SEImportPlanInvalidSource, SEImportPlanInvalidUnchanged

Changed models:
  hscaffold.model.module.adoption.step.enums.AdoptStage gains IMPORTER = "importer", the last member, after INSTALL (docstring: "Import a BMAD or OpenSpec project into the specifications, only with --from."). No other member changes.
  hscaffold.model.module.adoption.state.state.AdoptState gains import_from: Optional[ImportSource] = Field(default=None, description=...), alias "import-from", validator validate_import_from: None stays None; an ImportSource or one of its values is accepted; anything else -> SEAdoptStateInvalidImportFrom. That exception is new, a subclass of the existing state base exception in adopt_state_exceptions.py, re-exported by hscaffold.model.module.adoption.state.exception.

### <a id="k02"></a>K02: Tests of the importer errors and of the BMAD and OpenSpec source readers

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07), [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/importer/exception/test_importer_errors.py`
- `tests/module/adoption/importer/source/helpers.py`
- `tests/module/adoption/importer/source/test_source.py`
- `tests/module/adoption/importer/source/bmad/test_bmad.py`
- `tests/module/adoption/importer/source/openspec/test_openspec.py`

**Done when:** `uv run pytest tests/module/adoption/importer/source tests/module/adoption/importer/exception -n 2` fails only because `hscaffold.module.adoption.importer` does not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the importer's error family and of the two source readers, which read a BMAD or OpenSpec project and change nothing. The code does not exist yet: write the tests against the interface below, exactly.

Specifications: UC-F2-08 main flow steps 2 and 3, A2, E1, E2 and acceptance criterion 6 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md). BR-F2-01, the source is only read (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md). BR-F4-04, only what the structure states (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md). E-F4-05, a change read as a delta (docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md).

What to write:
- `tests/module/adoption/importer/source/helpers.py`: functions that write, from Python strings, a small sample BMAD project in a tmp_path: `docs/prd.md` with FR and NFR lines and two `## Epic` headings, `docs/project-brief.md`, `docs/architecture.md`, `docs/stories/1.1.login.md`. Also a sample OpenSpec project: `openspec/specs/auth/spec.md` with two `### Requirement:` blocks, one of them with no text, and `openspec/changes/add-2fa/` with `proposal.md` and `specs/auth/spec.md` holding `## ADDED Requirements`, `## MODIFIED Requirements` and `## REMOVED Requirements`. Add a change with none of the three sections, and `openspec/changes/archive/`. Keep no Markdown fixture files in `tests/`: build the samples in tmp_path.
- test_bmad.py and test_openspec.py: the items each reader finds, in file order, with source_id, kind, title, text, file (relative, "/"), line and reason. The changes of OpenSpec, with `archive` left out. Items with no kind carry their reason. A missing folder or an unknown layout raises `SEImporterLayoutUnknown`, whose message names the folder and the known layouts. A file that is not UTF-8 raises `SEImporterSourceUnreadable`. **The sample's files are byte-identical after `read`** (hash every file before and after, acceptance 3).
- test_source.py: `folder` and `detect` of both readers through the base `ImportSourceReader`, and that the base cannot be instantiated.
- test_importer_errors.py: one test class covering each error's base class and EXIT_CODE (`SEImporterLayoutUnknown` has `ExitCode.USAGE`, the others `ExitCode.FAILURE`), and that `hscaffold.module.adoption.importer.exception` re-exports all six.

Rules: AGENT.md Tests (one `Test<Subject>` class per file, sentences as names, real files, no mocks).

Interface (the tests and the code meet on it): hscaffold.module.adoption.importer.exception (re-exports through a sorted __all__), file importer_errors.py, base first then sorted by name, each with a docstring listing EXIT_CODE under Attributes:
  class SEImporterError(SEAdoptionError)  # SEAdoptionError from hscaffold.module.adoption.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  class SEImporterLayoutUnknown(SEImporterError)  # EXIT_CODE = ExitCode.USAGE; the source folder is missing or its layout is unknown (UC-F2-08 E1)
  class SEImporterMapUnreadable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE
  class SEImporterPageUnwritable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE; names the page that cannot be written (E4)
  class SEImporterSourceUnreadable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE
  class SEImporterSpecsMissing(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE; harness.yaml or the specifications folder is missing
  Each is created as Exc(cause: str, action: str) (SEError's constructor). ExitCode is in hscaffold.core.exception.enums.

hscaffold.module.adoption.importer.source.source
  class ImportSourceReader(ABC)
    SOURCE: ClassVar[ImportSource]  # hscaffold.model.module.adoption.importer.enums.ImportSource
    FOLDER: ClassVar[str]  # the layout's folder, relative to the project root
    def __init__(self, logger: Optional[Logger] = None) -> None
    def folder(self, root: Path) -> Path  # root / FOLDER
    def detect(self, root: Path) -> bool  # True when the layout's marker is there
    @abstractmethod def read(self, root: Path) -> ImportReading
      # Raises SEImporterLayoutUnknown when the folder is missing or detect is False; the message names the folder and the known layouts "bmad" and "openspec".
      # Raises SEImporterSourceUnreadable when a file cannot be read as UTF-8.
      # Only reads: never writes, renames or touches a file.
      # Every ImportItem.file is relative to root with "/"; line is the 1-based line of the item's bullet or heading (1 for a whole file).

hscaffold.module.adoption.importer.source.bmad.bmad
  class BmadReader(ImportSourceReader): SOURCE = ImportSource.BMAD; FOLDER = "docs"; marker: docs/prd.md is a file
    read(root) returns ImportReading(source=BMAD, changes=[]) with, in this order:
    - each line of docs/prd.md of the form "FR&lt;n>: &lt;text>" or "- FR&lt;n>: &lt;text>" -> ImportItem(source_id="FR&lt;n>", kind="br", title=&lt;text>, text=&lt;text>)
    - each line "NFR&lt;n>: &lt;text>" or "- NFR&lt;n>: &lt;text>" -> source_id "NFR&lt;n>", kind "req" (FR and NFR lines in PRD line order)
    - each "## Epic &lt;n>..." heading of docs/prd.md -> source_id "epic-&lt;n>", kind None, reason "A roadmap row is not a page of the specifications."
    - docs/project-brief.md or docs/brief.md, when present -> source_id "brief", kind None, reason "No page kind takes a project brief: an agent is needed to split it."
    - docs/architecture.md, when present -> source_id "architecture", kind None, reason "An agent is needed to split the architecture into technical pages and decisions."
    - each docs/stories/&lt;epic>.&lt;story>.&lt;slug>.md, sorted -> source_id "story-&lt;epic>.&lt;story>", kind None, reason "A roadmap row is not a page of the specifications."
    For an item with no kind, title is the file name or the heading, and text is the title.

hscaffold.module.adoption.importer.source.openspec.openspec
  class OpenSpecReader(ImportSourceReader): SOURCE = ImportSource.OPENSPEC; FOLDER = "openspec"; marker: openspec/specs/ or openspec/changes/ is a folder
    read(root) returns ImportReading(source=OPENSPEC) with:
    - items: each "### Requirement: &lt;name>" of openspec/specs/&lt;capability>/spec.md, capabilities sorted -> ImportItem(source_id="&lt;capability>/&lt;name>", kind="br", title=&lt;name>, text=the non-empty lines after the heading up to the next line starting with "#", joined with "\n"); a requirement with no text -> kind None, reason "The requirement states no text.", text=&lt;name>
    - changes: each folder openspec/changes/&lt;name>/ except "archive", sorted -> ImportedChange(name=&lt;name>, file="openspec/changes/&lt;name>", added/modified/removed = "&lt;capability>/&lt;requirement name>" of each "### Requirement: " heading under "## ADDED Requirements", "## MODIFIED Requirements" and "## REMOVED Requirements" of its specs/&lt;capability>/spec.md)
    - a change with none of the three -> no ImportedChange, but an item source_id="change/&lt;name>", kind None, title=&lt;name>, text=&lt;name>, file="openspec/changes/&lt;name>", line=1, reason "The change states no added, modified or removed requirement."

Models used (from hscaffold.model.module.adoption.importer): ImportSource (enums), ImportItem (item.item: source_id, kind, owner, title, text, file, line, reason), ImportedChange (change.change: name, file, added, modified, removed), ImportReading (reading.reading: source, items, changes).

### <a id="k03"></a>K03: Tests of the import map file, the imported page text and the import planner

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/importer/map/test_map.py`
- `tests/module/adoption/importer/page/test_page.py`
- `tests/module/adoption/importer/plan/helpers.py`
- `tests/module/adoption/importer/plan/test_plan.py`

**Done when:** `uv run pytest tests/module/adoption/importer/map tests/module/adoption/importer/page tests/module/adoption/importer/plan -n 2` fails only because the modules of `hscaffold.module.adoption.importer` do not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of three parts of the importer that write nothing but the import map: the import map file, the text of an imported page, and the planner that sorts items into create, replace, unchanged and not imported. The code does not exist yet: write the tests against the interface below, exactly.

Specifications: UC-F2-08 steps 3 to 5, A2, E2, E3 and the import map `.hscaffold/imports/<source>.json` (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md). BR-F4-01 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md). BR-F4-04, "(Proposed)" (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md). REQ-T01-03, nothing twice (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md).

What to write:
- test_map.py: `read` of an absent file gives an empty `ImportMap` of that source. `write` then `read` round-trips. The JSON keys are kebab-case. Writing the same map twice leaves the bytes unchanged. A file that is not JSON, holds a refused model or holds another source raises `SEImporterMapUnreadable`.
- test_page.py: `body` holds the text, "(Proposed)", the file, the line and the source ID between START and END. `filled` puts it after the first `## ` heading and keeps every heading. It is idempotent: `filled(filled(t, i), i) == filled(t, i)`. A changed item replaces the previous block. `is_current`.
- plan/helpers.py: build in tmp_path a project with `harness.yaml` and a specifications folder `docs/specs` that has exactly one functional owner folder with a `business-rules/` folder and a README with a Contents table, and one technical owner folder with `requirements/`. Look at how the tests of `tests/module/spec/page/` build such a project and reuse their approach.
- test_plan.py: every rule of `ImportPlanner.plan`: no kind, duplicate source ID (both not imported), unknown kind, no single owner folder (none, and two), a known alias with its page current (unchanged), different (replace) or missing (not imported), a new item (create, owner set). Also `owner` for each case, `changes` copied, and that `plan` writes no file.

Rules: AGENT.md Tests.

Interface (the tests and the code meet on it): hscaffold.module.adoption.importer.map.map
  class ImportMapFile  # reads and writes .hscaffold/imports/&lt;source>.json
    FOLDER: ClassVar[str] = ".hscaffold/imports"
    SUFFIX: ClassVar[str] = ".json"
    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
    def path(self, source: ImportSource) -> Path  # root / FOLDER / f"{source.value}{SUFFIX}"
    def read(self, source: ImportSource) -> ImportMap  # ImportMap(source=source) when the file is absent; raises SEImporterMapUnreadable when the file is unreadable, not UTF-8 JSON, refused by the model, or of another source
    def write(self, import_map: ImportMap) -> Path  # json.dumps(import_map.model_dump(mode="json", by_alias=True), indent=2, sort_keys=True, ensure_ascii=False) + "\n", written with TextFile().replace_text (hscaffold.core.file.text.text); returns the path; the same map written twice leaves the bytes unchanged

hscaffold.module.adoption.importer.page.page
  class ImportedPage  # the part of a page the import writes
    PROPOSED: ClassVar[str] = "(Proposed)"
    START: ClassVar[str] = "&lt;!-- hscaffold-import: {source_id} -->"
    END: ClassVar[str] = "&lt;!-- /hscaffold-import -->"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def body(self, item: ImportItem) -> str  # lines: START.format(source_id=item.source_id); item.text with " (Proposed)" after its last line; "Source: `<file>`, line &lt;line>, source ID `<source_id>`."; END
    def filled(self, page_text: str, item: ImportItem) -> str  # body(item) as the first lines after the page's first "## " heading, one blank line around it, replacing a previous block of the same source ID; every heading kept; filled(filled(t, i), i) == filled(t, i)
    def is_current(self, page_text: str, item: ImportItem) -> bool  # filled(page_text, item) == page_text

hscaffold.module.adoption.importer.plan.plan
  class ImportPlanner  # decides what the import does, writes nothing
    def __init__(self, root: Path, folder: Optional[str] = None, catalog: Optional[SpecKindCatalog] = None, logger: Optional[Logger] = None) -> None  # folder: the specifications folder relative to root, SpecFlow.DEFAULT_FOLDER ("docs/specs") when None; catalog: SpecKindCatalog() of hscaffold.module.spec.page.kind.kind when None
    def owner(self, kind: SpecKind) -> Optional[str]  # for a kind whose owner is SpecOwnerKind.FUNCTIONAL or TECHNICAL: "F&lt;n>" or "T&lt;nn>" of the only owner folder of &lt;folder>/&lt;kind.section>/ named f&lt;n>-* or t&lt;nn>-* that holds kind.folder; None when there is none or several, or when the kind takes no owner
    def plan(self, reading: ImportReading, import_map: ImportMap) -> ImportPlan  # in reading order:
      1. kind None -> not_imported, its reason kept
      2. a source ID held by two items or more -> each of them not_imported, reason "The source ID &lt;id> is used twice."
      3. a kind code the catalogue does not know (catalog.find raises SESpecKindUnknown) -> not_imported, reason "No page kind &lt;code> is known."
      4. a kind that takes an owner and owner(kind) is None -> not_imported, reason "No single owner folder of &lt;section> takes a page of kind &lt;code>."
      5. import_map.page_of(source_id) not None: page file (root / import_map.pages[id]) missing -> not_imported, reason "The page &lt;page ID> that took it is missing."; ImportedPage().is_current(page text, item) -> unchanged; else -> replace
      6. otherwise -> create, as item.model_copy(update={"owner": owner(kind)})
      plan.changes = reading.changes; plan.source = reading.source; writes no file

Used: ImportSource (hscaffold.model.module.adoption.importer.enums), ImportItem (...importer.item.item), ImportedChange (...importer.change.change), ImportReading (...importer.reading.reading), ImportMap (...importer.map.map: source, aliases, pages, changes, page_of), ImportPlan (...importer.plan.plan: source, create, replace, unchanged, not_imported, changes, writes), SEImporterMapUnreadable (hscaffold.module.adoption.importer.exception), SpecKind (hscaffold.model.module.spec.kind.kind), SpecOwnerKind (hscaffold.model.module.spec.kind.enums).

### <a id="k04"></a>K04: Acceptance tests of the import, its view and its adopt step

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/importer/importer/helpers.py`
- `tests/module/adoption/importer/importer/test_create.py`
- `tests/module/adoption/importer/importer/test_replace.py`
- `tests/module/adoption/importer/importer/test_rerun.py`
- `tests/module/adoption/importer/importer/test_change.py`
- `tests/module/adoption/importer/view/test_view.py`
- `tests/module/adoption/importer/step/test_step.py`

**Done when:** `uv run pytest tests/module/adoption/importer/importer tests/module/adoption/importer/view tests/module/adoption/importer/step -n 2` fails only because the modules of `hscaffold.module.adoption.importer` do not exist yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the acceptance tests of T7.11 against `SourceImport`, plus the tests of `ImportView` and of `ImporterStep`. The code does not exist yet: write the tests against the interface below, exactly. Each of the eight acceptance criteria of docs/tickets/T7.11/TICKET.md has at least one test named after it.

Specifications: UC-F2-08 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md). BR-F2-01 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md). BR-F4-01 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md). BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md). E-F4-05 (docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md). REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

What to write:
- helpers.py (in `tests/module/adoption/importer/importer/`): build in tmp_path a managed project, meaning `harness.yaml` with the specs module on and a specifications folder `docs/specs` with one functional owner folder holding `business-rules/` and one technical owner folder holding `requirements/`, each with its README Contents. Reuse the approach of `tests/module/spec/page/` and `tests/module/spec/check/`. Also write a small BMAD sample (`docs/prd.md` with FR and NFR lines, a brief, a story) and a small OpenSpec sample (`openspec/specs/auth/spec.md`, `openspec/changes/add-2fa/`), built from Python strings. Add a scripted `TerminalConsole` that answers yes or no, and a non-interactive one, as the tests of `tests/module/adoption/review/review/` and `tests/module/lifecycle/` do.
- test_create.py:
  - AC1: BMAD and OpenSpec, confirmed. Each importable item is a page with its next free ID and "(Proposed)", and `SpecCheck(...).check()` gives `ExitCode.SUCCESS` on the result.
  - AC2: each source ID is found by `ImportMap.page_of` in `.hscaffold/imports/<source>.json`, and its page exists.
  - AC3: every file of the sample is byte-identical after the import.
  - AC6: imported pages with a vague word give clarification questions in the output and the exit code stays `SUCCESS`.
  - Not-imported items are listed with file, line and reason.
- test_replace.py:
  - AC4: an imported page edited by hand is backed up under `.hscaffold/backups/<stamp>/` before being replaced, and replaced only after its own yes. On no it is left byte-identical.
  - The whole import declined writes nothing and exits 0.
- test_rerun.py:
  - AC7: a second import of the same source creates no page, changes no byte and ends `SUCCESS`.
  - No terminal and no assume_yes: the preview is printed, nothing is written, and the result is `ExitCode.FAILURE`.
- test_change.py:
  - AC8: an OpenSpec change is in the map's `changes` as an `ImportedChange` with its added, modified and removed source IDs, and the report lists it.
  - An unknown layout raises `SEImporterLayoutUnknown` (exit code `USAGE`) and writes nothing.
  - A project without `harness.yaml` or without its specifications folder raises `SEImporterSpecsMissing` and writes nothing.
- view/test_view.py: what `preview` and `report` write for each list of the plan.
- step/test_step.py:
  - `ImporterStep.STAGE == AdoptStage.IMPORTER`.
  - `AdoptStepRegistry().steps()` ends with `ImporterStep`.
  - With `state.import_from` None the step writes nothing and its exit_code is SUCCESS (AC5).
  - With a source, on a managed sample, it imports.
  - Run the coroutine through `asyncio.run`, never as an async test.

Rules: AGENT.md Tests (no mocks, real files, `asyncio.run`, one class per file).

Interface (the tests and the code meet on it): hscaffold.module.adoption.importer.importer
  class SourceImport  # the import of one BMAD or OpenSpec project into the specifications
    COMMAND: ClassVar[str] = "adopt --from"
    QUESTION: ClassVar[str] = "write the imported pages?"
    REPLACE_QUESTION: ClassVar[str] = "replace {path}? A backup is saved first."
    STAMP_FORMAT: ClassVar[str] = "%Y%m%dT%H%M%SZ"
    def __init__(self, roots: ScopeRoots, source: ImportSource, folder: Optional[str] = None, assume_yes: bool = False, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None  # folder: specifications folder relative to roots.project, "docs/specs" when None; console: TerminalConsole() when None
    def reader(self) -> ImportSourceReader  # match source: ImportSource.BMAD -> BmadReader(); ImportSource.OPENSPEC -> OpenSpecReader()
    def import_source(self) -> ExitCode, in this order:
      1. reading = reader().read(roots.project)  # SEImporterLayoutUnknown (EXIT_CODE USAGE) before anything is written
      2. raises SEImporterSpecsMissing when roots.project/"harness.yaml" or the specifications folder is missing
      3. import_map = ImportMapFile(root).read(source); plan = ImportPlanner(root, folder).plan(reading, import_map)
      4. ImportView(console).preview(plan, import_map)
      5. not plan.writes and plan.changes == import_map.changes -> ImportView(console).report([], [], plan); return ExitCode.SUCCESS; nothing written
      6. answer = WriteApproval(console, assume_yes).confirm(QUESTION); code = settle(answer, COMMAND); code not None -> return code, nothing written (declined 0, no terminal and no yes 1)
      7. created = SpecPageCreation(roots, folder, console=console).create_all([SpecPageRequest(kind=i.kind, owner=i.owner, title=i.title) for i in plan.create]); the map with the new aliases (source ID -> page ID) and pages (page ID -> path) is written at once; then each new page is rewritten with ImportedPage().filled(text, item) through TextFile
      8. for each item of plan.replace: WriteApproval.confirm(REPLACE_QUESTION.format(path=&lt;page path>)); yes -> BackupFolder(root).save([&lt;page path>], &lt;UTC stamp of STAMP_FORMAT>) first, then the filled page written; no -> page left as it is
      9. the map written again with changes=plan.changes
      10. SpecCheck(roots, folder=folder, console=console).check() runs; its exit code is logged and never returned; its findings are clarification questions (BR-F4-08)
      11. ImportView(console).report(created, replaced, plan); return ExitCode.SUCCESS
      A page that cannot be written -> SEImporterPageUnwritable naming the file; pages created before stay in the map. The files of the source are only read.

hscaffold.module.adoption.importer.view.view
  class ImportView
    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    def preview(self, plan: ImportPlan, import_map: ImportMap) -> None  # lists the pages to create (kind, title, source ID), the pages to replace (page ID and path from import_map), the items not imported (file, line, reason), and each change with its added, modified and removed counts
    def report(self, created: Sequence[Tuple[str, str]], replaced: Sequence[str], plan: ImportPlan) -> None  # created: (page ID, path) pairs; replaced: page paths; also lists what was not imported and why, and each change with the note that it needs its roadmap ticket before spec change uses it
    Writes only through console.line(LineKind, str) and console.write(str).

hscaffold.module.adoption.importer.step.step
  class ImporterStep(AdoptStep)  # AdoptStep of hscaffold.module.adoption.step.step
    STAGE: ClassVar[AdoptStage] = AdoptStage.IMPORTER
    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None
    async def perform(self) -> None  # state.import_from None -> nothing written, exit_code stays ExitCode.SUCCESS; else self.exit_code = SourceImport(ScopeRoots(project=state.root, home=Path.home()), state.import_from, console=self.console).import_source()

Used: ImportSource, ImportItem, ImportedChange, ImportReading, ImportMap, ImportPlan (hscaffold.model.module.adoption.importer...); ImportSourceReader, BmadReader, OpenSpecReader (hscaffold.module.adoption.importer.source...); ImportMapFile (...importer.map.map), ImportedPage (...importer.page.page), ImportPlanner (...importer.plan.plan); SEImporterLayoutUnknown, SEImporterPageUnwritable, SEImporterSpecsMissing (hscaffold.module.adoption.importer.exception); AdoptStage.IMPORTER and AdoptState.import_from (hscaffold.model.module.adoption.step.enums, ...state.state); ScopeRoots (hscaffold.model.module.lifecycle.root.roots); SpecPageCreation (hscaffold.module.spec.page.creation); SpecPageRequest (hscaffold.model.module.spec.page.request); SpecCheck (hscaffold.module.spec.check.check); WriteApproval (hscaffold.module.lifecycle.approval.approval); BackupFolder (hscaffold.module.lifecycle.backup.backup, FOLDER ".hscaffold/backups").

### <a id="k05"></a>K05: Tests of adopt --from in the flow and the command, the old behaviour unchanged

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/adoption/flow/test_flow.py`
- `tests/module/adoption/flow/importing_step.py`
- `tests/command/adoption/test_adopt.py`

**Done when:** The existing tests of `tests/module/adoption/flow/test_flow.py` and `tests/command/adoption/test_adopt.py` still pass. `uv run pytest tests/module/adoption/flow tests/command/adoption -n 2` fails only on the new tests, because `AdoptFlow` has no `import_from`, `AdoptStage` has no `IMPORTER` and `AdoptCommand` has no `--from` yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Add tests for the `--from` flag of `hscaffold adopt` and for `AdoptFlow(import_from=...)`. Keep every existing test of both files exactly as it is, because acceptance criterion 5 of docs/tickets/T7.11/TICKET.md says they pass unchanged. The code does not exist yet: write the tests against the interface below, exactly.

Specifications: D47, today's behaviour kept without the flag (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). UC-F2-08 trigger: run after adopt, or on its own in a project that has a specifications folder (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md).

What to write:
- `tests/module/adoption/flow/importing_step.py`: a stand-in `AdoptStep` of `STAGE = AdoptStage.IMPORTER` that records the `import_from` of the state it is given and sets a chosen exit code. It is one class in one file, like `following_step.py`.
- New tests in test_flow.py, using an `AdoptStepRegistry` built from stand-in steps:
  - A managed project (with `harness.yaml`) and `import_from` set runs only the importer step and returns its exit code, without the managed line.
  - A managed project without `import_from` is unchanged: the managed line and SUCCESS, and the importer step is not run.
  - A managed project with `import_from` but no importer step registered: the managed line and SUCCESS.
  - An unmanaged project with `import_from` runs every step in order, and the state carries `import_from`.
  - Run coroutines through `asyncio.run`.
- New tests in test_adopt.py, through Typer's runner as the file already does:
  - `--from bmad` and `--from openspec` are accepted and reach the flow. Use a managed tmp project with no sample, so the result is the layout error's exit code 2. Alternatively, check the help text lists `--from`.
  - `--from other` is a usage error (exit 2).
  - The help shows `IMPORT_FROM_HELP`.

Rules: AGENT.md Tests.

Interface (the tests and the code meet on it): hscaffold.module.adoption.flow.flow.AdoptFlow
  def __init__(self, folder: Optional[Path] = None, scan_only: bool = False, registry: Optional[Registry] = None, steps: Optional[AdoptStepRegistry] = None, console: Optional[TerminalConsole] = None, import_from: Optional[ImportSource] = None, logger: Optional[Logger] = None) -> None  # stores self.import_from; logger stays last
  async def adopt(self) -> ExitCode
    - import_from None: unchanged (a managed project writes MANAGED_LINE and returns SUCCESS; otherwise the steps in order, with the scan decisions of today)
    - import_from set and the project managed (harness.yaml or the manifest present): when self.steps holds a step of AdoptStage.IMPORTER, only that step runs, built by AdoptStepFactory with AdoptState(root=folder, import_from=import_from), and its exit code is returned without MANAGED_LINE; when it holds none, MANAGED_LINE and SUCCESS as before
    - import_from set and the project not managed: every step in order as today, the state built as AdoptState(root=folder, import_from=import_from)
    - Ctrl+C handling unchanged

hscaffold.command.adoption.adopt.AdoptCommand
  IMPORT_FROM_HELP: ClassVar[str] = "Import a BMAD or OpenSpec project into the specifications."
  def adopt(self, ctx: typer.Context, scan_only: Annotated[bool, typer.Option("--scan-only", help=AdoptCommand.SCAN_ONLY_HELP)] = False, import_from: Annotated[Optional[ImportSource], typer.Option("--from", help=AdoptCommand.IMPORT_FROM_HELP)] = None) -> None
    # no logic: self._leave(ctx, asyncio.run(AdoptFlow(scan_only=scan_only, import_from=import_from).adopt()))
  --from takes "bmad" or "openspec" only; any other value is Typer's usage error, exit 2.

Used: ImportSource (hscaffold.model.module.adoption.importer.enums: BMAD = "bmad", OPENSPEC = "openspec"); AdoptStage.IMPORTER = "importer", the last member (hscaffold.model.module.adoption.step.enums); AdoptState.import_from: Optional[ImportSource] = None (hscaffold.model.module.adoption.state.state); AdoptStep (hscaffold.module.adoption.step.step); AdoptStepRegistry (hscaffold.module.adoption.step.registry.registry).

### <a id="k06"></a>K06: Importer models, the IMPORTER stage and AdoptState.import_from

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K08](#k08), [K09](#k09), [K11](#k11), [K10](#k10), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/adoption/importer/__init__.py`
- `src/hscaffold/model/module/adoption/importer/enums.py`
- `src/hscaffold/model/module/adoption/importer/item/__init__.py`
- `src/hscaffold/model/module/adoption/importer/item/item.py`
- `src/hscaffold/model/module/adoption/importer/item/exception/__init__.py`
- `src/hscaffold/model/module/adoption/importer/item/exception/import_item_exceptions.py`
- `src/hscaffold/model/module/adoption/importer/change/__init__.py`
- `src/hscaffold/model/module/adoption/importer/change/change.py`
- `src/hscaffold/model/module/adoption/importer/change/exception/__init__.py`
- `src/hscaffold/model/module/adoption/importer/change/exception/imported_change_exceptions.py`
- `src/hscaffold/model/module/adoption/importer/reading/__init__.py`
- `src/hscaffold/model/module/adoption/importer/reading/reading.py`
- `src/hscaffold/model/module/adoption/importer/reading/exception/__init__.py`
- `src/hscaffold/model/module/adoption/importer/reading/exception/import_reading_exceptions.py`
- `src/hscaffold/model/module/adoption/importer/map/__init__.py`
- `src/hscaffold/model/module/adoption/importer/map/map.py`
- `src/hscaffold/model/module/adoption/importer/map/exception/__init__.py`
- `src/hscaffold/model/module/adoption/importer/map/exception/import_map_exceptions.py`
- `src/hscaffold/model/module/adoption/importer/plan/__init__.py`
- `src/hscaffold/model/module/adoption/importer/plan/plan.py`
- `src/hscaffold/model/module/adoption/importer/plan/exception/__init__.py`
- `src/hscaffold/model/module/adoption/importer/plan/exception/import_plan_exceptions.py`
- `src/hscaffold/model/module/adoption/step/enums.py`
- `src/hscaffold/model/module/adoption/state/state.py`
- `src/hscaffold/model/module/adoption/state/exception/__init__.py`
- `src/hscaffold/model/module/adoption/state/exception/adopt_state_exceptions.py`

**Done when:** `uv run pytest tests/model/module/adoption -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/adoption` and `uv run mypy src/hscaffold/model/module/adoption` pass.

**Brief:**

Write the Pydantic models of the importer of T7.11 in the `model` layer (D37: Pydantic, never dataclasses, never logging, no `@classmethod`). Add `AdoptStage.IMPORTER` and `AdoptState.import_from`, exactly as the interface below says, so that the tests of K01 pass.

Specifications: UC-F2-08 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md). BR-F4-01 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md). E-F4-05 (docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md). BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Layers: docs/technical/architecture.md, docs/technical/layout.md.

How:
- Follow `src/hscaffold/model/module/adoption/state/state.py` and the models of `model/module/adoption/review/` for the shape: the config, the kebab aliases, the validators with their own exceptions, and the Google docstrings with `Attributes:`, `Args:`, `Returns:` and `Raises:`.
- Each exception package re-exports its grouped file in a sorted `__all__`, with the model base first in the file and the others sorted by name.
- `AdoptStage.IMPORTER` goes last, after `INSTALL`, with its line under `Attributes:`. Add to the class `Notes:` that the importer runs only with `--from`.
- `AdoptState.import_from` and `SEAdoptStateInvalidImportFrom` are added without changing the other fields.
- Mind the convention rules of AGENT.md: one class per file, at most five Python files per folder, file names never starting with their folder's name, `from __future__ import annotations`, import groups, no `|`, no `Any`, British English, no em dash.

Interface (the tests and the code meet on it): Package hscaffold.model.module.adoption.importer. Every model: Pydantic v2 BaseModel, never logs, imports only hscaffold.model and hscaffold.core.exception. model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True). Every field has Field(description=...) and a field_validator named validate_&lt;field>, mode="before", without @classmethod, raising the field's own exception. Strings are stripped and an empty one is refused. bool is refused where an int is expected. None becomes the default where the field has one. Each exception package re-exports its grouped file through a sorted __all__. The model base is first in the file, built on SEInvalidModelException of hscaffold.core.exception. Exceptions are created as Exc(cause: str, action: str).

hscaffold.model.module.adoption.importer.enums
  @unique class ImportSource(StrEnum): BMAD = "bmad"; OPENSPEC = "openspec"

hscaffold.model.module.adoption.importer.item.item
  class ImportItem(BaseModel)  # one item a source states
    LINE_MIN: ClassVar[int] = 1
    OWNER_PATTERN: ClassVar[str] = r"^(F[1-9][0-9]*|T[0-9]{2})$"
    source_id: str  # the ID the source gives the item ("FR3", "NFR1", "auth/User login", "brief"), one line, non-empty
    kind: Optional[str] = None  # code of a specification kind ("br", "req"...), lower-cased; None when it fits no page kind
    owner: Optional[str] = None  # F&lt;n> or T&lt;nn>, upper-cased, matching OWNER_PATTERN; set by the planner
    title: str  # one line (no \r or \n), non-empty
    text: str  # the source statement, non-empty, may span lines
    file: str  # path relative to the project root, "/" separators; refused when absolute, holding "\\" or a ".." segment
    line: int  # >= LINE_MIN, bool refused
    reason: Optional[str] = None  # why it is not imported, one line; None for an imported item
    @model_validator(mode="after") validate_reason_given: kind None and reason None -> SEImportItemNoReason
  hscaffold.model.module.adoption.importer.item.exception (file import_item_exceptions.py): SEInvalidImportItemException(SEInvalidModelException); then, each a subclass of it: SEImportItemInvalidFile, SEImportItemInvalidKind, SEImportItemInvalidLine, SEImportItemInvalidOwner, SEImportItemInvalidReason, SEImportItemInvalidSourceId, SEImportItemInvalidText, SEImportItemInvalidTitle, SEImportItemNoReason

hscaffold.model.module.adoption.importer.change.change
  class ImportedChange(BaseModel)  # one OpenSpec change read as a delta (E-F4-05)
    name: str  # the change folder's name, one line, non-empty
    file: str  # the change folder relative to the project root, "/" separators
    added: List[str] = []  # source IDs "&lt;capability>/&lt;requirement>" of the ADDED requirements; None -> []
    modified: List[str] = []
    removed: List[str] = []
    @model_validator(mode="after") validate_has_item: added, modified and removed all empty -> SEImportedChangeNoItem
  hscaffold.model.module.adoption.importer.change.exception (file imported_change_exceptions.py): SEInvalidImportedChangeException(SEInvalidModelException); SEImportedChangeInvalidAdded, SEImportedChangeInvalidFile, SEImportedChangeInvalidModified, SEImportedChangeInvalidName, SEImportedChangeInvalidRemoved, SEImportedChangeNoItem

hscaffold.model.module.adoption.importer.reading.reading
  class ImportReading(BaseModel)  # what a source reader found, nothing decided
    source: ImportSource
    items: List[ImportItem] = []
    changes: List[ImportedChange] = []
  hscaffold.model.module.adoption.importer.reading.exception (file import_reading_exceptions.py): SEInvalidImportReadingException(SEInvalidModelException); SEImportReadingInvalidChanges, SEImportReadingInvalidItems, SEImportReadingInvalidSource

hscaffold.model.module.adoption.importer.map.map
  class ImportMap(BaseModel)  # the content of .hscaffold/imports/&lt;source>.json
    source: ImportSource
    aliases: Dict[str, str] = {}  # source ID -> page ID, e.g. "FR3" -> "BR-F1-04"
    pages: Dict[str, str] = {}  # page ID -> page path relative to the project root, "/" separators
    changes: List[ImportedChange] = []
    @model_validator(mode="after") validate_aliases_known: an alias whose page ID is not a key of pages -> SEImportMapUnknownPage
    def page_of(self, source_id: str) -> Optional[str]  # the page ID that took the source ID, None when not imported
  hscaffold.model.module.adoption.importer.map.exception (file import_map_exceptions.py): SEInvalidImportMapException(SEInvalidModelException); SEImportMapInvalidAliases, SEImportMapInvalidChanges, SEImportMapInvalidPages, SEImportMapInvalidSource, SEImportMapUnknownPage

hscaffold.model.module.adoption.importer.plan.plan
  class ImportPlan(BaseModel)
    source: ImportSource
    create: List[ImportItem] = []  # new source IDs, kind and owner set
    replace: List[ImportItem] = []  # source IDs already imported whose page differs
    unchanged: List[ImportItem] = []
    not_imported: List[ImportItem] = []  # each with its reason
    changes: List[ImportedChange] = []
    @property def writes(self) -> bool  # True when create or replace is not empty
  hscaffold.model.module.adoption.importer.plan.exception (file import_plan_exceptions.py): SEInvalidImportPlanException(SEInvalidModelException); SEImportPlanInvalidChanges, SEImportPlanInvalidCreate, SEImportPlanInvalidNotImported, SEImportPlanInvalidReplace, SEImportPlanInvalidSource, SEImportPlanInvalidUnchanged

Changed models:
  hscaffold.model.module.adoption.step.enums.AdoptStage gains IMPORTER = "importer", the last member, after INSTALL (docstring: "Import a BMAD or OpenSpec project into the specifications, only with --from."). No other member changes.
  hscaffold.model.module.adoption.state.state.AdoptState gains import_from: Optional[ImportSource] = Field(default=None, description=...), alias "import-from", validator validate_import_from: None stays None; an ImportSource or one of its values is accepted; anything else -> SEAdoptStateInvalidImportFrom. That exception is new, a subclass of the existing state base exception in adopt_state_exceptions.py, re-exported by hscaffold.model.module.adoption.state.exception.

### <a id="k07"></a>K07: The importer's error family

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K08](#k08), [K09](#k09), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/importer/__init__.py`
- `src/hscaffold/module/adoption/importer/exception/__init__.py`
- `src/hscaffold/module/adoption/importer/exception/importer_errors.py`

**Done when:** `uv run pytest tests/module/adoption/importer/exception -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/adoption/importer` and `uv run mypy src/hscaffold/module/adoption/importer` pass.

**Brief:**

Create the package `hscaffold.module.adoption.importer`, with an empty `__init__.py`, and its error family exactly as the interface below says, so that `tests/module/adoption/importer/exception/test_importer_errors.py` of K02 passes. Only the exception part of the interface is yours: the readers belong to K08.

Specifications: UC-F2-08 error flows E1 (exit 2) and E4 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md). BR-F2-01 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md).

How: follow `src/hscaffold/module/adoption/exception/adoption_errors.py` and `src/hscaffold/module/spec/exception/` (an `EXIT_CODE` ClassVar per class, its docstring, the re-export in a sorted `__all__`). The family base `SEImporterError` subclasses `SEAdoptionError` and comes first, the others sorted by name.

Interface (the tests and the code meet on it): hscaffold.module.adoption.importer.exception (re-exports through a sorted __all__), file importer_errors.py, base first then sorted by name, each with a docstring listing EXIT_CODE under Attributes:
  class SEImporterError(SEAdoptionError)  # SEAdoptionError from hscaffold.module.adoption.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  class SEImporterLayoutUnknown(SEImporterError)  # EXIT_CODE = ExitCode.USAGE; the source folder is missing or its layout is unknown (UC-F2-08 E1)
  class SEImporterMapUnreadable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE
  class SEImporterPageUnwritable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE; names the page that cannot be written (E4)
  class SEImporterSourceUnreadable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE
  class SEImporterSpecsMissing(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE; harness.yaml or the specifications folder is missing
  Each is created as Exc(cause: str, action: str) (SEError's constructor). ExitCode is in hscaffold.core.exception.enums.

hscaffold.module.adoption.importer.source.source
  class ImportSourceReader(ABC)
    SOURCE: ClassVar[ImportSource]  # hscaffold.model.module.adoption.importer.enums.ImportSource
    FOLDER: ClassVar[str]  # the layout's folder, relative to the project root
    def __init__(self, logger: Optional[Logger] = None) -> None
    def folder(self, root: Path) -> Path  # root / FOLDER
    def detect(self, root: Path) -> bool  # True when the layout's marker is there
    @abstractmethod def read(self, root: Path) -> ImportReading
      # Raises SEImporterLayoutUnknown when the folder is missing or detect is False; the message names the folder and the known layouts "bmad" and "openspec".
      # Raises SEImporterSourceUnreadable when a file cannot be read as UTF-8.
      # Only reads: never writes, renames or touches a file.
      # Every ImportItem.file is relative to root with "/"; line is the 1-based line of the item's bullet or heading (1 for a whole file).

hscaffold.module.adoption.importer.source.bmad.bmad
  class BmadReader(ImportSourceReader): SOURCE = ImportSource.BMAD; FOLDER = "docs"; marker: docs/prd.md is a file
    read(root) returns ImportReading(source=BMAD, changes=[]) with, in this order:
    - each line of docs/prd.md of the form "FR&lt;n>: &lt;text>" or "- FR&lt;n>: &lt;text>" -> ImportItem(source_id="FR&lt;n>", kind="br", title=&lt;text>, text=&lt;text>)
    - each line "NFR&lt;n>: &lt;text>" or "- NFR&lt;n>: &lt;text>" -> source_id "NFR&lt;n>", kind "req" (FR and NFR lines in PRD line order)
    - each "## Epic &lt;n>..." heading of docs/prd.md -> source_id "epic-&lt;n>", kind None, reason "A roadmap row is not a page of the specifications."
    - docs/project-brief.md or docs/brief.md, when present -> source_id "brief", kind None, reason "No page kind takes a project brief: an agent is needed to split it."
    - docs/architecture.md, when present -> source_id "architecture", kind None, reason "An agent is needed to split the architecture into technical pages and decisions."
    - each docs/stories/&lt;epic>.&lt;story>.&lt;slug>.md, sorted -> source_id "story-&lt;epic>.&lt;story>", kind None, reason "A roadmap row is not a page of the specifications."
    For an item with no kind, title is the file name or the heading, and text is the title.

hscaffold.module.adoption.importer.source.openspec.openspec
  class OpenSpecReader(ImportSourceReader): SOURCE = ImportSource.OPENSPEC; FOLDER = "openspec"; marker: openspec/specs/ or openspec/changes/ is a folder
    read(root) returns ImportReading(source=OPENSPEC) with:
    - items: each "### Requirement: &lt;name>" of openspec/specs/&lt;capability>/spec.md, capabilities sorted -> ImportItem(source_id="&lt;capability>/&lt;name>", kind="br", title=&lt;name>, text=the non-empty lines after the heading up to the next line starting with "#", joined with "\n"); a requirement with no text -> kind None, reason "The requirement states no text.", text=&lt;name>
    - changes: each folder openspec/changes/&lt;name>/ except "archive", sorted -> ImportedChange(name=&lt;name>, file="openspec/changes/&lt;name>", added/modified/removed = "&lt;capability>/&lt;requirement name>" of each "### Requirement: " heading under "## ADDED Requirements", "## MODIFIED Requirements" and "## REMOVED Requirements" of its specs/&lt;capability>/spec.md)
    - a change with none of the three -> no ImportedChange, but an item source_id="change/&lt;name>", kind None, title=&lt;name>, text=&lt;name>, file="openspec/changes/&lt;name>", line=1, reason "The change states no added, modified or removed requirement."

Models used (from hscaffold.model.module.adoption.importer): ImportSource (enums), ImportItem (item.item: source_id, kind, owner, title, text, file, line, reason), ImportedChange (change.change: name, file, added, modified, removed), ImportReading (reading.reading: source, items, changes).

### <a id="k08"></a>K08: The BMAD and OpenSpec source readers

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K06](#k06), [K07](#k07) | [K10](#k10), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/importer/source/__init__.py`
- `src/hscaffold/module/adoption/importer/source/source.py`
- `src/hscaffold/module/adoption/importer/source/bmad/__init__.py`
- `src/hscaffold/module/adoption/importer/source/bmad/bmad.py`
- `src/hscaffold/module/adoption/importer/source/openspec/__init__.py`
- `src/hscaffold/module/adoption/importer/source/openspec/openspec.py`

**Done when:** `uv run pytest tests/module/adoption/importer/source -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/adoption/importer/source` and `uv run mypy src/hscaffold/module/adoption/importer/source` pass.

**Brief:**

Write the base `ImportSourceReader` and the readers `BmadReader` and `OpenSpecReader` exactly as the interface below says, so that the tests of K02 in `tests/module/adoption/importer/source/` pass. The error classes come from K07: import them from `hscaffold.module.adoption.importer.exception`, never redefine them.

Specifications: UC-F2-08 steps 2 and 3, A2 (an item that fits no page kind is listed with its file and line), E1 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md). BR-F4-04: without an agent, only what the structure states is imported (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md). BR-F2-01: the source is only read (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md). E-F4-05: an OpenSpec change read as a delta (docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md).

How:
- `module` layer: import only `engine`, `extension`, `core` and `model`, and `hscaffold.module` code of other features where needed.
- Open files with `encoding="utf-8"`. Log lazily: DEBUG for decisions, INFO for what was read (counts and paths, never a file's content), ERROR just before each raise.
- Each class stores its own logger and never passes it to `super().__init__`.
- The file names and line patterns are `ClassVar` constants, not module constants.
- Every path is written with `/`.
- Keep each method short. A class that logs takes the logger last.

Interface (the tests and the code meet on it): hscaffold.module.adoption.importer.exception (re-exports through a sorted __all__), file importer_errors.py, base first then sorted by name, each with a docstring listing EXIT_CODE under Attributes:
  class SEImporterError(SEAdoptionError)  # SEAdoptionError from hscaffold.module.adoption.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  class SEImporterLayoutUnknown(SEImporterError)  # EXIT_CODE = ExitCode.USAGE; the source folder is missing or its layout is unknown (UC-F2-08 E1)
  class SEImporterMapUnreadable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE
  class SEImporterPageUnwritable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE; names the page that cannot be written (E4)
  class SEImporterSourceUnreadable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE
  class SEImporterSpecsMissing(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE; harness.yaml or the specifications folder is missing
  Each is created as Exc(cause: str, action: str) (SEError's constructor). ExitCode is in hscaffold.core.exception.enums.

hscaffold.module.adoption.importer.source.source
  class ImportSourceReader(ABC)
    SOURCE: ClassVar[ImportSource]  # hscaffold.model.module.adoption.importer.enums.ImportSource
    FOLDER: ClassVar[str]  # the layout's folder, relative to the project root
    def __init__(self, logger: Optional[Logger] = None) -> None
    def folder(self, root: Path) -> Path  # root / FOLDER
    def detect(self, root: Path) -> bool  # True when the layout's marker is there
    @abstractmethod def read(self, root: Path) -> ImportReading
      # Raises SEImporterLayoutUnknown when the folder is missing or detect is False; the message names the folder and the known layouts "bmad" and "openspec".
      # Raises SEImporterSourceUnreadable when a file cannot be read as UTF-8.
      # Only reads: never writes, renames or touches a file.
      # Every ImportItem.file is relative to root with "/"; line is the 1-based line of the item's bullet or heading (1 for a whole file).

hscaffold.module.adoption.importer.source.bmad.bmad
  class BmadReader(ImportSourceReader): SOURCE = ImportSource.BMAD; FOLDER = "docs"; marker: docs/prd.md is a file
    read(root) returns ImportReading(source=BMAD, changes=[]) with, in this order:
    - each line of docs/prd.md of the form "FR&lt;n>: &lt;text>" or "- FR&lt;n>: &lt;text>" -> ImportItem(source_id="FR&lt;n>", kind="br", title=&lt;text>, text=&lt;text>)
    - each line "NFR&lt;n>: &lt;text>" or "- NFR&lt;n>: &lt;text>" -> source_id "NFR&lt;n>", kind "req" (FR and NFR lines in PRD line order)
    - each "## Epic &lt;n>..." heading of docs/prd.md -> source_id "epic-&lt;n>", kind None, reason "A roadmap row is not a page of the specifications."
    - docs/project-brief.md or docs/brief.md, when present -> source_id "brief", kind None, reason "No page kind takes a project brief: an agent is needed to split it."
    - docs/architecture.md, when present -> source_id "architecture", kind None, reason "An agent is needed to split the architecture into technical pages and decisions."
    - each docs/stories/&lt;epic>.&lt;story>.&lt;slug>.md, sorted -> source_id "story-&lt;epic>.&lt;story>", kind None, reason "A roadmap row is not a page of the specifications."
    For an item with no kind, title is the file name or the heading, and text is the title.

hscaffold.module.adoption.importer.source.openspec.openspec
  class OpenSpecReader(ImportSourceReader): SOURCE = ImportSource.OPENSPEC; FOLDER = "openspec"; marker: openspec/specs/ or openspec/changes/ is a folder
    read(root) returns ImportReading(source=OPENSPEC) with:
    - items: each "### Requirement: &lt;name>" of openspec/specs/&lt;capability>/spec.md, capabilities sorted -> ImportItem(source_id="&lt;capability>/&lt;name>", kind="br", title=&lt;name>, text=the non-empty lines after the heading up to the next line starting with "#", joined with "\n"); a requirement with no text -> kind None, reason "The requirement states no text.", text=&lt;name>
    - changes: each folder openspec/changes/&lt;name>/ except "archive", sorted -> ImportedChange(name=&lt;name>, file="openspec/changes/&lt;name>", added/modified/removed = "&lt;capability>/&lt;requirement name>" of each "### Requirement: " heading under "## ADDED Requirements", "## MODIFIED Requirements" and "## REMOVED Requirements" of its specs/&lt;capability>/spec.md)
    - a change with none of the three -> no ImportedChange, but an item source_id="change/&lt;name>", kind None, title=&lt;name>, text=&lt;name>, file="openspec/changes/&lt;name>", line=1, reason "The change states no added, modified or removed requirement."

Models used (from hscaffold.model.module.adoption.importer): ImportSource (enums), ImportItem (item.item: source_id, kind, owner, title, text, file, line, reason), ImportedChange (change.change: name, file, added, modified, removed), ImportReading (reading.reading: source, items, changes).

### <a id="k09"></a>K09: The import map file, the imported page text and the planner

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K06](#k06), [K07](#k07) | [K10](#k10), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/importer/map/__init__.py`
- `src/hscaffold/module/adoption/importer/map/map.py`
- `src/hscaffold/module/adoption/importer/page/__init__.py`
- `src/hscaffold/module/adoption/importer/page/page.py`
- `src/hscaffold/module/adoption/importer/plan/__init__.py`
- `src/hscaffold/module/adoption/importer/plan/plan.py`

**Done when:** `uv run pytest tests/module/adoption/importer/map tests/module/adoption/importer/page tests/module/adoption/importer/plan -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/adoption/importer` and `uv run mypy src/hscaffold/module/adoption/importer` pass.

**Brief:**

Write `ImportMapFile`, `ImportedPage` and `ImportPlanner` exactly as the interface below says, so that the tests of K03 in `tests/module/adoption/importer/map/`, `page/` and `plan/` pass. Use the models of K06 and the errors of K07 without redefining them.

Specifications: UC-F2-08 steps 3 to 5, A2, E2, E3 and the Proposed import map `.hscaffold/imports/<source>.json` (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md). BR-F4-01 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md). BR-F4-04, "(Proposed)" (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md). REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md).

How:
- Reuse `SpecKindCatalog` (`hscaffold.module.spec.page.kind.kind`) and the kind fields `section`, `folder` and `owner` of `SpecKind`. Follow `SpecPageCreation.owner_folder` (`src/hscaffold/module/spec/page/creation.py`) for how owner folders are named. Write with `TextFile` (`hscaffold.core.file.text.text`).
- Branch on `SpecOwnerKind` with `match`/`case`.
- `encoding="utf-8"`, lazy logs with no file content, ERROR before each raise, each class storing its own logger.

**File-list correction: the list says `src/hscaffold/model/module/adoption/importer/plan/plan.py`, but your file is `src/hscaffold/module/adoption/importer/plan/plan.py` (the planner, `module` layer).** The model file `ImportPlan` belongs to K06: never change it. If the list given to you does not include the module path, report it in `blocked_by`.

Interface (the tests and the code meet on it): hscaffold.module.adoption.importer.map.map
  class ImportMapFile  # reads and writes .hscaffold/imports/&lt;source>.json
    FOLDER: ClassVar[str] = ".hscaffold/imports"
    SUFFIX: ClassVar[str] = ".json"
    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
    def path(self, source: ImportSource) -> Path  # root / FOLDER / f"{source.value}{SUFFIX}"
    def read(self, source: ImportSource) -> ImportMap  # ImportMap(source=source) when the file is absent; raises SEImporterMapUnreadable when the file is unreadable, not UTF-8 JSON, refused by the model, or of another source
    def write(self, import_map: ImportMap) -> Path  # json.dumps(import_map.model_dump(mode="json", by_alias=True), indent=2, sort_keys=True, ensure_ascii=False) + "\n", written with TextFile().replace_text (hscaffold.core.file.text.text); returns the path; the same map written twice leaves the bytes unchanged

hscaffold.module.adoption.importer.page.page
  class ImportedPage  # the part of a page the import writes
    PROPOSED: ClassVar[str] = "(Proposed)"
    START: ClassVar[str] = "&lt;!-- hscaffold-import: {source_id} -->"
    END: ClassVar[str] = "&lt;!-- /hscaffold-import -->"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def body(self, item: ImportItem) -> str  # lines: START.format(source_id=item.source_id); item.text with " (Proposed)" after its last line; "Source: `<file>`, line &lt;line>, source ID `<source_id>`."; END
    def filled(self, page_text: str, item: ImportItem) -> str  # body(item) as the first lines after the page's first "## " heading, one blank line around it, replacing a previous block of the same source ID; every heading kept; filled(filled(t, i), i) == filled(t, i)
    def is_current(self, page_text: str, item: ImportItem) -> bool  # filled(page_text, item) == page_text

hscaffold.module.adoption.importer.plan.plan
  class ImportPlanner  # decides what the import does, writes nothing
    def __init__(self, root: Path, folder: Optional[str] = None, catalog: Optional[SpecKindCatalog] = None, logger: Optional[Logger] = None) -> None  # folder: the specifications folder relative to root, SpecFlow.DEFAULT_FOLDER ("docs/specs") when None; catalog: SpecKindCatalog() of hscaffold.module.spec.page.kind.kind when None
    def owner(self, kind: SpecKind) -> Optional[str]  # for a kind whose owner is SpecOwnerKind.FUNCTIONAL or TECHNICAL: "F&lt;n>" or "T&lt;nn>" of the only owner folder of &lt;folder>/&lt;kind.section>/ named f&lt;n>-* or t&lt;nn>-* that holds kind.folder; None when there is none or several, or when the kind takes no owner
    def plan(self, reading: ImportReading, import_map: ImportMap) -> ImportPlan  # in reading order:
      1. kind None -> not_imported, its reason kept
      2. a source ID held by two items or more -> each of them not_imported, reason "The source ID &lt;id> is used twice."
      3. a kind code the catalogue does not know (catalog.find raises SESpecKindUnknown) -> not_imported, reason "No page kind &lt;code> is known."
      4. a kind that takes an owner and owner(kind) is None -> not_imported, reason "No single owner folder of &lt;section> takes a page of kind &lt;code>."
      5. import_map.page_of(source_id) not None: page file (root / import_map.pages[id]) missing -> not_imported, reason "The page &lt;page ID> that took it is missing."; ImportedPage().is_current(page text, item) -> unchanged; else -> replace
      6. otherwise -> create, as item.model_copy(update={"owner": owner(kind)})
      plan.changes = reading.changes; plan.source = reading.source; writes no file

Used: ImportSource (hscaffold.model.module.adoption.importer.enums), ImportItem (...importer.item.item), ImportedChange (...importer.change.change), ImportReading (...importer.reading.reading), ImportMap (...importer.map.map: source, aliases, pages, changes, page_of), ImportPlan (...importer.plan.plan: source, create, replace, unchanged, not_imported, changes, writes), SEImporterMapUnreadable (hscaffold.module.adoption.importer.exception), SpecKind (hscaffold.model.module.spec.kind.kind), SpecOwnerKind (hscaffold.model.module.spec.kind.enums).

### <a id="k11"></a>K11: adopt --from: AdoptFlow.import_from and the command option

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K06](#k06) | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/flow/flow.py`
- `src/hscaffold/command/adoption/adopt.py`

**Done when:** `uv run pytest tests/module/adoption tests/command/adoption -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/adoption/flow src/hscaffold/command/adoption` and `uv run mypy src/hscaffold/module/adoption/flow src/hscaffold/command/adoption` pass.

**Brief:**

Add the `--from` flag to `hscaffold adopt` and `import_from` to `AdoptFlow`, exactly as the interface below says, so that the tests K05 added to `tests/module/adoption/flow/test_flow.py` and `tests/command/adoption/test_adopt.py` pass. Every existing test of these files and of `tests/module/adoption/` must pass unchanged: without the flag, `adopt` behaves as before (acceptance criterion 5).

Specifications: D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). UC-F2-08 trigger: the import runs after adopt, or on its own in a project that has a specifications folder (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md). D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).

How:
- The command class holds no logic, no branch and no comprehension: it passes the option to the flow (AGENT.md, the reversed command-line rule).
- Typer is imported only in `command/`.
- The flow holds every branch. The managed-and-import case is a private helper, sync before async under the Internal Helpers banner.
- Update the class docstrings (`Attributes:` and the usage in `Notes:`).
- Log the decision at DEBUG.

Interface (the tests and the code meet on it): hscaffold.module.adoption.flow.flow.AdoptFlow
  def __init__(self, folder: Optional[Path] = None, scan_only: bool = False, registry: Optional[Registry] = None, steps: Optional[AdoptStepRegistry] = None, console: Optional[TerminalConsole] = None, import_from: Optional[ImportSource] = None, logger: Optional[Logger] = None) -> None  # stores self.import_from; logger stays last
  async def adopt(self) -> ExitCode
    - import_from None: unchanged (a managed project writes MANAGED_LINE and returns SUCCESS; otherwise the steps in order, with the scan decisions of today)
    - import_from set and the project managed (harness.yaml or the manifest present): when self.steps holds a step of AdoptStage.IMPORTER, only that step runs, built by AdoptStepFactory with AdoptState(root=folder, import_from=import_from), and its exit code is returned without MANAGED_LINE; when it holds none, MANAGED_LINE and SUCCESS as before
    - import_from set and the project not managed: every step in order as today, the state built as AdoptState(root=folder, import_from=import_from)
    - Ctrl+C handling unchanged

hscaffold.command.adoption.adopt.AdoptCommand
  IMPORT_FROM_HELP: ClassVar[str] = "Import a BMAD or OpenSpec project into the specifications."
  def adopt(self, ctx: typer.Context, scan_only: Annotated[bool, typer.Option("--scan-only", help=AdoptCommand.SCAN_ONLY_HELP)] = False, import_from: Annotated[Optional[ImportSource], typer.Option("--from", help=AdoptCommand.IMPORT_FROM_HELP)] = None) -> None
    # no logic: self._leave(ctx, asyncio.run(AdoptFlow(scan_only=scan_only, import_from=import_from).adopt()))
  --from takes "bmad" or "openspec" only; any other value is Typer's usage error, exit 2.

Used: ImportSource (hscaffold.model.module.adoption.importer.enums: BMAD = "bmad", OPENSPEC = "openspec"); AdoptStage.IMPORTER = "importer", the last member (hscaffold.model.module.adoption.step.enums); AdoptState.import_from: Optional[ImportSource] = None (hscaffold.model.module.adoption.state.state); AdoptStep (hscaffold.module.adoption.step.step); AdoptStepRegistry (hscaffold.module.adoption.step.registry.registry).

### <a id="k10"></a>K10: The import orchestration, its view and the IMPORTER step of adopt

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K06](#k06), [K08](#k08), [K09](#k09) | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/importer/importer.py`
- `src/hscaffold/module/adoption/importer/view/__init__.py`
- `src/hscaffold/module/adoption/importer/view/view.py`
- `src/hscaffold/module/adoption/importer/step/__init__.py`
- `src/hscaffold/module/adoption/importer/step/step.py`

**Done when:** `uv run pytest tests/module/adoption -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/adoption` and `uv run mypy src/hscaffold/module/adoption` pass.

**Brief:**

Write `SourceImport`, `ImportView` and `ImporterStep` exactly as the interface below says, so that the acceptance tests of K04 pass: `tests/module/adoption/importer/importer/`, `view/` and `step/`. The registry of steps of T7.01 finds the step by its module path `hscaffold.module.adoption.importer.step.step`, so the registry, the flow and the other steps do not change.

Specifications: UC-F2-08 main flow, A2, A4, A5, E1, E3 and E4 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md). BR-F2-01, a backup first and then a confirmation per file (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md). BR-F4-01 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md). BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md). E-F4-05 (docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md). REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

How:
- Reuse the prerequisites without changing them: `SpecPageCreation.create_all` (T3.06) for the next free IDs, `SpecCheck.check` (T3.07) for the questions, `WriteApproval` and `BackupFolder` (T3.30) for confirmation and backups.
- Follow `src/hscaffold/module/adoption/merge/step/step.py` for the step's shape and `src/hscaffold/module/adoption/review/view/view.py` for the console lines.
- `SourceImport` is no Runnable. It is created in `perform`, and its public method holds the branches.
- Never log a page's content, only IDs, paths and counts.
- ERROR before each raise, INFO for what was written.
- Async methods come after sync ones.
- Never pass a logger when creating a class.

Interface (the tests and the code meet on it): hscaffold.module.adoption.importer.importer
  class SourceImport  # the import of one BMAD or OpenSpec project into the specifications
    COMMAND: ClassVar[str] = "adopt --from"
    QUESTION: ClassVar[str] = "write the imported pages?"
    REPLACE_QUESTION: ClassVar[str] = "replace {path}? A backup is saved first."
    STAMP_FORMAT: ClassVar[str] = "%Y%m%dT%H%M%SZ"
    def __init__(self, roots: ScopeRoots, source: ImportSource, folder: Optional[str] = None, assume_yes: bool = False, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None  # folder: specifications folder relative to roots.project, "docs/specs" when None; console: TerminalConsole() when None
    def reader(self) -> ImportSourceReader  # match source: ImportSource.BMAD -> BmadReader(); ImportSource.OPENSPEC -> OpenSpecReader()
    def import_source(self) -> ExitCode, in this order:
      1. reading = reader().read(roots.project)  # SEImporterLayoutUnknown (EXIT_CODE USAGE) before anything is written
      2. raises SEImporterSpecsMissing when roots.project/"harness.yaml" or the specifications folder is missing
      3. import_map = ImportMapFile(root).read(source); plan = ImportPlanner(root, folder).plan(reading, import_map)
      4. ImportView(console).preview(plan, import_map)
      5. not plan.writes and plan.changes == import_map.changes -> ImportView(console).report([], [], plan); return ExitCode.SUCCESS; nothing written
      6. answer = WriteApproval(console, assume_yes).confirm(QUESTION); code = settle(answer, COMMAND); code not None -> return code, nothing written (declined 0, no terminal and no yes 1)
      7. created = SpecPageCreation(roots, folder, console=console).create_all([SpecPageRequest(kind=i.kind, owner=i.owner, title=i.title) for i in plan.create]); the map with the new aliases (source ID -> page ID) and pages (page ID -> path) is written at once; then each new page is rewritten with ImportedPage().filled(text, item) through TextFile
      8. for each item of plan.replace: WriteApproval.confirm(REPLACE_QUESTION.format(path=&lt;page path>)); yes -> BackupFolder(root).save([&lt;page path>], &lt;UTC stamp of STAMP_FORMAT>) first, then the filled page written; no -> page left as it is
      9. the map written again with changes=plan.changes
      10. SpecCheck(roots, folder=folder, console=console).check() runs; its exit code is logged and never returned; its findings are clarification questions (BR-F4-08)
      11. ImportView(console).report(created, replaced, plan); return ExitCode.SUCCESS
      A page that cannot be written -> SEImporterPageUnwritable naming the file; pages created before stay in the map. The files of the source are only read.

hscaffold.module.adoption.importer.view.view
  class ImportView
    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    def preview(self, plan: ImportPlan, import_map: ImportMap) -> None  # lists the pages to create (kind, title, source ID), the pages to replace (page ID and path from import_map), the items not imported (file, line, reason), and each change with its added, modified and removed counts
    def report(self, created: Sequence[Tuple[str, str]], replaced: Sequence[str], plan: ImportPlan) -> None  # created: (page ID, path) pairs; replaced: page paths; also lists what was not imported and why, and each change with the note that it needs its roadmap ticket before spec change uses it
    Writes only through console.line(LineKind, str) and console.write(str).

hscaffold.module.adoption.importer.step.step
  class ImporterStep(AdoptStep)  # AdoptStep of hscaffold.module.adoption.step.step
    STAGE: ClassVar[AdoptStage] = AdoptStage.IMPORTER
    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None
    async def perform(self) -> None  # state.import_from None -> nothing written, exit_code stays ExitCode.SUCCESS; else self.exit_code = SourceImport(ScopeRoots(project=state.root, home=Path.home()), state.import_from, console=self.console).import_source()

Used: ImportSource, ImportItem, ImportedChange, ImportReading, ImportMap, ImportPlan (hscaffold.model.module.adoption.importer...); ImportSourceReader, BmadReader, OpenSpecReader (hscaffold.module.adoption.importer.source...); ImportMapFile (...importer.map.map), ImportedPage (...importer.page.page), ImportPlanner (...importer.plan.plan); SEImporterLayoutUnknown, SEImporterPageUnwritable, SEImporterSpecsMissing (hscaffold.module.adoption.importer.exception); AdoptStage.IMPORTER and AdoptState.import_from (hscaffold.model.module.adoption.step.enums, ...state.state); ScopeRoots (hscaffold.model.module.lifecycle.root.roots); SpecPageCreation (hscaffold.module.spec.page.creation); SpecPageRequest (hscaffold.model.module.spec.page.request); SpecCheck (hscaffold.module.spec.check.check); WriteApproval (hscaffold.module.lifecycle.approval.approval); BackupFolder (hscaffold.module.lifecycle.backup.backup, FOLDER ".hscaffold/backups").

### <a id="k12"></a>K12: READMEs of adoption, its models and the command layer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/adoption/README.md`
- `src/hscaffold/model/module/adoption/README.md`
- `src/hscaffold/command/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/adoption` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` print nothing.

**Brief:**

Update the three READMEs over the code T7.11 changed, in the shape of the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). No graph is drawn and no `.graphify/` folder is touched.

Specifications: UC-F2-08 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md), BR-F2-01 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), BR-F4-01 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), E-F4-05 (docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md), REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

What to write:
- `src/hscaffold/module/adoption/README.md`:
  - Status badge and note: the importer of T7.11 is built.
  - Roadmap table row T7.11: **Built.**, place `module/adoption/importer/`. The roadmap's `import/` cannot be a Python package name.
  - "How it works": the IMPORTER step after INSTALL, run only with `--from bmad|openspec`; on a managed project the step runs alone.
  - What each reader takes from the source's structure and what it lists as not imported.
  - The planner (create, replace, unchanged, not imported).
  - The preview and confirmation, the backup before a replaced page, the import map `.hscaffold/imports/<source>.json`, and the OpenSpec changes kept as deltas in it.
  - `spec check` questions that never change the exit code, and the second run that writes nothing.
  - Update the Mermaid diagram and the Structure section.
- `src/hscaffold/model/module/adoption/README.md`: the `importer/` models (`ImportSource`, `ImportItem`, `ImportedChange`, `ImportReading`, `ImportMap`, `ImportPlan`), `AdoptStage.IMPORTER` and `AdoptState.import_from`, with the diagram updated.
- `src/hscaffold/command/README.md`: the `--from` option of `adopt`. Change only what concerns `adopt`. This file is held by the open ticket T6.08, so this task starts once T6.08 has released it.

British English, no em dash, every link relative and working.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the importer models and of the new AdoptStage member and AdoptState field",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/adoption/importer/test_enums.py",
      "tests/model/module/adoption/importer/item/test_item.py",
      "tests/model/module/adoption/importer/change/test_change.py",
      "tests/model/module/adoption/importer/reading/test_reading.py",
      "tests/model/module/adoption/importer/map/test_map.py",
      "tests/model/module/adoption/importer/plan/test_plan.py",
      "tests/model/module/adoption/step/test_enums.py",
      "tests/model/module/adoption/state/test_state.py"
    ],
    "brief": "Write the tests of the Pydantic models of the importer of T7.11 and of the two changes to existing adoption models. The code does not exist yet: write the tests against the interface below, exactly.\n\nSpecifications: UC-F2-08 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md), BR-F4-01 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), E-F4-05 (docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md), BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Layout: docs/technical/architecture.md, docs/technical/layout.md.\n\nWhat to write:\n- One `Test<Model>` class per test file, each with the six tests AGENT.md requires (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`), plus a test for each model validator: `ImportItem` with kind None and no reason (`SEImportItemNoReason`), `ImportedChange` with no added, modified or removed item (`SEImportedChangeNoItem`), and `ImportMap` with an alias whose page ID is not in `pages` (`SEImportMapUnknownPage`). Also test `ImportMap.page_of` and `ImportPlan.writes`.\n- `tests/model/module/adoption/importer/test_enums.py`: one `TestEnums` class covering `ImportSource` (members, kebab values, unique).\n- Update `tests/model/module/adoption/step/test_enums.py` so the expected member list ends with `(\"IMPORTER\", \"importer\")` after `INSTALL`, and change nothing else in it.\n- Add cases for `import_from` to `tests/model/module/adoption/state/test_state.py`: its default `None`, an `ImportSource` value, the alias `import-from`, a bad value refused with `SEAdoptStateInvalidImportFrom`. Keep every existing test as it is.\n- Assert the specific exception classes. Use `pytest.mark.parametrize` for cases of one behaviour. No `__init__.py` in tests, no mocks.\n\nRules: AGENT.md Tests and Pydantic models sections. The convention tests also scan `tests/` (one class per file, `from __future__ import annotations`, no `|` unions, no `Any`).\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.adoption.importer. Every model: Pydantic v2 BaseModel, never logs, imports only hscaffold.model and hscaffold.core.exception. model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True). Every field has Field(description=...) and a field_validator named validate_<field>, mode=\"before\", without @classmethod, raising the field's own exception. Strings are stripped and an empty one is refused. bool is refused where an int is expected. None becomes the default where the field has one. Each exception package re-exports its grouped file through a sorted __all__. The model base is first in the file, built on SEInvalidModelException of hscaffold.core.exception. Exceptions are created as Exc(cause: str, action: str).\n\nhscaffold.model.module.adoption.importer.enums\n  @unique class ImportSource(StrEnum): BMAD = \"bmad\"; OPENSPEC = \"openspec\"\n\nhscaffold.model.module.adoption.importer.item.item\n  class ImportItem(BaseModel)  # one item a source states\n    LINE_MIN: ClassVar[int] = 1\n    OWNER_PATTERN: ClassVar[str] = r\"^(F[1-9][0-9]*|T[0-9]{2})$\"\n    source_id: str  # the ID the source gives the item (\"FR3\", \"NFR1\", \"auth/User login\", \"brief\"), one line, non-empty\n    kind: Optional[str] = None  # code of a specification kind (\"br\", \"req\"...), lower-cased; None when it fits no page kind\n    owner: Optional[str] = None  # F<n> or T<nn>, upper-cased, matching OWNER_PATTERN; set by the planner\n    title: str  # one line (no \\r or \\n), non-empty\n    text: str  # the source statement, non-empty, may span lines\n    file: str  # path relative to the project root, \"/\" separators; refused when absolute, holding \"\\\\\" or a \"..\" segment\n    line: int  # >= LINE_MIN, bool refused\n    reason: Optional[str] = None  # why it is not imported, one line; None for an imported item\n    @model_validator(mode=\"after\") validate_reason_given: kind None and reason None -> SEImportItemNoReason\n  hscaffold.model.module.adoption.importer.item.exception (file import_item_exceptions.py): SEInvalidImportItemException(SEInvalidModelException); then, each a subclass of it: SEImportItemInvalidFile, SEImportItemInvalidKind, SEImportItemInvalidLine, SEImportItemInvalidOwner, SEImportItemInvalidReason, SEImportItemInvalidSourceId, SEImportItemInvalidText, SEImportItemInvalidTitle, SEImportItemNoReason\n\nhscaffold.model.module.adoption.importer.change.change\n  class ImportedChange(BaseModel)  # one OpenSpec change read as a delta (E-F4-05)\n    name: str  # the change folder's name, one line, non-empty\n    file: str  # the change folder relative to the project root, \"/\" separators\n    added: List[str] = []  # source IDs \"<capability>/<requirement>\" of the ADDED requirements; None -> []\n    modified: List[str] = []\n    removed: List[str] = []\n    @model_validator(mode=\"after\") validate_has_item: added, modified and removed all empty -> SEImportedChangeNoItem\n  hscaffold.model.module.adoption.importer.change.exception (file imported_change_exceptions.py): SEInvalidImportedChangeException(SEInvalidModelException); SEImportedChangeInvalidAdded, SEImportedChangeInvalidFile, SEImportedChangeInvalidModified, SEImportedChangeInvalidName, SEImportedChangeInvalidRemoved, SEImportedChangeNoItem\n\nhscaffold.model.module.adoption.importer.reading.reading\n  class ImportReading(BaseModel)  # what a source reader found, nothing decided\n    source: ImportSource\n    items: List[ImportItem] = []\n    changes: List[ImportedChange] = []\n  hscaffold.model.module.adoption.importer.reading.exception (file import_reading_exceptions.py): SEInvalidImportReadingException(SEInvalidModelException); SEImportReadingInvalidChanges, SEImportReadingInvalidItems, SEImportReadingInvalidSource\n\nhscaffold.model.module.adoption.importer.map.map\n  class ImportMap(BaseModel)  # the content of .hscaffold/imports/<source>.json\n    source: ImportSource\n    aliases: Dict[str, str] = {}  # source ID -> page ID, e.g. \"FR3\" -> \"BR-F1-04\"\n    pages: Dict[str, str] = {}  # page ID -> page path relative to the project root, \"/\" separators\n    changes: List[ImportedChange] = []\n    @model_validator(mode=\"after\") validate_aliases_known: an alias whose page ID is not a key of pages -> SEImportMapUnknownPage\n    def page_of(self, source_id: str) -> Optional[str]  # the page ID that took the source ID, None when not imported\n  hscaffold.model.module.adoption.importer.map.exception (file import_map_exceptions.py): SEInvalidImportMapException(SEInvalidModelException); SEImportMapInvalidAliases, SEImportMapInvalidChanges, SEImportMapInvalidPages, SEImportMapInvalidSource, SEImportMapUnknownPage\n\nhscaffold.model.module.adoption.importer.plan.plan\n  class ImportPlan(BaseModel)\n    source: ImportSource\n    create: List[ImportItem] = []  # new source IDs, kind and owner set\n    replace: List[ImportItem] = []  # source IDs already imported whose page differs\n    unchanged: List[ImportItem] = []\n    not_imported: List[ImportItem] = []  # each with its reason\n    changes: List[ImportedChange] = []\n    @property def writes(self) -> bool  # True when create or replace is not empty\n  hscaffold.model.module.adoption.importer.plan.exception (file import_plan_exceptions.py): SEInvalidImportPlanException(SEInvalidModelException); SEImportPlanInvalidChanges, SEImportPlanInvalidCreate, SEImportPlanInvalidNotImported, SEImportPlanInvalidReplace, SEImportPlanInvalidSource, SEImportPlanInvalidUnchanged\n\nChanged models:\n  hscaffold.model.module.adoption.step.enums.AdoptStage gains IMPORTER = \"importer\", the last member, after INSTALL (docstring: \"Import a BMAD or OpenSpec project into the specifications, only with --from.\"). No other member changes.\n  hscaffold.model.module.adoption.state.state.AdoptState gains import_from: Optional[ImportSource] = Field(default=None, description=...), alias \"import-from\", validator validate_import_from: None stays None; an ImportSource or one of its values is accepted; anything else -> SEAdoptStateInvalidImportFrom. That exception is new, a subclass of the existing state base exception in adopt_state_exceptions.py, re-exported by hscaffold.model.module.adoption.state.exception.",
    "done_when": "`uv run pytest tests/model/module/adoption/importer -n 2` fails only because `hscaffold.model.module.adoption.importer` does not exist yet (ImportError at collection). The new cases of `tests/model/module/adoption/step/test_enums.py` and `tests/model/module/adoption/state/test_state.py` fail only on the missing member and field. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Package hscaffold.model.module.adoption.importer. Every model: Pydantic v2 BaseModel, never logs, imports only hscaffold.model and hscaffold.core.exception. model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True). Every field has Field(description=...) and a field_validator named validate_<field>, mode=\"before\", without @classmethod, raising the field's own exception. Strings are stripped and an empty one is refused. bool is refused where an int is expected. None becomes the default where the field has one. Each exception package re-exports its grouped file through a sorted __all__. The model base is first in the file, built on SEInvalidModelException of hscaffold.core.exception. Exceptions are created as Exc(cause: str, action: str).\n\nhscaffold.model.module.adoption.importer.enums\n  @unique class ImportSource(StrEnum): BMAD = \"bmad\"; OPENSPEC = \"openspec\"\n\nhscaffold.model.module.adoption.importer.item.item\n  class ImportItem(BaseModel)  # one item a source states\n    LINE_MIN: ClassVar[int] = 1\n    OWNER_PATTERN: ClassVar[str] = r\"^(F[1-9][0-9]*|T[0-9]{2})$\"\n    source_id: str  # the ID the source gives the item (\"FR3\", \"NFR1\", \"auth/User login\", \"brief\"), one line, non-empty\n    kind: Optional[str] = None  # code of a specification kind (\"br\", \"req\"...), lower-cased; None when it fits no page kind\n    owner: Optional[str] = None  # F<n> or T<nn>, upper-cased, matching OWNER_PATTERN; set by the planner\n    title: str  # one line (no \\r or \\n), non-empty\n    text: str  # the source statement, non-empty, may span lines\n    file: str  # path relative to the project root, \"/\" separators; refused when absolute, holding \"\\\\\" or a \"..\" segment\n    line: int  # >= LINE_MIN, bool refused\n    reason: Optional[str] = None  # why it is not imported, one line; None for an imported item\n    @model_validator(mode=\"after\") validate_reason_given: kind None and reason None -> SEImportItemNoReason\n  hscaffold.model.module.adoption.importer.item.exception (file import_item_exceptions.py): SEInvalidImportItemException(SEInvalidModelException); then, each a subclass of it: SEImportItemInvalidFile, SEImportItemInvalidKind, SEImportItemInvalidLine, SEImportItemInvalidOwner, SEImportItemInvalidReason, SEImportItemInvalidSourceId, SEImportItemInvalidText, SEImportItemInvalidTitle, SEImportItemNoReason\n\nhscaffold.model.module.adoption.importer.change.change\n  class ImportedChange(BaseModel)  # one OpenSpec change read as a delta (E-F4-05)\n    name: str  # the change folder's name, one line, non-empty\n    file: str  # the change folder relative to the project root, \"/\" separators\n    added: List[str] = []  # source IDs \"<capability>/<requirement>\" of the ADDED requirements; None -> []\n    modified: List[str] = []\n    removed: List[str] = []\n    @model_validator(mode=\"after\") validate_has_item: added, modified and removed all empty -> SEImportedChangeNoItem\n  hscaffold.model.module.adoption.importer.change.exception (file imported_change_exceptions.py): SEInvalidImportedChangeException(SEInvalidModelException); SEImportedChangeInvalidAdded, SEImportedChangeInvalidFile, SEImportedChangeInvalidModified, SEImportedChangeInvalidName, SEImportedChangeInvalidRemoved, SEImportedChangeNoItem\n\nhscaffold.model.module.adoption.importer.reading.reading\n  class ImportReading(BaseModel)  # what a source reader found, nothing decided\n    source: ImportSource\n    items: List[ImportItem] = []\n    changes: List[ImportedChange] = []\n  hscaffold.model.module.adoption.importer.reading.exception (file import_reading_exceptions.py): SEInvalidImportReadingException(SEInvalidModelException); SEImportReadingInvalidChanges, SEImportReadingInvalidItems, SEImportReadingInvalidSource\n\nhscaffold.model.module.adoption.importer.map.map\n  class ImportMap(BaseModel)  # the content of .hscaffold/imports/<source>.json\n    source: ImportSource\n    aliases: Dict[str, str] = {}  # source ID -> page ID, e.g. \"FR3\" -> \"BR-F1-04\"\n    pages: Dict[str, str] = {}  # page ID -> page path relative to the project root, \"/\" separators\n    changes: List[ImportedChange] = []\n    @model_validator(mode=\"after\") validate_aliases_known: an alias whose page ID is not a key of pages -> SEImportMapUnknownPage\n    def page_of(self, source_id: str) -> Optional[str]  # the page ID that took the source ID, None when not imported\n  hscaffold.model.module.adoption.importer.map.exception (file import_map_exceptions.py): SEInvalidImportMapException(SEInvalidModelException); SEImportMapInvalidAliases, SEImportMapInvalidChanges, SEImportMapInvalidPages, SEImportMapInvalidSource, SEImportMapUnknownPage\n\nhscaffold.model.module.adoption.importer.plan.plan\n  class ImportPlan(BaseModel)\n    source: ImportSource\n    create: List[ImportItem] = []  # new source IDs, kind and owner set\n    replace: List[ImportItem] = []  # source IDs already imported whose page differs\n    unchanged: List[ImportItem] = []\n    not_imported: List[ImportItem] = []  # each with its reason\n    changes: List[ImportedChange] = []\n    @property def writes(self) -> bool  # True when create or replace is not empty\n  hscaffold.model.module.adoption.importer.plan.exception (file import_plan_exceptions.py): SEInvalidImportPlanException(SEInvalidModelException); SEImportPlanInvalidChanges, SEImportPlanInvalidCreate, SEImportPlanInvalidNotImported, SEImportPlanInvalidReplace, SEImportPlanInvalidSource, SEImportPlanInvalidUnchanged\n\nChanged models:\n  hscaffold.model.module.adoption.step.enums.AdoptStage gains IMPORTER = \"importer\", the last member, after INSTALL (docstring: \"Import a BMAD or OpenSpec project into the specifications, only with --from.\"). No other member changes.\n  hscaffold.model.module.adoption.state.state.AdoptState gains import_from: Optional[ImportSource] = Field(default=None, description=...), alias \"import-from\", validator validate_import_from: None stays None; an ImportSource or one of its values is accepted; anything else -> SEAdoptStateInvalidImportFrom. That exception is new, a subclass of the existing state base exception in adopt_state_exceptions.py, re-exported by hscaffold.model.module.adoption.state.exception.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the importer errors and of the BMAD and OpenSpec source readers",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/importer/exception/test_importer_errors.py",
      "tests/module/adoption/importer/source/helpers.py",
      "tests/module/adoption/importer/source/test_source.py",
      "tests/module/adoption/importer/source/bmad/test_bmad.py",
      "tests/module/adoption/importer/source/openspec/test_openspec.py"
    ],
    "brief": "Write the tests of the importer's error family and of the two source readers, which read a BMAD or OpenSpec project and change nothing. The code does not exist yet: write the tests against the interface below, exactly.\n\nSpecifications: UC-F2-08 main flow steps 2 and 3, A2, E1, E2 and acceptance criterion 6 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md). BR-F2-01, the source is only read (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md). BR-F4-04, only what the structure states (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md). E-F4-05, a change read as a delta (docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md).\n\nWhat to write:\n- `tests/module/adoption/importer/source/helpers.py`: functions that write, from Python strings, a small sample BMAD project in a tmp_path: `docs/prd.md` with FR and NFR lines and two `## Epic` headings, `docs/project-brief.md`, `docs/architecture.md`, `docs/stories/1.1.login.md`. Also a sample OpenSpec project: `openspec/specs/auth/spec.md` with two `### Requirement:` blocks, one of them with no text, and `openspec/changes/add-2fa/` with `proposal.md` and `specs/auth/spec.md` holding `## ADDED Requirements`, `## MODIFIED Requirements` and `## REMOVED Requirements`. Add a change with none of the three sections, and `openspec/changes/archive/`. Keep no Markdown fixture files in `tests/`: build the samples in tmp_path.\n- test_bmad.py and test_openspec.py: the items each reader finds, in file order, with source_id, kind, title, text, file (relative, \"/\"), line and reason. The changes of OpenSpec, with `archive` left out. Items with no kind carry their reason. A missing folder or an unknown layout raises `SEImporterLayoutUnknown`, whose message names the folder and the known layouts. A file that is not UTF-8 raises `SEImporterSourceUnreadable`. **The sample's files are byte-identical after `read`** (hash every file before and after, acceptance 3).\n- test_source.py: `folder` and `detect` of both readers through the base `ImportSourceReader`, and that the base cannot be instantiated.\n- test_importer_errors.py: one test class covering each error's base class and EXIT_CODE (`SEImporterLayoutUnknown` has `ExitCode.USAGE`, the others `ExitCode.FAILURE`), and that `hscaffold.module.adoption.importer.exception` re-exports all six.\n\nRules: AGENT.md Tests (one `Test<Subject>` class per file, sentences as names, real files, no mocks).\n\nInterface (the tests and the code meet on it): hscaffold.module.adoption.importer.exception (re-exports through a sorted __all__), file importer_errors.py, base first then sorted by name, each with a docstring listing EXIT_CODE under Attributes:\n  class SEImporterError(SEAdoptionError)  # SEAdoptionError from hscaffold.module.adoption.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SEImporterLayoutUnknown(SEImporterError)  # EXIT_CODE = ExitCode.USAGE; the source folder is missing or its layout is unknown (UC-F2-08 E1)\n  class SEImporterMapUnreadable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE\n  class SEImporterPageUnwritable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE; names the page that cannot be written (E4)\n  class SEImporterSourceUnreadable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE\n  class SEImporterSpecsMissing(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE; harness.yaml or the specifications folder is missing\n  Each is created as Exc(cause: str, action: str) (SEError's constructor). ExitCode is in hscaffold.core.exception.enums.\n\nhscaffold.module.adoption.importer.source.source\n  class ImportSourceReader(ABC)\n    SOURCE: ClassVar[ImportSource]  # hscaffold.model.module.adoption.importer.enums.ImportSource\n    FOLDER: ClassVar[str]  # the layout's folder, relative to the project root\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def folder(self, root: Path) -> Path  # root / FOLDER\n    def detect(self, root: Path) -> bool  # True when the layout's marker is there\n    @abstractmethod def read(self, root: Path) -> ImportReading\n      # Raises SEImporterLayoutUnknown when the folder is missing or detect is False; the message names the folder and the known layouts \"bmad\" and \"openspec\".\n      # Raises SEImporterSourceUnreadable when a file cannot be read as UTF-8.\n      # Only reads: never writes, renames or touches a file.\n      # Every ImportItem.file is relative to root with \"/\"; line is the 1-based line of the item's bullet or heading (1 for a whole file).\n\nhscaffold.module.adoption.importer.source.bmad.bmad\n  class BmadReader(ImportSourceReader): SOURCE = ImportSource.BMAD; FOLDER = \"docs\"; marker: docs/prd.md is a file\n    read(root) returns ImportReading(source=BMAD, changes=[]) with, in this order:\n    - each line of docs/prd.md of the form \"FR<n>: <text>\" or \"- FR<n>: <text>\" -> ImportItem(source_id=\"FR<n>\", kind=\"br\", title=<text>, text=<text>)\n    - each line \"NFR<n>: <text>\" or \"- NFR<n>: <text>\" -> source_id \"NFR<n>\", kind \"req\" (FR and NFR lines in PRD line order)\n    - each \"## Epic <n>...\" heading of docs/prd.md -> source_id \"epic-<n>\", kind None, reason \"A roadmap row is not a page of the specifications.\"\n    - docs/project-brief.md or docs/brief.md, when present -> source_id \"brief\", kind None, reason \"No page kind takes a project brief: an agent is needed to split it.\"\n    - docs/architecture.md, when present -> source_id \"architecture\", kind None, reason \"An agent is needed to split the architecture into technical pages and decisions.\"\n    - each docs/stories/<epic>.<story>.<slug>.md, sorted -> source_id \"story-<epic>.<story>\", kind None, reason \"A roadmap row is not a page of the specifications.\"\n    For an item with no kind, title is the file name or the heading, and text is the title.\n\nhscaffold.module.adoption.importer.source.openspec.openspec\n  class OpenSpecReader(ImportSourceReader): SOURCE = ImportSource.OPENSPEC; FOLDER = \"openspec\"; marker: openspec/specs/ or openspec/changes/ is a folder\n    read(root) returns ImportReading(source=OPENSPEC) with:\n    - items: each \"### Requirement: <name>\" of openspec/specs/<capability>/spec.md, capabilities sorted -> ImportItem(source_id=\"<capability>/<name>\", kind=\"br\", title=<name>, text=the non-empty lines after the heading up to the next line starting with \"#\", joined with \"\\n\"); a requirement with no text -> kind None, reason \"The requirement states no text.\", text=<name>\n    - changes: each folder openspec/changes/<name>/ except \"archive\", sorted -> ImportedChange(name=<name>, file=\"openspec/changes/<name>\", added/modified/removed = \"<capability>/<requirement name>\" of each \"### Requirement: \" heading under \"## ADDED Requirements\", \"## MODIFIED Requirements\" and \"## REMOVED Requirements\" of its specs/<capability>/spec.md)\n    - a change with none of the three -> no ImportedChange, but an item source_id=\"change/<name>\", kind None, title=<name>, text=<name>, file=\"openspec/changes/<name>\", line=1, reason \"The change states no added, modified or removed requirement.\"\n\nModels used (from hscaffold.model.module.adoption.importer): ImportSource (enums), ImportItem (item.item: source_id, kind, owner, title, text, file, line, reason), ImportedChange (change.change: name, file, added, modified, removed), ImportReading (reading.reading: source, items, changes).",
    "done_when": "`uv run pytest tests/module/adoption/importer/source tests/module/adoption/importer/exception -n 2` fails only because `hscaffold.module.adoption.importer` does not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "hscaffold.module.adoption.importer.exception (re-exports through a sorted __all__), file importer_errors.py, base first then sorted by name, each with a docstring listing EXIT_CODE under Attributes:\n  class SEImporterError(SEAdoptionError)  # SEAdoptionError from hscaffold.module.adoption.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SEImporterLayoutUnknown(SEImporterError)  # EXIT_CODE = ExitCode.USAGE; the source folder is missing or its layout is unknown (UC-F2-08 E1)\n  class SEImporterMapUnreadable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE\n  class SEImporterPageUnwritable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE; names the page that cannot be written (E4)\n  class SEImporterSourceUnreadable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE\n  class SEImporterSpecsMissing(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE; harness.yaml or the specifications folder is missing\n  Each is created as Exc(cause: str, action: str) (SEError's constructor). ExitCode is in hscaffold.core.exception.enums.\n\nhscaffold.module.adoption.importer.source.source\n  class ImportSourceReader(ABC)\n    SOURCE: ClassVar[ImportSource]  # hscaffold.model.module.adoption.importer.enums.ImportSource\n    FOLDER: ClassVar[str]  # the layout's folder, relative to the project root\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def folder(self, root: Path) -> Path  # root / FOLDER\n    def detect(self, root: Path) -> bool  # True when the layout's marker is there\n    @abstractmethod def read(self, root: Path) -> ImportReading\n      # Raises SEImporterLayoutUnknown when the folder is missing or detect is False; the message names the folder and the known layouts \"bmad\" and \"openspec\".\n      # Raises SEImporterSourceUnreadable when a file cannot be read as UTF-8.\n      # Only reads: never writes, renames or touches a file.\n      # Every ImportItem.file is relative to root with \"/\"; line is the 1-based line of the item's bullet or heading (1 for a whole file).\n\nhscaffold.module.adoption.importer.source.bmad.bmad\n  class BmadReader(ImportSourceReader): SOURCE = ImportSource.BMAD; FOLDER = \"docs\"; marker: docs/prd.md is a file\n    read(root) returns ImportReading(source=BMAD, changes=[]) with, in this order:\n    - each line of docs/prd.md of the form \"FR<n>: <text>\" or \"- FR<n>: <text>\" -> ImportItem(source_id=\"FR<n>\", kind=\"br\", title=<text>, text=<text>)\n    - each line \"NFR<n>: <text>\" or \"- NFR<n>: <text>\" -> source_id \"NFR<n>\", kind \"req\" (FR and NFR lines in PRD line order)\n    - each \"## Epic <n>...\" heading of docs/prd.md -> source_id \"epic-<n>\", kind None, reason \"A roadmap row is not a page of the specifications.\"\n    - docs/project-brief.md or docs/brief.md, when present -> source_id \"brief\", kind None, reason \"No page kind takes a project brief: an agent is needed to split it.\"\n    - docs/architecture.md, when present -> source_id \"architecture\", kind None, reason \"An agent is needed to split the architecture into technical pages and decisions.\"\n    - each docs/stories/<epic>.<story>.<slug>.md, sorted -> source_id \"story-<epic>.<story>\", kind None, reason \"A roadmap row is not a page of the specifications.\"\n    For an item with no kind, title is the file name or the heading, and text is the title.\n\nhscaffold.module.adoption.importer.source.openspec.openspec\n  class OpenSpecReader(ImportSourceReader): SOURCE = ImportSource.OPENSPEC; FOLDER = \"openspec\"; marker: openspec/specs/ or openspec/changes/ is a folder\n    read(root) returns ImportReading(source=OPENSPEC) with:\n    - items: each \"### Requirement: <name>\" of openspec/specs/<capability>/spec.md, capabilities sorted -> ImportItem(source_id=\"<capability>/<name>\", kind=\"br\", title=<name>, text=the non-empty lines after the heading up to the next line starting with \"#\", joined with \"\\n\"); a requirement with no text -> kind None, reason \"The requirement states no text.\", text=<name>\n    - changes: each folder openspec/changes/<name>/ except \"archive\", sorted -> ImportedChange(name=<name>, file=\"openspec/changes/<name>\", added/modified/removed = \"<capability>/<requirement name>\" of each \"### Requirement: \" heading under \"## ADDED Requirements\", \"## MODIFIED Requirements\" and \"## REMOVED Requirements\" of its specs/<capability>/spec.md)\n    - a change with none of the three -> no ImportedChange, but an item source_id=\"change/<name>\", kind None, title=<name>, text=<name>, file=\"openspec/changes/<name>\", line=1, reason \"The change states no added, modified or removed requirement.\"\n\nModels used (from hscaffold.model.module.adoption.importer): ImportSource (enums), ImportItem (item.item: source_id, kind, owner, title, text, file, line, reason), ImportedChange (change.change: name, file, added, modified, removed), ImportReading (reading.reading: source, items, changes).",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the import map file, the imported page text and the import planner",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/importer/map/test_map.py",
      "tests/module/adoption/importer/page/test_page.py",
      "tests/module/adoption/importer/plan/helpers.py",
      "tests/module/adoption/importer/plan/test_plan.py"
    ],
    "brief": "Write the tests of three parts of the importer that write nothing but the import map: the import map file, the text of an imported page, and the planner that sorts items into create, replace, unchanged and not imported. The code does not exist yet: write the tests against the interface below, exactly.\n\nSpecifications: UC-F2-08 steps 3 to 5, A2, E2, E3 and the import map `.hscaffold/imports/<source>.json` (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md). BR-F4-01 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md). BR-F4-04, \"(Proposed)\" (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md). REQ-T01-03, nothing twice (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md).\n\nWhat to write:\n- test_map.py: `read` of an absent file gives an empty `ImportMap` of that source. `write` then `read` round-trips. The JSON keys are kebab-case. Writing the same map twice leaves the bytes unchanged. A file that is not JSON, holds a refused model or holds another source raises `SEImporterMapUnreadable`.\n- test_page.py: `body` holds the text, \"(Proposed)\", the file, the line and the source ID between START and END. `filled` puts it after the first `## ` heading and keeps every heading. It is idempotent: `filled(filled(t, i), i) == filled(t, i)`. A changed item replaces the previous block. `is_current`.\n- plan/helpers.py: build in tmp_path a project with `harness.yaml` and a specifications folder `docs/specs` that has exactly one functional owner folder with a `business-rules/` folder and a README with a Contents table, and one technical owner folder with `requirements/`. Look at how the tests of `tests/module/spec/page/` build such a project and reuse their approach.\n- test_plan.py: every rule of `ImportPlanner.plan`: no kind, duplicate source ID (both not imported), unknown kind, no single owner folder (none, and two), a known alias with its page current (unchanged), different (replace) or missing (not imported), a new item (create, owner set). Also `owner` for each case, `changes` copied, and that `plan` writes no file.\n\nRules: AGENT.md Tests.\n\nInterface (the tests and the code meet on it): hscaffold.module.adoption.importer.map.map\n  class ImportMapFile  # reads and writes .hscaffold/imports/<source>.json\n    FOLDER: ClassVar[str] = \".hscaffold/imports\"\n    SUFFIX: ClassVar[str] = \".json\"\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    def path(self, source: ImportSource) -> Path  # root / FOLDER / f\"{source.value}{SUFFIX}\"\n    def read(self, source: ImportSource) -> ImportMap  # ImportMap(source=source) when the file is absent; raises SEImporterMapUnreadable when the file is unreadable, not UTF-8 JSON, refused by the model, or of another source\n    def write(self, import_map: ImportMap) -> Path  # json.dumps(import_map.model_dump(mode=\"json\", by_alias=True), indent=2, sort_keys=True, ensure_ascii=False) + \"\\n\", written with TextFile().replace_text (hscaffold.core.file.text.text); returns the path; the same map written twice leaves the bytes unchanged\n\nhscaffold.module.adoption.importer.page.page\n  class ImportedPage  # the part of a page the import writes\n    PROPOSED: ClassVar[str] = \"(Proposed)\"\n    START: ClassVar[str] = \"<!-- hscaffold-import: {source_id} -->\"\n    END: ClassVar[str] = \"<!-- /hscaffold-import -->\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def body(self, item: ImportItem) -> str  # lines: START.format(source_id=item.source_id); item.text with \" (Proposed)\" after its last line; \"Source: `<file>`, line <line>, source ID `<source_id>`.\"; END\n    def filled(self, page_text: str, item: ImportItem) -> str  # body(item) as the first lines after the page's first \"## \" heading, one blank line around it, replacing a previous block of the same source ID; every heading kept; filled(filled(t, i), i) == filled(t, i)\n    def is_current(self, page_text: str, item: ImportItem) -> bool  # filled(page_text, item) == page_text\n\nhscaffold.module.adoption.importer.plan.plan\n  class ImportPlanner  # decides what the import does, writes nothing\n    def __init__(self, root: Path, folder: Optional[str] = None, catalog: Optional[SpecKindCatalog] = None, logger: Optional[Logger] = None) -> None  # folder: the specifications folder relative to root, SpecFlow.DEFAULT_FOLDER (\"docs/specs\") when None; catalog: SpecKindCatalog() of hscaffold.module.spec.page.kind.kind when None\n    def owner(self, kind: SpecKind) -> Optional[str]  # for a kind whose owner is SpecOwnerKind.FUNCTIONAL or TECHNICAL: \"F<n>\" or \"T<nn>\" of the only owner folder of <folder>/<kind.section>/ named f<n>-* or t<nn>-* that holds kind.folder; None when there is none or several, or when the kind takes no owner\n    def plan(self, reading: ImportReading, import_map: ImportMap) -> ImportPlan  # in reading order:\n      1. kind None -> not_imported, its reason kept\n      2. a source ID held by two items or more -> each of them not_imported, reason \"The source ID <id> is used twice.\"\n      3. a kind code the catalogue does not know (catalog.find raises SESpecKindUnknown) -> not_imported, reason \"No page kind <code> is known.\"\n      4. a kind that takes an owner and owner(kind) is None -> not_imported, reason \"No single owner folder of <section> takes a page of kind <code>.\"\n      5. import_map.page_of(source_id) not None: page file (root / import_map.pages[id]) missing -> not_imported, reason \"The page <page ID> that took it is missing.\"; ImportedPage().is_current(page text, item) -> unchanged; else -> replace\n      6. otherwise -> create, as item.model_copy(update={\"owner\": owner(kind)})\n      plan.changes = reading.changes; plan.source = reading.source; writes no file\n\nUsed: ImportSource (hscaffold.model.module.adoption.importer.enums), ImportItem (...importer.item.item), ImportedChange (...importer.change.change), ImportReading (...importer.reading.reading), ImportMap (...importer.map.map: source, aliases, pages, changes, page_of), ImportPlan (...importer.plan.plan: source, create, replace, unchanged, not_imported, changes, writes), SEImporterMapUnreadable (hscaffold.module.adoption.importer.exception), SpecKind (hscaffold.model.module.spec.kind.kind), SpecOwnerKind (hscaffold.model.module.spec.kind.enums).",
    "done_when": "`uv run pytest tests/module/adoption/importer/map tests/module/adoption/importer/page tests/module/adoption/importer/plan -n 2` fails only because the modules of `hscaffold.module.adoption.importer` do not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "hscaffold.module.adoption.importer.map.map\n  class ImportMapFile  # reads and writes .hscaffold/imports/<source>.json\n    FOLDER: ClassVar[str] = \".hscaffold/imports\"\n    SUFFIX: ClassVar[str] = \".json\"\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    def path(self, source: ImportSource) -> Path  # root / FOLDER / f\"{source.value}{SUFFIX}\"\n    def read(self, source: ImportSource) -> ImportMap  # ImportMap(source=source) when the file is absent; raises SEImporterMapUnreadable when the file is unreadable, not UTF-8 JSON, refused by the model, or of another source\n    def write(self, import_map: ImportMap) -> Path  # json.dumps(import_map.model_dump(mode=\"json\", by_alias=True), indent=2, sort_keys=True, ensure_ascii=False) + \"\\n\", written with TextFile().replace_text (hscaffold.core.file.text.text); returns the path; the same map written twice leaves the bytes unchanged\n\nhscaffold.module.adoption.importer.page.page\n  class ImportedPage  # the part of a page the import writes\n    PROPOSED: ClassVar[str] = \"(Proposed)\"\n    START: ClassVar[str] = \"<!-- hscaffold-import: {source_id} -->\"\n    END: ClassVar[str] = \"<!-- /hscaffold-import -->\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def body(self, item: ImportItem) -> str  # lines: START.format(source_id=item.source_id); item.text with \" (Proposed)\" after its last line; \"Source: `<file>`, line <line>, source ID `<source_id>`.\"; END\n    def filled(self, page_text: str, item: ImportItem) -> str  # body(item) as the first lines after the page's first \"## \" heading, one blank line around it, replacing a previous block of the same source ID; every heading kept; filled(filled(t, i), i) == filled(t, i)\n    def is_current(self, page_text: str, item: ImportItem) -> bool  # filled(page_text, item) == page_text\n\nhscaffold.module.adoption.importer.plan.plan\n  class ImportPlanner  # decides what the import does, writes nothing\n    def __init__(self, root: Path, folder: Optional[str] = None, catalog: Optional[SpecKindCatalog] = None, logger: Optional[Logger] = None) -> None  # folder: the specifications folder relative to root, SpecFlow.DEFAULT_FOLDER (\"docs/specs\") when None; catalog: SpecKindCatalog() of hscaffold.module.spec.page.kind.kind when None\n    def owner(self, kind: SpecKind) -> Optional[str]  # for a kind whose owner is SpecOwnerKind.FUNCTIONAL or TECHNICAL: \"F<n>\" or \"T<nn>\" of the only owner folder of <folder>/<kind.section>/ named f<n>-* or t<nn>-* that holds kind.folder; None when there is none or several, or when the kind takes no owner\n    def plan(self, reading: ImportReading, import_map: ImportMap) -> ImportPlan  # in reading order:\n      1. kind None -> not_imported, its reason kept\n      2. a source ID held by two items or more -> each of them not_imported, reason \"The source ID <id> is used twice.\"\n      3. a kind code the catalogue does not know (catalog.find raises SESpecKindUnknown) -> not_imported, reason \"No page kind <code> is known.\"\n      4. a kind that takes an owner and owner(kind) is None -> not_imported, reason \"No single owner folder of <section> takes a page of kind <code>.\"\n      5. import_map.page_of(source_id) not None: page file (root / import_map.pages[id]) missing -> not_imported, reason \"The page <page ID> that took it is missing.\"; ImportedPage().is_current(page text, item) -> unchanged; else -> replace\n      6. otherwise -> create, as item.model_copy(update={\"owner\": owner(kind)})\n      plan.changes = reading.changes; plan.source = reading.source; writes no file\n\nUsed: ImportSource (hscaffold.model.module.adoption.importer.enums), ImportItem (...importer.item.item), ImportedChange (...importer.change.change), ImportReading (...importer.reading.reading), ImportMap (...importer.map.map: source, aliases, pages, changes, page_of), ImportPlan (...importer.plan.plan: source, create, replace, unchanged, not_imported, changes, writes), SEImporterMapUnreadable (hscaffold.module.adoption.importer.exception), SpecKind (hscaffold.model.module.spec.kind.kind), SpecOwnerKind (hscaffold.model.module.spec.kind.enums).",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Acceptance tests of the import, its view and its adopt step",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/importer/importer/helpers.py",
      "tests/module/adoption/importer/importer/test_create.py",
      "tests/module/adoption/importer/importer/test_replace.py",
      "tests/module/adoption/importer/importer/test_rerun.py",
      "tests/module/adoption/importer/importer/test_change.py",
      "tests/module/adoption/importer/view/test_view.py",
      "tests/module/adoption/importer/step/test_step.py"
    ],
    "brief": "Write the acceptance tests of T7.11 against `SourceImport`, plus the tests of `ImportView` and of `ImporterStep`. The code does not exist yet: write the tests against the interface below, exactly. Each of the eight acceptance criteria of docs/tickets/T7.11/TICKET.md has at least one test named after it.\n\nSpecifications: UC-F2-08 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md). BR-F2-01 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md). BR-F4-01 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md). BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md). E-F4-05 (docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md). REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWhat to write:\n- helpers.py (in `tests/module/adoption/importer/importer/`): build in tmp_path a managed project, meaning `harness.yaml` with the specs module on and a specifications folder `docs/specs` with one functional owner folder holding `business-rules/` and one technical owner folder holding `requirements/`, each with its README Contents. Reuse the approach of `tests/module/spec/page/` and `tests/module/spec/check/`. Also write a small BMAD sample (`docs/prd.md` with FR and NFR lines, a brief, a story) and a small OpenSpec sample (`openspec/specs/auth/spec.md`, `openspec/changes/add-2fa/`), built from Python strings. Add a scripted `TerminalConsole` that answers yes or no, and a non-interactive one, as the tests of `tests/module/adoption/review/review/` and `tests/module/lifecycle/` do.\n- test_create.py:\n  - AC1: BMAD and OpenSpec, confirmed. Each importable item is a page with its next free ID and \"(Proposed)\", and `SpecCheck(...).check()` gives `ExitCode.SUCCESS` on the result.\n  - AC2: each source ID is found by `ImportMap.page_of` in `.hscaffold/imports/<source>.json`, and its page exists.\n  - AC3: every file of the sample is byte-identical after the import.\n  - AC6: imported pages with a vague word give clarification questions in the output and the exit code stays `SUCCESS`.\n  - Not-imported items are listed with file, line and reason.\n- test_replace.py:\n  - AC4: an imported page edited by hand is backed up under `.hscaffold/backups/<stamp>/` before being replaced, and replaced only after its own yes. On no it is left byte-identical.\n  - The whole import declined writes nothing and exits 0.\n- test_rerun.py:\n  - AC7: a second import of the same source creates no page, changes no byte and ends `SUCCESS`.\n  - No terminal and no assume_yes: the preview is printed, nothing is written, and the result is `ExitCode.FAILURE`.\n- test_change.py:\n  - AC8: an OpenSpec change is in the map's `changes` as an `ImportedChange` with its added, modified and removed source IDs, and the report lists it.\n  - An unknown layout raises `SEImporterLayoutUnknown` (exit code `USAGE`) and writes nothing.\n  - A project without `harness.yaml` or without its specifications folder raises `SEImporterSpecsMissing` and writes nothing.\n- view/test_view.py: what `preview` and `report` write for each list of the plan.\n- step/test_step.py:\n  - `ImporterStep.STAGE == AdoptStage.IMPORTER`.\n  - `AdoptStepRegistry().steps()` ends with `ImporterStep`.\n  - With `state.import_from` None the step writes nothing and its exit_code is SUCCESS (AC5).\n  - With a source, on a managed sample, it imports.\n  - Run the coroutine through `asyncio.run`, never as an async test.\n\nRules: AGENT.md Tests (no mocks, real files, `asyncio.run`, one class per file).\n\nInterface (the tests and the code meet on it): hscaffold.module.adoption.importer.importer\n  class SourceImport  # the import of one BMAD or OpenSpec project into the specifications\n    COMMAND: ClassVar[str] = \"adopt --from\"\n    QUESTION: ClassVar[str] = \"write the imported pages?\"\n    REPLACE_QUESTION: ClassVar[str] = \"replace {path}? A backup is saved first.\"\n    STAMP_FORMAT: ClassVar[str] = \"%Y%m%dT%H%M%SZ\"\n    def __init__(self, roots: ScopeRoots, source: ImportSource, folder: Optional[str] = None, assume_yes: bool = False, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None  # folder: specifications folder relative to roots.project, \"docs/specs\" when None; console: TerminalConsole() when None\n    def reader(self) -> ImportSourceReader  # match source: ImportSource.BMAD -> BmadReader(); ImportSource.OPENSPEC -> OpenSpecReader()\n    def import_source(self) -> ExitCode, in this order:\n      1. reading = reader().read(roots.project)  # SEImporterLayoutUnknown (EXIT_CODE USAGE) before anything is written\n      2. raises SEImporterSpecsMissing when roots.project/\"harness.yaml\" or the specifications folder is missing\n      3. import_map = ImportMapFile(root).read(source); plan = ImportPlanner(root, folder).plan(reading, import_map)\n      4. ImportView(console).preview(plan, import_map)\n      5. not plan.writes and plan.changes == import_map.changes -> ImportView(console).report([], [], plan); return ExitCode.SUCCESS; nothing written\n      6. answer = WriteApproval(console, assume_yes).confirm(QUESTION); code = settle(answer, COMMAND); code not None -> return code, nothing written (declined 0, no terminal and no yes 1)\n      7. created = SpecPageCreation(roots, folder, console=console).create_all([SpecPageRequest(kind=i.kind, owner=i.owner, title=i.title) for i in plan.create]); the map with the new aliases (source ID -> page ID) and pages (page ID -> path) is written at once; then each new page is rewritten with ImportedPage().filled(text, item) through TextFile\n      8. for each item of plan.replace: WriteApproval.confirm(REPLACE_QUESTION.format(path=<page path>)); yes -> BackupFolder(root).save([<page path>], <UTC stamp of STAMP_FORMAT>) first, then the filled page written; no -> page left as it is\n      9. the map written again with changes=plan.changes\n      10. SpecCheck(roots, folder=folder, console=console).check() runs; its exit code is logged and never returned; its findings are clarification questions (BR-F4-08)\n      11. ImportView(console).report(created, replaced, plan); return ExitCode.SUCCESS\n      A page that cannot be written -> SEImporterPageUnwritable naming the file; pages created before stay in the map. The files of the source are only read.\n\nhscaffold.module.adoption.importer.view.view\n  class ImportView\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def preview(self, plan: ImportPlan, import_map: ImportMap) -> None  # lists the pages to create (kind, title, source ID), the pages to replace (page ID and path from import_map), the items not imported (file, line, reason), and each change with its added, modified and removed counts\n    def report(self, created: Sequence[Tuple[str, str]], replaced: Sequence[str], plan: ImportPlan) -> None  # created: (page ID, path) pairs; replaced: page paths; also lists what was not imported and why, and each change with the note that it needs its roadmap ticket before spec change uses it\n    Writes only through console.line(LineKind, str) and console.write(str).\n\nhscaffold.module.adoption.importer.step.step\n  class ImporterStep(AdoptStep)  # AdoptStep of hscaffold.module.adoption.step.step\n    STAGE: ClassVar[AdoptStage] = AdoptStage.IMPORTER\n    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    async def perform(self) -> None  # state.import_from None -> nothing written, exit_code stays ExitCode.SUCCESS; else self.exit_code = SourceImport(ScopeRoots(project=state.root, home=Path.home()), state.import_from, console=self.console).import_source()\n\nUsed: ImportSource, ImportItem, ImportedChange, ImportReading, ImportMap, ImportPlan (hscaffold.model.module.adoption.importer...); ImportSourceReader, BmadReader, OpenSpecReader (hscaffold.module.adoption.importer.source...); ImportMapFile (...importer.map.map), ImportedPage (...importer.page.page), ImportPlanner (...importer.plan.plan); SEImporterLayoutUnknown, SEImporterPageUnwritable, SEImporterSpecsMissing (hscaffold.module.adoption.importer.exception); AdoptStage.IMPORTER and AdoptState.import_from (hscaffold.model.module.adoption.step.enums, ...state.state); ScopeRoots (hscaffold.model.module.lifecycle.root.roots); SpecPageCreation (hscaffold.module.spec.page.creation); SpecPageRequest (hscaffold.model.module.spec.page.request); SpecCheck (hscaffold.module.spec.check.check); WriteApproval (hscaffold.module.lifecycle.approval.approval); BackupFolder (hscaffold.module.lifecycle.backup.backup, FOLDER \".hscaffold/backups\").",
    "done_when": "`uv run pytest tests/module/adoption/importer/importer tests/module/adoption/importer/view tests/module/adoption/importer/step -n 2` fails only because the modules of `hscaffold.module.adoption.importer` do not exist yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "hscaffold.module.adoption.importer.importer\n  class SourceImport  # the import of one BMAD or OpenSpec project into the specifications\n    COMMAND: ClassVar[str] = \"adopt --from\"\n    QUESTION: ClassVar[str] = \"write the imported pages?\"\n    REPLACE_QUESTION: ClassVar[str] = \"replace {path}? A backup is saved first.\"\n    STAMP_FORMAT: ClassVar[str] = \"%Y%m%dT%H%M%SZ\"\n    def __init__(self, roots: ScopeRoots, source: ImportSource, folder: Optional[str] = None, assume_yes: bool = False, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None  # folder: specifications folder relative to roots.project, \"docs/specs\" when None; console: TerminalConsole() when None\n    def reader(self) -> ImportSourceReader  # match source: ImportSource.BMAD -> BmadReader(); ImportSource.OPENSPEC -> OpenSpecReader()\n    def import_source(self) -> ExitCode, in this order:\n      1. reading = reader().read(roots.project)  # SEImporterLayoutUnknown (EXIT_CODE USAGE) before anything is written\n      2. raises SEImporterSpecsMissing when roots.project/\"harness.yaml\" or the specifications folder is missing\n      3. import_map = ImportMapFile(root).read(source); plan = ImportPlanner(root, folder).plan(reading, import_map)\n      4. ImportView(console).preview(plan, import_map)\n      5. not plan.writes and plan.changes == import_map.changes -> ImportView(console).report([], [], plan); return ExitCode.SUCCESS; nothing written\n      6. answer = WriteApproval(console, assume_yes).confirm(QUESTION); code = settle(answer, COMMAND); code not None -> return code, nothing written (declined 0, no terminal and no yes 1)\n      7. created = SpecPageCreation(roots, folder, console=console).create_all([SpecPageRequest(kind=i.kind, owner=i.owner, title=i.title) for i in plan.create]); the map with the new aliases (source ID -> page ID) and pages (page ID -> path) is written at once; then each new page is rewritten with ImportedPage().filled(text, item) through TextFile\n      8. for each item of plan.replace: WriteApproval.confirm(REPLACE_QUESTION.format(path=<page path>)); yes -> BackupFolder(root).save([<page path>], <UTC stamp of STAMP_FORMAT>) first, then the filled page written; no -> page left as it is\n      9. the map written again with changes=plan.changes\n      10. SpecCheck(roots, folder=folder, console=console).check() runs; its exit code is logged and never returned; its findings are clarification questions (BR-F4-08)\n      11. ImportView(console).report(created, replaced, plan); return ExitCode.SUCCESS\n      A page that cannot be written -> SEImporterPageUnwritable naming the file; pages created before stay in the map. The files of the source are only read.\n\nhscaffold.module.adoption.importer.view.view\n  class ImportView\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def preview(self, plan: ImportPlan, import_map: ImportMap) -> None  # lists the pages to create (kind, title, source ID), the pages to replace (page ID and path from import_map), the items not imported (file, line, reason), and each change with its added, modified and removed counts\n    def report(self, created: Sequence[Tuple[str, str]], replaced: Sequence[str], plan: ImportPlan) -> None  # created: (page ID, path) pairs; replaced: page paths; also lists what was not imported and why, and each change with the note that it needs its roadmap ticket before spec change uses it\n    Writes only through console.line(LineKind, str) and console.write(str).\n\nhscaffold.module.adoption.importer.step.step\n  class ImporterStep(AdoptStep)  # AdoptStep of hscaffold.module.adoption.step.step\n    STAGE: ClassVar[AdoptStage] = AdoptStage.IMPORTER\n    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    async def perform(self) -> None  # state.import_from None -> nothing written, exit_code stays ExitCode.SUCCESS; else self.exit_code = SourceImport(ScopeRoots(project=state.root, home=Path.home()), state.import_from, console=self.console).import_source()\n\nUsed: ImportSource, ImportItem, ImportedChange, ImportReading, ImportMap, ImportPlan (hscaffold.model.module.adoption.importer...); ImportSourceReader, BmadReader, OpenSpecReader (hscaffold.module.adoption.importer.source...); ImportMapFile (...importer.map.map), ImportedPage (...importer.page.page), ImportPlanner (...importer.plan.plan); SEImporterLayoutUnknown, SEImporterPageUnwritable, SEImporterSpecsMissing (hscaffold.module.adoption.importer.exception); AdoptStage.IMPORTER and AdoptState.import_from (hscaffold.model.module.adoption.step.enums, ...state.state); ScopeRoots (hscaffold.model.module.lifecycle.root.roots); SpecPageCreation (hscaffold.module.spec.page.creation); SpecPageRequest (hscaffold.model.module.spec.page.request); SpecCheck (hscaffold.module.spec.check.check); WriteApproval (hscaffold.module.lifecycle.approval.approval); BackupFolder (hscaffold.module.lifecycle.backup.backup, FOLDER \".hscaffold/backups\").",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of adopt --from in the flow and the command, the old behaviour unchanged",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/adoption/flow/test_flow.py",
      "tests/module/adoption/flow/importing_step.py",
      "tests/command/adoption/test_adopt.py"
    ],
    "brief": "Add tests for the `--from` flag of `hscaffold adopt` and for `AdoptFlow(import_from=...)`. Keep every existing test of both files exactly as it is, because acceptance criterion 5 of docs/tickets/T7.11/TICKET.md says they pass unchanged. The code does not exist yet: write the tests against the interface below, exactly.\n\nSpecifications: D47, today's behaviour kept without the flag (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). UC-F2-08 trigger: run after adopt, or on its own in a project that has a specifications folder (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md).\n\nWhat to write:\n- `tests/module/adoption/flow/importing_step.py`: a stand-in `AdoptStep` of `STAGE = AdoptStage.IMPORTER` that records the `import_from` of the state it is given and sets a chosen exit code. It is one class in one file, like `following_step.py`.\n- New tests in test_flow.py, using an `AdoptStepRegistry` built from stand-in steps:\n  - A managed project (with `harness.yaml`) and `import_from` set runs only the importer step and returns its exit code, without the managed line.\n  - A managed project without `import_from` is unchanged: the managed line and SUCCESS, and the importer step is not run.\n  - A managed project with `import_from` but no importer step registered: the managed line and SUCCESS.\n  - An unmanaged project with `import_from` runs every step in order, and the state carries `import_from`.\n  - Run coroutines through `asyncio.run`.\n- New tests in test_adopt.py, through Typer's runner as the file already does:\n  - `--from bmad` and `--from openspec` are accepted and reach the flow. Use a managed tmp project with no sample, so the result is the layout error's exit code 2. Alternatively, check the help text lists `--from`.\n  - `--from other` is a usage error (exit 2).\n  - The help shows `IMPORT_FROM_HELP`.\n\nRules: AGENT.md Tests.\n\nInterface (the tests and the code meet on it): hscaffold.module.adoption.flow.flow.AdoptFlow\n  def __init__(self, folder: Optional[Path] = None, scan_only: bool = False, registry: Optional[Registry] = None, steps: Optional[AdoptStepRegistry] = None, console: Optional[TerminalConsole] = None, import_from: Optional[ImportSource] = None, logger: Optional[Logger] = None) -> None  # stores self.import_from; logger stays last\n  async def adopt(self) -> ExitCode\n    - import_from None: unchanged (a managed project writes MANAGED_LINE and returns SUCCESS; otherwise the steps in order, with the scan decisions of today)\n    - import_from set and the project managed (harness.yaml or the manifest present): when self.steps holds a step of AdoptStage.IMPORTER, only that step runs, built by AdoptStepFactory with AdoptState(root=folder, import_from=import_from), and its exit code is returned without MANAGED_LINE; when it holds none, MANAGED_LINE and SUCCESS as before\n    - import_from set and the project not managed: every step in order as today, the state built as AdoptState(root=folder, import_from=import_from)\n    - Ctrl+C handling unchanged\n\nhscaffold.command.adoption.adopt.AdoptCommand\n  IMPORT_FROM_HELP: ClassVar[str] = \"Import a BMAD or OpenSpec project into the specifications.\"\n  def adopt(self, ctx: typer.Context, scan_only: Annotated[bool, typer.Option(\"--scan-only\", help=AdoptCommand.SCAN_ONLY_HELP)] = False, import_from: Annotated[Optional[ImportSource], typer.Option(\"--from\", help=AdoptCommand.IMPORT_FROM_HELP)] = None) -> None\n    # no logic: self._leave(ctx, asyncio.run(AdoptFlow(scan_only=scan_only, import_from=import_from).adopt()))\n  --from takes \"bmad\" or \"openspec\" only; any other value is Typer's usage error, exit 2.\n\nUsed: ImportSource (hscaffold.model.module.adoption.importer.enums: BMAD = \"bmad\", OPENSPEC = \"openspec\"); AdoptStage.IMPORTER = \"importer\", the last member (hscaffold.model.module.adoption.step.enums); AdoptState.import_from: Optional[ImportSource] = None (hscaffold.model.module.adoption.state.state); AdoptStep (hscaffold.module.adoption.step.step); AdoptStepRegistry (hscaffold.module.adoption.step.registry.registry).",
    "done_when": "The existing tests of `tests/module/adoption/flow/test_flow.py` and `tests/command/adoption/test_adopt.py` still pass. `uv run pytest tests/module/adoption/flow tests/command/adoption -n 2` fails only on the new tests, because `AdoptFlow` has no `import_from`, `AdoptStage` has no `IMPORTER` and `AdoptCommand` has no `--from` yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "hscaffold.module.adoption.flow.flow.AdoptFlow\n  def __init__(self, folder: Optional[Path] = None, scan_only: bool = False, registry: Optional[Registry] = None, steps: Optional[AdoptStepRegistry] = None, console: Optional[TerminalConsole] = None, import_from: Optional[ImportSource] = None, logger: Optional[Logger] = None) -> None  # stores self.import_from; logger stays last\n  async def adopt(self) -> ExitCode\n    - import_from None: unchanged (a managed project writes MANAGED_LINE and returns SUCCESS; otherwise the steps in order, with the scan decisions of today)\n    - import_from set and the project managed (harness.yaml or the manifest present): when self.steps holds a step of AdoptStage.IMPORTER, only that step runs, built by AdoptStepFactory with AdoptState(root=folder, import_from=import_from), and its exit code is returned without MANAGED_LINE; when it holds none, MANAGED_LINE and SUCCESS as before\n    - import_from set and the project not managed: every step in order as today, the state built as AdoptState(root=folder, import_from=import_from)\n    - Ctrl+C handling unchanged\n\nhscaffold.command.adoption.adopt.AdoptCommand\n  IMPORT_FROM_HELP: ClassVar[str] = \"Import a BMAD or OpenSpec project into the specifications.\"\n  def adopt(self, ctx: typer.Context, scan_only: Annotated[bool, typer.Option(\"--scan-only\", help=AdoptCommand.SCAN_ONLY_HELP)] = False, import_from: Annotated[Optional[ImportSource], typer.Option(\"--from\", help=AdoptCommand.IMPORT_FROM_HELP)] = None) -> None\n    # no logic: self._leave(ctx, asyncio.run(AdoptFlow(scan_only=scan_only, import_from=import_from).adopt()))\n  --from takes \"bmad\" or \"openspec\" only; any other value is Typer's usage error, exit 2.\n\nUsed: ImportSource (hscaffold.model.module.adoption.importer.enums: BMAD = \"bmad\", OPENSPEC = \"openspec\"); AdoptStage.IMPORTER = \"importer\", the last member (hscaffold.model.module.adoption.step.enums); AdoptState.import_from: Optional[ImportSource] = None (hscaffold.model.module.adoption.state.state); AdoptStep (hscaffold.module.adoption.step.step); AdoptStepRegistry (hscaffold.module.adoption.step.registry.registry).",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Importer models, the IMPORTER stage and AdoptState.import_from",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/adoption/importer/__init__.py",
      "src/hscaffold/model/module/adoption/importer/enums.py",
      "src/hscaffold/model/module/adoption/importer/item/__init__.py",
      "src/hscaffold/model/module/adoption/importer/item/item.py",
      "src/hscaffold/model/module/adoption/importer/item/exception/__init__.py",
      "src/hscaffold/model/module/adoption/importer/item/exception/import_item_exceptions.py",
      "src/hscaffold/model/module/adoption/importer/change/__init__.py",
      "src/hscaffold/model/module/adoption/importer/change/change.py",
      "src/hscaffold/model/module/adoption/importer/change/exception/__init__.py",
      "src/hscaffold/model/module/adoption/importer/change/exception/imported_change_exceptions.py",
      "src/hscaffold/model/module/adoption/importer/reading/__init__.py",
      "src/hscaffold/model/module/adoption/importer/reading/reading.py",
      "src/hscaffold/model/module/adoption/importer/reading/exception/__init__.py",
      "src/hscaffold/model/module/adoption/importer/reading/exception/import_reading_exceptions.py",
      "src/hscaffold/model/module/adoption/importer/map/__init__.py",
      "src/hscaffold/model/module/adoption/importer/map/map.py",
      "src/hscaffold/model/module/adoption/importer/map/exception/__init__.py",
      "src/hscaffold/model/module/adoption/importer/map/exception/import_map_exceptions.py",
      "src/hscaffold/model/module/adoption/importer/plan/__init__.py",
      "src/hscaffold/model/module/adoption/importer/plan/plan.py",
      "src/hscaffold/model/module/adoption/importer/plan/exception/__init__.py",
      "src/hscaffold/model/module/adoption/importer/plan/exception/import_plan_exceptions.py",
      "src/hscaffold/model/module/adoption/step/enums.py",
      "src/hscaffold/model/module/adoption/state/state.py",
      "src/hscaffold/model/module/adoption/state/exception/__init__.py",
      "src/hscaffold/model/module/adoption/state/exception/adopt_state_exceptions.py"
    ],
    "brief": "Write the Pydantic models of the importer of T7.11 in the `model` layer (D37: Pydantic, never dataclasses, never logging, no `@classmethod`). Add `AdoptStage.IMPORTER` and `AdoptState.import_from`, exactly as the interface below says, so that the tests of K01 pass.\n\nSpecifications: UC-F2-08 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md). BR-F4-01 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md). E-F4-05 (docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md). BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Layers: docs/technical/architecture.md, docs/technical/layout.md.\n\nHow:\n- Follow `src/hscaffold/model/module/adoption/state/state.py` and the models of `model/module/adoption/review/` for the shape: the config, the kebab aliases, the validators with their own exceptions, and the Google docstrings with `Attributes:`, `Args:`, `Returns:` and `Raises:`.\n- Each exception package re-exports its grouped file in a sorted `__all__`, with the model base first in the file and the others sorted by name.\n- `AdoptStage.IMPORTER` goes last, after `INSTALL`, with its line under `Attributes:`. Add to the class `Notes:` that the importer runs only with `--from`.\n- `AdoptState.import_from` and `SEAdoptStateInvalidImportFrom` are added without changing the other fields.\n- Mind the convention rules of AGENT.md: one class per file, at most five Python files per folder, file names never starting with their folder's name, `from __future__ import annotations`, import groups, no `|`, no `Any`, British English, no em dash.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.adoption.importer. Every model: Pydantic v2 BaseModel, never logs, imports only hscaffold.model and hscaffold.core.exception. model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True). Every field has Field(description=...) and a field_validator named validate_<field>, mode=\"before\", without @classmethod, raising the field's own exception. Strings are stripped and an empty one is refused. bool is refused where an int is expected. None becomes the default where the field has one. Each exception package re-exports its grouped file through a sorted __all__. The model base is first in the file, built on SEInvalidModelException of hscaffold.core.exception. Exceptions are created as Exc(cause: str, action: str).\n\nhscaffold.model.module.adoption.importer.enums\n  @unique class ImportSource(StrEnum): BMAD = \"bmad\"; OPENSPEC = \"openspec\"\n\nhscaffold.model.module.adoption.importer.item.item\n  class ImportItem(BaseModel)  # one item a source states\n    LINE_MIN: ClassVar[int] = 1\n    OWNER_PATTERN: ClassVar[str] = r\"^(F[1-9][0-9]*|T[0-9]{2})$\"\n    source_id: str  # the ID the source gives the item (\"FR3\", \"NFR1\", \"auth/User login\", \"brief\"), one line, non-empty\n    kind: Optional[str] = None  # code of a specification kind (\"br\", \"req\"...), lower-cased; None when it fits no page kind\n    owner: Optional[str] = None  # F<n> or T<nn>, upper-cased, matching OWNER_PATTERN; set by the planner\n    title: str  # one line (no \\r or \\n), non-empty\n    text: str  # the source statement, non-empty, may span lines\n    file: str  # path relative to the project root, \"/\" separators; refused when absolute, holding \"\\\\\" or a \"..\" segment\n    line: int  # >= LINE_MIN, bool refused\n    reason: Optional[str] = None  # why it is not imported, one line; None for an imported item\n    @model_validator(mode=\"after\") validate_reason_given: kind None and reason None -> SEImportItemNoReason\n  hscaffold.model.module.adoption.importer.item.exception (file import_item_exceptions.py): SEInvalidImportItemException(SEInvalidModelException); then, each a subclass of it: SEImportItemInvalidFile, SEImportItemInvalidKind, SEImportItemInvalidLine, SEImportItemInvalidOwner, SEImportItemInvalidReason, SEImportItemInvalidSourceId, SEImportItemInvalidText, SEImportItemInvalidTitle, SEImportItemNoReason\n\nhscaffold.model.module.adoption.importer.change.change\n  class ImportedChange(BaseModel)  # one OpenSpec change read as a delta (E-F4-05)\n    name: str  # the change folder's name, one line, non-empty\n    file: str  # the change folder relative to the project root, \"/\" separators\n    added: List[str] = []  # source IDs \"<capability>/<requirement>\" of the ADDED requirements; None -> []\n    modified: List[str] = []\n    removed: List[str] = []\n    @model_validator(mode=\"after\") validate_has_item: added, modified and removed all empty -> SEImportedChangeNoItem\n  hscaffold.model.module.adoption.importer.change.exception (file imported_change_exceptions.py): SEInvalidImportedChangeException(SEInvalidModelException); SEImportedChangeInvalidAdded, SEImportedChangeInvalidFile, SEImportedChangeInvalidModified, SEImportedChangeInvalidName, SEImportedChangeInvalidRemoved, SEImportedChangeNoItem\n\nhscaffold.model.module.adoption.importer.reading.reading\n  class ImportReading(BaseModel)  # what a source reader found, nothing decided\n    source: ImportSource\n    items: List[ImportItem] = []\n    changes: List[ImportedChange] = []\n  hscaffold.model.module.adoption.importer.reading.exception (file import_reading_exceptions.py): SEInvalidImportReadingException(SEInvalidModelException); SEImportReadingInvalidChanges, SEImportReadingInvalidItems, SEImportReadingInvalidSource\n\nhscaffold.model.module.adoption.importer.map.map\n  class ImportMap(BaseModel)  # the content of .hscaffold/imports/<source>.json\n    source: ImportSource\n    aliases: Dict[str, str] = {}  # source ID -> page ID, e.g. \"FR3\" -> \"BR-F1-04\"\n    pages: Dict[str, str] = {}  # page ID -> page path relative to the project root, \"/\" separators\n    changes: List[ImportedChange] = []\n    @model_validator(mode=\"after\") validate_aliases_known: an alias whose page ID is not a key of pages -> SEImportMapUnknownPage\n    def page_of(self, source_id: str) -> Optional[str]  # the page ID that took the source ID, None when not imported\n  hscaffold.model.module.adoption.importer.map.exception (file import_map_exceptions.py): SEInvalidImportMapException(SEInvalidModelException); SEImportMapInvalidAliases, SEImportMapInvalidChanges, SEImportMapInvalidPages, SEImportMapInvalidSource, SEImportMapUnknownPage\n\nhscaffold.model.module.adoption.importer.plan.plan\n  class ImportPlan(BaseModel)\n    source: ImportSource\n    create: List[ImportItem] = []  # new source IDs, kind and owner set\n    replace: List[ImportItem] = []  # source IDs already imported whose page differs\n    unchanged: List[ImportItem] = []\n    not_imported: List[ImportItem] = []  # each with its reason\n    changes: List[ImportedChange] = []\n    @property def writes(self) -> bool  # True when create or replace is not empty\n  hscaffold.model.module.adoption.importer.plan.exception (file import_plan_exceptions.py): SEInvalidImportPlanException(SEInvalidModelException); SEImportPlanInvalidChanges, SEImportPlanInvalidCreate, SEImportPlanInvalidNotImported, SEImportPlanInvalidReplace, SEImportPlanInvalidSource, SEImportPlanInvalidUnchanged\n\nChanged models:\n  hscaffold.model.module.adoption.step.enums.AdoptStage gains IMPORTER = \"importer\", the last member, after INSTALL (docstring: \"Import a BMAD or OpenSpec project into the specifications, only with --from.\"). No other member changes.\n  hscaffold.model.module.adoption.state.state.AdoptState gains import_from: Optional[ImportSource] = Field(default=None, description=...), alias \"import-from\", validator validate_import_from: None stays None; an ImportSource or one of its values is accepted; anything else -> SEAdoptStateInvalidImportFrom. That exception is new, a subclass of the existing state base exception in adopt_state_exceptions.py, re-exported by hscaffold.model.module.adoption.state.exception.",
    "done_when": "`uv run pytest tests/model/module/adoption -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/adoption` and `uv run mypy src/hscaffold/model/module/adoption` pass.",
    "interface": "Package hscaffold.model.module.adoption.importer. Every model: Pydantic v2 BaseModel, never logs, imports only hscaffold.model and hscaffold.core.exception. model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True). Every field has Field(description=...) and a field_validator named validate_<field>, mode=\"before\", without @classmethod, raising the field's own exception. Strings are stripped and an empty one is refused. bool is refused where an int is expected. None becomes the default where the field has one. Each exception package re-exports its grouped file through a sorted __all__. The model base is first in the file, built on SEInvalidModelException of hscaffold.core.exception. Exceptions are created as Exc(cause: str, action: str).\n\nhscaffold.model.module.adoption.importer.enums\n  @unique class ImportSource(StrEnum): BMAD = \"bmad\"; OPENSPEC = \"openspec\"\n\nhscaffold.model.module.adoption.importer.item.item\n  class ImportItem(BaseModel)  # one item a source states\n    LINE_MIN: ClassVar[int] = 1\n    OWNER_PATTERN: ClassVar[str] = r\"^(F[1-9][0-9]*|T[0-9]{2})$\"\n    source_id: str  # the ID the source gives the item (\"FR3\", \"NFR1\", \"auth/User login\", \"brief\"), one line, non-empty\n    kind: Optional[str] = None  # code of a specification kind (\"br\", \"req\"...), lower-cased; None when it fits no page kind\n    owner: Optional[str] = None  # F<n> or T<nn>, upper-cased, matching OWNER_PATTERN; set by the planner\n    title: str  # one line (no \\r or \\n), non-empty\n    text: str  # the source statement, non-empty, may span lines\n    file: str  # path relative to the project root, \"/\" separators; refused when absolute, holding \"\\\\\" or a \"..\" segment\n    line: int  # >= LINE_MIN, bool refused\n    reason: Optional[str] = None  # why it is not imported, one line; None for an imported item\n    @model_validator(mode=\"after\") validate_reason_given: kind None and reason None -> SEImportItemNoReason\n  hscaffold.model.module.adoption.importer.item.exception (file import_item_exceptions.py): SEInvalidImportItemException(SEInvalidModelException); then, each a subclass of it: SEImportItemInvalidFile, SEImportItemInvalidKind, SEImportItemInvalidLine, SEImportItemInvalidOwner, SEImportItemInvalidReason, SEImportItemInvalidSourceId, SEImportItemInvalidText, SEImportItemInvalidTitle, SEImportItemNoReason\n\nhscaffold.model.module.adoption.importer.change.change\n  class ImportedChange(BaseModel)  # one OpenSpec change read as a delta (E-F4-05)\n    name: str  # the change folder's name, one line, non-empty\n    file: str  # the change folder relative to the project root, \"/\" separators\n    added: List[str] = []  # source IDs \"<capability>/<requirement>\" of the ADDED requirements; None -> []\n    modified: List[str] = []\n    removed: List[str] = []\n    @model_validator(mode=\"after\") validate_has_item: added, modified and removed all empty -> SEImportedChangeNoItem\n  hscaffold.model.module.adoption.importer.change.exception (file imported_change_exceptions.py): SEInvalidImportedChangeException(SEInvalidModelException); SEImportedChangeInvalidAdded, SEImportedChangeInvalidFile, SEImportedChangeInvalidModified, SEImportedChangeInvalidName, SEImportedChangeInvalidRemoved, SEImportedChangeNoItem\n\nhscaffold.model.module.adoption.importer.reading.reading\n  class ImportReading(BaseModel)  # what a source reader found, nothing decided\n    source: ImportSource\n    items: List[ImportItem] = []\n    changes: List[ImportedChange] = []\n  hscaffold.model.module.adoption.importer.reading.exception (file import_reading_exceptions.py): SEInvalidImportReadingException(SEInvalidModelException); SEImportReadingInvalidChanges, SEImportReadingInvalidItems, SEImportReadingInvalidSource\n\nhscaffold.model.module.adoption.importer.map.map\n  class ImportMap(BaseModel)  # the content of .hscaffold/imports/<source>.json\n    source: ImportSource\n    aliases: Dict[str, str] = {}  # source ID -> page ID, e.g. \"FR3\" -> \"BR-F1-04\"\n    pages: Dict[str, str] = {}  # page ID -> page path relative to the project root, \"/\" separators\n    changes: List[ImportedChange] = []\n    @model_validator(mode=\"after\") validate_aliases_known: an alias whose page ID is not a key of pages -> SEImportMapUnknownPage\n    def page_of(self, source_id: str) -> Optional[str]  # the page ID that took the source ID, None when not imported\n  hscaffold.model.module.adoption.importer.map.exception (file import_map_exceptions.py): SEInvalidImportMapException(SEInvalidModelException); SEImportMapInvalidAliases, SEImportMapInvalidChanges, SEImportMapInvalidPages, SEImportMapInvalidSource, SEImportMapUnknownPage\n\nhscaffold.model.module.adoption.importer.plan.plan\n  class ImportPlan(BaseModel)\n    source: ImportSource\n    create: List[ImportItem] = []  # new source IDs, kind and owner set\n    replace: List[ImportItem] = []  # source IDs already imported whose page differs\n    unchanged: List[ImportItem] = []\n    not_imported: List[ImportItem] = []  # each with its reason\n    changes: List[ImportedChange] = []\n    @property def writes(self) -> bool  # True when create or replace is not empty\n  hscaffold.model.module.adoption.importer.plan.exception (file import_plan_exceptions.py): SEInvalidImportPlanException(SEInvalidModelException); SEImportPlanInvalidChanges, SEImportPlanInvalidCreate, SEImportPlanInvalidNotImported, SEImportPlanInvalidReplace, SEImportPlanInvalidSource, SEImportPlanInvalidUnchanged\n\nChanged models:\n  hscaffold.model.module.adoption.step.enums.AdoptStage gains IMPORTER = \"importer\", the last member, after INSTALL (docstring: \"Import a BMAD or OpenSpec project into the specifications, only with --from.\"). No other member changes.\n  hscaffold.model.module.adoption.state.state.AdoptState gains import_from: Optional[ImportSource] = Field(default=None, description=...), alias \"import-from\", validator validate_import_from: None stays None; an ImportSource or one of its values is accepted; anything else -> SEAdoptStateInvalidImportFrom. That exception is new, a subclass of the existing state base exception in adopt_state_exceptions.py, re-exported by hscaffold.model.module.adoption.state.exception.",
    "wave": 2
  },
  {
    "id": "K07",
    "title": "The importer's error family",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/module/adoption/importer/__init__.py",
      "src/hscaffold/module/adoption/importer/exception/__init__.py",
      "src/hscaffold/module/adoption/importer/exception/importer_errors.py"
    ],
    "brief": "Create the package `hscaffold.module.adoption.importer`, with an empty `__init__.py`, and its error family exactly as the interface below says, so that `tests/module/adoption/importer/exception/test_importer_errors.py` of K02 passes. Only the exception part of the interface is yours: the readers belong to K08.\n\nSpecifications: UC-F2-08 error flows E1 (exit 2) and E4 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md). BR-F2-01 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md).\n\nHow: follow `src/hscaffold/module/adoption/exception/adoption_errors.py` and `src/hscaffold/module/spec/exception/` (an `EXIT_CODE` ClassVar per class, its docstring, the re-export in a sorted `__all__`). The family base `SEImporterError` subclasses `SEAdoptionError` and comes first, the others sorted by name.\n\nInterface (the tests and the code meet on it): hscaffold.module.adoption.importer.exception (re-exports through a sorted __all__), file importer_errors.py, base first then sorted by name, each with a docstring listing EXIT_CODE under Attributes:\n  class SEImporterError(SEAdoptionError)  # SEAdoptionError from hscaffold.module.adoption.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SEImporterLayoutUnknown(SEImporterError)  # EXIT_CODE = ExitCode.USAGE; the source folder is missing or its layout is unknown (UC-F2-08 E1)\n  class SEImporterMapUnreadable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE\n  class SEImporterPageUnwritable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE; names the page that cannot be written (E4)\n  class SEImporterSourceUnreadable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE\n  class SEImporterSpecsMissing(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE; harness.yaml or the specifications folder is missing\n  Each is created as Exc(cause: str, action: str) (SEError's constructor). ExitCode is in hscaffold.core.exception.enums.\n\nhscaffold.module.adoption.importer.source.source\n  class ImportSourceReader(ABC)\n    SOURCE: ClassVar[ImportSource]  # hscaffold.model.module.adoption.importer.enums.ImportSource\n    FOLDER: ClassVar[str]  # the layout's folder, relative to the project root\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def folder(self, root: Path) -> Path  # root / FOLDER\n    def detect(self, root: Path) -> bool  # True when the layout's marker is there\n    @abstractmethod def read(self, root: Path) -> ImportReading\n      # Raises SEImporterLayoutUnknown when the folder is missing or detect is False; the message names the folder and the known layouts \"bmad\" and \"openspec\".\n      # Raises SEImporterSourceUnreadable when a file cannot be read as UTF-8.\n      # Only reads: never writes, renames or touches a file.\n      # Every ImportItem.file is relative to root with \"/\"; line is the 1-based line of the item's bullet or heading (1 for a whole file).\n\nhscaffold.module.adoption.importer.source.bmad.bmad\n  class BmadReader(ImportSourceReader): SOURCE = ImportSource.BMAD; FOLDER = \"docs\"; marker: docs/prd.md is a file\n    read(root) returns ImportReading(source=BMAD, changes=[]) with, in this order:\n    - each line of docs/prd.md of the form \"FR<n>: <text>\" or \"- FR<n>: <text>\" -> ImportItem(source_id=\"FR<n>\", kind=\"br\", title=<text>, text=<text>)\n    - each line \"NFR<n>: <text>\" or \"- NFR<n>: <text>\" -> source_id \"NFR<n>\", kind \"req\" (FR and NFR lines in PRD line order)\n    - each \"## Epic <n>...\" heading of docs/prd.md -> source_id \"epic-<n>\", kind None, reason \"A roadmap row is not a page of the specifications.\"\n    - docs/project-brief.md or docs/brief.md, when present -> source_id \"brief\", kind None, reason \"No page kind takes a project brief: an agent is needed to split it.\"\n    - docs/architecture.md, when present -> source_id \"architecture\", kind None, reason \"An agent is needed to split the architecture into technical pages and decisions.\"\n    - each docs/stories/<epic>.<story>.<slug>.md, sorted -> source_id \"story-<epic>.<story>\", kind None, reason \"A roadmap row is not a page of the specifications.\"\n    For an item with no kind, title is the file name or the heading, and text is the title.\n\nhscaffold.module.adoption.importer.source.openspec.openspec\n  class OpenSpecReader(ImportSourceReader): SOURCE = ImportSource.OPENSPEC; FOLDER = \"openspec\"; marker: openspec/specs/ or openspec/changes/ is a folder\n    read(root) returns ImportReading(source=OPENSPEC) with:\n    - items: each \"### Requirement: <name>\" of openspec/specs/<capability>/spec.md, capabilities sorted -> ImportItem(source_id=\"<capability>/<name>\", kind=\"br\", title=<name>, text=the non-empty lines after the heading up to the next line starting with \"#\", joined with \"\\n\"); a requirement with no text -> kind None, reason \"The requirement states no text.\", text=<name>\n    - changes: each folder openspec/changes/<name>/ except \"archive\", sorted -> ImportedChange(name=<name>, file=\"openspec/changes/<name>\", added/modified/removed = \"<capability>/<requirement name>\" of each \"### Requirement: \" heading under \"## ADDED Requirements\", \"## MODIFIED Requirements\" and \"## REMOVED Requirements\" of its specs/<capability>/spec.md)\n    - a change with none of the three -> no ImportedChange, but an item source_id=\"change/<name>\", kind None, title=<name>, text=<name>, file=\"openspec/changes/<name>\", line=1, reason \"The change states no added, modified or removed requirement.\"\n\nModels used (from hscaffold.model.module.adoption.importer): ImportSource (enums), ImportItem (item.item: source_id, kind, owner, title, text, file, line, reason), ImportedChange (change.change: name, file, added, modified, removed), ImportReading (reading.reading: source, items, changes).",
    "done_when": "`uv run pytest tests/module/adoption/importer/exception -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/adoption/importer` and `uv run mypy src/hscaffold/module/adoption/importer` pass.",
    "interface": "hscaffold.module.adoption.importer.exception (re-exports through a sorted __all__), file importer_errors.py, base first then sorted by name, each with a docstring listing EXIT_CODE under Attributes:\n  class SEImporterError(SEAdoptionError)  # SEAdoptionError from hscaffold.module.adoption.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SEImporterLayoutUnknown(SEImporterError)  # EXIT_CODE = ExitCode.USAGE; the source folder is missing or its layout is unknown (UC-F2-08 E1)\n  class SEImporterMapUnreadable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE\n  class SEImporterPageUnwritable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE; names the page that cannot be written (E4)\n  class SEImporterSourceUnreadable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE\n  class SEImporterSpecsMissing(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE; harness.yaml or the specifications folder is missing\n  Each is created as Exc(cause: str, action: str) (SEError's constructor). ExitCode is in hscaffold.core.exception.enums.\n\nhscaffold.module.adoption.importer.source.source\n  class ImportSourceReader(ABC)\n    SOURCE: ClassVar[ImportSource]  # hscaffold.model.module.adoption.importer.enums.ImportSource\n    FOLDER: ClassVar[str]  # the layout's folder, relative to the project root\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def folder(self, root: Path) -> Path  # root / FOLDER\n    def detect(self, root: Path) -> bool  # True when the layout's marker is there\n    @abstractmethod def read(self, root: Path) -> ImportReading\n      # Raises SEImporterLayoutUnknown when the folder is missing or detect is False; the message names the folder and the known layouts \"bmad\" and \"openspec\".\n      # Raises SEImporterSourceUnreadable when a file cannot be read as UTF-8.\n      # Only reads: never writes, renames or touches a file.\n      # Every ImportItem.file is relative to root with \"/\"; line is the 1-based line of the item's bullet or heading (1 for a whole file).\n\nhscaffold.module.adoption.importer.source.bmad.bmad\n  class BmadReader(ImportSourceReader): SOURCE = ImportSource.BMAD; FOLDER = \"docs\"; marker: docs/prd.md is a file\n    read(root) returns ImportReading(source=BMAD, changes=[]) with, in this order:\n    - each line of docs/prd.md of the form \"FR<n>: <text>\" or \"- FR<n>: <text>\" -> ImportItem(source_id=\"FR<n>\", kind=\"br\", title=<text>, text=<text>)\n    - each line \"NFR<n>: <text>\" or \"- NFR<n>: <text>\" -> source_id \"NFR<n>\", kind \"req\" (FR and NFR lines in PRD line order)\n    - each \"## Epic <n>...\" heading of docs/prd.md -> source_id \"epic-<n>\", kind None, reason \"A roadmap row is not a page of the specifications.\"\n    - docs/project-brief.md or docs/brief.md, when present -> source_id \"brief\", kind None, reason \"No page kind takes a project brief: an agent is needed to split it.\"\n    - docs/architecture.md, when present -> source_id \"architecture\", kind None, reason \"An agent is needed to split the architecture into technical pages and decisions.\"\n    - each docs/stories/<epic>.<story>.<slug>.md, sorted -> source_id \"story-<epic>.<story>\", kind None, reason \"A roadmap row is not a page of the specifications.\"\n    For an item with no kind, title is the file name or the heading, and text is the title.\n\nhscaffold.module.adoption.importer.source.openspec.openspec\n  class OpenSpecReader(ImportSourceReader): SOURCE = ImportSource.OPENSPEC; FOLDER = \"openspec\"; marker: openspec/specs/ or openspec/changes/ is a folder\n    read(root) returns ImportReading(source=OPENSPEC) with:\n    - items: each \"### Requirement: <name>\" of openspec/specs/<capability>/spec.md, capabilities sorted -> ImportItem(source_id=\"<capability>/<name>\", kind=\"br\", title=<name>, text=the non-empty lines after the heading up to the next line starting with \"#\", joined with \"\\n\"); a requirement with no text -> kind None, reason \"The requirement states no text.\", text=<name>\n    - changes: each folder openspec/changes/<name>/ except \"archive\", sorted -> ImportedChange(name=<name>, file=\"openspec/changes/<name>\", added/modified/removed = \"<capability>/<requirement name>\" of each \"### Requirement: \" heading under \"## ADDED Requirements\", \"## MODIFIED Requirements\" and \"## REMOVED Requirements\" of its specs/<capability>/spec.md)\n    - a change with none of the three -> no ImportedChange, but an item source_id=\"change/<name>\", kind None, title=<name>, text=<name>, file=\"openspec/changes/<name>\", line=1, reason \"The change states no added, modified or removed requirement.\"\n\nModels used (from hscaffold.model.module.adoption.importer): ImportSource (enums), ImportItem (item.item: source_id, kind, owner, title, text, file, line, reason), ImportedChange (change.change: name, file, added, modified, removed), ImportReading (reading.reading: source, items, changes).",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "The BMAD and OpenSpec source readers",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K06",
      "K07"
    ],
    "files": [
      "src/hscaffold/module/adoption/importer/source/__init__.py",
      "src/hscaffold/module/adoption/importer/source/source.py",
      "src/hscaffold/module/adoption/importer/source/bmad/__init__.py",
      "src/hscaffold/module/adoption/importer/source/bmad/bmad.py",
      "src/hscaffold/module/adoption/importer/source/openspec/__init__.py",
      "src/hscaffold/module/adoption/importer/source/openspec/openspec.py"
    ],
    "brief": "Write the base `ImportSourceReader` and the readers `BmadReader` and `OpenSpecReader` exactly as the interface below says, so that the tests of K02 in `tests/module/adoption/importer/source/` pass. The error classes come from K07: import them from `hscaffold.module.adoption.importer.exception`, never redefine them.\n\nSpecifications: UC-F2-08 steps 2 and 3, A2 (an item that fits no page kind is listed with its file and line), E1 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md). BR-F4-04: without an agent, only what the structure states is imported (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md). BR-F2-01: the source is only read (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md). E-F4-05: an OpenSpec change read as a delta (docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md).\n\nHow:\n- `module` layer: import only `engine`, `extension`, `core` and `model`, and `hscaffold.module` code of other features where needed.\n- Open files with `encoding=\"utf-8\"`. Log lazily: DEBUG for decisions, INFO for what was read (counts and paths, never a file's content), ERROR just before each raise.\n- Each class stores its own logger and never passes it to `super().__init__`.\n- The file names and line patterns are `ClassVar` constants, not module constants.\n- Every path is written with `/`.\n- Keep each method short. A class that logs takes the logger last.\n\nInterface (the tests and the code meet on it): hscaffold.module.adoption.importer.exception (re-exports through a sorted __all__), file importer_errors.py, base first then sorted by name, each with a docstring listing EXIT_CODE under Attributes:\n  class SEImporterError(SEAdoptionError)  # SEAdoptionError from hscaffold.module.adoption.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SEImporterLayoutUnknown(SEImporterError)  # EXIT_CODE = ExitCode.USAGE; the source folder is missing or its layout is unknown (UC-F2-08 E1)\n  class SEImporterMapUnreadable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE\n  class SEImporterPageUnwritable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE; names the page that cannot be written (E4)\n  class SEImporterSourceUnreadable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE\n  class SEImporterSpecsMissing(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE; harness.yaml or the specifications folder is missing\n  Each is created as Exc(cause: str, action: str) (SEError's constructor). ExitCode is in hscaffold.core.exception.enums.\n\nhscaffold.module.adoption.importer.source.source\n  class ImportSourceReader(ABC)\n    SOURCE: ClassVar[ImportSource]  # hscaffold.model.module.adoption.importer.enums.ImportSource\n    FOLDER: ClassVar[str]  # the layout's folder, relative to the project root\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def folder(self, root: Path) -> Path  # root / FOLDER\n    def detect(self, root: Path) -> bool  # True when the layout's marker is there\n    @abstractmethod def read(self, root: Path) -> ImportReading\n      # Raises SEImporterLayoutUnknown when the folder is missing or detect is False; the message names the folder and the known layouts \"bmad\" and \"openspec\".\n      # Raises SEImporterSourceUnreadable when a file cannot be read as UTF-8.\n      # Only reads: never writes, renames or touches a file.\n      # Every ImportItem.file is relative to root with \"/\"; line is the 1-based line of the item's bullet or heading (1 for a whole file).\n\nhscaffold.module.adoption.importer.source.bmad.bmad\n  class BmadReader(ImportSourceReader): SOURCE = ImportSource.BMAD; FOLDER = \"docs\"; marker: docs/prd.md is a file\n    read(root) returns ImportReading(source=BMAD, changes=[]) with, in this order:\n    - each line of docs/prd.md of the form \"FR<n>: <text>\" or \"- FR<n>: <text>\" -> ImportItem(source_id=\"FR<n>\", kind=\"br\", title=<text>, text=<text>)\n    - each line \"NFR<n>: <text>\" or \"- NFR<n>: <text>\" -> source_id \"NFR<n>\", kind \"req\" (FR and NFR lines in PRD line order)\n    - each \"## Epic <n>...\" heading of docs/prd.md -> source_id \"epic-<n>\", kind None, reason \"A roadmap row is not a page of the specifications.\"\n    - docs/project-brief.md or docs/brief.md, when present -> source_id \"brief\", kind None, reason \"No page kind takes a project brief: an agent is needed to split it.\"\n    - docs/architecture.md, when present -> source_id \"architecture\", kind None, reason \"An agent is needed to split the architecture into technical pages and decisions.\"\n    - each docs/stories/<epic>.<story>.<slug>.md, sorted -> source_id \"story-<epic>.<story>\", kind None, reason \"A roadmap row is not a page of the specifications.\"\n    For an item with no kind, title is the file name or the heading, and text is the title.\n\nhscaffold.module.adoption.importer.source.openspec.openspec\n  class OpenSpecReader(ImportSourceReader): SOURCE = ImportSource.OPENSPEC; FOLDER = \"openspec\"; marker: openspec/specs/ or openspec/changes/ is a folder\n    read(root) returns ImportReading(source=OPENSPEC) with:\n    - items: each \"### Requirement: <name>\" of openspec/specs/<capability>/spec.md, capabilities sorted -> ImportItem(source_id=\"<capability>/<name>\", kind=\"br\", title=<name>, text=the non-empty lines after the heading up to the next line starting with \"#\", joined with \"\\n\"); a requirement with no text -> kind None, reason \"The requirement states no text.\", text=<name>\n    - changes: each folder openspec/changes/<name>/ except \"archive\", sorted -> ImportedChange(name=<name>, file=\"openspec/changes/<name>\", added/modified/removed = \"<capability>/<requirement name>\" of each \"### Requirement: \" heading under \"## ADDED Requirements\", \"## MODIFIED Requirements\" and \"## REMOVED Requirements\" of its specs/<capability>/spec.md)\n    - a change with none of the three -> no ImportedChange, but an item source_id=\"change/<name>\", kind None, title=<name>, text=<name>, file=\"openspec/changes/<name>\", line=1, reason \"The change states no added, modified or removed requirement.\"\n\nModels used (from hscaffold.model.module.adoption.importer): ImportSource (enums), ImportItem (item.item: source_id, kind, owner, title, text, file, line, reason), ImportedChange (change.change: name, file, added, modified, removed), ImportReading (reading.reading: source, items, changes).",
    "done_when": "`uv run pytest tests/module/adoption/importer/source -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/adoption/importer/source` and `uv run mypy src/hscaffold/module/adoption/importer/source` pass.",
    "interface": "hscaffold.module.adoption.importer.exception (re-exports through a sorted __all__), file importer_errors.py, base first then sorted by name, each with a docstring listing EXIT_CODE under Attributes:\n  class SEImporterError(SEAdoptionError)  # SEAdoptionError from hscaffold.module.adoption.exception; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SEImporterLayoutUnknown(SEImporterError)  # EXIT_CODE = ExitCode.USAGE; the source folder is missing or its layout is unknown (UC-F2-08 E1)\n  class SEImporterMapUnreadable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE\n  class SEImporterPageUnwritable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE; names the page that cannot be written (E4)\n  class SEImporterSourceUnreadable(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE\n  class SEImporterSpecsMissing(SEImporterError)  # EXIT_CODE = ExitCode.FAILURE; harness.yaml or the specifications folder is missing\n  Each is created as Exc(cause: str, action: str) (SEError's constructor). ExitCode is in hscaffold.core.exception.enums.\n\nhscaffold.module.adoption.importer.source.source\n  class ImportSourceReader(ABC)\n    SOURCE: ClassVar[ImportSource]  # hscaffold.model.module.adoption.importer.enums.ImportSource\n    FOLDER: ClassVar[str]  # the layout's folder, relative to the project root\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def folder(self, root: Path) -> Path  # root / FOLDER\n    def detect(self, root: Path) -> bool  # True when the layout's marker is there\n    @abstractmethod def read(self, root: Path) -> ImportReading\n      # Raises SEImporterLayoutUnknown when the folder is missing or detect is False; the message names the folder and the known layouts \"bmad\" and \"openspec\".\n      # Raises SEImporterSourceUnreadable when a file cannot be read as UTF-8.\n      # Only reads: never writes, renames or touches a file.\n      # Every ImportItem.file is relative to root with \"/\"; line is the 1-based line of the item's bullet or heading (1 for a whole file).\n\nhscaffold.module.adoption.importer.source.bmad.bmad\n  class BmadReader(ImportSourceReader): SOURCE = ImportSource.BMAD; FOLDER = \"docs\"; marker: docs/prd.md is a file\n    read(root) returns ImportReading(source=BMAD, changes=[]) with, in this order:\n    - each line of docs/prd.md of the form \"FR<n>: <text>\" or \"- FR<n>: <text>\" -> ImportItem(source_id=\"FR<n>\", kind=\"br\", title=<text>, text=<text>)\n    - each line \"NFR<n>: <text>\" or \"- NFR<n>: <text>\" -> source_id \"NFR<n>\", kind \"req\" (FR and NFR lines in PRD line order)\n    - each \"## Epic <n>...\" heading of docs/prd.md -> source_id \"epic-<n>\", kind None, reason \"A roadmap row is not a page of the specifications.\"\n    - docs/project-brief.md or docs/brief.md, when present -> source_id \"brief\", kind None, reason \"No page kind takes a project brief: an agent is needed to split it.\"\n    - docs/architecture.md, when present -> source_id \"architecture\", kind None, reason \"An agent is needed to split the architecture into technical pages and decisions.\"\n    - each docs/stories/<epic>.<story>.<slug>.md, sorted -> source_id \"story-<epic>.<story>\", kind None, reason \"A roadmap row is not a page of the specifications.\"\n    For an item with no kind, title is the file name or the heading, and text is the title.\n\nhscaffold.module.adoption.importer.source.openspec.openspec\n  class OpenSpecReader(ImportSourceReader): SOURCE = ImportSource.OPENSPEC; FOLDER = \"openspec\"; marker: openspec/specs/ or openspec/changes/ is a folder\n    read(root) returns ImportReading(source=OPENSPEC) with:\n    - items: each \"### Requirement: <name>\" of openspec/specs/<capability>/spec.md, capabilities sorted -> ImportItem(source_id=\"<capability>/<name>\", kind=\"br\", title=<name>, text=the non-empty lines after the heading up to the next line starting with \"#\", joined with \"\\n\"); a requirement with no text -> kind None, reason \"The requirement states no text.\", text=<name>\n    - changes: each folder openspec/changes/<name>/ except \"archive\", sorted -> ImportedChange(name=<name>, file=\"openspec/changes/<name>\", added/modified/removed = \"<capability>/<requirement name>\" of each \"### Requirement: \" heading under \"## ADDED Requirements\", \"## MODIFIED Requirements\" and \"## REMOVED Requirements\" of its specs/<capability>/spec.md)\n    - a change with none of the three -> no ImportedChange, but an item source_id=\"change/<name>\", kind None, title=<name>, text=<name>, file=\"openspec/changes/<name>\", line=1, reason \"The change states no added, modified or removed requirement.\"\n\nModels used (from hscaffold.model.module.adoption.importer): ImportSource (enums), ImportItem (item.item: source_id, kind, owner, title, text, file, line, reason), ImportedChange (change.change: name, file, added, modified, removed), ImportReading (reading.reading: source, items, changes).",
    "wave": 3
  },
  {
    "id": "K09",
    "title": "The import map file, the imported page text and the planner",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K06",
      "K07"
    ],
    "files": [
      "src/hscaffold/module/adoption/importer/map/__init__.py",
      "src/hscaffold/module/adoption/importer/map/map.py",
      "src/hscaffold/module/adoption/importer/page/__init__.py",
      "src/hscaffold/module/adoption/importer/page/page.py",
      "src/hscaffold/module/adoption/importer/plan/__init__.py",
      "src/hscaffold/module/adoption/importer/plan/plan.py"
    ],
    "brief": "Write `ImportMapFile`, `ImportedPage` and `ImportPlanner` exactly as the interface below says, so that the tests of K03 in `tests/module/adoption/importer/map/`, `page/` and `plan/` pass. Use the models of K06 and the errors of K07 without redefining them.\n\nSpecifications: UC-F2-08 steps 3 to 5, A2, E2, E3 and the Proposed import map `.hscaffold/imports/<source>.json` (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md). BR-F4-01 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md). BR-F4-04, \"(Proposed)\" (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md). REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md).\n\nHow:\n- Reuse `SpecKindCatalog` (`hscaffold.module.spec.page.kind.kind`) and the kind fields `section`, `folder` and `owner` of `SpecKind`. Follow `SpecPageCreation.owner_folder` (`src/hscaffold/module/spec/page/creation.py`) for how owner folders are named. Write with `TextFile` (`hscaffold.core.file.text.text`).\n- Branch on `SpecOwnerKind` with `match`/`case`.\n- `encoding=\"utf-8\"`, lazy logs with no file content, ERROR before each raise, each class storing its own logger.\n\n**File-list correction: the list says `src/hscaffold/model/module/adoption/importer/plan/plan.py`, but your file is `src/hscaffold/module/adoption/importer/plan/plan.py` (the planner, `module` layer).** The model file `ImportPlan` belongs to K06: never change it. If the list given to you does not include the module path, report it in `blocked_by`.\n\nInterface (the tests and the code meet on it): hscaffold.module.adoption.importer.map.map\n  class ImportMapFile  # reads and writes .hscaffold/imports/<source>.json\n    FOLDER: ClassVar[str] = \".hscaffold/imports\"\n    SUFFIX: ClassVar[str] = \".json\"\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    def path(self, source: ImportSource) -> Path  # root / FOLDER / f\"{source.value}{SUFFIX}\"\n    def read(self, source: ImportSource) -> ImportMap  # ImportMap(source=source) when the file is absent; raises SEImporterMapUnreadable when the file is unreadable, not UTF-8 JSON, refused by the model, or of another source\n    def write(self, import_map: ImportMap) -> Path  # json.dumps(import_map.model_dump(mode=\"json\", by_alias=True), indent=2, sort_keys=True, ensure_ascii=False) + \"\\n\", written with TextFile().replace_text (hscaffold.core.file.text.text); returns the path; the same map written twice leaves the bytes unchanged\n\nhscaffold.module.adoption.importer.page.page\n  class ImportedPage  # the part of a page the import writes\n    PROPOSED: ClassVar[str] = \"(Proposed)\"\n    START: ClassVar[str] = \"<!-- hscaffold-import: {source_id} -->\"\n    END: ClassVar[str] = \"<!-- /hscaffold-import -->\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def body(self, item: ImportItem) -> str  # lines: START.format(source_id=item.source_id); item.text with \" (Proposed)\" after its last line; \"Source: `<file>`, line <line>, source ID `<source_id>`.\"; END\n    def filled(self, page_text: str, item: ImportItem) -> str  # body(item) as the first lines after the page's first \"## \" heading, one blank line around it, replacing a previous block of the same source ID; every heading kept; filled(filled(t, i), i) == filled(t, i)\n    def is_current(self, page_text: str, item: ImportItem) -> bool  # filled(page_text, item) == page_text\n\nhscaffold.module.adoption.importer.plan.plan\n  class ImportPlanner  # decides what the import does, writes nothing\n    def __init__(self, root: Path, folder: Optional[str] = None, catalog: Optional[SpecKindCatalog] = None, logger: Optional[Logger] = None) -> None  # folder: the specifications folder relative to root, SpecFlow.DEFAULT_FOLDER (\"docs/specs\") when None; catalog: SpecKindCatalog() of hscaffold.module.spec.page.kind.kind when None\n    def owner(self, kind: SpecKind) -> Optional[str]  # for a kind whose owner is SpecOwnerKind.FUNCTIONAL or TECHNICAL: \"F<n>\" or \"T<nn>\" of the only owner folder of <folder>/<kind.section>/ named f<n>-* or t<nn>-* that holds kind.folder; None when there is none or several, or when the kind takes no owner\n    def plan(self, reading: ImportReading, import_map: ImportMap) -> ImportPlan  # in reading order:\n      1. kind None -> not_imported, its reason kept\n      2. a source ID held by two items or more -> each of them not_imported, reason \"The source ID <id> is used twice.\"\n      3. a kind code the catalogue does not know (catalog.find raises SESpecKindUnknown) -> not_imported, reason \"No page kind <code> is known.\"\n      4. a kind that takes an owner and owner(kind) is None -> not_imported, reason \"No single owner folder of <section> takes a page of kind <code>.\"\n      5. import_map.page_of(source_id) not None: page file (root / import_map.pages[id]) missing -> not_imported, reason \"The page <page ID> that took it is missing.\"; ImportedPage().is_current(page text, item) -> unchanged; else -> replace\n      6. otherwise -> create, as item.model_copy(update={\"owner\": owner(kind)})\n      plan.changes = reading.changes; plan.source = reading.source; writes no file\n\nUsed: ImportSource (hscaffold.model.module.adoption.importer.enums), ImportItem (...importer.item.item), ImportedChange (...importer.change.change), ImportReading (...importer.reading.reading), ImportMap (...importer.map.map: source, aliases, pages, changes, page_of), ImportPlan (...importer.plan.plan: source, create, replace, unchanged, not_imported, changes, writes), SEImporterMapUnreadable (hscaffold.module.adoption.importer.exception), SpecKind (hscaffold.model.module.spec.kind.kind), SpecOwnerKind (hscaffold.model.module.spec.kind.enums).",
    "done_when": "`uv run pytest tests/module/adoption/importer/map tests/module/adoption/importer/page tests/module/adoption/importer/plan -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/adoption/importer` and `uv run mypy src/hscaffold/module/adoption/importer` pass.",
    "interface": "hscaffold.module.adoption.importer.map.map\n  class ImportMapFile  # reads and writes .hscaffold/imports/<source>.json\n    FOLDER: ClassVar[str] = \".hscaffold/imports\"\n    SUFFIX: ClassVar[str] = \".json\"\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    def path(self, source: ImportSource) -> Path  # root / FOLDER / f\"{source.value}{SUFFIX}\"\n    def read(self, source: ImportSource) -> ImportMap  # ImportMap(source=source) when the file is absent; raises SEImporterMapUnreadable when the file is unreadable, not UTF-8 JSON, refused by the model, or of another source\n    def write(self, import_map: ImportMap) -> Path  # json.dumps(import_map.model_dump(mode=\"json\", by_alias=True), indent=2, sort_keys=True, ensure_ascii=False) + \"\\n\", written with TextFile().replace_text (hscaffold.core.file.text.text); returns the path; the same map written twice leaves the bytes unchanged\n\nhscaffold.module.adoption.importer.page.page\n  class ImportedPage  # the part of a page the import writes\n    PROPOSED: ClassVar[str] = \"(Proposed)\"\n    START: ClassVar[str] = \"<!-- hscaffold-import: {source_id} -->\"\n    END: ClassVar[str] = \"<!-- /hscaffold-import -->\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def body(self, item: ImportItem) -> str  # lines: START.format(source_id=item.source_id); item.text with \" (Proposed)\" after its last line; \"Source: `<file>`, line <line>, source ID `<source_id>`.\"; END\n    def filled(self, page_text: str, item: ImportItem) -> str  # body(item) as the first lines after the page's first \"## \" heading, one blank line around it, replacing a previous block of the same source ID; every heading kept; filled(filled(t, i), i) == filled(t, i)\n    def is_current(self, page_text: str, item: ImportItem) -> bool  # filled(page_text, item) == page_text\n\nhscaffold.module.adoption.importer.plan.plan\n  class ImportPlanner  # decides what the import does, writes nothing\n    def __init__(self, root: Path, folder: Optional[str] = None, catalog: Optional[SpecKindCatalog] = None, logger: Optional[Logger] = None) -> None  # folder: the specifications folder relative to root, SpecFlow.DEFAULT_FOLDER (\"docs/specs\") when None; catalog: SpecKindCatalog() of hscaffold.module.spec.page.kind.kind when None\n    def owner(self, kind: SpecKind) -> Optional[str]  # for a kind whose owner is SpecOwnerKind.FUNCTIONAL or TECHNICAL: \"F<n>\" or \"T<nn>\" of the only owner folder of <folder>/<kind.section>/ named f<n>-* or t<nn>-* that holds kind.folder; None when there is none or several, or when the kind takes no owner\n    def plan(self, reading: ImportReading, import_map: ImportMap) -> ImportPlan  # in reading order:\n      1. kind None -> not_imported, its reason kept\n      2. a source ID held by two items or more -> each of them not_imported, reason \"The source ID <id> is used twice.\"\n      3. a kind code the catalogue does not know (catalog.find raises SESpecKindUnknown) -> not_imported, reason \"No page kind <code> is known.\"\n      4. a kind that takes an owner and owner(kind) is None -> not_imported, reason \"No single owner folder of <section> takes a page of kind <code>.\"\n      5. import_map.page_of(source_id) not None: page file (root / import_map.pages[id]) missing -> not_imported, reason \"The page <page ID> that took it is missing.\"; ImportedPage().is_current(page text, item) -> unchanged; else -> replace\n      6. otherwise -> create, as item.model_copy(update={\"owner\": owner(kind)})\n      plan.changes = reading.changes; plan.source = reading.source; writes no file\n\nUsed: ImportSource (hscaffold.model.module.adoption.importer.enums), ImportItem (...importer.item.item), ImportedChange (...importer.change.change), ImportReading (...importer.reading.reading), ImportMap (...importer.map.map: source, aliases, pages, changes, page_of), ImportPlan (...importer.plan.plan: source, create, replace, unchanged, not_imported, changes, writes), SEImporterMapUnreadable (hscaffold.module.adoption.importer.exception), SpecKind (hscaffold.model.module.spec.kind.kind), SpecOwnerKind (hscaffold.model.module.spec.kind.enums).",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "adopt --from: AdoptFlow.import_from and the command option",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K06"
    ],
    "files": [
      "src/hscaffold/module/adoption/flow/flow.py",
      "src/hscaffold/command/adoption/adopt.py"
    ],
    "brief": "Add the `--from` flag to `hscaffold adopt` and `import_from` to `AdoptFlow`, exactly as the interface below says, so that the tests K05 added to `tests/module/adoption/flow/test_flow.py` and `tests/command/adoption/test_adopt.py` pass. Every existing test of these files and of `tests/module/adoption/` must pass unchanged: without the flag, `adopt` behaves as before (acceptance criterion 5).\n\nSpecifications: D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). UC-F2-08 trigger: the import runs after adopt, or on its own in a project that has a specifications folder (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md). D46 (docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).\n\nHow:\n- The command class holds no logic, no branch and no comprehension: it passes the option to the flow (AGENT.md, the reversed command-line rule).\n- Typer is imported only in `command/`.\n- The flow holds every branch. The managed-and-import case is a private helper, sync before async under the Internal Helpers banner.\n- Update the class docstrings (`Attributes:` and the usage in `Notes:`).\n- Log the decision at DEBUG.\n\nInterface (the tests and the code meet on it): hscaffold.module.adoption.flow.flow.AdoptFlow\n  def __init__(self, folder: Optional[Path] = None, scan_only: bool = False, registry: Optional[Registry] = None, steps: Optional[AdoptStepRegistry] = None, console: Optional[TerminalConsole] = None, import_from: Optional[ImportSource] = None, logger: Optional[Logger] = None) -> None  # stores self.import_from; logger stays last\n  async def adopt(self) -> ExitCode\n    - import_from None: unchanged (a managed project writes MANAGED_LINE and returns SUCCESS; otherwise the steps in order, with the scan decisions of today)\n    - import_from set and the project managed (harness.yaml or the manifest present): when self.steps holds a step of AdoptStage.IMPORTER, only that step runs, built by AdoptStepFactory with AdoptState(root=folder, import_from=import_from), and its exit code is returned without MANAGED_LINE; when it holds none, MANAGED_LINE and SUCCESS as before\n    - import_from set and the project not managed: every step in order as today, the state built as AdoptState(root=folder, import_from=import_from)\n    - Ctrl+C handling unchanged\n\nhscaffold.command.adoption.adopt.AdoptCommand\n  IMPORT_FROM_HELP: ClassVar[str] = \"Import a BMAD or OpenSpec project into the specifications.\"\n  def adopt(self, ctx: typer.Context, scan_only: Annotated[bool, typer.Option(\"--scan-only\", help=AdoptCommand.SCAN_ONLY_HELP)] = False, import_from: Annotated[Optional[ImportSource], typer.Option(\"--from\", help=AdoptCommand.IMPORT_FROM_HELP)] = None) -> None\n    # no logic: self._leave(ctx, asyncio.run(AdoptFlow(scan_only=scan_only, import_from=import_from).adopt()))\n  --from takes \"bmad\" or \"openspec\" only; any other value is Typer's usage error, exit 2.\n\nUsed: ImportSource (hscaffold.model.module.adoption.importer.enums: BMAD = \"bmad\", OPENSPEC = \"openspec\"); AdoptStage.IMPORTER = \"importer\", the last member (hscaffold.model.module.adoption.step.enums); AdoptState.import_from: Optional[ImportSource] = None (hscaffold.model.module.adoption.state.state); AdoptStep (hscaffold.module.adoption.step.step); AdoptStepRegistry (hscaffold.module.adoption.step.registry.registry).",
    "done_when": "`uv run pytest tests/module/adoption tests/command/adoption -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/adoption/flow src/hscaffold/command/adoption` and `uv run mypy src/hscaffold/module/adoption/flow src/hscaffold/command/adoption` pass.",
    "interface": "hscaffold.module.adoption.flow.flow.AdoptFlow\n  def __init__(self, folder: Optional[Path] = None, scan_only: bool = False, registry: Optional[Registry] = None, steps: Optional[AdoptStepRegistry] = None, console: Optional[TerminalConsole] = None, import_from: Optional[ImportSource] = None, logger: Optional[Logger] = None) -> None  # stores self.import_from; logger stays last\n  async def adopt(self) -> ExitCode\n    - import_from None: unchanged (a managed project writes MANAGED_LINE and returns SUCCESS; otherwise the steps in order, with the scan decisions of today)\n    - import_from set and the project managed (harness.yaml or the manifest present): when self.steps holds a step of AdoptStage.IMPORTER, only that step runs, built by AdoptStepFactory with AdoptState(root=folder, import_from=import_from), and its exit code is returned without MANAGED_LINE; when it holds none, MANAGED_LINE and SUCCESS as before\n    - import_from set and the project not managed: every step in order as today, the state built as AdoptState(root=folder, import_from=import_from)\n    - Ctrl+C handling unchanged\n\nhscaffold.command.adoption.adopt.AdoptCommand\n  IMPORT_FROM_HELP: ClassVar[str] = \"Import a BMAD or OpenSpec project into the specifications.\"\n  def adopt(self, ctx: typer.Context, scan_only: Annotated[bool, typer.Option(\"--scan-only\", help=AdoptCommand.SCAN_ONLY_HELP)] = False, import_from: Annotated[Optional[ImportSource], typer.Option(\"--from\", help=AdoptCommand.IMPORT_FROM_HELP)] = None) -> None\n    # no logic: self._leave(ctx, asyncio.run(AdoptFlow(scan_only=scan_only, import_from=import_from).adopt()))\n  --from takes \"bmad\" or \"openspec\" only; any other value is Typer's usage error, exit 2.\n\nUsed: ImportSource (hscaffold.model.module.adoption.importer.enums: BMAD = \"bmad\", OPENSPEC = \"openspec\"); AdoptStage.IMPORTER = \"importer\", the last member (hscaffold.model.module.adoption.step.enums); AdoptState.import_from: Optional[ImportSource] = None (hscaffold.model.module.adoption.state.state); AdoptStep (hscaffold.module.adoption.step.step); AdoptStepRegistry (hscaffold.module.adoption.step.registry.registry).",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "The import orchestration, its view and the IMPORTER step of adopt",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K06",
      "K08",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/adoption/importer/importer.py",
      "src/hscaffold/module/adoption/importer/view/__init__.py",
      "src/hscaffold/module/adoption/importer/view/view.py",
      "src/hscaffold/module/adoption/importer/step/__init__.py",
      "src/hscaffold/module/adoption/importer/step/step.py"
    ],
    "brief": "Write `SourceImport`, `ImportView` and `ImporterStep` exactly as the interface below says, so that the acceptance tests of K04 pass: `tests/module/adoption/importer/importer/`, `view/` and `step/`. The registry of steps of T7.01 finds the step by its module path `hscaffold.module.adoption.importer.step.step`, so the registry, the flow and the other steps do not change.\n\nSpecifications: UC-F2-08 main flow, A2, A4, A5, E1, E3 and E4 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md). BR-F2-01, a backup first and then a confirmation per file (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md). BR-F4-01 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md). BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md). E-F4-05 (docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md). REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md). D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nHow:\n- Reuse the prerequisites without changing them: `SpecPageCreation.create_all` (T3.06) for the next free IDs, `SpecCheck.check` (T3.07) for the questions, `WriteApproval` and `BackupFolder` (T3.30) for confirmation and backups.\n- Follow `src/hscaffold/module/adoption/merge/step/step.py` for the step's shape and `src/hscaffold/module/adoption/review/view/view.py` for the console lines.\n- `SourceImport` is no Runnable. It is created in `perform`, and its public method holds the branches.\n- Never log a page's content, only IDs, paths and counts.\n- ERROR before each raise, INFO for what was written.\n- Async methods come after sync ones.\n- Never pass a logger when creating a class.\n\nInterface (the tests and the code meet on it): hscaffold.module.adoption.importer.importer\n  class SourceImport  # the import of one BMAD or OpenSpec project into the specifications\n    COMMAND: ClassVar[str] = \"adopt --from\"\n    QUESTION: ClassVar[str] = \"write the imported pages?\"\n    REPLACE_QUESTION: ClassVar[str] = \"replace {path}? A backup is saved first.\"\n    STAMP_FORMAT: ClassVar[str] = \"%Y%m%dT%H%M%SZ\"\n    def __init__(self, roots: ScopeRoots, source: ImportSource, folder: Optional[str] = None, assume_yes: bool = False, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None  # folder: specifications folder relative to roots.project, \"docs/specs\" when None; console: TerminalConsole() when None\n    def reader(self) -> ImportSourceReader  # match source: ImportSource.BMAD -> BmadReader(); ImportSource.OPENSPEC -> OpenSpecReader()\n    def import_source(self) -> ExitCode, in this order:\n      1. reading = reader().read(roots.project)  # SEImporterLayoutUnknown (EXIT_CODE USAGE) before anything is written\n      2. raises SEImporterSpecsMissing when roots.project/\"harness.yaml\" or the specifications folder is missing\n      3. import_map = ImportMapFile(root).read(source); plan = ImportPlanner(root, folder).plan(reading, import_map)\n      4. ImportView(console).preview(plan, import_map)\n      5. not plan.writes and plan.changes == import_map.changes -> ImportView(console).report([], [], plan); return ExitCode.SUCCESS; nothing written\n      6. answer = WriteApproval(console, assume_yes).confirm(QUESTION); code = settle(answer, COMMAND); code not None -> return code, nothing written (declined 0, no terminal and no yes 1)\n      7. created = SpecPageCreation(roots, folder, console=console).create_all([SpecPageRequest(kind=i.kind, owner=i.owner, title=i.title) for i in plan.create]); the map with the new aliases (source ID -> page ID) and pages (page ID -> path) is written at once; then each new page is rewritten with ImportedPage().filled(text, item) through TextFile\n      8. for each item of plan.replace: WriteApproval.confirm(REPLACE_QUESTION.format(path=<page path>)); yes -> BackupFolder(root).save([<page path>], <UTC stamp of STAMP_FORMAT>) first, then the filled page written; no -> page left as it is\n      9. the map written again with changes=plan.changes\n      10. SpecCheck(roots, folder=folder, console=console).check() runs; its exit code is logged and never returned; its findings are clarification questions (BR-F4-08)\n      11. ImportView(console).report(created, replaced, plan); return ExitCode.SUCCESS\n      A page that cannot be written -> SEImporterPageUnwritable naming the file; pages created before stay in the map. The files of the source are only read.\n\nhscaffold.module.adoption.importer.view.view\n  class ImportView\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def preview(self, plan: ImportPlan, import_map: ImportMap) -> None  # lists the pages to create (kind, title, source ID), the pages to replace (page ID and path from import_map), the items not imported (file, line, reason), and each change with its added, modified and removed counts\n    def report(self, created: Sequence[Tuple[str, str]], replaced: Sequence[str], plan: ImportPlan) -> None  # created: (page ID, path) pairs; replaced: page paths; also lists what was not imported and why, and each change with the note that it needs its roadmap ticket before spec change uses it\n    Writes only through console.line(LineKind, str) and console.write(str).\n\nhscaffold.module.adoption.importer.step.step\n  class ImporterStep(AdoptStep)  # AdoptStep of hscaffold.module.adoption.step.step\n    STAGE: ClassVar[AdoptStage] = AdoptStage.IMPORTER\n    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    async def perform(self) -> None  # state.import_from None -> nothing written, exit_code stays ExitCode.SUCCESS; else self.exit_code = SourceImport(ScopeRoots(project=state.root, home=Path.home()), state.import_from, console=self.console).import_source()\n\nUsed: ImportSource, ImportItem, ImportedChange, ImportReading, ImportMap, ImportPlan (hscaffold.model.module.adoption.importer...); ImportSourceReader, BmadReader, OpenSpecReader (hscaffold.module.adoption.importer.source...); ImportMapFile (...importer.map.map), ImportedPage (...importer.page.page), ImportPlanner (...importer.plan.plan); SEImporterLayoutUnknown, SEImporterPageUnwritable, SEImporterSpecsMissing (hscaffold.module.adoption.importer.exception); AdoptStage.IMPORTER and AdoptState.import_from (hscaffold.model.module.adoption.step.enums, ...state.state); ScopeRoots (hscaffold.model.module.lifecycle.root.roots); SpecPageCreation (hscaffold.module.spec.page.creation); SpecPageRequest (hscaffold.model.module.spec.page.request); SpecCheck (hscaffold.module.spec.check.check); WriteApproval (hscaffold.module.lifecycle.approval.approval); BackupFolder (hscaffold.module.lifecycle.backup.backup, FOLDER \".hscaffold/backups\").",
    "done_when": "`uv run pytest tests/module/adoption -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/adoption` and `uv run mypy src/hscaffold/module/adoption` pass.",
    "interface": "hscaffold.module.adoption.importer.importer\n  class SourceImport  # the import of one BMAD or OpenSpec project into the specifications\n    COMMAND: ClassVar[str] = \"adopt --from\"\n    QUESTION: ClassVar[str] = \"write the imported pages?\"\n    REPLACE_QUESTION: ClassVar[str] = \"replace {path}? A backup is saved first.\"\n    STAMP_FORMAT: ClassVar[str] = \"%Y%m%dT%H%M%SZ\"\n    def __init__(self, roots: ScopeRoots, source: ImportSource, folder: Optional[str] = None, assume_yes: bool = False, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None  # folder: specifications folder relative to roots.project, \"docs/specs\" when None; console: TerminalConsole() when None\n    def reader(self) -> ImportSourceReader  # match source: ImportSource.BMAD -> BmadReader(); ImportSource.OPENSPEC -> OpenSpecReader()\n    def import_source(self) -> ExitCode, in this order:\n      1. reading = reader().read(roots.project)  # SEImporterLayoutUnknown (EXIT_CODE USAGE) before anything is written\n      2. raises SEImporterSpecsMissing when roots.project/\"harness.yaml\" or the specifications folder is missing\n      3. import_map = ImportMapFile(root).read(source); plan = ImportPlanner(root, folder).plan(reading, import_map)\n      4. ImportView(console).preview(plan, import_map)\n      5. not plan.writes and plan.changes == import_map.changes -> ImportView(console).report([], [], plan); return ExitCode.SUCCESS; nothing written\n      6. answer = WriteApproval(console, assume_yes).confirm(QUESTION); code = settle(answer, COMMAND); code not None -> return code, nothing written (declined 0, no terminal and no yes 1)\n      7. created = SpecPageCreation(roots, folder, console=console).create_all([SpecPageRequest(kind=i.kind, owner=i.owner, title=i.title) for i in plan.create]); the map with the new aliases (source ID -> page ID) and pages (page ID -> path) is written at once; then each new page is rewritten with ImportedPage().filled(text, item) through TextFile\n      8. for each item of plan.replace: WriteApproval.confirm(REPLACE_QUESTION.format(path=<page path>)); yes -> BackupFolder(root).save([<page path>], <UTC stamp of STAMP_FORMAT>) first, then the filled page written; no -> page left as it is\n      9. the map written again with changes=plan.changes\n      10. SpecCheck(roots, folder=folder, console=console).check() runs; its exit code is logged and never returned; its findings are clarification questions (BR-F4-08)\n      11. ImportView(console).report(created, replaced, plan); return ExitCode.SUCCESS\n      A page that cannot be written -> SEImporterPageUnwritable naming the file; pages created before stay in the map. The files of the source are only read.\n\nhscaffold.module.adoption.importer.view.view\n  class ImportView\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def preview(self, plan: ImportPlan, import_map: ImportMap) -> None  # lists the pages to create (kind, title, source ID), the pages to replace (page ID and path from import_map), the items not imported (file, line, reason), and each change with its added, modified and removed counts\n    def report(self, created: Sequence[Tuple[str, str]], replaced: Sequence[str], plan: ImportPlan) -> None  # created: (page ID, path) pairs; replaced: page paths; also lists what was not imported and why, and each change with the note that it needs its roadmap ticket before spec change uses it\n    Writes only through console.line(LineKind, str) and console.write(str).\n\nhscaffold.module.adoption.importer.step.step\n  class ImporterStep(AdoptStep)  # AdoptStep of hscaffold.module.adoption.step.step\n    STAGE: ClassVar[AdoptStage] = AdoptStage.IMPORTER\n    def __init__(self, state: AdoptState, console: TerminalConsole, registry: Registry, logger: Optional[Logger] = None) -> None\n    async def perform(self) -> None  # state.import_from None -> nothing written, exit_code stays ExitCode.SUCCESS; else self.exit_code = SourceImport(ScopeRoots(project=state.root, home=Path.home()), state.import_from, console=self.console).import_source()\n\nUsed: ImportSource, ImportItem, ImportedChange, ImportReading, ImportMap, ImportPlan (hscaffold.model.module.adoption.importer...); ImportSourceReader, BmadReader, OpenSpecReader (hscaffold.module.adoption.importer.source...); ImportMapFile (...importer.map.map), ImportedPage (...importer.page.page), ImportPlanner (...importer.plan.plan); SEImporterLayoutUnknown, SEImporterPageUnwritable, SEImporterSpecsMissing (hscaffold.module.adoption.importer.exception); AdoptStage.IMPORTER and AdoptState.import_from (hscaffold.model.module.adoption.step.enums, ...state.state); ScopeRoots (hscaffold.model.module.lifecycle.root.roots); SpecPageCreation (hscaffold.module.spec.page.creation); SpecPageRequest (hscaffold.model.module.spec.page.request); SpecCheck (hscaffold.module.spec.check.check); WriteApproval (hscaffold.module.lifecycle.approval.approval); BackupFolder (hscaffold.module.lifecycle.backup.backup, FOLDER \".hscaffold/backups\").",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "READMEs of adoption, its models and the command layer",
    "agent": "doc-writer",
    "depends_on": [
      "K06",
      "K07",
      "K08",
      "K09",
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/adoption/README.md",
      "src/hscaffold/model/module/adoption/README.md",
      "src/hscaffold/command/README.md"
    ],
    "brief": "Update the three READMEs over the code T7.11 changed, in the shape of the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). No graph is drawn and no `.graphify/` folder is touched.\n\nSpecifications: UC-F2-08 (docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md), BR-F2-01 (docs/specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md), BR-F4-01 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), BR-F4-04 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), E-F4-05 (docs/specs/02-functional/f04-specifications/data/e-f4-05-change-proposal.md), REQ-T01-03 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWhat to write:\n- `src/hscaffold/module/adoption/README.md`:\n  - Status badge and note: the importer of T7.11 is built.\n  - Roadmap table row T7.11: **Built.**, place `module/adoption/importer/`. The roadmap's `import/` cannot be a Python package name.\n  - \"How it works\": the IMPORTER step after INSTALL, run only with `--from bmad|openspec`; on a managed project the step runs alone.\n  - What each reader takes from the source's structure and what it lists as not imported.\n  - The planner (create, replace, unchanged, not imported).\n  - The preview and confirmation, the backup before a replaced page, the import map `.hscaffold/imports/<source>.json`, and the OpenSpec changes kept as deltas in it.\n  - `spec check` questions that never change the exit code, and the second run that writes nothing.\n  - Update the Mermaid diagram and the Structure section.\n- `src/hscaffold/model/module/adoption/README.md`: the `importer/` models (`ImportSource`, `ImportItem`, `ImportedChange`, `ImportReading`, `ImportMap`, `ImportPlan`), `AdoptStage.IMPORTER` and `AdoptState.import_from`, with the diagram updated.\n- `src/hscaffold/command/README.md`: the `--from` option of `adopt`. Change only what concerns `adopt`. This file is held by the open ticket T6.08, so this task starts once T6.08 has released it.\n\nBritish English, no em dash, every link relative and working.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/adoption`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/adoption` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` print nothing.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
