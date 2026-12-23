# 🎫 T3.36: Contradictions across the specifications

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F4-09](../../specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md)
- [🗃️ E-F4-06](../../specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md)
- [📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [Performance](../../specs/05-non-functional/performance.md#statement)
<!-- /ticket:specs -->

## 📑 Summary

T3.36 delivers the contradiction search of UC-F4-09 in src/hscaffold/module/spec/contradiction/. From the ID graph, it finds the pages that cite at least two of the same IDs. Among them, it keeps the pairs of lines whose numbers with units, limits, modal verbs or enum values differ. An agent of the AI coding tool confirms or clears each pair when one is set up. With no tool, or a failed agent, the pair is kept as "possible". Each pair becomes one clarification question with four options (BR-F4-08, E-F4-06, D47). The search runs by default in `spec check` without changing its exit code, and through the flow ContradictionSearch behind `spec contradictions`. A semantic check can leave notices that the clarification flow reports. The first wave writes the tests: models, value extraction, ID graph pairing, the confirming agent and its errors, the check and its questions, the search flow with spec check and the NFR-PERF-03 speed budget, and the notices. The implementer tasks follow on pinned interfaces: models, then value extraction with its conf/app.yaml catalogue, pairing, agent, notices, the check, then the search and the SpecCheck default. A doc-writer task last updates the READMEs and graphs of src/hscaffold/module/spec, src/hscaffold/model/module/spec and src/hscaffold/conf, whose app.yaml the ticket changes.

## 🧐 Assumptions

- The command `hscaffold spec contradictions`, the key `specs.checks` and the record `.hscaffold/clarifications/` are Proposed in the specifications; the ticket takes them as written, to be confirmed by the owner.
- The roadmap row lists no `src/hscaffold/command/` file for this ticket; the command class is taken as added with the others of `spec` and calling the module, and this ticket delivers the module.
- The question model and its rendering come from T3.32, and the ID graph from the checks of T3.07, taken as merged since sprint S10 follows the tickets it builds on.
- UC-F4-09 gives under 30 seconds for 1,000 pages without an agent (Proposed) and NFR-PERF-03 gives under 10 seconds for the checks; the stricter 10 seconds is taken.
- How values are extracted next to an ID is not specified beyond "numbers, limits, units, enum values and modal verbs"; the most conservative option is taken: report a candidate only when a value differs next to two shared IDs.
- The command `hscaffold spec contradictions`, the key `specs.checks` and the record `.hscaffold/clarifications/` are Proposed in the specifications. The plan takes them as written, to be confirmed by the owner (TICKET.md).
- The command class goes in src/hscaffold/command/spec/spec.py, which T3.37 holds, so this ticket delivers only the module flow ContradictionSearch. The command that calls it is left to the ticket that owns the command file.
- The question model, its record and its rendering come from T3.32, and the ID graph from the checks of T3.07, taken as merged.
- UC-F4-09 gives under 30 seconds for 1,000 pages without an agent, and NFR-PERF-03 gives under 10 seconds. The stricter 10 seconds is the budget tested.
- Value extraction is the most conservative option. A candidate is raised only when the numbers with a known unit, limits, modal verbs or kebab-case enum code spans differ on two lines that each cite at least two of the IDs the pages share. A number with no known unit gives nothing.
- The vocabulary of units, limits and modal verbs is data. It goes in a new section `spec-contradiction` of src/hscaffold/conf/app.yaml (D38), so the conf README is updated with it.
- The agent sees only the two statements' texts, never page paths or other lines (UC-F4-09). Without an AI tool, or when the agent fails or answers outside its brief, the pair is kept as "possible" and a notice is reported. A notice never changes the exit code (BR-F4-08).
- SemanticCheck gains a `notices` list that SpecClarification reports through its existing notice line. The specifications ask for "a warning" in A2 and E1 but do not say how it is shown.
- The edit of the first and second options replaces the differing value spans in the other page's line only when each span occurs exactly once in it. Otherwise the option has no edit.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08), [K12](#k12) | 2 of 2 |
| 3 | [K09](#k09), [K11](#k11) | 2 of 2 |
| 4 | [K10](#k10) | 1 of 1 |
| 5 | [K13](#k13) | 1 of 1 |
| 6 | [K14](#k14) | 1 of 1 |
| 7 | [K15](#k15) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the contradiction models | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests of the value extraction next to the IDs | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests of the ID graph pairing | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K04](#k04) Tests of the confirming agent and its errors | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K05](#k05) Tests of the contradiction check and its questions | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of the search flow, spec check and the speed budget | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Tests of the notices of a semantic check | 🧪 test-writer | none | [K12](#k12) |
| 2 | [K08](#k08) The contradiction models | 🐍 implementer | [K01](#k01) | [K09](#k09), [K11](#k11), [K10](#k10), [K15](#k15) |
| 2 | [K12](#k12) Notices of a semantic check gathered by the clarification flow | 🐍 implementer | [K07](#k07) | [K13](#k13) |
| 3 | [K09](#k09) The value extraction and its vocabulary catalogue | 🐍 implementer | [K02](#k02), [K08](#k08) | [K10](#k10), [K13](#k13), [K15](#k15) |
| 3 | [K11](#k11) The confirming agent and the contradiction errors | 🐍 implementer | [K04](#k04), [K08](#k08) | [K13](#k13) |
| 4 | [K10](#k10) The ID graph pairing of pages and lines | 🐍 implementer | [K03](#k03), [K08](#k08), [K09](#k09) | [K13](#k13) |
| 5 | [K13](#k13) The contradiction check: candidates, confirmation and questions | 🐍 implementer | [K05](#k05), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | [K14](#k14), [K15](#k15) |
| 6 | [K14](#k14) The search flow and the check in spec check | 🐍 implementer | [K06](#k06), [K13](#k13) | [K15](#k15) |
| 7 | [K15](#k15) READMEs of the specifications module, its models and conf | 📝 doc-writer | [K08](#k08), [K09](#k09), [K13](#k13), [K14](#k14) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the contradiction models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the value extraction next to the IDs"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the ID graph pairing"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the confirming agent and its errors"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the contradiction check and its questions"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the search flow, spec check and the speed budget"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the notices of a semantic check"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>The contradiction models"]:::implementer
    K12["K12 · 🐍 implementer<br/>Notices of a semantic check gathered by the clarification flow"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The value extraction and its vocabulary catalogue"]:::implementer
    K11["K11 · 🐍 implementer<br/>The confirming agent and the contradiction errors"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K10["K10 · 🐍 implementer<br/>The ID graph pairing of pages and lines"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K13["K13 · 🐍 implementer<br/>The contradiction check: candidates, confirmation and questions"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K14["K14 · 🐍 implementer<br/>The search flow and the check in spec check"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K15["K15 · 📝 doc-writer<br/>READMEs of the specifications module, its models and conf"]:::doc_writer
  end
  K01 --> K08
  K07 --> K12
  K02 --> K09
  K08 --> K09
  K04 --> K11
  K08 --> K11
  K03 --> K10
  K08 --> K10
  K09 --> K10
  K05 --> K13
  K09 --> K13
  K10 --> K13
  K11 --> K13
  K12 --> K13
  K06 --> K14
  K13 --> K14
  K08 --> K15
  K09 --> K15
  K13 --> K15
  K14 --> K15
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the contradiction models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/module/spec/contradiction/test_enums.py`
- `tests/model/module/spec/contradiction/value/test_value.py`
- `tests/model/module/spec/contradiction/statement/test_statement.py`
- `tests/model/module/spec/contradiction/candidate/test_candidate.py`
- `tests/model/module/spec/contradiction/vocabulary/test_vocabulary.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/model/module/spec/contradiction` errs only on imports of the pinned modules not yet written. `uv run ruff check tests/model/module/spec/contradiction` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the tests of the Pydantic models of the contradiction search, before they exist, against the pinned interface.

Applies:
- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md): the candidate pair of two statements, each with its page and line.
- E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md).
- The layout of docs/specs/03-technical/repository-layout.md.

What to write:
- One `TestEnums` class in test_enums.py, for both enums of enums.py: their members, their kebab-case values and their `@unique`.
- For each model (StatementValue, ContradictionStatement, ContradictionCandidate, ContradictionVocabulary), one `Test<Model>` class in its file with the six tests AGENT.md requires: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`.
- Use `pytest.mark.parametrize` for the bad values, and assert the specific exception of each field (`pytest.raises(SEStatementValueInvalidKind)` and so on), imported from the `exception` package of the model.
- Add sentence-named tests for:
  - the sorted, unique `ids` and `shared_ids`;
  - the `SEContradictionCandidateSamePage` refusal;
  - `with_status` returning a new validated candidate;
  - `StatementValue.key`;
  - a spelling listed under two keys of one vocabulary mapping being refused;
  - a non-kebab key being refused.
- A bool is refused where an int is expected.

Conventions:
- No `__init__.py` in tests, no docstrings needed, and no `unittest.mock`.
- Follow AGENT.md (Tests) and the convention tests of tests/convention/.
- Prove the files load with `uv run --all-packages pytest --collect-only -q <your files>`. The only expected errors are imports of the modules of the interface, not written yet: report them.

Interface (the tests and the code meet on it): Package hscaffold.model.module.spec.contradiction

Common rules:
- Pydantic v2 models, `model_config = ConfigDict(extra="forbid", frozen=True)`.
- Every field has `Field(description=...)` and a `validate_<field>` `@field_validator(mode="before")` raising its own exception.
- Every exception is built as `(cause: str, action: str)`.
- Each `exception/__init__.py` re-exports its grouped file in a sorted `__all__`.

1. hscaffold/model/module/spec/contradiction/enums.py
  @unique class ContradictionStatus(StrEnum): CLEARED = "cleared"; CONFIRMED = "confirmed"; POSSIBLE = "possible"
  @unique class ContradictionValueKind(StrEnum): ENUM = "enum"; LIMIT = "limit"; MODAL = "modal"; NUMBER = "number"

2. hscaffold/model/module/spec/contradiction/value/value.py
  class StatementValue(BaseModel)
    kind: ContradictionValueKind: a member or its value, else SEStatementValueInvalidKind.
    unit: Optional[str] = None: None, or a stripped non-empty kebab-case key (lower-case letters, digits, single hyphens), else SEStatementValueInvalidUnit.
    value: str: stripped, non-empty, one line, else SEStatementValueInvalidValue.
    span: str: non-empty, one line, kept as found in the line (not stripped), else SEStatementValueInvalidSpan.
    @property def key(self) -> Tuple[str, str]: returns (kind.value, unit or "").
  hscaffold/model/module/spec/contradiction/value/exception/statement_value_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.value.exception:
    SEInvalidStatementValueException(SEInvalidModelException)
    SEStatementValueInvalidKind, SEStatementValueInvalidSpan, SEStatementValueInvalidUnit, SEStatementValueInvalidValue: each subclasses SEInvalidStatementValueException.

3. hscaffold/model/module/spec/contradiction/statement/statement.py
  class ContradictionStatement(BaseModel)
    LINE_MIN: ClassVar[int] = 1
    page: str: a relative path with "/" separators, stripped, non-empty, not absolute, with no backslash and no ".." segment, else SEContradictionStatementInvalidPage.
    line: int: an int >= LINE_MIN (bool refused), else SEContradictionStatementInvalidLine.
    text: str: stripped, non-empty, one line, else SEContradictionStatementInvalidText.
    ids: List[str]: at least one, each a stripped non-empty string with no whitespace, stored sorted and unique, else SEContradictionStatementInvalidIds.
    values: List[StatementValue] = []: None becomes []; each item a StatementValue or a mapping of one, else SEContradictionStatementInvalidValues.
  hscaffold/model/module/spec/contradiction/statement/exception/contradiction_statement_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.statement.exception:
    SEInvalidContradictionStatementException(SEInvalidModelException)
    SEContradictionStatementInvalidIds, SEContradictionStatementInvalidLine, SEContradictionStatementInvalidPage, SEContradictionStatementInvalidText, SEContradictionStatementInvalidValues: each subclasses the base.

4. hscaffold/model/module/spec/contradiction/candidate/candidate.py
  class ContradictionCandidate(BaseModel)
    SHARED_IDS_MIN: ClassVar[int] = 2
    first: ContradictionStatement: an instance or a mapping of one, else SEContradictionCandidateInvalidFirst.
    second: ContradictionStatement: else SEContradictionCandidateInvalidSecond.
    shared_ids: List[str]: at least SHARED_IDS_MIN, each non-empty with no whitespace, stored sorted and unique, else SEContradictionCandidateInvalidSharedIds.
    status: ContradictionStatus = ContradictionStatus.POSSIBLE: None becomes the default; a member or its value, else SEContradictionCandidateInvalidStatus.
    @model_validator(mode="after"): first.page == second.page raises SEContradictionCandidateSamePage.
    def with_status(self, status: ContradictionStatus) -> ContradictionCandidate: a new validated candidate with that status, the rest unchanged.
  hscaffold/model/module/spec/contradiction/candidate/exception/contradiction_candidate_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.candidate.exception:
    SEInvalidContradictionCandidateException(SEInvalidModelException)
    SEContradictionCandidateInvalidFirst, SEContradictionCandidateInvalidSecond, SEContradictionCandidateInvalidSharedIds, SEContradictionCandidateInvalidStatus, SEContradictionCandidateSamePage: each subclasses the base.

5. hscaffold/model/module/spec/contradiction/vocabulary/vocabulary.py
  class ContradictionVocabulary(BaseModel)
    units: Dict[str, List[str]]: canonical unit key to its spellings, such as "second": ["s", "sec", "second", "seconds"].
    limits: Dict[str, List[str]]: limit key to its spellings, such as "at-most": ["at most", "under"].
    modals: Dict[str, List[str]]: modal key to its spellings, such as "must-not": ["must not", "never"].
    Each field:
      - a mapping with at least one entry;
      - each key kebab-case (lower-case letters, digits, single hyphens);
      - each list non-empty, of stripped, non-empty, one-line spellings, stored lower-cased;
      - a spelling under two keys of the same mapping is refused.
      Errors: SEContradictionVocabularyInvalidUnits, SEContradictionVocabularyInvalidLimits, SEContradictionVocabularyInvalidModals.
  hscaffold/model/module/spec/contradiction/vocabulary/exception/contradiction_vocabulary_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.vocabulary.exception:
    SEInvalidContradictionVocabularyException(SEInvalidModelException)
    SEContradictionVocabularyInvalidLimits, SEContradictionVocabularyInvalidModals, SEContradictionVocabularyInvalidUnits: each subclasses the base.

The models import only hscaffold.model and hscaffold.core.exception, and never log.

### <a id="k02"></a>K02: Tests of the value extraction next to the IDs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/contradiction/value/test_value.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/spec/contradiction/value` errs only on imports of the pinned modules. `uv run ruff check tests/module/spec/contradiction/value` passes.

**Brief:**

Write the tests of `StatementValues`, the extraction of the numbers with units, limits, modal verbs and enum values of one line, and of `differences`.

Applies:
- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md), main flow step 4: "extracts the numbers, limits, units, enum values and modal verbs next to the shared IDs, and keeps the pairs whose values differ".
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

What to test, in one `TestStatementValues` class. Build the extractor with an explicit `ContradictionVocabulary` (units second [s, sec, second, seconds] and page [page, pages]; limits at-most [at most, under] and at-least [at least]; modals must [must], must-not [must not, never], may [may]). Cases:
- "a timeout of 5 seconds" gives one NUMBER value, unit "second", value "5", span "5 seconds".
- "1,000 pages" gives the value "1000".
- "under 10 s" gives one LIMIT value "at-most 10", unit "second", and no NUMBER value.
- "must not" gives the MODAL "must-not", not "must".
- A code span with one kebab-case token gives an ENUM value whose span holds the backticks.
- A number with no known unit gives nothing, and the digits of an ID such as UC-F4-09 or D47 give nothing.
- Values come in the order of their start in the line, and an empty line gives none.
- `differences` gives one pair per key whose sets of values differ, and none when the sets are equal or the key is on one side only.
- One test checks that `StatementValues()` with no vocabulary reads the section `spec-contradiction` of the packaged conf/app.yaml and finds "5 seconds".

Use parametrize for the cases of one behaviour, and sentence names. Prove the file loads with `uv run --all-packages pytest --collect-only -q tests/module/spec/contradiction/value/test_value.py`. Only an import of the pinned modules may fail: report it.

Interface (the tests and the code meet on it): hscaffold/module/spec/contradiction/value/value.py
class StatementValues
  SECTION: ClassVar[str] = "spec-contradiction"
  NUMBER: ClassVar[str]: the pattern of a number: digits, optional "," groups of three digits, optional "." and decimals; never preceded by a letter, digit, "_", "-" or ".".
  ENUM: ClassVar[str]: the pattern of a code span holding one kebab-case lower-case token, `([a-z0-9]+(?:-[a-z0-9]+)*)` between backticks.
  def __init__(self, vocabulary: Optional[ContradictionVocabulary] = None, logger: Optional[Logger] = None) -> None
    When vocabulary is None: ContradictionVocabulary.model_validate(AppConfigFile().section(SECTION)), with AppConfigFile from hscaffold.core.config.app.file.
  def of_line(self, text: str) -> List[StatementValue]
  def differences(self, first: Sequence[StatementValue], second: Sequence[StatementValue]) -> List[Tuple[StatementValue, StatementValue]]

Rules of of_line. Spellings match case-insensitively, as whole words, the longest spelling first:
- LIMIT: a limit spelling, whitespace, then a number and a unit spelling. Gives kind LIMIT, unit = the unit key, value = "&lt;limit key> &lt;number>" (the number with "," removed), span = the text from the limit spelling to the end of the unit. The number inside is not reported again as NUMBER.
- NUMBER: a number, optional whitespace, then a unit spelling followed by no letter or digit. Gives kind NUMBER, unit = the unit key, value = the number with "," removed, span = the matched text. A number with no known unit gives no value.
- MODAL: a modal spelling. Gives kind MODAL, unit None, value = the modal key, span = the matched text ("must not" wins over "must").
- ENUM: an ENUM code span. Gives kind ENUM, unit None, value = the token, span = the code span with its backticks.
- Values come in the order of their start in the line, and an empty line gives none.

differences:
- Groups each side by StatementValue.key.
- For each key on both sides whose sets of `value` differ, gives one pair: the first value of that key in first, and the first value of that key in second.
- Pairs are in the order the keys first appear in first, and the list is empty when nothing differs.

Models used, from hscaffold.model.module.spec.contradiction:
- enums.ContradictionValueKind (ENUM "enum", LIMIT "limit", MODAL "modal", NUMBER "number").
- value.value.StatementValue(kind: ContradictionValueKind, unit: Optional[str] = None, value: str, span: str; property key -> (kind.value, unit or "")).
- vocabulary.vocabulary.ContradictionVocabulary(units: Dict[str, List[str]], limits: Dict[str, List[str]], modals: Dict[str, List[str]]; keys kebab-case, spellings lower-cased).

conf/app.yaml holds the section spec-contradiction with the keys units, limits and modals, shaped as ContradictionVocabulary.

### <a id="k03"></a>K03: Tests of the ID graph pairing

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/contradiction/pair/test_pair.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/spec/contradiction/pair` errs only on imports of the pinned modules. `uv run ruff check tests/module/spec/contradiction/pair` passes.

**Brief:**

Write the tests of `CitingPairs`: the ID graph of the pages, the pairs of pages citing at least two of the same IDs, and the candidate pairs of lines whose values differ.

Applies:
- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md), main flow steps 2 to 4, and its non-functional note: the candidates come from the graph, never from every pair of the corpus.
- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md).

Setup: build a small specifications folder in `tmp_path` with real pages, named so that `SpecTree.id_of` reads their IDs (for example `uc-f4-01-*.md` and `br-f4-01-*.md`), read it into a `SpecTree` (hscaffold.module.spec.tree.tree), and pass a `StatementValues` built with an explicit `ContradictionVocabulary` (unit second [s, second, seconds]; limit at-most [under]; modal must [must], may [may]). Look at tests/module/spec/impact/helpers.py and tests/module/spec/check/helpers.py for how corpora are built.

What to test, in one `TestCitingPairs` class:
- `citations` maps each line to the sorted IDs it cites, and leaves out IDs in code spans and fences.
- `pairs` keeps two pages that share two IDs, leaves out a pair that shares one, and orders the first page by relative path.
- `candidates`:
  - two pages whose lines each cite UC-F4-01 and BR-F4-01, one with "a timeout of 5 seconds" and one with "10 seconds", give one candidate with both statements, pages, lines, the shared IDs and the status `possible`;
  - the same values give none;
  - values on a line that cites only one shared ID give none;
  - the candidates are sorted by first page, first line, second page and second line.

Page paths are relative to the specifications folder. Prove the file loads with `uv run --all-packages pytest --collect-only -q`. Only imports of the pinned modules may fail: report them.

Interface (the tests and the code meet on it): hscaffold/module/spec/contradiction/pair/pair.py
class CitingPairs
  SHARED_IDS_MIN: ClassVar[int] = 2
  def __init__(self, tree: SpecTree, values: Optional[StatementValues] = None, logger: Optional[Logger] = None) -> None
    When values is None, a StatementValues() built with no argument.
  def citations(self, document: SpecDocument) -> Dict[int, List[str]]
    Maps each line (from 1) to the sorted, unique IDs cited on it outside code and comments: document.matches(tree.citation_pattern()). Lines citing none are absent.
  def pairs(self, documents: Sequence[SpecDocument]) -> List[Tuple[SpecDocument, SpecDocument, List[str]]]
    Every two different documents that cite at least SHARED_IDS_MIN same IDs.
    - The first of a pair is the one whose relative path sorts first, and the shared IDs are sorted.
    - The pairs are found through an index of ID to pages, never by comparing every pair of the corpus.
    - The pairs are sorted by the two relative paths.
  def candidates(self, documents: Sequence[SpecDocument]) -> List[ContradictionCandidate]
    For each pair (a, b, shared), and each line la of a and lb of b:
    - common = sorted(set(ids of la) & set(ids of lb) & set(shared)).
    - When common holds at least SHARED_IDS_MIN IDs, the values of both lines are read with StatementValues.of_line(document.lines[line - 1]).
    - When StatementValues.differences(values of la, values of lb) is non-empty, one candidate is kept:
      ContradictionCandidate(
        first=ContradictionStatement(page=a.relative, line=la, text=a.lines[la - 1].strip(), ids=ids of la, values=values of la),
        second=ContradictionStatement(page=b.relative, line=lb, text=b.lines[lb - 1].strip(), ids=ids of lb, values=values of lb),
        shared_ids=common,
        status=ContradictionStatus.POSSIBLE)
    The candidates are sorted by (first.page, first.line, second.page, second.line).

Used:
- hscaffold.module.spec.tree.tree.SpecTree (citation_pattern() -> str, pages() -> List[SpecDocument]).
- hscaffold.module.spec.tree.document.document.SpecDocument (relative: str, lines: List[str], matches(pattern) -> List[Tuple[int, str]]).
- hscaffold.module.spec.contradiction.value.value.StatementValues:
  - __init__(vocabulary: Optional[ContradictionVocabulary] = None, logger=None);
  - of_line(text: str) -> List[StatementValue];
  - differences(first, second) -> List[Tuple[StatementValue, StatementValue]]: one pair per key (kind, unit) on both sides whose sets of values differ.
- Models of hscaffold.model.module.spec.contradiction:
  - ContradictionCandidate(first, second, shared_ids: List[str] of at least 2, status: ContradictionStatus = POSSIBLE) in candidate.candidate;
  - ContradictionStatement(page: str, line: int >= 1, text: str, ids: List[str], values: List[StatementValue] = []) in statement.statement;
  - StatementValue(kind, unit, value, span) in value.value;
  - ContradictionVocabulary(units, limits, modals: Dict[str, List[str]]) in vocabulary.vocabulary;
  - enums.ContradictionStatus (CLEARED "cleared", CONFIRMED "confirmed", POSSIBLE "possible").

### <a id="k04"></a>K04: Tests of the confirming agent and its errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/contradiction/agent/test_agent.py`
- `tests/module/spec/contradiction/exception/test_contradiction_errors.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/spec/contradiction/agent tests/module/spec/contradiction/exception` errs only on imports of the pinned modules. `uv run ruff check` on those folders passes.

**Brief:**

Write the tests of `ContradictionAgent`, which asks an agent of the AI coding tool whether two statements really contradict, and of the error family `SEContradictionError`.

Applies:
- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md): step 5, alternative flow A2 and error flow E2, the AI involvement section, and the note that the agent receives only the two statements.
- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md): the agent never decides.
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Use the real stand-in adapter `StandInAiToolAdapter` of tests/engine/orchestrator/run/agent/stand_in_ai_tool.py, which runs a Python script as the tool. Read its output reader (tests/engine/orchestrator/run/agent/stand_in_output.py) to know what the script must print. No `unittest.mock`. Run coroutines through `asyncio.run` (no async tests).

What to test, in one `TestContradictionAgent` class:
- `request` holds no tool, the tier `light`, the timeout and the task id `contradiction-<number>`, and a prompt that holds both statements' texts but neither page path nor the text of any other line.
- `review` gives a new candidate with status `confirmed` for `{"contradiction": true}` and `cleared` for false.
- `review` raises `SEContradictionAgentFailed` for each of these:
  - an adapter whose executable does not exist (the agent cannot be reached);
  - a script that exits non-zero, so the run does not end done;
  - a result with no `contradiction` key, or a non-bool one (outside the brief).

In test_contradiction_errors.py, one `TestContradictionErrors` class: both exceptions take (cause, action), `SEContradictionAgentFailed` subclasses `SEContradictionError`, which subclasses `SEError`, both have `EXIT_CODE == ExitCode.FAILURE`, and the package re-exports both.

Prove the files load with `uv run --all-packages pytest --collect-only -q`. Only imports of the pinned modules may fail: report them.

Interface (the tests and the code meet on it): hscaffold/module/spec/contradiction/exception/contradiction_errors.py, re-exported by hscaffold.module.spec.contradiction.exception in a sorted __all__:
  class SEContradictionError(SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  class SEContradictionAgentFailed(SEContradictionError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  Both are built as (cause: str, action: str). SEError is in hscaffold.core.exception, and ExitCode in hscaffold.core.exception.enums.

hscaffold/module/spec/contradiction/agent/agent.py
class ContradictionAgent
  TASK_ID: ClassVar[str] = "contradiction-{number}"
  TIER: ClassVar[AgentTier] = AgentTier.LIGHT
  TIMEOUT_S: ClassVar[int] = 300
  ANSWER_KEY: ClassVar[str] = "contradiction"
  PROMPT: ClassVar[str]: the brief, with the placeholders {first} and {second} only. It asks whether the two statements contradict, asks for one JSON object {"contradiction": bool, "reason": str} and nothing else, and says never to decide which statement holds.
  def __init__(self, adapter: AiToolAdapter, worktree: Path, logger: Optional[Logger] = None) -> None
  def request(self, candidate: ContradictionCandidate, number: int) -> AgentRequest
    AgentRequest(task_id=TASK_ID.format(number=number), tier=TIER, prompt=PROMPT.format(first=candidate.first.text, second=candidate.second.text), tools=[], worktree=str(worktree), timeout_s=TIMEOUT_S)
  async def review(self, candidate: ContradictionCandidate, number: int) -> ContradictionCandidate
    - Runs run = AgentRunFactory(adapter, self.request(candidate, number)).create(), then await run.execute().
    - Returns candidate.with_status(ContradictionStatus.CONFIRMED) when run.result.output.result[ANSWER_KEY] is True, and candidate.with_status(ContradictionStatus.CLEARED) when it is False.
    - Raises SEContradictionAgentFailed, logged at ERROR first and raised `from error` where there is a cause, when:
      - the run raises SEAgentRunError (hscaffold.engine.orchestrator.run.agent.exception: unavailable, timeout, unreadable output);
      - run.result is None, or its status is not AgentStatus.DONE;
      - output.result is None, or its ANSWER_KEY is missing or not a bool (an answer outside the brief).
    - Never logs the prompt, the statements or the output.

Used:
- hscaffold.extension.adapter.ai.tool.AiToolAdapter.
- hscaffold.engine.orchestrator.run.agent.factory.factory.AgentRunFactory(adapter, request).create() -> AgentRun, whose result is Optional[AgentResult] (status: AgentStatus, output: AgentOutput(text, result: Optional[Dict[str, JsonValue]])).
- hscaffold.model.extension.adapter.ai.run.enums: AgentTier (STRONG, MID, LIGHT "light"), AgentStatus (DONE, BLOCKED, FAILED).
- hscaffold.model.extension.adapter.ai.run.request.request.AgentRequest.
- hscaffold.model.module.spec.contradiction:
  - candidate.candidate.ContradictionCandidate(first: ContradictionStatement, second: ContradictionStatement, shared_ids: List[str] of at least 2, status: ContradictionStatus = POSSIBLE; with_status(status) -> ContradictionCandidate);
  - statement.statement.ContradictionStatement(page: str, line: int >= 1, text: str, ids: List[str], values: List[StatementValue] = []);
  - enums.ContradictionStatus (CLEARED "cleared", CONFIRMED "confirmed", POSSIBLE "possible").

### <a id="k05"></a>K05: Tests of the contradiction check and its questions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/contradiction/contradiction/helpers.py`
- `tests/module/spec/contradiction/contradiction/test_question.py`
- `tests/module/spec/contradiction/contradiction/test_confirmation.py`
- `tests/module/spec/contradiction/contradiction/test_skip.py`
- `tests/module/spec/contradiction/contradiction/test_record.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/spec/contradiction/contradiction` errs only on imports of the pinned modules. `uv run ruff check tests/module/spec/contradiction/contradiction` passes.

**Brief:**

Write the tests of `ContradictionCheck`, the semantic check that turns each contradiction candidate into one clarification question. They cover the acceptance criteria 1, 2, 3, 4, 6 and 9 of TICKET.md.

Applies:
- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md).
- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md).
- E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

The folder `tests/module/spec/contradiction/contradiction/` holds the tests of contradiction.py, one `Test<Subject>` class per file. helpers.py holds the functions they share:
- one that writes a corpus in `tmp_path`: two pages named so `SpecTree.id_of` reads their IDs, each with a line citing the same two IDs (for example UC-F4-01 and BR-F4-01), one saying "The timeout is 5 seconds" and the other "10 seconds";
- one that reads it into a `SpecTree`;
- one that builds a valid `HarnessConfig` with no `ai-tools` (see tests/module/spec/clarification/clarification/helpers.py and tests/module/spec/check/helpers.py).

Tests (sentence names):
- test_question.py (AC 1 and 2):
  - with no AI tool, one finding of check `contradiction` on the first page and line;
  - its finding text names both pages, lines and statements and starts with "Possible";
  - its options in order: first page holds, second page holds, both hold, neither (free), with the recommended one first;
  - the first option's edit changes the second page's line "10 seconds" to "5 seconds", and the second option mirrors it.
- test_confirmation.py (AC 3 and 4), with `StandInAiToolAdapter` of tests/engine/orchestrator/run/agent/stand_in_ai_tool.py passed as `adapter`:
  - an agent answering {"contradiction": false} drops the pair;
  - true keeps it, with a finding starting "Confirmed";
  - an adapter whose executable does not exist, or an answer outside the brief, keeps the pair as "Possible" and leaves exactly one notice (UNCONFIRMED_NOTICE) in `check.notices`.
- test_skip.py (AC 9): a page whose IDs check fails (for example a page citing an unknown ID, or one whose name ID is wrong; read SpecIdCheck in src/hscaffold/module/spec/check/structure/reference/id.py) is left out of the search, and `check.notices` holds one SKIPPED_NOTICE naming it. Notices are reset at each `questions` call.
- test_record.py (AC 6):
  - run `SpecClarification(root, tree, console, record).raise_all([check], config)`, answer the question with the option "Both hold" (build the answered question with `question.answered(3, now)` and write it with `ClarificationRecord.write`);
  - then raise again: no question;
  - change the second statement's value: the question comes back.
- In every test, no page of the corpus changed (AC 8): compare the bytes before and after.

No mocks, and no async tests (use asyncio.run if needed). Prove the files load with `uv run --all-packages pytest --collect-only -q`. Only imports of the pinned modules may fail: report them.

Interface (the tests and the code meet on it): hscaffold/module/spec/check/semantic/semantic.py (changed)
  SemanticCheck.__init__(self, logger: Optional[Logger] = None) also sets self.notices: List[str] = []: the warnings of its last run, one line each.

hscaffold/module/spec/contradiction/contradiction.py
class ContradictionCheck(SemanticCheck)
  NAME: ClassVar[ClarificationCheck] = ClarificationCheck.CONTRADICTION
  FINDING: ClassVar[str] = '{status} contradiction on {ids}: {first_page} line {first_line} says "{first_text}", {second_page} line {second_line} says "{second_text}".'
  FIRST_LABEL: ClassVar[str] = "The first page holds: {page}"
  SECOND_LABEL: ClassVar[str] = "The second page holds: {page}"
  BOTH_LABEL: ClassVar[str] = "Both hold, for different cases"
  NEITHER_LABEL: ClassVar[str] = "Neither: I will write a new value"
  SKIPPED_NOTICE: ClassVar[str] = "The contradiction search skipped {count} pages whose IDs check fails: {pages}."
  UNCONFIRMED_NOTICE: ClassVar[str] = "The agent could not confirm {count} contradiction candidates, kept as possible."
  def __init__(self, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, values: Optional[StatementValues] = None, logger: Optional[Logger] = None) -> None
    Calls super().__init__() without a logger and stores its own logger. lookup defaults to AdapterLookup().
  def candidates(self, tree: SpecTree) -> List[ContradictionCandidate]
    - Runs SpecIdCheck().check(tree) and leaves out every page (by relative path) with a finding.
    - When any page is left out, appends SKIPPED_NOTICE to self.notices, with count and the sorted relative paths joined by ", ".
    - Returns CitingPairs(tree, values).candidates(the other pages of tree.pages()).
  def adapter_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]
    The adapter given; else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT); None when that list is empty. Raises what the lookup raises.
  def confirm(self, tree: SpecTree, config: HarnessConfig, candidates: Sequence[ContradictionCandidate]) -> List[ContradictionCandidate]
    - No candidates: []. No adapter (adapter_for gives None): the candidates unchanged, all POSSIBLE, and no notice.
    - Otherwise each candidate, numbered from 1, goes to ContradictionAgent(adapter, tree.folder).review(candidate, number), in one asyncio.run of an async helper, in order.
    - SEContradictionAgentFailed keeps that candidate POSSIBLE. An SEError raised by adapter_for keeps all of them POSSIBLE.
    - CLEARED candidates are dropped, and CONFIRMED ones kept.
    - When at least one was kept POSSIBLE because of a failure, appends one UNCONFIRMED_NOTICE with that count.
  def finding(self, tree: SpecTree, candidate: ContradictionCandidate) -> ClarificationFinding
    - Built with self._clarification(document of candidate.first.page, candidate.first.line, FINDING filled in, options).
    - In FINDING, status is "Possible" for POSSIBLE and "Confirmed" for CONFIRMED, ids is ", ".join(shared_ids), and the texts are the statements' texts.
    - The options, in this order, the recommended one first:
      1. ClarificationOption(label=FIRST_LABEL with first.page, edit=ClarificationEdit(page=second.page, line=second.line, before=the second page's line exactly as in its document.lines, after=that line with the span of each differing value of the second replaced by the span of the first's)). The edit is given only when each such span occurs exactly once in that line, else edit=None.
      2. SECOND_LABEL with second.page, the mirror edit on the first page.
      3. BOTH_LABEL, with no edit.
      4. NEITHER_LABEL, with free=True.
  def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]
    Resets self.notices to [], then candidates, then confirm, then one finding per kept candidate, in candidate order. It writes no file and changes no page.

hscaffold/module/spec/contradiction/agent/agent.py
  class ContradictionAgent: __init__(adapter: AiToolAdapter, worktree: Path, logger=None).
    - request(candidate, number) -> AgentRequest: task id "contradiction-{number}", tier LIGHT, no tools, a prompt holding only the two statements' texts.
    - async review(candidate, number) -> ContradictionCandidate: CONFIRMED for {"contradiction": true}, CLEARED for false.
    - Raises SEContradictionAgentFailed when the run fails or does not end DONE, or the answer is outside the brief.
hscaffold.module.spec.contradiction.exception: SEContradictionError(SEError), SEContradictionAgentFailed(SEContradictionError), both (cause, action).
hscaffold/module/spec/contradiction/pair/pair.py
  class CitingPairs(tree: SpecTree, values: Optional[StatementValues] = None, logger=None).
    - candidates(documents) -> List[ContradictionCandidate]: one per pair of lines of two pages that both cite at least two of the IDs the pages share and whose values differ, status POSSIBLE, sorted by first page, first line, second page and second line.
hscaffold/module/spec/contradiction/value/value.py
  class StatementValues(vocabulary: Optional[ContradictionVocabulary] = None, logger=None).
    - of_line(text) -> List[StatementValue].
    - differences(first, second) -> List[Tuple[StatementValue, StatementValue]].
    - Reads the section spec-contradiction of conf/app.yaml by default.
Models of hscaffold.model.module.spec.contradiction:
  - enums.ContradictionStatus (CLEARED, CONFIRMED, POSSIBLE) and enums.ContradictionValueKind (ENUM, LIMIT, MODAL, NUMBER);
  - value.value.StatementValue(kind, unit, value, span);
  - statement.statement.ContradictionStatement(page, line, text, ids, values);
  - candidate.candidate.ContradictionCandidate(first, second, shared_ids, status = POSSIBLE; with_status(status));
  - vocabulary.vocabulary.ContradictionVocabulary(units, limits, modals).
Used from T3.32 and before:
  - ClarificationFinding, ClarificationOption(label, reason=None, edit=None, free=False), ClarificationEdit(page, line, before, after);
  - ClarificationCheck.CONTRADICTION;
  - SpecClarification(root, tree, console=None, record=None).raise_all(checks, config, asking=True);
  - ClarificationRecord(root, run=None).write(questions);
  - ClarificationQuestion.answered(answer, answered_at, applied=False);
  - SpecIdCheck().check(tree) -> List[SpecFinding] (page, line, check, message);
  - AdapterLookup (hscaffold.extension.adapter.lookup.lookup).ai_tools(config, scope, chosen) -> List[AiToolAdapter].

### <a id="k06"></a>K06: Tests of the search flow, spec check and the speed budget

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/contradiction/search/helpers.py`
- `tests/module/spec/contradiction/search/test_search.py`
- `tests/module/spec/contradiction/search/test_check.py`
- `tests/module/spec/contradiction/search/test_speed.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/spec/contradiction/search` errs only on imports of the pinned modules. `uv run ruff check tests/module/spec/contradiction/search` passes.

**Brief:**

Write the tests of the flow `ContradictionSearch` (the module behind `hscaffold spec contradictions`), of `hscaffold spec check` running the contradiction check by default, and of the speed budget. They cover the acceptance criteria 5, 7 and 8 of TICKET.md and NFR-PERF-03.

Applies:
- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md): the trigger, A1 (JSON) and the postconditions.
- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md): its examples table.
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- NFR-PERF-03 (docs/specs/05-non-functional/performance.md): 1,000 pages checked in under 10 seconds, without an agent.

helpers.py: write a project in `tmp_path` with a valid `harness.yaml` (modules.specs true, no ai-tools) and a docs/specs corpus. See tests/module/spec/check/helpers.py and tests/module/spec/impact/helpers.py for how a project and `ScopeRoots` are built, and how a non-interactive `TerminalConsole` is captured. The corpus holds two pages citing the same two IDs on one line each, with 5 seconds and 10 seconds. It must otherwise pass the structural checks.

Tests:
- test_search.py, one `TestContradictionSearch`:
  - with no terminal, `search()` returns ExitCode.SUCCESS and the output holds the question as a warning (AC 5);
  - with `report_format=SpecReportFormat.JSON`, the output is one JSON object whose `questions` list holds one question of check `contradiction`;
  - a missing folder raises SESpecFolderMissing;
  - no page changed (AC 8).
- test_check.py, one `TestCheck`:
  - `SpecCheck(roots, ...)` built with no `checks` on a corpus with contradictions only returns ExitCode.SUCCESS and reports the question (AC 7);
  - with one broken link as well, it returns ExitCode.FAILURE as for the link alone;
  - `checks=[]` raises no contradiction question;
  - no page changed.
- test_speed.py, one `TestSpeed`: a generated corpus of 1,000 pages sharing IDs in groups, read and searched by `ContradictionCheck().questions(tree, config)` with no AI tool, in under 10 seconds.

No mocks, and no async tests. Prove the files load with `uv run --all-packages pytest --collect-only -q`. Only imports of the pinned modules may fail: report them.

Interface (the tests and the code meet on it): hscaffold/module/spec/contradiction/search/search.py
class ContradictionSearch(SpecFlow)
  COMMAND: ClassVar[str] = "spec contradictions"
  MISSING_ACTION: ClassVar[str] = "Run hscaffold spec init, or name another folder with --folder."
  def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, check: Optional[ContradictionCheck] = None, logger: Optional[Logger] = None) -> None
    check defaults to ContradictionCheck().
  def read(self) -> SpecTree
    Normalises the folder and adds every page of SpecTree(root / folder).paths().
    Raises SESpecFolderInvalid, SESpecFolderMissing (when the folder does not exist) and SESpecPageUnreadable.
  def write_json(self, questions: Sequence[ClarificationQuestion]) -> None
    Writes one JSON object {"questions": [question.model_dump(mode="json", by_alias=True), ...]} through the console, with sort_keys=True and indent=2.
  def search(self) -> ExitCode
    - config = self._spec_config(), then tree = self.read().
    - questions = SpecClarification(root, tree, console).raise_all([check], config, asking=report_format is TEXT).
    - In TEXT, settle(questions, 0, ExitCode.SUCCESS). In JSON, write_json(questions).
    - Always returns ExitCode.SUCCESS once read, and writes no page.
    - Raises SELifecycleConfigRefused, SESpecModuleOff, SESpecFolderInvalid, SESpecFolderMissing and SESpecPageUnreadable.

hscaffold/module/spec/check/check.py (changed)
  SpecCheck(roots, folder=None, console=None, report_format=SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger=None):
    - checks=None now runs [ContradictionCheck()];
    - checks=[] runs none;
    - a given list runs as given.
  check() -> ExitCode keeps its exit code from the structural findings alone.

hscaffold/module/spec/contradiction/contradiction.py
  class ContradictionCheck(SemanticCheck): __init__(adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, values: Optional[StatementValues] = None, logger=None).
    - questions(tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]: one finding of check ClarificationCheck.CONTRADICTION per pair of lines of two pages that both cite at least two of the IDs the pages share and whose numbers, limits, modal verbs or enum values differ.
    - With no AI tool, the finding text starts with "Possible".
    - self.notices: List[str] holds the warnings of its last run.

Used:
  - hscaffold.module.spec.flow.SpecFlow;
  - hscaffold.model.module.lifecycle.root.roots.ScopeRoots;
  - hscaffold.core.terminal.output.console.console.TerminalConsole;
  - hscaffold.model.module.spec.check.enums.SpecReportFormat (TEXT, JSON);
  - hscaffold.core.exception.enums.ExitCode (SUCCESS, FAILURE);
  - hscaffold.module.spec.clarification.clarification.SpecClarification;
  - hscaffold.module.spec.exception: SESpecFolderMissing, SESpecFolderInvalid, SESpecPageUnreadable, SESpecModuleOff.

### <a id="k07"></a>K07: Tests of the notices of a semantic check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/check/semantic/test_semantic.py`
- `tests/module/spec/check/semantic/stand_in_check.py`
- `tests/module/spec/clarification/clarification/test_raise.py`
- `tests/module/spec/clarification/clarification/stand_in_check.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/spec/check/semantic tests/module/spec/clarification/clarification` loads with no error. `uv run ruff check` on those folders passes. The new tests fail only because `SemanticCheck` has no `notices` yet.

**Brief:**

Extend the existing tests so that a semantic check can leave warnings (notices) that `SpecClarification` reports. The contradiction search needs this for "a warning says so" (agent unreachable) and "a warning names them" (pages skipped).

Applies:
- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md): A2 and E1.
- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md): never a refusal and never a change of the exit code.

What to change:
- Keep every existing test.
- The two stand-in checks (`StandInCheck` in each folder) gain an optional `notices: Sequence[str] = ()` argument. Their `questions` sets `self.notices = list(notices)`.
- In test_semantic.py, add a test that a new check's `notices` is an empty list.
- In test_raise.py, add tests:
  - the notices of a check that ran are in `clarification.notices` after `raise_all`, in order, after those of other checks;
  - `settle` prints them in the text report through the notice line, as it does for a check that stopped;
  - the exit code given to `settle` is unchanged.

Do not add a file to tests/module/spec/clarification/clarification/: it is at the limit of five Python files. Prove the files load with `uv run --all-packages pytest --collect-only -q`.

Interface (the tests and the code meet on it): hscaffold/module/spec/check/semantic/semantic.py (changed)
  class SemanticCheck(ABC)
    NAME: ClassVar[ClarificationCheck]
    def __init__(self, logger: Optional[Logger] = None) -> None: sets self.logger and self.notices: List[str] = [], the warnings of the check's last run, one line each, listed under Attributes.
    def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding] (abstract, unchanged)

hscaffold/module/spec/clarification/clarification.py (changed)
  class SpecClarification: signatures unchanged.
    __init__(root: Path, tree: SpecTree, console: Optional[TerminalConsole] = None, record: Optional[ClarificationRecord] = None, logger=None)
    raise_all(checks: Sequence[SemanticCheck], config: HarnessConfig, asking: bool = True) -> List[ClarificationQuestion]
    settle(questions: Sequence[ClarificationQuestion], failure_count: int, code: ExitCode) -> List[ClarificationQuestion]
    notices: List[str]
  _gather(checks, config):
    - after a check returns its findings, each string of check.notices is logged at WARNING (its length, never its text) and appended to self.notices, in order;
    - a check that raises still gives its existing "The &lt;name> check stopped with &lt;Error> and was skipped." notice.
  settle prints self.notices through report.write_notice as before. Nothing changes the exit code.

### <a id="k08"></a>K08: The contradiction models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K09](#k09), [K11](#k11), [K10](#k10), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/contradiction/__init__.py`
- `src/hscaffold/model/module/spec/contradiction/enums.py`
- `src/hscaffold/model/module/spec/contradiction/value/__init__.py`
- `src/hscaffold/model/module/spec/contradiction/value/value.py`
- `src/hscaffold/model/module/spec/contradiction/value/exception/__init__.py`
- `src/hscaffold/model/module/spec/contradiction/value/exception/statement_value_exceptions.py`
- `src/hscaffold/model/module/spec/contradiction/statement/__init__.py`
- `src/hscaffold/model/module/spec/contradiction/statement/statement.py`
- `src/hscaffold/model/module/spec/contradiction/statement/exception/__init__.py`
- `src/hscaffold/model/module/spec/contradiction/statement/exception/contradiction_statement_exceptions.py`
- `src/hscaffold/model/module/spec/contradiction/candidate/__init__.py`
- `src/hscaffold/model/module/spec/contradiction/candidate/candidate.py`
- `src/hscaffold/model/module/spec/contradiction/candidate/exception/__init__.py`
- `src/hscaffold/model/module/spec/contradiction/candidate/exception/contradiction_candidate_exceptions.py`
- `src/hscaffold/model/module/spec/contradiction/vocabulary/__init__.py`
- `src/hscaffold/model/module/spec/contradiction/vocabulary/vocabulary.py`
- `src/hscaffold/model/module/spec/contradiction/vocabulary/exception/__init__.py`
- `src/hscaffold/model/module/spec/contradiction/vocabulary/exception/contradiction_vocabulary_exceptions.py`

**Done when:** `uv run pytest tests/model/module/spec/contradiction -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/spec/contradiction` and `uv run mypy src/hscaffold/model/module/spec/contradiction` pass.

**Brief:**

Create the Pydantic models of the contradiction search, exactly as the pinned interface says, so that the tests of K01 pass.

Applies:
- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md).
- E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md).
- The layout of docs/specs/03-technical/repository-layout.md.

Follow AGENT.md: Models (D37), Pydantic models, File shape, Exceptions and Messages. Each model has its exceptions in its own `exception/` package. Validators are named `validate_<field>`, use mode="before" and have no @classmethod. A field error reads "Invalid &lt;field>: {value!r}." then "Must be ...". The models never log and import only hscaffold.model and hscaffold.core.exception. Write a Google docstring on every class and method (Attributes lists every field and ClassVar), in British English. Model it on the clarification models of src/hscaffold/model/module/spec/clarification/ (finding, option, question) for shape, path checks and messages.

Interface (the tests and the code meet on it): Package hscaffold.model.module.spec.contradiction

Common rules:
- Pydantic v2 models, `model_config = ConfigDict(extra="forbid", frozen=True)`.
- Every field has `Field(description=...)` and a `validate_<field>` `@field_validator(mode="before")` raising its own exception.
- Every exception is built as `(cause: str, action: str)`.
- Each `exception/__init__.py` re-exports its grouped file in a sorted `__all__`.

1. hscaffold/model/module/spec/contradiction/enums.py
  @unique class ContradictionStatus(StrEnum): CLEARED = "cleared"; CONFIRMED = "confirmed"; POSSIBLE = "possible"
  @unique class ContradictionValueKind(StrEnum): ENUM = "enum"; LIMIT = "limit"; MODAL = "modal"; NUMBER = "number"

2. hscaffold/model/module/spec/contradiction/value/value.py
  class StatementValue(BaseModel)
    kind: ContradictionValueKind: a member or its value, else SEStatementValueInvalidKind.
    unit: Optional[str] = None: None, or a stripped non-empty kebab-case key (lower-case letters, digits, single hyphens), else SEStatementValueInvalidUnit.
    value: str: stripped, non-empty, one line, else SEStatementValueInvalidValue.
    span: str: non-empty, one line, kept as found in the line (not stripped), else SEStatementValueInvalidSpan.
    @property def key(self) -> Tuple[str, str]: returns (kind.value, unit or "").
  hscaffold/model/module/spec/contradiction/value/exception/statement_value_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.value.exception:
    SEInvalidStatementValueException(SEInvalidModelException)
    SEStatementValueInvalidKind, SEStatementValueInvalidSpan, SEStatementValueInvalidUnit, SEStatementValueInvalidValue: each subclasses SEInvalidStatementValueException.

3. hscaffold/model/module/spec/contradiction/statement/statement.py
  class ContradictionStatement(BaseModel)
    LINE_MIN: ClassVar[int] = 1
    page: str: a relative path with "/" separators, stripped, non-empty, not absolute, with no backslash and no ".." segment, else SEContradictionStatementInvalidPage.
    line: int: an int >= LINE_MIN (bool refused), else SEContradictionStatementInvalidLine.
    text: str: stripped, non-empty, one line, else SEContradictionStatementInvalidText.
    ids: List[str]: at least one, each a stripped non-empty string with no whitespace, stored sorted and unique, else SEContradictionStatementInvalidIds.
    values: List[StatementValue] = []: None becomes []; each item a StatementValue or a mapping of one, else SEContradictionStatementInvalidValues.
  hscaffold/model/module/spec/contradiction/statement/exception/contradiction_statement_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.statement.exception:
    SEInvalidContradictionStatementException(SEInvalidModelException)
    SEContradictionStatementInvalidIds, SEContradictionStatementInvalidLine, SEContradictionStatementInvalidPage, SEContradictionStatementInvalidText, SEContradictionStatementInvalidValues: each subclasses the base.

4. hscaffold/model/module/spec/contradiction/candidate/candidate.py
  class ContradictionCandidate(BaseModel)
    SHARED_IDS_MIN: ClassVar[int] = 2
    first: ContradictionStatement: an instance or a mapping of one, else SEContradictionCandidateInvalidFirst.
    second: ContradictionStatement: else SEContradictionCandidateInvalidSecond.
    shared_ids: List[str]: at least SHARED_IDS_MIN, each non-empty with no whitespace, stored sorted and unique, else SEContradictionCandidateInvalidSharedIds.
    status: ContradictionStatus = ContradictionStatus.POSSIBLE: None becomes the default; a member or its value, else SEContradictionCandidateInvalidStatus.
    @model_validator(mode="after"): first.page == second.page raises SEContradictionCandidateSamePage.
    def with_status(self, status: ContradictionStatus) -> ContradictionCandidate: a new validated candidate with that status, the rest unchanged.
  hscaffold/model/module/spec/contradiction/candidate/exception/contradiction_candidate_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.candidate.exception:
    SEInvalidContradictionCandidateException(SEInvalidModelException)
    SEContradictionCandidateInvalidFirst, SEContradictionCandidateInvalidSecond, SEContradictionCandidateInvalidSharedIds, SEContradictionCandidateInvalidStatus, SEContradictionCandidateSamePage: each subclasses the base.

5. hscaffold/model/module/spec/contradiction/vocabulary/vocabulary.py
  class ContradictionVocabulary(BaseModel)
    units: Dict[str, List[str]]: canonical unit key to its spellings, such as "second": ["s", "sec", "second", "seconds"].
    limits: Dict[str, List[str]]: limit key to its spellings, such as "at-most": ["at most", "under"].
    modals: Dict[str, List[str]]: modal key to its spellings, such as "must-not": ["must not", "never"].
    Each field:
      - a mapping with at least one entry;
      - each key kebab-case (lower-case letters, digits, single hyphens);
      - each list non-empty, of stripped, non-empty, one-line spellings, stored lower-cased;
      - a spelling under two keys of the same mapping is refused.
      Errors: SEContradictionVocabularyInvalidUnits, SEContradictionVocabularyInvalidLimits, SEContradictionVocabularyInvalidModals.
  hscaffold/model/module/spec/contradiction/vocabulary/exception/contradiction_vocabulary_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.vocabulary.exception:
    SEInvalidContradictionVocabularyException(SEInvalidModelException)
    SEContradictionVocabularyInvalidLimits, SEContradictionVocabularyInvalidModals, SEContradictionVocabularyInvalidUnits: each subclasses the base.

The models import only hscaffold.model and hscaffold.core.exception, and never log.

### <a id="k12"></a>K12: Notices of a semantic check gathered by the clarification flow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K07](#k07) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/check/semantic/semantic.py`
- `src/hscaffold/module/spec/clarification/clarification.py`
- `src/hscaffold/module/spec/contradiction/__init__.py`

**Done when:** `uv run pytest tests/module/spec/check tests/module/spec/clarification -n 2`, `uv run pytest tests/convention -n 2`, and `uv run ruff check` and `uv run mypy` on src/hscaffold/module/spec pass.

**Brief:**

Let a semantic check leave warnings that `spec check` reports, without changing its behaviour. Also create the empty package marker `src/hscaffold/module/spec/contradiction/__init__.py`, which the other contradiction tasks build in. The tests of K07 must pass, and every existing test of tests/module/spec/check and tests/module/spec/clarification must still pass.

Applies:
- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md): A2 "a warning says so" and E1 "a warning names them".
- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md): no refusal, no rewrite and no change of the exit code.
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

What to change:
- SemanticCheck.__init__ sets `self.notices: List[str] = []`, listed under Attributes.
- `SpecClarification._gather` appends each notice of a check that returned to `self.notices`, and logs at WARNING its length, never its text.

Keep every signature, and keep the broad `except Exception` as it is. The package `__init__.py` is empty. Follow AGENT.md: Logging, docstrings and banners.

Interface (the tests and the code meet on it): hscaffold/module/spec/check/semantic/semantic.py (changed)
  class SemanticCheck(ABC)
    NAME: ClassVar[ClarificationCheck]
    def __init__(self, logger: Optional[Logger] = None) -> None: sets self.logger and self.notices: List[str] = [], the warnings of the check's last run, one line each, listed under Attributes.
    def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding] (abstract, unchanged)

hscaffold/module/spec/clarification/clarification.py (changed)
  class SpecClarification: signatures unchanged.
    __init__(root: Path, tree: SpecTree, console: Optional[TerminalConsole] = None, record: Optional[ClarificationRecord] = None, logger=None)
    raise_all(checks: Sequence[SemanticCheck], config: HarnessConfig, asking: bool = True) -> List[ClarificationQuestion]
    settle(questions: Sequence[ClarificationQuestion], failure_count: int, code: ExitCode) -> List[ClarificationQuestion]
    notices: List[str]
  _gather(checks, config):
    - after a check returns its findings, each string of check.notices is logged at WARNING (its length, never its text) and appended to self.notices, in order;
    - a check that raises still gives its existing "The &lt;name> check stopped with &lt;Error> and was skipped." notice.
  settle prints self.notices through report.write_notice as before. Nothing changes the exit code.

### <a id="k09"></a>K09: The value extraction and its vocabulary catalogue

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K08](#k08) | [K10](#k10), [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/contradiction/value/__init__.py`
- `src/hscaffold/module/spec/contradiction/value/value.py`
- `src/hscaffold/conf/app.yaml`

**Done when:** `uv run pytest tests/module/spec/contradiction/value -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/contradiction/value` and `uv run mypy src/hscaffold/module/spec/contradiction/value` pass.

**Brief:**

Implement `StatementValues`, which reads the numbers with units, limits, modal verbs and enum values of one line and compares two lines' values, and add its vocabulary to conf/app.yaml. The tests of K02 must pass.

Applies:
- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md), step 4.
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), and TICKET.md's assumption: the most conservative extraction, so a number with no known unit gives nothing.
- The layout of docs/specs/03-technical/repository-layout.md.

conf/app.yaml:
- Add one section `spec-contradiction` at the end, with kebab-case keys (D38).
- units: at least second [s, sec, secs, second, seconds], millisecond [ms, millisecond, milliseconds], minute [min, mins, minute, minutes], hour [h, hour, hours], day [day, days], percent ["%", percent], page [page, pages], line [line, lines], character [character, characters], file [file, files], byte [byte, bytes], kilobyte [kb, kilobyte, kilobytes], megabyte [mb, megabyte, megabytes].
- limits: at-most [at most, no more than, up to, under, below, less than, within], at-least [at least, no less than, over, above, more than].
- modals: must [must, shall], must-not [must not, shall not, never], should [should], should-not [should not], may [may], may-not [may not].
- Only append this section, and leave the rest of the file unchanged.

The patterns are ClassVars. Build the regular expressions from the vocabulary once, in the constructor, so that one line costs one pass per kind: the 1,000-page budget of NFR-PERF-03 (docs/specs/05-non-functional/performance.md) depends on it. Log at DEBUG with lazy arguments, and never log a line's text. Follow AGENT.md: File shape, banners, docstrings, Logging and Typing.

Interface (the tests and the code meet on it): hscaffold/module/spec/contradiction/value/value.py
class StatementValues
  SECTION: ClassVar[str] = "spec-contradiction"
  NUMBER: ClassVar[str]: the pattern of a number: digits, optional "," groups of three digits, optional "." and decimals; never preceded by a letter, digit, "_", "-" or ".".
  ENUM: ClassVar[str]: the pattern of a code span holding one kebab-case lower-case token, `([a-z0-9]+(?:-[a-z0-9]+)*)` between backticks.
  def __init__(self, vocabulary: Optional[ContradictionVocabulary] = None, logger: Optional[Logger] = None) -> None
    When vocabulary is None: ContradictionVocabulary.model_validate(AppConfigFile().section(SECTION)), with AppConfigFile from hscaffold.core.config.app.file.
  def of_line(self, text: str) -> List[StatementValue]
  def differences(self, first: Sequence[StatementValue], second: Sequence[StatementValue]) -> List[Tuple[StatementValue, StatementValue]]

Rules of of_line. Spellings match case-insensitively, as whole words, the longest spelling first:
- LIMIT: a limit spelling, whitespace, then a number and a unit spelling. Gives kind LIMIT, unit = the unit key, value = "&lt;limit key> &lt;number>" (the number with "," removed), span = the text from the limit spelling to the end of the unit. The number inside is not reported again as NUMBER.
- NUMBER: a number, optional whitespace, then a unit spelling followed by no letter or digit. Gives kind NUMBER, unit = the unit key, value = the number with "," removed, span = the matched text. A number with no known unit gives no value.
- MODAL: a modal spelling. Gives kind MODAL, unit None, value = the modal key, span = the matched text ("must not" wins over "must").
- ENUM: an ENUM code span. Gives kind ENUM, unit None, value = the token, span = the code span with its backticks.
- Values come in the order of their start in the line, and an empty line gives none.

differences:
- Groups each side by StatementValue.key.
- For each key on both sides whose sets of `value` differ, gives one pair: the first value of that key in first, and the first value of that key in second.
- Pairs are in the order the keys first appear in first, and the list is empty when nothing differs.

Models used, from hscaffold.model.module.spec.contradiction:
- enums.ContradictionValueKind (ENUM "enum", LIMIT "limit", MODAL "modal", NUMBER "number").
- value.value.StatementValue(kind: ContradictionValueKind, unit: Optional[str] = None, value: str, span: str; property key -> (kind.value, unit or "")).
- vocabulary.vocabulary.ContradictionVocabulary(units: Dict[str, List[str]], limits: Dict[str, List[str]], modals: Dict[str, List[str]]; keys kebab-case, spellings lower-cased).

conf/app.yaml holds the section spec-contradiction with the keys units, limits and modals, shaped as ContradictionVocabulary.

### <a id="k11"></a>K11: The confirming agent and the contradiction errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K08](#k08) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/contradiction/agent/__init__.py`
- `src/hscaffold/module/spec/contradiction/agent/agent.py`
- `src/hscaffold/module/spec/contradiction/exception/__init__.py`
- `src/hscaffold/module/spec/contradiction/exception/contradiction_errors.py`

**Done when:** `uv run pytest tests/module/spec/contradiction/agent tests/module/spec/contradiction/exception -n 2`, `uv run pytest tests/convention -n 2`, and `uv run ruff check` and `uv run mypy` on src/hscaffold/module/spec/contradiction/agent and src/hscaffold/module/spec/contradiction/exception pass.

**Brief:**

Implement `ContradictionAgent`, which asks one agent of the AI coding tool whether two statements contradict, and the error family `SEContradictionError`. The tests of K04 must pass.

Applies:
- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md): step 5, A2, E2, the AI involvement section, and the agent seeing only the two statements.
- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md): the agent never decides which holds.
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Model it on `HeadlessProposalAgent` (src/hscaffold/module/setup/interview/facilitation/agent/headless/headless.py): an AgentRunFactory run, a request with no tool, and failures logged by error type only. The PROMPT is a ClassVar. Never log the prompt, a statement or the output. Messages follow the exception-and-log-messages skill. Follow AGENT.md: Exceptions (a grouped `contradiction_errors.py`, re-exported in a sorted `__all__`), Logging, async methods after sync ones in each banner section, and docstrings.

Interface (the tests and the code meet on it): hscaffold/module/spec/contradiction/exception/contradiction_errors.py, re-exported by hscaffold.module.spec.contradiction.exception in a sorted __all__:
  class SEContradictionError(SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  class SEContradictionAgentFailed(SEContradictionError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  Both are built as (cause: str, action: str). SEError is in hscaffold.core.exception, and ExitCode in hscaffold.core.exception.enums.

hscaffold/module/spec/contradiction/agent/agent.py
class ContradictionAgent
  TASK_ID: ClassVar[str] = "contradiction-{number}"
  TIER: ClassVar[AgentTier] = AgentTier.LIGHT
  TIMEOUT_S: ClassVar[int] = 300
  ANSWER_KEY: ClassVar[str] = "contradiction"
  PROMPT: ClassVar[str]: the brief, with the placeholders {first} and {second} only. It asks whether the two statements contradict, asks for one JSON object {"contradiction": bool, "reason": str} and nothing else, and says never to decide which statement holds.
  def __init__(self, adapter: AiToolAdapter, worktree: Path, logger: Optional[Logger] = None) -> None
  def request(self, candidate: ContradictionCandidate, number: int) -> AgentRequest
    AgentRequest(task_id=TASK_ID.format(number=number), tier=TIER, prompt=PROMPT.format(first=candidate.first.text, second=candidate.second.text), tools=[], worktree=str(worktree), timeout_s=TIMEOUT_S)
  async def review(self, candidate: ContradictionCandidate, number: int) -> ContradictionCandidate
    - Runs run = AgentRunFactory(adapter, self.request(candidate, number)).create(), then await run.execute().
    - Returns candidate.with_status(ContradictionStatus.CONFIRMED) when run.result.output.result[ANSWER_KEY] is True, and candidate.with_status(ContradictionStatus.CLEARED) when it is False.
    - Raises SEContradictionAgentFailed, logged at ERROR first and raised `from error` where there is a cause, when:
      - the run raises SEAgentRunError (hscaffold.engine.orchestrator.run.agent.exception: unavailable, timeout, unreadable output);
      - run.result is None, or its status is not AgentStatus.DONE;
      - output.result is None, or its ANSWER_KEY is missing or not a bool (an answer outside the brief).
    - Never logs the prompt, the statements or the output.

Used:
- hscaffold.extension.adapter.ai.tool.AiToolAdapter.
- hscaffold.engine.orchestrator.run.agent.factory.factory.AgentRunFactory(adapter, request).create() -> AgentRun, whose result is Optional[AgentResult] (status: AgentStatus, output: AgentOutput(text, result: Optional[Dict[str, JsonValue]])).
- hscaffold.model.extension.adapter.ai.run.enums: AgentTier (STRONG, MID, LIGHT "light"), AgentStatus (DONE, BLOCKED, FAILED).
- hscaffold.model.extension.adapter.ai.run.request.request.AgentRequest.
- hscaffold.model.module.spec.contradiction:
  - candidate.candidate.ContradictionCandidate(first: ContradictionStatement, second: ContradictionStatement, shared_ids: List[str] of at least 2, status: ContradictionStatus = POSSIBLE; with_status(status) -> ContradictionCandidate);
  - statement.statement.ContradictionStatement(page: str, line: int >= 1, text: str, ids: List[str], values: List[StatementValue] = []);
  - enums.ContradictionStatus (CLEARED "cleared", CONFIRMED "confirmed", POSSIBLE "possible").

### <a id="k10"></a>K10: The ID graph pairing of pages and lines

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K08](#k08), [K09](#k09) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/contradiction/pair/__init__.py`
- `src/hscaffold/module/spec/contradiction/pair/pair.py`

**Done when:** `uv run pytest tests/module/spec/contradiction/pair -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/contradiction/pair` and `uv run mypy src/hscaffold/module/spec/contradiction/pair` pass.

**Brief:**

Implement `CitingPairs`: from the ID graph, the pages that cite at least two of the same IDs, and among them the pairs of lines whose values differ. The tests of K03 must pass.

Applies:
- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md), steps 2 to 4, and its note that the cost grows with the pages that share IDs, not with the square of the corpus.
- NFR-PERF-03 (docs/specs/05-non-functional/performance.md): 1,000 pages in under 10 seconds without an agent. Index ID to pages, compute each document's citations once, and compare only lines that cite at least two shared IDs.
- TICKET.md's assumption: a candidate only when a value differs next to two shared IDs, on the same line.
- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md): read only, write nothing.

Follow AGENT.md: File shape, banners, docstrings, Logging (DEBUG counts, never a page's text) and Typing.

Interface (the tests and the code meet on it): hscaffold/module/spec/contradiction/pair/pair.py
class CitingPairs
  SHARED_IDS_MIN: ClassVar[int] = 2
  def __init__(self, tree: SpecTree, values: Optional[StatementValues] = None, logger: Optional[Logger] = None) -> None
    When values is None, a StatementValues() built with no argument.
  def citations(self, document: SpecDocument) -> Dict[int, List[str]]
    Maps each line (from 1) to the sorted, unique IDs cited on it outside code and comments: document.matches(tree.citation_pattern()). Lines citing none are absent.
  def pairs(self, documents: Sequence[SpecDocument]) -> List[Tuple[SpecDocument, SpecDocument, List[str]]]
    Every two different documents that cite at least SHARED_IDS_MIN same IDs.
    - The first of a pair is the one whose relative path sorts first, and the shared IDs are sorted.
    - The pairs are found through an index of ID to pages, never by comparing every pair of the corpus.
    - The pairs are sorted by the two relative paths.
  def candidates(self, documents: Sequence[SpecDocument]) -> List[ContradictionCandidate]
    For each pair (a, b, shared), and each line la of a and lb of b:
    - common = sorted(set(ids of la) & set(ids of lb) & set(shared)).
    - When common holds at least SHARED_IDS_MIN IDs, the values of both lines are read with StatementValues.of_line(document.lines[line - 1]).
    - When StatementValues.differences(values of la, values of lb) is non-empty, one candidate is kept:
      ContradictionCandidate(
        first=ContradictionStatement(page=a.relative, line=la, text=a.lines[la - 1].strip(), ids=ids of la, values=values of la),
        second=ContradictionStatement(page=b.relative, line=lb, text=b.lines[lb - 1].strip(), ids=ids of lb, values=values of lb),
        shared_ids=common,
        status=ContradictionStatus.POSSIBLE)
    The candidates are sorted by (first.page, first.line, second.page, second.line).

Used:
- hscaffold.module.spec.tree.tree.SpecTree (citation_pattern() -> str, pages() -> List[SpecDocument]).
- hscaffold.module.spec.tree.document.document.SpecDocument (relative: str, lines: List[str], matches(pattern) -> List[Tuple[int, str]]).
- hscaffold.module.spec.contradiction.value.value.StatementValues:
  - __init__(vocabulary: Optional[ContradictionVocabulary] = None, logger=None);
  - of_line(text: str) -> List[StatementValue];
  - differences(first, second) -> List[Tuple[StatementValue, StatementValue]]: one pair per key (kind, unit) on both sides whose sets of values differ.
- Models of hscaffold.model.module.spec.contradiction:
  - ContradictionCandidate(first, second, shared_ids: List[str] of at least 2, status: ContradictionStatus = POSSIBLE) in candidate.candidate;
  - ContradictionStatement(page: str, line: int >= 1, text: str, ids: List[str], values: List[StatementValue] = []) in statement.statement;
  - StatementValue(kind, unit, value, span) in value.value;
  - ContradictionVocabulary(units, limits, modals: Dict[str, List[str]]) in vocabulary.vocabulary;
  - enums.ContradictionStatus (CLEARED "cleared", CONFIRMED "confirmed", POSSIBLE "possible").

### <a id="k13"></a>K13: The contradiction check: candidates, confirmation and questions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | [K14](#k14), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/contradiction/contradiction.py`

**Done when:** `uv run pytest tests/module/spec/contradiction -n 2` (all but the search folder, which K14 completes), `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/contradiction` and `uv run mypy src/hscaffold/module/spec/contradiction` pass.

**Brief:**

Implement `ContradictionCheck`, the semantic check of UC-F4-09. It skips the pages whose IDs check fails, finds the candidates through `CitingPairs`, has them confirmed or cleared by `ContradictionAgent` when an AI coding tool is set up, and turns each remaining one into a clarification finding with its four options. The tests of K05 must pass.

Applies:
- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md): main flow, A2, E1 and E2.
- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md).
- E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md): at least two options, the recommended one first.
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

