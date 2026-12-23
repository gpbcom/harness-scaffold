# 🎫 T8.01: Fleet contracts

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🗃️ E-F8-01](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md)
- [🗃️ E-F8-02](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md)
- [🗃️ E-F8-03](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md)
- [🗃️ E-F8-04](../../specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md)
- [📜 D21](../../specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)
- [📜 D37](../../specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)
- [📏 BR-F8-03 Every bug cites the specification it contradicts](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md)
- [📝 UC-F8-01 Draw the personas from the specifications](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md)
- [📝 UC-F8-02 Plan the scenarios of a release](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md)
- [📝 UC-F8-04 Judge the results deterministically](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md)
- [📜 D14 The QA fleet is a module built with Harness-Scaffold](../../specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T8.01 delivers the seven contracts of the QA fleet (persona, scenario, verdict, bug report, release manifest, release event, release verdict). Each has a Pydantic model in src/hscaffold/model/module/qa/, and a JSON Schema file and a JSON example in src/hscaffold/module/qa/contract/. One class, FleetContract, serves the schema and the example and reads a YAML or JSON file into its model. The test-environment contract is documentation only, in the README of module/qa.

The plan has 22 tasks in 6 waves. Nine test-writers start together. The shared base model and enums follow, then five independent model tasks in parallel, then the release verdict (which extends the run verdict's base), then FleetContract, the schemas and examples, and the three README tasks.

Two points to check at approval. First, tests/contract/README.md is held by T4.11 (committed, not merged), and the harness requires the plan that adds tests/contract/qa/ to own it, so this ticket waits for T4.11 to merge. Second, the jsonschema package is neither a dependency nor in uv.lock, and pyproject.toml and uv.lock are held by T4.11 and T5.28, so the schemas are checked by a small checker in tests/contract/qa/ and no dependency is added.

## 🧐 Assumptions

- The roadmap row names no business rule or use case for this ticket: its acceptance criteria cite BR-F8-03 and the use cases that create or read the entities, as the entity pages say, and take the criteria from the roadmap row's "Done when" and the entity pages' "Format and validation".
- The release manifest, the release event and the feature request have no entity page in F8: only their names and, for the manifest, its content (the specification IDs a build delivers) come from the roadmap row. Their fields are left to the plan and recorded there. The feature request is not delivered here, as the roadmap does not list it among the eight contracts of E-F8-01 to E-F8-04 plus manifest, event and verdict, and P8 builds no feature-request channel.
- The test-environment contract is Proposed and optional per project, so it is delivered as documentation only.
- The entity pages and the roadmap row are Proposed pages waiting for the owner's confirmation; their "(Proposed)" values (paths, skill patience, defaults) are not fixed by this ticket.
- Platforms is linked as a budget because the roadmap row demands the tests pass on the three systems; no measure beyond that is given for this ticket.
- T4.11 holds tests/contract/README.md and tests/contract/.graphify/graph.svg. The plan check (TKT-29) wants one task to own the README and graph of every README folder above the plan's files, and the ticket places its tests in tests/contract/qa/, so K22 owns both and the ticket waits for T4.11 to merge. No other file of the plan is held by an open ticket.
- The models are in src/hscaffold/model/module/qa/, not in the src/hscaffold/model/qa/ of the roadmap row and of criterion 8. D54, AGENT.md and the repository layout give model/ the same folders as the code (model/{module,engine,extension,core}/), and the models of every other module are there. Criterion 8 is read on that folder.
- No JSON Schema library is added. jsonschema is neither a dependency nor in uv.lock, and pyproject.toml and uv.lock are held by T4.11 and T5.28. The schemas are checked by SchemaChecker, a small class in tests/contract/qa/ that covers the keywords the contracts use and reports any other. A library can replace it later without changing the schemas.
- The schemas and the examples are JSON files beside the module, as the ticket places them. The persona and the scenario are YAML in a project, but the data-placement rule (D56) allows YAML only in src/hscaffold/conf/, and JSON is valid YAML, so their examples ship as JSON. FleetContract reads both formats.
- The specification IDs a contract cites are those of the product under test (UC-A1-04, U03), which the engine's SpecId model refuses. The fleet uses a wider pattern: upper-case letters and digits in parts joined by dashes, with at least one digit.
- A model alone cannot know which IDs exist. The persona, the scenario, the bug and the manifest refuse an unknown ID when the caller gives the list of known IDs in the validation context, and check only the form otherwise. T8.02 and T8.03 give that list. The existence of a scenario's persona is left to T8.03.
- Release manifest, with no entity page: release, build, spec-checksum, delivers (the specification IDs the build delivers) and later (an ID to the release that delivers it, from UC-F8-02, alternative flow 4). The checksum comes from the comparison of two specification bundles in UC-F8-02 and the run key in UC-F8-03.
- Release event, with no entity page: release, build, the path of the manifest, and the optional public address of the test environment (qa.target.url in UC-F8-03). An address with a user name or a password is refused.
- Release verdict: the small event of E-F8-03 (Relations): the status, the persona verdicts, the counts and a link to the report, with the run-id added so that the pipeline can tell which run it is about.
- The fingerprint is joined with a dash (bug-5c0d2f19a7e3b641), as the examples of E-F8-04 show and D38 asks, although the rule of the field says an underscore.
- The bug report checks only the form of the fingerprint and that its prefix fits the kind. E-F8-04 also refuses one that does not match its parts, but the record holds neither the surface nor the symptom class, and the computation is T8.06's. A not-yet-delivered finding has no prefix on the page, so any of the four is accepted.
- The clock of a scenario is optional, as the field table of E-F8-02 says, although its Format section refuses a missing clock: a product with no test-environment contract has no clock control (UC-F8-03). A clock without an offset is refused, and at least one fixture is required.
- The status of a persona also accepts retired, from the lifecycle of E-F8-01, beside the draft and approved of its field table.
- The coverage of a verdict is an object with covered and delivered, whose ratio gives the 0.88 of the example, because E-F8-03 types it as an object. The findings with neither a severity nor an impact are counted under unrated, a name the page does not give.
- The verdict models check the status against the findings with the rules of E-F8-03, read from the counts and the persona verdicts. A degraded run whose personas are all usable has the status pass-with-findings, since it cannot pass. The counted S1 bugs are taken as open bugs on delivered items.
- The 25 words of a quote are a constant of the model. Making them configurable (qa.quote-max-words, Proposed in BR-F8-03) is left to the ticket that reads the qa section of harness.yaml.
- The patterns of a token, a cookie or an authorisation header are constants of the bug report model, because a model reads no configuration file and the page lists no pattern.
- The test-environment contract is a section of src/hscaffold/module/qa/README.md. A page of docs/technical/ would need mkdocs.yml and the indexes T4.11 holds. The section names the operations, their inputs and their answers, and no transport, which the specifications do not give.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09) | 8 of 9 |
| 2 | [K10](#k10) | 1 of 1 |
| 3 | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | 5 of 5 |
| 4 | [K16](#k16) | 1 of 1 |
| 5 | [K17](#k17), [K21](#k21) | 2 of 2 |
| 6 | [K18](#k18), [K19](#k19) | 2 of 2 |
| 7 | [K20](#k20), [K22](#k22) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the base model and the shared enums | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K02](#k02) Tests of the persona model | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K03](#k03) Tests of the scenario model | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K04](#k04) Tests of the run verdict models | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K05](#k05) Tests of the bug report model | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K06](#k06) Tests of the release manifest and the release event | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K07](#k07) Tests of the release verdict | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K08](#k08) Contract tests of the schemas and the examples | 🧪 test-writer | none | [K18](#k18), [K19](#k19) |
| 1 | [K09](#k09) Tests of the contract reader and its errors | 🧪 test-writer | none | [K17](#k17) |
| 2 | [K10](#k10) Base model and shared enums of the fleet | 🐍 implementer | [K01](#k01) | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) |
| 3 | [K11](#k11) Persona model | 🐍 implementer | [K02](#k02), [K10](#k10) | [K17](#k17), [K21](#k21) |
| 3 | [K12](#k12) Scenario model | 🐍 implementer | [K03](#k03), [K10](#k10) | [K17](#k17), [K21](#k21) |
| 3 | [K13](#k13) Run verdict models | 🐍 implementer | [K04](#k04), [K10](#k10) | [K16](#k16) |
| 3 | [K14](#k14) Bug report model | 🐍 implementer | [K05](#k05), [K10](#k10) | [K17](#k17), [K21](#k21) |
| 3 | [K15](#k15) Release manifest and release event models | 🐍 implementer | [K06](#k06), [K10](#k10) | [K17](#k17), [K21](#k21) |
| 4 | [K16](#k16) Release verdict model | 🐍 implementer | [K07](#k07), [K13](#k13) | [K17](#k17), [K21](#k21) |
| 5 | [K17](#k17) Contract reader and its errors | 🐍 implementer | [K09](#k09), [K11](#k11), [K12](#k12), [K14](#k14), [K15](#k15), [K16](#k16) | [K18](#k18), [K19](#k19) |
| 5 | [K21](#k21) README of the QA models | 📝 doc-writer | [K11](#k11), [K12](#k12), [K14](#k14), [K15](#k15), [K16](#k16) | none |
| 6 | [K18](#k18) Schemas and examples of the persona, the scenario and the bug report | 🐍 implementer | [K08](#k08), [K17](#k17) | [K20](#k20), [K22](#k22) |
| 6 | [K19](#k19) Schemas and examples of the verdicts, the manifest and the event | 🐍 implementer | [K08](#k08), [K17](#k17) | [K20](#k20), [K22](#k22) |
| 7 | [K20](#k20) README of the QA module, with the test-environment contract | 📝 doc-writer | [K18](#k18), [K19](#k19) | none |
| 7 | [K22](#k22) README of the contract suite | 📝 doc-writer | [K18](#k18), [K19](#k19) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the base model and the shared enums"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the persona model"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the scenario model"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the run verdict models"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the bug report model"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the release manifest and the release event"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the release verdict"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Contract tests of the schemas and the examples"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of the contract reader and its errors"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Base model and shared enums of the fleet"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Persona model"]:::implementer
    K12["K12 · 🐍 implementer<br/>Scenario model"]:::implementer
    K13["K13 · 🐍 implementer<br/>Run verdict models"]:::implementer
    K14["K14 · 🐍 implementer<br/>Bug report model"]:::implementer
    K15["K15 · 🐍 implementer<br/>Release manifest and release event models"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K16["K16 · 🐍 implementer<br/>Release verdict model"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K17["K17 · 🐍 implementer<br/>Contract reader and its errors"]:::implementer
    K21["K21 · 📝 doc-writer<br/>README of the QA models"]:::doc_writer
  end
  subgraph W6["Wave 6"]
    direction TB
    K18["K18 · 🐍 implementer<br/>Schemas and examples of the persona, the scenario and the bug report"]:::implementer
    K19["K19 · 🐍 implementer<br/>Schemas and examples of the verdicts, the manifest and the event"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K20["K20 · 📝 doc-writer<br/>README of the QA module, with the test-environment contract"]:::doc_writer
    K22["K22 · 📝 doc-writer<br/>README of the contract suite"]:::doc_writer
  end
  K01 --> K10
  K02 --> K11
  K10 --> K11
  K03 --> K12
  K10 --> K12
  K04 --> K13
  K10 --> K13
  K05 --> K14
  K10 --> K14
  K06 --> K15
  K10 --> K15
  K07 --> K16
  K13 --> K16
  K09 --> K17
  K11 --> K17
  K12 --> K17
  K14 --> K17
  K15 --> K17
  K16 --> K17
  K11 --> K21
  K12 --> K21
  K14 --> K21
  K15 --> K21
  K16 --> K21
  K08 --> K18
  K17 --> K18
  K08 --> K19
  K17 --> K19
  K18 --> K20
  K19 --> K20
  K18 --> K22
  K19 --> K22
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the base model and the shared enums

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/module/qa/test_model.py`
- `tests/model/module/qa/test_enums.py`

**Done when:** `uv run ruff check tests/model/module/qa` and `uv run ruff format --check tests/model/module/qa` pass, and `uv run pytest tests/model/module/qa/test_model.py tests/model/module/qa/test_enums.py -n 2` fails only because hscaffold.model.module.qa does not exist yet.

**Brief:**

Write the tests of the base of every QA fleet model and of the enums several contracts share, before the code exists.

Read: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md (E-F8-01), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md (E-F8-04), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37), docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md (D21), and AGENT.md (Tests). Follow the shape of tests/model/module/spec/check/test_enums.py for the enums.

test_model.py, class TestQaModel: declare one small sample subclass of QaModel inside a fixture or a test (never a second class at module level), with one two-word field and one defaulted field. Check that the key is read in kebab-case and by its Python name, that it is written in kebab-case, that an unknown key is refused with pydantic.ValidationError, that the model is frozen. Check the public patterns on good and bad values: SPEC_ID_PATTERN accepts U03, UC-A1-04, BR-F4-08, D25 and refuses lower case, an ID without a digit, a trailing dash and an empty string; SLUG_PATTERN accepts field-technician and refuses Field, a_b and a--b. Do not test the private helpers: the tests of each model cover them.

test_enums.py, one class TestEnums: the pinned values of each enum in their order, and an unknown value refused.

Style: from __future__ import annotations first, no docstrings needed, names as sentences, no unittest.mock, List and Dict from typing, never a union with |, lines up to 120 characters.

Interface (the tests and the code meet on it): Module hscaffold.model.module.qa.model
  EnumT = TypeVar("EnumT", bound=StrEnum)  (the one type variable at module level)
  class QaModel(pydantic.BaseModel)
    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)
    SPEC_ID_PATTERN: ClassVar[str] = r"^(?=.*[0-9])[A-Z][A-Z0-9]*(-[A-Z0-9]+)*$"
    SLUG_PATTERN: ClassVar[str] = r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$"
    NAME_PATTERN: ClassVar[str] = r"^\S+$"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"
    URL_PATTERN: ClassVar[str] = r"^https?://[^\s/@]+(/[^\s]*)?$"   (no user information)
    PATH_SEPARATOR: ClassVar[str] = "/"
    KNOWN_IDS: ClassVar[str] = "known-ids"   (the key of the validation context that lists the specification IDs that exist)
    Static helpers, under the Internal banner. Each returns None for a refused value and raises nothing:
    _text(value: JsonValue) -> Optional[str]                              stripped, not empty
    _matching(value: JsonValue, pattern: str) -> Optional[str]            stripped, matches the whole pattern
    _texts(value: JsonValue, count_min: int = 1) -> Optional[List[str]]   a list or tuple of at least count_min non-empty strings, stripped
    _spec_ids(value: JsonValue, count_min: int = 1) -> Optional[List[str]]  as _texts, each matching SPEC_ID_PATTERN, no duplicate
    _path(value: JsonValue) -> Optional[str]                              relative, with /, no backslash, no drive letter, no empty, . or .. segment
    _link(value: JsonValue) -> Optional[str]                              a _path or a string matching URL_PATTERN
    _count(value: JsonValue, count_min: int = 0) -> Optional[int]         an int of at least count_min, never a bool
    _member(value: JsonValue, kind: Type[EnumT]) -> Optional[EnumT]       a member of the enum or its value
    _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str]  the IDs absent from info.context[KNOWN_IDS]; an empty list when there is no context or no such key

Module hscaffold.model.module.qa.enums, every class a StrEnum with @unique, sorted by name, members in this order
  ContractName: BUG_REPORT="bug-report", PERSONA="persona", RELEASE_EVENT="release-event", RELEASE_MANIFEST="release-manifest", RELEASE_VERDICT="release-verdict", SCENARIO="scenario", VERDICT="verdict"
  FindingKind: BUG="bug", USABILITY_ISSUE="usability-issue", AMBIGUITY="ambiguity", TEST_DEFECT="test-defect", NOT_YET_DELIVERED="not-yet-delivered"
  Impact: LOW="low", MEDIUM="medium", HIGH="high"
  PersonaVerdict: USABLE="usable", USABLE_WITH_WORKAROUNDS="usable-with-workarounds", NOT_USABLE="not-usable", NOT_APPLICABLE="not-applicable"
  ReleaseStatus: PASS="pass", PASS_WITH_FINDINGS="pass-with-findings", BLOCKED="blocked", ABORTED="aborted"
  Severity: S1="S1", S2="S2", S3="S3", S4="S4"
  Surface: GUI="gui", API="api", CLI="cli"

### <a id="k02"></a>K02: Tests of the persona model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/model/module/qa/persona/test_persona.py`
- `tests/model/module/qa/persona/test_enums.py`
- `tests/model/module/qa/persona/device/test_device.py`

**Done when:** `uv run ruff check tests/model/module/qa/persona` and `uv run ruff format --check tests/model/module/qa/persona` pass, and `uv run pytest tests/model/module/qa/persona -n 2` fails only because hscaffold.model.module.qa.persona does not exist yet.

**Brief:**

Write the tests of the QA persona model, its device and its enums, before the code exists.

Read: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md (E-F8-01, every field and its example), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md (UC-F8-01), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md (D21), and AGENT.md (Tests). Follow the shape of tests/model/module/spec/check/finding/test_finding.py.

Each model gets one Test&lt;Model> class with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised: field, bad value, exact exception), test_rejects_unknown_keys and test_round_trip. Add for QaPersona: a persona whose spec-refs is empty is refused and the message names spec-refs; one with no spec-refs key is refused with pydantic.ValidationError whose location is spec-refs (criterion 3 of the ticket); with the context {"known-ids": ["U03"]} a persona citing UC-A1-04 is refused and the message names UC-A1-04, and without a context it loads. test_enums.py holds one TestEnums class with the pinned values.

Style: from __future__ import annotations first, no unittest.mock, List and Dict from typing, never a union with |.

Interface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {"known-ids": [...]}, empty without a context. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), SPEC_ID_PATTERN, NAME_PATTERN (no space), KNOWN_IDS = "known-ids". Shared enum: hscaffold.model.module.qa.enums.Surface (gui, api, cli).
Rule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.

Module hscaffold.model.module.qa.persona.enums (StrEnum, @unique, sorted by name)
  PersonaKind: DIRECT="direct", INDIRECT="indirect"
  PersonaPriority: PILOT="pilot", WAVE2="wave2", LATER="later"
  PersonaSkill: NOVICE="novice", INTERMEDIATE="intermediate", EXPERT="expert"
  PersonaStatus: DRAFT="draft", APPROVED="approved", RETIRED="retired"

Module hscaffold.model.module.qa.persona.device.device: class PersonaDevice(QaModel)
  viewport: Optional[Tuple[int, int]] = None   width and height, each an int of at least 1
  terminal: Optional[Tuple[int, int]] = None   columns and rows, each an int of at least 1
  At least one of the two is given.
Package hscaffold.model.module.qa.persona.device.exception: SEInvalidPersonaDeviceException (base), SEPersonaDeviceInvalidTerminal, SEPersonaDeviceInvalidViewport, SEPersonaDeviceNoSize (neither size given)

Module hscaffold.model.module.qa.persona.persona: class QaPersona(QaModel)
  id: str                                   SLUG_PATTERN
  spec_name: str                            not empty
  spec_refs: List[str]                      at least one, no duplicate, SPEC_ID_PATTERN
  kind: PersonaKind
  surfaces: List[Surface]                   at least one, no duplicate
  skill: PersonaSkill
  language: Optional[str] = None            LANGUAGE_PATTERN: ClassVar[str] = r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$"
  device: Optional[PersonaDevice] = None
  vocabulary: List[str] = []                non-empty strings
  never_does: List[str] = []                non-empty strings
  habits: List[str] = []                    non-empty strings
  priority: Optional[PersonaPriority] = None
  status: PersonaStatus
Package hscaffold.model.module.qa.persona.exception: SEInvalidQaPersonaException (base), SEQaPersonaInvalidDevice, SEQaPersonaInvalidHabits, SEQaPersonaInvalidId, SEQaPersonaInvalidKind, SEQaPersonaInvalidLanguage, SEQaPersonaInvalidNeverDoes, SEQaPersonaInvalidPriority, SEQaPersonaInvalidSkill, SEQaPersonaInvalidSpecName, SEQaPersonaInvalidSpecRefs, SEQaPersonaInvalidStatus, SEQaPersonaInvalidSurfaces, SEQaPersonaInvalidVocabulary, SEQaPersonaUnknownSpecRef (an ID absent from the known IDs of the context, named in the message). SEQaPersonaInvalidDevice is for a device that is neither a mapping nor a PersonaDevice; a bad mapping raises the exception of PersonaDevice.

### <a id="k03"></a>K03: Tests of the scenario model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/model/module/qa/scenario/test_scenario.py`
- `tests/model/module/qa/scenario/test_citation.py`
- `tests/model/module/qa/scenario/test_enums.py`
- `tests/model/module/qa/scenario/ambiguity/test_ambiguity.py`

**Done when:** `uv run ruff check tests/model/module/qa/scenario` and `uv run ruff format --check tests/model/module/qa/scenario` pass, and `uv run pytest tests/model/module/qa/scenario -n 2` fails only because hscaffold.model.module.qa.scenario does not exist yet.

**Brief:**

Write the tests of the scenario model, its ambiguity and its enums, before the code exists.

Read: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md (E-F8-02, every field and its example), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md (UC-F8-02), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md (D21), and AGENT.md (Tests). Follow the shape of tests/model/module/spec/check/finding/test_finding.py.

Each model gets one Test&lt;Model> class with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised: field, bad value, exact exception), test_rejects_unknown_keys and test_round_trip. test_scenario.py (TestQaScenario) also checks that an accepted scenario without a script is refused, that a clock without an offset is refused, that a clock given as an aware datetime (what YAML gives) loads, and that release 1.4 given as a float is refused. test_citation.py (TestScenarioCitation) holds criterion 4 of the ticket: a then line with no citation is refused, a line whose citation is not at its end is refused, a line may cite several IDs separated by commas, a final full stop after the citation is accepted, a judge oracle is refused for every kind but ux and accepted for ux, and with the context {"known-ids": [...]} an ID of spec-refs or of a then citation absent from the list is refused and named. test_enums.py holds one TestEnums class with the pinned values.

Style: from __future__ import annotations first, no unittest.mock, List and Dict from typing, never a union with |.

Interface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {"known-ids": [...]}, empty without a context. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), SPEC_ID_PATTERN, NAME_PATTERN (no space), KNOWN_IDS = "known-ids". Shared enums of hscaffold.model.module.qa.enums: Severity (S1 to S4), Surface (gui, api, cli).
Rule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.

Module hscaffold.model.module.qa.scenario.enums (StrEnum, @unique, sorted by name)
  ScenarioKind: RULE="rule", JOURNEY="journey", UX="ux", UPGRADE="upgrade"
  ScenarioOracle: EXACT="exact", INVARIANT="invariant", STATE="state", PERMISSION="permission", DOCUMENT="document", JUDGE="judge"
  ScenarioStatus: DRAFT="draft", CANDIDATE="candidate", ACCEPTED="accepted", RETIRED="retired"

Module hscaffold.model.module.qa.scenario.ambiguity.ambiguity: class ScenarioAmbiguity(QaModel)
  question: str; spec_refs: List[str] (at least one); options: List[str] (at least one)
Package hscaffold.model.module.qa.scenario.ambiguity.exception: SEInvalidScenarioAmbiguityException (base), SEScenarioAmbiguityInvalidOptions, SEScenarioAmbiguityInvalidQuestion, SEScenarioAmbiguityInvalidSpecRefs

Module hscaffold.model.module.qa.scenario.scenario: class QaScenario(QaModel)
  CITATION_PATTERN: ClassVar[str] = r"\(([^()]+)\)\.?$"   the IDs in the brackets are separated by commas, each matching SPEC_ID_PATTERN
  id: str (NAME_PATTERN); title: str; kind: ScenarioKind; persona: str (SLUG_PATTERN); release: str (NAME_PATTERN)
  spec_refs: List[str] (at least one); rule_refs: List[str] (at least one); fixtures: List[str] (at least one)
  clock: Optional[datetime] = None   an ISO string or a datetime, always with an offset
  surface: Surface; given: List[str] (at least one); when: List[str] (at least one); then: List[str] (at least one, each ending with its citation)
  oracle: ScenarioOracle; severity_if_failed: Severity; ambiguity: Optional[ScenarioAmbiguity] = None
  script: Optional[str] = None (relative path with /); status: ScenarioStatus
Package hscaffold.model.module.qa.scenario.exception: SEInvalidQaScenarioException (base), SEQaScenarioInvalidAmbiguity (neither a mapping nor a ScenarioAmbiguity), SEQaScenarioInvalidClock, SEQaScenarioInvalidFixtures, SEQaScenarioInvalidGiven, SEQaScenarioInvalidId, SEQaScenarioInvalidKind, SEQaScenarioInvalidOracle, SEQaScenarioInvalidPersona, SEQaScenarioInvalidRelease, SEQaScenarioInvalidRuleRefs, SEQaScenarioInvalidScript, SEQaScenarioInvalidSeverityIfFailed, SEQaScenarioInvalidSpecRefs, SEQaScenarioInvalidStatus, SEQaScenarioInvalidSurface, SEQaScenarioInvalidThen (no list, empty, or a line that is no text), SEQaScenarioInvalidTitle, SEQaScenarioInvalidWhen, SEQaScenarioJudgeOutsideUx (judge with a kind other than ux), SEQaScenarioNoCitation (a then line that does not end with a citation), SEQaScenarioNoScript (accepted without a script), SEQaScenarioUnknownSpecRef (an ID of spec-refs or of a then citation absent from the known IDs of the context, named in the message)

### <a id="k04"></a>K04: Tests of the run verdict models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/model/module/qa/verdict/test_model.py`
- `tests/model/module/qa/verdict/test_verdict.py`
- `tests/model/module/qa/verdict/test_enums.py`
- `tests/model/module/qa/verdict/result/test_result.py`
- `tests/model/module/qa/verdict/coverage/test_coverage.py`

**Done when:** `uv run ruff check tests/model/module/qa/verdict` and `uv run ruff format --check tests/model/module/qa/verdict` pass, and `uv run pytest tests/model/module/qa/verdict -n 2` fails only because hscaffold.model.module.qa.verdict does not exist yet.

**Brief:**

Write the tests of the verdict of a run, its base, its script results, its coverage and its enum, before the code exists.

Read: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03, every field and the table of rules), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md (UC-F8-04), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md (D21), and AGENT.md (Tests). Follow the shape of tests/model/module/spec/check/finding/test_finding.py.

ScriptResult, VerdictCoverage, VerdictModel and RunVerdict each get one Test&lt;Model> class with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised: field, bad value, exact exception), test_rejects_unknown_keys and test_round_trip. test_model.py (TestVerdictModel) also covers the agreement of the status with the findings, parametrised over the table of E-F8-03. test_verdict.py (TestRunVerdict) holds criterion 5 of the ticket: degraded true with pass is refused, a missing run-key is refused with pydantic.ValidationError located at run-key, a run-key that is not the one of run-id is refused, and a degraded run whose personas are all usable loads with pass-with-findings. test_enums.py holds one TestEnums class with the pinned values.

Style: from __future__ import annotations first, no unittest.mock, List and Dict from typing, never a union with |.

Interface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), NAME_PATTERN (no space). Shared enums of hscaffold.model.module.qa.enums: FindingKind (bug, usability-issue, ambiguity, test-defect, not-yet-delivered), Impact (low, medium, high), PersonaVerdict (usable, usable-with-workarounds, not-usable, not-applicable), ReleaseStatus (pass, pass-with-findings, blocked, aborted), Severity (S1 to S4).
Rule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.

Module hscaffold.model.module.qa.verdict.enums: ScriptStatus (StrEnum, @unique): PASS="pass", FAIL="fail", FLAKY="flaky"

Module hscaffold.model.module.qa.verdict.result.result: class ScriptResult(QaModel)
  id: str (the scenario, NAME_PATTERN); status: ScriptStatus; attempts: int (at least 1)
  failed_then: Optional[int] = None   index from 0 of the then line that failed; required when status is fail, refused when it is pass
  evidence: List[str] = []            relative paths with /
Package hscaffold.model.module.qa.verdict.result.exception: SEInvalidScriptResultException (base), SEScriptResultFailedThenMismatch, SEScriptResultInvalidAttempts, SEScriptResultInvalidEvidence, SEScriptResultInvalidFailedThen, SEScriptResultInvalidId, SEScriptResultInvalidStatus

Module hscaffold.model.module.qa.verdict.coverage.coverage: class VerdictCoverage(QaModel)
  covered: int (at least 0, at most delivered); delivered: int (at least 0)
  property ratio -> float   covered over delivered, 0.0 when nothing is delivered; 22 over 25 gives 0.88
Package hscaffold.model.module.qa.verdict.coverage.exception: SEInvalidVerdictCoverageException (base), SEVerdictCoverageExceeded (covered above delivered), SEVerdictCoverageInvalidCovered, SEVerdictCoverageInvalidDelivered

Module hscaffold.model.module.qa.verdict.model: class VerdictModel(QaModel), the base of the verdict of a run and of the one sent to the release pipeline
  RUN_ID_PATTERN: ClassVar[str] = r"^(?P&lt;release>\S+)-(?P&lt;key>[0-9a-f]{12})-a(?P&lt;attempt>[1-9][0-9]*)$"
  UNRATED: ClassVar[str] = "unrated"
  run_id: str
  persona_verdicts: Dict[str, PersonaVerdict]        keys match SLUG_PATTERN, may be empty
  release_status: ReleaseStatus
  counts: Dict[FindingKind, Dict[str, int]]          may be empty; the inner keys are S1 to S4 for bug, low, medium, high for usability-issue and unrated for the other kinds; values of at least 0
  After the fields, a mismatch raises SEVerdictStatusMismatch: with an S1 bug counted or a not-usable persona, the status is blocked or aborted; blocked needs one of those two; pass allows no usable-with-workarounds persona. aborted is accepted with any findings.
Package hscaffold.model.module.qa.verdict.exception
  verdict_exceptions.py: SEInvalidVerdictException (base), SEVerdictInvalidCounts, SEVerdictInvalidPersonaVerdicts, SEVerdictInvalidReleaseStatus, SEVerdictInvalidRunId, SEVerdictStatusMismatch
  run_verdict_exceptions.py: SEInvalidRunVerdictException (base), SERunVerdictDegradedPass, SERunVerdictInvalidCost, SERunVerdictInvalidCoverage, SERunVerdictInvalidDegraded, SERunVerdictInvalidProvisional, SERunVerdictInvalidRunKey, SERunVerdictInvalidScriptResults, SERunVerdictNoFinding, SERunVerdictRunKeyMismatch

Module hscaffold.model.module.qa.verdict.verdict: class RunVerdict(VerdictModel)
  RUN_KEY_PATTERN: ClassVar[str] = r"^[0-9a-f]{12}$"
  run_key: str                                   equal to the key of run_id, else SERunVerdictRunKeyMismatch
  script_results: List[ScriptResult]             may be empty
  provisional: List[str] = []                    each a key of persona_verdicts, else SERunVerdictInvalidProvisional
  degraded: bool                                 a bool only; true with pass raises SERunVerdictDegradedPass
  coverage: VerdictCoverage
  cost: Optional[Dict[str, Dict[str, int]]] = None   tokens by stage, then by model, each at least 0
  Not degraded, pass-with-findings with no usable-with-workarounds persona raises SERunVerdictNoFinding.

### <a id="k05"></a>K05: Tests of the bug report model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/model/module/qa/bug/test_bug.py`
- `tests/model/module/qa/bug/test_rule.py`
- `tests/model/module/qa/bug/test_credential.py`
- `tests/model/module/qa/bug/test_enums.py`
- `tests/model/module/qa/bug/occurrence/test_occurrence.py`

**Done when:** `uv run ruff check tests/model/module/qa/bug` and `uv run ruff format --check tests/model/module/qa/bug` pass, and `uv run pytest tests/model/module/qa/bug -n 2` fails only because hscaffold.model.module.qa.bug does not exist yet.

**Brief:**

Write the tests of the bug report model, its occurrences and its enum, before the code exists.

Read: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md (E-F8-04, every field and the lifecycle), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md (UC-F8-04), docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md (D21), and AGENT.md (Tests). Follow the shape of tests/model/module/spec/check/finding/test_finding.py.

BugReport and BugOccurrence each get one Test&lt;Model> class with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised: field, bad value, exact exception), test_rejects_unknown_keys and test_round_trip. test_rule.py (TestBugRule) holds criterion 6 of the ticket: a bug without severity, spec-refs, quote or script is refused, each with its own exception, while an ambiguity without them loads; a usability issue without impact is refused; a quote of 25 words loads and one of 26 is refused; a fingerprint whose prefix is not the one of the kind is refused; a replay command that does not name the fingerprint is refused; with the context {"known-ids": [...]} a bug citing an absent ID is refused and named, and a not-yet-delivered finding citing it loads.
test_credential.py (TestBugCredential): a token, a cookie header, an Authorization header, a bearer value and a JSON web token, each planted in actual, in a step and in an evidence link, are refused with SEBugReportCredential; the message names the key and never holds the planted value; ordinary sentences with the words token, cookie, basic and authorisation load. Build every planted value by joining parts in the test, so that no secret scanner flags the file. test_enums.py holds one TestEnums class.

Style: from __future__ import annotations first, no unittest.mock, List and Dict from typing, never a union with |.

Interface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str] (a relative path with / or an http(s) address); _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {"known-ids": [...]}, empty without a context. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), SPEC_ID_PATTERN, NAME_PATTERN (no space), KNOWN_IDS = "known-ids". Shared enums of hscaffold.model.module.qa.enums: FindingKind (bug, usability-issue, ambiguity, test-defect, not-yet-delivered), Impact (low, medium, high), Severity (S1 to S4).
Rule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.

Module hscaffold.model.module.qa.bug.enums: BugState (StrEnum, @unique): NEW="new", REPORTED="reported", PASSING_ONCE="passing-once", CLOSE_PROPOSED="close-proposed", CLOSED="closed", REOPENED="reopened", WONT_FIX="wont-fix", DUPLICATE="duplicate"

Module hscaffold.model.module.qa.bug.occurrence.occurrence: class BugOccurrence(QaModel)
  run: str (NAME_PATTERN); build: str (NAME_PATTERN); date: datetime.date (an ISO YYYY-MM-DD string or a date, never a datetime)
Package hscaffold.model.module.qa.bug.occurrence.exception: SEInvalidBugOccurrenceException (base), SEBugOccurrenceInvalidBuild, SEBugOccurrenceInvalidDate, SEBugOccurrenceInvalidRun

Module hscaffold.model.module.qa.bug.bug: class BugReport(QaModel)
  FINGERPRINT_PATTERN: ClassVar[str] = r"^(bug|ux|amb|td)-[0-9a-f]{16}$"
  QUOTE_WORDS_MAX: ClassVar[int] = 25
  EVERY_PERSONA: ClassVar[str] = "*"
  CREDENTIAL_PATTERNS: ClassVar[Tuple[str, ...]]   what a token, a cookie or an authorisation header looks like
  fingerprint: str; kind: FindingKind; severity: Optional[Severity] = None; impact: Optional[Impact] = None
  persona: str (SLUG_PATTERN or *); spec_refs: List[str] = []; quote: Optional[str] = None (at most 25 words)
  expected: str; actual: str; steps: List[str] (at least one); script: Optional[str] = None (relative path with /)
  scenario: str (NAME_PATTERN); rule_refs: List[str] (at least one); evidence: List[str] (links, may be empty)
  intermittent: bool = False (a bool only); occurrences: List[BugOccurrence] (at least one)
  remote: Optional[str] = None; replay: str; state: BugState
  Before the fields, every string of the raw data, nested ones included, is searched for CREDENTIAL_PATTERNS: SEBugReportCredential names the top-level key and never the value.
  After the fields: a bug has severity, spec-refs, quote and script; a usability issue has impact; the prefix of the fingerprint is bug for bug, ux for usability-issue, amb for ambiguity, td for test-defect and any of the four for not-yet-delivered; replay contains the fingerprint; for a bug only, every spec-refs ID is among the known IDs of the context.
Package hscaffold.model.module.qa.bug.exception: SEInvalidBugReportException (base), SEBugReportCredential, SEBugReportFingerprintMismatch, SEBugReportInvalidActual, SEBugReportInvalidEvidence, SEBugReportInvalidExpected, SEBugReportInvalidFingerprint, SEBugReportInvalidImpact, SEBugReportInvalidIntermittent, SEBugReportInvalidKind, SEBugReportInvalidOccurrences, SEBugReportInvalidPersona, SEBugReportInvalidQuote (empty or too long), SEBugReportInvalidRemote, SEBugReportInvalidReplay, SEBugReportInvalidRuleRefs, SEBugReportInvalidScenario, SEBugReportInvalidScript, SEBugReportInvalidSeverity, SEBugReportInvalidSpecRefs, SEBugReportInvalidState, SEBugReportInvalidSteps, SEBugReportNoImpact, SEBugReportNoQuote, SEBugReportNoScript, SEBugReportNoSeverity, SEBugReportNoSpecRefs, SEBugReportReplayMismatch, SEBugReportUnknownSpecRef

### <a id="k06"></a>K06: Tests of the release manifest and the release event

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/model/module/qa/release/manifest/test_manifest.py`
- `tests/model/module/qa/release/event/test_event.py`

**Done when:** `uv run ruff check tests/model/module/qa/release/manifest tests/model/module/qa/release/event` passes, and `uv run pytest tests/model/module/qa/release/manifest tests/model/module/qa/release/event -n 2` fails only because hscaffold.model.module.qa.release does not exist yet.

**Brief:**

Write the tests of the release manifest and of the release event, before the code exists.

Read: docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md (row T8.01), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md (UC-F8-02: the manifest lists the specification IDs a build delivers, may list a later release for an item, and one that cites a missing ID is refused with the ID named), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md (UC-F8-03: the release event and the run key), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md (D21), and AGENT.md (Tests). Follow the shape of tests/model/module/spec/check/finding/test_finding.py.

ReleaseManifest and ReleaseEvent each get one Test&lt;Model> class with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised: field, bad value, exact exception), test_rejects_unknown_keys and test_round_trip. Add for the manifest, criterion 7 of the ticket: a loaded manifest lists the specification IDs the build delivers, in the order of the file; an ID both delivered and listed for a later release is refused; with the context {"known-ids": [...]} an absent ID, delivered or later, is refused and named. Add for the event: the address may be left out, and an address with a user name and a password is refused without being quoted in the message.

Style: from __future__ import annotations first, no unittest.mock, List and Dict from typing, never a union with |.

Interface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {"known-ids": [...]}, empty without a context. Its ClassVars: SPEC_ID_PATTERN, NAME_PATTERN (no space), URL_PATTERN (an http or https address without user information), KNOWN_IDS = "known-ids".
Rule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.

Module hscaffold.model.module.qa.release.manifest.manifest: class ReleaseManifest(QaModel)
  CHECKSUM_PATTERN: ClassVar[str] = r"^[0-9a-f]{64}$"
  release: str (NAME_PATTERN); build: str (an image digest or another build identifier, NAME_PATTERN)
  spec_checksum: str (the SHA-256 of the specification export, CHECKSUM_PATTERN)
  delivers: List[str]             the specification IDs the build delivers, at least one, no duplicate, in the order of the file
  later: Dict[str, str] = {}      a specification ID to the later release that delivers it
Package hscaffold.model.module.qa.release.manifest.exception: SEInvalidReleaseManifestException (base), SEReleaseManifestInvalidBuild, SEReleaseManifestInvalidDelivers, SEReleaseManifestInvalidLater, SEReleaseManifestInvalidRelease, SEReleaseManifestInvalidSpecChecksum, SEReleaseManifestOverlap (an ID both in delivers and in later), SEReleaseManifestUnknownSpecId (an ID of delivers or later absent from the known IDs of the context, named in the message)

Module hscaffold.model.module.qa.release.event.event: class ReleaseEvent(QaModel)
  release: str (NAME_PATTERN); build: str (NAME_PATTERN); manifest: str (the relative path, with /, of the release manifest)
  target: Optional[str] = None    the public address of the test environment, URL_PATTERN
Package hscaffold.model.module.qa.release.event.exception: SEInvalidReleaseEventException (base), SEReleaseEventInvalidBuild, SEReleaseEventInvalidManifest, SEReleaseEventInvalidRelease, SEReleaseEventInvalidTarget (its message never quotes the value, which may hold a password)

### <a id="k07"></a>K07: Tests of the release verdict

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/model/module/qa/release/verdict/test_verdict.py`

**Done when:** `uv run ruff check tests/model/module/qa/release/verdict` passes, and `uv run pytest tests/model/module/qa/release/verdict -n 2` fails only because hscaffold.model.module.qa.release.verdict does not exist yet.

**Brief:**

Write the tests of the release verdict, the small event the fleet sends to the release pipeline, before the code exists.

Read: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03, Relations: the status, the persona verdicts, the counts and a link to the report; and the table of rules), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md (UC-F8-04), docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md (D21), and AGENT.md (Tests). Follow the shape of tests/model/module/spec/check/finding/test_finding.py.

One class TestReleaseVerdict with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised: field, bad value, exact exception), test_rejects_unknown_keys and test_round_trip. Add: the report is accepted as a relative path and as an https address, and refused as an absolute path or with a backslash; a pass with an S1 bug counted is refused; a blocked release with a not-usable persona loads; the event is a VerdictModel.

Style: from __future__ import annotations first, no unittest.mock, List and Dict from typing, never a union with |.

Interface (the tests and the code meet on it): Base: hscaffold.model.module.qa.verdict.model.VerdictModel(QaModel), with the fields run_id: str (&lt;release>-&lt;12 hex characters>-a&lt;attempt>), persona_verdicts: Dict[str, PersonaVerdict], release_status: ReleaseStatus, counts: Dict[FindingKind, Dict[str, int]] (inner keys S1 to S4 for bug, low, medium, high for usability-issue, unrated for the others), and the exceptions of hscaffold.model.module.qa.verdict.exception: SEInvalidVerdictException, SEVerdictInvalidCounts, SEVerdictInvalidPersonaVerdicts, SEVerdictInvalidReleaseStatus, SEVerdictInvalidRunId, SEVerdictStatusMismatch (an S1 bug or a not-usable persona without blocked or aborted, blocked without either, pass with a usable-with-workarounds persona). QaModel, its base, forbids extra keys, is frozen, reads and writes kebab-case keys, and offers the static helper _link(value) -> Optional[str] (a relative path with / or an http(s) address, None for a refused value).
Rule: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.

Module hscaffold.model.module.qa.release.verdict.verdict: class ReleaseVerdict(VerdictModel)
  report: str    the link to the report
Package hscaffold.model.module.qa.release.verdict.exception: SEInvalidReleaseVerdictException (base), SEReleaseVerdictInvalidReport

### <a id="k08"></a>K08: Contract tests of the schemas and the examples

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/contract/qa/checker.py`
- `tests/contract/qa/test_checker.py`
- `tests/contract/qa/test_schema.py`
- `tests/contract/qa/test_example.py`
- `tests/contract/qa/test_failures.py`

**Done when:** `uv run ruff check tests/contract/qa` and `uv run ruff format --check tests/contract/qa` pass, `uv run pytest tests/contract/qa/test_checker.py -n 2` passes, and the three other files fail only because hscaffold.module.qa.contract.contract and its files do not exist yet.

**Brief:**

Write the contract tests of the fleet, before the code and the files exist. They are criteria 1 and 2 of the ticket: every example validates against its JSON Schema and loads into its model, and a file that breaks its schema fails.

Read: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md, docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md, docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md, docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md (E-F8-01 to E-F8-04), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/05-non-functional/platforms.md (Platforms: the three systems), and AGENT.md (Tests).

No JSON Schema library is a dependency of this repository and none is added, so checker.py holds SchemaChecker, a small checker of the keywords the contracts use. It refuses a keyword it does not know, so that a schema never relies on a rule nothing checks.
- test_checker.py (TestSchemaChecker): each supported keyword accepts a good value and refuses a bad one, with the JSON pointer of the value in the problem; an unknown keyword is reported; true is no integer.
- test_schema.py (TestSchema), over every ContractName: the schema declares draft 2020-12, has a title and a description, forbids additional properties, uses supported keywords only; its properties are exactly the kebab-case aliases of the model's fields, and its required list exactly the required fields.
- test_example.py (TestExample), over every ContractName: the example has no problem against its schema, loads into its model, and the loaded model written back (model_dump(mode="json", exclude_unset=True)) equals the example; no path in it holds a backslash; the file ends with one newline and is UTF-8.
- test_failures.py (TestSchemaFailures): copies of the examples, each broken in one way, have at least one problem naming the broken place: an unknown key and a missing required key for every contract, an empty spec-refs for the persona, a judge oracle outside ux and a then line with no citation for the scenario, degraded true with pass and a missing run-key for the verdict, a bug without spec-refs, quote or script and a quote of 26 words for the bug report, an empty delivers for the manifest. The model refuses each of them too.

Style: from __future__ import annotations first, no unittest.mock, List and Dict from typing, never a union with |, JsonValue for raw JSON, never Any or object, annotate every signature.

Interface (the tests and the code meet on it): Read by the tests: hscaffold.model.module.qa.enums.ContractName (StrEnum): BUG_REPORT="bug-report", PERSONA="persona", RELEASE_EVENT="release-event", RELEASE_MANIFEST="release-manifest", RELEASE_VERDICT="release-verdict", SCENARIO="scenario", VERDICT="verdict".
hscaffold.module.qa.contract.contract.FleetContract(name: ContractName, folder: Optional[Path] = None, logger: Optional[Logger] = None): property model -> Type[QaModel]; schema() -> Dict[str, JsonValue]; example() -> Dict[str, JsonValue]; load(data: JsonValue, source: str, known_ids: Optional[Sequence[str]] = None) -> QaModel; raises SEQaContractInvalid (hscaffold.module.qa.exception) for data the model refuses.

Files, one pair per contract, UTF-8, two-space indentation, one final newline:
  src/hscaffold/module/qa/contract/schema/&lt;contract name>.json
  src/hscaffold/module/qa/contract/example/&lt;contract name>.json
Every schema: "$schema": "https://json-schema.org/draft/2020-12/schema", "title", "description", "type": "object", "additionalProperties": false, "required" (the required keys of the model) and "properties" (every key of the model, kebab-case, each with a description).

Module tests.contract.qa.checker: class SchemaChecker
  KEYWORDS: ClassVar[FrozenSet[str]]: $schema, $id, $defs, $ref (local, #/$defs/&lt;name>), title, description, type (a name or a list of names), enum, const, pattern (searched), minLength, minimum, minItems, maxItems, uniqueItems, items, properties, propertyNames, required, additionalProperties (a boolean or a schema), allOf, anyOf, not, if, then
  __init__(self, schema: Dict[str, JsonValue]) -> None
  unsupported(self) -> List[str]                      the JSON pointers of the keywords of the schema outside KEYWORDS
  problems(self, instance: JsonValue) -> List[str]    one "&lt;JSON pointer of the value>: &lt;what is wrong>" per problem, empty when the instance is valid; a missing key is named in the text

### <a id="k09"></a>K09: Tests of the contract reader and its errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/qa/contract/test_contract.py`
- `tests/module/qa/contract/test_read.py`
- `tests/module/qa/exception/test_qa_errors.py`

**Done when:** `uv run ruff check tests/module/qa` and `uv run ruff format --check tests/module/qa` pass, and `uv run pytest tests/module/qa -n 2` fails only because hscaffold.module.qa.contract and hscaffold.module.qa.exception do not exist yet.

**Brief:**

Write the tests of the class that serves the schema, the example and the model of one fleet contract, and of its errors, before the code exists.

Read: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md (E-F8-01: personas are YAML, a refusal names the field), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03: verdicts are JSON), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md (UC-F8-02, error flows: an invalid manifest, a missing ID), docs/specs/05-non-functional/platforms.md (Platforms), docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md (D21), and AGENT.md (Tests).

The shipped schemas and examples are written by another task, so these tests write their own small files in tmp_path and give that folder to the constructor: never read the shipped files.
- test_contract.py (TestFleetContract): each ContractName gives its model; schema() and example() return the JSON object of &lt;folder>/schema/&lt;name>.json and &lt;folder>/example/&lt;name>.json; a missing file, one that is no JSON and one that is no object raise SEQaContractUnreadable naming the file; load() gives a model instance; a refusal by a model exception and a pydantic.ValidationError (a missing key, an unknown key) both become SEQaContractInvalid, with the source and the field named and the cause kept; a value that looks like a token in a bug report never appears in the message (build it by joining parts).
- test_read.py (TestFleetContractRead): a persona written as .yaml and a release manifest written as .json load; non-ASCII text survives; a scenario clock written unquoted in YAML loads; a missing file, a broken YAML and a broken JSON raise SEQaContractUnreadable; known_ids refuses a persona citing an ID outside the list, with the ID named.
- test_qa_errors.py (TestQaErrors): the hierarchy, the exit code of each class and the sorted __all__ of the package.

Style: from __future__ import annotations first, files written with encoding="utf-8", no unittest.mock, List and Dict from typing, never a union with |.

Interface (the tests and the code meet on it): Package hscaffold.module.qa.exception, file qa_errors.py
  class SEQaError(hscaffold.core.exception.SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  class SEQaContractInvalid(SEQaError): EXIT_CODE = ExitCode.FAILURE       data that the model of its contract refuses
  class SEQaContractUnreadable(SEQaError): EXIT_CODE = ExitCode.FAILURE    a file that is missing, cannot be read or parsed, or a schema or example that is no object
  Each takes (cause, action).

Module hscaffold.module.qa.contract.contract: class FleetContract
  SCHEMA_FOLDER: ClassVar[str] = "schema"; EXAMPLE_FOLDER: ClassVar[str] = "example"; SUFFIX: ClassVar[str] = ".json"
  MODELS: ClassVar[Dict[ContractName, Type[QaModel]]]: persona -> QaPersona, scenario -> QaScenario, verdict -> RunVerdict, bug-report -> BugReport, release-manifest -> ReleaseManifest, release-event -> ReleaseEvent, release-verdict -> ReleaseVerdict
  __init__(self, name: ContractName, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None    folder defaults to the folder of the module
  property model -> Type[QaModel]
  schema(self) -> Dict[str, JsonValue]      raises SEQaContractUnreadable
  example(self) -> Dict[str, JsonValue]     raises SEQaContractUnreadable
  load(self, data: JsonValue, source: str, known_ids: Optional[Sequence[str]] = None) -> QaModel
      validates with the context {"known-ids": list(known_ids)} when known_ids is given; raises SEQaContractInvalid from the model's exception or from pydantic.ValidationError; the message names the source and each refused field (kebab-case), and never quotes a value taken from a pydantic.ValidationError
  read(self, path: Path, known_ids: Optional[Sequence[str]] = None) -> QaModel
      a .json file is read as JSON, any other as YAML (yaml.safe_load), in UTF-8; raises SEQaContractUnreadable or SEQaContractInvalid

The models: hscaffold.model.module.qa.persona.persona.QaPersona, hscaffold.model.module.qa.scenario.scenario.QaScenario, hscaffold.model.module.qa.verdict.verdict.RunVerdict, hscaffold.model.module.qa.bug.bug.BugReport, hscaffold.model.module.qa.release.manifest.manifest.ReleaseManifest, hscaffold.model.module.qa.release.event.event.ReleaseEvent, hscaffold.model.module.qa.release.verdict.verdict.ReleaseVerdict, all subclasses of hscaffold.model.module.qa.model.QaModel; hscaffold.model.module.qa.enums.ContractName names them. Required keys: persona: id, spec-name, spec-refs, kind, surfaces, skill, status. Release manifest: release, build, spec-checksum (64 hex characters), delivers. Scenario: id, title, kind, persona, release, spec-refs, rule-refs, fixtures, surface, given, when, then (each line ends with its citation in brackets), oracle, severity-if-failed, status. Bug report: fingerprint, kind, persona, expected, actual, steps, scenario, rule-refs, evidence, occurrences (run, build, date), replay, state, and severity, spec-refs, quote, script for a bug.

### <a id="k10"></a>K10: Base model and shared enums of the fleet

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/qa/__init__.py`
- `src/hscaffold/model/module/qa/model.py`
- `src/hscaffold/model/module/qa/enums.py`
- `src/hscaffold/model/module/qa/release/__init__.py`

**Done when:** `uv run pytest tests/model/module/qa/test_model.py tests/model/module/qa/test_enums.py -n 2`, `uv run mypy src`, `uv run ruff check src/hscaffold/model/module/qa` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the base of every model of the QA fleet and the enums several contracts share. The two __init__.py files are empty; release/__init__.py is created here because three later tasks put their packages under it.

Read: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md (E-F8-01), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md (E-F8-04), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37), docs/specs/06-decisions/technical/d38-kebab-case-data-names.md (D38), and AGENT.md (Pydantic models, File shape, Docstrings). Examples to follow: src/hscaffold/model/module/setup/interview/model.py (the kebab-case base) and src/hscaffold/model/module/spec/check/finding/finding.py (the path check).

The models of src/hscaffold/model/ import only hscaffold.model and hscaffold.core.exception, never log, and use no @classmethod. The helpers are static methods under the Internal Helpers Methods banner, so that a validator of a subclass calls cls._text(value). A specification ID here belongs to the product under test (UC-A1-04, U03), so it is wider than hscaffold.model.module.spec.id.id.SpecId: do not reuse that class. Every class, constant and enum member is documented, in British English, with Google sections and no em dash.

Interface (the tests and the code meet on it): Module hscaffold.model.module.qa.model
  EnumT = TypeVar("EnumT", bound=StrEnum)  (the one type variable at module level)
  class QaModel(pydantic.BaseModel)
    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)
    SPEC_ID_PATTERN: ClassVar[str] = r"^(?=.*[0-9])[A-Z][A-Z0-9]*(-[A-Z0-9]+)*$"
    SLUG_PATTERN: ClassVar[str] = r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$"
    NAME_PATTERN: ClassVar[str] = r"^\S+$"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"
    URL_PATTERN: ClassVar[str] = r"^https?://[^\s/@]+(/[^\s]*)?$"   (no user information)
    PATH_SEPARATOR: ClassVar[str] = "/"
    KNOWN_IDS: ClassVar[str] = "known-ids"   (the key of the validation context that lists the specification IDs that exist)
    Static helpers, under the Internal banner. Each returns None for a refused value and raises nothing:
    _text(value: JsonValue) -> Optional[str]                              stripped, not empty
    _matching(value: JsonValue, pattern: str) -> Optional[str]            stripped, matches the whole pattern
    _texts(value: JsonValue, count_min: int = 1) -> Optional[List[str]]   a list or tuple of at least count_min non-empty strings, stripped
    _spec_ids(value: JsonValue, count_min: int = 1) -> Optional[List[str]]  as _texts, each matching SPEC_ID_PATTERN, no duplicate
    _path(value: JsonValue) -> Optional[str]                              relative, with /, no backslash, no drive letter, no empty, . or .. segment
    _link(value: JsonValue) -> Optional[str]                              a _path or a string matching URL_PATTERN
    _count(value: JsonValue, count_min: int = 0) -> Optional[int]         an int of at least count_min, never a bool
    _member(value: JsonValue, kind: Type[EnumT]) -> Optional[EnumT]       a member of the enum or its value
    _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str]  the IDs absent from info.context[KNOWN_IDS]; an empty list when there is no context or no such key

Module hscaffold.model.module.qa.enums, every class a StrEnum with @unique, sorted by name, members in this order
  ContractName: BUG_REPORT="bug-report", PERSONA="persona", RELEASE_EVENT="release-event", RELEASE_MANIFEST="release-manifest", RELEASE_VERDICT="release-verdict", SCENARIO="scenario", VERDICT="verdict"
  FindingKind: BUG="bug", USABILITY_ISSUE="usability-issue", AMBIGUITY="ambiguity", TEST_DEFECT="test-defect", NOT_YET_DELIVERED="not-yet-delivered"
  Impact: LOW="low", MEDIUM="medium", HIGH="high"
  PersonaVerdict: USABLE="usable", USABLE_WITH_WORKAROUNDS="usable-with-workarounds", NOT_USABLE="not-usable", NOT_APPLICABLE="not-applicable"
  ReleaseStatus: PASS="pass", PASS_WITH_FINDINGS="pass-with-findings", BLOCKED="blocked", ABORTED="aborted"
  Severity: S1="S1", S2="S2", S3="S3", S4="S4"
  Surface: GUI="gui", API="api", CLI="cli"

### <a id="k11"></a>K11: Persona model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K10](#k10) | [K17](#k17), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/qa/persona/__init__.py`
- `src/hscaffold/model/module/qa/persona/persona.py`
- `src/hscaffold/model/module/qa/persona/enums.py`
- `src/hscaffold/model/module/qa/persona/exception/__init__.py`
- `src/hscaffold/model/module/qa/persona/exception/qa_persona_exceptions.py`
- `src/hscaffold/model/module/qa/persona/device/__init__.py`
- `src/hscaffold/model/module/qa/persona/device/device.py`
- `src/hscaffold/model/module/qa/persona/device/exception/__init__.py`
- `src/hscaffold/model/module/qa/persona/device/exception/persona_device_exceptions.py`

**Done when:** `uv run pytest tests/model/module/qa/persona -n 2`, `uv run mypy src`, `uv run ruff check src/hscaffold/model/module/qa/persona` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the QA persona model, its device, its enums and its exceptions.

Read: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md (E-F8-01), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md (UC-F8-01), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37), and AGENT.md (Pydantic models, Exceptions, Messages). Example to follow: src/hscaffold/model/module/spec/check/finding/ with its exception package.

Every field has a Field(description=...) and a @field_validator(mode="before") named validate_&lt;field>, without @classmethod, that calls a helper of QaModel and raises the field's own exception when it gets None back. Fields with the same rule may share a validator only if each still raises its own exception. A messages pair reads `Invalid spec-refs: <value!r>.` and `Must be ...`. For the device, check that the value is a mapping or a PersonaDevice and return it unchanged: pydantic builds the nested model. The check against the known IDs uses the ValidationInfo of the validator of spec_refs. Models never log. exception/__init__.py re-exports every exception in a sorted __all__.

Interface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {"known-ids": [...]}, empty without a context. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), SPEC_ID_PATTERN, NAME_PATTERN (no space), KNOWN_IDS = "known-ids". Shared enum: hscaffold.model.module.qa.enums.Surface (gui, api, cli).
Rule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.

Module hscaffold.model.module.qa.persona.enums (StrEnum, @unique, sorted by name)
  PersonaKind: DIRECT="direct", INDIRECT="indirect"
  PersonaPriority: PILOT="pilot", WAVE2="wave2", LATER="later"
  PersonaSkill: NOVICE="novice", INTERMEDIATE="intermediate", EXPERT="expert"
  PersonaStatus: DRAFT="draft", APPROVED="approved", RETIRED="retired"

Module hscaffold.model.module.qa.persona.device.device: class PersonaDevice(QaModel)
  viewport: Optional[Tuple[int, int]] = None   width and height, each an int of at least 1
  terminal: Optional[Tuple[int, int]] = None   columns and rows, each an int of at least 1
  At least one of the two is given.
Package hscaffold.model.module.qa.persona.device.exception: SEInvalidPersonaDeviceException (base), SEPersonaDeviceInvalidTerminal, SEPersonaDeviceInvalidViewport, SEPersonaDeviceNoSize (neither size given)

Module hscaffold.model.module.qa.persona.persona: class QaPersona(QaModel)
  id: str                                   SLUG_PATTERN
  spec_name: str                            not empty
  spec_refs: List[str]                      at least one, no duplicate, SPEC_ID_PATTERN
  kind: PersonaKind
  surfaces: List[Surface]                   at least one, no duplicate
  skill: PersonaSkill
  language: Optional[str] = None            LANGUAGE_PATTERN: ClassVar[str] = r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$"
  device: Optional[PersonaDevice] = None
  vocabulary: List[str] = []                non-empty strings
  never_does: List[str] = []                non-empty strings
  habits: List[str] = []                    non-empty strings
  priority: Optional[PersonaPriority] = None
  status: PersonaStatus
Package hscaffold.model.module.qa.persona.exception: SEInvalidQaPersonaException (base), SEQaPersonaInvalidDevice, SEQaPersonaInvalidHabits, SEQaPersonaInvalidId, SEQaPersonaInvalidKind, SEQaPersonaInvalidLanguage, SEQaPersonaInvalidNeverDoes, SEQaPersonaInvalidPriority, SEQaPersonaInvalidSkill, SEQaPersonaInvalidSpecName, SEQaPersonaInvalidSpecRefs, SEQaPersonaInvalidStatus, SEQaPersonaInvalidSurfaces, SEQaPersonaInvalidVocabulary, SEQaPersonaUnknownSpecRef (an ID absent from the known IDs of the context, named in the message). SEQaPersonaInvalidDevice is for a device that is neither a mapping nor a PersonaDevice; a bad mapping raises the exception of PersonaDevice.

### <a id="k12"></a>K12: Scenario model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K10](#k10) | [K17](#k17), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/qa/scenario/__init__.py`
- `src/hscaffold/model/module/qa/scenario/scenario.py`
- `src/hscaffold/model/module/qa/scenario/enums.py`
- `src/hscaffold/model/module/qa/scenario/exception/__init__.py`
- `src/hscaffold/model/module/qa/scenario/exception/qa_scenario_exceptions.py`
- `src/hscaffold/model/module/qa/scenario/ambiguity/__init__.py`
- `src/hscaffold/model/module/qa/scenario/ambiguity/ambiguity.py`
- `src/hscaffold/model/module/qa/scenario/ambiguity/exception/__init__.py`
- `src/hscaffold/model/module/qa/scenario/ambiguity/exception/scenario_ambiguity_exceptions.py`

**Done when:** `uv run pytest tests/model/module/qa/scenario -n 2`, `uv run mypy src`, `uv run ruff check src/hscaffold/model/module/qa/scenario` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the scenario model, its ambiguity, its enums and its exceptions.

Read: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md (E-F8-02), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md (UC-F8-02), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37), and AGENT.md (Pydantic models, Exceptions, Messages). Example to follow: src/hscaffold/model/module/spec/check/finding/ with its exception package.

Every field has a Field(description=...) and a @field_validator(mode="before") named validate_&lt;field>, without @classmethod, that calls a helper of QaModel and raises the field's own exception when it gets None back. The rules across fields (judge only for ux, a script when accepted) are in a @model_validator(mode="after"). The clock accepts an ISO string or a datetime, because YAML gives a datetime, and refuses one without an offset. For the ambiguity, check that the value is a mapping or a ScenarioAmbiguity and return it unchanged: pydantic builds the nested model. The checks against the known IDs use the ValidationInfo of the validators of spec_refs and then. The existence of the persona is not checked here: T8.03 does it. Models never log. exception/__init__.py re-exports every exception in a sorted __all__.

Interface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {"known-ids": [...]}, empty without a context. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), SPEC_ID_PATTERN, NAME_PATTERN (no space), KNOWN_IDS = "known-ids". Shared enums of hscaffold.model.module.qa.enums: Severity (S1 to S4), Surface (gui, api, cli).
Rule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.

Module hscaffold.model.module.qa.scenario.enums (StrEnum, @unique, sorted by name)
  ScenarioKind: RULE="rule", JOURNEY="journey", UX="ux", UPGRADE="upgrade"
  ScenarioOracle: EXACT="exact", INVARIANT="invariant", STATE="state", PERMISSION="permission", DOCUMENT="document", JUDGE="judge"
  ScenarioStatus: DRAFT="draft", CANDIDATE="candidate", ACCEPTED="accepted", RETIRED="retired"

Module hscaffold.model.module.qa.scenario.ambiguity.ambiguity: class ScenarioAmbiguity(QaModel)
  question: str; spec_refs: List[str] (at least one); options: List[str] (at least one)
Package hscaffold.model.module.qa.scenario.ambiguity.exception: SEInvalidScenarioAmbiguityException (base), SEScenarioAmbiguityInvalidOptions, SEScenarioAmbiguityInvalidQuestion, SEScenarioAmbiguityInvalidSpecRefs

Module hscaffold.model.module.qa.scenario.scenario: class QaScenario(QaModel)
  CITATION_PATTERN: ClassVar[str] = r"\(([^()]+)\)\.?$"   the IDs in the brackets are separated by commas, each matching SPEC_ID_PATTERN
  id: str (NAME_PATTERN); title: str; kind: ScenarioKind; persona: str (SLUG_PATTERN); release: str (NAME_PATTERN)
  spec_refs: List[str] (at least one); rule_refs: List[str] (at least one); fixtures: List[str] (at least one)
  clock: Optional[datetime] = None   an ISO string or a datetime, always with an offset
  surface: Surface; given: List[str] (at least one); when: List[str] (at least one); then: List[str] (at least one, each ending with its citation)
  oracle: ScenarioOracle; severity_if_failed: Severity; ambiguity: Optional[ScenarioAmbiguity] = None
  script: Optional[str] = None (relative path with /); status: ScenarioStatus
Package hscaffold.model.module.qa.scenario.exception: SEInvalidQaScenarioException (base), SEQaScenarioInvalidAmbiguity (neither a mapping nor a ScenarioAmbiguity), SEQaScenarioInvalidClock, SEQaScenarioInvalidFixtures, SEQaScenarioInvalidGiven, SEQaScenarioInvalidId, SEQaScenarioInvalidKind, SEQaScenarioInvalidOracle, SEQaScenarioInvalidPersona, SEQaScenarioInvalidRelease, SEQaScenarioInvalidRuleRefs, SEQaScenarioInvalidScript, SEQaScenarioInvalidSeverityIfFailed, SEQaScenarioInvalidSpecRefs, SEQaScenarioInvalidStatus, SEQaScenarioInvalidSurface, SEQaScenarioInvalidThen (no list, empty, or a line that is no text), SEQaScenarioInvalidTitle, SEQaScenarioInvalidWhen, SEQaScenarioJudgeOutsideUx (judge with a kind other than ux), SEQaScenarioNoCitation (a then line that does not end with a citation), SEQaScenarioNoScript (accepted without a script), SEQaScenarioUnknownSpecRef (an ID of spec-refs or of a then citation absent from the known IDs of the context, named in the message)

### <a id="k13"></a>K13: Run verdict models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K10](#k10) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/qa/verdict/__init__.py`
- `src/hscaffold/model/module/qa/verdict/model.py`
- `src/hscaffold/model/module/qa/verdict/verdict.py`
- `src/hscaffold/model/module/qa/verdict/enums.py`
- `src/hscaffold/model/module/qa/verdict/exception/__init__.py`
- `src/hscaffold/model/module/qa/verdict/exception/verdict_exceptions.py`
- `src/hscaffold/model/module/qa/verdict/exception/run_verdict_exceptions.py`
- `src/hscaffold/model/module/qa/verdict/result/__init__.py`
- `src/hscaffold/model/module/qa/verdict/result/result.py`
- `src/hscaffold/model/module/qa/verdict/result/exception/__init__.py`
- `src/hscaffold/model/module/qa/verdict/result/exception/script_result_exceptions.py`
- `src/hscaffold/model/module/qa/verdict/coverage/__init__.py`
- `src/hscaffold/model/module/qa/verdict/coverage/coverage.py`
- `src/hscaffold/model/module/qa/verdict/coverage/exception/__init__.py`
- `src/hscaffold/model/module/qa/verdict/coverage/exception/verdict_coverage_exceptions.py`

**Done when:** `uv run pytest tests/model/module/qa/verdict -n 2`, `uv run mypy src`, `uv run ruff check src/hscaffold/model/module/qa/verdict` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the verdict of a run: the base it shares with the release verdict, the script results, the coverage, the enum and the exceptions. The model checks that a given status agrees with the findings; computing a verdict is T8.05's and stays out.

Read: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03, the fields, the table of rules, Format and validation), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md (UC-F8-04), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md (UC-F8-03, the run key and the degraded run), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37), and AGENT.md (Pydantic models, Exceptions, Messages). Example to follow: src/hscaffold/model/module/spec/check/finding/ with its exception package.

Every field has a Field(description=...) and a @field_validator(mode="before") named validate_&lt;field>, without @classmethod, that calls a helper of QaModel and raises the field's own exception when it gets None back. The rules across fields are in @model_validator(mode="after") methods, the base's in VerdictModel and the run's in RunVerdict, with different names so that both run. For nested models, check that each item is a mapping or an instance and return it unchanged: pydantic builds it. Branch on the finding kinds with match/case. Models never log. Each exception/__init__.py re-exports every exception of its files in a sorted __all__.

Interface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), NAME_PATTERN (no space). Shared enums of hscaffold.model.module.qa.enums: FindingKind (bug, usability-issue, ambiguity, test-defect, not-yet-delivered), Impact (low, medium, high), PersonaVerdict (usable, usable-with-workarounds, not-usable, not-applicable), ReleaseStatus (pass, pass-with-findings, blocked, aborted), Severity (S1 to S4).
Rule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.

Module hscaffold.model.module.qa.verdict.enums: ScriptStatus (StrEnum, @unique): PASS="pass", FAIL="fail", FLAKY="flaky"

Module hscaffold.model.module.qa.verdict.result.result: class ScriptResult(QaModel)
  id: str (the scenario, NAME_PATTERN); status: ScriptStatus; attempts: int (at least 1)
  failed_then: Optional[int] = None   index from 0 of the then line that failed; required when status is fail, refused when it is pass
  evidence: List[str] = []            relative paths with /
Package hscaffold.model.module.qa.verdict.result.exception: SEInvalidScriptResultException (base), SEScriptResultFailedThenMismatch, SEScriptResultInvalidAttempts, SEScriptResultInvalidEvidence, SEScriptResultInvalidFailedThen, SEScriptResultInvalidId, SEScriptResultInvalidStatus

Module hscaffold.model.module.qa.verdict.coverage.coverage: class VerdictCoverage(QaModel)
  covered: int (at least 0, at most delivered); delivered: int (at least 0)
  property ratio -> float   covered over delivered, 0.0 when nothing is delivered; 22 over 25 gives 0.88
Package hscaffold.model.module.qa.verdict.coverage.exception: SEInvalidVerdictCoverageException (base), SEVerdictCoverageExceeded (covered above delivered), SEVerdictCoverageInvalidCovered, SEVerdictCoverageInvalidDelivered

Module hscaffold.model.module.qa.verdict.model: class VerdictModel(QaModel), the base of the verdict of a run and of the one sent to the release pipeline
  RUN_ID_PATTERN: ClassVar[str] = r"^(?P&lt;release>\S+)-(?P&lt;key>[0-9a-f]{12})-a(?P&lt;attempt>[1-9][0-9]*)$"
  UNRATED: ClassVar[str] = "unrated"
  run_id: str
  persona_verdicts: Dict[str, PersonaVerdict]        keys match SLUG_PATTERN, may be empty
  release_status: ReleaseStatus
  counts: Dict[FindingKind, Dict[str, int]]          may be empty; the inner keys are S1 to S4 for bug, low, medium, high for usability-issue and unrated for the other kinds; values of at least 0
  After the fields, a mismatch raises SEVerdictStatusMismatch: with an S1 bug counted or a not-usable persona, the status is blocked or aborted; blocked needs one of those two; pass allows no usable-with-workarounds persona. aborted is accepted with any findings.
Package hscaffold.model.module.qa.verdict.exception
  verdict_exceptions.py: SEInvalidVerdictException (base), SEVerdictInvalidCounts, SEVerdictInvalidPersonaVerdicts, SEVerdictInvalidReleaseStatus, SEVerdictInvalidRunId, SEVerdictStatusMismatch
  run_verdict_exceptions.py: SEInvalidRunVerdictException (base), SERunVerdictDegradedPass, SERunVerdictInvalidCost, SERunVerdictInvalidCoverage, SERunVerdictInvalidDegraded, SERunVerdictInvalidProvisional, SERunVerdictInvalidRunKey, SERunVerdictInvalidScriptResults, SERunVerdictNoFinding, SERunVerdictRunKeyMismatch

Module hscaffold.model.module.qa.verdict.verdict: class RunVerdict(VerdictModel)
  RUN_KEY_PATTERN: ClassVar[str] = r"^[0-9a-f]{12}$"
  run_key: str                                   equal to the key of run_id, else SERunVerdictRunKeyMismatch
  script_results: List[ScriptResult]             may be empty
  provisional: List[str] = []                    each a key of persona_verdicts, else SERunVerdictInvalidProvisional
  degraded: bool                                 a bool only; true with pass raises SERunVerdictDegradedPass
  coverage: VerdictCoverage
  cost: Optional[Dict[str, Dict[str, int]]] = None   tokens by stage, then by model, each at least 0
  Not degraded, pass-with-findings with no usable-with-workarounds persona raises SERunVerdictNoFinding.

### <a id="k14"></a>K14: Bug report model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K10](#k10) | [K17](#k17), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/qa/bug/__init__.py`
- `src/hscaffold/model/module/qa/bug/bug.py`
- `src/hscaffold/model/module/qa/bug/enums.py`
- `src/hscaffold/model/module/qa/bug/exception/__init__.py`
- `src/hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py`
- `src/hscaffold/model/module/qa/bug/occurrence/__init__.py`
- `src/hscaffold/model/module/qa/bug/occurrence/occurrence.py`
- `src/hscaffold/model/module/qa/bug/occurrence/exception/__init__.py`
- `src/hscaffold/model/module/qa/bug/occurrence/exception/bug_occurrence_exceptions.py`

**Done when:** `uv run pytest tests/model/module/qa/bug -n 2`, `uv run mypy src`, `uv run ruff check src/hscaffold/model/module/qa/bug` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the bug report model, its occurrences, its enum and its exceptions. Computing a fingerprint is T8.06's: the model checks its form and its prefix only.

Read: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md (E-F8-04), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md (UC-F8-04), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37), docs/specs/06-decisions/technical/d38-kebab-case-data-names.md (D38: the fingerprint is joined with a dash, as its example shows), and AGENT.md (Pydantic models, Exceptions, Messages). Example to follow: src/hscaffold/model/module/spec/check/finding/ with its exception package.

Every field has a Field(description=...) and a @field_validator(mode="before") named validate_&lt;field>, without @classmethod, that calls a helper of QaModel and raises the field's own exception when it gets None back. The credential search is a @model_validator(mode="before") on the raw data; the rules by kind are in a @model_validator(mode="after"), which takes the ValidationInfo for the known IDs.

CREDENTIAL_PATTERNS covers: an Authorization or Proxy-Authorization header; Bearer followed by at least 16 token characters; a Cookie or Set-Cookie header with a name=value pair; a JSON web token (three dotted parts, the first starting eyJ); the known prefixes ghp_, gho_, ghu_, ghs_, ghr_, github_pat_, glpat-, xox?-, sk- and AKIA followed by a long value; and token=, access-token=, api-key= or session-id= followed by at least 8 characters. A sentence that only uses the words token, cookie, basic or authorisation passes. No message ever quotes a value found by this search.

The field date is annotated datetime.date with `import datetime`, so that its name does not hide its type. Models never log. Each exception/__init__.py re-exports every exception in a sorted __all__.

Interface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str] (a relative path with / or an http(s) address); _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {"known-ids": [...]}, empty without a context. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), SPEC_ID_PATTERN, NAME_PATTERN (no space), KNOWN_IDS = "known-ids". Shared enums of hscaffold.model.module.qa.enums: FindingKind (bug, usability-issue, ambiguity, test-defect, not-yet-delivered), Impact (low, medium, high), Severity (S1 to S4).
Rule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.

Module hscaffold.model.module.qa.bug.enums: BugState (StrEnum, @unique): NEW="new", REPORTED="reported", PASSING_ONCE="passing-once", CLOSE_PROPOSED="close-proposed", CLOSED="closed", REOPENED="reopened", WONT_FIX="wont-fix", DUPLICATE="duplicate"

Module hscaffold.model.module.qa.bug.occurrence.occurrence: class BugOccurrence(QaModel)
  run: str (NAME_PATTERN); build: str (NAME_PATTERN); date: datetime.date (an ISO YYYY-MM-DD string or a date, never a datetime)
Package hscaffold.model.module.qa.bug.occurrence.exception: SEInvalidBugOccurrenceException (base), SEBugOccurrenceInvalidBuild, SEBugOccurrenceInvalidDate, SEBugOccurrenceInvalidRun

Module hscaffold.model.module.qa.bug.bug: class BugReport(QaModel)
  FINGERPRINT_PATTERN: ClassVar[str] = r"^(bug|ux|amb|td)-[0-9a-f]{16}$"
  QUOTE_WORDS_MAX: ClassVar[int] = 25
  EVERY_PERSONA: ClassVar[str] = "*"
  CREDENTIAL_PATTERNS: ClassVar[Tuple[str, ...]]   what a token, a cookie or an authorisation header looks like
  fingerprint: str; kind: FindingKind; severity: Optional[Severity] = None; impact: Optional[Impact] = None
  persona: str (SLUG_PATTERN or *); spec_refs: List[str] = []; quote: Optional[str] = None (at most 25 words)
  expected: str; actual: str; steps: List[str] (at least one); script: Optional[str] = None (relative path with /)
  scenario: str (NAME_PATTERN); rule_refs: List[str] (at least one); evidence: List[str] (links, may be empty)
  intermittent: bool = False (a bool only); occurrences: List[BugOccurrence] (at least one)
  remote: Optional[str] = None; replay: str; state: BugState
  Before the fields, every string of the raw data, nested ones included, is searched for CREDENTIAL_PATTERNS: SEBugReportCredential names the top-level key and never the value.
  After the fields: a bug has severity, spec-refs, quote and script; a usability issue has impact; the prefix of the fingerprint is bug for bug, ux for usability-issue, amb for ambiguity, td for test-defect and any of the four for not-yet-delivered; replay contains the fingerprint; for a bug only, every spec-refs ID is among the known IDs of the context.
Package hscaffold.model.module.qa.bug.exception: SEInvalidBugReportException (base), SEBugReportCredential, SEBugReportFingerprintMismatch, SEBugReportInvalidActual, SEBugReportInvalidEvidence, SEBugReportInvalidExpected, SEBugReportInvalidFingerprint, SEBugReportInvalidImpact, SEBugReportInvalidIntermittent, SEBugReportInvalidKind, SEBugReportInvalidOccurrences, SEBugReportInvalidPersona, SEBugReportInvalidQuote (empty or too long), SEBugReportInvalidRemote, SEBugReportInvalidReplay, SEBugReportInvalidRuleRefs, SEBugReportInvalidScenario, SEBugReportInvalidScript, SEBugReportInvalidSeverity, SEBugReportInvalidSpecRefs, SEBugReportInvalidState, SEBugReportInvalidSteps, SEBugReportNoImpact, SEBugReportNoQuote, SEBugReportNoScript, SEBugReportNoSeverity, SEBugReportNoSpecRefs, SEBugReportReplayMismatch, SEBugReportUnknownSpecRef

### <a id="k15"></a>K15: Release manifest and release event models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K10](#k10) | [K17](#k17), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/qa/release/manifest/__init__.py`
- `src/hscaffold/model/module/qa/release/manifest/manifest.py`
- `src/hscaffold/model/module/qa/release/manifest/exception/__init__.py`
- `src/hscaffold/model/module/qa/release/manifest/exception/release_manifest_exceptions.py`
- `src/hscaffold/model/module/qa/release/event/__init__.py`
- `src/hscaffold/model/module/qa/release/event/event.py`
- `src/hscaffold/model/module/qa/release/event/exception/__init__.py`
- `src/hscaffold/model/module/qa/release/event/exception/release_event_exceptions.py`

**Done when:** `uv run pytest tests/model/module/qa/release/manifest tests/model/module/qa/release/event -n 2`, `uv run mypy src`, `uv run ruff check src/hscaffold/model/module/qa/release` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the two release contracts the fleet receives: the manifest, which lists the specification IDs a build delivers, and the event that announces the build.

Read: docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md (row T8.01), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md (UC-F8-02, the manifest), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md (UC-F8-03, the event and the run key), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37), and AGENT.md (Pydantic models, Exceptions, Messages). Example to follow: src/hscaffold/model/module/spec/check/finding/ with its exception package.

The package hscaffold.model.module.qa.release already exists: do not change its __init__.py. Every field has a Field(description=...) and a @field_validator(mode="before") named validate_&lt;field>, without @classmethod, that calls a helper of QaModel and raises the field's own exception when it gets None back. The overlap of delivers and later is checked in a @model_validator(mode="after"), and the known IDs through the ValidationInfo. Models never log. Each exception/__init__.py re-exports every exception in a sorted __all__.

Interface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {"known-ids": [...]}, empty without a context. Its ClassVars: SPEC_ID_PATTERN, NAME_PATTERN (no space), URL_PATTERN (an http or https address without user information), KNOWN_IDS = "known-ids".
Rule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.

Module hscaffold.model.module.qa.release.manifest.manifest: class ReleaseManifest(QaModel)
  CHECKSUM_PATTERN: ClassVar[str] = r"^[0-9a-f]{64}$"
  release: str (NAME_PATTERN); build: str (an image digest or another build identifier, NAME_PATTERN)
  spec_checksum: str (the SHA-256 of the specification export, CHECKSUM_PATTERN)
  delivers: List[str]             the specification IDs the build delivers, at least one, no duplicate, in the order of the file
  later: Dict[str, str] = {}      a specification ID to the later release that delivers it
Package hscaffold.model.module.qa.release.manifest.exception: SEInvalidReleaseManifestException (base), SEReleaseManifestInvalidBuild, SEReleaseManifestInvalidDelivers, SEReleaseManifestInvalidLater, SEReleaseManifestInvalidRelease, SEReleaseManifestInvalidSpecChecksum, SEReleaseManifestOverlap (an ID both in delivers and in later), SEReleaseManifestUnknownSpecId (an ID of delivers or later absent from the known IDs of the context, named in the message)

Module hscaffold.model.module.qa.release.event.event: class ReleaseEvent(QaModel)
  release: str (NAME_PATTERN); build: str (NAME_PATTERN); manifest: str (the relative path, with /, of the release manifest)
  target: Optional[str] = None    the public address of the test environment, URL_PATTERN
Package hscaffold.model.module.qa.release.event.exception: SEInvalidReleaseEventException (base), SEReleaseEventInvalidBuild, SEReleaseEventInvalidManifest, SEReleaseEventInvalidRelease, SEReleaseEventInvalidTarget (its message never quotes the value, which may hold a password)

### <a id="k16"></a>K16: Release verdict model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K13](#k13) | [K17](#k17), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/qa/release/verdict/__init__.py`
- `src/hscaffold/model/module/qa/release/verdict/verdict.py`
- `src/hscaffold/model/module/qa/release/verdict/exception/__init__.py`
- `src/hscaffold/model/module/qa/release/verdict/exception/release_verdict_exceptions.py`

**Done when:** `uv run pytest tests/model/module/qa/release/verdict -n 2`, `uv run mypy src`, `uv run ruff check src/hscaffold/model/module/qa/release/verdict` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the release verdict, the small event the fleet sends to the release pipeline: the status, the persona verdicts, the counts and a link to the report. It adds one field to VerdictModel, which already holds the others and their agreement.

Read: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03, Relations), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md (UC-F8-04), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37), and AGENT.md (Pydantic models, Exceptions, Messages). Read src/hscaffold/model/module/qa/verdict/model.py and verdict.py first and write this model the same way.

