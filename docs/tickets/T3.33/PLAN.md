# 🎫 T3.33: Wording rules and measurable quality words

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F4-08](../../specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md)
- [📏 BR-F4-09](../../specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md)
- [📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)
- [🗃️ E-F4-06 Clarification question](../../specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.33 delivers the wording check (SHALL or MUST, a scenario, TBD, statement length, vague words) and the measure check (a quality word with no measure and no target) as two SemanticCheck subclasses in src/hscaffold/module/spec/wording/. Both raise clarification questions through T3.32's SpecClarification, so the exit code never changes (BR-F4-08, BR-F4-09, UC-F4-08). Their settings are data, never code: the new section spec-wording of src/hscaffold/conf/app.yaml, validated by a new model, WordingCatalog, in src/hscaffold/model/module/spec/wording/catalog/. A WordingSelection keeps only the checks a list switches on.

The plan has 7 test-writer tasks in wave 1 (model, catalogue reader, statement reader, wording check, measure check, selection, and the behaviour through SpecCheck). Then 6 implementer tasks: model and statement reader in parallel, then the catalogue reader with the shipped data, then the two checks in parallel, then the selection. Last come 3 doc-writer tasks: one for module/spec/wording and the README of module/spec above it, one for model/module/spec/wording and the README of model/module/spec above it, and one for the README of src/hscaffold/conf/, whose app.yaml gains a section.

The plan stays clear of every code file another ticket holds. T3.37 holds SpecsConfig, HarnessConfig, command/spec/spec.py and SpecDocument, so this plan does not add the harness.yaml keys specs.wording and specs.checks, and does not wire the checks into the hscaffold spec check command. T3.37 also holds the READMEs and graphs of module/spec and model/module/spec. TKT-29 and check_plan.py require the README folders above the changed files to be updated by this ticket, so K14 and K15 own them, and under the start rule (TKT-16) the ticket waits for T3.37 to release them. The assumptions record this for the reviewer.

The relayed request ("Yes, claim and plan all 15") was addressed to the coordinator, not to this planner. Nothing was done for it beyond planning T3.33.

## 🧐 Assumptions

- The ticket graph gives T3.33 the prerequisites of the sprint before its own; they are taken as merged on `develop`, T3.32's clarification question among them.
- `specs.wording`, `specs.checks` and the command name `hscaffold spec check` are Proposed in the specifications; the ticket takes them as written, to be confirmed by the owner.
- The default length limit of 60 words and the default vague words ("quickly", "user-friendly", "etc.", "as appropriate") are Proposed in UC-F4-08; they are taken as defaults held as data.
- The roadmap row gives the epic E3.5 as for T3.32; its text is taken from that ticket.
- The ticket graph gives T3.33 the prerequisites of the sprint before its own; they are taken as merged on `develop`, T3.32's clarification question among them.
- `specs.wording`, `specs.checks` and the command name `hscaffold spec check` are Proposed in the specifications; the ticket takes them as written, to be confirmed by the owner.
- The default length limit of 60 words and the default vague words ("quickly", "user-friendly", "etc.", "as appropriate") are Proposed in UC-F4-08; they are taken as defaults held as data.
- The roadmap row gives the epic E3.5 as for T3.32; its text is taken from that ticket.
- T3.37 holds the harness.yaml model (SpecsConfig in src/hscaffold/model/core/config/spec/config.py and HarnessConfig) and src/hscaffold/command/spec/spec.py. No task may change a file another ticket holds, so this plan does not add the harness.yaml keys specs.wording and specs.checks, and does not make `hscaffold spec check` pass the new checks. The settings are the data section spec-wording of src/hscaffold/conf/app.yaml. WordingSelection takes the list of enabled checks that specs.checks will give once a ticket that holds those files adds the key. Criterion 8 is shown at module level only, through SpecCheck(checks=WordingSelection().checks([...])). The reviewer should judge this: wiring the checks into the command before the switch exists would change the output of every project with no way to turn them off, which goes against D47.
- A requirement is a page whose kind code is listed in requirement-kinds (shipped: req, the REQ pages). Its requirement words are read in its Statement section, case-insensitively, since the requirement template writes "must" in lower case. Its scenario is a non-empty Acceptance criteria section: None and None. (with its full stop) count as empty. The pages of other kinds are not asked about SHALL, MUST or a scenario.
- The 'statement' of the length limit is one sentence of prose. Headings, table rows, code, comments, inline code, the breadcrumb and the footer are left out, and a link counts as its text. The default of 60 words and the four vague words are the Proposed values of UC-F4-08, held as data.
- The quality words are a list of their own, quality-words, shipped as fast, secure and reliable: the examples of BR-F4-09. They are kept apart from the vague words, so that 'quickly' gives one wording question and 'fast' one measure question, never two questions for one word.
- A quality requirement is read as a statement that holds a quality word. Such a statement with a digit has a measure and a target. A statement with no quality word needs no target, as BR-F4-09's Exception says of a requirement a test proves true or false. Two cases of BR-F4-09 are not delivered, as no acceptance criterion of TICKET.md names them: the three bands of an objective (BR-F11-08), and a bare target with no measure ('Under 3 seconds').
- Every page of the tree is read. --changed --base (UC-F4-08 A3) is a Proposed option that T3.07 did not deliver, and it is not delivered here.
- The checks propose no edit and add no 'keep as it is' option, since SpecClarification offers the keep and skip answers and the free option itself. No AI tool words the options: the detection is deterministic (UC-F4-08, AI involvement).
- Each of the two new folders, src/hscaffold/module/spec/wording/ and src/hscaffold/model/module/spec/wording/, gets its own README and graph. The READMEs above them, src/hscaffold/module/spec/README.md and src/hscaffold/model/module/spec/README.md, with their .graphify/ folders, are held by T3.37 in the planner facts. TKT-29 and check_plan.py require this ticket to update the README folders above the files it changes, so K14 and K15 own them; under the start rule (TKT-16) T3.33 waits for T3.37 to release them before it starts. Each of K14 and K15 only adds the new folder to its parent README and redraws the graph, and keeps what T3.37 wrote there.
- src/hscaffold/conf/app.yaml is not in the facts' table of shared files and no ticket holds it. One task, K09, adds one section to it and changes nothing else. src/hscaffold/conf/README.md and its .graphify/ are held by no ticket; K16 updates them for the new section.
- The relayed request ('Yes, claim and plan all 15') was addressed to the coordinator. This planner only plans T3.33 and claims nothing (TKT-19, TKT-36).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08), [K10](#k10) | 2 of 2 |
| 3 | [K09](#k09), [K15](#k15) | 2 of 2 |
| 4 | [K11](#k11), [K12](#k12), [K16](#k16) | 3 of 3 |
| 5 | [K13](#k13) | 1 of 1 |
| 6 | [K14](#k14) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the WordingCatalog model | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests of the wording catalogue reader, its errors and the shipped data | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests of the statement reader | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K04](#k04) Tests of the wording check | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K05](#k05) Tests of the measure check | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K06](#k06) Tests of the selection of the wording checks | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K07](#k07) Tests of the wording checks run through spec check | 🧪 test-writer | none | [K13](#k13) |
| 2 | [K08](#k08) WordingCatalog model and its exceptions | 🐍 implementer | [K01](#k01) | [K09](#k09), [K15](#k15) |
| 2 | [K10](#k10) Statement reader | 🐍 implementer | [K03](#k03) | [K09](#k09), [K11](#k11), [K12](#k12), [K14](#k14) |
| 3 | [K09](#k09) Wording catalogue data and its reader | 🐍 implementer | [K02](#k02), [K08](#k08), [K10](#k10) | [K11](#k11), [K12](#k12), [K16](#k16), [K14](#k14) |
| 3 | [K15](#k15) READMEs of the wording catalogue model and of model/module/spec | 📝 doc-writer | [K08](#k08) | none |
| 4 | [K11](#k11) Wording check | 🐍 implementer | [K04](#k04), [K09](#k09), [K10](#k10) | [K13](#k13), [K14](#k14) |
| 4 | [K12](#k12) Measure check | 🐍 implementer | [K05](#k05), [K09](#k09), [K10](#k10) | [K13](#k13), [K14](#k14) |
| 4 | [K16](#k16) README of the engine's configuration folder | 📝 doc-writer | [K09](#k09) | none |
| 5 | [K13](#k13) Selection of the wording checks | 🐍 implementer | [K06](#k06), [K07](#k07), [K11](#k11), [K12](#k12) | [K14](#k14) |
| 6 | [K14](#k14) READMEs of the wording checks and of module/spec | 📝 doc-writer | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the WordingCatalog model"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the wording catalogue reader, its errors and the shipped data"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the statement reader"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the wording check"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the measure check"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the selection of the wording checks"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the wording checks run through spec check"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>WordingCatalog model and its exceptions"]:::implementer
    K10["K10 · 🐍 implementer<br/>Statement reader"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Wording catalogue data and its reader"]:::implementer
    K15["K15 · 📝 doc-writer<br/>READMEs of the wording catalogue model and of model/module/spec"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Wording check"]:::implementer
    K12["K12 · 🐍 implementer<br/>Measure check"]:::implementer
    K16["K16 · 📝 doc-writer<br/>README of the engine's configuration folder"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K13["K13 · 🐍 implementer<br/>Selection of the wording checks"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K14["K14 · 📝 doc-writer<br/>READMEs of the wording checks and of module/spec"]:::doc_writer
  end
  K01 --> K08
  K03 --> K10
  K02 --> K09
  K08 --> K09
  K10 --> K09
  K08 --> K15
  K04 --> K11
  K09 --> K11
  K10 --> K11
  K05 --> K12
  K09 --> K12
  K10 --> K12
  K09 --> K16
  K06 --> K13
  K07 --> K13
  K11 --> K13
  K12 --> K13
  K09 --> K14
  K10 --> K14
  K11 --> K14
  K12 --> K14
  K13 --> K14
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the WordingCatalog model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/module/spec/wording/catalog/test_catalog.py`

**Done when:** `uv run ruff check tests/model/module/spec/wording/catalog/test_catalog.py` passes, and `uv run pytest tests/model/module/spec/wording/catalog/test_catalog.py -n 2` fails only because the module hscaffold.model.module.spec.wording.catalog.catalog does not exist yet.

**Brief:**

Write the tests of the new Pydantic model WordingCatalog, which holds the settings of the wording and measure checks: the vague words, the quality words and the length limit, as data and never code. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, E2: a vague-word list that names a word twice or is not a list is refused), BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md, the list and the limit are data), and the repository layout (docs/specs/03-technical/repository-layout.md: tests/ mirrors src/).

Write one TestWordingCatalog class in tests/model/module/spec/wording/catalog/test_catalog.py with the six tests of AGENT.md (Tests): test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip. Follow the pattern of tests/model/module/ticket/plan/catalog/test_catalog.py for a model whose fields are all required. test_defaults shows that no field has a default: a missing key is refused. test_none_becomes_the_default shows that None is refused by each field's own SE exception. Use pytest.mark.parametrize for these bad values:
- a word named twice, compared case-insensitively ('Quickly' and 'quickly');
- a word list that is not a list, an empty string, a two-line string;
- an empty requirement_words, requirement_kinds or scenario_headings;
- a kind code with a capital letter;
- statement_length_words at 0, as a bool or as a string.
Each case asserts the exact exception named in the interface. Also show that kebab-case keys are read and written (round trip by alias), that strings are stripped and the lists keep their order, and that the four word lists may be empty, except requirement_words.

Tests need no docstrings. No unittest.mock. Name tests as sentences.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.spec.wording.catalog.catalog` (file src/hscaffold/model/module/spec/wording/catalog/catalog.py):

class WordingCatalog(BaseModel): the `spec-wording` section of app.yaml, the settings of the wording and measure checks (UC-F4-08, BR-F4-09).
- model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True). Keys are in kebab-case (D38).
- STATEMENT_LENGTH_WORDS_MIN: ClassVar[int] = 1
- KIND_PATTERN: ClassVar[str] = r"[a-z]+"
- requirement_kinds: List[str]: the kind codes whose pages are requirements (shipped: ["req"]). A non-empty list of distinct stripped strings, each matching KIND_PATTERN in full. Validator validate_requirement_kinds raises SEWordingCatalogInvalidKinds.
- statement_heading: str: the level-two heading of a requirement's statement (shipped: "Statement"). A stripped, non-empty single line. Validator validate_statement_heading raises SEWordingCatalogInvalidStatementHeading.
- scenario_headings: List[str]: the level-two headings that hold a requirement's scenario (shipped: ["Acceptance criteria"]). A non-empty list of distinct, stripped, non-empty single lines. Validator validate_scenario_headings raises SEWordingCatalogInvalidScenarioHeadings.
- empty_bodies: List[str]: the section bodies that count as empty (shipped: ["None", "None."]). A list, possibly empty, of distinct, stripped, non-empty single lines. Validator validate_empty_bodies raises SEWordingCatalogInvalidEmptyBodies.
- requirement_words: List[str]: the words a requirement must use (shipped: ["SHALL", "MUST"]). Must not be empty.
- placeholders: List[str]: the words that must not be left in a page (shipped: ["TBD"]). May be empty.
- vague_words: List[str]: the vague words and phrases (shipped: ["quickly", "user-friendly", "etc.", "as appropriate"]). May be empty.
- quality_words: List[str]: the quality words that need a measure and a target (shipped: ["fast", "secure", "reliable"]). May be empty.
- The four word lists (requirement_words, placeholders, vague_words, quality_words) share one validator, validate_words. Each must be a list of stripped, non-empty, single-line strings, with no word twice when compared case-insensitively. It raises SEWordingCatalogInvalidWords, whose message names the field.
- statement_length_words: int: the most words one statement may hold (shipped: 60). An int >= STATEMENT_LENGTH_WORDS_MIN. A bool is refused. Validator validate_statement_length_words raises SEWordingCatalogInvalidLength.
- No field has a default: every value is data of app.yaml, never code. Pydantic refuses a missing key, and None is refused by the field's own SE exception.
- Strings are stripped, and the lists keep their order.

Module `hscaffold.model.module.spec.wording.catalog.exception` (file exception/__init__.py) re-exports, in a sorted `__all__`, the classes of `wording_catalog_exceptions.py`:
- class SEInvalidWordingCatalogException(SEInvalidModelException): first in the file. SEInvalidModelException comes from hscaffold.core.exception.
- class SEWordingCatalogInvalidEmptyBodies(SEInvalidWordingCatalogException)
- class SEWordingCatalogInvalidKinds(SEInvalidWordingCatalogException)
- class SEWordingCatalogInvalidLength(SEInvalidWordingCatalogException)
- class SEWordingCatalogInvalidScenarioHeadings(SEInvalidWordingCatalogException)
- class SEWordingCatalogInvalidStatementHeading(SEInvalidWordingCatalogException)
- class SEWordingCatalogInvalidWords(SEInvalidWordingCatalogException)
Each is raised as SEX(message, action), with the message "Invalid &lt;field>: {value!r}." and an action starting "Must be".

### <a id="k02"></a>K02: Tests of the wording catalogue reader, its errors and the shipped data

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/wording/catalog/test_catalog.py`
- `tests/module/spec/wording/exception/test_wording_errors.py`

**Done when:** `uv run ruff check tests/module/spec/wording/catalog/test_catalog.py tests/module/spec/wording/exception/test_wording_errors.py` passes, and `uv run pytest tests/module/spec/wording/catalog tests/module/spec/wording/exception -n 2` fails only because hscaffold.module.spec.wording.catalog.catalog and hscaffold.module.spec.wording.exception do not exist yet.

**Brief:**

Write the tests of WordingCatalogSection, which reads the section spec-wording of the engine's app.yaml into a WordingCatalog, and of the wording error family. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, main flow step 3 and its Proposed defaults: a 60-word limit and the vague words "quickly", "user-friendly", "etc.", "as appropriate"), BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md, the quality words "fast", "secure", "reliable"), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md, the list and the limit are data, never code).

In tests/module/spec/wording/catalog/test_catalog.py, write one TestWordingCatalogSection class:
- The shipped app.yaml gives the defaults of the interface: statement_length_words 60, the four vague words, the three quality words, requirement words SHALL and MUST, the placeholder TBD, the requirement kind req, the Statement and Acceptance criteria headings, and the empty bodies None and None. (with its full stop).
- With a path to a temporary app.yaml (tmp_path) whose section is missing, which is not YAML, or whose section names a vague word twice, catalog() raises SEWordingCatalogUnreadable, and the cause (__cause__) is kept.
- A temporary app.yaml with a statement-length-words of 5 gives 5: the limit is data.

In tests/module/spec/wording/exception/test_wording_errors.py, write one TestWordingErrors class: SEWordingCatalogUnreadable subclasses SEWordingError, which subclasses SEError, and both have the EXIT_CODE of the interface. Follow tests/module/spec/clarification/exception/test_clarification_errors.py.

AGENT.md, Tests: no unittest.mock, tests named as sentences, one Test class per file.

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.catalog.catalog` (file src/hscaffold/module/spec/wording/catalog/catalog.py):
class WordingCatalogSection: reads the settings of the wording checks from the engine's app.yaml.
- SECTION: ClassVar[str] = "spec-wording"
- def __init__(self, path: Optional[Path] = None, logger: Optional[Logger] = None) -> None. path is the app.yaml to read, the one shipped with the engine when None, handed to AppConfigFile(path).
- def catalog(self) -> WordingCatalog. It reads the section through AppConfigFile(path).section(SECTION) and validates it as WordingCatalog.
  - Raises SEWordingCatalogUnreadable when app.yaml cannot be read (SEAppConfigUnreadable), has no such section (SEAppConfigSectionMissing), or the section is refused (SEInvalidWordingCatalogException). The cause is kept with `from error`.
  - Logs ERROR before raising and INFO once the section is read.

Module `hscaffold.module.spec.wording.exception` (file exception/__init__.py) re-exports, in a sorted `__all__`, the classes of `wording_errors.py`:
- class SEWordingError(SEError), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE. SEError comes from hscaffold.core.exception, and ExitCode from hscaffold.core.exception.enums.
- class SEWordingCatalogUnreadable(SEWordingError), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. Raised as SEWordingCatalogUnreadable(message, action).

The shipped data is the section `spec-wording` of src/hscaffold/conf/app.yaml:
spec-wording:
  requirement-kinds: [req]
  statement-heading: Statement
  scenario-headings: [Acceptance criteria]
  empty-bodies: ["None", "None."]
  requirement-words: [SHALL, MUST]
  placeholders: [TBD]
  vague-words: [quickly, user-friendly, etc., as appropriate]
  quality-words: [fast, secure, reliable]
  statement-length-words: 60

It is built on:
- WordingCatalog of hscaffold.model.module.spec.wording.catalog.catalog. Its fields are all required: requirement_kinds: List[str], statement_heading: str, scenario_headings: List[str], empty_bodies: List[str], requirement_words: List[str], placeholders: List[str], vague_words: List[str], quality_words: List[str] and statement_length_words: int, with kebab-case aliases.
- Its exceptions in hscaffold.model.module.spec.wording.catalog.exception: the base SEInvalidWordingCatalogException, and SEWordingCatalogInvalidWords for a word named twice.
- AppConfigFile(path: Optional[Path] = None) of hscaffold.core.config.app.file, with section(*keys: str) -> JsonValue.
- SEAppConfigSectionMissing and SEAppConfigUnreadable of hscaffold.core.config.app.exception.

### <a id="k03"></a>K03: Tests of the statement reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/wording/statement/test_statement.py`

**Done when:** `uv run ruff check tests/module/spec/wording/statement/test_statement.py` passes, and `uv run pytest tests/module/spec/wording/statement -n 2` fails only because hscaffold.module.spec.wording.statement.statement does not exist yet.

**Brief:**

Write the tests of SpecStatementReader, which splits a specification page into its prose statements, each with the line it starts on. The wording check uses it for the length limit, and the measure check for its statements. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, main flow step 3: a statement must stay under a length limit, and each finding names the page and line), BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md).

Write one TestSpecStatementReader class in tests/module/spec/wording/statement/test_statement.py. Build each SpecDocument directly with SpecDocument(path, relative, text) from a page text written in the test. Show that:
- two sentences of one paragraph are two statements, each on the line it starts on;
- a sentence that runs over two lines is one statement on its first line;
- each list item is its own paragraph;
- headings, table rows, blank lines, fenced code blocks, HTML comments, inline code and the breadcrumb and footer lines give no statement;
- a link [text](target) counts as its text;
- words() counts whitespace-separated tokens that hold a letter or a digit (so '-' and '|' are not words).

AGENT.md, Tests: no unittest.mock, tests named as sentences.

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.statement.statement` (file src/hscaffold/module/spec/wording/statement/statement.py):
class SpecStatementReader: splits a page into its prose statements, each with the line it starts on.
- LIST_MARKER: ClassVar[str] = r"^\s*(?:[-*+]|\d+[.)])\s+"
- QUOTE_MARKER: ClassVar[str] = r"^\s*>\s?"
- TABLE_ROW: ClassVar[str] = r"^\s*\|"
- SENTENCE_END: ClassVar[str] = r"(?&lt;=[.!?])\s+(?=\S)"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def statements(self, document: SpecDocument) -> List[Tuple[int, str]]
  - Reads document.masked split on line breaks, where fenced code, comments and inline code are already blanked and line numbers are kept.
  - Leaves out:
    - blank lines;
    - heading lines (the lines of document.headings());
    - table rows (TABLE_ROW);
    - the breadcrumb and footer lines: a line whose stripped text equals document.breadcrumb() or document.footer().
  - Consecutive kept lines form one paragraph. A line that starts with LIST_MARKER starts a new paragraph.
  - LIST_MARKER and QUOTE_MARKER are removed and each line is stripped. The lines are joined with one space, and every link [text](target) is replaced by its text (SpecDocument.LINK_IN_TEXT, group 1).
  - Each paragraph is split into sentences at SENTENCE_END.
  - Returns, for each statement, the line where it starts (counted from 1) and its stripped text, in page order. Empty statements are left out.
- def words(self, text: str) -> int: the number of whitespace-separated tokens of text that hold at least one letter or digit.
- Raises nothing.

It is built on SpecDocument(path: Path, relative: str, text: str, logger: Optional[Logger] = None) of hscaffold.module.spec.tree.document.document, which provides masked: str, headings() -> List[Tuple[int, int, str]] (line, level, text), breadcrumb() -> Optional[str], footer() -> Optional[str] and LINK_IN_TEXT: ClassVar[str].

### <a id="k04"></a>K04: Tests of the wording check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/wording/test_wording.py`

**Done when:** `uv run ruff check tests/module/spec/wording/test_wording.py` passes, and `uv run pytest tests/module/spec/wording/test_wording.py -n 2` fails only because hscaffold.module.spec.wording.wording does not exist yet.

**Brief:**

Write the tests of WordingCheck, the wording check of UC-F4-08. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, main flow step 3, acceptance criteria 1 and 2), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md: it only asks, and never writes a page), E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md: the check, the page and line, the finding and the options, the recommended one first), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Write one TestWordingCheck class in tests/module/spec/wording/test_wording.py. Build a SpecTree in tmp_path: SpecTree(base), then tree.add(path) for each page. Name a requirement page so that tree.kind_of gives the kind code req, for example 03-technical/t01-engine-core/requirements/req-t01-09-respond.md; see tests/module/spec/check/helpers.py for how a tree and a HarnessConfig are built. Pass an explicit WordingCatalog built in the test, with the shipped values, so that the tests do not depend on app.yaml. Add one test with catalog=None that reads the shipped section.

Cover:
- (AC1) A requirement whose Statement says "The engine SHOULD respond quickly." and whose Acceptance criteria section is "None" gives exactly three findings, all with check wording and the page's relative path:
  - the missing SHALL or MUST, on the statement's line;
  - the missing scenario, on the Acceptance criteria heading line;
  - the word "quickly", on its line, with the word in the finding text.
- A requirement with "MUST" (and one with lower-case "must") and a filled Acceptance criteria section gives no requirement-word or scenario finding.
- A requirement with no Acceptance criteria section is asked about once.
- A page that is not a requirement is not asked about SHALL, MUST or a scenario.
- (AC2) A page with TBD gives one finding on that line, and no file of the tree changes. Compare the bytes of every file before and after. TBD inside a code block or inline code is not asked about, and neither is TBDX.
- (AC3) A statement over statement_length_words is asked about on its first line, and the finding gives the count and the limit. A catalogue with statement_length_words=5 flags a 6-word statement that the shipped 60 lets pass: the limit is data.
- Vague words are matched case-insensitively as whole words or phrases ("as appropriate", "etc."), but not inside another word ("quicklyness" is not asked about).
- Every finding has at least two options and recommended 1, and the findings are sorted by page, then line.

Assert the check, page, line, count and the word or number a finding names, not the exact sentences. No unittest.mock.

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.wording` (file src/hscaffold/module/spec/wording/wording.py):
class WordingCheck(SemanticCheck): the wording check of UC-F4-08. It looks at the requirement words, the scenario, the placeholders, the length of each statement and the vague words.
- NAME: ClassVar[ClarificationCheck] = ClarificationCheck.WORDING
- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog (Optional[WordingCatalog]), reader (SpecStatementReader) and logger. With catalog None, the first call of questions() reads WordingCatalogSection().catalog() and keeps it.
- def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]
  - Raises SEWordingCatalogUnreadable (from hscaffold.module.spec.wording.exception) when catalog is None and the shipped section cannot be read.
  - Never writes a file. It reads every page of tree.pages(), and does not read config.
  - Each finding is built with SemanticCheck._clarification(document, line, finding, options): check wording, page document.relative, at least two options, the recommended one first (recommended 1), and no option holding an edit.
  - There are five kinds of finding:
    1. Requirement words. It applies to a page whose kind, tree.kind_of(document), has its code in catalog.requirement_kinds and that has a level-two section whose heading, without its # marks and spaces, equals catalog.statement_heading case-insensitively. When that section's body holds none of catalog.requirement_words as a whole word, case-insensitively, there is one finding.
       - Line: the first non-blank line of the body, or the heading line when the body is blank.
       - Text: "The requirement uses none of SHALL, MUST.", the catalogue's words joined by ", ".
       - Options: "Write it with &lt;word>", one for each requirement word in catalogue order. When the catalogue holds only one word, a second option, "Link an open question instead".
    2. Scenario. It applies to the same requirement pages. There is one finding when no level-two section heading equals one of catalog.scenario_headings case-insensitively, or when the body of every such section, stripped, is empty or in catalog.empty_bodies.
       - Line: the heading line of that section; when there is none, the statement heading line; when there is none either, line 1.
       - Text: "The requirement has no scenario under Acceptance criteria.", the headings joined by " or ".
       - Options: "Add a scenario under Acceptance criteria" and "Link the test that proves it".
    3. Placeholders, on every page. There is one finding per line and per word of catalog.placeholders that document.matches(r"(?&lt;![\w-])" + re.escape(word) + r"(?![\w-])") finds. The match is case-sensitive.
       - Text: '"TBD" is left on this line.'
       - Options: "Replace TBD with the missing fact" and "Link an open question instead".
    4. Length, on every page. There is one finding for each statement of reader.statements(document) for which reader.words(text) > catalog.statement_length_words.
       - Line: the statement's line.
       - Text: "The statement has 72 words, over the limit of 60."
       - Options: "Split it into shorter statements" and "Shorten it".
    5. Vague words, on every page. There is one finding per line and per word of catalog.vague_words that document.matches(r"(?i)(?&lt;![\w-])" + re.escape(word) + r"(?![\w-])") finds.
       - Text: '"quickly" is vague.', with the word as the catalogue writes it.
       - Options: 'Replace "quickly" with a measure' and 'Add "quickly" to the glossary'.
  - The list is sorted by page, line and finding text, so two runs give the same list. A page with no finding gives none.
  - Logs at INFO the number of findings, and at DEBUG the findings of each page.

It is built on:
- SemanticCheck of hscaffold.module.spec.check.semantic.semantic: NAME, _clarification(document, line, finding, options) and the abstract questions(tree, config).
- ClarificationCheck of hscaffold.model.module.spec.clarification.enums.
- ClarificationFinding (check, page, line, finding, options, recommended) of hscaffold.model.module.spec.clarification.finding.finding, and ClarificationOption (label, reason, edit, free) of hscaffold.model.module.spec.clarification.option.option.
- HarnessConfig of hscaffold.model.core.config.harness.config.config.
- SpecTree (pages(), kind_of(document) -> Optional[SpecKind] with code) of hscaffold.module.spec.tree.tree.
- SpecDocument (relative, sections() -> List[Tuple[int, str, str]] as line, heading and body, matches(pattern) -> List[Tuple[int, str]]) of hscaffold.module.spec.tree.document.document.
- WordingCatalog (the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words) of hscaffold.model.module.spec.wording.catalog.catalog.
- WordingCatalogSection().catalog() of hscaffold.module.spec.wording.catalog.catalog.
- SpecStatementReader (statements(document) -> List[Tuple[int, str]], words(text) -> int) of hscaffold.module.spec.wording.statement.statement.

### <a id="k05"></a>K05: Tests of the measure check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/wording/measure/test_measure.py`

**Done when:** `uv run ruff check tests/module/spec/wording/measure/test_measure.py` passes, and `uv run pytest tests/module/spec/wording/measure -n 2` fails only because hscaffold.module.spec.wording.measure.measure does not exist yet.

**Brief:**

Write the tests of MeasureCheck, the check of BR-F4-09: a quality word with no measure and no target is asked about. Specs: BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md: the Examples, and the Exception that a requirement a test proves true or false needs no target), UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, main flow step 4), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md).

Write one TestMeasureCheck class in tests/module/spec/wording/measure/test_measure.py. Build a SpecTree in tmp_path (see tests/module/spec/check/helpers.py) and pass an explicit WordingCatalog with the shipped values. Add one test with catalog=None that reads the shipped section.

Cover:
- (AC4) "The tool is fast." gives exactly one finding: check measure, the page and the statement's line, the word "fast" in the text, and the recommended option first (recommended 1).
- On a page that also says "The preview appears in under 3 seconds for 300 files.", the first option of that finding names "3 seconds": the options come from the page's other numbers.
- With no other number on the page, the options are "Give a measure and a target" and "Keep it as a requirement a test proves true or false".
- At most OPTIONS_MAX target options are given.
- (AC5) "The preview appears in under 3 seconds for 300 files." alone gives nothing, and neither does a requirement with no quality word that a test proves true or false ("The command refuses an unknown ID.").
- "The tool is fast: under 2 seconds." gives nothing.
- "breakfast" is not the word "fast".
- A catalogue whose quality_words is empty gives nothing.
- No file of the tree changes.

Assert the check, page, line, count and the words or numbers named, not the exact sentences. No unittest.mock.

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.measure.measure` (file src/hscaffold/module/spec/wording/measure/measure.py):
class MeasureCheck(SemanticCheck): the measure check of BR-F4-09, which asks about a quality word that has no measure and no target.
- NAME: ClassVar[ClarificationCheck] = ClarificationCheck.MEASURE
- TARGET: ClassVar[str] = r"\d+(?:[.,]\d+)?(?:\s*%|\s+[A-Za-z]+)?"
- OPTIONS_MAX: ClassVar[int] = 3
- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog (Optional[WordingCatalog]), reader (SpecStatementReader) and logger. With catalog None, the first call of questions() reads WordingCatalogSection().catalog() and keeps it.
- def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]
  - Raises SEWordingCatalogUnreadable (from hscaffold.module.spec.wording.exception) when catalog is None and the shipped section cannot be read.
  - Never writes a file, and does not read config.
  - For every page of tree.pages(), it reads every statement of reader.statements(document). A statement that holds a word of catalog.quality_words and no digit gives one finding, built with SemanticCheck._clarification. A word is matched as a whole word, case-insensitively, with the pattern r"(?i)(?&lt;![\w-])" + re.escape(word) + r"(?![\w-])".
    - Check: measure. Line: the statement's line.
    - Text: '"fast" gives no measure and no target: which measure, and which target?', with the first quality word of the statement as the catalogue writes it.
    - Options, the recommended one first (recommended 1): first "Give it the target &lt;target>" for each distinct match of TARGET in the page's other statements, in page order, at most OPTIONS_MAX of them; then "Give a measure and a target"; then "Keep it as a requirement a test proves true or false".
  - A statement that holds a digit has a measure and a target, and passes ("The preview appears in under 3 seconds for 300 files"). A statement with no quality word passes too: a requirement that a test proves true or false needs no target (BR-F4-09, Exceptions).
  - The list is sorted by page, line and finding text. Logs at INFO the number of findings.

It is built on:
- SemanticCheck of hscaffold.module.spec.check.semantic.semantic: NAME, _clarification(document, line, finding, options) and the abstract questions(tree, config).
- ClarificationCheck of hscaffold.model.module.spec.clarification.enums.
- ClarificationFinding of hscaffold.model.module.spec.clarification.finding.finding, and ClarificationOption (label, reason, edit, free) of hscaffold.model.module.spec.clarification.option.option.
- HarnessConfig of hscaffold.model.core.config.harness.config.config.
- SpecTree (pages()) of hscaffold.module.spec.tree.tree, and SpecDocument (relative) of hscaffold.module.spec.tree.document.document.
- WordingCatalog (the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words) of hscaffold.model.module.spec.wording.catalog.catalog.
- WordingCatalogSection().catalog() of hscaffold.module.spec.wording.catalog.catalog.
- SpecStatementReader (statements(document) -> List[Tuple[int, str]], words(text) -> int) of hscaffold.module.spec.wording.statement.statement.

### <a id="k06"></a>K06: Tests of the selection of the wording checks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/wording/selection/test_selection.py`

**Done when:** `uv run ruff check tests/module/spec/wording/selection/test_selection.py` passes, and `uv run pytest tests/module/spec/wording/selection -n 2` fails only because hscaffold.module.spec.wording.selection.selection does not exist yet.

**Brief:**

Write the tests of WordingSelection, which gives the checks of this ticket that a project switched on. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, alternative flow A2: a check not listed does not run and asks nothing, all are on by default; acceptance criterion 9), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md: a project switches a semantic check off).

Write one TestWordingSelection class in tests/module/spec/wording/selection/test_selection.py. Show that:
- checks() and checks(None) give a WordingCheck then a MeasureCheck;
- checks([ClarificationCheck.MEASURE]) gives only the MeasureCheck, and checks([]) gives none;
- members of ClarificationCheck that are not this ticket's (GLOSSARY, DRIFT) are passed over;
- (AC8) a check not listed does not run: on a tree with "The tool is fast." and "respond quickly", the questions of checks([ClarificationCheck.WORDING]) contain no finding of check measure.

Pass an explicit WordingCatalog with the shipped values, and check that each check returned holds that catalogue. No unittest.mock.

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.selection.selection` (file src/hscaffold/module/spec/wording/selection/selection.py):
class WordingSelection: the checks of this ticket that a project switched on.
- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog and logger.
- def checks(self, enabled: Optional[Sequence[ClarificationCheck]] = None) -> List[SemanticCheck]
  - When enabled is None, returns WordingCheck(catalog) then MeasureCheck(catalog): all are on by default (UC-F4-08 A2).
  - Otherwise, returns only those whose NAME is in enabled, in that order. An empty enabled gives []. Other members of ClarificationCheck in enabled are passed over.
  - Logs at INFO the names kept, and at DEBUG those left out. Raises nothing.

The checks it returns run in hscaffold.module.spec.check.check.SpecCheck(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger: Optional[Logger] = None).check() -> ExitCode, delivered by T3.32 and unchanged:
- the exit code comes from the structural findings alone;
- in plain mode (no terminal) each question is printed as a warning line;
- --format json prints one object {"findings": [...], "questions": [...]};
- no page is written unless the person approves an edit, and none of these checks proposes one.

WordingCheck (hscaffold.module.spec.wording.wording, NAME ClarificationCheck.WORDING) and MeasureCheck (hscaffold.module.spec.wording.measure.measure, NAME ClarificationCheck.MEASURE) each take (catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) and give questions(tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding].
- WordingCheck asks about:
  - a requirement page (kind code in catalog.requirement_kinds) whose catalog.statement_heading section holds none of catalog.requirement_words;
  - a requirement page with no non-empty catalog.scenario_headings section;
  - each word of catalog.placeholders;
  - each statement over catalog.statement_length_words words;
  - each word of catalog.vague_words.
- MeasureCheck asks about each statement that holds a word of catalog.quality_words and no digit.

WordingCatalog of hscaffold.model.module.spec.wording.catalog.catalog has the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words. Its shipped values are in the section spec-wording of src/hscaffold/conf/app.yaml: statement-length-words 60; vague-words quickly, user-friendly, etc., as appropriate; quality-words fast, secure, reliable; requirement-words SHALL, MUST; placeholders TBD; requirement-kinds req; statement-heading Statement; scenario-headings Acceptance criteria; empty-bodies None, None. (with its full stop).

### <a id="k07"></a>K07: Tests of the wording checks run through spec check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/wording/test_behaviour.py`

**Done when:** `uv run ruff check tests/module/spec/wording/test_behaviour.py` passes, and `uv run pytest tests/module/spec/wording/test_behaviour.py -n 2` fails only because the modules of hscaffold.module.spec.wording do not exist yet.

**Brief:**

Write the end-to-end tests that run the wording and measure checks through T3.32's SpecCheck flow and show that they only ask. Specs: BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md: the Examples table), UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md: acceptance criteria 1, 2, 5, 6 and 7, and the postconditions), E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Write one TestWordingBehaviour class in tests/module/spec/wording/test_behaviour.py. Reuse tests.module.spec.check.helpers.CheckProject to lay out a valid project and specifications tree with harness.yaml, adding a requirement page that says "The engine SHOULD respond quickly." with no scenario, a page with TBD, and a page saying "The tool is fast.". Do not change that helper; build what more you need inside this test file. Follow tests/module/spec/check/semantic/test_format.py for the console set-up (ModeProbe with a StringIO stdout and stdin), and pass checks=WordingSelection(catalog).checks() to SpecCheck.

Show that:
- (AC1, BR-F4-08) a tree with only these semantic findings exits ExitCode.SUCCESS, and a tree with one structural breach (a broken link) plus them exits ExitCode.FAILURE, exactly as it does with checks=[];
- (AC2) no file of the project changes: compare the bytes of every file before and after;
- (AC6) with no terminal (plain mode), each question is a warning line of the output naming its page and line, and the exit code is unchanged;
- (AC7) with SpecReportFormat.JSON, the output is one object whose "questions" list holds the wording and measure questions (check wording and measure, page, line) apart from the "findings" list;
- (AC8) with checks=WordingSelection(catalog).checks([ClarificationCheck.WORDING]), no question has check measure.

No unittest.mock: use real files in tmp_path and pytest's monkeypatch for isatty, as test_format.py does.

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.selection.selection` (file src/hscaffold/module/spec/wording/selection/selection.py):
class WordingSelection: the checks of this ticket that a project switched on.
- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog and logger.
- def checks(self, enabled: Optional[Sequence[ClarificationCheck]] = None) -> List[SemanticCheck]
  - When enabled is None, returns WordingCheck(catalog) then MeasureCheck(catalog): all are on by default (UC-F4-08 A2).
  - Otherwise, returns only those whose NAME is in enabled, in that order. An empty enabled gives []. Other members of ClarificationCheck in enabled are passed over.
  - Logs at INFO the names kept, and at DEBUG those left out. Raises nothing.

The checks it returns run in hscaffold.module.spec.check.check.SpecCheck(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger: Optional[Logger] = None).check() -> ExitCode, delivered by T3.32 and unchanged:
- the exit code comes from the structural findings alone;
- in plain mode (no terminal) each question is printed as a warning line;
- --format json prints one object {"findings": [...], "questions": [...]};
- no page is written unless the person approves an edit, and none of these checks proposes one.

WordingCheck (hscaffold.module.spec.wording.wording, NAME ClarificationCheck.WORDING) and MeasureCheck (hscaffold.module.spec.wording.measure.measure, NAME ClarificationCheck.MEASURE) each take (catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) and give questions(tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding].
- WordingCheck asks about:
  - a requirement page (kind code in catalog.requirement_kinds) whose catalog.statement_heading section holds none of catalog.requirement_words;
  - a requirement page with no non-empty catalog.scenario_headings section;
  - each word of catalog.placeholders;
  - each statement over catalog.statement_length_words words;
  - each word of catalog.vague_words.
- MeasureCheck asks about each statement that holds a word of catalog.quality_words and no digit.

WordingCatalog of hscaffold.model.module.spec.wording.catalog.catalog has the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words. Its shipped values are in the section spec-wording of src/hscaffold/conf/app.yaml: statement-length-words 60; vague-words quickly, user-friendly, etc., as appropriate; quality-words fast, secure, reliable; requirement-words SHALL, MUST; placeholders TBD; requirement-kinds req; statement-heading Statement; scenario-headings Acceptance criteria; empty-bodies None, None. (with its full stop).

### <a id="k08"></a>K08: WordingCatalog model and its exceptions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K09](#k09), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/wording/__init__.py`
- `src/hscaffold/model/module/spec/wording/catalog/__init__.py`
- `src/hscaffold/model/module/spec/wording/catalog/catalog.py`
- `src/hscaffold/model/module/spec/wording/catalog/exception/__init__.py`
- `src/hscaffold/model/module/spec/wording/catalog/exception/wording_catalog_exceptions.py`

**Done when:** `uv run pytest tests/model/module/spec/wording -n 2` passes; `uv run ruff check src/hscaffold/model/module/spec/wording` and `uv run mypy src/hscaffold/model/module/spec/wording` pass; `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the Pydantic model WordingCatalog, which holds the settings of the wording and measure checks, and its grouped exceptions, exactly as the interface pins them. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, E2: a word list that names a word twice or is not a list is refused), BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md: data, never code), repository layout (docs/specs/03-technical/repository-layout.md).

Follow AGENT.md, Models and Pydantic models, and copy the shape of src/hscaffold/model/module/ticket/plan/catalog/catalog.py: kebab-case aliases, every field with Field(description=...), validators named validate_&lt;field> with mode="before" and no @classmethod. A model never logs and imports only hscaffold.model and hscaffold.core.exception.

No field has a default: the values live in app.yaml (task K09), never in Python. Strip strings, refuse empty ones and bools, and refuse a word named twice compared case-insensitively. Exceptions go in one grouped file, the base first and the rest sorted by name, re-exported by a sorted __all__. Messages follow the exception-and-log-messages skill: "Invalid &lt;field>: {value!r}." then "Must be ...".

Write the package __init__.py files. Their folders are new and below src/hscaffold/model/module/spec/, which T3.37 holds only for named files that this task does not touch. Do not edit any file outside your list; if you are blocked by one, report it in blocked_by (TKT-19).

Interface (the tests and the code meet on it): Module `hscaffold.model.module.spec.wording.catalog.catalog` (file src/hscaffold/model/module/spec/wording/catalog/catalog.py):

class WordingCatalog(BaseModel): the `spec-wording` section of app.yaml, the settings of the wording and measure checks (UC-F4-08, BR-F4-09).
- model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True). Keys are in kebab-case (D38).
- STATEMENT_LENGTH_WORDS_MIN: ClassVar[int] = 1
- KIND_PATTERN: ClassVar[str] = r"[a-z]+"
- requirement_kinds: List[str]: the kind codes whose pages are requirements (shipped: ["req"]). A non-empty list of distinct stripped strings, each matching KIND_PATTERN in full. Validator validate_requirement_kinds raises SEWordingCatalogInvalidKinds.
- statement_heading: str: the level-two heading of a requirement's statement (shipped: "Statement"). A stripped, non-empty single line. Validator validate_statement_heading raises SEWordingCatalogInvalidStatementHeading.
- scenario_headings: List[str]: the level-two headings that hold a requirement's scenario (shipped: ["Acceptance criteria"]). A non-empty list of distinct, stripped, non-empty single lines. Validator validate_scenario_headings raises SEWordingCatalogInvalidScenarioHeadings.
- empty_bodies: List[str]: the section bodies that count as empty (shipped: ["None", "None."]). A list, possibly empty, of distinct, stripped, non-empty single lines. Validator validate_empty_bodies raises SEWordingCatalogInvalidEmptyBodies.
- requirement_words: List[str]: the words a requirement must use (shipped: ["SHALL", "MUST"]). Must not be empty.
- placeholders: List[str]: the words that must not be left in a page (shipped: ["TBD"]). May be empty.
- vague_words: List[str]: the vague words and phrases (shipped: ["quickly", "user-friendly", "etc.", "as appropriate"]). May be empty.
- quality_words: List[str]: the quality words that need a measure and a target (shipped: ["fast", "secure", "reliable"]). May be empty.
- The four word lists (requirement_words, placeholders, vague_words, quality_words) share one validator, validate_words. Each must be a list of stripped, non-empty, single-line strings, with no word twice when compared case-insensitively. It raises SEWordingCatalogInvalidWords, whose message names the field.
- statement_length_words: int: the most words one statement may hold (shipped: 60). An int >= STATEMENT_LENGTH_WORDS_MIN. A bool is refused. Validator validate_statement_length_words raises SEWordingCatalogInvalidLength.
- No field has a default: every value is data of app.yaml, never code. Pydantic refuses a missing key, and None is refused by the field's own SE exception.
- Strings are stripped, and the lists keep their order.

Module `hscaffold.model.module.spec.wording.catalog.exception` (file exception/__init__.py) re-exports, in a sorted `__all__`, the classes of `wording_catalog_exceptions.py`:
- class SEInvalidWordingCatalogException(SEInvalidModelException): first in the file. SEInvalidModelException comes from hscaffold.core.exception.
- class SEWordingCatalogInvalidEmptyBodies(SEInvalidWordingCatalogException)
- class SEWordingCatalogInvalidKinds(SEInvalidWordingCatalogException)
- class SEWordingCatalogInvalidLength(SEInvalidWordingCatalogException)
- class SEWordingCatalogInvalidScenarioHeadings(SEInvalidWordingCatalogException)
- class SEWordingCatalogInvalidStatementHeading(SEInvalidWordingCatalogException)
- class SEWordingCatalogInvalidWords(SEInvalidWordingCatalogException)
Each is raised as SEX(message, action), with the message "Invalid &lt;field>: {value!r}." and an action starting "Must be".

### <a id="k10"></a>K10: Statement reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K09](#k09), [K11](#k11), [K12](#k12), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/wording/__init__.py`
- `src/hscaffold/module/spec/wording/statement/__init__.py`
- `src/hscaffold/module/spec/wording/statement/statement.py`

**Done when:** `uv run pytest tests/module/spec/wording/statement -n 2` passes; `uv run ruff check src/hscaffold/module/spec/wording` and `uv run mypy src/hscaffold/module/spec/wording` pass; `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create the package src/hscaffold/module/spec/wording/ (an empty __init__.py) and write SpecStatementReader, which splits a page into its prose statements, each with the line it starts on, as the interface pins it. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, main flow step 3: a statement under a length limit, each finding naming its page and line), BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md), repository layout (docs/specs/03-technical/repository-layout.md: module/spec/ holds the specifications).

Read SpecDocument (src/hscaffold/module/spec/tree/document/document.py) without changing it: T3.37 holds that file. Use its masked text, headings(), breadcrumb(), footer() and LINK_IN_TEXT.

AGENT.md: one class per file; patterns as ClassVar constants, no module-level code; a Google docstring on every method, private ones included; the logger stored by the class; DEBUG logs for the small steps, under the silent-function rule (a method of several statements logs).

Edit no other file, and report a blocking file in blocked_by (TKT-19).

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.statement.statement` (file src/hscaffold/module/spec/wording/statement/statement.py):
class SpecStatementReader: splits a page into its prose statements, each with the line it starts on.
- LIST_MARKER: ClassVar[str] = r"^\s*(?:[-*+]|\d+[.)])\s+"
- QUOTE_MARKER: ClassVar[str] = r"^\s*>\s?"
- TABLE_ROW: ClassVar[str] = r"^\s*\|"
- SENTENCE_END: ClassVar[str] = r"(?&lt;=[.!?])\s+(?=\S)"
- def __init__(self, logger: Optional[Logger] = None) -> None
- def statements(self, document: SpecDocument) -> List[Tuple[int, str]]
  - Reads document.masked split on line breaks, where fenced code, comments and inline code are already blanked and line numbers are kept.
  - Leaves out:
    - blank lines;
    - heading lines (the lines of document.headings());
    - table rows (TABLE_ROW);
    - the breadcrumb and footer lines: a line whose stripped text equals document.breadcrumb() or document.footer().
  - Consecutive kept lines form one paragraph. A line that starts with LIST_MARKER starts a new paragraph.
  - LIST_MARKER and QUOTE_MARKER are removed and each line is stripped. The lines are joined with one space, and every link [text](target) is replaced by its text (SpecDocument.LINK_IN_TEXT, group 1).
  - Each paragraph is split into sentences at SENTENCE_END.
  - Returns, for each statement, the line where it starts (counted from 1) and its stripped text, in page order. Empty statements are left out.
- def words(self, text: str) -> int: the number of whitespace-separated tokens of text that hold at least one letter or digit.
- Raises nothing.

It is built on SpecDocument(path: Path, relative: str, text: str, logger: Optional[Logger] = None) of hscaffold.module.spec.tree.document.document, which provides masked: str, headings() -> List[Tuple[int, int, str]] (line, level, text), breadcrumb() -> Optional[str], footer() -> Optional[str] and LINK_IN_TEXT: ClassVar[str].

### <a id="k09"></a>K09: Wording catalogue data and its reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K08](#k08), [K10](#k10) | [K11](#k11), [K12](#k12), [K16](#k16), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/app.yaml`
- `src/hscaffold/module/spec/wording/catalog/__init__.py`
- `src/hscaffold/module/spec/wording/catalog/catalog.py`
- `src/hscaffold/module/spec/wording/exception/__init__.py`
- `src/hscaffold/module/spec/wording/exception/wording_errors.py`

**Done when:** `uv run pytest tests/module/spec/wording/catalog tests/module/spec/wording/exception -n 2` passes; `uv run ruff check src/hscaffold/module/spec/wording` and `uv run mypy src/hscaffold/module/spec/wording` pass; `uv run pytest tests/convention -n 2` passes; `uv run pytest tests/module/spec -n 2` passes unchanged.

**Brief:**

Add the section spec-wording to src/hscaffold/conf/app.yaml with the shipped values of the interface, and write WordingCatalogSection, which reads it into a WordingCatalog, together with the error family SEWordingError and SEWordingCatalogUnreadable. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, main flow step 3 and its Proposed defaults: the 60-word limit and the vague words), BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md, the quality words of its Examples), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md: the list and the limit are data, never code).

Add the section at the end of app.yaml, beside the other spec-* sections, as one section of its own (AGENT.md, Data names: kebab-case keys; YAML only in conf/). Change nothing else in the file.

Model the reader on src/hscaffold/module/spec/page/kind/kind.py (_section_data): use AppConfigFile(path).section(SECTION), catch SEAppConfigUnreadable, SEAppConfigSectionMissing and SEInvalidWordingCatalogException, log at ERROR with type(error).__name__, and raise SEWordingCatalogUnreadable(message, action) from error. Model the error file on src/hscaffold/module/spec/clarification/exception/clarification_errors.py.

AGENT.md: one class per file, a Google docstring on every class and method, the logger stored by the class, lazy log arguments, British English, async after sync. src/hscaffold/module/spec/wording/__init__.py belongs to K10, which runs before you. Edit no other file; report a blocking file in blocked_by (TKT-19).

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.catalog.catalog` (file src/hscaffold/module/spec/wording/catalog/catalog.py):
class WordingCatalogSection: reads the settings of the wording checks from the engine's app.yaml.
- SECTION: ClassVar[str] = "spec-wording"
- def __init__(self, path: Optional[Path] = None, logger: Optional[Logger] = None) -> None. path is the app.yaml to read, the one shipped with the engine when None, handed to AppConfigFile(path).
- def catalog(self) -> WordingCatalog. It reads the section through AppConfigFile(path).section(SECTION) and validates it as WordingCatalog.
  - Raises SEWordingCatalogUnreadable when app.yaml cannot be read (SEAppConfigUnreadable), has no such section (SEAppConfigSectionMissing), or the section is refused (SEInvalidWordingCatalogException). The cause is kept with `from error`.
  - Logs ERROR before raising and INFO once the section is read.

Module `hscaffold.module.spec.wording.exception` (file exception/__init__.py) re-exports, in a sorted `__all__`, the classes of `wording_errors.py`:
- class SEWordingError(SEError), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE. SEError comes from hscaffold.core.exception, and ExitCode from hscaffold.core.exception.enums.
- class SEWordingCatalogUnreadable(SEWordingError), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. Raised as SEWordingCatalogUnreadable(message, action).

The shipped data is the section `spec-wording` of src/hscaffold/conf/app.yaml:
spec-wording:
  requirement-kinds: [req]
  statement-heading: Statement
  scenario-headings: [Acceptance criteria]
  empty-bodies: ["None", "None."]
  requirement-words: [SHALL, MUST]
  placeholders: [TBD]
  vague-words: [quickly, user-friendly, etc., as appropriate]
  quality-words: [fast, secure, reliable]
  statement-length-words: 60

It is built on:
- WordingCatalog of hscaffold.model.module.spec.wording.catalog.catalog. Its fields are all required: requirement_kinds: List[str], statement_heading: str, scenario_headings: List[str], empty_bodies: List[str], requirement_words: List[str], placeholders: List[str], vague_words: List[str], quality_words: List[str] and statement_length_words: int, with kebab-case aliases.
- Its exceptions in hscaffold.model.module.spec.wording.catalog.exception: the base SEInvalidWordingCatalogException, and SEWordingCatalogInvalidWords for a word named twice.
- AppConfigFile(path: Optional[Path] = None) of hscaffold.core.config.app.file, with section(*keys: str) -> JsonValue.
- SEAppConfigSectionMissing and SEAppConfigUnreadable of hscaffold.core.config.app.exception.

### <a id="k15"></a>K15: READMEs of the wording catalogue model and of model/module/spec

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K08](#k08) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/wording/README.md`
- `src/hscaffold/model/module/spec/wording/.graphify/`
- `src/hscaffold/model/module/spec/wording/.graphify/graph.svg`
- `src/hscaffold/model/module/spec/README.md`
- `src/hscaffold/model/module/spec/.graphify/`
- `src/hscaffold/model/module/spec/.graphify/graph.svg`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec/wording` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` print nothing.

**Brief:**

Write src/hscaffold/model/module/spec/wording/README.md in the shape of the readme skill (.claude/skills/readme/) and of the root README: header, sections in order, prose on how the WordingCatalog model validates the section spec-wording of app.yaml, a Mermaid diagram, and the graphify graph drawn with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/spec/wording`. Document:
- each field with its kebab-case key and its rule;
- the exceptions of wording_catalog_exceptions.py;
- that a word list naming a word twice is refused (UC-F4-08, E2);
- that no field has a default, because the values are data of app.yaml (D47).

Then update src/hscaffold/model/module/spec/README.md, the README of the folder above (TKT-29): add the new wording/ folder where it lists its sub-folders and to its Mermaid diagram, in one or two sentences, and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/spec`. Keep everything else in that README as it is: T3.37 wrote parts of it, and this ticket starts only once T3.37 has released it.

Link UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md), BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and the repository layout (docs/specs/03-technical/repository-layout.md).

Plain British English, no em dash. Edit no other file.

### <a id="k11"></a>K11: Wording check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K09](#k09), [K10](#k10) | [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/wording/wording.py`

**Done when:** `uv run pytest tests/module/spec/wording/test_wording.py -n 2` passes; `uv run ruff check src/hscaffold/module/spec/wording` and `uv run mypy src/hscaffold/module/spec/wording` pass; `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write WordingCheck, a SemanticCheck that asks about the missing SHALL or MUST, the missing scenario, a TBD left, a statement over the length limit and each vague word, exactly as the interface pins it. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, main flow steps 3 and 7, acceptance criteria 1 and 2, and the non-functional note that questions are sorted by page then line), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md: only ask, never write a page, never change the exit code), E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md: at least two options, the recommended one first), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Subclass SemanticCheck (src/hscaffold/module/spec/check/semantic/semantic.py) and build each finding with its _clarification helper. Every word, heading and limit comes from the WordingCatalog, never from code. Read the catalogue lazily through WordingCatalogSection when none is given. Option labels and finding texts are ClassVar templates under Attributes:.

Do not add a 'keep as it is' option: SpecClarification offers the keep and skip answers and the free option itself. Propose no edit. Read SpecTree and SpecDocument without changing them: T3.37 holds document.py.

AGENT.md: Google docstrings on every method, private helpers starting with an underscore under the Internal banner, lazy logs (INFO for the count, DEBUG per page), match/case on enums where a branch is needed, British English. Edit no other file, and report a blocking file in blocked_by (TKT-19).

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.wording` (file src/hscaffold/module/spec/wording/wording.py):
class WordingCheck(SemanticCheck): the wording check of UC-F4-08. It looks at the requirement words, the scenario, the placeholders, the length of each statement and the vague words.
- NAME: ClassVar[ClarificationCheck] = ClarificationCheck.WORDING
- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog (Optional[WordingCatalog]), reader (SpecStatementReader) and logger. With catalog None, the first call of questions() reads WordingCatalogSection().catalog() and keeps it.
- def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]
  - Raises SEWordingCatalogUnreadable (from hscaffold.module.spec.wording.exception) when catalog is None and the shipped section cannot be read.
  - Never writes a file. It reads every page of tree.pages(), and does not read config.
  - Each finding is built with SemanticCheck._clarification(document, line, finding, options): check wording, page document.relative, at least two options, the recommended one first (recommended 1), and no option holding an edit.
  - There are five kinds of finding:
    1. Requirement words. It applies to a page whose kind, tree.kind_of(document), has its code in catalog.requirement_kinds and that has a level-two section whose heading, without its # marks and spaces, equals catalog.statement_heading case-insensitively. When that section's body holds none of catalog.requirement_words as a whole word, case-insensitively, there is one finding.
       - Line: the first non-blank line of the body, or the heading line when the body is blank.
       - Text: "The requirement uses none of SHALL, MUST.", the catalogue's words joined by ", ".
       - Options: "Write it with &lt;word>", one for each requirement word in catalogue order. When the catalogue holds only one word, a second option, "Link an open question instead".
    2. Scenario. It applies to the same requirement pages. There is one finding when no level-two section heading equals one of catalog.scenario_headings case-insensitively, or when the body of every such section, stripped, is empty or in catalog.empty_bodies.
       - Line: the heading line of that section; when there is none, the statement heading line; when there is none either, line 1.
       - Text: "The requirement has no scenario under Acceptance criteria.", the headings joined by " or ".
       - Options: "Add a scenario under Acceptance criteria" and "Link the test that proves it".
    3. Placeholders, on every page. There is one finding per line and per word of catalog.placeholders that document.matches(r"(?&lt;![\w-])" + re.escape(word) + r"(?![\w-])") finds. The match is case-sensitive.
       - Text: '"TBD" is left on this line.'
       - Options: "Replace TBD with the missing fact" and "Link an open question instead".
    4. Length, on every page. There is one finding for each statement of reader.statements(document) for which reader.words(text) > catalog.statement_length_words.
       - Line: the statement's line.
       - Text: "The statement has 72 words, over the limit of 60."
       - Options: "Split it into shorter statements" and "Shorten it".
    5. Vague words, on every page. There is one finding per line and per word of catalog.vague_words that document.matches(r"(?i)(?&lt;![\w-])" + re.escape(word) + r"(?![\w-])") finds.
       - Text: '"quickly" is vague.', with the word as the catalogue writes it.
       - Options: 'Replace "quickly" with a measure' and 'Add "quickly" to the glossary'.
  - The list is sorted by page, line and finding text, so two runs give the same list. A page with no finding gives none.
  - Logs at INFO the number of findings, and at DEBUG the findings of each page.

It is built on:
- SemanticCheck of hscaffold.module.spec.check.semantic.semantic: NAME, _clarification(document, line, finding, options) and the abstract questions(tree, config).
- ClarificationCheck of hscaffold.model.module.spec.clarification.enums.
- ClarificationFinding (check, page, line, finding, options, recommended) of hscaffold.model.module.spec.clarification.finding.finding, and ClarificationOption (label, reason, edit, free) of hscaffold.model.module.spec.clarification.option.option.
- HarnessConfig of hscaffold.model.core.config.harness.config.config.
- SpecTree (pages(), kind_of(document) -> Optional[SpecKind] with code) of hscaffold.module.spec.tree.tree.
- SpecDocument (relative, sections() -> List[Tuple[int, str, str]] as line, heading and body, matches(pattern) -> List[Tuple[int, str]]) of hscaffold.module.spec.tree.document.document.
- WordingCatalog (the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words) of hscaffold.model.module.spec.wording.catalog.catalog.
- WordingCatalogSection().catalog() of hscaffold.module.spec.wording.catalog.catalog.
- SpecStatementReader (statements(document) -> List[Tuple[int, str]], words(text) -> int) of hscaffold.module.spec.wording.statement.statement.

### <a id="k12"></a>K12: Measure check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K09](#k09), [K10](#k10) | [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/wording/measure/__init__.py`
- `src/hscaffold/module/spec/wording/measure/measure.py`

**Done when:** `uv run pytest tests/module/spec/wording/measure -n 2` passes; `uv run ruff check src/hscaffold/module/spec/wording` and `uv run mypy src/hscaffold/module/spec/wording` pass; `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write MeasureCheck, a SemanticCheck that asks which measure and which target for a quality word that has neither, exactly as the interface pins it. Specs: BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md: the Examples, the options taken from the page's other numbers with the recommended one first, and the Exception that a requirement a test proves true or false needs no target), UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, main flow step 4), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Subclass SemanticCheck (src/hscaffold/module/spec/check/semantic/semantic.py) and build each finding with its _clarification helper. The quality words come from the WordingCatalog, read lazily through WordingCatalogSection when none is given. Option labels and the finding text are ClassVar templates under Attributes:.

Do not add a 'keep the word' option: SpecClarification offers keep, skip and the free option itself. Propose no edit.

AGENT.md: Google docstrings, the Internal banner then the Public banner, lazy logs (INFO for the count), British English. Edit no other file, and report a blocking file in blocked_by (TKT-19).

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.measure.measure` (file src/hscaffold/module/spec/wording/measure/measure.py):
class MeasureCheck(SemanticCheck): the measure check of BR-F4-09, which asks about a quality word that has no measure and no target.
- NAME: ClassVar[ClarificationCheck] = ClarificationCheck.MEASURE
- TARGET: ClassVar[str] = r"\d+(?:[.,]\d+)?(?:\s*%|\s+[A-Za-z]+)?"
- OPTIONS_MAX: ClassVar[int] = 3
- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog (Optional[WordingCatalog]), reader (SpecStatementReader) and logger. With catalog None, the first call of questions() reads WordingCatalogSection().catalog() and keeps it.
- def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]
  - Raises SEWordingCatalogUnreadable (from hscaffold.module.spec.wording.exception) when catalog is None and the shipped section cannot be read.
  - Never writes a file, and does not read config.
  - For every page of tree.pages(), it reads every statement of reader.statements(document). A statement that holds a word of catalog.quality_words and no digit gives one finding, built with SemanticCheck._clarification. A word is matched as a whole word, case-insensitively, with the pattern r"(?i)(?&lt;![\w-])" + re.escape(word) + r"(?![\w-])".
    - Check: measure. Line: the statement's line.
    - Text: '"fast" gives no measure and no target: which measure, and which target?', with the first quality word of the statement as the catalogue writes it.
    - Options, the recommended one first (recommended 1): first "Give it the target &lt;target>" for each distinct match of TARGET in the page's other statements, in page order, at most OPTIONS_MAX of them; then "Give a measure and a target"; then "Keep it as a requirement a test proves true or false".
  - A statement that holds a digit has a measure and a target, and passes ("The preview appears in under 3 seconds for 300 files"). A statement with no quality word passes too: a requirement that a test proves true or false needs no target (BR-F4-09, Exceptions).
  - The list is sorted by page, line and finding text. Logs at INFO the number of findings.

It is built on:
- SemanticCheck of hscaffold.module.spec.check.semantic.semantic: NAME, _clarification(document, line, finding, options) and the abstract questions(tree, config).
- ClarificationCheck of hscaffold.model.module.spec.clarification.enums.
- ClarificationFinding of hscaffold.model.module.spec.clarification.finding.finding, and ClarificationOption (label, reason, edit, free) of hscaffold.model.module.spec.clarification.option.option.
- HarnessConfig of hscaffold.model.core.config.harness.config.config.
- SpecTree (pages()) of hscaffold.module.spec.tree.tree, and SpecDocument (relative) of hscaffold.module.spec.tree.document.document.
- WordingCatalog (the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words) of hscaffold.model.module.spec.wording.catalog.catalog.
- WordingCatalogSection().catalog() of hscaffold.module.spec.wording.catalog.catalog.
- SpecStatementReader (statements(document) -> List[Tuple[int, str]], words(text) -> int) of hscaffold.module.spec.wording.statement.statement.

### <a id="k16"></a>K16: README of the engine's configuration folder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/README.md`
- `src/hscaffold/conf/.graphify/`
- `src/hscaffold/conf/.graphify/graph.svg`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` prints nothing.

**Brief:**

Update src/hscaffold/conf/README.md for the new section spec-wording of src/hscaffold/conf/app.yaml, which K09 adds (TKT-29). Where the README lists the sections of app.yaml, add spec-wording: the settings of the wording and measure checks (requirement kinds, statement heading, scenario headings, empty bodies, requirement words, placeholders, vague words, quality words and the statement length limit), read by WordingCatalogSection of src/hscaffold/module/spec/wording/catalog/catalog.py and validated by WordingCatalog of src/hscaffold/model/module/spec/wording/catalog/catalog.py. Say that the defaults are data, never code, as D47 wants. Add it to the Mermaid diagram if the README draws the sections, and redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/conf`. Keep the readme skill's shape (.claude/skills/readme/) and change nothing else in the README.

Link UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, its Proposed defaults), BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md, the quality words) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Do not edit app.yaml (K09 owns it). Plain British English, no em dash. Edit no other file.