The adapter is found as `TicketAgent.adapter_for` does (src/hscaffold/module/ticket/agent/agent.py). The sync `confirm` runs one `asyncio.run` over an async helper, declared after the sync helpers. The check calls super().__init__() without a logger and stores its own. It never writes a file, and logs counts only (never a statement). Follow AGENT.md: File shape, banners, Logging, Messages and docstrings.

Interface (the tests and the code meet on it): hscaffold/module/spec/check/semantic/semantic.py (changed)
  SemanticCheck.__init__(self, logger: Optional[Logger] = None) also sets self.notices: List[str] = []: the warnings of its last run, one line each.

hscaffold/module/spec/contradiction/contradiction.py
class ContradictionCheck(SemanticCheck)
  NAME: ClassVar[ClarificationCheck] = ClarificationCheck.CONTRADICTION
  FINDING: ClassVar[str] = '{status} contradiction on {ids}: {first_page} line {first_line} says "{first_text}", {second_page} line {second_line} says "{second_text}".'
  FIRST_LABEL: ClassVar[str] = "The first page holds: {page}"
  SECOND_LABEL: ClassVar[str] = "The second page holds: {page}"
  BOTH_LABEL: ClassVar[str] = "Both hold, for different cases"
  NEITHER_LABEL: ClassVar[str] = "Neither: I will write a new value"
  SKIPPED_NOTICE: ClassVar[str] = "The contradiction search skipped {count} pages whose IDs check fails: {pages}."
  UNCONFIRMED_NOTICE: ClassVar[str] = "The agent could not confirm {count} contradiction candidates, kept as possible."
  def __init__(self, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, values: Optional[StatementValues] = None, logger: Optional[Logger] = None) -> None
    Calls super().__init__() without a logger and stores its own logger. lookup defaults to AdapterLookup().
  def candidates(self, tree: SpecTree) -> List[ContradictionCandidate]
    - Runs SpecIdCheck().check(tree) and leaves out every page (by relative path) with a finding.
    - When any page is left out, appends SKIPPED_NOTICE to self.notices, with count and the sorted relative paths joined by ", ".
    - Returns CitingPairs(tree, values).candidates(the other pages of tree.pages()).
  def adapter_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]
    The adapter given; else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT); None when that list is empty. Raises what the lookup raises.
  def confirm(self, tree: SpecTree, config: HarnessConfig, candidates: Sequence[ContradictionCandidate]) -> List[ContradictionCandidate]
    - No candidates: []. No adapter (adapter_for gives None): the candidates unchanged, all POSSIBLE, and no notice.
    - Otherwise each candidate, numbered from 1, goes to ContradictionAgent(adapter, tree.folder).review(candidate, number), in one asyncio.run of an async helper, in order.
    - SEContradictionAgentFailed keeps that candidate POSSIBLE. An SEError raised by adapter_for keeps all of them POSSIBLE.
    - CLEARED candidates are dropped, and CONFIRMED ones kept.
    - When at least one was kept POSSIBLE because of a failure, appends one UNCONFIRMED_NOTICE with that count.
  def finding(self, tree: SpecTree, candidate: ContradictionCandidate) -> ClarificationFinding
    - Built with self._clarification(document of candidate.first.page, candidate.first.line, FINDING filled in, options).
    - In FINDING, status is "Possible" for POSSIBLE and "Confirmed" for CONFIRMED, ids is ", ".join(shared_ids), and the texts are the statements' texts.
    - The options, in this order, the recommended one first:
      1. ClarificationOption(label=FIRST_LABEL with first.page, edit=ClarificationEdit(page=second.page, line=second.line, before=the second page's line exactly as in its document.lines, after=that line with the span of each differing value of the second replaced by the span of the first's)). The edit is given only when each such span occurs exactly once in that line, else edit=None.
      2. SECOND_LABEL with second.page, the mirror edit on the first page.
      3. BOTH_LABEL, with no edit.
      4. NEITHER_LABEL, with free=True.
  def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]
    Resets self.notices to [], then candidates, then confirm, then one finding per kept candidate, in candidate order. It writes no file and changes no page.

