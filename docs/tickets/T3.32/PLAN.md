# 🎫 T3.32: Clarification questions in place of refusals

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🗃️ E-F4-06](../../specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md)
- [📏 BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)
- [🖥️ S-F4-02](../../specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md)
- [🔀 FL-F4-03](../../specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.32 adds the clarification question (E-F4-06), the module that raises, lists, asks and records questions, and their place in `hscaffold spec check`, apart from the failures and never changing the exit code (BR-F4-08, D47). The plan has 19 tasks. Wave 1 is eight test-writer tasks. Then come the models (K09, K10); the page edit, record and report (K11 to K13, in parallel once their models exist); the flow with the base class of the semantic checks (K14); `SpecCheck` with its JSON format (K15); and the `--format` option (K16). Three README tasks close it (K17 to K19). No semantic check ships here: the flow is proved with stand-in checks, so a project with no such check gets exactly today's output, files and exit codes. Two README folders this ticket must update are held by open tickets: `src/hscaffold/module/spec/` by T5.28 and `src/hscaffold/command/` by T5.07. `check_plan.py` requires both, so the start rule makes T3.32 wait for those two tickets.

## 🧐 Assumptions

- The ticket graph gives T3.32 the prerequisites T0.09 and T3.07; they are taken as merged on `develop`.
- The command name `hscaffold spec check`, the field names of E-F4-06 and the storage in `.hscaffold/clarifications/<run>.json` are Proposed in the specifications; the ticket takes them as written, to be confirmed by the owner.
- The options `n`, Enter and `s`, `k` of S-F4-02 are taken as the screen lists them; its wording is Proposed.
- The checks that raise questions come in T3.33 to T3.36; this ticket delivers the question, its listing, asking and recording, and is tested with a stand-in check.
- Waits for open tickets: `src/hscaffold/module/spec/README.md` and its `.graphify/` are held by T5.28, and `src/hscaffold/command/README.md` and its `.graphify/` by T5.07. `check_plan.py` refuses a plan in which no task owns them (TKT-29), so they are planned in K18 and K19, and the start rule makes T3.32 wait until both tickets are merged. No other file of this plan is held by an open ticket in the planner facts.
- The base class of the semantic checks goes in `src/hscaffold/module/spec/check/semantic/`, beside the structural checks, inside an area the ticket names. No semantic check ships here: `SpecCheck` takes them as a constructor argument that is empty by default, and T3.33 to T3.36 bring them. The switch `specs.checks` (Proposed) comes with the first check it can turn off.
- E-F4-06 has no field that says which text a question was about. The plan adds the key `text-digest` (the SHA-256 of the line concerned), so that the same text can be recognised without copying it. Two questions are the same when their check, page, finding and digest are equal: a kept question stays closed when its line only moves.
- An option that makes no edit (such as "Keep the word") closes the question like `keep`, since the person chose to leave the text as it is. A declined edit, or one that cannot be applied, leaves the question open, so it is raised again at the next run.
- D47 asks for a free answer in every question. The engine adds a last option, "Something else, I will write it", when the check gave none. What the person types replaces the whole line, after the same preview and confirmation. The refusal of fewer than two options applies to the options the check itself gave.
- The record `.hscaffold/clarifications/<run>.json` is written only when at least one question was answered in a terminal. With no terminal or with `--format json`, no file is written, because the ticket says nothing is changed and UC-F4-03 says the check only reads. `<run>` is the UTC time of the run, down to the microsecond.
- `--format json` prints one object with two lists, `findings` and `questions`. UC-F4-03 (8a) speaks of a list of objects and criterion 7 of two lists apart, and one object is the only valid JSON that holds both. The option name and the values `text` and `json` are those UC-F4-03 proposes.
- A semantic check that crashes gives one `WARN` line in the text report. In JSON it is only a `WARNING` log on standard error, so that the output keeps its two keys.
- A question is asked only when both the input and the output are terminals. With the output sent to a file or a pipe, the questions are warnings, so a command that does not wait today does not start to wait.
- Ctrl-C at the confirmation declines the edit, as S-F4-02 says. Ctrl-C at the choice, which the specifications do not settle, is treated as the terminal closing: the unanswered questions become warnings and the exit code stays the structural one.
- With no terminal, each question prints as the three lines of the S-F4-02 mock-up (the `WARN` line, its options, `Nothing was changed.`), which is how "one warning line with its options" of criterion 3 is read.
- The proposed edit names its page as well as its line, unlike the mock-up, because an edit may touch another page than the question (a glossary or a contradicting page). All the wording of S-F4-02 is Proposed.
- The question icon of S-F4-02 is a constant of the new report class, not an entry of the theme: changing `src/hscaffold/core/terminal/` would need its README, which T5.28 holds. The theme ownership test accepts it, as it is no icon of the theme.
- The folders that hold other READMEs (`src/hscaffold/module/`, `src/hscaffold/model/`, `tests/` and those above them) are taken as containers, so no task owns their README or graph and the integration redraws the graphs (TKT-16, TKT-29).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09) | 1 of 1 |
| 3 | [K10](#k10), [K11](#k11) | 2 of 2 |
| 4 | [K12](#k12), [K13](#k13), [K17](#k17) | 3 of 3 |
| 5 | [K14](#k14) | 1 of 1 |
| 6 | [K15](#k15) | 1 of 1 |
| 7 | [K16](#k16) | 1 of 1 |
| 8 | [K18](#k18), [K19](#k19) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the clarification enums, the edit and the option | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of the clarification finding and question | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of the edit of a specification page | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of the record of the clarification questions | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of the printed questions | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of the raising, asking and applying of the questions | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Tests of the questions inside spec check and of its JSON report | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K08](#k08) Tests of the --format option of spec check | 🧪 test-writer | none | [K16](#k16) |
| 2 | [K09](#k09) Models: the enums, the edit and the option | 🐍 implementer | [K01](#k01) | [K10](#k10), [K11](#k11) |
| 3 | [K10](#k10) Models: the finding and the question | 🐍 implementer | [K02](#k02), [K09](#k09) | [K12](#k12), [K13](#k13), [K17](#k17) |
| 3 | [K11](#k11) The edit of a specification page | 🐍 implementer | [K03](#k03), [K09](#k09) | [K14](#k14) |
| 4 | [K12](#k12) The record of the clarification questions | 🐍 implementer | [K04](#k04), [K10](#k10) | [K14](#k14) |
| 4 | [K13](#k13) The printed questions | 🐍 implementer | [K05](#k05), [K10](#k10) | [K14](#k14) |
| 4 | [K17](#k17) README of the specification models | 📝 doc-writer | [K10](#k10) | none |
| 5 | [K14](#k14) The base of the semantic checks and the clarification flow | 🐍 implementer | [K06](#k06), [K11](#k11), [K12](#k12), [K13](#k13) | [K15](#k15) |
| 6 | [K15](#k15) spec check raises the questions and prints JSON | 🐍 implementer | [K07](#k07), [K14](#k14) | [K16](#k16), [K18](#k18) |
| 7 | [K16](#k16) The --format option of spec check | 🐍 implementer | [K08](#k08), [K15](#k15) | [K18](#k18), [K19](#k19) |
| 8 | [K18](#k18) README of the specifications module | 📝 doc-writer | [K15](#k15), [K16](#k16) | none |
| 8 | [K19](#k19) README of the commands | 📝 doc-writer | [K16](#k16) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the clarification enums, the edit and the option"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the clarification finding and question"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the edit of a specification page"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the record of the clarification questions"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the printed questions"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the raising, asking and applying of the questions"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the questions inside spec check and of its JSON report"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the --format option of spec check"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Models: the enums, the edit and the option"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Models: the finding and the question"]:::implementer
    K11["K11 · 🐍 implementer<br/>The edit of a specification page"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K12["K12 · 🐍 implementer<br/>The record of the clarification questions"]:::implementer
    K13["K13 · 🐍 implementer<br/>The printed questions"]:::implementer
    K17["K17 · 📝 doc-writer<br/>README of the specification models"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K14["K14 · 🐍 implementer<br/>The base of the semantic checks and the clarification flow"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K15["K15 · 🐍 implementer<br/>spec check raises the questions and prints JSON"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K16["K16 · 🐍 implementer<br/>The --format option of spec check"]:::implementer
  end
  subgraph W8["Wave 8"]
    direction TB
    K18["K18 · 📝 doc-writer<br/>README of the specifications module"]:::doc_writer
    K19["K19 · 📝 doc-writer<br/>README of the commands"]:::doc_writer
  end
  K01 --> K09
  K02 --> K10
  K09 --> K10
  K03 --> K11
  K09 --> K11
  K04 --> K12
  K10 --> K12
  K05 --> K13
  K10 --> K13
  K10 --> K17
  K06 --> K14
  K11 --> K14
  K12 --> K14
  K13 --> K14
  K07 --> K15
  K14 --> K15
  K08 --> K16
  K15 --> K16
  K15 --> K18
  K16 --> K18
  K16 --> K19
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the clarification enums, the edit and the option

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/spec/clarification/test_enums.py`
- `tests/model/module/spec/clarification/edit/test_edit.py`
- `tests/model/module/spec/clarification/option/test_option.py`
- `tests/model/module/spec/check/test_enums.py`

**Done when:** `uv run ruff check tests/model/module/spec` and `uv run ruff format --check tests/model/module/spec` pass, and the new tests fail only because the pinned modules do not exist yet.

**Brief:**

Write the tests of the enums, of `ClarificationEdit` and of `ClarificationOption`, against the interface below, before the code exists.

Specifications: E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), repository layout (docs/specs/03-technical/repository-layout.md). Rules: AGENT.md, sections "Tests", "Pydantic models", "Data and enums".

Cover:
- One `TestEnums` class per `test_enums.py`: exact members, order and values. In the existing `tests/model/module/spec/check/test_enums.py`, only ADD tests for `SpecReportFormat`; change no existing test.
- Per model, one `Test<Model>` class with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`, in the style of `tests/model/module/spec/check/finding/test_finding.py` (read it first).
- The edit: `before` and `after` are kept exactly, leading spaces included; `after` may hold line feeds and may be empty; a carriage return is refused; an edit that changes nothing is refused.
- The option: label and reason are stripped, one line each; a free option that also carries an edit is refused.

Assert the specific exceptions. Use no `unittest.mock`.

Interface (the tests and the code meet on it): All models: pydantic `BaseModel`, `ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True, validate_default=True)`. A required field has no default: leaving it out raises pydantic's `ValidationError`, giving it `None` raises the field's own exception. Every exception is built with `(cause, action)`.

Module `hscaffold.model.module.spec.check.enums` (existing, `SpecCheckName` unchanged, one enum added after it):
- `@unique class SpecReportFormat(StrEnum)`: `JSON = "json"`, `TEXT = "text"`

Module `hscaffold.model.module.spec.clarification.enums`, in this order:
- `@unique class ClarificationAnswer(StrEnum)`: `KEEP = "keep"`, `SKIP = "skip"`
- `@unique class ClarificationCheck(StrEnum)`: `CONTRADICTION = "contradiction"`, `DATA_MODEL = "data-model"`, `DRIFT = "drift"`, `GLOSSARY = "glossary"`, `MEASURE = "measure"`, `WORDING = "wording"`
- `@unique class ClarificationMode(StrEnum)`: `ASKED = "asked"`, `WARNING = "warning"`

Module `hscaffold.model.module.spec.clarification.edit.edit`: `class ClarificationEdit(BaseModel)`, the replacement of one line of one page
- `LINE_MIN: ClassVar[int] = 1`
- `page: str` required: stripped relative path with `/` that stays in the specifications folder (same rule as `SpecFinding.page`: no empty value, backslash, leading `/`, drive letter, empty, `.` or `..` segment)
- `line: int` required: an integer of at least `LINE_MIN`, never a bool or a text
- `before: str` required: the exact line, kept unstripped, may be empty, no `\r` and no `\n`
- `after: str` required: the text that replaces it, kept unstripped, may be empty, may hold `\n`, no `\r`
- `@model_validator(mode="after")`: refuses `after == before`

Package `hscaffold.model.module.spec.clarification.edit.exception` (file `clarification_edit_exceptions.py`, sorted `__all__`):
- `SEInvalidClarificationEditException(SEInvalidModelException)`, then its subclasses `SEClarificationEditInvalidAfter`, `SEClarificationEditInvalidBefore`, `SEClarificationEditInvalidLine`, `SEClarificationEditInvalidPage`, `SEClarificationEditUnchanged`

Module `hscaffold.model.module.spec.clarification.option.option`: `class ClarificationOption(BaseModel)`
- `label: str` required: stripped, not empty, one line
- `reason: Optional[str] = None`: why it is proposed, stripped, not empty, one line
- `edit: Optional[ClarificationEdit] = None`: the edit it would make, an instance or a mapping of one, `None` when it leaves the text as it is
- `free: bool = False`: whether the person writes the new text of the line; `None` becomes `False`, anything but a bool is refused
- `@model_validator(mode="after")`: refuses `free` with an `edit`

Package `hscaffold.model.module.spec.clarification.option.exception` (file `clarification_option_exceptions.py`, sorted `__all__`):
- `SEInvalidClarificationOptionException(SEInvalidModelException)`, then its subclasses `SEClarificationOptionFreeWithEdit`, `SEClarificationOptionInvalidEdit` (neither an edit nor a mapping), `SEClarificationOptionInvalidFree`, `SEClarificationOptionInvalidLabel`, `SEClarificationOptionInvalidReason`

### <a id="k02"></a>K02: Tests of the clarification finding and question

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/module/spec/clarification/finding/test_finding.py`
- `tests/model/module/spec/clarification/question/test_question.py`

**Done when:** `uv run ruff check tests/model/module/spec/clarification` and `uv run ruff format --check tests/model/module/spec/clarification` pass, and the new tests fail only because the pinned modules do not exist yet.

**Brief:**

Write the tests of `ClarificationFinding` (what a semantic check gives) and `ClarificationQuestion` (the finding once raised, with its ID, mode and answer), against the interface below, before the code exists.

Specifications: E-F4-06, its fields, lifecycle and "Format and validation" (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). Rules: AGENT.md, "Tests" and "Pydantic models".

Cover, with one `Test<Model>` class per file and the six tests every model gets (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`):
- **Acceptance criterion 4**: fewer than two options, and a recommended option that is not the first, are refused, on the finding and on the question.
- The question: the pattern of its ID, the kebab-case keys of its JSON (`answered-at`, `text-digest`), an answer outside the options, an answer without its time and a time without its answer, `applied` without a number as answer.
- `is_closed` for each case: no answer, `skip`, `keep`, a number with its edit applied, a number with its edit declined, a number whose option has no edit, a free option not applied.
- `key`, `answered` and `warned`: each gives a new validated question and leaves the first one unchanged.

Read `tests/model/module/spec/check/finding/test_finding.py` for the style.

Interface (the tests and the code meet on it): All models: pydantic `BaseModel`, `ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True, validate_default=True)`. A required field has no default: leaving it out raises pydantic's `ValidationError`, giving it `None` raises the field's own exception. Every exception is built with `(cause, action)`.

Builds on:
- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP = "keep"`, `SKIP = "skip"`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL = "data-model"`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED = "asked"`, `WARNING = "warning"`)
- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`
- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`

Module `hscaffold.model.module.spec.clarification.finding.finding`: `class ClarificationFinding(BaseModel)`
- `LINE_MIN: ClassVar[int] = 1`, `OPTIONS_MIN: ClassVar[int] = 2`, `RECOMMENDED: ClassVar[int] = 1`
- `check: ClarificationCheck` required: a member or its value
- `page: str` required: same rule as `SpecFinding.page` (stripped relative path with `/` inside the specifications folder)
- `line: int` required: an integer of at least `LINE_MIN`, never a bool or a text
- `finding: str` required: stripped, not empty, one line
- `options: List[ClarificationOption]` required: a list of at least `OPTIONS_MIN` options, each an instance or a mapping of one
- `recommended: int = 1`: always `RECOMMENDED`, since the recommended option is listed first; `None` becomes `1`, any other value is refused

Package `hscaffold.model.module.spec.clarification.finding.exception` (file `clarification_finding_exceptions.py`, sorted `__all__`):
- `SEInvalidClarificationFindingException(SEInvalidModelException)`, then its subclasses `SEClarificationFindingInvalidCheck`, `SEClarificationFindingInvalidFinding`, `SEClarificationFindingInvalidLine`, `SEClarificationFindingInvalidOptions`, `SEClarificationFindingInvalidPage`, `SEClarificationFindingInvalidRecommended`

Module `hscaffold.model.module.spec.clarification.question.question`: `class ClarificationQuestion(ClarificationFinding)`; the inherited fields raise the exceptions of the finding
- `ID_PATTERN: ClassVar[str] = r"Q-\d{3,}"`, `DIGEST_PATTERN: ClassVar[str] = r"sha256:[0-9a-f]{64}"`
- `id: str` required: matches `ID_PATTERN` in full
- `mode: ClarificationMode` required: a member or its value
- `text_digest: str` required, key `text-digest`: the digest of the line concerned, matches `DIGEST_PATTERN` in full
- `answer: Optional[Union[int, ClarificationAnswer]] = None`: the number of an option from 1, `keep` or `skip`; never a bool; a number beyond the options is refused with `SEClarificationQuestionInvalidAnswer`
- `answered_at: Optional[datetime] = None`, key `answered-at`: a timezone-aware time or an ISO 8601 text with an offset, stored in UTC
- `applied: bool = False`: `None` becomes `False`; `True` without a number as answer is refused with `SEClarificationQuestionInvalidApplied`
- `answer` and `answered_at` are given together or not at all, else `SEClarificationQuestionAnswerIncomplete`
- `@property is_closed -> bool`: `True` when the answer is `KEEP`, when `applied` is true, or when the answer is the number of an option that has no edit and is not free; `False` otherwise
- `@property key -> Tuple[str, str, str, str]`: `(check.value, page, finding, text_digest)`, what makes two questions the same finding on the same text; the line number is not part of it
- `def answered(self, answer: Union[int, ClarificationAnswer], answered_at: datetime, applied: bool = False) -> ClarificationQuestion`: a new validated question
- `def warned(self) -> ClarificationQuestion`: a new question whose mode is `WARNING`

Package `hscaffold.model.module.spec.clarification.question.exception` (file `clarification_question_exceptions.py`, sorted `__all__`):
- `SEInvalidClarificationQuestionException(SEInvalidModelException)`, then its subclasses `SEClarificationQuestionAnswerIncomplete`, `SEClarificationQuestionInvalidAnswer`, `SEClarificationQuestionInvalidAnsweredAt`, `SEClarificationQuestionInvalidApplied`, `SEClarificationQuestionInvalidId`, `SEClarificationQuestionInvalidMode`, `SEClarificationQuestionInvalidTextDigest`

### <a id="k03"></a>K03: Tests of the edit of a specification page

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/clarification/edit/test_edit.py`
- `tests/module/spec/clarification/exception/test_clarification_errors.py`

**Done when:** `uv run ruff check tests/module/spec/clarification` and `uv run ruff format --check tests/module/spec/clarification` pass, and the new tests fail only because the pinned modules do not exist yet.

**Brief:**

Write the tests of `SpecPageEdit`, which shows one proposed edit and writes it once the person has approved it, against the interface below, before the code exists.

Specifications: FL-F4-03, step 6 and the error "An approved edit cannot be applied" (docs/specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md), S-F4-02, the "Proposed edit" of the mock-up (docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). Rules: AGENT.md, "Tests" and "Exceptions".

Cover, on real files of `tmp_path`:
- Only the line changes: every other byte stays, with LF, with CRLF, and for a last line with no line end.
- An `after` of several lines uses the line end of the line it replaces.
- Refused, with the file's bytes unchanged and no temporary file left: the line no longer holds `before`, the line is past the end, the page is missing, the page is not UTF-8, the page is a symbolic link to a file outside the folder (skip where links cannot be made), the write fails.
- `lines` gives the `- ` line then one `+ ` line per line of `after`, and writes nothing.
- The exception family: base class, exit code.

Interface (the tests and the code meet on it): Builds on:
- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`, frozen: `page` relative to the specifications folder, `line` from 1, `before` the exact line without its line end, `after` the text that replaces it, which may hold `\n`
- `hscaffold.core.file.text.text.TextFile.replace(path: Path, content: bytes) -> bool`, atomic, raises `SETextFileUnwritable` (from `hscaffold.core.file.text.exception`)

Module `hscaffold.module.spec.clarification.edit.edit`: `class SpecPageEdit`
- `def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None`: `folder` is the specifications folder
- `def lines(self, edit: ClarificationEdit) -> List[str]`: `"- " + before`, then `"+ " + line` for each line of `after` split on `\n`; reads and writes no file
- `def apply(self, edit: ClarificationEdit) -> None`: reads the bytes of `folder / edit.page` as UTF-8, splits on `\n`, compares line `edit.line` without its trailing `\r` with `before`, replaces it by `after` whose `\n` become the line end of that line, and writes the page with `TextFile.replace`. Every other byte is kept
- `apply` raises `SEClarificationEditRefused`, the page left as it was, when the page resolves outside the folder, is missing, cannot be read as UTF-8, has no such line, holds another text on that line, or cannot be written (`raise ... from error` for a caught error). Its `cause` names the page and, where it applies, the line; it never quotes the text of the page

Package `hscaffold.module.spec.clarification.exception` (file `clarification_errors.py`, sorted `__all__`), each with `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`:
- `SEClarificationError(SEError)`
- `SEClarificationEditRefused(SEClarificationError)`

### <a id="k04"></a>K04: Tests of the record of the clarification questions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/clarification/record/test_record.py`

**Done when:** `uv run ruff check tests/module/spec/clarification/record` and `uv run ruff format --check tests/module/spec/clarification/record` pass, and the new tests fail only because the pinned modules do not exist yet.

**Brief:**

Write the tests of `ClarificationRecord`, the one class that writes the record of a run and reads those of the earlier runs, against the interface below, before the code exists.

Specifications: E-F4-06, "Lifecycle", "Where it is stored" and "Format and validation" (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), BR-F4-08, the "keep as it is" example (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). Rules: AGENT.md, "Tests".

Cover, on real files of `tmp_path`:
- `write` makes `.hscaffold/clarifications/<run>.json`, valid JSON, sorted keys, one final line feed, and a second `write` of the same run replaces it.
- `closed` holds the keys of the kept, applied and no-edit answers of every record, and never those of a skipped, warned, declined or unanswered question.
- A missing folder gives an empty set and creates nothing.
- A record that is not JSON, not UTF-8, of the wrong shape or holding an invalid question is passed over with a `WARNING` log (`caplog`) and the other records are still read. No log quotes the content.
- Two records made without a run name have different names.
- A folder that cannot be made (a file stands at `.hscaffold`) raises `SETextFileUnwritable`.

Interface (the tests and the code meet on it): Builds on:
- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP`, `SKIP`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED`, `WARNING`)
- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`
- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`
- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion(check, page, line, finding, options, recommended=1, id: str ("Q-001"), mode: ClarificationMode, text_digest: str ("sha256:" and 64 hexadecimal characters), answer: Optional[Union[int, ClarificationAnswer]] = None, answered_at: Optional[datetime] = None, applied: bool = False)`, frozen, JSON keys in kebab-case, with `is_closed -> bool`, `key -> Tuple[str, str, str, str]` and `answered(answer, answered_at, applied=False) -> ClarificationQuestion`
- `hscaffold.core.file.text.text.TextFile.replace_text(path: Path, text: str) -> bool`, atomic, creates the missing folders, raises `SETextFileUnwritable` (from `hscaffold.core.file.text.exception`)

Module `hscaffold.module.spec.clarification.record.record`: `class ClarificationRecord`
- `FOLDER: ClassVar[str] = ".hscaffold/clarifications"`, `RUN_FORMAT: ClassVar[str] = "%Y%m%dT%H%M%S%fZ"`, `SUFFIX: ClassVar[str] = ".json"`
- `def __init__(self, root: Path, run: Optional[str] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root, `run` the name of this run, the current UTC time in `RUN_FORMAT` when `None`; writes nothing
- `@property path -> Path`: `root / FOLDER / (run + SUFFIX)`
- `def closed(self) -> Set[Tuple[str, str, str, str]]`: the `key` of every question whose `is_closed` is true in every `*.json` of the folder; an empty set when the folder does not exist; a record that cannot be used is passed over with a `WARNING` log that names the file and the type of the error only; never raises for a bad record
- `def write(self, questions: Sequence[ClarificationQuestion]) -> None`: writes `{"questions": [...], "run": "<run>"}` with `sort_keys=True`, `indent=2`, `ensure_ascii=False` and one final `\n`, each question as `model_dump(mode="json", by_alias=True)`; raises `SETextFileUnwritable`

### <a id="k05"></a>K05: Tests of the printed questions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/clarification/report/test_report.py`

**Done when:** `uv run ruff check tests/module/spec/clarification/report` and `uv run ruff format --check tests/module/spec/clarification/report` pass, and the new tests fail only because the pinned modules do not exist yet.

**Brief:**

Write the tests of `ClarificationReport`, which prints the questions in the rich, plain and narrow layouts and never asks or writes a file, against the interface below, before the code exists.

Specifications: S-F4-02, its mock-up, states, non-interactive mode and narrow terminals (docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md), S-F4-01, the list after the result line (docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). Rules: AGENT.md, "Tests".

Build the consoles as `tests/module/spec/check/test_report.py` does (read it first): a `ModeProbe` over `io.StringIO` streams whose `isatty` is patched, `NO_COLOR` for plain, `COLUMNS` for the width.

Cover:
- The recommended option comes first and says "recommended" in text, with its reason when it has one.
- The exact plain lines of the list, of a question, of a warning, of an edit, of a notice and of the summary, singular and plural.
- Rich output starts the list and each question with the question icon; plain output holds no icon, no escape character and starts with `Question` or `WARN`.
- Under 80 columns, the page and line, the finding and each option are on lines of their own, and no text is lost.
- The summary names only the counts that are not zero, with the result and the exit code it was given, for 0 and for 1.
- With no question, `write_list` and `write_warnings` print nothing.

Interface (the tests and the code meet on it): Builds on:
- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP`, `SKIP`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED`, `WARNING`)
- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`
- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`
- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion(check, page, line, finding, options, recommended=1, id, mode, text_digest, answer=None, answered_at=None, applied=False)`, with `is_closed -> bool`
- `hscaffold.core.terminal.output.console.console.TerminalConsole` (`write`, `text`, `wrap`, `probe.is_plain()`, `probe.width()`), `hscaffold.core.exception.enums.ExitCode`

Module `hscaffold.module.spec.clarification.report.report`: `class ClarificationReport`
- `ICON: ClassVar[str] = "❓"`, `WIDTH_COLS_MIN: ClassVar[int] = 80`, `INDENT: ClassVar[str] = "   "` (three spaces), `WARNING_INDENT: ClassVar[str] = "      "` (six spaces)
- `def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None`
- Narrow means `probe.width()` is known and below `WIDTH_COLS_MIN`. An indented text is wrapped to the width less its indent, and each of its lines is indented. `i` is the position of a question from 1, `n` the number of questions
- `def write_list(self, questions: Sequence[ClarificationQuestion], failure_count: int) -> None`: nothing when there is no question. Else an empty line, then the heading `{n} questions, {failure_count} failures. They are asked one by one, or printed as warnings with no terminal.` (`1 question`, `1 failure` in the singular), after `❓ ` in rich mode and after `Question  ` in plain mode. Then one line per question: rich `  line {line:<5}{check:<15}{finding}  ({page}, question {i})`, plain `Question {i}  {check}  {page}  line {line}  {finding}`
- `def write_question(self, question: ClarificationQuestion, number: int, count: int) -> None`: an empty line, then the header: rich `❓ Question {number} of {count}  ·  {check}  ·  {page}  line {line}`, plain `Question {number} of {count}  {check}  {page}  line {line}`; narrow, in both modes, the header stops after the check and `{page}  line {line}` is the next line, indented by `INDENT`. Then, indented by `INDENT`, the finding, and one line per option `{k}. {label}`, the first followed by ` (recommended)` or ` (recommended: {reason})`, the others by ` ({reason})` when they have a reason
- `def write_warnings(self, questions: Sequence[ClarificationQuestion]) -> None`: for each, `WARN  {check}  {page}:{line}  {finding}`, then `Options: 1 (recommended) {label}; 2 {label}; 3 {label}.` (a label's final full stop left out), then `Nothing was changed.`, both indented by `WARNING_INDENT`. Narrow: `WARN  {check}`, then `{page}:{line}`, then the finding, then the two same lines, all indented by `WARNING_INDENT`
- `def write_edit(self, edit: ClarificationEdit, lines: Sequence[str]) -> None`: an empty line, `Proposed edit, {page}, line {line}:`, then each line as given, never wrapped, all indented by `INDENT`
- `def write_notice(self, text: str) -> None`: `WARN  {text}`
- `def write_summary(self, questions: Sequence[ClarificationQuestion], code: ExitCode) -> None`: an empty line, then `{n} questions: {counts}. Result {result}. Exit code {number}.` (`1 question` in the singular). `counts` joins with `, ` the counts that are not zero, in this order: `{a} applied` (`applied`), `{k} kept` (closed and not applied), `{s} skipped` (answer `SKIP`), `{o} left open` (the rest). `result` is `ok` for `ExitCode.SUCCESS` and `FAIL` otherwise; `number` is `int(code)`

### <a id="k06"></a>K06: Tests of the raising, asking and applying of the questions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/check/semantic/test_semantic.py`
- `tests/module/spec/clarification/clarification/helpers.py`
- `tests/module/spec/clarification/clarification/stand_in_check.py`
- `tests/module/spec/clarification/clarification/test_raise.py`
- `tests/module/spec/clarification/clarification/test_ask.py`
- `tests/module/spec/clarification/clarification/test_apply.py`

**Done when:** `uv run ruff check tests/module/spec` and `uv run ruff format --check tests/module/spec/clarification tests/module/spec/check/semantic` pass, and the new tests fail only because the pinned modules do not exist yet.

**Brief:**

Write the tests of `SemanticCheck`, the base class of the semantic checks to come (T3.33 to T3.36), and of `SpecClarification`, the flow that raises, lists, asks and records their questions, against the interface below, before the code exists. No real semantic check ships in this ticket, so the tests use a stand-in subclass in `stand_in_check.py`.

Specifications: FL-F4-03, its steps and errors (docs/specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), S-F4-02, actions and states (docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md), E-F4-06, lifecycle (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: AGENT.md, "Tests".

Use a real `SpecTree` over pages written in `tmp_path`, real records and a real `TerminalConsole` over `io.StringIO` streams whose `isatty` is patched (as `tests/module/spec/check/test_report.py` does). Simulate Ctrl-C by patching the input's `readline` to raise `KeyboardInterrupt`, and a closed terminal by an input that ends.

Cover, by file:
- `test_raise.py`: questions sorted and numbered from `Q-001`; mode `asked` in a terminal and `warning` without one or with `asking=False`; a free option added once; a kept question not raised again, even when its line moved, but raised again once its text changes (**criterion 6**); a skipped one raised again; a check that crashes, or that builds a question with one option, is passed over with one warning and the others run; no record is read when nothing was found.
- `test_ask.py`: one question at a time, Enter takes option 1, `s`, `k`, an answer not offered asked again; with no terminal only warnings print, nothing is asked and no file changes (**criterion 3**); an output that is no terminal asks nothing; the terminal closing, or Ctrl-C at the choice, turns the unanswered ones into warnings and keeps the answers already given.
- `test_apply.py` (**criterion 5**): the edit is shown before the confirmation and written only on `y`; `n`, Enter, Ctrl-C and a closed terminal write nothing to the page; a free answer becomes the new text of the line after the same confirmation; an edit that cannot be applied leaves the page and the question open; a record that cannot be written prints a notice and raises nothing.
- `test_semantic.py`: the base cannot be built without `questions`, and `_clarification` fills the page and the name of the check.

The `class-per-entity` rule refuses two classes of one folder that differ only in their last word: keep one stand-in class.

Interface (the tests and the code meet on it): Builds on:
- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP`, `SKIP`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED`, `WARNING`)
- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`, which refuses `after == before`
- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`
- `hscaffold.model.module.spec.clarification.finding.finding.ClarificationFinding(check, page, line, finding, options, recommended=1)`, which refuses fewer than two options and a `recommended` other than 1
- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion(ClarificationFinding)` with `id`, `mode`, `text_digest`, `answer`, `answered_at`, `applied`, `is_closed`, `key`, `answered(answer, answered_at, applied=False)`, `warned()`
- `hscaffold.module.spec.clarification.edit.edit.SpecPageEdit(folder: Path)`: `lines(edit) -> List[str]`, `apply(edit) -> None` raising `SEClarificationEditRefused` (from `hscaffold.module.spec.clarification.exception`)
- `hscaffold.module.spec.clarification.record.record.ClarificationRecord(root: Path, run: Optional[str] = None)`: `path`, `closed() -> Set[Tuple[str, str, str, str]]`, `write(questions) -> None` raising `SETextFileUnwritable`; files in `.hscaffold/clarifications/`
- `hscaffold.module.spec.clarification.report.report.ClarificationReport(console)`: `write_list(questions, failure_count)`, `write_question(question, number, count)`, `write_warnings(questions)`, `write_edit(edit, lines)`, `write_notice(text)`, `write_summary(questions, code)`
- `hscaffold.module.spec.tree.tree.SpecTree(folder: Path)` with `folder`, `paths()`, `add(path)`, `documents`; `SpecDocument` with `relative: str` and `lines: List[str]`
- `ChoicePrompt`, `ConfirmPrompt`, `TextPrompt` of `hscaffold.core.terminal.prompt`, which raise `SETerminalNonInteractiveError` when the input ends

Module `hscaffold.module.spec.check.semantic.semantic`: `class SemanticCheck(ABC)`
- `NAME: ClassVar[ClarificationCheck]`, set by each subclass
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def _clarification(self, document: SpecDocument, line: int, finding: str, options: Sequence[ClarificationOption]) -> ClarificationFinding`: built with `document.relative` and `NAME`
- `@abstractmethod def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]`

Module `hscaffold.module.spec.clarification.clarification`: `class SpecClarification`
- `FREE_LABEL: ClassVar[str] = "Something else, I will write it"`, `CHOICE_QUESTION: ClassVar[str] = "Your choice"`, `FREE_QUESTION: ClassVar[str] = "The new text of the line"`, `WRITE_QUESTION: ClassVar[str] = "Write this edit?"`, `SKIP_KEY: ClassVar[str] = "s"`, `KEEP_KEY: ClassVar[str] = "k"`
- `def __init__(self, root: Path, tree: SpecTree, console: Optional[TerminalConsole] = None, record: Optional[ClarificationRecord] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root; writes nothing. Attributes `record`, `report`, `page_edit` and `notices: List[str]`
- `def can_ask(self) -> bool`: `True` when `console.probe.is_interactive()` and the out stream is a terminal too; a closed stream is none
- `def raise_all(self, checks: Sequence[SemanticCheck], config: HarnessConfig, asking: bool = True) -> List[ClarificationQuestion]`: runs each check in turn. A check that raises any `Exception` is logged at `WARNING` with the type of the error only, adds the notice `The {name} check stopped with {error type} and was skipped.`, and its findings are left out. The findings are sorted by page, line, check value and finding. A finding with no free option gets a last one, `ClarificationOption(label=FREE_LABEL, free=True)`. `text_digest` is `TextFile().digest` of the UTF-8 line of the tree, of an empty text when the page or line is not in the tree. A question whose `key` is in `record.closed()` is left out; `closed()` is not called when there is no finding. The rest are numbered `Q-001`, `Q-002`... in order, with the mode `ASKED` when `asking` and `can_ask()`, else `WARNING`
- `def settle(self, questions: Sequence[ClarificationQuestion], failure_count: int, code: ExitCode) -> List[ClarificationQuestion]`: prints the notices with `write_notice`. With no question it prints nothing more and gives an empty list. With questions in mode `WARNING` it calls `write_warnings`, asks nothing and writes no file. With questions in mode `ASKED` it calls `write_list`, asks each in turn, then `write_summary(questions, code)`. Gives the questions in their last state. It raises nothing for a refused edit, an unwritten record, a closed terminal or Ctrl-C, and never changes `code`
- Asking one question: `write_question`, then a `ChoicePrompt` offering the option numbers, `s` and `k`, default `1`
  - `s` answers `SKIP`; `k` answers `KEEP`
  - an option with an edit: `write_edit(edit, page_edit.lines(edit))`, then a `ConfirmPrompt` whose default is no. `y` applies it and answers the number with `applied=True`; `n`, Enter or Ctrl-C answers the number with `applied=False` and goes on to the next question
  - a free option: a `TextPrompt`, then the same steps with the edit of the question's line from its text to the text typed; a text equal to the line writes nothing and leaves `applied=False`
  - an option with neither: the number is the answer, nothing is written and the question is closed
  - `SEClarificationEditRefused`: nothing written, notice `The edit was not written: {cause} The question stays open.`, and the question keeps no answer
  - the input ends at any prompt, or Ctrl-C at the choice or at the free text: no answer for this question, no more questions, and the unanswered ones become `warned()` and print with `write_warnings`
- The record is written with all the questions after each answer, and once more when the asking stopped early and at least one was answered. It is never written when none was answered. `SETextFileUnwritable` gives one notice `The answers were not recorded: {cause}`

### <a id="k07"></a>K07: Tests of the questions inside spec check and of its JSON report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/check/semantic/stand_in_check.py`
- `tests/module/spec/check/semantic/test_question.py`
- `tests/module/spec/check/semantic/test_format.py`

**Done when:** `uv run ruff check tests/module/spec/check/semantic` and `uv run ruff format --check tests/module/spec/check/semantic` pass, and the new tests fail only because the pinned modules do not exist yet.

**Brief:**

Write the tests of `SpecCheck` once it runs semantic checks and can print JSON, against the interface below, before the code exists. The semantic checks are stand-ins: write one subclass of `SemanticCheck` in `stand_in_check.py`, given its findings or the error to raise.

Specifications: UC-F4-03, steps 8 and 9, flows 8a and 8c, criteria 8 and 10 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), BR-F4-08, its examples (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), FL-F4-03 (docs/specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md), S-F4-01 and S-F4-02 (docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md, docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md), D47, "How it is proved" (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: AGENT.md, "Tests".

Reuse `CheckProject` of `tests/module/spec/check/helpers.py` for a tree that passes (`roots()`, `replace`, `line_of`, `snapshot`, `probe`). Import it, never change it: another ticket holds that file. Change no existing test.

Cover:
- **Criterion 1**: only fishy findings, in a terminal: each is a question with the recommended option first, after the result line, and the code is `SUCCESS`.
- **Criterion 2**: one broken link and fishy findings give the code and the failure lines of the link alone, and the questions come after the failures.
- **Criterion 3**: with no terminal, the warnings print, nothing is asked, `snapshot()` is unchanged and the code is the structural one.
- **Criterion 6**: keep at the first run, then a second run on the same text asks nothing.
- **Criterion 7**: JSON output parses, holds `findings` and `questions` apart, asks nothing even in a terminal, writes no file, prints no progress line and no other text, and the code is the same as in text. Page names outside ASCII survive.
- A crash of a semantic check leaves the code and the other checks alone; in JSON the output still parses.
- With no semantic check, the text output, the files and the code are today's.

Interface (the tests and the code meet on it): Builds on:
- `hscaffold.model.module.spec.check.enums.SpecReportFormat(StrEnum)`: `JSON = "json"`, `TEXT = "text"`
- `hscaffold.model.module.spec.clarification.enums.ClarificationCheck`: `CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`
- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`
- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`
- `hscaffold.model.module.spec.clarification.finding.finding.ClarificationFinding(check, page, line, finding, options, recommended=1)`
- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion`, whose JSON keys are `answer`, `answered-at`, `applied`, `check`, `finding`, `id`, `line`, `mode`, `options`, `page`, `recommended`, `text-digest`
- `hscaffold.module.spec.check.semantic.semantic.SemanticCheck(ABC)`: `NAME: ClassVar[ClarificationCheck]`, abstract `questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]`
- `hscaffold.module.spec.clarification.clarification.SpecClarification(root: Path, tree: SpecTree, console: Optional[TerminalConsole] = None)`: `raise_all(checks, config, asking=True) -> List[ClarificationQuestion]`, `settle(questions, failure_count, code) -> List[ClarificationQuestion]`. It asks only when the input and the output are both terminals. In a terminal each question starts with `Question {i} of {n}` and is answered with an option number, `s` or `k`, and an edit with `y` or `n`. With no terminal each question prints `WARN  {check}  {page}:{line}  {finding}`, then its options, then `Nothing was changed.`

Module `hscaffold.module.spec.check.check`: `class SpecCheck(SpecFlow)`, everything it has today unchanged (`COMMAND`, `FOLDER_KEY`, `MISSING_ACTION`, `ORDER`, `WIDTH_COLS_MIN`, `read()`, `findings(tree, config)`, `write_report(page_count, kind_count, findings)`), with:
- `def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger: Optional[Logger] = None) -> None`: `checks` are the semantic checks, none when `None`; attributes `report_format` and `checks: List[SemanticCheck]`
- `def read(self) -> SpecTree`: as today, but no progress line in the JSON format
- `def write_json(self, findings: Sequence[SpecFinding], questions: Sequence[ClarificationQuestion]) -> None`: one JSON object, `{"findings": [...], "questions": [...]}`, with `sort_keys=True`, `indent=2` and `ensure_ascii=True`. A finding holds `check`, `line`, `message` and `page`; a question is `model_dump(mode="json", by_alias=True)`
- `def check(self) -> ExitCode`: reads the configuration and the tree, runs the structural checks, then `SpecClarification(self.root, tree, self.console).raise_all(self.checks, config, asking=<the format is TEXT>)`. The code is `FAILURE` with one structural finding or more, else `SUCCESS`, and is decided before any question. In `JSON` it calls `write_json` only; in `TEXT` it calls `write_report`, then `settle(questions, len(findings), code)`. It raises what it raises today and nothing more

### <a id="k08"></a>K08: Tests of the --format option of spec check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/command/spec/test_format.py`
- `tests/command/spec/check/test_format.py`

**Done when:** `uv run ruff check tests/command/spec` and `uv run ruff format --check tests/command/spec` pass, and the new tests fail only because the option does not exist yet.

**Brief:**

Write the tests of `hscaffold spec check --format text|json` through the command line, against the interface below, before the code exists.

Specifications: UC-F4-03, "Commands and configuration", flow 8a and criterion 8 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), S-F4-01, actions (docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). Rules: AGENT.md, "Tests".

Run the application as `tests/command/spec/test_check.py` does (read it first, change nothing in it, and write your own small project helpers in this file, in one `TestSpecCheckFormat` class). This folder then holds five Python files, its limit: add no other.

Cover:
- `--format json` on a clean tree: exit code 0, standard output is JSON with two empty lists, `findings` and `questions`.
- `--format json` on a page with a blank section: exit code 1, one finding with its page, line, check and message, and no question. Parse standard output alone, apart from standard error.
- `--format text` and no option give the same output and the same exit code.
- An unknown format exits 2.
- `FORMAT_HELP` is the pinned text and the option is shown by `spec check --help`.

Interface (the tests and the code meet on it): Builds on:
- `hscaffold.model.module.spec.check.enums.SpecReportFormat(StrEnum)`: `JSON = "json"`, `TEXT = "text"`
- `hscaffold.module.spec.check.check.SpecCheck(roots, folder=None, console=None, report_format=SpecReportFormat.TEXT, checks=None, logger=None)`, whose `check() -> ExitCode` prints in `JSON` one object `{"findings": [{"check", "line", "message", "page"}], "questions": []}` and nothing else

Module `hscaffold.command.spec.spec`: `class SpecCommand(LifecycleCommand)`, everything it has today unchanged (`CHECK_HELP` included), with:
- `FORMAT_HELP: ClassVar[str] = "Format of the report: text, or json, which asks nothing."`
- `def check(self, ctx: typer.Context, folder: Annotated[Optional[str], typer.Option("--folder", help=SpecCommand.FOLDER_HELP)] = None, report_format: Annotated[SpecReportFormat, typer.Option("--format", help=SpecCommand.FORMAT_HELP)] = SpecReportFormat.TEXT) -> None`: calls `SpecCheck(self._roots(), folder, report_format=report_format).check()` and leaves with its code; a format that is neither `text` nor `json` is a usage error, exit code 2

### <a id="k09"></a>K09: Models: the enums, the edit and the option

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/check/enums.py`
- `src/hscaffold/model/module/spec/clarification/__init__.py`
- `src/hscaffold/model/module/spec/clarification/enums.py`
- `src/hscaffold/model/module/spec/clarification/edit/__init__.py`
- `src/hscaffold/model/module/spec/clarification/edit/edit.py`
- `src/hscaffold/model/module/spec/clarification/edit/exception/__init__.py`
- `src/hscaffold/model/module/spec/clarification/edit/exception/clarification_edit_exceptions.py`
- `src/hscaffold/model/module/spec/clarification/option/__init__.py`
- `src/hscaffold/model/module/spec/clarification/option/option.py`
- `src/hscaffold/model/module/spec/clarification/option/exception/__init__.py`
- `src/hscaffold/model/module/spec/clarification/option/exception/clarification_option_exceptions.py`

**Done when:** `uv run pytest tests/model/module/spec/clarification/test_enums.py tests/model/module/spec/clarification/edit tests/model/module/spec/clarification/option tests/model/module/spec/check -n 2`, `uv run ruff check src/hscaffold/model/module/spec`, `uv run mypy src/hscaffold/model/module/spec` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write the enums, `ClarificationEdit` and `ClarificationOption` of the interface below, so that the tests of K01 pass.

Specifications: E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), repository layout (docs/specs/03-technical/repository-layout.md). Rules: AGENT.md, its first section (models never log, kebab-case data, no `@classmethod`), then "Pydantic models", "Exceptions", "Messages" and "Data and enums". Use the `exception-and-log-messages` skill for each `raise`.

Follow `src/hscaffold/model/module/spec/check/finding/` for the shape of a model and its exceptions, and `src/hscaffold/model/engine/orchestrator/limit/credit/grant/grant.py` for the kebab-case aliases. In `check/enums.py`, only add `SpecReportFormat` after `SpecCheckName`.

Interface (the tests and the code meet on it): All models: pydantic `BaseModel`, `ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True, validate_default=True)`. A required field has no default: leaving it out raises pydantic's `ValidationError`, giving it `None` raises the field's own exception. Every exception is built with `(cause, action)`.

Module `hscaffold.model.module.spec.check.enums` (existing, `SpecCheckName` unchanged, one enum added after it):
- `@unique class SpecReportFormat(StrEnum)`: `JSON = "json"`, `TEXT = "text"`

Module `hscaffold.model.module.spec.clarification.enums`, in this order:
- `@unique class ClarificationAnswer(StrEnum)`: `KEEP = "keep"`, `SKIP = "skip"`
- `@unique class ClarificationCheck(StrEnum)`: `CONTRADICTION = "contradiction"`, `DATA_MODEL = "data-model"`, `DRIFT = "drift"`, `GLOSSARY = "glossary"`, `MEASURE = "measure"`, `WORDING = "wording"`
- `@unique class ClarificationMode(StrEnum)`: `ASKED = "asked"`, `WARNING = "warning"`

Module `hscaffold.model.module.spec.clarification.edit.edit`: `class ClarificationEdit(BaseModel)`, the replacement of one line of one page
- `LINE_MIN: ClassVar[int] = 1`
- `page: str` required: stripped relative path with `/` that stays in the specifications folder (same rule as `SpecFinding.page`: no empty value, backslash, leading `/`, drive letter, empty, `.` or `..` segment)
- `line: int` required: an integer of at least `LINE_MIN`, never a bool or a text
- `before: str` required: the exact line, kept unstripped, may be empty, no `\r` and no `\n`
- `after: str` required: the text that replaces it, kept unstripped, may be empty, may hold `\n`, no `\r`
- `@model_validator(mode="after")`: refuses `after == before`

Package `hscaffold.model.module.spec.clarification.edit.exception` (file `clarification_edit_exceptions.py`, sorted `__all__`):
- `SEInvalidClarificationEditException(SEInvalidModelException)`, then its subclasses `SEClarificationEditInvalidAfter`, `SEClarificationEditInvalidBefore`, `SEClarificationEditInvalidLine`, `SEClarificationEditInvalidPage`, `SEClarificationEditUnchanged`

Module `hscaffold.model.module.spec.clarification.option.option`: `class ClarificationOption(BaseModel)`
- `label: str` required: stripped, not empty, one line
- `reason: Optional[str] = None`: why it is proposed, stripped, not empty, one line
- `edit: Optional[ClarificationEdit] = None`: the edit it would make, an instance or a mapping of one, `None` when it leaves the text as it is
- `free: bool = False`: whether the person writes the new text of the line; `None` becomes `False`, anything but a bool is refused
- `@model_validator(mode="after")`: refuses `free` with an `edit`

Package `hscaffold.model.module.spec.clarification.option.exception` (file `clarification_option_exceptions.py`, sorted `__all__`):
- `SEInvalidClarificationOptionException(SEInvalidModelException)`, then its subclasses `SEClarificationOptionFreeWithEdit`, `SEClarificationOptionInvalidEdit` (neither an edit nor a mapping), `SEClarificationOptionInvalidFree`, `SEClarificationOptionInvalidLabel`, `SEClarificationOptionInvalidReason`

### <a id="k10"></a>K10: Models: the finding and the question

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K09](#k09) | [K12](#k12), [K13](#k13), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/clarification/finding/__init__.py`
- `src/hscaffold/model/module/spec/clarification/finding/finding.py`
- `src/hscaffold/model/module/spec/clarification/finding/exception/__init__.py`
- `src/hscaffold/model/module/spec/clarification/finding/exception/clarification_finding_exceptions.py`
- `src/hscaffold/model/module/spec/clarification/question/__init__.py`
- `src/hscaffold/model/module/spec/clarification/question/question.py`
- `src/hscaffold/model/module/spec/clarification/question/exception/__init__.py`
- `src/hscaffold/model/module/spec/clarification/question/exception/clarification_question_exceptions.py`

**Done when:** `uv run pytest tests/model/module/spec -n 2`, `uv run ruff check src/hscaffold/model/module/spec`, `uv run mypy src/hscaffold/model/module/spec` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `ClarificationFinding` and `ClarificationQuestion` of the interface below, so that the tests of K02 pass. The refusal of fewer than two options, and of a recommended option that is not first, is acceptance criterion 4: it marks a bug of the check that built the question.

Specifications: E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). Rules: AGENT.md, its first section (models never log, kebab-case data, no `@classmethod`), then "Pydantic models", "Exceptions" and "Messages". Use the `exception-and-log-messages` skill for each `raise`.

`answered` and `warned` build the new question through validation (`model_validate`), never `model_copy`, which checks nothing. For the time, follow `validate_taken_at` of `src/hscaffold/model/engine/orchestrator/limit/credit/grant/grant.py`.

Interface (the tests and the code meet on it): All models: pydantic `BaseModel`, `ConfigDict(extra="forbid", frozen=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True, validate_default=True)`. A required field has no default: leaving it out raises pydantic's `ValidationError`, giving it `None` raises the field's own exception. Every exception is built with `(cause, action)`.

Builds on:
- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP = "keep"`, `SKIP = "skip"`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL = "data-model"`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED = "asked"`, `WARNING = "warning"`)
- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`
- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`

Module `hscaffold.model.module.spec.clarification.finding.finding`: `class ClarificationFinding(BaseModel)`
- `LINE_MIN: ClassVar[int] = 1`, `OPTIONS_MIN: ClassVar[int] = 2`, `RECOMMENDED: ClassVar[int] = 1`
- `check: ClarificationCheck` required: a member or its value
- `page: str` required: same rule as `SpecFinding.page` (stripped relative path with `/` inside the specifications folder)
- `line: int` required: an integer of at least `LINE_MIN`, never a bool or a text
- `finding: str` required: stripped, not empty, one line
- `options: List[ClarificationOption]` required: a list of at least `OPTIONS_MIN` options, each an instance or a mapping of one
- `recommended: int = 1`: always `RECOMMENDED`, since the recommended option is listed first; `None` becomes `1`, any other value is refused

Package `hscaffold.model.module.spec.clarification.finding.exception` (file `clarification_finding_exceptions.py`, sorted `__all__`):
- `SEInvalidClarificationFindingException(SEInvalidModelException)`, then its subclasses `SEClarificationFindingInvalidCheck`, `SEClarificationFindingInvalidFinding`, `SEClarificationFindingInvalidLine`, `SEClarificationFindingInvalidOptions`, `SEClarificationFindingInvalidPage`, `SEClarificationFindingInvalidRecommended`

Module `hscaffold.model.module.spec.clarification.question.question`: `class ClarificationQuestion(ClarificationFinding)`; the inherited fields raise the exceptions of the finding
- `ID_PATTERN: ClassVar[str] = r"Q-\d{3,}"`, `DIGEST_PATTERN: ClassVar[str] = r"sha256:[0-9a-f]{64}"`
- `id: str` required: matches `ID_PATTERN` in full
- `mode: ClarificationMode` required: a member or its value
- `text_digest: str` required, key `text-digest`: the digest of the line concerned, matches `DIGEST_PATTERN` in full
- `answer: Optional[Union[int, ClarificationAnswer]] = None`: the number of an option from 1, `keep` or `skip`; never a bool; a number beyond the options is refused with `SEClarificationQuestionInvalidAnswer`
- `answered_at: Optional[datetime] = None`, key `answered-at`: a timezone-aware time or an ISO 8601 text with an offset, stored in UTC
- `applied: bool = False`: `None` becomes `False`; `True` without a number as answer is refused with `SEClarificationQuestionInvalidApplied`
- `answer` and `answered_at` are given together or not at all, else `SEClarificationQuestionAnswerIncomplete`
- `@property is_closed -> bool`: `True` when the answer is `KEEP`, when `applied` is true, or when the answer is the number of an option that has no edit and is not free; `False` otherwise
- `@property key -> Tuple[str, str, str, str]`: `(check.value, page, finding, text_digest)`, what makes two questions the same finding on the same text; the line number is not part of it
- `def answered(self, answer: Union[int, ClarificationAnswer], answered_at: datetime, applied: bool = False) -> ClarificationQuestion`: a new validated question
- `def warned(self) -> ClarificationQuestion`: a new question whose mode is `WARNING`

Package `hscaffold.model.module.spec.clarification.question.exception` (file `clarification_question_exceptions.py`, sorted `__all__`):
- `SEInvalidClarificationQuestionException(SEInvalidModelException)`, then its subclasses `SEClarificationQuestionAnswerIncomplete`, `SEClarificationQuestionInvalidAnswer`, `SEClarificationQuestionInvalidAnsweredAt`, `SEClarificationQuestionInvalidApplied`, `SEClarificationQuestionInvalidId`, `SEClarificationQuestionInvalidMode`, `SEClarificationQuestionInvalidTextDigest`

### <a id="k11"></a>K11: The edit of a specification page

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K09](#k09) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/clarification/__init__.py`
- `src/hscaffold/module/spec/clarification/edit/__init__.py`
- `src/hscaffold/module/spec/clarification/edit/edit.py`
- `src/hscaffold/module/spec/clarification/exception/__init__.py`
- `src/hscaffold/module/spec/clarification/exception/clarification_errors.py`

**Done when:** `uv run pytest tests/module/spec/clarification/edit tests/module/spec/clarification/exception -n 2`, `uv run ruff check src/hscaffold/module/spec`, `uv run mypy src/hscaffold/module/spec/clarification` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `SpecPageEdit` and the `SEClarificationError` family of the interface below, so that the tests of K03 pass. It writes one approved edit to one page, and nothing when the page is no longer what the person was shown.

Specifications: FL-F4-03, step 6 and the error "An approved edit cannot be applied" (docs/specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md), S-F4-02 (docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). Rules: AGENT.md, "Exceptions", "Messages" and "Logging" (never log the text of a page). Use the `exception-and-log-messages` skill.

Compare the line as `SpecDocument` reads it (`src/hscaffold/module/spec/tree/document/document.py`): split on `\n`, one trailing `\r` removed, a byte order mark kept. Write bytes with `TextFile.replace`, never `replace_text`, which would change the line ends of the page. The parent package `clarification/__init__.py` is yours and stays empty.

Interface (the tests and the code meet on it): Builds on:
- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`, frozen: `page` relative to the specifications folder, `line` from 1, `before` the exact line without its line end, `after` the text that replaces it, which may hold `\n`
- `hscaffold.core.file.text.text.TextFile.replace(path: Path, content: bytes) -> bool`, atomic, raises `SETextFileUnwritable` (from `hscaffold.core.file.text.exception`)

Module `hscaffold.module.spec.clarification.edit.edit`: `class SpecPageEdit`
- `def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None`: `folder` is the specifications folder
- `def lines(self, edit: ClarificationEdit) -> List[str]`: `"- " + before`, then `"+ " + line` for each line of `after` split on `\n`; reads and writes no file
- `def apply(self, edit: ClarificationEdit) -> None`: reads the bytes of `folder / edit.page` as UTF-8, splits on `\n`, compares line `edit.line` without its trailing `\r` with `before`, replaces it by `after` whose `\n` become the line end of that line, and writes the page with `TextFile.replace`. Every other byte is kept
- `apply` raises `SEClarificationEditRefused`, the page left as it was, when the page resolves outside the folder, is missing, cannot be read as UTF-8, has no such line, holds another text on that line, or cannot be written (`raise ... from error` for a caught error). Its `cause` names the page and, where it applies, the line; it never quotes the text of the page

Package `hscaffold.module.spec.clarification.exception` (file `clarification_errors.py`, sorted `__all__`), each with `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`:
- `SEClarificationError(SEError)`
- `SEClarificationEditRefused(SEClarificationError)`

### <a id="k12"></a>K12: The record of the clarification questions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K10](#k10) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/clarification/record/__init__.py`
- `src/hscaffold/module/spec/clarification/record/record.py`

**Done when:** `uv run pytest tests/module/spec/clarification/record -n 2`, `uv run ruff check src/hscaffold/module/spec`, `uv run mypy src/hscaffold/module/spec/clarification` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `ClarificationRecord` of the interface below, so that the tests of K04 pass. It is what lets a kept question stay closed for the same text, and a skipped one come back (acceptance criterion 6).

Specifications: E-F4-06, "Lifecycle", "Where it is stored" and "Format and validation" (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). Rules: AGENT.md, "One class and one file per entity" (it reads and writes), "Logging" (never log the content of a record).

A bad record never stops a check: catch the precise errors of reading, parsing and validating (`SETextFileUnreadable`, `json.JSONDecodeError`, `ValidationError`, `SEInvalidModelException`, a wrong shape), log a `WARNING` and go on. Read and write through `TextFile` of `src/hscaffold/core/file/text/text.py`. `src/hscaffold/module/spec/clarification/__init__.py` belongs to K11: do not create it.

Interface (the tests and the code meet on it): Builds on:
- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP`, `SKIP`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED`, `WARNING`)
- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`
- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`
- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion(check, page, line, finding, options, recommended=1, id: str ("Q-001"), mode: ClarificationMode, text_digest: str ("sha256:" and 64 hexadecimal characters), answer: Optional[Union[int, ClarificationAnswer]] = None, answered_at: Optional[datetime] = None, applied: bool = False)`, frozen, JSON keys in kebab-case, with `is_closed -> bool`, `key -> Tuple[str, str, str, str]` and `answered(answer, answered_at, applied=False) -> ClarificationQuestion`
- `hscaffold.core.file.text.text.TextFile.replace_text(path: Path, text: str) -> bool`, atomic, creates the missing folders, raises `SETextFileUnwritable` (from `hscaffold.core.file.text.exception`)

Module `hscaffold.module.spec.clarification.record.record`: `class ClarificationRecord`
- `FOLDER: ClassVar[str] = ".hscaffold/clarifications"`, `RUN_FORMAT: ClassVar[str] = "%Y%m%dT%H%M%S%fZ"`, `SUFFIX: ClassVar[str] = ".json"`
- `def __init__(self, root: Path, run: Optional[str] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root, `run` the name of this run, the current UTC time in `RUN_FORMAT` when `None`; writes nothing
- `@property path -> Path`: `root / FOLDER / (run + SUFFIX)`
- `def closed(self) -> Set[Tuple[str, str, str, str]]`: the `key` of every question whose `is_closed` is true in every `*.json` of the folder; an empty set when the folder does not exist; a record that cannot be used is passed over with a `WARNING` log that names the file and the type of the error only; never raises for a bad record
- `def write(self, questions: Sequence[ClarificationQuestion]) -> None`: writes `{"questions": [...], "run": "<run>"}` with `sort_keys=True`, `indent=2`, `ensure_ascii=False` and one final `\n`, each question as `model_dump(mode="json", by_alias=True)`; raises `SETextFileUnwritable`

### <a id="k13"></a>K13: The printed questions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K10](#k10) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/clarification/report/__init__.py`
- `src/hscaffold/module/spec/clarification/report/report.py`

**Done when:** `uv run pytest tests/module/spec/clarification/report tests/core/terminal/output/theme -n 2`, `uv run ruff check src/hscaffold/module/spec`, `uv run mypy src/hscaffold/module/spec/clarification` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `ClarificationReport` of the interface below, so that the tests of K05 pass. It prints and nothing else: it asks nothing, decides nothing and writes no file.

Specifications: S-F4-02 (docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md), S-F4-01, the list after the result line (docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). Rules: AGENT.md, "Logging" (log counts, never the text of a page).

Print through `TerminalConsole` only (`src/hscaffold/core/terminal/output/console/console.py`). `TerminalConsole.wrap` drops the leading and double spaces of a line it wraps: wrap the text first, then add the indent and print with `write`. The test `tests/core/terminal/output/theme/test_ownership.py` refuses the icons, markers and colour tags of the theme and any import of rich outside `core/terminal/`: use `ICON` and the roles of `ThemeRole` only. `src/hscaffold/module/spec/clarification/__init__.py` belongs to K11: do not create it.

Interface (the tests and the code meet on it): Builds on:
- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP`, `SKIP`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED`, `WARNING`)
- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`
- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`
- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion(check, page, line, finding, options, recommended=1, id, mode, text_digest, answer=None, answered_at=None, applied=False)`, with `is_closed -> bool`
- `hscaffold.core.terminal.output.console.console.TerminalConsole` (`write`, `text`, `wrap`, `probe.is_plain()`, `probe.width()`), `hscaffold.core.exception.enums.ExitCode`

Module `hscaffold.module.spec.clarification.report.report`: `class ClarificationReport`
- `ICON: ClassVar[str] = "❓"`, `WIDTH_COLS_MIN: ClassVar[int] = 80`, `INDENT: ClassVar[str] = "   "` (three spaces), `WARNING_INDENT: ClassVar[str] = "      "` (six spaces)
- `def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None`
- Narrow means `probe.width()` is known and below `WIDTH_COLS_MIN`. An indented text is wrapped to the width less its indent, and each of its lines is indented. `i` is the position of a question from 1, `n` the number of questions
- `def write_list(self, questions: Sequence[ClarificationQuestion], failure_count: int) -> None`: nothing when there is no question. Else an empty line, then the heading `{n} questions, {failure_count} failures. They are asked one by one, or printed as warnings with no terminal.` (`1 question`, `1 failure` in the singular), after `❓ ` in rich mode and after `Question  ` in plain mode. Then one line per question: rich `  line {line:<5}{check:<15}{finding}  ({page}, question {i})`, plain `Question {i}  {check}  {page}  line {line}  {finding}`
- `def write_question(self, question: ClarificationQuestion, number: int, count: int) -> None`: an empty line, then the header: rich `❓ Question {number} of {count}  ·  {check}  ·  {page}  line {line}`, plain `Question {number} of {count}  {check}  {page}  line {line}`; narrow, in both modes, the header stops after the check and `{page}  line {line}` is the next line, indented by `INDENT`. Then, indented by `INDENT`, the finding, and one line per option `{k}. {label}`, the first followed by ` (recommended)` or ` (recommended: {reason})`, the others by ` ({reason})` when they have a reason
- `def write_warnings(self, questions: Sequence[ClarificationQuestion]) -> None`: for each, `WARN  {check}  {page}:{line}  {finding}`, then `Options: 1 (recommended) {label}; 2 {label}; 3 {label}.` (a label's final full stop left out), then `Nothing was changed.`, both indented by `WARNING_INDENT`. Narrow: `WARN  {check}`, then `{page}:{line}`, then the finding, then the two same lines, all indented by `WARNING_INDENT`
- `def write_edit(self, edit: ClarificationEdit, lines: Sequence[str]) -> None`: an empty line, `Proposed edit, {page}, line {line}:`, then each line as given, never wrapped, all indented by `INDENT`
- `def write_notice(self, text: str) -> None`: `WARN  {text}`
- `def write_summary(self, questions: Sequence[ClarificationQuestion], code: ExitCode) -> None`: an empty line, then `{n} questions: {counts}. Result {result}. Exit code {number}.` (`1 question` in the singular). `counts` joins with `, ` the counts that are not zero, in this order: `{a} applied` (`applied`), `{k} kept` (closed and not applied), `{s} skipped` (answer `SKIP`), `{o} left open` (the rest). `result` is `ok` for `ExitCode.SUCCESS` and `FAIL` otherwise; `number` is `int(code)`

### <a id="k17"></a>K17: README of the specification models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K10](#k10) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/README.md`
- `src/hscaffold/model/module/spec/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/spec` was run, and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` prints nothing.

**Brief:**

Update the README of the specification models for the clarification question, and redraw its graph (TKT-29, docs/harness/rules/tkt-29.md). Use the `readme` skill for the shape, and read the code before you write about it.

Specifications to link: E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md).

Add: `ClarificationEdit`, `ClarificationOption`, `ClarificationFinding` and `ClarificationQuestion` with their fields, refusals and exceptions; the enums `ClarificationAnswer`, `ClarificationCheck`, `ClarificationMode` and `SpecReportFormat`; when a question is closed and what makes two questions the same; the new folders in the structure; a Mermaid diagram of how the four models fit together. Update the status note and the counts the text gives of the graph. Plain British English, no em dash.

### <a id="k14"></a>K14: The base of the semantic checks and the clarification flow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K11](#k11), [K12](#k12), [K13](#k13) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/check/semantic/__init__.py`
- `src/hscaffold/module/spec/check/semantic/semantic.py`
- `src/hscaffold/module/spec/clarification/clarification.py`

**Done when:** `uv run pytest tests/module/spec/clarification tests/module/spec/check/semantic/test_semantic.py -n 2`, `uv run ruff check src/hscaffold/module/spec`, `uv run mypy src/hscaffold/module/spec` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `SemanticCheck`, the base class T3.33 to T3.36 will subclass, and `SpecClarification`, the flow that raises, lists, asks and records the questions, of the interface below, so that the tests of K06 pass.

Specifications: FL-F4-03, its flowchart, steps and errors (docs/specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), S-F4-02 (docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md), E-F4-06, lifecycle (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: AGENT.md, "Logging", "Exceptions" and "File shape".

**What would cause harm if missed:** no page is written without a `y` to the edit shown; nothing here raises to `spec check` or changes its exit code; nothing is written without a terminal. The broad `except Exception` around one check is the one allowed, since its failure must be reported rather than end the run: say so under `Notes:`. `SemanticCheck` follows `StructuralCheck` (`src/hscaffold/module/spec/check/structure/structure.py`). Ask through the prompts of `src/hscaffold/core/terminal/prompt/`, and never log what was typed or the text of a page.

A file of another task that blocks you goes in `blocked_by` (TKT-19).

Interface (the tests and the code meet on it): Builds on:
- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP`, `SKIP`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED`, `WARNING`)
- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`, which refuses `after == before`
- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`
- `hscaffold.model.module.spec.clarification.finding.finding.ClarificationFinding(check, page, line, finding, options, recommended=1)`, which refuses fewer than two options and a `recommended` other than 1
- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion(ClarificationFinding)` with `id`, `mode`, `text_digest`, `answer`, `answered_at`, `applied`, `is_closed`, `key`, `answered(answer, answered_at, applied=False)`, `warned()`
- `hscaffold.module.spec.clarification.edit.edit.SpecPageEdit(folder: Path)`: `lines(edit) -> List[str]`, `apply(edit) -> None` raising `SEClarificationEditRefused` (from `hscaffold.module.spec.clarification.exception`)
- `hscaffold.module.spec.clarification.record.record.ClarificationRecord(root: Path, run: Optional[str] = None)`: `path`, `closed() -> Set[Tuple[str, str, str, str]]`, `write(questions) -> None` raising `SETextFileUnwritable`; files in `.hscaffold/clarifications/`
- `hscaffold.module.spec.clarification.report.report.ClarificationReport(console)`: `write_list(questions, failure_count)`, `write_question(question, number, count)`, `write_warnings(questions)`, `write_edit(edit, lines)`, `write_notice(text)`, `write_summary(questions, code)`
- `hscaffold.module.spec.tree.tree.SpecTree(folder: Path)` with `folder`, `paths()`, `add(path)`, `documents`; `SpecDocument` with `relative: str` and `lines: List[str]`
- `ChoicePrompt`, `ConfirmPrompt`, `TextPrompt` of `hscaffold.core.terminal.prompt`, which raise `SETerminalNonInteractiveError` when the input ends

Module `hscaffold.module.spec.check.semantic.semantic`: `class SemanticCheck(ABC)`
- `NAME: ClassVar[ClarificationCheck]`, set by each subclass
- `def __init__(self, logger: Optional[Logger] = None) -> None`
- `def _clarification(self, document: SpecDocument, line: int, finding: str, options: Sequence[ClarificationOption]) -> ClarificationFinding`: built with `document.relative` and `NAME`
- `@abstractmethod def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]`

Module `hscaffold.module.spec.clarification.clarification`: `class SpecClarification`
- `FREE_LABEL: ClassVar[str] = "Something else, I will write it"`, `CHOICE_QUESTION: ClassVar[str] = "Your choice"`, `FREE_QUESTION: ClassVar[str] = "The new text of the line"`, `WRITE_QUESTION: ClassVar[str] = "Write this edit?"`, `SKIP_KEY: ClassVar[str] = "s"`, `KEEP_KEY: ClassVar[str] = "k"`
- `def __init__(self, root: Path, tree: SpecTree, console: Optional[TerminalConsole] = None, record: Optional[ClarificationRecord] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root; writes nothing. Attributes `record`, `report`, `page_edit` and `notices: List[str]`
- `def can_ask(self) -> bool`: `True` when `console.probe.is_interactive()` and the out stream is a terminal too; a closed stream is none
- `def raise_all(self, checks: Sequence[SemanticCheck], config: HarnessConfig, asking: bool = True) -> List[ClarificationQuestion]`: runs each check in turn. A check that raises any `Exception` is logged at `WARNING` with the type of the error only, adds the notice `The {name} check stopped with {error type} and was skipped.`, and its findings are left out. The findings are sorted by page, line, check value and finding. A finding with no free option gets a last one, `ClarificationOption(label=FREE_LABEL, free=True)`. `text_digest` is `TextFile().digest` of the UTF-8 line of the tree, of an empty text when the page or line is not in the tree. A question whose `key` is in `record.closed()` is left out; `closed()` is not called when there is no finding. The rest are numbered `Q-001`, `Q-002`... in order, with the mode `ASKED` when `asking` and `can_ask()`, else `WARNING`
- `def settle(self, questions: Sequence[ClarificationQuestion], failure_count: int, code: ExitCode) -> List[ClarificationQuestion]`: prints the notices with `write_notice`. With no question it prints nothing more and gives an empty list. With questions in mode `WARNING` it calls `write_warnings`, asks nothing and writes no file. With questions in mode `ASKED` it calls `write_list`, asks each in turn, then `write_summary(questions, code)`. Gives the questions in their last state. It raises nothing for a refused edit, an unwritten record, a closed terminal or Ctrl-C, and never changes `code`
- Asking one question: `write_question`, then a `ChoicePrompt` offering the option numbers, `s` and `k`, default `1`
  - `s` answers `SKIP`; `k` answers `KEEP`
  - an option with an edit: `write_edit(edit, page_edit.lines(edit))`, then a `ConfirmPrompt` whose default is no. `y` applies it and answers the number with `applied=True`; `n`, Enter or Ctrl-C answers the number with `applied=False` and goes on to the next question
  - a free option: a `TextPrompt`, then the same steps with the edit of the question's line from its text to the text typed; a text equal to the line writes nothing and leaves `applied=False`
  - an option with neither: the number is the answer, nothing is written and the question is closed
  - `SEClarificationEditRefused`: nothing written, notice `The edit was not written: {cause} The question stays open.`, and the question keeps no answer
  - the input ends at any prompt, or Ctrl-C at the choice or at the free text: no answer for this question, no more questions, and the unanswered ones become `warned()` and print with `write_warnings`
- The record is written with all the questions after each answer, and once more when the asking stopped early and at least one was answered. It is never written when none was answered. `SETextFileUnwritable` gives one notice `The answers were not recorded: {cause}`

### <a id="k15"></a>K15: spec check raises the questions and prints JSON

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K07](#k07), [K14](#k14) | [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/check/check.py`

**Done when:** `uv run pytest tests/module/spec tests/command/spec/test_check.py tests/command/spec/test_spec.py -n 2`, `uv run ruff check src/hscaffold/module/spec`, `uv run mypy src/hscaffold/module/spec` and `uv run pytest tests/convention -n 2` pass, with no existing test changed.

**Brief:**

Make `SpecCheck` run its semantic checks after the structural ones, list their questions apart from the failures, and print JSON when asked, as the interface below pins, so that the tests of K07 pass.

Specifications: UC-F4-03, steps 8 and 9, flows 8a and 8c (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), FL-F4-03 (docs/specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md), S-F4-01 (docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: AGENT.md, "Logging" and "Docstrings and comments".

**The existing tests pass as they are** (acceptance criterion 8): `write_report` keeps its signature and its output, and a run with no semantic check prints, writes and returns what it does today. Decide the exit code from the structural findings before any question is asked. Add no semantic check here: `checks` is empty by default, and T3.33 to T3.36 bring them. Update the class docstring, whose notes say that step 8 is not run and that the run writes no file: the structural checks write none, and an approved edit and the record are written by `SpecClarification`.

Interface (the tests and the code meet on it): Builds on:
- `hscaffold.model.module.spec.check.enums.SpecReportFormat(StrEnum)`: `JSON = "json"`, `TEXT = "text"`
- `hscaffold.model.module.spec.clarification.enums.ClarificationCheck`: `CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`
- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`
- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`
- `hscaffold.model.module.spec.clarification.finding.finding.ClarificationFinding(check, page, line, finding, options, recommended=1)`
- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion`, whose JSON keys are `answer`, `answered-at`, `applied`, `check`, `finding`, `id`, `line`, `mode`, `options`, `page`, `recommended`, `text-digest`
- `hscaffold.module.spec.check.semantic.semantic.SemanticCheck(ABC)`: `NAME: ClassVar[ClarificationCheck]`, abstract `questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]`
- `hscaffold.module.spec.clarification.clarification.SpecClarification(root: Path, tree: SpecTree, console: Optional[TerminalConsole] = None)`: `raise_all(checks, config, asking=True) -> List[ClarificationQuestion]`, `settle(questions, failure_count, code) -> List[ClarificationQuestion]`. It asks only when the input and the output are both terminals. In a terminal each question starts with `Question {i} of {n}` and is answered with an option number, `s` or `k`, and an edit with `y` or `n`. With no terminal each question prints `WARN  {check}  {page}:{line}  {finding}`, then its options, then `Nothing was changed.`

Module `hscaffold.module.spec.check.check`: `class SpecCheck(SpecFlow)`, everything it has today unchanged (`COMMAND`, `FOLDER_KEY`, `MISSING_ACTION`, `ORDER`, `WIDTH_COLS_MIN`, `read()`, `findings(tree, config)`, `write_report(page_count, kind_count, findings)`), with:
- `def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger: Optional[Logger] = None) -> None`: `checks` are the semantic checks, none when `None`; attributes `report_format` and `checks: List[SemanticCheck]`
- `def read(self) -> SpecTree`: as today, but no progress line in the JSON format
- `def write_json(self, findings: Sequence[SpecFinding], questions: Sequence[ClarificationQuestion]) -> None`: one JSON object, `{"findings": [...], "questions": [...]}`, with `sort_keys=True`, `indent=2` and `ensure_ascii=True`. A finding holds `check`, `line`, `message` and `page`; a question is `model_dump(mode="json", by_alias=True)`
- `def check(self) -> ExitCode`: reads the configuration and the tree, runs the structural checks, then `SpecClarification(self.root, tree, self.console).raise_all(self.checks, config, asking=<the format is TEXT>)`. The code is `FAILURE` with one structural finding or more, else `SUCCESS`, and is decided before any question. In `JSON` it calls `write_json` only; in `TEXT` it calls `write_report`, then `settle(questions, len(findings), code)`. It raises what it raises today and nothing more

### <a id="k16"></a>K16: The --format option of spec check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K08](#k08), [K15](#k15) | [K18](#k18), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/spec/spec.py`

**Done when:** `uv run pytest tests/command/spec -n 2`, `uv run ruff check src/hscaffold/command`, `uv run mypy src/hscaffold/command` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Add `--format text|json` to `hscaffold spec check`, as the interface below pins, so that the tests of K08 pass.

Specifications: UC-F4-03, "Commands and configuration" (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), S-F4-01, actions (docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), repository layout (docs/specs/03-technical/repository-layout.md). Rules: AGENT.md, its first section: a command class holds no branch, loop, `try`, `with` or comprehension, it calls a module.

Change only `check` and the constants. Update its docstring: the usage, the JSON object with `findings` and `questions`, the questions asked in a terminal or printed as warnings, and that a question never changes the exit code. `CHECK_HELP` stays as it is: a test pins it.

Interface (the tests and the code meet on it): Builds on:
- `hscaffold.model.module.spec.check.enums.SpecReportFormat(StrEnum)`: `JSON = "json"`, `TEXT = "text"`
- `hscaffold.module.spec.check.check.SpecCheck(roots, folder=None, console=None, report_format=SpecReportFormat.TEXT, checks=None, logger=None)`, whose `check() -> ExitCode` prints in `JSON` one object `{"findings": [{"check", "line", "message", "page"}], "questions": []}` and nothing else

Module `hscaffold.command.spec.spec`: `class SpecCommand(LifecycleCommand)`, everything it has today unchanged (`CHECK_HELP` included), with:
- `FORMAT_HELP: ClassVar[str] = "Format of the report: text, or json, which asks nothing."`
- `def check(self, ctx: typer.Context, folder: Annotated[Optional[str], typer.Option("--folder", help=SpecCommand.FOLDER_HELP)] = None, report_format: Annotated[SpecReportFormat, typer.Option("--format", help=SpecCommand.FORMAT_HELP)] = SpecReportFormat.TEXT) -> None`: calls `SpecCheck(self._roots(), folder, report_format=report_format).check()` and leaves with its code; a format that is neither `text` nor `json` is a usage error, exit code 2

### <a id="k18"></a>K18: README of the specifications module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K15](#k15), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/README.md`
- `src/hscaffold/module/spec/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/spec` was run, and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec` prints nothing.

**Brief:**

Update the README of the specifications module for the clarification questions, and redraw its graph (TKT-29, docs/harness/rules/tkt-29.md). Use the `readme` skill for the shape, and read the code before you write about it. T5.28 changes this README too: start from the text merged on `develop`.

Specifications to link: BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), FL-F4-03 (docs/specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md), S-F4-02 (docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md), E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Correct what is no longer true: the status note and the check flow say the semantic checks are left out, and that the check writes no file. Say exactly what exists: the flow and its base class do, while the checks that raise questions come with T3.33 to T3.36, so `spec check` asks nothing yet.

Add: the clarification flow with its Mermaid diagram (raise, list, ask, confirm, write, record); the rules that cause harm if missed (the exit code is the structural one, no edit without a `y`, nothing asked or written with no terminal or in JSON); the record in `.hscaffold/clarifications/`, when it is written and when a question comes back; how to write a new `SemanticCheck`; the JSON report and `--format`; the rows of the classes, the errors and the structure; the tests. Plain British English, no em dash.

### <a id="k19"></a>K19: README of the commands

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command` was run, and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.

**Brief:**

Update the README of the command layer for `hscaffold spec check --format text|json`, and redraw its graph (TKT-29, docs/harness/rules/tkt-29.md). Use the `readme` skill for the shape, and read `src/hscaffold/command/spec/spec.py` before you write about it. T5.07 changes this README too: start from the text merged on `develop`.

Specifications to link: UC-F4-03 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), S-F4-02 (docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md).

Update the passages about `spec check` only: the usage examples, the option and its two values, the JSON object with `findings` and `questions`, and that a question never changes the exit code and is not asked with no terminal or in JSON. Plain British English, no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the clarification enums, the edit and the option",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/spec/clarification/test_enums.py",
      "tests/model/module/spec/clarification/edit/test_edit.py",
      "tests/model/module/spec/clarification/option/test_option.py",
      "tests/model/module/spec/check/test_enums.py"
    ],
    "brief": "Write the tests of the enums, of `ClarificationEdit` and of `ClarificationOption`, against the interface below, before the code exists.\n\nSpecifications: E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), repository layout (docs/specs/03-technical/repository-layout.md). Rules: AGENT.md, sections \"Tests\", \"Pydantic models\", \"Data and enums\".\n\nCover:\n- One `TestEnums` class per `test_enums.py`: exact members, order and values. In the existing `tests/model/module/spec/check/test_enums.py`, only ADD tests for `SpecReportFormat`; change no existing test.\n- Per model, one `Test<Model>` class with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`, in the style of `tests/model/module/spec/check/finding/test_finding.py` (read it first).\n- The edit: `before` and `after` are kept exactly, leading spaces included; `after` may hold line feeds and may be empty; a carriage return is refused; an edit that changes nothing is refused.\n- The option: label and reason are stripped, one line each; a free option that also carries an edit is refused.\n\nAssert the specific exceptions. Use no `unittest.mock`.\n\nInterface (the tests and the code meet on it): All models: pydantic `BaseModel`, `ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True, validate_default=True)`. A required field has no default: leaving it out raises pydantic's `ValidationError`, giving it `None` raises the field's own exception. Every exception is built with `(cause, action)`.\n\nModule `hscaffold.model.module.spec.check.enums` (existing, `SpecCheckName` unchanged, one enum added after it):\n- `@unique class SpecReportFormat(StrEnum)`: `JSON = \"json\"`, `TEXT = \"text\"`\n\nModule `hscaffold.model.module.spec.clarification.enums`, in this order:\n- `@unique class ClarificationAnswer(StrEnum)`: `KEEP = \"keep\"`, `SKIP = \"skip\"`\n- `@unique class ClarificationCheck(StrEnum)`: `CONTRADICTION = \"contradiction\"`, `DATA_MODEL = \"data-model\"`, `DRIFT = \"drift\"`, `GLOSSARY = \"glossary\"`, `MEASURE = \"measure\"`, `WORDING = \"wording\"`\n- `@unique class ClarificationMode(StrEnum)`: `ASKED = \"asked\"`, `WARNING = \"warning\"`\n\nModule `hscaffold.model.module.spec.clarification.edit.edit`: `class ClarificationEdit(BaseModel)`, the replacement of one line of one page\n- `LINE_MIN: ClassVar[int] = 1`\n- `page: str` required: stripped relative path with `/` that stays in the specifications folder (same rule as `SpecFinding.page`: no empty value, backslash, leading `/`, drive letter, empty, `.` or `..` segment)\n- `line: int` required: an integer of at least `LINE_MIN`, never a bool or a text\n- `before: str` required: the exact line, kept unstripped, may be empty, no `\\r` and no `\\n`\n- `after: str` required: the text that replaces it, kept unstripped, may be empty, may hold `\\n`, no `\\r`\n- `@model_validator(mode=\"after\")`: refuses `after == before`\n\nPackage `hscaffold.model.module.spec.clarification.edit.exception` (file `clarification_edit_exceptions.py`, sorted `__all__`):\n- `SEInvalidClarificationEditException(SEInvalidModelException)`, then its subclasses `SEClarificationEditInvalidAfter`, `SEClarificationEditInvalidBefore`, `SEClarificationEditInvalidLine`, `SEClarificationEditInvalidPage`, `SEClarificationEditUnchanged`\n\nModule `hscaffold.model.module.spec.clarification.option.option`: `class ClarificationOption(BaseModel)`\n- `label: str` required: stripped, not empty, one line\n- `reason: Optional[str] = None`: why it is proposed, stripped, not empty, one line\n- `edit: Optional[ClarificationEdit] = None`: the edit it would make, an instance or a mapping of one, `None` when it leaves the text as it is\n- `free: bool = False`: whether the person writes the new text of the line; `None` becomes `False`, anything but a bool is refused\n- `@model_validator(mode=\"after\")`: refuses `free` with an `edit`\n\nPackage `hscaffold.model.module.spec.clarification.option.exception` (file `clarification_option_exceptions.py`, sorted `__all__`):\n- `SEInvalidClarificationOptionException(SEInvalidModelException)`, then its subclasses `SEClarificationOptionFreeWithEdit`, `SEClarificationOptionInvalidEdit` (neither an edit nor a mapping), `SEClarificationOptionInvalidFree`, `SEClarificationOptionInvalidLabel`, `SEClarificationOptionInvalidReason`",
    "done_when": "`uv run ruff check tests/model/module/spec` and `uv run ruff format --check tests/model/module/spec` pass, and the new tests fail only because the pinned modules do not exist yet.",
    "interface": "All models: pydantic `BaseModel`, `ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True, validate_default=True)`. A required field has no default: leaving it out raises pydantic's `ValidationError`, giving it `None` raises the field's own exception. Every exception is built with `(cause, action)`.\n\nModule `hscaffold.model.module.spec.check.enums` (existing, `SpecCheckName` unchanged, one enum added after it):\n- `@unique class SpecReportFormat(StrEnum)`: `JSON = \"json\"`, `TEXT = \"text\"`\n\nModule `hscaffold.model.module.spec.clarification.enums`, in this order:\n- `@unique class ClarificationAnswer(StrEnum)`: `KEEP = \"keep\"`, `SKIP = \"skip\"`\n- `@unique class ClarificationCheck(StrEnum)`: `CONTRADICTION = \"contradiction\"`, `DATA_MODEL = \"data-model\"`, `DRIFT = \"drift\"`, `GLOSSARY = \"glossary\"`, `MEASURE = \"measure\"`, `WORDING = \"wording\"`\n- `@unique class ClarificationMode(StrEnum)`: `ASKED = \"asked\"`, `WARNING = \"warning\"`\n\nModule `hscaffold.model.module.spec.clarification.edit.edit`: `class ClarificationEdit(BaseModel)`, the replacement of one line of one page\n- `LINE_MIN: ClassVar[int] = 1`\n- `page: str` required: stripped relative path with `/` that stays in the specifications folder (same rule as `SpecFinding.page`: no empty value, backslash, leading `/`, drive letter, empty, `.` or `..` segment)\n- `line: int` required: an integer of at least `LINE_MIN`, never a bool or a text\n- `before: str` required: the exact line, kept unstripped, may be empty, no `\\r` and no `\\n`\n- `after: str` required: the text that replaces it, kept unstripped, may be empty, may hold `\\n`, no `\\r`\n- `@model_validator(mode=\"after\")`: refuses `after == before`\n\nPackage `hscaffold.model.module.spec.clarification.edit.exception` (file `clarification_edit_exceptions.py`, sorted `__all__`):\n- `SEInvalidClarificationEditException(SEInvalidModelException)`, then its subclasses `SEClarificationEditInvalidAfter`, `SEClarificationEditInvalidBefore`, `SEClarificationEditInvalidLine`, `SEClarificationEditInvalidPage`, `SEClarificationEditUnchanged`\n\nModule `hscaffold.model.module.spec.clarification.option.option`: `class ClarificationOption(BaseModel)`\n- `label: str` required: stripped, not empty, one line\n- `reason: Optional[str] = None`: why it is proposed, stripped, not empty, one line\n- `edit: Optional[ClarificationEdit] = None`: the edit it would make, an instance or a mapping of one, `None` when it leaves the text as it is\n- `free: bool = False`: whether the person writes the new text of the line; `None` becomes `False`, anything but a bool is refused\n- `@model_validator(mode=\"after\")`: refuses `free` with an `edit`\n\nPackage `hscaffold.model.module.spec.clarification.option.exception` (file `clarification_option_exceptions.py`, sorted `__all__`):\n- `SEInvalidClarificationOptionException(SEInvalidModelException)`, then its subclasses `SEClarificationOptionFreeWithEdit`, `SEClarificationOptionInvalidEdit` (neither an edit nor a mapping), `SEClarificationOptionInvalidFree`, `SEClarificationOptionInvalidLabel`, `SEClarificationOptionInvalidReason`",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the clarification finding and question",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/spec/clarification/finding/test_finding.py",
      "tests/model/module/spec/clarification/question/test_question.py"
    ],
    "brief": "Write the tests of `ClarificationFinding` (what a semantic check gives) and `ClarificationQuestion` (the finding once raised, with its ID, mode and answer), against the interface below, before the code exists.\n\nSpecifications: E-F4-06, its fields, lifecycle and \"Format and validation\" (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). Rules: AGENT.md, \"Tests\" and \"Pydantic models\".\n\nCover, with one `Test<Model>` class per file and the six tests every model gets (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`):\n- **Acceptance criterion 4**: fewer than two options, and a recommended option that is not the first, are refused, on the finding and on the question.\n- The question: the pattern of its ID, the kebab-case keys of its JSON (`answered-at`, `text-digest`), an answer outside the options, an answer without its time and a time without its answer, `applied` without a number as answer.\n- `is_closed` for each case: no answer, `skip`, `keep`, a number with its edit applied, a number with its edit declined, a number whose option has no edit, a free option not applied.\n- `key`, `answered` and `warned`: each gives a new validated question and leaves the first one unchanged.\n\nRead `tests/model/module/spec/check/finding/test_finding.py` for the style.\n\nInterface (the tests and the code meet on it): All models: pydantic `BaseModel`, `ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True, validate_default=True)`. A required field has no default: leaving it out raises pydantic's `ValidationError`, giving it `None` raises the field's own exception. Every exception is built with `(cause, action)`.\n\nBuilds on:\n- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP = \"keep\"`, `SKIP = \"skip\"`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL = \"data-model\"`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED = \"asked\"`, `WARNING = \"warning\"`)\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n\nModule `hscaffold.model.module.spec.clarification.finding.finding`: `class ClarificationFinding(BaseModel)`\n- `LINE_MIN: ClassVar[int] = 1`, `OPTIONS_MIN: ClassVar[int] = 2`, `RECOMMENDED: ClassVar[int] = 1`\n- `check: ClarificationCheck` required: a member or its value\n- `page: str` required: same rule as `SpecFinding.page` (stripped relative path with `/` inside the specifications folder)\n- `line: int` required: an integer of at least `LINE_MIN`, never a bool or a text\n- `finding: str` required: stripped, not empty, one line\n- `options: List[ClarificationOption]` required: a list of at least `OPTIONS_MIN` options, each an instance or a mapping of one\n- `recommended: int = 1`: always `RECOMMENDED`, since the recommended option is listed first; `None` becomes `1`, any other value is refused\n\nPackage `hscaffold.model.module.spec.clarification.finding.exception` (file `clarification_finding_exceptions.py`, sorted `__all__`):\n- `SEInvalidClarificationFindingException(SEInvalidModelException)`, then its subclasses `SEClarificationFindingInvalidCheck`, `SEClarificationFindingInvalidFinding`, `SEClarificationFindingInvalidLine`, `SEClarificationFindingInvalidOptions`, `SEClarificationFindingInvalidPage`, `SEClarificationFindingInvalidRecommended`\n\nModule `hscaffold.model.module.spec.clarification.question.question`: `class ClarificationQuestion(ClarificationFinding)`; the inherited fields raise the exceptions of the finding\n- `ID_PATTERN: ClassVar[str] = r\"Q-\\d{3,}\"`, `DIGEST_PATTERN: ClassVar[str] = r\"sha256:[0-9a-f]{64}\"`\n- `id: str` required: matches `ID_PATTERN` in full\n- `mode: ClarificationMode` required: a member or its value\n- `text_digest: str` required, key `text-digest`: the digest of the line concerned, matches `DIGEST_PATTERN` in full\n- `answer: Optional[Union[int, ClarificationAnswer]] = None`: the number of an option from 1, `keep` or `skip`; never a bool; a number beyond the options is refused with `SEClarificationQuestionInvalidAnswer`\n- `answered_at: Optional[datetime] = None`, key `answered-at`: a timezone-aware time or an ISO 8601 text with an offset, stored in UTC\n- `applied: bool = False`: `None` becomes `False`; `True` without a number as answer is refused with `SEClarificationQuestionInvalidApplied`\n- `answer` and `answered_at` are given together or not at all, else `SEClarificationQuestionAnswerIncomplete`\n- `@property is_closed -> bool`: `True` when the answer is `KEEP`, when `applied` is true, or when the answer is the number of an option that has no edit and is not free; `False` otherwise\n- `@property key -> Tuple[str, str, str, str]`: `(check.value, page, finding, text_digest)`, what makes two questions the same finding on the same text; the line number is not part of it\n- `def answered(self, answer: Union[int, ClarificationAnswer], answered_at: datetime, applied: bool = False) -> ClarificationQuestion`: a new validated question\n- `def warned(self) -> ClarificationQuestion`: a new question whose mode is `WARNING`\n\nPackage `hscaffold.model.module.spec.clarification.question.exception` (file `clarification_question_exceptions.py`, sorted `__all__`):\n- `SEInvalidClarificationQuestionException(SEInvalidModelException)`, then its subclasses `SEClarificationQuestionAnswerIncomplete`, `SEClarificationQuestionInvalidAnswer`, `SEClarificationQuestionInvalidAnsweredAt`, `SEClarificationQuestionInvalidApplied`, `SEClarificationQuestionInvalidId`, `SEClarificationQuestionInvalidMode`, `SEClarificationQuestionInvalidTextDigest`",
    "done_when": "`uv run ruff check tests/model/module/spec/clarification` and `uv run ruff format --check tests/model/module/spec/clarification` pass, and the new tests fail only because the pinned modules do not exist yet.",
    "interface": "All models: pydantic `BaseModel`, `ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True, validate_default=True)`. A required field has no default: leaving it out raises pydantic's `ValidationError`, giving it `None` raises the field's own exception. Every exception is built with `(cause, action)`.\n\nBuilds on:\n- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP = \"keep\"`, `SKIP = \"skip\"`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL = \"data-model\"`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED = \"asked\"`, `WARNING = \"warning\"`)\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n\nModule `hscaffold.model.module.spec.clarification.finding.finding`: `class ClarificationFinding(BaseModel)`\n- `LINE_MIN: ClassVar[int] = 1`, `OPTIONS_MIN: ClassVar[int] = 2`, `RECOMMENDED: ClassVar[int] = 1`\n- `check: ClarificationCheck` required: a member or its value\n- `page: str` required: same rule as `SpecFinding.page` (stripped relative path with `/` inside the specifications folder)\n- `line: int` required: an integer of at least `LINE_MIN`, never a bool or a text\n- `finding: str` required: stripped, not empty, one line\n- `options: List[ClarificationOption]` required: a list of at least `OPTIONS_MIN` options, each an instance or a mapping of one\n- `recommended: int = 1`: always `RECOMMENDED`, since the recommended option is listed first; `None` becomes `1`, any other value is refused\n\nPackage `hscaffold.model.module.spec.clarification.finding.exception` (file `clarification_finding_exceptions.py`, sorted `__all__`):\n- `SEInvalidClarificationFindingException(SEInvalidModelException)`, then its subclasses `SEClarificationFindingInvalidCheck`, `SEClarificationFindingInvalidFinding`, `SEClarificationFindingInvalidLine`, `SEClarificationFindingInvalidOptions`, `SEClarificationFindingInvalidPage`, `SEClarificationFindingInvalidRecommended`\n\nModule `hscaffold.model.module.spec.clarification.question.question`: `class ClarificationQuestion(ClarificationFinding)`; the inherited fields raise the exceptions of the finding\n- `ID_PATTERN: ClassVar[str] = r\"Q-\\d{3,}\"`, `DIGEST_PATTERN: ClassVar[str] = r\"sha256:[0-9a-f]{64}\"`\n- `id: str` required: matches `ID_PATTERN` in full\n- `mode: ClarificationMode` required: a member or its value\n- `text_digest: str` required, key `text-digest`: the digest of the line concerned, matches `DIGEST_PATTERN` in full\n- `answer: Optional[Union[int, ClarificationAnswer]] = None`: the number of an option from 1, `keep` or `skip`; never a bool; a number beyond the options is refused with `SEClarificationQuestionInvalidAnswer`\n- `answered_at: Optional[datetime] = None`, key `answered-at`: a timezone-aware time or an ISO 8601 text with an offset, stored in UTC\n- `applied: bool = False`: `None` becomes `False`; `True` without a number as answer is refused with `SEClarificationQuestionInvalidApplied`\n- `answer` and `answered_at` are given together or not at all, else `SEClarificationQuestionAnswerIncomplete`\n- `@property is_closed -> bool`: `True` when the answer is `KEEP`, when `applied` is true, or when the answer is the number of an option that has no edit and is not free; `False` otherwise\n- `@property key -> Tuple[str, str, str, str]`: `(check.value, page, finding, text_digest)`, what makes two questions the same finding on the same text; the line number is not part of it\n- `def answered(self, answer: Union[int, ClarificationAnswer], answered_at: datetime, applied: bool = False) -> ClarificationQuestion`: a new validated question\n- `def warned(self) -> ClarificationQuestion`: a new question whose mode is `WARNING`\n\nPackage `hscaffold.model.module.spec.clarification.question.exception` (file `clarification_question_exceptions.py`, sorted `__all__`):\n- `SEInvalidClarificationQuestionException(SEInvalidModelException)`, then its subclasses `SEClarificationQuestionAnswerIncomplete`, `SEClarificationQuestionInvalidAnswer`, `SEClarificationQuestionInvalidAnsweredAt`, `SEClarificationQuestionInvalidApplied`, `SEClarificationQuestionInvalidId`, `SEClarificationQuestionInvalidMode`, `SEClarificationQuestionInvalidTextDigest`",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the edit of a specification page",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/clarification/edit/test_edit.py",
      "tests/module/spec/clarification/exception/test_clarification_errors.py"
    ],
    "brief": "Write the tests of `SpecPageEdit`, which shows one proposed edit and writes it once the person has approved it, against the interface below, before the code exists.\n\nSpecifications: FL-F4-03, step 6 and the error \"An approved edit cannot be applied\" (docs/specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md), S-F4-02, the \"Proposed edit\" of the mock-up (docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). Rules: AGENT.md, \"Tests\" and \"Exceptions\".\n\nCover, on real files of `tmp_path`:\n- Only the line changes: every other byte stays, with LF, with CRLF, and for a last line with no line end.\n- An `after` of several lines uses the line end of the line it replaces.\n- Refused, with the file's bytes unchanged and no temporary file left: the line no longer holds `before`, the line is past the end, the page is missing, the page is not UTF-8, the page is a symbolic link to a file outside the folder (skip where links cannot be made), the write fails.\n- `lines` gives the `- ` line then one `+ ` line per line of `after`, and writes nothing.\n- The exception family: base class, exit code.\n\nInterface (the tests and the code meet on it): Builds on:\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`, frozen: `page` relative to the specifications folder, `line` from 1, `before` the exact line without its line end, `after` the text that replaces it, which may hold `\\n`\n- `hscaffold.core.file.text.text.TextFile.replace(path: Path, content: bytes) -> bool`, atomic, raises `SETextFileUnwritable` (from `hscaffold.core.file.text.exception`)\n\nModule `hscaffold.module.spec.clarification.edit.edit`: `class SpecPageEdit`\n- `def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None`: `folder` is the specifications folder\n- `def lines(self, edit: ClarificationEdit) -> List[str]`: `\"- \" + before`, then `\"+ \" + line` for each line of `after` split on `\\n`; reads and writes no file\n- `def apply(self, edit: ClarificationEdit) -> None`: reads the bytes of `folder / edit.page` as UTF-8, splits on `\\n`, compares line `edit.line` without its trailing `\\r` with `before`, replaces it by `after` whose `\\n` become the line end of that line, and writes the page with `TextFile.replace`. Every other byte is kept\n- `apply` raises `SEClarificationEditRefused`, the page left as it was, when the page resolves outside the folder, is missing, cannot be read as UTF-8, has no such line, holds another text on that line, or cannot be written (`raise ... from error` for a caught error). Its `cause` names the page and, where it applies, the line; it never quotes the text of the page\n\nPackage `hscaffold.module.spec.clarification.exception` (file `clarification_errors.py`, sorted `__all__`), each with `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`:\n- `SEClarificationError(SEError)`\n- `SEClarificationEditRefused(SEClarificationError)`",
    "done_when": "`uv run ruff check tests/module/spec/clarification` and `uv run ruff format --check tests/module/spec/clarification` pass, and the new tests fail only because the pinned modules do not exist yet.",
    "interface": "Builds on:\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`, frozen: `page` relative to the specifications folder, `line` from 1, `before` the exact line without its line end, `after` the text that replaces it, which may hold `\\n`\n- `hscaffold.core.file.text.text.TextFile.replace(path: Path, content: bytes) -> bool`, atomic, raises `SETextFileUnwritable` (from `hscaffold.core.file.text.exception`)\n\nModule `hscaffold.module.spec.clarification.edit.edit`: `class SpecPageEdit`\n- `def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None`: `folder` is the specifications folder\n- `def lines(self, edit: ClarificationEdit) -> List[str]`: `\"- \" + before`, then `\"+ \" + line` for each line of `after` split on `\\n`; reads and writes no file\n- `def apply(self, edit: ClarificationEdit) -> None`: reads the bytes of `folder / edit.page` as UTF-8, splits on `\\n`, compares line `edit.line` without its trailing `\\r` with `before`, replaces it by `after` whose `\\n` become the line end of that line, and writes the page with `TextFile.replace`. Every other byte is kept\n- `apply` raises `SEClarificationEditRefused`, the page left as it was, when the page resolves outside the folder, is missing, cannot be read as UTF-8, has no such line, holds another text on that line, or cannot be written (`raise ... from error` for a caught error). Its `cause` names the page and, where it applies, the line; it never quotes the text of the page\n\nPackage `hscaffold.module.spec.clarification.exception` (file `clarification_errors.py`, sorted `__all__`), each with `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`:\n- `SEClarificationError(SEError)`\n- `SEClarificationEditRefused(SEClarificationError)`",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the record of the clarification questions",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/clarification/record/test_record.py"
    ],
    "brief": "Write the tests of `ClarificationRecord`, the one class that writes the record of a run and reads those of the earlier runs, against the interface below, before the code exists.\n\nSpecifications: E-F4-06, \"Lifecycle\", \"Where it is stored\" and \"Format and validation\" (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), BR-F4-08, the \"keep as it is\" example (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). Rules: AGENT.md, \"Tests\".\n\nCover, on real files of `tmp_path`:\n- `write` makes `.hscaffold/clarifications/<run>.json`, valid JSON, sorted keys, one final line feed, and a second `write` of the same run replaces it.\n- `closed` holds the keys of the kept, applied and no-edit answers of every record, and never those of a skipped, warned, declined or unanswered question.\n- A missing folder gives an empty set and creates nothing.\n- A record that is not JSON, not UTF-8, of the wrong shape or holding an invalid question is passed over with a `WARNING` log (`caplog`) and the other records are still read. No log quotes the content.\n- Two records made without a run name have different names.\n- A folder that cannot be made (a file stands at `.hscaffold`) raises `SETextFileUnwritable`.\n\nInterface (the tests and the code meet on it): Builds on:\n- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP`, `SKIP`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED`, `WARNING`)\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion(check, page, line, finding, options, recommended=1, id: str (\"Q-001\"), mode: ClarificationMode, text_digest: str (\"sha256:\" and 64 hexadecimal characters), answer: Optional[Union[int, ClarificationAnswer]] = None, answered_at: Optional[datetime] = None, applied: bool = False)`, frozen, JSON keys in kebab-case, with `is_closed -> bool`, `key -> Tuple[str, str, str, str]` and `answered(answer, answered_at, applied=False) -> ClarificationQuestion`\n- `hscaffold.core.file.text.text.TextFile.replace_text(path: Path, text: str) -> bool`, atomic, creates the missing folders, raises `SETextFileUnwritable` (from `hscaffold.core.file.text.exception`)\n\nModule `hscaffold.module.spec.clarification.record.record`: `class ClarificationRecord`\n- `FOLDER: ClassVar[str] = \".hscaffold/clarifications\"`, `RUN_FORMAT: ClassVar[str] = \"%Y%m%dT%H%M%S%fZ\"`, `SUFFIX: ClassVar[str] = \".json\"`\n- `def __init__(self, root: Path, run: Optional[str] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root, `run` the name of this run, the current UTC time in `RUN_FORMAT` when `None`; writes nothing\n- `@property path -> Path`: `root / FOLDER / (run + SUFFIX)`\n- `def closed(self) -> Set[Tuple[str, str, str, str]]`: the `key` of every question whose `is_closed` is true in every `*.json` of the folder; an empty set when the folder does not exist; a record that cannot be used is passed over with a `WARNING` log that names the file and the type of the error only; never raises for a bad record\n- `def write(self, questions: Sequence[ClarificationQuestion]) -> None`: writes `{\"questions\": [...], \"run\": \"<run>\"}` with `sort_keys=True`, `indent=2`, `ensure_ascii=False` and one final `\\n`, each question as `model_dump(mode=\"json\", by_alias=True)`; raises `SETextFileUnwritable`",
    "done_when": "`uv run ruff check tests/module/spec/clarification/record` and `uv run ruff format --check tests/module/spec/clarification/record` pass, and the new tests fail only because the pinned modules do not exist yet.",
    "interface": "Builds on:\n- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP`, `SKIP`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED`, `WARNING`)\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion(check, page, line, finding, options, recommended=1, id: str (\"Q-001\"), mode: ClarificationMode, text_digest: str (\"sha256:\" and 64 hexadecimal characters), answer: Optional[Union[int, ClarificationAnswer]] = None, answered_at: Optional[datetime] = None, applied: bool = False)`, frozen, JSON keys in kebab-case, with `is_closed -> bool`, `key -> Tuple[str, str, str, str]` and `answered(answer, answered_at, applied=False) -> ClarificationQuestion`\n- `hscaffold.core.file.text.text.TextFile.replace_text(path: Path, text: str) -> bool`, atomic, creates the missing folders, raises `SETextFileUnwritable` (from `hscaffold.core.file.text.exception`)\n\nModule `hscaffold.module.spec.clarification.record.record`: `class ClarificationRecord`\n- `FOLDER: ClassVar[str] = \".hscaffold/clarifications\"`, `RUN_FORMAT: ClassVar[str] = \"%Y%m%dT%H%M%S%fZ\"`, `SUFFIX: ClassVar[str] = \".json\"`\n- `def __init__(self, root: Path, run: Optional[str] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root, `run` the name of this run, the current UTC time in `RUN_FORMAT` when `None`; writes nothing\n- `@property path -> Path`: `root / FOLDER / (run + SUFFIX)`\n- `def closed(self) -> Set[Tuple[str, str, str, str]]`: the `key` of every question whose `is_closed` is true in every `*.json` of the folder; an empty set when the folder does not exist; a record that cannot be used is passed over with a `WARNING` log that names the file and the type of the error only; never raises for a bad record\n- `def write(self, questions: Sequence[ClarificationQuestion]) -> None`: writes `{\"questions\": [...], \"run\": \"<run>\"}` with `sort_keys=True`, `indent=2`, `ensure_ascii=False` and one final `\\n`, each question as `model_dump(mode=\"json\", by_alias=True)`; raises `SETextFileUnwritable`",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the printed questions",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/clarification/report/test_report.py"
    ],
    "brief": "Write the tests of `ClarificationReport`, which prints the questions in the rich, plain and narrow layouts and never asks or writes a file, against the interface below, before the code exists.\n\nSpecifications: S-F4-02, its mock-up, states, non-interactive mode and narrow terminals (docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md), S-F4-01, the list after the result line (docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). Rules: AGENT.md, \"Tests\".\n\nBuild the consoles as `tests/module/spec/check/test_report.py` does (read it first): a `ModeProbe` over `io.StringIO` streams whose `isatty` is patched, `NO_COLOR` for plain, `COLUMNS` for the width.\n\nCover:\n- The recommended option comes first and says \"recommended\" in text, with its reason when it has one.\n- The exact plain lines of the list, of a question, of a warning, of an edit, of a notice and of the summary, singular and plural.\n- Rich output starts the list and each question with the question icon; plain output holds no icon, no escape character and starts with `Question` or `WARN`.\n- Under 80 columns, the page and line, the finding and each option are on lines of their own, and no text is lost.\n- The summary names only the counts that are not zero, with the result and the exit code it was given, for 0 and for 1.\n- With no question, `write_list` and `write_warnings` print nothing.\n\nInterface (the tests and the code meet on it): Builds on:\n- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP`, `SKIP`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED`, `WARNING`)\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion(check, page, line, finding, options, recommended=1, id, mode, text_digest, answer=None, answered_at=None, applied=False)`, with `is_closed -> bool`\n- `hscaffold.core.terminal.output.console.console.TerminalConsole` (`write`, `text`, `wrap`, `probe.is_plain()`, `probe.width()`), `hscaffold.core.exception.enums.ExitCode`\n\nModule `hscaffold.module.spec.clarification.report.report`: `class ClarificationReport`\n- `ICON: ClassVar[str] = \"❓\"`, `WIDTH_COLS_MIN: ClassVar[int] = 80`, `INDENT: ClassVar[str] = \"   \"` (three spaces), `WARNING_INDENT: ClassVar[str] = \"      \"` (six spaces)\n- `def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None`\n- Narrow means `probe.width()` is known and below `WIDTH_COLS_MIN`. An indented text is wrapped to the width less its indent, and each of its lines is indented. `i` is the position of a question from 1, `n` the number of questions\n- `def write_list(self, questions: Sequence[ClarificationQuestion], failure_count: int) -> None`: nothing when there is no question. Else an empty line, then the heading `{n} questions, {failure_count} failures. They are asked one by one, or printed as warnings with no terminal.` (`1 question`, `1 failure` in the singular), after `❓ ` in rich mode and after `Question  ` in plain mode. Then one line per question: rich `  line {line:<5}{check:<15}{finding}  ({page}, question {i})`, plain `Question {i}  {check}  {page}  line {line}  {finding}`\n- `def write_question(self, question: ClarificationQuestion, number: int, count: int) -> None`: an empty line, then the header: rich `❓ Question {number} of {count}  ·  {check}  ·  {page}  line {line}`, plain `Question {number} of {count}  {check}  {page}  line {line}`; narrow, in both modes, the header stops after the check and `{page}  line {line}` is the next line, indented by `INDENT`. Then, indented by `INDENT`, the finding, and one line per option `{k}. {label}`, the first followed by ` (recommended)` or ` (recommended: {reason})`, the others by ` ({reason})` when they have a reason\n- `def write_warnings(self, questions: Sequence[ClarificationQuestion]) -> None`: for each, `WARN  {check}  {page}:{line}  {finding}`, then `Options: 1 (recommended) {label}; 2 {label}; 3 {label}.` (a label's final full stop left out), then `Nothing was changed.`, both indented by `WARNING_INDENT`. Narrow: `WARN  {check}`, then `{page}:{line}`, then the finding, then the two same lines, all indented by `WARNING_INDENT`\n- `def write_edit(self, edit: ClarificationEdit, lines: Sequence[str]) -> None`: an empty line, `Proposed edit, {page}, line {line}:`, then each line as given, never wrapped, all indented by `INDENT`\n- `def write_notice(self, text: str) -> None`: `WARN  {text}`\n- `def write_summary(self, questions: Sequence[ClarificationQuestion], code: ExitCode) -> None`: an empty line, then `{n} questions: {counts}. Result {result}. Exit code {number}.` (`1 question` in the singular). `counts` joins with `, ` the counts that are not zero, in this order: `{a} applied` (`applied`), `{k} kept` (closed and not applied), `{s} skipped` (answer `SKIP`), `{o} left open` (the rest). `result` is `ok` for `ExitCode.SUCCESS` and `FAIL` otherwise; `number` is `int(code)`",
    "done_when": "`uv run ruff check tests/module/spec/clarification/report` and `uv run ruff format --check tests/module/spec/clarification/report` pass, and the new tests fail only because the pinned modules do not exist yet.",
    "interface": "Builds on:\n- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP`, `SKIP`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED`, `WARNING`)\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion(check, page, line, finding, options, recommended=1, id, mode, text_digest, answer=None, answered_at=None, applied=False)`, with `is_closed -> bool`\n- `hscaffold.core.terminal.output.console.console.TerminalConsole` (`write`, `text`, `wrap`, `probe.is_plain()`, `probe.width()`), `hscaffold.core.exception.enums.ExitCode`\n\nModule `hscaffold.module.spec.clarification.report.report`: `class ClarificationReport`\n- `ICON: ClassVar[str] = \"❓\"`, `WIDTH_COLS_MIN: ClassVar[int] = 80`, `INDENT: ClassVar[str] = \"   \"` (three spaces), `WARNING_INDENT: ClassVar[str] = \"      \"` (six spaces)\n- `def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None`\n- Narrow means `probe.width()` is known and below `WIDTH_COLS_MIN`. An indented text is wrapped to the width less its indent, and each of its lines is indented. `i` is the position of a question from 1, `n` the number of questions\n- `def write_list(self, questions: Sequence[ClarificationQuestion], failure_count: int) -> None`: nothing when there is no question. Else an empty line, then the heading `{n} questions, {failure_count} failures. They are asked one by one, or printed as warnings with no terminal.` (`1 question`, `1 failure` in the singular), after `❓ ` in rich mode and after `Question  ` in plain mode. Then one line per question: rich `  line {line:<5}{check:<15}{finding}  ({page}, question {i})`, plain `Question {i}  {check}  {page}  line {line}  {finding}`\n- `def write_question(self, question: ClarificationQuestion, number: int, count: int) -> None`: an empty line, then the header: rich `❓ Question {number} of {count}  ·  {check}  ·  {page}  line {line}`, plain `Question {number} of {count}  {check}  {page}  line {line}`; narrow, in both modes, the header stops after the check and `{page}  line {line}` is the next line, indented by `INDENT`. Then, indented by `INDENT`, the finding, and one line per option `{k}. {label}`, the first followed by ` (recommended)` or ` (recommended: {reason})`, the others by ` ({reason})` when they have a reason\n- `def write_warnings(self, questions: Sequence[ClarificationQuestion]) -> None`: for each, `WARN  {check}  {page}:{line}  {finding}`, then `Options: 1 (recommended) {label}; 2 {label}; 3 {label}.` (a label's final full stop left out), then `Nothing was changed.`, both indented by `WARNING_INDENT`. Narrow: `WARN  {check}`, then `{page}:{line}`, then the finding, then the two same lines, all indented by `WARNING_INDENT`\n- `def write_edit(self, edit: ClarificationEdit, lines: Sequence[str]) -> None`: an empty line, `Proposed edit, {page}, line {line}:`, then each line as given, never wrapped, all indented by `INDENT`\n- `def write_notice(self, text: str) -> None`: `WARN  {text}`\n- `def write_summary(self, questions: Sequence[ClarificationQuestion], code: ExitCode) -> None`: an empty line, then `{n} questions: {counts}. Result {result}. Exit code {number}.` (`1 question` in the singular). `counts` joins with `, ` the counts that are not zero, in this order: `{a} applied` (`applied`), `{k} kept` (closed and not applied), `{s} skipped` (answer `SKIP`), `{o} left open` (the rest). `result` is `ok` for `ExitCode.SUCCESS` and `FAIL` otherwise; `number` is `int(code)`",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the raising, asking and applying of the questions",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/check/semantic/test_semantic.py",
      "tests/module/spec/clarification/clarification/helpers.py",
      "tests/module/spec/clarification/clarification/stand_in_check.py",
      "tests/module/spec/clarification/clarification/test_raise.py",
      "tests/module/spec/clarification/clarification/test_ask.py",
      "tests/module/spec/clarification/clarification/test_apply.py"
    ],
    "brief": "Write the tests of `SemanticCheck`, the base class of the semantic checks to come (T3.33 to T3.36), and of `SpecClarification`, the flow that raises, lists, asks and records their questions, against the interface below, before the code exists. No real semantic check ships in this ticket, so the tests use a stand-in subclass in `stand_in_check.py`.\n\nSpecifications: FL-F4-03, its steps and errors (docs/specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), S-F4-02, actions and states (docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md), E-F4-06, lifecycle (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: AGENT.md, \"Tests\".\n\nUse a real `SpecTree` over pages written in `tmp_path`, real records and a real `TerminalConsole` over `io.StringIO` streams whose `isatty` is patched (as `tests/module/spec/check/test_report.py` does). Simulate Ctrl-C by patching the input's `readline` to raise `KeyboardInterrupt`, and a closed terminal by an input that ends.\n\nCover, by file:\n- `test_raise.py`: questions sorted and numbered from `Q-001`; mode `asked` in a terminal and `warning` without one or with `asking=False`; a free option added once; a kept question not raised again, even when its line moved, but raised again once its text changes (**criterion 6**); a skipped one raised again; a check that crashes, or that builds a question with one option, is passed over with one warning and the others run; no record is read when nothing was found.\n- `test_ask.py`: one question at a time, Enter takes option 1, `s`, `k`, an answer not offered asked again; with no terminal only warnings print, nothing is asked and no file changes (**criterion 3**); an output that is no terminal asks nothing; the terminal closing, or Ctrl-C at the choice, turns the unanswered ones into warnings and keeps the answers already given.\n- `test_apply.py` (**criterion 5**): the edit is shown before the confirmation and written only on `y`; `n`, Enter, Ctrl-C and a closed terminal write nothing to the page; a free answer becomes the new text of the line after the same confirmation; an edit that cannot be applied leaves the page and the question open; a record that cannot be written prints a notice and raises nothing.\n- `test_semantic.py`: the base cannot be built without `questions`, and `_clarification` fills the page and the name of the check.\n\nThe `class-per-entity` rule refuses two classes of one folder that differ only in their last word: keep one stand-in class.\n\nInterface (the tests and the code meet on it): Builds on:\n- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP`, `SKIP`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED`, `WARNING`)\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`, which refuses `after == before`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n- `hscaffold.model.module.spec.clarification.finding.finding.ClarificationFinding(check, page, line, finding, options, recommended=1)`, which refuses fewer than two options and a `recommended` other than 1\n- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion(ClarificationFinding)` with `id`, `mode`, `text_digest`, `answer`, `answered_at`, `applied`, `is_closed`, `key`, `answered(answer, answered_at, applied=False)`, `warned()`\n- `hscaffold.module.spec.clarification.edit.edit.SpecPageEdit(folder: Path)`: `lines(edit) -> List[str]`, `apply(edit) -> None` raising `SEClarificationEditRefused` (from `hscaffold.module.spec.clarification.exception`)\n- `hscaffold.module.spec.clarification.record.record.ClarificationRecord(root: Path, run: Optional[str] = None)`: `path`, `closed() -> Set[Tuple[str, str, str, str]]`, `write(questions) -> None` raising `SETextFileUnwritable`; files in `.hscaffold/clarifications/`\n- `hscaffold.module.spec.clarification.report.report.ClarificationReport(console)`: `write_list(questions, failure_count)`, `write_question(question, number, count)`, `write_warnings(questions)`, `write_edit(edit, lines)`, `write_notice(text)`, `write_summary(questions, code)`\n- `hscaffold.module.spec.tree.tree.SpecTree(folder: Path)` with `folder`, `paths()`, `add(path)`, `documents`; `SpecDocument` with `relative: str` and `lines: List[str]`\n- `ChoicePrompt`, `ConfirmPrompt`, `TextPrompt` of `hscaffold.core.terminal.prompt`, which raise `SETerminalNonInteractiveError` when the input ends\n\nModule `hscaffold.module.spec.check.semantic.semantic`: `class SemanticCheck(ABC)`\n- `NAME: ClassVar[ClarificationCheck]`, set by each subclass\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def _clarification(self, document: SpecDocument, line: int, finding: str, options: Sequence[ClarificationOption]) -> ClarificationFinding`: built with `document.relative` and `NAME`\n- `@abstractmethod def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]`\n\nModule `hscaffold.module.spec.clarification.clarification`: `class SpecClarification`\n- `FREE_LABEL: ClassVar[str] = \"Something else, I will write it\"`, `CHOICE_QUESTION: ClassVar[str] = \"Your choice\"`, `FREE_QUESTION: ClassVar[str] = \"The new text of the line\"`, `WRITE_QUESTION: ClassVar[str] = \"Write this edit?\"`, `SKIP_KEY: ClassVar[str] = \"s\"`, `KEEP_KEY: ClassVar[str] = \"k\"`\n- `def __init__(self, root: Path, tree: SpecTree, console: Optional[TerminalConsole] = None, record: Optional[ClarificationRecord] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root; writes nothing. Attributes `record`, `report`, `page_edit` and `notices: List[str]`\n- `def can_ask(self) -> bool`: `True` when `console.probe.is_interactive()` and the out stream is a terminal too; a closed stream is none\n- `def raise_all(self, checks: Sequence[SemanticCheck], config: HarnessConfig, asking: bool = True) -> List[ClarificationQuestion]`: runs each check in turn. A check that raises any `Exception` is logged at `WARNING` with the type of the error only, adds the notice `The {name} check stopped with {error type} and was skipped.`, and its findings are left out. The findings are sorted by page, line, check value and finding. A finding with no free option gets a last one, `ClarificationOption(label=FREE_LABEL, free=True)`. `text_digest` is `TextFile().digest` of the UTF-8 line of the tree, of an empty text when the page or line is not in the tree. A question whose `key` is in `record.closed()` is left out; `closed()` is not called when there is no finding. The rest are numbered `Q-001`, `Q-002`... in order, with the mode `ASKED` when `asking` and `can_ask()`, else `WARNING`\n- `def settle(self, questions: Sequence[ClarificationQuestion], failure_count: int, code: ExitCode) -> List[ClarificationQuestion]`: prints the notices with `write_notice`. With no question it prints nothing more and gives an empty list. With questions in mode `WARNING` it calls `write_warnings`, asks nothing and writes no file. With questions in mode `ASKED` it calls `write_list`, asks each in turn, then `write_summary(questions, code)`. Gives the questions in their last state. It raises nothing for a refused edit, an unwritten record, a closed terminal or Ctrl-C, and never changes `code`\n- Asking one question: `write_question`, then a `ChoicePrompt` offering the option numbers, `s` and `k`, default `1`\n  - `s` answers `SKIP`; `k` answers `KEEP`\n  - an option with an edit: `write_edit(edit, page_edit.lines(edit))`, then a `ConfirmPrompt` whose default is no. `y` applies it and answers the number with `applied=True`; `n`, Enter or Ctrl-C answers the number with `applied=False` and goes on to the next question\n  - a free option: a `TextPrompt`, then the same steps with the edit of the question's line from its text to the text typed; a text equal to the line writes nothing and leaves `applied=False`\n  - an option with neither: the number is the answer, nothing is written and the question is closed\n  - `SEClarificationEditRefused`: nothing written, notice `The edit was not written: {cause} The question stays open.`, and the question keeps no answer\n  - the input ends at any prompt, or Ctrl-C at the choice or at the free text: no answer for this question, no more questions, and the unanswered ones become `warned()` and print with `write_warnings`\n- The record is written with all the questions after each answer, and once more when the asking stopped early and at least one was answered. It is never written when none was answered. `SETextFileUnwritable` gives one notice `The answers were not recorded: {cause}`",
    "done_when": "`uv run ruff check tests/module/spec` and `uv run ruff format --check tests/module/spec/clarification tests/module/spec/check/semantic` pass, and the new tests fail only because the pinned modules do not exist yet.",
    "interface": "Builds on:\n- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP`, `SKIP`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED`, `WARNING`)\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`, which refuses `after == before`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n- `hscaffold.model.module.spec.clarification.finding.finding.ClarificationFinding(check, page, line, finding, options, recommended=1)`, which refuses fewer than two options and a `recommended` other than 1\n- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion(ClarificationFinding)` with `id`, `mode`, `text_digest`, `answer`, `answered_at`, `applied`, `is_closed`, `key`, `answered(answer, answered_at, applied=False)`, `warned()`\n- `hscaffold.module.spec.clarification.edit.edit.SpecPageEdit(folder: Path)`: `lines(edit) -> List[str]`, `apply(edit) -> None` raising `SEClarificationEditRefused` (from `hscaffold.module.spec.clarification.exception`)\n- `hscaffold.module.spec.clarification.record.record.ClarificationRecord(root: Path, run: Optional[str] = None)`: `path`, `closed() -> Set[Tuple[str, str, str, str]]`, `write(questions) -> None` raising `SETextFileUnwritable`; files in `.hscaffold/clarifications/`\n- `hscaffold.module.spec.clarification.report.report.ClarificationReport(console)`: `write_list(questions, failure_count)`, `write_question(question, number, count)`, `write_warnings(questions)`, `write_edit(edit, lines)`, `write_notice(text)`, `write_summary(questions, code)`\n- `hscaffold.module.spec.tree.tree.SpecTree(folder: Path)` with `folder`, `paths()`, `add(path)`, `documents`; `SpecDocument` with `relative: str` and `lines: List[str]`\n- `ChoicePrompt`, `ConfirmPrompt`, `TextPrompt` of `hscaffold.core.terminal.prompt`, which raise `SETerminalNonInteractiveError` when the input ends\n\nModule `hscaffold.module.spec.check.semantic.semantic`: `class SemanticCheck(ABC)`\n- `NAME: ClassVar[ClarificationCheck]`, set by each subclass\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def _clarification(self, document: SpecDocument, line: int, finding: str, options: Sequence[ClarificationOption]) -> ClarificationFinding`: built with `document.relative` and `NAME`\n- `@abstractmethod def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]`\n\nModule `hscaffold.module.spec.clarification.clarification`: `class SpecClarification`\n- `FREE_LABEL: ClassVar[str] = \"Something else, I will write it\"`, `CHOICE_QUESTION: ClassVar[str] = \"Your choice\"`, `FREE_QUESTION: ClassVar[str] = \"The new text of the line\"`, `WRITE_QUESTION: ClassVar[str] = \"Write this edit?\"`, `SKIP_KEY: ClassVar[str] = \"s\"`, `KEEP_KEY: ClassVar[str] = \"k\"`\n- `def __init__(self, root: Path, tree: SpecTree, console: Optional[TerminalConsole] = None, record: Optional[ClarificationRecord] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root; writes nothing. Attributes `record`, `report`, `page_edit` and `notices: List[str]`\n- `def can_ask(self) -> bool`: `True` when `console.probe.is_interactive()` and the out stream is a terminal too; a closed stream is none\n- `def raise_all(self, checks: Sequence[SemanticCheck], config: HarnessConfig, asking: bool = True) -> List[ClarificationQuestion]`: runs each check in turn. A check that raises any `Exception` is logged at `WARNING` with the type of the error only, adds the notice `The {name} check stopped with {error type} and was skipped.`, and its findings are left out. The findings are sorted by page, line, check value and finding. A finding with no free option gets a last one, `ClarificationOption(label=FREE_LABEL, free=True)`. `text_digest` is `TextFile().digest` of the UTF-8 line of the tree, of an empty text when the page or line is not in the tree. A question whose `key` is in `record.closed()` is left out; `closed()` is not called when there is no finding. The rest are numbered `Q-001`, `Q-002`... in order, with the mode `ASKED` when `asking` and `can_ask()`, else `WARNING`\n- `def settle(self, questions: Sequence[ClarificationQuestion], failure_count: int, code: ExitCode) -> List[ClarificationQuestion]`: prints the notices with `write_notice`. With no question it prints nothing more and gives an empty list. With questions in mode `WARNING` it calls `write_warnings`, asks nothing and writes no file. With questions in mode `ASKED` it calls `write_list`, asks each in turn, then `write_summary(questions, code)`. Gives the questions in their last state. It raises nothing for a refused edit, an unwritten record, a closed terminal or Ctrl-C, and never changes `code`\n- Asking one question: `write_question`, then a `ChoicePrompt` offering the option numbers, `s` and `k`, default `1`\n  - `s` answers `SKIP`; `k` answers `KEEP`\n  - an option with an edit: `write_edit(edit, page_edit.lines(edit))`, then a `ConfirmPrompt` whose default is no. `y` applies it and answers the number with `applied=True`; `n`, Enter or Ctrl-C answers the number with `applied=False` and goes on to the next question\n  - a free option: a `TextPrompt`, then the same steps with the edit of the question's line from its text to the text typed; a text equal to the line writes nothing and leaves `applied=False`\n  - an option with neither: the number is the answer, nothing is written and the question is closed\n  - `SEClarificationEditRefused`: nothing written, notice `The edit was not written: {cause} The question stays open.`, and the question keeps no answer\n  - the input ends at any prompt, or Ctrl-C at the choice or at the free text: no answer for this question, no more questions, and the unanswered ones become `warned()` and print with `write_warnings`\n- The record is written with all the questions after each answer, and once more when the asking stopped early and at least one was answered. It is never written when none was answered. `SETextFileUnwritable` gives one notice `The answers were not recorded: {cause}`",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the questions inside spec check and of its JSON report",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/check/semantic/stand_in_check.py",
      "tests/module/spec/check/semantic/test_question.py",
      "tests/module/spec/check/semantic/test_format.py"
    ],
    "brief": "Write the tests of `SpecCheck` once it runs semantic checks and can print JSON, against the interface below, before the code exists. The semantic checks are stand-ins: write one subclass of `SemanticCheck` in `stand_in_check.py`, given its findings or the error to raise.\n\nSpecifications: UC-F4-03, steps 8 and 9, flows 8a and 8c, criteria 8 and 10 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), BR-F4-08, its examples (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), FL-F4-03 (docs/specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md), S-F4-01 and S-F4-02 (docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md, docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md), D47, \"How it is proved\" (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: AGENT.md, \"Tests\".\n\nReuse `CheckProject` of `tests/module/spec/check/helpers.py` for a tree that passes (`roots()`, `replace`, `line_of`, `snapshot`, `probe`). Import it, never change it: another ticket holds that file. Change no existing test.\n\nCover:\n- **Criterion 1**: only fishy findings, in a terminal: each is a question with the recommended option first, after the result line, and the code is `SUCCESS`.\n- **Criterion 2**: one broken link and fishy findings give the code and the failure lines of the link alone, and the questions come after the failures.\n- **Criterion 3**: with no terminal, the warnings print, nothing is asked, `snapshot()` is unchanged and the code is the structural one.\n- **Criterion 6**: keep at the first run, then a second run on the same text asks nothing.\n- **Criterion 7**: JSON output parses, holds `findings` and `questions` apart, asks nothing even in a terminal, writes no file, prints no progress line and no other text, and the code is the same as in text. Page names outside ASCII survive.\n- A crash of a semantic check leaves the code and the other checks alone; in JSON the output still parses.\n- With no semantic check, the text output, the files and the code are today's.\n\nInterface (the tests and the code meet on it): Builds on:\n- `hscaffold.model.module.spec.check.enums.SpecReportFormat(StrEnum)`: `JSON = \"json\"`, `TEXT = \"text\"`\n- `hscaffold.model.module.spec.clarification.enums.ClarificationCheck`: `CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n- `hscaffold.model.module.spec.clarification.finding.finding.ClarificationFinding(check, page, line, finding, options, recommended=1)`\n- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion`, whose JSON keys are `answer`, `answered-at`, `applied`, `check`, `finding`, `id`, `line`, `mode`, `options`, `page`, `recommended`, `text-digest`\n- `hscaffold.module.spec.check.semantic.semantic.SemanticCheck(ABC)`: `NAME: ClassVar[ClarificationCheck]`, abstract `questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]`\n- `hscaffold.module.spec.clarification.clarification.SpecClarification(root: Path, tree: SpecTree, console: Optional[TerminalConsole] = None)`: `raise_all(checks, config, asking=True) -> List[ClarificationQuestion]`, `settle(questions, failure_count, code) -> List[ClarificationQuestion]`. It asks only when the input and the output are both terminals. In a terminal each question starts with `Question {i} of {n}` and is answered with an option number, `s` or `k`, and an edit with `y` or `n`. With no terminal each question prints `WARN  {check}  {page}:{line}  {finding}`, then its options, then `Nothing was changed.`\n\nModule `hscaffold.module.spec.check.check`: `class SpecCheck(SpecFlow)`, everything it has today unchanged (`COMMAND`, `FOLDER_KEY`, `MISSING_ACTION`, `ORDER`, `WIDTH_COLS_MIN`, `read()`, `findings(tree, config)`, `write_report(page_count, kind_count, findings)`), with:\n- `def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger: Optional[Logger] = None) -> None`: `checks` are the semantic checks, none when `None`; attributes `report_format` and `checks: List[SemanticCheck]`\n- `def read(self) -> SpecTree`: as today, but no progress line in the JSON format\n- `def write_json(self, findings: Sequence[SpecFinding], questions: Sequence[ClarificationQuestion]) -> None`: one JSON object, `{\"findings\": [...], \"questions\": [...]}`, with `sort_keys=True`, `indent=2` and `ensure_ascii=True`. A finding holds `check`, `line`, `message` and `page`; a question is `model_dump(mode=\"json\", by_alias=True)`\n- `def check(self) -> ExitCode`: reads the configuration and the tree, runs the structural checks, then `SpecClarification(self.root, tree, self.console).raise_all(self.checks, config, asking=<the format is TEXT>)`. The code is `FAILURE` with one structural finding or more, else `SUCCESS`, and is decided before any question. In `JSON` it calls `write_json` only; in `TEXT` it calls `write_report`, then `settle(questions, len(findings), code)`. It raises what it raises today and nothing more",
    "done_when": "`uv run ruff check tests/module/spec/check/semantic` and `uv run ruff format --check tests/module/spec/check/semantic` pass, and the new tests fail only because the pinned modules do not exist yet.",
    "interface": "Builds on:\n- `hscaffold.model.module.spec.check.enums.SpecReportFormat(StrEnum)`: `JSON = \"json\"`, `TEXT = \"text\"`\n- `hscaffold.model.module.spec.clarification.enums.ClarificationCheck`: `CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n- `hscaffold.model.module.spec.clarification.finding.finding.ClarificationFinding(check, page, line, finding, options, recommended=1)`\n- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion`, whose JSON keys are `answer`, `answered-at`, `applied`, `check`, `finding`, `id`, `line`, `mode`, `options`, `page`, `recommended`, `text-digest`\n- `hscaffold.module.spec.check.semantic.semantic.SemanticCheck(ABC)`: `NAME: ClassVar[ClarificationCheck]`, abstract `questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]`\n- `hscaffold.module.spec.clarification.clarification.SpecClarification(root: Path, tree: SpecTree, console: Optional[TerminalConsole] = None)`: `raise_all(checks, config, asking=True) -> List[ClarificationQuestion]`, `settle(questions, failure_count, code) -> List[ClarificationQuestion]`. It asks only when the input and the output are both terminals. In a terminal each question starts with `Question {i} of {n}` and is answered with an option number, `s` or `k`, and an edit with `y` or `n`. With no terminal each question prints `WARN  {check}  {page}:{line}  {finding}`, then its options, then `Nothing was changed.`\n\nModule `hscaffold.module.spec.check.check`: `class SpecCheck(SpecFlow)`, everything it has today unchanged (`COMMAND`, `FOLDER_KEY`, `MISSING_ACTION`, `ORDER`, `WIDTH_COLS_MIN`, `read()`, `findings(tree, config)`, `write_report(page_count, kind_count, findings)`), with:\n- `def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger: Optional[Logger] = None) -> None`: `checks` are the semantic checks, none when `None`; attributes `report_format` and `checks: List[SemanticCheck]`\n- `def read(self) -> SpecTree`: as today, but no progress line in the JSON format\n- `def write_json(self, findings: Sequence[SpecFinding], questions: Sequence[ClarificationQuestion]) -> None`: one JSON object, `{\"findings\": [...], \"questions\": [...]}`, with `sort_keys=True`, `indent=2` and `ensure_ascii=True`. A finding holds `check`, `line`, `message` and `page`; a question is `model_dump(mode=\"json\", by_alias=True)`\n- `def check(self) -> ExitCode`: reads the configuration and the tree, runs the structural checks, then `SpecClarification(self.root, tree, self.console).raise_all(self.checks, config, asking=<the format is TEXT>)`. The code is `FAILURE` with one structural finding or more, else `SUCCESS`, and is decided before any question. In `JSON` it calls `write_json` only; in `TEXT` it calls `write_report`, then `settle(questions, len(findings), code)`. It raises what it raises today and nothing more",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the --format option of spec check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/spec/test_format.py",
      "tests/command/spec/check/test_format.py"
    ],
    "brief": "Write the tests of `hscaffold spec check --format text|json` through the command line, against the interface below, before the code exists.\n\nSpecifications: UC-F4-03, \"Commands and configuration\", flow 8a and criterion 8 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), S-F4-01, actions (docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). Rules: AGENT.md, \"Tests\".\n\nRun the application as `tests/command/spec/test_check.py` does (read it first, change nothing in it, and write your own small project helpers in this file, in one `TestSpecCheckFormat` class). This folder then holds five Python files, its limit: add no other.\n\nCover:\n- `--format json` on a clean tree: exit code 0, standard output is JSON with two empty lists, `findings` and `questions`.\n- `--format json` on a page with a blank section: exit code 1, one finding with its page, line, check and message, and no question. Parse standard output alone, apart from standard error.\n- `--format text` and no option give the same output and the same exit code.\n- An unknown format exits 2.\n- `FORMAT_HELP` is the pinned text and the option is shown by `spec check --help`.\n\nInterface (the tests and the code meet on it): Builds on:\n- `hscaffold.model.module.spec.check.enums.SpecReportFormat(StrEnum)`: `JSON = \"json\"`, `TEXT = \"text\"`\n- `hscaffold.module.spec.check.check.SpecCheck(roots, folder=None, console=None, report_format=SpecReportFormat.TEXT, checks=None, logger=None)`, whose `check() -> ExitCode` prints in `JSON` one object `{\"findings\": [{\"check\", \"line\", \"message\", \"page\"}], \"questions\": []}` and nothing else\n\nModule `hscaffold.command.spec.spec`: `class SpecCommand(LifecycleCommand)`, everything it has today unchanged (`CHECK_HELP` included), with:\n- `FORMAT_HELP: ClassVar[str] = \"Format of the report: text, or json, which asks nothing.\"`\n- `def check(self, ctx: typer.Context, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecCommand.FOLDER_HELP)] = None, report_format: Annotated[SpecReportFormat, typer.Option(\"--format\", help=SpecCommand.FORMAT_HELP)] = SpecReportFormat.TEXT) -> None`: calls `SpecCheck(self._roots(), folder, report_format=report_format).check()` and leaves with its code; a format that is neither `text` nor `json` is a usage error, exit code 2",
    "done_when": "`uv run ruff check tests/command/spec` and `uv run ruff format --check tests/command/spec` pass, and the new tests fail only because the option does not exist yet.",
    "interface": "Builds on:\n- `hscaffold.model.module.spec.check.enums.SpecReportFormat(StrEnum)`: `JSON = \"json\"`, `TEXT = \"text\"`\n- `hscaffold.module.spec.check.check.SpecCheck(roots, folder=None, console=None, report_format=SpecReportFormat.TEXT, checks=None, logger=None)`, whose `check() -> ExitCode` prints in `JSON` one object `{\"findings\": [{\"check\", \"line\", \"message\", \"page\"}], \"questions\": []}` and nothing else\n\nModule `hscaffold.command.spec.spec`: `class SpecCommand(LifecycleCommand)`, everything it has today unchanged (`CHECK_HELP` included), with:\n- `FORMAT_HELP: ClassVar[str] = \"Format of the report: text, or json, which asks nothing.\"`\n- `def check(self, ctx: typer.Context, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecCommand.FOLDER_HELP)] = None, report_format: Annotated[SpecReportFormat, typer.Option(\"--format\", help=SpecCommand.FORMAT_HELP)] = SpecReportFormat.TEXT) -> None`: calls `SpecCheck(self._roots(), folder, report_format=report_format).check()` and leaves with its code; a format that is neither `text` nor `json` is a usage error, exit code 2",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Models: the enums, the edit and the option",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/spec/check/enums.py",
      "src/hscaffold/model/module/spec/clarification/__init__.py",
      "src/hscaffold/model/module/spec/clarification/enums.py",
      "src/hscaffold/model/module/spec/clarification/edit/__init__.py",
      "src/hscaffold/model/module/spec/clarification/edit/edit.py",
      "src/hscaffold/model/module/spec/clarification/edit/exception/__init__.py",
      "src/hscaffold/model/module/spec/clarification/edit/exception/clarification_edit_exceptions.py",
      "src/hscaffold/model/module/spec/clarification/option/__init__.py",
      "src/hscaffold/model/module/spec/clarification/option/option.py",
      "src/hscaffold/model/module/spec/clarification/option/exception/__init__.py",
      "src/hscaffold/model/module/spec/clarification/option/exception/clarification_option_exceptions.py"
    ],
    "brief": "Write the enums, `ClarificationEdit` and `ClarificationOption` of the interface below, so that the tests of K01 pass.\n\nSpecifications: E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), repository layout (docs/specs/03-technical/repository-layout.md). Rules: AGENT.md, its first section (models never log, kebab-case data, no `@classmethod`), then \"Pydantic models\", \"Exceptions\", \"Messages\" and \"Data and enums\". Use the `exception-and-log-messages` skill for each `raise`.\n\nFollow `src/hscaffold/model/module/spec/check/finding/` for the shape of a model and its exceptions, and `src/hscaffold/model/engine/orchestrator/limit/credit/grant/grant.py` for the kebab-case aliases. In `check/enums.py`, only add `SpecReportFormat` after `SpecCheckName`.\n\nInterface (the tests and the code meet on it): All models: pydantic `BaseModel`, `ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True, validate_default=True)`. A required field has no default: leaving it out raises pydantic's `ValidationError`, giving it `None` raises the field's own exception. Every exception is built with `(cause, action)`.\n\nModule `hscaffold.model.module.spec.check.enums` (existing, `SpecCheckName` unchanged, one enum added after it):\n- `@unique class SpecReportFormat(StrEnum)`: `JSON = \"json\"`, `TEXT = \"text\"`\n\nModule `hscaffold.model.module.spec.clarification.enums`, in this order:\n- `@unique class ClarificationAnswer(StrEnum)`: `KEEP = \"keep\"`, `SKIP = \"skip\"`\n- `@unique class ClarificationCheck(StrEnum)`: `CONTRADICTION = \"contradiction\"`, `DATA_MODEL = \"data-model\"`, `DRIFT = \"drift\"`, `GLOSSARY = \"glossary\"`, `MEASURE = \"measure\"`, `WORDING = \"wording\"`\n- `@unique class ClarificationMode(StrEnum)`: `ASKED = \"asked\"`, `WARNING = \"warning\"`\n\nModule `hscaffold.model.module.spec.clarification.edit.edit`: `class ClarificationEdit(BaseModel)`, the replacement of one line of one page\n- `LINE_MIN: ClassVar[int] = 1`\n- `page: str` required: stripped relative path with `/` that stays in the specifications folder (same rule as `SpecFinding.page`: no empty value, backslash, leading `/`, drive letter, empty, `.` or `..` segment)\n- `line: int` required: an integer of at least `LINE_MIN`, never a bool or a text\n- `before: str` required: the exact line, kept unstripped, may be empty, no `\\r` and no `\\n`\n- `after: str` required: the text that replaces it, kept unstripped, may be empty, may hold `\\n`, no `\\r`\n- `@model_validator(mode=\"after\")`: refuses `after == before`\n\nPackage `hscaffold.model.module.spec.clarification.edit.exception` (file `clarification_edit_exceptions.py`, sorted `__all__`):\n- `SEInvalidClarificationEditException(SEInvalidModelException)`, then its subclasses `SEClarificationEditInvalidAfter`, `SEClarificationEditInvalidBefore`, `SEClarificationEditInvalidLine`, `SEClarificationEditInvalidPage`, `SEClarificationEditUnchanged`\n\nModule `hscaffold.model.module.spec.clarification.option.option`: `class ClarificationOption(BaseModel)`\n- `label: str` required: stripped, not empty, one line\n- `reason: Optional[str] = None`: why it is proposed, stripped, not empty, one line\n- `edit: Optional[ClarificationEdit] = None`: the edit it would make, an instance or a mapping of one, `None` when it leaves the text as it is\n- `free: bool = False`: whether the person writes the new text of the line; `None` becomes `False`, anything but a bool is refused\n- `@model_validator(mode=\"after\")`: refuses `free` with an `edit`\n\nPackage `hscaffold.model.module.spec.clarification.option.exception` (file `clarification_option_exceptions.py`, sorted `__all__`):\n- `SEInvalidClarificationOptionException(SEInvalidModelException)`, then its subclasses `SEClarificationOptionFreeWithEdit`, `SEClarificationOptionInvalidEdit` (neither an edit nor a mapping), `SEClarificationOptionInvalidFree`, `SEClarificationOptionInvalidLabel`, `SEClarificationOptionInvalidReason`",
    "done_when": "`uv run pytest tests/model/module/spec/clarification/test_enums.py tests/model/module/spec/clarification/edit tests/model/module/spec/clarification/option tests/model/module/spec/check -n 2`, `uv run ruff check src/hscaffold/model/module/spec`, `uv run mypy src/hscaffold/model/module/spec` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "All models: pydantic `BaseModel`, `ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True, validate_default=True)`. A required field has no default: leaving it out raises pydantic's `ValidationError`, giving it `None` raises the field's own exception. Every exception is built with `(cause, action)`.\n\nModule `hscaffold.model.module.spec.check.enums` (existing, `SpecCheckName` unchanged, one enum added after it):\n- `@unique class SpecReportFormat(StrEnum)`: `JSON = \"json\"`, `TEXT = \"text\"`\n\nModule `hscaffold.model.module.spec.clarification.enums`, in this order:\n- `@unique class ClarificationAnswer(StrEnum)`: `KEEP = \"keep\"`, `SKIP = \"skip\"`\n- `@unique class ClarificationCheck(StrEnum)`: `CONTRADICTION = \"contradiction\"`, `DATA_MODEL = \"data-model\"`, `DRIFT = \"drift\"`, `GLOSSARY = \"glossary\"`, `MEASURE = \"measure\"`, `WORDING = \"wording\"`\n- `@unique class ClarificationMode(StrEnum)`: `ASKED = \"asked\"`, `WARNING = \"warning\"`\n\nModule `hscaffold.model.module.spec.clarification.edit.edit`: `class ClarificationEdit(BaseModel)`, the replacement of one line of one page\n- `LINE_MIN: ClassVar[int] = 1`\n- `page: str` required: stripped relative path with `/` that stays in the specifications folder (same rule as `SpecFinding.page`: no empty value, backslash, leading `/`, drive letter, empty, `.` or `..` segment)\n- `line: int` required: an integer of at least `LINE_MIN`, never a bool or a text\n- `before: str` required: the exact line, kept unstripped, may be empty, no `\\r` and no `\\n`\n- `after: str` required: the text that replaces it, kept unstripped, may be empty, may hold `\\n`, no `\\r`\n- `@model_validator(mode=\"after\")`: refuses `after == before`\n\nPackage `hscaffold.model.module.spec.clarification.edit.exception` (file `clarification_edit_exceptions.py`, sorted `__all__`):\n- `SEInvalidClarificationEditException(SEInvalidModelException)`, then its subclasses `SEClarificationEditInvalidAfter`, `SEClarificationEditInvalidBefore`, `SEClarificationEditInvalidLine`, `SEClarificationEditInvalidPage`, `SEClarificationEditUnchanged`\n\nModule `hscaffold.model.module.spec.clarification.option.option`: `class ClarificationOption(BaseModel)`\n- `label: str` required: stripped, not empty, one line\n- `reason: Optional[str] = None`: why it is proposed, stripped, not empty, one line\n- `edit: Optional[ClarificationEdit] = None`: the edit it would make, an instance or a mapping of one, `None` when it leaves the text as it is\n- `free: bool = False`: whether the person writes the new text of the line; `None` becomes `False`, anything but a bool is refused\n- `@model_validator(mode=\"after\")`: refuses `free` with an `edit`\n\nPackage `hscaffold.model.module.spec.clarification.option.exception` (file `clarification_option_exceptions.py`, sorted `__all__`):\n- `SEInvalidClarificationOptionException(SEInvalidModelException)`, then its subclasses `SEClarificationOptionFreeWithEdit`, `SEClarificationOptionInvalidEdit` (neither an edit nor a mapping), `SEClarificationOptionInvalidFree`, `SEClarificationOptionInvalidLabel`, `SEClarificationOptionInvalidReason`",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Models: the finding and the question",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09"
    ],
    "files": [
      "src/hscaffold/model/module/spec/clarification/finding/__init__.py",
      "src/hscaffold/model/module/spec/clarification/finding/finding.py",
      "src/hscaffold/model/module/spec/clarification/finding/exception/__init__.py",
      "src/hscaffold/model/module/spec/clarification/finding/exception/clarification_finding_exceptions.py",
      "src/hscaffold/model/module/spec/clarification/question/__init__.py",
      "src/hscaffold/model/module/spec/clarification/question/question.py",
      "src/hscaffold/model/module/spec/clarification/question/exception/__init__.py",
      "src/hscaffold/model/module/spec/clarification/question/exception/clarification_question_exceptions.py"
    ],
    "brief": "Write `ClarificationFinding` and `ClarificationQuestion` of the interface below, so that the tests of K02 pass. The refusal of fewer than two options, and of a recommended option that is not first, is acceptance criterion 4: it marks a bug of the check that built the question.\n\nSpecifications: E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). Rules: AGENT.md, its first section (models never log, kebab-case data, no `@classmethod`), then \"Pydantic models\", \"Exceptions\" and \"Messages\". Use the `exception-and-log-messages` skill for each `raise`.\n\n`answered` and `warned` build the new question through validation (`model_validate`), never `model_copy`, which checks nothing. For the time, follow `validate_taken_at` of `src/hscaffold/model/engine/orchestrator/limit/credit/grant/grant.py`.\n\nInterface (the tests and the code meet on it): All models: pydantic `BaseModel`, `ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True, validate_default=True)`. A required field has no default: leaving it out raises pydantic's `ValidationError`, giving it `None` raises the field's own exception. Every exception is built with `(cause, action)`.\n\nBuilds on:\n- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP = \"keep\"`, `SKIP = \"skip\"`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL = \"data-model\"`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED = \"asked\"`, `WARNING = \"warning\"`)\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n\nModule `hscaffold.model.module.spec.clarification.finding.finding`: `class ClarificationFinding(BaseModel)`\n- `LINE_MIN: ClassVar[int] = 1`, `OPTIONS_MIN: ClassVar[int] = 2`, `RECOMMENDED: ClassVar[int] = 1`\n- `check: ClarificationCheck` required: a member or its value\n- `page: str` required: same rule as `SpecFinding.page` (stripped relative path with `/` inside the specifications folder)\n- `line: int` required: an integer of at least `LINE_MIN`, never a bool or a text\n- `finding: str` required: stripped, not empty, one line\n- `options: List[ClarificationOption]` required: a list of at least `OPTIONS_MIN` options, each an instance or a mapping of one\n- `recommended: int = 1`: always `RECOMMENDED`, since the recommended option is listed first; `None` becomes `1`, any other value is refused\n\nPackage `hscaffold.model.module.spec.clarification.finding.exception` (file `clarification_finding_exceptions.py`, sorted `__all__`):\n- `SEInvalidClarificationFindingException(SEInvalidModelException)`, then its subclasses `SEClarificationFindingInvalidCheck`, `SEClarificationFindingInvalidFinding`, `SEClarificationFindingInvalidLine`, `SEClarificationFindingInvalidOptions`, `SEClarificationFindingInvalidPage`, `SEClarificationFindingInvalidRecommended`\n\nModule `hscaffold.model.module.spec.clarification.question.question`: `class ClarificationQuestion(ClarificationFinding)`; the inherited fields raise the exceptions of the finding\n- `ID_PATTERN: ClassVar[str] = r\"Q-\\d{3,}\"`, `DIGEST_PATTERN: ClassVar[str] = r\"sha256:[0-9a-f]{64}\"`\n- `id: str` required: matches `ID_PATTERN` in full\n- `mode: ClarificationMode` required: a member or its value\n- `text_digest: str` required, key `text-digest`: the digest of the line concerned, matches `DIGEST_PATTERN` in full\n- `answer: Optional[Union[int, ClarificationAnswer]] = None`: the number of an option from 1, `keep` or `skip`; never a bool; a number beyond the options is refused with `SEClarificationQuestionInvalidAnswer`\n- `answered_at: Optional[datetime] = None`, key `answered-at`: a timezone-aware time or an ISO 8601 text with an offset, stored in UTC\n- `applied: bool = False`: `None` becomes `False`; `True` without a number as answer is refused with `SEClarificationQuestionInvalidApplied`\n- `answer` and `answered_at` are given together or not at all, else `SEClarificationQuestionAnswerIncomplete`\n- `@property is_closed -> bool`: `True` when the answer is `KEEP`, when `applied` is true, or when the answer is the number of an option that has no edit and is not free; `False` otherwise\n- `@property key -> Tuple[str, str, str, str]`: `(check.value, page, finding, text_digest)`, what makes two questions the same finding on the same text; the line number is not part of it\n- `def answered(self, answer: Union[int, ClarificationAnswer], answered_at: datetime, applied: bool = False) -> ClarificationQuestion`: a new validated question\n- `def warned(self) -> ClarificationQuestion`: a new question whose mode is `WARNING`\n\nPackage `hscaffold.model.module.spec.clarification.question.exception` (file `clarification_question_exceptions.py`, sorted `__all__`):\n- `SEInvalidClarificationQuestionException(SEInvalidModelException)`, then its subclasses `SEClarificationQuestionAnswerIncomplete`, `SEClarificationQuestionInvalidAnswer`, `SEClarificationQuestionInvalidAnsweredAt`, `SEClarificationQuestionInvalidApplied`, `SEClarificationQuestionInvalidId`, `SEClarificationQuestionInvalidMode`, `SEClarificationQuestionInvalidTextDigest`",
    "done_when": "`uv run pytest tests/model/module/spec -n 2`, `uv run ruff check src/hscaffold/model/module/spec`, `uv run mypy src/hscaffold/model/module/spec` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "All models: pydantic `BaseModel`, `ConfigDict(extra=\"forbid\", frozen=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True, validate_default=True)`. A required field has no default: leaving it out raises pydantic's `ValidationError`, giving it `None` raises the field's own exception. Every exception is built with `(cause, action)`.\n\nBuilds on:\n- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP = \"keep\"`, `SKIP = \"skip\"`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL = \"data-model\"`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED = \"asked\"`, `WARNING = \"warning\"`)\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n\nModule `hscaffold.model.module.spec.clarification.finding.finding`: `class ClarificationFinding(BaseModel)`\n- `LINE_MIN: ClassVar[int] = 1`, `OPTIONS_MIN: ClassVar[int] = 2`, `RECOMMENDED: ClassVar[int] = 1`\n- `check: ClarificationCheck` required: a member or its value\n- `page: str` required: same rule as `SpecFinding.page` (stripped relative path with `/` inside the specifications folder)\n- `line: int` required: an integer of at least `LINE_MIN`, never a bool or a text\n- `finding: str` required: stripped, not empty, one line\n- `options: List[ClarificationOption]` required: a list of at least `OPTIONS_MIN` options, each an instance or a mapping of one\n- `recommended: int = 1`: always `RECOMMENDED`, since the recommended option is listed first; `None` becomes `1`, any other value is refused\n\nPackage `hscaffold.model.module.spec.clarification.finding.exception` (file `clarification_finding_exceptions.py`, sorted `__all__`):\n- `SEInvalidClarificationFindingException(SEInvalidModelException)`, then its subclasses `SEClarificationFindingInvalidCheck`, `SEClarificationFindingInvalidFinding`, `SEClarificationFindingInvalidLine`, `SEClarificationFindingInvalidOptions`, `SEClarificationFindingInvalidPage`, `SEClarificationFindingInvalidRecommended`\n\nModule `hscaffold.model.module.spec.clarification.question.question`: `class ClarificationQuestion(ClarificationFinding)`; the inherited fields raise the exceptions of the finding\n- `ID_PATTERN: ClassVar[str] = r\"Q-\\d{3,}\"`, `DIGEST_PATTERN: ClassVar[str] = r\"sha256:[0-9a-f]{64}\"`\n- `id: str` required: matches `ID_PATTERN` in full\n- `mode: ClarificationMode` required: a member or its value\n- `text_digest: str` required, key `text-digest`: the digest of the line concerned, matches `DIGEST_PATTERN` in full\n- `answer: Optional[Union[int, ClarificationAnswer]] = None`: the number of an option from 1, `keep` or `skip`; never a bool; a number beyond the options is refused with `SEClarificationQuestionInvalidAnswer`\n- `answered_at: Optional[datetime] = None`, key `answered-at`: a timezone-aware time or an ISO 8601 text with an offset, stored in UTC\n- `applied: bool = False`: `None` becomes `False`; `True` without a number as answer is refused with `SEClarificationQuestionInvalidApplied`\n- `answer` and `answered_at` are given together or not at all, else `SEClarificationQuestionAnswerIncomplete`\n- `@property is_closed -> bool`: `True` when the answer is `KEEP`, when `applied` is true, or when the answer is the number of an option that has no edit and is not free; `False` otherwise\n- `@property key -> Tuple[str, str, str, str]`: `(check.value, page, finding, text_digest)`, what makes two questions the same finding on the same text; the line number is not part of it\n- `def answered(self, answer: Union[int, ClarificationAnswer], answered_at: datetime, applied: bool = False) -> ClarificationQuestion`: a new validated question\n- `def warned(self) -> ClarificationQuestion`: a new question whose mode is `WARNING`\n\nPackage `hscaffold.model.module.spec.clarification.question.exception` (file `clarification_question_exceptions.py`, sorted `__all__`):\n- `SEInvalidClarificationQuestionException(SEInvalidModelException)`, then its subclasses `SEClarificationQuestionAnswerIncomplete`, `SEClarificationQuestionInvalidAnswer`, `SEClarificationQuestionInvalidAnsweredAt`, `SEClarificationQuestionInvalidApplied`, `SEClarificationQuestionInvalidId`, `SEClarificationQuestionInvalidMode`, `SEClarificationQuestionInvalidTextDigest`",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "The edit of a specification page",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/spec/clarification/__init__.py",
      "src/hscaffold/module/spec/clarification/edit/__init__.py",
      "src/hscaffold/module/spec/clarification/edit/edit.py",
      "src/hscaffold/module/spec/clarification/exception/__init__.py",
      "src/hscaffold/module/spec/clarification/exception/clarification_errors.py"
    ],
    "brief": "Write `SpecPageEdit` and the `SEClarificationError` family of the interface below, so that the tests of K03 pass. It writes one approved edit to one page, and nothing when the page is no longer what the person was shown.\n\nSpecifications: FL-F4-03, step 6 and the error \"An approved edit cannot be applied\" (docs/specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md), S-F4-02 (docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). Rules: AGENT.md, \"Exceptions\", \"Messages\" and \"Logging\" (never log the text of a page). Use the `exception-and-log-messages` skill.\n\nCompare the line as `SpecDocument` reads it (`src/hscaffold/module/spec/tree/document/document.py`): split on `\\n`, one trailing `\\r` removed, a byte order mark kept. Write bytes with `TextFile.replace`, never `replace_text`, which would change the line ends of the page. The parent package `clarification/__init__.py` is yours and stays empty.\n\nInterface (the tests and the code meet on it): Builds on:\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`, frozen: `page` relative to the specifications folder, `line` from 1, `before` the exact line without its line end, `after` the text that replaces it, which may hold `\\n`\n- `hscaffold.core.file.text.text.TextFile.replace(path: Path, content: bytes) -> bool`, atomic, raises `SETextFileUnwritable` (from `hscaffold.core.file.text.exception`)\n\nModule `hscaffold.module.spec.clarification.edit.edit`: `class SpecPageEdit`\n- `def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None`: `folder` is the specifications folder\n- `def lines(self, edit: ClarificationEdit) -> List[str]`: `\"- \" + before`, then `\"+ \" + line` for each line of `after` split on `\\n`; reads and writes no file\n- `def apply(self, edit: ClarificationEdit) -> None`: reads the bytes of `folder / edit.page` as UTF-8, splits on `\\n`, compares line `edit.line` without its trailing `\\r` with `before`, replaces it by `after` whose `\\n` become the line end of that line, and writes the page with `TextFile.replace`. Every other byte is kept\n- `apply` raises `SEClarificationEditRefused`, the page left as it was, when the page resolves outside the folder, is missing, cannot be read as UTF-8, has no such line, holds another text on that line, or cannot be written (`raise ... from error` for a caught error). Its `cause` names the page and, where it applies, the line; it never quotes the text of the page\n\nPackage `hscaffold.module.spec.clarification.exception` (file `clarification_errors.py`, sorted `__all__`), each with `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`:\n- `SEClarificationError(SEError)`\n- `SEClarificationEditRefused(SEClarificationError)`",
    "done_when": "`uv run pytest tests/module/spec/clarification/edit tests/module/spec/clarification/exception -n 2`, `uv run ruff check src/hscaffold/module/spec`, `uv run mypy src/hscaffold/module/spec/clarification` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Builds on:\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`, frozen: `page` relative to the specifications folder, `line` from 1, `before` the exact line without its line end, `after` the text that replaces it, which may hold `\\n`\n- `hscaffold.core.file.text.text.TextFile.replace(path: Path, content: bytes) -> bool`, atomic, raises `SETextFileUnwritable` (from `hscaffold.core.file.text.exception`)\n\nModule `hscaffold.module.spec.clarification.edit.edit`: `class SpecPageEdit`\n- `def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None`: `folder` is the specifications folder\n- `def lines(self, edit: ClarificationEdit) -> List[str]`: `\"- \" + before`, then `\"+ \" + line` for each line of `after` split on `\\n`; reads and writes no file\n- `def apply(self, edit: ClarificationEdit) -> None`: reads the bytes of `folder / edit.page` as UTF-8, splits on `\\n`, compares line `edit.line` without its trailing `\\r` with `before`, replaces it by `after` whose `\\n` become the line end of that line, and writes the page with `TextFile.replace`. Every other byte is kept\n- `apply` raises `SEClarificationEditRefused`, the page left as it was, when the page resolves outside the folder, is missing, cannot be read as UTF-8, has no such line, holds another text on that line, or cannot be written (`raise ... from error` for a caught error). Its `cause` names the page and, where it applies, the line; it never quotes the text of the page\n\nPackage `hscaffold.module.spec.clarification.exception` (file `clarification_errors.py`, sorted `__all__`), each with `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`:\n- `SEClarificationError(SEError)`\n- `SEClarificationEditRefused(SEClarificationError)`",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "The record of the clarification questions",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/spec/clarification/record/__init__.py",
      "src/hscaffold/module/spec/clarification/record/record.py"
    ],
    "brief": "Write `ClarificationRecord` of the interface below, so that the tests of K04 pass. It is what lets a kept question stay closed for the same text, and a skipped one come back (acceptance criterion 6).\n\nSpecifications: E-F4-06, \"Lifecycle\", \"Where it is stored\" and \"Format and validation\" (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). Rules: AGENT.md, \"One class and one file per entity\" (it reads and writes), \"Logging\" (never log the content of a record).\n\nA bad record never stops a check: catch the precise errors of reading, parsing and validating (`SETextFileUnreadable`, `json.JSONDecodeError`, `ValidationError`, `SEInvalidModelException`, a wrong shape), log a `WARNING` and go on. Read and write through `TextFile` of `src/hscaffold/core/file/text/text.py`. `src/hscaffold/module/spec/clarification/__init__.py` belongs to K11: do not create it.\n\nInterface (the tests and the code meet on it): Builds on:\n- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP`, `SKIP`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED`, `WARNING`)\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion(check, page, line, finding, options, recommended=1, id: str (\"Q-001\"), mode: ClarificationMode, text_digest: str (\"sha256:\" and 64 hexadecimal characters), answer: Optional[Union[int, ClarificationAnswer]] = None, answered_at: Optional[datetime] = None, applied: bool = False)`, frozen, JSON keys in kebab-case, with `is_closed -> bool`, `key -> Tuple[str, str, str, str]` and `answered(answer, answered_at, applied=False) -> ClarificationQuestion`\n- `hscaffold.core.file.text.text.TextFile.replace_text(path: Path, text: str) -> bool`, atomic, creates the missing folders, raises `SETextFileUnwritable` (from `hscaffold.core.file.text.exception`)\n\nModule `hscaffold.module.spec.clarification.record.record`: `class ClarificationRecord`\n- `FOLDER: ClassVar[str] = \".hscaffold/clarifications\"`, `RUN_FORMAT: ClassVar[str] = \"%Y%m%dT%H%M%S%fZ\"`, `SUFFIX: ClassVar[str] = \".json\"`\n- `def __init__(self, root: Path, run: Optional[str] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root, `run` the name of this run, the current UTC time in `RUN_FORMAT` when `None`; writes nothing\n- `@property path -> Path`: `root / FOLDER / (run + SUFFIX)`\n- `def closed(self) -> Set[Tuple[str, str, str, str]]`: the `key` of every question whose `is_closed` is true in every `*.json` of the folder; an empty set when the folder does not exist; a record that cannot be used is passed over with a `WARNING` log that names the file and the type of the error only; never raises for a bad record\n- `def write(self, questions: Sequence[ClarificationQuestion]) -> None`: writes `{\"questions\": [...], \"run\": \"<run>\"}` with `sort_keys=True`, `indent=2`, `ensure_ascii=False` and one final `\\n`, each question as `model_dump(mode=\"json\", by_alias=True)`; raises `SETextFileUnwritable`",
    "done_when": "`uv run pytest tests/module/spec/clarification/record -n 2`, `uv run ruff check src/hscaffold/module/spec`, `uv run mypy src/hscaffold/module/spec/clarification` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Builds on:\n- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP`, `SKIP`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED`, `WARNING`)\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion(check, page, line, finding, options, recommended=1, id: str (\"Q-001\"), mode: ClarificationMode, text_digest: str (\"sha256:\" and 64 hexadecimal characters), answer: Optional[Union[int, ClarificationAnswer]] = None, answered_at: Optional[datetime] = None, applied: bool = False)`, frozen, JSON keys in kebab-case, with `is_closed -> bool`, `key -> Tuple[str, str, str, str]` and `answered(answer, answered_at, applied=False) -> ClarificationQuestion`\n- `hscaffold.core.file.text.text.TextFile.replace_text(path: Path, text: str) -> bool`, atomic, creates the missing folders, raises `SETextFileUnwritable` (from `hscaffold.core.file.text.exception`)\n\nModule `hscaffold.module.spec.clarification.record.record`: `class ClarificationRecord`\n- `FOLDER: ClassVar[str] = \".hscaffold/clarifications\"`, `RUN_FORMAT: ClassVar[str] = \"%Y%m%dT%H%M%S%fZ\"`, `SUFFIX: ClassVar[str] = \".json\"`\n- `def __init__(self, root: Path, run: Optional[str] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root, `run` the name of this run, the current UTC time in `RUN_FORMAT` when `None`; writes nothing\n- `@property path -> Path`: `root / FOLDER / (run + SUFFIX)`\n- `def closed(self) -> Set[Tuple[str, str, str, str]]`: the `key` of every question whose `is_closed` is true in every `*.json` of the folder; an empty set when the folder does not exist; a record that cannot be used is passed over with a `WARNING` log that names the file and the type of the error only; never raises for a bad record\n- `def write(self, questions: Sequence[ClarificationQuestion]) -> None`: writes `{\"questions\": [...], \"run\": \"<run>\"}` with `sort_keys=True`, `indent=2`, `ensure_ascii=False` and one final `\\n`, each question as `model_dump(mode=\"json\", by_alias=True)`; raises `SETextFileUnwritable`",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "The printed questions",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/spec/clarification/report/__init__.py",
      "src/hscaffold/module/spec/clarification/report/report.py"
    ],
    "brief": "Write `ClarificationReport` of the interface below, so that the tests of K05 pass. It prints and nothing else: it asks nothing, decides nothing and writes no file.\n\nSpecifications: S-F4-02 (docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md), S-F4-01, the list after the result line (docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md). Rules: AGENT.md, \"Logging\" (log counts, never the text of a page).\n\nPrint through `TerminalConsole` only (`src/hscaffold/core/terminal/output/console/console.py`). `TerminalConsole.wrap` drops the leading and double spaces of a line it wraps: wrap the text first, then add the indent and print with `write`. The test `tests/core/terminal/output/theme/test_ownership.py` refuses the icons, markers and colour tags of the theme and any import of rich outside `core/terminal/`: use `ICON` and the roles of `ThemeRole` only. `src/hscaffold/module/spec/clarification/__init__.py` belongs to K11: do not create it.\n\nInterface (the tests and the code meet on it): Builds on:\n- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP`, `SKIP`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED`, `WARNING`)\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion(check, page, line, finding, options, recommended=1, id, mode, text_digest, answer=None, answered_at=None, applied=False)`, with `is_closed -> bool`\n- `hscaffold.core.terminal.output.console.console.TerminalConsole` (`write`, `text`, `wrap`, `probe.is_plain()`, `probe.width()`), `hscaffold.core.exception.enums.ExitCode`\n\nModule `hscaffold.module.spec.clarification.report.report`: `class ClarificationReport`\n- `ICON: ClassVar[str] = \"❓\"`, `WIDTH_COLS_MIN: ClassVar[int] = 80`, `INDENT: ClassVar[str] = \"   \"` (three spaces), `WARNING_INDENT: ClassVar[str] = \"      \"` (six spaces)\n- `def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None`\n- Narrow means `probe.width()` is known and below `WIDTH_COLS_MIN`. An indented text is wrapped to the width less its indent, and each of its lines is indented. `i` is the position of a question from 1, `n` the number of questions\n- `def write_list(self, questions: Sequence[ClarificationQuestion], failure_count: int) -> None`: nothing when there is no question. Else an empty line, then the heading `{n} questions, {failure_count} failures. They are asked one by one, or printed as warnings with no terminal.` (`1 question`, `1 failure` in the singular), after `❓ ` in rich mode and after `Question  ` in plain mode. Then one line per question: rich `  line {line:<5}{check:<15}{finding}  ({page}, question {i})`, plain `Question {i}  {check}  {page}  line {line}  {finding}`\n- `def write_question(self, question: ClarificationQuestion, number: int, count: int) -> None`: an empty line, then the header: rich `❓ Question {number} of {count}  ·  {check}  ·  {page}  line {line}`, plain `Question {number} of {count}  {check}  {page}  line {line}`; narrow, in both modes, the header stops after the check and `{page}  line {line}` is the next line, indented by `INDENT`. Then, indented by `INDENT`, the finding, and one line per option `{k}. {label}`, the first followed by ` (recommended)` or ` (recommended: {reason})`, the others by ` ({reason})` when they have a reason\n- `def write_warnings(self, questions: Sequence[ClarificationQuestion]) -> None`: for each, `WARN  {check}  {page}:{line}  {finding}`, then `Options: 1 (recommended) {label}; 2 {label}; 3 {label}.` (a label's final full stop left out), then `Nothing was changed.`, both indented by `WARNING_INDENT`. Narrow: `WARN  {check}`, then `{page}:{line}`, then the finding, then the two same lines, all indented by `WARNING_INDENT`\n- `def write_edit(self, edit: ClarificationEdit, lines: Sequence[str]) -> None`: an empty line, `Proposed edit, {page}, line {line}:`, then each line as given, never wrapped, all indented by `INDENT`\n- `def write_notice(self, text: str) -> None`: `WARN  {text}`\n- `def write_summary(self, questions: Sequence[ClarificationQuestion], code: ExitCode) -> None`: an empty line, then `{n} questions: {counts}. Result {result}. Exit code {number}.` (`1 question` in the singular). `counts` joins with `, ` the counts that are not zero, in this order: `{a} applied` (`applied`), `{k} kept` (closed and not applied), `{s} skipped` (answer `SKIP`), `{o} left open` (the rest). `result` is `ok` for `ExitCode.SUCCESS` and `FAIL` otherwise; `number` is `int(code)`",
    "done_when": "`uv run pytest tests/module/spec/clarification/report tests/core/terminal/output/theme -n 2`, `uv run ruff check src/hscaffold/module/spec`, `uv run mypy src/hscaffold/module/spec/clarification` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Builds on:\n- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP`, `SKIP`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED`, `WARNING`)\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion(check, page, line, finding, options, recommended=1, id, mode, text_digest, answer=None, answered_at=None, applied=False)`, with `is_closed -> bool`\n- `hscaffold.core.terminal.output.console.console.TerminalConsole` (`write`, `text`, `wrap`, `probe.is_plain()`, `probe.width()`), `hscaffold.core.exception.enums.ExitCode`\n\nModule `hscaffold.module.spec.clarification.report.report`: `class ClarificationReport`\n- `ICON: ClassVar[str] = \"❓\"`, `WIDTH_COLS_MIN: ClassVar[int] = 80`, `INDENT: ClassVar[str] = \"   \"` (three spaces), `WARNING_INDENT: ClassVar[str] = \"      \"` (six spaces)\n- `def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None`\n- Narrow means `probe.width()` is known and below `WIDTH_COLS_MIN`. An indented text is wrapped to the width less its indent, and each of its lines is indented. `i` is the position of a question from 1, `n` the number of questions\n- `def write_list(self, questions: Sequence[ClarificationQuestion], failure_count: int) -> None`: nothing when there is no question. Else an empty line, then the heading `{n} questions, {failure_count} failures. They are asked one by one, or printed as warnings with no terminal.` (`1 question`, `1 failure` in the singular), after `❓ ` in rich mode and after `Question  ` in plain mode. Then one line per question: rich `  line {line:<5}{check:<15}{finding}  ({page}, question {i})`, plain `Question {i}  {check}  {page}  line {line}  {finding}`\n- `def write_question(self, question: ClarificationQuestion, number: int, count: int) -> None`: an empty line, then the header: rich `❓ Question {number} of {count}  ·  {check}  ·  {page}  line {line}`, plain `Question {number} of {count}  {check}  {page}  line {line}`; narrow, in both modes, the header stops after the check and `{page}  line {line}` is the next line, indented by `INDENT`. Then, indented by `INDENT`, the finding, and one line per option `{k}. {label}`, the first followed by ` (recommended)` or ` (recommended: {reason})`, the others by ` ({reason})` when they have a reason\n- `def write_warnings(self, questions: Sequence[ClarificationQuestion]) -> None`: for each, `WARN  {check}  {page}:{line}  {finding}`, then `Options: 1 (recommended) {label}; 2 {label}; 3 {label}.` (a label's final full stop left out), then `Nothing was changed.`, both indented by `WARNING_INDENT`. Narrow: `WARN  {check}`, then `{page}:{line}`, then the finding, then the two same lines, all indented by `WARNING_INDENT`\n- `def write_edit(self, edit: ClarificationEdit, lines: Sequence[str]) -> None`: an empty line, `Proposed edit, {page}, line {line}:`, then each line as given, never wrapped, all indented by `INDENT`\n- `def write_notice(self, text: str) -> None`: `WARN  {text}`\n- `def write_summary(self, questions: Sequence[ClarificationQuestion], code: ExitCode) -> None`: an empty line, then `{n} questions: {counts}. Result {result}. Exit code {number}.` (`1 question` in the singular). `counts` joins with `, ` the counts that are not zero, in this order: `{a} applied` (`applied`), `{k} kept` (closed and not applied), `{s} skipped` (answer `SKIP`), `{o} left open` (the rest). `result` is `ok` for `ExitCode.SUCCESS` and `FAIL` otherwise; `number` is `int(code)`",
    "wave": 4
  },
  {
    "id": "K17",
    "title": "README of the specification models",
    "agent": "doc-writer",
    "depends_on": [
      "K10"
    ],
    "files": [
      "src/hscaffold/model/module/spec/README.md",
      "src/hscaffold/model/module/spec/.graphify/"
    ],
    "brief": "Update the README of the specification models for the clarification question, and redraw its graph (TKT-29, docs/harness/rules/tkt-29.md). Use the `readme` skill for the shape, and read the code before you write about it.\n\nSpecifications to link: E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md).\n\nAdd: `ClarificationEdit`, `ClarificationOption`, `ClarificationFinding` and `ClarificationQuestion` with their fields, refusals and exceptions; the enums `ClarificationAnswer`, `ClarificationCheck`, `ClarificationMode` and `SpecReportFormat`; when a question is closed and what makes two questions the same; the new folders in the structure; a Mermaid diagram of how the four models fit together. Update the status note and the counts the text gives of the graph. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/spec` was run, and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/spec` prints nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "The base of the semantic checks and the clarification flow",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K11",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/spec/check/semantic/__init__.py",
      "src/hscaffold/module/spec/check/semantic/semantic.py",
      "src/hscaffold/module/spec/clarification/clarification.py"
    ],
    "brief": "Write `SemanticCheck`, the base class T3.33 to T3.36 will subclass, and `SpecClarification`, the flow that raises, lists, asks and records the questions, of the interface below, so that the tests of K06 pass.\n\nSpecifications: FL-F4-03, its flowchart, steps and errors (docs/specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), S-F4-02 (docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md), E-F4-06, lifecycle (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: AGENT.md, \"Logging\", \"Exceptions\" and \"File shape\".\n\n**What would cause harm if missed:** no page is written without a `y` to the edit shown; nothing here raises to `spec check` or changes its exit code; nothing is written without a terminal. The broad `except Exception` around one check is the one allowed, since its failure must be reported rather than end the run: say so under `Notes:`. `SemanticCheck` follows `StructuralCheck` (`src/hscaffold/module/spec/check/structure/structure.py`). Ask through the prompts of `src/hscaffold/core/terminal/prompt/`, and never log what was typed or the text of a page.\n\nA file of another task that blocks you goes in `blocked_by` (TKT-19).\n\nInterface (the tests and the code meet on it): Builds on:\n- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP`, `SKIP`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED`, `WARNING`)\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`, which refuses `after == before`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n- `hscaffold.model.module.spec.clarification.finding.finding.ClarificationFinding(check, page, line, finding, options, recommended=1)`, which refuses fewer than two options and a `recommended` other than 1\n- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion(ClarificationFinding)` with `id`, `mode`, `text_digest`, `answer`, `answered_at`, `applied`, `is_closed`, `key`, `answered(answer, answered_at, applied=False)`, `warned()`\n- `hscaffold.module.spec.clarification.edit.edit.SpecPageEdit(folder: Path)`: `lines(edit) -> List[str]`, `apply(edit) -> None` raising `SEClarificationEditRefused` (from `hscaffold.module.spec.clarification.exception`)\n- `hscaffold.module.spec.clarification.record.record.ClarificationRecord(root: Path, run: Optional[str] = None)`: `path`, `closed() -> Set[Tuple[str, str, str, str]]`, `write(questions) -> None` raising `SETextFileUnwritable`; files in `.hscaffold/clarifications/`\n- `hscaffold.module.spec.clarification.report.report.ClarificationReport(console)`: `write_list(questions, failure_count)`, `write_question(question, number, count)`, `write_warnings(questions)`, `write_edit(edit, lines)`, `write_notice(text)`, `write_summary(questions, code)`\n- `hscaffold.module.spec.tree.tree.SpecTree(folder: Path)` with `folder`, `paths()`, `add(path)`, `documents`; `SpecDocument` with `relative: str` and `lines: List[str]`\n- `ChoicePrompt`, `ConfirmPrompt`, `TextPrompt` of `hscaffold.core.terminal.prompt`, which raise `SETerminalNonInteractiveError` when the input ends\n\nModule `hscaffold.module.spec.check.semantic.semantic`: `class SemanticCheck(ABC)`\n- `NAME: ClassVar[ClarificationCheck]`, set by each subclass\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def _clarification(self, document: SpecDocument, line: int, finding: str, options: Sequence[ClarificationOption]) -> ClarificationFinding`: built with `document.relative` and `NAME`\n- `@abstractmethod def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]`\n\nModule `hscaffold.module.spec.clarification.clarification`: `class SpecClarification`\n- `FREE_LABEL: ClassVar[str] = \"Something else, I will write it\"`, `CHOICE_QUESTION: ClassVar[str] = \"Your choice\"`, `FREE_QUESTION: ClassVar[str] = \"The new text of the line\"`, `WRITE_QUESTION: ClassVar[str] = \"Write this edit?\"`, `SKIP_KEY: ClassVar[str] = \"s\"`, `KEEP_KEY: ClassVar[str] = \"k\"`\n- `def __init__(self, root: Path, tree: SpecTree, console: Optional[TerminalConsole] = None, record: Optional[ClarificationRecord] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root; writes nothing. Attributes `record`, `report`, `page_edit` and `notices: List[str]`\n- `def can_ask(self) -> bool`: `True` when `console.probe.is_interactive()` and the out stream is a terminal too; a closed stream is none\n- `def raise_all(self, checks: Sequence[SemanticCheck], config: HarnessConfig, asking: bool = True) -> List[ClarificationQuestion]`: runs each check in turn. A check that raises any `Exception` is logged at `WARNING` with the type of the error only, adds the notice `The {name} check stopped with {error type} and was skipped.`, and its findings are left out. The findings are sorted by page, line, check value and finding. A finding with no free option gets a last one, `ClarificationOption(label=FREE_LABEL, free=True)`. `text_digest` is `TextFile().digest` of the UTF-8 line of the tree, of an empty text when the page or line is not in the tree. A question whose `key` is in `record.closed()` is left out; `closed()` is not called when there is no finding. The rest are numbered `Q-001`, `Q-002`... in order, with the mode `ASKED` when `asking` and `can_ask()`, else `WARNING`\n- `def settle(self, questions: Sequence[ClarificationQuestion], failure_count: int, code: ExitCode) -> List[ClarificationQuestion]`: prints the notices with `write_notice`. With no question it prints nothing more and gives an empty list. With questions in mode `WARNING` it calls `write_warnings`, asks nothing and writes no file. With questions in mode `ASKED` it calls `write_list`, asks each in turn, then `write_summary(questions, code)`. Gives the questions in their last state. It raises nothing for a refused edit, an unwritten record, a closed terminal or Ctrl-C, and never changes `code`\n- Asking one question: `write_question`, then a `ChoicePrompt` offering the option numbers, `s` and `k`, default `1`\n  - `s` answers `SKIP`; `k` answers `KEEP`\n  - an option with an edit: `write_edit(edit, page_edit.lines(edit))`, then a `ConfirmPrompt` whose default is no. `y` applies it and answers the number with `applied=True`; `n`, Enter or Ctrl-C answers the number with `applied=False` and goes on to the next question\n  - a free option: a `TextPrompt`, then the same steps with the edit of the question's line from its text to the text typed; a text equal to the line writes nothing and leaves `applied=False`\n  - an option with neither: the number is the answer, nothing is written and the question is closed\n  - `SEClarificationEditRefused`: nothing written, notice `The edit was not written: {cause} The question stays open.`, and the question keeps no answer\n  - the input ends at any prompt, or Ctrl-C at the choice or at the free text: no answer for this question, no more questions, and the unanswered ones become `warned()` and print with `write_warnings`\n- The record is written with all the questions after each answer, and once more when the asking stopped early and at least one was answered. It is never written when none was answered. `SETextFileUnwritable` gives one notice `The answers were not recorded: {cause}`",
    "done_when": "`uv run pytest tests/module/spec/clarification tests/module/spec/check/semantic/test_semantic.py -n 2`, `uv run ruff check src/hscaffold/module/spec`, `uv run mypy src/hscaffold/module/spec` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Builds on:\n- `hscaffold.model.module.spec.clarification.enums`: `ClarificationAnswer` (`KEEP`, `SKIP`), `ClarificationCheck` (`CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`), `ClarificationMode` (`ASKED`, `WARNING`)\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`, which refuses `after == before`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n- `hscaffold.model.module.spec.clarification.finding.finding.ClarificationFinding(check, page, line, finding, options, recommended=1)`, which refuses fewer than two options and a `recommended` other than 1\n- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion(ClarificationFinding)` with `id`, `mode`, `text_digest`, `answer`, `answered_at`, `applied`, `is_closed`, `key`, `answered(answer, answered_at, applied=False)`, `warned()`\n- `hscaffold.module.spec.clarification.edit.edit.SpecPageEdit(folder: Path)`: `lines(edit) -> List[str]`, `apply(edit) -> None` raising `SEClarificationEditRefused` (from `hscaffold.module.spec.clarification.exception`)\n- `hscaffold.module.spec.clarification.record.record.ClarificationRecord(root: Path, run: Optional[str] = None)`: `path`, `closed() -> Set[Tuple[str, str, str, str]]`, `write(questions) -> None` raising `SETextFileUnwritable`; files in `.hscaffold/clarifications/`\n- `hscaffold.module.spec.clarification.report.report.ClarificationReport(console)`: `write_list(questions, failure_count)`, `write_question(question, number, count)`, `write_warnings(questions)`, `write_edit(edit, lines)`, `write_notice(text)`, `write_summary(questions, code)`\n- `hscaffold.module.spec.tree.tree.SpecTree(folder: Path)` with `folder`, `paths()`, `add(path)`, `documents`; `SpecDocument` with `relative: str` and `lines: List[str]`\n- `ChoicePrompt`, `ConfirmPrompt`, `TextPrompt` of `hscaffold.core.terminal.prompt`, which raise `SETerminalNonInteractiveError` when the input ends\n\nModule `hscaffold.module.spec.check.semantic.semantic`: `class SemanticCheck(ABC)`\n- `NAME: ClassVar[ClarificationCheck]`, set by each subclass\n- `def __init__(self, logger: Optional[Logger] = None) -> None`\n- `def _clarification(self, document: SpecDocument, line: int, finding: str, options: Sequence[ClarificationOption]) -> ClarificationFinding`: built with `document.relative` and `NAME`\n- `@abstractmethod def questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]`\n\nModule `hscaffold.module.spec.clarification.clarification`: `class SpecClarification`\n- `FREE_LABEL: ClassVar[str] = \"Something else, I will write it\"`, `CHOICE_QUESTION: ClassVar[str] = \"Your choice\"`, `FREE_QUESTION: ClassVar[str] = \"The new text of the line\"`, `WRITE_QUESTION: ClassVar[str] = \"Write this edit?\"`, `SKIP_KEY: ClassVar[str] = \"s\"`, `KEEP_KEY: ClassVar[str] = \"k\"`\n- `def __init__(self, root: Path, tree: SpecTree, console: Optional[TerminalConsole] = None, record: Optional[ClarificationRecord] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root; writes nothing. Attributes `record`, `report`, `page_edit` and `notices: List[str]`\n- `def can_ask(self) -> bool`: `True` when `console.probe.is_interactive()` and the out stream is a terminal too; a closed stream is none\n- `def raise_all(self, checks: Sequence[SemanticCheck], config: HarnessConfig, asking: bool = True) -> List[ClarificationQuestion]`: runs each check in turn. A check that raises any `Exception` is logged at `WARNING` with the type of the error only, adds the notice `The {name} check stopped with {error type} and was skipped.`, and its findings are left out. The findings are sorted by page, line, check value and finding. A finding with no free option gets a last one, `ClarificationOption(label=FREE_LABEL, free=True)`. `text_digest` is `TextFile().digest` of the UTF-8 line of the tree, of an empty text when the page or line is not in the tree. A question whose `key` is in `record.closed()` is left out; `closed()` is not called when there is no finding. The rest are numbered `Q-001`, `Q-002`... in order, with the mode `ASKED` when `asking` and `can_ask()`, else `WARNING`\n- `def settle(self, questions: Sequence[ClarificationQuestion], failure_count: int, code: ExitCode) -> List[ClarificationQuestion]`: prints the notices with `write_notice`. With no question it prints nothing more and gives an empty list. With questions in mode `WARNING` it calls `write_warnings`, asks nothing and writes no file. With questions in mode `ASKED` it calls `write_list`, asks each in turn, then `write_summary(questions, code)`. Gives the questions in their last state. It raises nothing for a refused edit, an unwritten record, a closed terminal or Ctrl-C, and never changes `code`\n- Asking one question: `write_question`, then a `ChoicePrompt` offering the option numbers, `s` and `k`, default `1`\n  - `s` answers `SKIP`; `k` answers `KEEP`\n  - an option with an edit: `write_edit(edit, page_edit.lines(edit))`, then a `ConfirmPrompt` whose default is no. `y` applies it and answers the number with `applied=True`; `n`, Enter or Ctrl-C answers the number with `applied=False` and goes on to the next question\n  - a free option: a `TextPrompt`, then the same steps with the edit of the question's line from its text to the text typed; a text equal to the line writes nothing and leaves `applied=False`\n  - an option with neither: the number is the answer, nothing is written and the question is closed\n  - `SEClarificationEditRefused`: nothing written, notice `The edit was not written: {cause} The question stays open.`, and the question keeps no answer\n  - the input ends at any prompt, or Ctrl-C at the choice or at the free text: no answer for this question, no more questions, and the unanswered ones become `warned()` and print with `write_warnings`\n- The record is written with all the questions after each answer, and once more when the asking stopped early and at least one was answered. It is never written when none was answered. `SETextFileUnwritable` gives one notice `The answers were not recorded: {cause}`",
    "wave": 5
  },
  {
    "id": "K15",
    "title": "spec check raises the questions and prints JSON",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/spec/check/check.py"
    ],
    "brief": "Make `SpecCheck` run its semantic checks after the structural ones, list their questions apart from the failures, and print JSON when asked, as the interface below pins, so that the tests of K07 pass.\n\nSpecifications: UC-F4-03, steps 8 and 9, flows 8a and 8c (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), FL-F4-03 (docs/specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md), S-F4-01 (docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Rules: AGENT.md, \"Logging\" and \"Docstrings and comments\".\n\n**The existing tests pass as they are** (acceptance criterion 8): `write_report` keeps its signature and its output, and a run with no semantic check prints, writes and returns what it does today. Decide the exit code from the structural findings before any question is asked. Add no semantic check here: `checks` is empty by default, and T3.33 to T3.36 bring them. Update the class docstring, whose notes say that step 8 is not run and that the run writes no file: the structural checks write none, and an approved edit and the record are written by `SpecClarification`.\n\nInterface (the tests and the code meet on it): Builds on:\n- `hscaffold.model.module.spec.check.enums.SpecReportFormat(StrEnum)`: `JSON = \"json\"`, `TEXT = \"text\"`\n- `hscaffold.model.module.spec.clarification.enums.ClarificationCheck`: `CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n- `hscaffold.model.module.spec.clarification.finding.finding.ClarificationFinding(check, page, line, finding, options, recommended=1)`\n- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion`, whose JSON keys are `answer`, `answered-at`, `applied`, `check`, `finding`, `id`, `line`, `mode`, `options`, `page`, `recommended`, `text-digest`\n- `hscaffold.module.spec.check.semantic.semantic.SemanticCheck(ABC)`: `NAME: ClassVar[ClarificationCheck]`, abstract `questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]`\n- `hscaffold.module.spec.clarification.clarification.SpecClarification(root: Path, tree: SpecTree, console: Optional[TerminalConsole] = None)`: `raise_all(checks, config, asking=True) -> List[ClarificationQuestion]`, `settle(questions, failure_count, code) -> List[ClarificationQuestion]`. It asks only when the input and the output are both terminals. In a terminal each question starts with `Question {i} of {n}` and is answered with an option number, `s` or `k`, and an edit with `y` or `n`. With no terminal each question prints `WARN  {check}  {page}:{line}  {finding}`, then its options, then `Nothing was changed.`\n\nModule `hscaffold.module.spec.check.check`: `class SpecCheck(SpecFlow)`, everything it has today unchanged (`COMMAND`, `FOLDER_KEY`, `MISSING_ACTION`, `ORDER`, `WIDTH_COLS_MIN`, `read()`, `findings(tree, config)`, `write_report(page_count, kind_count, findings)`), with:\n- `def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger: Optional[Logger] = None) -> None`: `checks` are the semantic checks, none when `None`; attributes `report_format` and `checks: List[SemanticCheck]`\n- `def read(self) -> SpecTree`: as today, but no progress line in the JSON format\n- `def write_json(self, findings: Sequence[SpecFinding], questions: Sequence[ClarificationQuestion]) -> None`: one JSON object, `{\"findings\": [...], \"questions\": [...]}`, with `sort_keys=True`, `indent=2` and `ensure_ascii=True`. A finding holds `check`, `line`, `message` and `page`; a question is `model_dump(mode=\"json\", by_alias=True)`\n- `def check(self) -> ExitCode`: reads the configuration and the tree, runs the structural checks, then `SpecClarification(self.root, tree, self.console).raise_all(self.checks, config, asking=<the format is TEXT>)`. The code is `FAILURE` with one structural finding or more, else `SUCCESS`, and is decided before any question. In `JSON` it calls `write_json` only; in `TEXT` it calls `write_report`, then `settle(questions, len(findings), code)`. It raises what it raises today and nothing more",
    "done_when": "`uv run pytest tests/module/spec tests/command/spec/test_check.py tests/command/spec/test_spec.py -n 2`, `uv run ruff check src/hscaffold/module/spec`, `uv run mypy src/hscaffold/module/spec` and `uv run pytest tests/convention -n 2` pass, with no existing test changed.",
    "interface": "Builds on:\n- `hscaffold.model.module.spec.check.enums.SpecReportFormat(StrEnum)`: `JSON = \"json\"`, `TEXT = \"text\"`\n- `hscaffold.model.module.spec.clarification.enums.ClarificationCheck`: `CONTRADICTION`, `DATA_MODEL`, `DRIFT`, `GLOSSARY`, `MEASURE`, `WORDING`\n- `hscaffold.model.module.spec.clarification.edit.edit.ClarificationEdit(page: str, line: int, before: str, after: str)`\n- `hscaffold.model.module.spec.clarification.option.option.ClarificationOption(label: str, reason: Optional[str] = None, edit: Optional[ClarificationEdit] = None, free: bool = False)`\n- `hscaffold.model.module.spec.clarification.finding.finding.ClarificationFinding(check, page, line, finding, options, recommended=1)`\n- `hscaffold.model.module.spec.clarification.question.question.ClarificationQuestion`, whose JSON keys are `answer`, `answered-at`, `applied`, `check`, `finding`, `id`, `line`, `mode`, `options`, `page`, `recommended`, `text-digest`\n- `hscaffold.module.spec.check.semantic.semantic.SemanticCheck(ABC)`: `NAME: ClassVar[ClarificationCheck]`, abstract `questions(self, tree: SpecTree, config: HarnessConfig) -> List[ClarificationFinding]`\n- `hscaffold.module.spec.clarification.clarification.SpecClarification(root: Path, tree: SpecTree, console: Optional[TerminalConsole] = None)`: `raise_all(checks, config, asking=True) -> List[ClarificationQuestion]`, `settle(questions, failure_count, code) -> List[ClarificationQuestion]`. It asks only when the input and the output are both terminals. In a terminal each question starts with `Question {i} of {n}` and is answered with an option number, `s` or `k`, and an edit with `y` or `n`. With no terminal each question prints `WARN  {check}  {page}:{line}  {finding}`, then its options, then `Nothing was changed.`\n\nModule `hscaffold.module.spec.check.check`: `class SpecCheck(SpecFlow)`, everything it has today unchanged (`COMMAND`, `FOLDER_KEY`, `MISSING_ACTION`, `ORDER`, `WIDTH_COLS_MIN`, `read()`, `findings(tree, config)`, `write_report(page_count, kind_count, findings)`), with:\n- `def __init__(self, roots: ScopeRoots, folder: Optional[str] = None, console: Optional[TerminalConsole] = None, report_format: SpecReportFormat = SpecReportFormat.TEXT, checks: Optional[Sequence[SemanticCheck]] = None, logger: Optional[Logger] = None) -> None`: `checks` are the semantic checks, none when `None`; attributes `report_format` and `checks: List[SemanticCheck]`\n- `def read(self) -> SpecTree`: as today, but no progress line in the JSON format\n- `def write_json(self, findings: Sequence[SpecFinding], questions: Sequence[ClarificationQuestion]) -> None`: one JSON object, `{\"findings\": [...], \"questions\": [...]}`, with `sort_keys=True`, `indent=2` and `ensure_ascii=True`. A finding holds `check`, `line`, `message` and `page`; a question is `model_dump(mode=\"json\", by_alias=True)`\n- `def check(self) -> ExitCode`: reads the configuration and the tree, runs the structural checks, then `SpecClarification(self.root, tree, self.console).raise_all(self.checks, config, asking=<the format is TEXT>)`. The code is `FAILURE` with one structural finding or more, else `SUCCESS`, and is decided before any question. In `JSON` it calls `write_json` only; in `TEXT` it calls `write_report`, then `settle(questions, len(findings), code)`. It raises what it raises today and nothing more",
    "wave": 6
  },
  {
    "id": "K16",
    "title": "The --format option of spec check",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K15"
    ],
    "files": [
      "src/hscaffold/command/spec/spec.py"
    ],
    "brief": "Add `--format text|json` to `hscaffold spec check`, as the interface below pins, so that the tests of K08 pass.\n\nSpecifications: UC-F4-03, \"Commands and configuration\" (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), S-F4-01, actions (docs/specs/02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), repository layout (docs/specs/03-technical/repository-layout.md). Rules: AGENT.md, its first section: a command class holds no branch, loop, `try`, `with` or comprehension, it calls a module.\n\nChange only `check` and the constants. Update its docstring: the usage, the JSON object with `findings` and `questions`, the questions asked in a terminal or printed as warnings, and that a question never changes the exit code. `CHECK_HELP` stays as it is: a test pins it.\n\nInterface (the tests and the code meet on it): Builds on:\n- `hscaffold.model.module.spec.check.enums.SpecReportFormat(StrEnum)`: `JSON = \"json\"`, `TEXT = \"text\"`\n- `hscaffold.module.spec.check.check.SpecCheck(roots, folder=None, console=None, report_format=SpecReportFormat.TEXT, checks=None, logger=None)`, whose `check() -> ExitCode` prints in `JSON` one object `{\"findings\": [{\"check\", \"line\", \"message\", \"page\"}], \"questions\": []}` and nothing else\n\nModule `hscaffold.command.spec.spec`: `class SpecCommand(LifecycleCommand)`, everything it has today unchanged (`CHECK_HELP` included), with:\n- `FORMAT_HELP: ClassVar[str] = \"Format of the report: text, or json, which asks nothing.\"`\n- `def check(self, ctx: typer.Context, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecCommand.FOLDER_HELP)] = None, report_format: Annotated[SpecReportFormat, typer.Option(\"--format\", help=SpecCommand.FORMAT_HELP)] = SpecReportFormat.TEXT) -> None`: calls `SpecCheck(self._roots(), folder, report_format=report_format).check()` and leaves with its code; a format that is neither `text` nor `json` is a usage error, exit code 2",
    "done_when": "`uv run pytest tests/command/spec -n 2`, `uv run ruff check src/hscaffold/command`, `uv run mypy src/hscaffold/command` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Builds on:\n- `hscaffold.model.module.spec.check.enums.SpecReportFormat(StrEnum)`: `JSON = \"json\"`, `TEXT = \"text\"`\n- `hscaffold.module.spec.check.check.SpecCheck(roots, folder=None, console=None, report_format=SpecReportFormat.TEXT, checks=None, logger=None)`, whose `check() -> ExitCode` prints in `JSON` one object `{\"findings\": [{\"check\", \"line\", \"message\", \"page\"}], \"questions\": []}` and nothing else\n\nModule `hscaffold.command.spec.spec`: `class SpecCommand(LifecycleCommand)`, everything it has today unchanged (`CHECK_HELP` included), with:\n- `FORMAT_HELP: ClassVar[str] = \"Format of the report: text, or json, which asks nothing.\"`\n- `def check(self, ctx: typer.Context, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecCommand.FOLDER_HELP)] = None, report_format: Annotated[SpecReportFormat, typer.Option(\"--format\", help=SpecCommand.FORMAT_HELP)] = SpecReportFormat.TEXT) -> None`: calls `SpecCheck(self._roots(), folder, report_format=report_format).check()` and leaves with its code; a format that is neither `text` nor `json` is a usage error, exit code 2",
    "wave": 7
  },
  {
    "id": "K18",
    "title": "README of the specifications module",
    "agent": "doc-writer",
    "depends_on": [
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/spec/README.md",
      "src/hscaffold/module/spec/.graphify/"
    ],
    "brief": "Update the README of the specifications module for the clarification questions, and redraw its graph (TKT-29, docs/harness/rules/tkt-29.md). Use the `readme` skill for the shape, and read the code before you write about it. T5.28 changes this README too: start from the text merged on `develop`.\n\nSpecifications to link: BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), FL-F4-03 (docs/specs/02-functional/f04-specifications/flows/fl-f4-03-from-a-change-to-its-clarifications.md), S-F4-02 (docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md), E-F4-06 (docs/specs/02-functional/f04-specifications/data/e-f4-06-clarification-question.md), D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nCorrect what is no longer true: the status note and the check flow say the semantic checks are left out, and that the check writes no file. Say exactly what exists: the flow and its base class do, while the checks that raise questions come with T3.33 to T3.36, so `spec check` asks nothing yet.\n\nAdd: the clarification flow with its Mermaid diagram (raise, list, ask, confirm, write, record); the rules that cause harm if missed (the exit code is the structural one, no edit without a `y`, nothing asked or written with no terminal or in JSON); the record in `.hscaffold/clarifications/`, when it is written and when a question comes back; how to write a new `SemanticCheck`; the JSON report and `--format`; the rows of the classes, the errors and the structure; the tests. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/spec` was run, and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/spec` prints nothing.",
    "interface": "",
    "wave": 8
  },
  {
    "id": "K19",
    "title": "README of the commands",
    "agent": "doc-writer",
    "depends_on": [
      "K16"
    ],
    "files": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/"
    ],
    "brief": "Update the README of the command layer for `hscaffold spec check --format text|json`, and redraw its graph (TKT-29, docs/harness/rules/tkt-29.md). Use the `readme` skill for the shape, and read `src/hscaffold/command/spec/spec.py` before you write about it. T5.07 changes this README too: start from the text merged on `develop`.\n\nSpecifications to link: UC-F4-03 (docs/specs/02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), BR-F4-08 (docs/specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md), S-F4-02 (docs/specs/02-functional/f04-specifications/screens/s-f4-02-clarification-questions.md).\n\nUpdate the passages about `spec check` only: the usage examples, the option and its two values, the JSON object with `findings` and `questions`, and that a question never changes the exit code and is not asked with no terminal or in JSON. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command` was run, and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.",
    "interface": "",
    "wave": 8
  }
]
```

</details>