The package hscaffold.model.module.qa.release already exists: do not change its __init__.py. The field has a Field(description=...) and a @field_validator(mode="before") named validate_report, without @classmethod. Models never log. exception/__init__.py re-exports both exceptions in a sorted __all__.

Interface (the tests and the code meet on it): Base: hscaffold.model.module.qa.verdict.model.VerdictModel(QaModel), with the fields run_id: str (&lt;release>-&lt;12 hex characters>-a&lt;attempt>), persona_verdicts: Dict[str, PersonaVerdict], release_status: ReleaseStatus, counts: Dict[FindingKind, Dict[str, int]] (inner keys S1 to S4 for bug, low, medium, high for usability-issue, unrated for the others), and the exceptions of hscaffold.model.module.qa.verdict.exception: SEInvalidVerdictException, SEVerdictInvalidCounts, SEVerdictInvalidPersonaVerdicts, SEVerdictInvalidReleaseStatus, SEVerdictInvalidRunId, SEVerdictStatusMismatch (an S1 bug or a not-usable persona without blocked or aborted, blocked without either, pass with a usable-with-workarounds persona). QaModel, its base, forbids extra keys, is frozen, reads and writes kebab-case keys, and offers the static helper _link(value) -> Optional[str] (a relative path with / or an http(s) address, None for a refused value).
Rule: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.

