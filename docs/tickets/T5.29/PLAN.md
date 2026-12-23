# 🎫 T5.29: The data model drafted from the personas and entities, and enforced

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F11-09](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md)
- [📏 BR-F11-09](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md)
- [📏 BR-F4-12](../../specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md)
- [📏 BR-F4-08: The semantic checks ask and never change the behaviour](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📌 REQ-T02-01: A language is added by a pack, never by changing the engine](../../specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)
<!-- /ticket:specs -->

## 📑 Summary

T5.29 is planned as 16 tasks. Wave 1 has seven test-writer tasks: the data model and code model Pydantic models; the storage gate with its errors and the resume wiring; drafting and recording; review, pages and the headless agent; the whole flow; the Python pack's model and migration readers; and the data model semantic check with its entity table, code scan and page selection. Seven implementer tasks follow, one for each test task. The models come first, then the pack readers and the gate, then the agent, drafting, record, review and pages, then the flow and the check. Two doc-writer tasks come last: one writes the READMEs of the two new data/model packages, the other updates the existing READMEs of the folders the ticket changes. The code sits in src/hscaffold/module/spec/data/model/ as the roadmap row says. The models sit in src/hscaffold/model/module/spec/data/model/ and src/hscaffold/model/extension/pack/code/model/ (D37, D54). The plan changes no file another ticket holds: it leaves out src/hscaffold/module/spec/check/check.py, the command line, conf/ and the READMEs held by T3.11, T6.09, T5.09 and T5.31. In this checkout, the prerequisite T5.13's generation code is on origin/develop only, so no task depends on it.

## 🧐 Assumptions