### <a id="k13"></a>K13: Selection of the wording checks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K07](#k07), [K11](#k11), [K12](#k12) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/wording/selection/__init__.py`
- `src/hscaffold/module/spec/wording/selection/selection.py`

**Done when:** `uv run pytest tests/module/spec/wording -n 2` passes (selection and behaviour included); `uv run pytest tests/module/spec tests/command/spec -n 2` passes unchanged (AC9); `uv run ruff check src/hscaffold/module/spec/wording` and `uv run mypy src/hscaffold/module/spec/wording` pass; `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write WordingSelection, which gives the wording and measure checks a project switched on (all by default), exactly as the interface pins it. Then make the end-to-end tests of K07 pass: they run the checks through T3.32's SpecCheck and show that the exit code never changes, no page changes, plain mode prints warnings and JSON lists the questions apart. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, alternative flows A1 and A2, acceptance criteria 5, 6, 7 and 9), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Use match/case on ClarificationCheck where you branch. Create each check without passing a logger (AGENT.md, Logging). Do not change SpecCheck, SpecClarification, the command or the configuration models. If K07's tests fail because of wording.py or measure.py (owned by K11 and K12), report the file in blocked_by and do not edit it (TKT-19). Edit no other file.

Interface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.selection.selection` (file src/hscaffold/module/spec/wording/selection/selection.py):
class WordingSelection: the checks of this ticket that a project switched on.
- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog and logger.
- def checks(self, enabled: Optional[Sequence[ClarificationCheck]] = None) -> List[SemanticCheck]
  - When enabled is None, returns WordingCheck(catalog) then MeasureCheck(catalog): all are on by default (UC-F4-08 A2).
  - Otherwise, returns only those whose NAME is in enabled, in that order. An empty enabled gives []. Other members of ClarificationCheck in enabled are passed over.
  - Logs at INFO the names kept, and at DEBUG those left out. Raises nothing.