Module hscaffold.model.module.qa.release.verdict.verdict: class ReleaseVerdict(VerdictModel)
  report: str    the link to the report
Package hscaffold.model.module.qa.release.verdict.exception: SEInvalidReleaseVerdictException (base), SEReleaseVerdictInvalidReport

### <a id="k17"></a>K17: Contract reader and its errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K09](#k09), [K11](#k11), [K12](#k12), [K14](#k14), [K15](#k15), [K16](#k16) | [K18](#k18), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/contract/__init__.py`
- `src/hscaffold/module/qa/contract/contract.py`
- `src/hscaffold/module/qa/exception/__init__.py`
- `src/hscaffold/module/qa/exception/qa_errors.py`

**Done when:** `uv run pytest tests/module/qa -n 2`, `uv run mypy src`, `uv run ruff check src/hscaffold/module/qa` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write FleetContract, the one class that gives the schema, the example and the model of a fleet contract and reads a project's file into that model, and the errors of the QA module.

Read: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md (E-F8-01: YAML, the field named), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03: JSON), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md (UC-F8-02, error flows), docs/specs/03-technical/repository-layout.md (the layers), docs/specs/05-non-functional/platforms.md (Platforms), and AGENT.md (one class and one file per entity, Loggers, Logging, Messages, Exceptions). Examples to follow: src/hscaffold/module/spec/exception/spec_errors.py for the errors, src/hscaffold/module/rule/hook/set/set.py for a class that reads YAML.

The module layer imports the models, never the other way round. The class stores its own logger: self.logger = logger if logger else getLogger(__name__). Log at ERROR just before each raise, at INFO what was read, at DEBUG the steps, with lazy arguments, and never a value of the data. Keep the cause of each error (from error). For a pydantic.ValidationError, name the locations and the messages of error.errors(), never the input: a bug report may hold a credential. Open files with encoding="utf-8". The schemas and examples are written by the next tasks: schema() and example() read them from the folder, and the tests give a folder of their own.

Interface (the tests and the code meet on it): Package hscaffold.module.qa.exception, file qa_errors.py
  class SEQaError(hscaffold.core.exception.SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  class SEQaContractInvalid(SEQaError): EXIT_CODE = ExitCode.FAILURE       data that the model of its contract refuses
  class SEQaContractUnreadable(SEQaError): EXIT_CODE = ExitCode.FAILURE    a file that is missing, cannot be read or parsed, or a schema or example that is no object
  Each takes (cause, action).

Module hscaffold.module.qa.contract.contract: class FleetContract
  SCHEMA_FOLDER: ClassVar[str] = "schema"; EXAMPLE_FOLDER: ClassVar[str] = "example"; SUFFIX: ClassVar[str] = ".json"
  MODELS: ClassVar[Dict[ContractName, Type[QaModel]]]: persona -> QaPersona, scenario -> QaScenario, verdict -> RunVerdict, bug-report -> BugReport, release-manifest -> ReleaseManifest, release-event -> ReleaseEvent, release-verdict -> ReleaseVerdict
  __init__(self, name: ContractName, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None    folder defaults to the folder of the module
  property model -> Type[QaModel]
  schema(self) -> Dict[str, JsonValue]      raises SEQaContractUnreadable
  example(self) -> Dict[str, JsonValue]     raises SEQaContractUnreadable
  load(self, data: JsonValue, source: str, known_ids: Optional[Sequence[str]] = None) -> QaModel
      validates with the context {"known-ids": list(known_ids)} when known_ids is given; raises SEQaContractInvalid from the model's exception or from pydantic.ValidationError; the message names the source and each refused field (kebab-case), and never quotes a value taken from a pydantic.ValidationError
  read(self, path: Path, known_ids: Optional[Sequence[str]] = None) -> QaModel
      a .json file is read as JSON, any other as YAML (yaml.safe_load), in UTF-8; raises SEQaContractUnreadable or SEQaContractInvalid

The models: hscaffold.model.module.qa.persona.persona.QaPersona, hscaffold.model.module.qa.scenario.scenario.QaScenario, hscaffold.model.module.qa.verdict.verdict.RunVerdict, hscaffold.model.module.qa.bug.bug.BugReport, hscaffold.model.module.qa.release.manifest.manifest.ReleaseManifest, hscaffold.model.module.qa.release.event.event.ReleaseEvent, hscaffold.model.module.qa.release.verdict.verdict.ReleaseVerdict, all subclasses of hscaffold.model.module.qa.model.QaModel; hscaffold.model.module.qa.enums.ContractName names them. Required keys: persona: id, spec-name, spec-refs, kind, surfaces, skill, status. Release manifest: release, build, spec-checksum (64 hex characters), delivers. Scenario: id, title, kind, persona, release, spec-refs, rule-refs, fixtures, surface, given, when, then (each line ends with its citation in brackets), oracle, severity-if-failed, status. Bug report: fingerprint, kind, persona, expected, actual, steps, scenario, rule-refs, evidence, occurrences (run, build, date), replay, state, and severity, spec-refs, quote, script for a bug.

### <a id="k21"></a>K21: README of the QA models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K11](#k11), [K12](#k12), [K14](#k14), [K15](#k15), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/qa/README.md`
- `src/hscaffold/model/module/qa/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/qa` prints nothing.

**Brief:**

Write the README of the new package src/hscaffold/model/module/qa/ and draw its graph. Use the readme skill (.claude/skills/readme/) and docs/harness/rules/tkt-29.md (TKT-29) for the shape, and src/hscaffold/model/module/spec/README.md as the nearest example.

Read the code first, every model, enum and exception package of the folder. Then docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md (E-F8-01), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md (E-F8-02), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md (E-F8-04), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37) and docs/specs/03-technical/repository-layout.md.

Say: what each model is and which page specifies it; what each one refuses and why it matters to a team (a table of rules, each with its exception); the base QaModel, its kebab-case keys and the known-ids validation context, with who gives it (T8.02 and T8.03); VerdictModel, shared by the run verdict and the release verdict; what the models leave to later tickets (the fingerprint to T8.06, the verdict computation to T8.05). A Mermaid class or flow diagram shows the models and their links. Give the command that runs their tests: `uv run pytest tests/model/module/qa -n 2`.

Keep every link relative and working, in plain British English with no em dash. Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/qa`.

### <a id="k18"></a>K18: Schemas and examples of the persona, the scenario and the bug report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K08](#k08), [K17](#k17) | [K20](#k20), [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/contract/schema/persona.json`
- `src/hscaffold/module/qa/contract/schema/scenario.json`
- `src/hscaffold/module/qa/contract/schema/bug-report.json`
- `src/hscaffold/module/qa/contract/example/persona.json`
- `src/hscaffold/module/qa/contract/example/scenario.json`
- `src/hscaffold/module/qa/contract/example/bug-report.json`

**Done when:** `uv run pytest tests/contract/qa -n 2 -k "persona or scenario or bug"` passes, every selected test included, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write by hand the JSON Schema file and the example of three contracts. This task writes JSON only.

Read: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md (E-F8-01), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md (E-F8-02), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md (E-F8-04), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), then the models src/hscaffold/model/module/qa/persona/persona.py, src/hscaffold/model/module/qa/scenario/scenario.py and src/hscaffold/model/module/qa/bug/bug.py with their enums, and tests/contract/qa/checker.py for the keywords a schema may use.

Each schema says what its model says, as far as a schema can: the same keys and required keys, the patterns of the model, the enum values, at least one item where the model asks for one, unique specification IDs. An optional key accepts null where the model does. Nested objects are in $defs. The rules across keys use allOf with if and then: for the scenario, judge needs the kind ux and accepted needs a script, and each then line ends with its citation; for the bug report, a bug needs severity, spec-refs, quote and script, a usability issue needs impact, and the quote has at most 25 words (a pattern).

The examples use the values the entity pages give: the field technician, the scenario SC-1.4-TECH-0042 and the bug bug-5c0d2f19a7e3b641. They tell one story: the persona is the one of the scenario, and the bug comes from that scenario and cites UC-A1-04. Write every optional key that has an example on the page. Paths are relative with /, and no example holds a secret. The persona and the scenario are YAML files in a project, and JSON is valid YAML: the shipped examples are JSON because YAML files live only in src/hscaffold/conf/.

Interface (the tests and the code meet on it): Read by the tests: hscaffold.model.module.qa.enums.ContractName (StrEnum): BUG_REPORT="bug-report", PERSONA="persona", RELEASE_EVENT="release-event", RELEASE_MANIFEST="release-manifest", RELEASE_VERDICT="release-verdict", SCENARIO="scenario", VERDICT="verdict".
hscaffold.module.qa.contract.contract.FleetContract(name: ContractName, folder: Optional[Path] = None, logger: Optional[Logger] = None): property model -> Type[QaModel]; schema() -> Dict[str, JsonValue]; example() -> Dict[str, JsonValue]; load(data: JsonValue, source: str, known_ids: Optional[Sequence[str]] = None) -> QaModel; raises SEQaContractInvalid (hscaffold.module.qa.exception) for data the model refuses.

Files, one pair per contract, UTF-8, two-space indentation, one final newline:
  src/hscaffold/module/qa/contract/schema/&lt;contract name>.json
  src/hscaffold/module/qa/contract/example/&lt;contract name>.json
Every schema: "$schema": "https://json-schema.org/draft/2020-12/schema", "title", "description", "type": "object", "additionalProperties": false, "required" (the required keys of the model) and "properties" (every key of the model, kebab-case, each with a description).