- UC-F11-09, BR-F11-09 and BR-F4-12 are Proposed, so the ticket keeps their wording as it stands until the owner confirms them, including `hscaffold interview --topic TT-35` and `specs.checks`, which it builds only as far as the roadmap row says.
- BR-F4-08, D47 and REQ-T02-01 are linked because BR-F4-12 and the row's "Done when" state them for this ticket; the roadmap row names no technical page, and the repository layout settles where the code sits.
- The roadmap row's "Done when" says the `default` pack reproduces today's flow; that pack is built by T5.15 and not here, so the criteria only require a project with no data model pages to see no change.
- How each language pack reads its models and migrations is not settled by the specifications beyond BR-F4-12, so the criteria state the observable question only.
- The ticket builds no screen and no front end, so TKT-21 does not apply.
- The confirmation that the personas and entities are complete, and the "ask storage now" lift, are recorded as answered TT-35 answers of INTERVIEW.md (question "Are the personas and the entities complete?", option complete or ask-storage-now). The specifications do not say where the confirmation is kept, and this choice leaves FT-06 and FT-11 untouched (UC-F11-09: the agent and the tool never change a persona or an entity).
- A record without an FT-06 or FT-11 topic, for example one with no catalogue, keeps today's resume order: the gate counts as not applicable (BR-F11-09's example row and D47).
- The approved entities go into INTERVIEW.md as answered TT-35 answers, one per entity, given by the person (UC-F11-09 step 7, E-F11-04 created). An entity counts as "in the record" when its name appears in an answered FT-11 answer. Any other entity is a proposal to add (UC-F11-09 error flow 3).
- Entity pages are created through the page creation of P3 (SpecPageCreation) with kind E and an owner the caller names, because the specifications do not say which capability owns a drafted entity. Their Fields, Relations and Lifecycle sections are filled from the approved draft, so that acceptance criterion 2 holds.
- The flow is not wired to a command (hscaffold interview --topic TT-35 is a Proposed option). The data model check is not added to hscaffold spec check's default checks. Wiring would change src/hscaffold/command/ (held by T3.11 and T6.09) or src/hscaffold/module/spec/check/check.py, whose folder README src/hscaffold/module/spec/README.md T3.11 holds. The tests prove acceptance criteria 6 and 8 by running SpecCheck with the check passed in. The specs.checks switch is Proposed and is not built.
- How each language pack reads its models and migrations is not settled beyond BR-F4-12. The plan adds an optional pack operation, LanguagePack.code_models, returning [] by default, which keeps GenericPack and TypeScriptPack unchanged (D47). Only the Python pack reads models (Pydantic BaseModel, SQLModel, SQLAlchemy declarative classes, dataclasses) and Alembic migrations (op.add_column, op.create_table), from the syntax tree.
- "The data model tests run when only an entity page changes" is read as: DataModelSelection picks the data model check limited to the changed entity pages (data/e-*.md, the data-model pattern the plan check already uses). Wiring that choice into the done gate (src/hscaffold/module/ticket/done/) is left out, since the roadmap row names only module/spec/data/model/.
- A code model matches an entity page when the class or table name equals the page title, lower-case on letters and digits only, or does after a trailing s is removed from the code name. Two entity pages conflict when one field name has two different types. Both rules are the simplest reading of BR-F4-12's examples.
- The headless agent's brief is assembled in Python from ClassVar sentences, not from a Markdown template, because src/hscaffold/conf/app.yaml (T5.31) and src/hscaffold/conf/README.md (T5.09) are held by other tickets. Its TIMEOUT_S of 600 seconds is a placeholder no page fixes. The FT-06, FT-11, TT-34 and TT-35 topic ids are ClassVar constants for the same reason.
- The new packages get their own READMEs (src/hscaffold/module/spec/data/model/README.md and src/hscaffold/model/module/spec/data/model/README.md). Their parent READMEs, src/hscaffold/module/spec/README.md and src/hscaffold/model/module/spec/README.md, are held by T3.11 and are left for a later ticket. src/hscaffold/model/README.md is taken as the nearest README above src/hscaffold/model/extension/pack/code/model/, since no README exists in between.
- The prerequisite T5.13's generation code (hscaffold.module.spec.generation) is on origin/develop and not in this checkout's feature/tickets. No task imports it, so the plan does not depend on the order in which the branches merge.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08) | 1 of 1 |
| 3 | [K09](#k09), [K10](#k10) | 2 of 2 |
| 4 | [K11](#k11), [K14](#k14), [K16](#k16) | 3 of 3 |
| 5 | [K12](#k12) | 1 of 1 |
| 6 | [K13](#k13) | 1 of 1 |
| 7 | [K15](#k15) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the data model and code model Pydantic models | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests of the storage gate, its errors and the resume order | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of the data model drafting and its record | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of the entity review, the entity pages and the headless agent | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of the whole data model flow | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of the Python pack's readers of models and migrations | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K07](#k07) Tests of the data model check, its entity table, code scan and page selection | 🧪 test-writer | none | [K14](#k14) |
| 2 | [K08](#k08) Data model and code model Pydantic models | 🐍 implementer | [K01](#k01) | [K09](#k09), [K10](#k10), [K11](#k11), [K14](#k14), [K16](#k16), [K12](#k12), [K15](#k15) |
| 3 | [K09](#k09) The Python pack reads the code's models and migrations | 🐍 implementer | [K06](#k06), [K08](#k08) | [K14](#k14), [K16](#k16) |
| 3 | [K10](#k10) The storage gate, the data model errors and the resume order | 🐍 implementer | [K02](#k02), [K08](#k08) | [K11](#k11), [K14](#k14), [K16](#k16), [K12](#k12), [K13](#k13), [K15](#k15) |
| 4 | [K11](#k11) The data model agent contract, the drafting and the record | 🐍 implementer | [K03](#k03), [K08](#k08), [K10](#k10) | [K12](#k12), [K13](#k13), [K15](#k15) |
| 4 | [K14](#k14) The data model check: pages against each other and the code against the pages | 🐍 implementer | [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | [K15](#k15) |
| 4 | [K16](#k16) Update the READMEs of the pack, setup and model folders the ticket changes | 📝 doc-writer | [K08](#k08), [K09](#k09), [K10](#k10) | none |
| 5 | [K12](#k12) The entity review, the entity pages and the headless agent | 🐍 implementer | [K04](#k04), [K08](#k08), [K10](#k10), [K11](#k11) | [K13](#k13), [K15](#k15) |
| 6 | [K13](#k13) The data model flow from the confirmation to the approved pages | 🐍 implementer | [K05](#k05), [K10](#k10), [K11](#k11), [K12](#k12) | [K15](#k15) |
| 7 | [K15](#k15) READMEs of the two new data model packages | 📝 doc-writer | [K08](#k08), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the data model and code model Pydantic models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the storage gate, its errors and the resume order"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the data model drafting and its record"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the entity review, the entity pages and the headless agent"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the whole data model flow"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the Python pack's readers of models and migrations"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the data model check, its entity table, code scan and page selection"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Data model and code model Pydantic models"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The Python pack reads the code's models and migrations"]:::implementer
    K10["K10 · 🐍 implementer<br/>The storage gate, the data model errors and the resume order"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 🐍 implementer<br/>The data model agent contract, the drafting and the record"]:::implementer
    K14["K14 · 🐍 implementer<br/>The data model check: pages against each other and the code against the pages"]:::implementer
    K16["K16 · 📝 doc-writer<br/>Update the READMEs of the pack, setup and model folders the ticket changes"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K12["K12 · 🐍 implementer<br/>The entity review, the entity pages and the headless agent"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K13["K13 · 🐍 implementer<br/>The data model flow from the confirmation to the approved pages"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K15["K15 · 📝 doc-writer<br/>READMEs of the two new data model packages"]:::doc_writer
  end
  K01 --> K08
  K06 --> K09
  K08 --> K09
  K02 --> K10
  K08 --> K10
  K03 --> K11
  K08 --> K11
  K10 --> K11
  K07 --> K14
  K08 --> K14
  K09 --> K14
  K10 --> K14
  K08 --> K16
  K09 --> K16
  K10 --> K16
  K04 --> K12
  K08 --> K12
  K10 --> K12
  K11 --> K12
  K05 --> K13
  K10 --> K13
  K11 --> K13
  K12 --> K13
  K08 --> K15
  K10 --> K15
  K11 --> K15
  K12 --> K15
  K13 --> K15
  K14 --> K15
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the data model and code model Pydantic models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/module/spec/data/model/test_enums.py`
- `tests/model/module/spec/data/model/field/test_field.py`
- `tests/model/module/spec/data/model/relation/test_relation.py`
- `tests/model/module/spec/data/model/entity/test_entity.py`
- `tests/model/module/spec/data/model/draft/test_draft.py`
- `tests/model/extension/pack/code/model/test_model.py`
- `tests/model/extension/pack/code/model/test_enums.py`

**Done when:** uv run pytest tests/model/module/spec/data/model tests/model/extension/pack/code/model -n 2 collects every test, and they fail only because the modules do not exist yet (ImportError). uv run ruff check on these files prints nothing.

**Brief:**

Write the tests of the Pydantic models that hold a drafted data model and the models a language pack reads from the code. The specification pages are UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md), for entities with their fields and types, relations, states, invariants and open questions, and BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md), for the code's models and migrations. The models follow D37 and the layout of docs/specs/03-technical/repository-layout.md. Every model gets one Test&lt;Model> class with the six tests AGENT.md asks for: test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys and test_round_trip (dump by alias, then validate again). Also test the duplicate checks across fields (DataEntity's duplicate field names, DataModelDraft's duplicate entity names, CodeModel's repeated field names) and the lookups entity(name) and field(name), which ignore case. Each enums.py gets a TestEnums class in its test_enums.py that checks the members and their kebab-case values. Assert the specific exception classes, imported from each exception package. No __init__.py in tests/, and no mocks. The interface field holds the exact module paths and names.

Interface (the tests and the code meet on it): Pydantic models (D37). Each is a BaseModel with model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True). Every field has a Field(description=...) and a validate_&lt;field> validator (mode="before") that raises its own exception. None becomes the field's default. Strings are stripped and an empty one is refused. A list must be a list, and each of its string items is stripped and non-empty, else the list's Invalid exception is raised. A bool field refuses anything but a bool, and an int field refuses a bool. Every exception package re-exports its grouped file through a sorted __all__. SEInvalidModelException comes from hscaffold.core.exception.

hscaffold.model.module.spec.data.model.enums
- @unique class EntityVerdict(StrEnum): APPROVED = "approved", CHANGED = "changed", REJECTED = "rejected"
- @unique class StorageGateState(StrEnum): LIFTED = "lifted", NOT_APPLICABLE = "not-applicable", OPEN = "open", WAITING = "waiting"

hscaffold.model.module.spec.data.model.field.field: class DataField(BaseModel)
- name: str (required)
- type: str (required)
- required: bool = True
- rule: Optional[str] = None
hscaffold.model.module.spec.data.model.field.exception (file field/exception/data_field_exceptions.py): SEInvalidDataFieldException(SEInvalidModelException); SEDataFieldInvalidName, SEDataFieldInvalidRequired, SEDataFieldInvalidRule, SEDataFieldInvalidType, each a subclass of SEInvalidDataFieldException

hscaffold.model.module.spec.data.model.relation.relation: class DataRelation(BaseModel)
- target: str (required, the name of the entity it refers to)
- description: Optional[str] = None
hscaffold.model.module.spec.data.model.relation.exception (relation/exception/data_relation_exceptions.py): SEInvalidDataRelationException(SEInvalidModelException); SEDataRelationInvalidDescription, SEDataRelationInvalidTarget

hscaffold.model.module.spec.data.model.entity.entity: class DataEntity(BaseModel)
- name: str (required)
- fields: List[DataField] = []
- relations: List[DataRelation] = []
- states: List[str] = []
- invariants: List[str] = []
- questions: List[str] = []
- known: bool = True (False for an entity the record does not name, a proposal to add)
- @model_validator(mode="after") validate_unique_fields: two fields whose names are equal ignoring case raise SEDataEntityDuplicateField
- def field(self, name: str) -> Optional[DataField]: the field whose name equals name ignoring case, else None
hscaffold.model.module.spec.data.model.entity.exception (entity/exception/data_entity_exceptions.py): SEInvalidDataEntityException(SEInvalidModelException); SEDataEntityDuplicateField, SEDataEntityInvalidFields, SEDataEntityInvalidInvariants, SEDataEntityInvalidKnown, SEDataEntityInvalidName, SEDataEntityInvalidQuestions, SEDataEntityInvalidRelations, SEDataEntityInvalidStates

hscaffold.model.module.spec.data.model.draft.draft: class DataModelDraft(BaseModel)
- entities: List[DataEntity] = []
- @model_validator(mode="after") validate_unique_entities: two entities whose names are equal ignoring case raise SEDataModelDraftDuplicateEntity
- def entity(self, name: str) -> Optional[DataEntity]: the entity whose name equals name ignoring case, else None
hscaffold.model.module.spec.data.model.draft.exception (draft/exception/data_model_draft_exceptions.py): SEInvalidDataModelDraftException(SEInvalidModelException); SEDataModelDraftDuplicateEntity, SEDataModelDraftInvalidEntities

hscaffold.model.extension.pack.code.model.enums
- @unique class CodeModelKind(StrEnum): MIGRATION = "migration", MODEL = "model"
hscaffold.model.extension.pack.code.model.model: class CodeModel(BaseModel)
- LINE_MIN: ClassVar[int] = 1
- kind: CodeModelKind (required)
- name: str (required: the class name, or the table name of a migration)
- file: str (required: the relative POSIX path)
- line: int (required, >= LINE_MIN, a bool refused)
- fields: List[str] = [] (stripped, non-empty, distinct; a repeated name raises SECodeModelInvalidFields)
hscaffold.model.extension.pack.code.model.exception (code/model/exception/code_model_exceptions.py): SEInvalidCodeModelException(SEInvalidModelException); SECodeModelInvalidFields, SECodeModelInvalidFile, SECodeModelInvalidKind, SECodeModelInvalidLine, SECodeModelInvalidName

### <a id="k02"></a>K02: Tests of the storage gate, its errors and the resume order

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/data/model/gate/test_gate.py`
- `tests/module/spec/data/model/gate/helpers.py`
- `tests/module/spec/data/model/exception/test_data_model_errors.py`
- `tests/module/setup/interview/mode/resume/test_resume.py`

**Done when:** uv run pytest tests/module/spec/data/model/gate tests/module/spec/data/model/exception tests/module/setup/interview/mode/resume -n 2 collects every test. The new tests fail only on the missing modules or behaviour, and the existing resume tests still pass.

**Brief:**

Write the tests of BR-F11-09 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md): the storage topics TT-34 and TT-35 wait until the person confirms that the personas (FT-06) and the entities (FT-11) are complete. The person can lift the gate with "ask storage now" and is never refused. UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md) applies, with error flow 1: say what is missing. Under D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), a record without FT-06 or FT-11 keeps today's order. In gate/helpers.py, build sample InterviewRecord objects from the real models: topics FT-06, FT-11, TT-34 and TT-35 in each state, with answers. Test every row of BR-F11-09's examples table through StorageGate.state, missing, holds, confirm and lift. Test that confirm and lift never change the FT-06 or FT-11 topic (equality before and after). Test that confirm raises SEDataModelNotConfirmed, naming the missing topics, when FT-06 or FT-11 is not answered. In test_data_model_errors.py, test that each error subclasses SEDataModelError and SESpecError, and test its EXIT_CODE. Extend the existing TestInterviewResume class in tests/module/setup/interview/mode/resume/test_resume.py, keeping its tests unchanged: next_topic skips TT-34 and TT-35 while the gate waits, returns them once it is confirmed or lifted, and keeps today's order for a record without FT-06 or FT-11. resume() prints STORAGE_WAITING with the missing parts while the gate holds an unsettled storage topic. Test names are sentences, there are no mocks and no async test.

Interface (the tests and the code meet on it): hscaffold.module.spec.data.model.exception re-exports, through a sorted __all__, the classes of exception/data_model_errors.py:
- class SEDataModelError(SESpecError), with SESpecError from hscaffold.module.spec.exception: the base of the family
- class SEDataModelAgentFailed(SEDataModelError)
- class SEDataModelNotConfirmed(SEDataModelError)
- class SEDataModelPageRefused(SEDataModelError)
Each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums) and is raised as Cls(message: str, action: str), like the other SESpecError subclasses.

hscaffold.module.spec.data.model.gate.gate: class StorageGate
- PERSONAS_TOPIC: ClassVar[str] = "FT-06"
- ENTITIES_TOPIC: ClassVar[str] = "FT-11"
- STORAGE_TOPICS: ClassVar[Tuple[str, ...]] = ("TT-34", "TT-35")
- QUESTION: ClassVar[str] = "Are the personas and the entities complete?"
- COMPLETE_OPTION: ClassVar[str] = "complete"
- NOW_OPTION: ClassVar[str] = "ask-storage-now"
- CONFIRMATION: ClassVar[str] = "confirmation"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def state(self, record: InterviewRecord) -> StorageGateState
- def missing(self, record: InterviewRecord) -> List[str]
- def holds(self, record: InterviewRecord, topic_id: str) -> bool
- def confirm(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord
- def lift(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord
Semantics:
- A gate answer is an InterviewAnswer of the TT-35 topic (STORAGE_TOPICS[-1]): state answered, question QUESTION, option COMPLETE_OPTION or NOW_OPTION, given_by person, on the date given, and id "TT-35.&lt;n>", where n is one more than the highest n of that topic. The topic's state is left as it is, and FT-06 and FT-11 are never changed.
- state: NOT_APPLICABLE when the record has no FT-06 or no FT-11 topic, or both are not-applicable. LIFTED when the latest gate answer chose NOW_OPTION. OPEN when FT-06 and FT-11 are answered and the latest gate answer chose COMPLETE_OPTION. WAITING otherwise.
- missing: [] unless the state is WAITING. Then, in that order, the ids among FT-06 and FT-11 that are not answered, or [CONFIRMATION] when both are answered.
- holds: True only for a topic id of STORAGE_TOPICS while the state is WAITING.
- confirm raises SEDataModelNotConfirmed, naming the missing topics, when FT-06 or FT-11 is not answered or the record has no TT-35 topic.
- lift never raises, and returns the record unchanged when it has no TT-35 topic.
Imports: InterviewRecord from hscaffold.model.module.setup.interview.record.record, InterviewTopic from hscaffold.model.module.setup.interview.record.topic.topic, InterviewAnswer from hscaffold.model.module.setup.interview.answer.answer, AnswerState from hscaffold.model.module.setup.interview.answer.enums, TopicState from hscaffold.model.module.setup.interview.record.topic.enums, StorageGateState from hscaffold.model.module.spec.data.model.enums.

Wiring in hscaffold.module.setup.interview.mode.resume.resume.InterviewResume (every signature unchanged):
- def next_topic(self, record: InterviewRecord) -> Optional[InterviewTopic] skips every topic for which StorageGate().holds(record, topic.id) is True, and next_question follows it.
- New STORAGE_WAITING: ClassVar[str] = "The storage topics wait until the personas and the entities are confirmed complete: {missing}.", printed by resume(), with the missing parts joined by ", ", while the gate is WAITING and a STORAGE_TOPICS topic is pending, in progress or to review.

### <a id="k03"></a>K03: Tests of the data model drafting and its record

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/data/model/draft/test_draft.py`
- `tests/module/spec/data/model/draft/stand_in_agent.py`
- `tests/module/spec/data/model/draft/helpers.py`
- `tests/module/spec/data/model/record/test_record.py`

**Done when:** uv run pytest tests/module/spec/data/model/draft tests/module/spec/data/model/record -n 2 collects every test, and they fail only because the modules do not exist yet.

**Brief:**

Write the tests of the drafting step and the record step of UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md), with BR-F11-09 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md) and BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md). TICKET.md acceptance criteria 1 to 3 apply. In draft/stand_in_agent.py, write a real stand-in that subclasses DataModelAgent. It returns a set draft, or raises SEDataModelAgentFailed, and counts its calls. In draft/helpers.py, build sample records whose personas and entities are, or are not, confirmed complete; a confirmed record holds the gate answer StorageGate writes. Test DataModelDrafting: an unconfirmed record raises SEDataModelNotConfirmed naming the missing part, and the agent is not called. A confirmed record gives the agent's entities, each with its fields, relations, states and invariants, in one agent call. An entity the FT-11 answers do not name comes back with known False. A failing agent raises SEDataModelAgentFailed. The record passed in is never changed, so no persona and no entity changes. Test DataModelRecord: write adds one answered TT-35 answer per entity given and changes no other topic. A rejected entity, which is not passed, is not in the record. entities() reads the names back, and a record without a TT-35 topic raises SEDataModelNotConfirmed. Coroutines run through asyncio.run, never an async test. There are no mocks.

Interface (the tests and the code meet on it): hscaffold.module.spec.data.model.agent.agent: class DataModelAgent(ABC)
- def __init__(self, logger: Optional[Logger] = None) -> None
- @abstractmethod async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft: draft the entities from the confirmed personas, entities, use cases and business rules of the record. With given, the person's own model, it only checks that model and lists the gaps in each entity's questions. Raises SEDataModelAgentFailed when the AI tool call fails.

hscaffold.module.spec.data.model.draft.draft: class DataModelDrafting
- def __init__(self, agent: DataModelAgent, gate: Optional[StorageGate] = None, logger: Optional[Logger] = None) -> None
- def known(self, record: InterviewRecord, name: str) -> bool: True when name appears, ignoring case, as whole words in the text of an answered answer of the FT-11 topic
- async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft: raises SEDataModelNotConfirmed unless gate.state(record) is StorageGateState.OPEN, its message naming gate.missing(record), or FT-06 and FT-11 when that list is empty. Otherwise it calls agent.draft(record, given) once, lets SEDataModelAgentFailed through, and returns the draft with each entity's known set by known(). It never changes the record.

hscaffold.module.spec.data.model.record.record: class DataModelRecord
- TOPIC: ClassVar[str] = "TT-35"
- QUESTION: ClassVar[str] = "Approve the data model entity {name}?"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def text(self, entity: DataEntity) -> str: "&lt;name>: " followed by its fields as name type, its relations, its states and its invariants, on one line
- def name_of(self, text: str) -> Optional[str]: the text before the first ": ", or None
- def write(self, record: InterviewRecord, entities: Sequence[DataEntity], person: str, on: date) -> InterviewRecord: adds one InterviewAnswer per entity to the TT-35 topic: state answered, question QUESTION.format(name=entity.name), answer text(entity), given_by person, on the date given, id "TT-35.&lt;n>" continuing the topic's numbering. Every other topic is unchanged. Raises SEDataModelNotConfirmed when the record has no TT-35 topic.
- def entities(self, record: InterviewRecord) -> List[str]: the names of the answered TT-35 answers written by write, in order and distinct

Also used, defined by other tasks: StorageGate (hscaffold.module.spec.data.model.gate.gate) with state(record) -> StorageGateState and missing(record) -> List[str]. Its gate answer is an answered TT-35 answer with question StorageGate.QUESTION and option StorageGate.COMPLETE_OPTION ("complete"). Also used: SEDataModelNotConfirmed and SEDataModelAgentFailed from hscaffold.module.spec.data.model.exception; DataEntity from hscaffold.model.module.spec.data.model.entity.entity; DataModelDraft from hscaffold.model.module.spec.data.model.draft.draft; StorageGateState from hscaffold.model.module.spec.data.model.enums; InterviewRecord from hscaffold.model.module.setup.interview.record.record.

### <a id="k04"></a>K04: Tests of the entity review, the entity pages and the headless agent

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/data/model/review/test_review.py`
- `tests/module/spec/data/model/page/test_page.py`
- `tests/module/spec/data/model/page/conftest.py`
- `tests/module/spec/data/model/agent/headless/test_headless.py`

**Done when:** uv run pytest tests/module/spec/data/model/review tests/module/spec/data/model/page tests/module/spec/data/model/agent -n 2 collects every test, and they fail only because the modules do not exist yet.

**Brief:**

Write the tests of steps 3 to 5 and 7 of UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md). The draft is shown entity by entity with the recommended option first (BR-F11-04, BR-F11-03), and the person approves, changes or rejects each one. The pages exist only once approved (TICKET.md acceptance criterion 2), and they become specification pages through the page creation of P3. BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md) also applies. DataModelReview: drive the console the way tests/module/spec/clarification drives SpecClarification, with a real TerminalConsole on test streams. Test that a known entity offers approve first and an unknown one (known False) offers reject first and shows it as a proposal to add, that each answer gives its EntityVerdict, that approved() keeps only the APPROVED entities, and that the prompt raises SETerminalNonInteractiveError with no terminal. DataModelPages: in conftest.py, make a project with a specifications folder made by the spec init of P3 (follow tests/module/spec/page). Test that write([]) writes nothing, that write(entities, owner) creates one entity page per entity whose Fields, Relations and Lifecycle sections hold the entity's fields, relations, states and invariants, and that a refused owner raises SEDataModelPageRefused. HeadlessDataModelAgent: test brief(), which names the personas, the entities and the answered functional topics and says never to change a persona or an entity, and read(), which parses the agent's JSON and raises SEDataModelAgentFailed for missing or invalid output. Running a real AI tool is not tested.

Interface (the tests and the code meet on it): hscaffold.module.spec.data.model.review.review: class DataModelReview
- APPROVE_KEY: ClassVar[str] = "a"
- CHANGE_KEY: ClassVar[str] = "c"
- REJECT_KEY: ClassVar[str] = "r"
- CHOICE_QUESTION: ClassVar[str] = "Approve, change or reject this entity"
- PROPOSAL_TEXT: ClassVar[str] = "{name} is not in the record: approve it to add it."
- ANSWER_FROM: ClassVar[str] = "a terminal"
- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
- def show(self, entity: DataEntity, number: int, count: int) -> None: prints the entity's name, fields with their types, relations, states, invariants and questions, and PROPOSAL_TEXT for an entity whose known is False
- def verdicts(self, draft: DataModelDraft) -> List[EntityVerdict]: for each entity in turn, show() it, then ask ChoicePrompt(console, CHOICE_QUESTION, ANSWER_FROM, choices, default=choices[0]).ask(). The choices are [APPROVE_KEY, CHANGE_KEY, REJECT_KEY] for a known entity and [REJECT_KEY, APPROVE_KEY, CHANGE_KEY] for an unknown one. SETerminalNonInteractiveError is let through.
- def approved(self, draft: DataModelDraft, verdicts: Sequence[EntityVerdict]) -> DataModelDraft: the entities whose verdict is APPROVED, in order

hscaffold.module.spec.data.model.page.page: class DataModelPages
- KIND: ClassVar[str] = "E" (the kind code of the entity pages, E-F&lt;n>-NN)
- FIELDS_HEADING: ClassVar[str] = "Fields"
- RELATIONS_HEADING: ClassVar[str] = "Relations"
- LIFECYCLE_HEADING: ClassVar[str] = "Lifecycle"
- def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, creation: Optional[SpecPageCreation] = None, logger: Optional[Logger] = None) -> None
- def sections(self, entity: DataEntity) -> Dict[str, List[str]]: the body lines of each heading. FIELDS_HEADING holds a table "| Field | Type | Required | Rule |" with one row per field. RELATIONS_HEADING holds "- &lt;target>: &lt;description>" lines. LIFECYCLE_HEADING holds the states, then the invariants as bullets. A section with nothing to show holds "None."
- def write(self, entities: Sequence[DataEntity], owner: str) -> List[str]: writes nothing and returns [] for no entity. Otherwise it creates the pages with creation.create_all([SpecPageRequest(kind=KIND, owner=owner, title=entity.name), ...]), replaces the placeholder of each section whose heading ends with a key of sections() by its lines, and returns the pages' paths relative to the project root, in entity order. Raises SEDataModelPageRefused, keeping the cause, when the creation raises an SESpecError.

hscaffold.module.spec.data.model.agent.headless.headless: class HeadlessDataModelAgent(DataModelAgent)
- TIMEOUT_S: ClassVar[int] = 600
- ENTITIES_KEY: ClassVar[str] = "entities"
- def __init__(self, root: Path, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None
- def brief(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> str: lists the answered answers of FT-06 (personas), FT-11 (entities) and the other answered topics of the functional part. It asks, as one JSON object {"entities": [...]} in DataModelDraft's shape, for each entity's fields with types, relations, states, invariants and questions. It says never to add or change a persona or an entity, and to name a new entity only as a proposal. With given, it asks only to check that model and list the gaps as questions.
- def read(self, text: str) -> DataModelDraft: the last JSON object of text that holds ENTITIES_KEY, validated as DataModelDraft. Raises SEDataModelAgentFailed, keeping the cause, when there is none or it is invalid.
- async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft: runs one agent through AgentRunFactory and AgentRequest, as HeadlessProposalAgent of hscaffold.module.setup.interview.facilitation.agent.headless.headless does, then calls read(). Raises SEDataModelAgentFailed when the run fails (SEAgentRunError) or the output is unreadable.

Base class, written by another task: hscaffold.module.spec.data.model.agent.agent.DataModelAgent(ABC), with __init__(self, logger: Optional[Logger] = None) and the abstract async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft.
Imports: EntityVerdict from hscaffold.model.module.spec.data.model.enums; DataEntity from hscaffold.model.module.spec.data.model.entity.entity; DataModelDraft from hscaffold.model.module.spec.data.model.draft.draft; SEDataModelAgentFailed and SEDataModelPageRefused from hscaffold.module.spec.data.model.exception; SpecPageCreation from hscaffold.module.spec.page.creation; SpecPageRequest from hscaffold.model.module.spec.page.request; ScopeRoots from hscaffold.model.module.lifecycle.root.roots; ChoicePrompt from hscaffold.core.terminal.prompt.choice.choice; TerminalConsole from hscaffold.core.terminal.output.console.console; AiToolAdapter from hscaffold.extension.adapter.ai.tool.

### <a id="k05"></a>K05: Tests of the whole data model flow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/data/model/test_model.py`
- `tests/module/spec/data/model/stand_in_agent.py`
- `tests/module/spec/data/model/helpers.py`
- `tests/module/spec/data/model/conftest.py`

**Done when:** uv run pytest tests/module/spec/data/model/test_model.py -n 2 collects every test, and they fail only because hscaffold.module.spec.data.model.model does not exist yet.

**Brief:**

Write the end-to-end tests of UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md) with BR-F11-09 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md), on a sample project. TICKET.md acceptance criteria 1 to 4 apply. In conftest.py and helpers.py, build a project folder with an INTERVIEW.md (written with InterviewRecordFile) and a specifications folder made by the spec init of P3, and drive the console with test streams, as tests/module/spec/clarification does. In stand_in_agent.py, write a real stand-in DataModelAgent subclass with a set draft and a call count. Test DataModelFlow.run: (1) with personas and entities not confirmed complete, it raises SEDataModelNotConfirmed naming the missing part, and INTERVIEW.md and the specifications folder are unchanged. (2) With FT-06 and FT-11 answered but not confirmed, it asks StorageGate.QUESTION: "c" confirms and goes on to the draft, "n" lifts the gate, prints NOW_TEXT and drafts nothing, and "w" writes nothing. (3) With a confirmed record and a stand-in agent, no entity page exists before the person approves. After approval, each approved entity's page exists with its fields, relations, states and invariants, and its answer is in INTERVIEW.md. (4) A rejected entity is neither in INTERVIEW.md nor written as a page, and the FT-06 and FT-11 topics are unchanged. (5) A changed entity is redrafted once by the agent and asked again. (6) A failing agent raises SEDataModelAgentFailed and nothing is written. (7) No approved entity prints NOTHING_TEXT and writes nothing. Coroutines run through asyncio.run. There are no mocks.

Interface (the tests and the code meet on it): hscaffold.module.spec.data.model.model: class DataModelFlow
- CONFIRM_KEYS: ClassVar[Tuple[str, ...]] = ("c", "n", "w"), standing for complete (StorageGate.confirm), ask storage now (StorageGate.lift) and wait, the first being the default
- NOW_TEXT: ClassVar[str] = "Storage is asked now: answer TT-34 and TT-35 by hand."
- NOTHING_TEXT: ClassVar[str] = "No entity was approved, so nothing was written."
- WROTE_TEXT: ClassVar[str] = "Wrote {path}."
- ANSWER_FROM: ClassVar[str] = "a terminal"
- def __init__(self, roots: ScopeRoots, agent: DataModelAgent, owner: str, person: str, folder: Optional[str] = None, today: Optional[date] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
- async def run(self, given: Optional[DataModelDraft] = None) -> ExitCode
What run does:
1. Reads roots.project / InterviewRecordFile.RECORD_PATH with InterviewRecordFile (hscaffold.module.setup.interview.record.record).
2. When StorageGate().state(record) is WAITING and missing(record) == [StorageGate.CONFIRMATION], it asks StorageGate.QUESTION with ChoicePrompt(console, QUESTION, ANSWER_FROM, list(CONFIRM_KEYS), default=CONFIRM_KEYS[0]). "c" confirms, writes INTERVIEW.md and goes on. "n" lifts the gate, writes INTERVIEW.md, prints NOW_TEXT and returns ExitCode.SUCCESS. "w" returns ExitCode.SUCCESS and writes nothing.
3. Calls DataModelDrafting(agent).draft(record, given). SEDataModelNotConfirmed and SEDataModelAgentFailed are let through, and nothing is written.
4. Calls DataModelReview(console).verdicts(draft). The entities marked CHANGED are redrafted once with agent.draft(record, given=&lt;the draft of those entities>) and asked again, and a second CHANGED counts as REJECTED.
5. With no APPROVED entity, prints NOTHING_TEXT and returns ExitCode.SUCCESS, writing nothing.
6. Otherwise, writes DataModelRecord().write(record, approved, person, today) to INTERVIEW.md, then DataModelPages(roots, folder).write(approved, owner), printing WROTE_TEXT for each page, and returns ExitCode.SUCCESS.
Raises SEDataModelNotConfirmed, SEDataModelAgentFailed, SEDataModelPageRefused and SETerminalNonInteractiveError.

Used, defined by other tasks:
- DataModelAgent(ABC) in hscaffold.module.spec.data.model.agent.agent, with the abstract async draft(self, record, given=None) -> DataModelDraft
- StorageGate in hscaffold.module.spec.data.model.gate.gate: QUESTION, CONFIRMATION, state, missing, confirm(record, person, on), lift(record, person, on)
- DataModelDrafting in hscaffold.module.spec.data.model.draft.draft
- DataModelReview in hscaffold.module.spec.data.model.review.review, with verdicts(draft) -> List[EntityVerdict] and approved(draft, verdicts) -> DataModelDraft, its keys a, c and r
- DataModelRecord in hscaffold.module.spec.data.model.record.record, with write(record, entities, person, on) and entities(record)
- DataModelPages in hscaffold.module.spec.data.model.page.page, with write(entities, owner) -> List[str]
- exceptions from hscaffold.module.spec.data.model.exception
- models DataEntity, DataModelDraft and EntityVerdict from hscaffold.model.module.spec.data.model

### <a id="k06"></a>K06: Tests of the Python pack's readers of models and migrations

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/extension/pack/python/code/model/test_model.py`
- `tests/extension/pack/python/code/migration/test_migration.py`
- `tests/extension/pack/python/code/test_models.py`
- `tests/extension/pack/test_optional_operation.py`

**Done when:** uv run pytest tests/extension/pack/python/code tests/extension/pack/test_optional_operation.py -n 2 collects every test. The new tests fail only on the missing readers and operation, and the existing tests still pass.

**Brief:**

Write the tests of the language pack side of BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md): each language pack reads the code's models and migrations, so that they can be checked against the data model pages. Under REQ-T02-01 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), this is an optional pack operation, not an engine change. Under D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), the other packs return nothing. PythonModelReader.models, on source strings: a Pydantic BaseModel, an SQLAlchemy declarative class with Column or mapped_column attributes, and a @dataclass each give one CodeModel of kind MODEL, with the class name, the class line and the field names in source order. ClassVar annotations, private names and methods are left out, a plain class gives nothing, a syntax error gives [] without raising, and nothing is imported or run. PythonMigrationReader.columns: Alembic op.add_column("t", sa.Column("c", ...)) gives a CodeModel of kind MIGRATION named t with fields ["c"] at the call line, op.create_table("t", sa.Column("a"), sa.Column("b")) gives fields ["a", "b"], and unparseable source gives []. In tests/extension/pack/python/code/test_models.py, test that PythonPack().code_models joins both readers for a .py path and returns [] for other paths. Extend the existing class of tests/extension/pack/test_optional_operation.py, keeping its tests: LanguagePack.code_models is not abstract and not in OPERATIONS, and GenericPack and TypeScriptPack return [].

Interface (the tests and the code meet on it): hscaffold.extension.pack.pack.LanguagePack gets a new optional operation, not abstract and not in OPERATIONS:
- def code_models(self, path: str, source: str) -> List[CodeModel]: the models and migrations of one source file, [] in the base. GenericPack and TypeScriptPack do not override it.
hscaffold.extension.pack.python.python.PythonPack overrides it:
- def code_models(self, path: str, source: str) -> List[CodeModel]: [] for a path not ending in .py, else PythonModelReader().models(path, source) + PythonMigrationReader().columns(path, source)

hscaffold.extension.pack.python.code.model.model: class PythonModelReader
- BASES: ClassVar[Tuple[str, ...]] = ("BaseModel", "SQLModel", "DeclarativeBase", "Base")
- DECORATORS: ClassVar[Tuple[str, ...]] = ("dataclass",)
- COLUMN_CALLS: ClassVar[Tuple[str, ...]] = ("Column", "mapped_column")
- def __init__(self, logger: Optional[Logger] = None) -> None
- def models(self, path: str, source: str) -> List[CodeModel]: reads the syntax tree with ast, never importing or running the code. Each class whose base's last name is in BASES, or whose decorator's last name is in DECORATORS, gives CodeModel(kind=CodeModelKind.MODEL, name=&lt;class name>, file=path, line=&lt;class line>, fields=...). The fields are the class-level annotated names, leaving out ClassVar annotations and names that start with an underscore, plus the names assigned a call whose last name is in COLUMN_CALLS, in source order and distinct. A SyntaxError or ValueError gives [] and a warning, never a raise.

hscaffold.extension.pack.python.code.migration.migration: class PythonMigrationReader
- ADD_COLUMN: ClassVar[str] = "add_column"
- CREATE_TABLE: ClassVar[str] = "create_table"
- COLUMN: ClassVar[str] = "Column"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def columns(self, path: str, source: str) -> List[CodeModel]: each call whose last name is ADD_COLUMN, with a string table name first, gives CodeModel(kind=CodeModelKind.MIGRATION, name=&lt;table>, file=path, line=&lt;call line>, fields=[&lt;first string argument of its Column call>]). Each CREATE_TABLE call gives the first string argument of every Column call among its arguments. Unparseable source gives [] and a warning, never a raise.

Models, written by another task: CodeModel in hscaffold.model.extension.pack.code.model.model (kind: CodeModelKind, name: str, file: str, line: int >= 1, fields: List[str] distinct) and CodeModelKind(StrEnum) in hscaffold.model.extension.pack.code.model.enums (MIGRATION = "migration", MODEL = "model").

### <a id="k07"></a>K07: Tests of the data model check, its entity table, code scan and page selection

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/data/model/check/test_check.py`
- `tests/module/spec/data/model/check/test_exit.py`
- `tests/module/spec/data/model/check/helpers.py`
- `tests/module/spec/data/model/table/test_table.py`
- `tests/module/spec/data/model/code/test_code.py`
- `tests/module/spec/data/model/selection/test_selection.py`

**Done when:** uv run pytest tests/module/spec/data/model/check tests/module/spec/data/model/table tests/module/spec/data/model/code tests/module/spec/data/model/selection -n 2 collects every test, and they fail only because the modules do not exist yet.

**Brief:**

Write the tests of BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md) under BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). TICKET.md acceptance criteria 5 to 8 apply. In check/helpers.py, write sample projects: a specifications folder made by the spec init of P3 with entity pages (data/e-*.md) whose Fields tables give field, type, required and rule; a Python model file; and a stand-in LanguagePack subclass, in the test folder, whose code_models returns set CodeModel objects. Build SpecTree objects the way tests/module/spec/glossary does. Test EntityTable: name() gives the entity title without its icon and ID; fields() gives the rows, with their lines, of the Fields table only, backticks stripped and required read from yes or no; heading_line() gives the line of the Fields heading. Test DataModelCode.models: it scans the files of each pack's extensions below the root, skips .git, hidden folders and undecodable files, and sorts by file and line. Test DataModelCheck.questions: two entity pages that give one field two types make exactly one ClarificationFinding of check data-model naming both pages; a code model with a field its entity page lacks makes one finding naming the code file and the page; a project with no entity page gives [] without scanning the code; the pages filter keeps only the findings of those pages; and the tree's pages are never written. In test_exit.py, run SpecCheck(roots, checks=[DataModelCheck(root, packs=[stand-in])]) (hscaffold.module.spec.check.check) on a project whose structure is clean but whose data model is not. The exit code equals the one with checks=[], the questions are warnings when there is no terminal, and a project with no entity page gives the same JSON report as with checks=[]. Test DataModelSelection: pages() keeps only the changed entity pages below the folder, relative to it; check() returns a DataModelCheck limited to them, or None when no entity page changed.

Interface (the tests and the code meet on it): hscaffold.module.spec.data.model.table.table: class EntityTable
- FIELDS_HEADING: ClassVar[str] = "Fields"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def name(self, document: SpecDocument) -> str: the text of the page's first level-1 heading after its icon and its ID, such as "# &lt;icon> E-F1-01 Harness configuration" giving "Harness configuration"
- def heading_line(self, document: SpecDocument) -> int: the line, from 1, of the level-2 heading whose text ends with FIELDS_HEADING, else 1
- def fields(self, document: SpecDocument) -> List[Tuple[int, DataField]]: one (line, DataField) per row of the first Markdown table under that heading, the header and separator rows left out. Column 1 is the name, backticks stripped. Column 2 is the type. Column 3 is required ("no" gives False, anything else True). Column 4 is the rule, None when empty or "-". A row that DataField refuses is skipped.

hscaffold.module.spec.data.model.code.code: class DataModelCode
- SKIPPED: ClassVar[Tuple[str, ...]] = (".git", ".venv", "node_modules")
- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
- def models(self, packs: Sequence[LanguagePack]) -> List[CodeModel]: walks root in sorted order, skipping the folders of SKIPPED and every hidden folder. For each pack and each file whose suffix is in pack.describe().extensions, it reads the file as UTF-8, skipping an unreadable or undecodable one with a warning, and calls pack.code_models(&lt;path relative to root, POSIX>, text). The result is sorted by file, then line.

hscaffold.module.spec.data.model.check.check: class DataModelCheck(SemanticCheck), with SemanticCheck from hscaffold.module.spec.check.semantic.semantic
- NAME: ClassVar[ClarificationCheck] = ClarificationCheck.DATA_MODEL
- ENTITY_KIND: ClassVar[str] = "E" (the kind code of the entity pages)
- def __init__(self, root: Path, packs: Optional[Sequence[LanguagePack]] = None, pages: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None
- def entity_pages(self, tree: SpecTree) -> List[SpecDocument]: the pages whose tree.kind_of(document).code is ENTITY_KIND, sorted by relative path, after the tree's pages are added
- def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]: empties notices first. With no entity page, it returns [] and scans no code. (a) When one field name, equal ignoring case, has two types, compared stripped and ignoring case, on two entity pages, it gives one finding per name and type pair on the field's line of the later page. The finding names both pages, with options ["Use &lt;type1> as on &lt;page1>", "Use &lt;type2> as on &lt;page2>"]. (b) For each CodeModel of DataModelCode(root).models(packs) whose name matches an entity page's EntityTable.name, compared lower-case on letters and digits only, or after removing a trailing s from the code name, every field the page's Fields table lacks gives one finding on heading_line. The finding text is "&lt;file> line &lt;line> gives &lt;name> the field &lt;field>, which &lt;page> does not list." and the options are ["Add &lt;field> to &lt;page>", "Keep &lt;page> as it is and say why"]. With packs None, it uses PackSet().packs(config) (hscaffold.module.setup.generation.pack.set). With pages given, it keeps only the findings on those relative pages, or the conflicts with one of their two pages among them. It never writes a page and never raises (BR-F4-08).

hscaffold.module.spec.data.model.selection.selection: class DataModelSelection
- PAGE_PATTERN: ClassVar[str] = r"(^|/)data/e-[^/]+\.md$"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def pages(self, changed: Sequence[str], folder: str) -> List[str]: the changed paths below folder that match PAGE_PATTERN, relative to folder, sorted and distinct
- def check(self, root: Path, changed: Sequence[str], folder: str, packs: Optional[Sequence[LanguagePack]] = None) -> Optional[DataModelCheck]: None when pages() is empty, else DataModelCheck(root, packs, pages)

Used, defined by other tasks: LanguagePack.code_models(path: str, source: str) -> List[CodeModel] (hscaffold.extension.pack.pack); CodeModel and CodeModelKind (hscaffold.model.extension.pack.code.model); DataField (hscaffold.model.module.spec.data.model.field.field); ClarificationCheck and ClarificationFinding (hscaffold.model.module.spec.clarification); SpecTree and SpecDocument (hscaffold.module.spec.tree).

### <a id="k08"></a>K08: Data model and code model Pydantic models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K09](#k09), [K10](#k10), [K11](#k11), [K14](#k14), [K16](#k16), [K12](#k12), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/data/__init__.py`
- `src/hscaffold/model/module/spec/data/model/__init__.py`
- `src/hscaffold/model/module/spec/data/model/enums.py`
- `src/hscaffold/model/module/spec/data/model/field/__init__.py`
- `src/hscaffold/model/module/spec/data/model/field/field.py`
- `src/hscaffold/model/module/spec/data/model/field/exception/__init__.py`
- `src/hscaffold/model/module/spec/data/model/field/exception/data_field_exceptions.py`
- `src/hscaffold/model/module/spec/data/model/relation/__init__.py`
- `src/hscaffold/model/module/spec/data/model/relation/relation.py`
- `src/hscaffold/model/module/spec/data/model/relation/exception/__init__.py`
- `src/hscaffold/model/module/spec/data/model/relation/exception/data_relation_exceptions.py`
- `src/hscaffold/model/module/spec/data/model/entity/__init__.py`
- `src/hscaffold/model/module/spec/data/model/entity/entity.py`
- `src/hscaffold/model/module/spec/data/model/entity/exception/__init__.py`
- `src/hscaffold/model/module/spec/data/model/entity/exception/data_entity_exceptions.py`
- `src/hscaffold/model/module/spec/data/model/draft/__init__.py`
- `src/hscaffold/model/module/spec/data/model/draft/draft.py`
- `src/hscaffold/model/module/spec/data/model/draft/exception/__init__.py`
- `src/hscaffold/model/module/spec/data/model/draft/exception/data_model_draft_exceptions.py`
- `src/hscaffold/model/extension/pack/code/model/__init__.py`
- `src/hscaffold/model/extension/pack/code/model/enums.py`
- `src/hscaffold/model/extension/pack/code/model/model.py`
- `src/hscaffold/model/extension/pack/code/model/exception/__init__.py`
- `src/hscaffold/model/extension/pack/code/model/exception/code_model_exceptions.py`

**Done when:** uv run pytest tests/model/module/spec/data/model tests/model/extension/pack/code/model -n 2 passes, and uv run pytest tests/convention -n 2 passes.

**Brief:**

Write the Pydantic models the tests of K01 pin: the drafted data model of UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md), with entities, fields with types, relations, states, invariants and questions, and the code model a language pack reads for BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md). Follow D37 and AGENT.md's "Pydantic models" section, modelled on hscaffold.model.module.setup.interview.record.record.InterviewRecord. That means one class per file, kebab-case aliases, a before-validator per field raising its own SE exception, a model validator for the duplicate checks, grouped exception files with the base first, sorted __all__ in each exception/__init__.py, Google docstrings with Attributes, no logging, no @classmethod, and enums sorted and @unique. The models import only hscaffold.model and hscaffold.core.exception, and the docs/specs/03-technical/repository-layout.md layout applies. Error messages follow the message-lines rule: "Invalid &lt;field>: {value!r}." then "Must ...".

Interface (the tests and the code meet on it): Pydantic models (D37). Each is a BaseModel with model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True). Every field has a Field(description=...) and a validate_&lt;field> validator (mode="before") that raises its own exception. None becomes the field's default. Strings are stripped and an empty one is refused. A list must be a list, and each of its string items is stripped and non-empty, else the list's Invalid exception is raised. A bool field refuses anything but a bool, and an int field refuses a bool. Every exception package re-exports its grouped file through a sorted __all__. SEInvalidModelException comes from hscaffold.core.exception.

hscaffold.model.module.spec.data.model.enums
- @unique class EntityVerdict(StrEnum): APPROVED = "approved", CHANGED = "changed", REJECTED = "rejected"
- @unique class StorageGateState(StrEnum): LIFTED = "lifted", NOT_APPLICABLE = "not-applicable", OPEN = "open", WAITING = "waiting"

hscaffold.model.module.spec.data.model.field.field: class DataField(BaseModel)
- name: str (required)
- type: str (required)
- required: bool = True
- rule: Optional[str] = None
hscaffold.model.module.spec.data.model.field.exception (file field/exception/data_field_exceptions.py): SEInvalidDataFieldException(SEInvalidModelException); SEDataFieldInvalidName, SEDataFieldInvalidRequired, SEDataFieldInvalidRule, SEDataFieldInvalidType, each a subclass of SEInvalidDataFieldException

hscaffold.model.module.spec.data.model.relation.relation: class DataRelation(BaseModel)
- target: str (required, the name of the entity it refers to)
- description: Optional[str] = None
hscaffold.model.module.spec.data.model.relation.exception (relation/exception/data_relation_exceptions.py): SEInvalidDataRelationException(SEInvalidModelException); SEDataRelationInvalidDescription, SEDataRelationInvalidTarget

hscaffold.model.module.spec.data.model.entity.entity: class DataEntity(BaseModel)
- name: str (required)
- fields: List[DataField] = []
- relations: List[DataRelation] = []
- states: List[str] = []
- invariants: List[str] = []
- questions: List[str] = []
- known: bool = True (False for an entity the record does not name, a proposal to add)
- @model_validator(mode="after") validate_unique_fields: two fields whose names are equal ignoring case raise SEDataEntityDuplicateField
- def field(self, name: str) -> Optional[DataField]: the field whose name equals name ignoring case, else None
hscaffold.model.module.spec.data.model.entity.exception (entity/exception/data_entity_exceptions.py): SEInvalidDataEntityException(SEInvalidModelException); SEDataEntityDuplicateField, SEDataEntityInvalidFields, SEDataEntityInvalidInvariants, SEDataEntityInvalidKnown, SEDataEntityInvalidName, SEDataEntityInvalidQuestions, SEDataEntityInvalidRelations, SEDataEntityInvalidStates

hscaffold.model.module.spec.data.model.draft.draft: class DataModelDraft(BaseModel)
- entities: List[DataEntity] = []
- @model_validator(mode="after") validate_unique_entities: two entities whose names are equal ignoring case raise SEDataModelDraftDuplicateEntity
- def entity(self, name: str) -> Optional[DataEntity]: the entity whose name equals name ignoring case, else None
hscaffold.model.module.spec.data.model.draft.exception (draft/exception/data_model_draft_exceptions.py): SEInvalidDataModelDraftException(SEInvalidModelException); SEDataModelDraftDuplicateEntity, SEDataModelDraftInvalidEntities

hscaffold.model.extension.pack.code.model.enums
- @unique class CodeModelKind(StrEnum): MIGRATION = "migration", MODEL = "model"
hscaffold.model.extension.pack.code.model.model: class CodeModel(BaseModel)
- LINE_MIN: ClassVar[int] = 1
- kind: CodeModelKind (required)
- name: str (required: the class name, or the table name of a migration)
- file: str (required: the relative POSIX path)
- line: int (required, >= LINE_MIN, a bool refused)
- fields: List[str] = [] (stripped, non-empty, distinct; a repeated name raises SECodeModelInvalidFields)
hscaffold.model.extension.pack.code.model.exception (code/model/exception/code_model_exceptions.py): SEInvalidCodeModelException(SEInvalidModelException); SECodeModelInvalidFields, SECodeModelInvalidFile, SECodeModelInvalidKind, SECodeModelInvalidLine, SECodeModelInvalidName

### <a id="k09"></a>K09: The Python pack reads the code's models and migrations

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K08](#k08) | [K14](#k14), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/pack.py`
- `src/hscaffold/extension/pack/python/python.py`
- `src/hscaffold/extension/pack/python/code/model/__init__.py`
- `src/hscaffold/extension/pack/python/code/model/model.py`
- `src/hscaffold/extension/pack/python/code/migration/__init__.py`
- `src/hscaffold/extension/pack/python/code/migration/migration.py`

**Done when:** uv run pytest tests/extension/pack -n 2 passes, and uv run pytest tests/convention -n 2 passes.

**Brief:**

Implement the language pack side of BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md): each language pack reads the code's models and migrations so that they can be checked against the data model pages. Under REQ-T02-01 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), this is an optional pack operation. Add LanguagePack.code_models next to tree_languages, not abstract and not in OPERATIONS, so that every registered pack still passes the registry's contract. Override it in PythonPack with the two new readers, which read the syntax tree with ast the way PythonCodeItemScanner (hscaffold.extension.pack.python.code.item.scanner) does and never import the scanned code. GenericPack and TypeScriptPack keep the base, so they see no change (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). A pack imports only the engine's models and interfaces, never another pack. Follow AGENT.md: one class per file, ClassVar constants, Google docstrings, loggers that store themselves, lazy logs, a WARNING for unparseable source, and the TICKET.md assumptions for which Python constructs count as models and migrations.

Interface (the tests and the code meet on it): hscaffold.extension.pack.pack.LanguagePack gets a new optional operation, not abstract and not in OPERATIONS:
- def code_models(self, path: str, source: str) -> List[CodeModel]: the models and migrations of one source file, [] in the base. GenericPack and TypeScriptPack do not override it.
hscaffold.extension.pack.python.python.PythonPack overrides it:
- def code_models(self, path: str, source: str) -> List[CodeModel]: [] for a path not ending in .py, else PythonModelReader().models(path, source) + PythonMigrationReader().columns(path, source)

hscaffold.extension.pack.python.code.model.model: class PythonModelReader
- BASES: ClassVar[Tuple[str, ...]] = ("BaseModel", "SQLModel", "DeclarativeBase", "Base")
- DECORATORS: ClassVar[Tuple[str, ...]] = ("dataclass",)
- COLUMN_CALLS: ClassVar[Tuple[str, ...]] = ("Column", "mapped_column")
- def __init__(self, logger: Optional[Logger] = None) -> None
- def models(self, path: str, source: str) -> List[CodeModel]: reads the syntax tree with ast, never importing or running the code. Each class whose base's last name is in BASES, or whose decorator's last name is in DECORATORS, gives CodeModel(kind=CodeModelKind.MODEL, name=&lt;class name>, file=path, line=&lt;class line>, fields=...). The fields are the class-level annotated names, leaving out ClassVar annotations and names that start with an underscore, plus the names assigned a call whose last name is in COLUMN_CALLS, in source order and distinct. A SyntaxError or ValueError gives [] and a warning, never a raise.

hscaffold.extension.pack.python.code.migration.migration: class PythonMigrationReader
- ADD_COLUMN: ClassVar[str] = "add_column"
- CREATE_TABLE: ClassVar[str] = "create_table"
- COLUMN: ClassVar[str] = "Column"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def columns(self, path: str, source: str) -> List[CodeModel]: each call whose last name is ADD_COLUMN, with a string table name first, gives CodeModel(kind=CodeModelKind.MIGRATION, name=&lt;table>, file=path, line=&lt;call line>, fields=[&lt;first string argument of its Column call>]). Each CREATE_TABLE call gives the first string argument of every Column call among its arguments. Unparseable source gives [] and a warning, never a raise.

Models, written by another task: CodeModel in hscaffold.model.extension.pack.code.model.model (kind: CodeModelKind, name: str, file: str, line: int >= 1, fields: List[str] distinct) and CodeModelKind(StrEnum) in hscaffold.model.extension.pack.code.model.enums (MIGRATION = "migration", MODEL = "model").

### <a id="k10"></a>K10: The storage gate, the data model errors and the resume order

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K08](#k08) | [K11](#k11), [K14](#k14), [K16](#k16), [K12](#k12), [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/data/__init__.py`
- `src/hscaffold/module/spec/data/model/__init__.py`
- `src/hscaffold/module/spec/data/model/exception/__init__.py`
- `src/hscaffold/module/spec/data/model/exception/data_model_errors.py`
- `src/hscaffold/module/spec/data/model/gate/__init__.py`
- `src/hscaffold/module/spec/data/model/gate/gate.py`
- `src/hscaffold/module/setup/interview/mode/resume/resume.py`

**Done when:** uv run pytest tests/module/spec/data/model/gate tests/module/spec/data/model/exception tests/module/setup/interview -n 2 passes, and uv run pytest tests/convention -n 2 passes.

**Brief:**

Implement BR-F11-09 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md): the storage topics TT-34 and TT-35 wait until the person confirms that the personas and the entities are complete. The person can lift the gate and is never refused. Also implement error flow 1 of UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md): say what is missing. Write the SEDataModelError family modelled on hscaffold.module.spec.clarification.exception, under SESpecError (hscaffold.module.spec.exception), each error with its EXIT_CODE. Write StorageGate, building the gate answer as an InterviewAnswer and the new record by revalidation, as AnswerRecorder (hscaffold.module.setup.interview.answer.recorder) does. It never changes FT-06 or FT-11, because the agent and the gate never change a persona or an entity. Wire it into InterviewResume: next_topic skips the held storage topics, and resume() prints STORAGE_WAITING with the missing parts. A record without FT-06 or FT-11 keeps today's order (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Follow AGENT.md: an ERROR log just before each raise, lazy logs, the message-lines rule, and Google docstrings with Raises.

Interface (the tests and the code meet on it): hscaffold.module.spec.data.model.exception re-exports, through a sorted __all__, the classes of exception/data_model_errors.py:
- class SEDataModelError(SESpecError), with SESpecError from hscaffold.module.spec.exception: the base of the family
- class SEDataModelAgentFailed(SEDataModelError)
- class SEDataModelNotConfirmed(SEDataModelError)
- class SEDataModelPageRefused(SEDataModelError)
Each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums) and is raised as Cls(message: str, action: str), like the other SESpecError subclasses.

hscaffold.module.spec.data.model.gate.gate: class StorageGate
- PERSONAS_TOPIC: ClassVar[str] = "FT-06"
- ENTITIES_TOPIC: ClassVar[str] = "FT-11"
- STORAGE_TOPICS: ClassVar[Tuple[str, ...]] = ("TT-34", "TT-35")
- QUESTION: ClassVar[str] = "Are the personas and the entities complete?"
- COMPLETE_OPTION: ClassVar[str] = "complete"
- NOW_OPTION: ClassVar[str] = "ask-storage-now"
- CONFIRMATION: ClassVar[str] = "confirmation"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def state(self, record: InterviewRecord) -> StorageGateState
- def missing(self, record: InterviewRecord) -> List[str]
- def holds(self, record: InterviewRecord, topic_id: str) -> bool
- def confirm(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord
- def lift(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord
Semantics:
- A gate answer is an InterviewAnswer of the TT-35 topic (STORAGE_TOPICS[-1]): state answered, question QUESTION, option COMPLETE_OPTION or NOW_OPTION, given_by person, on the date given, and id "TT-35.&lt;n>", where n is one more than the highest n of that topic. The topic's state is left as it is, and FT-06 and FT-11 are never changed.
- state: NOT_APPLICABLE when the record has no FT-06 or no FT-11 topic, or both are not-applicable. LIFTED when the latest gate answer chose NOW_OPTION. OPEN when FT-06 and FT-11 are answered and the latest gate answer chose COMPLETE_OPTION. WAITING otherwise.
- missing: [] unless the state is WAITING. Then, in that order, the ids among FT-06 and FT-11 that are not answered, or [CONFIRMATION] when both are answered.
- holds: True only for a topic id of STORAGE_TOPICS while the state is WAITING.
- confirm raises SEDataModelNotConfirmed, naming the missing topics, when FT-06 or FT-11 is not answered or the record has no TT-35 topic.
- lift never raises, and returns the record unchanged when it has no TT-35 topic.
Imports: InterviewRecord from hscaffold.model.module.setup.interview.record.record, InterviewTopic from hscaffold.model.module.setup.interview.record.topic.topic, InterviewAnswer from hscaffold.model.module.setup.interview.answer.answer, AnswerState from hscaffold.model.module.setup.interview.answer.enums, TopicState from hscaffold.model.module.setup.interview.record.topic.enums, StorageGateState from hscaffold.model.module.spec.data.model.enums.

Wiring in hscaffold.module.setup.interview.mode.resume.resume.InterviewResume (every signature unchanged):
- def next_topic(self, record: InterviewRecord) -> Optional[InterviewTopic] skips every topic for which StorageGate().holds(record, topic.id) is True, and next_question follows it.
- New STORAGE_WAITING: ClassVar[str] = "The storage topics wait until the personas and the entities are confirmed complete: {missing}.", printed by resume(), with the missing parts joined by ", ", while the gate is WAITING and a STORAGE_TOPICS topic is pending, in progress or to review.

### <a id="k11"></a>K11: The data model agent contract, the drafting and the record

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K08](#k08), [K10](#k10) | [K12](#k12), [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/data/model/agent/__init__.py`
- `src/hscaffold/module/spec/data/model/agent/agent.py`
- `src/hscaffold/module/spec/data/model/draft/__init__.py`
- `src/hscaffold/module/spec/data/model/draft/draft.py`
- `src/hscaffold/module/spec/data/model/record/__init__.py`
- `src/hscaffold/module/spec/data/model/record/record.py`

**Done when:** uv run pytest tests/module/spec/data/model/draft tests/module/spec/data/model/record -n 2 passes, and uv run pytest tests/convention -n 2 passes.

**Brief:**

Implement steps 1 to 3 and 7 of UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md) under BR-F11-09 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md) and BR-F11-03. Step 1: the draft is made only once the personas and entities are confirmed complete, and otherwise the missing part is named. Steps 2 and 3: one agent call drafts the fields, relations, states and invariants, and a new entity is only a proposal. Step 7: the approved entities become TT-35 answers of the record. DataModelAgent is the abstract contract the headless agent and the tests' stand-ins implement, modelled on ProposalAgent (hscaffold.module.setup.interview.facilitation.agent.agent). DataModelDrafting never changes the record passed in: the agent drafts and never decides, and never changes a persona or an entity. DataModelRecord builds the answers and revalidates the record the way AnswerRecorder (hscaffold.module.setup.interview.answer.recorder) does. Follow AGENT.md: async methods after the sync ones in each banner section, ERROR logs before raises, lazy logs, and Google docstrings.

Interface (the tests and the code meet on it): hscaffold.module.spec.data.model.agent.agent: class DataModelAgent(ABC)
- def __init__(self, logger: Optional[Logger] = None) -> None
- @abstractmethod async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft: draft the entities from the confirmed personas, entities, use cases and business rules of the record. With given, the person's own model, it only checks that model and lists the gaps in each entity's questions. Raises SEDataModelAgentFailed when the AI tool call fails.

hscaffold.module.spec.data.model.draft.draft: class DataModelDrafting
- def __init__(self, agent: DataModelAgent, gate: Optional[StorageGate] = None, logger: Optional[Logger] = None) -> None
- def known(self, record: InterviewRecord, name: str) -> bool: True when name appears, ignoring case, as whole words in the text of an answered answer of the FT-11 topic
- async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft: raises SEDataModelNotConfirmed unless gate.state(record) is StorageGateState.OPEN, its message naming gate.missing(record), or FT-06 and FT-11 when that list is empty. Otherwise it calls agent.draft(record, given) once, lets SEDataModelAgentFailed through, and returns the draft with each entity's known set by known(). It never changes the record.

hscaffold.module.spec.data.model.record.record: class DataModelRecord
- TOPIC: ClassVar[str] = "TT-35"
- QUESTION: ClassVar[str] = "Approve the data model entity {name}?"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def text(self, entity: DataEntity) -> str: "&lt;name>: " followed by its fields as name type, its relations, its states and its invariants, on one line
- def name_of(self, text: str) -> Optional[str]: the text before the first ": ", or None
- def write(self, record: InterviewRecord, entities: Sequence[DataEntity], person: str, on: date) -> InterviewRecord: adds one InterviewAnswer per entity to the TT-35 topic: state answered, question QUESTION.format(name=entity.name), answer text(entity), given_by person, on the date given, id "TT-35.&lt;n>" continuing the topic's numbering. Every other topic is unchanged. Raises SEDataModelNotConfirmed when the record has no TT-35 topic.
- def entities(self, record: InterviewRecord) -> List[str]: the names of the answered TT-35 answers written by write, in order and distinct

Also used, defined by other tasks: StorageGate (hscaffold.module.spec.data.model.gate.gate) with state(record) -> StorageGateState and missing(record) -> List[str]. Its gate answer is an answered TT-35 answer with question StorageGate.QUESTION and option StorageGate.COMPLETE_OPTION ("complete"). Also used: SEDataModelNotConfirmed and SEDataModelAgentFailed from hscaffold.module.spec.data.model.exception; DataEntity from hscaffold.model.module.spec.data.model.entity.entity; DataModelDraft from hscaffold.model.module.spec.data.model.draft.draft; StorageGateState from hscaffold.model.module.spec.data.model.enums; InterviewRecord from hscaffold.model.module.setup.interview.record.record.

### <a id="k14"></a>K14: The data model check: pages against each other and the code against the pages

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/data/model/table/__init__.py`
- `src/hscaffold/module/spec/data/model/table/table.py`
- `src/hscaffold/module/spec/data/model/code/__init__.py`
- `src/hscaffold/module/spec/data/model/code/code.py`
- `src/hscaffold/module/spec/data/model/check/__init__.py`
- `src/hscaffold/module/spec/data/model/check/check.py`
- `src/hscaffold/module/spec/data/model/selection/__init__.py`
- `src/hscaffold/module/spec/data/model/selection/selection.py`

**Done when:** uv run pytest tests/module/spec/data/model/check tests/module/spec/data/model/table tests/module/spec/data/model/code tests/module/spec/data/model/selection tests/module/spec/check -n 2 passes, and uv run pytest tests/convention -n 2 passes.

**Brief:**

Implement BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md) as a semantic check under BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). It checks the data model pages against each other and the code's models and migrations, read by each language pack (REQ-T02-01, docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), against them. Each finding only asks, through SpecClarification, as a warning when there is no terminal, and never changes the exit code. A project with no entity page is not asked and its code is not scanned (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Model DataModelCheck on GlossaryCheck (hscaffold.module.spec.glossary.check.check): subclass SemanticCheck, build findings with _clarification, empty notices on each call, and never raise. Check that ENTITY_KIND equals the kind code SpecKindCatalog gives the entity pages (E-F&lt;n>-NN). DataModelSelection chooses the data model check for the changed entity pages only, which is acceptance criterion 7 of TICKET.md. Do not change hscaffold.module.spec.check.check: its folder's README is held by ticket T3.11 (see the assumptions). Follow AGENT.md: one class per file, lazy logs, never log page text, and Google docstrings.

Interface (the tests and the code meet on it): hscaffold.module.spec.data.model.table.table: class EntityTable
- FIELDS_HEADING: ClassVar[str] = "Fields"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def name(self, document: SpecDocument) -> str: the text of the page's first level-1 heading after its icon and its ID, such as "# &lt;icon> E-F1-01 Harness configuration" giving "Harness configuration"
- def heading_line(self, document: SpecDocument) -> int: the line, from 1, of the level-2 heading whose text ends with FIELDS_HEADING, else 1
- def fields(self, document: SpecDocument) -> List[Tuple[int, DataField]]: one (line, DataField) per row of the first Markdown table under that heading, the header and separator rows left out. Column 1 is the name, backticks stripped. Column 2 is the type. Column 3 is required ("no" gives False, anything else True). Column 4 is the rule, None when empty or "-". A row that DataField refuses is skipped.

hscaffold.module.spec.data.model.code.code: class DataModelCode
- SKIPPED: ClassVar[Tuple[str, ...]] = (".git", ".venv", "node_modules")
- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
- def models(self, packs: Sequence[LanguagePack]) -> List[CodeModel]: walks root in sorted order, skipping the folders of SKIPPED and every hidden folder. For each pack and each file whose suffix is in pack.describe().extensions, it reads the file as UTF-8, skipping an unreadable or undecodable one with a warning, and calls pack.code_models(&lt;path relative to root, POSIX>, text). The result is sorted by file, then line.

hscaffold.module.spec.data.model.check.check: class DataModelCheck(SemanticCheck), with SemanticCheck from hscaffold.module.spec.check.semantic.semantic
- NAME: ClassVar[ClarificationCheck] = ClarificationCheck.DATA_MODEL
- ENTITY_KIND: ClassVar[str] = "E" (the kind code of the entity pages)
- def __init__(self, root: Path, packs: Optional[Sequence[LanguagePack]] = None, pages: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None
- def entity_pages(self, tree: SpecTree) -> List[SpecDocument]: the pages whose tree.kind_of(document).code is ENTITY_KIND, sorted by relative path, after the tree's pages are added
- def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]: empties notices first. With no entity page, it returns [] and scans no code. (a) When one field name, equal ignoring case, has two types, compared stripped and ignoring case, on two entity pages, it gives one finding per name and type pair on the field's line of the later page. The finding names both pages, with options ["Use &lt;type1> as on &lt;page1>", "Use &lt;type2> as on &lt;page2>"]. (b) For each CodeModel of DataModelCode(root).models(packs) whose name matches an entity page's EntityTable.name, compared lower-case on letters and digits only, or after removing a trailing s from the code name, every field the page's Fields table lacks gives one finding on heading_line. The finding text is "&lt;file> line &lt;line> gives &lt;name> the field &lt;field>, which &lt;page> does not list." and the options are ["Add &lt;field> to &lt;page>", "Keep &lt;page> as it is and say why"]. With packs None, it uses PackSet().packs(config) (hscaffold.module.setup.generation.pack.set). With pages given, it keeps only the findings on those relative pages, or the conflicts with one of their two pages among them. It never writes a page and never raises (BR-F4-08).

hscaffold.module.spec.data.model.selection.selection: class DataModelSelection
- PAGE_PATTERN: ClassVar[str] = r"(^|/)data/e-[^/]+\.md$"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def pages(self, changed: Sequence[str], folder: str) -> List[str]: the changed paths below folder that match PAGE_PATTERN, relative to folder, sorted and distinct
- def check(self, root: Path, changed: Sequence[str], folder: str, packs: Optional[Sequence[LanguagePack]] = None) -> Optional[DataModelCheck]: None when pages() is empty, else DataModelCheck(root, packs, pages)

Used, defined by other tasks: LanguagePack.code_models(path: str, source: str) -> List[CodeModel] (hscaffold.extension.pack.pack); CodeModel and CodeModelKind (hscaffold.model.extension.pack.code.model); DataField (hscaffold.model.module.spec.data.model.field.field); ClarificationCheck and ClarificationFinding (hscaffold.model.module.spec.clarification); SpecTree and SpecDocument (hscaffold.module.spec.tree).

### <a id="k16"></a>K16: Update the READMEs of the pack, setup and model folders the ticket changes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K08](#k08), [K09](#k09), [K10](#k10) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/README.md`
- `src/hscaffold/extension/pack/python/README.md`
- `src/hscaffold/module/setup/README.md`
- `src/hscaffold/model/README.md`

**Done when:** python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack prints nothing, and so does each of python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/python, --folder src/hscaffold/module/setup and --folder src/hscaffold/model.

**Brief:**

Update the README.md of each folder whose code the ticket changes, following TKT-29 (docs/harness/rules/tkt-29.md) and the readme skill (.claude/skills/readme/), keeping each one's shape and never touching a .graphify folder. In src/hscaffold/extension/pack/README.md, add the optional operation LanguagePack.code_models: why it exists (BR-F4-12, docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md, and REQ-T02-01, docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), that it is not in OPERATIONS, and that it returns [] by default. In src/hscaffold/extension/pack/python/README.md, add PythonModelReader and PythonMigrationReader: what counts as a model and as a migration, and that the code is read and never run. In src/hscaffold/module/setup/README.md, add that the resume order holds TT-34 and TT-35 until the personas and entities are confirmed complete, or the gate is lifted (BR-F11-09, docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md). In src/hscaffold/model/README.md, add the code model package hscaffold.model.extension.pack.code.model and the data model package hscaffold.model.module.spec.data.model wherever the README lists the model packages. Read the code of K08 to K10 for the facts.

### <a id="k12"></a>K12: The entity review, the entity pages and the headless agent

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K04](#k04), [K08](#k08), [K10](#k10), [K11](#k11) | [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/data/model/review/__init__.py`
- `src/hscaffold/module/spec/data/model/review/review.py`
- `src/hscaffold/module/spec/data/model/page/__init__.py`
- `src/hscaffold/module/spec/data/model/page/page.py`
- `src/hscaffold/module/spec/data/model/agent/headless/__init__.py`
- `src/hscaffold/module/spec/data/model/agent/headless/headless.py`

**Done when:** uv run pytest tests/module/spec/data/model/review tests/module/spec/data/model/page tests/module/spec/data/model/agent -n 2 passes, and uv run pytest tests/convention -n 2 passes.

**Brief:**

Implement steps 3 to 5 and 7 of UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md). The draft is shown entity by entity on the question screen S-F11-01, with the recommended option first (BR-F11-04). The person approves, changes or rejects each entity, and an approved entity is the person's answer (BR-F11-03). An entity the record does not name is shown as a proposal to add, and it is never written unless approved (error flow 3). Approved entities become entity pages through the page creation of P3, SpecPageCreation (hscaffold.module.spec.page.creation). The headless agent drives the AI coding tool through AgentRunFactory as HeadlessProposalAgent (hscaffold.module.setup.interview.facilitation.agent.headless.headless) does, one call per draft (UC-F11-09, non-functional notes). Its brief is assembled in Python from ClassVar sentences, because conf/ and its README are held by other tickets (see the assumptions). Never log the text of an answer, a page or the agent's output, only counts and paths. Follow AGENT.md: ERROR logs before raises, keep each cause with raise ... from error, async methods after the sync ones, and Google docstrings. BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md) is the reason the pages carry typed Fields tables.

Interface (the tests and the code meet on it): hscaffold.module.spec.data.model.review.review: class DataModelReview
- APPROVE_KEY: ClassVar[str] = "a"
- CHANGE_KEY: ClassVar[str] = "c"
- REJECT_KEY: ClassVar[str] = "r"
- CHOICE_QUESTION: ClassVar[str] = "Approve, change or reject this entity"
- PROPOSAL_TEXT: ClassVar[str] = "{name} is not in the record: approve it to add it."
- ANSWER_FROM: ClassVar[str] = "a terminal"
- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
- def show(self, entity: DataEntity, number: int, count: int) -> None: prints the entity's name, fields with their types, relations, states, invariants and questions, and PROPOSAL_TEXT for an entity whose known is False
- def verdicts(self, draft: DataModelDraft) -> List[EntityVerdict]: for each entity in turn, show() it, then ask ChoicePrompt(console, CHOICE_QUESTION, ANSWER_FROM, choices, default=choices[0]).ask(). The choices are [APPROVE_KEY, CHANGE_KEY, REJECT_KEY] for a known entity and [REJECT_KEY, APPROVE_KEY, CHANGE_KEY] for an unknown one. SETerminalNonInteractiveError is let through.
- def approved(self, draft: DataModelDraft, verdicts: Sequence[EntityVerdict]) -> DataModelDraft: the entities whose verdict is APPROVED, in order

hscaffold.module.spec.data.model.page.page: class DataModelPages
- KIND: ClassVar[str] = "E" (the kind code of the entity pages, E-F&lt;n>-NN)
- FIELDS_HEADING: ClassVar[str] = "Fields"
- RELATIONS_HEADING: ClassVar[str] = "Relations"
- LIFECYCLE_HEADING: ClassVar[str] = "Lifecycle"
- def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, creation: Optional[SpecPageCreation] = None, logger: Optional[Logger] = None) -> None
- def sections(self, entity: DataEntity) -> Dict[str, List[str]]: the body lines of each heading. FIELDS_HEADING holds a table "| Field | Type | Required | Rule |" with one row per field. RELATIONS_HEADING holds "- &lt;target>: &lt;description>" lines. LIFECYCLE_HEADING holds the states, then the invariants as bullets. A section with nothing to show holds "None."
- def write(self, entities: Sequence[DataEntity], owner: str) -> List[str]: writes nothing and returns [] for no entity. Otherwise it creates the pages with creation.create_all([SpecPageRequest(kind=KIND, owner=owner, title=entity.name), ...]), replaces the placeholder of each section whose heading ends with a key of sections() by its lines, and returns the pages' paths relative to the project root, in entity order. Raises SEDataModelPageRefused, keeping the cause, when the creation raises an SESpecError.

hscaffold.module.spec.data.model.agent.headless.headless: class HeadlessDataModelAgent(DataModelAgent)
- TIMEOUT_S: ClassVar[int] = 600
- ENTITIES_KEY: ClassVar[str] = "entities"
- def __init__(self, root: Path, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None
- def brief(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> str: lists the answered answers of FT-06 (personas), FT-11 (entities) and the other answered topics of the functional part. It asks, as one JSON object {"entities": [...]} in DataModelDraft's shape, for each entity's fields with types, relations, states, invariants and questions. It says never to add or change a persona or an entity, and to name a new entity only as a proposal. With given, it asks only to check that model and list the gaps as questions.
- def read(self, text: str) -> DataModelDraft: the last JSON object of text that holds ENTITIES_KEY, validated as DataModelDraft. Raises SEDataModelAgentFailed, keeping the cause, when there is none or it is invalid.
- async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft: runs one agent through AgentRunFactory and AgentRequest, as HeadlessProposalAgent of hscaffold.module.setup.interview.facilitation.agent.headless.headless does, then calls read(). Raises SEDataModelAgentFailed when the run fails (SEAgentRunError) or the output is unreadable.

Base class, written by another task: hscaffold.module.spec.data.model.agent.agent.DataModelAgent(ABC), with __init__(self, logger: Optional[Logger] = None) and the abstract async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft.
Imports: EntityVerdict from hscaffold.model.module.spec.data.model.enums; DataEntity from hscaffold.model.module.spec.data.model.entity.entity; DataModelDraft from hscaffold.model.module.spec.data.model.draft.draft; SEDataModelAgentFailed and SEDataModelPageRefused from hscaffold.module.spec.data.model.exception; SpecPageCreation from hscaffold.module.spec.page.creation; SpecPageRequest from hscaffold.model.module.spec.page.request; ScopeRoots from hscaffold.model.module.lifecycle.root.roots; ChoicePrompt from hscaffold.core.terminal.prompt.choice.choice; TerminalConsole from hscaffold.core.terminal.output.console.console; AiToolAdapter from hscaffold.extension.adapter.ai.tool.

### <a id="k13"></a>K13: The data model flow from the confirmation to the approved pages

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K05](#k05), [K10](#k10), [K11](#k11), [K12](#k12) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/data/model/model.py`
- `docs/technical/interfaces/language-pack.md`

**Done when:** uv run pytest tests/module/spec/data/model -n 2 passes, and uv run pytest tests/convention -n 2 passes.

**Brief:**

Write DataModelFlow, which joins the steps of UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md) under BR-F11-09 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md): ask whether the personas and entities are complete (recommended option first, and "ask storage now" is never refused), draft, review entity by entity, redraft a changed entity once, record the approved entities in INTERVIEW.md, and write their pages. Nothing is written before the person approves, and nothing at all on an error flow. Use the classes of K10, K11 and K12 as their interfaces state, and read and write INTERVIEW.md with InterviewRecordFile (hscaffold.module.setup.interview.record.record), as InterviewResume does. The flow is not wired to a command: src/hscaffold/command/ is held by tickets T3.11 and T6.09 (see the assumptions). Follow AGENT.md: Google docstrings with Raises, an INFO log of what was done, never logging an answer's text, and async methods after the sync ones.

Interface (the tests and the code meet on it): hscaffold.module.spec.data.model.model: class DataModelFlow
- CONFIRM_KEYS: ClassVar[Tuple[str, ...]] = ("c", "n", "w"), standing for complete (StorageGate.confirm), ask storage now (StorageGate.lift) and wait, the first being the default
- NOW_TEXT: ClassVar[str] = "Storage is asked now: answer TT-34 and TT-35 by hand."
- NOTHING_TEXT: ClassVar[str] = "No entity was approved, so nothing was written."
- WROTE_TEXT: ClassVar[str] = "Wrote {path}."
- ANSWER_FROM: ClassVar[str] = "a terminal"
- def __init__(self, roots: ScopeRoots, agent: DataModelAgent, owner: str, person: str, folder: Optional[str] = None, today: Optional[date] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
- async def run(self, given: Optional[DataModelDraft] = None) -> ExitCode
What run does:
1. Reads roots.project / InterviewRecordFile.RECORD_PATH with InterviewRecordFile (hscaffold.module.setup.interview.record.record).
2. When StorageGate().state(record) is WAITING and missing(record) == [StorageGate.CONFIRMATION], it asks StorageGate.QUESTION with ChoicePrompt(console, QUESTION, ANSWER_FROM, list(CONFIRM_KEYS), default=CONFIRM_KEYS[0]). "c" confirms, writes INTERVIEW.md and goes on. "n" lifts the gate, writes INTERVIEW.md, prints NOW_TEXT and returns ExitCode.SUCCESS. "w" returns ExitCode.SUCCESS and writes nothing.
3. Calls DataModelDrafting(agent).draft(record, given). SEDataModelNotConfirmed and SEDataModelAgentFailed are let through, and nothing is written.
4. Calls DataModelReview(console).verdicts(draft). The entities marked CHANGED are redrafted once with agent.draft(record, given=&lt;the draft of those entities>) and asked again, and a second CHANGED counts as REJECTED.
5. With no APPROVED entity, prints NOTHING_TEXT and returns ExitCode.SUCCESS, writing nothing.
6. Otherwise, writes DataModelRecord().write(record, approved, person, today) to INTERVIEW.md, then DataModelPages(roots, folder).write(approved, owner), printing WROTE_TEXT for each page, and returns ExitCode.SUCCESS.
Raises SEDataModelNotConfirmed, SEDataModelAgentFailed, SEDataModelPageRefused and SETerminalNonInteractiveError.

Used, defined by other tasks:
- DataModelAgent(ABC) in hscaffold.module.spec.data.model.agent.agent, with the abstract async draft(self, record, given=None) -> DataModelDraft
- StorageGate in hscaffold.module.spec.data.model.gate.gate: QUESTION, CONFIRMATION, state, missing, confirm(record, person, on), lift(record, person, on)
- DataModelDrafting in hscaffold.module.spec.data.model.draft.draft
- DataModelReview in hscaffold.module.spec.data.model.review.review, with verdicts(draft) -> List[EntityVerdict] and approved(draft, verdicts) -> DataModelDraft, its keys a, c and r
- DataModelRecord in hscaffold.module.spec.data.model.record.record, with write(record, entities, person, on) and entities(record)
- DataModelPages in hscaffold.module.spec.data.model.page.page, with write(entities, owner) -> List[str]
- exceptions from hscaffold.module.spec.data.model.exception
- models DataEntity, DataModelDraft and EntityVerdict from hscaffold.model.module.spec.data.model

### <a id="k15"></a>K15: READMEs of the two new data model packages

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K08](#k08), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/data/model/README.md`
- `src/hscaffold/model/module/spec/data/model/README.md`

**Done when:** python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec/data/model prints nothing, and so does python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec/data/model.

**Brief:**

Write the README.md of the two new packages, following TKT-29 (docs/harness/rules/tkt-29.md) and the readme skill (.claude/skills/readme/): the root README's header, the sections in order, prose on how it works, and a Mermaid diagram. Write "> No code graph: graphs are drawn when the phase ends (TKT-29)." in place of a graph, and never create or draw a .graphify folder. src/hscaffold/module/spec/data/model/README.md explains three things. First, the storage gate of BR-F11-09 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md). Second, the flow of UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md): confirmation, agent draft, review, record and pages. Third, the data model check of BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md) under BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md): it asks only, never changes the exit code, and gives no question to a project without entity pages (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). src/hscaffold/model/module/spec/data/model/README.md lists each model, field, default and exception, in the shape of the other model READMEs. Read the code of K08 to K14 for the facts and state nothing it does not do. The parent READMEs, src/hscaffold/module/spec/README.md and src/hscaffold/model/module/spec/README.md, are held by ticket T3.11 and are not changed here.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the data model and code model Pydantic models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/spec/data/model/test_enums.py",
      "tests/model/module/spec/data/model/field/test_field.py",
      "tests/model/module/spec/data/model/relation/test_relation.py",
      "tests/model/module/spec/data/model/entity/test_entity.py",
      "tests/model/module/spec/data/model/draft/test_draft.py",
      "tests/model/extension/pack/code/model/test_model.py",
      "tests/model/extension/pack/code/model/test_enums.py"
    ],
    "brief": "Write the tests of the Pydantic models that hold a drafted data model and the models a language pack reads from the code. The specification pages are UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md), for entities with their fields and types, relations, states, invariants and open questions, and BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md), for the code's models and migrations. The models follow D37 and the layout of docs/specs/03-technical/repository-layout.md. Every model gets one Test<Model> class with the six tests AGENT.md asks for: test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys and test_round_trip (dump by alias, then validate again). Also test the duplicate checks across fields (DataEntity's duplicate field names, DataModelDraft's duplicate entity names, CodeModel's repeated field names) and the lookups entity(name) and field(name), which ignore case. Each enums.py gets a TestEnums class in its test_enums.py that checks the members and their kebab-case values. Assert the specific exception classes, imported from each exception package. No __init__.py in tests/, and no mocks. The interface field holds the exact module paths and names.\n\nInterface (the tests and the code meet on it): Pydantic models (D37). Each is a BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True). Every field has a Field(description=...) and a validate_<field> validator (mode=\"before\") that raises its own exception. None becomes the field's default. Strings are stripped and an empty one is refused. A list must be a list, and each of its string items is stripped and non-empty, else the list's Invalid exception is raised. A bool field refuses anything but a bool, and an int field refuses a bool. Every exception package re-exports its grouped file through a sorted __all__. SEInvalidModelException comes from hscaffold.core.exception.\n\nhscaffold.model.module.spec.data.model.enums\n- @unique class EntityVerdict(StrEnum): APPROVED = \"approved\", CHANGED = \"changed\", REJECTED = \"rejected\"\n- @unique class StorageGateState(StrEnum): LIFTED = \"lifted\", NOT_APPLICABLE = \"not-applicable\", OPEN = \"open\", WAITING = \"waiting\"\n\nhscaffold.model.module.spec.data.model.field.field: class DataField(BaseModel)\n- name: str (required)\n- type: str (required)\n- required: bool = True\n- rule: Optional[str] = None\nhscaffold.model.module.spec.data.model.field.exception (file field/exception/data_field_exceptions.py): SEInvalidDataFieldException(SEInvalidModelException); SEDataFieldInvalidName, SEDataFieldInvalidRequired, SEDataFieldInvalidRule, SEDataFieldInvalidType, each a subclass of SEInvalidDataFieldException\n\nhscaffold.model.module.spec.data.model.relation.relation: class DataRelation(BaseModel)\n- target: str (required, the name of the entity it refers to)\n- description: Optional[str] = None\nhscaffold.model.module.spec.data.model.relation.exception (relation/exception/data_relation_exceptions.py): SEInvalidDataRelationException(SEInvalidModelException); SEDataRelationInvalidDescription, SEDataRelationInvalidTarget\n\nhscaffold.model.module.spec.data.model.entity.entity: class DataEntity(BaseModel)\n- name: str (required)\n- fields: List[DataField] = []\n- relations: List[DataRelation] = []\n- states: List[str] = []\n- invariants: List[str] = []\n- questions: List[str] = []\n- known: bool = True (False for an entity the record does not name, a proposal to add)\n- @model_validator(mode=\"after\") validate_unique_fields: two fields whose names are equal ignoring case raise SEDataEntityDuplicateField\n- def field(self, name: str) -> Optional[DataField]: the field whose name equals name ignoring case, else None\nhscaffold.model.module.spec.data.model.entity.exception (entity/exception/data_entity_exceptions.py): SEInvalidDataEntityException(SEInvalidModelException); SEDataEntityDuplicateField, SEDataEntityInvalidFields, SEDataEntityInvalidInvariants, SEDataEntityInvalidKnown, SEDataEntityInvalidName, SEDataEntityInvalidQuestions, SEDataEntityInvalidRelations, SEDataEntityInvalidStates\n\nhscaffold.model.module.spec.data.model.draft.draft: class DataModelDraft(BaseModel)\n- entities: List[DataEntity] = []\n- @model_validator(mode=\"after\") validate_unique_entities: two entities whose names are equal ignoring case raise SEDataModelDraftDuplicateEntity\n- def entity(self, name: str) -> Optional[DataEntity]: the entity whose name equals name ignoring case, else None\nhscaffold.model.module.spec.data.model.draft.exception (draft/exception/data_model_draft_exceptions.py): SEInvalidDataModelDraftException(SEInvalidModelException); SEDataModelDraftDuplicateEntity, SEDataModelDraftInvalidEntities\n\nhscaffold.model.extension.pack.code.model.enums\n- @unique class CodeModelKind(StrEnum): MIGRATION = \"migration\", MODEL = \"model\"\nhscaffold.model.extension.pack.code.model.model: class CodeModel(BaseModel)\n- LINE_MIN: ClassVar[int] = 1\n- kind: CodeModelKind (required)\n- name: str (required: the class name, or the table name of a migration)\n- file: str (required: the relative POSIX path)\n- line: int (required, >= LINE_MIN, a bool refused)\n- fields: List[str] = [] (stripped, non-empty, distinct; a repeated name raises SECodeModelInvalidFields)\nhscaffold.model.extension.pack.code.model.exception (code/model/exception/code_model_exceptions.py): SEInvalidCodeModelException(SEInvalidModelException); SECodeModelInvalidFields, SECodeModelInvalidFile, SECodeModelInvalidKind, SECodeModelInvalidLine, SECodeModelInvalidName",
    "done_when": "uv run pytest tests/model/module/spec/data/model tests/model/extension/pack/code/model -n 2 collects every test, and they fail only because the modules do not exist yet (ImportError). uv run ruff check on these files prints nothing.",
    "interface": "Pydantic models (D37). Each is a BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True). Every field has a Field(description=...) and a validate_<field> validator (mode=\"before\") that raises its own exception. None becomes the field's default. Strings are stripped and an empty one is refused. A list must be a list, and each of its string items is stripped and non-empty, else the list's Invalid exception is raised. A bool field refuses anything but a bool, and an int field refuses a bool. Every exception package re-exports its grouped file through a sorted __all__. SEInvalidModelException comes from hscaffold.core.exception.\n\nhscaffold.model.module.spec.data.model.enums\n- @unique class EntityVerdict(StrEnum): APPROVED = \"approved\", CHANGED = \"changed\", REJECTED = \"rejected\"\n- @unique class StorageGateState(StrEnum): LIFTED = \"lifted\", NOT_APPLICABLE = \"not-applicable\", OPEN = \"open\", WAITING = \"waiting\"\n\nhscaffold.model.module.spec.data.model.field.field: class DataField(BaseModel)\n- name: str (required)\n- type: str (required)\n- required: bool = True\n- rule: Optional[str] = None\nhscaffold.model.module.spec.data.model.field.exception (file field/exception/data_field_exceptions.py): SEInvalidDataFieldException(SEInvalidModelException); SEDataFieldInvalidName, SEDataFieldInvalidRequired, SEDataFieldInvalidRule, SEDataFieldInvalidType, each a subclass of SEInvalidDataFieldException\n\nhscaffold.model.module.spec.data.model.relation.relation: class DataRelation(BaseModel)\n- target: str (required, the name of the entity it refers to)\n- description: Optional[str] = None\nhscaffold.model.module.spec.data.model.relation.exception (relation/exception/data_relation_exceptions.py): SEInvalidDataRelationException(SEInvalidModelException); SEDataRelationInvalidDescription, SEDataRelationInvalidTarget\n\nhscaffold.model.module.spec.data.model.entity.entity: class DataEntity(BaseModel)\n- name: str (required)\n- fields: List[DataField] = []\n- relations: List[DataRelation] = []\n- states: List[str] = []\n- invariants: List[str] = []\n- questions: List[str] = []\n- known: bool = True (False for an entity the record does not name, a proposal to add)\n- @model_validator(mode=\"after\") validate_unique_fields: two fields whose names are equal ignoring case raise SEDataEntityDuplicateField\n- def field(self, name: str) -> Optional[DataField]: the field whose name equals name ignoring case, else None\nhscaffold.model.module.spec.data.model.entity.exception (entity/exception/data_entity_exceptions.py): SEInvalidDataEntityException(SEInvalidModelException); SEDataEntityDuplicateField, SEDataEntityInvalidFields, SEDataEntityInvalidInvariants, SEDataEntityInvalidKnown, SEDataEntityInvalidName, SEDataEntityInvalidQuestions, SEDataEntityInvalidRelations, SEDataEntityInvalidStates\n\nhscaffold.model.module.spec.data.model.draft.draft: class DataModelDraft(BaseModel)\n- entities: List[DataEntity] = []\n- @model_validator(mode=\"after\") validate_unique_entities: two entities whose names are equal ignoring case raise SEDataModelDraftDuplicateEntity\n- def entity(self, name: str) -> Optional[DataEntity]: the entity whose name equals name ignoring case, else None\nhscaffold.model.module.spec.data.model.draft.exception (draft/exception/data_model_draft_exceptions.py): SEInvalidDataModelDraftException(SEInvalidModelException); SEDataModelDraftDuplicateEntity, SEDataModelDraftInvalidEntities\n\nhscaffold.model.extension.pack.code.model.enums\n- @unique class CodeModelKind(StrEnum): MIGRATION = \"migration\", MODEL = \"model\"\nhscaffold.model.extension.pack.code.model.model: class CodeModel(BaseModel)\n- LINE_MIN: ClassVar[int] = 1\n- kind: CodeModelKind (required)\n- name: str (required: the class name, or the table name of a migration)\n- file: str (required: the relative POSIX path)\n- line: int (required, >= LINE_MIN, a bool refused)\n- fields: List[str] = [] (stripped, non-empty, distinct; a repeated name raises SECodeModelInvalidFields)\nhscaffold.model.extension.pack.code.model.exception (code/model/exception/code_model_exceptions.py): SEInvalidCodeModelException(SEInvalidModelException); SECodeModelInvalidFields, SECodeModelInvalidFile, SECodeModelInvalidKind, SECodeModelInvalidLine, SECodeModelInvalidName",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the storage gate, its errors and the resume order",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/data/model/gate/test_gate.py",
      "tests/module/spec/data/model/gate/helpers.py",
      "tests/module/spec/data/model/exception/test_data_model_errors.py",
      "tests/module/setup/interview/mode/resume/test_resume.py"
    ],
    "brief": "Write the tests of BR-F11-09 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md): the storage topics TT-34 and TT-35 wait until the person confirms that the personas (FT-06) and the entities (FT-11) are complete. The person can lift the gate with \"ask storage now\" and is never refused. UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md) applies, with error flow 1: say what is missing. Under D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), a record without FT-06 or FT-11 keeps today's order. In gate/helpers.py, build sample InterviewRecord objects from the real models: topics FT-06, FT-11, TT-34 and TT-35 in each state, with answers. Test every row of BR-F11-09's examples table through StorageGate.state, missing, holds, confirm and lift. Test that confirm and lift never change the FT-06 or FT-11 topic (equality before and after). Test that confirm raises SEDataModelNotConfirmed, naming the missing topics, when FT-06 or FT-11 is not answered. In test_data_model_errors.py, test that each error subclasses SEDataModelError and SESpecError, and test its EXIT_CODE. Extend the existing TestInterviewResume class in tests/module/setup/interview/mode/resume/test_resume.py, keeping its tests unchanged: next_topic skips TT-34 and TT-35 while the gate waits, returns them once it is confirmed or lifted, and keeps today's order for a record without FT-06 or FT-11. resume() prints STORAGE_WAITING with the missing parts while the gate holds an unsettled storage topic. Test names are sentences, there are no mocks and no async test.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.data.model.exception re-exports, through a sorted __all__, the classes of exception/data_model_errors.py:\n- class SEDataModelError(SESpecError), with SESpecError from hscaffold.module.spec.exception: the base of the family\n- class SEDataModelAgentFailed(SEDataModelError)\n- class SEDataModelNotConfirmed(SEDataModelError)\n- class SEDataModelPageRefused(SEDataModelError)\nEach has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums) and is raised as Cls(message: str, action: str), like the other SESpecError subclasses.\n\nhscaffold.module.spec.data.model.gate.gate: class StorageGate\n- PERSONAS_TOPIC: ClassVar[str] = \"FT-06\"\n- ENTITIES_TOPIC: ClassVar[str] = \"FT-11\"\n- STORAGE_TOPICS: ClassVar[Tuple[str, ...]] = (\"TT-34\", \"TT-35\")\n- QUESTION: ClassVar[str] = \"Are the personas and the entities complete?\"\n- COMPLETE_OPTION: ClassVar[str] = \"complete\"\n- NOW_OPTION: ClassVar[str] = \"ask-storage-now\"\n- CONFIRMATION: ClassVar[str] = \"confirmation\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def state(self, record: InterviewRecord) -> StorageGateState\n- def missing(self, record: InterviewRecord) -> List[str]\n- def holds(self, record: InterviewRecord, topic_id: str) -> bool\n- def confirm(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord\n- def lift(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord\nSemantics:\n- A gate answer is an InterviewAnswer of the TT-35 topic (STORAGE_TOPICS[-1]): state answered, question QUESTION, option COMPLETE_OPTION or NOW_OPTION, given_by person, on the date given, and id \"TT-35.<n>\", where n is one more than the highest n of that topic. The topic's state is left as it is, and FT-06 and FT-11 are never changed.\n- state: NOT_APPLICABLE when the record has no FT-06 or no FT-11 topic, or both are not-applicable. LIFTED when the latest gate answer chose NOW_OPTION. OPEN when FT-06 and FT-11 are answered and the latest gate answer chose COMPLETE_OPTION. WAITING otherwise.\n- missing: [] unless the state is WAITING. Then, in that order, the ids among FT-06 and FT-11 that are not answered, or [CONFIRMATION] when both are answered.\n- holds: True only for a topic id of STORAGE_TOPICS while the state is WAITING.\n- confirm raises SEDataModelNotConfirmed, naming the missing topics, when FT-06 or FT-11 is not answered or the record has no TT-35 topic.\n- lift never raises, and returns the record unchanged when it has no TT-35 topic.\nImports: InterviewRecord from hscaffold.model.module.setup.interview.record.record, InterviewTopic from hscaffold.model.module.setup.interview.record.topic.topic, InterviewAnswer from hscaffold.model.module.setup.interview.answer.answer, AnswerState from hscaffold.model.module.setup.interview.answer.enums, TopicState from hscaffold.model.module.setup.interview.record.topic.enums, StorageGateState from hscaffold.model.module.spec.data.model.enums.\n\nWiring in hscaffold.module.setup.interview.mode.resume.resume.InterviewResume (every signature unchanged):\n- def next_topic(self, record: InterviewRecord) -> Optional[InterviewTopic] skips every topic for which StorageGate().holds(record, topic.id) is True, and next_question follows it.\n- New STORAGE_WAITING: ClassVar[str] = \"The storage topics wait until the personas and the entities are confirmed complete: {missing}.\", printed by resume(), with the missing parts joined by \", \", while the gate is WAITING and a STORAGE_TOPICS topic is pending, in progress or to review.",
    "done_when": "uv run pytest tests/module/spec/data/model/gate tests/module/spec/data/model/exception tests/module/setup/interview/mode/resume -n 2 collects every test. The new tests fail only on the missing modules or behaviour, and the existing resume tests still pass.",
    "interface": "hscaffold.module.spec.data.model.exception re-exports, through a sorted __all__, the classes of exception/data_model_errors.py:\n- class SEDataModelError(SESpecError), with SESpecError from hscaffold.module.spec.exception: the base of the family\n- class SEDataModelAgentFailed(SEDataModelError)\n- class SEDataModelNotConfirmed(SEDataModelError)\n- class SEDataModelPageRefused(SEDataModelError)\nEach has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums) and is raised as Cls(message: str, action: str), like the other SESpecError subclasses.\n\nhscaffold.module.spec.data.model.gate.gate: class StorageGate\n- PERSONAS_TOPIC: ClassVar[str] = \"FT-06\"\n- ENTITIES_TOPIC: ClassVar[str] = \"FT-11\"\n- STORAGE_TOPICS: ClassVar[Tuple[str, ...]] = (\"TT-34\", \"TT-35\")\n- QUESTION: ClassVar[str] = \"Are the personas and the entities complete?\"\n- COMPLETE_OPTION: ClassVar[str] = \"complete\"\n- NOW_OPTION: ClassVar[str] = \"ask-storage-now\"\n- CONFIRMATION: ClassVar[str] = \"confirmation\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def state(self, record: InterviewRecord) -> StorageGateState\n- def missing(self, record: InterviewRecord) -> List[str]\n- def holds(self, record: InterviewRecord, topic_id: str) -> bool\n- def confirm(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord\n- def lift(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord\nSemantics:\n- A gate answer is an InterviewAnswer of the TT-35 topic (STORAGE_TOPICS[-1]): state answered, question QUESTION, option COMPLETE_OPTION or NOW_OPTION, given_by person, on the date given, and id \"TT-35.<n>\", where n is one more than the highest n of that topic. The topic's state is left as it is, and FT-06 and FT-11 are never changed.\n- state: NOT_APPLICABLE when the record has no FT-06 or no FT-11 topic, or both are not-applicable. LIFTED when the latest gate answer chose NOW_OPTION. OPEN when FT-06 and FT-11 are answered and the latest gate answer chose COMPLETE_OPTION. WAITING otherwise.\n- missing: [] unless the state is WAITING. Then, in that order, the ids among FT-06 and FT-11 that are not answered, or [CONFIRMATION] when both are answered.\n- holds: True only for a topic id of STORAGE_TOPICS while the state is WAITING.\n- confirm raises SEDataModelNotConfirmed, naming the missing topics, when FT-06 or FT-11 is not answered or the record has no TT-35 topic.\n- lift never raises, and returns the record unchanged when it has no TT-35 topic.\nImports: InterviewRecord from hscaffold.model.module.setup.interview.record.record, InterviewTopic from hscaffold.model.module.setup.interview.record.topic.topic, InterviewAnswer from hscaffold.model.module.setup.interview.answer.answer, AnswerState from hscaffold.model.module.setup.interview.answer.enums, TopicState from hscaffold.model.module.setup.interview.record.topic.enums, StorageGateState from hscaffold.model.module.spec.data.model.enums.\n\nWiring in hscaffold.module.setup.interview.mode.resume.resume.InterviewResume (every signature unchanged):\n- def next_topic(self, record: InterviewRecord) -> Optional[InterviewTopic] skips every topic for which StorageGate().holds(record, topic.id) is True, and next_question follows it.\n- New STORAGE_WAITING: ClassVar[str] = \"The storage topics wait until the personas and the entities are confirmed complete: {missing}.\", printed by resume(), with the missing parts joined by \", \", while the gate is WAITING and a STORAGE_TOPICS topic is pending, in progress or to review.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the data model drafting and its record",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/data/model/draft/test_draft.py",
      "tests/module/spec/data/model/draft/stand_in_agent.py",
      "tests/module/spec/data/model/draft/helpers.py",
      "tests/module/spec/data/model/record/test_record.py"
    ],
    "brief": "Write the tests of the drafting step and the record step of UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md), with BR-F11-09 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md) and BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md). TICKET.md acceptance criteria 1 to 3 apply. In draft/stand_in_agent.py, write a real stand-in that subclasses DataModelAgent. It returns a set draft, or raises SEDataModelAgentFailed, and counts its calls. In draft/helpers.py, build sample records whose personas and entities are, or are not, confirmed complete; a confirmed record holds the gate answer StorageGate writes. Test DataModelDrafting: an unconfirmed record raises SEDataModelNotConfirmed naming the missing part, and the agent is not called. A confirmed record gives the agent's entities, each with its fields, relations, states and invariants, in one agent call. An entity the FT-11 answers do not name comes back with known False. A failing agent raises SEDataModelAgentFailed. The record passed in is never changed, so no persona and no entity changes. Test DataModelRecord: write adds one answered TT-35 answer per entity given and changes no other topic. A rejected entity, which is not passed, is not in the record. entities() reads the names back, and a record without a TT-35 topic raises SEDataModelNotConfirmed. Coroutines run through asyncio.run, never an async test. There are no mocks.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.data.model.agent.agent: class DataModelAgent(ABC)\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- @abstractmethod async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft: draft the entities from the confirmed personas, entities, use cases and business rules of the record. With given, the person's own model, it only checks that model and lists the gaps in each entity's questions. Raises SEDataModelAgentFailed when the AI tool call fails.\n\nhscaffold.module.spec.data.model.draft.draft: class DataModelDrafting\n- def __init__(self, agent: DataModelAgent, gate: Optional[StorageGate] = None, logger: Optional[Logger] = None) -> None\n- def known(self, record: InterviewRecord, name: str) -> bool: True when name appears, ignoring case, as whole words in the text of an answered answer of the FT-11 topic\n- async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft: raises SEDataModelNotConfirmed unless gate.state(record) is StorageGateState.OPEN, its message naming gate.missing(record), or FT-06 and FT-11 when that list is empty. Otherwise it calls agent.draft(record, given) once, lets SEDataModelAgentFailed through, and returns the draft with each entity's known set by known(). It never changes the record.\n\nhscaffold.module.spec.data.model.record.record: class DataModelRecord\n- TOPIC: ClassVar[str] = \"TT-35\"\n- QUESTION: ClassVar[str] = \"Approve the data model entity {name}?\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def text(self, entity: DataEntity) -> str: \"<name>: \" followed by its fields as name type, its relations, its states and its invariants, on one line\n- def name_of(self, text: str) -> Optional[str]: the text before the first \": \", or None\n- def write(self, record: InterviewRecord, entities: Sequence[DataEntity], person: str, on: date) -> InterviewRecord: adds one InterviewAnswer per entity to the TT-35 topic: state answered, question QUESTION.format(name=entity.name), answer text(entity), given_by person, on the date given, id \"TT-35.<n>\" continuing the topic's numbering. Every other topic is unchanged. Raises SEDataModelNotConfirmed when the record has no TT-35 topic.\n- def entities(self, record: InterviewRecord) -> List[str]: the names of the answered TT-35 answers written by write, in order and distinct\n\nAlso used, defined by other tasks: StorageGate (hscaffold.module.spec.data.model.gate.gate) with state(record) -> StorageGateState and missing(record) -> List[str]. Its gate answer is an answered TT-35 answer with question StorageGate.QUESTION and option StorageGate.COMPLETE_OPTION (\"complete\"). Also used: SEDataModelNotConfirmed and SEDataModelAgentFailed from hscaffold.module.spec.data.model.exception; DataEntity from hscaffold.model.module.spec.data.model.entity.entity; DataModelDraft from hscaffold.model.module.spec.data.model.draft.draft; StorageGateState from hscaffold.model.module.spec.data.model.enums; InterviewRecord from hscaffold.model.module.setup.interview.record.record.",
    "done_when": "uv run pytest tests/module/spec/data/model/draft tests/module/spec/data/model/record -n 2 collects every test, and they fail only because the modules do not exist yet.",
    "interface": "hscaffold.module.spec.data.model.agent.agent: class DataModelAgent(ABC)\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- @abstractmethod async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft: draft the entities from the confirmed personas, entities, use cases and business rules of the record. With given, the person's own model, it only checks that model and lists the gaps in each entity's questions. Raises SEDataModelAgentFailed when the AI tool call fails.\n\nhscaffold.module.spec.data.model.draft.draft: class DataModelDrafting\n- def __init__(self, agent: DataModelAgent, gate: Optional[StorageGate] = None, logger: Optional[Logger] = None) -> None\n- def known(self, record: InterviewRecord, name: str) -> bool: True when name appears, ignoring case, as whole words in the text of an answered answer of the FT-11 topic\n- async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft: raises SEDataModelNotConfirmed unless gate.state(record) is StorageGateState.OPEN, its message naming gate.missing(record), or FT-06 and FT-11 when that list is empty. Otherwise it calls agent.draft(record, given) once, lets SEDataModelAgentFailed through, and returns the draft with each entity's known set by known(). It never changes the record.\n\nhscaffold.module.spec.data.model.record.record: class DataModelRecord\n- TOPIC: ClassVar[str] = \"TT-35\"\n- QUESTION: ClassVar[str] = \"Approve the data model entity {name}?\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def text(self, entity: DataEntity) -> str: \"<name>: \" followed by its fields as name type, its relations, its states and its invariants, on one line\n- def name_of(self, text: str) -> Optional[str]: the text before the first \": \", or None\n- def write(self, record: InterviewRecord, entities: Sequence[DataEntity], person: str, on: date) -> InterviewRecord: adds one InterviewAnswer per entity to the TT-35 topic: state answered, question QUESTION.format(name=entity.name), answer text(entity), given_by person, on the date given, id \"TT-35.<n>\" continuing the topic's numbering. Every other topic is unchanged. Raises SEDataModelNotConfirmed when the record has no TT-35 topic.\n- def entities(self, record: InterviewRecord) -> List[str]: the names of the answered TT-35 answers written by write, in order and distinct\n\nAlso used, defined by other tasks: StorageGate (hscaffold.module.spec.data.model.gate.gate) with state(record) -> StorageGateState and missing(record) -> List[str]. Its gate answer is an answered TT-35 answer with question StorageGate.QUESTION and option StorageGate.COMPLETE_OPTION (\"complete\"). Also used: SEDataModelNotConfirmed and SEDataModelAgentFailed from hscaffold.module.spec.data.model.exception; DataEntity from hscaffold.model.module.spec.data.model.entity.entity; DataModelDraft from hscaffold.model.module.spec.data.model.draft.draft; StorageGateState from hscaffold.model.module.spec.data.model.enums; InterviewRecord from hscaffold.model.module.setup.interview.record.record.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the entity review, the entity pages and the headless agent",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/data/model/review/test_review.py",
      "tests/module/spec/data/model/page/test_page.py",
      "tests/module/spec/data/model/page/conftest.py",
      "tests/module/spec/data/model/agent/headless/test_headless.py"
    ],
    "brief": "Write the tests of steps 3 to 5 and 7 of UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md). The draft is shown entity by entity with the recommended option first (BR-F11-04, BR-F11-03), and the person approves, changes or rejects each one. The pages exist only once approved (TICKET.md acceptance criterion 2), and they become specification pages through the page creation of P3. BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md) also applies. DataModelReview: drive the console the way tests/module/spec/clarification drives SpecClarification, with a real TerminalConsole on test streams. Test that a known entity offers approve first and an unknown one (known False) offers reject first and shows it as a proposal to add, that each answer gives its EntityVerdict, that approved() keeps only the APPROVED entities, and that the prompt raises SETerminalNonInteractiveError with no terminal. DataModelPages: in conftest.py, make a project with a specifications folder made by the spec init of P3 (follow tests/module/spec/page). Test that write([]) writes nothing, that write(entities, owner) creates one entity page per entity whose Fields, Relations and Lifecycle sections hold the entity's fields, relations, states and invariants, and that a refused owner raises SEDataModelPageRefused. HeadlessDataModelAgent: test brief(), which names the personas, the entities and the answered functional topics and says never to change a persona or an entity, and read(), which parses the agent's JSON and raises SEDataModelAgentFailed for missing or invalid output. Running a real AI tool is not tested.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.data.model.review.review: class DataModelReview\n- APPROVE_KEY: ClassVar[str] = \"a\"\n- CHANGE_KEY: ClassVar[str] = \"c\"\n- REJECT_KEY: ClassVar[str] = \"r\"\n- CHOICE_QUESTION: ClassVar[str] = \"Approve, change or reject this entity\"\n- PROPOSAL_TEXT: ClassVar[str] = \"{name} is not in the record: approve it to add it.\"\n- ANSWER_FROM: ClassVar[str] = \"a terminal\"\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n- def show(self, entity: DataEntity, number: int, count: int) -> None: prints the entity's name, fields with their types, relations, states, invariants and questions, and PROPOSAL_TEXT for an entity whose known is False\n- def verdicts(self, draft: DataModelDraft) -> List[EntityVerdict]: for each entity in turn, show() it, then ask ChoicePrompt(console, CHOICE_QUESTION, ANSWER_FROM, choices, default=choices[0]).ask(). The choices are [APPROVE_KEY, CHANGE_KEY, REJECT_KEY] for a known entity and [REJECT_KEY, APPROVE_KEY, CHANGE_KEY] for an unknown one. SETerminalNonInteractiveError is let through.\n- def approved(self, draft: DataModelDraft, verdicts: Sequence[EntityVerdict]) -> DataModelDraft: the entities whose verdict is APPROVED, in order\n\nhscaffold.module.spec.data.model.page.page: class DataModelPages\n- KIND: ClassVar[str] = \"E\" (the kind code of the entity pages, E-F<n>-NN)\n- FIELDS_HEADING: ClassVar[str] = \"Fields\"\n- RELATIONS_HEADING: ClassVar[str] = \"Relations\"\n- LIFECYCLE_HEADING: ClassVar[str] = \"Lifecycle\"\n- def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, creation: Optional[SpecPageCreation] = None, logger: Optional[Logger] = None) -> None\n- def sections(self, entity: DataEntity) -> Dict[str, List[str]]: the body lines of each heading. FIELDS_HEADING holds a table \"| Field | Type | Required | Rule |\" with one row per field. RELATIONS_HEADING holds \"- <target>: <description>\" lines. LIFECYCLE_HEADING holds the states, then the invariants as bullets. A section with nothing to show holds \"None.\"\n- def write(self, entities: Sequence[DataEntity], owner: str) -> List[str]: writes nothing and returns [] for no entity. Otherwise it creates the pages with creation.create_all([SpecPageRequest(kind=KIND, owner=owner, title=entity.name), ...]), replaces the placeholder of each section whose heading ends with a key of sections() by its lines, and returns the pages' paths relative to the project root, in entity order. Raises SEDataModelPageRefused, keeping the cause, when the creation raises an SESpecError.\n\nhscaffold.module.spec.data.model.agent.headless.headless: class HeadlessDataModelAgent(DataModelAgent)\n- TIMEOUT_S: ClassVar[int] = 600\n- ENTITIES_KEY: ClassVar[str] = \"entities\"\n- def __init__(self, root: Path, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None\n- def brief(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> str: lists the answered answers of FT-06 (personas), FT-11 (entities) and the other answered topics of the functional part. It asks, as one JSON object {\"entities\": [...]} in DataModelDraft's shape, for each entity's fields with types, relations, states, invariants and questions. It says never to add or change a persona or an entity, and to name a new entity only as a proposal. With given, it asks only to check that model and list the gaps as questions.\n- def read(self, text: str) -> DataModelDraft: the last JSON object of text that holds ENTITIES_KEY, validated as DataModelDraft. Raises SEDataModelAgentFailed, keeping the cause, when there is none or it is invalid.\n- async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft: runs one agent through AgentRunFactory and AgentRequest, as HeadlessProposalAgent of hscaffold.module.setup.interview.facilitation.agent.headless.headless does, then calls read(). Raises SEDataModelAgentFailed when the run fails (SEAgentRunError) or the output is unreadable.\n\nBase class, written by another task: hscaffold.module.spec.data.model.agent.agent.DataModelAgent(ABC), with __init__(self, logger: Optional[Logger] = None) and the abstract async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft.\nImports: EntityVerdict from hscaffold.model.module.spec.data.model.enums; DataEntity from hscaffold.model.module.spec.data.model.entity.entity; DataModelDraft from hscaffold.model.module.spec.data.model.draft.draft; SEDataModelAgentFailed and SEDataModelPageRefused from hscaffold.module.spec.data.model.exception; SpecPageCreation from hscaffold.module.spec.page.creation; SpecPageRequest from hscaffold.model.module.spec.page.request; ScopeRoots from hscaffold.model.module.lifecycle.root.roots; ChoicePrompt from hscaffold.core.terminal.prompt.choice.choice; TerminalConsole from hscaffold.core.terminal.output.console.console; AiToolAdapter from hscaffold.extension.adapter.ai.tool.",
    "done_when": "uv run pytest tests/module/spec/data/model/review tests/module/spec/data/model/page tests/module/spec/data/model/agent -n 2 collects every test, and they fail only because the modules do not exist yet.",
    "interface": "hscaffold.module.spec.data.model.review.review: class DataModelReview\n- APPROVE_KEY: ClassVar[str] = \"a\"\n- CHANGE_KEY: ClassVar[str] = \"c\"\n- REJECT_KEY: ClassVar[str] = \"r\"\n- CHOICE_QUESTION: ClassVar[str] = \"Approve, change or reject this entity\"\n- PROPOSAL_TEXT: ClassVar[str] = \"{name} is not in the record: approve it to add it.\"\n- ANSWER_FROM: ClassVar[str] = \"a terminal\"\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n- def show(self, entity: DataEntity, number: int, count: int) -> None: prints the entity's name, fields with their types, relations, states, invariants and questions, and PROPOSAL_TEXT for an entity whose known is False\n- def verdicts(self, draft: DataModelDraft) -> List[EntityVerdict]: for each entity in turn, show() it, then ask ChoicePrompt(console, CHOICE_QUESTION, ANSWER_FROM, choices, default=choices[0]).ask(). The choices are [APPROVE_KEY, CHANGE_KEY, REJECT_KEY] for a known entity and [REJECT_KEY, APPROVE_KEY, CHANGE_KEY] for an unknown one. SETerminalNonInteractiveError is let through.\n- def approved(self, draft: DataModelDraft, verdicts: Sequence[EntityVerdict]) -> DataModelDraft: the entities whose verdict is APPROVED, in order\n\nhscaffold.module.spec.data.model.page.page: class DataModelPages\n- KIND: ClassVar[str] = \"E\" (the kind code of the entity pages, E-F<n>-NN)\n- FIELDS_HEADING: ClassVar[str] = \"Fields\"\n- RELATIONS_HEADING: ClassVar[str] = \"Relations\"\n- LIFECYCLE_HEADING: ClassVar[str] = \"Lifecycle\"\n- def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, creation: Optional[SpecPageCreation] = None, logger: Optional[Logger] = None) -> None\n- def sections(self, entity: DataEntity) -> Dict[str, List[str]]: the body lines of each heading. FIELDS_HEADING holds a table \"| Field | Type | Required | Rule |\" with one row per field. RELATIONS_HEADING holds \"- <target>: <description>\" lines. LIFECYCLE_HEADING holds the states, then the invariants as bullets. A section with nothing to show holds \"None.\"\n- def write(self, entities: Sequence[DataEntity], owner: str) -> List[str]: writes nothing and returns [] for no entity. Otherwise it creates the pages with creation.create_all([SpecPageRequest(kind=KIND, owner=owner, title=entity.name), ...]), replaces the placeholder of each section whose heading ends with a key of sections() by its lines, and returns the pages' paths relative to the project root, in entity order. Raises SEDataModelPageRefused, keeping the cause, when the creation raises an SESpecError.\n\nhscaffold.module.spec.data.model.agent.headless.headless: class HeadlessDataModelAgent(DataModelAgent)\n- TIMEOUT_S: ClassVar[int] = 600\n- ENTITIES_KEY: ClassVar[str] = \"entities\"\n- def __init__(self, root: Path, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None\n- def brief(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> str: lists the answered answers of FT-06 (personas), FT-11 (entities) and the other answered topics of the functional part. It asks, as one JSON object {\"entities\": [...]} in DataModelDraft's shape, for each entity's fields with types, relations, states, invariants and questions. It says never to add or change a persona or an entity, and to name a new entity only as a proposal. With given, it asks only to check that model and list the gaps as questions.\n- def read(self, text: str) -> DataModelDraft: the last JSON object of text that holds ENTITIES_KEY, validated as DataModelDraft. Raises SEDataModelAgentFailed, keeping the cause, when there is none or it is invalid.\n- async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft: runs one agent through AgentRunFactory and AgentRequest, as HeadlessProposalAgent of hscaffold.module.setup.interview.facilitation.agent.headless.headless does, then calls read(). Raises SEDataModelAgentFailed when the run fails (SEAgentRunError) or the output is unreadable.\n\nBase class, written by another task: hscaffold.module.spec.data.model.agent.agent.DataModelAgent(ABC), with __init__(self, logger: Optional[Logger] = None) and the abstract async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft.\nImports: EntityVerdict from hscaffold.model.module.spec.data.model.enums; DataEntity from hscaffold.model.module.spec.data.model.entity.entity; DataModelDraft from hscaffold.model.module.spec.data.model.draft.draft; SEDataModelAgentFailed and SEDataModelPageRefused from hscaffold.module.spec.data.model.exception; SpecPageCreation from hscaffold.module.spec.page.creation; SpecPageRequest from hscaffold.model.module.spec.page.request; ScopeRoots from hscaffold.model.module.lifecycle.root.roots; ChoicePrompt from hscaffold.core.terminal.prompt.choice.choice; TerminalConsole from hscaffold.core.terminal.output.console.console; AiToolAdapter from hscaffold.extension.adapter.ai.tool.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the whole data model flow",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/data/model/test_model.py",
      "tests/module/spec/data/model/stand_in_agent.py",
      "tests/module/spec/data/model/helpers.py",
      "tests/module/spec/data/model/conftest.py"
    ],
    "brief": "Write the end-to-end tests of UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md) with BR-F11-09 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md), on a sample project. TICKET.md acceptance criteria 1 to 4 apply. In conftest.py and helpers.py, build a project folder with an INTERVIEW.md (written with InterviewRecordFile) and a specifications folder made by the spec init of P3, and drive the console with test streams, as tests/module/spec/clarification does. In stand_in_agent.py, write a real stand-in DataModelAgent subclass with a set draft and a call count. Test DataModelFlow.run: (1) with personas and entities not confirmed complete, it raises SEDataModelNotConfirmed naming the missing part, and INTERVIEW.md and the specifications folder are unchanged. (2) With FT-06 and FT-11 answered but not confirmed, it asks StorageGate.QUESTION: \"c\" confirms and goes on to the draft, \"n\" lifts the gate, prints NOW_TEXT and drafts nothing, and \"w\" writes nothing. (3) With a confirmed record and a stand-in agent, no entity page exists before the person approves. After approval, each approved entity's page exists with its fields, relations, states and invariants, and its answer is in INTERVIEW.md. (4) A rejected entity is neither in INTERVIEW.md nor written as a page, and the FT-06 and FT-11 topics are unchanged. (5) A changed entity is redrafted once by the agent and asked again. (6) A failing agent raises SEDataModelAgentFailed and nothing is written. (7) No approved entity prints NOTHING_TEXT and writes nothing. Coroutines run through asyncio.run. There are no mocks.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.data.model.model: class DataModelFlow\n- CONFIRM_KEYS: ClassVar[Tuple[str, ...]] = (\"c\", \"n\", \"w\"), standing for complete (StorageGate.confirm), ask storage now (StorageGate.lift) and wait, the first being the default\n- NOW_TEXT: ClassVar[str] = \"Storage is asked now: answer TT-34 and TT-35 by hand.\"\n- NOTHING_TEXT: ClassVar[str] = \"No entity was approved, so nothing was written.\"\n- WROTE_TEXT: ClassVar[str] = \"Wrote {path}.\"\n- ANSWER_FROM: ClassVar[str] = \"a terminal\"\n- def __init__(self, roots: ScopeRoots, agent: DataModelAgent, owner: str, person: str, folder: Optional[str] = None, today: Optional[date] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n- async def run(self, given: Optional[DataModelDraft] = None) -> ExitCode\nWhat run does:\n1. Reads roots.project / InterviewRecordFile.RECORD_PATH with InterviewRecordFile (hscaffold.module.setup.interview.record.record).\n2. When StorageGate().state(record) is WAITING and missing(record) == [StorageGate.CONFIRMATION], it asks StorageGate.QUESTION with ChoicePrompt(console, QUESTION, ANSWER_FROM, list(CONFIRM_KEYS), default=CONFIRM_KEYS[0]). \"c\" confirms, writes INTERVIEW.md and goes on. \"n\" lifts the gate, writes INTERVIEW.md, prints NOW_TEXT and returns ExitCode.SUCCESS. \"w\" returns ExitCode.SUCCESS and writes nothing.\n3. Calls DataModelDrafting(agent).draft(record, given). SEDataModelNotConfirmed and SEDataModelAgentFailed are let through, and nothing is written.\n4. Calls DataModelReview(console).verdicts(draft). The entities marked CHANGED are redrafted once with agent.draft(record, given=<the draft of those entities>) and asked again, and a second CHANGED counts as REJECTED.\n5. With no APPROVED entity, prints NOTHING_TEXT and returns ExitCode.SUCCESS, writing nothing.\n6. Otherwise, writes DataModelRecord().write(record, approved, person, today) to INTERVIEW.md, then DataModelPages(roots, folder).write(approved, owner), printing WROTE_TEXT for each page, and returns ExitCode.SUCCESS.\nRaises SEDataModelNotConfirmed, SEDataModelAgentFailed, SEDataModelPageRefused and SETerminalNonInteractiveError.\n\nUsed, defined by other tasks:\n- DataModelAgent(ABC) in hscaffold.module.spec.data.model.agent.agent, with the abstract async draft(self, record, given=None) -> DataModelDraft\n- StorageGate in hscaffold.module.spec.data.model.gate.gate: QUESTION, CONFIRMATION, state, missing, confirm(record, person, on), lift(record, person, on)\n- DataModelDrafting in hscaffold.module.spec.data.model.draft.draft\n- DataModelReview in hscaffold.module.spec.data.model.review.review, with verdicts(draft) -> List[EntityVerdict] and approved(draft, verdicts) -> DataModelDraft, its keys a, c and r\n- DataModelRecord in hscaffold.module.spec.data.model.record.record, with write(record, entities, person, on) and entities(record)\n- DataModelPages in hscaffold.module.spec.data.model.page.page, with write(entities, owner) -> List[str]\n- exceptions from hscaffold.module.spec.data.model.exception\n- models DataEntity, DataModelDraft and EntityVerdict from hscaffold.model.module.spec.data.model",
    "done_when": "uv run pytest tests/module/spec/data/model/test_model.py -n 2 collects every test, and they fail only because hscaffold.module.spec.data.model.model does not exist yet.",
    "interface": "hscaffold.module.spec.data.model.model: class DataModelFlow\n- CONFIRM_KEYS: ClassVar[Tuple[str, ...]] = (\"c\", \"n\", \"w\"), standing for complete (StorageGate.confirm), ask storage now (StorageGate.lift) and wait, the first being the default\n- NOW_TEXT: ClassVar[str] = \"Storage is asked now: answer TT-34 and TT-35 by hand.\"\n- NOTHING_TEXT: ClassVar[str] = \"No entity was approved, so nothing was written.\"\n- WROTE_TEXT: ClassVar[str] = \"Wrote {path}.\"\n- ANSWER_FROM: ClassVar[str] = \"a terminal\"\n- def __init__(self, roots: ScopeRoots, agent: DataModelAgent, owner: str, person: str, folder: Optional[str] = None, today: Optional[date] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n- async def run(self, given: Optional[DataModelDraft] = None) -> ExitCode\nWhat run does:\n1. Reads roots.project / InterviewRecordFile.RECORD_PATH with InterviewRecordFile (hscaffold.module.setup.interview.record.record).\n2. When StorageGate().state(record) is WAITING and missing(record) == [StorageGate.CONFIRMATION], it asks StorageGate.QUESTION with ChoicePrompt(console, QUESTION, ANSWER_FROM, list(CONFIRM_KEYS), default=CONFIRM_KEYS[0]). \"c\" confirms, writes INTERVIEW.md and goes on. \"n\" lifts the gate, writes INTERVIEW.md, prints NOW_TEXT and returns ExitCode.SUCCESS. \"w\" returns ExitCode.SUCCESS and writes nothing.\n3. Calls DataModelDrafting(agent).draft(record, given). SEDataModelNotConfirmed and SEDataModelAgentFailed are let through, and nothing is written.\n4. Calls DataModelReview(console).verdicts(draft). The entities marked CHANGED are redrafted once with agent.draft(record, given=<the draft of those entities>) and asked again, and a second CHANGED counts as REJECTED.\n5. With no APPROVED entity, prints NOTHING_TEXT and returns ExitCode.SUCCESS, writing nothing.\n6. Otherwise, writes DataModelRecord().write(record, approved, person, today) to INTERVIEW.md, then DataModelPages(roots, folder).write(approved, owner), printing WROTE_TEXT for each page, and returns ExitCode.SUCCESS.\nRaises SEDataModelNotConfirmed, SEDataModelAgentFailed, SEDataModelPageRefused and SETerminalNonInteractiveError.\n\nUsed, defined by other tasks:\n- DataModelAgent(ABC) in hscaffold.module.spec.data.model.agent.agent, with the abstract async draft(self, record, given=None) -> DataModelDraft\n- StorageGate in hscaffold.module.spec.data.model.gate.gate: QUESTION, CONFIRMATION, state, missing, confirm(record, person, on), lift(record, person, on)\n- DataModelDrafting in hscaffold.module.spec.data.model.draft.draft\n- DataModelReview in hscaffold.module.spec.data.model.review.review, with verdicts(draft) -> List[EntityVerdict] and approved(draft, verdicts) -> DataModelDraft, its keys a, c and r\n- DataModelRecord in hscaffold.module.spec.data.model.record.record, with write(record, entities, person, on) and entities(record)\n- DataModelPages in hscaffold.module.spec.data.model.page.page, with write(entities, owner) -> List[str]\n- exceptions from hscaffold.module.spec.data.model.exception\n- models DataEntity, DataModelDraft and EntityVerdict from hscaffold.model.module.spec.data.model",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the Python pack's readers of models and migrations",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/pack/python/code/model/test_model.py",
      "tests/extension/pack/python/code/migration/test_migration.py",
      "tests/extension/pack/python/code/test_models.py",
      "tests/extension/pack/test_optional_operation.py"
    ],
    "brief": "Write the tests of the language pack side of BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md): each language pack reads the code's models and migrations, so that they can be checked against the data model pages. Under REQ-T02-01 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), this is an optional pack operation, not an engine change. Under D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), the other packs return nothing. PythonModelReader.models, on source strings: a Pydantic BaseModel, an SQLAlchemy declarative class with Column or mapped_column attributes, and a @dataclass each give one CodeModel of kind MODEL, with the class name, the class line and the field names in source order. ClassVar annotations, private names and methods are left out, a plain class gives nothing, a syntax error gives [] without raising, and nothing is imported or run. PythonMigrationReader.columns: Alembic op.add_column(\"t\", sa.Column(\"c\", ...)) gives a CodeModel of kind MIGRATION named t with fields [\"c\"] at the call line, op.create_table(\"t\", sa.Column(\"a\"), sa.Column(\"b\")) gives fields [\"a\", \"b\"], and unparseable source gives []. In tests/extension/pack/python/code/test_models.py, test that PythonPack().code_models joins both readers for a .py path and returns [] for other paths. Extend the existing class of tests/extension/pack/test_optional_operation.py, keeping its tests: LanguagePack.code_models is not abstract and not in OPERATIONS, and GenericPack and TypeScriptPack return [].\n\nInterface (the tests and the code meet on it): hscaffold.extension.pack.pack.LanguagePack gets a new optional operation, not abstract and not in OPERATIONS:\n- def code_models(self, path: str, source: str) -> List[CodeModel]: the models and migrations of one source file, [] in the base. GenericPack and TypeScriptPack do not override it.\nhscaffold.extension.pack.python.python.PythonPack overrides it:\n- def code_models(self, path: str, source: str) -> List[CodeModel]: [] for a path not ending in .py, else PythonModelReader().models(path, source) + PythonMigrationReader().columns(path, source)\n\nhscaffold.extension.pack.python.code.model.model: class PythonModelReader\n- BASES: ClassVar[Tuple[str, ...]] = (\"BaseModel\", \"SQLModel\", \"DeclarativeBase\", \"Base\")\n- DECORATORS: ClassVar[Tuple[str, ...]] = (\"dataclass\",)\n- COLUMN_CALLS: ClassVar[Tuple[str, ...]] = (\"Column\", \"mapped_column\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def models(self, path: str, source: str) -> List[CodeModel]: reads the syntax tree with ast, never importing or running the code. Each class whose base's last name is in BASES, or whose decorator's last name is in DECORATORS, gives CodeModel(kind=CodeModelKind.MODEL, name=<class name>, file=path, line=<class line>, fields=...). The fields are the class-level annotated names, leaving out ClassVar annotations and names that start with an underscore, plus the names assigned a call whose last name is in COLUMN_CALLS, in source order and distinct. A SyntaxError or ValueError gives [] and a warning, never a raise.\n\nhscaffold.extension.pack.python.code.migration.migration: class PythonMigrationReader\n- ADD_COLUMN: ClassVar[str] = \"add_column\"\n- CREATE_TABLE: ClassVar[str] = \"create_table\"\n- COLUMN: ClassVar[str] = \"Column\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def columns(self, path: str, source: str) -> List[CodeModel]: each call whose last name is ADD_COLUMN, with a string table name first, gives CodeModel(kind=CodeModelKind.MIGRATION, name=<table>, file=path, line=<call line>, fields=[<first string argument of its Column call>]). Each CREATE_TABLE call gives the first string argument of every Column call among its arguments. Unparseable source gives [] and a warning, never a raise.\n\nModels, written by another task: CodeModel in hscaffold.model.extension.pack.code.model.model (kind: CodeModelKind, name: str, file: str, line: int >= 1, fields: List[str] distinct) and CodeModelKind(StrEnum) in hscaffold.model.extension.pack.code.model.enums (MIGRATION = \"migration\", MODEL = \"model\").",
    "done_when": "uv run pytest tests/extension/pack/python/code tests/extension/pack/test_optional_operation.py -n 2 collects every test. The new tests fail only on the missing readers and operation, and the existing tests still pass.",
    "interface": "hscaffold.extension.pack.pack.LanguagePack gets a new optional operation, not abstract and not in OPERATIONS:\n- def code_models(self, path: str, source: str) -> List[CodeModel]: the models and migrations of one source file, [] in the base. GenericPack and TypeScriptPack do not override it.\nhscaffold.extension.pack.python.python.PythonPack overrides it:\n- def code_models(self, path: str, source: str) -> List[CodeModel]: [] for a path not ending in .py, else PythonModelReader().models(path, source) + PythonMigrationReader().columns(path, source)\n\nhscaffold.extension.pack.python.code.model.model: class PythonModelReader\n- BASES: ClassVar[Tuple[str, ...]] = (\"BaseModel\", \"SQLModel\", \"DeclarativeBase\", \"Base\")\n- DECORATORS: ClassVar[Tuple[str, ...]] = (\"dataclass\",)\n- COLUMN_CALLS: ClassVar[Tuple[str, ...]] = (\"Column\", \"mapped_column\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def models(self, path: str, source: str) -> List[CodeModel]: reads the syntax tree with ast, never importing or running the code. Each class whose base's last name is in BASES, or whose decorator's last name is in DECORATORS, gives CodeModel(kind=CodeModelKind.MODEL, name=<class name>, file=path, line=<class line>, fields=...). The fields are the class-level annotated names, leaving out ClassVar annotations and names that start with an underscore, plus the names assigned a call whose last name is in COLUMN_CALLS, in source order and distinct. A SyntaxError or ValueError gives [] and a warning, never a raise.\n\nhscaffold.extension.pack.python.code.migration.migration: class PythonMigrationReader\n- ADD_COLUMN: ClassVar[str] = \"add_column\"\n- CREATE_TABLE: ClassVar[str] = \"create_table\"\n- COLUMN: ClassVar[str] = \"Column\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def columns(self, path: str, source: str) -> List[CodeModel]: each call whose last name is ADD_COLUMN, with a string table name first, gives CodeModel(kind=CodeModelKind.MIGRATION, name=<table>, file=path, line=<call line>, fields=[<first string argument of its Column call>]). Each CREATE_TABLE call gives the first string argument of every Column call among its arguments. Unparseable source gives [] and a warning, never a raise.\n\nModels, written by another task: CodeModel in hscaffold.model.extension.pack.code.model.model (kind: CodeModelKind, name: str, file: str, line: int >= 1, fields: List[str] distinct) and CodeModelKind(StrEnum) in hscaffold.model.extension.pack.code.model.enums (MIGRATION = \"migration\", MODEL = \"model\").",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the data model check, its entity table, code scan and page selection",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/data/model/check/test_check.py",
      "tests/module/spec/data/model/check/test_exit.py",
      "tests/module/spec/data/model/check/helpers.py",
      "tests/module/spec/data/model/table/test_table.py",
      "tests/module/spec/data/model/code/test_code.py",
      "tests/module/spec/data/model/selection/test_selection.py"
    ],
    "brief": "Write the tests of BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md) under BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). TICKET.md acceptance criteria 5 to 8 apply. In check/helpers.py, write sample projects: a specifications folder made by the spec init of P3 with entity pages (data/e-*.md) whose Fields tables give field, type, required and rule; a Python model file; and a stand-in LanguagePack subclass, in the test folder, whose code_models returns set CodeModel objects. Build SpecTree objects the way tests/module/spec/glossary does. Test EntityTable: name() gives the entity title without its icon and ID; fields() gives the rows, with their lines, of the Fields table only, backticks stripped and required read from yes or no; heading_line() gives the line of the Fields heading. Test DataModelCode.models: it scans the files of each pack's extensions below the root, skips .git, hidden folders and undecodable files, and sorts by file and line. Test DataModelCheck.questions: two entity pages that give one field two types make exactly one ClarificationFinding of check data-model naming both pages; a code model with a field its entity page lacks makes one finding naming the code file and the page; a project with no entity page gives [] without scanning the code; the pages filter keeps only the findings of those pages; and the tree's pages are never written. In test_exit.py, run SpecCheck(roots, checks=[DataModelCheck(root, packs=[stand-in])]) (hscaffold.module.spec.check.check) on a project whose structure is clean but whose data model is not. The exit code equals the one with checks=[], the questions are warnings when there is no terminal, and a project with no entity page gives the same JSON report as with checks=[]. Test DataModelSelection: pages() keeps only the changed entity pages below the folder, relative to it; check() returns a DataModelCheck limited to them, or None when no entity page changed.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.data.model.table.table: class EntityTable\n- FIELDS_HEADING: ClassVar[str] = \"Fields\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def name(self, document: SpecDocument) -> str: the text of the page's first level-1 heading after its icon and its ID, such as \"# <icon> E-F1-01 Harness configuration\" giving \"Harness configuration\"\n- def heading_line(self, document: SpecDocument) -> int: the line, from 1, of the level-2 heading whose text ends with FIELDS_HEADING, else 1\n- def fields(self, document: SpecDocument) -> List[Tuple[int, DataField]]: one (line, DataField) per row of the first Markdown table under that heading, the header and separator rows left out. Column 1 is the name, backticks stripped. Column 2 is the type. Column 3 is required (\"no\" gives False, anything else True). Column 4 is the rule, None when empty or \"-\". A row that DataField refuses is skipped.\n\nhscaffold.module.spec.data.model.code.code: class DataModelCode\n- SKIPPED: ClassVar[Tuple[str, ...]] = (\".git\", \".venv\", \"node_modules\")\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def models(self, packs: Sequence[LanguagePack]) -> List[CodeModel]: walks root in sorted order, skipping the folders of SKIPPED and every hidden folder. For each pack and each file whose suffix is in pack.describe().extensions, it reads the file as UTF-8, skipping an unreadable or undecodable one with a warning, and calls pack.code_models(<path relative to root, POSIX>, text). The result is sorted by file, then line.\n\nhscaffold.module.spec.data.model.check.check: class DataModelCheck(SemanticCheck), with SemanticCheck from hscaffold.module.spec.check.semantic.semantic\n- NAME: ClassVar[ClarificationCheck] = ClarificationCheck.DATA_MODEL\n- ENTITY_KIND: ClassVar[str] = \"E\" (the kind code of the entity pages)\n- def __init__(self, root: Path, packs: Optional[Sequence[LanguagePack]] = None, pages: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n- def entity_pages(self, tree: SpecTree) -> List[SpecDocument]: the pages whose tree.kind_of(document).code is ENTITY_KIND, sorted by relative path, after the tree's pages are added\n- def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]: empties notices first. With no entity page, it returns [] and scans no code. (a) When one field name, equal ignoring case, has two types, compared stripped and ignoring case, on two entity pages, it gives one finding per name and type pair on the field's line of the later page. The finding names both pages, with options [\"Use <type1> as on <page1>\", \"Use <type2> as on <page2>\"]. (b) For each CodeModel of DataModelCode(root).models(packs) whose name matches an entity page's EntityTable.name, compared lower-case on letters and digits only, or after removing a trailing s from the code name, every field the page's Fields table lacks gives one finding on heading_line. The finding text is \"<file> line <line> gives <name> the field <field>, which <page> does not list.\" and the options are [\"Add <field> to <page>\", \"Keep <page> as it is and say why\"]. With packs None, it uses PackSet().packs(config) (hscaffold.module.setup.generation.pack.set). With pages given, it keeps only the findings on those relative pages, or the conflicts with one of their two pages among them. It never writes a page and never raises (BR-F4-08).\n\nhscaffold.module.spec.data.model.selection.selection: class DataModelSelection\n- PAGE_PATTERN: ClassVar[str] = r\"(^|/)data/e-[^/]+\\.md$\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def pages(self, changed: Sequence[str], folder: str) -> List[str]: the changed paths below folder that match PAGE_PATTERN, relative to folder, sorted and distinct\n- def check(self, root: Path, changed: Sequence[str], folder: str, packs: Optional[Sequence[LanguagePack]] = None) -> Optional[DataModelCheck]: None when pages() is empty, else DataModelCheck(root, packs, pages)\n\nUsed, defined by other tasks: LanguagePack.code_models(path: str, source: str) -> List[CodeModel] (hscaffold.extension.pack.pack); CodeModel and CodeModelKind (hscaffold.model.extension.pack.code.model); DataField (hscaffold.model.module.spec.data.model.field.field); ClarificationCheck and ClarificationFinding (hscaffold.model.module.spec.clarification); SpecTree and SpecDocument (hscaffold.module.spec.tree).",
    "done_when": "uv run pytest tests/module/spec/data/model/check tests/module/spec/data/model/table tests/module/spec/data/model/code tests/module/spec/data/model/selection -n 2 collects every test, and they fail only because the modules do not exist yet.",
    "interface": "hscaffold.module.spec.data.model.table.table: class EntityTable\n- FIELDS_HEADING: ClassVar[str] = \"Fields\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def name(self, document: SpecDocument) -> str: the text of the page's first level-1 heading after its icon and its ID, such as \"# <icon> E-F1-01 Harness configuration\" giving \"Harness configuration\"\n- def heading_line(self, document: SpecDocument) -> int: the line, from 1, of the level-2 heading whose text ends with FIELDS_HEADING, else 1\n- def fields(self, document: SpecDocument) -> List[Tuple[int, DataField]]: one (line, DataField) per row of the first Markdown table under that heading, the header and separator rows left out. Column 1 is the name, backticks stripped. Column 2 is the type. Column 3 is required (\"no\" gives False, anything else True). Column 4 is the rule, None when empty or \"-\". A row that DataField refuses is skipped.\n\nhscaffold.module.spec.data.model.code.code: class DataModelCode\n- SKIPPED: ClassVar[Tuple[str, ...]] = (\".git\", \".venv\", \"node_modules\")\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def models(self, packs: Sequence[LanguagePack]) -> List[CodeModel]: walks root in sorted order, skipping the folders of SKIPPED and every hidden folder. For each pack and each file whose suffix is in pack.describe().extensions, it reads the file as UTF-8, skipping an unreadable or undecodable one with a warning, and calls pack.code_models(<path relative to root, POSIX>, text). The result is sorted by file, then line.\n\nhscaffold.module.spec.data.model.check.check: class DataModelCheck(SemanticCheck), with SemanticCheck from hscaffold.module.spec.check.semantic.semantic\n- NAME: ClassVar[ClarificationCheck] = ClarificationCheck.DATA_MODEL\n- ENTITY_KIND: ClassVar[str] = \"E\" (the kind code of the entity pages)\n- def __init__(self, root: Path, packs: Optional[Sequence[LanguagePack]] = None, pages: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n- def entity_pages(self, tree: SpecTree) -> List[SpecDocument]: the pages whose tree.kind_of(document).code is ENTITY_KIND, sorted by relative path, after the tree's pages are added\n- def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]: empties notices first. With no entity page, it returns [] and scans no code. (a) When one field name, equal ignoring case, has two types, compared stripped and ignoring case, on two entity pages, it gives one finding per name and type pair on the field's line of the later page. The finding names both pages, with options [\"Use <type1> as on <page1>\", \"Use <type2> as on <page2>\"]. (b) For each CodeModel of DataModelCode(root).models(packs) whose name matches an entity page's EntityTable.name, compared lower-case on letters and digits only, or after removing a trailing s from the code name, every field the page's Fields table lacks gives one finding on heading_line. The finding text is \"<file> line <line> gives <name> the field <field>, which <page> does not list.\" and the options are [\"Add <field> to <page>\", \"Keep <page> as it is and say why\"]. With packs None, it uses PackSet().packs(config) (hscaffold.module.setup.generation.pack.set). With pages given, it keeps only the findings on those relative pages, or the conflicts with one of their two pages among them. It never writes a page and never raises (BR-F4-08).\n\nhscaffold.module.spec.data.model.selection.selection: class DataModelSelection\n- PAGE_PATTERN: ClassVar[str] = r\"(^|/)data/e-[^/]+\\.md$\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def pages(self, changed: Sequence[str], folder: str) -> List[str]: the changed paths below folder that match PAGE_PATTERN, relative to folder, sorted and distinct\n- def check(self, root: Path, changed: Sequence[str], folder: str, packs: Optional[Sequence[LanguagePack]] = None) -> Optional[DataModelCheck]: None when pages() is empty, else DataModelCheck(root, packs, pages)\n\nUsed, defined by other tasks: LanguagePack.code_models(path: str, source: str) -> List[CodeModel] (hscaffold.extension.pack.pack); CodeModel and CodeModelKind (hscaffold.model.extension.pack.code.model); DataField (hscaffold.model.module.spec.data.model.field.field); ClarificationCheck and ClarificationFinding (hscaffold.model.module.spec.clarification); SpecTree and SpecDocument (hscaffold.module.spec.tree).",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Data model and code model Pydantic models",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/spec/data/__init__.py",
      "src/hscaffold/model/module/spec/data/model/__init__.py",
      "src/hscaffold/model/module/spec/data/model/enums.py",
      "src/hscaffold/model/module/spec/data/model/field/__init__.py",
      "src/hscaffold/model/module/spec/data/model/field/field.py",
      "src/hscaffold/model/module/spec/data/model/field/exception/__init__.py",
      "src/hscaffold/model/module/spec/data/model/field/exception/data_field_exceptions.py",
      "src/hscaffold/model/module/spec/data/model/relation/__init__.py",
      "src/hscaffold/model/module/spec/data/model/relation/relation.py",
      "src/hscaffold/model/module/spec/data/model/relation/exception/__init__.py",
      "src/hscaffold/model/module/spec/data/model/relation/exception/data_relation_exceptions.py",
      "src/hscaffold/model/module/spec/data/model/entity/__init__.py",
      "src/hscaffold/model/module/spec/data/model/entity/entity.py",
      "src/hscaffold/model/module/spec/data/model/entity/exception/__init__.py",
      "src/hscaffold/model/module/spec/data/model/entity/exception/data_entity_exceptions.py",
      "src/hscaffold/model/module/spec/data/model/draft/__init__.py",
      "src/hscaffold/model/module/spec/data/model/draft/draft.py",
      "src/hscaffold/model/module/spec/data/model/draft/exception/__init__.py",
      "src/hscaffold/model/module/spec/data/model/draft/exception/data_model_draft_exceptions.py",
      "src/hscaffold/model/extension/pack/code/model/__init__.py",
      "src/hscaffold/model/extension/pack/code/model/enums.py",
      "src/hscaffold/model/extension/pack/code/model/model.py",
      "src/hscaffold/model/extension/pack/code/model/exception/__init__.py",
      "src/hscaffold/model/extension/pack/code/model/exception/code_model_exceptions.py"
    ],
    "brief": "Write the Pydantic models the tests of K01 pin: the drafted data model of UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md), with entities, fields with types, relations, states, invariants and questions, and the code model a language pack reads for BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md). Follow D37 and AGENT.md's \"Pydantic models\" section, modelled on hscaffold.model.module.setup.interview.record.record.InterviewRecord. That means one class per file, kebab-case aliases, a before-validator per field raising its own SE exception, a model validator for the duplicate checks, grouped exception files with the base first, sorted __all__ in each exception/__init__.py, Google docstrings with Attributes, no logging, no @classmethod, and enums sorted and @unique. The models import only hscaffold.model and hscaffold.core.exception, and the docs/specs/03-technical/repository-layout.md layout applies. Error messages follow the message-lines rule: \"Invalid <field>: {value!r}.\" then \"Must ...\".\n\nInterface (the tests and the code meet on it): Pydantic models (D37). Each is a BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True). Every field has a Field(description=...) and a validate_<field> validator (mode=\"before\") that raises its own exception. None becomes the field's default. Strings are stripped and an empty one is refused. A list must be a list, and each of its string items is stripped and non-empty, else the list's Invalid exception is raised. A bool field refuses anything but a bool, and an int field refuses a bool. Every exception package re-exports its grouped file through a sorted __all__. SEInvalidModelException comes from hscaffold.core.exception.\n\nhscaffold.model.module.spec.data.model.enums\n- @unique class EntityVerdict(StrEnum): APPROVED = \"approved\", CHANGED = \"changed\", REJECTED = \"rejected\"\n- @unique class StorageGateState(StrEnum): LIFTED = \"lifted\", NOT_APPLICABLE = \"not-applicable\", OPEN = \"open\", WAITING = \"waiting\"\n\nhscaffold.model.module.spec.data.model.field.field: class DataField(BaseModel)\n- name: str (required)\n- type: str (required)\n- required: bool = True\n- rule: Optional[str] = None\nhscaffold.model.module.spec.data.model.field.exception (file field/exception/data_field_exceptions.py): SEInvalidDataFieldException(SEInvalidModelException); SEDataFieldInvalidName, SEDataFieldInvalidRequired, SEDataFieldInvalidRule, SEDataFieldInvalidType, each a subclass of SEInvalidDataFieldException\n\nhscaffold.model.module.spec.data.model.relation.relation: class DataRelation(BaseModel)\n- target: str (required, the name of the entity it refers to)\n- description: Optional[str] = None\nhscaffold.model.module.spec.data.model.relation.exception (relation/exception/data_relation_exceptions.py): SEInvalidDataRelationException(SEInvalidModelException); SEDataRelationInvalidDescription, SEDataRelationInvalidTarget\n\nhscaffold.model.module.spec.data.model.entity.entity: class DataEntity(BaseModel)\n- name: str (required)\n- fields: List[DataField] = []\n- relations: List[DataRelation] = []\n- states: List[str] = []\n- invariants: List[str] = []\n- questions: List[str] = []\n- known: bool = True (False for an entity the record does not name, a proposal to add)\n- @model_validator(mode=\"after\") validate_unique_fields: two fields whose names are equal ignoring case raise SEDataEntityDuplicateField\n- def field(self, name: str) -> Optional[DataField]: the field whose name equals name ignoring case, else None\nhscaffold.model.module.spec.data.model.entity.exception (entity/exception/data_entity_exceptions.py): SEInvalidDataEntityException(SEInvalidModelException); SEDataEntityDuplicateField, SEDataEntityInvalidFields, SEDataEntityInvalidInvariants, SEDataEntityInvalidKnown, SEDataEntityInvalidName, SEDataEntityInvalidQuestions, SEDataEntityInvalidRelations, SEDataEntityInvalidStates\n\nhscaffold.model.module.spec.data.model.draft.draft: class DataModelDraft(BaseModel)\n- entities: List[DataEntity] = []\n- @model_validator(mode=\"after\") validate_unique_entities: two entities whose names are equal ignoring case raise SEDataModelDraftDuplicateEntity\n- def entity(self, name: str) -> Optional[DataEntity]: the entity whose name equals name ignoring case, else None\nhscaffold.model.module.spec.data.model.draft.exception (draft/exception/data_model_draft_exceptions.py): SEInvalidDataModelDraftException(SEInvalidModelException); SEDataModelDraftDuplicateEntity, SEDataModelDraftInvalidEntities\n\nhscaffold.model.extension.pack.code.model.enums\n- @unique class CodeModelKind(StrEnum): MIGRATION = \"migration\", MODEL = \"model\"\nhscaffold.model.extension.pack.code.model.model: class CodeModel(BaseModel)\n- LINE_MIN: ClassVar[int] = 1\n- kind: CodeModelKind (required)\n- name: str (required: the class name, or the table name of a migration)\n- file: str (required: the relative POSIX path)\n- line: int (required, >= LINE_MIN, a bool refused)\n- fields: List[str] = [] (stripped, non-empty, distinct; a repeated name raises SECodeModelInvalidFields)\nhscaffold.model.extension.pack.code.model.exception (code/model/exception/code_model_exceptions.py): SEInvalidCodeModelException(SEInvalidModelException); SECodeModelInvalidFields, SECodeModelInvalidFile, SECodeModelInvalidKind, SECodeModelInvalidLine, SECodeModelInvalidName",
    "done_when": "uv run pytest tests/model/module/spec/data/model tests/model/extension/pack/code/model -n 2 passes, and uv run pytest tests/convention -n 2 passes.",
    "interface": "Pydantic models (D37). Each is a BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True). Every field has a Field(description=...) and a validate_<field> validator (mode=\"before\") that raises its own exception. None becomes the field's default. Strings are stripped and an empty one is refused. A list must be a list, and each of its string items is stripped and non-empty, else the list's Invalid exception is raised. A bool field refuses anything but a bool, and an int field refuses a bool. Every exception package re-exports its grouped file through a sorted __all__. SEInvalidModelException comes from hscaffold.core.exception.\n\nhscaffold.model.module.spec.data.model.enums\n- @unique class EntityVerdict(StrEnum): APPROVED = \"approved\", CHANGED = \"changed\", REJECTED = \"rejected\"\n- @unique class StorageGateState(StrEnum): LIFTED = \"lifted\", NOT_APPLICABLE = \"not-applicable\", OPEN = \"open\", WAITING = \"waiting\"\n\nhscaffold.model.module.spec.data.model.field.field: class DataField(BaseModel)\n- name: str (required)\n- type: str (required)\n- required: bool = True\n- rule: Optional[str] = None\nhscaffold.model.module.spec.data.model.field.exception (file field/exception/data_field_exceptions.py): SEInvalidDataFieldException(SEInvalidModelException); SEDataFieldInvalidName, SEDataFieldInvalidRequired, SEDataFieldInvalidRule, SEDataFieldInvalidType, each a subclass of SEInvalidDataFieldException\n\nhscaffold.model.module.spec.data.model.relation.relation: class DataRelation(BaseModel)\n- target: str (required, the name of the entity it refers to)\n- description: Optional[str] = None\nhscaffold.model.module.spec.data.model.relation.exception (relation/exception/data_relation_exceptions.py): SEInvalidDataRelationException(SEInvalidModelException); SEDataRelationInvalidDescription, SEDataRelationInvalidTarget\n\nhscaffold.model.module.spec.data.model.entity.entity: class DataEntity(BaseModel)\n- name: str (required)\n- fields: List[DataField] = []\n- relations: List[DataRelation] = []\n- states: List[str] = []\n- invariants: List[str] = []\n- questions: List[str] = []\n- known: bool = True (False for an entity the record does not name, a proposal to add)\n- @model_validator(mode=\"after\") validate_unique_fields: two fields whose names are equal ignoring case raise SEDataEntityDuplicateField\n- def field(self, name: str) -> Optional[DataField]: the field whose name equals name ignoring case, else None\nhscaffold.model.module.spec.data.model.entity.exception (entity/exception/data_entity_exceptions.py): SEInvalidDataEntityException(SEInvalidModelException); SEDataEntityDuplicateField, SEDataEntityInvalidFields, SEDataEntityInvalidInvariants, SEDataEntityInvalidKnown, SEDataEntityInvalidName, SEDataEntityInvalidQuestions, SEDataEntityInvalidRelations, SEDataEntityInvalidStates\n\nhscaffold.model.module.spec.data.model.draft.draft: class DataModelDraft(BaseModel)\n- entities: List[DataEntity] = []\n- @model_validator(mode=\"after\") validate_unique_entities: two entities whose names are equal ignoring case raise SEDataModelDraftDuplicateEntity\n- def entity(self, name: str) -> Optional[DataEntity]: the entity whose name equals name ignoring case, else None\nhscaffold.model.module.spec.data.model.draft.exception (draft/exception/data_model_draft_exceptions.py): SEInvalidDataModelDraftException(SEInvalidModelException); SEDataModelDraftDuplicateEntity, SEDataModelDraftInvalidEntities\n\nhscaffold.model.extension.pack.code.model.enums\n- @unique class CodeModelKind(StrEnum): MIGRATION = \"migration\", MODEL = \"model\"\nhscaffold.model.extension.pack.code.model.model: class CodeModel(BaseModel)\n- LINE_MIN: ClassVar[int] = 1\n- kind: CodeModelKind (required)\n- name: str (required: the class name, or the table name of a migration)\n- file: str (required: the relative POSIX path)\n- line: int (required, >= LINE_MIN, a bool refused)\n- fields: List[str] = [] (stripped, non-empty, distinct; a repeated name raises SECodeModelInvalidFields)\nhscaffold.model.extension.pack.code.model.exception (code/model/exception/code_model_exceptions.py): SEInvalidCodeModelException(SEInvalidModelException); SECodeModelInvalidFields, SECodeModelInvalidFile, SECodeModelInvalidKind, SECodeModelInvalidLine, SECodeModelInvalidName",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "The Python pack reads the code's models and migrations",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K08"
    ],
    "files": [
      "src/hscaffold/extension/pack/pack.py",
      "src/hscaffold/extension/pack/python/python.py",
      "src/hscaffold/extension/pack/python/code/model/__init__.py",
      "src/hscaffold/extension/pack/python/code/model/model.py",
      "src/hscaffold/extension/pack/python/code/migration/__init__.py",
      "src/hscaffold/extension/pack/python/code/migration/migration.py"
    ],
    "brief": "Implement the language pack side of BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md): each language pack reads the code's models and migrations so that they can be checked against the data model pages. Under REQ-T02-01 (docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), this is an optional pack operation. Add LanguagePack.code_models next to tree_languages, not abstract and not in OPERATIONS, so that every registered pack still passes the registry's contract. Override it in PythonPack with the two new readers, which read the syntax tree with ast the way PythonCodeItemScanner (hscaffold.extension.pack.python.code.item.scanner) does and never import the scanned code. GenericPack and TypeScriptPack keep the base, so they see no change (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). A pack imports only the engine's models and interfaces, never another pack. Follow AGENT.md: one class per file, ClassVar constants, Google docstrings, loggers that store themselves, lazy logs, a WARNING for unparseable source, and the TICKET.md assumptions for which Python constructs count as models and migrations.\n\nInterface (the tests and the code meet on it): hscaffold.extension.pack.pack.LanguagePack gets a new optional operation, not abstract and not in OPERATIONS:\n- def code_models(self, path: str, source: str) -> List[CodeModel]: the models and migrations of one source file, [] in the base. GenericPack and TypeScriptPack do not override it.\nhscaffold.extension.pack.python.python.PythonPack overrides it:\n- def code_models(self, path: str, source: str) -> List[CodeModel]: [] for a path not ending in .py, else PythonModelReader().models(path, source) + PythonMigrationReader().columns(path, source)\n\nhscaffold.extension.pack.python.code.model.model: class PythonModelReader\n- BASES: ClassVar[Tuple[str, ...]] = (\"BaseModel\", \"SQLModel\", \"DeclarativeBase\", \"Base\")\n- DECORATORS: ClassVar[Tuple[str, ...]] = (\"dataclass\",)\n- COLUMN_CALLS: ClassVar[Tuple[str, ...]] = (\"Column\", \"mapped_column\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def models(self, path: str, source: str) -> List[CodeModel]: reads the syntax tree with ast, never importing or running the code. Each class whose base's last name is in BASES, or whose decorator's last name is in DECORATORS, gives CodeModel(kind=CodeModelKind.MODEL, name=<class name>, file=path, line=<class line>, fields=...). The fields are the class-level annotated names, leaving out ClassVar annotations and names that start with an underscore, plus the names assigned a call whose last name is in COLUMN_CALLS, in source order and distinct. A SyntaxError or ValueError gives [] and a warning, never a raise.\n\nhscaffold.extension.pack.python.code.migration.migration: class PythonMigrationReader\n- ADD_COLUMN: ClassVar[str] = \"add_column\"\n- CREATE_TABLE: ClassVar[str] = \"create_table\"\n- COLUMN: ClassVar[str] = \"Column\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def columns(self, path: str, source: str) -> List[CodeModel]: each call whose last name is ADD_COLUMN, with a string table name first, gives CodeModel(kind=CodeModelKind.MIGRATION, name=<table>, file=path, line=<call line>, fields=[<first string argument of its Column call>]). Each CREATE_TABLE call gives the first string argument of every Column call among its arguments. Unparseable source gives [] and a warning, never a raise.\n\nModels, written by another task: CodeModel in hscaffold.model.extension.pack.code.model.model (kind: CodeModelKind, name: str, file: str, line: int >= 1, fields: List[str] distinct) and CodeModelKind(StrEnum) in hscaffold.model.extension.pack.code.model.enums (MIGRATION = \"migration\", MODEL = \"model\").",
    "done_when": "uv run pytest tests/extension/pack -n 2 passes, and uv run pytest tests/convention -n 2 passes.",
    "interface": "hscaffold.extension.pack.pack.LanguagePack gets a new optional operation, not abstract and not in OPERATIONS:\n- def code_models(self, path: str, source: str) -> List[CodeModel]: the models and migrations of one source file, [] in the base. GenericPack and TypeScriptPack do not override it.\nhscaffold.extension.pack.python.python.PythonPack overrides it:\n- def code_models(self, path: str, source: str) -> List[CodeModel]: [] for a path not ending in .py, else PythonModelReader().models(path, source) + PythonMigrationReader().columns(path, source)\n\nhscaffold.extension.pack.python.code.model.model: class PythonModelReader\n- BASES: ClassVar[Tuple[str, ...]] = (\"BaseModel\", \"SQLModel\", \"DeclarativeBase\", \"Base\")\n- DECORATORS: ClassVar[Tuple[str, ...]] = (\"dataclass\",)\n- COLUMN_CALLS: ClassVar[Tuple[str, ...]] = (\"Column\", \"mapped_column\")\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def models(self, path: str, source: str) -> List[CodeModel]: reads the syntax tree with ast, never importing or running the code. Each class whose base's last name is in BASES, or whose decorator's last name is in DECORATORS, gives CodeModel(kind=CodeModelKind.MODEL, name=<class name>, file=path, line=<class line>, fields=...). The fields are the class-level annotated names, leaving out ClassVar annotations and names that start with an underscore, plus the names assigned a call whose last name is in COLUMN_CALLS, in source order and distinct. A SyntaxError or ValueError gives [] and a warning, never a raise.\n\nhscaffold.extension.pack.python.code.migration.migration: class PythonMigrationReader\n- ADD_COLUMN: ClassVar[str] = \"add_column\"\n- CREATE_TABLE: ClassVar[str] = \"create_table\"\n- COLUMN: ClassVar[str] = \"Column\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def columns(self, path: str, source: str) -> List[CodeModel]: each call whose last name is ADD_COLUMN, with a string table name first, gives CodeModel(kind=CodeModelKind.MIGRATION, name=<table>, file=path, line=<call line>, fields=[<first string argument of its Column call>]). Each CREATE_TABLE call gives the first string argument of every Column call among its arguments. Unparseable source gives [] and a warning, never a raise.\n\nModels, written by another task: CodeModel in hscaffold.model.extension.pack.code.model.model (kind: CodeModelKind, name: str, file: str, line: int >= 1, fields: List[str] distinct) and CodeModelKind(StrEnum) in hscaffold.model.extension.pack.code.model.enums (MIGRATION = \"migration\", MODEL = \"model\").",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "The storage gate, the data model errors and the resume order",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/spec/data/__init__.py",
      "src/hscaffold/module/spec/data/model/__init__.py",
      "src/hscaffold/module/spec/data/model/exception/__init__.py",
      "src/hscaffold/module/spec/data/model/exception/data_model_errors.py",
      "src/hscaffold/module/spec/data/model/gate/__init__.py",
      "src/hscaffold/module/spec/data/model/gate/gate.py",
      "src/hscaffold/module/setup/interview/mode/resume/resume.py"
    ],
    "brief": "Implement BR-F11-09 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md): the storage topics TT-34 and TT-35 wait until the person confirms that the personas and the entities are complete. The person can lift the gate and is never refused. Also implement error flow 1 of UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md): say what is missing. Write the SEDataModelError family modelled on hscaffold.module.spec.clarification.exception, under SESpecError (hscaffold.module.spec.exception), each error with its EXIT_CODE. Write StorageGate, building the gate answer as an InterviewAnswer and the new record by revalidation, as AnswerRecorder (hscaffold.module.setup.interview.answer.recorder) does. It never changes FT-06 or FT-11, because the agent and the gate never change a persona or an entity. Wire it into InterviewResume: next_topic skips the held storage topics, and resume() prints STORAGE_WAITING with the missing parts. A record without FT-06 or FT-11 keeps today's order (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Follow AGENT.md: an ERROR log just before each raise, lazy logs, the message-lines rule, and Google docstrings with Raises.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.data.model.exception re-exports, through a sorted __all__, the classes of exception/data_model_errors.py:\n- class SEDataModelError(SESpecError), with SESpecError from hscaffold.module.spec.exception: the base of the family\n- class SEDataModelAgentFailed(SEDataModelError)\n- class SEDataModelNotConfirmed(SEDataModelError)\n- class SEDataModelPageRefused(SEDataModelError)\nEach has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums) and is raised as Cls(message: str, action: str), like the other SESpecError subclasses.\n\nhscaffold.module.spec.data.model.gate.gate: class StorageGate\n- PERSONAS_TOPIC: ClassVar[str] = \"FT-06\"\n- ENTITIES_TOPIC: ClassVar[str] = \"FT-11\"\n- STORAGE_TOPICS: ClassVar[Tuple[str, ...]] = (\"TT-34\", \"TT-35\")\n- QUESTION: ClassVar[str] = \"Are the personas and the entities complete?\"\n- COMPLETE_OPTION: ClassVar[str] = \"complete\"\n- NOW_OPTION: ClassVar[str] = \"ask-storage-now\"\n- CONFIRMATION: ClassVar[str] = \"confirmation\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def state(self, record: InterviewRecord) -> StorageGateState\n- def missing(self, record: InterviewRecord) -> List[str]\n- def holds(self, record: InterviewRecord, topic_id: str) -> bool\n- def confirm(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord\n- def lift(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord\nSemantics:\n- A gate answer is an InterviewAnswer of the TT-35 topic (STORAGE_TOPICS[-1]): state answered, question QUESTION, option COMPLETE_OPTION or NOW_OPTION, given_by person, on the date given, and id \"TT-35.<n>\", where n is one more than the highest n of that topic. The topic's state is left as it is, and FT-06 and FT-11 are never changed.\n- state: NOT_APPLICABLE when the record has no FT-06 or no FT-11 topic, or both are not-applicable. LIFTED when the latest gate answer chose NOW_OPTION. OPEN when FT-06 and FT-11 are answered and the latest gate answer chose COMPLETE_OPTION. WAITING otherwise.\n- missing: [] unless the state is WAITING. Then, in that order, the ids among FT-06 and FT-11 that are not answered, or [CONFIRMATION] when both are answered.\n- holds: True only for a topic id of STORAGE_TOPICS while the state is WAITING.\n- confirm raises SEDataModelNotConfirmed, naming the missing topics, when FT-06 or FT-11 is not answered or the record has no TT-35 topic.\n- lift never raises, and returns the record unchanged when it has no TT-35 topic.\nImports: InterviewRecord from hscaffold.model.module.setup.interview.record.record, InterviewTopic from hscaffold.model.module.setup.interview.record.topic.topic, InterviewAnswer from hscaffold.model.module.setup.interview.answer.answer, AnswerState from hscaffold.model.module.setup.interview.answer.enums, TopicState from hscaffold.model.module.setup.interview.record.topic.enums, StorageGateState from hscaffold.model.module.spec.data.model.enums.\n\nWiring in hscaffold.module.setup.interview.mode.resume.resume.InterviewResume (every signature unchanged):\n- def next_topic(self, record: InterviewRecord) -> Optional[InterviewTopic] skips every topic for which StorageGate().holds(record, topic.id) is True, and next_question follows it.\n- New STORAGE_WAITING: ClassVar[str] = \"The storage topics wait until the personas and the entities are confirmed complete: {missing}.\", printed by resume(), with the missing parts joined by \", \", while the gate is WAITING and a STORAGE_TOPICS topic is pending, in progress or to review.",
    "done_when": "uv run pytest tests/module/spec/data/model/gate tests/module/spec/data/model/exception tests/module/setup/interview -n 2 passes, and uv run pytest tests/convention -n 2 passes.",
    "interface": "hscaffold.module.spec.data.model.exception re-exports, through a sorted __all__, the classes of exception/data_model_errors.py:\n- class SEDataModelError(SESpecError), with SESpecError from hscaffold.module.spec.exception: the base of the family\n- class SEDataModelAgentFailed(SEDataModelError)\n- class SEDataModelNotConfirmed(SEDataModelError)\n- class SEDataModelPageRefused(SEDataModelError)\nEach has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (hscaffold.core.exception.enums) and is raised as Cls(message: str, action: str), like the other SESpecError subclasses.\n\nhscaffold.module.spec.data.model.gate.gate: class StorageGate\n- PERSONAS_TOPIC: ClassVar[str] = \"FT-06\"\n- ENTITIES_TOPIC: ClassVar[str] = \"FT-11\"\n- STORAGE_TOPICS: ClassVar[Tuple[str, ...]] = (\"TT-34\", \"TT-35\")\n- QUESTION: ClassVar[str] = \"Are the personas and the entities complete?\"\n- COMPLETE_OPTION: ClassVar[str] = \"complete\"\n- NOW_OPTION: ClassVar[str] = \"ask-storage-now\"\n- CONFIRMATION: ClassVar[str] = \"confirmation\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def state(self, record: InterviewRecord) -> StorageGateState\n- def missing(self, record: InterviewRecord) -> List[str]\n- def holds(self, record: InterviewRecord, topic_id: str) -> bool\n- def confirm(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord\n- def lift(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord\nSemantics:\n- A gate answer is an InterviewAnswer of the TT-35 topic (STORAGE_TOPICS[-1]): state answered, question QUESTION, option COMPLETE_OPTION or NOW_OPTION, given_by person, on the date given, and id \"TT-35.<n>\", where n is one more than the highest n of that topic. The topic's state is left as it is, and FT-06 and FT-11 are never changed.\n- state: NOT_APPLICABLE when the record has no FT-06 or no FT-11 topic, or both are not-applicable. LIFTED when the latest gate answer chose NOW_OPTION. OPEN when FT-06 and FT-11 are answered and the latest gate answer chose COMPLETE_OPTION. WAITING otherwise.\n- missing: [] unless the state is WAITING. Then, in that order, the ids among FT-06 and FT-11 that are not answered, or [CONFIRMATION] when both are answered.\n- holds: True only for a topic id of STORAGE_TOPICS while the state is WAITING.\n- confirm raises SEDataModelNotConfirmed, naming the missing topics, when FT-06 or FT-11 is not answered or the record has no TT-35 topic.\n- lift never raises, and returns the record unchanged when it has no TT-35 topic.\nImports: InterviewRecord from hscaffold.model.module.setup.interview.record.record, InterviewTopic from hscaffold.model.module.setup.interview.record.topic.topic, InterviewAnswer from hscaffold.model.module.setup.interview.answer.answer, AnswerState from hscaffold.model.module.setup.interview.answer.enums, TopicState from hscaffold.model.module.setup.interview.record.topic.enums, StorageGateState from hscaffold.model.module.spec.data.model.enums.\n\nWiring in hscaffold.module.setup.interview.mode.resume.resume.InterviewResume (every signature unchanged):\n- def next_topic(self, record: InterviewRecord) -> Optional[InterviewTopic] skips every topic for which StorageGate().holds(record, topic.id) is True, and next_question follows it.\n- New STORAGE_WAITING: ClassVar[str] = \"The storage topics wait until the personas and the entities are confirmed complete: {missing}.\", printed by resume(), with the missing parts joined by \", \", while the gate is WAITING and a STORAGE_TOPICS topic is pending, in progress or to review.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "The data model agent contract, the drafting and the record",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K08",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/spec/data/model/agent/__init__.py",
      "src/hscaffold/module/spec/data/model/agent/agent.py",
      "src/hscaffold/module/spec/data/model/draft/__init__.py",
      "src/hscaffold/module/spec/data/model/draft/draft.py",
      "src/hscaffold/module/spec/data/model/record/__init__.py",
      "src/hscaffold/module/spec/data/model/record/record.py"
    ],
    "brief": "Implement steps 1 to 3 and 7 of UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md) under BR-F11-09 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md) and BR-F11-03. Step 1: the draft is made only once the personas and entities are confirmed complete, and otherwise the missing part is named. Steps 2 and 3: one agent call drafts the fields, relations, states and invariants, and a new entity is only a proposal. Step 7: the approved entities become TT-35 answers of the record. DataModelAgent is the abstract contract the headless agent and the tests' stand-ins implement, modelled on ProposalAgent (hscaffold.module.setup.interview.facilitation.agent.agent). DataModelDrafting never changes the record passed in: the agent drafts and never decides, and never changes a persona or an entity. DataModelRecord builds the answers and revalidates the record the way AnswerRecorder (hscaffold.module.setup.interview.answer.recorder) does. Follow AGENT.md: async methods after the sync ones in each banner section, ERROR logs before raises, lazy logs, and Google docstrings.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.data.model.agent.agent: class DataModelAgent(ABC)\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- @abstractmethod async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft: draft the entities from the confirmed personas, entities, use cases and business rules of the record. With given, the person's own model, it only checks that model and lists the gaps in each entity's questions. Raises SEDataModelAgentFailed when the AI tool call fails.\n\nhscaffold.module.spec.data.model.draft.draft: class DataModelDrafting\n- def __init__(self, agent: DataModelAgent, gate: Optional[StorageGate] = None, logger: Optional[Logger] = None) -> None\n- def known(self, record: InterviewRecord, name: str) -> bool: True when name appears, ignoring case, as whole words in the text of an answered answer of the FT-11 topic\n- async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft: raises SEDataModelNotConfirmed unless gate.state(record) is StorageGateState.OPEN, its message naming gate.missing(record), or FT-06 and FT-11 when that list is empty. Otherwise it calls agent.draft(record, given) once, lets SEDataModelAgentFailed through, and returns the draft with each entity's known set by known(). It never changes the record.\n\nhscaffold.module.spec.data.model.record.record: class DataModelRecord\n- TOPIC: ClassVar[str] = \"TT-35\"\n- QUESTION: ClassVar[str] = \"Approve the data model entity {name}?\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def text(self, entity: DataEntity) -> str: \"<name>: \" followed by its fields as name type, its relations, its states and its invariants, on one line\n- def name_of(self, text: str) -> Optional[str]: the text before the first \": \", or None\n- def write(self, record: InterviewRecord, entities: Sequence[DataEntity], person: str, on: date) -> InterviewRecord: adds one InterviewAnswer per entity to the TT-35 topic: state answered, question QUESTION.format(name=entity.name), answer text(entity), given_by person, on the date given, id \"TT-35.<n>\" continuing the topic's numbering. Every other topic is unchanged. Raises SEDataModelNotConfirmed when the record has no TT-35 topic.\n- def entities(self, record: InterviewRecord) -> List[str]: the names of the answered TT-35 answers written by write, in order and distinct\n\nAlso used, defined by other tasks: StorageGate (hscaffold.module.spec.data.model.gate.gate) with state(record) -> StorageGateState and missing(record) -> List[str]. Its gate answer is an answered TT-35 answer with question StorageGate.QUESTION and option StorageGate.COMPLETE_OPTION (\"complete\"). Also used: SEDataModelNotConfirmed and SEDataModelAgentFailed from hscaffold.module.spec.data.model.exception; DataEntity from hscaffold.model.module.spec.data.model.entity.entity; DataModelDraft from hscaffold.model.module.spec.data.model.draft.draft; StorageGateState from hscaffold.model.module.spec.data.model.enums; InterviewRecord from hscaffold.model.module.setup.interview.record.record.",
    "done_when": "uv run pytest tests/module/spec/data/model/draft tests/module/spec/data/model/record -n 2 passes, and uv run pytest tests/convention -n 2 passes.",
    "interface": "hscaffold.module.spec.data.model.agent.agent: class DataModelAgent(ABC)\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- @abstractmethod async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft: draft the entities from the confirmed personas, entities, use cases and business rules of the record. With given, the person's own model, it only checks that model and lists the gaps in each entity's questions. Raises SEDataModelAgentFailed when the AI tool call fails.\n\nhscaffold.module.spec.data.model.draft.draft: class DataModelDrafting\n- def __init__(self, agent: DataModelAgent, gate: Optional[StorageGate] = None, logger: Optional[Logger] = None) -> None\n- def known(self, record: InterviewRecord, name: str) -> bool: True when name appears, ignoring case, as whole words in the text of an answered answer of the FT-11 topic\n- async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft: raises SEDataModelNotConfirmed unless gate.state(record) is StorageGateState.OPEN, its message naming gate.missing(record), or FT-06 and FT-11 when that list is empty. Otherwise it calls agent.draft(record, given) once, lets SEDataModelAgentFailed through, and returns the draft with each entity's known set by known(). It never changes the record.\n\nhscaffold.module.spec.data.model.record.record: class DataModelRecord\n- TOPIC: ClassVar[str] = \"TT-35\"\n- QUESTION: ClassVar[str] = \"Approve the data model entity {name}?\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def text(self, entity: DataEntity) -> str: \"<name>: \" followed by its fields as name type, its relations, its states and its invariants, on one line\n- def name_of(self, text: str) -> Optional[str]: the text before the first \": \", or None\n- def write(self, record: InterviewRecord, entities: Sequence[DataEntity], person: str, on: date) -> InterviewRecord: adds one InterviewAnswer per entity to the TT-35 topic: state answered, question QUESTION.format(name=entity.name), answer text(entity), given_by person, on the date given, id \"TT-35.<n>\" continuing the topic's numbering. Every other topic is unchanged. Raises SEDataModelNotConfirmed when the record has no TT-35 topic.\n- def entities(self, record: InterviewRecord) -> List[str]: the names of the answered TT-35 answers written by write, in order and distinct\n\nAlso used, defined by other tasks: StorageGate (hscaffold.module.spec.data.model.gate.gate) with state(record) -> StorageGateState and missing(record) -> List[str]. Its gate answer is an answered TT-35 answer with question StorageGate.QUESTION and option StorageGate.COMPLETE_OPTION (\"complete\"). Also used: SEDataModelNotConfirmed and SEDataModelAgentFailed from hscaffold.module.spec.data.model.exception; DataEntity from hscaffold.model.module.spec.data.model.entity.entity; DataModelDraft from hscaffold.model.module.spec.data.model.draft.draft; StorageGateState from hscaffold.model.module.spec.data.model.enums; InterviewRecord from hscaffold.model.module.setup.interview.record.record.",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "The data model check: pages against each other and the code against the pages",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K08",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/spec/data/model/table/__init__.py",
      "src/hscaffold/module/spec/data/model/table/table.py",
      "src/hscaffold/module/spec/data/model/code/__init__.py",
      "src/hscaffold/module/spec/data/model/code/code.py",
      "src/hscaffold/module/spec/data/model/check/__init__.py",
      "src/hscaffold/module/spec/data/model/check/check.py",
      "src/hscaffold/module/spec/data/model/selection/__init__.py",
      "src/hscaffold/module/spec/data/model/selection/selection.py"
    ],
    "brief": "Implement BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md) as a semantic check under BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). It checks the data model pages against each other and the code's models and migrations, read by each language pack (REQ-T02-01, docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), against them. Each finding only asks, through SpecClarification, as a warning when there is no terminal, and never changes the exit code. A project with no entity page is not asked and its code is not scanned (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Model DataModelCheck on GlossaryCheck (hscaffold.module.spec.glossary.check.check): subclass SemanticCheck, build findings with _clarification, empty notices on each call, and never raise. Check that ENTITY_KIND equals the kind code SpecKindCatalog gives the entity pages (E-F<n>-NN). DataModelSelection chooses the data model check for the changed entity pages only, which is acceptance criterion 7 of TICKET.md. Do not change hscaffold.module.spec.check.check: its folder's README is held by ticket T3.11 (see the assumptions). Follow AGENT.md: one class per file, lazy logs, never log page text, and Google docstrings.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.data.model.table.table: class EntityTable\n- FIELDS_HEADING: ClassVar[str] = \"Fields\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def name(self, document: SpecDocument) -> str: the text of the page's first level-1 heading after its icon and its ID, such as \"# <icon> E-F1-01 Harness configuration\" giving \"Harness configuration\"\n- def heading_line(self, document: SpecDocument) -> int: the line, from 1, of the level-2 heading whose text ends with FIELDS_HEADING, else 1\n- def fields(self, document: SpecDocument) -> List[Tuple[int, DataField]]: one (line, DataField) per row of the first Markdown table under that heading, the header and separator rows left out. Column 1 is the name, backticks stripped. Column 2 is the type. Column 3 is required (\"no\" gives False, anything else True). Column 4 is the rule, None when empty or \"-\". A row that DataField refuses is skipped.\n\nhscaffold.module.spec.data.model.code.code: class DataModelCode\n- SKIPPED: ClassVar[Tuple[str, ...]] = (\".git\", \".venv\", \"node_modules\")\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def models(self, packs: Sequence[LanguagePack]) -> List[CodeModel]: walks root in sorted order, skipping the folders of SKIPPED and every hidden folder. For each pack and each file whose suffix is in pack.describe().extensions, it reads the file as UTF-8, skipping an unreadable or undecodable one with a warning, and calls pack.code_models(<path relative to root, POSIX>, text). The result is sorted by file, then line.\n\nhscaffold.module.spec.data.model.check.check: class DataModelCheck(SemanticCheck), with SemanticCheck from hscaffold.module.spec.check.semantic.semantic\n- NAME: ClassVar[ClarificationCheck] = ClarificationCheck.DATA_MODEL\n- ENTITY_KIND: ClassVar[str] = \"E\" (the kind code of the entity pages)\n- def __init__(self, root: Path, packs: Optional[Sequence[LanguagePack]] = None, pages: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n- def entity_pages(self, tree: SpecTree) -> List[SpecDocument]: the pages whose tree.kind_of(document).code is ENTITY_KIND, sorted by relative path, after the tree's pages are added\n- def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]: empties notices first. With no entity page, it returns [] and scans no code. (a) When one field name, equal ignoring case, has two types, compared stripped and ignoring case, on two entity pages, it gives one finding per name and type pair on the field's line of the later page. The finding names both pages, with options [\"Use <type1> as on <page1>\", \"Use <type2> as on <page2>\"]. (b) For each CodeModel of DataModelCode(root).models(packs) whose name matches an entity page's EntityTable.name, compared lower-case on letters and digits only, or after removing a trailing s from the code name, every field the page's Fields table lacks gives one finding on heading_line. The finding text is \"<file> line <line> gives <name> the field <field>, which <page> does not list.\" and the options are [\"Add <field> to <page>\", \"Keep <page> as it is and say why\"]. With packs None, it uses PackSet().packs(config) (hscaffold.module.setup.generation.pack.set). With pages given, it keeps only the findings on those relative pages, or the conflicts with one of their two pages among them. It never writes a page and never raises (BR-F4-08).\n\nhscaffold.module.spec.data.model.selection.selection: class DataModelSelection\n- PAGE_PATTERN: ClassVar[str] = r\"(^|/)data/e-[^/]+\\.md$\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def pages(self, changed: Sequence[str], folder: str) -> List[str]: the changed paths below folder that match PAGE_PATTERN, relative to folder, sorted and distinct\n- def check(self, root: Path, changed: Sequence[str], folder: str, packs: Optional[Sequence[LanguagePack]] = None) -> Optional[DataModelCheck]: None when pages() is empty, else DataModelCheck(root, packs, pages)\n\nUsed, defined by other tasks: LanguagePack.code_models(path: str, source: str) -> List[CodeModel] (hscaffold.extension.pack.pack); CodeModel and CodeModelKind (hscaffold.model.extension.pack.code.model); DataField (hscaffold.model.module.spec.data.model.field.field); ClarificationCheck and ClarificationFinding (hscaffold.model.module.spec.clarification); SpecTree and SpecDocument (hscaffold.module.spec.tree).",
    "done_when": "uv run pytest tests/module/spec/data/model/check tests/module/spec/data/model/table tests/module/spec/data/model/code tests/module/spec/data/model/selection tests/module/spec/check -n 2 passes, and uv run pytest tests/convention -n 2 passes.",
    "interface": "hscaffold.module.spec.data.model.table.table: class EntityTable\n- FIELDS_HEADING: ClassVar[str] = \"Fields\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def name(self, document: SpecDocument) -> str: the text of the page's first level-1 heading after its icon and its ID, such as \"# <icon> E-F1-01 Harness configuration\" giving \"Harness configuration\"\n- def heading_line(self, document: SpecDocument) -> int: the line, from 1, of the level-2 heading whose text ends with FIELDS_HEADING, else 1\n- def fields(self, document: SpecDocument) -> List[Tuple[int, DataField]]: one (line, DataField) per row of the first Markdown table under that heading, the header and separator rows left out. Column 1 is the name, backticks stripped. Column 2 is the type. Column 3 is required (\"no\" gives False, anything else True). Column 4 is the rule, None when empty or \"-\". A row that DataField refuses is skipped.\n\nhscaffold.module.spec.data.model.code.code: class DataModelCode\n- SKIPPED: ClassVar[Tuple[str, ...]] = (\".git\", \".venv\", \"node_modules\")\n- def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n- def models(self, packs: Sequence[LanguagePack]) -> List[CodeModel]: walks root in sorted order, skipping the folders of SKIPPED and every hidden folder. For each pack and each file whose suffix is in pack.describe().extensions, it reads the file as UTF-8, skipping an unreadable or undecodable one with a warning, and calls pack.code_models(<path relative to root, POSIX>, text). The result is sorted by file, then line.\n\nhscaffold.module.spec.data.model.check.check: class DataModelCheck(SemanticCheck), with SemanticCheck from hscaffold.module.spec.check.semantic.semantic\n- NAME: ClassVar[ClarificationCheck] = ClarificationCheck.DATA_MODEL\n- ENTITY_KIND: ClassVar[str] = \"E\" (the kind code of the entity pages)\n- def __init__(self, root: Path, packs: Optional[Sequence[LanguagePack]] = None, pages: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None\n- def entity_pages(self, tree: SpecTree) -> List[SpecDocument]: the pages whose tree.kind_of(document).code is ENTITY_KIND, sorted by relative path, after the tree's pages are added\n- def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]: empties notices first. With no entity page, it returns [] and scans no code. (a) When one field name, equal ignoring case, has two types, compared stripped and ignoring case, on two entity pages, it gives one finding per name and type pair on the field's line of the later page. The finding names both pages, with options [\"Use <type1> as on <page1>\", \"Use <type2> as on <page2>\"]. (b) For each CodeModel of DataModelCode(root).models(packs) whose name matches an entity page's EntityTable.name, compared lower-case on letters and digits only, or after removing a trailing s from the code name, every field the page's Fields table lacks gives one finding on heading_line. The finding text is \"<file> line <line> gives <name> the field <field>, which <page> does not list.\" and the options are [\"Add <field> to <page>\", \"Keep <page> as it is and say why\"]. With packs None, it uses PackSet().packs(config) (hscaffold.module.setup.generation.pack.set). With pages given, it keeps only the findings on those relative pages, or the conflicts with one of their two pages among them. It never writes a page and never raises (BR-F4-08).\n\nhscaffold.module.spec.data.model.selection.selection: class DataModelSelection\n- PAGE_PATTERN: ClassVar[str] = r\"(^|/)data/e-[^/]+\\.md$\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def pages(self, changed: Sequence[str], folder: str) -> List[str]: the changed paths below folder that match PAGE_PATTERN, relative to folder, sorted and distinct\n- def check(self, root: Path, changed: Sequence[str], folder: str, packs: Optional[Sequence[LanguagePack]] = None) -> Optional[DataModelCheck]: None when pages() is empty, else DataModelCheck(root, packs, pages)\n\nUsed, defined by other tasks: LanguagePack.code_models(path: str, source: str) -> List[CodeModel] (hscaffold.extension.pack.pack); CodeModel and CodeModelKind (hscaffold.model.extension.pack.code.model); DataField (hscaffold.model.module.spec.data.model.field.field); ClarificationCheck and ClarificationFinding (hscaffold.model.module.spec.clarification); SpecTree and SpecDocument (hscaffold.module.spec.tree).",
    "wave": 4
  },
  {
    "id": "K16",
    "title": "Update the READMEs of the pack, setup and model folders the ticket changes",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/extension/pack/README.md",
      "src/hscaffold/extension/pack/python/README.md",
      "src/hscaffold/module/setup/README.md",
      "src/hscaffold/model/README.md"
    ],
    "brief": "Update the README.md of each folder whose code the ticket changes, following TKT-29 (docs/harness/rules/tkt-29.md) and the readme skill (.claude/skills/readme/), keeping each one's shape and never touching a .graphify folder. In src/hscaffold/extension/pack/README.md, add the optional operation LanguagePack.code_models: why it exists (BR-F4-12, docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md, and REQ-T02-01, docs/specs/03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), that it is not in OPERATIONS, and that it returns [] by default. In src/hscaffold/extension/pack/python/README.md, add PythonModelReader and PythonMigrationReader: what counts as a model and as a migration, and that the code is read and never run. In src/hscaffold/module/setup/README.md, add that the resume order holds TT-34 and TT-35 until the personas and entities are confirmed complete, or the gate is lifted (BR-F11-09, docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md). In src/hscaffold/model/README.md, add the code model package hscaffold.model.extension.pack.code.model and the data model package hscaffold.model.module.spec.data.model wherever the README lists the model packages. Read the code of K08 to K10 for the facts.",
    "done_when": "python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack prints nothing, and so does each of python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/pack/python, --folder src/hscaffold/module/setup and --folder src/hscaffold/model.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "The entity review, the entity pages and the headless agent",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K08",
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/spec/data/model/review/__init__.py",
      "src/hscaffold/module/spec/data/model/review/review.py",
      "src/hscaffold/module/spec/data/model/page/__init__.py",
      "src/hscaffold/module/spec/data/model/page/page.py",
      "src/hscaffold/module/spec/data/model/agent/headless/__init__.py",
      "src/hscaffold/module/spec/data/model/agent/headless/headless.py"
    ],
    "brief": "Implement steps 3 to 5 and 7 of UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md). The draft is shown entity by entity on the question screen S-F11-01, with the recommended option first (BR-F11-04). The person approves, changes or rejects each entity, and an approved entity is the person's answer (BR-F11-03). An entity the record does not name is shown as a proposal to add, and it is never written unless approved (error flow 3). Approved entities become entity pages through the page creation of P3, SpecPageCreation (hscaffold.module.spec.page.creation). The headless agent drives the AI coding tool through AgentRunFactory as HeadlessProposalAgent (hscaffold.module.setup.interview.facilitation.agent.headless.headless) does, one call per draft (UC-F11-09, non-functional notes). Its brief is assembled in Python from ClassVar sentences, because conf/ and its README are held by other tickets (see the assumptions). Never log the text of an answer, a page or the agent's output, only counts and paths. Follow AGENT.md: ERROR logs before raises, keep each cause with raise ... from error, async methods after the sync ones, and Google docstrings. BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md) is the reason the pages carry typed Fields tables.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.data.model.review.review: class DataModelReview\n- APPROVE_KEY: ClassVar[str] = \"a\"\n- CHANGE_KEY: ClassVar[str] = \"c\"\n- REJECT_KEY: ClassVar[str] = \"r\"\n- CHOICE_QUESTION: ClassVar[str] = \"Approve, change or reject this entity\"\n- PROPOSAL_TEXT: ClassVar[str] = \"{name} is not in the record: approve it to add it.\"\n- ANSWER_FROM: ClassVar[str] = \"a terminal\"\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n- def show(self, entity: DataEntity, number: int, count: int) -> None: prints the entity's name, fields with their types, relations, states, invariants and questions, and PROPOSAL_TEXT for an entity whose known is False\n- def verdicts(self, draft: DataModelDraft) -> List[EntityVerdict]: for each entity in turn, show() it, then ask ChoicePrompt(console, CHOICE_QUESTION, ANSWER_FROM, choices, default=choices[0]).ask(). The choices are [APPROVE_KEY, CHANGE_KEY, REJECT_KEY] for a known entity and [REJECT_KEY, APPROVE_KEY, CHANGE_KEY] for an unknown one. SETerminalNonInteractiveError is let through.\n- def approved(self, draft: DataModelDraft, verdicts: Sequence[EntityVerdict]) -> DataModelDraft: the entities whose verdict is APPROVED, in order\n\nhscaffold.module.spec.data.model.page.page: class DataModelPages\n- KIND: ClassVar[str] = \"E\" (the kind code of the entity pages, E-F<n>-NN)\n- FIELDS_HEADING: ClassVar[str] = \"Fields\"\n- RELATIONS_HEADING: ClassVar[str] = \"Relations\"\n- LIFECYCLE_HEADING: ClassVar[str] = \"Lifecycle\"\n- def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, creation: Optional[SpecPageCreation] = None, logger: Optional[Logger] = None) -> None\n- def sections(self, entity: DataEntity) -> Dict[str, List[str]]: the body lines of each heading. FIELDS_HEADING holds a table \"| Field | Type | Required | Rule |\" with one row per field. RELATIONS_HEADING holds \"- <target>: <description>\" lines. LIFECYCLE_HEADING holds the states, then the invariants as bullets. A section with nothing to show holds \"None.\"\n- def write(self, entities: Sequence[DataEntity], owner: str) -> List[str]: writes nothing and returns [] for no entity. Otherwise it creates the pages with creation.create_all([SpecPageRequest(kind=KIND, owner=owner, title=entity.name), ...]), replaces the placeholder of each section whose heading ends with a key of sections() by its lines, and returns the pages' paths relative to the project root, in entity order. Raises SEDataModelPageRefused, keeping the cause, when the creation raises an SESpecError.\n\nhscaffold.module.spec.data.model.agent.headless.headless: class HeadlessDataModelAgent(DataModelAgent)\n- TIMEOUT_S: ClassVar[int] = 600\n- ENTITIES_KEY: ClassVar[str] = \"entities\"\n- def __init__(self, root: Path, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None\n- def brief(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> str: lists the answered answers of FT-06 (personas), FT-11 (entities) and the other answered topics of the functional part. It asks, as one JSON object {\"entities\": [...]} in DataModelDraft's shape, for each entity's fields with types, relations, states, invariants and questions. It says never to add or change a persona or an entity, and to name a new entity only as a proposal. With given, it asks only to check that model and list the gaps as questions.\n- def read(self, text: str) -> DataModelDraft: the last JSON object of text that holds ENTITIES_KEY, validated as DataModelDraft. Raises SEDataModelAgentFailed, keeping the cause, when there is none or it is invalid.\n- async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft: runs one agent through AgentRunFactory and AgentRequest, as HeadlessProposalAgent of hscaffold.module.setup.interview.facilitation.agent.headless.headless does, then calls read(). Raises SEDataModelAgentFailed when the run fails (SEAgentRunError) or the output is unreadable.\n\nBase class, written by another task: hscaffold.module.spec.data.model.agent.agent.DataModelAgent(ABC), with __init__(self, logger: Optional[Logger] = None) and the abstract async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft.\nImports: EntityVerdict from hscaffold.model.module.spec.data.model.enums; DataEntity from hscaffold.model.module.spec.data.model.entity.entity; DataModelDraft from hscaffold.model.module.spec.data.model.draft.draft; SEDataModelAgentFailed and SEDataModelPageRefused from hscaffold.module.spec.data.model.exception; SpecPageCreation from hscaffold.module.spec.page.creation; SpecPageRequest from hscaffold.model.module.spec.page.request; ScopeRoots from hscaffold.model.module.lifecycle.root.roots; ChoicePrompt from hscaffold.core.terminal.prompt.choice.choice; TerminalConsole from hscaffold.core.terminal.output.console.console; AiToolAdapter from hscaffold.extension.adapter.ai.tool.",
    "done_when": "uv run pytest tests/module/spec/data/model/review tests/module/spec/data/model/page tests/module/spec/data/model/agent -n 2 passes, and uv run pytest tests/convention -n 2 passes.",
    "interface": "hscaffold.module.spec.data.model.review.review: class DataModelReview\n- APPROVE_KEY: ClassVar[str] = \"a\"\n- CHANGE_KEY: ClassVar[str] = \"c\"\n- REJECT_KEY: ClassVar[str] = \"r\"\n- CHOICE_QUESTION: ClassVar[str] = \"Approve, change or reject this entity\"\n- PROPOSAL_TEXT: ClassVar[str] = \"{name} is not in the record: approve it to add it.\"\n- ANSWER_FROM: ClassVar[str] = \"a terminal\"\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n- def show(self, entity: DataEntity, number: int, count: int) -> None: prints the entity's name, fields with their types, relations, states, invariants and questions, and PROPOSAL_TEXT for an entity whose known is False\n- def verdicts(self, draft: DataModelDraft) -> List[EntityVerdict]: for each entity in turn, show() it, then ask ChoicePrompt(console, CHOICE_QUESTION, ANSWER_FROM, choices, default=choices[0]).ask(). The choices are [APPROVE_KEY, CHANGE_KEY, REJECT_KEY] for a known entity and [REJECT_KEY, APPROVE_KEY, CHANGE_KEY] for an unknown one. SETerminalNonInteractiveError is let through.\n- def approved(self, draft: DataModelDraft, verdicts: Sequence[EntityVerdict]) -> DataModelDraft: the entities whose verdict is APPROVED, in order\n\nhscaffold.module.spec.data.model.page.page: class DataModelPages\n- KIND: ClassVar[str] = \"E\" (the kind code of the entity pages, E-F<n>-NN)\n- FIELDS_HEADING: ClassVar[str] = \"Fields\"\n- RELATIONS_HEADING: ClassVar[str] = \"Relations\"\n- LIFECYCLE_HEADING: ClassVar[str] = \"Lifecycle\"\n- def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, creation: Optional[SpecPageCreation] = None, logger: Optional[Logger] = None) -> None\n- def sections(self, entity: DataEntity) -> Dict[str, List[str]]: the body lines of each heading. FIELDS_HEADING holds a table \"| Field | Type | Required | Rule |\" with one row per field. RELATIONS_HEADING holds \"- <target>: <description>\" lines. LIFECYCLE_HEADING holds the states, then the invariants as bullets. A section with nothing to show holds \"None.\"\n- def write(self, entities: Sequence[DataEntity], owner: str) -> List[str]: writes nothing and returns [] for no entity. Otherwise it creates the pages with creation.create_all([SpecPageRequest(kind=KIND, owner=owner, title=entity.name), ...]), replaces the placeholder of each section whose heading ends with a key of sections() by its lines, and returns the pages' paths relative to the project root, in entity order. Raises SEDataModelPageRefused, keeping the cause, when the creation raises an SESpecError.\n\nhscaffold.module.spec.data.model.agent.headless.headless: class HeadlessDataModelAgent(DataModelAgent)\n- TIMEOUT_S: ClassVar[int] = 600\n- ENTITIES_KEY: ClassVar[str] = \"entities\"\n- def __init__(self, root: Path, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None\n- def brief(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> str: lists the answered answers of FT-06 (personas), FT-11 (entities) and the other answered topics of the functional part. It asks, as one JSON object {\"entities\": [...]} in DataModelDraft's shape, for each entity's fields with types, relations, states, invariants and questions. It says never to add or change a persona or an entity, and to name a new entity only as a proposal. With given, it asks only to check that model and list the gaps as questions.\n- def read(self, text: str) -> DataModelDraft: the last JSON object of text that holds ENTITIES_KEY, validated as DataModelDraft. Raises SEDataModelAgentFailed, keeping the cause, when there is none or it is invalid.\n- async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft: runs one agent through AgentRunFactory and AgentRequest, as HeadlessProposalAgent of hscaffold.module.setup.interview.facilitation.agent.headless.headless does, then calls read(). Raises SEDataModelAgentFailed when the run fails (SEAgentRunError) or the output is unreadable.\n\nBase class, written by another task: hscaffold.module.spec.data.model.agent.agent.DataModelAgent(ABC), with __init__(self, logger: Optional[Logger] = None) and the abstract async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft.\nImports: EntityVerdict from hscaffold.model.module.spec.data.model.enums; DataEntity from hscaffold.model.module.spec.data.model.entity.entity; DataModelDraft from hscaffold.model.module.spec.data.model.draft.draft; SEDataModelAgentFailed and SEDataModelPageRefused from hscaffold.module.spec.data.model.exception; SpecPageCreation from hscaffold.module.spec.page.creation; SpecPageRequest from hscaffold.model.module.spec.page.request; ScopeRoots from hscaffold.model.module.lifecycle.root.roots; ChoicePrompt from hscaffold.core.terminal.prompt.choice.choice; TerminalConsole from hscaffold.core.terminal.output.console.console; AiToolAdapter from hscaffold.extension.adapter.ai.tool.",
    "wave": 5
  },
  {
    "id": "K13",
    "title": "The data model flow from the confirmation to the approved pages",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K10",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/spec/data/model/model.py",
      "docs/technical/interfaces/language-pack.md"
    ],
    "brief": "Write DataModelFlow, which joins the steps of UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md) under BR-F11-09 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md): ask whether the personas and entities are complete (recommended option first, and \"ask storage now\" is never refused), draft, review entity by entity, redraft a changed entity once, record the approved entities in INTERVIEW.md, and write their pages. Nothing is written before the person approves, and nothing at all on an error flow. Use the classes of K10, K11 and K12 as their interfaces state, and read and write INTERVIEW.md with InterviewRecordFile (hscaffold.module.setup.interview.record.record), as InterviewResume does. The flow is not wired to a command: src/hscaffold/command/ is held by tickets T3.11 and T6.09 (see the assumptions). Follow AGENT.md: Google docstrings with Raises, an INFO log of what was done, never logging an answer's text, and async methods after the sync ones.\n\nInterface (the tests and the code meet on it): hscaffold.module.spec.data.model.model: class DataModelFlow\n- CONFIRM_KEYS: ClassVar[Tuple[str, ...]] = (\"c\", \"n\", \"w\"), standing for complete (StorageGate.confirm), ask storage now (StorageGate.lift) and wait, the first being the default\n- NOW_TEXT: ClassVar[str] = \"Storage is asked now: answer TT-34 and TT-35 by hand.\"\n- NOTHING_TEXT: ClassVar[str] = \"No entity was approved, so nothing was written.\"\n- WROTE_TEXT: ClassVar[str] = \"Wrote {path}.\"\n- ANSWER_FROM: ClassVar[str] = \"a terminal\"\n- def __init__(self, roots: ScopeRoots, agent: DataModelAgent, owner: str, person: str, folder: Optional[str] = None, today: Optional[date] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n- async def run(self, given: Optional[DataModelDraft] = None) -> ExitCode\nWhat run does:\n1. Reads roots.project / InterviewRecordFile.RECORD_PATH with InterviewRecordFile (hscaffold.module.setup.interview.record.record).\n2. When StorageGate().state(record) is WAITING and missing(record) == [StorageGate.CONFIRMATION], it asks StorageGate.QUESTION with ChoicePrompt(console, QUESTION, ANSWER_FROM, list(CONFIRM_KEYS), default=CONFIRM_KEYS[0]). \"c\" confirms, writes INTERVIEW.md and goes on. \"n\" lifts the gate, writes INTERVIEW.md, prints NOW_TEXT and returns ExitCode.SUCCESS. \"w\" returns ExitCode.SUCCESS and writes nothing.\n3. Calls DataModelDrafting(agent).draft(record, given). SEDataModelNotConfirmed and SEDataModelAgentFailed are let through, and nothing is written.\n4. Calls DataModelReview(console).verdicts(draft). The entities marked CHANGED are redrafted once with agent.draft(record, given=<the draft of those entities>) and asked again, and a second CHANGED counts as REJECTED.\n5. With no APPROVED entity, prints NOTHING_TEXT and returns ExitCode.SUCCESS, writing nothing.\n6. Otherwise, writes DataModelRecord().write(record, approved, person, today) to INTERVIEW.md, then DataModelPages(roots, folder).write(approved, owner), printing WROTE_TEXT for each page, and returns ExitCode.SUCCESS.\nRaises SEDataModelNotConfirmed, SEDataModelAgentFailed, SEDataModelPageRefused and SETerminalNonInteractiveError.\n\nUsed, defined by other tasks:\n- DataModelAgent(ABC) in hscaffold.module.spec.data.model.agent.agent, with the abstract async draft(self, record, given=None) -> DataModelDraft\n- StorageGate in hscaffold.module.spec.data.model.gate.gate: QUESTION, CONFIRMATION, state, missing, confirm(record, person, on), lift(record, person, on)\n- DataModelDrafting in hscaffold.module.spec.data.model.draft.draft\n- DataModelReview in hscaffold.module.spec.data.model.review.review, with verdicts(draft) -> List[EntityVerdict] and approved(draft, verdicts) -> DataModelDraft, its keys a, c and r\n- DataModelRecord in hscaffold.module.spec.data.model.record.record, with write(record, entities, person, on) and entities(record)\n- DataModelPages in hscaffold.module.spec.data.model.page.page, with write(entities, owner) -> List[str]\n- exceptions from hscaffold.module.spec.data.model.exception\n- models DataEntity, DataModelDraft and EntityVerdict from hscaffold.model.module.spec.data.model",
    "done_when": "uv run pytest tests/module/spec/data/model -n 2 passes, and uv run pytest tests/convention -n 2 passes.",
    "interface": "hscaffold.module.spec.data.model.model: class DataModelFlow\n- CONFIRM_KEYS: ClassVar[Tuple[str, ...]] = (\"c\", \"n\", \"w\"), standing for complete (StorageGate.confirm), ask storage now (StorageGate.lift) and wait, the first being the default\n- NOW_TEXT: ClassVar[str] = \"Storage is asked now: answer TT-34 and TT-35 by hand.\"\n- NOTHING_TEXT: ClassVar[str] = \"No entity was approved, so nothing was written.\"\n- WROTE_TEXT: ClassVar[str] = \"Wrote {path}.\"\n- ANSWER_FROM: ClassVar[str] = \"a terminal\"\n- def __init__(self, roots: ScopeRoots, agent: DataModelAgent, owner: str, person: str, folder: Optional[str] = None, today: Optional[date] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n- async def run(self, given: Optional[DataModelDraft] = None) -> ExitCode\nWhat run does:\n1. Reads roots.project / InterviewRecordFile.RECORD_PATH with InterviewRecordFile (hscaffold.module.setup.interview.record.record).\n2. When StorageGate().state(record) is WAITING and missing(record) == [StorageGate.CONFIRMATION], it asks StorageGate.QUESTION with ChoicePrompt(console, QUESTION, ANSWER_FROM, list(CONFIRM_KEYS), default=CONFIRM_KEYS[0]). \"c\" confirms, writes INTERVIEW.md and goes on. \"n\" lifts the gate, writes INTERVIEW.md, prints NOW_TEXT and returns ExitCode.SUCCESS. \"w\" returns ExitCode.SUCCESS and writes nothing.\n3. Calls DataModelDrafting(agent).draft(record, given). SEDataModelNotConfirmed and SEDataModelAgentFailed are let through, and nothing is written.\n4. Calls DataModelReview(console).verdicts(draft). The entities marked CHANGED are redrafted once with agent.draft(record, given=<the draft of those entities>) and asked again, and a second CHANGED counts as REJECTED.\n5. With no APPROVED entity, prints NOTHING_TEXT and returns ExitCode.SUCCESS, writing nothing.\n6. Otherwise, writes DataModelRecord().write(record, approved, person, today) to INTERVIEW.md, then DataModelPages(roots, folder).write(approved, owner), printing WROTE_TEXT for each page, and returns ExitCode.SUCCESS.\nRaises SEDataModelNotConfirmed, SEDataModelAgentFailed, SEDataModelPageRefused and SETerminalNonInteractiveError.\n\nUsed, defined by other tasks:\n- DataModelAgent(ABC) in hscaffold.module.spec.data.model.agent.agent, with the abstract async draft(self, record, given=None) -> DataModelDraft\n- StorageGate in hscaffold.module.spec.data.model.gate.gate: QUESTION, CONFIRMATION, state, missing, confirm(record, person, on), lift(record, person, on)\n- DataModelDrafting in hscaffold.module.spec.data.model.draft.draft\n- DataModelReview in hscaffold.module.spec.data.model.review.review, with verdicts(draft) -> List[EntityVerdict] and approved(draft, verdicts) -> DataModelDraft, its keys a, c and r\n- DataModelRecord in hscaffold.module.spec.data.model.record.record, with write(record, entities, person, on) and entities(record)\n- DataModelPages in hscaffold.module.spec.data.model.page.page, with write(entities, owner) -> List[str]\n- exceptions from hscaffold.module.spec.data.model.exception\n- models DataEntity, DataModelDraft and EntityVerdict from hscaffold.model.module.spec.data.model",
    "wave": 6
  },
  {
    "id": "K15",
    "title": "READMEs of the two new data model packages",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K10",
      "K11",
      "K12",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/spec/data/model/README.md",
      "src/hscaffold/model/module/spec/data/model/README.md"
    ],
    "brief": "Write the README.md of the two new packages, following TKT-29 (docs/harness/rules/tkt-29.md) and the readme skill (.claude/skills/readme/): the root README's header, the sections in order, prose on how it works, and a Mermaid diagram. Write \"> No code graph: graphs are drawn when the phase ends (TKT-29).\" in place of a graph, and never create or draw a .graphify folder. src/hscaffold/module/spec/data/model/README.md explains three things. First, the storage gate of BR-F11-09 (docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md). Second, the flow of UC-F11-09 (docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md): confirmation, agent draft, review, record and pages. Third, the data model check of BR-F4-12 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md) under BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md): it asks only, never changes the exit code, and gives no question to a project without entity pages (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). src/hscaffold/model/module/spec/data/model/README.md lists each model, field, default and exception, in the shape of the other model READMEs. Read the code of K08 to K14 for the facts and state nothing it does not do. The parent READMEs, src/hscaffold/module/spec/README.md and src/hscaffold/model/module/spec/README.md, are held by ticket T3.11 and are not changed here.",
    "done_when": "python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec/data/model prints nothing, and so does python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec/data/model.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