hscaffold/module/spec/contradiction/agent/agent.py
  class ContradictionAgent: __init__(adapter: AiToolAdapter, worktree: Path, logger=None).
    - request(candidate, number) -> AgentRequest: task id "contradiction-{number}", tier LIGHT, no tools, a prompt holding only the two statements' texts.
    - async review(candidate, number) -> ContradictionCandidate: CONFIRMED for {"contradiction": true}, CLEARED for false.
    - Raises SEContradictionAgentFailed when the run fails or does not end DONE, or the answer is outside the brief.
hscaffold.module.spec.contradiction.exception: SEContradictionError(SEError), SEContradictionAgentFailed(SEContradictionError), both (cause, action).
hscaffold/module/spec/contradiction/pair/pair.py
  class CitingPairs(tree: SpecTree, values: Optional[StatementValues] = None, logger=None).
    - candidates(documents) -> List[ContradictionCandidate]: one per pair of lines of two pages that both cite at least two of the IDs the pages share and whose values differ, status POSSIBLE, sorted by first page, first line, second page and second line.
hscaffold/module/spec/contradiction/value/value.py
  class StatementValues(vocabulary: Optional[ContradictionVocabulary] = None, logger=None).
    - of_line(text) -> List[StatementValue].
    - differences(first, second) -> List[Tuple[StatementValue, StatementValue]].
    - Reads the section spec-contradiction of conf/app.yaml by default.
Models of hscaffold.model.module.spec.contradiction:
  - enums.ContradictionStatus (CLEARED, CONFIRMED, POSSIBLE) and enums.ContradictionValueKind (ENUM, LIMIT, MODAL, NUMBER);
  - value.value.StatementValue(kind, unit, value, span);
  - statement.statement.ContradictionStatement(page, line, text, ids, values);
  - candidate.candidate.ContradictionCandidate(first, second, shared_ids, status = POSSIBLE; with_status(status));
  - vocabulary.vocabulary.ContradictionVocabulary(units, limits, modals).
Used from T3.32 and before:
  - ClarificationFinding, ClarificationOption(label, reason=None, edit=None, free=False), ClarificationEdit(page, line, before, after);
  - ClarificationCheck.CONTRADICTION;
  - SpecClarification(root, tree, console=None, record=None).raise_all(checks, config, asking=True);
  - ClarificationRecord(root, run=None).write(questions);
  - ClarificationQuestion.answered(answer, answered_at, applied=False);
  - SpecIdCheck().check(tree) -> List[SpecFinding] (page, line, check, message);
  - AdapterLookup (hscaffold.extension.adapter.lookup.lookup).ai_tools(config, scope, chosen) -> List[AiToolAdapter].

### <a id="k14"></a>K14: The search flow and the check in spec check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K06](#k06), [K13](#k13) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/contradiction/search/__init__.py`
- `src/hscaffold/module/spec/contradiction/search/search.py`
- `src/hscaffold/module/spec/check/check.py`
- `tests/module/spec/check/helpers.py`
- `tests/module/spec/check/test_check.py`
- `tests/module/spec/check/test_speed.py`

**Done when:** `uv run pytest tests/module/spec -n 2`, `uv run pytest tests/command/spec -n 2`, `uv run pytest tests/convention -n 2`, and `uv run ruff check` and `uv run mypy` on src/hscaffold/module/spec pass.

**Brief:**

Implement `ContradictionSearch`, the module flow of `hscaffold spec contradictions` (Proposed), over the whole corpus. Also make `SpecCheck` run `ContradictionCheck` by default, so that the search is a finding of `hscaffold spec check` that never changes its exit code. The tests of K06 must pass, and so must every test of tests/module/spec and tests/command/spec. If an existing test breaks because of the new default, report it in blocked_by (TKT-19) and do not edit it.

Applies:
- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md): the trigger, A1 and the postconditions.
- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- NFR-PERF-03 (docs/specs/05-non-functional/performance.md).
- The command layer holds no logic (docs/specs/03-technical/repository-layout.md).

The command class itself is not part of this ticket: src/hscaffold/command/spec/spec.py is held by T3.37. Model `read` on `SpecCheck.read` (without the progress tracker when not in TEXT) and `write_json` on `SpecCheck.write_json`. Update SpecCheck's docstrings for the new default. Follow AGENT.md: Logging, docstrings and banners.

Interface (the tests and the code meet on it): hscaffold/module/spec/contradiction/search/search.py
class ContradictionSearch(SpecFlow)
  COMMAND: ClassVar[str] = "spec contradictions"
  MISSING_ACTION: ClassVar[str] = "Run hscaffold spec init, or name another folder with --folder."
  def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, check: Optional[ContradictionCheck] = None, logger: Optional[Logger] = None) -> None
    check defaults to ContradictionCheck().
  def read(self) -> SpecTree
    Normalises the folder and adds every page of SpecTree(root / folder).paths().
    Raises SESpecFolderInvalid, SESpecFolderMissing (when the folder does not exist) and SESpecPageUnreadable.
  def write_json(self, questions: Sequence[ClarificationQuestion]) -> None
    Writes one JSON object {"questions": [question.model_dump(mode="json", by_alias=True), ...]} through the console, with sort_keys=True and indent=2.
  def search(self) -> ExitCode
    - config = self._spec_config(), then tree = self.read().
    - questions = SpecClarification(root, tree, console).raise_all([check], config, asking=report_format is TEXT).
    - In TEXT, settle(questions, 0, ExitCode.SUCCESS). In JSON, write_json(questions).
    - Always returns ExitCode.SUCCESS once read, and writes no page.
    - Raises SELifecycleConfigRefused, SESpecModuleOff, SESpecFolderInvalid, SESpecFolderMissing and SESpecPageUnreadable.