Module tests.contract.qa.checker: class SchemaChecker
  KEYWORDS: ClassVar[FrozenSet[str]]: $schema, $id, $defs, $ref (local, #/$defs/&lt;name>), title, description, type (a name or a list of names), enum, const, pattern (searched), minLength, minimum, minItems, maxItems, uniqueItems, items, properties, propertyNames, required, additionalProperties (a boolean or a schema), allOf, anyOf, not, if, then
  __init__(self, schema: Dict[str, JsonValue]) -> None
  unsupported(self) -> List[str]                      the JSON pointers of the keywords of the schema outside KEYWORDS
  problems(self, instance: JsonValue) -> List[str]    one "&lt;JSON pointer of the value>: &lt;what is wrong>" per problem, empty when the instance is valid; a missing key is named in the text

### <a id="k19"></a>K19: Schemas and examples of the verdicts, the manifest and the event

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K08](#k08), [K17](#k17) | [K20](#k20), [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/contract/schema/verdict.json`
- `src/hscaffold/module/qa/contract/schema/release-manifest.json`
- `src/hscaffold/module/qa/contract/schema/release-event.json`
- `src/hscaffold/module/qa/contract/schema/release-verdict.json`
- `src/hscaffold/module/qa/contract/example/verdict.json`
- `src/hscaffold/module/qa/contract/example/release-manifest.json`
- `src/hscaffold/module/qa/contract/example/release-event.json`
- `src/hscaffold/module/qa/contract/example/release-verdict.json`

**Done when:** `uv run pytest tests/contract/qa -n 2 -k "verdict or release"` passes, every selected test included, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write by hand the JSON Schema file and the example of four contracts. This task writes JSON only.

Read: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md (UC-F8-02, the manifest), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md (UC-F8-03, the event), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md (UC-F8-04), then the models src/hscaffold/model/module/qa/verdict/ (model.py, verdict.py, result/result.py, coverage/coverage.py) and src/hscaffold/model/module/qa/release/ (manifest, event, verdict) with src/hscaffold/model/module/qa/enums.py, and tests/contract/qa/checker.py for the keywords a schema may use.

Each schema says what its model says, as far as a schema can: the same keys and required keys, the patterns of the model, the enum values, at least one delivered ID, unique IDs, counts of at least 0. An optional key accepts null where the model does. Nested objects are in $defs, and maps use propertyNames and additionalProperties. For the verdict, allOf with if and then refuses pass when degraded is true. The agreement of the status with the findings is the model's, and the schema's description says so.

The examples tell one story, with the values of the entity page: release 1.4, the run 1.4-7c21e0a94b1f-a1, the persona field-technician not-usable, one S1 bug counted, the status blocked, the coverage 22 of 25, and the manifest delivering UC-A1-04. Write every optional key that has an example on the page. The report link and the evidence are relative paths with /, the address is on example.com, and no example holds a secret.

Interface (the tests and the code meet on it): Read by the tests: hscaffold.model.module.qa.enums.ContractName (StrEnum): BUG_REPORT="bug-report", PERSONA="persona", RELEASE_EVENT="release-event", RELEASE_MANIFEST="release-manifest", RELEASE_VERDICT="release-verdict", SCENARIO="scenario", VERDICT="verdict".
hscaffold.module.qa.contract.contract.FleetContract(name: ContractName, folder: Optional[Path] = None, logger: Optional[Logger] = None): property model -> Type[QaModel]; schema() -> Dict[str, JsonValue]; example() -> Dict[str, JsonValue]; load(data: JsonValue, source: str, known_ids: Optional[Sequence[str]] = None) -> QaModel; raises SEQaContractInvalid (hscaffold.module.qa.exception) for data the model refuses.

Files, one pair per contract, UTF-8, two-space indentation, one final newline:
  src/hscaffold/module/qa/contract/schema/&lt;contract name>.json
  src/hscaffold/module/qa/contract/example/&lt;contract name>.json
Every schema: "$schema": "https://json-schema.org/draft/2020-12/schema", "title", "description", "type": "object", "additionalProperties": false, "required" (the required keys of the model) and "properties" (every key of the model, kebab-case, each with a description).

Module tests.contract.qa.checker: class SchemaChecker
  KEYWORDS: ClassVar[FrozenSet[str]]: $schema, $id, $defs, $ref (local, #/$defs/&lt;name>), title, description, type (a name or a list of names), enum, const, pattern (searched), minLength, minimum, minItems, maxItems, uniqueItems, items, properties, propertyNames, required, additionalProperties (a boolean or a schema), allOf, anyOf, not, if, then
  __init__(self, schema: Dict[str, JsonValue]) -> None
  unsupported(self) -> List[str]                      the JSON pointers of the keywords of the schema outside KEYWORDS
  problems(self, instance: JsonValue) -> List[str]    one "&lt;JSON pointer of the value>: &lt;what is wrong>" per problem, empty when the instance is valid; a missing key is named in the text

### <a id="k20"></a>K20: README of the QA module, with the test-environment contract

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K18](#k18), [K19](#k19) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/qa/README.md`
- `src/hscaffold/module/qa/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/qa` prints nothing.

**Brief:**

Update the README of src/hscaffold/module/qa/ now that the contracts exist, and document there the test-environment contract. Use the readme skill (.claude/skills/readme/) and docs/harness/rules/tkt-29.md (TKT-29) for the shape.

Read the code first: src/hscaffold/module/qa/contract/ (contract.py, schema/, example/) and src/hscaffold/module/qa/exception/. Then docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md (row T8.01), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md to e-f8-04-bug-report.md in the same folder (E-F8-01 to E-F8-04), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md (BR-F8-04), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md (UC-F8-03) and docs/specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md (D14).

1. Say what is built (the contracts, T8.01) and what is still to come (T8.02 to T8.07): correct the status badge, the note, the table of tickets (the models are in model/module/qa/), the structure and the graph's text.
2. Explain FleetContract: the seven contracts, each with its model, its schema, its example, its file format in a project and its specification; how a file is read and refused, with the field named; the known-ids check. Show one short Python example that runs.
3. Add a section on the test-environment contract, the interface a product may expose to the fleet. Say first that it is Proposed, optional per project, and documentation only: nothing calls it before T8.04. One table with the five operations of the roadmap row, reset, snapshots, clock, manifest and job control: what each does, what it is given, what it answers, and who may call it (only the engine creates or restores a snapshot, UC-F8-03). The manifest operation answers the release-manifest contract, and the clock takes a date and time with an offset, as the clock of a scenario. Then what a run loses without it: no upgrade test, no clock control, a fresh data set per run, the label degraded and never the status pass. Do not invent an address, a port or an HTTP path: the specifications give none, and T8.04 settles the transport.

Keep every link relative and working, in plain British English with no em dash. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/qa`.

### <a id="k22"></a>K22: README of the contract suite

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K18](#k18), [K19](#k19) | none |

**Files** (only this task may change them in its wave):

- `tests/contract/README.md`
- `tests/contract/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder tests/contract` prints nothing, and `uv run pytest tests/contract -n 2` passes.

**Brief:**

Add the QA fleet contracts to the README of tests/contract/ and redraw its graph. Use the readme skill (.claude/skills/readme/) and docs/harness/rules/tkt-29.md (TKT-29) for the shape. Keep what the page says of the other suites, the GitLab issues suite of T4.11 included: start from the page as it is once T4.11 is merged.

Read tests/contract/qa/ first, then docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md (E-F8-01), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md (E-F8-02), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md (E-F8-04), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03) and docs/specs/05-non-functional/platforms.md (Platforms).

Add: one sentence in the status note (built by T8.01, qa/); the rows of the specification table; the rules in the business logic list (every example validates against its schema and loads into its model, a file that breaks its schema fails, a schema uses only the keywords the checker knows); a short part on how it works, with SchemaChecker, the three test files and why no JSON Schema library is used (none is a dependency of the repository); the folder in the structure tree; the command `uv run pytest tests/contract/qa -n 2`, with no network, on Windows, macOS and Linux; and the links of the related documentation.

Keep every link relative and working, in plain British English with no em dash. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder tests/contract`.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the base model and the shared enums",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/qa/test_model.py",
      "tests/model/module/qa/test_enums.py"
    ],
    "brief": "Write the tests of the base of every QA fleet model and of the enums several contracts share, before the code exists.\n\nRead: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md (E-F8-01), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md (E-F8-04), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37), docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md (D21), and AGENT.md (Tests). Follow the shape of tests/model/module/spec/check/test_enums.py for the enums.\n\ntest_model.py, class TestQaModel: declare one small sample subclass of QaModel inside a fixture or a test (never a second class at module level), with one two-word field and one defaulted field. Check that the key is read in kebab-case and by its Python name, that it is written in kebab-case, that an unknown key is refused with pydantic.ValidationError, that the model is frozen. Check the public patterns on good and bad values: SPEC_ID_PATTERN accepts U03, UC-A1-04, BR-F4-08, D25 and refuses lower case, an ID without a digit, a trailing dash and an empty string; SLUG_PATTERN accepts field-technician and refuses Field, a_b and a--b. Do not test the private helpers: the tests of each model cover them.\n\ntest_enums.py, one class TestEnums: the pinned values of each enum in their order, and an unknown value refused.\n\nStyle: from __future__ import annotations first, no docstrings needed, names as sentences, no unittest.mock, List and Dict from typing, never a union with |, lines up to 120 characters.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.qa.model\n  EnumT = TypeVar(\"EnumT\", bound=StrEnum)  (the one type variable at module level)\n  class QaModel(pydantic.BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    SPEC_ID_PATTERN: ClassVar[str] = r\"^(?=.*[0-9])[A-Z][A-Z0-9]*(-[A-Z0-9]+)*$\"\n    SLUG_PATTERN: ClassVar[str] = r\"^[a-z][a-z0-9]*(-[a-z0-9]+)*$\"\n    NAME_PATTERN: ClassVar[str] = r\"^\\S+$\"\n    DRIVE_PATTERN: ClassVar[str] = r\"^[A-Za-z]:\"\n    URL_PATTERN: ClassVar[str] = r\"^https?://[^\\s/@]+(/[^\\s]*)?$\"   (no user information)\n    PATH_SEPARATOR: ClassVar[str] = \"/\"\n    KNOWN_IDS: ClassVar[str] = \"known-ids\"   (the key of the validation context that lists the specification IDs that exist)\n    Static helpers, under the Internal banner. Each returns None for a refused value and raises nothing:\n    _text(value: JsonValue) -> Optional[str]                              stripped, not empty\n    _matching(value: JsonValue, pattern: str) -> Optional[str]            stripped, matches the whole pattern\n    _texts(value: JsonValue, count_min: int = 1) -> Optional[List[str]]   a list or tuple of at least count_min non-empty strings, stripped\n    _spec_ids(value: JsonValue, count_min: int = 1) -> Optional[List[str]]  as _texts, each matching SPEC_ID_PATTERN, no duplicate\n    _path(value: JsonValue) -> Optional[str]                              relative, with /, no backslash, no drive letter, no empty, . or .. segment\n    _link(value: JsonValue) -> Optional[str]                              a _path or a string matching URL_PATTERN\n    _count(value: JsonValue, count_min: int = 0) -> Optional[int]         an int of at least count_min, never a bool\n    _member(value: JsonValue, kind: Type[EnumT]) -> Optional[EnumT]       a member of the enum or its value\n    _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str]  the IDs absent from info.context[KNOWN_IDS]; an empty list when there is no context or no such key\n\nModule hscaffold.model.module.qa.enums, every class a StrEnum with @unique, sorted by name, members in this order\n  ContractName: BUG_REPORT=\"bug-report\", PERSONA=\"persona\", RELEASE_EVENT=\"release-event\", RELEASE_MANIFEST=\"release-manifest\", RELEASE_VERDICT=\"release-verdict\", SCENARIO=\"scenario\", VERDICT=\"verdict\"\n  FindingKind: BUG=\"bug\", USABILITY_ISSUE=\"usability-issue\", AMBIGUITY=\"ambiguity\", TEST_DEFECT=\"test-defect\", NOT_YET_DELIVERED=\"not-yet-delivered\"\n  Impact: LOW=\"low\", MEDIUM=\"medium\", HIGH=\"high\"\n  PersonaVerdict: USABLE=\"usable\", USABLE_WITH_WORKAROUNDS=\"usable-with-workarounds\", NOT_USABLE=\"not-usable\", NOT_APPLICABLE=\"not-applicable\"\n  ReleaseStatus: PASS=\"pass\", PASS_WITH_FINDINGS=\"pass-with-findings\", BLOCKED=\"blocked\", ABORTED=\"aborted\"\n  Severity: S1=\"S1\", S2=\"S2\", S3=\"S3\", S4=\"S4\"\n  Surface: GUI=\"gui\", API=\"api\", CLI=\"cli\"",
    "done_when": "`uv run ruff check tests/model/module/qa` and `uv run ruff format --check tests/model/module/qa` pass, and `uv run pytest tests/model/module/qa/test_model.py tests/model/module/qa/test_enums.py -n 2` fails only because hscaffold.model.module.qa does not exist yet.",
    "interface": "Module hscaffold.model.module.qa.model\n  EnumT = TypeVar(\"EnumT\", bound=StrEnum)  (the one type variable at module level)\n  class QaModel(pydantic.BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    SPEC_ID_PATTERN: ClassVar[str] = r\"^(?=.*[0-9])[A-Z][A-Z0-9]*(-[A-Z0-9]+)*$\"\n    SLUG_PATTERN: ClassVar[str] = r\"^[a-z][a-z0-9]*(-[a-z0-9]+)*$\"\n    NAME_PATTERN: ClassVar[str] = r\"^\\S+$\"\n    DRIVE_PATTERN: ClassVar[str] = r\"^[A-Za-z]:\"\n    URL_PATTERN: ClassVar[str] = r\"^https?://[^\\s/@]+(/[^\\s]*)?$\"   (no user information)\n    PATH_SEPARATOR: ClassVar[str] = \"/\"\n    KNOWN_IDS: ClassVar[str] = \"known-ids\"   (the key of the validation context that lists the specification IDs that exist)\n    Static helpers, under the Internal banner. Each returns None for a refused value and raises nothing:\n    _text(value: JsonValue) -> Optional[str]                              stripped, not empty\n    _matching(value: JsonValue, pattern: str) -> Optional[str]            stripped, matches the whole pattern\n    _texts(value: JsonValue, count_min: int = 1) -> Optional[List[str]]   a list or tuple of at least count_min non-empty strings, stripped\n    _spec_ids(value: JsonValue, count_min: int = 1) -> Optional[List[str]]  as _texts, each matching SPEC_ID_PATTERN, no duplicate\n    _path(value: JsonValue) -> Optional[str]                              relative, with /, no backslash, no drive letter, no empty, . or .. segment\n    _link(value: JsonValue) -> Optional[str]                              a _path or a string matching URL_PATTERN\n    _count(value: JsonValue, count_min: int = 0) -> Optional[int]         an int of at least count_min, never a bool\n    _member(value: JsonValue, kind: Type[EnumT]) -> Optional[EnumT]       a member of the enum or its value\n    _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str]  the IDs absent from info.context[KNOWN_IDS]; an empty list when there is no context or no such key\n\nModule hscaffold.model.module.qa.enums, every class a StrEnum with @unique, sorted by name, members in this order\n  ContractName: BUG_REPORT=\"bug-report\", PERSONA=\"persona\", RELEASE_EVENT=\"release-event\", RELEASE_MANIFEST=\"release-manifest\", RELEASE_VERDICT=\"release-verdict\", SCENARIO=\"scenario\", VERDICT=\"verdict\"\n  FindingKind: BUG=\"bug\", USABILITY_ISSUE=\"usability-issue\", AMBIGUITY=\"ambiguity\", TEST_DEFECT=\"test-defect\", NOT_YET_DELIVERED=\"not-yet-delivered\"\n  Impact: LOW=\"low\", MEDIUM=\"medium\", HIGH=\"high\"\n  PersonaVerdict: USABLE=\"usable\", USABLE_WITH_WORKAROUNDS=\"usable-with-workarounds\", NOT_USABLE=\"not-usable\", NOT_APPLICABLE=\"not-applicable\"\n  ReleaseStatus: PASS=\"pass\", PASS_WITH_FINDINGS=\"pass-with-findings\", BLOCKED=\"blocked\", ABORTED=\"aborted\"\n  Severity: S1=\"S1\", S2=\"S2\", S3=\"S3\", S4=\"S4\"\n  Surface: GUI=\"gui\", API=\"api\", CLI=\"cli\"",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the persona model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/qa/persona/test_persona.py",
      "tests/model/module/qa/persona/test_enums.py",
      "tests/model/module/qa/persona/device/test_device.py"
    ],
    "brief": "Write the tests of the QA persona model, its device and its enums, before the code exists.\n\nRead: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md (E-F8-01, every field and its example), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md (UC-F8-01), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md (D21), and AGENT.md (Tests). Follow the shape of tests/model/module/spec/check/finding/test_finding.py.\n\nEach model gets one Test<Model> class with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised: field, bad value, exact exception), test_rejects_unknown_keys and test_round_trip. Add for QaPersona: a persona whose spec-refs is empty is refused and the message names spec-refs; one with no spec-refs key is refused with pydantic.ValidationError whose location is spec-refs (criterion 3 of the ticket); with the context {\"known-ids\": [\"U03\"]} a persona citing UC-A1-04 is refused and the message names UC-A1-04, and without a context it loads. test_enums.py holds one TestEnums class with the pinned values.\n\nStyle: from __future__ import annotations first, no unittest.mock, List and Dict from typing, never a union with |.\n\nInterface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {\"known-ids\": [...]}, empty without a context. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), SPEC_ID_PATTERN, NAME_PATTERN (no space), KNOWN_IDS = \"known-ids\". Shared enum: hscaffold.model.module.qa.enums.Surface (gui, api, cli).\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.persona.enums (StrEnum, @unique, sorted by name)\n  PersonaKind: DIRECT=\"direct\", INDIRECT=\"indirect\"\n  PersonaPriority: PILOT=\"pilot\", WAVE2=\"wave2\", LATER=\"later\"\n  PersonaSkill: NOVICE=\"novice\", INTERMEDIATE=\"intermediate\", EXPERT=\"expert\"\n  PersonaStatus: DRAFT=\"draft\", APPROVED=\"approved\", RETIRED=\"retired\"\n\nModule hscaffold.model.module.qa.persona.device.device: class PersonaDevice(QaModel)\n  viewport: Optional[Tuple[int, int]] = None   width and height, each an int of at least 1\n  terminal: Optional[Tuple[int, int]] = None   columns and rows, each an int of at least 1\n  At least one of the two is given.\nPackage hscaffold.model.module.qa.persona.device.exception: SEInvalidPersonaDeviceException (base), SEPersonaDeviceInvalidTerminal, SEPersonaDeviceInvalidViewport, SEPersonaDeviceNoSize (neither size given)\n\nModule hscaffold.model.module.qa.persona.persona: class QaPersona(QaModel)\n  id: str                                   SLUG_PATTERN\n  spec_name: str                            not empty\n  spec_refs: List[str]                      at least one, no duplicate, SPEC_ID_PATTERN\n  kind: PersonaKind\n  surfaces: List[Surface]                   at least one, no duplicate\n  skill: PersonaSkill\n  language: Optional[str] = None            LANGUAGE_PATTERN: ClassVar[str] = r\"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$\"\n  device: Optional[PersonaDevice] = None\n  vocabulary: List[str] = []                non-empty strings\n  never_does: List[str] = []                non-empty strings\n  habits: List[str] = []                    non-empty strings\n  priority: Optional[PersonaPriority] = None\n  status: PersonaStatus\nPackage hscaffold.model.module.qa.persona.exception: SEInvalidQaPersonaException (base), SEQaPersonaInvalidDevice, SEQaPersonaInvalidHabits, SEQaPersonaInvalidId, SEQaPersonaInvalidKind, SEQaPersonaInvalidLanguage, SEQaPersonaInvalidNeverDoes, SEQaPersonaInvalidPriority, SEQaPersonaInvalidSkill, SEQaPersonaInvalidSpecName, SEQaPersonaInvalidSpecRefs, SEQaPersonaInvalidStatus, SEQaPersonaInvalidSurfaces, SEQaPersonaInvalidVocabulary, SEQaPersonaUnknownSpecRef (an ID absent from the known IDs of the context, named in the message). SEQaPersonaInvalidDevice is for a device that is neither a mapping nor a PersonaDevice; a bad mapping raises the exception of PersonaDevice.",
    "done_when": "`uv run ruff check tests/model/module/qa/persona` and `uv run ruff format --check tests/model/module/qa/persona` pass, and `uv run pytest tests/model/module/qa/persona -n 2` fails only because hscaffold.model.module.qa.persona does not exist yet.",
    "interface": "Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {\"known-ids\": [...]}, empty without a context. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), SPEC_ID_PATTERN, NAME_PATTERN (no space), KNOWN_IDS = \"known-ids\". Shared enum: hscaffold.model.module.qa.enums.Surface (gui, api, cli).\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.persona.enums (StrEnum, @unique, sorted by name)\n  PersonaKind: DIRECT=\"direct\", INDIRECT=\"indirect\"\n  PersonaPriority: PILOT=\"pilot\", WAVE2=\"wave2\", LATER=\"later\"\n  PersonaSkill: NOVICE=\"novice\", INTERMEDIATE=\"intermediate\", EXPERT=\"expert\"\n  PersonaStatus: DRAFT=\"draft\", APPROVED=\"approved\", RETIRED=\"retired\"\n\nModule hscaffold.model.module.qa.persona.device.device: class PersonaDevice(QaModel)\n  viewport: Optional[Tuple[int, int]] = None   width and height, each an int of at least 1\n  terminal: Optional[Tuple[int, int]] = None   columns and rows, each an int of at least 1\n  At least one of the two is given.\nPackage hscaffold.model.module.qa.persona.device.exception: SEInvalidPersonaDeviceException (base), SEPersonaDeviceInvalidTerminal, SEPersonaDeviceInvalidViewport, SEPersonaDeviceNoSize (neither size given)\n\nModule hscaffold.model.module.qa.persona.persona: class QaPersona(QaModel)\n  id: str                                   SLUG_PATTERN\n  spec_name: str                            not empty\n  spec_refs: List[str]                      at least one, no duplicate, SPEC_ID_PATTERN\n  kind: PersonaKind\n  surfaces: List[Surface]                   at least one, no duplicate\n  skill: PersonaSkill\n  language: Optional[str] = None            LANGUAGE_PATTERN: ClassVar[str] = r\"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$\"\n  device: Optional[PersonaDevice] = None\n  vocabulary: List[str] = []                non-empty strings\n  never_does: List[str] = []                non-empty strings\n  habits: List[str] = []                    non-empty strings\n  priority: Optional[PersonaPriority] = None\n  status: PersonaStatus\nPackage hscaffold.model.module.qa.persona.exception: SEInvalidQaPersonaException (base), SEQaPersonaInvalidDevice, SEQaPersonaInvalidHabits, SEQaPersonaInvalidId, SEQaPersonaInvalidKind, SEQaPersonaInvalidLanguage, SEQaPersonaInvalidNeverDoes, SEQaPersonaInvalidPriority, SEQaPersonaInvalidSkill, SEQaPersonaInvalidSpecName, SEQaPersonaInvalidSpecRefs, SEQaPersonaInvalidStatus, SEQaPersonaInvalidSurfaces, SEQaPersonaInvalidVocabulary, SEQaPersonaUnknownSpecRef (an ID absent from the known IDs of the context, named in the message). SEQaPersonaInvalidDevice is for a device that is neither a mapping nor a PersonaDevice; a bad mapping raises the exception of PersonaDevice.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the scenario model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/qa/scenario/test_scenario.py",
      "tests/model/module/qa/scenario/test_citation.py",
      "tests/model/module/qa/scenario/test_enums.py",
      "tests/model/module/qa/scenario/ambiguity/test_ambiguity.py"
    ],
    "brief": "Write the tests of the scenario model, its ambiguity and its enums, before the code exists.\n\nRead: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md (E-F8-02, every field and its example), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md (UC-F8-02), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md (D21), and AGENT.md (Tests). Follow the shape of tests/model/module/spec/check/finding/test_finding.py.\n\nEach model gets one Test<Model> class with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised: field, bad value, exact exception), test_rejects_unknown_keys and test_round_trip. test_scenario.py (TestQaScenario) also checks that an accepted scenario without a script is refused, that a clock without an offset is refused, that a clock given as an aware datetime (what YAML gives) loads, and that release 1.4 given as a float is refused. test_citation.py (TestScenarioCitation) holds criterion 4 of the ticket: a then line with no citation is refused, a line whose citation is not at its end is refused, a line may cite several IDs separated by commas, a final full stop after the citation is accepted, a judge oracle is refused for every kind but ux and accepted for ux, and with the context {\"known-ids\": [...]} an ID of spec-refs or of a then citation absent from the list is refused and named. test_enums.py holds one TestEnums class with the pinned values.\n\nStyle: from __future__ import annotations first, no unittest.mock, List and Dict from typing, never a union with |.\n\nInterface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {\"known-ids\": [...]}, empty without a context. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), SPEC_ID_PATTERN, NAME_PATTERN (no space), KNOWN_IDS = \"known-ids\". Shared enums of hscaffold.model.module.qa.enums: Severity (S1 to S4), Surface (gui, api, cli).\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.scenario.enums (StrEnum, @unique, sorted by name)\n  ScenarioKind: RULE=\"rule\", JOURNEY=\"journey\", UX=\"ux\", UPGRADE=\"upgrade\"\n  ScenarioOracle: EXACT=\"exact\", INVARIANT=\"invariant\", STATE=\"state\", PERMISSION=\"permission\", DOCUMENT=\"document\", JUDGE=\"judge\"\n  ScenarioStatus: DRAFT=\"draft\", CANDIDATE=\"candidate\", ACCEPTED=\"accepted\", RETIRED=\"retired\"\n\nModule hscaffold.model.module.qa.scenario.ambiguity.ambiguity: class ScenarioAmbiguity(QaModel)\n  question: str; spec_refs: List[str] (at least one); options: List[str] (at least one)\nPackage hscaffold.model.module.qa.scenario.ambiguity.exception: SEInvalidScenarioAmbiguityException (base), SEScenarioAmbiguityInvalidOptions, SEScenarioAmbiguityInvalidQuestion, SEScenarioAmbiguityInvalidSpecRefs\n\nModule hscaffold.model.module.qa.scenario.scenario: class QaScenario(QaModel)\n  CITATION_PATTERN: ClassVar[str] = r\"\\(([^()]+)\\)\\.?$\"   the IDs in the brackets are separated by commas, each matching SPEC_ID_PATTERN\n  id: str (NAME_PATTERN); title: str; kind: ScenarioKind; persona: str (SLUG_PATTERN); release: str (NAME_PATTERN)\n  spec_refs: List[str] (at least one); rule_refs: List[str] (at least one); fixtures: List[str] (at least one)\n  clock: Optional[datetime] = None   an ISO string or a datetime, always with an offset\n  surface: Surface; given: List[str] (at least one); when: List[str] (at least one); then: List[str] (at least one, each ending with its citation)\n  oracle: ScenarioOracle; severity_if_failed: Severity; ambiguity: Optional[ScenarioAmbiguity] = None\n  script: Optional[str] = None (relative path with /); status: ScenarioStatus\nPackage hscaffold.model.module.qa.scenario.exception: SEInvalidQaScenarioException (base), SEQaScenarioInvalidAmbiguity (neither a mapping nor a ScenarioAmbiguity), SEQaScenarioInvalidClock, SEQaScenarioInvalidFixtures, SEQaScenarioInvalidGiven, SEQaScenarioInvalidId, SEQaScenarioInvalidKind, SEQaScenarioInvalidOracle, SEQaScenarioInvalidPersona, SEQaScenarioInvalidRelease, SEQaScenarioInvalidRuleRefs, SEQaScenarioInvalidScript, SEQaScenarioInvalidSeverityIfFailed, SEQaScenarioInvalidSpecRefs, SEQaScenarioInvalidStatus, SEQaScenarioInvalidSurface, SEQaScenarioInvalidThen (no list, empty, or a line that is no text), SEQaScenarioInvalidTitle, SEQaScenarioInvalidWhen, SEQaScenarioJudgeOutsideUx (judge with a kind other than ux), SEQaScenarioNoCitation (a then line that does not end with a citation), SEQaScenarioNoScript (accepted without a script), SEQaScenarioUnknownSpecRef (an ID of spec-refs or of a then citation absent from the known IDs of the context, named in the message)",
    "done_when": "`uv run ruff check tests/model/module/qa/scenario` and `uv run ruff format --check tests/model/module/qa/scenario` pass, and `uv run pytest tests/model/module/qa/scenario -n 2` fails only because hscaffold.model.module.qa.scenario does not exist yet.",
    "interface": "Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {\"known-ids\": [...]}, empty without a context. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), SPEC_ID_PATTERN, NAME_PATTERN (no space), KNOWN_IDS = \"known-ids\". Shared enums of hscaffold.model.module.qa.enums: Severity (S1 to S4), Surface (gui, api, cli).\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.scenario.enums (StrEnum, @unique, sorted by name)\n  ScenarioKind: RULE=\"rule\", JOURNEY=\"journey\", UX=\"ux\", UPGRADE=\"upgrade\"\n  ScenarioOracle: EXACT=\"exact\", INVARIANT=\"invariant\", STATE=\"state\", PERMISSION=\"permission\", DOCUMENT=\"document\", JUDGE=\"judge\"\n  ScenarioStatus: DRAFT=\"draft\", CANDIDATE=\"candidate\", ACCEPTED=\"accepted\", RETIRED=\"retired\"\n\nModule hscaffold.model.module.qa.scenario.ambiguity.ambiguity: class ScenarioAmbiguity(QaModel)\n  question: str; spec_refs: List[str] (at least one); options: List[str] (at least one)\nPackage hscaffold.model.module.qa.scenario.ambiguity.exception: SEInvalidScenarioAmbiguityException (base), SEScenarioAmbiguityInvalidOptions, SEScenarioAmbiguityInvalidQuestion, SEScenarioAmbiguityInvalidSpecRefs\n\nModule hscaffold.model.module.qa.scenario.scenario: class QaScenario(QaModel)\n  CITATION_PATTERN: ClassVar[str] = r\"\\(([^()]+)\\)\\.?$\"   the IDs in the brackets are separated by commas, each matching SPEC_ID_PATTERN\n  id: str (NAME_PATTERN); title: str; kind: ScenarioKind; persona: str (SLUG_PATTERN); release: str (NAME_PATTERN)\n  spec_refs: List[str] (at least one); rule_refs: List[str] (at least one); fixtures: List[str] (at least one)\n  clock: Optional[datetime] = None   an ISO string or a datetime, always with an offset\n  surface: Surface; given: List[str] (at least one); when: List[str] (at least one); then: List[str] (at least one, each ending with its citation)\n  oracle: ScenarioOracle; severity_if_failed: Severity; ambiguity: Optional[ScenarioAmbiguity] = None\n  script: Optional[str] = None (relative path with /); status: ScenarioStatus\nPackage hscaffold.model.module.qa.scenario.exception: SEInvalidQaScenarioException (base), SEQaScenarioInvalidAmbiguity (neither a mapping nor a ScenarioAmbiguity), SEQaScenarioInvalidClock, SEQaScenarioInvalidFixtures, SEQaScenarioInvalidGiven, SEQaScenarioInvalidId, SEQaScenarioInvalidKind, SEQaScenarioInvalidOracle, SEQaScenarioInvalidPersona, SEQaScenarioInvalidRelease, SEQaScenarioInvalidRuleRefs, SEQaScenarioInvalidScript, SEQaScenarioInvalidSeverityIfFailed, SEQaScenarioInvalidSpecRefs, SEQaScenarioInvalidStatus, SEQaScenarioInvalidSurface, SEQaScenarioInvalidThen (no list, empty, or a line that is no text), SEQaScenarioInvalidTitle, SEQaScenarioInvalidWhen, SEQaScenarioJudgeOutsideUx (judge with a kind other than ux), SEQaScenarioNoCitation (a then line that does not end with a citation), SEQaScenarioNoScript (accepted without a script), SEQaScenarioUnknownSpecRef (an ID of spec-refs or of a then citation absent from the known IDs of the context, named in the message)",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the run verdict models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/qa/verdict/test_model.py",
      "tests/model/module/qa/verdict/test_verdict.py",
      "tests/model/module/qa/verdict/test_enums.py",
      "tests/model/module/qa/verdict/result/test_result.py",
      "tests/model/module/qa/verdict/coverage/test_coverage.py"
    ],
    "brief": "Write the tests of the verdict of a run, its base, its script results, its coverage and its enum, before the code exists.\n\nRead: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03, every field and the table of rules), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md (UC-F8-04), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md (D21), and AGENT.md (Tests). Follow the shape of tests/model/module/spec/check/finding/test_finding.py.\n\nScriptResult, VerdictCoverage, VerdictModel and RunVerdict each get one Test<Model> class with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised: field, bad value, exact exception), test_rejects_unknown_keys and test_round_trip. test_model.py (TestVerdictModel) also covers the agreement of the status with the findings, parametrised over the table of E-F8-03. test_verdict.py (TestRunVerdict) holds criterion 5 of the ticket: degraded true with pass is refused, a missing run-key is refused with pydantic.ValidationError located at run-key, a run-key that is not the one of run-id is refused, and a degraded run whose personas are all usable loads with pass-with-findings. test_enums.py holds one TestEnums class with the pinned values.\n\nStyle: from __future__ import annotations first, no unittest.mock, List and Dict from typing, never a union with |.\n\nInterface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), NAME_PATTERN (no space). Shared enums of hscaffold.model.module.qa.enums: FindingKind (bug, usability-issue, ambiguity, test-defect, not-yet-delivered), Impact (low, medium, high), PersonaVerdict (usable, usable-with-workarounds, not-usable, not-applicable), ReleaseStatus (pass, pass-with-findings, blocked, aborted), Severity (S1 to S4).\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.verdict.enums: ScriptStatus (StrEnum, @unique): PASS=\"pass\", FAIL=\"fail\", FLAKY=\"flaky\"\n\nModule hscaffold.model.module.qa.verdict.result.result: class ScriptResult(QaModel)\n  id: str (the scenario, NAME_PATTERN); status: ScriptStatus; attempts: int (at least 1)\n  failed_then: Optional[int] = None   index from 0 of the then line that failed; required when status is fail, refused when it is pass\n  evidence: List[str] = []            relative paths with /\nPackage hscaffold.model.module.qa.verdict.result.exception: SEInvalidScriptResultException (base), SEScriptResultFailedThenMismatch, SEScriptResultInvalidAttempts, SEScriptResultInvalidEvidence, SEScriptResultInvalidFailedThen, SEScriptResultInvalidId, SEScriptResultInvalidStatus\n\nModule hscaffold.model.module.qa.verdict.coverage.coverage: class VerdictCoverage(QaModel)\n  covered: int (at least 0, at most delivered); delivered: int (at least 0)\n  property ratio -> float   covered over delivered, 0.0 when nothing is delivered; 22 over 25 gives 0.88\nPackage hscaffold.model.module.qa.verdict.coverage.exception: SEInvalidVerdictCoverageException (base), SEVerdictCoverageExceeded (covered above delivered), SEVerdictCoverageInvalidCovered, SEVerdictCoverageInvalidDelivered\n\nModule hscaffold.model.module.qa.verdict.model: class VerdictModel(QaModel), the base of the verdict of a run and of the one sent to the release pipeline\n  RUN_ID_PATTERN: ClassVar[str] = r\"^(?P<release>\\S+)-(?P<key>[0-9a-f]{12})-a(?P<attempt>[1-9][0-9]*)$\"\n  UNRATED: ClassVar[str] = \"unrated\"\n  run_id: str\n  persona_verdicts: Dict[str, PersonaVerdict]        keys match SLUG_PATTERN, may be empty\n  release_status: ReleaseStatus\n  counts: Dict[FindingKind, Dict[str, int]]          may be empty; the inner keys are S1 to S4 for bug, low, medium, high for usability-issue and unrated for the other kinds; values of at least 0\n  After the fields, a mismatch raises SEVerdictStatusMismatch: with an S1 bug counted or a not-usable persona, the status is blocked or aborted; blocked needs one of those two; pass allows no usable-with-workarounds persona. aborted is accepted with any findings.\nPackage hscaffold.model.module.qa.verdict.exception\n  verdict_exceptions.py: SEInvalidVerdictException (base), SEVerdictInvalidCounts, SEVerdictInvalidPersonaVerdicts, SEVerdictInvalidReleaseStatus, SEVerdictInvalidRunId, SEVerdictStatusMismatch\n  run_verdict_exceptions.py: SEInvalidRunVerdictException (base), SERunVerdictDegradedPass, SERunVerdictInvalidCost, SERunVerdictInvalidCoverage, SERunVerdictInvalidDegraded, SERunVerdictInvalidProvisional, SERunVerdictInvalidRunKey, SERunVerdictInvalidScriptResults, SERunVerdictNoFinding, SERunVerdictRunKeyMismatch\n\nModule hscaffold.model.module.qa.verdict.verdict: class RunVerdict(VerdictModel)\n  RUN_KEY_PATTERN: ClassVar[str] = r\"^[0-9a-f]{12}$\"\n  run_key: str                                   equal to the key of run_id, else SERunVerdictRunKeyMismatch\n  script_results: List[ScriptResult]             may be empty\n  provisional: List[str] = []                    each a key of persona_verdicts, else SERunVerdictInvalidProvisional\n  degraded: bool                                 a bool only; true with pass raises SERunVerdictDegradedPass\n  coverage: VerdictCoverage\n  cost: Optional[Dict[str, Dict[str, int]]] = None   tokens by stage, then by model, each at least 0\n  Not degraded, pass-with-findings with no usable-with-workarounds persona raises SERunVerdictNoFinding.",
    "done_when": "`uv run ruff check tests/model/module/qa/verdict` and `uv run ruff format --check tests/model/module/qa/verdict` pass, and `uv run pytest tests/model/module/qa/verdict -n 2` fails only because hscaffold.model.module.qa.verdict does not exist yet.",
    "interface": "Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), NAME_PATTERN (no space). Shared enums of hscaffold.model.module.qa.enums: FindingKind (bug, usability-issue, ambiguity, test-defect, not-yet-delivered), Impact (low, medium, high), PersonaVerdict (usable, usable-with-workarounds, not-usable, not-applicable), ReleaseStatus (pass, pass-with-findings, blocked, aborted), Severity (S1 to S4).\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.verdict.enums: ScriptStatus (StrEnum, @unique): PASS=\"pass\", FAIL=\"fail\", FLAKY=\"flaky\"\n\nModule hscaffold.model.module.qa.verdict.result.result: class ScriptResult(QaModel)\n  id: str (the scenario, NAME_PATTERN); status: ScriptStatus; attempts: int (at least 1)\n  failed_then: Optional[int] = None   index from 0 of the then line that failed; required when status is fail, refused when it is pass\n  evidence: List[str] = []            relative paths with /\nPackage hscaffold.model.module.qa.verdict.result.exception: SEInvalidScriptResultException (base), SEScriptResultFailedThenMismatch, SEScriptResultInvalidAttempts, SEScriptResultInvalidEvidence, SEScriptResultInvalidFailedThen, SEScriptResultInvalidId, SEScriptResultInvalidStatus\n\nModule hscaffold.model.module.qa.verdict.coverage.coverage: class VerdictCoverage(QaModel)\n  covered: int (at least 0, at most delivered); delivered: int (at least 0)\n  property ratio -> float   covered over delivered, 0.0 when nothing is delivered; 22 over 25 gives 0.88\nPackage hscaffold.model.module.qa.verdict.coverage.exception: SEInvalidVerdictCoverageException (base), SEVerdictCoverageExceeded (covered above delivered), SEVerdictCoverageInvalidCovered, SEVerdictCoverageInvalidDelivered\n\nModule hscaffold.model.module.qa.verdict.model: class VerdictModel(QaModel), the base of the verdict of a run and of the one sent to the release pipeline\n  RUN_ID_PATTERN: ClassVar[str] = r\"^(?P<release>\\S+)-(?P<key>[0-9a-f]{12})-a(?P<attempt>[1-9][0-9]*)$\"\n  UNRATED: ClassVar[str] = \"unrated\"\n  run_id: str\n  persona_verdicts: Dict[str, PersonaVerdict]        keys match SLUG_PATTERN, may be empty\n  release_status: ReleaseStatus\n  counts: Dict[FindingKind, Dict[str, int]]          may be empty; the inner keys are S1 to S4 for bug, low, medium, high for usability-issue and unrated for the other kinds; values of at least 0\n  After the fields, a mismatch raises SEVerdictStatusMismatch: with an S1 bug counted or a not-usable persona, the status is blocked or aborted; blocked needs one of those two; pass allows no usable-with-workarounds persona. aborted is accepted with any findings.\nPackage hscaffold.model.module.qa.verdict.exception\n  verdict_exceptions.py: SEInvalidVerdictException (base), SEVerdictInvalidCounts, SEVerdictInvalidPersonaVerdicts, SEVerdictInvalidReleaseStatus, SEVerdictInvalidRunId, SEVerdictStatusMismatch\n  run_verdict_exceptions.py: SEInvalidRunVerdictException (base), SERunVerdictDegradedPass, SERunVerdictInvalidCost, SERunVerdictInvalidCoverage, SERunVerdictInvalidDegraded, SERunVerdictInvalidProvisional, SERunVerdictInvalidRunKey, SERunVerdictInvalidScriptResults, SERunVerdictNoFinding, SERunVerdictRunKeyMismatch\n\nModule hscaffold.model.module.qa.verdict.verdict: class RunVerdict(VerdictModel)\n  RUN_KEY_PATTERN: ClassVar[str] = r\"^[0-9a-f]{12}$\"\n  run_key: str                                   equal to the key of run_id, else SERunVerdictRunKeyMismatch\n  script_results: List[ScriptResult]             may be empty\n  provisional: List[str] = []                    each a key of persona_verdicts, else SERunVerdictInvalidProvisional\n  degraded: bool                                 a bool only; true with pass raises SERunVerdictDegradedPass\n  coverage: VerdictCoverage\n  cost: Optional[Dict[str, Dict[str, int]]] = None   tokens by stage, then by model, each at least 0\n  Not degraded, pass-with-findings with no usable-with-workarounds persona raises SERunVerdictNoFinding.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the bug report model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/qa/bug/test_bug.py",
      "tests/model/module/qa/bug/test_rule.py",
      "tests/model/module/qa/bug/test_credential.py",
      "tests/model/module/qa/bug/test_enums.py",
      "tests/model/module/qa/bug/occurrence/test_occurrence.py"
    ],
    "brief": "Write the tests of the bug report model, its occurrences and its enum, before the code exists.\n\nRead: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md (E-F8-04, every field and the lifecycle), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md (UC-F8-04), docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md (D21), and AGENT.md (Tests). Follow the shape of tests/model/module/spec/check/finding/test_finding.py.\n\nBugReport and BugOccurrence each get one Test<Model> class with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised: field, bad value, exact exception), test_rejects_unknown_keys and test_round_trip. test_rule.py (TestBugRule) holds criterion 6 of the ticket: a bug without severity, spec-refs, quote or script is refused, each with its own exception, while an ambiguity without them loads; a usability issue without impact is refused; a quote of 25 words loads and one of 26 is refused; a fingerprint whose prefix is not the one of the kind is refused; a replay command that does not name the fingerprint is refused; with the context {\"known-ids\": [...]} a bug citing an absent ID is refused and named, and a not-yet-delivered finding citing it loads.\ntest_credential.py (TestBugCredential): a token, a cookie header, an Authorization header, a bearer value and a JSON web token, each planted in actual, in a step and in an evidence link, are refused with SEBugReportCredential; the message names the key and never holds the planted value; ordinary sentences with the words token, cookie, basic and authorisation load. Build every planted value by joining parts in the test, so that no secret scanner flags the file. test_enums.py holds one TestEnums class.\n\nStyle: from __future__ import annotations first, no unittest.mock, List and Dict from typing, never a union with |.\n\nInterface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str] (a relative path with / or an http(s) address); _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {\"known-ids\": [...]}, empty without a context. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), SPEC_ID_PATTERN, NAME_PATTERN (no space), KNOWN_IDS = \"known-ids\". Shared enums of hscaffold.model.module.qa.enums: FindingKind (bug, usability-issue, ambiguity, test-defect, not-yet-delivered), Impact (low, medium, high), Severity (S1 to S4).\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.bug.enums: BugState (StrEnum, @unique): NEW=\"new\", REPORTED=\"reported\", PASSING_ONCE=\"passing-once\", CLOSE_PROPOSED=\"close-proposed\", CLOSED=\"closed\", REOPENED=\"reopened\", WONT_FIX=\"wont-fix\", DUPLICATE=\"duplicate\"\n\nModule hscaffold.model.module.qa.bug.occurrence.occurrence: class BugOccurrence(QaModel)\n  run: str (NAME_PATTERN); build: str (NAME_PATTERN); date: datetime.date (an ISO YYYY-MM-DD string or a date, never a datetime)\nPackage hscaffold.model.module.qa.bug.occurrence.exception: SEInvalidBugOccurrenceException (base), SEBugOccurrenceInvalidBuild, SEBugOccurrenceInvalidDate, SEBugOccurrenceInvalidRun\n\nModule hscaffold.model.module.qa.bug.bug: class BugReport(QaModel)\n  FINGERPRINT_PATTERN: ClassVar[str] = r\"^(bug|ux|amb|td)-[0-9a-f]{16}$\"\n  QUOTE_WORDS_MAX: ClassVar[int] = 25\n  EVERY_PERSONA: ClassVar[str] = \"*\"\n  CREDENTIAL_PATTERNS: ClassVar[Tuple[str, ...]]   what a token, a cookie or an authorisation header looks like\n  fingerprint: str; kind: FindingKind; severity: Optional[Severity] = None; impact: Optional[Impact] = None\n  persona: str (SLUG_PATTERN or *); spec_refs: List[str] = []; quote: Optional[str] = None (at most 25 words)\n  expected: str; actual: str; steps: List[str] (at least one); script: Optional[str] = None (relative path with /)\n  scenario: str (NAME_PATTERN); rule_refs: List[str] (at least one); evidence: List[str] (links, may be empty)\n  intermittent: bool = False (a bool only); occurrences: List[BugOccurrence] (at least one)\n  remote: Optional[str] = None; replay: str; state: BugState\n  Before the fields, every string of the raw data, nested ones included, is searched for CREDENTIAL_PATTERNS: SEBugReportCredential names the top-level key and never the value.\n  After the fields: a bug has severity, spec-refs, quote and script; a usability issue has impact; the prefix of the fingerprint is bug for bug, ux for usability-issue, amb for ambiguity, td for test-defect and any of the four for not-yet-delivered; replay contains the fingerprint; for a bug only, every spec-refs ID is among the known IDs of the context.\nPackage hscaffold.model.module.qa.bug.exception: SEInvalidBugReportException (base), SEBugReportCredential, SEBugReportFingerprintMismatch, SEBugReportInvalidActual, SEBugReportInvalidEvidence, SEBugReportInvalidExpected, SEBugReportInvalidFingerprint, SEBugReportInvalidImpact, SEBugReportInvalidIntermittent, SEBugReportInvalidKind, SEBugReportInvalidOccurrences, SEBugReportInvalidPersona, SEBugReportInvalidQuote (empty or too long), SEBugReportInvalidRemote, SEBugReportInvalidReplay, SEBugReportInvalidRuleRefs, SEBugReportInvalidScenario, SEBugReportInvalidScript, SEBugReportInvalidSeverity, SEBugReportInvalidSpecRefs, SEBugReportInvalidState, SEBugReportInvalidSteps, SEBugReportNoImpact, SEBugReportNoQuote, SEBugReportNoScript, SEBugReportNoSeverity, SEBugReportNoSpecRefs, SEBugReportReplayMismatch, SEBugReportUnknownSpecRef",
    "done_when": "`uv run ruff check tests/model/module/qa/bug` and `uv run ruff format --check tests/model/module/qa/bug` pass, and `uv run pytest tests/model/module/qa/bug -n 2` fails only because hscaffold.model.module.qa.bug does not exist yet.",
    "interface": "Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str] (a relative path with / or an http(s) address); _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {\"known-ids\": [...]}, empty without a context. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), SPEC_ID_PATTERN, NAME_PATTERN (no space), KNOWN_IDS = \"known-ids\". Shared enums of hscaffold.model.module.qa.enums: FindingKind (bug, usability-issue, ambiguity, test-defect, not-yet-delivered), Impact (low, medium, high), Severity (S1 to S4).\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.bug.enums: BugState (StrEnum, @unique): NEW=\"new\", REPORTED=\"reported\", PASSING_ONCE=\"passing-once\", CLOSE_PROPOSED=\"close-proposed\", CLOSED=\"closed\", REOPENED=\"reopened\", WONT_FIX=\"wont-fix\", DUPLICATE=\"duplicate\"\n\nModule hscaffold.model.module.qa.bug.occurrence.occurrence: class BugOccurrence(QaModel)\n  run: str (NAME_PATTERN); build: str (NAME_PATTERN); date: datetime.date (an ISO YYYY-MM-DD string or a date, never a datetime)\nPackage hscaffold.model.module.qa.bug.occurrence.exception: SEInvalidBugOccurrenceException (base), SEBugOccurrenceInvalidBuild, SEBugOccurrenceInvalidDate, SEBugOccurrenceInvalidRun\n\nModule hscaffold.model.module.qa.bug.bug: class BugReport(QaModel)\n  FINGERPRINT_PATTERN: ClassVar[str] = r\"^(bug|ux|amb|td)-[0-9a-f]{16}$\"\n  QUOTE_WORDS_MAX: ClassVar[int] = 25\n  EVERY_PERSONA: ClassVar[str] = \"*\"\n  CREDENTIAL_PATTERNS: ClassVar[Tuple[str, ...]]   what a token, a cookie or an authorisation header looks like\n  fingerprint: str; kind: FindingKind; severity: Optional[Severity] = None; impact: Optional[Impact] = None\n  persona: str (SLUG_PATTERN or *); spec_refs: List[str] = []; quote: Optional[str] = None (at most 25 words)\n  expected: str; actual: str; steps: List[str] (at least one); script: Optional[str] = None (relative path with /)\n  scenario: str (NAME_PATTERN); rule_refs: List[str] (at least one); evidence: List[str] (links, may be empty)\n  intermittent: bool = False (a bool only); occurrences: List[BugOccurrence] (at least one)\n  remote: Optional[str] = None; replay: str; state: BugState\n  Before the fields, every string of the raw data, nested ones included, is searched for CREDENTIAL_PATTERNS: SEBugReportCredential names the top-level key and never the value.\n  After the fields: a bug has severity, spec-refs, quote and script; a usability issue has impact; the prefix of the fingerprint is bug for bug, ux for usability-issue, amb for ambiguity, td for test-defect and any of the four for not-yet-delivered; replay contains the fingerprint; for a bug only, every spec-refs ID is among the known IDs of the context.\nPackage hscaffold.model.module.qa.bug.exception: SEInvalidBugReportException (base), SEBugReportCredential, SEBugReportFingerprintMismatch, SEBugReportInvalidActual, SEBugReportInvalidEvidence, SEBugReportInvalidExpected, SEBugReportInvalidFingerprint, SEBugReportInvalidImpact, SEBugReportInvalidIntermittent, SEBugReportInvalidKind, SEBugReportInvalidOccurrences, SEBugReportInvalidPersona, SEBugReportInvalidQuote (empty or too long), SEBugReportInvalidRemote, SEBugReportInvalidReplay, SEBugReportInvalidRuleRefs, SEBugReportInvalidScenario, SEBugReportInvalidScript, SEBugReportInvalidSeverity, SEBugReportInvalidSpecRefs, SEBugReportInvalidState, SEBugReportInvalidSteps, SEBugReportNoImpact, SEBugReportNoQuote, SEBugReportNoScript, SEBugReportNoSeverity, SEBugReportNoSpecRefs, SEBugReportReplayMismatch, SEBugReportUnknownSpecRef",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the release manifest and the release event",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/qa/release/manifest/test_manifest.py",
      "tests/model/module/qa/release/event/test_event.py"
    ],
    "brief": "Write the tests of the release manifest and of the release event, before the code exists.\n\nRead: docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md (row T8.01), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md (UC-F8-02: the manifest lists the specification IDs a build delivers, may list a later release for an item, and one that cites a missing ID is refused with the ID named), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md (UC-F8-03: the release event and the run key), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md (D21), and AGENT.md (Tests). Follow the shape of tests/model/module/spec/check/finding/test_finding.py.\n\nReleaseManifest and ReleaseEvent each get one Test<Model> class with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised: field, bad value, exact exception), test_rejects_unknown_keys and test_round_trip. Add for the manifest, criterion 7 of the ticket: a loaded manifest lists the specification IDs the build delivers, in the order of the file; an ID both delivered and listed for a later release is refused; with the context {\"known-ids\": [...]} an absent ID, delivered or later, is refused and named. Add for the event: the address may be left out, and an address with a user name and a password is refused without being quoted in the message.\n\nStyle: from __future__ import annotations first, no unittest.mock, List and Dict from typing, never a union with |.\n\nInterface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {\"known-ids\": [...]}, empty without a context. Its ClassVars: SPEC_ID_PATTERN, NAME_PATTERN (no space), URL_PATTERN (an http or https address without user information), KNOWN_IDS = \"known-ids\".\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.release.manifest.manifest: class ReleaseManifest(QaModel)\n  CHECKSUM_PATTERN: ClassVar[str] = r\"^[0-9a-f]{64}$\"\n  release: str (NAME_PATTERN); build: str (an image digest or another build identifier, NAME_PATTERN)\n  spec_checksum: str (the SHA-256 of the specification export, CHECKSUM_PATTERN)\n  delivers: List[str]             the specification IDs the build delivers, at least one, no duplicate, in the order of the file\n  later: Dict[str, str] = {}      a specification ID to the later release that delivers it\nPackage hscaffold.model.module.qa.release.manifest.exception: SEInvalidReleaseManifestException (base), SEReleaseManifestInvalidBuild, SEReleaseManifestInvalidDelivers, SEReleaseManifestInvalidLater, SEReleaseManifestInvalidRelease, SEReleaseManifestInvalidSpecChecksum, SEReleaseManifestOverlap (an ID both in delivers and in later), SEReleaseManifestUnknownSpecId (an ID of delivers or later absent from the known IDs of the context, named in the message)\n\nModule hscaffold.model.module.qa.release.event.event: class ReleaseEvent(QaModel)\n  release: str (NAME_PATTERN); build: str (NAME_PATTERN); manifest: str (the relative path, with /, of the release manifest)\n  target: Optional[str] = None    the public address of the test environment, URL_PATTERN\nPackage hscaffold.model.module.qa.release.event.exception: SEInvalidReleaseEventException (base), SEReleaseEventInvalidBuild, SEReleaseEventInvalidManifest, SEReleaseEventInvalidRelease, SEReleaseEventInvalidTarget (its message never quotes the value, which may hold a password)",
    "done_when": "`uv run ruff check tests/model/module/qa/release/manifest tests/model/module/qa/release/event` passes, and `uv run pytest tests/model/module/qa/release/manifest tests/model/module/qa/release/event -n 2` fails only because hscaffold.model.module.qa.release does not exist yet.",
    "interface": "Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {\"known-ids\": [...]}, empty without a context. Its ClassVars: SPEC_ID_PATTERN, NAME_PATTERN (no space), URL_PATTERN (an http or https address without user information), KNOWN_IDS = \"known-ids\".\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.release.manifest.manifest: class ReleaseManifest(QaModel)\n  CHECKSUM_PATTERN: ClassVar[str] = r\"^[0-9a-f]{64}$\"\n  release: str (NAME_PATTERN); build: str (an image digest or another build identifier, NAME_PATTERN)\n  spec_checksum: str (the SHA-256 of the specification export, CHECKSUM_PATTERN)\n  delivers: List[str]             the specification IDs the build delivers, at least one, no duplicate, in the order of the file\n  later: Dict[str, str] = {}      a specification ID to the later release that delivers it\nPackage hscaffold.model.module.qa.release.manifest.exception: SEInvalidReleaseManifestException (base), SEReleaseManifestInvalidBuild, SEReleaseManifestInvalidDelivers, SEReleaseManifestInvalidLater, SEReleaseManifestInvalidRelease, SEReleaseManifestInvalidSpecChecksum, SEReleaseManifestOverlap (an ID both in delivers and in later), SEReleaseManifestUnknownSpecId (an ID of delivers or later absent from the known IDs of the context, named in the message)\n\nModule hscaffold.model.module.qa.release.event.event: class ReleaseEvent(QaModel)\n  release: str (NAME_PATTERN); build: str (NAME_PATTERN); manifest: str (the relative path, with /, of the release manifest)\n  target: Optional[str] = None    the public address of the test environment, URL_PATTERN\nPackage hscaffold.model.module.qa.release.event.exception: SEInvalidReleaseEventException (base), SEReleaseEventInvalidBuild, SEReleaseEventInvalidManifest, SEReleaseEventInvalidRelease, SEReleaseEventInvalidTarget (its message never quotes the value, which may hold a password)",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the release verdict",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/qa/release/verdict/test_verdict.py"
    ],
    "brief": "Write the tests of the release verdict, the small event the fleet sends to the release pipeline, before the code exists.\n\nRead: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03, Relations: the status, the persona verdicts, the counts and a link to the report; and the table of rules), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md (UC-F8-04), docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md (D21), and AGENT.md (Tests). Follow the shape of tests/model/module/spec/check/finding/test_finding.py.\n\nOne class TestReleaseVerdict with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised: field, bad value, exact exception), test_rejects_unknown_keys and test_round_trip. Add: the report is accepted as a relative path and as an https address, and refused as an absolute path or with a backslash; a pass with an S1 bug counted is refused; a blocked release with a not-usable persona loads; the event is a VerdictModel.\n\nStyle: from __future__ import annotations first, no unittest.mock, List and Dict from typing, never a union with |.\n\nInterface (the tests and the code meet on it): Base: hscaffold.model.module.qa.verdict.model.VerdictModel(QaModel), with the fields run_id: str (<release>-<12 hex characters>-a<attempt>), persona_verdicts: Dict[str, PersonaVerdict], release_status: ReleaseStatus, counts: Dict[FindingKind, Dict[str, int]] (inner keys S1 to S4 for bug, low, medium, high for usability-issue, unrated for the others), and the exceptions of hscaffold.model.module.qa.verdict.exception: SEInvalidVerdictException, SEVerdictInvalidCounts, SEVerdictInvalidPersonaVerdicts, SEVerdictInvalidReleaseStatus, SEVerdictInvalidRunId, SEVerdictStatusMismatch (an S1 bug or a not-usable persona without blocked or aborted, blocked without either, pass with a usable-with-workarounds persona). QaModel, its base, forbids extra keys, is frozen, reads and writes kebab-case keys, and offers the static helper _link(value) -> Optional[str] (a relative path with / or an http(s) address, None for a refused value).\nRule: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.release.verdict.verdict: class ReleaseVerdict(VerdictModel)\n  report: str    the link to the report\nPackage hscaffold.model.module.qa.release.verdict.exception: SEInvalidReleaseVerdictException (base), SEReleaseVerdictInvalidReport",
    "done_when": "`uv run ruff check tests/model/module/qa/release/verdict` passes, and `uv run pytest tests/model/module/qa/release/verdict -n 2` fails only because hscaffold.model.module.qa.release.verdict does not exist yet.",
    "interface": "Base: hscaffold.model.module.qa.verdict.model.VerdictModel(QaModel), with the fields run_id: str (<release>-<12 hex characters>-a<attempt>), persona_verdicts: Dict[str, PersonaVerdict], release_status: ReleaseStatus, counts: Dict[FindingKind, Dict[str, int]] (inner keys S1 to S4 for bug, low, medium, high for usability-issue, unrated for the others), and the exceptions of hscaffold.model.module.qa.verdict.exception: SEInvalidVerdictException, SEVerdictInvalidCounts, SEVerdictInvalidPersonaVerdicts, SEVerdictInvalidReleaseStatus, SEVerdictInvalidRunId, SEVerdictStatusMismatch (an S1 bug or a not-usable persona without blocked or aborted, blocked without either, pass with a usable-with-workarounds persona). QaModel, its base, forbids extra keys, is frozen, reads and writes kebab-case keys, and offers the static helper _link(value) -> Optional[str] (a relative path with / or an http(s) address, None for a refused value).\nRule: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.release.verdict.verdict: class ReleaseVerdict(VerdictModel)\n  report: str    the link to the report\nPackage hscaffold.model.module.qa.release.verdict.exception: SEInvalidReleaseVerdictException (base), SEReleaseVerdictInvalidReport",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Contract tests of the schemas and the examples",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/qa/checker.py",
      "tests/contract/qa/test_checker.py",
      "tests/contract/qa/test_schema.py",
      "tests/contract/qa/test_example.py",
      "tests/contract/qa/test_failures.py"
    ],
    "brief": "Write the contract tests of the fleet, before the code and the files exist. They are criteria 1 and 2 of the ticket: every example validates against its JSON Schema and loads into its model, and a file that breaks its schema fails.\n\nRead: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md, docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md, docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md, docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md (E-F8-01 to E-F8-04), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/05-non-functional/platforms.md (Platforms: the three systems), and AGENT.md (Tests).\n\nNo JSON Schema library is a dependency of this repository and none is added, so checker.py holds SchemaChecker, a small checker of the keywords the contracts use. It refuses a keyword it does not know, so that a schema never relies on a rule nothing checks.\n- test_checker.py (TestSchemaChecker): each supported keyword accepts a good value and refuses a bad one, with the JSON pointer of the value in the problem; an unknown keyword is reported; true is no integer.\n- test_schema.py (TestSchema), over every ContractName: the schema declares draft 2020-12, has a title and a description, forbids additional properties, uses supported keywords only; its properties are exactly the kebab-case aliases of the model's fields, and its required list exactly the required fields.\n- test_example.py (TestExample), over every ContractName: the example has no problem against its schema, loads into its model, and the loaded model written back (model_dump(mode=\"json\", exclude_unset=True)) equals the example; no path in it holds a backslash; the file ends with one newline and is UTF-8.\n- test_failures.py (TestSchemaFailures): copies of the examples, each broken in one way, have at least one problem naming the broken place: an unknown key and a missing required key for every contract, an empty spec-refs for the persona, a judge oracle outside ux and a then line with no citation for the scenario, degraded true with pass and a missing run-key for the verdict, a bug without spec-refs, quote or script and a quote of 26 words for the bug report, an empty delivers for the manifest. The model refuses each of them too.\n\nStyle: from __future__ import annotations first, no unittest.mock, List and Dict from typing, never a union with |, JsonValue for raw JSON, never Any or object, annotate every signature.\n\nInterface (the tests and the code meet on it): Read by the tests: hscaffold.model.module.qa.enums.ContractName (StrEnum): BUG_REPORT=\"bug-report\", PERSONA=\"persona\", RELEASE_EVENT=\"release-event\", RELEASE_MANIFEST=\"release-manifest\", RELEASE_VERDICT=\"release-verdict\", SCENARIO=\"scenario\", VERDICT=\"verdict\".\nhscaffold.module.qa.contract.contract.FleetContract(name: ContractName, folder: Optional[Path] = None, logger: Optional[Logger] = None): property model -> Type[QaModel]; schema() -> Dict[str, JsonValue]; example() -> Dict[str, JsonValue]; load(data: JsonValue, source: str, known_ids: Optional[Sequence[str]] = None) -> QaModel; raises SEQaContractInvalid (hscaffold.module.qa.exception) for data the model refuses.\n\nFiles, one pair per contract, UTF-8, two-space indentation, one final newline:\n  src/hscaffold/module/qa/contract/schema/<contract name>.json\n  src/hscaffold/module/qa/contract/example/<contract name>.json\nEvery schema: \"$schema\": \"https://json-schema.org/draft/2020-12/schema\", \"title\", \"description\", \"type\": \"object\", \"additionalProperties\": false, \"required\" (the required keys of the model) and \"properties\" (every key of the model, kebab-case, each with a description).\n\nModule tests.contract.qa.checker: class SchemaChecker\n  KEYWORDS: ClassVar[FrozenSet[str]]: $schema, $id, $defs, $ref (local, #/$defs/<name>), title, description, type (a name or a list of names), enum, const, pattern (searched), minLength, minimum, minItems, maxItems, uniqueItems, items, properties, propertyNames, required, additionalProperties (a boolean or a schema), allOf, anyOf, not, if, then\n  __init__(self, schema: Dict[str, JsonValue]) -> None\n  unsupported(self) -> List[str]                      the JSON pointers of the keywords of the schema outside KEYWORDS\n  problems(self, instance: JsonValue) -> List[str]    one \"<JSON pointer of the value>: <what is wrong>\" per problem, empty when the instance is valid; a missing key is named in the text",
    "done_when": "`uv run ruff check tests/contract/qa` and `uv run ruff format --check tests/contract/qa` pass, `uv run pytest tests/contract/qa/test_checker.py -n 2` passes, and the three other files fail only because hscaffold.module.qa.contract.contract and its files do not exist yet.",
    "interface": "Read by the tests: hscaffold.model.module.qa.enums.ContractName (StrEnum): BUG_REPORT=\"bug-report\", PERSONA=\"persona\", RELEASE_EVENT=\"release-event\", RELEASE_MANIFEST=\"release-manifest\", RELEASE_VERDICT=\"release-verdict\", SCENARIO=\"scenario\", VERDICT=\"verdict\".\nhscaffold.module.qa.contract.contract.FleetContract(name: ContractName, folder: Optional[Path] = None, logger: Optional[Logger] = None): property model -> Type[QaModel]; schema() -> Dict[str, JsonValue]; example() -> Dict[str, JsonValue]; load(data: JsonValue, source: str, known_ids: Optional[Sequence[str]] = None) -> QaModel; raises SEQaContractInvalid (hscaffold.module.qa.exception) for data the model refuses.\n\nFiles, one pair per contract, UTF-8, two-space indentation, one final newline:\n  src/hscaffold/module/qa/contract/schema/<contract name>.json\n  src/hscaffold/module/qa/contract/example/<contract name>.json\nEvery schema: \"$schema\": \"https://json-schema.org/draft/2020-12/schema\", \"title\", \"description\", \"type\": \"object\", \"additionalProperties\": false, \"required\" (the required keys of the model) and \"properties\" (every key of the model, kebab-case, each with a description).\n\nModule tests.contract.qa.checker: class SchemaChecker\n  KEYWORDS: ClassVar[FrozenSet[str]]: $schema, $id, $defs, $ref (local, #/$defs/<name>), title, description, type (a name or a list of names), enum, const, pattern (searched), minLength, minimum, minItems, maxItems, uniqueItems, items, properties, propertyNames, required, additionalProperties (a boolean or a schema), allOf, anyOf, not, if, then\n  __init__(self, schema: Dict[str, JsonValue]) -> None\n  unsupported(self) -> List[str]                      the JSON pointers of the keywords of the schema outside KEYWORDS\n  problems(self, instance: JsonValue) -> List[str]    one \"<JSON pointer of the value>: <what is wrong>\" per problem, empty when the instance is valid; a missing key is named in the text",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of the contract reader and its errors",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/qa/contract/test_contract.py",
      "tests/module/qa/contract/test_read.py",
      "tests/module/qa/exception/test_qa_errors.py"
    ],
    "brief": "Write the tests of the class that serves the schema, the example and the model of one fleet contract, and of its errors, before the code exists.\n\nRead: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md (E-F8-01: personas are YAML, a refusal names the field), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03: verdicts are JSON), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md (UC-F8-02, error flows: an invalid manifest, a missing ID), docs/specs/05-non-functional/platforms.md (Platforms), docs/specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md (D21), and AGENT.md (Tests).\n\nThe shipped schemas and examples are written by another task, so these tests write their own small files in tmp_path and give that folder to the constructor: never read the shipped files.\n- test_contract.py (TestFleetContract): each ContractName gives its model; schema() and example() return the JSON object of <folder>/schema/<name>.json and <folder>/example/<name>.json; a missing file, one that is no JSON and one that is no object raise SEQaContractUnreadable naming the file; load() gives a model instance; a refusal by a model exception and a pydantic.ValidationError (a missing key, an unknown key) both become SEQaContractInvalid, with the source and the field named and the cause kept; a value that looks like a token in a bug report never appears in the message (build it by joining parts).\n- test_read.py (TestFleetContractRead): a persona written as .yaml and a release manifest written as .json load; non-ASCII text survives; a scenario clock written unquoted in YAML loads; a missing file, a broken YAML and a broken JSON raise SEQaContractUnreadable; known_ids refuses a persona citing an ID outside the list, with the ID named.\n- test_qa_errors.py (TestQaErrors): the hierarchy, the exit code of each class and the sorted __all__ of the package.\n\nStyle: from __future__ import annotations first, files written with encoding=\"utf-8\", no unittest.mock, List and Dict from typing, never a union with |.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.qa.exception, file qa_errors.py\n  class SEQaError(hscaffold.core.exception.SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SEQaContractInvalid(SEQaError): EXIT_CODE = ExitCode.FAILURE       data that the model of its contract refuses\n  class SEQaContractUnreadable(SEQaError): EXIT_CODE = ExitCode.FAILURE    a file that is missing, cannot be read or parsed, or a schema or example that is no object\n  Each takes (cause, action).\n\nModule hscaffold.module.qa.contract.contract: class FleetContract\n  SCHEMA_FOLDER: ClassVar[str] = \"schema\"; EXAMPLE_FOLDER: ClassVar[str] = \"example\"; SUFFIX: ClassVar[str] = \".json\"\n  MODELS: ClassVar[Dict[ContractName, Type[QaModel]]]: persona -> QaPersona, scenario -> QaScenario, verdict -> RunVerdict, bug-report -> BugReport, release-manifest -> ReleaseManifest, release-event -> ReleaseEvent, release-verdict -> ReleaseVerdict\n  __init__(self, name: ContractName, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None    folder defaults to the folder of the module\n  property model -> Type[QaModel]\n  schema(self) -> Dict[str, JsonValue]      raises SEQaContractUnreadable\n  example(self) -> Dict[str, JsonValue]     raises SEQaContractUnreadable\n  load(self, data: JsonValue, source: str, known_ids: Optional[Sequence[str]] = None) -> QaModel\n      validates with the context {\"known-ids\": list(known_ids)} when known_ids is given; raises SEQaContractInvalid from the model's exception or from pydantic.ValidationError; the message names the source and each refused field (kebab-case), and never quotes a value taken from a pydantic.ValidationError\n  read(self, path: Path, known_ids: Optional[Sequence[str]] = None) -> QaModel\n      a .json file is read as JSON, any other as YAML (yaml.safe_load), in UTF-8; raises SEQaContractUnreadable or SEQaContractInvalid\n\nThe models: hscaffold.model.module.qa.persona.persona.QaPersona, hscaffold.model.module.qa.scenario.scenario.QaScenario, hscaffold.model.module.qa.verdict.verdict.RunVerdict, hscaffold.model.module.qa.bug.bug.BugReport, hscaffold.model.module.qa.release.manifest.manifest.ReleaseManifest, hscaffold.model.module.qa.release.event.event.ReleaseEvent, hscaffold.model.module.qa.release.verdict.verdict.ReleaseVerdict, all subclasses of hscaffold.model.module.qa.model.QaModel; hscaffold.model.module.qa.enums.ContractName names them. Required keys: persona: id, spec-name, spec-refs, kind, surfaces, skill, status. Release manifest: release, build, spec-checksum (64 hex characters), delivers. Scenario: id, title, kind, persona, release, spec-refs, rule-refs, fixtures, surface, given, when, then (each line ends with its citation in brackets), oracle, severity-if-failed, status. Bug report: fingerprint, kind, persona, expected, actual, steps, scenario, rule-refs, evidence, occurrences (run, build, date), replay, state, and severity, spec-refs, quote, script for a bug.",
    "done_when": "`uv run ruff check tests/module/qa` and `uv run ruff format --check tests/module/qa` pass, and `uv run pytest tests/module/qa -n 2` fails only because hscaffold.module.qa.contract and hscaffold.module.qa.exception do not exist yet.",
    "interface": "Package hscaffold.module.qa.exception, file qa_errors.py\n  class SEQaError(hscaffold.core.exception.SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SEQaContractInvalid(SEQaError): EXIT_CODE = ExitCode.FAILURE       data that the model of its contract refuses\n  class SEQaContractUnreadable(SEQaError): EXIT_CODE = ExitCode.FAILURE    a file that is missing, cannot be read or parsed, or a schema or example that is no object\n  Each takes (cause, action).\n\nModule hscaffold.module.qa.contract.contract: class FleetContract\n  SCHEMA_FOLDER: ClassVar[str] = \"schema\"; EXAMPLE_FOLDER: ClassVar[str] = \"example\"; SUFFIX: ClassVar[str] = \".json\"\n  MODELS: ClassVar[Dict[ContractName, Type[QaModel]]]: persona -> QaPersona, scenario -> QaScenario, verdict -> RunVerdict, bug-report -> BugReport, release-manifest -> ReleaseManifest, release-event -> ReleaseEvent, release-verdict -> ReleaseVerdict\n  __init__(self, name: ContractName, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None    folder defaults to the folder of the module\n  property model -> Type[QaModel]\n  schema(self) -> Dict[str, JsonValue]      raises SEQaContractUnreadable\n  example(self) -> Dict[str, JsonValue]     raises SEQaContractUnreadable\n  load(self, data: JsonValue, source: str, known_ids: Optional[Sequence[str]] = None) -> QaModel\n      validates with the context {\"known-ids\": list(known_ids)} when known_ids is given; raises SEQaContractInvalid from the model's exception or from pydantic.ValidationError; the message names the source and each refused field (kebab-case), and never quotes a value taken from a pydantic.ValidationError\n  read(self, path: Path, known_ids: Optional[Sequence[str]] = None) -> QaModel\n      a .json file is read as JSON, any other as YAML (yaml.safe_load), in UTF-8; raises SEQaContractUnreadable or SEQaContractInvalid\n\nThe models: hscaffold.model.module.qa.persona.persona.QaPersona, hscaffold.model.module.qa.scenario.scenario.QaScenario, hscaffold.model.module.qa.verdict.verdict.RunVerdict, hscaffold.model.module.qa.bug.bug.BugReport, hscaffold.model.module.qa.release.manifest.manifest.ReleaseManifest, hscaffold.model.module.qa.release.event.event.ReleaseEvent, hscaffold.model.module.qa.release.verdict.verdict.ReleaseVerdict, all subclasses of hscaffold.model.module.qa.model.QaModel; hscaffold.model.module.qa.enums.ContractName names them. Required keys: persona: id, spec-name, spec-refs, kind, surfaces, skill, status. Release manifest: release, build, spec-checksum (64 hex characters), delivers. Scenario: id, title, kind, persona, release, spec-refs, rule-refs, fixtures, surface, given, when, then (each line ends with its citation in brackets), oracle, severity-if-failed, status. Bug report: fingerprint, kind, persona, expected, actual, steps, scenario, rule-refs, evidence, occurrences (run, build, date), replay, state, and severity, spec-refs, quote, script for a bug.",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Base model and shared enums of the fleet",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/qa/__init__.py",
      "src/hscaffold/model/module/qa/model.py",
      "src/hscaffold/model/module/qa/enums.py",
      "src/hscaffold/model/module/qa/release/__init__.py"
    ],
    "brief": "Write the base of every model of the QA fleet and the enums several contracts share. The two __init__.py files are empty; release/__init__.py is created here because three later tasks put their packages under it.\n\nRead: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md (E-F8-01), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md (E-F8-04), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37), docs/specs/06-decisions/technical/d38-kebab-case-data-names.md (D38), and AGENT.md (Pydantic models, File shape, Docstrings). Examples to follow: src/hscaffold/model/module/setup/interview/model.py (the kebab-case base) and src/hscaffold/model/module/spec/check/finding/finding.py (the path check).\n\nThe models of src/hscaffold/model/ import only hscaffold.model and hscaffold.core.exception, never log, and use no @classmethod. The helpers are static methods under the Internal Helpers Methods banner, so that a validator of a subclass calls cls._text(value). A specification ID here belongs to the product under test (UC-A1-04, U03), so it is wider than hscaffold.model.module.spec.id.id.SpecId: do not reuse that class. Every class, constant and enum member is documented, in British English, with Google sections and no em dash.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.qa.model\n  EnumT = TypeVar(\"EnumT\", bound=StrEnum)  (the one type variable at module level)\n  class QaModel(pydantic.BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    SPEC_ID_PATTERN: ClassVar[str] = r\"^(?=.*[0-9])[A-Z][A-Z0-9]*(-[A-Z0-9]+)*$\"\n    SLUG_PATTERN: ClassVar[str] = r\"^[a-z][a-z0-9]*(-[a-z0-9]+)*$\"\n    NAME_PATTERN: ClassVar[str] = r\"^\\S+$\"\n    DRIVE_PATTERN: ClassVar[str] = r\"^[A-Za-z]:\"\n    URL_PATTERN: ClassVar[str] = r\"^https?://[^\\s/@]+(/[^\\s]*)?$\"   (no user information)\n    PATH_SEPARATOR: ClassVar[str] = \"/\"\n    KNOWN_IDS: ClassVar[str] = \"known-ids\"   (the key of the validation context that lists the specification IDs that exist)\n    Static helpers, under the Internal banner. Each returns None for a refused value and raises nothing:\n    _text(value: JsonValue) -> Optional[str]                              stripped, not empty\n    _matching(value: JsonValue, pattern: str) -> Optional[str]            stripped, matches the whole pattern\n    _texts(value: JsonValue, count_min: int = 1) -> Optional[List[str]]   a list or tuple of at least count_min non-empty strings, stripped\n    _spec_ids(value: JsonValue, count_min: int = 1) -> Optional[List[str]]  as _texts, each matching SPEC_ID_PATTERN, no duplicate\n    _path(value: JsonValue) -> Optional[str]                              relative, with /, no backslash, no drive letter, no empty, . or .. segment\n    _link(value: JsonValue) -> Optional[str]                              a _path or a string matching URL_PATTERN\n    _count(value: JsonValue, count_min: int = 0) -> Optional[int]         an int of at least count_min, never a bool\n    _member(value: JsonValue, kind: Type[EnumT]) -> Optional[EnumT]       a member of the enum or its value\n    _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str]  the IDs absent from info.context[KNOWN_IDS]; an empty list when there is no context or no such key\n\nModule hscaffold.model.module.qa.enums, every class a StrEnum with @unique, sorted by name, members in this order\n  ContractName: BUG_REPORT=\"bug-report\", PERSONA=\"persona\", RELEASE_EVENT=\"release-event\", RELEASE_MANIFEST=\"release-manifest\", RELEASE_VERDICT=\"release-verdict\", SCENARIO=\"scenario\", VERDICT=\"verdict\"\n  FindingKind: BUG=\"bug\", USABILITY_ISSUE=\"usability-issue\", AMBIGUITY=\"ambiguity\", TEST_DEFECT=\"test-defect\", NOT_YET_DELIVERED=\"not-yet-delivered\"\n  Impact: LOW=\"low\", MEDIUM=\"medium\", HIGH=\"high\"\n  PersonaVerdict: USABLE=\"usable\", USABLE_WITH_WORKAROUNDS=\"usable-with-workarounds\", NOT_USABLE=\"not-usable\", NOT_APPLICABLE=\"not-applicable\"\n  ReleaseStatus: PASS=\"pass\", PASS_WITH_FINDINGS=\"pass-with-findings\", BLOCKED=\"blocked\", ABORTED=\"aborted\"\n  Severity: S1=\"S1\", S2=\"S2\", S3=\"S3\", S4=\"S4\"\n  Surface: GUI=\"gui\", API=\"api\", CLI=\"cli\"",
    "done_when": "`uv run pytest tests/model/module/qa/test_model.py tests/model/module/qa/test_enums.py -n 2`, `uv run mypy src`, `uv run ruff check src/hscaffold/model/module/qa` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module hscaffold.model.module.qa.model\n  EnumT = TypeVar(\"EnumT\", bound=StrEnum)  (the one type variable at module level)\n  class QaModel(pydantic.BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    SPEC_ID_PATTERN: ClassVar[str] = r\"^(?=.*[0-9])[A-Z][A-Z0-9]*(-[A-Z0-9]+)*$\"\n    SLUG_PATTERN: ClassVar[str] = r\"^[a-z][a-z0-9]*(-[a-z0-9]+)*$\"\n    NAME_PATTERN: ClassVar[str] = r\"^\\S+$\"\n    DRIVE_PATTERN: ClassVar[str] = r\"^[A-Za-z]:\"\n    URL_PATTERN: ClassVar[str] = r\"^https?://[^\\s/@]+(/[^\\s]*)?$\"   (no user information)\n    PATH_SEPARATOR: ClassVar[str] = \"/\"\n    KNOWN_IDS: ClassVar[str] = \"known-ids\"   (the key of the validation context that lists the specification IDs that exist)\n    Static helpers, under the Internal banner. Each returns None for a refused value and raises nothing:\n    _text(value: JsonValue) -> Optional[str]                              stripped, not empty\n    _matching(value: JsonValue, pattern: str) -> Optional[str]            stripped, matches the whole pattern\n    _texts(value: JsonValue, count_min: int = 1) -> Optional[List[str]]   a list or tuple of at least count_min non-empty strings, stripped\n    _spec_ids(value: JsonValue, count_min: int = 1) -> Optional[List[str]]  as _texts, each matching SPEC_ID_PATTERN, no duplicate\n    _path(value: JsonValue) -> Optional[str]                              relative, with /, no backslash, no drive letter, no empty, . or .. segment\n    _link(value: JsonValue) -> Optional[str]                              a _path or a string matching URL_PATTERN\n    _count(value: JsonValue, count_min: int = 0) -> Optional[int]         an int of at least count_min, never a bool\n    _member(value: JsonValue, kind: Type[EnumT]) -> Optional[EnumT]       a member of the enum or its value\n    _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str]  the IDs absent from info.context[KNOWN_IDS]; an empty list when there is no context or no such key\n\nModule hscaffold.model.module.qa.enums, every class a StrEnum with @unique, sorted by name, members in this order\n  ContractName: BUG_REPORT=\"bug-report\", PERSONA=\"persona\", RELEASE_EVENT=\"release-event\", RELEASE_MANIFEST=\"release-manifest\", RELEASE_VERDICT=\"release-verdict\", SCENARIO=\"scenario\", VERDICT=\"verdict\"\n  FindingKind: BUG=\"bug\", USABILITY_ISSUE=\"usability-issue\", AMBIGUITY=\"ambiguity\", TEST_DEFECT=\"test-defect\", NOT_YET_DELIVERED=\"not-yet-delivered\"\n  Impact: LOW=\"low\", MEDIUM=\"medium\", HIGH=\"high\"\n  PersonaVerdict: USABLE=\"usable\", USABLE_WITH_WORKAROUNDS=\"usable-with-workarounds\", NOT_USABLE=\"not-usable\", NOT_APPLICABLE=\"not-applicable\"\n  ReleaseStatus: PASS=\"pass\", PASS_WITH_FINDINGS=\"pass-with-findings\", BLOCKED=\"blocked\", ABORTED=\"aborted\"\n  Severity: S1=\"S1\", S2=\"S2\", S3=\"S3\", S4=\"S4\"\n  Surface: GUI=\"gui\", API=\"api\", CLI=\"cli\"",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Persona model",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K10"
    ],
    "files": [
      "src/hscaffold/model/module/qa/persona/__init__.py",
      "src/hscaffold/model/module/qa/persona/persona.py",
      "src/hscaffold/model/module/qa/persona/enums.py",
      "src/hscaffold/model/module/qa/persona/exception/__init__.py",
      "src/hscaffold/model/module/qa/persona/exception/qa_persona_exceptions.py",
      "src/hscaffold/model/module/qa/persona/device/__init__.py",
      "src/hscaffold/model/module/qa/persona/device/device.py",
      "src/hscaffold/model/module/qa/persona/device/exception/__init__.py",
      "src/hscaffold/model/module/qa/persona/device/exception/persona_device_exceptions.py"
    ],
    "brief": "Write the QA persona model, its device, its enums and its exceptions.\n\nRead: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md (E-F8-01), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md (UC-F8-01), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37), and AGENT.md (Pydantic models, Exceptions, Messages). Example to follow: src/hscaffold/model/module/spec/check/finding/ with its exception package.\n\nEvery field has a Field(description=...) and a @field_validator(mode=\"before\") named validate_<field>, without @classmethod, that calls a helper of QaModel and raises the field's own exception when it gets None back. Fields with the same rule may share a validator only if each still raises its own exception. A messages pair reads `Invalid spec-refs: <value!r>.` and `Must be ...`. For the device, check that the value is a mapping or a PersonaDevice and return it unchanged: pydantic builds the nested model. The check against the known IDs uses the ValidationInfo of the validator of spec_refs. Models never log. exception/__init__.py re-exports every exception in a sorted __all__.\n\nInterface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {\"known-ids\": [...]}, empty without a context. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), SPEC_ID_PATTERN, NAME_PATTERN (no space), KNOWN_IDS = \"known-ids\". Shared enum: hscaffold.model.module.qa.enums.Surface (gui, api, cli).\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.persona.enums (StrEnum, @unique, sorted by name)\n  PersonaKind: DIRECT=\"direct\", INDIRECT=\"indirect\"\n  PersonaPriority: PILOT=\"pilot\", WAVE2=\"wave2\", LATER=\"later\"\n  PersonaSkill: NOVICE=\"novice\", INTERMEDIATE=\"intermediate\", EXPERT=\"expert\"\n  PersonaStatus: DRAFT=\"draft\", APPROVED=\"approved\", RETIRED=\"retired\"\n\nModule hscaffold.model.module.qa.persona.device.device: class PersonaDevice(QaModel)\n  viewport: Optional[Tuple[int, int]] = None   width and height, each an int of at least 1\n  terminal: Optional[Tuple[int, int]] = None   columns and rows, each an int of at least 1\n  At least one of the two is given.\nPackage hscaffold.model.module.qa.persona.device.exception: SEInvalidPersonaDeviceException (base), SEPersonaDeviceInvalidTerminal, SEPersonaDeviceInvalidViewport, SEPersonaDeviceNoSize (neither size given)\n\nModule hscaffold.model.module.qa.persona.persona: class QaPersona(QaModel)\n  id: str                                   SLUG_PATTERN\n  spec_name: str                            not empty\n  spec_refs: List[str]                      at least one, no duplicate, SPEC_ID_PATTERN\n  kind: PersonaKind\n  surfaces: List[Surface]                   at least one, no duplicate\n  skill: PersonaSkill\n  language: Optional[str] = None            LANGUAGE_PATTERN: ClassVar[str] = r\"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$\"\n  device: Optional[PersonaDevice] = None\n  vocabulary: List[str] = []                non-empty strings\n  never_does: List[str] = []                non-empty strings\n  habits: List[str] = []                    non-empty strings\n  priority: Optional[PersonaPriority] = None\n  status: PersonaStatus\nPackage hscaffold.model.module.qa.persona.exception: SEInvalidQaPersonaException (base), SEQaPersonaInvalidDevice, SEQaPersonaInvalidHabits, SEQaPersonaInvalidId, SEQaPersonaInvalidKind, SEQaPersonaInvalidLanguage, SEQaPersonaInvalidNeverDoes, SEQaPersonaInvalidPriority, SEQaPersonaInvalidSkill, SEQaPersonaInvalidSpecName, SEQaPersonaInvalidSpecRefs, SEQaPersonaInvalidStatus, SEQaPersonaInvalidSurfaces, SEQaPersonaInvalidVocabulary, SEQaPersonaUnknownSpecRef (an ID absent from the known IDs of the context, named in the message). SEQaPersonaInvalidDevice is for a device that is neither a mapping nor a PersonaDevice; a bad mapping raises the exception of PersonaDevice.",
    "done_when": "`uv run pytest tests/model/module/qa/persona -n 2`, `uv run mypy src`, `uv run ruff check src/hscaffold/model/module/qa/persona` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {\"known-ids\": [...]}, empty without a context. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), SPEC_ID_PATTERN, NAME_PATTERN (no space), KNOWN_IDS = \"known-ids\". Shared enum: hscaffold.model.module.qa.enums.Surface (gui, api, cli).\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.persona.enums (StrEnum, @unique, sorted by name)\n  PersonaKind: DIRECT=\"direct\", INDIRECT=\"indirect\"\n  PersonaPriority: PILOT=\"pilot\", WAVE2=\"wave2\", LATER=\"later\"\n  PersonaSkill: NOVICE=\"novice\", INTERMEDIATE=\"intermediate\", EXPERT=\"expert\"\n  PersonaStatus: DRAFT=\"draft\", APPROVED=\"approved\", RETIRED=\"retired\"\n\nModule hscaffold.model.module.qa.persona.device.device: class PersonaDevice(QaModel)\n  viewport: Optional[Tuple[int, int]] = None   width and height, each an int of at least 1\n  terminal: Optional[Tuple[int, int]] = None   columns and rows, each an int of at least 1\n  At least one of the two is given.\nPackage hscaffold.model.module.qa.persona.device.exception: SEInvalidPersonaDeviceException (base), SEPersonaDeviceInvalidTerminal, SEPersonaDeviceInvalidViewport, SEPersonaDeviceNoSize (neither size given)\n\nModule hscaffold.model.module.qa.persona.persona: class QaPersona(QaModel)\n  id: str                                   SLUG_PATTERN\n  spec_name: str                            not empty\n  spec_refs: List[str]                      at least one, no duplicate, SPEC_ID_PATTERN\n  kind: PersonaKind\n  surfaces: List[Surface]                   at least one, no duplicate\n  skill: PersonaSkill\n  language: Optional[str] = None            LANGUAGE_PATTERN: ClassVar[str] = r\"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$\"\n  device: Optional[PersonaDevice] = None\n  vocabulary: List[str] = []                non-empty strings\n  never_does: List[str] = []                non-empty strings\n  habits: List[str] = []                    non-empty strings\n  priority: Optional[PersonaPriority] = None\n  status: PersonaStatus\nPackage hscaffold.model.module.qa.persona.exception: SEInvalidQaPersonaException (base), SEQaPersonaInvalidDevice, SEQaPersonaInvalidHabits, SEQaPersonaInvalidId, SEQaPersonaInvalidKind, SEQaPersonaInvalidLanguage, SEQaPersonaInvalidNeverDoes, SEQaPersonaInvalidPriority, SEQaPersonaInvalidSkill, SEQaPersonaInvalidSpecName, SEQaPersonaInvalidSpecRefs, SEQaPersonaInvalidStatus, SEQaPersonaInvalidSurfaces, SEQaPersonaInvalidVocabulary, SEQaPersonaUnknownSpecRef (an ID absent from the known IDs of the context, named in the message). SEQaPersonaInvalidDevice is for a device that is neither a mapping nor a PersonaDevice; a bad mapping raises the exception of PersonaDevice.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "Scenario model",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K10"
    ],
    "files": [
      "src/hscaffold/model/module/qa/scenario/__init__.py",
      "src/hscaffold/model/module/qa/scenario/scenario.py",
      "src/hscaffold/model/module/qa/scenario/enums.py",
      "src/hscaffold/model/module/qa/scenario/exception/__init__.py",
      "src/hscaffold/model/module/qa/scenario/exception/qa_scenario_exceptions.py",
      "src/hscaffold/model/module/qa/scenario/ambiguity/__init__.py",
      "src/hscaffold/model/module/qa/scenario/ambiguity/ambiguity.py",
      "src/hscaffold/model/module/qa/scenario/ambiguity/exception/__init__.py",
      "src/hscaffold/model/module/qa/scenario/ambiguity/exception/scenario_ambiguity_exceptions.py"
    ],
    "brief": "Write the scenario model, its ambiguity, its enums and its exceptions.\n\nRead: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md (E-F8-02), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md (UC-F8-02), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37), and AGENT.md (Pydantic models, Exceptions, Messages). Example to follow: src/hscaffold/model/module/spec/check/finding/ with its exception package.\n\nEvery field has a Field(description=...) and a @field_validator(mode=\"before\") named validate_<field>, without @classmethod, that calls a helper of QaModel and raises the field's own exception when it gets None back. The rules across fields (judge only for ux, a script when accepted) are in a @model_validator(mode=\"after\"). The clock accepts an ISO string or a datetime, because YAML gives a datetime, and refuses one without an offset. For the ambiguity, check that the value is a mapping or a ScenarioAmbiguity and return it unchanged: pydantic builds the nested model. The checks against the known IDs use the ValidationInfo of the validators of spec_refs and then. The existence of the persona is not checked here: T8.03 does it. Models never log. exception/__init__.py re-exports every exception in a sorted __all__.\n\nInterface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {\"known-ids\": [...]}, empty without a context. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), SPEC_ID_PATTERN, NAME_PATTERN (no space), KNOWN_IDS = \"known-ids\". Shared enums of hscaffold.model.module.qa.enums: Severity (S1 to S4), Surface (gui, api, cli).\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.scenario.enums (StrEnum, @unique, sorted by name)\n  ScenarioKind: RULE=\"rule\", JOURNEY=\"journey\", UX=\"ux\", UPGRADE=\"upgrade\"\n  ScenarioOracle: EXACT=\"exact\", INVARIANT=\"invariant\", STATE=\"state\", PERMISSION=\"permission\", DOCUMENT=\"document\", JUDGE=\"judge\"\n  ScenarioStatus: DRAFT=\"draft\", CANDIDATE=\"candidate\", ACCEPTED=\"accepted\", RETIRED=\"retired\"\n\nModule hscaffold.model.module.qa.scenario.ambiguity.ambiguity: class ScenarioAmbiguity(QaModel)\n  question: str; spec_refs: List[str] (at least one); options: List[str] (at least one)\nPackage hscaffold.model.module.qa.scenario.ambiguity.exception: SEInvalidScenarioAmbiguityException (base), SEScenarioAmbiguityInvalidOptions, SEScenarioAmbiguityInvalidQuestion, SEScenarioAmbiguityInvalidSpecRefs\n\nModule hscaffold.model.module.qa.scenario.scenario: class QaScenario(QaModel)\n  CITATION_PATTERN: ClassVar[str] = r\"\\(([^()]+)\\)\\.?$\"   the IDs in the brackets are separated by commas, each matching SPEC_ID_PATTERN\n  id: str (NAME_PATTERN); title: str; kind: ScenarioKind; persona: str (SLUG_PATTERN); release: str (NAME_PATTERN)\n  spec_refs: List[str] (at least one); rule_refs: List[str] (at least one); fixtures: List[str] (at least one)\n  clock: Optional[datetime] = None   an ISO string or a datetime, always with an offset\n  surface: Surface; given: List[str] (at least one); when: List[str] (at least one); then: List[str] (at least one, each ending with its citation)\n  oracle: ScenarioOracle; severity_if_failed: Severity; ambiguity: Optional[ScenarioAmbiguity] = None\n  script: Optional[str] = None (relative path with /); status: ScenarioStatus\nPackage hscaffold.model.module.qa.scenario.exception: SEInvalidQaScenarioException (base), SEQaScenarioInvalidAmbiguity (neither a mapping nor a ScenarioAmbiguity), SEQaScenarioInvalidClock, SEQaScenarioInvalidFixtures, SEQaScenarioInvalidGiven, SEQaScenarioInvalidId, SEQaScenarioInvalidKind, SEQaScenarioInvalidOracle, SEQaScenarioInvalidPersona, SEQaScenarioInvalidRelease, SEQaScenarioInvalidRuleRefs, SEQaScenarioInvalidScript, SEQaScenarioInvalidSeverityIfFailed, SEQaScenarioInvalidSpecRefs, SEQaScenarioInvalidStatus, SEQaScenarioInvalidSurface, SEQaScenarioInvalidThen (no list, empty, or a line that is no text), SEQaScenarioInvalidTitle, SEQaScenarioInvalidWhen, SEQaScenarioJudgeOutsideUx (judge with a kind other than ux), SEQaScenarioNoCitation (a then line that does not end with a citation), SEQaScenarioNoScript (accepted without a script), SEQaScenarioUnknownSpecRef (an ID of spec-refs or of a then citation absent from the known IDs of the context, named in the message)",
    "done_when": "`uv run pytest tests/model/module/qa/scenario -n 2`, `uv run mypy src`, `uv run ruff check src/hscaffold/model/module/qa/scenario` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {\"known-ids\": [...]}, empty without a context. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), SPEC_ID_PATTERN, NAME_PATTERN (no space), KNOWN_IDS = \"known-ids\". Shared enums of hscaffold.model.module.qa.enums: Severity (S1 to S4), Surface (gui, api, cli).\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.scenario.enums (StrEnum, @unique, sorted by name)\n  ScenarioKind: RULE=\"rule\", JOURNEY=\"journey\", UX=\"ux\", UPGRADE=\"upgrade\"\n  ScenarioOracle: EXACT=\"exact\", INVARIANT=\"invariant\", STATE=\"state\", PERMISSION=\"permission\", DOCUMENT=\"document\", JUDGE=\"judge\"\n  ScenarioStatus: DRAFT=\"draft\", CANDIDATE=\"candidate\", ACCEPTED=\"accepted\", RETIRED=\"retired\"\n\nModule hscaffold.model.module.qa.scenario.ambiguity.ambiguity: class ScenarioAmbiguity(QaModel)\n  question: str; spec_refs: List[str] (at least one); options: List[str] (at least one)\nPackage hscaffold.model.module.qa.scenario.ambiguity.exception: SEInvalidScenarioAmbiguityException (base), SEScenarioAmbiguityInvalidOptions, SEScenarioAmbiguityInvalidQuestion, SEScenarioAmbiguityInvalidSpecRefs\n\nModule hscaffold.model.module.qa.scenario.scenario: class QaScenario(QaModel)\n  CITATION_PATTERN: ClassVar[str] = r\"\\(([^()]+)\\)\\.?$\"   the IDs in the brackets are separated by commas, each matching SPEC_ID_PATTERN\n  id: str (NAME_PATTERN); title: str; kind: ScenarioKind; persona: str (SLUG_PATTERN); release: str (NAME_PATTERN)\n  spec_refs: List[str] (at least one); rule_refs: List[str] (at least one); fixtures: List[str] (at least one)\n  clock: Optional[datetime] = None   an ISO string or a datetime, always with an offset\n  surface: Surface; given: List[str] (at least one); when: List[str] (at least one); then: List[str] (at least one, each ending with its citation)\n  oracle: ScenarioOracle; severity_if_failed: Severity; ambiguity: Optional[ScenarioAmbiguity] = None\n  script: Optional[str] = None (relative path with /); status: ScenarioStatus\nPackage hscaffold.model.module.qa.scenario.exception: SEInvalidQaScenarioException (base), SEQaScenarioInvalidAmbiguity (neither a mapping nor a ScenarioAmbiguity), SEQaScenarioInvalidClock, SEQaScenarioInvalidFixtures, SEQaScenarioInvalidGiven, SEQaScenarioInvalidId, SEQaScenarioInvalidKind, SEQaScenarioInvalidOracle, SEQaScenarioInvalidPersona, SEQaScenarioInvalidRelease, SEQaScenarioInvalidRuleRefs, SEQaScenarioInvalidScript, SEQaScenarioInvalidSeverityIfFailed, SEQaScenarioInvalidSpecRefs, SEQaScenarioInvalidStatus, SEQaScenarioInvalidSurface, SEQaScenarioInvalidThen (no list, empty, or a line that is no text), SEQaScenarioInvalidTitle, SEQaScenarioInvalidWhen, SEQaScenarioJudgeOutsideUx (judge with a kind other than ux), SEQaScenarioNoCitation (a then line that does not end with a citation), SEQaScenarioNoScript (accepted without a script), SEQaScenarioUnknownSpecRef (an ID of spec-refs or of a then citation absent from the known IDs of the context, named in the message)",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "Run verdict models",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K10"
    ],
    "files": [
      "src/hscaffold/model/module/qa/verdict/__init__.py",
      "src/hscaffold/model/module/qa/verdict/model.py",
      "src/hscaffold/model/module/qa/verdict/verdict.py",
      "src/hscaffold/model/module/qa/verdict/enums.py",
      "src/hscaffold/model/module/qa/verdict/exception/__init__.py",
      "src/hscaffold/model/module/qa/verdict/exception/verdict_exceptions.py",
      "src/hscaffold/model/module/qa/verdict/exception/run_verdict_exceptions.py",
      "src/hscaffold/model/module/qa/verdict/result/__init__.py",
      "src/hscaffold/model/module/qa/verdict/result/result.py",
      "src/hscaffold/model/module/qa/verdict/result/exception/__init__.py",
      "src/hscaffold/model/module/qa/verdict/result/exception/script_result_exceptions.py",
      "src/hscaffold/model/module/qa/verdict/coverage/__init__.py",
      "src/hscaffold/model/module/qa/verdict/coverage/coverage.py",
      "src/hscaffold/model/module/qa/verdict/coverage/exception/__init__.py",
      "src/hscaffold/model/module/qa/verdict/coverage/exception/verdict_coverage_exceptions.py"
    ],
    "brief": "Write the verdict of a run: the base it shares with the release verdict, the script results, the coverage, the enum and the exceptions. The model checks that a given status agrees with the findings; computing a verdict is T8.05's and stays out.\n\nRead: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03, the fields, the table of rules, Format and validation), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md (UC-F8-04), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md (UC-F8-03, the run key and the degraded run), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37), and AGENT.md (Pydantic models, Exceptions, Messages). Example to follow: src/hscaffold/model/module/spec/check/finding/ with its exception package.\n\nEvery field has a Field(description=...) and a @field_validator(mode=\"before\") named validate_<field>, without @classmethod, that calls a helper of QaModel and raises the field's own exception when it gets None back. The rules across fields are in @model_validator(mode=\"after\") methods, the base's in VerdictModel and the run's in RunVerdict, with different names so that both run. For nested models, check that each item is a mapping or an instance and return it unchanged: pydantic builds it. Branch on the finding kinds with match/case. Models never log. Each exception/__init__.py re-exports every exception of its files in a sorted __all__.\n\nInterface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), NAME_PATTERN (no space). Shared enums of hscaffold.model.module.qa.enums: FindingKind (bug, usability-issue, ambiguity, test-defect, not-yet-delivered), Impact (low, medium, high), PersonaVerdict (usable, usable-with-workarounds, not-usable, not-applicable), ReleaseStatus (pass, pass-with-findings, blocked, aborted), Severity (S1 to S4).\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.verdict.enums: ScriptStatus (StrEnum, @unique): PASS=\"pass\", FAIL=\"fail\", FLAKY=\"flaky\"\n\nModule hscaffold.model.module.qa.verdict.result.result: class ScriptResult(QaModel)\n  id: str (the scenario, NAME_PATTERN); status: ScriptStatus; attempts: int (at least 1)\n  failed_then: Optional[int] = None   index from 0 of the then line that failed; required when status is fail, refused when it is pass\n  evidence: List[str] = []            relative paths with /\nPackage hscaffold.model.module.qa.verdict.result.exception: SEInvalidScriptResultException (base), SEScriptResultFailedThenMismatch, SEScriptResultInvalidAttempts, SEScriptResultInvalidEvidence, SEScriptResultInvalidFailedThen, SEScriptResultInvalidId, SEScriptResultInvalidStatus\n\nModule hscaffold.model.module.qa.verdict.coverage.coverage: class VerdictCoverage(QaModel)\n  covered: int (at least 0, at most delivered); delivered: int (at least 0)\n  property ratio -> float   covered over delivered, 0.0 when nothing is delivered; 22 over 25 gives 0.88\nPackage hscaffold.model.module.qa.verdict.coverage.exception: SEInvalidVerdictCoverageException (base), SEVerdictCoverageExceeded (covered above delivered), SEVerdictCoverageInvalidCovered, SEVerdictCoverageInvalidDelivered\n\nModule hscaffold.model.module.qa.verdict.model: class VerdictModel(QaModel), the base of the verdict of a run and of the one sent to the release pipeline\n  RUN_ID_PATTERN: ClassVar[str] = r\"^(?P<release>\\S+)-(?P<key>[0-9a-f]{12})-a(?P<attempt>[1-9][0-9]*)$\"\n  UNRATED: ClassVar[str] = \"unrated\"\n  run_id: str\n  persona_verdicts: Dict[str, PersonaVerdict]        keys match SLUG_PATTERN, may be empty\n  release_status: ReleaseStatus\n  counts: Dict[FindingKind, Dict[str, int]]          may be empty; the inner keys are S1 to S4 for bug, low, medium, high for usability-issue and unrated for the other kinds; values of at least 0\n  After the fields, a mismatch raises SEVerdictStatusMismatch: with an S1 bug counted or a not-usable persona, the status is blocked or aborted; blocked needs one of those two; pass allows no usable-with-workarounds persona. aborted is accepted with any findings.\nPackage hscaffold.model.module.qa.verdict.exception\n  verdict_exceptions.py: SEInvalidVerdictException (base), SEVerdictInvalidCounts, SEVerdictInvalidPersonaVerdicts, SEVerdictInvalidReleaseStatus, SEVerdictInvalidRunId, SEVerdictStatusMismatch\n  run_verdict_exceptions.py: SEInvalidRunVerdictException (base), SERunVerdictDegradedPass, SERunVerdictInvalidCost, SERunVerdictInvalidCoverage, SERunVerdictInvalidDegraded, SERunVerdictInvalidProvisional, SERunVerdictInvalidRunKey, SERunVerdictInvalidScriptResults, SERunVerdictNoFinding, SERunVerdictRunKeyMismatch\n\nModule hscaffold.model.module.qa.verdict.verdict: class RunVerdict(VerdictModel)\n  RUN_KEY_PATTERN: ClassVar[str] = r\"^[0-9a-f]{12}$\"\n  run_key: str                                   equal to the key of run_id, else SERunVerdictRunKeyMismatch\n  script_results: List[ScriptResult]             may be empty\n  provisional: List[str] = []                    each a key of persona_verdicts, else SERunVerdictInvalidProvisional\n  degraded: bool                                 a bool only; true with pass raises SERunVerdictDegradedPass\n  coverage: VerdictCoverage\n  cost: Optional[Dict[str, Dict[str, int]]] = None   tokens by stage, then by model, each at least 0\n  Not degraded, pass-with-findings with no usable-with-workarounds persona raises SERunVerdictNoFinding.",
    "done_when": "`uv run pytest tests/model/module/qa/verdict -n 2`, `uv run mypy src`, `uv run ruff check src/hscaffold/model/module/qa/verdict` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), NAME_PATTERN (no space). Shared enums of hscaffold.model.module.qa.enums: FindingKind (bug, usability-issue, ambiguity, test-defect, not-yet-delivered), Impact (low, medium, high), PersonaVerdict (usable, usable-with-workarounds, not-usable, not-applicable), ReleaseStatus (pass, pass-with-findings, blocked, aborted), Severity (S1 to S4).\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.verdict.enums: ScriptStatus (StrEnum, @unique): PASS=\"pass\", FAIL=\"fail\", FLAKY=\"flaky\"\n\nModule hscaffold.model.module.qa.verdict.result.result: class ScriptResult(QaModel)\n  id: str (the scenario, NAME_PATTERN); status: ScriptStatus; attempts: int (at least 1)\n  failed_then: Optional[int] = None   index from 0 of the then line that failed; required when status is fail, refused when it is pass\n  evidence: List[str] = []            relative paths with /\nPackage hscaffold.model.module.qa.verdict.result.exception: SEInvalidScriptResultException (base), SEScriptResultFailedThenMismatch, SEScriptResultInvalidAttempts, SEScriptResultInvalidEvidence, SEScriptResultInvalidFailedThen, SEScriptResultInvalidId, SEScriptResultInvalidStatus\n\nModule hscaffold.model.module.qa.verdict.coverage.coverage: class VerdictCoverage(QaModel)\n  covered: int (at least 0, at most delivered); delivered: int (at least 0)\n  property ratio -> float   covered over delivered, 0.0 when nothing is delivered; 22 over 25 gives 0.88\nPackage hscaffold.model.module.qa.verdict.coverage.exception: SEInvalidVerdictCoverageException (base), SEVerdictCoverageExceeded (covered above delivered), SEVerdictCoverageInvalidCovered, SEVerdictCoverageInvalidDelivered\n\nModule hscaffold.model.module.qa.verdict.model: class VerdictModel(QaModel), the base of the verdict of a run and of the one sent to the release pipeline\n  RUN_ID_PATTERN: ClassVar[str] = r\"^(?P<release>\\S+)-(?P<key>[0-9a-f]{12})-a(?P<attempt>[1-9][0-9]*)$\"\n  UNRATED: ClassVar[str] = \"unrated\"\n  run_id: str\n  persona_verdicts: Dict[str, PersonaVerdict]        keys match SLUG_PATTERN, may be empty\n  release_status: ReleaseStatus\n  counts: Dict[FindingKind, Dict[str, int]]          may be empty; the inner keys are S1 to S4 for bug, low, medium, high for usability-issue and unrated for the other kinds; values of at least 0\n  After the fields, a mismatch raises SEVerdictStatusMismatch: with an S1 bug counted or a not-usable persona, the status is blocked or aborted; blocked needs one of those two; pass allows no usable-with-workarounds persona. aborted is accepted with any findings.\nPackage hscaffold.model.module.qa.verdict.exception\n  verdict_exceptions.py: SEInvalidVerdictException (base), SEVerdictInvalidCounts, SEVerdictInvalidPersonaVerdicts, SEVerdictInvalidReleaseStatus, SEVerdictInvalidRunId, SEVerdictStatusMismatch\n  run_verdict_exceptions.py: SEInvalidRunVerdictException (base), SERunVerdictDegradedPass, SERunVerdictInvalidCost, SERunVerdictInvalidCoverage, SERunVerdictInvalidDegraded, SERunVerdictInvalidProvisional, SERunVerdictInvalidRunKey, SERunVerdictInvalidScriptResults, SERunVerdictNoFinding, SERunVerdictRunKeyMismatch\n\nModule hscaffold.model.module.qa.verdict.verdict: class RunVerdict(VerdictModel)\n  RUN_KEY_PATTERN: ClassVar[str] = r\"^[0-9a-f]{12}$\"\n  run_key: str                                   equal to the key of run_id, else SERunVerdictRunKeyMismatch\n  script_results: List[ScriptResult]             may be empty\n  provisional: List[str] = []                    each a key of persona_verdicts, else SERunVerdictInvalidProvisional\n  degraded: bool                                 a bool only; true with pass raises SERunVerdictDegradedPass\n  coverage: VerdictCoverage\n  cost: Optional[Dict[str, Dict[str, int]]] = None   tokens by stage, then by model, each at least 0\n  Not degraded, pass-with-findings with no usable-with-workarounds persona raises SERunVerdictNoFinding.",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "Bug report model",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K10"
    ],
    "files": [
      "src/hscaffold/model/module/qa/bug/__init__.py",
      "src/hscaffold/model/module/qa/bug/bug.py",
      "src/hscaffold/model/module/qa/bug/enums.py",
      "src/hscaffold/model/module/qa/bug/exception/__init__.py",
      "src/hscaffold/model/module/qa/bug/exception/bug_report_exceptions.py",
      "src/hscaffold/model/module/qa/bug/occurrence/__init__.py",
      "src/hscaffold/model/module/qa/bug/occurrence/occurrence.py",
      "src/hscaffold/model/module/qa/bug/occurrence/exception/__init__.py",
      "src/hscaffold/model/module/qa/bug/occurrence/exception/bug_occurrence_exceptions.py"
    ],
    "brief": "Write the bug report model, its occurrences, its enum and its exceptions. Computing a fingerprint is T8.06's: the model checks its form and its prefix only.\n\nRead: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md (E-F8-04), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md (UC-F8-04), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37), docs/specs/06-decisions/technical/d38-kebab-case-data-names.md (D38: the fingerprint is joined with a dash, as its example shows), and AGENT.md (Pydantic models, Exceptions, Messages). Example to follow: src/hscaffold/model/module/spec/check/finding/ with its exception package.\n\nEvery field has a Field(description=...) and a @field_validator(mode=\"before\") named validate_<field>, without @classmethod, that calls a helper of QaModel and raises the field's own exception when it gets None back. The credential search is a @model_validator(mode=\"before\") on the raw data; the rules by kind are in a @model_validator(mode=\"after\"), which takes the ValidationInfo for the known IDs.\n\nCREDENTIAL_PATTERNS covers: an Authorization or Proxy-Authorization header; Bearer followed by at least 16 token characters; a Cookie or Set-Cookie header with a name=value pair; a JSON web token (three dotted parts, the first starting eyJ); the known prefixes ghp_, gho_, ghu_, ghs_, ghr_, github_pat_, glpat-, xox?-, sk- and AKIA followed by a long value; and token=, access-token=, api-key= or session-id= followed by at least 8 characters. A sentence that only uses the words token, cookie, basic or authorisation passes. No message ever quotes a value found by this search.\n\nThe field date is annotated datetime.date with `import datetime`, so that its name does not hide its type. Models never log. Each exception/__init__.py re-exports every exception in a sorted __all__.\n\nInterface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str] (a relative path with / or an http(s) address); _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {\"known-ids\": [...]}, empty without a context. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), SPEC_ID_PATTERN, NAME_PATTERN (no space), KNOWN_IDS = \"known-ids\". Shared enums of hscaffold.model.module.qa.enums: FindingKind (bug, usability-issue, ambiguity, test-defect, not-yet-delivered), Impact (low, medium, high), Severity (S1 to S4).\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.bug.enums: BugState (StrEnum, @unique): NEW=\"new\", REPORTED=\"reported\", PASSING_ONCE=\"passing-once\", CLOSE_PROPOSED=\"close-proposed\", CLOSED=\"closed\", REOPENED=\"reopened\", WONT_FIX=\"wont-fix\", DUPLICATE=\"duplicate\"\n\nModule hscaffold.model.module.qa.bug.occurrence.occurrence: class BugOccurrence(QaModel)\n  run: str (NAME_PATTERN); build: str (NAME_PATTERN); date: datetime.date (an ISO YYYY-MM-DD string or a date, never a datetime)\nPackage hscaffold.model.module.qa.bug.occurrence.exception: SEInvalidBugOccurrenceException (base), SEBugOccurrenceInvalidBuild, SEBugOccurrenceInvalidDate, SEBugOccurrenceInvalidRun\n\nModule hscaffold.model.module.qa.bug.bug: class BugReport(QaModel)\n  FINGERPRINT_PATTERN: ClassVar[str] = r\"^(bug|ux|amb|td)-[0-9a-f]{16}$\"\n  QUOTE_WORDS_MAX: ClassVar[int] = 25\n  EVERY_PERSONA: ClassVar[str] = \"*\"\n  CREDENTIAL_PATTERNS: ClassVar[Tuple[str, ...]]   what a token, a cookie or an authorisation header looks like\n  fingerprint: str; kind: FindingKind; severity: Optional[Severity] = None; impact: Optional[Impact] = None\n  persona: str (SLUG_PATTERN or *); spec_refs: List[str] = []; quote: Optional[str] = None (at most 25 words)\n  expected: str; actual: str; steps: List[str] (at least one); script: Optional[str] = None (relative path with /)\n  scenario: str (NAME_PATTERN); rule_refs: List[str] (at least one); evidence: List[str] (links, may be empty)\n  intermittent: bool = False (a bool only); occurrences: List[BugOccurrence] (at least one)\n  remote: Optional[str] = None; replay: str; state: BugState\n  Before the fields, every string of the raw data, nested ones included, is searched for CREDENTIAL_PATTERNS: SEBugReportCredential names the top-level key and never the value.\n  After the fields: a bug has severity, spec-refs, quote and script; a usability issue has impact; the prefix of the fingerprint is bug for bug, ux for usability-issue, amb for ambiguity, td for test-defect and any of the four for not-yet-delivered; replay contains the fingerprint; for a bug only, every spec-refs ID is among the known IDs of the context.\nPackage hscaffold.model.module.qa.bug.exception: SEInvalidBugReportException (base), SEBugReportCredential, SEBugReportFingerprintMismatch, SEBugReportInvalidActual, SEBugReportInvalidEvidence, SEBugReportInvalidExpected, SEBugReportInvalidFingerprint, SEBugReportInvalidImpact, SEBugReportInvalidIntermittent, SEBugReportInvalidKind, SEBugReportInvalidOccurrences, SEBugReportInvalidPersona, SEBugReportInvalidQuote (empty or too long), SEBugReportInvalidRemote, SEBugReportInvalidReplay, SEBugReportInvalidRuleRefs, SEBugReportInvalidScenario, SEBugReportInvalidScript, SEBugReportInvalidSeverity, SEBugReportInvalidSpecRefs, SEBugReportInvalidState, SEBugReportInvalidSteps, SEBugReportNoImpact, SEBugReportNoQuote, SEBugReportNoScript, SEBugReportNoSeverity, SEBugReportNoSpecRefs, SEBugReportReplayMismatch, SEBugReportUnknownSpecRef",
    "done_when": "`uv run pytest tests/model/module/qa/bug -n 2`, `uv run mypy src`, `uv run ruff check src/hscaffold/model/module/qa/bug` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str] (a relative path with / or an http(s) address); _count(value, count_min=0) -> Optional[int]; _member(value, kind: Type[EnumT]) -> Optional[EnumT]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {\"known-ids\": [...]}, empty without a context. Its ClassVars: SLUG_PATTERN (lower-case kebab-case), SPEC_ID_PATTERN, NAME_PATTERN (no space), KNOWN_IDS = \"known-ids\". Shared enums of hscaffold.model.module.qa.enums: FindingKind (bug, usability-issue, ambiguity, test-defect, not-yet-delivered), Impact (low, medium, high), Severity (S1 to S4).\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.bug.enums: BugState (StrEnum, @unique): NEW=\"new\", REPORTED=\"reported\", PASSING_ONCE=\"passing-once\", CLOSE_PROPOSED=\"close-proposed\", CLOSED=\"closed\", REOPENED=\"reopened\", WONT_FIX=\"wont-fix\", DUPLICATE=\"duplicate\"\n\nModule hscaffold.model.module.qa.bug.occurrence.occurrence: class BugOccurrence(QaModel)\n  run: str (NAME_PATTERN); build: str (NAME_PATTERN); date: datetime.date (an ISO YYYY-MM-DD string or a date, never a datetime)\nPackage hscaffold.model.module.qa.bug.occurrence.exception: SEInvalidBugOccurrenceException (base), SEBugOccurrenceInvalidBuild, SEBugOccurrenceInvalidDate, SEBugOccurrenceInvalidRun\n\nModule hscaffold.model.module.qa.bug.bug: class BugReport(QaModel)\n  FINGERPRINT_PATTERN: ClassVar[str] = r\"^(bug|ux|amb|td)-[0-9a-f]{16}$\"\n  QUOTE_WORDS_MAX: ClassVar[int] = 25\n  EVERY_PERSONA: ClassVar[str] = \"*\"\n  CREDENTIAL_PATTERNS: ClassVar[Tuple[str, ...]]   what a token, a cookie or an authorisation header looks like\n  fingerprint: str; kind: FindingKind; severity: Optional[Severity] = None; impact: Optional[Impact] = None\n  persona: str (SLUG_PATTERN or *); spec_refs: List[str] = []; quote: Optional[str] = None (at most 25 words)\n  expected: str; actual: str; steps: List[str] (at least one); script: Optional[str] = None (relative path with /)\n  scenario: str (NAME_PATTERN); rule_refs: List[str] (at least one); evidence: List[str] (links, may be empty)\n  intermittent: bool = False (a bool only); occurrences: List[BugOccurrence] (at least one)\n  remote: Optional[str] = None; replay: str; state: BugState\n  Before the fields, every string of the raw data, nested ones included, is searched for CREDENTIAL_PATTERNS: SEBugReportCredential names the top-level key and never the value.\n  After the fields: a bug has severity, spec-refs, quote and script; a usability issue has impact; the prefix of the fingerprint is bug for bug, ux for usability-issue, amb for ambiguity, td for test-defect and any of the four for not-yet-delivered; replay contains the fingerprint; for a bug only, every spec-refs ID is among the known IDs of the context.\nPackage hscaffold.model.module.qa.bug.exception: SEInvalidBugReportException (base), SEBugReportCredential, SEBugReportFingerprintMismatch, SEBugReportInvalidActual, SEBugReportInvalidEvidence, SEBugReportInvalidExpected, SEBugReportInvalidFingerprint, SEBugReportInvalidImpact, SEBugReportInvalidIntermittent, SEBugReportInvalidKind, SEBugReportInvalidOccurrences, SEBugReportInvalidPersona, SEBugReportInvalidQuote (empty or too long), SEBugReportInvalidRemote, SEBugReportInvalidReplay, SEBugReportInvalidRuleRefs, SEBugReportInvalidScenario, SEBugReportInvalidScript, SEBugReportInvalidSeverity, SEBugReportInvalidSpecRefs, SEBugReportInvalidState, SEBugReportInvalidSteps, SEBugReportNoImpact, SEBugReportNoQuote, SEBugReportNoScript, SEBugReportNoSeverity, SEBugReportNoSpecRefs, SEBugReportReplayMismatch, SEBugReportUnknownSpecRef",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "Release manifest and release event models",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K10"
    ],
    "files": [
      "src/hscaffold/model/module/qa/release/manifest/__init__.py",
      "src/hscaffold/model/module/qa/release/manifest/manifest.py",
      "src/hscaffold/model/module/qa/release/manifest/exception/__init__.py",
      "src/hscaffold/model/module/qa/release/manifest/exception/release_manifest_exceptions.py",
      "src/hscaffold/model/module/qa/release/event/__init__.py",
      "src/hscaffold/model/module/qa/release/event/event.py",
      "src/hscaffold/model/module/qa/release/event/exception/__init__.py",
      "src/hscaffold/model/module/qa/release/event/exception/release_event_exceptions.py"
    ],
    "brief": "Write the two release contracts the fleet receives: the manifest, which lists the specification IDs a build delivers, and the event that announces the build.\n\nRead: docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md (row T8.01), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md (UC-F8-02, the manifest), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md (UC-F8-03, the event and the run key), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37), and AGENT.md (Pydantic models, Exceptions, Messages). Example to follow: src/hscaffold/model/module/spec/check/finding/ with its exception package.\n\nThe package hscaffold.model.module.qa.release already exists: do not change its __init__.py. Every field has a Field(description=...) and a @field_validator(mode=\"before\") named validate_<field>, without @classmethod, that calls a helper of QaModel and raises the field's own exception when it gets None back. The overlap of delivers and later is checked in a @model_validator(mode=\"after\"), and the known IDs through the ValidationInfo. Models never log. Each exception/__init__.py re-exports every exception in a sorted __all__.\n\nInterface (the tests and the code meet on it): Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {\"known-ids\": [...]}, empty without a context. Its ClassVars: SPEC_ID_PATTERN, NAME_PATTERN (no space), URL_PATTERN (an http or https address without user information), KNOWN_IDS = \"known-ids\".\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.release.manifest.manifest: class ReleaseManifest(QaModel)\n  CHECKSUM_PATTERN: ClassVar[str] = r\"^[0-9a-f]{64}$\"\n  release: str (NAME_PATTERN); build: str (an image digest or another build identifier, NAME_PATTERN)\n  spec_checksum: str (the SHA-256 of the specification export, CHECKSUM_PATTERN)\n  delivers: List[str]             the specification IDs the build delivers, at least one, no duplicate, in the order of the file\n  later: Dict[str, str] = {}      a specification ID to the later release that delivers it\nPackage hscaffold.model.module.qa.release.manifest.exception: SEInvalidReleaseManifestException (base), SEReleaseManifestInvalidBuild, SEReleaseManifestInvalidDelivers, SEReleaseManifestInvalidLater, SEReleaseManifestInvalidRelease, SEReleaseManifestInvalidSpecChecksum, SEReleaseManifestOverlap (an ID both in delivers and in later), SEReleaseManifestUnknownSpecId (an ID of delivers or later absent from the known IDs of the context, named in the message)\n\nModule hscaffold.model.module.qa.release.event.event: class ReleaseEvent(QaModel)\n  release: str (NAME_PATTERN); build: str (NAME_PATTERN); manifest: str (the relative path, with /, of the release manifest)\n  target: Optional[str] = None    the public address of the test environment, URL_PATTERN\nPackage hscaffold.model.module.qa.release.event.exception: SEInvalidReleaseEventException (base), SEReleaseEventInvalidBuild, SEReleaseEventInvalidManifest, SEReleaseEventInvalidRelease, SEReleaseEventInvalidTarget (its message never quotes the value, which may hold a password)",
    "done_when": "`uv run pytest tests/model/module/qa/release/manifest tests/model/module/qa/release/event -n 2`, `uv run mypy src`, `uv run ruff check src/hscaffold/model/module/qa/release` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Base: hscaffold.model.module.qa.model.QaModel(BaseModel): extra keys forbidden, frozen, defaults validated, keys read and written in kebab-case and also read by field name. Its static helpers return None for a refused value: _text(value) -> Optional[str]; _matching(value, pattern) -> Optional[str]; _texts(value, count_min=1) -> Optional[List[str]]; _spec_ids(value, count_min=1) -> Optional[List[str]]; _path(value) -> Optional[str]; _link(value) -> Optional[str]; and _unknown_ids(spec_ids: Sequence[str], info: ValidationInfo) -> List[str], the IDs absent from the validation context {\"known-ids\": [...]}, empty without a context. Its ClassVars: SPEC_ID_PATTERN, NAME_PATTERN (no space), URL_PATTERN (an http or https address without user information), KNOWN_IDS = \"known-ids\".\nRule of every model: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception; None for an optional field gives its default; the message of an exception names the kebab-case key. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.release.manifest.manifest: class ReleaseManifest(QaModel)\n  CHECKSUM_PATTERN: ClassVar[str] = r\"^[0-9a-f]{64}$\"\n  release: str (NAME_PATTERN); build: str (an image digest or another build identifier, NAME_PATTERN)\n  spec_checksum: str (the SHA-256 of the specification export, CHECKSUM_PATTERN)\n  delivers: List[str]             the specification IDs the build delivers, at least one, no duplicate, in the order of the file\n  later: Dict[str, str] = {}      a specification ID to the later release that delivers it\nPackage hscaffold.model.module.qa.release.manifest.exception: SEInvalidReleaseManifestException (base), SEReleaseManifestInvalidBuild, SEReleaseManifestInvalidDelivers, SEReleaseManifestInvalidLater, SEReleaseManifestInvalidRelease, SEReleaseManifestInvalidSpecChecksum, SEReleaseManifestOverlap (an ID both in delivers and in later), SEReleaseManifestUnknownSpecId (an ID of delivers or later absent from the known IDs of the context, named in the message)\n\nModule hscaffold.model.module.qa.release.event.event: class ReleaseEvent(QaModel)\n  release: str (NAME_PATTERN); build: str (NAME_PATTERN); manifest: str (the relative path, with /, of the release manifest)\n  target: Optional[str] = None    the public address of the test environment, URL_PATTERN\nPackage hscaffold.model.module.qa.release.event.exception: SEInvalidReleaseEventException (base), SEReleaseEventInvalidBuild, SEReleaseEventInvalidManifest, SEReleaseEventInvalidRelease, SEReleaseEventInvalidTarget (its message never quotes the value, which may hold a password)",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "Release verdict model",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K13"
    ],
    "files": [
      "src/hscaffold/model/module/qa/release/verdict/__init__.py",
      "src/hscaffold/model/module/qa/release/verdict/verdict.py",
      "src/hscaffold/model/module/qa/release/verdict/exception/__init__.py",
      "src/hscaffold/model/module/qa/release/verdict/exception/release_verdict_exceptions.py"
    ],
    "brief": "Write the release verdict, the small event the fleet sends to the release pipeline: the status, the persona verdicts, the counts and a link to the report. It adds one field to VerdictModel, which already holds the others and their agreement.\n\nRead: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03, Relations), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md (UC-F8-04), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37), and AGENT.md (Pydantic models, Exceptions, Messages). Read src/hscaffold/model/module/qa/verdict/model.py and verdict.py first and write this model the same way.\n\nThe package hscaffold.model.module.qa.release already exists: do not change its __init__.py. The field has a Field(description=...) and a @field_validator(mode=\"before\") named validate_report, without @classmethod. Models never log. exception/__init__.py re-exports both exceptions in a sorted __all__.\n\nInterface (the tests and the code meet on it): Base: hscaffold.model.module.qa.verdict.model.VerdictModel(QaModel), with the fields run_id: str (<release>-<12 hex characters>-a<attempt>), persona_verdicts: Dict[str, PersonaVerdict], release_status: ReleaseStatus, counts: Dict[FindingKind, Dict[str, int]] (inner keys S1 to S4 for bug, low, medium, high for usability-issue, unrated for the others), and the exceptions of hscaffold.model.module.qa.verdict.exception: SEInvalidVerdictException, SEVerdictInvalidCounts, SEVerdictInvalidPersonaVerdicts, SEVerdictInvalidReleaseStatus, SEVerdictInvalidRunId, SEVerdictStatusMismatch (an S1 bug or a not-usable persona without blocked or aborted, blocked without either, pass with a usable-with-workarounds persona). QaModel, its base, forbids extra keys, is frozen, reads and writes kebab-case keys, and offers the static helper _link(value) -> Optional[str] (a relative path with / or an http(s) address, None for a refused value).\nRule: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.release.verdict.verdict: class ReleaseVerdict(VerdictModel)\n  report: str    the link to the report\nPackage hscaffold.model.module.qa.release.verdict.exception: SEInvalidReleaseVerdictException (base), SEReleaseVerdictInvalidReport",
    "done_when": "`uv run pytest tests/model/module/qa/release/verdict -n 2`, `uv run mypy src`, `uv run ruff check src/hscaffold/model/module/qa/release/verdict` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Base: hscaffold.model.module.qa.verdict.model.VerdictModel(QaModel), with the fields run_id: str (<release>-<12 hex characters>-a<attempt>), persona_verdicts: Dict[str, PersonaVerdict], release_status: ReleaseStatus, counts: Dict[FindingKind, Dict[str, int]] (inner keys S1 to S4 for bug, low, medium, high for usability-issue, unrated for the others), and the exceptions of hscaffold.model.module.qa.verdict.exception: SEInvalidVerdictException, SEVerdictInvalidCounts, SEVerdictInvalidPersonaVerdicts, SEVerdictInvalidReleaseStatus, SEVerdictInvalidRunId, SEVerdictStatusMismatch (an S1 bug or a not-usable persona without blocked or aborted, blocked without either, pass with a usable-with-workarounds persona). QaModel, its base, forbids extra keys, is frozen, reads and writes kebab-case keys, and offers the static helper _link(value) -> Optional[str] (a relative path with / or an http(s) address, None for a refused value).\nRule: a missing required key raises pydantic.ValidationError located at the kebab-case key; None or a bad value for a required field raises the field's exception. Every exception takes (cause, action) and its base derives from hscaffold.core.exception.SEInvalidModelException.\n\nModule hscaffold.model.module.qa.release.verdict.verdict: class ReleaseVerdict(VerdictModel)\n  report: str    the link to the report\nPackage hscaffold.model.module.qa.release.verdict.exception: SEInvalidReleaseVerdictException (base), SEReleaseVerdictInvalidReport",
    "wave": 4
  },
  {
    "id": "K17",
    "title": "Contract reader and its errors",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K11",
      "K12",
      "K14",
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/qa/contract/__init__.py",
      "src/hscaffold/module/qa/contract/contract.py",
      "src/hscaffold/module/qa/exception/__init__.py",
      "src/hscaffold/module/qa/exception/qa_errors.py"
    ],
    "brief": "Write FleetContract, the one class that gives the schema, the example and the model of a fleet contract and reads a project's file into that model, and the errors of the QA module.\n\nRead: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md (E-F8-01: YAML, the field named), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03: JSON), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md (UC-F8-02, error flows), docs/specs/03-technical/repository-layout.md (the layers), docs/specs/05-non-functional/platforms.md (Platforms), and AGENT.md (one class and one file per entity, Loggers, Logging, Messages, Exceptions). Examples to follow: src/hscaffold/module/spec/exception/spec_errors.py for the errors, src/hscaffold/module/rule/hook/set/set.py for a class that reads YAML.\n\nThe module layer imports the models, never the other way round. The class stores its own logger: self.logger = logger if logger else getLogger(__name__). Log at ERROR just before each raise, at INFO what was read, at DEBUG the steps, with lazy arguments, and never a value of the data. Keep the cause of each error (from error). For a pydantic.ValidationError, name the locations and the messages of error.errors(), never the input: a bug report may hold a credential. Open files with encoding=\"utf-8\". The schemas and examples are written by the next tasks: schema() and example() read them from the folder, and the tests give a folder of their own.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.qa.exception, file qa_errors.py\n  class SEQaError(hscaffold.core.exception.SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SEQaContractInvalid(SEQaError): EXIT_CODE = ExitCode.FAILURE       data that the model of its contract refuses\n  class SEQaContractUnreadable(SEQaError): EXIT_CODE = ExitCode.FAILURE    a file that is missing, cannot be read or parsed, or a schema or example that is no object\n  Each takes (cause, action).\n\nModule hscaffold.module.qa.contract.contract: class FleetContract\n  SCHEMA_FOLDER: ClassVar[str] = \"schema\"; EXAMPLE_FOLDER: ClassVar[str] = \"example\"; SUFFIX: ClassVar[str] = \".json\"\n  MODELS: ClassVar[Dict[ContractName, Type[QaModel]]]: persona -> QaPersona, scenario -> QaScenario, verdict -> RunVerdict, bug-report -> BugReport, release-manifest -> ReleaseManifest, release-event -> ReleaseEvent, release-verdict -> ReleaseVerdict\n  __init__(self, name: ContractName, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None    folder defaults to the folder of the module\n  property model -> Type[QaModel]\n  schema(self) -> Dict[str, JsonValue]      raises SEQaContractUnreadable\n  example(self) -> Dict[str, JsonValue]     raises SEQaContractUnreadable\n  load(self, data: JsonValue, source: str, known_ids: Optional[Sequence[str]] = None) -> QaModel\n      validates with the context {\"known-ids\": list(known_ids)} when known_ids is given; raises SEQaContractInvalid from the model's exception or from pydantic.ValidationError; the message names the source and each refused field (kebab-case), and never quotes a value taken from a pydantic.ValidationError\n  read(self, path: Path, known_ids: Optional[Sequence[str]] = None) -> QaModel\n      a .json file is read as JSON, any other as YAML (yaml.safe_load), in UTF-8; raises SEQaContractUnreadable or SEQaContractInvalid\n\nThe models: hscaffold.model.module.qa.persona.persona.QaPersona, hscaffold.model.module.qa.scenario.scenario.QaScenario, hscaffold.model.module.qa.verdict.verdict.RunVerdict, hscaffold.model.module.qa.bug.bug.BugReport, hscaffold.model.module.qa.release.manifest.manifest.ReleaseManifest, hscaffold.model.module.qa.release.event.event.ReleaseEvent, hscaffold.model.module.qa.release.verdict.verdict.ReleaseVerdict, all subclasses of hscaffold.model.module.qa.model.QaModel; hscaffold.model.module.qa.enums.ContractName names them. Required keys: persona: id, spec-name, spec-refs, kind, surfaces, skill, status. Release manifest: release, build, spec-checksum (64 hex characters), delivers. Scenario: id, title, kind, persona, release, spec-refs, rule-refs, fixtures, surface, given, when, then (each line ends with its citation in brackets), oracle, severity-if-failed, status. Bug report: fingerprint, kind, persona, expected, actual, steps, scenario, rule-refs, evidence, occurrences (run, build, date), replay, state, and severity, spec-refs, quote, script for a bug.",
    "done_when": "`uv run pytest tests/module/qa -n 2`, `uv run mypy src`, `uv run ruff check src/hscaffold/module/qa` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Package hscaffold.module.qa.exception, file qa_errors.py\n  class SEQaError(hscaffold.core.exception.SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SEQaContractInvalid(SEQaError): EXIT_CODE = ExitCode.FAILURE       data that the model of its contract refuses\n  class SEQaContractUnreadable(SEQaError): EXIT_CODE = ExitCode.FAILURE    a file that is missing, cannot be read or parsed, or a schema or example that is no object\n  Each takes (cause, action).\n\nModule hscaffold.module.qa.contract.contract: class FleetContract\n  SCHEMA_FOLDER: ClassVar[str] = \"schema\"; EXAMPLE_FOLDER: ClassVar[str] = \"example\"; SUFFIX: ClassVar[str] = \".json\"\n  MODELS: ClassVar[Dict[ContractName, Type[QaModel]]]: persona -> QaPersona, scenario -> QaScenario, verdict -> RunVerdict, bug-report -> BugReport, release-manifest -> ReleaseManifest, release-event -> ReleaseEvent, release-verdict -> ReleaseVerdict\n  __init__(self, name: ContractName, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None    folder defaults to the folder of the module\n  property model -> Type[QaModel]\n  schema(self) -> Dict[str, JsonValue]      raises SEQaContractUnreadable\n  example(self) -> Dict[str, JsonValue]     raises SEQaContractUnreadable\n  load(self, data: JsonValue, source: str, known_ids: Optional[Sequence[str]] = None) -> QaModel\n      validates with the context {\"known-ids\": list(known_ids)} when known_ids is given; raises SEQaContractInvalid from the model's exception or from pydantic.ValidationError; the message names the source and each refused field (kebab-case), and never quotes a value taken from a pydantic.ValidationError\n  read(self, path: Path, known_ids: Optional[Sequence[str]] = None) -> QaModel\n      a .json file is read as JSON, any other as YAML (yaml.safe_load), in UTF-8; raises SEQaContractUnreadable or SEQaContractInvalid\n\nThe models: hscaffold.model.module.qa.persona.persona.QaPersona, hscaffold.model.module.qa.scenario.scenario.QaScenario, hscaffold.model.module.qa.verdict.verdict.RunVerdict, hscaffold.model.module.qa.bug.bug.BugReport, hscaffold.model.module.qa.release.manifest.manifest.ReleaseManifest, hscaffold.model.module.qa.release.event.event.ReleaseEvent, hscaffold.model.module.qa.release.verdict.verdict.ReleaseVerdict, all subclasses of hscaffold.model.module.qa.model.QaModel; hscaffold.model.module.qa.enums.ContractName names them. Required keys: persona: id, spec-name, spec-refs, kind, surfaces, skill, status. Release manifest: release, build, spec-checksum (64 hex characters), delivers. Scenario: id, title, kind, persona, release, spec-refs, rule-refs, fixtures, surface, given, when, then (each line ends with its citation in brackets), oracle, severity-if-failed, status. Bug report: fingerprint, kind, persona, expected, actual, steps, scenario, rule-refs, evidence, occurrences (run, build, date), replay, state, and severity, spec-refs, quote, script for a bug.",
    "wave": 5
  },
  {
    "id": "K21",
    "title": "README of the QA models",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K12",
      "K14",
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/model/module/qa/README.md",
      "src/hscaffold/model/module/qa/.graphify/"
    ],
    "brief": "Write the README of the new package src/hscaffold/model/module/qa/ and draw its graph. Use the readme skill (.claude/skills/readme/) and docs/harness/rules/tkt-29.md (TKT-29) for the shape, and src/hscaffold/model/module/spec/README.md as the nearest example.\n\nRead the code first, every model, enum and exception package of the folder. Then docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md (E-F8-01), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md (E-F8-02), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md (E-F8-04), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md (D37) and docs/specs/03-technical/repository-layout.md.\n\nSay: what each model is and which page specifies it; what each one refuses and why it matters to a team (a table of rules, each with its exception); the base QaModel, its kebab-case keys and the known-ids validation context, with who gives it (T8.02 and T8.03); VerdictModel, shared by the run verdict and the release verdict; what the models leave to later tickets (the fingerprint to T8.06, the verdict computation to T8.05). A Mermaid class or flow diagram shows the models and their links. Give the command that runs their tests: `uv run pytest tests/model/module/qa -n 2`.\n\nKeep every link relative and working, in plain British English with no em dash. Draw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/qa`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/qa` prints nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K18",
    "title": "Schemas and examples of the persona, the scenario and the bug report",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/qa/contract/schema/persona.json",
      "src/hscaffold/module/qa/contract/schema/scenario.json",
      "src/hscaffold/module/qa/contract/schema/bug-report.json",
      "src/hscaffold/module/qa/contract/example/persona.json",
      "src/hscaffold/module/qa/contract/example/scenario.json",
      "src/hscaffold/module/qa/contract/example/bug-report.json"
    ],
    "brief": "Write by hand the JSON Schema file and the example of three contracts. This task writes JSON only.\n\nRead: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md (E-F8-01), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md (E-F8-02), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md (E-F8-04), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), then the models src/hscaffold/model/module/qa/persona/persona.py, src/hscaffold/model/module/qa/scenario/scenario.py and src/hscaffold/model/module/qa/bug/bug.py with their enums, and tests/contract/qa/checker.py for the keywords a schema may use.\n\nEach schema says what its model says, as far as a schema can: the same keys and required keys, the patterns of the model, the enum values, at least one item where the model asks for one, unique specification IDs. An optional key accepts null where the model does. Nested objects are in $defs. The rules across keys use allOf with if and then: for the scenario, judge needs the kind ux and accepted needs a script, and each then line ends with its citation; for the bug report, a bug needs severity, spec-refs, quote and script, a usability issue needs impact, and the quote has at most 25 words (a pattern).\n\nThe examples use the values the entity pages give: the field technician, the scenario SC-1.4-TECH-0042 and the bug bug-5c0d2f19a7e3b641. They tell one story: the persona is the one of the scenario, and the bug comes from that scenario and cites UC-A1-04. Write every optional key that has an example on the page. Paths are relative with /, and no example holds a secret. The persona and the scenario are YAML files in a project, and JSON is valid YAML: the shipped examples are JSON because YAML files live only in src/hscaffold/conf/.\n\nInterface (the tests and the code meet on it): Read by the tests: hscaffold.model.module.qa.enums.ContractName (StrEnum): BUG_REPORT=\"bug-report\", PERSONA=\"persona\", RELEASE_EVENT=\"release-event\", RELEASE_MANIFEST=\"release-manifest\", RELEASE_VERDICT=\"release-verdict\", SCENARIO=\"scenario\", VERDICT=\"verdict\".\nhscaffold.module.qa.contract.contract.FleetContract(name: ContractName, folder: Optional[Path] = None, logger: Optional[Logger] = None): property model -> Type[QaModel]; schema() -> Dict[str, JsonValue]; example() -> Dict[str, JsonValue]; load(data: JsonValue, source: str, known_ids: Optional[Sequence[str]] = None) -> QaModel; raises SEQaContractInvalid (hscaffold.module.qa.exception) for data the model refuses.\n\nFiles, one pair per contract, UTF-8, two-space indentation, one final newline:\n  src/hscaffold/module/qa/contract/schema/<contract name>.json\n  src/hscaffold/module/qa/contract/example/<contract name>.json\nEvery schema: \"$schema\": \"https://json-schema.org/draft/2020-12/schema\", \"title\", \"description\", \"type\": \"object\", \"additionalProperties\": false, \"required\" (the required keys of the model) and \"properties\" (every key of the model, kebab-case, each with a description).\n\nModule tests.contract.qa.checker: class SchemaChecker\n  KEYWORDS: ClassVar[FrozenSet[str]]: $schema, $id, $defs, $ref (local, #/$defs/<name>), title, description, type (a name or a list of names), enum, const, pattern (searched), minLength, minimum, minItems, maxItems, uniqueItems, items, properties, propertyNames, required, additionalProperties (a boolean or a schema), allOf, anyOf, not, if, then\n  __init__(self, schema: Dict[str, JsonValue]) -> None\n  unsupported(self) -> List[str]                      the JSON pointers of the keywords of the schema outside KEYWORDS\n  problems(self, instance: JsonValue) -> List[str]    one \"<JSON pointer of the value>: <what is wrong>\" per problem, empty when the instance is valid; a missing key is named in the text",
    "done_when": "`uv run pytest tests/contract/qa -n 2 -k \"persona or scenario or bug\"` passes, every selected test included, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Read by the tests: hscaffold.model.module.qa.enums.ContractName (StrEnum): BUG_REPORT=\"bug-report\", PERSONA=\"persona\", RELEASE_EVENT=\"release-event\", RELEASE_MANIFEST=\"release-manifest\", RELEASE_VERDICT=\"release-verdict\", SCENARIO=\"scenario\", VERDICT=\"verdict\".\nhscaffold.module.qa.contract.contract.FleetContract(name: ContractName, folder: Optional[Path] = None, logger: Optional[Logger] = None): property model -> Type[QaModel]; schema() -> Dict[str, JsonValue]; example() -> Dict[str, JsonValue]; load(data: JsonValue, source: str, known_ids: Optional[Sequence[str]] = None) -> QaModel; raises SEQaContractInvalid (hscaffold.module.qa.exception) for data the model refuses.\n\nFiles, one pair per contract, UTF-8, two-space indentation, one final newline:\n  src/hscaffold/module/qa/contract/schema/<contract name>.json\n  src/hscaffold/module/qa/contract/example/<contract name>.json\nEvery schema: \"$schema\": \"https://json-schema.org/draft/2020-12/schema\", \"title\", \"description\", \"type\": \"object\", \"additionalProperties\": false, \"required\" (the required keys of the model) and \"properties\" (every key of the model, kebab-case, each with a description).\n\nModule tests.contract.qa.checker: class SchemaChecker\n  KEYWORDS: ClassVar[FrozenSet[str]]: $schema, $id, $defs, $ref (local, #/$defs/<name>), title, description, type (a name or a list of names), enum, const, pattern (searched), minLength, minimum, minItems, maxItems, uniqueItems, items, properties, propertyNames, required, additionalProperties (a boolean or a schema), allOf, anyOf, not, if, then\n  __init__(self, schema: Dict[str, JsonValue]) -> None\n  unsupported(self) -> List[str]                      the JSON pointers of the keywords of the schema outside KEYWORDS\n  problems(self, instance: JsonValue) -> List[str]    one \"<JSON pointer of the value>: <what is wrong>\" per problem, empty when the instance is valid; a missing key is named in the text",
    "wave": 6
  },
  {
    "id": "K19",
    "title": "Schemas and examples of the verdicts, the manifest and the event",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/qa/contract/schema/verdict.json",
      "src/hscaffold/module/qa/contract/schema/release-manifest.json",
      "src/hscaffold/module/qa/contract/schema/release-event.json",
      "src/hscaffold/module/qa/contract/schema/release-verdict.json",
      "src/hscaffold/module/qa/contract/example/verdict.json",
      "src/hscaffold/module/qa/contract/example/release-manifest.json",
      "src/hscaffold/module/qa/contract/example/release-event.json",
      "src/hscaffold/module/qa/contract/example/release-verdict.json"
    ],
    "brief": "Write by hand the JSON Schema file and the example of four contracts. This task writes JSON only.\n\nRead: docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md (UC-F8-02, the manifest), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md (UC-F8-03, the event), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md (UC-F8-04), then the models src/hscaffold/model/module/qa/verdict/ (model.py, verdict.py, result/result.py, coverage/coverage.py) and src/hscaffold/model/module/qa/release/ (manifest, event, verdict) with src/hscaffold/model/module/qa/enums.py, and tests/contract/qa/checker.py for the keywords a schema may use.\n\nEach schema says what its model says, as far as a schema can: the same keys and required keys, the patterns of the model, the enum values, at least one delivered ID, unique IDs, counts of at least 0. An optional key accepts null where the model does. Nested objects are in $defs, and maps use propertyNames and additionalProperties. For the verdict, allOf with if and then refuses pass when degraded is true. The agreement of the status with the findings is the model's, and the schema's description says so.\n\nThe examples tell one story, with the values of the entity page: release 1.4, the run 1.4-7c21e0a94b1f-a1, the persona field-technician not-usable, one S1 bug counted, the status blocked, the coverage 22 of 25, and the manifest delivering UC-A1-04. Write every optional key that has an example on the page. The report link and the evidence are relative paths with /, the address is on example.com, and no example holds a secret.\n\nInterface (the tests and the code meet on it): Read by the tests: hscaffold.model.module.qa.enums.ContractName (StrEnum): BUG_REPORT=\"bug-report\", PERSONA=\"persona\", RELEASE_EVENT=\"release-event\", RELEASE_MANIFEST=\"release-manifest\", RELEASE_VERDICT=\"release-verdict\", SCENARIO=\"scenario\", VERDICT=\"verdict\".\nhscaffold.module.qa.contract.contract.FleetContract(name: ContractName, folder: Optional[Path] = None, logger: Optional[Logger] = None): property model -> Type[QaModel]; schema() -> Dict[str, JsonValue]; example() -> Dict[str, JsonValue]; load(data: JsonValue, source: str, known_ids: Optional[Sequence[str]] = None) -> QaModel; raises SEQaContractInvalid (hscaffold.module.qa.exception) for data the model refuses.\n\nFiles, one pair per contract, UTF-8, two-space indentation, one final newline:\n  src/hscaffold/module/qa/contract/schema/<contract name>.json\n  src/hscaffold/module/qa/contract/example/<contract name>.json\nEvery schema: \"$schema\": \"https://json-schema.org/draft/2020-12/schema\", \"title\", \"description\", \"type\": \"object\", \"additionalProperties\": false, \"required\" (the required keys of the model) and \"properties\" (every key of the model, kebab-case, each with a description).\n\nModule tests.contract.qa.checker: class SchemaChecker\n  KEYWORDS: ClassVar[FrozenSet[str]]: $schema, $id, $defs, $ref (local, #/$defs/<name>), title, description, type (a name or a list of names), enum, const, pattern (searched), minLength, minimum, minItems, maxItems, uniqueItems, items, properties, propertyNames, required, additionalProperties (a boolean or a schema), allOf, anyOf, not, if, then\n  __init__(self, schema: Dict[str, JsonValue]) -> None\n  unsupported(self) -> List[str]                      the JSON pointers of the keywords of the schema outside KEYWORDS\n  problems(self, instance: JsonValue) -> List[str]    one \"<JSON pointer of the value>: <what is wrong>\" per problem, empty when the instance is valid; a missing key is named in the text",
    "done_when": "`uv run pytest tests/contract/qa -n 2 -k \"verdict or release\"` passes, every selected test included, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Read by the tests: hscaffold.model.module.qa.enums.ContractName (StrEnum): BUG_REPORT=\"bug-report\", PERSONA=\"persona\", RELEASE_EVENT=\"release-event\", RELEASE_MANIFEST=\"release-manifest\", RELEASE_VERDICT=\"release-verdict\", SCENARIO=\"scenario\", VERDICT=\"verdict\".\nhscaffold.module.qa.contract.contract.FleetContract(name: ContractName, folder: Optional[Path] = None, logger: Optional[Logger] = None): property model -> Type[QaModel]; schema() -> Dict[str, JsonValue]; example() -> Dict[str, JsonValue]; load(data: JsonValue, source: str, known_ids: Optional[Sequence[str]] = None) -> QaModel; raises SEQaContractInvalid (hscaffold.module.qa.exception) for data the model refuses.\n\nFiles, one pair per contract, UTF-8, two-space indentation, one final newline:\n  src/hscaffold/module/qa/contract/schema/<contract name>.json\n  src/hscaffold/module/qa/contract/example/<contract name>.json\nEvery schema: \"$schema\": \"https://json-schema.org/draft/2020-12/schema\", \"title\", \"description\", \"type\": \"object\", \"additionalProperties\": false, \"required\" (the required keys of the model) and \"properties\" (every key of the model, kebab-case, each with a description).\n\nModule tests.contract.qa.checker: class SchemaChecker\n  KEYWORDS: ClassVar[FrozenSet[str]]: $schema, $id, $defs, $ref (local, #/$defs/<name>), title, description, type (a name or a list of names), enum, const, pattern (searched), minLength, minimum, minItems, maxItems, uniqueItems, items, properties, propertyNames, required, additionalProperties (a boolean or a schema), allOf, anyOf, not, if, then\n  __init__(self, schema: Dict[str, JsonValue]) -> None\n  unsupported(self) -> List[str]                      the JSON pointers of the keywords of the schema outside KEYWORDS\n  problems(self, instance: JsonValue) -> List[str]    one \"<JSON pointer of the value>: <what is wrong>\" per problem, empty when the instance is valid; a missing key is named in the text",
    "wave": 6
  },
  {
    "id": "K20",
    "title": "README of the QA module, with the test-environment contract",
    "agent": "doc-writer",
    "depends_on": [
      "K18",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/qa/README.md",
      "src/hscaffold/module/qa/.graphify/"
    ],
    "brief": "Update the README of src/hscaffold/module/qa/ now that the contracts exist, and document there the test-environment contract. Use the readme skill (.claude/skills/readme/) and docs/harness/rules/tkt-29.md (TKT-29) for the shape.\n\nRead the code first: src/hscaffold/module/qa/contract/ (contract.py, schema/, example/) and src/hscaffold/module/qa/exception/. Then docs/specs/00-vision/roadmap/phases/09-p8-qa-persona-fleet.md (row T8.01), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md to e-f8-04-bug-report.md in the same folder (E-F8-01 to E-F8-04), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md (BR-F8-04), docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md (UC-F8-03) and docs/specs/06-decisions/product/d14-qa-fleet-module-built-with-it.md (D14).\n\n1. Say what is built (the contracts, T8.01) and what is still to come (T8.02 to T8.07): correct the status badge, the note, the table of tickets (the models are in model/module/qa/), the structure and the graph's text.\n2. Explain FleetContract: the seven contracts, each with its model, its schema, its example, its file format in a project and its specification; how a file is read and refused, with the field named; the known-ids check. Show one short Python example that runs.\n3. Add a section on the test-environment contract, the interface a product may expose to the fleet. Say first that it is Proposed, optional per project, and documentation only: nothing calls it before T8.04. One table with the five operations of the roadmap row, reset, snapshots, clock, manifest and job control: what each does, what it is given, what it answers, and who may call it (only the engine creates or restores a snapshot, UC-F8-03). The manifest operation answers the release-manifest contract, and the clock takes a date and time with an offset, as the clock of a scenario. Then what a run loses without it: no upgrade test, no clock control, a fresh data set per run, the label degraded and never the status pass. Do not invent an address, a port or an HTTP path: the specifications give none, and T8.04 settles the transport.\n\nKeep every link relative and working, in plain British English with no em dash. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/qa`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/qa` prints nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K22",
    "title": "README of the contract suite",
    "agent": "doc-writer",
    "depends_on": [
      "K18",
      "K19"
    ],
    "files": [
      "tests/contract/README.md",
      "tests/contract/.graphify/"
    ],
    "brief": "Add the QA fleet contracts to the README of tests/contract/ and redraw its graph. Use the readme skill (.claude/skills/readme/) and docs/harness/rules/tkt-29.md (TKT-29) for the shape. Keep what the page says of the other suites, the GitLab issues suite of T4.11 included: start from the page as it is once T4.11 is merged.\n\nRead tests/contract/qa/ first, then docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-01-qa-persona.md (E-F8-01), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-02-scenario.md (E-F8-02), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md (E-F8-03), docs/specs/02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md (E-F8-04), docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-03-every-bug-cites-the-specification-it-contradicts.md (BR-F8-03) and docs/specs/05-non-functional/platforms.md (Platforms).\n\nAdd: one sentence in the status note (built by T8.01, qa/); the rows of the specification table; the rules in the business logic list (every example validates against its schema and loads into its model, a file that breaks its schema fails, a schema uses only the keywords the checker knows); a short part on how it works, with SchemaChecker, the three test files and why no JSON Schema library is used (none is a dependency of the repository); the folder in the structure tree; the command `uv run pytest tests/contract/qa -n 2`, with no network, on Windows, macOS and Linux; and the links of the related documentation.\n\nKeep every link relative and working, in plain British English with no em dash. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder tests/contract`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder tests/contract` prints nothing, and `uv run pytest tests/contract -n 2` passes.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