The checks it returns run in hscaffold.module.spec.check.check.SpecCheck(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger: Optional[Logger] = None).check() -> ExitCode, delivered by T3.32 and unchanged:
- the exit code comes from the structural findings alone;
- in plain mode (no terminal) each question is printed as a warning line;
- --format json prints one object {"findings": [...], "questions": [...]};
- no page is written unless the person approves an edit, and none of these checks proposes one.

WordingCheck (hscaffold.module.spec.wording.wording, NAME ClarificationCheck.WORDING) and MeasureCheck (hscaffold.module.spec.wording.measure.measure, NAME ClarificationCheck.MEASURE) each take (catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) and give questions(tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding].
- WordingCheck asks about:
  - a requirement page (kind code in catalog.requirement_kinds) whose catalog.statement_heading section holds none of catalog.requirement_words;
  - a requirement page with no non-empty catalog.scenario_headings section;
  - each word of catalog.placeholders;
  - each statement over catalog.statement_length_words words;
  - each word of catalog.vague_words.
- MeasureCheck asks about each statement that holds a word of catalog.quality_words and no digit.

WordingCatalog of hscaffold.model.module.spec.wording.catalog.catalog has the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words. Its shipped values are in the section spec-wording of src/hscaffold/conf/app.yaml: statement-length-words 60; vague-words quickly, user-friendly, etc., as appropriate; quality-words fast, secure, reliable; requirement-words SHALL, MUST; placeholders TBD; requirement-kinds req; statement-heading Statement; scenario-headings Acceptance criteria; empty-bodies None, None. (with its full stop).