hscaffold/module/spec/check/check.py (changed)
  SpecCheck(roots, folder=None, console=None, report_format=SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger=None):
    - checks=None now runs [ContradictionCheck()];
    - checks=[] runs none;
    - a given list runs as given.
  check() -> ExitCode keeps its exit code from the structural findings alone.

hscaffold/module/spec/contradiction/contradiction.py
  class ContradictionCheck(SemanticCheck): __init__(adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, values: Optional[StatementValues] = None, logger=None).
    - questions(tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]: one finding of check ClarificationCheck.CONTRADICTION per pair of lines of two pages that both cite at least two of the IDs the pages share and whose numbers, limits, modal verbs or enum values differ.
    - With no AI tool, the finding text starts with "Possible".
    - self.notices: List[str] holds the warnings of its last run.

Used:
  - hscaffold.module.spec.flow.SpecFlow;
  - hscaffold.model.module.lifecycle.root.roots.ScopeRoots;
  - hscaffold.core.terminal.output.console.console.TerminalConsole;
  - hscaffold.model.module.spec.check.enums.SpecReportFormat (TEXT, JSON);
  - hscaffold.core.exception.enums.ExitCode (SUCCESS, FAILURE);
  - hscaffold.module.spec.clarification.clarification.SpecClarification;
  - hscaffold.module.spec.exception: SESpecFolderMissing, SESpecFolderInvalid, SESpecPageUnreadable, SESpecModuleOff.

### <a id="k15"></a>K15: READMEs of the specifications module, its models and conf

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K08](#k08), [K09](#k09), [K13](#k13), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/README.md`
- `src/hscaffold/module/spec/.graphify/`
- `src/hscaffold/model/module/spec/README.md`
- `src/hscaffold/model/module/spec/.graphify/`
- `src/hscaffold/conf/README.md`
- `src/hscaffold/conf/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.

**Brief:**

Update the READMEs of the three folders whose code or data the ticket changes, and redraw their graphs (TKT-29).

src/hscaffold/module/spec/README.md:
- the contradiction search: how candidates come from the ID graph, the values compared, the agent that confirms or clears, "possible" pairs, the four options, the notices, and `ContradictionSearch` as the flow behind `spec contradictions`;
- that `spec check` now runs the contradiction check by default, and that the exit code stays the structural one;
- the notices of a semantic check;
- the tree and the classes table, and a Mermaid diagram of the search.

src/hscaffold/model/module/spec/README.md: the new models of contradiction/.

src/hscaffold/conf/README.md: the new section `spec-contradiction` of app.yaml (its keys units, limits and modals, read by `StatementValues` into `ContradictionVocabulary`), added to the list of its sections.

Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

Applies:
- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md).
- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md).
- E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md).
- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Follow the `readme` skill (.claude/skills/readme/), in plain British English with no em dash. Leave the container READMEs (src/hscaffold/module/README.md, src/hscaffold/model/README.md and above) alone: the integration redraws them. The two spec READMEs are held by T3.37 today, so the ticket waits for T3.37 to merge before this task starts. Start from their merged text.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the contradiction models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/spec/contradiction/test_enums.py",
      "tests/model/module/spec/contradiction/value/test_value.py",
      "tests/model/module/spec/contradiction/statement/test_statement.py",
      "tests/model/module/spec/contradiction/candidate/test_candidate.py",
      "tests/model/module/spec/contradiction/vocabulary/test_vocabulary.py"
    ],
    "brief": "Write the tests of the Pydantic models of the contradiction search, before they exist, against the pinned interface.\n\nApplies:\n- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md): the candidate pair of two statements, each with its page and line.\n- E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md).\n- The layout of docs/specs/03-technical/repository-layout.md.\n\nWhat to write:\n- One `TestEnums` class in test_enums.py, for both enums of enums.py: their members, their kebab-case values and their `@unique`.\n- For each model (StatementValue, ContradictionStatement, ContradictionCandidate, ContradictionVocabulary), one `Test<Model>` class in its file with the six tests AGENT.md requires: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`.\n- Use `pytest.mark.parametrize` for the bad values, and assert the specific exception of each field (`pytest.raises(SEStatementValueInvalidKind)` and so on), imported from the `exception` package of the model.\n- Add sentence-named tests for:\n  - the sorted, unique `ids` and `shared_ids`;\n  - the `SEContradictionCandidateSamePage` refusal;\n  - `with_status` returning a new validated candidate;\n  - `StatementValue.key`;\n  - a spelling listed under two keys of one vocabulary mapping being refused;\n  - a non-kebab key being refused.\n- A bool is refused where an int is expected.\n\nConventions:\n- No `__init__.py` in tests, no docstrings needed, and no `unittest.mock`.\n- Follow AGENT.md (Tests) and the convention tests of tests/convention/.\n- Prove the files load with `uv run --all-packages pytest --collect-only -q <your files>`. The only expected errors are imports of the modules of the interface, not written yet: report them.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.spec.contradiction\n\nCommon rules:\n- Pydantic v2 models, `model_config = ConfigDict(extra=\"forbid\", frozen=True)`.\n- Every field has `Field(description=...)` and a `validate_<field>` `@field_validator(mode=\"before\")` raising its own exception.\n- Every exception is built as `(cause: str, action: str)`.\n- Each `exception/__init__.py` re-exports its grouped file in a sorted `__all__`.\n\n1. hscaffold/model/module/spec/contradiction/enums.py\n  @unique class ContradictionStatus(StrEnum): CLEARED = \"cleared\"; CONFIRMED = \"confirmed\"; POSSIBLE = \"possible\"\n  @unique class ContradictionValueKind(StrEnum): ENUM = \"enum\"; LIMIT = \"limit\"; MODAL = \"modal\"; NUMBER = \"number\"\n\n2. hscaffold/model/module/spec/contradiction/value/value.py\n  class StatementValue(BaseModel)\n    kind: ContradictionValueKind: a member or its value, else SEStatementValueInvalidKind.\n    unit: Optional[str] = None: None, or a stripped non-empty kebab-case key (lower-case letters, digits, single hyphens), else SEStatementValueInvalidUnit.\n    value: str: stripped, non-empty, one line, else SEStatementValueInvalidValue.\n    span: str: non-empty, one line, kept as found in the line (not stripped), else SEStatementValueInvalidSpan.\n    @property def key(self) -> Tuple[str, str]: returns (kind.value, unit or \"\").\n  hscaffold/model/module/spec/contradiction/value/exception/statement_value_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.value.exception:\n    SEInvalidStatementValueException(SEInvalidModelException)\n    SEStatementValueInvalidKind, SEStatementValueInvalidSpan, SEStatementValueInvalidUnit, SEStatementValueInvalidValue: each subclasses SEInvalidStatementValueException.\n\n3. hscaffold/model/module/spec/contradiction/statement/statement.py\n  class ContradictionStatement(BaseModel)\n    LINE_MIN: ClassVar[int] = 1\n    page: str: a relative path with \"/\" separators, stripped, non-empty, not absolute, with no backslash and no \"..\" segment, else SEContradictionStatementInvalidPage.\n    line: int: an int >= LINE_MIN (bool refused), else SEContradictionStatementInvalidLine.\n    text: str: stripped, non-empty, one line, else SEContradictionStatementInvalidText.\n    ids: List[str]: at least one, each a stripped non-empty string with no whitespace, stored sorted and unique, else SEContradictionStatementInvalidIds.\n    values: List[StatementValue] = []: None becomes []; each item a StatementValue or a mapping of one, else SEContradictionStatementInvalidValues.\n  hscaffold/model/module/spec/contradiction/statement/exception/contradiction_statement_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.statement.exception:\n    SEInvalidContradictionStatementException(SEInvalidModelException)\n    SEContradictionStatementInvalidIds, SEContradictionStatementInvalidLine, SEContradictionStatementInvalidPage, SEContradictionStatementInvalidText, SEContradictionStatementInvalidValues: each subclasses the base.\n\n4. hscaffold/model/module/spec/contradiction/candidate/candidate.py\n  class ContradictionCandidate(BaseModel)\n    SHARED_IDS_MIN: ClassVar[int] = 2\n    first: ContradictionStatement: an instance or a mapping of one, else SEContradictionCandidateInvalidFirst.\n    second: ContradictionStatement: else SEContradictionCandidateInvalidSecond.\n    shared_ids: List[str]: at least SHARED_IDS_MIN, each non-empty with no whitespace, stored sorted and unique, else SEContradictionCandidateInvalidSharedIds.\n    status: ContradictionStatus = ContradictionStatus.POSSIBLE: None becomes the default; a member or its value, else SEContradictionCandidateInvalidStatus.\n    @model_validator(mode=\"after\"): first.page == second.page raises SEContradictionCandidateSamePage.\n    def with_status(self, status: ContradictionStatus) -> ContradictionCandidate: a new validated candidate with that status, the rest unchanged.\n  hscaffold/model/module/spec/contradiction/candidate/exception/contradiction_candidate_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.candidate.exception:\n    SEInvalidContradictionCandidateException(SEInvalidModelException)\n    SEContradictionCandidateInvalidFirst, SEContradictionCandidateInvalidSecond, SEContradictionCandidateInvalidSharedIds, SEContradictionCandidateInvalidStatus, SEContradictionCandidateSamePage: each subclasses the base.\n\n5. hscaffold/model/module/spec/contradiction/vocabulary/vocabulary.py\n  class ContradictionVocabulary(BaseModel)\n    units: Dict[str, List[str]]: canonical unit key to its spellings, such as \"second\": [\"s\", \"sec\", \"second\", \"seconds\"].\n    limits: Dict[str, List[str]]: limit key to its spellings, such as \"at-most\": [\"at most\", \"under\"].\n    modals: Dict[str, List[str]]: modal key to its spellings, such as \"must-not\": [\"must not\", \"never\"].\n    Each field:\n      - a mapping with at least one entry;\n      - each key kebab-case (lower-case letters, digits, single hyphens);\n      - each list non-empty, of stripped, non-empty, one-line spellings, stored lower-cased;\n      - a spelling under two keys of the same mapping is refused.\n      Errors: SEContradictionVocabularyInvalidUnits, SEContradictionVocabularyInvalidLimits, SEContradictionVocabularyInvalidModals.\n  hscaffold/model/module/spec/contradiction/vocabulary/exception/contradiction_vocabulary_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.vocabulary.exception:\n    SEInvalidContradictionVocabularyException(SEInvalidModelException)\n    SEContradictionVocabularyInvalidLimits, SEContradictionVocabularyInvalidModals, SEContradictionVocabularyInvalidUnits: each subclasses the base.\n\nThe models import only hscaffold.model and hscaffold.core.exception, and never log.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/model/module/spec/contradiction` errs only on imports of the pinned modules not yet written. `uv run ruff check tests/model/module/spec/contradiction` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Package hscaffold.model.module.spec.contradiction\n\nCommon rules:\n- Pydantic v2 models, `model_config = ConfigDict(extra=\"forbid\", frozen=True)`.\n- Every field has `Field(description=...)` and a `validate_<field>` `@field_validator(mode=\"before\")` raising its own exception.\n- Every exception is built as `(cause: str, action: str)`.\n- Each `exception/__init__.py` re-exports its grouped file in a sorted `__all__`.\n\n1. hscaffold/model/module/spec/contradiction/enums.py\n  @unique class ContradictionStatus(StrEnum): CLEARED = \"cleared\"; CONFIRMED = \"confirmed\"; POSSIBLE = \"possible\"\n  @unique class ContradictionValueKind(StrEnum): ENUM = \"enum\"; LIMIT = \"limit\"; MODAL = \"modal\"; NUMBER = \"number\"\n\n2. hscaffold/model/module/spec/contradiction/value/value.py\n  class StatementValue(BaseModel)\n    kind: ContradictionValueKind: a member or its value, else SEStatementValueInvalidKind.\n    unit: Optional[str] = None: None, or a stripped non-empty kebab-case key (lower-case letters, digits, single hyphens), else SEStatementValueInvalidUnit.\n    value: str: stripped, non-empty, one line, else SEStatementValueInvalidValue.\n    span: str: non-empty, one line, kept as found in the line (not stripped), else SEStatementValueInvalidSpan.\n    @property def key(self) -> Tuple[str, str]: returns (kind.value, unit or \"\").\n  hscaffold/model/module/spec/contradiction/value/exception/statement_value_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.value.exception:\n    SEInvalidStatementValueException(SEInvalidModelException)\n    SEStatementValueInvalidKind, SEStatementValueInvalidSpan, SEStatementValueInvalidUnit, SEStatementValueInvalidValue: each subclasses SEInvalidStatementValueException.\n\n3. hscaffold/model/module/spec/contradiction/statement/statement.py\n  class ContradictionStatement(BaseModel)\n    LINE_MIN: ClassVar[int] = 1\n    page: str: a relative path with \"/\" separators, stripped, non-empty, not absolute, with no backslash and no \"..\" segment, else SEContradictionStatementInvalidPage.\n    line: int: an int >= LINE_MIN (bool refused), else SEContradictionStatementInvalidLine.\n    text: str: stripped, non-empty, one line, else SEContradictionStatementInvalidText.\n    ids: List[str]: at least one, each a stripped non-empty string with no whitespace, stored sorted and unique, else SEContradictionStatementInvalidIds.\n    values: List[StatementValue] = []: None becomes []; each item a StatementValue or a mapping of one, else SEContradictionStatementInvalidValues.\n  hscaffold/model/module/spec/contradiction/statement/exception/contradiction_statement_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.statement.exception:\n    SEInvalidContradictionStatementException(SEInvalidModelException)\n    SEContradictionStatementInvalidIds, SEContradictionStatementInvalidLine, SEContradictionStatementInvalidPage, SEContradictionStatementInvalidText, SEContradictionStatementInvalidValues: each subclasses the base.\n\n4. hscaffold/model/module/spec/contradiction/candidate/candidate.py\n  class ContradictionCandidate(BaseModel)\n    SHARED_IDS_MIN: ClassVar[int] = 2\n    first: ContradictionStatement: an instance or a mapping of one, else SEContradictionCandidateInvalidFirst.\n    second: ContradictionStatement: else SEContradictionCandidateInvalidSecond.\n    shared_ids: List[str]: at least SHARED_IDS_MIN, each non-empty with no whitespace, stored sorted and unique, else SEContradictionCandidateInvalidSharedIds.\n    status: ContradictionStatus = ContradictionStatus.POSSIBLE: None becomes the default; a member or its value, else SEContradictionCandidateInvalidStatus.\n    @model_validator(mode=\"after\"): first.page == second.page raises SEContradictionCandidateSamePage.\n    def with_status(self, status: ContradictionStatus) -> ContradictionCandidate: a new validated candidate with that status, the rest unchanged.\n  hscaffold/model/module/spec/contradiction/candidate/exception/contradiction_candidate_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.candidate.exception:\n    SEInvalidContradictionCandidateException(SEInvalidModelException)\n    SEContradictionCandidateInvalidFirst, SEContradictionCandidateInvalidSecond, SEContradictionCandidateInvalidSharedIds, SEContradictionCandidateInvalidStatus, SEContradictionCandidateSamePage: each subclasses the base.\n\n5. hscaffold/model/module/spec/contradiction/vocabulary/vocabulary.py\n  class ContradictionVocabulary(BaseModel)\n    units: Dict[str, List[str]]: canonical unit key to its spellings, such as \"second\": [\"s\", \"sec\", \"second\", \"seconds\"].\n    limits: Dict[str, List[str]]: limit key to its spellings, such as \"at-most\": [\"at most\", \"under\"].\n    modals: Dict[str, List[str]]: modal key to its spellings, such as \"must-not\": [\"must not\", \"never\"].\n    Each field:\n      - a mapping with at least one entry;\n      - each key kebab-case (lower-case letters, digits, single hyphens);\n      - each list non-empty, of stripped, non-empty, one-line spellings, stored lower-cased;\n      - a spelling under two keys of the same mapping is refused.\n      Errors: SEContradictionVocabularyInvalidUnits, SEContradictionVocabularyInvalidLimits, SEContradictionVocabularyInvalidModals.\n  hscaffold/model/module/spec/contradiction/vocabulary/exception/contradiction_vocabulary_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.vocabulary.exception:\n    SEInvalidContradictionVocabularyException(SEInvalidModelException)\n    SEContradictionVocabularyInvalidLimits, SEContradictionVocabularyInvalidModals, SEContradictionVocabularyInvalidUnits: each subclasses the base.\n\nThe models import only hscaffold.model and hscaffold.core.exception, and never log.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the value extraction next to the IDs",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/contradiction/value/test_value.py"
    ],
    "brief": "Write the tests of `StatementValues`, the extraction of the numbers with units, limits, modal verbs and enum values of one line, and of `differences`.\n\nApplies:\n- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md), main flow step 4: \"extracts the numbers, limits, units, enum values and modal verbs next to the shared IDs, and keeps the pairs whose values differ\".\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWhat to test, in one `TestStatementValues` class. Build the extractor with an explicit `ContradictionVocabulary` (units second [s, sec, second, seconds] and page [page, pages]; limits at-most [at most, under] and at-least [at least]; modals must [must], must-not [must not, never], may [may]). Cases:\n- \"a timeout of 5 seconds\" gives one NUMBER value, unit \"second\", value \"5\", span \"5 seconds\".\n- \"1,000 pages\" gives the value \"1000\".\n- \"under 10 s\" gives one LIMIT value \"at-most 10\", unit \"second\", and no NUMBER value.\n- \"must not\" gives the MODAL \"must-not\", not \"must\".\n- A code span with one kebab-case token gives an ENUM value whose span holds the backticks.\n- A number with no known unit gives nothing, and the digits of an ID such as UC-F4-09 or D47 give nothing.\n- Values come in the order of their start in the line, and an empty line gives none.\n- `differences` gives one pair per key whose sets of values differ, and none when the sets are equal or the key is on one side only.\n- One test checks that `StatementValues()` with no vocabulary reads the section `spec-contradiction` of the packaged conf/app.yaml and finds \"5 seconds\".\n\nUse parametrize for the cases of one behaviour, and sentence names. Prove the file loads with `uv run --all-packages pytest --collect-only -q tests/module/spec/contradiction/value/test_value.py`. Only an import of the pinned modules may fail: report it.\n\nInterface (the tests and the code meet on it): hscaffold/module/spec/contradiction/value/value.py\nclass StatementValues\n  SECTION: ClassVar[str] = \"spec-contradiction\"\n  NUMBER: ClassVar[str]: the pattern of a number: digits, optional \",\" groups of three digits, optional \".\" and decimals; never preceded by a letter, digit, \"_\", \"-\" or \".\".\n  ENUM: ClassVar[str]: the pattern of a code span holding one kebab-case lower-case token, `([a-z0-9]+(?:-[a-z0-9]+)*)` between backticks.\n  def __init__(self, vocabulary: Optional[ContradictionVocabulary] = None, logger: Optional[Logger] = None) -> None\n    When vocabulary is None: ContradictionVocabulary.model_validate(AppConfigFile().section(SECTION)), with AppConfigFile from hscaffold.core.config.app.file.\n  def of_line(self, text: str) -> List[StatementValue]\n  def differences(self, first: Sequence[StatementValue], second: Sequence[StatementValue]) -> List[Tuple[StatementValue, StatementValue]]\n\nRules of of_line. Spellings match case-insensitively, as whole words, the longest spelling first:\n- LIMIT: a limit spelling, whitespace, then a number and a unit spelling. Gives kind LIMIT, unit = the unit key, value = \"<limit key> <number>\" (the number with \",\" removed), span = the text from the limit spelling to the end of the unit. The number inside is not reported again as NUMBER.\n- NUMBER: a number, optional whitespace, then a unit spelling followed by no letter or digit. Gives kind NUMBER, unit = the unit key, value = the number with \",\" removed, span = the matched text. A number with no known unit gives no value.\n- MODAL: a modal spelling. Gives kind MODAL, unit None, value = the modal key, span = the matched text (\"must not\" wins over \"must\").\n- ENUM: an ENUM code span. Gives kind ENUM, unit None, value = the token, span = the code span with its backticks.\n- Values come in the order of their start in the line, and an empty line gives none.\n\ndifferences:\n- Groups each side by StatementValue.key.\n- For each key on both sides whose sets of `value` differ, gives one pair: the first value of that key in first, and the first value of that key in second.\n- Pairs are in the order the keys first appear in first, and the list is empty when nothing differs.\n\nModels used, from hscaffold.model.module.spec.contradiction:\n- enums.ContradictionValueKind (ENUM \"enum\", LIMIT \"limit\", MODAL \"modal\", NUMBER \"number\").\n- value.value.StatementValue(kind: ContradictionValueKind, unit: Optional[str] = None, value: str, span: str; property key -> (kind.value, unit or \"\")).\n- vocabulary.vocabulary.ContradictionVocabulary(units: Dict[str, List[str]], limits: Dict[str, List[str]], modals: Dict[str, List[str]]; keys kebab-case, spellings lower-cased).\n\nconf/app.yaml holds the section spec-contradiction with the keys units, limits and modals, shaped as ContradictionVocabulary.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/spec/contradiction/value` errs only on imports of the pinned modules. `uv run ruff check tests/module/spec/contradiction/value` passes.",
    "interface": "hscaffold/module/spec/contradiction/value/value.py\nclass StatementValues\n  SECTION: ClassVar[str] = \"spec-contradiction\"\n  NUMBER: ClassVar[str]: the pattern of a number: digits, optional \",\" groups of three digits, optional \".\" and decimals; never preceded by a letter, digit, \"_\", \"-\" or \".\".\n  ENUM: ClassVar[str]: the pattern of a code span holding one kebab-case lower-case token, `([a-z0-9]+(?:-[a-z0-9]+)*)` between backticks.\n  def __init__(self, vocabulary: Optional[ContradictionVocabulary] = None, logger: Optional[Logger] = None) -> None\n    When vocabulary is None: ContradictionVocabulary.model_validate(AppConfigFile().section(SECTION)), with AppConfigFile from hscaffold.core.config.app.file.\n  def of_line(self, text: str) -> List[StatementValue]\n  def differences(self, first: Sequence[StatementValue], second: Sequence[StatementValue]) -> List[Tuple[StatementValue, StatementValue]]\n\nRules of of_line. Spellings match case-insensitively, as whole words, the longest spelling first:\n- LIMIT: a limit spelling, whitespace, then a number and a unit spelling. Gives kind LIMIT, unit = the unit key, value = \"<limit key> <number>\" (the number with \",\" removed), span = the text from the limit spelling to the end of the unit. The number inside is not reported again as NUMBER.\n- NUMBER: a number, optional whitespace, then a unit spelling followed by no letter or digit. Gives kind NUMBER, unit = the unit key, value = the number with \",\" removed, span = the matched text. A number with no known unit gives no value.\n- MODAL: a modal spelling. Gives kind MODAL, unit None, value = the modal key, span = the matched text (\"must not\" wins over \"must\").\n- ENUM: an ENUM code span. Gives kind ENUM, unit None, value = the token, span = the code span with its backticks.\n- Values come in the order of their start in the line, and an empty line gives none.\n\ndifferences:\n- Groups each side by StatementValue.key.\n- For each key on both sides whose sets of `value` differ, gives one pair: the first value of that key in first, and the first value of that key in second.\n- Pairs are in the order the keys first appear in first, and the list is empty when nothing differs.\n\nModels used, from hscaffold.model.module.spec.contradiction:\n- enums.ContradictionValueKind (ENUM \"enum\", LIMIT \"limit\", MODAL \"modal\", NUMBER \"number\").\n- value.value.StatementValue(kind: ContradictionValueKind, unit: Optional[str] = None, value: str, span: str; property key -> (kind.value, unit or \"\")).\n- vocabulary.vocabulary.ContradictionVocabulary(units: Dict[str, List[str]], limits: Dict[str, List[str]], modals: Dict[str, List[str]]; keys kebab-case, spellings lower-cased).\n\nconf/app.yaml holds the section spec-contradiction with the keys units, limits and modals, shaped as ContradictionVocabulary.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the ID graph pairing",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/contradiction/pair/test_pair.py"
    ],
    "brief": "Write the tests of `CitingPairs`: the ID graph of the pages, the pairs of pages citing at least two of the same IDs, and the candidate pairs of lines whose values differ.\n\nApplies:\n- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md), main flow steps 2 to 4, and its non-functional note: the candidates come from the graph, never from every pair of the corpus.\n- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md).\n\nSetup: build a small specifications folder in `tmp_path` with real pages, named so that `SpecTree.id_of` reads their IDs (for example `uc-f4-01-*.md` and `br-f4-01-*.md`), read it into a `SpecTree` (hscaffold.module.spec.tree.tree), and pass a `StatementValues` built with an explicit `ContradictionVocabulary` (unit second [s, second, seconds]; limit at-most [under]; modal must [must], may [may]). Look at tests/module/spec/impact/helpers.py and tests/module/spec/check/helpers.py for how corpora are built.\n\nWhat to test, in one `TestCitingPairs` class:\n- `citations` maps each line to the sorted IDs it cites, and leaves out IDs in code spans and fences.\n- `pairs` keeps two pages that share two IDs, leaves out a pair that shares one, and orders the first page by relative path.\n- `candidates`:\n  - two pages whose lines each cite UC-F4-01 and BR-F4-01, one with \"a timeout of 5 seconds\" and one with \"10 seconds\", give one candidate with both statements, pages, lines, the shared IDs and the status `possible`;\n  - the same values give none;\n  - values on a line that cites only one shared ID give none;\n  - the candidates are sorted by first page, first line, second page and second line.\n\nPage paths are relative to the specifications folder. Prove the file loads with `uv run --all-packages pytest --collect-only -q`. Only imports of the pinned modules may fail: report them.\n\nInterface (the tests and the code meet on it): hscaffold/module/spec/contradiction/pair/pair.py\nclass CitingPairs\n  SHARED_IDS_MIN: ClassVar[int] = 2\n  def __init__(self, tree: SpecTree, values: Optional[StatementValues] = None, logger: Optional[Logger] = None) -> None\n    When values is None, a StatementValues() built with no argument.\n  def citations(self, document: SpecDocument) -> Dict[int, List[str]]\n    Maps each line (from 1) to the sorted, unique IDs cited on it outside code and comments: document.matches(tree.citation_pattern()). Lines citing none are absent.\n  def pairs(self, documents: Sequence[SpecDocument]) -> List[Tuple[SpecDocument, SpecDocument, List[str]]]\n    Every two different documents that cite at least SHARED_IDS_MIN same IDs.\n    - The first of a pair is the one whose relative path sorts first, and the shared IDs are sorted.\n    - The pairs are found through an index of ID to pages, never by comparing every pair of the corpus.\n    - The pairs are sorted by the two relative paths.\n  def candidates(self, documents: Sequence[SpecDocument]) -> List[ContradictionCandidate]\n    For each pair (a, b, shared), and each line la of a and lb of b:\n    - common = sorted(set(ids of la) & set(ids of lb) & set(shared)).\n    - When common holds at least SHARED_IDS_MIN IDs, the values of both lines are read with StatementValues.of_line(document.lines[line - 1]).\n    - When StatementValues.differences(values of la, values of lb) is non-empty, one candidate is kept:\n      ContradictionCandidate(\n        first=ContradictionStatement(page=a.relative, line=la, text=a.lines[la - 1].strip(), ids=ids of la, values=values of la),\n        second=ContradictionStatement(page=b.relative, line=lb, text=b.lines[lb - 1].strip(), ids=ids of lb, values=values of lb),\n        shared_ids=common,\n        status=ContradictionStatus.POSSIBLE)\n    The candidates are sorted by (first.page, first.line, second.page, second.line).\n\nUsed:\n- hscaffold.module.spec.tree.tree.SpecTree (citation_pattern() -> str, pages() -> List[SpecDocument]).\n- hscaffold.module.spec.tree.document.document.SpecDocument (relative: str, lines: List[str], matches(pattern) -> List[Tuple[int, str]]).\n- hscaffold.module.spec.contradiction.value.value.StatementValues:\n  - __init__(vocabulary: Optional[ContradictionVocabulary] = None, logger=None);\n  - of_line(text: str) -> List[StatementValue];\n  - differences(first, second) -> List[Tuple[StatementValue, StatementValue]]: one pair per key (kind, unit) on both sides whose sets of values differ.\n- Models of hscaffold.model.module.spec.contradiction:\n  - ContradictionCandidate(first, second, shared_ids: List[str] of at least 2, status: ContradictionStatus = POSSIBLE) in candidate.candidate;\n  - ContradictionStatement(page: str, line: int >= 1, text: str, ids: List[str], values: List[StatementValue] = []) in statement.statement;\n  - StatementValue(kind, unit, value, span) in value.value;\n  - ContradictionVocabulary(units, limits, modals: Dict[str, List[str]]) in vocabulary.vocabulary;\n  - enums.ContradictionStatus (CLEARED \"cleared\", CONFIRMED \"confirmed\", POSSIBLE \"possible\").",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/spec/contradiction/pair` errs only on imports of the pinned modules. `uv run ruff check tests/module/spec/contradiction/pair` passes.",
    "interface": "hscaffold/module/spec/contradiction/pair/pair.py\nclass CitingPairs\n  SHARED_IDS_MIN: ClassVar[int] = 2\n  def __init__(self, tree: SpecTree, values: Optional[StatementValues] = None, logger: Optional[Logger] = None) -> None\n    When values is None, a StatementValues() built with no argument.\n  def citations(self, document: SpecDocument) -> Dict[int, List[str]]\n    Maps each line (from 1) to the sorted, unique IDs cited on it outside code and comments: document.matches(tree.citation_pattern()). Lines citing none are absent.\n  def pairs(self, documents: Sequence[SpecDocument]) -> List[Tuple[SpecDocument, SpecDocument, List[str]]]\n    Every two different documents that cite at least SHARED_IDS_MIN same IDs.\n    - The first of a pair is the one whose relative path sorts first, and the shared IDs are sorted.\n    - The pairs are found through an index of ID to pages, never by comparing every pair of the corpus.\n    - The pairs are sorted by the two relative paths.\n  def candidates(self, documents: Sequence[SpecDocument]) -> List[ContradictionCandidate]\n    For each pair (a, b, shared), and each line la of a and lb of b:\n    - common = sorted(set(ids of la) & set(ids of lb) & set(shared)).\n    - When common holds at least SHARED_IDS_MIN IDs, the values of both lines are read with StatementValues.of_line(document.lines[line - 1]).\n    - When StatementValues.differences(values of la, values of lb) is non-empty, one candidate is kept:\n      ContradictionCandidate(\n        first=ContradictionStatement(page=a.relative, line=la, text=a.lines[la - 1].strip(), ids=ids of la, values=values of la),\n        second=ContradictionStatement(page=b.relative, line=lb, text=b.lines[lb - 1].strip(), ids=ids of lb, values=values of lb),\n        shared_ids=common,\n        status=ContradictionStatus.POSSIBLE)\n    The candidates are sorted by (first.page, first.line, second.page, second.line).\n\nUsed:\n- hscaffold.module.spec.tree.tree.SpecTree (citation_pattern() -> str, pages() -> List[SpecDocument]).\n- hscaffold.module.spec.tree.document.document.SpecDocument (relative: str, lines: List[str], matches(pattern) -> List[Tuple[int, str]]).\n- hscaffold.module.spec.contradiction.value.value.StatementValues:\n  - __init__(vocabulary: Optional[ContradictionVocabulary] = None, logger=None);\n  - of_line(text: str) -> List[StatementValue];\n  - differences(first, second) -> List[Tuple[StatementValue, StatementValue]]: one pair per key (kind, unit) on both sides whose sets of values differ.\n- Models of hscaffold.model.module.spec.contradiction:\n  - ContradictionCandidate(first, second, shared_ids: List[str] of at least 2, status: ContradictionStatus = POSSIBLE) in candidate.candidate;\n  - ContradictionStatement(page: str, line: int >= 1, text: str, ids: List[str], values: List[StatementValue] = []) in statement.statement;\n  - StatementValue(kind, unit, value, span) in value.value;\n  - ContradictionVocabulary(units, limits, modals: Dict[str, List[str]]) in vocabulary.vocabulary;\n  - enums.ContradictionStatus (CLEARED \"cleared\", CONFIRMED \"confirmed\", POSSIBLE \"possible\").",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the confirming agent and its errors",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/contradiction/agent/test_agent.py",
      "tests/module/spec/contradiction/exception/test_contradiction_errors.py"
    ],
    "brief": "Write the tests of `ContradictionAgent`, which asks an agent of the AI coding tool whether two statements really contradict, and of the error family `SEContradictionError`.\n\nApplies:\n- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md): step 5, alternative flow A2 and error flow E2, the AI involvement section, and the note that the agent receives only the two statements.\n- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md): the agent never decides.\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nUse the real stand-in adapter `StandInAiToolAdapter` of tests/engine/orchestrator/run/agent/stand_in_ai_tool.py, which runs a Python script as the tool. Read its output reader (tests/engine/orchestrator/run/agent/stand_in_output.py) to know what the script must print. No `unittest.mock`. Run coroutines through `asyncio.run` (no async tests).\n\nWhat to test, in one `TestContradictionAgent` class:\n- `request` holds no tool, the tier `light`, the timeout and the task id `contradiction-<number>`, and a prompt that holds both statements' texts but neither page path nor the text of any other line.\n- `review` gives a new candidate with status `confirmed` for `{\"contradiction\": true}` and `cleared` for false.\n- `review` raises `SEContradictionAgentFailed` for each of these:\n  - an adapter whose executable does not exist (the agent cannot be reached);\n  - a script that exits non-zero, so the run does not end done;\n  - a result with no `contradiction` key, or a non-bool one (outside the brief).\n\nIn test_contradiction_errors.py, one `TestContradictionErrors` class: both exceptions take (cause, action), `SEContradictionAgentFailed` subclasses `SEContradictionError`, which subclasses `SEError`, both have `EXIT_CODE == ExitCode.FAILURE`, and the package re-exports both.\n\nProve the files load with `uv run --all-packages pytest --collect-only -q`. Only imports of the pinned modules may fail: report them.\n\nInterface (the tests and the code meet on it): hscaffold/module/spec/contradiction/exception/contradiction_errors.py, re-exported by hscaffold.module.spec.contradiction.exception in a sorted __all__:\n  class SEContradictionError(SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SEContradictionAgentFailed(SEContradictionError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  Both are built as (cause: str, action: str). SEError is in hscaffold.core.exception, and ExitCode in hscaffold.core.exception.enums.\n\nhscaffold/module/spec/contradiction/agent/agent.py\nclass ContradictionAgent\n  TASK_ID: ClassVar[str] = \"contradiction-{number}\"\n  TIER: ClassVar[AgentTier] = AgentTier.LIGHT\n  TIMEOUT_S: ClassVar[int] = 300\n  ANSWER_KEY: ClassVar[str] = \"contradiction\"\n  PROMPT: ClassVar[str]: the brief, with the placeholders {first} and {second} only. It asks whether the two statements contradict, asks for one JSON object {\"contradiction\": bool, \"reason\": str} and nothing else, and says never to decide which statement holds.\n  def __init__(self, adapter: AiToolAdapter, worktree: Path, logger: Optional[Logger] = None) -> None\n  def request(self, candidate: ContradictionCandidate, number: int) -> AgentRequest\n    AgentRequest(task_id=TASK_ID.format(number=number), tier=TIER, prompt=PROMPT.format(first=candidate.first.text, second=candidate.second.text), tools=[], worktree=str(worktree), timeout_s=TIMEOUT_S)\n  async def review(self, candidate: ContradictionCandidate, number: int) -> ContradictionCandidate\n    - Runs run = AgentRunFactory(adapter, self.request(candidate, number)).create(), then await run.execute().\n    - Returns candidate.with_status(ContradictionStatus.CONFIRMED) when run.result.output.result[ANSWER_KEY] is True, and candidate.with_status(ContradictionStatus.CLEARED) when it is False.\n    - Raises SEContradictionAgentFailed, logged at ERROR first and raised `from error` where there is a cause, when:\n      - the run raises SEAgentRunError (hscaffold.engine.orchestrator.run.agent.exception: unavailable, timeout, unreadable output);\n      - run.result is None, or its status is not AgentStatus.DONE;\n      - output.result is None, or its ANSWER_KEY is missing or not a bool (an answer outside the brief).\n    - Never logs the prompt, the statements or the output.\n\nUsed:\n- hscaffold.extension.adapter.ai.tool.AiToolAdapter.\n- hscaffold.engine.orchestrator.run.agent.factory.factory.AgentRunFactory(adapter, request).create() -> AgentRun, whose result is Optional[AgentResult] (status: AgentStatus, output: AgentOutput(text, result: Optional[Dict[str, JsonValue]])).\n- hscaffold.model.extension.adapter.ai.run.enums: AgentTier (STRONG, MID, LIGHT \"light\"), AgentStatus (DONE, BLOCKED, FAILED).\n- hscaffold.model.extension.adapter.ai.run.request.request.AgentRequest.\n- hscaffold.model.module.spec.contradiction:\n  - candidate.candidate.ContradictionCandidate(first: ContradictionStatement, second: ContradictionStatement, shared_ids: List[str] of at least 2, status: ContradictionStatus = POSSIBLE; with_status(status) -> ContradictionCandidate);\n  - statement.statement.ContradictionStatement(page: str, line: int >= 1, text: str, ids: List[str], values: List[StatementValue] = []);\n  - enums.ContradictionStatus (CLEARED \"cleared\", CONFIRMED \"confirmed\", POSSIBLE \"possible\").",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/spec/contradiction/agent tests/module/spec/contradiction/exception` errs only on imports of the pinned modules. `uv run ruff check` on those folders passes.",
    "interface": "hscaffold/module/spec/contradiction/exception/contradiction_errors.py, re-exported by hscaffold.module.spec.contradiction.exception in a sorted __all__:\n  class SEContradictionError(SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SEContradictionAgentFailed(SEContradictionError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  Both are built as (cause: str, action: str). SEError is in hscaffold.core.exception, and ExitCode in hscaffold.core.exception.enums.\n\nhscaffold/module/spec/contradiction/agent/agent.py\nclass ContradictionAgent\n  TASK_ID: ClassVar[str] = \"contradiction-{number}\"\n  TIER: ClassVar[AgentTier] = AgentTier.LIGHT\n  TIMEOUT_S: ClassVar[int] = 300\n  ANSWER_KEY: ClassVar[str] = \"contradiction\"\n  PROMPT: ClassVar[str]: the brief, with the placeholders {first} and {second} only. It asks whether the two statements contradict, asks for one JSON object {\"contradiction\": bool, \"reason\": str} and nothing else, and says never to decide which statement holds.\n  def __init__(self, adapter: AiToolAdapter, worktree: Path, logger: Optional[Logger] = None) -> None\n  def request(self, candidate: ContradictionCandidate, number: int) -> AgentRequest\n    AgentRequest(task_id=TASK_ID.format(number=number), tier=TIER, prompt=PROMPT.format(first=candidate.first.text, second=candidate.second.text), tools=[], worktree=str(worktree), timeout_s=TIMEOUT_S)\n  async def review(self, candidate: ContradictionCandidate, number: int) -> ContradictionCandidate\n    - Runs run = AgentRunFactory(adapter, self.request(candidate, number)).create(), then await run.execute().\n    - Returns candidate.with_status(ContradictionStatus.CONFIRMED) when run.result.output.result[ANSWER_KEY] is True, and candidate.with_status(ContradictionStatus.CLEARED) when it is False.\n    - Raises SEContradictionAgentFailed, logged at ERROR first and raised `from error` where there is a cause, when:\n      - the run raises SEAgentRunError (hscaffold.engine.orchestrator.run.agent.exception: unavailable, timeout, unreadable output);\n      - run.result is None, or its status is not AgentStatus.DONE;\n      - output.result is None, or its ANSWER_KEY is missing or not a bool (an answer outside the brief).\n    - Never logs the prompt, the statements or the output.\n\nUsed:\n- hscaffold.extension.adapter.ai.tool.AiToolAdapter.\n- hscaffold.engine.orchestrator.run.agent.factory.factory.AgentRunFactory(adapter, request).create() -> AgentRun, whose result is Optional[AgentResult] (status: AgentStatus, output: AgentOutput(text, result: Optional[Dict[str, JsonValue]])).\n- hscaffold.model.extension.adapter.ai.run.enums: AgentTier (STRONG, MID, LIGHT \"light\"), AgentStatus (DONE, BLOCKED, FAILED).\n- hscaffold.model.extension.adapter.ai.run.request.request.AgentRequest.\n- hscaffold.model.module.spec.contradiction:\n  - candidate.candidate.ContradictionCandidate(first: ContradictionStatement, second: ContradictionStatement, shared_ids: List[str] of at least 2, status: ContradictionStatus = POSSIBLE; with_status(status) -> ContradictionCandidate);\n  - statement.statement.ContradictionStatement(page: str, line: int >= 1, text: str, ids: List[str], values: List[StatementValue] = []);\n  - enums.ContradictionStatus (CLEARED \"cleared\", CONFIRMED \"confirmed\", POSSIBLE \"possible\").",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the contradiction check and its questions",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/contradiction/contradiction/helpers.py",
      "tests/module/spec/contradiction/contradiction/test_question.py",
      "tests/module/spec/contradiction/contradiction/test_confirmation.py",
      "tests/module/spec/contradiction/contradiction/test_skip.py",
      "tests/module/spec/contradiction/contradiction/test_record.py"
    ],
    "brief": "Write the tests of `ContradictionCheck`, the semantic check that turns each contradiction candidate into one clarification question. They cover the acceptance criteria 1, 2, 3, 4, 6 and 9 of TICKET.md.\n\nApplies:\n- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md).\n- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md).\n- E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nThe folder `tests/module/spec/contradiction/contradiction/` holds the tests of contradiction.py, one `Test<Subject>` class per file. helpers.py holds the functions they share:\n- one that writes a corpus in `tmp_path`: two pages named so `SpecTree.id_of` reads their IDs, each with a line citing the same two IDs (for example UC-F4-01 and BR-F4-01), one saying \"The timeout is 5 seconds\" and the other \"10 seconds\";\n- one that reads it into a `SpecTree`;\n- one that builds a valid `HarnessConfig` with no `ai-tools` (see tests/module/spec/clarification/clarification/helpers.py and tests/module/spec/check/helpers.py).\n\nTests (sentence names):\n- test_question.py (AC 1 and 2):\n  - with no AI tool, one finding of check `contradiction` on the first page and line;\n  - its finding text names both pages, lines and statements and starts with \"Possible\";\n  - its options in order: first page holds, second page holds, both hold, neither (free), with the recommended one first;\n  - the first option's edit changes the second page's line \"10 seconds\" to \"5 seconds\", and the second option mirrors it.\n- test_confirmation.py (AC 3 and 4), with `StandInAiToolAdapter` of tests/engine/orchestrator/run/agent/stand_in_ai_tool.py passed as `adapter`:\n  - an agent answering {\"contradiction\": false} drops the pair;\n  - true keeps it, with a finding starting \"Confirmed\";\n  - an adapter whose executable does not exist, or an answer outside the brief, keeps the pair as \"Possible\" and leaves exactly one notice (UNCONFIRMED_NOTICE) in `check.notices`.\n- test_skip.py (AC 9): a page whose IDs check fails (for example a page citing an unknown ID, or one whose name ID is wrong; read SpecIdCheck in src/hscaffold/module/spec/check/structure/reference/id.py) is left out of the search, and `check.notices` holds one SKIPPED_NOTICE naming it. Notices are reset at each `questions` call.\n- test_record.py (AC 6):\n  - run `SpecClarification(root, tree, console, record).raise_all([check], config)`, answer the question with the option \"Both hold\" (build the answered question with `question.answered(3, now)` and write it with `ClarificationRecord.write`);\n  - then raise again: no question;\n  - change the second statement's value: the question comes back.\n- In every test, no page of the corpus changed (AC 8): compare the bytes before and after.\n\nNo mocks, and no async tests (use asyncio.run if needed). Prove the files load with `uv run --all-packages pytest --collect-only -q`. Only imports of the pinned modules may fail: report them.\n\nInterface (the tests and the code meet on it): hscaffold/module/spec/check/semantic/semantic.py (changed)\n  SemanticCheck.__init__(self, logger: Optional[Logger] = None) also sets self.notices: List[str] = []: the warnings of its last run, one line each.\n\nhscaffold/module/spec/contradiction/contradiction.py\nclass ContradictionCheck(SemanticCheck)\n  NAME: ClassVar[ClarificationCheck] = ClarificationCheck.CONTRADICTION\n  FINDING: ClassVar[str] = '{status} contradiction on {ids}: {first_page} line {first_line} says \"{first_text}\", {second_page} line {second_line} says \"{second_text}\".'\n  FIRST_LABEL: ClassVar[str] = \"The first page holds: {page}\"\n  SECOND_LABEL: ClassVar[str] = \"The second page holds: {page}\"\n  BOTH_LABEL: ClassVar[str] = \"Both hold, for different cases\"\n  NEITHER_LABEL: ClassVar[str] = \"Neither: I will write a new value\"\n  SKIPPED_NOTICE: ClassVar[str] = \"The contradiction search skipped {count} pages whose IDs check fails: {pages}.\"\n  UNCONFIRMED_NOTICE: ClassVar[str] = \"The agent could not confirm {count} contradiction candidates, kept as possible.\"\n  def __init__(self, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, values: Optional[StatementValues] = None, logger: Optional[Logger] = None) -> None\n    Calls super().__init__() without a logger and stores its own logger. lookup defaults to AdapterLookup().\n  def candidates(self, tree: SpecTree) -> List[ContradictionCandidate]\n    - Runs SpecIdCheck().check(tree) and leaves out every page (by relative path) with a finding.\n    - When any page is left out, appends SKIPPED_NOTICE to self.notices, with count and the sorted relative paths joined by \", \".\n    - Returns CitingPairs(tree, values).candidates(the other pages of tree.pages()).\n  def adapter_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]\n    The adapter given; else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT); None when that list is empty. Raises what the lookup raises.\n  def confirm(self, tree: SpecTree, config: HarnessConfig, candidates: Sequence[ContradictionCandidate]) -> List[ContradictionCandidate]\n    - No candidates: []. No adapter (adapter_for gives None): the candidates unchanged, all POSSIBLE, and no notice.\n    - Otherwise each candidate, numbered from 1, goes to ContradictionAgent(adapter, tree.folder).review(candidate, number), in one asyncio.run of an async helper, in order.\n    - SEContradictionAgentFailed keeps that candidate POSSIBLE. An SEError raised by adapter_for keeps all of them POSSIBLE.\n    - CLEARED candidates are dropped, and CONFIRMED ones kept.\n    - When at least one was kept POSSIBLE because of a failure, appends one UNCONFIRMED_NOTICE with that count.\n  def finding(self, tree: SpecTree, candidate: ContradictionCandidate) -> ClarificationFinding\n    - Built with self._clarification(document of candidate.first.page, candidate.first.line, FINDING filled in, options).\n    - In FINDING, status is \"Possible\" for POSSIBLE and \"Confirmed\" for CONFIRMED, ids is \", \".join(shared_ids), and the texts are the statements' texts.\n    - The options, in this order, the recommended one first:\n      1. ClarificationOption(label=FIRST_LABEL with first.page, edit=ClarificationEdit(page=second.page, line=second.line, before=the second page's line exactly as in its document.lines, after=that line with the span of each differing value of the second replaced by the span of the first's)). The edit is given only when each such span occurs exactly once in that line, else edit=None.\n      2. SECOND_LABEL with second.page, the mirror edit on the first page.\n      3. BOTH_LABEL, with no edit.\n      4. NEITHER_LABEL, with free=True.\n  def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]\n    Resets self.notices to [], then candidates, then confirm, then one finding per kept candidate, in candidate order. It writes no file and changes no page.\n\nhscaffold/module/spec/contradiction/agent/agent.py\n  class ContradictionAgent: __init__(adapter: AiToolAdapter, worktree: Path, logger=None).\n    - request(candidate, number) -> AgentRequest: task id \"contradiction-{number}\", tier LIGHT, no tools, a prompt holding only the two statements' texts.\n    - async review(candidate, number) -> ContradictionCandidate: CONFIRMED for {\"contradiction\": true}, CLEARED for false.\n    - Raises SEContradictionAgentFailed when the run fails or does not end DONE, or the answer is outside the brief.\nhscaffold.module.spec.contradiction.exception: SEContradictionError(SEError), SEContradictionAgentFailed(SEContradictionError), both (cause, action).\nhscaffold/module/spec/contradiction/pair/pair.py\n  class CitingPairs(tree: SpecTree, values: Optional[StatementValues] = None, logger=None).\n    - candidates(documents) -> List[ContradictionCandidate]: one per pair of lines of two pages that both cite at least two of the IDs the pages share and whose values differ, status POSSIBLE, sorted by first page, first line, second page and second line.\nhscaffold/module/spec/contradiction/value/value.py\n  class StatementValues(vocabulary: Optional[ContradictionVocabulary] = None, logger=None).\n    - of_line(text) -> List[StatementValue].\n    - differences(first, second) -> List[Tuple[StatementValue, StatementValue]].\n    - Reads the section spec-contradiction of conf/app.yaml by default.\nModels of hscaffold.model.module.spec.contradiction:\n  - enums.ContradictionStatus (CLEARED, CONFIRMED, POSSIBLE) and enums.ContradictionValueKind (ENUM, LIMIT, MODAL, NUMBER);\n  - value.value.StatementValue(kind, unit, value, span);\n  - statement.statement.ContradictionStatement(page, line, text, ids, values);\n  - candidate.candidate.ContradictionCandidate(first, second, shared_ids, status = POSSIBLE; with_status(status));\n  - vocabulary.vocabulary.ContradictionVocabulary(units, limits, modals).\nUsed from T3.32 and before:\n  - ClarificationFinding, ClarificationOption(label, reason=None, edit=None, free=False), ClarificationEdit(page, line, before, after);\n  - ClarificationCheck.CONTRADICTION;\n  - SpecClarification(root, tree, console=None, record=None).raise_all(checks, config, asking=True);\n  - ClarificationRecord(root, run=None).write(questions);\n  - ClarificationQuestion.answered(answer, answered_at, applied=False);\n  - SpecIdCheck().check(tree) -> List[SpecFinding] (page, line, check, message);\n  - AdapterLookup (hscaffold.extension.adapter.lookup.lookup).ai_tools(config, scope, chosen) -> List[AiToolAdapter].",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/spec/contradiction/contradiction` errs only on imports of the pinned modules. `uv run ruff check tests/module/spec/contradiction/contradiction` passes.",
    "interface": "hscaffold/module/spec/check/semantic/semantic.py (changed)\n  SemanticCheck.__init__(self, logger: Optional[Logger] = None) also sets self.notices: List[str] = []: the warnings of its last run, one line each.\n\nhscaffold/module/spec/contradiction/contradiction.py\nclass ContradictionCheck(SemanticCheck)\n  NAME: ClassVar[ClarificationCheck] = ClarificationCheck.CONTRADICTION\n  FINDING: ClassVar[str] = '{status} contradiction on {ids}: {first_page} line {first_line} says \"{first_text}\", {second_page} line {second_line} says \"{second_text}\".'\n  FIRST_LABEL: ClassVar[str] = \"The first page holds: {page}\"\n  SECOND_LABEL: ClassVar[str] = \"The second page holds: {page}\"\n  BOTH_LABEL: ClassVar[str] = \"Both hold, for different cases\"\n  NEITHER_LABEL: ClassVar[str] = \"Neither: I will write a new value\"\n  SKIPPED_NOTICE: ClassVar[str] = \"The contradiction search skipped {count} pages whose IDs check fails: {pages}.\"\n  UNCONFIRMED_NOTICE: ClassVar[str] = \"The agent could not confirm {count} contradiction candidates, kept as possible.\"\n  def __init__(self, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, values: Optional[StatementValues] = None, logger: Optional[Logger] = None) -> None\n    Calls super().__init__() without a logger and stores its own logger. lookup defaults to AdapterLookup().\n  def candidates(self, tree: SpecTree) -> List[ContradictionCandidate]\n    - Runs SpecIdCheck().check(tree) and leaves out every page (by relative path) with a finding.\n    - When any page is left out, appends SKIPPED_NOTICE to self.notices, with count and the sorted relative paths joined by \", \".\n    - Returns CitingPairs(tree, values).candidates(the other pages of tree.pages()).\n  def adapter_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]\n    The adapter given; else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT); None when that list is empty. Raises what the lookup raises.\n  def confirm(self, tree: SpecTree, config: HarnessConfig, candidates: Sequence[ContradictionCandidate]) -> List[ContradictionCandidate]\n    - No candidates: []. No adapter (adapter_for gives None): the candidates unchanged, all POSSIBLE, and no notice.\n    - Otherwise each candidate, numbered from 1, goes to ContradictionAgent(adapter, tree.folder).review(candidate, number), in one asyncio.run of an async helper, in order.\n    - SEContradictionAgentFailed keeps that candidate POSSIBLE. An SEError raised by adapter_for keeps all of them POSSIBLE.\n    - CLEARED candidates are dropped, and CONFIRMED ones kept.\n    - When at least one was kept POSSIBLE because of a failure, appends one UNCONFIRMED_NOTICE with that count.\n  def finding(self, tree: SpecTree, candidate: ContradictionCandidate) -> ClarificationFinding\n    - Built with self._clarification(document of candidate.first.page, candidate.first.line, FINDING filled in, options).\n    - In FINDING, status is \"Possible\" for POSSIBLE and \"Confirmed\" for CONFIRMED, ids is \", \".join(shared_ids), and the texts are the statements' texts.\n    - The options, in this order, the recommended one first:\n      1. ClarificationOption(label=FIRST_LABEL with first.page, edit=ClarificationEdit(page=second.page, line=second.line, before=the second page's line exactly as in its document.lines, after=that line with the span of each differing value of the second replaced by the span of the first's)). The edit is given only when each such span occurs exactly once in that line, else edit=None.\n      2. SECOND_LABEL with second.page, the mirror edit on the first page.\n      3. BOTH_LABEL, with no edit.\n      4. NEITHER_LABEL, with free=True.\n  def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]\n    Resets self.notices to [], then candidates, then confirm, then one finding per kept candidate, in candidate order. It writes no file and changes no page.\n\nhscaffold/module/spec/contradiction/agent/agent.py\n  class ContradictionAgent: __init__(adapter: AiToolAdapter, worktree: Path, logger=None).\n    - request(candidate, number) -> AgentRequest: task id \"contradiction-{number}\", tier LIGHT, no tools, a prompt holding only the two statements' texts.\n    - async review(candidate, number) -> ContradictionCandidate: CONFIRMED for {\"contradiction\": true}, CLEARED for false.\n    - Raises SEContradictionAgentFailed when the run fails or does not end DONE, or the answer is outside the brief.\nhscaffold.module.spec.contradiction.exception: SEContradictionError(SEError), SEContradictionAgentFailed(SEContradictionError), both (cause, action).\nhscaffold/module/spec/contradiction/pair/pair.py\n  class CitingPairs(tree: SpecTree, values: Optional[StatementValues] = None, logger=None).\n    - candidates(documents) -> List[ContradictionCandidate]: one per pair of lines of two pages that both cite at least two of the IDs the pages share and whose values differ, status POSSIBLE, sorted by first page, first line, second page and second line.\nhscaffold/module/spec/contradiction/value/value.py\n  class StatementValues(vocabulary: Optional[ContradictionVocabulary] = None, logger=None).\n    - of_line(text) -> List[StatementValue].\n    - differences(first, second) -> List[Tuple[StatementValue, StatementValue]].\n    - Reads the section spec-contradiction of conf/app.yaml by default.\nModels of hscaffold.model.module.spec.contradiction:\n  - enums.ContradictionStatus (CLEARED, CONFIRMED, POSSIBLE) and enums.ContradictionValueKind (ENUM, LIMIT, MODAL, NUMBER);\n  - value.value.StatementValue(kind, unit, value, span);\n  - statement.statement.ContradictionStatement(page, line, text, ids, values);\n  - candidate.candidate.ContradictionCandidate(first, second, shared_ids, status = POSSIBLE; with_status(status));\n  - vocabulary.vocabulary.ContradictionVocabulary(units, limits, modals).\nUsed from T3.32 and before:\n  - ClarificationFinding, ClarificationOption(label, reason=None, edit=None, free=False), ClarificationEdit(page, line, before, after);\n  - ClarificationCheck.CONTRADICTION;\n  - SpecClarification(root, tree, console=None, record=None).raise_all(checks, config, asking=True);\n  - ClarificationRecord(root, run=None).write(questions);\n  - ClarificationQuestion.answered(answer, answered_at, applied=False);\n  - SpecIdCheck().check(tree) -> List[SpecFinding] (page, line, check, message);\n  - AdapterLookup (hscaffold.extension.adapter.lookup.lookup).ai_tools(config, scope, chosen) -> List[AiToolAdapter].",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the search flow, spec check and the speed budget",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/contradiction/search/helpers.py",
      "tests/module/spec/contradiction/search/test_search.py",
      "tests/module/spec/contradiction/search/test_check.py",
      "tests/module/spec/contradiction/search/test_speed.py"
    ],
    "brief": "Write the tests of the flow `ContradictionSearch` (the module behind `hscaffold spec contradictions`), of `hscaffold spec check` running the contradiction check by default, and of the speed budget. They cover the acceptance criteria 5, 7 and 8 of TICKET.md and NFR-PERF-03.\n\nApplies:\n- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md): the trigger, A1 (JSON) and the postconditions.\n- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md): its examples table.\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- NFR-PERF-03 (docs/specs/05-non-functional/performance.md): 1,000 pages checked in under 10 seconds, without an agent.\n\nhelpers.py: write a project in `tmp_path` with a valid `harness.yaml` (modules.specs true, no ai-tools) and a docs/specs corpus. See tests/module/spec/check/helpers.py and tests/module/spec/impact/helpers.py for how a project and `ScopeRoots` are built, and how a non-interactive `TerminalConsole` is captured. The corpus holds two pages citing the same two IDs on one line each, with 5 seconds and 10 seconds. It must otherwise pass the structural checks.\n\nTests:\n- test_search.py, one `TestContradictionSearch`:\n  - with no terminal, `search()` returns ExitCode.SUCCESS and the output holds the question as a warning (AC 5);\n  - with `report_format=SpecReportFormat.JSON`, the output is one JSON object whose `questions` list holds one question of check `contradiction`;\n  - a missing folder raises SESpecFolderMissing;\n  - no page changed (AC 8).\n- test_check.py, one `TestCheck`:\n  - `SpecCheck(roots, ...)` built with no `checks` on a corpus with contradictions only returns ExitCode.SUCCESS and reports the question (AC 7);\n  - with one broken link as well, it returns ExitCode.FAILURE as for the link alone;\n  - `checks=[]` raises no contradiction question;\n  - no page changed.\n- test_speed.py, one `TestSpeed`: a generated corpus of 1,000 pages sharing IDs in groups, read and searched by `ContradictionCheck().questions(tree, config)` with no AI tool, in under 10 seconds.\n\nNo mocks, and no async tests. Prove the files load with `uv run --all-packages pytest --collect-only -q`. Only imports of the pinned modules may fail: report them.\n\nInterface (the tests and the code meet on it): hscaffold/module/spec/contradiction/search/search.py\nclass ContradictionSearch(SpecFlow)\n  COMMAND: ClassVar[str] = \"spec contradictions\"\n  MISSING_ACTION: ClassVar[str] = \"Run hscaffold spec init, or name another folder with --folder.\"\n  def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, check: Optional[ContradictionCheck] = None, logger: Optional[Logger] = None) -> None\n    check defaults to ContradictionCheck().\n  def read(self) -> SpecTree\n    Normalises the folder and adds every page of SpecTree(root / folder).paths().\n    Raises SESpecFolderInvalid, SESpecFolderMissing (when the folder does not exist) and SESpecPageUnreadable.\n  def write_json(self, questions: Sequence[ClarificationQuestion]) -> None\n    Writes one JSON object {\"questions\": [question.model_dump(mode=\"json\", by_alias=True), ...]} through the console, with sort_keys=True and indent=2.\n  def search(self) -> ExitCode\n    - config = self._spec_config(), then tree = self.read().\n    - questions = SpecClarification(root, tree, console).raise_all([check], config, asking=report_format is TEXT).\n    - In TEXT, settle(questions, 0, ExitCode.SUCCESS). In JSON, write_json(questions).\n    - Always returns ExitCode.SUCCESS once read, and writes no page.\n    - Raises SELifecycleConfigRefused, SESpecModuleOff, SESpecFolderInvalid, SESpecFolderMissing and SESpecPageUnreadable.\n\nhscaffold/module/spec/check/check.py (changed)\n  SpecCheck(roots, folder=None, console=None, report_format=SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger=None):\n    - checks=None now runs [ContradictionCheck()];\n    - checks=[] runs none;\n    - a given list runs as given.\n  check() -> ExitCode keeps its exit code from the structural findings alone.\n\nhscaffold/module/spec/contradiction/contradiction.py\n  class ContradictionCheck(SemanticCheck): __init__(adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, values: Optional[StatementValues] = None, logger=None).\n    - questions(tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]: one finding of check ClarificationCheck.CONTRADICTION per pair of lines of two pages that both cite at least two of the IDs the pages share and whose numbers, limits, modal verbs or enum values differ.\n    - With no AI tool, the finding text starts with \"Possible\".\n    - self.notices: List[str] holds the warnings of its last run.\n\nUsed:\n  - hscaffold.module.spec.flow.SpecFlow;\n  - hscaffold.model.module.lifecycle.root.roots.ScopeRoots;\n  - hscaffold.core.terminal.output.console.console.TerminalConsole;\n  - hscaffold.model.module.spec.check.enums.SpecReportFormat (TEXT, JSON);\n  - hscaffold.core.exception.enums.ExitCode (SUCCESS, FAILURE);\n  - hscaffold.module.spec.clarification.clarification.SpecClarification;\n  - hscaffold.module.spec.exception: SESpecFolderMissing, SESpecFolderInvalid, SESpecPageUnreadable, SESpecModuleOff.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/spec/contradiction/search` errs only on imports of the pinned modules. `uv run ruff check tests/module/spec/contradiction/search` passes.",
    "interface": "hscaffold/module/spec/contradiction/search/search.py\nclass ContradictionSearch(SpecFlow)\n  COMMAND: ClassVar[str] = \"spec contradictions\"\n  MISSING_ACTION: ClassVar[str] = \"Run hscaffold spec init, or name another folder with --folder.\"\n  def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, check: Optional[ContradictionCheck] = None, logger: Optional[Logger] = None) -> None\n    check defaults to ContradictionCheck().\n  def read(self) -> SpecTree\n    Normalises the folder and adds every page of SpecTree(root / folder).paths().\n    Raises SESpecFolderInvalid, SESpecFolderMissing (when the folder does not exist) and SESpecPageUnreadable.\n  def write_json(self, questions: Sequence[ClarificationQuestion]) -> None\n    Writes one JSON object {\"questions\": [question.model_dump(mode=\"json\", by_alias=True), ...]} through the console, with sort_keys=True and indent=2.\n  def search(self) -> ExitCode\n    - config = self._spec_config(), then tree = self.read().\n    - questions = SpecClarification(root, tree, console).raise_all([check], config, asking=report_format is TEXT).\n    - In TEXT, settle(questions, 0, ExitCode.SUCCESS). In JSON, write_json(questions).\n    - Always returns ExitCode.SUCCESS once read, and writes no page.\n    - Raises SELifecycleConfigRefused, SESpecModuleOff, SESpecFolderInvalid, SESpecFolderMissing and SESpecPageUnreadable.\n\nhscaffold/module/spec/check/check.py (changed)\n  SpecCheck(roots, folder=None, console=None, report_format=SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger=None):\n    - checks=None now runs [ContradictionCheck()];\n    - checks=[] runs none;\n    - a given list runs as given.\n  check() -> ExitCode keeps its exit code from the structural findings alone.\n\nhscaffold/module/spec/contradiction/contradiction.py\n  class ContradictionCheck(SemanticCheck): __init__(adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, values: Optional[StatementValues] = None, logger=None).\n    - questions(tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]: one finding of check ClarificationCheck.CONTRADICTION per pair of lines of two pages that both cite at least two of the IDs the pages share and whose numbers, limits, modal verbs or enum values differ.\n    - With no AI tool, the finding text starts with \"Possible\".\n    - self.notices: List[str] holds the warnings of its last run.\n\nUsed:\n  - hscaffold.module.spec.flow.SpecFlow;\n  - hscaffold.model.module.lifecycle.root.roots.ScopeRoots;\n  - hscaffold.core.terminal.output.console.console.TerminalConsole;\n  - hscaffold.model.module.spec.check.enums.SpecReportFormat (TEXT, JSON);\n  - hscaffold.core.exception.enums.ExitCode (SUCCESS, FAILURE);\n  - hscaffold.module.spec.clarification.clarification.SpecClarification;\n  - hscaffold.module.spec.exception: SESpecFolderMissing, SESpecFolderInvalid, SESpecPageUnreadable, SESpecModuleOff.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the notices of a semantic check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/check/semantic/test_semantic.py",
      "tests/module/spec/check/semantic/stand_in_check.py",
      "tests/module/spec/clarification/clarification/test_raise.py",
      "tests/module/spec/clarification/clarification/stand_in_check.py"
    ],
    "brief": "Extend the existing tests so that a semantic check can leave warnings (notices) that `SpecClarification` reports. The contradiction search needs this for \"a warning says so\" (agent unreachable) and \"a warning names them\" (pages skipped).\n\nApplies:\n- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md): A2 and E1.\n- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md): never a refusal and never a change of the exit code.\n\nWhat to change:\n- Keep every existing test.\n- The two stand-in checks (`StandInCheck` in each folder) gain an optional `notices: Sequence[str] = ()` argument. Their `questions` sets `self.notices = list(notices)`.\n- In test_semantic.py, add a test that a new check's `notices` is an empty list.\n- In test_raise.py, add tests:\n  - the notices of a check that ran are in `clarification.notices` after `raise_all`, in order, after those of other checks;\n  - `settle` prints them in the text report through the notice line, as it does for a check that stopped;\n  - the exit code given to `settle` is unchanged.\n\nDo not add a file to tests/module/spec/clarification/clarification/: it is at the limit of five Python files. Prove the files load with `uv run --all-packages pytest --collect-only -q`.\n\nInterface (the tests and the code meet on it): hscaffold/module/spec/check/semantic/semantic.py (changed)\n  class SemanticCheck(ABC)\n    NAME: ClassVar[ClarificationCheck]\n    def __init__(self, logger: Optional[Logger] = None) -> None: sets self.logger and self.notices: List[str] = [], the warnings of the check's last run, one line each, listed under Attributes.\n    def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding] (abstract, unchanged)\n\nhscaffold/module/spec/clarification/clarification.py (changed)\n  class SpecClarification: signatures unchanged.\n    __init__(root: Path, tree: SpecTree, console: Optional[TerminalConsole] = None, record: Optional[ClarificationRecord] = None, logger=None)\n    raise_all(checks: Sequence[SemanticCheck], config: HarnessConfig, asking: bool = True) -> List[ClarificationQuestion]\n    settle(questions: Sequence[ClarificationQuestion], failure_count: int, code: ExitCode) -> List[ClarificationQuestion]\n    notices: List[str]\n  _gather(checks, config):\n    - after a check returns its findings, each string of check.notices is logged at WARNING (its length, never its text) and appended to self.notices, in order;\n    - a check that raises still gives its existing \"The <name> check stopped with <Error> and was skipped.\" notice.\n  settle prints self.notices through report.write_notice as before. Nothing changes the exit code.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/spec/check/semantic tests/module/spec/clarification/clarification` loads with no error. `uv run ruff check` on those folders passes. The new tests fail only because `SemanticCheck` has no `notices` yet.",
    "interface": "hscaffold/module/spec/check/semantic/semantic.py (changed)\n  class SemanticCheck(ABC)\n    NAME: ClassVar[ClarificationCheck]\n    def __init__(self, logger: Optional[Logger] = None) -> None: sets self.logger and self.notices: List[str] = [], the warnings of the check's last run, one line each, listed under Attributes.\n    def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding] (abstract, unchanged)\n\nhscaffold/module/spec/clarification/clarification.py (changed)\n  class SpecClarification: signatures unchanged.\n    __init__(root: Path, tree: SpecTree, console: Optional[TerminalConsole] = None, record: Optional[ClarificationRecord] = None, logger=None)\n    raise_all(checks: Sequence[SemanticCheck], config: HarnessConfig, asking: bool = True) -> List[ClarificationQuestion]\n    settle(questions: Sequence[ClarificationQuestion], failure_count: int, code: ExitCode) -> List[ClarificationQuestion]\n    notices: List[str]\n  _gather(checks, config):\n    - after a check returns its findings, each string of check.notices is logged at WARNING (its length, never its text) and appended to self.notices, in order;\n    - a check that raises still gives its existing \"The <name> check stopped with <Error> and was skipped.\" notice.\n  settle prints self.notices through report.write_notice as before. Nothing changes the exit code.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "The contradiction models",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/spec/contradiction/__init__.py",
      "src/hscaffold/model/module/spec/contradiction/enums.py",
      "src/hscaffold/model/module/spec/contradiction/value/__init__.py",
      "src/hscaffold/model/module/spec/contradiction/value/value.py",
      "src/hscaffold/model/module/spec/contradiction/value/exception/__init__.py",
      "src/hscaffold/model/module/spec/contradiction/value/exception/statement_value_exceptions.py",
      "src/hscaffold/model/module/spec/contradiction/statement/__init__.py",
      "src/hscaffold/model/module/spec/contradiction/statement/statement.py",
      "src/hscaffold/model/module/spec/contradiction/statement/exception/__init__.py",
      "src/hscaffold/model/module/spec/contradiction/statement/exception/contradiction_statement_exceptions.py",
      "src/hscaffold/model/module/spec/contradiction/candidate/__init__.py",
      "src/hscaffold/model/module/spec/contradiction/candidate/candidate.py",
      "src/hscaffold/model/module/spec/contradiction/candidate/exception/__init__.py",
      "src/hscaffold/model/module/spec/contradiction/candidate/exception/contradiction_candidate_exceptions.py",
      "src/hscaffold/model/module/spec/contradiction/vocabulary/__init__.py",
      "src/hscaffold/model/module/spec/contradiction/vocabulary/vocabulary.py",
      "src/hscaffold/model/module/spec/contradiction/vocabulary/exception/__init__.py",
      "src/hscaffold/model/module/spec/contradiction/vocabulary/exception/contradiction_vocabulary_exceptions.py"
    ],
    "brief": "Create the Pydantic models of the contradiction search, exactly as the pinned interface says, so that the tests of K01 pass.\n\nApplies:\n- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md).\n- E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md).\n- The layout of docs/specs/03-technical/repository-layout.md.\n\nFollow AGENT.md: Models (D37), Pydantic models, File shape, Exceptions and Messages. Each model has its exceptions in its own `exception/` package. Validators are named `validate_<field>`, use mode=\"before\" and have no @classmethod. A field error reads \"Invalid <field>: {value!r}.\" then \"Must be ...\". The models never log and import only hscaffold.model and hscaffold.core.exception. Write a Google docstring on every class and method (Attributes lists every field and ClassVar), in British English. Model it on the clarification models of src/hscaffold/model/module/spec/clarification/ (finding, option, question) for shape, path checks and messages.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.spec.contradiction\n\nCommon rules:\n- Pydantic v2 models, `model_config = ConfigDict(extra=\"forbid\", frozen=True)`.\n- Every field has `Field(description=...)` and a `validate_<field>` `@field_validator(mode=\"before\")` raising its own exception.\n- Every exception is built as `(cause: str, action: str)`.\n- Each `exception/__init__.py` re-exports its grouped file in a sorted `__all__`.\n\n1. hscaffold/model/module/spec/contradiction/enums.py\n  @unique class ContradictionStatus(StrEnum): CLEARED = \"cleared\"; CONFIRMED = \"confirmed\"; POSSIBLE = \"possible\"\n  @unique class ContradictionValueKind(StrEnum): ENUM = \"enum\"; LIMIT = \"limit\"; MODAL = \"modal\"; NUMBER = \"number\"\n\n2. hscaffold/model/module/spec/contradiction/value/value.py\n  class StatementValue(BaseModel)\n    kind: ContradictionValueKind: a member or its value, else SEStatementValueInvalidKind.\n    unit: Optional[str] = None: None, or a stripped non-empty kebab-case key (lower-case letters, digits, single hyphens), else SEStatementValueInvalidUnit.\n    value: str: stripped, non-empty, one line, else SEStatementValueInvalidValue.\n    span: str: non-empty, one line, kept as found in the line (not stripped), else SEStatementValueInvalidSpan.\n    @property def key(self) -> Tuple[str, str]: returns (kind.value, unit or \"\").\n  hscaffold/model/module/spec/contradiction/value/exception/statement_value_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.value.exception:\n    SEInvalidStatementValueException(SEInvalidModelException)\n    SEStatementValueInvalidKind, SEStatementValueInvalidSpan, SEStatementValueInvalidUnit, SEStatementValueInvalidValue: each subclasses SEInvalidStatementValueException.\n\n3. hscaffold/model/module/spec/contradiction/statement/statement.py\n  class ContradictionStatement(BaseModel)\n    LINE_MIN: ClassVar[int] = 1\n    page: str: a relative path with \"/\" separators, stripped, non-empty, not absolute, with no backslash and no \"..\" segment, else SEContradictionStatementInvalidPage.\n    line: int: an int >= LINE_MIN (bool refused), else SEContradictionStatementInvalidLine.\n    text: str: stripped, non-empty, one line, else SEContradictionStatementInvalidText.\n    ids: List[str]: at least one, each a stripped non-empty string with no whitespace, stored sorted and unique, else SEContradictionStatementInvalidIds.\n    values: List[StatementValue] = []: None becomes []; each item a StatementValue or a mapping of one, else SEContradictionStatementInvalidValues.\n  hscaffold/model/module/spec/contradiction/statement/exception/contradiction_statement_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.statement.exception:\n    SEInvalidContradictionStatementException(SEInvalidModelException)\n    SEContradictionStatementInvalidIds, SEContradictionStatementInvalidLine, SEContradictionStatementInvalidPage, SEContradictionStatementInvalidText, SEContradictionStatementInvalidValues: each subclasses the base.\n\n4. hscaffold/model/module/spec/contradiction/candidate/candidate.py\n  class ContradictionCandidate(BaseModel)\n    SHARED_IDS_MIN: ClassVar[int] = 2\n    first: ContradictionStatement: an instance or a mapping of one, else SEContradictionCandidateInvalidFirst.\n    second: ContradictionStatement: else SEContradictionCandidateInvalidSecond.\n    shared_ids: List[str]: at least SHARED_IDS_MIN, each non-empty with no whitespace, stored sorted and unique, else SEContradictionCandidateInvalidSharedIds.\n    status: ContradictionStatus = ContradictionStatus.POSSIBLE: None becomes the default; a member or its value, else SEContradictionCandidateInvalidStatus.\n    @model_validator(mode=\"after\"): first.page == second.page raises SEContradictionCandidateSamePage.\n    def with_status(self, status: ContradictionStatus) -> ContradictionCandidate: a new validated candidate with that status, the rest unchanged.\n  hscaffold/model/module/spec/contradiction/candidate/exception/contradiction_candidate_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.candidate.exception:\n    SEInvalidContradictionCandidateException(SEInvalidModelException)\n    SEContradictionCandidateInvalidFirst, SEContradictionCandidateInvalidSecond, SEContradictionCandidateInvalidSharedIds, SEContradictionCandidateInvalidStatus, SEContradictionCandidateSamePage: each subclasses the base.\n\n5. hscaffold/model/module/spec/contradiction/vocabulary/vocabulary.py\n  class ContradictionVocabulary(BaseModel)\n    units: Dict[str, List[str]]: canonical unit key to its spellings, such as \"second\": [\"s\", \"sec\", \"second\", \"seconds\"].\n    limits: Dict[str, List[str]]: limit key to its spellings, such as \"at-most\": [\"at most\", \"under\"].\n    modals: Dict[str, List[str]]: modal key to its spellings, such as \"must-not\": [\"must not\", \"never\"].\n    Each field:\n      - a mapping with at least one entry;\n      - each key kebab-case (lower-case letters, digits, single hyphens);\n      - each list non-empty, of stripped, non-empty, one-line spellings, stored lower-cased;\n      - a spelling under two keys of the same mapping is refused.\n      Errors: SEContradictionVocabularyInvalidUnits, SEContradictionVocabularyInvalidLimits, SEContradictionVocabularyInvalidModals.\n  hscaffold/model/module/spec/contradiction/vocabulary/exception/contradiction_vocabulary_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.vocabulary.exception:\n    SEInvalidContradictionVocabularyException(SEInvalidModelException)\n    SEContradictionVocabularyInvalidLimits, SEContradictionVocabularyInvalidModals, SEContradictionVocabularyInvalidUnits: each subclasses the base.\n\nThe models import only hscaffold.model and hscaffold.core.exception, and never log.",
    "done_when": "`uv run pytest tests/model/module/spec/contradiction -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/spec/contradiction` and `uv run mypy src/hscaffold/model/module/spec/contradiction` pass.",
    "interface": "Package hscaffold.model.module.spec.contradiction\n\nCommon rules:\n- Pydantic v2 models, `model_config = ConfigDict(extra=\"forbid\", frozen=True)`.\n- Every field has `Field(description=...)` and a `validate_<field>` `@field_validator(mode=\"before\")` raising its own exception.\n- Every exception is built as `(cause: str, action: str)`.\n- Each `exception/__init__.py` re-exports its grouped file in a sorted `__all__`.\n\n1. hscaffold/model/module/spec/contradiction/enums.py\n  @unique class ContradictionStatus(StrEnum): CLEARED = \"cleared\"; CONFIRMED = \"confirmed\"; POSSIBLE = \"possible\"\n  @unique class ContradictionValueKind(StrEnum): ENUM = \"enum\"; LIMIT = \"limit\"; MODAL = \"modal\"; NUMBER = \"number\"\n\n2. hscaffold/model/module/spec/contradiction/value/value.py\n  class StatementValue(BaseModel)\n    kind: ContradictionValueKind: a member or its value, else SEStatementValueInvalidKind.\n    unit: Optional[str] = None: None, or a stripped non-empty kebab-case key (lower-case letters, digits, single hyphens), else SEStatementValueInvalidUnit.\n    value: str: stripped, non-empty, one line, else SEStatementValueInvalidValue.\n    span: str: non-empty, one line, kept as found in the line (not stripped), else SEStatementValueInvalidSpan.\n    @property def key(self) -> Tuple[str, str]: returns (kind.value, unit or \"\").\n  hscaffold/model/module/spec/contradiction/value/exception/statement_value_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.value.exception:\n    SEInvalidStatementValueException(SEInvalidModelException)\n    SEStatementValueInvalidKind, SEStatementValueInvalidSpan, SEStatementValueInvalidUnit, SEStatementValueInvalidValue: each subclasses SEInvalidStatementValueException.\n\n3. hscaffold/model/module/spec/contradiction/statement/statement.py\n  class ContradictionStatement(BaseModel)\n    LINE_MIN: ClassVar[int] = 1\n    page: str: a relative path with \"/\" separators, stripped, non-empty, not absolute, with no backslash and no \"..\" segment, else SEContradictionStatementInvalidPage.\n    line: int: an int >= LINE_MIN (bool refused), else SEContradictionStatementInvalidLine.\n    text: str: stripped, non-empty, one line, else SEContradictionStatementInvalidText.\n    ids: List[str]: at least one, each a stripped non-empty string with no whitespace, stored sorted and unique, else SEContradictionStatementInvalidIds.\n    values: List[StatementValue] = []: None becomes []; each item a StatementValue or a mapping of one, else SEContradictionStatementInvalidValues.\n  hscaffold/model/module/spec/contradiction/statement/exception/contradiction_statement_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.statement.exception:\n    SEInvalidContradictionStatementException(SEInvalidModelException)\n    SEContradictionStatementInvalidIds, SEContradictionStatementInvalidLine, SEContradictionStatementInvalidPage, SEContradictionStatementInvalidText, SEContradictionStatementInvalidValues: each subclasses the base.\n\n4. hscaffold/model/module/spec/contradiction/candidate/candidate.py\n  class ContradictionCandidate(BaseModel)\n    SHARED_IDS_MIN: ClassVar[int] = 2\n    first: ContradictionStatement: an instance or a mapping of one, else SEContradictionCandidateInvalidFirst.\n    second: ContradictionStatement: else SEContradictionCandidateInvalidSecond.\n    shared_ids: List[str]: at least SHARED_IDS_MIN, each non-empty with no whitespace, stored sorted and unique, else SEContradictionCandidateInvalidSharedIds.\n    status: ContradictionStatus = ContradictionStatus.POSSIBLE: None becomes the default; a member or its value, else SEContradictionCandidateInvalidStatus.\n    @model_validator(mode=\"after\"): first.page == second.page raises SEContradictionCandidateSamePage.\n    def with_status(self, status: ContradictionStatus) -> ContradictionCandidate: a new validated candidate with that status, the rest unchanged.\n  hscaffold/model/module/spec/contradiction/candidate/exception/contradiction_candidate_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.candidate.exception:\n    SEInvalidContradictionCandidateException(SEInvalidModelException)\n    SEContradictionCandidateInvalidFirst, SEContradictionCandidateInvalidSecond, SEContradictionCandidateInvalidSharedIds, SEContradictionCandidateInvalidStatus, SEContradictionCandidateSamePage: each subclasses the base.\n\n5. hscaffold/model/module/spec/contradiction/vocabulary/vocabulary.py\n  class ContradictionVocabulary(BaseModel)\n    units: Dict[str, List[str]]: canonical unit key to its spellings, such as \"second\": [\"s\", \"sec\", \"second\", \"seconds\"].\n    limits: Dict[str, List[str]]: limit key to its spellings, such as \"at-most\": [\"at most\", \"under\"].\n    modals: Dict[str, List[str]]: modal key to its spellings, such as \"must-not\": [\"must not\", \"never\"].\n    Each field:\n      - a mapping with at least one entry;\n      - each key kebab-case (lower-case letters, digits, single hyphens);\n      - each list non-empty, of stripped, non-empty, one-line spellings, stored lower-cased;\n      - a spelling under two keys of the same mapping is refused.\n      Errors: SEContradictionVocabularyInvalidUnits, SEContradictionVocabularyInvalidLimits, SEContradictionVocabularyInvalidModals.\n  hscaffold/model/module/spec/contradiction/vocabulary/exception/contradiction_vocabulary_exceptions.py, re-exported by hscaffold.model.module.spec.contradiction.vocabulary.exception:\n    SEInvalidContradictionVocabularyException(SEInvalidModelException)\n    SEContradictionVocabularyInvalidLimits, SEContradictionVocabularyInvalidModals, SEContradictionVocabularyInvalidUnits: each subclasses the base.\n\nThe models import only hscaffold.model and hscaffold.core.exception, and never log.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "Notices of a semantic check gathered by the clarification flow",
    "agent": "implementer",
    "depends_on": [
      "K07"
    ],
    "files": [
      "src/hscaffold/module/spec/check/semantic/semantic.py",
      "src/hscaffold/module/spec/clarification/clarification.py",
      "src/hscaffold/module/spec/contradiction/__init__.py"
    ],
    "brief": "Let a semantic check leave warnings that `spec check` reports, without changing its behaviour. Also create the empty package marker `src/hscaffold/module/spec/contradiction/__init__.py`, which the other contradiction tasks build in. The tests of K07 must pass, and every existing test of tests/module/spec/check and tests/module/spec/clarification must still pass.\n\nApplies:\n- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md): A2 \"a warning says so\" and E1 \"a warning names them\".\n- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md): no refusal, no rewrite and no change of the exit code.\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nWhat to change:\n- SemanticCheck.__init__ sets `self.notices: List[str] = []`, listed under Attributes.\n- `SpecClarification._gather` appends each notice of a check that returned to `self.notices`, and logs at WARNING its length, never its text.\n\nKeep every signature, and keep the broad `except Exception` as it is. The package `__init__.py` is empty. Follow AGENT.md: Logging, docstrings and banners.\n\nInterface (the tests and the code meet on it): hscaffold/module/spec/check/semantic/semantic.py (changed)\n  class SemanticCheck(ABC)\n    NAME: ClassVar[ClarificationCheck]\n    def __init__(self, logger: Optional[Logger] = None) -> None: sets self.logger and self.notices: List[str] = [], the warnings of the check's last run, one line each, listed under Attributes.\n    def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding] (abstract, unchanged)\n\nhscaffold/module/spec/clarification/clarification.py (changed)\n  class SpecClarification: signatures unchanged.\n    __init__(root: Path, tree: SpecTree, console: Optional[TerminalConsole] = None, record: Optional[ClarificationRecord] = None, logger=None)\n    raise_all(checks: Sequence[SemanticCheck], config: HarnessConfig, asking: bool = True) -> List[ClarificationQuestion]\n    settle(questions: Sequence[ClarificationQuestion], failure_count: int, code: ExitCode) -> List[ClarificationQuestion]\n    notices: List[str]\n  _gather(checks, config):\n    - after a check returns its findings, each string of check.notices is logged at WARNING (its length, never its text) and appended to self.notices, in order;\n    - a check that raises still gives its existing \"The <name> check stopped with <Error> and was skipped.\" notice.\n  settle prints self.notices through report.write_notice as before. Nothing changes the exit code.",
    "done_when": "`uv run pytest tests/module/spec/check tests/module/spec/clarification -n 2`, `uv run pytest tests/convention -n 2`, and `uv run ruff check` and `uv run mypy` on src/hscaffold/module/spec pass.",
    "interface": "hscaffold/module/spec/check/semantic/semantic.py (changed)\n  class SemanticCheck(ABC)\n    NAME: ClassVar[ClarificationCheck]\n    def __init__(self, logger: Optional[Logger] = None) -> None: sets self.logger and self.notices: List[str] = [], the warnings of the check's last run, one line each, listed under Attributes.\n    def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding] (abstract, unchanged)\n\nhscaffold/module/spec/clarification/clarification.py (changed)\n  class SpecClarification: signatures unchanged.\n    __init__(root: Path, tree: SpecTree, console: Optional[TerminalConsole] = None, record: Optional[ClarificationRecord] = None, logger=None)\n    raise_all(checks: Sequence[SemanticCheck], config: HarnessConfig, asking: bool = True) -> List[ClarificationQuestion]\n    settle(questions: Sequence[ClarificationQuestion], failure_count: int, code: ExitCode) -> List[ClarificationQuestion]\n    notices: List[str]\n  _gather(checks, config):\n    - after a check returns its findings, each string of check.notices is logged at WARNING (its length, never its text) and appended to self.notices, in order;\n    - a check that raises still gives its existing \"The <name> check stopped with <Error> and was skipped.\" notice.\n  settle prints self.notices through report.write_notice as before. Nothing changes the exit code.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "The value extraction and its vocabulary catalogue",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/spec/contradiction/value/__init__.py",
      "src/hscaffold/module/spec/contradiction/value/value.py",
      "src/hscaffold/conf/app.yaml"
    ],
    "brief": "Implement `StatementValues`, which reads the numbers with units, limits, modal verbs and enum values of one line and compares two lines' values, and add its vocabulary to conf/app.yaml. The tests of K02 must pass.\n\nApplies:\n- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md), step 4.\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), and TICKET.md's assumption: the most conservative extraction, so a number with no known unit gives nothing.\n- The layout of docs/specs/03-technical/repository-layout.md.\n\nconf/app.yaml:\n- Add one section `spec-contradiction` at the end, with kebab-case keys (D38).\n- units: at least second [s, sec, secs, second, seconds], millisecond [ms, millisecond, milliseconds], minute [min, mins, minute, minutes], hour [h, hour, hours], day [day, days], percent [\"%\", percent], page [page, pages], line [line, lines], character [character, characters], file [file, files], byte [byte, bytes], kilobyte [kb, kilobyte, kilobytes], megabyte [mb, megabyte, megabytes].\n- limits: at-most [at most, no more than, up to, under, below, less than, within], at-least [at least, no less than, over, above, more than].\n- modals: must [must, shall], must-not [must not, shall not, never], should [should], should-not [should not], may [may], may-not [may not].\n- Only append this section, and leave the rest of the file unchanged.\n\nThe patterns are ClassVars. Build the regular expressions from the vocabulary once, in the constructor, so that one line costs one pass per kind: the 1,000-page budget of NFR-PERF-03 (docs/specs/05-non-functional/performance.md) depends on it. Log at DEBUG with lazy arguments, and never log a line's text. Follow AGENT.md: File shape, banners, docstrings, Logging and Typing.\n\nInterface (the tests and the code meet on it): hscaffold/module/spec/contradiction/value/value.py\nclass StatementValues\n  SECTION: ClassVar[str] = \"spec-contradiction\"\n  NUMBER: ClassVar[str]: the pattern of a number: digits, optional \",\" groups of three digits, optional \".\" and decimals; never preceded by a letter, digit, \"_\", \"-\" or \".\".\n  ENUM: ClassVar[str]: the pattern of a code span holding one kebab-case lower-case token, `([a-z0-9]+(?:-[a-z0-9]+)*)` between backticks.\n  def __init__(self, vocabulary: Optional[ContradictionVocabulary] = None, logger: Optional[Logger] = None) -> None\n    When vocabulary is None: ContradictionVocabulary.model_validate(AppConfigFile().section(SECTION)), with AppConfigFile from hscaffold.core.config.app.file.\n  def of_line(self, text: str) -> List[StatementValue]\n  def differences(self, first: Sequence[StatementValue], second: Sequence[StatementValue]) -> List[Tuple[StatementValue, StatementValue]]\n\nRules of of_line. Spellings match case-insensitively, as whole words, the longest spelling first:\n- LIMIT: a limit spelling, whitespace, then a number and a unit spelling. Gives kind LIMIT, unit = the unit key, value = \"<limit key> <number>\" (the number with \",\" removed), span = the text from the limit spelling to the end of the unit. The number inside is not reported again as NUMBER.\n- NUMBER: a number, optional whitespace, then a unit spelling followed by no letter or digit. Gives kind NUMBER, unit = the unit key, value = the number with \",\" removed, span = the matched text. A number with no known unit gives no value.\n- MODAL: a modal spelling. Gives kind MODAL, unit None, value = the modal key, span = the matched text (\"must not\" wins over \"must\").\n- ENUM: an ENUM code span. Gives kind ENUM, unit None, value = the token, span = the code span with its backticks.\n- Values come in the order of their start in the line, and an empty line gives none.\n\ndifferences:\n- Groups each side by StatementValue.key.\n- For each key on both sides whose sets of `value` differ, gives one pair: the first value of that key in first, and the first value of that key in second.\n- Pairs are in the order the keys first appear in first, and the list is empty when nothing differs.\n\nModels used, from hscaffold.model.module.spec.contradiction:\n- enums.ContradictionValueKind (ENUM \"enum\", LIMIT \"limit\", MODAL \"modal\", NUMBER \"number\").\n- value.value.StatementValue(kind: ContradictionValueKind, unit: Optional[str] = None, value: str, span: str; property key -> (kind.value, unit or \"\")).\n- vocabulary.vocabulary.ContradictionVocabulary(units: Dict[str, List[str]], limits: Dict[str, List[str]], modals: Dict[str, List[str]]; keys kebab-case, spellings lower-cased).\n\nconf/app.yaml holds the section spec-contradiction with the keys units, limits and modals, shaped as ContradictionVocabulary.",
    "done_when": "`uv run pytest tests/module/spec/contradiction/value -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/contradiction/value` and `uv run mypy src/hscaffold/module/spec/contradiction/value` pass.",
    "interface": "hscaffold/module/spec/contradiction/value/value.py\nclass StatementValues\n  SECTION: ClassVar[str] = \"spec-contradiction\"\n  NUMBER: ClassVar[str]: the pattern of a number: digits, optional \",\" groups of three digits, optional \".\" and decimals; never preceded by a letter, digit, \"_\", \"-\" or \".\".\n  ENUM: ClassVar[str]: the pattern of a code span holding one kebab-case lower-case token, `([a-z0-9]+(?:-[a-z0-9]+)*)` between backticks.\n  def __init__(self, vocabulary: Optional[ContradictionVocabulary] = None, logger: Optional[Logger] = None) -> None\n    When vocabulary is None: ContradictionVocabulary.model_validate(AppConfigFile().section(SECTION)), with AppConfigFile from hscaffold.core.config.app.file.\n  def of_line(self, text: str) -> List[StatementValue]\n  def differences(self, first: Sequence[StatementValue], second: Sequence[StatementValue]) -> List[Tuple[StatementValue, StatementValue]]\n\nRules of of_line. Spellings match case-insensitively, as whole words, the longest spelling first:\n- LIMIT: a limit spelling, whitespace, then a number and a unit spelling. Gives kind LIMIT, unit = the unit key, value = \"<limit key> <number>\" (the number with \",\" removed), span = the text from the limit spelling to the end of the unit. The number inside is not reported again as NUMBER.\n- NUMBER: a number, optional whitespace, then a unit spelling followed by no letter or digit. Gives kind NUMBER, unit = the unit key, value = the number with \",\" removed, span = the matched text. A number with no known unit gives no value.\n- MODAL: a modal spelling. Gives kind MODAL, unit None, value = the modal key, span = the matched text (\"must not\" wins over \"must\").\n- ENUM: an ENUM code span. Gives kind ENUM, unit None, value = the token, span = the code span with its backticks.\n- Values come in the order of their start in the line, and an empty line gives none.\n\ndifferences:\n- Groups each side by StatementValue.key.\n- For each key on both sides whose sets of `value` differ, gives one pair: the first value of that key in first, and the first value of that key in second.\n- Pairs are in the order the keys first appear in first, and the list is empty when nothing differs.\n\nModels used, from hscaffold.model.module.spec.contradiction:\n- enums.ContradictionValueKind (ENUM \"enum\", LIMIT \"limit\", MODAL \"modal\", NUMBER \"number\").\n- value.value.StatementValue(kind: ContradictionValueKind, unit: Optional[str] = None, value: str, span: str; property key -> (kind.value, unit or \"\")).\n- vocabulary.vocabulary.ContradictionVocabulary(units: Dict[str, List[str]], limits: Dict[str, List[str]], modals: Dict[str, List[str]]; keys kebab-case, spellings lower-cased).\n\nconf/app.yaml holds the section spec-contradiction with the keys units, limits and modals, shaped as ContradictionVocabulary.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "The confirming agent and the contradiction errors",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/spec/contradiction/agent/__init__.py",
      "src/hscaffold/module/spec/contradiction/agent/agent.py",
      "src/hscaffold/module/spec/contradiction/exception/__init__.py",
      "src/hscaffold/module/spec/contradiction/exception/contradiction_errors.py"
    ],
    "brief": "Implement `ContradictionAgent`, which asks one agent of the AI coding tool whether two statements contradict, and the error family `SEContradictionError`. The tests of K04 must pass.\n\nApplies:\n- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md): step 5, A2, E2, the AI involvement section, and the agent seeing only the two statements.\n- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md): the agent never decides which holds.\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nModel it on `HeadlessProposalAgent` (src/hscaffold/module/setup/interview/facilitation/agent/headless/headless.py): an AgentRunFactory run, a request with no tool, and failures logged by error type only. The PROMPT is a ClassVar. Never log the prompt, a statement or the output. Messages follow the exception-and-log-messages skill. Follow AGENT.md: Exceptions (a grouped `contradiction_errors.py`, re-exported in a sorted `__all__`), Logging, async methods after sync ones in each banner section, and docstrings.\n\nInterface (the tests and the code meet on it): hscaffold/module/spec/contradiction/exception/contradiction_errors.py, re-exported by hscaffold.module.spec.contradiction.exception in a sorted __all__:\n  class SEContradictionError(SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SEContradictionAgentFailed(SEContradictionError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  Both are built as (cause: str, action: str). SEError is in hscaffold.core.exception, and ExitCode in hscaffold.core.exception.enums.\n\nhscaffold/module/spec/contradiction/agent/agent.py\nclass ContradictionAgent\n  TASK_ID: ClassVar[str] = \"contradiction-{number}\"\n  TIER: ClassVar[AgentTier] = AgentTier.LIGHT\n  TIMEOUT_S: ClassVar[int] = 300\n  ANSWER_KEY: ClassVar[str] = \"contradiction\"\n  PROMPT: ClassVar[str]: the brief, with the placeholders {first} and {second} only. It asks whether the two statements contradict, asks for one JSON object {\"contradiction\": bool, \"reason\": str} and nothing else, and says never to decide which statement holds.\n  def __init__(self, adapter: AiToolAdapter, worktree: Path, logger: Optional[Logger] = None) -> None\n  def request(self, candidate: ContradictionCandidate, number: int) -> AgentRequest\n    AgentRequest(task_id=TASK_ID.format(number=number), tier=TIER, prompt=PROMPT.format(first=candidate.first.text, second=candidate.second.text), tools=[], worktree=str(worktree), timeout_s=TIMEOUT_S)\n  async def review(self, candidate: ContradictionCandidate, number: int) -> ContradictionCandidate\n    - Runs run = AgentRunFactory(adapter, self.request(candidate, number)).create(), then await run.execute().\n    - Returns candidate.with_status(ContradictionStatus.CONFIRMED) when run.result.output.result[ANSWER_KEY] is True, and candidate.with_status(ContradictionStatus.CLEARED) when it is False.\n    - Raises SEContradictionAgentFailed, logged at ERROR first and raised `from error` where there is a cause, when:\n      - the run raises SEAgentRunError (hscaffold.engine.orchestrator.run.agent.exception: unavailable, timeout, unreadable output);\n      - run.result is None, or its status is not AgentStatus.DONE;\n      - output.result is None, or its ANSWER_KEY is missing or not a bool (an answer outside the brief).\n    - Never logs the prompt, the statements or the output.\n\nUsed:\n- hscaffold.extension.adapter.ai.tool.AiToolAdapter.\n- hscaffold.engine.orchestrator.run.agent.factory.factory.AgentRunFactory(adapter, request).create() -> AgentRun, whose result is Optional[AgentResult] (status: AgentStatus, output: AgentOutput(text, result: Optional[Dict[str, JsonValue]])).\n- hscaffold.model.extension.adapter.ai.run.enums: AgentTier (STRONG, MID, LIGHT \"light\"), AgentStatus (DONE, BLOCKED, FAILED).\n- hscaffold.model.extension.adapter.ai.run.request.request.AgentRequest.\n- hscaffold.model.module.spec.contradiction:\n  - candidate.candidate.ContradictionCandidate(first: ContradictionStatement, second: ContradictionStatement, shared_ids: List[str] of at least 2, status: ContradictionStatus = POSSIBLE; with_status(status) -> ContradictionCandidate);\n  - statement.statement.ContradictionStatement(page: str, line: int >= 1, text: str, ids: List[str], values: List[StatementValue] = []);\n  - enums.ContradictionStatus (CLEARED \"cleared\", CONFIRMED \"confirmed\", POSSIBLE \"possible\").",
    "done_when": "`uv run pytest tests/module/spec/contradiction/agent tests/module/spec/contradiction/exception -n 2`, `uv run pytest tests/convention -n 2`, and `uv run ruff check` and `uv run mypy` on src/hscaffold/module/spec/contradiction/agent and src/hscaffold/module/spec/contradiction/exception pass.",
    "interface": "hscaffold/module/spec/contradiction/exception/contradiction_errors.py, re-exported by hscaffold.module.spec.contradiction.exception in a sorted __all__:\n  class SEContradictionError(SEError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  class SEContradictionAgentFailed(SEContradictionError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  Both are built as (cause: str, action: str). SEError is in hscaffold.core.exception, and ExitCode in hscaffold.core.exception.enums.\n\nhscaffold/module/spec/contradiction/agent/agent.py\nclass ContradictionAgent\n  TASK_ID: ClassVar[str] = \"contradiction-{number}\"\n  TIER: ClassVar[AgentTier] = AgentTier.LIGHT\n  TIMEOUT_S: ClassVar[int] = 300\n  ANSWER_KEY: ClassVar[str] = \"contradiction\"\n  PROMPT: ClassVar[str]: the brief, with the placeholders {first} and {second} only. It asks whether the two statements contradict, asks for one JSON object {\"contradiction\": bool, \"reason\": str} and nothing else, and says never to decide which statement holds.\n  def __init__(self, adapter: AiToolAdapter, worktree: Path, logger: Optional[Logger] = None) -> None\n  def request(self, candidate: ContradictionCandidate, number: int) -> AgentRequest\n    AgentRequest(task_id=TASK_ID.format(number=number), tier=TIER, prompt=PROMPT.format(first=candidate.first.text, second=candidate.second.text), tools=[], worktree=str(worktree), timeout_s=TIMEOUT_S)\n  async def review(self, candidate: ContradictionCandidate, number: int) -> ContradictionCandidate\n    - Runs run = AgentRunFactory(adapter, self.request(candidate, number)).create(), then await run.execute().\n    - Returns candidate.with_status(ContradictionStatus.CONFIRMED) when run.result.output.result[ANSWER_KEY] is True, and candidate.with_status(ContradictionStatus.CLEARED) when it is False.\n    - Raises SEContradictionAgentFailed, logged at ERROR first and raised `from error` where there is a cause, when:\n      - the run raises SEAgentRunError (hscaffold.engine.orchestrator.run.agent.exception: unavailable, timeout, unreadable output);\n      - run.result is None, or its status is not AgentStatus.DONE;\n      - output.result is None, or its ANSWER_KEY is missing or not a bool (an answer outside the brief).\n    - Never logs the prompt, the statements or the output.\n\nUsed:\n- hscaffold.extension.adapter.ai.tool.AiToolAdapter.\n- hscaffold.engine.orchestrator.run.agent.factory.factory.AgentRunFactory(adapter, request).create() -> AgentRun, whose result is Optional[AgentResult] (status: AgentStatus, output: AgentOutput(text, result: Optional[Dict[str, JsonValue]])).\n- hscaffold.model.extension.adapter.ai.run.enums: AgentTier (STRONG, MID, LIGHT \"light\"), AgentStatus (DONE, BLOCKED, FAILED).\n- hscaffold.model.extension.adapter.ai.run.request.request.AgentRequest.\n- hscaffold.model.module.spec.contradiction:\n  - candidate.candidate.ContradictionCandidate(first: ContradictionStatement, second: ContradictionStatement, shared_ids: List[str] of at least 2, status: ContradictionStatus = POSSIBLE; with_status(status) -> ContradictionCandidate);\n  - statement.statement.ContradictionStatement(page: str, line: int >= 1, text: str, ids: List[str], values: List[StatementValue] = []);\n  - enums.ContradictionStatus (CLEARED \"cleared\", CONFIRMED \"confirmed\", POSSIBLE \"possible\").",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "The ID graph pairing of pages and lines",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K08",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/spec/contradiction/pair/__init__.py",
      "src/hscaffold/module/spec/contradiction/pair/pair.py"
    ],
    "brief": "Implement `CitingPairs`: from the ID graph, the pages that cite at least two of the same IDs, and among them the pairs of lines whose values differ. The tests of K03 must pass.\n\nApplies:\n- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md), steps 2 to 4, and its note that the cost grows with the pages that share IDs, not with the square of the corpus.\n- NFR-PERF-03 (docs/specs/05-non-functional/performance.md): 1,000 pages in under 10 seconds without an agent. Index ID to pages, compute each document's citations once, and compare only lines that cite at least two shared IDs.\n- TICKET.md's assumption: a candidate only when a value differs next to two shared IDs, on the same line.\n- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md): read only, write nothing.\n\nFollow AGENT.md: File shape, banners, docstrings, Logging (DEBUG counts, never a page's text) and Typing.\n\nInterface (the tests and the code meet on it): hscaffold/module/spec/contradiction/pair/pair.py\nclass CitingPairs\n  SHARED_IDS_MIN: ClassVar[int] = 2\n  def __init__(self, tree: SpecTree, values: Optional[StatementValues] = None, logger: Optional[Logger] = None) -> None\n    When values is None, a StatementValues() built with no argument.\n  def citations(self, document: SpecDocument) -> Dict[int, List[str]]\n    Maps each line (from 1) to the sorted, unique IDs cited on it outside code and comments: document.matches(tree.citation_pattern()). Lines citing none are absent.\n  def pairs(self, documents: Sequence[SpecDocument]) -> List[Tuple[SpecDocument, SpecDocument, List[str]]]\n    Every two different documents that cite at least SHARED_IDS_MIN same IDs.\n    - The first of a pair is the one whose relative path sorts first, and the shared IDs are sorted.\n    - The pairs are found through an index of ID to pages, never by comparing every pair of the corpus.\n    - The pairs are sorted by the two relative paths.\n  def candidates(self, documents: Sequence[SpecDocument]) -> List[ContradictionCandidate]\n    For each pair (a, b, shared), and each line la of a and lb of b:\n    - common = sorted(set(ids of la) & set(ids of lb) & set(shared)).\n    - When common holds at least SHARED_IDS_MIN IDs, the values of both lines are read with StatementValues.of_line(document.lines[line - 1]).\n    - When StatementValues.differences(values of la, values of lb) is non-empty, one candidate is kept:\n      ContradictionCandidate(\n        first=ContradictionStatement(page=a.relative, line=la, text=a.lines[la - 1].strip(), ids=ids of la, values=values of la),\n        second=ContradictionStatement(page=b.relative, line=lb, text=b.lines[lb - 1].strip(), ids=ids of lb, values=values of lb),\n        shared_ids=common,\n        status=ContradictionStatus.POSSIBLE)\n    The candidates are sorted by (first.page, first.line, second.page, second.line).\n\nUsed:\n- hscaffold.module.spec.tree.tree.SpecTree (citation_pattern() -> str, pages() -> List[SpecDocument]).\n- hscaffold.module.spec.tree.document.document.SpecDocument (relative: str, lines: List[str], matches(pattern) -> List[Tuple[int, str]]).\n- hscaffold.module.spec.contradiction.value.value.StatementValues:\n  - __init__(vocabulary: Optional[ContradictionVocabulary] = None, logger=None);\n  - of_line(text: str) -> List[StatementValue];\n  - differences(first, second) -> List[Tuple[StatementValue, StatementValue]]: one pair per key (kind, unit) on both sides whose sets of values differ.\n- Models of hscaffold.model.module.spec.contradiction:\n  - ContradictionCandidate(first, second, shared_ids: List[str] of at least 2, status: ContradictionStatus = POSSIBLE) in candidate.candidate;\n  - ContradictionStatement(page: str, line: int >= 1, text: str, ids: List[str], values: List[StatementValue] = []) in statement.statement;\n  - StatementValue(kind, unit, value, span) in value.value;\n  - ContradictionVocabulary(units, limits, modals: Dict[str, List[str]]) in vocabulary.vocabulary;\n  - enums.ContradictionStatus (CLEARED \"cleared\", CONFIRMED \"confirmed\", POSSIBLE \"possible\").",
    "done_when": "`uv run pytest tests/module/spec/contradiction/pair -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/contradiction/pair` and `uv run mypy src/hscaffold/module/spec/contradiction/pair` pass.",
    "interface": "hscaffold/module/spec/contradiction/pair/pair.py\nclass CitingPairs\n  SHARED_IDS_MIN: ClassVar[int] = 2\n  def __init__(self, tree: SpecTree, values: Optional[StatementValues] = None, logger: Optional[Logger] = None) -> None\n    When values is None, a StatementValues() built with no argument.\n  def citations(self, document: SpecDocument) -> Dict[int, List[str]]\n    Maps each line (from 1) to the sorted, unique IDs cited on it outside code and comments: document.matches(tree.citation_pattern()). Lines citing none are absent.\n  def pairs(self, documents: Sequence[SpecDocument]) -> List[Tuple[SpecDocument, SpecDocument, List[str]]]\n    Every two different documents that cite at least SHARED_IDS_MIN same IDs.\n    - The first of a pair is the one whose relative path sorts first, and the shared IDs are sorted.\n    - The pairs are found through an index of ID to pages, never by comparing every pair of the corpus.\n    - The pairs are sorted by the two relative paths.\n  def candidates(self, documents: Sequence[SpecDocument]) -> List[ContradictionCandidate]\n    For each pair (a, b, shared), and each line la of a and lb of b:\n    - common = sorted(set(ids of la) & set(ids of lb) & set(shared)).\n    - When common holds at least SHARED_IDS_MIN IDs, the values of both lines are read with StatementValues.of_line(document.lines[line - 1]).\n    - When StatementValues.differences(values of la, values of lb) is non-empty, one candidate is kept:\n      ContradictionCandidate(\n        first=ContradictionStatement(page=a.relative, line=la, text=a.lines[la - 1].strip(), ids=ids of la, values=values of la),\n        second=ContradictionStatement(page=b.relative, line=lb, text=b.lines[lb - 1].strip(), ids=ids of lb, values=values of lb),\n        shared_ids=common,\n        status=ContradictionStatus.POSSIBLE)\n    The candidates are sorted by (first.page, first.line, second.page, second.line).\n\nUsed:\n- hscaffold.module.spec.tree.tree.SpecTree (citation_pattern() -> str, pages() -> List[SpecDocument]).\n- hscaffold.module.spec.tree.document.document.SpecDocument (relative: str, lines: List[str], matches(pattern) -> List[Tuple[int, str]]).\n- hscaffold.module.spec.contradiction.value.value.StatementValues:\n  - __init__(vocabulary: Optional[ContradictionVocabulary] = None, logger=None);\n  - of_line(text: str) -> List[StatementValue];\n  - differences(first, second) -> List[Tuple[StatementValue, StatementValue]]: one pair per key (kind, unit) on both sides whose sets of values differ.\n- Models of hscaffold.model.module.spec.contradiction:\n  - ContradictionCandidate(first, second, shared_ids: List[str] of at least 2, status: ContradictionStatus = POSSIBLE) in candidate.candidate;\n  - ContradictionStatement(page: str, line: int >= 1, text: str, ids: List[str], values: List[StatementValue] = []) in statement.statement;\n  - StatementValue(kind, unit, value, span) in value.value;\n  - ContradictionVocabulary(units, limits, modals: Dict[str, List[str]]) in vocabulary.vocabulary;\n  - enums.ContradictionStatus (CLEARED \"cleared\", CONFIRMED \"confirmed\", POSSIBLE \"possible\").",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "The contradiction check: candidates, confirmation and questions",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09",
      "K10",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/spec/contradiction/contradiction.py"
    ],
    "brief": "Implement `ContradictionCheck`, the semantic check of UC-F4-09. It skips the pages whose IDs check fails, finds the candidates through `CitingPairs`, has them confirmed or cleared by `ContradictionAgent` when an AI coding tool is set up, and turns each remaining one into a clarification finding with its four options. The tests of K05 must pass.\n\nApplies:\n- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md): main flow, A2, E1 and E2.\n- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md).\n- E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md): at least two options, the recommended one first.\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nThe adapter is found as `TicketAgent.adapter_for` does (src/hscaffold/module/ticket/agent/agent.py). The sync `confirm` runs one `asyncio.run` over an async helper, declared after the sync helpers. The check calls super().__init__() without a logger and stores its own. It never writes a file, and logs counts only (never a statement). Follow AGENT.md: File shape, banners, Logging, Messages and docstrings.\n\nInterface (the tests and the code meet on it): hscaffold/module/spec/check/semantic/semantic.py (changed)\n  SemanticCheck.__init__(self, logger: Optional[Logger] = None) also sets self.notices: List[str] = []: the warnings of its last run, one line each.\n\nhscaffold/module/spec/contradiction/contradiction.py\nclass ContradictionCheck(SemanticCheck)\n  NAME: ClassVar[ClarificationCheck] = ClarificationCheck.CONTRADICTION\n  FINDING: ClassVar[str] = '{status} contradiction on {ids}: {first_page} line {first_line} says \"{first_text}\", {second_page} line {second_line} says \"{second_text}\".'\n  FIRST_LABEL: ClassVar[str] = \"The first page holds: {page}\"\n  SECOND_LABEL: ClassVar[str] = \"The second page holds: {page}\"\n  BOTH_LABEL: ClassVar[str] = \"Both hold, for different cases\"\n  NEITHER_LABEL: ClassVar[str] = \"Neither: I will write a new value\"\n  SKIPPED_NOTICE: ClassVar[str] = \"The contradiction search skipped {count} pages whose IDs check fails: {pages}.\"\n  UNCONFIRMED_NOTICE: ClassVar[str] = \"The agent could not confirm {count} contradiction candidates, kept as possible.\"\n  def __init__(self, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, values: Optional[StatementValues] = None, logger: Optional[Logger] = None) -> None\n    Calls super().__init__() without a logger and stores its own logger. lookup defaults to AdapterLookup().\n  def candidates(self, tree: SpecTree) -> List[ContradictionCandidate]\n    - Runs SpecIdCheck().check(tree) and leaves out every page (by relative path) with a finding.\n    - When any page is left out, appends SKIPPED_NOTICE to self.notices, with count and the sorted relative paths joined by \", \".\n    - Returns CitingPairs(tree, values).candidates(the other pages of tree.pages()).\n  def adapter_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]\n    The adapter given; else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT); None when that list is empty. Raises what the lookup raises.\n  def confirm(self, tree: SpecTree, config: HarnessConfig, candidates: Sequence[ContradictionCandidate]) -> List[ContradictionCandidate]\n    - No candidates: []. No adapter (adapter_for gives None): the candidates unchanged, all POSSIBLE, and no notice.\n    - Otherwise each candidate, numbered from 1, goes to ContradictionAgent(adapter, tree.folder).review(candidate, number), in one asyncio.run of an async helper, in order.\n    - SEContradictionAgentFailed keeps that candidate POSSIBLE. An SEError raised by adapter_for keeps all of them POSSIBLE.\n    - CLEARED candidates are dropped, and CONFIRMED ones kept.\n    - When at least one was kept POSSIBLE because of a failure, appends one UNCONFIRMED_NOTICE with that count.\n  def finding(self, tree: SpecTree, candidate: ContradictionCandidate) -> ClarificationFinding\n    - Built with self._clarification(document of candidate.first.page, candidate.first.line, FINDING filled in, options).\n    - In FINDING, status is \"Possible\" for POSSIBLE and \"Confirmed\" for CONFIRMED, ids is \", \".join(shared_ids), and the texts are the statements' texts.\n    - The options, in this order, the recommended one first:\n      1. ClarificationOption(label=FIRST_LABEL with first.page, edit=ClarificationEdit(page=second.page, line=second.line, before=the second page's line exactly as in its document.lines, after=that line with the span of each differing value of the second replaced by the span of the first's)). The edit is given only when each such span occurs exactly once in that line, else edit=None.\n      2. SECOND_LABEL with second.page, the mirror edit on the first page.\n      3. BOTH_LABEL, with no edit.\n      4. NEITHER_LABEL, with free=True.\n  def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]\n    Resets self.notices to [], then candidates, then confirm, then one finding per kept candidate, in candidate order. It writes no file and changes no page.\n\nhscaffold/module/spec/contradiction/agent/agent.py\n  class ContradictionAgent: __init__(adapter: AiToolAdapter, worktree: Path, logger=None).\n    - request(candidate, number) -> AgentRequest: task id \"contradiction-{number}\", tier LIGHT, no tools, a prompt holding only the two statements' texts.\n    - async review(candidate, number) -> ContradictionCandidate: CONFIRMED for {\"contradiction\": true}, CLEARED for false.\n    - Raises SEContradictionAgentFailed when the run fails or does not end DONE, or the answer is outside the brief.\nhscaffold.module.spec.contradiction.exception: SEContradictionError(SEError), SEContradictionAgentFailed(SEContradictionError), both (cause, action).\nhscaffold/module/spec/contradiction/pair/pair.py\n  class CitingPairs(tree: SpecTree, values: Optional[StatementValues] = None, logger=None).\n    - candidates(documents) -> List[ContradictionCandidate]: one per pair of lines of two pages that both cite at least two of the IDs the pages share and whose values differ, status POSSIBLE, sorted by first page, first line, second page and second line.\nhscaffold/module/spec/contradiction/value/value.py\n  class StatementValues(vocabulary: Optional[ContradictionVocabulary] = None, logger=None).\n    - of_line(text) -> List[StatementValue].\n    - differences(first, second) -> List[Tuple[StatementValue, StatementValue]].\n    - Reads the section spec-contradiction of conf/app.yaml by default.\nModels of hscaffold.model.module.spec.contradiction:\n  - enums.ContradictionStatus (CLEARED, CONFIRMED, POSSIBLE) and enums.ContradictionValueKind (ENUM, LIMIT, MODAL, NUMBER);\n  - value.value.StatementValue(kind, unit, value, span);\n  - statement.statement.ContradictionStatement(page, line, text, ids, values);\n  - candidate.candidate.ContradictionCandidate(first, second, shared_ids, status = POSSIBLE; with_status(status));\n  - vocabulary.vocabulary.ContradictionVocabulary(units, limits, modals).\nUsed from T3.32 and before:\n  - ClarificationFinding, ClarificationOption(label, reason=None, edit=None, free=False), ClarificationEdit(page, line, before, after);\n  - ClarificationCheck.CONTRADICTION;\n  - SpecClarification(root, tree, console=None, record=None).raise_all(checks, config, asking=True);\n  - ClarificationRecord(root, run=None).write(questions);\n  - ClarificationQuestion.answered(answer, answered_at, applied=False);\n  - SpecIdCheck().check(tree) -> List[SpecFinding] (page, line, check, message);\n  - AdapterLookup (hscaffold.extension.adapter.lookup.lookup).ai_tools(config, scope, chosen) -> List[AiToolAdapter].",
    "done_when": "`uv run pytest tests/module/spec/contradiction -n 2` (all but the search folder, which K14 completes), `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/spec/contradiction` and `uv run mypy src/hscaffold/module/spec/contradiction` pass.",
    "interface": "hscaffold/module/spec/check/semantic/semantic.py (changed)\n  SemanticCheck.__init__(self, logger: Optional[Logger] = None) also sets self.notices: List[str] = []: the warnings of its last run, one line each.\n\nhscaffold/module/spec/contradiction/contradiction.py\nclass ContradictionCheck(SemanticCheck)\n  NAME: ClassVar[ClarificationCheck] = ClarificationCheck.CONTRADICTION\n  FINDING: ClassVar[str] = '{status} contradiction on {ids}: {first_page} line {first_line} says \"{first_text}\", {second_page} line {second_line} says \"{second_text}\".'\n  FIRST_LABEL: ClassVar[str] = \"The first page holds: {page}\"\n  SECOND_LABEL: ClassVar[str] = \"The second page holds: {page}\"\n  BOTH_LABEL: ClassVar[str] = \"Both hold, for different cases\"\n  NEITHER_LABEL: ClassVar[str] = \"Neither: I will write a new value\"\n  SKIPPED_NOTICE: ClassVar[str] = \"The contradiction search skipped {count} pages whose IDs check fails: {pages}.\"\n  UNCONFIRMED_NOTICE: ClassVar[str] = \"The agent could not confirm {count} contradiction candidates, kept as possible.\"\n  def __init__(self, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, values: Optional[StatementValues] = None, logger: Optional[Logger] = None) -> None\n    Calls super().__init__() without a logger and stores its own logger. lookup defaults to AdapterLookup().\n  def candidates(self, tree: SpecTree) -> List[ContradictionCandidate]\n    - Runs SpecIdCheck().check(tree) and leaves out every page (by relative path) with a finding.\n    - When any page is left out, appends SKIPPED_NOTICE to self.notices, with count and the sorted relative paths joined by \", \".\n    - Returns CitingPairs(tree, values).candidates(the other pages of tree.pages()).\n  def adapter_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]\n    The adapter given; else the first of lookup.ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT); None when that list is empty. Raises what the lookup raises.\n  def confirm(self, tree: SpecTree, config: HarnessConfig, candidates: Sequence[ContradictionCandidate]) -> List[ContradictionCandidate]\n    - No candidates: []. No adapter (adapter_for gives None): the candidates unchanged, all POSSIBLE, and no notice.\n    - Otherwise each candidate, numbered from 1, goes to ContradictionAgent(adapter, tree.folder).review(candidate, number), in one asyncio.run of an async helper, in order.\n    - SEContradictionAgentFailed keeps that candidate POSSIBLE. An SEError raised by adapter_for keeps all of them POSSIBLE.\n    - CLEARED candidates are dropped, and CONFIRMED ones kept.\n    - When at least one was kept POSSIBLE because of a failure, appends one UNCONFIRMED_NOTICE with that count.\n  def finding(self, tree: SpecTree, candidate: ContradictionCandidate) -> ClarificationFinding\n    - Built with self._clarification(document of candidate.first.page, candidate.first.line, FINDING filled in, options).\n    - In FINDING, status is \"Possible\" for POSSIBLE and \"Confirmed\" for CONFIRMED, ids is \", \".join(shared_ids), and the texts are the statements' texts.\n    - The options, in this order, the recommended one first:\n      1. ClarificationOption(label=FIRST_LABEL with first.page, edit=ClarificationEdit(page=second.page, line=second.line, before=the second page's line exactly as in its document.lines, after=that line with the span of each differing value of the second replaced by the span of the first's)). The edit is given only when each such span occurs exactly once in that line, else edit=None.\n      2. SECOND_LABEL with second.page, the mirror edit on the first page.\n      3. BOTH_LABEL, with no edit.\n      4. NEITHER_LABEL, with free=True.\n  def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]\n    Resets self.notices to [], then candidates, then confirm, then one finding per kept candidate, in candidate order. It writes no file and changes no page.\n\nhscaffold/module/spec/contradiction/agent/agent.py\n  class ContradictionAgent: __init__(adapter: AiToolAdapter, worktree: Path, logger=None).\n    - request(candidate, number) -> AgentRequest: task id \"contradiction-{number}\", tier LIGHT, no tools, a prompt holding only the two statements' texts.\n    - async review(candidate, number) -> ContradictionCandidate: CONFIRMED for {\"contradiction\": true}, CLEARED for false.\n    - Raises SEContradictionAgentFailed when the run fails or does not end DONE, or the answer is outside the brief.\nhscaffold.module.spec.contradiction.exception: SEContradictionError(SEError), SEContradictionAgentFailed(SEContradictionError), both (cause, action).\nhscaffold/module/spec/contradiction/pair/pair.py\n  class CitingPairs(tree: SpecTree, values: Optional[StatementValues] = None, logger=None).\n    - candidates(documents) -> List[ContradictionCandidate]: one per pair of lines of two pages that both cite at least two of the IDs the pages share and whose values differ, status POSSIBLE, sorted by first page, first line, second page and second line.\nhscaffold/module/spec/contradiction/value/value.py\n  class StatementValues(vocabulary: Optional[ContradictionVocabulary] = None, logger=None).\n    - of_line(text) -> List[StatementValue].\n    - differences(first, second) -> List[Tuple[StatementValue, StatementValue]].\n    - Reads the section spec-contradiction of conf/app.yaml by default.\nModels of hscaffold.model.module.spec.contradiction:\n  - enums.ContradictionStatus (CLEARED, CONFIRMED, POSSIBLE) and enums.ContradictionValueKind (ENUM, LIMIT, MODAL, NUMBER);\n  - value.value.StatementValue(kind, unit, value, span);\n  - statement.statement.ContradictionStatement(page, line, text, ids, values);\n  - candidate.candidate.ContradictionCandidate(first, second, shared_ids, status = POSSIBLE; with_status(status));\n  - vocabulary.vocabulary.ContradictionVocabulary(units, limits, modals).\nUsed from T3.32 and before:\n  - ClarificationFinding, ClarificationOption(label, reason=None, edit=None, free=False), ClarificationEdit(page, line, before, after);\n  - ClarificationCheck.CONTRADICTION;\n  - SpecClarification(root, tree, console=None, record=None).raise_all(checks, config, asking=True);\n  - ClarificationRecord(root, run=None).write(questions);\n  - ClarificationQuestion.answered(answer, answered_at, applied=False);\n  - SpecIdCheck().check(tree) -> List[SpecFinding] (page, line, check, message);\n  - AdapterLookup (hscaffold.extension.adapter.lookup.lookup).ai_tools(config, scope, chosen) -> List[AiToolAdapter].",
    "wave": 5
  },
  {
    "id": "K14",
    "title": "The search flow and the check in spec check",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/spec/contradiction/search/__init__.py",
      "src/hscaffold/module/spec/contradiction/search/search.py",
      "src/hscaffold/module/spec/check/check.py",
      "tests/module/spec/check/helpers.py",
      "tests/module/spec/check/test_check.py",
      "tests/module/spec/check/test_speed.py"
    ],
    "brief": "Implement `ContradictionSearch`, the module flow of `hscaffold spec contradictions` (Proposed), over the whole corpus. Also make `SpecCheck` run `ContradictionCheck` by default, so that the search is a finding of `hscaffold spec check` that never changes its exit code. The tests of K06 must pass, and so must every test of tests/module/spec and tests/command/spec. If an existing test breaks because of the new default, report it in blocked_by (TKT-19) and do not edit it.\n\nApplies:\n- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md): the trigger, A1 and the postconditions.\n- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n- NFR-PERF-03 (docs/specs/05-non-functional/performance.md).\n- The command layer holds no logic (docs/specs/03-technical/repository-layout.md).\n\nThe command class itself is not part of this ticket: src/hscaffold/command/spec/spec.py is held by T3.37. Model `read` on `SpecCheck.read` (without the progress tracker when not in TEXT) and `write_json` on `SpecCheck.write_json`. Update SpecCheck's docstrings for the new default. Follow AGENT.md: Logging, docstrings and banners.\n\nInterface (the tests and the code meet on it): hscaffold/module/spec/contradiction/search/search.py\nclass ContradictionSearch(SpecFlow)\n  COMMAND: ClassVar[str] = \"spec contradictions\"\n  MISSING_ACTION: ClassVar[str] = \"Run hscaffold spec init, or name another folder with --folder.\"\n  def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, check: Optional[ContradictionCheck] = None, logger: Optional[Logger] = None) -> None\n    check defaults to ContradictionCheck().\n  def read(self) -> SpecTree\n    Normalises the folder and adds every page of SpecTree(root / folder).paths().\n    Raises SESpecFolderInvalid, SESpecFolderMissing (when the folder does not exist) and SESpecPageUnreadable.\n  def write_json(self, questions: Sequence[ClarificationQuestion]) -> None\n    Writes one JSON object {\"questions\": [question.model_dump(mode=\"json\", by_alias=True), ...]} through the console, with sort_keys=True and indent=2.\n  def search(self) -> ExitCode\n    - config = self._spec_config(), then tree = self.read().\n    - questions = SpecClarification(root, tree, console).raise_all([check], config, asking=report_format is TEXT).\n    - In TEXT, settle(questions, 0, ExitCode.SUCCESS). In JSON, write_json(questions).\n    - Always returns ExitCode.SUCCESS once read, and writes no page.\n    - Raises SELifecycleConfigRefused, SESpecModuleOff, SESpecFolderInvalid, SESpecFolderMissing and SESpecPageUnreadable.\n\nhscaffold/module/spec/check/check.py (changed)\n  SpecCheck(roots, folder=None, console=None, report_format=SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger=None):\n    - checks=None now runs [ContradictionCheck()];\n    - checks=[] runs none;\n    - a given list runs as given.\n  check() -> ExitCode keeps its exit code from the structural findings alone.\n\nhscaffold/module/spec/contradiction/contradiction.py\n  class ContradictionCheck(SemanticCheck): __init__(adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, values: Optional[StatementValues] = None, logger=None).\n    - questions(tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]: one finding of check ClarificationCheck.CONTRADICTION per pair of lines of two pages that both cite at least two of the IDs the pages share and whose numbers, limits, modal verbs or enum values differ.\n    - With no AI tool, the finding text starts with \"Possible\".\n    - self.notices: List[str] holds the warnings of its last run.\n\nUsed:\n  - hscaffold.module.spec.flow.SpecFlow;\n  - hscaffold.model.module.lifecycle.root.roots.ScopeRoots;\n  - hscaffold.core.terminal.output.console.console.TerminalConsole;\n  - hscaffold.model.module.spec.check.enums.SpecReportFormat (TEXT, JSON);\n  - hscaffold.core.exception.enums.ExitCode (SUCCESS, FAILURE);\n  - hscaffold.module.spec.clarification.clarification.SpecClarification;\n  - hscaffold.module.spec.exception: SESpecFolderMissing, SESpecFolderInvalid, SESpecPageUnreadable, SESpecModuleOff.",
    "done_when": "`uv run pytest tests/module/spec -n 2`, `uv run pytest tests/command/spec -n 2`, `uv run pytest tests/convention -n 2`, and `uv run ruff check` and `uv run mypy` on src/hscaffold/module/spec pass.",
    "interface": "hscaffold/module/spec/contradiction/search/search.py\nclass ContradictionSearch(SpecFlow)\n  COMMAND: ClassVar[str] = \"spec contradictions\"\n  MISSING_ACTION: ClassVar[str] = \"Run hscaffold spec init, or name another folder with --folder.\"\n  def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, check: Optional[ContradictionCheck] = None, logger: Optional[Logger] = None) -> None\n    check defaults to ContradictionCheck().\n  def read(self) -> SpecTree\n    Normalises the folder and adds every page of SpecTree(root / folder).paths().\n    Raises SESpecFolderInvalid, SESpecFolderMissing (when the folder does not exist) and SESpecPageUnreadable.\n  def write_json(self, questions: Sequence[ClarificationQuestion]) -> None\n    Writes one JSON object {\"questions\": [question.model_dump(mode=\"json\", by_alias=True), ...]} through the console, with sort_keys=True and indent=2.\n  def search(self) -> ExitCode\n    - config = self._spec_config(), then tree = self.read().\n    - questions = SpecClarification(root, tree, console).raise_all([check], config, asking=report_format is TEXT).\n    - In TEXT, settle(questions, 0, ExitCode.SUCCESS). In JSON, write_json(questions).\n    - Always returns ExitCode.SUCCESS once read, and writes no page.\n    - Raises SELifecycleConfigRefused, SESpecModuleOff, SESpecFolderInvalid, SESpecFolderMissing and SESpecPageUnreadable.\n\nhscaffold/module/spec/check/check.py (changed)\n  SpecCheck(roots, folder=None, console=None, report_format=SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger=None):\n    - checks=None now runs [ContradictionCheck()];\n    - checks=[] runs none;\n    - a given list runs as given.\n  check() -> ExitCode keeps its exit code from the structural findings alone.\n\nhscaffold/module/spec/contradiction/contradiction.py\n  class ContradictionCheck(SemanticCheck): __init__(adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, values: Optional[StatementValues] = None, logger=None).\n    - questions(tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]: one finding of check ClarificationCheck.CONTRADICTION per pair of lines of two pages that both cite at least two of the IDs the pages share and whose numbers, limits, modal verbs or enum values differ.\n    - With no AI tool, the finding text starts with \"Possible\".\n    - self.notices: List[str] holds the warnings of its last run.\n\nUsed:\n  - hscaffold.module.spec.flow.SpecFlow;\n  - hscaffold.model.module.lifecycle.root.roots.ScopeRoots;\n  - hscaffold.core.terminal.output.console.console.TerminalConsole;\n  - hscaffold.model.module.spec.check.enums.SpecReportFormat (TEXT, JSON);\n  - hscaffold.core.exception.enums.ExitCode (SUCCESS, FAILURE);\n  - hscaffold.module.spec.clarification.clarification.SpecClarification;\n  - hscaffold.module.spec.exception: SESpecFolderMissing, SESpecFolderInvalid, SESpecPageUnreadable, SESpecModuleOff.",
    "wave": 6
  },
  {
    "id": "K15",
    "title": "READMEs of the specifications module, its models and conf",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K09",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/spec/README.md",
      "src/hscaffold/module/spec/.graphify/",
      "src/hscaffold/model/module/spec/README.md",
      "src/hscaffold/model/module/spec/.graphify/",
      "src/hscaffold/conf/README.md",
      "src/hscaffold/conf/.graphify/"
    ],
    "brief": "Update the READMEs of the three folders whose code or data the ticket changes, and redraw their graphs (TKT-29).\n\nsrc/hscaffold/module/spec/README.md:\n- the contradiction search: how candidates come from the ID graph, the values compared, the agent that confirms or clears, \"possible\" pairs, the four options, the notices, and `ContradictionSearch` as the flow behind `spec contradictions`;\n- that `spec check` now runs the contradiction check by default, and that the exit code stays the structural one;\n- the notices of a semantic check;\n- the tree and the classes table, and a Mermaid diagram of the search.\n\nsrc/hscaffold/model/module/spec/README.md: the new models of contradiction/.\n\nsrc/hscaffold/conf/README.md: the new section `spec-contradiction` of app.yaml (its keys units, limits and modals, read by `StatementValues` into `ContradictionVocabulary`), added to the list of its sections.\n\nRedraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.\n\nApplies:\n- UC-F4-09 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-09-find-contradictions-across-the-specifications.md).\n- BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md).\n- E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md).\n- D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nFollow the `readme` skill (.claude/skills/readme/), in plain British English with no em dash. Leave the container READMEs (src/hscaffold/module/README.md, src/hscaffold/model/README.md and above) alone: the integration redraws them. The two spec READMEs are held by T3.37 today, so the ticket waits for T3.37 to merge before this task starts. Start from their merged text.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