### <a id="k14"></a>K14: READMEs of the wording checks and of module/spec

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/wording/README.md`
- `src/hscaffold/module/spec/wording/.graphify/`
- `src/hscaffold/module/spec/wording/.graphify/graph.svg`
- `src/hscaffold/module/spec/README.md`
- `src/hscaffold/module/spec/.graphify/`
- `src/hscaffold/module/spec/.graphify/graph.svg`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec/wording` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec` print nothing.

**Brief:**

Write src/hscaffold/module/spec/wording/README.md in the shape of the readme skill (.claude/skills/readme/) and of the root README: header, sections in order, prose on how the wording and measure checks work, a Mermaid diagram, and the graphify graph drawn with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/spec/wording`. Document:
- the five findings of WordingCheck (SHALL or MUST, scenario, TBD, length, vague words) and the measure finding of MeasureCheck;
- WordingSelection;
- the section spec-wording of src/hscaffold/conf/app.yaml (the defaults are data, never code);
- that every finding is a clarification question that never changes the exit code or a page.

Then update src/hscaffold/module/spec/README.md, the README of the folder above (TKT-29): add the new wording/ folder where it lists its sub-folders and to its Mermaid diagram, in one or two sentences, and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/spec`. Keep everything else in that README as it is: T3.37 wrote parts of it, and this ticket starts only once T3.37 has released it.

Link the specs it applies: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md), E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Say plainly that `hscaffold spec check` does not pass these checks yet, and that the harness.yaml keys specs.wording and specs.checks (Proposed) are not read yet: both wait for SpecsConfig and command/spec/spec.py, which T3.37 holds.

Plain British English, no em dash. Edit no other file.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the WordingCatalog model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/spec/wording/catalog/test_catalog.py"
    ],
    "brief": "Write the tests of the new Pydantic model WordingCatalog, which holds the settings of the wording and measure checks: the vague words, the quality words and the length limit, as data and never code. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, E2: a vague-word list that names a word twice or is not a list is refused), BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md, the list and the limit are data), and the repository layout (docs/specs/03-technical/repository-layout.md: tests/ mirrors src/).\n\nWrite one TestWordingCatalog class in tests/model/module/spec/wording/catalog/test_catalog.py with the six tests of AGENT.md (Tests): test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip. Follow the pattern of tests/model/module/ticket/plan/catalog/test_catalog.py for a model whose fields are all required. test_defaults shows that no field has a default: a missing key is refused. test_none_becomes_the_default shows that None is refused by each field's own SE exception. Use pytest.mark.parametrize for these bad values:\n- a word named twice, compared case-insensitively ('Quickly' and 'quickly');\n- a word list that is not a list, an empty string, a two-line string;\n- an empty requirement_words, requirement_kinds or scenario_headings;\n- a kind code with a capital letter;\n- statement_length_words at 0, as a bool or as a string.\nEach case asserts the exact exception named in the interface. Also show that kebab-case keys are read and written (round trip by alias), that strings are stripped and the lists keep their order, and that the four word lists may be empty, except requirement_words.\n\nTests need no docstrings. No unittest.mock. Name tests as sentences.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.spec.wording.catalog.catalog` (file src/hscaffold/model/module/spec/wording/catalog/catalog.py):\n\nclass WordingCatalog(BaseModel): the `spec-wording` section of app.yaml, the settings of the wording and measure checks (UC-F4-08, BR-F4-09).\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True). Keys are in kebab-case (D38).\n- STATEMENT_LENGTH_WORDS_MIN: ClassVar[int] = 1\n- KIND_PATTERN: ClassVar[str] = r\"[a-z]+\"\n- requirement_kinds: List[str]: the kind codes whose pages are requirements (shipped: [\"req\"]). A non-empty list of distinct stripped strings, each matching KIND_PATTERN in full. Validator validate_requirement_kinds raises SEWordingCatalogInvalidKinds.\n- statement_heading: str: the level-two heading of a requirement's statement (shipped: \"Statement\"). A stripped, non-empty single line. Validator validate_statement_heading raises SEWordingCatalogInvalidStatementHeading.\n- scenario_headings: List[str]: the level-two headings that hold a requirement's scenario (shipped: [\"Acceptance criteria\"]). A non-empty list of distinct, stripped, non-empty single lines. Validator validate_scenario_headings raises SEWordingCatalogInvalidScenarioHeadings.\n- empty_bodies: List[str]: the section bodies that count as empty (shipped: [\"None\", \"None.\"]). A list, possibly empty, of distinct, stripped, non-empty single lines. Validator validate_empty_bodies raises SEWordingCatalogInvalidEmptyBodies.\n- requirement_words: List[str]: the words a requirement must use (shipped: [\"SHALL\", \"MUST\"]). Must not be empty.\n- placeholders: List[str]: the words that must not be left in a page (shipped: [\"TBD\"]). May be empty.\n- vague_words: List[str]: the vague words and phrases (shipped: [\"quickly\", \"user-friendly\", \"etc.\", \"as appropriate\"]). May be empty.\n- quality_words: List[str]: the quality words that need a measure and a target (shipped: [\"fast\", \"secure\", \"reliable\"]). May be empty.\n- The four word lists (requirement_words, placeholders, vague_words, quality_words) share one validator, validate_words. Each must be a list of stripped, non-empty, single-line strings, with no word twice when compared case-insensitively. It raises SEWordingCatalogInvalidWords, whose message names the field.\n- statement_length_words: int: the most words one statement may hold (shipped: 60). An int >= STATEMENT_LENGTH_WORDS_MIN. A bool is refused. Validator validate_statement_length_words raises SEWordingCatalogInvalidLength.\n- No field has a default: every value is data of app.yaml, never code. Pydantic refuses a missing key, and None is refused by the field's own SE exception.\n- Strings are stripped, and the lists keep their order.\n\nModule `hscaffold.model.module.spec.wording.catalog.exception` (file exception/__init__.py) re-exports, in a sorted `__all__`, the classes of `wording_catalog_exceptions.py`:\n- class SEInvalidWordingCatalogException(SEInvalidModelException): first in the file. SEInvalidModelException comes from hscaffold.core.exception.\n- class SEWordingCatalogInvalidEmptyBodies(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidKinds(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidLength(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidScenarioHeadings(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidStatementHeading(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidWords(SEInvalidWordingCatalogException)\nEach is raised as SEX(message, action), with the message \"Invalid <field>: {value!r}.\" and an action starting \"Must be\".",
    "done_when": "`uv run ruff check tests/model/module/spec/wording/catalog/test_catalog.py` passes, and `uv run pytest tests/model/module/spec/wording/catalog/test_catalog.py -n 2` fails only because the module hscaffold.model.module.spec.wording.catalog.catalog does not exist yet.",
    "interface": "Module `hscaffold.model.module.spec.wording.catalog.catalog` (file src/hscaffold/model/module/spec/wording/catalog/catalog.py):\n\nclass WordingCatalog(BaseModel): the `spec-wording` section of app.yaml, the settings of the wording and measure checks (UC-F4-08, BR-F4-09).\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True). Keys are in kebab-case (D38).\n- STATEMENT_LENGTH_WORDS_MIN: ClassVar[int] = 1\n- KIND_PATTERN: ClassVar[str] = r\"[a-z]+\"\n- requirement_kinds: List[str]: the kind codes whose pages are requirements (shipped: [\"req\"]). A non-empty list of distinct stripped strings, each matching KIND_PATTERN in full. Validator validate_requirement_kinds raises SEWordingCatalogInvalidKinds.\n- statement_heading: str: the level-two heading of a requirement's statement (shipped: \"Statement\"). A stripped, non-empty single line. Validator validate_statement_heading raises SEWordingCatalogInvalidStatementHeading.\n- scenario_headings: List[str]: the level-two headings that hold a requirement's scenario (shipped: [\"Acceptance criteria\"]). A non-empty list of distinct, stripped, non-empty single lines. Validator validate_scenario_headings raises SEWordingCatalogInvalidScenarioHeadings.\n- empty_bodies: List[str]: the section bodies that count as empty (shipped: [\"None\", \"None.\"]). A list, possibly empty, of distinct, stripped, non-empty single lines. Validator validate_empty_bodies raises SEWordingCatalogInvalidEmptyBodies.\n- requirement_words: List[str]: the words a requirement must use (shipped: [\"SHALL\", \"MUST\"]). Must not be empty.\n- placeholders: List[str]: the words that must not be left in a page (shipped: [\"TBD\"]). May be empty.\n- vague_words: List[str]: the vague words and phrases (shipped: [\"quickly\", \"user-friendly\", \"etc.\", \"as appropriate\"]). May be empty.\n- quality_words: List[str]: the quality words that need a measure and a target (shipped: [\"fast\", \"secure\", \"reliable\"]). May be empty.\n- The four word lists (requirement_words, placeholders, vague_words, quality_words) share one validator, validate_words. Each must be a list of stripped, non-empty, single-line strings, with no word twice when compared case-insensitively. It raises SEWordingCatalogInvalidWords, whose message names the field.\n- statement_length_words: int: the most words one statement may hold (shipped: 60). An int >= STATEMENT_LENGTH_WORDS_MIN. A bool is refused. Validator validate_statement_length_words raises SEWordingCatalogInvalidLength.\n- No field has a default: every value is data of app.yaml, never code. Pydantic refuses a missing key, and None is refused by the field's own SE exception.\n- Strings are stripped, and the lists keep their order.\n\nModule `hscaffold.model.module.spec.wording.catalog.exception` (file exception/__init__.py) re-exports, in a sorted `__all__`, the classes of `wording_catalog_exceptions.py`:\n- class SEInvalidWordingCatalogException(SEInvalidModelException): first in the file. SEInvalidModelException comes from hscaffold.core.exception.\n- class SEWordingCatalogInvalidEmptyBodies(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidKinds(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidLength(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidScenarioHeadings(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidStatementHeading(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidWords(SEInvalidWordingCatalogException)\nEach is raised as SEX(message, action), with the message \"Invalid <field>: {value!r}.\" and an action starting \"Must be\".",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the wording catalogue reader, its errors and the shipped data",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/wording/catalog/test_catalog.py",
      "tests/module/spec/wording/exception/test_wording_errors.py"
    ],
    "brief": "Write the tests of WordingCatalogSection, which reads the section spec-wording of the engine's app.yaml into a WordingCatalog, and of the wording error family. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, main flow step 3 and its Proposed defaults: a 60-word limit and the vague words \"quickly\", \"user-friendly\", \"etc.\", \"as appropriate\"), BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md, the quality words \"fast\", \"secure\", \"reliable\"), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md, the list and the limit are data, never code).\n\nIn tests/module/spec/wording/catalog/test_catalog.py, write one TestWordingCatalogSection class:\n- The shipped app.yaml gives the defaults of the interface: statement_length_words 60, the four vague words, the three quality words, requirement words SHALL and MUST, the placeholder TBD, the requirement kind req, the Statement and Acceptance criteria headings, and the empty bodies None and None. (with its full stop).\n- With a path to a temporary app.yaml (tmp_path) whose section is missing, which is not YAML, or whose section names a vague word twice, catalog() raises SEWordingCatalogUnreadable, and the cause (__cause__) is kept.\n- A temporary app.yaml with a statement-length-words of 5 gives 5: the limit is data.\n\nIn tests/module/spec/wording/exception/test_wording_errors.py, write one TestWordingErrors class: SEWordingCatalogUnreadable subclasses SEWordingError, which subclasses SEError, and both have the EXIT_CODE of the interface. Follow tests/module/spec/clarification/exception/test_clarification_errors.py.\n\nAGENT.md, Tests: no unittest.mock, tests named as sentences, one Test class per file.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.catalog.catalog` (file src/hscaffold/module/spec/wording/catalog/catalog.py):\nclass WordingCatalogSection: reads the settings of the wording checks from the engine's app.yaml.\n- SECTION: ClassVar[str] = \"spec-wording\"\n- def __init__(self, path: Optional[Path] = None, logger: Optional[Logger] = None) -> None. path is the app.yaml to read, the one shipped with the engine when None, handed to AppConfigFile(path).\n- def catalog(self) -> WordingCatalog. It reads the section through AppConfigFile(path).section(SECTION) and validates it as WordingCatalog.\n  - Raises SEWordingCatalogUnreadable when app.yaml cannot be read (SEAppConfigUnreadable), has no such section (SEAppConfigSectionMissing), or the section is refused (SEInvalidWordingCatalogException). The cause is kept with `from error`.\n  - Logs ERROR before raising and INFO once the section is read.\n\nModule `hscaffold.module.spec.wording.exception` (file exception/__init__.py) re-exports, in a sorted `__all__`, the classes of `wording_errors.py`:\n- class SEWordingError(SEError), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE. SEError comes from hscaffold.core.exception, and ExitCode from hscaffold.core.exception.enums.\n- class SEWordingCatalogUnreadable(SEWordingError), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. Raised as SEWordingCatalogUnreadable(message, action).\n\nThe shipped data is the section `spec-wording` of src/hscaffold/conf/app.yaml:\nspec-wording:\n  requirement-kinds: [req]\n  statement-heading: Statement\n  scenario-headings: [Acceptance criteria]\n  empty-bodies: [\"None\", \"None.\"]\n  requirement-words: [SHALL, MUST]\n  placeholders: [TBD]\n  vague-words: [quickly, user-friendly, etc., as appropriate]\n  quality-words: [fast, secure, reliable]\n  statement-length-words: 60\n\nIt is built on:\n- WordingCatalog of hscaffold.model.module.spec.wording.catalog.catalog. Its fields are all required: requirement_kinds: List[str], statement_heading: str, scenario_headings: List[str], empty_bodies: List[str], requirement_words: List[str], placeholders: List[str], vague_words: List[str], quality_words: List[str] and statement_length_words: int, with kebab-case aliases.\n- Its exceptions in hscaffold.model.module.spec.wording.catalog.exception: the base SEInvalidWordingCatalogException, and SEWordingCatalogInvalidWords for a word named twice.\n- AppConfigFile(path: Optional[Path] = None) of hscaffold.core.config.app.file, with section(*keys: str) -> JsonValue.\n- SEAppConfigSectionMissing and SEAppConfigUnreadable of hscaffold.core.config.app.exception.",
    "done_when": "`uv run ruff check tests/module/spec/wording/catalog/test_catalog.py tests/module/spec/wording/exception/test_wording_errors.py` passes, and `uv run pytest tests/module/spec/wording/catalog tests/module/spec/wording/exception -n 2` fails only because hscaffold.module.spec.wording.catalog.catalog and hscaffold.module.spec.wording.exception do not exist yet.",
    "interface": "Module `hscaffold.module.spec.wording.catalog.catalog` (file src/hscaffold/module/spec/wording/catalog/catalog.py):\nclass WordingCatalogSection: reads the settings of the wording checks from the engine's app.yaml.\n- SECTION: ClassVar[str] = \"spec-wording\"\n- def __init__(self, path: Optional[Path] = None, logger: Optional[Logger] = None) -> None. path is the app.yaml to read, the one shipped with the engine when None, handed to AppConfigFile(path).\n- def catalog(self) -> WordingCatalog. It reads the section through AppConfigFile(path).section(SECTION) and validates it as WordingCatalog.\n  - Raises SEWordingCatalogUnreadable when app.yaml cannot be read (SEAppConfigUnreadable), has no such section (SEAppConfigSectionMissing), or the section is refused (SEInvalidWordingCatalogException). The cause is kept with `from error`.\n  - Logs ERROR before raising and INFO once the section is read.\n\nModule `hscaffold.module.spec.wording.exception` (file exception/__init__.py) re-exports, in a sorted `__all__`, the classes of `wording_errors.py`:\n- class SEWordingError(SEError), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE. SEError comes from hscaffold.core.exception, and ExitCode from hscaffold.core.exception.enums.\n- class SEWordingCatalogUnreadable(SEWordingError), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. Raised as SEWordingCatalogUnreadable(message, action).\n\nThe shipped data is the section `spec-wording` of src/hscaffold/conf/app.yaml:\nspec-wording:\n  requirement-kinds: [req]\n  statement-heading: Statement\n  scenario-headings: [Acceptance criteria]\n  empty-bodies: [\"None\", \"None.\"]\n  requirement-words: [SHALL, MUST]\n  placeholders: [TBD]\n  vague-words: [quickly, user-friendly, etc., as appropriate]\n  quality-words: [fast, secure, reliable]\n  statement-length-words: 60\n\nIt is built on:\n- WordingCatalog of hscaffold.model.module.spec.wording.catalog.catalog. Its fields are all required: requirement_kinds: List[str], statement_heading: str, scenario_headings: List[str], empty_bodies: List[str], requirement_words: List[str], placeholders: List[str], vague_words: List[str], quality_words: List[str] and statement_length_words: int, with kebab-case aliases.\n- Its exceptions in hscaffold.model.module.spec.wording.catalog.exception: the base SEInvalidWordingCatalogException, and SEWordingCatalogInvalidWords for a word named twice.\n- AppConfigFile(path: Optional[Path] = None) of hscaffold.core.config.app.file, with section(*keys: str) -> JsonValue.\n- SEAppConfigSectionMissing and SEAppConfigUnreadable of hscaffold.core.config.app.exception.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the statement reader",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/wording/statement/test_statement.py"
    ],
    "brief": "Write the tests of SpecStatementReader, which splits a specification page into its prose statements, each with the line it starts on. The wording check uses it for the length limit, and the measure check for its statements. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, main flow step 3: a statement must stay under a length limit, and each finding names the page and line), BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md).\n\nWrite one TestSpecStatementReader class in tests/module/spec/wording/statement/test_statement.py. Build each SpecDocument directly with SpecDocument(path, relative, text) from a page text written in the test. Show that:\n- two sentences of one paragraph are two statements, each on the line it starts on;\n- a sentence that runs over two lines is one statement on its first line;\n- each list item is its own paragraph;\n- headings, table rows, blank lines, fenced code blocks, HTML comments, inline code and the breadcrumb and footer lines give no statement;\n- a link [text](target) counts as its text;\n- words() counts whitespace-separated tokens that hold a letter or a digit (so '-' and '|' are not words).\n\nAGENT.md, Tests: no unittest.mock, tests named as sentences.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.statement.statement` (file src/hscaffold/module/spec/wording/statement/statement.py):\nclass SpecStatementReader: splits a page into its prose statements, each with the line it starts on.\n- LIST_MARKER: ClassVar[str] = r\"^\\s*(?:[-*+]|\\d+[.)])\\s+\"\n- QUOTE_MARKER: ClassVar[str] = r\"^\\s*>\\s?\"\n- TABLE_ROW: ClassVar[str] = r\"^\\s*\\|\"\n- SENTENCE_END: ClassVar[str] = r\"(?<=[.!?])\\s+(?=\\S)\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def statements(self, document: SpecDocument) -> List[Tuple[int, str]]\n  - Reads document.masked split on line breaks, where fenced code, comments and inline code are already blanked and line numbers are kept.\n  - Leaves out:\n    - blank lines;\n    - heading lines (the lines of document.headings());\n    - table rows (TABLE_ROW);\n    - the breadcrumb and footer lines: a line whose stripped text equals document.breadcrumb() or document.footer().\n  - Consecutive kept lines form one paragraph. A line that starts with LIST_MARKER starts a new paragraph.\n  - LIST_MARKER and QUOTE_MARKER are removed and each line is stripped. The lines are joined with one space, and every link [text](target) is replaced by its text (SpecDocument.LINK_IN_TEXT, group 1).\n  - Each paragraph is split into sentences at SENTENCE_END.\n  - Returns, for each statement, the line where it starts (counted from 1) and its stripped text, in page order. Empty statements are left out.\n- def words(self, text: str) -> int: the number of whitespace-separated tokens of text that hold at least one letter or digit.\n- Raises nothing.\n\nIt is built on SpecDocument(path: Path, relative: str, text: str, logger: Optional[Logger] = None) of hscaffold.module.spec.tree.document.document, which provides masked: str, headings() -> List[Tuple[int, int, str]] (line, level, text), breadcrumb() -> Optional[str], footer() -> Optional[str] and LINK_IN_TEXT: ClassVar[str].",
    "done_when": "`uv run ruff check tests/module/spec/wording/statement/test_statement.py` passes, and `uv run pytest tests/module/spec/wording/statement -n 2` fails only because hscaffold.module.spec.wording.statement.statement does not exist yet.",
    "interface": "Module `hscaffold.module.spec.wording.statement.statement` (file src/hscaffold/module/spec/wording/statement/statement.py):\nclass SpecStatementReader: splits a page into its prose statements, each with the line it starts on.\n- LIST_MARKER: ClassVar[str] = r\"^\\s*(?:[-*+]|\\d+[.)])\\s+\"\n- QUOTE_MARKER: ClassVar[str] = r\"^\\s*>\\s?\"\n- TABLE_ROW: ClassVar[str] = r\"^\\s*\\|\"\n- SENTENCE_END: ClassVar[str] = r\"(?<=[.!?])\\s+(?=\\S)\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def statements(self, document: SpecDocument) -> List[Tuple[int, str]]\n  - Reads document.masked split on line breaks, where fenced code, comments and inline code are already blanked and line numbers are kept.\n  - Leaves out:\n    - blank lines;\n    - heading lines (the lines of document.headings());\n    - table rows (TABLE_ROW);\n    - the breadcrumb and footer lines: a line whose stripped text equals document.breadcrumb() or document.footer().\n  - Consecutive kept lines form one paragraph. A line that starts with LIST_MARKER starts a new paragraph.\n  - LIST_MARKER and QUOTE_MARKER are removed and each line is stripped. The lines are joined with one space, and every link [text](target) is replaced by its text (SpecDocument.LINK_IN_TEXT, group 1).\n  - Each paragraph is split into sentences at SENTENCE_END.\n  - Returns, for each statement, the line where it starts (counted from 1) and its stripped text, in page order. Empty statements are left out.\n- def words(self, text: str) -> int: the number of whitespace-separated tokens of text that hold at least one letter or digit.\n- Raises nothing.\n\nIt is built on SpecDocument(path: Path, relative: str, text: str, logger: Optional[Logger] = None) of hscaffold.module.spec.tree.document.document, which provides masked: str, headings() -> List[Tuple[int, int, str]] (line, level, text), breadcrumb() -> Optional[str], footer() -> Optional[str] and LINK_IN_TEXT: ClassVar[str].",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the wording check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/wording/test_wording.py"
    ],
    "brief": "Write the tests of WordingCheck, the wording check of UC-F4-08. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, main flow step 3, acceptance criteria 1 and 2), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md: it only asks, and never writes a page), E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md: the check, the page and line, the finding and the options, the recommended one first), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWrite one TestWordingCheck class in tests/module/spec/wording/test_wording.py. Build a SpecTree in tmp_path: SpecTree(base), then tree.add(path) for each page. Name a requirement page so that tree.kind_of gives the kind code req, for example 03-technical/t01-engine-core/requirements/req-t01-09-respond.md; see tests/module/spec/check/helpers.py for how a tree and a HarnessConfig are built. Pass an explicit WordingCatalog built in the test, with the shipped values, so that the tests do not depend on app.yaml. Add one test with catalog=None that reads the shipped section.\n\nCover:\n- (AC1) A requirement whose Statement says \"The engine SHOULD respond quickly.\" and whose Acceptance criteria section is \"None\" gives exactly three findings, all with check wording and the page's relative path:\n  - the missing SHALL or MUST, on the statement's line;\n  - the missing scenario, on the Acceptance criteria heading line;\n  - the word \"quickly\", on its line, with the word in the finding text.\n- A requirement with \"MUST\" (and one with lower-case \"must\") and a filled Acceptance criteria section gives no requirement-word or scenario finding.\n- A requirement with no Acceptance criteria section is asked about once.\n- A page that is not a requirement is not asked about SHALL, MUST or a scenario.\n- (AC2) A page with TBD gives one finding on that line, and no file of the tree changes. Compare the bytes of every file before and after. TBD inside a code block or inline code is not asked about, and neither is TBDX.\n- (AC3) A statement over statement_length_words is asked about on its first line, and the finding gives the count and the limit. A catalogue with statement_length_words=5 flags a 6-word statement that the shipped 60 lets pass: the limit is data.\n- Vague words are matched case-insensitively as whole words or phrases (\"as appropriate\", \"etc.\"), but not inside another word (\"quicklyness\" is not asked about).\n- Every finding has at least two options and recommended 1, and the findings are sorted by page, then line.\n\nAssert the check, page, line, count and the word or number a finding names, not the exact sentences. No unittest.mock.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.wording` (file src/hscaffold/module/spec/wording/wording.py):\nclass WordingCheck(SemanticCheck): the wording check of UC-F4-08. It looks at the requirement words, the scenario, the placeholders, the length of each statement and the vague words.\n- NAME: ClassVar[ClarificationCheck] = ClarificationCheck.WORDING\n- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog (Optional[WordingCatalog]), reader (SpecStatementReader) and logger. With catalog None, the first call of questions() reads WordingCatalogSection().catalog() and keeps it.\n- def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]\n  - Raises SEWordingCatalogUnreadable (from hscaffold.module.spec.wording.exception) when catalog is None and the shipped section cannot be read.\n  - Never writes a file. It reads every page of tree.pages(), and does not read config.\n  - Each finding is built with SemanticCheck._clarification(document, line, finding, options): check wording, page document.relative, at least two options, the recommended one first (recommended 1), and no option holding an edit.\n  - There are five kinds of finding:\n    1. Requirement words. It applies to a page whose kind, tree.kind_of(document), has its code in catalog.requirement_kinds and that has a level-two section whose heading, without its # marks and spaces, equals catalog.statement_heading case-insensitively. When that section's body holds none of catalog.requirement_words as a whole word, case-insensitively, there is one finding.\n       - Line: the first non-blank line of the body, or the heading line when the body is blank.\n       - Text: \"The requirement uses none of SHALL, MUST.\", the catalogue's words joined by \", \".\n       - Options: \"Write it with <word>\", one for each requirement word in catalogue order. When the catalogue holds only one word, a second option, \"Link an open question instead\".\n    2. Scenario. It applies to the same requirement pages. There is one finding when no level-two section heading equals one of catalog.scenario_headings case-insensitively, or when the body of every such section, stripped, is empty or in catalog.empty_bodies.\n       - Line: the heading line of that section; when there is none, the statement heading line; when there is none either, line 1.\n       - Text: \"The requirement has no scenario under Acceptance criteria.\", the headings joined by \" or \".\n       - Options: \"Add a scenario under Acceptance criteria\" and \"Link the test that proves it\".\n    3. Placeholders, on every page. There is one finding per line and per word of catalog.placeholders that document.matches(r\"(?<![\\w-])\" + re.escape(word) + r\"(?![\\w-])\") finds. The match is case-sensitive.\n       - Text: '\"TBD\" is left on this line.'\n       - Options: \"Replace TBD with the missing fact\" and \"Link an open question instead\".\n    4. Length, on every page. There is one finding for each statement of reader.statements(document) for which reader.words(text) > catalog.statement_length_words.\n       - Line: the statement's line.\n       - Text: \"The statement has 72 words, over the limit of 60.\"\n       - Options: \"Split it into shorter statements\" and \"Shorten it\".\n    5. Vague words, on every page. There is one finding per line and per word of catalog.vague_words that document.matches(r\"(?i)(?<![\\w-])\" + re.escape(word) + r\"(?![\\w-])\") finds.\n       - Text: '\"quickly\" is vague.', with the word as the catalogue writes it.\n       - Options: 'Replace \"quickly\" with a measure' and 'Add \"quickly\" to the glossary'.\n  - The list is sorted by page, line and finding text, so two runs give the same list. A page with no finding gives none.\n  - Logs at INFO the number of findings, and at DEBUG the findings of each page.\n\nIt is built on:\n- SemanticCheck of hscaffold.module.spec.check.semantic.semantic: NAME, _clarification(document, line, finding, options) and the abstract questions(tree, config).\n- ClarificationCheck of hscaffold.model.module.spec.clarification.enums.\n- ClarificationFinding (check, page, line, finding, options, recommended) of hscaffold.model.module.spec.clarification.finding.finding, and ClarificationOption (label, reason, edit, free) of hscaffold.model.module.spec.clarification.option.option.\n- HarnessConfig of hscaffold.model.core.config.harness.config.config.\n- SpecTree (pages(), kind_of(document) -> Optional[SpecKind] with code) of hscaffold.module.spec.tree.tree.\n- SpecDocument (relative, sections() -> List[Tuple[int, str, str]] as line, heading and body, matches(pattern) -> List[Tuple[int, str]]) of hscaffold.module.spec.tree.document.document.\n- WordingCatalog (the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words) of hscaffold.model.module.spec.wording.catalog.catalog.\n- WordingCatalogSection().catalog() of hscaffold.module.spec.wording.catalog.catalog.\n- SpecStatementReader (statements(document) -> List[Tuple[int, str]], words(text) -> int) of hscaffold.module.spec.wording.statement.statement.",
    "done_when": "`uv run ruff check tests/module/spec/wording/test_wording.py` passes, and `uv run pytest tests/module/spec/wording/test_wording.py -n 2` fails only because hscaffold.module.spec.wording.wording does not exist yet.",
    "interface": "Module `hscaffold.module.spec.wording.wording` (file src/hscaffold/module/spec/wording/wording.py):\nclass WordingCheck(SemanticCheck): the wording check of UC-F4-08. It looks at the requirement words, the scenario, the placeholders, the length of each statement and the vague words.\n- NAME: ClassVar[ClarificationCheck] = ClarificationCheck.WORDING\n- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog (Optional[WordingCatalog]), reader (SpecStatementReader) and logger. With catalog None, the first call of questions() reads WordingCatalogSection().catalog() and keeps it.\n- def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]\n  - Raises SEWordingCatalogUnreadable (from hscaffold.module.spec.wording.exception) when catalog is None and the shipped section cannot be read.\n  - Never writes a file. It reads every page of tree.pages(), and does not read config.\n  - Each finding is built with SemanticCheck._clarification(document, line, finding, options): check wording, page document.relative, at least two options, the recommended one first (recommended 1), and no option holding an edit.\n  - There are five kinds of finding:\n    1. Requirement words. It applies to a page whose kind, tree.kind_of(document), has its code in catalog.requirement_kinds and that has a level-two section whose heading, without its # marks and spaces, equals catalog.statement_heading case-insensitively. When that section's body holds none of catalog.requirement_words as a whole word, case-insensitively, there is one finding.\n       - Line: the first non-blank line of the body, or the heading line when the body is blank.\n       - Text: \"The requirement uses none of SHALL, MUST.\", the catalogue's words joined by \", \".\n       - Options: \"Write it with <word>\", one for each requirement word in catalogue order. When the catalogue holds only one word, a second option, \"Link an open question instead\".\n    2. Scenario. It applies to the same requirement pages. There is one finding when no level-two section heading equals one of catalog.scenario_headings case-insensitively, or when the body of every such section, stripped, is empty or in catalog.empty_bodies.\n       - Line: the heading line of that section; when there is none, the statement heading line; when there is none either, line 1.\n       - Text: \"The requirement has no scenario under Acceptance criteria.\", the headings joined by \" or \".\n       - Options: \"Add a scenario under Acceptance criteria\" and \"Link the test that proves it\".\n    3. Placeholders, on every page. There is one finding per line and per word of catalog.placeholders that document.matches(r\"(?<![\\w-])\" + re.escape(word) + r\"(?![\\w-])\") finds. The match is case-sensitive.\n       - Text: '\"TBD\" is left on this line.'\n       - Options: \"Replace TBD with the missing fact\" and \"Link an open question instead\".\n    4. Length, on every page. There is one finding for each statement of reader.statements(document) for which reader.words(text) > catalog.statement_length_words.\n       - Line: the statement's line.\n       - Text: \"The statement has 72 words, over the limit of 60.\"\n       - Options: \"Split it into shorter statements\" and \"Shorten it\".\n    5. Vague words, on every page. There is one finding per line and per word of catalog.vague_words that document.matches(r\"(?i)(?<![\\w-])\" + re.escape(word) + r\"(?![\\w-])\") finds.\n       - Text: '\"quickly\" is vague.', with the word as the catalogue writes it.\n       - Options: 'Replace \"quickly\" with a measure' and 'Add \"quickly\" to the glossary'.\n  - The list is sorted by page, line and finding text, so two runs give the same list. A page with no finding gives none.\n  - Logs at INFO the number of findings, and at DEBUG the findings of each page.\n\nIt is built on:\n- SemanticCheck of hscaffold.module.spec.check.semantic.semantic: NAME, _clarification(document, line, finding, options) and the abstract questions(tree, config).\n- ClarificationCheck of hscaffold.model.module.spec.clarification.enums.\n- ClarificationFinding (check, page, line, finding, options, recommended) of hscaffold.model.module.spec.clarification.finding.finding, and ClarificationOption (label, reason, edit, free) of hscaffold.model.module.spec.clarification.option.option.\n- HarnessConfig of hscaffold.model.core.config.harness.config.config.\n- SpecTree (pages(), kind_of(document) -> Optional[SpecKind] with code) of hscaffold.module.spec.tree.tree.\n- SpecDocument (relative, sections() -> List[Tuple[int, str, str]] as line, heading and body, matches(pattern) -> List[Tuple[int, str]]) of hscaffold.module.spec.tree.document.document.\n- WordingCatalog (the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words) of hscaffold.model.module.spec.wording.catalog.catalog.\n- WordingCatalogSection().catalog() of hscaffold.module.spec.wording.catalog.catalog.\n- SpecStatementReader (statements(document) -> List[Tuple[int, str]], words(text) -> int) of hscaffold.module.spec.wording.statement.statement.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the measure check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/wording/measure/test_measure.py"
    ],
    "brief": "Write the tests of MeasureCheck, the check of BR-F4-09: a quality word with no measure and no target is asked about. Specs: BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md: the Examples, and the Exception that a requirement a test proves true or false needs no target), UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, main flow step 4), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md).\n\nWrite one TestMeasureCheck class in tests/module/spec/wording/measure/test_measure.py. Build a SpecTree in tmp_path (see tests/module/spec/check/helpers.py) and pass an explicit WordingCatalog with the shipped values. Add one test with catalog=None that reads the shipped section.\n\nCover:\n- (AC4) \"The tool is fast.\" gives exactly one finding: check measure, the page and the statement's line, the word \"fast\" in the text, and the recommended option first (recommended 1).\n- On a page that also says \"The preview appears in under 3 seconds for 300 files.\", the first option of that finding names \"3 seconds\": the options come from the page's other numbers.\n- With no other number on the page, the options are \"Give a measure and a target\" and \"Keep it as a requirement a test proves true or false\".\n- At most OPTIONS_MAX target options are given.\n- (AC5) \"The preview appears in under 3 seconds for 300 files.\" alone gives nothing, and neither does a requirement with no quality word that a test proves true or false (\"The command refuses an unknown ID.\").\n- \"The tool is fast: under 2 seconds.\" gives nothing.\n- \"breakfast\" is not the word \"fast\".\n- A catalogue whose quality_words is empty gives nothing.\n- No file of the tree changes.\n\nAssert the check, page, line, count and the words or numbers named, not the exact sentences. No unittest.mock.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.measure.measure` (file src/hscaffold/module/spec/wording/measure/measure.py):\nclass MeasureCheck(SemanticCheck): the measure check of BR-F4-09, which asks about a quality word that has no measure and no target.\n- NAME: ClassVar[ClarificationCheck] = ClarificationCheck.MEASURE\n- TARGET: ClassVar[str] = r\"\\d+(?:[.,]\\d+)?(?:\\s*%|\\s+[A-Za-z]+)?\"\n- OPTIONS_MAX: ClassVar[int] = 3\n- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog (Optional[WordingCatalog]), reader (SpecStatementReader) and logger. With catalog None, the first call of questions() reads WordingCatalogSection().catalog() and keeps it.\n- def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]\n  - Raises SEWordingCatalogUnreadable (from hscaffold.module.spec.wording.exception) when catalog is None and the shipped section cannot be read.\n  - Never writes a file, and does not read config.\n  - For every page of tree.pages(), it reads every statement of reader.statements(document). A statement that holds a word of catalog.quality_words and no digit gives one finding, built with SemanticCheck._clarification. A word is matched as a whole word, case-insensitively, with the pattern r\"(?i)(?<![\\w-])\" + re.escape(word) + r\"(?![\\w-])\".\n    - Check: measure. Line: the statement's line.\n    - Text: '\"fast\" gives no measure and no target: which measure, and which target?', with the first quality word of the statement as the catalogue writes it.\n    - Options, the recommended one first (recommended 1): first \"Give it the target <target>\" for each distinct match of TARGET in the page's other statements, in page order, at most OPTIONS_MAX of them; then \"Give a measure and a target\"; then \"Keep it as a requirement a test proves true or false\".\n  - A statement that holds a digit has a measure and a target, and passes (\"The preview appears in under 3 seconds for 300 files\"). A statement with no quality word passes too: a requirement that a test proves true or false needs no target (BR-F4-09, Exceptions).\n  - The list is sorted by page, line and finding text. Logs at INFO the number of findings.\n\nIt is built on:\n- SemanticCheck of hscaffold.module.spec.check.semantic.semantic: NAME, _clarification(document, line, finding, options) and the abstract questions(tree, config).\n- ClarificationCheck of hscaffold.model.module.spec.clarification.enums.\n- ClarificationFinding of hscaffold.model.module.spec.clarification.finding.finding, and ClarificationOption (label, reason, edit, free) of hscaffold.model.module.spec.clarification.option.option.\n- HarnessConfig of hscaffold.model.core.config.harness.config.config.\n- SpecTree (pages()) of hscaffold.module.spec.tree.tree, and SpecDocument (relative) of hscaffold.module.spec.tree.document.document.\n- WordingCatalog (the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words) of hscaffold.model.module.spec.wording.catalog.catalog.\n- WordingCatalogSection().catalog() of hscaffold.module.spec.wording.catalog.catalog.\n- SpecStatementReader (statements(document) -> List[Tuple[int, str]], words(text) -> int) of hscaffold.module.spec.wording.statement.statement.",
    "done_when": "`uv run ruff check tests/module/spec/wording/measure/test_measure.py` passes, and `uv run pytest tests/module/spec/wording/measure -n 2` fails only because hscaffold.module.spec.wording.measure.measure does not exist yet.",
    "interface": "Module `hscaffold.module.spec.wording.measure.measure` (file src/hscaffold/module/spec/wording/measure/measure.py):\nclass MeasureCheck(SemanticCheck): the measure check of BR-F4-09, which asks about a quality word that has no measure and no target.\n- NAME: ClassVar[ClarificationCheck] = ClarificationCheck.MEASURE\n- TARGET: ClassVar[str] = r\"\\d+(?:[.,]\\d+)?(?:\\s*%|\\s+[A-Za-z]+)?\"\n- OPTIONS_MAX: ClassVar[int] = 3\n- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog (Optional[WordingCatalog]), reader (SpecStatementReader) and logger. With catalog None, the first call of questions() reads WordingCatalogSection().catalog() and keeps it.\n- def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]\n  - Raises SEWordingCatalogUnreadable (from hscaffold.module.spec.wording.exception) when catalog is None and the shipped section cannot be read.\n  - Never writes a file, and does not read config.\n  - For every page of tree.pages(), it reads every statement of reader.statements(document). A statement that holds a word of catalog.quality_words and no digit gives one finding, built with SemanticCheck._clarification. A word is matched as a whole word, case-insensitively, with the pattern r\"(?i)(?<![\\w-])\" + re.escape(word) + r\"(?![\\w-])\".\n    - Check: measure. Line: the statement's line.\n    - Text: '\"fast\" gives no measure and no target: which measure, and which target?', with the first quality word of the statement as the catalogue writes it.\n    - Options, the recommended one first (recommended 1): first \"Give it the target <target>\" for each distinct match of TARGET in the page's other statements, in page order, at most OPTIONS_MAX of them; then \"Give a measure and a target\"; then \"Keep it as a requirement a test proves true or false\".\n  - A statement that holds a digit has a measure and a target, and passes (\"The preview appears in under 3 seconds for 300 files\"). A statement with no quality word passes too: a requirement that a test proves true or false needs no target (BR-F4-09, Exceptions).\n  - The list is sorted by page, line and finding text. Logs at INFO the number of findings.\n\nIt is built on:\n- SemanticCheck of hscaffold.module.spec.check.semantic.semantic: NAME, _clarification(document, line, finding, options) and the abstract questions(tree, config).\n- ClarificationCheck of hscaffold.model.module.spec.clarification.enums.\n- ClarificationFinding of hscaffold.model.module.spec.clarification.finding.finding, and ClarificationOption (label, reason, edit, free) of hscaffold.model.module.spec.clarification.option.option.\n- HarnessConfig of hscaffold.model.core.config.harness.config.config.\n- SpecTree (pages()) of hscaffold.module.spec.tree.tree, and SpecDocument (relative) of hscaffold.module.spec.tree.document.document.\n- WordingCatalog (the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words) of hscaffold.model.module.spec.wording.catalog.catalog.\n- WordingCatalogSection().catalog() of hscaffold.module.spec.wording.catalog.catalog.\n- SpecStatementReader (statements(document) -> List[Tuple[int, str]], words(text) -> int) of hscaffold.module.spec.wording.statement.statement.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the selection of the wording checks",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/wording/selection/test_selection.py"
    ],
    "brief": "Write the tests of WordingSelection, which gives the checks of this ticket that a project switched on. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, alternative flow A2: a check not listed does not run and asks nothing, all are on by default; acceptance criterion 9), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md: a project switches a semantic check off).\n\nWrite one TestWordingSelection class in tests/module/spec/wording/selection/test_selection.py. Show that:\n- checks() and checks(None) give a WordingCheck then a MeasureCheck;\n- checks([ClarificationCheck.MEASURE]) gives only the MeasureCheck, and checks([]) gives none;\n- members of ClarificationCheck that are not this ticket's (GLOSSARY, DRIFT) are passed over;\n- (AC8) a check not listed does not run: on a tree with \"The tool is fast.\" and \"respond quickly\", the questions of checks([ClarificationCheck.WORDING]) contain no finding of check measure.\n\nPass an explicit WordingCatalog with the shipped values, and check that each check returned holds that catalogue. No unittest.mock.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.selection.selection` (file src/hscaffold/module/spec/wording/selection/selection.py):\nclass WordingSelection: the checks of this ticket that a project switched on.\n- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog and logger.\n- def checks(self, enabled: Optional[Sequence[ClarificationCheck]] = None) -> List[SemanticCheck]\n  - When enabled is None, returns WordingCheck(catalog) then MeasureCheck(catalog): all are on by default (UC-F4-08 A2).\n  - Otherwise, returns only those whose NAME is in enabled, in that order. An empty enabled gives []. Other members of ClarificationCheck in enabled are passed over.\n  - Logs at INFO the names kept, and at DEBUG those left out. Raises nothing.\n\nThe checks it returns run in hscaffold.module.spec.check.check.SpecCheck(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger: Optional[Logger] = None).check() -> ExitCode, delivered by T3.32 and unchanged:\n- the exit code comes from the structural findings alone;\n- in plain mode (no terminal) each question is printed as a warning line;\n- --format json prints one object {\"findings\": [...], \"questions\": [...]};\n- no page is written unless the person approves an edit, and none of these checks proposes one.\n\nWordingCheck (hscaffold.module.spec.wording.wording, NAME ClarificationCheck.WORDING) and MeasureCheck (hscaffold.module.spec.wording.measure.measure, NAME ClarificationCheck.MEASURE) each take (catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) and give questions(tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding].\n- WordingCheck asks about:\n  - a requirement page (kind code in catalog.requirement_kinds) whose catalog.statement_heading section holds none of catalog.requirement_words;\n  - a requirement page with no non-empty catalog.scenario_headings section;\n  - each word of catalog.placeholders;\n  - each statement over catalog.statement_length_words words;\n  - each word of catalog.vague_words.\n- MeasureCheck asks about each statement that holds a word of catalog.quality_words and no digit.\n\nWordingCatalog of hscaffold.model.module.spec.wording.catalog.catalog has the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words. Its shipped values are in the section spec-wording of src/hscaffold/conf/app.yaml: statement-length-words 60; vague-words quickly, user-friendly, etc., as appropriate; quality-words fast, secure, reliable; requirement-words SHALL, MUST; placeholders TBD; requirement-kinds req; statement-heading Statement; scenario-headings Acceptance criteria; empty-bodies None, None. (with its full stop).",
    "done_when": "`uv run ruff check tests/module/spec/wording/selection/test_selection.py` passes, and `uv run pytest tests/module/spec/wording/selection -n 2` fails only because hscaffold.module.spec.wording.selection.selection does not exist yet.",
    "interface": "Module `hscaffold.module.spec.wording.selection.selection` (file src/hscaffold/module/spec/wording/selection/selection.py):\nclass WordingSelection: the checks of this ticket that a project switched on.\n- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog and logger.\n- def checks(self, enabled: Optional[Sequence[ClarificationCheck]] = None) -> List[SemanticCheck]\n  - When enabled is None, returns WordingCheck(catalog) then MeasureCheck(catalog): all are on by default (UC-F4-08 A2).\n  - Otherwise, returns only those whose NAME is in enabled, in that order. An empty enabled gives []. Other members of ClarificationCheck in enabled are passed over.\n  - Logs at INFO the names kept, and at DEBUG those left out. Raises nothing.\n\nThe checks it returns run in hscaffold.module.spec.check.check.SpecCheck(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger: Optional[Logger] = None).check() -> ExitCode, delivered by T3.32 and unchanged:\n- the exit code comes from the structural findings alone;\n- in plain mode (no terminal) each question is printed as a warning line;\n- --format json prints one object {\"findings\": [...], \"questions\": [...]};\n- no page is written unless the person approves an edit, and none of these checks proposes one.\n\nWordingCheck (hscaffold.module.spec.wording.wording, NAME ClarificationCheck.WORDING) and MeasureCheck (hscaffold.module.spec.wording.measure.measure, NAME ClarificationCheck.MEASURE) each take (catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) and give questions(tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding].\n- WordingCheck asks about:\n  - a requirement page (kind code in catalog.requirement_kinds) whose catalog.statement_heading section holds none of catalog.requirement_words;\n  - a requirement page with no non-empty catalog.scenario_headings section;\n  - each word of catalog.placeholders;\n  - each statement over catalog.statement_length_words words;\n  - each word of catalog.vague_words.\n- MeasureCheck asks about each statement that holds a word of catalog.quality_words and no digit.\n\nWordingCatalog of hscaffold.model.module.spec.wording.catalog.catalog has the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words. Its shipped values are in the section spec-wording of src/hscaffold/conf/app.yaml: statement-length-words 60; vague-words quickly, user-friendly, etc., as appropriate; quality-words fast, secure, reliable; requirement-words SHALL, MUST; placeholders TBD; requirement-kinds req; statement-heading Statement; scenario-headings Acceptance criteria; empty-bodies None, None. (with its full stop).",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the wording checks run through spec check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/wording/test_behaviour.py"
    ],
    "brief": "Write the end-to-end tests that run the wording and measure checks through T3.32's SpecCheck flow and show that they only ask. Specs: BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md: the Examples table), UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md: acceptance criteria 1, 2, 5, 6 and 7, and the postconditions), E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWrite one TestWordingBehaviour class in tests/module/spec/wording/test_behaviour.py. Reuse tests.module.spec.check.helpers.CheckProject to lay out a valid project and specifications tree with harness.yaml, adding a requirement page that says \"The engine SHOULD respond quickly.\" with no scenario, a page with TBD, and a page saying \"The tool is fast.\". Do not change that helper; build what more you need inside this test file. Follow tests/module/spec/check/semantic/test_format.py for the console set-up (ModeProbe with a StringIO stdout and stdin), and pass checks=WordingSelection(catalog).checks() to SpecCheck.\n\nShow that:\n- (AC1, BR-F4-08) a tree with only these semantic findings exits ExitCode.SUCCESS, and a tree with one structural breach (a broken link) plus them exits ExitCode.FAILURE, exactly as it does with checks=[];\n- (AC2) no file of the project changes: compare the bytes of every file before and after;\n- (AC6) with no terminal (plain mode), each question is a warning line of the output naming its page and line, and the exit code is unchanged;\n- (AC7) with SpecReportFormat.JSON, the output is one object whose \"questions\" list holds the wording and measure questions (check wording and measure, page, line) apart from the \"findings\" list;\n- (AC8) with checks=WordingSelection(catalog).checks([ClarificationCheck.WORDING]), no question has check measure.\n\nNo unittest.mock: use real files in tmp_path and pytest's monkeypatch for isatty, as test_format.py does.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.selection.selection` (file src/hscaffold/module/spec/wording/selection/selection.py):\nclass WordingSelection: the checks of this ticket that a project switched on.\n- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog and logger.\n- def checks(self, enabled: Optional[Sequence[ClarificationCheck]] = None) -> List[SemanticCheck]\n  - When enabled is None, returns WordingCheck(catalog) then MeasureCheck(catalog): all are on by default (UC-F4-08 A2).\n  - Otherwise, returns only those whose NAME is in enabled, in that order. An empty enabled gives []. Other members of ClarificationCheck in enabled are passed over.\n  - Logs at INFO the names kept, and at DEBUG those left out. Raises nothing.\n\nThe checks it returns run in hscaffold.module.spec.check.check.SpecCheck(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger: Optional[Logger] = None).check() -> ExitCode, delivered by T3.32 and unchanged:\n- the exit code comes from the structural findings alone;\n- in plain mode (no terminal) each question is printed as a warning line;\n- --format json prints one object {\"findings\": [...], \"questions\": [...]};\n- no page is written unless the person approves an edit, and none of these checks proposes one.\n\nWordingCheck (hscaffold.module.spec.wording.wording, NAME ClarificationCheck.WORDING) and MeasureCheck (hscaffold.module.spec.wording.measure.measure, NAME ClarificationCheck.MEASURE) each take (catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) and give questions(tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding].\n- WordingCheck asks about:\n  - a requirement page (kind code in catalog.requirement_kinds) whose catalog.statement_heading section holds none of catalog.requirement_words;\n  - a requirement page with no non-empty catalog.scenario_headings section;\n  - each word of catalog.placeholders;\n  - each statement over catalog.statement_length_words words;\n  - each word of catalog.vague_words.\n- MeasureCheck asks about each statement that holds a word of catalog.quality_words and no digit.\n\nWordingCatalog of hscaffold.model.module.spec.wording.catalog.catalog has the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words. Its shipped values are in the section spec-wording of src/hscaffold/conf/app.yaml: statement-length-words 60; vague-words quickly, user-friendly, etc., as appropriate; quality-words fast, secure, reliable; requirement-words SHALL, MUST; placeholders TBD; requirement-kinds req; statement-heading Statement; scenario-headings Acceptance criteria; empty-bodies None, None. (with its full stop).",
    "done_when": "`uv run ruff check tests/module/spec/wording/test_behaviour.py` passes, and `uv run pytest tests/module/spec/wording/test_behaviour.py -n 2` fails only because the modules of hscaffold.module.spec.wording do not exist yet.",
    "interface": "Module `hscaffold.module.spec.wording.selection.selection` (file src/hscaffold/module/spec/wording/selection/selection.py):\nclass WordingSelection: the checks of this ticket that a project switched on.\n- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog and logger.\n- def checks(self, enabled: Optional[Sequence[ClarificationCheck]] = None) -> List[SemanticCheck]\n  - When enabled is None, returns WordingCheck(catalog) then MeasureCheck(catalog): all are on by default (UC-F4-08 A2).\n  - Otherwise, returns only those whose NAME is in enabled, in that order. An empty enabled gives []. Other members of ClarificationCheck in enabled are passed over.\n  - Logs at INFO the names kept, and at DEBUG those left out. Raises nothing.\n\nThe checks it returns run in hscaffold.module.spec.check.check.SpecCheck(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger: Optional[Logger] = None).check() -> ExitCode, delivered by T3.32 and unchanged:\n- the exit code comes from the structural findings alone;\n- in plain mode (no terminal) each question is printed as a warning line;\n- --format json prints one object {\"findings\": [...], \"questions\": [...]};\n- no page is written unless the person approves an edit, and none of these checks proposes one.\n\nWordingCheck (hscaffold.module.spec.wording.wording, NAME ClarificationCheck.WORDING) and MeasureCheck (hscaffold.module.spec.wording.measure.measure, NAME ClarificationCheck.MEASURE) each take (catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) and give questions(tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding].\n- WordingCheck asks about:\n  - a requirement page (kind code in catalog.requirement_kinds) whose catalog.statement_heading section holds none of catalog.requirement_words;\n  - a requirement page with no non-empty catalog.scenario_headings section;\n  - each word of catalog.placeholders;\n  - each statement over catalog.statement_length_words words;\n  - each word of catalog.vague_words.\n- MeasureCheck asks about each statement that holds a word of catalog.quality_words and no digit.\n\nWordingCatalog of hscaffold.model.module.spec.wording.catalog.catalog has the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words. Its shipped values are in the section spec-wording of src/hscaffold/conf/app.yaml: statement-length-words 60; vague-words quickly, user-friendly, etc., as appropriate; quality-words fast, secure, reliable; requirement-words SHALL, MUST; placeholders TBD; requirement-kinds req; statement-heading Statement; scenario-headings Acceptance criteria; empty-bodies None, None. (with its full stop).",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "WordingCatalog model and its exceptions",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/spec/wording/__init__.py",
      "src/hscaffold/model/module/spec/wording/catalog/__init__.py",
      "src/hscaffold/model/module/spec/wording/catalog/catalog.py",
      "src/hscaffold/model/module/spec/wording/catalog/exception/__init__.py",
      "src/hscaffold/model/module/spec/wording/catalog/exception/wording_catalog_exceptions.py"
    ],
    "brief": "Write the Pydantic model WordingCatalog, which holds the settings of the wording and measure checks, and its grouped exceptions, exactly as the interface pins them. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, E2: a word list that names a word twice or is not a list is refused), BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md: data, never code), repository layout (docs/specs/03-technical/repository-layout.md).\n\nFollow AGENT.md, Models and Pydantic models, and copy the shape of src/hscaffold/model/module/ticket/plan/catalog/catalog.py: kebab-case aliases, every field with Field(description=...), validators named validate_<field> with mode=\"before\" and no @classmethod. A model never logs and imports only hscaffold.model and hscaffold.core.exception.\n\nNo field has a default: the values live in app.yaml (task K09), never in Python. Strip strings, refuse empty ones and bools, and refuse a word named twice compared case-insensitively. Exceptions go in one grouped file, the base first and the rest sorted by name, re-exported by a sorted __all__. Messages follow the exception-and-log-messages skill: \"Invalid <field>: {value!r}.\" then \"Must be ...\".\n\nWrite the package __init__.py files. Their folders are new and below src/hscaffold/model/module/spec/, which T3.37 holds only for named files that this task does not touch. Do not edit any file outside your list; if you are blocked by one, report it in blocked_by (TKT-19).\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.spec.wording.catalog.catalog` (file src/hscaffold/model/module/spec/wording/catalog/catalog.py):\n\nclass WordingCatalog(BaseModel): the `spec-wording` section of app.yaml, the settings of the wording and measure checks (UC-F4-08, BR-F4-09).\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True). Keys are in kebab-case (D38).\n- STATEMENT_LENGTH_WORDS_MIN: ClassVar[int] = 1\n- KIND_PATTERN: ClassVar[str] = r\"[a-z]+\"\n- requirement_kinds: List[str]: the kind codes whose pages are requirements (shipped: [\"req\"]). A non-empty list of distinct stripped strings, each matching KIND_PATTERN in full. Validator validate_requirement_kinds raises SEWordingCatalogInvalidKinds.\n- statement_heading: str: the level-two heading of a requirement's statement (shipped: \"Statement\"). A stripped, non-empty single line. Validator validate_statement_heading raises SEWordingCatalogInvalidStatementHeading.\n- scenario_headings: List[str]: the level-two headings that hold a requirement's scenario (shipped: [\"Acceptance criteria\"]). A non-empty list of distinct, stripped, non-empty single lines. Validator validate_scenario_headings raises SEWordingCatalogInvalidScenarioHeadings.\n- empty_bodies: List[str]: the section bodies that count as empty (shipped: [\"None\", \"None.\"]). A list, possibly empty, of distinct, stripped, non-empty single lines. Validator validate_empty_bodies raises SEWordingCatalogInvalidEmptyBodies.\n- requirement_words: List[str]: the words a requirement must use (shipped: [\"SHALL\", \"MUST\"]). Must not be empty.\n- placeholders: List[str]: the words that must not be left in a page (shipped: [\"TBD\"]). May be empty.\n- vague_words: List[str]: the vague words and phrases (shipped: [\"quickly\", \"user-friendly\", \"etc.\", \"as appropriate\"]). May be empty.\n- quality_words: List[str]: the quality words that need a measure and a target (shipped: [\"fast\", \"secure\", \"reliable\"]). May be empty.\n- The four word lists (requirement_words, placeholders, vague_words, quality_words) share one validator, validate_words. Each must be a list of stripped, non-empty, single-line strings, with no word twice when compared case-insensitively. It raises SEWordingCatalogInvalidWords, whose message names the field.\n- statement_length_words: int: the most words one statement may hold (shipped: 60). An int >= STATEMENT_LENGTH_WORDS_MIN. A bool is refused. Validator validate_statement_length_words raises SEWordingCatalogInvalidLength.\n- No field has a default: every value is data of app.yaml, never code. Pydantic refuses a missing key, and None is refused by the field's own SE exception.\n- Strings are stripped, and the lists keep their order.\n\nModule `hscaffold.model.module.spec.wording.catalog.exception` (file exception/__init__.py) re-exports, in a sorted `__all__`, the classes of `wording_catalog_exceptions.py`:\n- class SEInvalidWordingCatalogException(SEInvalidModelException): first in the file. SEInvalidModelException comes from hscaffold.core.exception.\n- class SEWordingCatalogInvalidEmptyBodies(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidKinds(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidLength(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidScenarioHeadings(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidStatementHeading(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidWords(SEInvalidWordingCatalogException)\nEach is raised as SEX(message, action), with the message \"Invalid <field>: {value!r}.\" and an action starting \"Must be\".",
    "done_when": "`uv run pytest tests/model/module/spec/wording -n 2` passes; `uv run ruff check src/hscaffold/model/module/spec/wording` and `uv run mypy src/hscaffold/model/module/spec/wording` pass; `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.model.module.spec.wording.catalog.catalog` (file src/hscaffold/model/module/spec/wording/catalog/catalog.py):\n\nclass WordingCatalog(BaseModel): the `spec-wording` section of app.yaml, the settings of the wording and measure checks (UC-F4-08, BR-F4-09).\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True). Keys are in kebab-case (D38).\n- STATEMENT_LENGTH_WORDS_MIN: ClassVar[int] = 1\n- KIND_PATTERN: ClassVar[str] = r\"[a-z]+\"\n- requirement_kinds: List[str]: the kind codes whose pages are requirements (shipped: [\"req\"]). A non-empty list of distinct stripped strings, each matching KIND_PATTERN in full. Validator validate_requirement_kinds raises SEWordingCatalogInvalidKinds.\n- statement_heading: str: the level-two heading of a requirement's statement (shipped: \"Statement\"). A stripped, non-empty single line. Validator validate_statement_heading raises SEWordingCatalogInvalidStatementHeading.\n- scenario_headings: List[str]: the level-two headings that hold a requirement's scenario (shipped: [\"Acceptance criteria\"]). A non-empty list of distinct, stripped, non-empty single lines. Validator validate_scenario_headings raises SEWordingCatalogInvalidScenarioHeadings.\n- empty_bodies: List[str]: the section bodies that count as empty (shipped: [\"None\", \"None.\"]). A list, possibly empty, of distinct, stripped, non-empty single lines. Validator validate_empty_bodies raises SEWordingCatalogInvalidEmptyBodies.\n- requirement_words: List[str]: the words a requirement must use (shipped: [\"SHALL\", \"MUST\"]). Must not be empty.\n- placeholders: List[str]: the words that must not be left in a page (shipped: [\"TBD\"]). May be empty.\n- vague_words: List[str]: the vague words and phrases (shipped: [\"quickly\", \"user-friendly\", \"etc.\", \"as appropriate\"]). May be empty.\n- quality_words: List[str]: the quality words that need a measure and a target (shipped: [\"fast\", \"secure\", \"reliable\"]). May be empty.\n- The four word lists (requirement_words, placeholders, vague_words, quality_words) share one validator, validate_words. Each must be a list of stripped, non-empty, single-line strings, with no word twice when compared case-insensitively. It raises SEWordingCatalogInvalidWords, whose message names the field.\n- statement_length_words: int: the most words one statement may hold (shipped: 60). An int >= STATEMENT_LENGTH_WORDS_MIN. A bool is refused. Validator validate_statement_length_words raises SEWordingCatalogInvalidLength.\n- No field has a default: every value is data of app.yaml, never code. Pydantic refuses a missing key, and None is refused by the field's own SE exception.\n- Strings are stripped, and the lists keep their order.\n\nModule `hscaffold.model.module.spec.wording.catalog.exception` (file exception/__init__.py) re-exports, in a sorted `__all__`, the classes of `wording_catalog_exceptions.py`:\n- class SEInvalidWordingCatalogException(SEInvalidModelException): first in the file. SEInvalidModelException comes from hscaffold.core.exception.\n- class SEWordingCatalogInvalidEmptyBodies(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidKinds(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidLength(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidScenarioHeadings(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidStatementHeading(SEInvalidWordingCatalogException)\n- class SEWordingCatalogInvalidWords(SEInvalidWordingCatalogException)\nEach is raised as SEX(message, action), with the message \"Invalid <field>: {value!r}.\" and an action starting \"Must be\".",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Statement reader",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/module/spec/wording/__init__.py",
      "src/hscaffold/module/spec/wording/statement/__init__.py",
      "src/hscaffold/module/spec/wording/statement/statement.py"
    ],
    "brief": "Create the package src/hscaffold/module/spec/wording/ (an empty __init__.py) and write SpecStatementReader, which splits a page into its prose statements, each with the line it starts on, as the interface pins it. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, main flow step 3: a statement under a length limit, each finding naming its page and line), BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md), repository layout (docs/specs/03-technical/repository-layout.md: module/spec/ holds the specifications).\n\nRead SpecDocument (src/hscaffold/module/spec/tree/document/document.py) without changing it: T3.37 holds that file. Use its masked text, headings(), breadcrumb(), footer() and LINK_IN_TEXT.\n\nAGENT.md: one class per file; patterns as ClassVar constants, no module-level code; a Google docstring on every method, private ones included; the logger stored by the class; DEBUG logs for the small steps, under the silent-function rule (a method of several statements logs).\n\nEdit no other file, and report a blocking file in blocked_by (TKT-19).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.statement.statement` (file src/hscaffold/module/spec/wording/statement/statement.py):\nclass SpecStatementReader: splits a page into its prose statements, each with the line it starts on.\n- LIST_MARKER: ClassVar[str] = r\"^\\s*(?:[-*+]|\\d+[.)])\\s+\"\n- QUOTE_MARKER: ClassVar[str] = r\"^\\s*>\\s?\"\n- TABLE_ROW: ClassVar[str] = r\"^\\s*\\|\"\n- SENTENCE_END: ClassVar[str] = r\"(?<=[.!?])\\s+(?=\\S)\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def statements(self, document: SpecDocument) -> List[Tuple[int, str]]\n  - Reads document.masked split on line breaks, where fenced code, comments and inline code are already blanked and line numbers are kept.\n  - Leaves out:\n    - blank lines;\n    - heading lines (the lines of document.headings());\n    - table rows (TABLE_ROW);\n    - the breadcrumb and footer lines: a line whose stripped text equals document.breadcrumb() or document.footer().\n  - Consecutive kept lines form one paragraph. A line that starts with LIST_MARKER starts a new paragraph.\n  - LIST_MARKER and QUOTE_MARKER are removed and each line is stripped. The lines are joined with one space, and every link [text](target) is replaced by its text (SpecDocument.LINK_IN_TEXT, group 1).\n  - Each paragraph is split into sentences at SENTENCE_END.\n  - Returns, for each statement, the line where it starts (counted from 1) and its stripped text, in page order. Empty statements are left out.\n- def words(self, text: str) -> int: the number of whitespace-separated tokens of text that hold at least one letter or digit.\n- Raises nothing.\n\nIt is built on SpecDocument(path: Path, relative: str, text: str, logger: Optional[Logger] = None) of hscaffold.module.spec.tree.document.document, which provides masked: str, headings() -> List[Tuple[int, int, str]] (line, level, text), breadcrumb() -> Optional[str], footer() -> Optional[str] and LINK_IN_TEXT: ClassVar[str].",
    "done_when": "`uv run pytest tests/module/spec/wording/statement -n 2` passes; `uv run ruff check src/hscaffold/module/spec/wording` and `uv run mypy src/hscaffold/module/spec/wording` pass; `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.spec.wording.statement.statement` (file src/hscaffold/module/spec/wording/statement/statement.py):\nclass SpecStatementReader: splits a page into its prose statements, each with the line it starts on.\n- LIST_MARKER: ClassVar[str] = r\"^\\s*(?:[-*+]|\\d+[.)])\\s+\"\n- QUOTE_MARKER: ClassVar[str] = r\"^\\s*>\\s?\"\n- TABLE_ROW: ClassVar[str] = r\"^\\s*\\|\"\n- SENTENCE_END: ClassVar[str] = r\"(?<=[.!?])\\s+(?=\\S)\"\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def statements(self, document: SpecDocument) -> List[Tuple[int, str]]\n  - Reads document.masked split on line breaks, where fenced code, comments and inline code are already blanked and line numbers are kept.\n  - Leaves out:\n    - blank lines;\n    - heading lines (the lines of document.headings());\n    - table rows (TABLE_ROW);\n    - the breadcrumb and footer lines: a line whose stripped text equals document.breadcrumb() or document.footer().\n  - Consecutive kept lines form one paragraph. A line that starts with LIST_MARKER starts a new paragraph.\n  - LIST_MARKER and QUOTE_MARKER are removed and each line is stripped. The lines are joined with one space, and every link [text](target) is replaced by its text (SpecDocument.LINK_IN_TEXT, group 1).\n  - Each paragraph is split into sentences at SENTENCE_END.\n  - Returns, for each statement, the line where it starts (counted from 1) and its stripped text, in page order. Empty statements are left out.\n- def words(self, text: str) -> int: the number of whitespace-separated tokens of text that hold at least one letter or digit.\n- Raises nothing.\n\nIt is built on SpecDocument(path: Path, relative: str, text: str, logger: Optional[Logger] = None) of hscaffold.module.spec.tree.document.document, which provides masked: str, headings() -> List[Tuple[int, int, str]] (line, level, text), breadcrumb() -> Optional[str], footer() -> Optional[str] and LINK_IN_TEXT: ClassVar[str].",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "Wording catalogue data and its reader",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K08",
      "K10"
    ],
    "files": [
      "src/hscaffold/conf/app.yaml",
      "src/hscaffold/module/spec/wording/catalog/__init__.py",
      "src/hscaffold/module/spec/wording/catalog/catalog.py",
      "src/hscaffold/module/spec/wording/exception/__init__.py",
      "src/hscaffold/module/spec/wording/exception/wording_errors.py"
    ],
    "brief": "Add the section spec-wording to src/hscaffold/conf/app.yaml with the shipped values of the interface, and write WordingCatalogSection, which reads it into a WordingCatalog, together with the error family SEWordingError and SEWordingCatalogUnreadable. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, main flow step 3 and its Proposed defaults: the 60-word limit and the vague words), BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md, the quality words of its Examples), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md: the list and the limit are data, never code).\n\nAdd the section at the end of app.yaml, beside the other spec-* sections, as one section of its own (AGENT.md, Data names: kebab-case keys; YAML only in conf/). Change nothing else in the file.\n\nModel the reader on src/hscaffold/module/spec/page/kind/kind.py (_section_data): use AppConfigFile(path).section(SECTION), catch SEAppConfigUnreadable, SEAppConfigSectionMissing and SEInvalidWordingCatalogException, log at ERROR with type(error).__name__, and raise SEWordingCatalogUnreadable(message, action) from error. Model the error file on src/hscaffold/module/spec/clarification/exception/clarification_errors.py.\n\nAGENT.md: one class per file, a Google docstring on every class and method, the logger stored by the class, lazy log arguments, British English, async after sync. src/hscaffold/module/spec/wording/__init__.py belongs to K10, which runs before you. Edit no other file; report a blocking file in blocked_by (TKT-19).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.catalog.catalog` (file src/hscaffold/module/spec/wording/catalog/catalog.py):\nclass WordingCatalogSection: reads the settings of the wording checks from the engine's app.yaml.\n- SECTION: ClassVar[str] = \"spec-wording\"\n- def __init__(self, path: Optional[Path] = None, logger: Optional[Logger] = None) -> None. path is the app.yaml to read, the one shipped with the engine when None, handed to AppConfigFile(path).\n- def catalog(self) -> WordingCatalog. It reads the section through AppConfigFile(path).section(SECTION) and validates it as WordingCatalog.\n  - Raises SEWordingCatalogUnreadable when app.yaml cannot be read (SEAppConfigUnreadable), has no such section (SEAppConfigSectionMissing), or the section is refused (SEInvalidWordingCatalogException). The cause is kept with `from error`.\n  - Logs ERROR before raising and INFO once the section is read.\n\nModule `hscaffold.module.spec.wording.exception` (file exception/__init__.py) re-exports, in a sorted `__all__`, the classes of `wording_errors.py`:\n- class SEWordingError(SEError), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE. SEError comes from hscaffold.core.exception, and ExitCode from hscaffold.core.exception.enums.\n- class SEWordingCatalogUnreadable(SEWordingError), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. Raised as SEWordingCatalogUnreadable(message, action).\n\nThe shipped data is the section `spec-wording` of src/hscaffold/conf/app.yaml:\nspec-wording:\n  requirement-kinds: [req]\n  statement-heading: Statement\n  scenario-headings: [Acceptance criteria]\n  empty-bodies: [\"None\", \"None.\"]\n  requirement-words: [SHALL, MUST]\n  placeholders: [TBD]\n  vague-words: [quickly, user-friendly, etc., as appropriate]\n  quality-words: [fast, secure, reliable]\n  statement-length-words: 60\n\nIt is built on:\n- WordingCatalog of hscaffold.model.module.spec.wording.catalog.catalog. Its fields are all required: requirement_kinds: List[str], statement_heading: str, scenario_headings: List[str], empty_bodies: List[str], requirement_words: List[str], placeholders: List[str], vague_words: List[str], quality_words: List[str] and statement_length_words: int, with kebab-case aliases.\n- Its exceptions in hscaffold.model.module.spec.wording.catalog.exception: the base SEInvalidWordingCatalogException, and SEWordingCatalogInvalidWords for a word named twice.\n- AppConfigFile(path: Optional[Path] = None) of hscaffold.core.config.app.file, with section(*keys: str) -> JsonValue.\n- SEAppConfigSectionMissing and SEAppConfigUnreadable of hscaffold.core.config.app.exception.",
    "done_when": "`uv run pytest tests/module/spec/wording/catalog tests/module/spec/wording/exception -n 2` passes; `uv run ruff check src/hscaffold/module/spec/wording` and `uv run mypy src/hscaffold/module/spec/wording` pass; `uv run pytest tests/convention -n 2` passes; `uv run pytest tests/module/spec -n 2` passes unchanged.",
    "interface": "Module `hscaffold.module.spec.wording.catalog.catalog` (file src/hscaffold/module/spec/wording/catalog/catalog.py):\nclass WordingCatalogSection: reads the settings of the wording checks from the engine's app.yaml.\n- SECTION: ClassVar[str] = \"spec-wording\"\n- def __init__(self, path: Optional[Path] = None, logger: Optional[Logger] = None) -> None. path is the app.yaml to read, the one shipped with the engine when None, handed to AppConfigFile(path).\n- def catalog(self) -> WordingCatalog. It reads the section through AppConfigFile(path).section(SECTION) and validates it as WordingCatalog.\n  - Raises SEWordingCatalogUnreadable when app.yaml cannot be read (SEAppConfigUnreadable), has no such section (SEAppConfigSectionMissing), or the section is refused (SEInvalidWordingCatalogException). The cause is kept with `from error`.\n  - Logs ERROR before raising and INFO once the section is read.\n\nModule `hscaffold.module.spec.wording.exception` (file exception/__init__.py) re-exports, in a sorted `__all__`, the classes of `wording_errors.py`:\n- class SEWordingError(SEError), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE. SEError comes from hscaffold.core.exception, and ExitCode from hscaffold.core.exception.enums.\n- class SEWordingCatalogUnreadable(SEWordingError), with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. Raised as SEWordingCatalogUnreadable(message, action).\n\nThe shipped data is the section `spec-wording` of src/hscaffold/conf/app.yaml:\nspec-wording:\n  requirement-kinds: [req]\n  statement-heading: Statement\n  scenario-headings: [Acceptance criteria]\n  empty-bodies: [\"None\", \"None.\"]\n  requirement-words: [SHALL, MUST]\n  placeholders: [TBD]\n  vague-words: [quickly, user-friendly, etc., as appropriate]\n  quality-words: [fast, secure, reliable]\n  statement-length-words: 60\n\nIt is built on:\n- WordingCatalog of hscaffold.model.module.spec.wording.catalog.catalog. Its fields are all required: requirement_kinds: List[str], statement_heading: str, scenario_headings: List[str], empty_bodies: List[str], requirement_words: List[str], placeholders: List[str], vague_words: List[str], quality_words: List[str] and statement_length_words: int, with kebab-case aliases.\n- Its exceptions in hscaffold.model.module.spec.wording.catalog.exception: the base SEInvalidWordingCatalogException, and SEWordingCatalogInvalidWords for a word named twice.\n- AppConfigFile(path: Optional[Path] = None) of hscaffold.core.config.app.file, with section(*keys: str) -> JsonValue.\n- SEAppConfigSectionMissing and SEAppConfigUnreadable of hscaffold.core.config.app.exception.",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "READMEs of the wording catalogue model and of model/module/spec",
    "agent": "doc-writer",
    "depends_on": [
      "K08"
    ],
    "files": [
      "src/hscaffold/model/module/spec/wording/README.md",
      "src/hscaffold/model/module/spec/wording/.graphify/",
      "src/hscaffold/model/module/spec/wording/.graphify/graph.svg",
      "src/hscaffold/model/module/spec/README.md",
      "src/hscaffold/model/module/spec/.graphify/",
      "src/hscaffold/model/module/spec/.graphify/graph.svg"
    ],
    "brief": "Write src/hscaffold/model/module/spec/wording/README.md in the shape of the readme skill (.claude/skills/readme/) and of the root README: header, sections in order, prose on how the WordingCatalog model validates the section spec-wording of app.yaml, a Mermaid diagram, and the graphify graph drawn with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/spec/wording`. Document:\n- each field with its kebab-case key and its rule;\n- the exceptions of wording_catalog_exceptions.py;\n- that a word list naming a word twice is refused (UC-F4-08, E2);\n- that no field has a default, because the values are data of app.yaml (D47).\n\nThen update src/hscaffold/model/module/spec/README.md, the README of the folder above (TKT-29): add the new wording/ folder where it lists its sub-folders and to its Mermaid diagram, in one or two sentences, and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/spec`. Keep everything else in that README as it is: T3.37 wrote parts of it, and this ticket starts only once T3.37 has released it.\n\nLink UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md), BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) and the repository layout (docs/specs/03-technical/repository-layout.md).\n\nPlain British English, no em dash. Edit no other file.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec/wording` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` print nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "Wording check",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/spec/wording/wording.py"
    ],
    "brief": "Write WordingCheck, a SemanticCheck that asks about the missing SHALL or MUST, the missing scenario, a TBD left, a statement over the length limit and each vague word, exactly as the interface pins it. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, main flow steps 3 and 7, acceptance criteria 1 and 2, and the non-functional note that questions are sorted by page then line), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md: only ask, never write a page, never change the exit code), E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md: at least two options, the recommended one first), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nSubclass SemanticCheck (src/hscaffold/module/spec/check/semantic/semantic.py) and build each finding with its _clarification helper. Every word, heading and limit comes from the WordingCatalog, never from code. Read the catalogue lazily through WordingCatalogSection when none is given. Option labels and finding texts are ClassVar templates under Attributes:.\n\nDo not add a 'keep as it is' option: SpecClarification offers the keep and skip answers and the free option itself. Propose no edit. Read SpecTree and SpecDocument without changing them: T3.37 holds document.py.\n\nAGENT.md: Google docstrings on every method, private helpers starting with an underscore under the Internal banner, lazy logs (INFO for the count, DEBUG per page), match/case on enums where a branch is needed, British English. Edit no other file, and report a blocking file in blocked_by (TKT-19).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.wording` (file src/hscaffold/module/spec/wording/wording.py):\nclass WordingCheck(SemanticCheck): the wording check of UC-F4-08. It looks at the requirement words, the scenario, the placeholders, the length of each statement and the vague words.\n- NAME: ClassVar[ClarificationCheck] = ClarificationCheck.WORDING\n- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog (Optional[WordingCatalog]), reader (SpecStatementReader) and logger. With catalog None, the first call of questions() reads WordingCatalogSection().catalog() and keeps it.\n- def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]\n  - Raises SEWordingCatalogUnreadable (from hscaffold.module.spec.wording.exception) when catalog is None and the shipped section cannot be read.\n  - Never writes a file. It reads every page of tree.pages(), and does not read config.\n  - Each finding is built with SemanticCheck._clarification(document, line, finding, options): check wording, page document.relative, at least two options, the recommended one first (recommended 1), and no option holding an edit.\n  - There are five kinds of finding:\n    1. Requirement words. It applies to a page whose kind, tree.kind_of(document), has its code in catalog.requirement_kinds and that has a level-two section whose heading, without its # marks and spaces, equals catalog.statement_heading case-insensitively. When that section's body holds none of catalog.requirement_words as a whole word, case-insensitively, there is one finding.\n       - Line: the first non-blank line of the body, or the heading line when the body is blank.\n       - Text: \"The requirement uses none of SHALL, MUST.\", the catalogue's words joined by \", \".\n       - Options: \"Write it with <word>\", one for each requirement word in catalogue order. When the catalogue holds only one word, a second option, \"Link an open question instead\".\n    2. Scenario. It applies to the same requirement pages. There is one finding when no level-two section heading equals one of catalog.scenario_headings case-insensitively, or when the body of every such section, stripped, is empty or in catalog.empty_bodies.\n       - Line: the heading line of that section; when there is none, the statement heading line; when there is none either, line 1.\n       - Text: \"The requirement has no scenario under Acceptance criteria.\", the headings joined by \" or \".\n       - Options: \"Add a scenario under Acceptance criteria\" and \"Link the test that proves it\".\n    3. Placeholders, on every page. There is one finding per line and per word of catalog.placeholders that document.matches(r\"(?<![\\w-])\" + re.escape(word) + r\"(?![\\w-])\") finds. The match is case-sensitive.\n       - Text: '\"TBD\" is left on this line.'\n       - Options: \"Replace TBD with the missing fact\" and \"Link an open question instead\".\n    4. Length, on every page. There is one finding for each statement of reader.statements(document) for which reader.words(text) > catalog.statement_length_words.\n       - Line: the statement's line.\n       - Text: \"The statement has 72 words, over the limit of 60.\"\n       - Options: \"Split it into shorter statements\" and \"Shorten it\".\n    5. Vague words, on every page. There is one finding per line and per word of catalog.vague_words that document.matches(r\"(?i)(?<![\\w-])\" + re.escape(word) + r\"(?![\\w-])\") finds.\n       - Text: '\"quickly\" is vague.', with the word as the catalogue writes it.\n       - Options: 'Replace \"quickly\" with a measure' and 'Add \"quickly\" to the glossary'.\n  - The list is sorted by page, line and finding text, so two runs give the same list. A page with no finding gives none.\n  - Logs at INFO the number of findings, and at DEBUG the findings of each page.\n\nIt is built on:\n- SemanticCheck of hscaffold.module.spec.check.semantic.semantic: NAME, _clarification(document, line, finding, options) and the abstract questions(tree, config).\n- ClarificationCheck of hscaffold.model.module.spec.clarification.enums.\n- ClarificationFinding (check, page, line, finding, options, recommended) of hscaffold.model.module.spec.clarification.finding.finding, and ClarificationOption (label, reason, edit, free) of hscaffold.model.module.spec.clarification.option.option.\n- HarnessConfig of hscaffold.model.core.config.harness.config.config.\n- SpecTree (pages(), kind_of(document) -> Optional[SpecKind] with code) of hscaffold.module.spec.tree.tree.\n- SpecDocument (relative, sections() -> List[Tuple[int, str, str]] as line, heading and body, matches(pattern) -> List[Tuple[int, str]]) of hscaffold.module.spec.tree.document.document.\n- WordingCatalog (the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words) of hscaffold.model.module.spec.wording.catalog.catalog.\n- WordingCatalogSection().catalog() of hscaffold.module.spec.wording.catalog.catalog.\n- SpecStatementReader (statements(document) -> List[Tuple[int, str]], words(text) -> int) of hscaffold.module.spec.wording.statement.statement.",
    "done_when": "`uv run pytest tests/module/spec/wording/test_wording.py -n 2` passes; `uv run ruff check src/hscaffold/module/spec/wording` and `uv run mypy src/hscaffold/module/spec/wording` pass; `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.spec.wording.wording` (file src/hscaffold/module/spec/wording/wording.py):\nclass WordingCheck(SemanticCheck): the wording check of UC-F4-08. It looks at the requirement words, the scenario, the placeholders, the length of each statement and the vague words.\n- NAME: ClassVar[ClarificationCheck] = ClarificationCheck.WORDING\n- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog (Optional[WordingCatalog]), reader (SpecStatementReader) and logger. With catalog None, the first call of questions() reads WordingCatalogSection().catalog() and keeps it.\n- def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]\n  - Raises SEWordingCatalogUnreadable (from hscaffold.module.spec.wording.exception) when catalog is None and the shipped section cannot be read.\n  - Never writes a file. It reads every page of tree.pages(), and does not read config.\n  - Each finding is built with SemanticCheck._clarification(document, line, finding, options): check wording, page document.relative, at least two options, the recommended one first (recommended 1), and no option holding an edit.\n  - There are five kinds of finding:\n    1. Requirement words. It applies to a page whose kind, tree.kind_of(document), has its code in catalog.requirement_kinds and that has a level-two section whose heading, without its # marks and spaces, equals catalog.statement_heading case-insensitively. When that section's body holds none of catalog.requirement_words as a whole word, case-insensitively, there is one finding.\n       - Line: the first non-blank line of the body, or the heading line when the body is blank.\n       - Text: \"The requirement uses none of SHALL, MUST.\", the catalogue's words joined by \", \".\n       - Options: \"Write it with <word>\", one for each requirement word in catalogue order. When the catalogue holds only one word, a second option, \"Link an open question instead\".\n    2. Scenario. It applies to the same requirement pages. There is one finding when no level-two section heading equals one of catalog.scenario_headings case-insensitively, or when the body of every such section, stripped, is empty or in catalog.empty_bodies.\n       - Line: the heading line of that section; when there is none, the statement heading line; when there is none either, line 1.\n       - Text: \"The requirement has no scenario under Acceptance criteria.\", the headings joined by \" or \".\n       - Options: \"Add a scenario under Acceptance criteria\" and \"Link the test that proves it\".\n    3. Placeholders, on every page. There is one finding per line and per word of catalog.placeholders that document.matches(r\"(?<![\\w-])\" + re.escape(word) + r\"(?![\\w-])\") finds. The match is case-sensitive.\n       - Text: '\"TBD\" is left on this line.'\n       - Options: \"Replace TBD with the missing fact\" and \"Link an open question instead\".\n    4. Length, on every page. There is one finding for each statement of reader.statements(document) for which reader.words(text) > catalog.statement_length_words.\n       - Line: the statement's line.\n       - Text: \"The statement has 72 words, over the limit of 60.\"\n       - Options: \"Split it into shorter statements\" and \"Shorten it\".\n    5. Vague words, on every page. There is one finding per line and per word of catalog.vague_words that document.matches(r\"(?i)(?<![\\w-])\" + re.escape(word) + r\"(?![\\w-])\") finds.\n       - Text: '\"quickly\" is vague.', with the word as the catalogue writes it.\n       - Options: 'Replace \"quickly\" with a measure' and 'Add \"quickly\" to the glossary'.\n  - The list is sorted by page, line and finding text, so two runs give the same list. A page with no finding gives none.\n  - Logs at INFO the number of findings, and at DEBUG the findings of each page.\n\nIt is built on:\n- SemanticCheck of hscaffold.module.spec.check.semantic.semantic: NAME, _clarification(document, line, finding, options) and the abstract questions(tree, config).\n- ClarificationCheck of hscaffold.model.module.spec.clarification.enums.\n- ClarificationFinding (check, page, line, finding, options, recommended) of hscaffold.model.module.spec.clarification.finding.finding, and ClarificationOption (label, reason, edit, free) of hscaffold.model.module.spec.clarification.option.option.\n- HarnessConfig of hscaffold.model.core.config.harness.config.config.\n- SpecTree (pages(), kind_of(document) -> Optional[SpecKind] with code) of hscaffold.module.spec.tree.tree.\n- SpecDocument (relative, sections() -> List[Tuple[int, str, str]] as line, heading and body, matches(pattern) -> List[Tuple[int, str]]) of hscaffold.module.spec.tree.document.document.\n- WordingCatalog (the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words) of hscaffold.model.module.spec.wording.catalog.catalog.\n- WordingCatalogSection().catalog() of hscaffold.module.spec.wording.catalog.catalog.\n- SpecStatementReader (statements(document) -> List[Tuple[int, str]], words(text) -> int) of hscaffold.module.spec.wording.statement.statement.",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "Measure check",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/spec/wording/measure/__init__.py",
      "src/hscaffold/module/spec/wording/measure/measure.py"
    ],
    "brief": "Write MeasureCheck, a SemanticCheck that asks which measure and which target for a quality word that has neither, exactly as the interface pins it. Specs: BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md: the Examples, the options taken from the page's other numbers with the recommended one first, and the Exception that a requirement a test proves true or false needs no target), UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, main flow step 4), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nSubclass SemanticCheck (src/hscaffold/module/spec/check/semantic/semantic.py) and build each finding with its _clarification helper. The quality words come from the WordingCatalog, read lazily through WordingCatalogSection when none is given. Option labels and the finding text are ClassVar templates under Attributes:.\n\nDo not add a 'keep the word' option: SpecClarification offers keep, skip and the free option itself. Propose no edit.\n\nAGENT.md: Google docstrings, the Internal banner then the Public banner, lazy logs (INFO for the count), British English. Edit no other file, and report a blocking file in blocked_by (TKT-19).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.measure.measure` (file src/hscaffold/module/spec/wording/measure/measure.py):\nclass MeasureCheck(SemanticCheck): the measure check of BR-F4-09, which asks about a quality word that has no measure and no target.\n- NAME: ClassVar[ClarificationCheck] = ClarificationCheck.MEASURE\n- TARGET: ClassVar[str] = r\"\\d+(?:[.,]\\d+)?(?:\\s*%|\\s+[A-Za-z]+)?\"\n- OPTIONS_MAX: ClassVar[int] = 3\n- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog (Optional[WordingCatalog]), reader (SpecStatementReader) and logger. With catalog None, the first call of questions() reads WordingCatalogSection().catalog() and keeps it.\n- def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]\n  - Raises SEWordingCatalogUnreadable (from hscaffold.module.spec.wording.exception) when catalog is None and the shipped section cannot be read.\n  - Never writes a file, and does not read config.\n  - For every page of tree.pages(), it reads every statement of reader.statements(document). A statement that holds a word of catalog.quality_words and no digit gives one finding, built with SemanticCheck._clarification. A word is matched as a whole word, case-insensitively, with the pattern r\"(?i)(?<![\\w-])\" + re.escape(word) + r\"(?![\\w-])\".\n    - Check: measure. Line: the statement's line.\n    - Text: '\"fast\" gives no measure and no target: which measure, and which target?', with the first quality word of the statement as the catalogue writes it.\n    - Options, the recommended one first (recommended 1): first \"Give it the target <target>\" for each distinct match of TARGET in the page's other statements, in page order, at most OPTIONS_MAX of them; then \"Give a measure and a target\"; then \"Keep it as a requirement a test proves true or false\".\n  - A statement that holds a digit has a measure and a target, and passes (\"The preview appears in under 3 seconds for 300 files\"). A statement with no quality word passes too: a requirement that a test proves true or false needs no target (BR-F4-09, Exceptions).\n  - The list is sorted by page, line and finding text. Logs at INFO the number of findings.\n\nIt is built on:\n- SemanticCheck of hscaffold.module.spec.check.semantic.semantic: NAME, _clarification(document, line, finding, options) and the abstract questions(tree, config).\n- ClarificationCheck of hscaffold.model.module.spec.clarification.enums.\n- ClarificationFinding of hscaffold.model.module.spec.clarification.finding.finding, and ClarificationOption (label, reason, edit, free) of hscaffold.model.module.spec.clarification.option.option.\n- HarnessConfig of hscaffold.model.core.config.harness.config.config.\n- SpecTree (pages()) of hscaffold.module.spec.tree.tree, and SpecDocument (relative) of hscaffold.module.spec.tree.document.document.\n- WordingCatalog (the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words) of hscaffold.model.module.spec.wording.catalog.catalog.\n- WordingCatalogSection().catalog() of hscaffold.module.spec.wording.catalog.catalog.\n- SpecStatementReader (statements(document) -> List[Tuple[int, str]], words(text) -> int) of hscaffold.module.spec.wording.statement.statement.",
    "done_when": "`uv run pytest tests/module/spec/wording/measure -n 2` passes; `uv run ruff check src/hscaffold/module/spec/wording` and `uv run mypy src/hscaffold/module/spec/wording` pass; `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.spec.wording.measure.measure` (file src/hscaffold/module/spec/wording/measure/measure.py):\nclass MeasureCheck(SemanticCheck): the measure check of BR-F4-09, which asks about a quality word that has no measure and no target.\n- NAME: ClassVar[ClarificationCheck] = ClarificationCheck.MEASURE\n- TARGET: ClassVar[str] = r\"\\d+(?:[.,]\\d+)?(?:\\s*%|\\s+[A-Za-z]+)?\"\n- OPTIONS_MAX: ClassVar[int] = 3\n- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog (Optional[WordingCatalog]), reader (SpecStatementReader) and logger. With catalog None, the first call of questions() reads WordingCatalogSection().catalog() and keeps it.\n- def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]\n  - Raises SEWordingCatalogUnreadable (from hscaffold.module.spec.wording.exception) when catalog is None and the shipped section cannot be read.\n  - Never writes a file, and does not read config.\n  - For every page of tree.pages(), it reads every statement of reader.statements(document). A statement that holds a word of catalog.quality_words and no digit gives one finding, built with SemanticCheck._clarification. A word is matched as a whole word, case-insensitively, with the pattern r\"(?i)(?<![\\w-])\" + re.escape(word) + r\"(?![\\w-])\".\n    - Check: measure. Line: the statement's line.\n    - Text: '\"fast\" gives no measure and no target: which measure, and which target?', with the first quality word of the statement as the catalogue writes it.\n    - Options, the recommended one first (recommended 1): first \"Give it the target <target>\" for each distinct match of TARGET in the page's other statements, in page order, at most OPTIONS_MAX of them; then \"Give a measure and a target\"; then \"Keep it as a requirement a test proves true or false\".\n  - A statement that holds a digit has a measure and a target, and passes (\"The preview appears in under 3 seconds for 300 files\"). A statement with no quality word passes too: a requirement that a test proves true or false needs no target (BR-F4-09, Exceptions).\n  - The list is sorted by page, line and finding text. Logs at INFO the number of findings.\n\nIt is built on:\n- SemanticCheck of hscaffold.module.spec.check.semantic.semantic: NAME, _clarification(document, line, finding, options) and the abstract questions(tree, config).\n- ClarificationCheck of hscaffold.model.module.spec.clarification.enums.\n- ClarificationFinding of hscaffold.model.module.spec.clarification.finding.finding, and ClarificationOption (label, reason, edit, free) of hscaffold.model.module.spec.clarification.option.option.\n- HarnessConfig of hscaffold.model.core.config.harness.config.config.\n- SpecTree (pages()) of hscaffold.module.spec.tree.tree, and SpecDocument (relative) of hscaffold.module.spec.tree.document.document.\n- WordingCatalog (the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words) of hscaffold.model.module.spec.wording.catalog.catalog.\n- WordingCatalogSection().catalog() of hscaffold.module.spec.wording.catalog.catalog.\n- SpecStatementReader (statements(document) -> List[Tuple[int, str]], words(text) -> int) of hscaffold.module.spec.wording.statement.statement.",
    "wave": 4
  },
  {
    "id": "K16",
    "title": "README of the engine's configuration folder",
    "agent": "doc-writer",
    "depends_on": [
      "K09"
    ],
    "files": [
      "src/hscaffold/conf/README.md",
      "src/hscaffold/conf/.graphify/",
      "src/hscaffold/conf/.graphify/graph.svg"
    ],
    "brief": "Update src/hscaffold/conf/README.md for the new section spec-wording of src/hscaffold/conf/app.yaml, which K09 adds (TKT-29). Where the README lists the sections of app.yaml, add spec-wording: the settings of the wording and measure checks (requirement kinds, statement heading, scenario headings, empty bodies, requirement words, placeholders, vague words, quality words and the statement length limit), read by WordingCatalogSection of src/hscaffold/module/spec/wording/catalog/catalog.py and validated by WordingCatalog of src/hscaffold/model/module/spec/wording/catalog/catalog.py. Say that the defaults are data, never code, as D47 wants. Add it to the Mermaid diagram if the README draws the sections, and redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/conf`. Keep the readme skill's shape (.claude/skills/readme/) and change nothing else in the README.\n\nLink UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, its Proposed defaults), BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md, the quality words) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nDo not edit app.yaml (K09 owns it). Plain British English, no em dash. Edit no other file.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` prints nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "Selection of the wording checks",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K07",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/spec/wording/selection/__init__.py",
      "src/hscaffold/module/spec/wording/selection/selection.py"
    ],
    "brief": "Write WordingSelection, which gives the wording and measure checks a project switched on (all by default), exactly as the interface pins it. Then make the end-to-end tests of K07 pass: they run the checks through T3.32's SpecCheck and show that the exit code never changes, no page changes, plain mode prints warnings and JSON lists the questions apart. Specs: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md, alternative flows A1 and A2, acceptance criteria 5, 6, 7 and 9), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nUse match/case on ClarificationCheck where you branch. Create each check without passing a logger (AGENT.md, Logging). Do not change SpecCheck, SpecClarification, the command or the configuration models. If K07's tests fail because of wording.py or measure.py (owned by K11 and K12), report the file in blocked_by and do not edit it (TKT-19). Edit no other file.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.spec.wording.selection.selection` (file src/hscaffold/module/spec/wording/selection/selection.py):\nclass WordingSelection: the checks of this ticket that a project switched on.\n- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog and logger.\n- def checks(self, enabled: Optional[Sequence[ClarificationCheck]] = None) -> List[SemanticCheck]\n  - When enabled is None, returns WordingCheck(catalog) then MeasureCheck(catalog): all are on by default (UC-F4-08 A2).\n  - Otherwise, returns only those whose NAME is in enabled, in that order. An empty enabled gives []. Other members of ClarificationCheck in enabled are passed over.\n  - Logs at INFO the names kept, and at DEBUG those left out. Raises nothing.\n\nThe checks it returns run in hscaffold.module.spec.check.check.SpecCheck(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger: Optional[Logger] = None).check() -> ExitCode, delivered by T3.32 and unchanged:\n- the exit code comes from the structural findings alone;\n- in plain mode (no terminal) each question is printed as a warning line;\n- --format json prints one object {\"findings\": [...], \"questions\": [...]};\n- no page is written unless the person approves an edit, and none of these checks proposes one.\n\nWordingCheck (hscaffold.module.spec.wording.wording, NAME ClarificationCheck.WORDING) and MeasureCheck (hscaffold.module.spec.wording.measure.measure, NAME ClarificationCheck.MEASURE) each take (catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) and give questions(tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding].\n- WordingCheck asks about:\n  - a requirement page (kind code in catalog.requirement_kinds) whose catalog.statement_heading section holds none of catalog.requirement_words;\n  - a requirement page with no non-empty catalog.scenario_headings section;\n  - each word of catalog.placeholders;\n  - each statement over catalog.statement_length_words words;\n  - each word of catalog.vague_words.\n- MeasureCheck asks about each statement that holds a word of catalog.quality_words and no digit.\n\nWordingCatalog of hscaffold.model.module.spec.wording.catalog.catalog has the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words. Its shipped values are in the section spec-wording of src/hscaffold/conf/app.yaml: statement-length-words 60; vague-words quickly, user-friendly, etc., as appropriate; quality-words fast, secure, reliable; requirement-words SHALL, MUST; placeholders TBD; requirement-kinds req; statement-heading Statement; scenario-headings Acceptance criteria; empty-bodies None, None. (with its full stop).",
    "done_when": "`uv run pytest tests/module/spec/wording -n 2` passes (selection and behaviour included); `uv run pytest tests/module/spec tests/command/spec -n 2` passes unchanged (AC9); `uv run ruff check src/hscaffold/module/spec/wording` and `uv run mypy src/hscaffold/module/spec/wording` pass; `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module `hscaffold.module.spec.wording.selection.selection` (file src/hscaffold/module/spec/wording/selection/selection.py):\nclass WordingSelection: the checks of this ticket that a project switched on.\n- def __init__(self, catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) -> None. Attributes: catalog and logger.\n- def checks(self, enabled: Optional[Sequence[ClarificationCheck]] = None) -> List[SemanticCheck]\n  - When enabled is None, returns WordingCheck(catalog) then MeasureCheck(catalog): all are on by default (UC-F4-08 A2).\n  - Otherwise, returns only those whose NAME is in enabled, in that order. An empty enabled gives []. Other members of ClarificationCheck in enabled are passed over.\n  - Logs at INFO the names kept, and at DEBUG those left out. Raises nothing.\n\nThe checks it returns run in hscaffold.module.spec.check.check.SpecCheck(roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger: Optional[Logger] = None).check() -> ExitCode, delivered by T3.32 and unchanged:\n- the exit code comes from the structural findings alone;\n- in plain mode (no terminal) each question is printed as a warning line;\n- --format json prints one object {\"findings\": [...], \"questions\": [...]};\n- no page is written unless the person approves an edit, and none of these checks proposes one.\n\nWordingCheck (hscaffold.module.spec.wording.wording, NAME ClarificationCheck.WORDING) and MeasureCheck (hscaffold.module.spec.wording.measure.measure, NAME ClarificationCheck.MEASURE) each take (catalog: Optional[WordingCatalog] = None, logger: Optional[Logger] = None) and give questions(tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding].\n- WordingCheck asks about:\n  - a requirement page (kind code in catalog.requirement_kinds) whose catalog.statement_heading section holds none of catalog.requirement_words;\n  - a requirement page with no non-empty catalog.scenario_headings section;\n  - each word of catalog.placeholders;\n  - each statement over catalog.statement_length_words words;\n  - each word of catalog.vague_words.\n- MeasureCheck asks about each statement that holds a word of catalog.quality_words and no digit.\n\nWordingCatalog of hscaffold.model.module.spec.wording.catalog.catalog has the required fields requirement_kinds, statement_heading, scenario_headings, empty_bodies, requirement_words, placeholders, vague_words, quality_words and statement_length_words. Its shipped values are in the section spec-wording of src/hscaffold/conf/app.yaml: statement-length-words 60; vague-words quickly, user-friendly, etc., as appropriate; quality-words fast, secure, reliable; requirement-words SHALL, MUST; placeholders TBD; requirement-kinds req; statement-heading Statement; scenario-headings Acceptance criteria; empty-bodies None, None. (with its full stop).",
    "wave": 5
  },
  {
    "id": "K14",
    "title": "READMEs of the wording checks and of module/spec",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K10",
      "K11",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/spec/wording/README.md",
      "src/hscaffold/module/spec/wording/.graphify/",
      "src/hscaffold/module/spec/wording/.graphify/graph.svg",
      "src/hscaffold/module/spec/README.md",
      "src/hscaffold/module/spec/.graphify/",
      "src/hscaffold/module/spec/.graphify/graph.svg"
    ],
    "brief": "Write src/hscaffold/module/spec/wording/README.md in the shape of the readme skill (.claude/skills/readme/) and of the root README: header, sections in order, prose on how the wording and measure checks work, a Mermaid diagram, and the graphify graph drawn with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/spec/wording`. Document:\n- the five findings of WordingCheck (SHALL or MUST, scenario, TBD, length, vague words) and the measure finding of MeasureCheck;\n- WordingSelection;\n- the section spec-wording of src/hscaffold/conf/app.yaml (the defaults are data, never code);\n- that every finding is a clarification question that never changes the exit code or a page.\n\nThen update src/hscaffold/module/spec/README.md, the README of the folder above (TKT-29): add the new wording/ folder where it lists its sub-folders and to its Mermaid diagram, in one or two sentences, and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/spec`. Keep everything else in that README as it is: T3.37 wrote parts of it, and this ticket starts only once T3.37 has released it.\n\nLink the specs it applies: UC-F4-08 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-08-check-the-wording-and-terminology-of-a-change.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), BR-F4-09 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-09-a-quality-requirement-gives-its-measure-and-its-target.md), E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nSay plainly that `hscaffold spec check` does not pass these checks yet, and that the harness.yaml keys specs.wording and specs.checks (Proposed) are not read yet: both wait for SpecsConfig and command/spec/spec.py, which T3.37 holds.\n\nPlain British English, no em dash. Edit no other file.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec/wording` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec` print nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
