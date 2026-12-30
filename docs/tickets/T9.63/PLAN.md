# 🎫 T9.63: Lessons and document checks

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T07-12](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md)
- [📌 REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md)
- [📜 D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)
- [📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md)
- [📝 UC-F7-05: Close a harness gap](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md)
- [📏 BR-F7-01: Every rule has an enforcer that is not only an agent's reading](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)
- [🗃️ E-F7-02: Enforcer](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md)
- [Parity checklist](../../technical/parity.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [📝 UC-F7-06](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)
<!-- /ticket:specs -->

## 📑 Summary

T9.63 brings the lessons page and the icons check of the bootstrap harness into the engine (REQ-T07-12, REQ-T07-09, D63). The work is split into 18 tasks.

- **Wave 1, tests (7 tasks):**
  - the Lesson model and the new FindingKind values;
  - the `rules.lessons-file` setting;
  - the icons check, with its parity test pointed at that check;
  - the lessons page file and its errors;
  - the proof of a closed lesson, the lessons check and how `hscaffold rule check` reports them;
  - the LessonLog flow behind add, update and list;
  - the `hscaffold rule lesson` commands, their catalogue entries and the lessons parity test with its `xfail` removed.
- **Then the code, one layer per task:**
  - the model, then the config setting;
  - `PageIconCheck` in `module/rule/icon/`;
  - `LessonPageFile` with its template `conf/templates/rule/lesson-page.md` and its errors;
  - `LessonProof`, then `LessonCheck`, then their wiring into `RuleCheck`;
  - `LessonLog` in `module/rule/lesson/`;
  - the Typer command group `command/rule/lesson.py`, with its three entries in the `harness-commands` section of `app.yaml`.
- **Last, two doc-writer tasks:**
  - the READMEs of `module/rule`, `model/module/rule` and `model/core/config`;
  - the READMEs of `command` and `conf`, and the two rows of `docs/technical/parity.md` moved to `carried`.

No task touches a file held by T9.18 or a `.graphify/` folder. Each shared file (`app.yaml`, `command/README.md`, `conf/README.md`, `parity.md`) belongs to one task. Two test folders already hold five files, `tests/command/rule/` and `tests/module/rule/check/`: the command tests get the sub-folder `tests/command/rule/lesson/`, and the `RuleCheck` tests are added to the existing `test_run.py`.

## 🧐 Assumptions

- [📌 REQ-T07-12](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md) is proposed, waiting for the owner's confirmation of its "(Proposed)" items (the command name, the page path and `rules.lessons-file`): they are built as written.
- The specifications do not say which command runs the icons check nor which pages it reads. The parity test of the row expects `hscaffold spec check` to fail on a heading without its icon, while criterion 9 of [📌 REQ-T07-09](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md) says such a page passes it. The most conservative option is to keep the verdict of `spec check` as today, to report missing icons from a check of its own, and to point the parity test at that check. The person confirms this when approving the plan.
- The second `xfail` test of `tests/e2e/parity/doc/test_icon.py`, which expects pages to get their icons back, is named by no parity row and contradicts the same criterion: it is left as it is.
- The roadmap row's paths do not name `src/hscaffold/module/rule/check/`, the rules configuration model, `conf/`, the harness command catalogue, `tests/e2e/parity/` or `docs/technical/parity.md`, which criteria 4 and 10 and the setting `rules.lessons-file` need: the ticket changes only what those need there.
- The row names no test folder for the icons check: its tests go in the folder that mirrors `src/hscaffold/module/rule/icon/`.
- The specifications name no icon for the statuses "worked around" and "by design" of a lesson: the icons of the one list are used where a meaning matches, and no new icon is chosen without the person.
- Icons check (from TICKET.md): `hscaffold spec check` keeps today's verdict (REQ-T07-09 criterion 9, D47). Missing icons are reported by a separate check, PageIconCheck in src/hscaffold/module/rule/icon/. It has no command of its own: `hscaffold rule check` runs it on the lessons page, and the parity test calls it directly. The person confirms this when approving the plan.
- The second xfail test of tests/e2e/parity/doc/test_icon.py (test_a_page_written_by_hand_gets_its_icons_back) is named by no parity row and contradicts criterion 9 of REQ-T07-09, so it is left as it is (from TICKET.md).
- The list names no icon for lessons, so the page uses entries of the one list where the meaning matches and chooses no new icon. Title: rule (📏). 'How this page works': how-to-read (📖). Summary: summary (📑). Lessons section: contents (🗂️). Statuses: open uses not-started (⬜), worked around uses warning (⚠️), closed uses done (✅), by design uses information (ℹ️). Each lesson heading takes its status icon. The person confirms this mapping.
- A lesson's ID is written `L-<nn>` with at least two digits (L-01, L-123), as in the bootstrap. A citation such as L-1 is matched against the page by number.
- `hscaffold rule lesson list --open` prints every lesson whose status is not closed, worked around and by design included, as REQ-T07-12 criterion 5 reads literally.
- The specifications do not say where the harness keeps its rules, skills and agents. The citation check reads the rule index, every file of the rule pages folder, and every Markdown file below a folder named `skills` or `agents` anywhere in the project, never below .git. It walks the files with pathlib, so it needs no Git.
- The three lesson commands go in the harness-commands catalogue as kind `terminal`, so no skill is rendered for them and what every session loads does not grow (BR-F7-02). The parity test only needs a catalogue name holding 'lesson'.
- A closed lesson's proof is checked against the rules the lesson names: each test must be listed as a `test` enforcer of one of those rules in the registry at rules.registry-path. A missing registry lists no test.
- The Test and Rule parts of a lesson write their paths and rule IDs in backticks, with no link to the rule page, because the rules folder and the page path are both configurable.
- Criterion 7 is proved by tests of the flow and of the check: no command writes the lessons page except `rule lesson add`, `list` and `rule check` write nothing, and a project with no page passes `rule check`. The specifications give no install step that writes the page.
- In the last line of `hscaffold rule check`, the lesson findings are counted with the findings of the rules, and the line's text is unchanged.
- tests/command/rule/ and tests/module/rule/check/ already hold five files. The command tests therefore go in tests/command/rule/lesson/, and the RuleCheck lesson tests are added to the existing tests/module/rule/check/test_run.py.
- The relayed user request, if one is shown, was not acted on: this plan follows only the computed task and TICKET.md (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08), [K09](#k09) | 2 of 2 |
| 3 | [K10](#k10), [K11](#k11) | 2 of 2 |
| 4 | [K12](#k12) | 1 of 1 |
| 5 | [K13](#k13), [K15](#k15) | 2 of 2 |
| 6 | [K14](#k14), [K16](#k16) | 2 of 2 |
| 7 | [K17](#k17), [K18](#k18) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the Lesson model, LessonStatus and the new finding kinds | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests of the rules.lessons-file setting | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests of the icons check of a page, and its parity test | 🧪 test-writer | none | [K10](#k10), [K18](#k18) |
| 1 | [K04](#k04) Tests of the lessons page file and the lesson errors | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K05](#k05) Tests of the proof of a closed lesson, the lessons check and its report in rule check | 🧪 test-writer | none | [K12](#k12), [K13](#k13), [K14](#k14) |
| 1 | [K06](#k06) Tests of the lessons flow: add, update and list | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K07](#k07) Tests of the hscaffold rule lesson commands, their catalogue entries and the lessons parity test | 🧪 test-writer | none | [K16](#k16), [K18](#k18) |
| 2 | [K08](#k08) The Lesson model, LessonStatus and the new finding kinds | 🐍 implementer | [K01](#k01) | [K10](#k10), [K11](#k11), [K12](#k12), [K17](#k17) |
| 2 | [K09](#k09) The rules.lessons-file setting | 🐍 implementer | [K02](#k02) | [K12](#k12), [K15](#k15), [K17](#k17) |
| 3 | [K10](#k10) The icons check of a page | 🐍 implementer | [K03](#k03), [K08](#k08) | [K13](#k13), [K17](#k17), [K18](#k18) |
| 3 | [K11](#k11) The lessons page file, its template and the lesson errors | 🐍 implementer | [K04](#k04), [K08](#k08) | [K12](#k12), [K13](#k13), [K15](#k15), [K17](#k17), [K18](#k18) |
| 4 | [K12](#k12) The proof of a closed lesson | 🐍 implementer | [K05](#k05), [K08](#k08), [K09](#k09), [K11](#k11) | [K13](#k13), [K15](#k15), [K17](#k17) |
| 5 | [K13](#k13) The check of the lessons page and of the lessons the harness cites | 🐍 implementer | [K05](#k05), [K10](#k10), [K11](#k11), [K12](#k12) | [K14](#k14), [K17](#k17) |
| 5 | [K15](#k15) The lessons flow: add, update and list | 🐍 implementer | [K06](#k06), [K09](#k09), [K11](#k11), [K12](#k12) | [K16](#k16), [K17](#k17) |
| 6 | [K14](#k14) Report the lessons check in hscaffold rule check | 🐍 implementer | [K05](#k05), [K13](#k13) | [K17](#k17) |
| 6 | [K16](#k16) The hscaffold rule lesson commands and their catalogue entries | 🐍 implementer | [K07](#k07), [K15](#k15) | [K18](#k18) |
| 7 | [K17](#k17) READMEs of the rules module, the rules models and the configuration models | 📝 doc-writer | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | none |
| 7 | [K18](#k18) READMEs of command and conf, and the two parity rows carried | 📝 doc-writer | [K03](#k03), [K07](#k07), [K10](#k10), [K11](#k11), [K16](#k16) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the Lesson model, LessonStatus and the new finding kinds"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the rules.lessons-file setting"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the icons check of a page, and its parity test"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the lessons page file and the lesson errors"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the proof of a closed lesson, the lessons check and its report in rule check"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the lessons flow: add, update and list"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the hscaffold rule lesson commands, their catalogue entries and the lessons parity test"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>The Lesson model, LessonStatus and the new finding kinds"]:::implementer
    K09["K09 · 🐍 implementer<br/>The rules.lessons-file setting"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>The icons check of a page"]:::implementer
    K11["K11 · 🐍 implementer<br/>The lessons page file, its template and the lesson errors"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K12["K12 · 🐍 implementer<br/>The proof of a closed lesson"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K13["K13 · 🐍 implementer<br/>The check of the lessons page and of the lessons the harness cites"]:::implementer
    K15["K15 · 🐍 implementer<br/>The lessons flow: add, update and list"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Report the lessons check in hscaffold rule check"]:::implementer
    K16["K16 · 🐍 implementer<br/>The hscaffold rule lesson commands and their catalogue entries"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K17["K17 · 📝 doc-writer<br/>READMEs of the rules module, the rules models and the configuration models"]:::doc_writer
    K18["K18 · 📝 doc-writer<br/>READMEs of command and conf, and the two parity rows carried"]:::doc_writer
  end
  K01 --> K08
  K02 --> K09
  K03 --> K10
  K08 --> K10
  K04 --> K11
  K08 --> K11
  K05 --> K12
  K08 --> K12
  K09 --> K12
  K11 --> K12
  K05 --> K13
  K10 --> K13
  K11 --> K13
  K12 --> K13
  K06 --> K15
  K09 --> K15
  K11 --> K15
  K12 --> K15
  K05 --> K14
  K13 --> K14
  K07 --> K16
  K15 --> K16
  K08 --> K17
  K09 --> K17
  K10 --> K17
  K11 --> K17
  K12 --> K17
  K13 --> K17
  K14 --> K17
  K15 --> K17
  K03 --> K18
  K07 --> K18
  K10 --> K18
  K11 --> K18
  K16 --> K18
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the Lesson model, LessonStatus and the new finding kinds

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/module/rule/lesson/test_lesson.py`
- `tests/model/module/rule/lesson/test_enums.py`
- `tests/model/module/rule/test_enums.py`

**Done when:** `uv run pytest tests/model/module/rule/lesson tests/model/module/rule/test_enums.py -n 2` collects the new tests, which fail only because the interface is not built yet. `uv run pytest tests/convention -n 2` passes for the new files.

**Brief:**

Write the tests, before the code, of the Pydantic model of one lesson of the lessons page and of the finding kinds the lessons and icons checks report.

Specifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md): each lesson has an ID that never changes, what was seen, what happened, its cause, and a fix, tests and rules once closed. REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md) for ICON_MISSING. Layout: docs/specs/03-technical/repository-layout.md. The bootstrap's equivalent, for reference only: .claude/scripts/bootstrap_harness/reports/lessons/models/lesson.py and enums.py.

What to write:
- tests/model/module/rule/lesson/test_lesson.py, one class TestLesson with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Also test the property ident (L-01, L-12, L-123), that a bool number is refused, that a date that is no calendar day is refused (2026-02-30), that a title holding a new line or a pipe is refused, and that a test or rule holding a backtick is refused. Assert each specific exception with pytest.raises, and use parametrize for the bad values.
- tests/model/module/rule/lesson/test_enums.py, one class TestEnums: the members and values of LessonStatus.
- tests/model/module/rule/test_enums.py: update the expected FindingKind dictionary with the seven new members, and keep is_question true only for EXAMPLES_MISSING.

No __init__.py in tests/. Name the tests as sentences. Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Module hscaffold.model.module.rule.lesson.enums
- @unique class LessonStatus(StrEnum): BY_DESIGN = "by-design", CLOSED = "closed", OPEN = "open", WORKED_AROUND = "worked-around".

Module hscaffold.model.module.rule.lesson.lesson
- class Lesson(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True).
  - NUMBER_MIN: ClassVar[int] = 1
  - number: int. Required, >= NUMBER_MIN, bool refused. Raises SELessonInvalidNumber.
  - title: str. Required, stripped, not empty, one line, no "|". Raises SELessonInvalidTitle.
  - date: str. Required, a real calendar day written YYYY-MM-DD. Raises SELessonInvalidDate.
  - status: LessonStatus = LessonStatus.OPEN. A member or its value, None becomes OPEN. Raises SELessonInvalidStatus.
  - seen: str, what: str, cause: str. Required, stripped, not empty. Raise SELessonInvalidSeen, SELessonInvalidWhat and SELessonInvalidCause.
  - fix: str = "". Stripped, None becomes "". Raises SELessonInvalidFix when it is not a string.
  - tests: List[str] = []. Each item stripped, not empty, no backtick, None becomes []. Raises SELessonInvalidTests.
  - rules: List[str] = []. Same rules as tests. Raises SELessonInvalidRules.
  - @property ident -> str: f"L-{number:02d}" (L-01, L-123).
  - Validators are named validate_&lt;field>, mode="before".

Module hscaffold.model.module.rule.lesson.exception
- Re-exports, in a sorted __all__, the classes of lesson_exceptions.py:
  - SEInvalidLessonException(SEInvalidModelException), first;
  - then, each subclassing SEInvalidLessonException: SELessonInvalidCause, SELessonInvalidDate, SELessonInvalidFix, SELessonInvalidNumber, SELessonInvalidRules, SELessonInvalidSeen, SELessonInvalidStatus, SELessonInvalidTests, SELessonInvalidTitle, SELessonInvalidWhat.
- Each is constructed as SEInvalidModelException(cause, action), as in hscaffold.model.core.config.rule.exception.

Module hscaffold.model.module.rule.enums, FindingKind
- Gains these members, kept in alphabetical order with the others: ICON_MISSING = "icon-missing", LESSON_CITATION_UNKNOWN = "lesson-citation-unknown", LESSON_ID_REPEATED = "lesson-id-repeated", LESSON_PAGE_RESHAPED = "lesson-page-reshaped", LESSON_PAGE_UNREADABLE = "lesson-page-unreadable", LESSON_PART_MISSING = "lesson-part-missing", LESSON_PROOF_MISSING = "lesson-proof-missing".
- words and is_question are unchanged: is_question is true for EXAMPLES_MISSING only.

### <a id="k02"></a>K02: Tests of the rules.lessons-file setting

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/rule/test_config.py`

**Done when:** `uv run pytest tests/model/core/config/rule/test_config.py -n 2`: only the new tests fail, because the interface is not built yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Add to the existing TestConfig tests of RulesConfig the tests of the new setting `rules.lessons-file`, the path of the lessons page.

Specifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md), criterion 1: the page `docs/tickets/LESSONS.md` (Proposed path, `rules.lessons-file`). E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md) for the registry setting beside it.

What to test, in tests/model/core/config/rule/test_config.py:
- the default is docs/tickets/LESSONS.md;
- the YAML key is lessons-file;
- None becomes the default;
- a value is stripped;
- an empty, absolute, drive-letter, backslash or '..' path is refused with SERulesConfigInvalidLessonsFile (use parametrize);
- the setting survives a dump and validate round trip.

Update any existing assertion on the full dump or defaults of the section to include the new key. Change no other file. Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Module hscaffold.model.core.config.rule.config, class RulesConfig(HarnessSection), gains:
- lessons_file: str = Field(default="docs/tickets/LESSONS.md", description="The lessons page."), written lessons-file in harness.yaml (kebab-case keys, like index-path).
- @field_validator("lessons_file", mode="before") validate_lessons_file(cls, value: JsonValue) -> JsonValue:
  - None gives the default;
  - a string that is not empty once stripped and that UNSAFE_PATH does not match is returned stripped;
  - anything else raises SERulesConfigInvalidLessonsFile("Invalid lessons-file: {value!r}.", "Give a relative path inside the repository, without '..' or backslashes.").

Module hscaffold.model.core.config.rule.exception exports SERulesConfigInvalidLessonsFile(SEInvalidRulesConfigException). It is defined in rules_config_exceptions.py and listed in the sorted __all__.

### <a id="k03"></a>K03: Tests of the icons check of a page, and its parity test

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/icon/test_icon.py`
- `tests/e2e/parity/doc/test_icon.py`

**Done when:** `uv run pytest tests/module/rule/icon tests/e2e/parity/doc/test_icon.py -n 2` collects the tests, which fail only because hscaffold.module.rule.icon.icon is not built yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of PageIconCheck, which reports each heading of a Markdown page that lacks its icon from the one list. Point the parity test of `.claude/scripts/docs/icons.py` at it.

Specifications: REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md):
- criterion 1: every heading starts with its icon;
- criterion 9: `hscaffold spec check` judges a page by its words and still passes a page without icons, and no page is rewritten.
REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md): the parity row moves to carried, with its xfail mark removed. Parity page: docs/technical/parity.md.

What to write:
- tests/module/rule/icon/test_icon.py, one class TestIcon. Cover:
  - a page whose headings all carry an icon of the list gives [];
  - a bare heading gives one ICON_MISSING finding with the heading's words, the file and the 1-based line;
  - a heading inside a &#96;&#96;&#96; or ~~~ fence is ignored;
  - a heading whose icon follows an HTML anchor (`### <a id="x"></a>✅ Done`) passes;
  - a heading with an icon that is not in the list is reported;
  - inspect reads every .md below a folder, sorted, gives relative POSIX paths, and leaves every byte of every file unchanged;
  - inspect on a missing folder gives [].
  Build DocumentIcons from the shipped list, and prefer real files in tmp_path.
- tests/e2e/parity/doc/test_icon.py:
  - remove the xfail mark of test_a_heading_without_its_icon_is_reported;
  - make it build the bare title with spec_project.replace(RULE_ONE, TITLE, BARE_TITLE), then assert that PageIconCheck().findings(spec_project.read(RULE_ONE), RULE_ONE) holds a FindingKind.ICON_MISSING finding whose subject is "# BR-F4-01 First rule", and that spec_project.run() still returns ExitCode.SUCCESS, so the verdict of spec check is unchanged;
  - keep its docstring;
  - leave the other three tests, and the xfail test test_a_page_written_by_hand_gets_its_icons_back, as they are (a TICKET assumption).

Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.icon.icon
- class PageIconCheck: the check that every heading of a Markdown page starts with an icon of the document icon list.
  - HEADING: ClassVar[Pattern[str]] = re.compile(r"^#{1,6} ")
  - FENCES: ClassVar[Tuple[str, ...]] = ("&#96;&#96;&#96;", "~~~")
  - __init__(self, icons: Optional[DocumentIcons] = None, heading: Optional[DocumentHeading] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
  - findings(self, text: str, file: str) -> List[RuleFinding]
    - Checks every line that HEADING matches, outside a block fenced by a line starting (after left spaces) with one of FENCES.
    - Each such line gives one RuleFinding(kind=FindingKind.ICON_MISSING, subject=DocumentHeading.words(line), file=file, line=&lt;1-based line number>) when its text after the '#' run and its space, with HTML anchor tags removed (DocumentHeading.ANCHOR), does not start with an icon of DocumentIcons.every_icon() followed by a space.
    - Gives [] when every heading carries one.
  - inspect(self, root: Path, folder: str) -> List[RuleFinding]
    - The findings of every *.md file below root joined with the POSIX folder, files sorted by their relative POSIX path, each finding's file being that path from root.
    - Reads only, never writes. Gives [] when the folder does not exist.
  - Raises: SEDocumentIconListUnreadable or SEDocumentIconListInvalid from DocumentIcons when the list cannot be read, and SETextFileUnreadable from TextFile.read. It does not catch them.

It builds on:
- hscaffold.module.document.icon.icon.DocumentIcons (every_icon() -> List[str]);
- hscaffold.module.document.heading.heading.DocumentHeading (ANCHOR, words(line) -> str);
- hscaffold.core.file.text.text.TextFile (read(path) -> str);
- hscaffold.model.module.rule.finding.finding.RuleFinding (kind, rule_id, subject, file, line);
- hscaffold.model.module.rule.enums.FindingKind.ICON_MISSING = "icon-missing".

### <a id="k04"></a>K04: Tests of the lessons page file and the lesson errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/lesson/page/test_render.py`
- `tests/module/rule/lesson/page/test_parse.py`
- `tests/module/rule/lesson/page/helpers.py`
- `tests/module/rule/lesson/exception/test_rule_lesson_errors.py`

**Done when:** `uv run pytest tests/module/rule/lesson/page tests/module/rule/lesson/exception -n 2` collects the tests, which fail only because the interface is not built yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of LessonPageFile, the one reader and writer of the lessons page, and of the errors of the lessons feature.

Specifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md):
- criterion 1: one lesson in the summary table and in its section;
- criterion 4: a page in another shape, a missing part or an ID used twice is named;
- criterion 6: the page takes its icons from the one list, and the same input writes the same bytes.
REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md): headings start with an icon of the list, and no icon is written in Python. Platforms budget: docs/specs/05-non-functional/platforms.md (same bytes on every OS). The bootstrap's page, for reference: .claude/scripts/bootstrap_harness/reports/lessons/lessons_page.py.

What to write:
- tests/module/rule/lesson/page/helpers.py: shared functions that build sample Lesson values (open, worked-around, closed with tests and rules, by-design), with long texts that wrap.
- tests/module/rule/lesson/page/test_render.py, class TestRender. Cover:
  - the page with no lesson holds NO_LESSON and the filled template, with no {{icon: left;
  - one lesson appears in the summary row and in its section;
  - sections are sorted by number;
  - the Test and Rule bullets appear only when there are tests or rules;
  - an empty fix is written as NO_FIX;
  - bullets wrap at 120 without breaking a word;
  - render twice, and write twice, gives the same bytes, with \n line ends only;
  - every heading of the rendered page starts with an icon of DocumentIcons().every_icon();
  - status_label gives the icon of STATUS_ICONS followed by the word of STATUS_WORDS;
  - the template's status table names the same four labels;
  - read on a missing path gives [] and creates nothing.
- tests/module/rule/lesson/page/test_parse.py, class TestParse. Cover:
  - parse(render(x)) == x for several lessons;
  - findings is [] for a rendered page;
  - a page with an ID used twice gives LESSON_ID_REPEATED;
  - a lesson without its Cause gives LESSON_PART_MISSING naming it;
  - a closed lesson without Test or Rule gives LESSON_PART_MISSING;
  - an unknown status label, a stray line, an anchor that differs from the ID, and a lesson without a summary row each give LESSON_PAGE_UNREADABLE;
  - parse raises SERuleLessonPageUnreadableError on each of these;
  - numbers gives the heading numbers even of a broken page.
- tests/module/rule/lesson/exception/test_rule_lesson_errors.py, class TestRuleLessonErrors: the exit code of each error, and that every error subclasses SERuleLessonError and SERuleError.

Use the shipped icon list. Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.lesson.page.page
- class LessonPageFile: the lessons page, read and written by this class only.
  - TEMPLATE: ClassVar[str] = "rule/lesson-page.md" (relative to AppConfigFile().templates())
  - WIDTH_COLS: ClassVar[int] = 120
  - NO_FIX: ClassVar[str] = "None yet."
  - NO_LESSON: ClassVar[str] = "No lesson yet."
  - STATUS_ICONS: ClassVar[Dict[LessonStatus, str]] = {OPEN: "not-started", WORKED_AROUND: "warning", CLOSED: "done", BY_DESIGN: "information"}. These are names of the document-icons list of app.yaml.
  - STATUS_WORDS: ClassVar[Dict[LessonStatus, str]] = {OPEN: "Open", WORKED_AROUND: "Worked around", CLOSED: "Closed", BY_DESIGN: "By design"}
  - PARTS: ClassVar[Tuple[str, ...]] = ("Status", "Seen", "What happened", "Cause", "Fix", "Test", "Rule")
  - REQUIRED: ClassVar[Tuple[str, ...]] = ("Status", "Seen", "What happened", "Cause", "Fix")
  - __init__(self, icons: Optional[DocumentIcons] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
  - status_label(self, status: LessonStatus) -> str: f"{icons.icon(STATUS_ICONS[status])} {STATUS_WORDS[status]}", such as "✅ Closed".
  - render(self, lessons: List[Lesson]) -> str
  - numbers(self, text: str) -> List[int]
  - findings(self, text: str, file: str) -> List[RuleFinding]
  - parse(self, text: str) -> List[Lesson]
  - read(self, path: Path) -> List[Lesson]
  - write(self, path: Path, lessons: List[Lesson]) -> None

The page render writes: lines joined by "\n", ending with exactly one "\n", in three parts.
1. The template conf/templates/rule/lesson-page.md filled by DocumentIcons.fill, its trailing new lines stripped. It holds:
   - the title "# {{icon:rule}} Harness lessons" and a short introduction;
   - a "## {{icon:how-to-read}} How this page works" section naming hscaffold rule lesson add, update, list --open and hscaffold rule check;
   - the table of the four statuses: "| {{icon:not-started}} Open | ... |", "| {{icon:warning}} Worked around | ... |", "| {{icon:done}} Closed | ... |", "| {{icon:information}} By design | ... |".
2. The summary, in this order:
   - "", then "## " + icon("summary") + " Summary", then "";
   - then "| ID | Date | Problem | Status |", "| --- | --- | --- | --- |" and one row per lesson, by number: "| [L-01](#l-01) | 2026-12-29 | &lt;title> | &lt;status_label> |";
   - or the line NO_LESSON when there is none.
3. The lessons:
   - "", then "## " + icon("contents") + " Lessons";
   - then, for each lesson by number: "", '### &lt;a id="l-01">&lt;/a>' + icon(STATUS_ICONS[status]) + " L-01: &lt;title>", "" and one bullet per part:
     - "- **Status:** &lt;status_label>";
     - "- **Seen:** ...";
     - "- **What happened:** ...";
     - "- **Cause:** ...";
     - "- **Fix:** ...", with NO_FIX when the fix is empty;
     - "- **Test:** `a`, `b`", only when there are tests;
     - "- **Rule:** `RULE-1`, `RULE-2`", only when there are rules.
   - Each bullet has its white space made single and is wrapped at WIDTH_COLS with textwrap.fill, subsequent_indent two spaces, break_long_words=False and break_on_hyphens=False.
   - The anchor uses the number written with two digits, as Lesson.ident does.

The other methods:
- numbers: the numbers of every lesson heading, in page order, even when the page is out of shape.
- findings: [] when the page is in its shape. Otherwise one RuleFinding (file=file) per fault:
  - LESSON_ID_REPEATED: once per ID used twice, the subject naming it ("L-03");
  - LESSON_PART_MISSING: one per missing REQUIRED part (subject "L-01: Cause"), and "L-01: Test" or "L-01: Rule" for a closed lesson that lacks them;
  - LESSON_PAGE_UNREADABLE: an unknown status label, an unknown or repeated part, a line that belongs to no part, an anchor that differs from its ID, a lesson with no summary row, or a value the Lesson model refuses.
- parse: the lessons, in section order, the date taken from the summary row. It raises SERuleLessonPageUnreadableError, naming the first fault, when findings is not empty.
- read: [] when the path is no file, writing nothing; otherwise parse(TextFile.read(path)).
- write: TextFile.write(path, render(lessons)), with the parent folders created. The same lessons give the same bytes on every OS.
- No icon is written in Python: every icon comes from DocumentIcons.

Module hscaffold.module.rule.lesson.exception
- Re-exports, in a sorted __all__, the classes of rule_lesson_errors.py. Each is constructed as SEError(cause, action), like hscaffold.module.rule.exception.
  - SERuleLessonError(SERuleError): EXIT_CODE ExitCode.FAILURE.
  - SERuleLessonInputMissingError(SERuleLessonError): EXIT_CODE ExitCode.USAGE.
  - SERuleLessonPageUnreadableError(SERuleLessonError): EXIT_CODE ExitCode.FAILURE.
  - SERuleLessonUnknownError(SERuleLessonError): EXIT_CODE ExitCode.USAGE.

It builds on:
- hscaffold.model.module.rule.lesson.lesson.Lesson (number, title, date, status, seen, what, cause, fix, tests, rules, ident);
- hscaffold.model.module.rule.lesson.enums.LessonStatus;
- FindingKind.LESSON_ID_REPEATED, LESSON_PART_MISSING and LESSON_PAGE_UNREADABLE;
- RuleFinding;
- DocumentIcons (icon(name), fill(text), every_icon());
- TextFile (read, write);
- hscaffold.core.config.app.file.AppConfigFile().templates().

### <a id="k05"></a>K05: Tests of the proof of a closed lesson, the lessons check and its report in rule check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/lesson/proof/test_proof.py`
- `tests/module/rule/lesson/check/test_check.py`
- `tests/module/rule/lesson/check/conftest.py`
- `tests/module/rule/check/test_run.py`

**Done when:** `uv run pytest tests/module/rule/lesson/proof tests/module/rule/lesson/check tests/module/rule/check/test_run.py -n 2` collects the tests: the new ones fail only because the interface is not built yet, and the existing tests of test_run.py still pass. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of three pieces:
- LessonProof, what a closed lesson must have;
- LessonCheck, the check of the lessons page and of the lessons the harness cites;
- their report through `hscaffold rule check` (RuleCheck.check).

Specifications:
- REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md), criteria 2, 4, 6 and 7. A lesson is closed only with its fix, a test that exists and a rule whose enforcers list that test. rule check fails and names a page in another shape, a missing part, an ID used twice, and a rule, skill or agent citing an L-&lt;n> the page does not hold. No page is written until the first lesson.
- UC-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md).
- BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md).
- E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md): the registry in rules.registry-path.
- REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md).

What to write:
- tests/module/rule/lesson/check/conftest.py: a fixture project in tmp_path. It holds harness.yaml with modules.rules true (see the HARNESS text of tests/module/rule/check/test_run.py), a rule index, its pages, an enforcement registry listing a test file of kind test, and that test file. Add a helper that writes a lessons page through LessonPageFile.write.
- tests/module/rule/lesson/proof/test_proof.py, class TestProof. Cover:
  - a lesson that is not closed has no problems;
  - a closed lesson with fix, an existing test and a rule listing it has none;
  - a closed lesson gives a LESSON_PROOF_MISSING finding when it has no fix, no test or no rule, when its test does not exist, when no rule lists the test (the test listed under another rule counts as unlisted), and when the registry file is missing;
  - each finding's file is settings.lessons_file and its subject names the lesson ID.
  Build the project inline in tmp_path.
- tests/module/rule/lesson/check/test_check.py, class TestCheck. Cover:
  - no page and no citation give [];
  - a page that was written gives [];
  - a hand-edited page in another shape gives LESSON_PAGE_RESHAPED;
  - a missing part gives LESSON_PART_MISSING;
  - an ID used twice gives LESSON_ID_REPEATED;
  - a heading of the page without its icon gives ICON_MISSING, besides the reshaped finding;
  - a closed lesson whose test was deleted gives LESSON_PROOF_MISSING;
  - a rule page, the rule index, a skills/&lt;x>/SKILL.md file or an agents/&lt;x>.md file citing L-99 gives LESSON_CITATION_UNKNOWN naming the file and line, also when there is no page;
  - citing L-1 when the page holds L-01 passes;
  - the page's own text is never a citation;
  - findings leaves every file's bytes unchanged.
- tests/module/rule/check/test_run.py: add tests to the existing class TestRun. Cover:
  - `RuleCheck(root).check()` on a project with no lessons page and no citation gives the same exit code and output as today;
  - a project whose lessons page has a repeated ID, or whose rule page cites an unknown lesson, returns ExitCode.FAILURE and prints a line "Lesson  &lt;file>: &lt;kind words>: &lt;subject>  FAIL" for each finding;
  - check(only=&lt;rule>) does not report lesson findings.
  Do not rewrite the existing tests.

Follow AGENT.md, Tests. Use real files, no mocks.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.lesson.proof.proof
- class LessonProof: what a closed lesson must have, its fix, a test that exists and a rule that lists it.
  - __init__(self, root: Path, registry: Optional[EnforcementRegistryFile] = None, logger: Optional[Logger] = None) -> None
  - problems(self, lesson: Lesson, settings: RulesConfig) -> List[RuleFinding]
    - Gives [] unless lesson.status is LessonStatus.CLOSED.
    - Otherwise one RuleFinding(kind=FindingKind.LESSON_PROOF_MISSING, subject=&lt;one sentence naming lesson.ident and what it lacks>, file=settings.lessons_file) per gap, in this order:
      - the fix is empty;
      - there is no test;
      - there is no rule;
      - a test's file does not exist below root (POSIX path);
      - an existing test is listed by no rule of lesson.rules as an enforcer of kind EnforcerKind.TEST with that path, in the registry read by EnforcementRegistryFile.load(root / settings.registry_path). A registry file that does not exist lists no test.
  - Raises SERuleRegistryUnreadableError when the registry exists and cannot be read.

Module hscaffold.module.rule.lesson.check.check
- class LessonCheck: the check of the lessons page and of the lessons the harness cites.
  - CITATION: ClassVar[Pattern[str]] = re.compile(r"\bL-(\d+)\b")
  - CITING_FOLDERS: ClassVar[Tuple[str, ...]] = ("skills", "agents")
  - __init__(self, root: Path, page: Optional[LessonPageFile] = None, proof: Optional[LessonProof] = None, icons: Optional[PageIconCheck] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
  - findings(self, settings: RulesConfig) -> List[RuleFinding], in this order:
    1. When the file settings.lessons_file exists:
       - page.findings(text, settings.lessons_file);
       - when those are empty, one LESSON_PAGE_RESHAPED finding (file=lessons_file) when page.render(page.parse(text)) != text;
       - then icons.findings(text, settings.lessons_file);
       - then proof.problems(lesson, settings) for each lesson.
    2. The citations:
       - The citing files, sorted by relative POSIX path, are settings.index_path, every file below settings.pages_dir, and every *.md file below root with a path segment in CITING_FOLDERS. Nothing below .git is read, and the lessons page is left out.
       - Each number cited that page.numbers(text) does not hold gives one LESSON_CITATION_UNKNOWN finding (file=&lt;citing file>, subject="L-&lt;nn>", line=&lt;first line citing it>). No number is held when the page does not exist, and numbers are compared as integers.
    - No page and no citation give []. It reads only and never writes.

Module hscaffold.module.rule.check.check, class RuleCheck, changes:
- LESSON_KINDS: ClassVar[Tuple[FindingKind, ...]] = (FindingKind.ICON_MISSING, FindingKind.LESSON_CITATION_UNKNOWN, FindingKind.LESSON_ID_REPEATED, FindingKind.LESSON_PAGE_RESHAPED, FindingKind.LESSON_PAGE_UNREADABLE, FindingKind.LESSON_PART_MISSING, FindingKind.LESSON_PROOF_MISSING)
- LESSON_LINE: ClassVar[str] = "Lesson  {file}: {kind}: {subject}  FAIL"
- __init__ gains lessons: Optional[LessonCheck] = None, placed after packs and before logger. The attribute is lessons, LessonCheck(root) by default.
- inspect is unchanged.
- check(only), when only is None, appends self.lessons.findings(settings) to the report's findings, after the pack findings and before the budget is measured.
- show prints one LESSON_LINE per finding whose kind is in LESSON_KINDS (kind = finding.kind.words), after the backlog lines.
- The failed last line is printed whenever the report did not pass, also when the index holds no rule.
- A project with no lessons page and no citation is judged exactly as today.

It builds on:
- hscaffold.module.rule.lesson.page.page.LessonPageFile (render, parse, numbers, findings, read, write);
- hscaffold.module.rule.icon.icon.PageIconCheck (findings(text, file));
- hscaffold.module.rule.enforcer.registry.file.EnforcementRegistryFile (load(path) -> EnforcementRegistry, whose enforcers(rule_id) gives Enforcer with kind: EnforcerKind and path: Optional[str]);
- hscaffold.model.core.config.rule.config.RulesConfig (lessons_file, index_path, pages_dir, registry_path);
- Lesson and LessonStatus;
- RuleFinding and FindingKind;
- TextFile.

### <a id="k06"></a>K06: Tests of the lessons flow: add, update and list

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/lesson/conftest.py`
- `tests/module/rule/lesson/test_add.py`
- `tests/module/rule/lesson/test_update.py`
- `tests/module/rule/lesson/test_list.py`

**Done when:** `uv run pytest tests/module/rule/lesson/test_add.py tests/module/rule/lesson/test_update.py tests/module/rule/lesson/test_list.py -n 2` collects the tests, which fail only because the interface is not built yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of LessonLog, the flow behind `hscaffold rule lesson add`, `update` and `list --open`.

Specifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md):
- criterion 1: add gives the next free L-&lt;n>, the day's date and the status open;
- criterion 2: closing without proof exits 1 and changes nothing;
- criterion 3: worked around and by design;
- criterion 5: list --open;
- criterion 6: same bytes;
- criterion 7: no page until the first lesson.
UC-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md). BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md).

What to write:
- tests/module/rule/lesson/conftest.py: a fixture project in tmp_path. It holds harness.yaml with modules.rules true, a rule index with RULE-1, its page, an enforcement registry whose RULE-1 lists tests/test_gap.py as kind test, and that file. Add a console fixture built with TerminalConsole(probe=TtyProbe(interactive=False)) and an output capture, as tests/module/rule/check/test_run.py and tests/e2e/parity/doc/test_icon.py do. Pass a fixed today date.
- tests/module/rule/lesson/test_add.py, class TestAdd. Cover:
  - the first add creates settings.lessons_file with L-01, the given date and the status open, in the summary and the section;
  - a second add gives L-02;
  - after a lesson is removed by hand, the next ID is still max+1;
  - a missing or blank seen, what or cause raises SERuleLessonInputMissingError and writes nothing;
  - a page out of shape raises SERuleLessonPageUnreadableError and is left unchanged;
  - the same adds from two fresh projects give the same bytes.
- tests/module/rule/lesson/test_update.py, class TestUpdate. Cover:
  - closing with a fix, tests/test_gap.py and RULE-1 succeeds;
  - closing with no test, a test that does not exist, or a test no rule lists returns ExitCode.FAILURE, prints the problems and leaves the page's bytes unchanged;
  - worked-around with no test succeeds and is never closed;
  - by-design succeeds;
  - an unknown or malformed ID raises SERuleLessonUnknownError;
  - L-1 and l-01 both find L-01;
  - given tests and rules replace the old lists.
- tests/module/rule/lesson/test_list.py, class TestList. Cover:
  - show(open_only=True) prints the lessons that are not closed, one LINE each, and leaves out the closed ones;
  - show() prints them all;
  - with no page it prints NONE, returns SUCCESS and creates no file (criterion 7).

Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.lesson.lesson
- class LessonLog(RulesFlow): the lessons of the project, added, updated and listed through the lessons page.
  - NONE: ClassVar[str] = "No lesson yet."
  - ADDED: ClassVar[str] = "Recorded {ident}: {title}."
  - UPDATED: ClassVar[str] = "Updated {ident}: {status}."
  - REFUSED: ClassVar[str] = "{ident} stays {status}: it cannot be closed without its proof. Exit code 1."
  - LINE: ClassVar[str] = "{ident}  {status}  {title}"
  - __init__(self, root: Path, console: Optional[TerminalConsole] = None, page: Optional[LessonPageFile] = None, proof: Optional[LessonProof] = None, today: Optional[date] = None, logger: Optional[Logger] = None) -> None
  - lessons(self) -> List[Lesson]
  - add(self, title: str, seen: Optional[str] = None, what: Optional[str] = None, cause: Optional[str] = None) -> ExitCode
  - update(self, lesson_id: str, status: Optional[LessonStatus] = None, fix: Optional[str] = None, tests: Optional[List[str]] = None, rules: Optional[List[str]] = None) -> ExitCode
  - show(self, open_only: bool = False) -> ExitCode

Behaviour:
- The page is at self.project_path(settings.lessons_file), where settings = self.settings(self.harness()).
- lessons: page.read(path).
- add:
  - raises SERuleLessonInputMissingError (exit 2), writing nothing, when title, seen, what or cause is None or blank;
  - otherwise appends Lesson(number=&lt;highest number + 1, or 1>, title, date=(today or date.today()).isoformat(), status=LessonStatus.OPEN, seen, what, cause) and writes the page with page.write. The first lesson creates the page;
  - prints ADDED through the console and returns ExitCode.SUCCESS.
- update:
  - lesson_id matches the regex L-&lt;digits>, in any case. It is matched by number, so L-7 and L-07 are the same;
  - raises SERuleLessonUnknownError (exit 2) when it is malformed or no lesson has it;
  - the lesson is copied with each value given: status, fix, tests (replacing the list) and rules (replacing the list);
  - when the result is CLOSED and proof.problems(result, settings) is not empty, it prints each finding's subject and then REFUSED (status = page.status_label of the unchanged status), returns ExitCode.FAILURE and leaves the page's bytes unchanged;
  - otherwise it writes the page, prints UPDATED (status = page.status_label of the new status) and returns ExitCode.SUCCESS;
  - WORKED_AROUND and BY_DESIGN need no test.
- show:
  - prints one LINE per lesson, in page order (status = status.value): every lesson, or with open_only those whose status is not CLOSED;
  - prints NONE when there are none;
  - returns ExitCode.SUCCESS and never writes.
- Propagates:
  - SERuleLessonPageUnreadableError when the page exists out of shape;
  - SERuleConfigRefusedError and SERuleModuleOffError from RulesFlow.

It builds on:
- hscaffold.module.rule.flow.RulesFlow (root, console, harness(), settings(config), project_path(relative));
- hscaffold.module.rule.lesson.page.page.LessonPageFile (read, write, status_label);
- hscaffold.module.rule.lesson.proof.proof.LessonProof (problems(lesson, settings) -> List[RuleFinding]);
- hscaffold.module.rule.lesson.exception (SERuleLessonInputMissingError, SERuleLessonPageUnreadableError, SERuleLessonUnknownError);
- hscaffold.model.module.rule.lesson.lesson.Lesson and hscaffold.model.module.rule.lesson.enums.LessonStatus;
- RulesConfig.lessons_file (default docs/tickets/LESSONS.md);
- hscaffold.core.exception.enums.ExitCode.

### <a id="k07"></a>K07: Tests of the hscaffold rule lesson commands, their catalogue entries and the lessons parity test

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/command/rule/lesson/conftest.py`
- `tests/command/rule/lesson/test_add.py`
- `tests/command/rule/lesson/test_update.py`
- `tests/command/rule/lesson/test_list.py`
- `tests/command/rule/lesson/test_catalog.py`
- `tests/e2e/parity/hook/test_enforcer.py`

**Done when:** `uv run pytest tests/command/rule/lesson tests/e2e/parity/hook/test_enforcer.py -n 2` collects the tests, which fail only because the interface is not built yet. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the command group `hscaffold rule lesson` (add, update, list) through the Typer application, of its three entries in the harness-commands catalogue, and the parity test of `.claude/scripts/reports/lessons.py`.

Specifications:
- REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md): the commands (Proposed names) and their exit codes, 1 for a refused close.
- REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md): the parity row moves to carried, with its xfail removed.
- UC-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md).
- Parity page: docs/technical/parity.md.

tests/command/rule/ already holds five files, so these tests go in the sub-folder tests/command/rule/lesson/, named after the source file command/rule/lesson.py.

What to write:
- tests/command/rule/lesson/conftest.py: a project fixture (harness.yaml with modules.rules true, a rule RULE-1 with its page, a registry listing tests/test_gap.py as kind test, and that file) and a runner that invokes HscaffoldCommand().application() with typer.testing.CliRunner in that project, as tests/command/rule/test_rule.py does.
- tests/command/rule/lesson/test_add.py, class TestAdd. Cover:
  - `rule lesson add "Title" --seen s --what w --cause c` exits 0 and writes docs/tickets/LESSONS.md with L-01;
  - a missing --cause exits 2 and writes nothing.
- tests/command/rule/lesson/test_update.py, class TestUpdate. Cover:
  - `rule lesson update L-01 --status closed --fix f --test tests/test_gap.py --rule RULE-1` exits 0;
  - --status closed with a missing test exits 1 and leaves the page's bytes unchanged;
  - --status worked-around exits 0.
- tests/command/rule/lesson/test_list.py, class TestList: `rule lesson list --open` prints the lessons that are not closed and leaves out the closed one.
- tests/command/rule/lesson/test_catalog.py, class TestCatalog:
  - HarnessCommandCatalogFile().read() holds rule-lesson-add, rule-lesson-update and rule-lesson-list, kind terminal;
  - their words resolve to registered Typer commands (see tests/core/skill/catalog/test_registration.py).
- tests/e2e/parity/hook/test_enforcer.py: remove the xfail mark of test_the_engine_has_a_command_that_records_the_lessons and leave its body and docstring as they are. Change nothing else in the file.

Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Module hscaffold.command.rule.lesson
- class RuleLessonCommand(LifecycleCommand): the command class of hscaffold rule lesson. It holds no logic and calls LessonLog.
  - NAME: ClassVar[str] = "lesson"
  - HELP, ADD_HELP, UPDATE_HELP, LIST_HELP, TITLE_HELP, SEEN_HELP, WHAT_HELP, CAUSE_HELP, ID_HELP, STATUS_HELP, FIX_HELP, TEST_HELP, RULE_HELP, OPEN_HELP: ClassVar[str]
  - __init__(self, logger: Optional[Logger] = None) -> None
  - callback(self) -> Callable[..., None]: the bound show method.
  - register(self, app: typer.Typer) -> None: adds the group "lesson" (no_args_is_help=True) with the commands "add" (self.add), "update" (self.update) and "list" (self.show).
  - add(self, ctx: typer.Context, title: Annotated[str, typer.Argument(metavar="TITLE")], seen: Annotated[Optional[str], typer.Option("--seen")] = None, what: Annotated[Optional[str], typer.Option("--what")] = None, cause: Annotated[Optional[str], typer.Option("--cause")] = None) -> None
    - calls LessonLog(self._roots().project).add(title, seen, what, cause).
  - update(self, ctx: typer.Context, lesson_id: Annotated[str, typer.Argument(metavar="ID")], status: Annotated[Optional[LessonStatus], typer.Option("--status")] = None, fix: Annotated[Optional[str], typer.Option("--fix")] = None, test: Annotated[Optional[List[str]], typer.Option("--test")] = None, rule: Annotated[Optional[List[str]], typer.Option("--rule")] = None) -> None
    - calls LessonLog(self._roots().project).update(lesson_id, status, fix, test, rule).
  - show(self, ctx: typer.Context, open_only: Annotated[bool, typer.Option("--open")] = False) -> None
    - calls LessonLog(self._roots().project).show(open_only).
  - Each method ends with self._leave(ctx, code).
- Exit codes: 0 on success, 1 for a refused close (ExitCode.FAILURE), 2 for a usage error (SERuleLessonInputMissingError, SERuleLessonUnknownError).

hscaffold.command.rule.rule.RuleCommand.register also calls RuleLessonCommand().register(group), so the commands are hscaffold rule lesson add|update|list.

src/hscaffold/conf/app.yaml, section harness-commands, gains three entries, each with kind terminal and confirms false:
- name rule-lesson-add, words [rule, lesson, add], arguments "&lt;title> --seen &lt;text> --what &lt;text> --cause &lt;text>", summary "Record a lesson of the harness the day it is met."
- name rule-lesson-update, words [rule, lesson, update], arguments "&lt;id> [--status &lt;status>] [--fix &lt;text>] [--test &lt;path>] [--rule &lt;id>]", summary "Change a lesson, closing it only with its fix, its test and the rule that lists it."
- name rule-lesson-list, words [rule, lesson, list], arguments "[--open]", summary "List the lessons, or only those not closed."

It builds on:
- hscaffold.module.rule.lesson.lesson.LessonLog (add, update, show), which writes RulesConfig.lessons_file (default docs/tickets/LESSONS.md);
- hscaffold.model.module.rule.lesson.enums.LessonStatus (by-design, closed, open, worked-around);
- hscaffold.command.lifecycle.lifecycle.LifecycleCommand (_roots(), _leave(ctx, code));
- hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile;
- hscaffold.command.hscaffold.HscaffoldCommand.

### <a id="k08"></a>K08: The Lesson model, LessonStatus and the new finding kinds

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K11](#k11), [K12](#k12), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/lesson/__init__.py`
- `src/hscaffold/model/module/rule/lesson/enums.py`
- `src/hscaffold/model/module/rule/lesson/lesson.py`
- `src/hscaffold/model/module/rule/lesson/exception/__init__.py`
- `src/hscaffold/model/module/rule/lesson/exception/lesson_exceptions.py`
- `src/hscaffold/model/module/rule/enums.py`

**Done when:** `uv run pytest tests/model/module/rule -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/model/module/rule` and `uv run mypy src/hscaffold/model/module/rule` report nothing.

**Brief:**

Build the Pydantic model of one lesson of the lessons page and its status enum, and add the finding kinds of the lessons and icons checks to FindingKind.

Specifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md) and REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md). Layout (D37 models): docs/specs/03-technical/repository-layout.md.

Follow AGENT.md, Pydantic models and Exceptions:
- every field has a Field(description=...) and a validate_&lt;field> validator with mode="before";
- extra="forbid" and frozen=True;
- the model imports only hscaffold.model and hscaffold.core.exception, and never logs.
Take model/module/rule/finding/ and its exception folder as the pattern. Write the exception messages with the exception-and-log-messages skill. The tests are in tests/model/module/rule/lesson/ and tests/model/module/rule/test_enums.py: make them pass without changing them.

Interface (the tests and the code meet on it): Module hscaffold.model.module.rule.lesson.enums
- @unique class LessonStatus(StrEnum): BY_DESIGN = "by-design", CLOSED = "closed", OPEN = "open", WORKED_AROUND = "worked-around".

Module hscaffold.model.module.rule.lesson.lesson
- class Lesson(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True).
  - NUMBER_MIN: ClassVar[int] = 1
  - number: int. Required, >= NUMBER_MIN, bool refused. Raises SELessonInvalidNumber.
  - title: str. Required, stripped, not empty, one line, no "|". Raises SELessonInvalidTitle.
  - date: str. Required, a real calendar day written YYYY-MM-DD. Raises SELessonInvalidDate.
  - status: LessonStatus = LessonStatus.OPEN. A member or its value, None becomes OPEN. Raises SELessonInvalidStatus.
  - seen: str, what: str, cause: str. Required, stripped, not empty. Raise SELessonInvalidSeen, SELessonInvalidWhat and SELessonInvalidCause.
  - fix: str = "". Stripped, None becomes "". Raises SELessonInvalidFix when it is not a string.
  - tests: List[str] = []. Each item stripped, not empty, no backtick, None becomes []. Raises SELessonInvalidTests.
  - rules: List[str] = []. Same rules as tests. Raises SELessonInvalidRules.
  - @property ident -> str: f"L-{number:02d}" (L-01, L-123).
  - Validators are named validate_&lt;field>, mode="before".

Module hscaffold.model.module.rule.lesson.exception
- Re-exports, in a sorted __all__, the classes of lesson_exceptions.py:
  - SEInvalidLessonException(SEInvalidModelException), first;
  - then, each subclassing SEInvalidLessonException: SELessonInvalidCause, SELessonInvalidDate, SELessonInvalidFix, SELessonInvalidNumber, SELessonInvalidRules, SELessonInvalidSeen, SELessonInvalidStatus, SELessonInvalidTests, SELessonInvalidTitle, SELessonInvalidWhat.
- Each is constructed as SEInvalidModelException(cause, action), as in hscaffold.model.core.config.rule.exception.

Module hscaffold.model.module.rule.enums, FindingKind
- Gains these members, kept in alphabetical order with the others: ICON_MISSING = "icon-missing", LESSON_CITATION_UNKNOWN = "lesson-citation-unknown", LESSON_ID_REPEATED = "lesson-id-repeated", LESSON_PAGE_RESHAPED = "lesson-page-reshaped", LESSON_PAGE_UNREADABLE = "lesson-page-unreadable", LESSON_PART_MISSING = "lesson-part-missing", LESSON_PROOF_MISSING = "lesson-proof-missing".
- words and is_question are unchanged: is_question is true for EXAMPLES_MISSING only.

### <a id="k09"></a>K09: The rules.lessons-file setting

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K12](#k12), [K15](#k15), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/rule/config.py`
- `src/hscaffold/model/core/config/rule/exception/rules_config_exceptions.py`
- `src/hscaffold/model/core/config/rule/exception/__init__.py`

**Done when:** `uv run pytest tests/model/core/config -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/model/core/config/rule` and `uv run mypy src/hscaffold/model/core/config/rule` report nothing.

**Brief:**

Add the setting `rules.lessons-file`, the path of the lessons page, to RulesConfig, with its exception.

Specifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md), criterion 1 (Proposed path docs/tickets/LESSONS.md). E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md) for the sibling registry-path.

Write validate_lessons_file like validate_index_path. List the new field under Attributes: of the class docstring. Add SERulesConfigInvalidLessonsFile to rules_config_exceptions.py, sorted after its base, and to the sorted __all__ of the exception package. The tests are in tests/model/core/config/rule/test_config.py: make them pass unchanged.

Then run the tests that dump or compare the harness configuration (tests/model/core/config, tests/module/rule, tests/module/setup). If a test of a file this task does not own breaks because of the new default key, report it in blocked_by rather than changing it (TKT-19).

Interface (the tests and the code meet on it): Module hscaffold.model.core.config.rule.config, class RulesConfig(HarnessSection), gains:
- lessons_file: str = Field(default="docs/tickets/LESSONS.md", description="The lessons page."), written lessons-file in harness.yaml (kebab-case keys, like index-path).
- @field_validator("lessons_file", mode="before") validate_lessons_file(cls, value: JsonValue) -> JsonValue:
  - None gives the default;
  - a string that is not empty once stripped and that UNSAFE_PATH does not match is returned stripped;
  - anything else raises SERulesConfigInvalidLessonsFile("Invalid lessons-file: {value!r}.", "Give a relative path inside the repository, without '..' or backslashes.").

Module hscaffold.model.core.config.rule.exception exports SERulesConfigInvalidLessonsFile(SEInvalidRulesConfigException). It is defined in rules_config_exceptions.py and listed in the sorted __all__.

### <a id="k10"></a>K10: The icons check of a page

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K08](#k08) | [K13](#k13), [K17](#k17), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/icon/__init__.py`
- `src/hscaffold/module/rule/icon/icon.py`

**Done when:** `uv run pytest tests/module/rule/icon tests/e2e/parity/doc/test_icon.py tests/module/document -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/rule/icon` and `uv run mypy src/hscaffold/module/rule/icon` report nothing.

**Brief:**

Build PageIconCheck, which reports each heading of a Markdown page that does not start with an icon of the one document icon list. It reads pages and never rewrites them.

Specifications: REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md):
- criterion 1: every heading starts with its icon;
- criterion 8: the anchors are made from the words only;
- criterion 9: spec check still matches headings by their words, so this check stays apart and leaves the verdict of `hscaffold spec check` unchanged.
REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md): this is the feature of the parity row of .claude/scripts/docs/icons.py. Layout: docs/specs/03-technical/repository-layout.md.

Use DocumentIcons and DocumentHeading of module/document. Write no icon in Python. Log at DEBUG for each page read and at INFO for the count found, never the page text. Follow AGENT.md, File shape, Logging, Docstrings. The tests are tests/module/rule/icon/test_icon.py and test_a_heading_without_its_icon_is_reported in tests/e2e/parity/doc/test_icon.py: make them pass unchanged.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.icon.icon
- class PageIconCheck: the check that every heading of a Markdown page starts with an icon of the document icon list.
  - HEADING: ClassVar[Pattern[str]] = re.compile(r"^#{1,6} ")
  - FENCES: ClassVar[Tuple[str, ...]] = ("&#96;&#96;&#96;", "~~~")
  - __init__(self, icons: Optional[DocumentIcons] = None, heading: Optional[DocumentHeading] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
  - findings(self, text: str, file: str) -> List[RuleFinding]
    - Checks every line that HEADING matches, outside a block fenced by a line starting (after left spaces) with one of FENCES.
    - Each such line gives one RuleFinding(kind=FindingKind.ICON_MISSING, subject=DocumentHeading.words(line), file=file, line=&lt;1-based line number>) when its text after the '#' run and its space, with HTML anchor tags removed (DocumentHeading.ANCHOR), does not start with an icon of DocumentIcons.every_icon() followed by a space.
    - Gives [] when every heading carries one.
  - inspect(self, root: Path, folder: str) -> List[RuleFinding]
    - The findings of every *.md file below root joined with the POSIX folder, files sorted by their relative POSIX path, each finding's file being that path from root.
    - Reads only, never writes. Gives [] when the folder does not exist.
  - Raises: SEDocumentIconListUnreadable or SEDocumentIconListInvalid from DocumentIcons when the list cannot be read, and SETextFileUnreadable from TextFile.read. It does not catch them.

It builds on:
- hscaffold.module.document.icon.icon.DocumentIcons (every_icon() -> List[str]);
- hscaffold.module.document.heading.heading.DocumentHeading (ANCHOR, words(line) -> str);
- hscaffold.core.file.text.text.TextFile (read(path) -> str);
- hscaffold.model.module.rule.finding.finding.RuleFinding (kind, rule_id, subject, file, line);
- hscaffold.model.module.rule.enums.FindingKind.ICON_MISSING = "icon-missing".

### <a id="k11"></a>K11: The lessons page file, its template and the lesson errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K08](#k08) | [K12](#k12), [K13](#k13), [K15](#k15), [K17](#k17), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/lesson/__init__.py`
- `src/hscaffold/module/rule/lesson/page/__init__.py`
- `src/hscaffold/module/rule/lesson/page/page.py`
- `src/hscaffold/module/rule/lesson/exception/__init__.py`
- `src/hscaffold/module/rule/lesson/exception/rule_lesson_errors.py`
- `src/hscaffold/conf/templates/rule/lesson-page.md`

**Done when:** `uv run pytest tests/module/rule/lesson/page tests/module/rule/lesson/exception tests/module/document -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/rule/lesson` and `uv run mypy src/hscaffold/module/rule/lesson` report nothing.

**Brief:**

Build LessonPageFile, the only reader and writer of the lessons page, and its template. Also add the errors of the lessons feature.

Specifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md):
- one generated page that only its command writes;
- each lesson with its ID, what was seen, what happened and its cause;
- the same input writes the same bytes;
- icons from the one list.
REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md):
- a template names entries of the list, as {{icon:&lt;name>}}, and holds no icon of its own;
- the only icons in Python are the terminal's.
Platforms: docs/specs/05-non-functional/platforms.md (same bytes on Windows, macOS and Linux). Layout: docs/specs/03-technical/repository-layout.md (Markdown only in conf/templates/&lt;owner>/). The bootstrap's equivalent, for reference: .claude/scripts/bootstrap_harness/reports/lessons/lessons_page.py.

The template src/hscaffold/conf/templates/rule/lesson-page.md holds:
- the title, "# {{icon:rule}} Harness lessons";
- a short introduction in British English: every gap the harness causes or lets through, recorded the day it is met;
- "## {{icon:how-to-read}} How this page works", with bullets saying that hscaffold rule lesson add records a lesson, update changes it, list --open lists those not closed, and hscaffold rule check refuses a page in another shape or a lesson cited that the page does not hold. A lesson has an ID that never changes and is closed only with its fix, a test that fails without it and the rule that lists that test;
- the four-row status table of the interface.
Read the template through AppConfigFile().templates(), as module/rule/efficiency/writing/writing.py does, and fill it with DocumentIcons.fill.

Read and write through TextFile. Log paths and counts only, never lesson text. Write the messages with the exception-and-log-messages skill. Follow AGENT.md, File shape, Logging, Exceptions and Data and enums.

The tests are in tests/module/rule/lesson/page/ and tests/module/rule/lesson/exception/: make them pass unchanged. tests/module/document/template/ must still pass.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.lesson.page.page
- class LessonPageFile: the lessons page, read and written by this class only.
  - TEMPLATE: ClassVar[str] = "rule/lesson-page.md" (relative to AppConfigFile().templates())
  - WIDTH_COLS: ClassVar[int] = 120
  - NO_FIX: ClassVar[str] = "None yet."
  - NO_LESSON: ClassVar[str] = "No lesson yet."
  - STATUS_ICONS: ClassVar[Dict[LessonStatus, str]] = {OPEN: "not-started", WORKED_AROUND: "warning", CLOSED: "done", BY_DESIGN: "information"}. These are names of the document-icons list of app.yaml.
  - STATUS_WORDS: ClassVar[Dict[LessonStatus, str]] = {OPEN: "Open", WORKED_AROUND: "Worked around", CLOSED: "Closed", BY_DESIGN: "By design"}
  - PARTS: ClassVar[Tuple[str, ...]] = ("Status", "Seen", "What happened", "Cause", "Fix", "Test", "Rule")
  - REQUIRED: ClassVar[Tuple[str, ...]] = ("Status", "Seen", "What happened", "Cause", "Fix")
  - __init__(self, icons: Optional[DocumentIcons] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
  - status_label(self, status: LessonStatus) -> str: f"{icons.icon(STATUS_ICONS[status])} {STATUS_WORDS[status]}", such as "✅ Closed".
  - render(self, lessons: List[Lesson]) -> str
  - numbers(self, text: str) -> List[int]
  - findings(self, text: str, file: str) -> List[RuleFinding]
  - parse(self, text: str) -> List[Lesson]
  - read(self, path: Path) -> List[Lesson]
  - write(self, path: Path, lessons: List[Lesson]) -> None

The page render writes: lines joined by "\n", ending with exactly one "\n", in three parts.
1. The template conf/templates/rule/lesson-page.md filled by DocumentIcons.fill, its trailing new lines stripped. It holds:
   - the title "# {{icon:rule}} Harness lessons" and a short introduction;
   - a "## {{icon:how-to-read}} How this page works" section naming hscaffold rule lesson add, update, list --open and hscaffold rule check;
   - the table of the four statuses: "| {{icon:not-started}} Open | ... |", "| {{icon:warning}} Worked around | ... |", "| {{icon:done}} Closed | ... |", "| {{icon:information}} By design | ... |".
2. The summary, in this order:
   - "", then "## " + icon("summary") + " Summary", then "";
   - then "| ID | Date | Problem | Status |", "| --- | --- | --- | --- |" and one row per lesson, by number: "| [L-01](#l-01) | 2026-12-29 | &lt;title> | &lt;status_label> |";
   - or the line NO_LESSON when there is none.
3. The lessons:
   - "", then "## " + icon("contents") + " Lessons";
   - then, for each lesson by number: "", '### &lt;a id="l-01">&lt;/a>' + icon(STATUS_ICONS[status]) + " L-01: &lt;title>", "" and one bullet per part:
     - "- **Status:** &lt;status_label>";
     - "- **Seen:** ...";
     - "- **What happened:** ...";
     - "- **Cause:** ...";
     - "- **Fix:** ...", with NO_FIX when the fix is empty;
     - "- **Test:** `a`, `b`", only when there are tests;
     - "- **Rule:** `RULE-1`, `RULE-2`", only when there are rules.
   - Each bullet has its white space made single and is wrapped at WIDTH_COLS with textwrap.fill, subsequent_indent two spaces, break_long_words=False and break_on_hyphens=False.
   - The anchor uses the number written with two digits, as Lesson.ident does.

The other methods:
- numbers: the numbers of every lesson heading, in page order, even when the page is out of shape.
- findings: [] when the page is in its shape. Otherwise one RuleFinding (file=file) per fault:
  - LESSON_ID_REPEATED: once per ID used twice, the subject naming it ("L-03");
  - LESSON_PART_MISSING: one per missing REQUIRED part (subject "L-01: Cause"), and "L-01: Test" or "L-01: Rule" for a closed lesson that lacks them;
  - LESSON_PAGE_UNREADABLE: an unknown status label, an unknown or repeated part, a line that belongs to no part, an anchor that differs from its ID, a lesson with no summary row, or a value the Lesson model refuses.
- parse: the lessons, in section order, the date taken from the summary row. It raises SERuleLessonPageUnreadableError, naming the first fault, when findings is not empty.
- read: [] when the path is no file, writing nothing; otherwise parse(TextFile.read(path)).
- write: TextFile.write(path, render(lessons)), with the parent folders created. The same lessons give the same bytes on every OS.
- No icon is written in Python: every icon comes from DocumentIcons.

Module hscaffold.module.rule.lesson.exception
- Re-exports, in a sorted __all__, the classes of rule_lesson_errors.py. Each is constructed as SEError(cause, action), like hscaffold.module.rule.exception.
  - SERuleLessonError(SERuleError): EXIT_CODE ExitCode.FAILURE.
  - SERuleLessonInputMissingError(SERuleLessonError): EXIT_CODE ExitCode.USAGE.
  - SERuleLessonPageUnreadableError(SERuleLessonError): EXIT_CODE ExitCode.FAILURE.
  - SERuleLessonUnknownError(SERuleLessonError): EXIT_CODE ExitCode.USAGE.

It builds on:
- hscaffold.model.module.rule.lesson.lesson.Lesson (number, title, date, status, seen, what, cause, fix, tests, rules, ident);
- hscaffold.model.module.rule.lesson.enums.LessonStatus;
- FindingKind.LESSON_ID_REPEATED, LESSON_PART_MISSING and LESSON_PAGE_UNREADABLE;
- RuleFinding;
- DocumentIcons (icon(name), fill(text), every_icon());
- TextFile (read, write);
- hscaffold.core.config.app.file.AppConfigFile().templates().

### <a id="k12"></a>K12: The proof of a closed lesson

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K08](#k08), [K09](#k09), [K11](#k11) | [K13](#k13), [K15](#k15), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/lesson/proof/__init__.py`
- `src/hscaffold/module/rule/lesson/proof/proof.py`

**Done when:** `uv run pytest tests/module/rule/lesson/proof -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/rule/lesson/proof` and `uv run mypy src/hscaffold/module/rule/lesson/proof` report nothing.

**Brief:**

Build LessonProof, which tells what a closed lesson lacks of its proof: its fix, a test that exists, and a rule whose enforcers list that test.

Specifications:
- REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md), criteria 2 and 3.
- UC-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md): a gap is closed with the fix, a test that fails without it and the rule with its enforcers in the registry.
- BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md).
- E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md): the registry entry at rules.registry-path.

Use EnforcementRegistryFile of module/rule/enforcer/registry/ and read how its load treats a missing file. A registry file that does not exist must list no test, which gives a LESSON_PROOF_MISSING finding. Log at WARNING when a closed lesson lacks its proof, with its ID and the count only. Follow AGENT.md. This task's tests are tests/module/rule/lesson/proof/test_proof.py: make them pass unchanged.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.lesson.proof.proof
- class LessonProof: what a closed lesson must have, its fix, a test that exists and a rule that lists it.
  - __init__(self, root: Path, registry: Optional[EnforcementRegistryFile] = None, logger: Optional[Logger] = None) -> None
  - problems(self, lesson: Lesson, settings: RulesConfig) -> List[RuleFinding]
    - Gives [] unless lesson.status is LessonStatus.CLOSED.
    - Otherwise one RuleFinding(kind=FindingKind.LESSON_PROOF_MISSING, subject=&lt;one sentence naming lesson.ident and what it lacks>, file=settings.lessons_file) per gap, in this order:
      - the fix is empty;
      - there is no test;
      - there is no rule;
      - a test's file does not exist below root (POSIX path);
      - an existing test is listed by no rule of lesson.rules as an enforcer of kind EnforcerKind.TEST with that path, in the registry read by EnforcementRegistryFile.load(root / settings.registry_path). A registry file that does not exist lists no test.
  - Raises SERuleRegistryUnreadableError when the registry exists and cannot be read.

Module hscaffold.module.rule.lesson.check.check
- class LessonCheck: the check of the lessons page and of the lessons the harness cites.
  - CITATION: ClassVar[Pattern[str]] = re.compile(r"\bL-(\d+)\b")
  - CITING_FOLDERS: ClassVar[Tuple[str, ...]] = ("skills", "agents")
  - __init__(self, root: Path, page: Optional[LessonPageFile] = None, proof: Optional[LessonProof] = None, icons: Optional[PageIconCheck] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
  - findings(self, settings: RulesConfig) -> List[RuleFinding], in this order:
    1. When the file settings.lessons_file exists:
       - page.findings(text, settings.lessons_file);
       - when those are empty, one LESSON_PAGE_RESHAPED finding (file=lessons_file) when page.render(page.parse(text)) != text;
       - then icons.findings(text, settings.lessons_file);
       - then proof.problems(lesson, settings) for each lesson.
    2. The citations:
       - The citing files, sorted by relative POSIX path, are settings.index_path, every file below settings.pages_dir, and every *.md file below root with a path segment in CITING_FOLDERS. Nothing below .git is read, and the lessons page is left out.
       - Each number cited that page.numbers(text) does not hold gives one LESSON_CITATION_UNKNOWN finding (file=&lt;citing file>, subject="L-&lt;nn>", line=&lt;first line citing it>). No number is held when the page does not exist, and numbers are compared as integers.
    - No page and no citation give []. It reads only and never writes.

Module hscaffold.module.rule.check.check, class RuleCheck, changes:
- LESSON_KINDS: ClassVar[Tuple[FindingKind, ...]] = (FindingKind.ICON_MISSING, FindingKind.LESSON_CITATION_UNKNOWN, FindingKind.LESSON_ID_REPEATED, FindingKind.LESSON_PAGE_RESHAPED, FindingKind.LESSON_PAGE_UNREADABLE, FindingKind.LESSON_PART_MISSING, FindingKind.LESSON_PROOF_MISSING)
- LESSON_LINE: ClassVar[str] = "Lesson  {file}: {kind}: {subject}  FAIL"
- __init__ gains lessons: Optional[LessonCheck] = None, placed after packs and before logger. The attribute is lessons, LessonCheck(root) by default.
- inspect is unchanged.
- check(only), when only is None, appends self.lessons.findings(settings) to the report's findings, after the pack findings and before the budget is measured.
- show prints one LESSON_LINE per finding whose kind is in LESSON_KINDS (kind = finding.kind.words), after the backlog lines.
- The failed last line is printed whenever the report did not pass, also when the index holds no rule.
- A project with no lessons page and no citation is judged exactly as today.

It builds on:
- hscaffold.module.rule.lesson.page.page.LessonPageFile (render, parse, numbers, findings, read, write);
- hscaffold.module.rule.icon.icon.PageIconCheck (findings(text, file));
- hscaffold.module.rule.enforcer.registry.file.EnforcementRegistryFile (load(path) -> EnforcementRegistry, whose enforcers(rule_id) gives Enforcer with kind: EnforcerKind and path: Optional[str]);
- hscaffold.model.core.config.rule.config.RulesConfig (lessons_file, index_path, pages_dir, registry_path);
- Lesson and LessonStatus;
- RuleFinding and FindingKind;
- TextFile.

### <a id="k13"></a>K13: The check of the lessons page and of the lessons the harness cites

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K10](#k10), [K11](#k11), [K12](#k12) | [K14](#k14), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/lesson/check/__init__.py`
- `src/hscaffold/module/rule/lesson/check/check.py`

**Done when:** `uv run pytest tests/module/rule/lesson/check -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/rule/lesson/check` and `uv run mypy src/hscaffold/module/rule/lesson/check` report nothing.

**Brief:**

Build LessonCheck, which `hscaffold rule check` runs. It finds:
- a lessons page edited by hand into another shape;
- a lesson that lacks a part, its proof included;
- an ID used twice;
- a heading of the page without its icon;
- a rule, skill or agent of the harness that cites an L-&lt;n> the page does not hold.

Specifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md):
- criterion 4;
- criterion 7: no page and no citation pass;
- Measure: lessons cited that the page does not hold, 0.
REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md): the page takes its icons from the one list. UC-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md). The bootstrap's equivalent, for reference: .claude/scripts/bootstrap_harness/reports/lessons/lessons_checker.py, which reads tracked files with git. This one walks the project's files with pathlib and skips .git, so it needs no Git.

Read every file through TextFile. Skip, with a DEBUG log, a file that is not UTF-8 text. Log counts and paths, never file text. Follow AGENT.md. The tests are tests/module/rule/lesson/check/test_check.py: make them pass unchanged.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.lesson.proof.proof
- class LessonProof: what a closed lesson must have, its fix, a test that exists and a rule that lists it.
  - __init__(self, root: Path, registry: Optional[EnforcementRegistryFile] = None, logger: Optional[Logger] = None) -> None
  - problems(self, lesson: Lesson, settings: RulesConfig) -> List[RuleFinding]
    - Gives [] unless lesson.status is LessonStatus.CLOSED.
    - Otherwise one RuleFinding(kind=FindingKind.LESSON_PROOF_MISSING, subject=&lt;one sentence naming lesson.ident and what it lacks>, file=settings.lessons_file) per gap, in this order:
      - the fix is empty;
      - there is no test;
      - there is no rule;
      - a test's file does not exist below root (POSIX path);
      - an existing test is listed by no rule of lesson.rules as an enforcer of kind EnforcerKind.TEST with that path, in the registry read by EnforcementRegistryFile.load(root / settings.registry_path). A registry file that does not exist lists no test.
  - Raises SERuleRegistryUnreadableError when the registry exists and cannot be read.

Module hscaffold.module.rule.lesson.check.check
- class LessonCheck: the check of the lessons page and of the lessons the harness cites.
  - CITATION: ClassVar[Pattern[str]] = re.compile(r"\bL-(\d+)\b")
  - CITING_FOLDERS: ClassVar[Tuple[str, ...]] = ("skills", "agents")
  - __init__(self, root: Path, page: Optional[LessonPageFile] = None, proof: Optional[LessonProof] = None, icons: Optional[PageIconCheck] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
  - findings(self, settings: RulesConfig) -> List[RuleFinding], in this order:
    1. When the file settings.lessons_file exists:
       - page.findings(text, settings.lessons_file);
       - when those are empty, one LESSON_PAGE_RESHAPED finding (file=lessons_file) when page.render(page.parse(text)) != text;
       - then icons.findings(text, settings.lessons_file);
       - then proof.problems(lesson, settings) for each lesson.
    2. The citations:
       - The citing files, sorted by relative POSIX path, are settings.index_path, every file below settings.pages_dir, and every *.md file below root with a path segment in CITING_FOLDERS. Nothing below .git is read, and the lessons page is left out.
       - Each number cited that page.numbers(text) does not hold gives one LESSON_CITATION_UNKNOWN finding (file=&lt;citing file>, subject="L-&lt;nn>", line=&lt;first line citing it>). No number is held when the page does not exist, and numbers are compared as integers.
    - No page and no citation give []. It reads only and never writes.

Module hscaffold.module.rule.check.check, class RuleCheck, changes:
- LESSON_KINDS: ClassVar[Tuple[FindingKind, ...]] = (FindingKind.ICON_MISSING, FindingKind.LESSON_CITATION_UNKNOWN, FindingKind.LESSON_ID_REPEATED, FindingKind.LESSON_PAGE_RESHAPED, FindingKind.LESSON_PAGE_UNREADABLE, FindingKind.LESSON_PART_MISSING, FindingKind.LESSON_PROOF_MISSING)
- LESSON_LINE: ClassVar[str] = "Lesson  {file}: {kind}: {subject}  FAIL"
- __init__ gains lessons: Optional[LessonCheck] = None, placed after packs and before logger. The attribute is lessons, LessonCheck(root) by default.
- inspect is unchanged.
- check(only), when only is None, appends self.lessons.findings(settings) to the report's findings, after the pack findings and before the budget is measured.
- show prints one LESSON_LINE per finding whose kind is in LESSON_KINDS (kind = finding.kind.words), after the backlog lines.
- The failed last line is printed whenever the report did not pass, also when the index holds no rule.
- A project with no lessons page and no citation is judged exactly as today.

It builds on:
- hscaffold.module.rule.lesson.page.page.LessonPageFile (render, parse, numbers, findings, read, write);
- hscaffold.module.rule.icon.icon.PageIconCheck (findings(text, file));
- hscaffold.module.rule.enforcer.registry.file.EnforcementRegistryFile (load(path) -> EnforcementRegistry, whose enforcers(rule_id) gives Enforcer with kind: EnforcerKind and path: Optional[str]);
- hscaffold.model.core.config.rule.config.RulesConfig (lessons_file, index_path, pages_dir, registry_path);
- Lesson and LessonStatus;
- RuleFinding and FindingKind;
- TextFile.

### <a id="k15"></a>K15: The lessons flow: add, update and list

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K09](#k09), [K11](#k11), [K12](#k12) | [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/lesson/lesson.py`

**Done when:** `uv run pytest tests/module/rule/lesson -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/rule/lesson` and `uv run mypy src/hscaffold/module/rule/lesson` report nothing.

**Brief:**

Build LessonLog, the flow behind `hscaffold rule lesson add`, `update` and `list --open`. It is the only writer of the lessons page, through LessonPageFile.

Specifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md):
- criterion 1: the next free L-&lt;n>, the day's date, the status open;
- criterion 2: closing without proof exits 1 and changes nothing;
- criterion 3: worked around and by design, never closed without a test;
- criterion 5: list --open;
- criterion 6: same bytes;
- criterion 7: no page until the first lesson.
UC-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md). BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md).

Subclass RulesFlow of module/rule/flow.py, as RuleCheck does. Print through self.console only. Log at INFO what was done, with IDs and counts, never lesson text. Log at ERROR before each raise. Write the messages with the exception-and-log-messages skill. Follow AGENT.md. The tests are tests/module/rule/lesson/test_add.py, test_update.py and test_list.py: make them pass unchanged.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.lesson.lesson
- class LessonLog(RulesFlow): the lessons of the project, added, updated and listed through the lessons page.
  - NONE: ClassVar[str] = "No lesson yet."
  - ADDED: ClassVar[str] = "Recorded {ident}: {title}."
  - UPDATED: ClassVar[str] = "Updated {ident}: {status}."
  - REFUSED: ClassVar[str] = "{ident} stays {status}: it cannot be closed without its proof. Exit code 1."
  - LINE: ClassVar[str] = "{ident}  {status}  {title}"
  - __init__(self, root: Path, console: Optional[TerminalConsole] = None, page: Optional[LessonPageFile] = None, proof: Optional[LessonProof] = None, today: Optional[date] = None, logger: Optional[Logger] = None) -> None
  - lessons(self) -> List[Lesson]
  - add(self, title: str, seen: Optional[str] = None, what: Optional[str] = None, cause: Optional[str] = None) -> ExitCode
  - update(self, lesson_id: str, status: Optional[LessonStatus] = None, fix: Optional[str] = None, tests: Optional[List[str]] = None, rules: Optional[List[str]] = None) -> ExitCode
  - show(self, open_only: bool = False) -> ExitCode

Behaviour:
- The page is at self.project_path(settings.lessons_file), where settings = self.settings(self.harness()).
- lessons: page.read(path).
- add:
  - raises SERuleLessonInputMissingError (exit 2), writing nothing, when title, seen, what or cause is None or blank;
  - otherwise appends Lesson(number=&lt;highest number + 1, or 1>, title, date=(today or date.today()).isoformat(), status=LessonStatus.OPEN, seen, what, cause) and writes the page with page.write. The first lesson creates the page;
  - prints ADDED through the console and returns ExitCode.SUCCESS.
- update:
  - lesson_id matches the regex L-&lt;digits>, in any case. It is matched by number, so L-7 and L-07 are the same;
  - raises SERuleLessonUnknownError (exit 2) when it is malformed or no lesson has it;
  - the lesson is copied with each value given: status, fix, tests (replacing the list) and rules (replacing the list);
  - when the result is CLOSED and proof.problems(result, settings) is not empty, it prints each finding's subject and then REFUSED (status = page.status_label of the unchanged status), returns ExitCode.FAILURE and leaves the page's bytes unchanged;
  - otherwise it writes the page, prints UPDATED (status = page.status_label of the new status) and returns ExitCode.SUCCESS;
  - WORKED_AROUND and BY_DESIGN need no test.
- show:
  - prints one LINE per lesson, in page order (status = status.value): every lesson, or with open_only those whose status is not CLOSED;
  - prints NONE when there are none;
  - returns ExitCode.SUCCESS and never writes.
- Propagates:
  - SERuleLessonPageUnreadableError when the page exists out of shape;
  - SERuleConfigRefusedError and SERuleModuleOffError from RulesFlow.

It builds on:
- hscaffold.module.rule.flow.RulesFlow (root, console, harness(), settings(config), project_path(relative));
- hscaffold.module.rule.lesson.page.page.LessonPageFile (read, write, status_label);
- hscaffold.module.rule.lesson.proof.proof.LessonProof (problems(lesson, settings) -> List[RuleFinding]);
- hscaffold.module.rule.lesson.exception (SERuleLessonInputMissingError, SERuleLessonPageUnreadableError, SERuleLessonUnknownError);
- hscaffold.model.module.rule.lesson.lesson.Lesson and hscaffold.model.module.rule.lesson.enums.LessonStatus;
- RulesConfig.lessons_file (default docs/tickets/LESSONS.md);
- hscaffold.core.exception.enums.ExitCode.

### <a id="k14"></a>K14: Report the lessons check in hscaffold rule check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K05](#k05), [K13](#k13) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/check/check.py`

**Done when:** `uv run pytest tests/module/rule tests/command/rule tests/e2e/parity/hook -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/rule/check` and `uv run mypy src/hscaffold/module/rule/check` report nothing.

**Brief:**

Make RuleCheck.check, the flow of `hscaffold rule check`, run LessonCheck when every rule is checked, and print its findings. A project with no lessons page and no citation must be judged exactly as today (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Specifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md), criterion 4: `hscaffold rule check` fails and names each problem. UC-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md). REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md) for ICON_MISSING.

Add the constructor argument and its docstring entries, the two ClassVars, the lines in show and the fix to the last line of a failed report with an empty index. Keep inspect unchanged, so that `rule enforce` and the parity tests that call inspect print and find what they did. Follow AGENT.md: banners, docstrings, sync methods before async ones. The tests are the new tests of tests/module/rule/check/test_run.py, and every existing test of tests/module/rule and tests/command/rule must still pass.

Interface (the tests and the code meet on it): Module hscaffold.module.rule.lesson.proof.proof
- class LessonProof: what a closed lesson must have, its fix, a test that exists and a rule that lists it.
  - __init__(self, root: Path, registry: Optional[EnforcementRegistryFile] = None, logger: Optional[Logger] = None) -> None
  - problems(self, lesson: Lesson, settings: RulesConfig) -> List[RuleFinding]
    - Gives [] unless lesson.status is LessonStatus.CLOSED.
    - Otherwise one RuleFinding(kind=FindingKind.LESSON_PROOF_MISSING, subject=&lt;one sentence naming lesson.ident and what it lacks>, file=settings.lessons_file) per gap, in this order:
      - the fix is empty;
      - there is no test;
      - there is no rule;
      - a test's file does not exist below root (POSIX path);
      - an existing test is listed by no rule of lesson.rules as an enforcer of kind EnforcerKind.TEST with that path, in the registry read by EnforcementRegistryFile.load(root / settings.registry_path). A registry file that does not exist lists no test.
  - Raises SERuleRegistryUnreadableError when the registry exists and cannot be read.

Module hscaffold.module.rule.lesson.check.check
- class LessonCheck: the check of the lessons page and of the lessons the harness cites.
  - CITATION: ClassVar[Pattern[str]] = re.compile(r"\bL-(\d+)\b")
  - CITING_FOLDERS: ClassVar[Tuple[str, ...]] = ("skills", "agents")
  - __init__(self, root: Path, page: Optional[LessonPageFile] = None, proof: Optional[LessonProof] = None, icons: Optional[PageIconCheck] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
  - findings(self, settings: RulesConfig) -> List[RuleFinding], in this order:
    1. When the file settings.lessons_file exists:
       - page.findings(text, settings.lessons_file);
       - when those are empty, one LESSON_PAGE_RESHAPED finding (file=lessons_file) when page.render(page.parse(text)) != text;
       - then icons.findings(text, settings.lessons_file);
       - then proof.problems(lesson, settings) for each lesson.
    2. The citations:
       - The citing files, sorted by relative POSIX path, are settings.index_path, every file below settings.pages_dir, and every *.md file below root with a path segment in CITING_FOLDERS. Nothing below .git is read, and the lessons page is left out.
       - Each number cited that page.numbers(text) does not hold gives one LESSON_CITATION_UNKNOWN finding (file=&lt;citing file>, subject="L-&lt;nn>", line=&lt;first line citing it>). No number is held when the page does not exist, and numbers are compared as integers.
    - No page and no citation give []. It reads only and never writes.

Module hscaffold.module.rule.check.check, class RuleCheck, changes:
- LESSON_KINDS: ClassVar[Tuple[FindingKind, ...]] = (FindingKind.ICON_MISSING, FindingKind.LESSON_CITATION_UNKNOWN, FindingKind.LESSON_ID_REPEATED, FindingKind.LESSON_PAGE_RESHAPED, FindingKind.LESSON_PAGE_UNREADABLE, FindingKind.LESSON_PART_MISSING, FindingKind.LESSON_PROOF_MISSING)
- LESSON_LINE: ClassVar[str] = "Lesson  {file}: {kind}: {subject}  FAIL"
- __init__ gains lessons: Optional[LessonCheck] = None, placed after packs and before logger. The attribute is lessons, LessonCheck(root) by default.
- inspect is unchanged.
- check(only), when only is None, appends self.lessons.findings(settings) to the report's findings, after the pack findings and before the budget is measured.
- show prints one LESSON_LINE per finding whose kind is in LESSON_KINDS (kind = finding.kind.words), after the backlog lines.
- The failed last line is printed whenever the report did not pass, also when the index holds no rule.
- A project with no lessons page and no citation is judged exactly as today.

It builds on:
- hscaffold.module.rule.lesson.page.page.LessonPageFile (render, parse, numbers, findings, read, write);
- hscaffold.module.rule.icon.icon.PageIconCheck (findings(text, file));
- hscaffold.module.rule.enforcer.registry.file.EnforcementRegistryFile (load(path) -> EnforcementRegistry, whose enforcers(rule_id) gives Enforcer with kind: EnforcerKind and path: Optional[str]);
- hscaffold.model.core.config.rule.config.RulesConfig (lessons_file, index_path, pages_dir, registry_path);
- Lesson and LessonStatus;
- RuleFinding and FindingKind;
- TextFile.

### <a id="k16"></a>K16: The hscaffold rule lesson commands and their catalogue entries

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K07](#k07), [K15](#k15) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/rule/lesson.py`
- `src/hscaffold/command/rule/rule.py`
- `src/hscaffold/conf/app.yaml`
- `tests/core/skill/catalog/test_catalog.py`

**Done when:** `uv run pytest tests/command tests/core/skill tests/e2e/parity/hook tests/contract/ai/skill -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/command/rule` and `uv run mypy src/hscaffold/command/rule` report nothing.

**Brief:**

Add the Typer command group `hscaffold rule lesson` with add, update and list. Register it under `hscaffold rule`, and add its three entries to the harness-commands catalogue of app.yaml. Together these turn the parity row of .claude/scripts/reports/lessons.py to passing.

Specifications:
- REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md): the command names, Proposed, built as written.
- REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).
- UC-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md).
- Layout: docs/specs/03-technical/repository-layout.md.

Rules (AGENT.md, the section of Harness-Scaffold at the top):
- Typer only in command/;
- a command class holds no logic (no branch, loop, try, with or comprehension) and calls a module;
- take command/rule/pack.py as the pattern;
- in rule.py, add RuleLessonCommand().register(group) beside RulePackCommand and update the register docstring.

In app.yaml, add the three entries at the end of the harness-commands section, as kind terminal. A terminal command is rendered as no skill, so what every session loads does not grow (BR-F7-02). Change nothing else in app.yaml.

The tests are tests/command/rule/lesson/ and tests/e2e/parity/hook/test_enforcer.py. tests/core/skill, tests/contract/ai/skill and tests/command must still pass. If a test of a file this task does not own breaks because of the new catalogue entries, report it in blocked_by (TKT-19).

Interface (the tests and the code meet on it): Module hscaffold.command.rule.lesson
- class RuleLessonCommand(LifecycleCommand): the command class of hscaffold rule lesson. It holds no logic and calls LessonLog.
  - NAME: ClassVar[str] = "lesson"
  - HELP, ADD_HELP, UPDATE_HELP, LIST_HELP, TITLE_HELP, SEEN_HELP, WHAT_HELP, CAUSE_HELP, ID_HELP, STATUS_HELP, FIX_HELP, TEST_HELP, RULE_HELP, OPEN_HELP: ClassVar[str]
  - __init__(self, logger: Optional[Logger] = None) -> None
  - callback(self) -> Callable[..., None]: the bound show method.
  - register(self, app: typer.Typer) -> None: adds the group "lesson" (no_args_is_help=True) with the commands "add" (self.add), "update" (self.update) and "list" (self.show).
  - add(self, ctx: typer.Context, title: Annotated[str, typer.Argument(metavar="TITLE")], seen: Annotated[Optional[str], typer.Option("--seen")] = None, what: Annotated[Optional[str], typer.Option("--what")] = None, cause: Annotated[Optional[str], typer.Option("--cause")] = None) -> None
    - calls LessonLog(self._roots().project).add(title, seen, what, cause).
  - update(self, ctx: typer.Context, lesson_id: Annotated[str, typer.Argument(metavar="ID")], status: Annotated[Optional[LessonStatus], typer.Option("--status")] = None, fix: Annotated[Optional[str], typer.Option("--fix")] = None, test: Annotated[Optional[List[str]], typer.Option("--test")] = None, rule: Annotated[Optional[List[str]], typer.Option("--rule")] = None) -> None
    - calls LessonLog(self._roots().project).update(lesson_id, status, fix, test, rule).
  - show(self, ctx: typer.Context, open_only: Annotated[bool, typer.Option("--open")] = False) -> None
    - calls LessonLog(self._roots().project).show(open_only).
  - Each method ends with self._leave(ctx, code).
- Exit codes: 0 on success, 1 for a refused close (ExitCode.FAILURE), 2 for a usage error (SERuleLessonInputMissingError, SERuleLessonUnknownError).

hscaffold.command.rule.rule.RuleCommand.register also calls RuleLessonCommand().register(group), so the commands are hscaffold rule lesson add|update|list.

src/hscaffold/conf/app.yaml, section harness-commands, gains three entries, each with kind terminal and confirms false:
- name rule-lesson-add, words [rule, lesson, add], arguments "&lt;title> --seen &lt;text> --what &lt;text> --cause &lt;text>", summary "Record a lesson of the harness the day it is met."
- name rule-lesson-update, words [rule, lesson, update], arguments "&lt;id> [--status &lt;status>] [--fix &lt;text>] [--test &lt;path>] [--rule &lt;id>]", summary "Change a lesson, closing it only with its fix, its test and the rule that lists it."
- name rule-lesson-list, words [rule, lesson, list], arguments "[--open]", summary "List the lessons, or only those not closed."

It builds on:
- hscaffold.module.rule.lesson.lesson.LessonLog (add, update, show), which writes RulesConfig.lessons_file (default docs/tickets/LESSONS.md);
- hscaffold.model.module.rule.lesson.enums.LessonStatus (by-design, closed, open, worked-around);
- hscaffold.command.lifecycle.lifecycle.LifecycleCommand (_roots(), _leave(ctx, code));
- hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile;
- hscaffold.command.hscaffold.HscaffoldCommand.

### <a id="k17"></a>K17: READMEs of the rules module, the rules models and the configuration models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/README.md`
- `src/hscaffold/model/module/rule/README.md`
- `src/hscaffold/model/core/config/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` print nothing.

**Brief:**

Update the READMEs of the three folders whose code this ticket changes. Use the shape of the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md): the root README's header, the sections in order, prose on how it works, and a Mermaid diagram.

- src/hscaffold/module/rule/README.md: describe the new features.
  - module/rule/lesson/ is the lessons page. LessonPageFile is its only reader and writer, from the template conf/templates/rule/lesson-page.md. LessonLog backs hscaffold rule lesson add, update and list --open. LessonProof is the proof a closed lesson needs. LessonCheck runs in hscaffold rule check.
  - module/rule/icon/ holds PageIconCheck, the icons check of a page.
  - Add both to the Mermaid diagram and the file list.
- src/hscaffold/model/module/rule/README.md: the Lesson model and LessonStatus in model/module/rule/lesson/, and the new FindingKind values.
- src/hscaffold/model/core/config/README.md: the setting rules.lessons-file, default docs/tickets/LESSONS.md.

Specifications to link, as relative paths from each README:
- REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md);
- REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md);
- D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md);
- UC-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md).

Read the code as built. Write plain British English, with no em dash. Draw no graph, and do not touch any .graphify/ folder or backend/models/importers.yaml (TKT-16, TKT-29).

### <a id="k18"></a>K18: READMEs of command and conf, and the two parity rows carried

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K03](#k03), [K07](#k07), [K10](#k10), [K11](#k11), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`
- `src/hscaffold/conf/README.md`
- `docs/technical/parity.md`
- `docs/manual/f07-rules-and-enforcement.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing, and `uv run pytest tests/e2e/parity -n 2` passes with both rows carried and no xfail on their tests. `uv run pytest tests/layout/documentation -n 2` passes.

**Brief:**

Update the READMEs of the command and conf folders and the parity checklist page.

- src/hscaffold/command/README.md: the new group hscaffold rule lesson, with add, update and list --open, in command/rule/lesson.py (RuleLessonCommand, registered by RuleCommand). Give its exit codes: 0 on success, 1 for a close refused for lack of proof, 2 for a usage error. Follow the shape of the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md).
- src/hscaffold/conf/README.md: the new template templates/rule/lesson-page.md, filled with the document icons, and the three rule-lesson-* entries of the harness-commands section of app.yaml.
- docs/technical/parity.md: move two rows from failing to carried, filling their feature and ticket columns as the other carried rows do (feature, T9.63):
  - the row of .claude/scripts/docs/icons.py (test TestIconParity.test_a_heading_without_its_icon_is_reported): the feature is the icons check PageIconCheck of src/hscaffold/module/rule/icon/, also run by hscaffold rule check on the lessons page;
  - the row of .claude/scripts/reports/lessons.py (test TestEnforcerParity.test_the_engine_has_a_command_that_records_the_lessons): the feature is hscaffold rule lesson and the lessons check of hscaffold rule check.
  - Remove both scripts from the list of what the engine lacks.
  - Change no other row.

Specifications to link:
- REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md);
- D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md);
- REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md);
- REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md).

Write plain British English, with no em dash. Draw no graph, and do not touch any .graphify/ folder (TKT-16, TKT-29).

Also update the user manual page docs/manual/f07-rules-and-enforcement.md for the new `hscaffold rule lesson` group, so that tests/layout/documentation/manual/help/test_coverage.py and tests/layout/documentation/manual/run/test_run.py pass (both guard tests stay unchanged):
1. In the `$ hscaffold rule --help` transcript, add the `lesson` line exactly as `hscaffold rule --help` prints it now.
2. Under `## Show the rule commands`, the count of the group's commands and the sentence name the `rule lesson` group and its three commands add, update and list.
3. Add a section, `## Record the lessons`, that names `hscaffold rule lesson`, `hscaffold rule lesson add` with --seen, --what and --cause, `hscaffold rule lesson update` with --status, --fix, --test and --rule, and `hscaffold rule lesson list` with --open.
Every `console` block of the page is run by test_run.py: copy each output exactly from the real command (`uv run hscaffold rule lesson <cmd> --help`), never write it by hand. Run `uv run pytest tests/layout/documentation -n 2` before handing off.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the Lesson model, LessonStatus and the new finding kinds",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/rule/lesson/test_lesson.py",
      "tests/model/module/rule/lesson/test_enums.py",
      "tests/model/module/rule/test_enums.py"
    ],
    "brief": "Write the tests, before the code, of the Pydantic model of one lesson of the lessons page and of the finding kinds the lessons and icons checks report.\n\nSpecifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md): each lesson has an ID that never changes, what was seen, what happened, its cause, and a fix, tests and rules once closed. REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md) for ICON_MISSING. Layout: docs/specs/03-technical/repository-layout.md. The bootstrap's equivalent, for reference only: .claude/scripts/bootstrap_harness/reports/lessons/models/lesson.py and enums.py.\n\nWhat to write:\n- tests/model/module/rule/lesson/test_lesson.py, one class TestLesson with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Also test the property ident (L-01, L-12, L-123), that a bool number is refused, that a date that is no calendar day is refused (2026-02-30), that a title holding a new line or a pipe is refused, and that a test or rule holding a backtick is refused. Assert each specific exception with pytest.raises, and use parametrize for the bad values.\n- tests/model/module/rule/lesson/test_enums.py, one class TestEnums: the members and values of LessonStatus.\n- tests/model/module/rule/test_enums.py: update the expected FindingKind dictionary with the seven new members, and keep is_question true only for EXAMPLES_MISSING.\n\nNo __init__.py in tests/. Name the tests as sentences. Follow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.rule.lesson.enums\n- @unique class LessonStatus(StrEnum): BY_DESIGN = \"by-design\", CLOSED = \"closed\", OPEN = \"open\", WORKED_AROUND = \"worked-around\".\n\nModule hscaffold.model.module.rule.lesson.lesson\n- class Lesson(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True).\n  - NUMBER_MIN: ClassVar[int] = 1\n  - number: int. Required, >= NUMBER_MIN, bool refused. Raises SELessonInvalidNumber.\n  - title: str. Required, stripped, not empty, one line, no \"|\". Raises SELessonInvalidTitle.\n  - date: str. Required, a real calendar day written YYYY-MM-DD. Raises SELessonInvalidDate.\n  - status: LessonStatus = LessonStatus.OPEN. A member or its value, None becomes OPEN. Raises SELessonInvalidStatus.\n  - seen: str, what: str, cause: str. Required, stripped, not empty. Raise SELessonInvalidSeen, SELessonInvalidWhat and SELessonInvalidCause.\n  - fix: str = \"\". Stripped, None becomes \"\". Raises SELessonInvalidFix when it is not a string.\n  - tests: List[str] = []. Each item stripped, not empty, no backtick, None becomes []. Raises SELessonInvalidTests.\n  - rules: List[str] = []. Same rules as tests. Raises SELessonInvalidRules.\n  - @property ident -> str: f\"L-{number:02d}\" (L-01, L-123).\n  - Validators are named validate_<field>, mode=\"before\".\n\nModule hscaffold.model.module.rule.lesson.exception\n- Re-exports, in a sorted __all__, the classes of lesson_exceptions.py:\n  - SEInvalidLessonException(SEInvalidModelException), first;\n  - then, each subclassing SEInvalidLessonException: SELessonInvalidCause, SELessonInvalidDate, SELessonInvalidFix, SELessonInvalidNumber, SELessonInvalidRules, SELessonInvalidSeen, SELessonInvalidStatus, SELessonInvalidTests, SELessonInvalidTitle, SELessonInvalidWhat.\n- Each is constructed as SEInvalidModelException(cause, action), as in hscaffold.model.core.config.rule.exception.\n\nModule hscaffold.model.module.rule.enums, FindingKind\n- Gains these members, kept in alphabetical order with the others: ICON_MISSING = \"icon-missing\", LESSON_CITATION_UNKNOWN = \"lesson-citation-unknown\", LESSON_ID_REPEATED = \"lesson-id-repeated\", LESSON_PAGE_RESHAPED = \"lesson-page-reshaped\", LESSON_PAGE_UNREADABLE = \"lesson-page-unreadable\", LESSON_PART_MISSING = \"lesson-part-missing\", LESSON_PROOF_MISSING = \"lesson-proof-missing\".\n- words and is_question are unchanged: is_question is true for EXAMPLES_MISSING only.",
    "done_when": "`uv run pytest tests/model/module/rule/lesson tests/model/module/rule/test_enums.py -n 2` collects the new tests, which fail only because the interface is not built yet. `uv run pytest tests/convention -n 2` passes for the new files.",
    "interface": "Module hscaffold.model.module.rule.lesson.enums\n- @unique class LessonStatus(StrEnum): BY_DESIGN = \"by-design\", CLOSED = \"closed\", OPEN = \"open\", WORKED_AROUND = \"worked-around\".\n\nModule hscaffold.model.module.rule.lesson.lesson\n- class Lesson(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True).\n  - NUMBER_MIN: ClassVar[int] = 1\n  - number: int. Required, >= NUMBER_MIN, bool refused. Raises SELessonInvalidNumber.\n  - title: str. Required, stripped, not empty, one line, no \"|\". Raises SELessonInvalidTitle.\n  - date: str. Required, a real calendar day written YYYY-MM-DD. Raises SELessonInvalidDate.\n  - status: LessonStatus = LessonStatus.OPEN. A member or its value, None becomes OPEN. Raises SELessonInvalidStatus.\n  - seen: str, what: str, cause: str. Required, stripped, not empty. Raise SELessonInvalidSeen, SELessonInvalidWhat and SELessonInvalidCause.\n  - fix: str = \"\". Stripped, None becomes \"\". Raises SELessonInvalidFix when it is not a string.\n  - tests: List[str] = []. Each item stripped, not empty, no backtick, None becomes []. Raises SELessonInvalidTests.\n  - rules: List[str] = []. Same rules as tests. Raises SELessonInvalidRules.\n  - @property ident -> str: f\"L-{number:02d}\" (L-01, L-123).\n  - Validators are named validate_<field>, mode=\"before\".\n\nModule hscaffold.model.module.rule.lesson.exception\n- Re-exports, in a sorted __all__, the classes of lesson_exceptions.py:\n  - SEInvalidLessonException(SEInvalidModelException), first;\n  - then, each subclassing SEInvalidLessonException: SELessonInvalidCause, SELessonInvalidDate, SELessonInvalidFix, SELessonInvalidNumber, SELessonInvalidRules, SELessonInvalidSeen, SELessonInvalidStatus, SELessonInvalidTests, SELessonInvalidTitle, SELessonInvalidWhat.\n- Each is constructed as SEInvalidModelException(cause, action), as in hscaffold.model.core.config.rule.exception.\n\nModule hscaffold.model.module.rule.enums, FindingKind\n- Gains these members, kept in alphabetical order with the others: ICON_MISSING = \"icon-missing\", LESSON_CITATION_UNKNOWN = \"lesson-citation-unknown\", LESSON_ID_REPEATED = \"lesson-id-repeated\", LESSON_PAGE_RESHAPED = \"lesson-page-reshaped\", LESSON_PAGE_UNREADABLE = \"lesson-page-unreadable\", LESSON_PART_MISSING = \"lesson-part-missing\", LESSON_PROOF_MISSING = \"lesson-proof-missing\".\n- words and is_question are unchanged: is_question is true for EXAMPLES_MISSING only.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the rules.lessons-file setting",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/rule/test_config.py"
    ],
    "brief": "Add to the existing TestConfig tests of RulesConfig the tests of the new setting `rules.lessons-file`, the path of the lessons page.\n\nSpecifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md), criterion 1: the page `docs/tickets/LESSONS.md` (Proposed path, `rules.lessons-file`). E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md) for the registry setting beside it.\n\nWhat to test, in tests/model/core/config/rule/test_config.py:\n- the default is docs/tickets/LESSONS.md;\n- the YAML key is lessons-file;\n- None becomes the default;\n- a value is stripped;\n- an empty, absolute, drive-letter, backslash or '..' path is refused with SERulesConfigInvalidLessonsFile (use parametrize);\n- the setting survives a dump and validate round trip.\n\nUpdate any existing assertion on the full dump or defaults of the section to include the new key. Change no other file. Follow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.core.config.rule.config, class RulesConfig(HarnessSection), gains:\n- lessons_file: str = Field(default=\"docs/tickets/LESSONS.md\", description=\"The lessons page.\"), written lessons-file in harness.yaml (kebab-case keys, like index-path).\n- @field_validator(\"lessons_file\", mode=\"before\") validate_lessons_file(cls, value: JsonValue) -> JsonValue:\n  - None gives the default;\n  - a string that is not empty once stripped and that UNSAFE_PATH does not match is returned stripped;\n  - anything else raises SERulesConfigInvalidLessonsFile(\"Invalid lessons-file: {value!r}.\", \"Give a relative path inside the repository, without '..' or backslashes.\").\n\nModule hscaffold.model.core.config.rule.exception exports SERulesConfigInvalidLessonsFile(SEInvalidRulesConfigException). It is defined in rules_config_exceptions.py and listed in the sorted __all__.",
    "done_when": "`uv run pytest tests/model/core/config/rule/test_config.py -n 2`: only the new tests fail, because the interface is not built yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.model.core.config.rule.config, class RulesConfig(HarnessSection), gains:\n- lessons_file: str = Field(default=\"docs/tickets/LESSONS.md\", description=\"The lessons page.\"), written lessons-file in harness.yaml (kebab-case keys, like index-path).\n- @field_validator(\"lessons_file\", mode=\"before\") validate_lessons_file(cls, value: JsonValue) -> JsonValue:\n  - None gives the default;\n  - a string that is not empty once stripped and that UNSAFE_PATH does not match is returned stripped;\n  - anything else raises SERulesConfigInvalidLessonsFile(\"Invalid lessons-file: {value!r}.\", \"Give a relative path inside the repository, without '..' or backslashes.\").\n\nModule hscaffold.model.core.config.rule.exception exports SERulesConfigInvalidLessonsFile(SEInvalidRulesConfigException). It is defined in rules_config_exceptions.py and listed in the sorted __all__.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the icons check of a page, and its parity test",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/icon/test_icon.py",
      "tests/e2e/parity/doc/test_icon.py"
    ],
    "brief": "Write the tests of PageIconCheck, which reports each heading of a Markdown page that lacks its icon from the one list. Point the parity test of `.claude/scripts/docs/icons.py` at it.\n\nSpecifications: REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md):\n- criterion 1: every heading starts with its icon;\n- criterion 9: `hscaffold spec check` judges a page by its words and still passes a page without icons, and no page is rewritten.\nREQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md): the parity row moves to carried, with its xfail mark removed. Parity page: docs/technical/parity.md.\n\nWhat to write:\n- tests/module/rule/icon/test_icon.py, one class TestIcon. Cover:\n  - a page whose headings all carry an icon of the list gives [];\n  - a bare heading gives one ICON_MISSING finding with the heading's words, the file and the 1-based line;\n  - a heading inside a ``` or ~~~ fence is ignored;\n  - a heading whose icon follows an HTML anchor (`### <a id=\"x\"></a>✅ Done`) passes;\n  - a heading with an icon that is not in the list is reported;\n  - inspect reads every .md below a folder, sorted, gives relative POSIX paths, and leaves every byte of every file unchanged;\n  - inspect on a missing folder gives [].\n  Build DocumentIcons from the shipped list, and prefer real files in tmp_path.\n- tests/e2e/parity/doc/test_icon.py:\n  - remove the xfail mark of test_a_heading_without_its_icon_is_reported;\n  - make it build the bare title with spec_project.replace(RULE_ONE, TITLE, BARE_TITLE), then assert that PageIconCheck().findings(spec_project.read(RULE_ONE), RULE_ONE) holds a FindingKind.ICON_MISSING finding whose subject is \"# BR-F4-01 First rule\", and that spec_project.run() still returns ExitCode.SUCCESS, so the verdict of spec check is unchanged;\n  - keep its docstring;\n  - leave the other three tests, and the xfail test test_a_page_written_by_hand_gets_its_icons_back, as they are (a TICKET assumption).\n\nFollow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.icon.icon\n- class PageIconCheck: the check that every heading of a Markdown page starts with an icon of the document icon list.\n  - HEADING: ClassVar[Pattern[str]] = re.compile(r\"^#{1,6} \")\n  - FENCES: ClassVar[Tuple[str, ...]] = (\"```\", \"~~~\")\n  - __init__(self, icons: Optional[DocumentIcons] = None, heading: Optional[DocumentHeading] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - findings(self, text: str, file: str) -> List[RuleFinding]\n    - Checks every line that HEADING matches, outside a block fenced by a line starting (after left spaces) with one of FENCES.\n    - Each such line gives one RuleFinding(kind=FindingKind.ICON_MISSING, subject=DocumentHeading.words(line), file=file, line=<1-based line number>) when its text after the '#' run and its space, with HTML anchor tags removed (DocumentHeading.ANCHOR), does not start with an icon of DocumentIcons.every_icon() followed by a space.\n    - Gives [] when every heading carries one.\n  - inspect(self, root: Path, folder: str) -> List[RuleFinding]\n    - The findings of every *.md file below root joined with the POSIX folder, files sorted by their relative POSIX path, each finding's file being that path from root.\n    - Reads only, never writes. Gives [] when the folder does not exist.\n  - Raises: SEDocumentIconListUnreadable or SEDocumentIconListInvalid from DocumentIcons when the list cannot be read, and SETextFileUnreadable from TextFile.read. It does not catch them.\n\nIt builds on:\n- hscaffold.module.document.icon.icon.DocumentIcons (every_icon() -> List[str]);\n- hscaffold.module.document.heading.heading.DocumentHeading (ANCHOR, words(line) -> str);\n- hscaffold.core.file.text.text.TextFile (read(path) -> str);\n- hscaffold.model.module.rule.finding.finding.RuleFinding (kind, rule_id, subject, file, line);\n- hscaffold.model.module.rule.enums.FindingKind.ICON_MISSING = \"icon-missing\".",
    "done_when": "`uv run pytest tests/module/rule/icon tests/e2e/parity/doc/test_icon.py -n 2` collects the tests, which fail only because hscaffold.module.rule.icon.icon is not built yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.rule.icon.icon\n- class PageIconCheck: the check that every heading of a Markdown page starts with an icon of the document icon list.\n  - HEADING: ClassVar[Pattern[str]] = re.compile(r\"^#{1,6} \")\n  - FENCES: ClassVar[Tuple[str, ...]] = (\"```\", \"~~~\")\n  - __init__(self, icons: Optional[DocumentIcons] = None, heading: Optional[DocumentHeading] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - findings(self, text: str, file: str) -> List[RuleFinding]\n    - Checks every line that HEADING matches, outside a block fenced by a line starting (after left spaces) with one of FENCES.\n    - Each such line gives one RuleFinding(kind=FindingKind.ICON_MISSING, subject=DocumentHeading.words(line), file=file, line=<1-based line number>) when its text after the '#' run and its space, with HTML anchor tags removed (DocumentHeading.ANCHOR), does not start with an icon of DocumentIcons.every_icon() followed by a space.\n    - Gives [] when every heading carries one.\n  - inspect(self, root: Path, folder: str) -> List[RuleFinding]\n    - The findings of every *.md file below root joined with the POSIX folder, files sorted by their relative POSIX path, each finding's file being that path from root.\n    - Reads only, never writes. Gives [] when the folder does not exist.\n  - Raises: SEDocumentIconListUnreadable or SEDocumentIconListInvalid from DocumentIcons when the list cannot be read, and SETextFileUnreadable from TextFile.read. It does not catch them.\n\nIt builds on:\n- hscaffold.module.document.icon.icon.DocumentIcons (every_icon() -> List[str]);\n- hscaffold.module.document.heading.heading.DocumentHeading (ANCHOR, words(line) -> str);\n- hscaffold.core.file.text.text.TextFile (read(path) -> str);\n- hscaffold.model.module.rule.finding.finding.RuleFinding (kind, rule_id, subject, file, line);\n- hscaffold.model.module.rule.enums.FindingKind.ICON_MISSING = \"icon-missing\".",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the lessons page file and the lesson errors",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/lesson/page/test_render.py",
      "tests/module/rule/lesson/page/test_parse.py",
      "tests/module/rule/lesson/page/helpers.py",
      "tests/module/rule/lesson/exception/test_rule_lesson_errors.py"
    ],
    "brief": "Write the tests of LessonPageFile, the one reader and writer of the lessons page, and of the errors of the lessons feature.\n\nSpecifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md):\n- criterion 1: one lesson in the summary table and in its section;\n- criterion 4: a page in another shape, a missing part or an ID used twice is named;\n- criterion 6: the page takes its icons from the one list, and the same input writes the same bytes.\nREQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md): headings start with an icon of the list, and no icon is written in Python. Platforms budget: docs/specs/05-non-functional/platforms.md (same bytes on every OS). The bootstrap's page, for reference: .claude/scripts/bootstrap_harness/reports/lessons/lessons_page.py.\n\nWhat to write:\n- tests/module/rule/lesson/page/helpers.py: shared functions that build sample Lesson values (open, worked-around, closed with tests and rules, by-design), with long texts that wrap.\n- tests/module/rule/lesson/page/test_render.py, class TestRender. Cover:\n  - the page with no lesson holds NO_LESSON and the filled template, with no {{icon: left;\n  - one lesson appears in the summary row and in its section;\n  - sections are sorted by number;\n  - the Test and Rule bullets appear only when there are tests or rules;\n  - an empty fix is written as NO_FIX;\n  - bullets wrap at 120 without breaking a word;\n  - render twice, and write twice, gives the same bytes, with \\n line ends only;\n  - every heading of the rendered page starts with an icon of DocumentIcons().every_icon();\n  - status_label gives the icon of STATUS_ICONS followed by the word of STATUS_WORDS;\n  - the template's status table names the same four labels;\n  - read on a missing path gives [] and creates nothing.\n- tests/module/rule/lesson/page/test_parse.py, class TestParse. Cover:\n  - parse(render(x)) == x for several lessons;\n  - findings is [] for a rendered page;\n  - a page with an ID used twice gives LESSON_ID_REPEATED;\n  - a lesson without its Cause gives LESSON_PART_MISSING naming it;\n  - a closed lesson without Test or Rule gives LESSON_PART_MISSING;\n  - an unknown status label, a stray line, an anchor that differs from the ID, and a lesson without a summary row each give LESSON_PAGE_UNREADABLE;\n  - parse raises SERuleLessonPageUnreadableError on each of these;\n  - numbers gives the heading numbers even of a broken page.\n- tests/module/rule/lesson/exception/test_rule_lesson_errors.py, class TestRuleLessonErrors: the exit code of each error, and that every error subclasses SERuleLessonError and SERuleError.\n\nUse the shipped icon list. Follow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.lesson.page.page\n- class LessonPageFile: the lessons page, read and written by this class only.\n  - TEMPLATE: ClassVar[str] = \"rule/lesson-page.md\" (relative to AppConfigFile().templates())\n  - WIDTH_COLS: ClassVar[int] = 120\n  - NO_FIX: ClassVar[str] = \"None yet.\"\n  - NO_LESSON: ClassVar[str] = \"No lesson yet.\"\n  - STATUS_ICONS: ClassVar[Dict[LessonStatus, str]] = {OPEN: \"not-started\", WORKED_AROUND: \"warning\", CLOSED: \"done\", BY_DESIGN: \"information\"}. These are names of the document-icons list of app.yaml.\n  - STATUS_WORDS: ClassVar[Dict[LessonStatus, str]] = {OPEN: \"Open\", WORKED_AROUND: \"Worked around\", CLOSED: \"Closed\", BY_DESIGN: \"By design\"}\n  - PARTS: ClassVar[Tuple[str, ...]] = (\"Status\", \"Seen\", \"What happened\", \"Cause\", \"Fix\", \"Test\", \"Rule\")\n  - REQUIRED: ClassVar[Tuple[str, ...]] = (\"Status\", \"Seen\", \"What happened\", \"Cause\", \"Fix\")\n  - __init__(self, icons: Optional[DocumentIcons] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - status_label(self, status: LessonStatus) -> str: f\"{icons.icon(STATUS_ICONS[status])} {STATUS_WORDS[status]}\", such as \"✅ Closed\".\n  - render(self, lessons: List[Lesson]) -> str\n  - numbers(self, text: str) -> List[int]\n  - findings(self, text: str, file: str) -> List[RuleFinding]\n  - parse(self, text: str) -> List[Lesson]\n  - read(self, path: Path) -> List[Lesson]\n  - write(self, path: Path, lessons: List[Lesson]) -> None\n\nThe page render writes: lines joined by \"\\n\", ending with exactly one \"\\n\", in three parts.\n1. The template conf/templates/rule/lesson-page.md filled by DocumentIcons.fill, its trailing new lines stripped. It holds:\n   - the title \"# {{icon:rule}} Harness lessons\" and a short introduction;\n   - a \"## {{icon:how-to-read}} How this page works\" section naming hscaffold rule lesson add, update, list --open and hscaffold rule check;\n   - the table of the four statuses: \"| {{icon:not-started}} Open | ... |\", \"| {{icon:warning}} Worked around | ... |\", \"| {{icon:done}} Closed | ... |\", \"| {{icon:information}} By design | ... |\".\n2. The summary, in this order:\n   - \"\", then \"## \" + icon(\"summary\") + \" Summary\", then \"\";\n   - then \"| ID | Date | Problem | Status |\", \"| --- | --- | --- | --- |\" and one row per lesson, by number: \"| [L-01](#l-01) | 2026-12-29 | <title> | <status_label> |\";\n   - or the line NO_LESSON when there is none.\n3. The lessons:\n   - \"\", then \"## \" + icon(\"contents\") + \" Lessons\";\n   - then, for each lesson by number: \"\", '### <a id=\"l-01\"></a>' + icon(STATUS_ICONS[status]) + \" L-01: <title>\", \"\" and one bullet per part:\n     - \"- **Status:** <status_label>\";\n     - \"- **Seen:** ...\";\n     - \"- **What happened:** ...\";\n     - \"- **Cause:** ...\";\n     - \"- **Fix:** ...\", with NO_FIX when the fix is empty;\n     - \"- **Test:** `a`, `b`\", only when there are tests;\n     - \"- **Rule:** `RULE-1`, `RULE-2`\", only when there are rules.\n   - Each bullet has its white space made single and is wrapped at WIDTH_COLS with textwrap.fill, subsequent_indent two spaces, break_long_words=False and break_on_hyphens=False.\n   - The anchor uses the number written with two digits, as Lesson.ident does.\n\nThe other methods:\n- numbers: the numbers of every lesson heading, in page order, even when the page is out of shape.\n- findings: [] when the page is in its shape. Otherwise one RuleFinding (file=file) per fault:\n  - LESSON_ID_REPEATED: once per ID used twice, the subject naming it (\"L-03\");\n  - LESSON_PART_MISSING: one per missing REQUIRED part (subject \"L-01: Cause\"), and \"L-01: Test\" or \"L-01: Rule\" for a closed lesson that lacks them;\n  - LESSON_PAGE_UNREADABLE: an unknown status label, an unknown or repeated part, a line that belongs to no part, an anchor that differs from its ID, a lesson with no summary row, or a value the Lesson model refuses.\n- parse: the lessons, in section order, the date taken from the summary row. It raises SERuleLessonPageUnreadableError, naming the first fault, when findings is not empty.\n- read: [] when the path is no file, writing nothing; otherwise parse(TextFile.read(path)).\n- write: TextFile.write(path, render(lessons)), with the parent folders created. The same lessons give the same bytes on every OS.\n- No icon is written in Python: every icon comes from DocumentIcons.\n\nModule hscaffold.module.rule.lesson.exception\n- Re-exports, in a sorted __all__, the classes of rule_lesson_errors.py. Each is constructed as SEError(cause, action), like hscaffold.module.rule.exception.\n  - SERuleLessonError(SERuleError): EXIT_CODE ExitCode.FAILURE.\n  - SERuleLessonInputMissingError(SERuleLessonError): EXIT_CODE ExitCode.USAGE.\n  - SERuleLessonPageUnreadableError(SERuleLessonError): EXIT_CODE ExitCode.FAILURE.\n  - SERuleLessonUnknownError(SERuleLessonError): EXIT_CODE ExitCode.USAGE.\n\nIt builds on:\n- hscaffold.model.module.rule.lesson.lesson.Lesson (number, title, date, status, seen, what, cause, fix, tests, rules, ident);\n- hscaffold.model.module.rule.lesson.enums.LessonStatus;\n- FindingKind.LESSON_ID_REPEATED, LESSON_PART_MISSING and LESSON_PAGE_UNREADABLE;\n- RuleFinding;\n- DocumentIcons (icon(name), fill(text), every_icon());\n- TextFile (read, write);\n- hscaffold.core.config.app.file.AppConfigFile().templates().",
    "done_when": "`uv run pytest tests/module/rule/lesson/page tests/module/rule/lesson/exception -n 2` collects the tests, which fail only because the interface is not built yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.rule.lesson.page.page\n- class LessonPageFile: the lessons page, read and written by this class only.\n  - TEMPLATE: ClassVar[str] = \"rule/lesson-page.md\" (relative to AppConfigFile().templates())\n  - WIDTH_COLS: ClassVar[int] = 120\n  - NO_FIX: ClassVar[str] = \"None yet.\"\n  - NO_LESSON: ClassVar[str] = \"No lesson yet.\"\n  - STATUS_ICONS: ClassVar[Dict[LessonStatus, str]] = {OPEN: \"not-started\", WORKED_AROUND: \"warning\", CLOSED: \"done\", BY_DESIGN: \"information\"}. These are names of the document-icons list of app.yaml.\n  - STATUS_WORDS: ClassVar[Dict[LessonStatus, str]] = {OPEN: \"Open\", WORKED_AROUND: \"Worked around\", CLOSED: \"Closed\", BY_DESIGN: \"By design\"}\n  - PARTS: ClassVar[Tuple[str, ...]] = (\"Status\", \"Seen\", \"What happened\", \"Cause\", \"Fix\", \"Test\", \"Rule\")\n  - REQUIRED: ClassVar[Tuple[str, ...]] = (\"Status\", \"Seen\", \"What happened\", \"Cause\", \"Fix\")\n  - __init__(self, icons: Optional[DocumentIcons] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - status_label(self, status: LessonStatus) -> str: f\"{icons.icon(STATUS_ICONS[status])} {STATUS_WORDS[status]}\", such as \"✅ Closed\".\n  - render(self, lessons: List[Lesson]) -> str\n  - numbers(self, text: str) -> List[int]\n  - findings(self, text: str, file: str) -> List[RuleFinding]\n  - parse(self, text: str) -> List[Lesson]\n  - read(self, path: Path) -> List[Lesson]\n  - write(self, path: Path, lessons: List[Lesson]) -> None\n\nThe page render writes: lines joined by \"\\n\", ending with exactly one \"\\n\", in three parts.\n1. The template conf/templates/rule/lesson-page.md filled by DocumentIcons.fill, its trailing new lines stripped. It holds:\n   - the title \"# {{icon:rule}} Harness lessons\" and a short introduction;\n   - a \"## {{icon:how-to-read}} How this page works\" section naming hscaffold rule lesson add, update, list --open and hscaffold rule check;\n   - the table of the four statuses: \"| {{icon:not-started}} Open | ... |\", \"| {{icon:warning}} Worked around | ... |\", \"| {{icon:done}} Closed | ... |\", \"| {{icon:information}} By design | ... |\".\n2. The summary, in this order:\n   - \"\", then \"## \" + icon(\"summary\") + \" Summary\", then \"\";\n   - then \"| ID | Date | Problem | Status |\", \"| --- | --- | --- | --- |\" and one row per lesson, by number: \"| [L-01](#l-01) | 2026-12-29 | <title> | <status_label> |\";\n   - or the line NO_LESSON when there is none.\n3. The lessons:\n   - \"\", then \"## \" + icon(\"contents\") + \" Lessons\";\n   - then, for each lesson by number: \"\", '### <a id=\"l-01\"></a>' + icon(STATUS_ICONS[status]) + \" L-01: <title>\", \"\" and one bullet per part:\n     - \"- **Status:** <status_label>\";\n     - \"- **Seen:** ...\";\n     - \"- **What happened:** ...\";\n     - \"- **Cause:** ...\";\n     - \"- **Fix:** ...\", with NO_FIX when the fix is empty;\n     - \"- **Test:** `a`, `b`\", only when there are tests;\n     - \"- **Rule:** `RULE-1`, `RULE-2`\", only when there are rules.\n   - Each bullet has its white space made single and is wrapped at WIDTH_COLS with textwrap.fill, subsequent_indent two spaces, break_long_words=False and break_on_hyphens=False.\n   - The anchor uses the number written with two digits, as Lesson.ident does.\n\nThe other methods:\n- numbers: the numbers of every lesson heading, in page order, even when the page is out of shape.\n- findings: [] when the page is in its shape. Otherwise one RuleFinding (file=file) per fault:\n  - LESSON_ID_REPEATED: once per ID used twice, the subject naming it (\"L-03\");\n  - LESSON_PART_MISSING: one per missing REQUIRED part (subject \"L-01: Cause\"), and \"L-01: Test\" or \"L-01: Rule\" for a closed lesson that lacks them;\n  - LESSON_PAGE_UNREADABLE: an unknown status label, an unknown or repeated part, a line that belongs to no part, an anchor that differs from its ID, a lesson with no summary row, or a value the Lesson model refuses.\n- parse: the lessons, in section order, the date taken from the summary row. It raises SERuleLessonPageUnreadableError, naming the first fault, when findings is not empty.\n- read: [] when the path is no file, writing nothing; otherwise parse(TextFile.read(path)).\n- write: TextFile.write(path, render(lessons)), with the parent folders created. The same lessons give the same bytes on every OS.\n- No icon is written in Python: every icon comes from DocumentIcons.\n\nModule hscaffold.module.rule.lesson.exception\n- Re-exports, in a sorted __all__, the classes of rule_lesson_errors.py. Each is constructed as SEError(cause, action), like hscaffold.module.rule.exception.\n  - SERuleLessonError(SERuleError): EXIT_CODE ExitCode.FAILURE.\n  - SERuleLessonInputMissingError(SERuleLessonError): EXIT_CODE ExitCode.USAGE.\n  - SERuleLessonPageUnreadableError(SERuleLessonError): EXIT_CODE ExitCode.FAILURE.\n  - SERuleLessonUnknownError(SERuleLessonError): EXIT_CODE ExitCode.USAGE.\n\nIt builds on:\n- hscaffold.model.module.rule.lesson.lesson.Lesson (number, title, date, status, seen, what, cause, fix, tests, rules, ident);\n- hscaffold.model.module.rule.lesson.enums.LessonStatus;\n- FindingKind.LESSON_ID_REPEATED, LESSON_PART_MISSING and LESSON_PAGE_UNREADABLE;\n- RuleFinding;\n- DocumentIcons (icon(name), fill(text), every_icon());\n- TextFile (read, write);\n- hscaffold.core.config.app.file.AppConfigFile().templates().",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the proof of a closed lesson, the lessons check and its report in rule check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/lesson/proof/test_proof.py",
      "tests/module/rule/lesson/check/test_check.py",
      "tests/module/rule/lesson/check/conftest.py",
      "tests/module/rule/check/test_run.py"
    ],
    "brief": "Write the tests of three pieces:\n- LessonProof, what a closed lesson must have;\n- LessonCheck, the check of the lessons page and of the lessons the harness cites;\n- their report through `hscaffold rule check` (RuleCheck.check).\n\nSpecifications:\n- REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md), criteria 2, 4, 6 and 7. A lesson is closed only with its fix, a test that exists and a rule whose enforcers list that test. rule check fails and names a page in another shape, a missing part, an ID used twice, and a rule, skill or agent citing an L-<n> the page does not hold. No page is written until the first lesson.\n- UC-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md).\n- BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md).\n- E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md): the registry in rules.registry-path.\n- REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md).\n\nWhat to write:\n- tests/module/rule/lesson/check/conftest.py: a fixture project in tmp_path. It holds harness.yaml with modules.rules true (see the HARNESS text of tests/module/rule/check/test_run.py), a rule index, its pages, an enforcement registry listing a test file of kind test, and that test file. Add a helper that writes a lessons page through LessonPageFile.write.\n- tests/module/rule/lesson/proof/test_proof.py, class TestProof. Cover:\n  - a lesson that is not closed has no problems;\n  - a closed lesson with fix, an existing test and a rule listing it has none;\n  - a closed lesson gives a LESSON_PROOF_MISSING finding when it has no fix, no test or no rule, when its test does not exist, when no rule lists the test (the test listed under another rule counts as unlisted), and when the registry file is missing;\n  - each finding's file is settings.lessons_file and its subject names the lesson ID.\n  Build the project inline in tmp_path.\n- tests/module/rule/lesson/check/test_check.py, class TestCheck. Cover:\n  - no page and no citation give [];\n  - a page that was written gives [];\n  - a hand-edited page in another shape gives LESSON_PAGE_RESHAPED;\n  - a missing part gives LESSON_PART_MISSING;\n  - an ID used twice gives LESSON_ID_REPEATED;\n  - a heading of the page without its icon gives ICON_MISSING, besides the reshaped finding;\n  - a closed lesson whose test was deleted gives LESSON_PROOF_MISSING;\n  - a rule page, the rule index, a skills/<x>/SKILL.md file or an agents/<x>.md file citing L-99 gives LESSON_CITATION_UNKNOWN naming the file and line, also when there is no page;\n  - citing L-1 when the page holds L-01 passes;\n  - the page's own text is never a citation;\n  - findings leaves every file's bytes unchanged.\n- tests/module/rule/check/test_run.py: add tests to the existing class TestRun. Cover:\n  - `RuleCheck(root).check()` on a project with no lessons page and no citation gives the same exit code and output as today;\n  - a project whose lessons page has a repeated ID, or whose rule page cites an unknown lesson, returns ExitCode.FAILURE and prints a line \"Lesson  <file>: <kind words>: <subject>  FAIL\" for each finding;\n  - check(only=<rule>) does not report lesson findings.\n  Do not rewrite the existing tests.\n\nFollow AGENT.md, Tests. Use real files, no mocks.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.lesson.proof.proof\n- class LessonProof: what a closed lesson must have, its fix, a test that exists and a rule that lists it.\n  - __init__(self, root: Path, registry: Optional[EnforcementRegistryFile] = None, logger: Optional[Logger] = None) -> None\n  - problems(self, lesson: Lesson, settings: RulesConfig) -> List[RuleFinding]\n    - Gives [] unless lesson.status is LessonStatus.CLOSED.\n    - Otherwise one RuleFinding(kind=FindingKind.LESSON_PROOF_MISSING, subject=<one sentence naming lesson.ident and what it lacks>, file=settings.lessons_file) per gap, in this order:\n      - the fix is empty;\n      - there is no test;\n      - there is no rule;\n      - a test's file does not exist below root (POSIX path);\n      - an existing test is listed by no rule of lesson.rules as an enforcer of kind EnforcerKind.TEST with that path, in the registry read by EnforcementRegistryFile.load(root / settings.registry_path). A registry file that does not exist lists no test.\n  - Raises SERuleRegistryUnreadableError when the registry exists and cannot be read.\n\nModule hscaffold.module.rule.lesson.check.check\n- class LessonCheck: the check of the lessons page and of the lessons the harness cites.\n  - CITATION: ClassVar[Pattern[str]] = re.compile(r\"\\bL-(\\d+)\\b\")\n  - CITING_FOLDERS: ClassVar[Tuple[str, ...]] = (\"skills\", \"agents\")\n  - __init__(self, root: Path, page: Optional[LessonPageFile] = None, proof: Optional[LessonProof] = None, icons: Optional[PageIconCheck] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - findings(self, settings: RulesConfig) -> List[RuleFinding], in this order:\n    1. When the file settings.lessons_file exists:\n       - page.findings(text, settings.lessons_file);\n       - when those are empty, one LESSON_PAGE_RESHAPED finding (file=lessons_file) when page.render(page.parse(text)) != text;\n       - then icons.findings(text, settings.lessons_file);\n       - then proof.problems(lesson, settings) for each lesson.\n    2. The citations:\n       - The citing files, sorted by relative POSIX path, are settings.index_path, every file below settings.pages_dir, and every *.md file below root with a path segment in CITING_FOLDERS. Nothing below .git is read, and the lessons page is left out.\n       - Each number cited that page.numbers(text) does not hold gives one LESSON_CITATION_UNKNOWN finding (file=<citing file>, subject=\"L-<nn>\", line=<first line citing it>). No number is held when the page does not exist, and numbers are compared as integers.\n    - No page and no citation give []. It reads only and never writes.\n\nModule hscaffold.module.rule.check.check, class RuleCheck, changes:\n- LESSON_KINDS: ClassVar[Tuple[FindingKind, ...]] = (FindingKind.ICON_MISSING, FindingKind.LESSON_CITATION_UNKNOWN, FindingKind.LESSON_ID_REPEATED, FindingKind.LESSON_PAGE_RESHAPED, FindingKind.LESSON_PAGE_UNREADABLE, FindingKind.LESSON_PART_MISSING, FindingKind.LESSON_PROOF_MISSING)\n- LESSON_LINE: ClassVar[str] = \"Lesson  {file}: {kind}: {subject}  FAIL\"\n- __init__ gains lessons: Optional[LessonCheck] = None, placed after packs and before logger. The attribute is lessons, LessonCheck(root) by default.\n- inspect is unchanged.\n- check(only), when only is None, appends self.lessons.findings(settings) to the report's findings, after the pack findings and before the budget is measured.\n- show prints one LESSON_LINE per finding whose kind is in LESSON_KINDS (kind = finding.kind.words), after the backlog lines.\n- The failed last line is printed whenever the report did not pass, also when the index holds no rule.\n- A project with no lessons page and no citation is judged exactly as today.\n\nIt builds on:\n- hscaffold.module.rule.lesson.page.page.LessonPageFile (render, parse, numbers, findings, read, write);\n- hscaffold.module.rule.icon.icon.PageIconCheck (findings(text, file));\n- hscaffold.module.rule.enforcer.registry.file.EnforcementRegistryFile (load(path) -> EnforcementRegistry, whose enforcers(rule_id) gives Enforcer with kind: EnforcerKind and path: Optional[str]);\n- hscaffold.model.core.config.rule.config.RulesConfig (lessons_file, index_path, pages_dir, registry_path);\n- Lesson and LessonStatus;\n- RuleFinding and FindingKind;\n- TextFile.",
    "done_when": "`uv run pytest tests/module/rule/lesson/proof tests/module/rule/lesson/check tests/module/rule/check/test_run.py -n 2` collects the tests: the new ones fail only because the interface is not built yet, and the existing tests of test_run.py still pass. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.rule.lesson.proof.proof\n- class LessonProof: what a closed lesson must have, its fix, a test that exists and a rule that lists it.\n  - __init__(self, root: Path, registry: Optional[EnforcementRegistryFile] = None, logger: Optional[Logger] = None) -> None\n  - problems(self, lesson: Lesson, settings: RulesConfig) -> List[RuleFinding]\n    - Gives [] unless lesson.status is LessonStatus.CLOSED.\n    - Otherwise one RuleFinding(kind=FindingKind.LESSON_PROOF_MISSING, subject=<one sentence naming lesson.ident and what it lacks>, file=settings.lessons_file) per gap, in this order:\n      - the fix is empty;\n      - there is no test;\n      - there is no rule;\n      - a test's file does not exist below root (POSIX path);\n      - an existing test is listed by no rule of lesson.rules as an enforcer of kind EnforcerKind.TEST with that path, in the registry read by EnforcementRegistryFile.load(root / settings.registry_path). A registry file that does not exist lists no test.\n  - Raises SERuleRegistryUnreadableError when the registry exists and cannot be read.\n\nModule hscaffold.module.rule.lesson.check.check\n- class LessonCheck: the check of the lessons page and of the lessons the harness cites.\n  - CITATION: ClassVar[Pattern[str]] = re.compile(r\"\\bL-(\\d+)\\b\")\n  - CITING_FOLDERS: ClassVar[Tuple[str, ...]] = (\"skills\", \"agents\")\n  - __init__(self, root: Path, page: Optional[LessonPageFile] = None, proof: Optional[LessonProof] = None, icons: Optional[PageIconCheck] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - findings(self, settings: RulesConfig) -> List[RuleFinding], in this order:\n    1. When the file settings.lessons_file exists:\n       - page.findings(text, settings.lessons_file);\n       - when those are empty, one LESSON_PAGE_RESHAPED finding (file=lessons_file) when page.render(page.parse(text)) != text;\n       - then icons.findings(text, settings.lessons_file);\n       - then proof.problems(lesson, settings) for each lesson.\n    2. The citations:\n       - The citing files, sorted by relative POSIX path, are settings.index_path, every file below settings.pages_dir, and every *.md file below root with a path segment in CITING_FOLDERS. Nothing below .git is read, and the lessons page is left out.\n       - Each number cited that page.numbers(text) does not hold gives one LESSON_CITATION_UNKNOWN finding (file=<citing file>, subject=\"L-<nn>\", line=<first line citing it>). No number is held when the page does not exist, and numbers are compared as integers.\n    - No page and no citation give []. It reads only and never writes.\n\nModule hscaffold.module.rule.check.check, class RuleCheck, changes:\n- LESSON_KINDS: ClassVar[Tuple[FindingKind, ...]] = (FindingKind.ICON_MISSING, FindingKind.LESSON_CITATION_UNKNOWN, FindingKind.LESSON_ID_REPEATED, FindingKind.LESSON_PAGE_RESHAPED, FindingKind.LESSON_PAGE_UNREADABLE, FindingKind.LESSON_PART_MISSING, FindingKind.LESSON_PROOF_MISSING)\n- LESSON_LINE: ClassVar[str] = \"Lesson  {file}: {kind}: {subject}  FAIL\"\n- __init__ gains lessons: Optional[LessonCheck] = None, placed after packs and before logger. The attribute is lessons, LessonCheck(root) by default.\n- inspect is unchanged.\n- check(only), when only is None, appends self.lessons.findings(settings) to the report's findings, after the pack findings and before the budget is measured.\n- show prints one LESSON_LINE per finding whose kind is in LESSON_KINDS (kind = finding.kind.words), after the backlog lines.\n- The failed last line is printed whenever the report did not pass, also when the index holds no rule.\n- A project with no lessons page and no citation is judged exactly as today.\n\nIt builds on:\n- hscaffold.module.rule.lesson.page.page.LessonPageFile (render, parse, numbers, findings, read, write);\n- hscaffold.module.rule.icon.icon.PageIconCheck (findings(text, file));\n- hscaffold.module.rule.enforcer.registry.file.EnforcementRegistryFile (load(path) -> EnforcementRegistry, whose enforcers(rule_id) gives Enforcer with kind: EnforcerKind and path: Optional[str]);\n- hscaffold.model.core.config.rule.config.RulesConfig (lessons_file, index_path, pages_dir, registry_path);\n- Lesson and LessonStatus;\n- RuleFinding and FindingKind;\n- TextFile.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the lessons flow: add, update and list",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/lesson/conftest.py",
      "tests/module/rule/lesson/test_add.py",
      "tests/module/rule/lesson/test_update.py",
      "tests/module/rule/lesson/test_list.py"
    ],
    "brief": "Write the tests of LessonLog, the flow behind `hscaffold rule lesson add`, `update` and `list --open`.\n\nSpecifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md):\n- criterion 1: add gives the next free L-<n>, the day's date and the status open;\n- criterion 2: closing without proof exits 1 and changes nothing;\n- criterion 3: worked around and by design;\n- criterion 5: list --open;\n- criterion 6: same bytes;\n- criterion 7: no page until the first lesson.\nUC-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md). BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md).\n\nWhat to write:\n- tests/module/rule/lesson/conftest.py: a fixture project in tmp_path. It holds harness.yaml with modules.rules true, a rule index with RULE-1, its page, an enforcement registry whose RULE-1 lists tests/test_gap.py as kind test, and that file. Add a console fixture built with TerminalConsole(probe=TtyProbe(interactive=False)) and an output capture, as tests/module/rule/check/test_run.py and tests/e2e/parity/doc/test_icon.py do. Pass a fixed today date.\n- tests/module/rule/lesson/test_add.py, class TestAdd. Cover:\n  - the first add creates settings.lessons_file with L-01, the given date and the status open, in the summary and the section;\n  - a second add gives L-02;\n  - after a lesson is removed by hand, the next ID is still max+1;\n  - a missing or blank seen, what or cause raises SERuleLessonInputMissingError and writes nothing;\n  - a page out of shape raises SERuleLessonPageUnreadableError and is left unchanged;\n  - the same adds from two fresh projects give the same bytes.\n- tests/module/rule/lesson/test_update.py, class TestUpdate. Cover:\n  - closing with a fix, tests/test_gap.py and RULE-1 succeeds;\n  - closing with no test, a test that does not exist, or a test no rule lists returns ExitCode.FAILURE, prints the problems and leaves the page's bytes unchanged;\n  - worked-around with no test succeeds and is never closed;\n  - by-design succeeds;\n  - an unknown or malformed ID raises SERuleLessonUnknownError;\n  - L-1 and l-01 both find L-01;\n  - given tests and rules replace the old lists.\n- tests/module/rule/lesson/test_list.py, class TestList. Cover:\n  - show(open_only=True) prints the lessons that are not closed, one LINE each, and leaves out the closed ones;\n  - show() prints them all;\n  - with no page it prints NONE, returns SUCCESS and creates no file (criterion 7).\n\nFollow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.lesson.lesson\n- class LessonLog(RulesFlow): the lessons of the project, added, updated and listed through the lessons page.\n  - NONE: ClassVar[str] = \"No lesson yet.\"\n  - ADDED: ClassVar[str] = \"Recorded {ident}: {title}.\"\n  - UPDATED: ClassVar[str] = \"Updated {ident}: {status}.\"\n  - REFUSED: ClassVar[str] = \"{ident} stays {status}: it cannot be closed without its proof. Exit code 1.\"\n  - LINE: ClassVar[str] = \"{ident}  {status}  {title}\"\n  - __init__(self, root: Path, console: Optional[TerminalConsole] = None, page: Optional[LessonPageFile] = None, proof: Optional[LessonProof] = None, today: Optional[date] = None, logger: Optional[Logger] = None) -> None\n  - lessons(self) -> List[Lesson]\n  - add(self, title: str, seen: Optional[str] = None, what: Optional[str] = None, cause: Optional[str] = None) -> ExitCode\n  - update(self, lesson_id: str, status: Optional[LessonStatus] = None, fix: Optional[str] = None, tests: Optional[List[str]] = None, rules: Optional[List[str]] = None) -> ExitCode\n  - show(self, open_only: bool = False) -> ExitCode\n\nBehaviour:\n- The page is at self.project_path(settings.lessons_file), where settings = self.settings(self.harness()).\n- lessons: page.read(path).\n- add:\n  - raises SERuleLessonInputMissingError (exit 2), writing nothing, when title, seen, what or cause is None or blank;\n  - otherwise appends Lesson(number=<highest number + 1, or 1>, title, date=(today or date.today()).isoformat(), status=LessonStatus.OPEN, seen, what, cause) and writes the page with page.write. The first lesson creates the page;\n  - prints ADDED through the console and returns ExitCode.SUCCESS.\n- update:\n  - lesson_id matches the regex L-<digits>, in any case. It is matched by number, so L-7 and L-07 are the same;\n  - raises SERuleLessonUnknownError (exit 2) when it is malformed or no lesson has it;\n  - the lesson is copied with each value given: status, fix, tests (replacing the list) and rules (replacing the list);\n  - when the result is CLOSED and proof.problems(result, settings) is not empty, it prints each finding's subject and then REFUSED (status = page.status_label of the unchanged status), returns ExitCode.FAILURE and leaves the page's bytes unchanged;\n  - otherwise it writes the page, prints UPDATED (status = page.status_label of the new status) and returns ExitCode.SUCCESS;\n  - WORKED_AROUND and BY_DESIGN need no test.\n- show:\n  - prints one LINE per lesson, in page order (status = status.value): every lesson, or with open_only those whose status is not CLOSED;\n  - prints NONE when there are none;\n  - returns ExitCode.SUCCESS and never writes.\n- Propagates:\n  - SERuleLessonPageUnreadableError when the page exists out of shape;\n  - SERuleConfigRefusedError and SERuleModuleOffError from RulesFlow.\n\nIt builds on:\n- hscaffold.module.rule.flow.RulesFlow (root, console, harness(), settings(config), project_path(relative));\n- hscaffold.module.rule.lesson.page.page.LessonPageFile (read, write, status_label);\n- hscaffold.module.rule.lesson.proof.proof.LessonProof (problems(lesson, settings) -> List[RuleFinding]);\n- hscaffold.module.rule.lesson.exception (SERuleLessonInputMissingError, SERuleLessonPageUnreadableError, SERuleLessonUnknownError);\n- hscaffold.model.module.rule.lesson.lesson.Lesson and hscaffold.model.module.rule.lesson.enums.LessonStatus;\n- RulesConfig.lessons_file (default docs/tickets/LESSONS.md);\n- hscaffold.core.exception.enums.ExitCode.",
    "done_when": "`uv run pytest tests/module/rule/lesson/test_add.py tests/module/rule/lesson/test_update.py tests/module/rule/lesson/test_list.py -n 2` collects the tests, which fail only because the interface is not built yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.rule.lesson.lesson\n- class LessonLog(RulesFlow): the lessons of the project, added, updated and listed through the lessons page.\n  - NONE: ClassVar[str] = \"No lesson yet.\"\n  - ADDED: ClassVar[str] = \"Recorded {ident}: {title}.\"\n  - UPDATED: ClassVar[str] = \"Updated {ident}: {status}.\"\n  - REFUSED: ClassVar[str] = \"{ident} stays {status}: it cannot be closed without its proof. Exit code 1.\"\n  - LINE: ClassVar[str] = \"{ident}  {status}  {title}\"\n  - __init__(self, root: Path, console: Optional[TerminalConsole] = None, page: Optional[LessonPageFile] = None, proof: Optional[LessonProof] = None, today: Optional[date] = None, logger: Optional[Logger] = None) -> None\n  - lessons(self) -> List[Lesson]\n  - add(self, title: str, seen: Optional[str] = None, what: Optional[str] = None, cause: Optional[str] = None) -> ExitCode\n  - update(self, lesson_id: str, status: Optional[LessonStatus] = None, fix: Optional[str] = None, tests: Optional[List[str]] = None, rules: Optional[List[str]] = None) -> ExitCode\n  - show(self, open_only: bool = False) -> ExitCode\n\nBehaviour:\n- The page is at self.project_path(settings.lessons_file), where settings = self.settings(self.harness()).\n- lessons: page.read(path).\n- add:\n  - raises SERuleLessonInputMissingError (exit 2), writing nothing, when title, seen, what or cause is None or blank;\n  - otherwise appends Lesson(number=<highest number + 1, or 1>, title, date=(today or date.today()).isoformat(), status=LessonStatus.OPEN, seen, what, cause) and writes the page with page.write. The first lesson creates the page;\n  - prints ADDED through the console and returns ExitCode.SUCCESS.\n- update:\n  - lesson_id matches the regex L-<digits>, in any case. It is matched by number, so L-7 and L-07 are the same;\n  - raises SERuleLessonUnknownError (exit 2) when it is malformed or no lesson has it;\n  - the lesson is copied with each value given: status, fix, tests (replacing the list) and rules (replacing the list);\n  - when the result is CLOSED and proof.problems(result, settings) is not empty, it prints each finding's subject and then REFUSED (status = page.status_label of the unchanged status), returns ExitCode.FAILURE and leaves the page's bytes unchanged;\n  - otherwise it writes the page, prints UPDATED (status = page.status_label of the new status) and returns ExitCode.SUCCESS;\n  - WORKED_AROUND and BY_DESIGN need no test.\n- show:\n  - prints one LINE per lesson, in page order (status = status.value): every lesson, or with open_only those whose status is not CLOSED;\n  - prints NONE when there are none;\n  - returns ExitCode.SUCCESS and never writes.\n- Propagates:\n  - SERuleLessonPageUnreadableError when the page exists out of shape;\n  - SERuleConfigRefusedError and SERuleModuleOffError from RulesFlow.\n\nIt builds on:\n- hscaffold.module.rule.flow.RulesFlow (root, console, harness(), settings(config), project_path(relative));\n- hscaffold.module.rule.lesson.page.page.LessonPageFile (read, write, status_label);\n- hscaffold.module.rule.lesson.proof.proof.LessonProof (problems(lesson, settings) -> List[RuleFinding]);\n- hscaffold.module.rule.lesson.exception (SERuleLessonInputMissingError, SERuleLessonPageUnreadableError, SERuleLessonUnknownError);\n- hscaffold.model.module.rule.lesson.lesson.Lesson and hscaffold.model.module.rule.lesson.enums.LessonStatus;\n- RulesConfig.lessons_file (default docs/tickets/LESSONS.md);\n- hscaffold.core.exception.enums.ExitCode.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the hscaffold rule lesson commands, their catalogue entries and the lessons parity test",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/rule/lesson/conftest.py",
      "tests/command/rule/lesson/test_add.py",
      "tests/command/rule/lesson/test_update.py",
      "tests/command/rule/lesson/test_list.py",
      "tests/command/rule/lesson/test_catalog.py",
      "tests/e2e/parity/hook/test_enforcer.py"
    ],
    "brief": "Write the tests of the command group `hscaffold rule lesson` (add, update, list) through the Typer application, of its three entries in the harness-commands catalogue, and the parity test of `.claude/scripts/reports/lessons.py`.\n\nSpecifications:\n- REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md): the commands (Proposed names) and their exit codes, 1 for a refused close.\n- REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md): the parity row moves to carried, with its xfail removed.\n- UC-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md).\n- Parity page: docs/technical/parity.md.\n\ntests/command/rule/ already holds five files, so these tests go in the sub-folder tests/command/rule/lesson/, named after the source file command/rule/lesson.py.\n\nWhat to write:\n- tests/command/rule/lesson/conftest.py: a project fixture (harness.yaml with modules.rules true, a rule RULE-1 with its page, a registry listing tests/test_gap.py as kind test, and that file) and a runner that invokes HscaffoldCommand().application() with typer.testing.CliRunner in that project, as tests/command/rule/test_rule.py does.\n- tests/command/rule/lesson/test_add.py, class TestAdd. Cover:\n  - `rule lesson add \"Title\" --seen s --what w --cause c` exits 0 and writes docs/tickets/LESSONS.md with L-01;\n  - a missing --cause exits 2 and writes nothing.\n- tests/command/rule/lesson/test_update.py, class TestUpdate. Cover:\n  - `rule lesson update L-01 --status closed --fix f --test tests/test_gap.py --rule RULE-1` exits 0;\n  - --status closed with a missing test exits 1 and leaves the page's bytes unchanged;\n  - --status worked-around exits 0.\n- tests/command/rule/lesson/test_list.py, class TestList: `rule lesson list --open` prints the lessons that are not closed and leaves out the closed one.\n- tests/command/rule/lesson/test_catalog.py, class TestCatalog:\n  - HarnessCommandCatalogFile().read() holds rule-lesson-add, rule-lesson-update and rule-lesson-list, kind terminal;\n  - their words resolve to registered Typer commands (see tests/core/skill/catalog/test_registration.py).\n- tests/e2e/parity/hook/test_enforcer.py: remove the xfail mark of test_the_engine_has_a_command_that_records_the_lessons and leave its body and docstring as they are. Change nothing else in the file.\n\nFollow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.command.rule.lesson\n- class RuleLessonCommand(LifecycleCommand): the command class of hscaffold rule lesson. It holds no logic and calls LessonLog.\n  - NAME: ClassVar[str] = \"lesson\"\n  - HELP, ADD_HELP, UPDATE_HELP, LIST_HELP, TITLE_HELP, SEEN_HELP, WHAT_HELP, CAUSE_HELP, ID_HELP, STATUS_HELP, FIX_HELP, TEST_HELP, RULE_HELP, OPEN_HELP: ClassVar[str]\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - callback(self) -> Callable[..., None]: the bound show method.\n  - register(self, app: typer.Typer) -> None: adds the group \"lesson\" (no_args_is_help=True) with the commands \"add\" (self.add), \"update\" (self.update) and \"list\" (self.show).\n  - add(self, ctx: typer.Context, title: Annotated[str, typer.Argument(metavar=\"TITLE\")], seen: Annotated[Optional[str], typer.Option(\"--seen\")] = None, what: Annotated[Optional[str], typer.Option(\"--what\")] = None, cause: Annotated[Optional[str], typer.Option(\"--cause\")] = None) -> None\n    - calls LessonLog(self._roots().project).add(title, seen, what, cause).\n  - update(self, ctx: typer.Context, lesson_id: Annotated[str, typer.Argument(metavar=\"ID\")], status: Annotated[Optional[LessonStatus], typer.Option(\"--status\")] = None, fix: Annotated[Optional[str], typer.Option(\"--fix\")] = None, test: Annotated[Optional[List[str]], typer.Option(\"--test\")] = None, rule: Annotated[Optional[List[str]], typer.Option(\"--rule\")] = None) -> None\n    - calls LessonLog(self._roots().project).update(lesson_id, status, fix, test, rule).\n  - show(self, ctx: typer.Context, open_only: Annotated[bool, typer.Option(\"--open\")] = False) -> None\n    - calls LessonLog(self._roots().project).show(open_only).\n  - Each method ends with self._leave(ctx, code).\n- Exit codes: 0 on success, 1 for a refused close (ExitCode.FAILURE), 2 for a usage error (SERuleLessonInputMissingError, SERuleLessonUnknownError).\n\nhscaffold.command.rule.rule.RuleCommand.register also calls RuleLessonCommand().register(group), so the commands are hscaffold rule lesson add|update|list.\n\nsrc/hscaffold/conf/app.yaml, section harness-commands, gains three entries, each with kind terminal and confirms false:\n- name rule-lesson-add, words [rule, lesson, add], arguments \"<title> --seen <text> --what <text> --cause <text>\", summary \"Record a lesson of the harness the day it is met.\"\n- name rule-lesson-update, words [rule, lesson, update], arguments \"<id> [--status <status>] [--fix <text>] [--test <path>] [--rule <id>]\", summary \"Change a lesson, closing it only with its fix, its test and the rule that lists it.\"\n- name rule-lesson-list, words [rule, lesson, list], arguments \"[--open]\", summary \"List the lessons, or only those not closed.\"\n\nIt builds on:\n- hscaffold.module.rule.lesson.lesson.LessonLog (add, update, show), which writes RulesConfig.lessons_file (default docs/tickets/LESSONS.md);\n- hscaffold.model.module.rule.lesson.enums.LessonStatus (by-design, closed, open, worked-around);\n- hscaffold.command.lifecycle.lifecycle.LifecycleCommand (_roots(), _leave(ctx, code));\n- hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile;\n- hscaffold.command.hscaffold.HscaffoldCommand.",
    "done_when": "`uv run pytest tests/command/rule/lesson tests/e2e/parity/hook/test_enforcer.py -n 2` collects the tests, which fail only because the interface is not built yet. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.command.rule.lesson\n- class RuleLessonCommand(LifecycleCommand): the command class of hscaffold rule lesson. It holds no logic and calls LessonLog.\n  - NAME: ClassVar[str] = \"lesson\"\n  - HELP, ADD_HELP, UPDATE_HELP, LIST_HELP, TITLE_HELP, SEEN_HELP, WHAT_HELP, CAUSE_HELP, ID_HELP, STATUS_HELP, FIX_HELP, TEST_HELP, RULE_HELP, OPEN_HELP: ClassVar[str]\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - callback(self) -> Callable[..., None]: the bound show method.\n  - register(self, app: typer.Typer) -> None: adds the group \"lesson\" (no_args_is_help=True) with the commands \"add\" (self.add), \"update\" (self.update) and \"list\" (self.show).\n  - add(self, ctx: typer.Context, title: Annotated[str, typer.Argument(metavar=\"TITLE\")], seen: Annotated[Optional[str], typer.Option(\"--seen\")] = None, what: Annotated[Optional[str], typer.Option(\"--what\")] = None, cause: Annotated[Optional[str], typer.Option(\"--cause\")] = None) -> None\n    - calls LessonLog(self._roots().project).add(title, seen, what, cause).\n  - update(self, ctx: typer.Context, lesson_id: Annotated[str, typer.Argument(metavar=\"ID\")], status: Annotated[Optional[LessonStatus], typer.Option(\"--status\")] = None, fix: Annotated[Optional[str], typer.Option(\"--fix\")] = None, test: Annotated[Optional[List[str]], typer.Option(\"--test\")] = None, rule: Annotated[Optional[List[str]], typer.Option(\"--rule\")] = None) -> None\n    - calls LessonLog(self._roots().project).update(lesson_id, status, fix, test, rule).\n  - show(self, ctx: typer.Context, open_only: Annotated[bool, typer.Option(\"--open\")] = False) -> None\n    - calls LessonLog(self._roots().project).show(open_only).\n  - Each method ends with self._leave(ctx, code).\n- Exit codes: 0 on success, 1 for a refused close (ExitCode.FAILURE), 2 for a usage error (SERuleLessonInputMissingError, SERuleLessonUnknownError).\n\nhscaffold.command.rule.rule.RuleCommand.register also calls RuleLessonCommand().register(group), so the commands are hscaffold rule lesson add|update|list.\n\nsrc/hscaffold/conf/app.yaml, section harness-commands, gains three entries, each with kind terminal and confirms false:\n- name rule-lesson-add, words [rule, lesson, add], arguments \"<title> --seen <text> --what <text> --cause <text>\", summary \"Record a lesson of the harness the day it is met.\"\n- name rule-lesson-update, words [rule, lesson, update], arguments \"<id> [--status <status>] [--fix <text>] [--test <path>] [--rule <id>]\", summary \"Change a lesson, closing it only with its fix, its test and the rule that lists it.\"\n- name rule-lesson-list, words [rule, lesson, list], arguments \"[--open]\", summary \"List the lessons, or only those not closed.\"\n\nIt builds on:\n- hscaffold.module.rule.lesson.lesson.LessonLog (add, update, show), which writes RulesConfig.lessons_file (default docs/tickets/LESSONS.md);\n- hscaffold.model.module.rule.lesson.enums.LessonStatus (by-design, closed, open, worked-around);\n- hscaffold.command.lifecycle.lifecycle.LifecycleCommand (_roots(), _leave(ctx, code));\n- hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile;\n- hscaffold.command.hscaffold.HscaffoldCommand.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "The Lesson model, LessonStatus and the new finding kinds",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/rule/lesson/__init__.py",
      "src/hscaffold/model/module/rule/lesson/enums.py",
      "src/hscaffold/model/module/rule/lesson/lesson.py",
      "src/hscaffold/model/module/rule/lesson/exception/__init__.py",
      "src/hscaffold/model/module/rule/lesson/exception/lesson_exceptions.py",
      "src/hscaffold/model/module/rule/enums.py"
    ],
    "brief": "Build the Pydantic model of one lesson of the lessons page and its status enum, and add the finding kinds of the lessons and icons checks to FindingKind.\n\nSpecifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md) and REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md). Layout (D37 models): docs/specs/03-technical/repository-layout.md.\n\nFollow AGENT.md, Pydantic models and Exceptions:\n- every field has a Field(description=...) and a validate_<field> validator with mode=\"before\";\n- extra=\"forbid\" and frozen=True;\n- the model imports only hscaffold.model and hscaffold.core.exception, and never logs.\nTake model/module/rule/finding/ and its exception folder as the pattern. Write the exception messages with the exception-and-log-messages skill. The tests are in tests/model/module/rule/lesson/ and tests/model/module/rule/test_enums.py: make them pass without changing them.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.rule.lesson.enums\n- @unique class LessonStatus(StrEnum): BY_DESIGN = \"by-design\", CLOSED = \"closed\", OPEN = \"open\", WORKED_AROUND = \"worked-around\".\n\nModule hscaffold.model.module.rule.lesson.lesson\n- class Lesson(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True).\n  - NUMBER_MIN: ClassVar[int] = 1\n  - number: int. Required, >= NUMBER_MIN, bool refused. Raises SELessonInvalidNumber.\n  - title: str. Required, stripped, not empty, one line, no \"|\". Raises SELessonInvalidTitle.\n  - date: str. Required, a real calendar day written YYYY-MM-DD. Raises SELessonInvalidDate.\n  - status: LessonStatus = LessonStatus.OPEN. A member or its value, None becomes OPEN. Raises SELessonInvalidStatus.\n  - seen: str, what: str, cause: str. Required, stripped, not empty. Raise SELessonInvalidSeen, SELessonInvalidWhat and SELessonInvalidCause.\n  - fix: str = \"\". Stripped, None becomes \"\". Raises SELessonInvalidFix when it is not a string.\n  - tests: List[str] = []. Each item stripped, not empty, no backtick, None becomes []. Raises SELessonInvalidTests.\n  - rules: List[str] = []. Same rules as tests. Raises SELessonInvalidRules.\n  - @property ident -> str: f\"L-{number:02d}\" (L-01, L-123).\n  - Validators are named validate_<field>, mode=\"before\".\n\nModule hscaffold.model.module.rule.lesson.exception\n- Re-exports, in a sorted __all__, the classes of lesson_exceptions.py:\n  - SEInvalidLessonException(SEInvalidModelException), first;\n  - then, each subclassing SEInvalidLessonException: SELessonInvalidCause, SELessonInvalidDate, SELessonInvalidFix, SELessonInvalidNumber, SELessonInvalidRules, SELessonInvalidSeen, SELessonInvalidStatus, SELessonInvalidTests, SELessonInvalidTitle, SELessonInvalidWhat.\n- Each is constructed as SEInvalidModelException(cause, action), as in hscaffold.model.core.config.rule.exception.\n\nModule hscaffold.model.module.rule.enums, FindingKind\n- Gains these members, kept in alphabetical order with the others: ICON_MISSING = \"icon-missing\", LESSON_CITATION_UNKNOWN = \"lesson-citation-unknown\", LESSON_ID_REPEATED = \"lesson-id-repeated\", LESSON_PAGE_RESHAPED = \"lesson-page-reshaped\", LESSON_PAGE_UNREADABLE = \"lesson-page-unreadable\", LESSON_PART_MISSING = \"lesson-part-missing\", LESSON_PROOF_MISSING = \"lesson-proof-missing\".\n- words and is_question are unchanged: is_question is true for EXAMPLES_MISSING only.",
    "done_when": "`uv run pytest tests/model/module/rule -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/model/module/rule` and `uv run mypy src/hscaffold/model/module/rule` report nothing.",
    "interface": "Module hscaffold.model.module.rule.lesson.enums\n- @unique class LessonStatus(StrEnum): BY_DESIGN = \"by-design\", CLOSED = \"closed\", OPEN = \"open\", WORKED_AROUND = \"worked-around\".\n\nModule hscaffold.model.module.rule.lesson.lesson\n- class Lesson(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True).\n  - NUMBER_MIN: ClassVar[int] = 1\n  - number: int. Required, >= NUMBER_MIN, bool refused. Raises SELessonInvalidNumber.\n  - title: str. Required, stripped, not empty, one line, no \"|\". Raises SELessonInvalidTitle.\n  - date: str. Required, a real calendar day written YYYY-MM-DD. Raises SELessonInvalidDate.\n  - status: LessonStatus = LessonStatus.OPEN. A member or its value, None becomes OPEN. Raises SELessonInvalidStatus.\n  - seen: str, what: str, cause: str. Required, stripped, not empty. Raise SELessonInvalidSeen, SELessonInvalidWhat and SELessonInvalidCause.\n  - fix: str = \"\". Stripped, None becomes \"\". Raises SELessonInvalidFix when it is not a string.\n  - tests: List[str] = []. Each item stripped, not empty, no backtick, None becomes []. Raises SELessonInvalidTests.\n  - rules: List[str] = []. Same rules as tests. Raises SELessonInvalidRules.\n  - @property ident -> str: f\"L-{number:02d}\" (L-01, L-123).\n  - Validators are named validate_<field>, mode=\"before\".\n\nModule hscaffold.model.module.rule.lesson.exception\n- Re-exports, in a sorted __all__, the classes of lesson_exceptions.py:\n  - SEInvalidLessonException(SEInvalidModelException), first;\n  - then, each subclassing SEInvalidLessonException: SELessonInvalidCause, SELessonInvalidDate, SELessonInvalidFix, SELessonInvalidNumber, SELessonInvalidRules, SELessonInvalidSeen, SELessonInvalidStatus, SELessonInvalidTests, SELessonInvalidTitle, SELessonInvalidWhat.\n- Each is constructed as SEInvalidModelException(cause, action), as in hscaffold.model.core.config.rule.exception.\n\nModule hscaffold.model.module.rule.enums, FindingKind\n- Gains these members, kept in alphabetical order with the others: ICON_MISSING = \"icon-missing\", LESSON_CITATION_UNKNOWN = \"lesson-citation-unknown\", LESSON_ID_REPEATED = \"lesson-id-repeated\", LESSON_PAGE_RESHAPED = \"lesson-page-reshaped\", LESSON_PAGE_UNREADABLE = \"lesson-page-unreadable\", LESSON_PART_MISSING = \"lesson-part-missing\", LESSON_PROOF_MISSING = \"lesson-proof-missing\".\n- words and is_question are unchanged: is_question is true for EXAMPLES_MISSING only.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "The rules.lessons-file setting",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/core/config/rule/config.py",
      "src/hscaffold/model/core/config/rule/exception/rules_config_exceptions.py",
      "src/hscaffold/model/core/config/rule/exception/__init__.py"
    ],
    "brief": "Add the setting `rules.lessons-file`, the path of the lessons page, to RulesConfig, with its exception.\n\nSpecifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md), criterion 1 (Proposed path docs/tickets/LESSONS.md). E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md) for the sibling registry-path.\n\nWrite validate_lessons_file like validate_index_path. List the new field under Attributes: of the class docstring. Add SERulesConfigInvalidLessonsFile to rules_config_exceptions.py, sorted after its base, and to the sorted __all__ of the exception package. The tests are in tests/model/core/config/rule/test_config.py: make them pass unchanged.\n\nThen run the tests that dump or compare the harness configuration (tests/model/core/config, tests/module/rule, tests/module/setup). If a test of a file this task does not own breaks because of the new default key, report it in blocked_by rather than changing it (TKT-19).\n\nInterface (the tests and the code meet on it): Module hscaffold.model.core.config.rule.config, class RulesConfig(HarnessSection), gains:\n- lessons_file: str = Field(default=\"docs/tickets/LESSONS.md\", description=\"The lessons page.\"), written lessons-file in harness.yaml (kebab-case keys, like index-path).\n- @field_validator(\"lessons_file\", mode=\"before\") validate_lessons_file(cls, value: JsonValue) -> JsonValue:\n  - None gives the default;\n  - a string that is not empty once stripped and that UNSAFE_PATH does not match is returned stripped;\n  - anything else raises SERulesConfigInvalidLessonsFile(\"Invalid lessons-file: {value!r}.\", \"Give a relative path inside the repository, without '..' or backslashes.\").\n\nModule hscaffold.model.core.config.rule.exception exports SERulesConfigInvalidLessonsFile(SEInvalidRulesConfigException). It is defined in rules_config_exceptions.py and listed in the sorted __all__.",
    "done_when": "`uv run pytest tests/model/core/config -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/model/core/config/rule` and `uv run mypy src/hscaffold/model/core/config/rule` report nothing.",
    "interface": "Module hscaffold.model.core.config.rule.config, class RulesConfig(HarnessSection), gains:\n- lessons_file: str = Field(default=\"docs/tickets/LESSONS.md\", description=\"The lessons page.\"), written lessons-file in harness.yaml (kebab-case keys, like index-path).\n- @field_validator(\"lessons_file\", mode=\"before\") validate_lessons_file(cls, value: JsonValue) -> JsonValue:\n  - None gives the default;\n  - a string that is not empty once stripped and that UNSAFE_PATH does not match is returned stripped;\n  - anything else raises SERulesConfigInvalidLessonsFile(\"Invalid lessons-file: {value!r}.\", \"Give a relative path inside the repository, without '..' or backslashes.\").\n\nModule hscaffold.model.core.config.rule.exception exports SERulesConfigInvalidLessonsFile(SEInvalidRulesConfigException). It is defined in rules_config_exceptions.py and listed in the sorted __all__.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "The icons check of a page",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/rule/icon/__init__.py",
      "src/hscaffold/module/rule/icon/icon.py"
    ],
    "brief": "Build PageIconCheck, which reports each heading of a Markdown page that does not start with an icon of the one document icon list. It reads pages and never rewrites them.\n\nSpecifications: REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md):\n- criterion 1: every heading starts with its icon;\n- criterion 8: the anchors are made from the words only;\n- criterion 9: spec check still matches headings by their words, so this check stays apart and leaves the verdict of `hscaffold spec check` unchanged.\nREQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md): this is the feature of the parity row of .claude/scripts/docs/icons.py. Layout: docs/specs/03-technical/repository-layout.md.\n\nUse DocumentIcons and DocumentHeading of module/document. Write no icon in Python. Log at DEBUG for each page read and at INFO for the count found, never the page text. Follow AGENT.md, File shape, Logging, Docstrings. The tests are tests/module/rule/icon/test_icon.py and test_a_heading_without_its_icon_is_reported in tests/e2e/parity/doc/test_icon.py: make them pass unchanged.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.icon.icon\n- class PageIconCheck: the check that every heading of a Markdown page starts with an icon of the document icon list.\n  - HEADING: ClassVar[Pattern[str]] = re.compile(r\"^#{1,6} \")\n  - FENCES: ClassVar[Tuple[str, ...]] = (\"```\", \"~~~\")\n  - __init__(self, icons: Optional[DocumentIcons] = None, heading: Optional[DocumentHeading] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - findings(self, text: str, file: str) -> List[RuleFinding]\n    - Checks every line that HEADING matches, outside a block fenced by a line starting (after left spaces) with one of FENCES.\n    - Each such line gives one RuleFinding(kind=FindingKind.ICON_MISSING, subject=DocumentHeading.words(line), file=file, line=<1-based line number>) when its text after the '#' run and its space, with HTML anchor tags removed (DocumentHeading.ANCHOR), does not start with an icon of DocumentIcons.every_icon() followed by a space.\n    - Gives [] when every heading carries one.\n  - inspect(self, root: Path, folder: str) -> List[RuleFinding]\n    - The findings of every *.md file below root joined with the POSIX folder, files sorted by their relative POSIX path, each finding's file being that path from root.\n    - Reads only, never writes. Gives [] when the folder does not exist.\n  - Raises: SEDocumentIconListUnreadable or SEDocumentIconListInvalid from DocumentIcons when the list cannot be read, and SETextFileUnreadable from TextFile.read. It does not catch them.\n\nIt builds on:\n- hscaffold.module.document.icon.icon.DocumentIcons (every_icon() -> List[str]);\n- hscaffold.module.document.heading.heading.DocumentHeading (ANCHOR, words(line) -> str);\n- hscaffold.core.file.text.text.TextFile (read(path) -> str);\n- hscaffold.model.module.rule.finding.finding.RuleFinding (kind, rule_id, subject, file, line);\n- hscaffold.model.module.rule.enums.FindingKind.ICON_MISSING = \"icon-missing\".",
    "done_when": "`uv run pytest tests/module/rule/icon tests/e2e/parity/doc/test_icon.py tests/module/document -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/rule/icon` and `uv run mypy src/hscaffold/module/rule/icon` report nothing.",
    "interface": "Module hscaffold.module.rule.icon.icon\n- class PageIconCheck: the check that every heading of a Markdown page starts with an icon of the document icon list.\n  - HEADING: ClassVar[Pattern[str]] = re.compile(r\"^#{1,6} \")\n  - FENCES: ClassVar[Tuple[str, ...]] = (\"```\", \"~~~\")\n  - __init__(self, icons: Optional[DocumentIcons] = None, heading: Optional[DocumentHeading] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - findings(self, text: str, file: str) -> List[RuleFinding]\n    - Checks every line that HEADING matches, outside a block fenced by a line starting (after left spaces) with one of FENCES.\n    - Each such line gives one RuleFinding(kind=FindingKind.ICON_MISSING, subject=DocumentHeading.words(line), file=file, line=<1-based line number>) when its text after the '#' run and its space, with HTML anchor tags removed (DocumentHeading.ANCHOR), does not start with an icon of DocumentIcons.every_icon() followed by a space.\n    - Gives [] when every heading carries one.\n  - inspect(self, root: Path, folder: str) -> List[RuleFinding]\n    - The findings of every *.md file below root joined with the POSIX folder, files sorted by their relative POSIX path, each finding's file being that path from root.\n    - Reads only, never writes. Gives [] when the folder does not exist.\n  - Raises: SEDocumentIconListUnreadable or SEDocumentIconListInvalid from DocumentIcons when the list cannot be read, and SETextFileUnreadable from TextFile.read. It does not catch them.\n\nIt builds on:\n- hscaffold.module.document.icon.icon.DocumentIcons (every_icon() -> List[str]);\n- hscaffold.module.document.heading.heading.DocumentHeading (ANCHOR, words(line) -> str);\n- hscaffold.core.file.text.text.TextFile (read(path) -> str);\n- hscaffold.model.module.rule.finding.finding.RuleFinding (kind, rule_id, subject, file, line);\n- hscaffold.model.module.rule.enums.FindingKind.ICON_MISSING = \"icon-missing\".",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "The lessons page file, its template and the lesson errors",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/rule/lesson/__init__.py",
      "src/hscaffold/module/rule/lesson/page/__init__.py",
      "src/hscaffold/module/rule/lesson/page/page.py",
      "src/hscaffold/module/rule/lesson/exception/__init__.py",
      "src/hscaffold/module/rule/lesson/exception/rule_lesson_errors.py",
      "src/hscaffold/conf/templates/rule/lesson-page.md"
    ],
    "brief": "Build LessonPageFile, the only reader and writer of the lessons page, and its template. Also add the errors of the lessons feature.\n\nSpecifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md):\n- one generated page that only its command writes;\n- each lesson with its ID, what was seen, what happened and its cause;\n- the same input writes the same bytes;\n- icons from the one list.\nREQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md):\n- a template names entries of the list, as {{icon:<name>}}, and holds no icon of its own;\n- the only icons in Python are the terminal's.\nPlatforms: docs/specs/05-non-functional/platforms.md (same bytes on Windows, macOS and Linux). Layout: docs/specs/03-technical/repository-layout.md (Markdown only in conf/templates/<owner>/). The bootstrap's equivalent, for reference: .claude/scripts/bootstrap_harness/reports/lessons/lessons_page.py.\n\nThe template src/hscaffold/conf/templates/rule/lesson-page.md holds:\n- the title, \"# {{icon:rule}} Harness lessons\";\n- a short introduction in British English: every gap the harness causes or lets through, recorded the day it is met;\n- \"## {{icon:how-to-read}} How this page works\", with bullets saying that hscaffold rule lesson add records a lesson, update changes it, list --open lists those not closed, and hscaffold rule check refuses a page in another shape or a lesson cited that the page does not hold. A lesson has an ID that never changes and is closed only with its fix, a test that fails without it and the rule that lists that test;\n- the four-row status table of the interface.\nRead the template through AppConfigFile().templates(), as module/rule/efficiency/writing/writing.py does, and fill it with DocumentIcons.fill.\n\nRead and write through TextFile. Log paths and counts only, never lesson text. Write the messages with the exception-and-log-messages skill. Follow AGENT.md, File shape, Logging, Exceptions and Data and enums.\n\nThe tests are in tests/module/rule/lesson/page/ and tests/module/rule/lesson/exception/: make them pass unchanged. tests/module/document/template/ must still pass.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.lesson.page.page\n- class LessonPageFile: the lessons page, read and written by this class only.\n  - TEMPLATE: ClassVar[str] = \"rule/lesson-page.md\" (relative to AppConfigFile().templates())\n  - WIDTH_COLS: ClassVar[int] = 120\n  - NO_FIX: ClassVar[str] = \"None yet.\"\n  - NO_LESSON: ClassVar[str] = \"No lesson yet.\"\n  - STATUS_ICONS: ClassVar[Dict[LessonStatus, str]] = {OPEN: \"not-started\", WORKED_AROUND: \"warning\", CLOSED: \"done\", BY_DESIGN: \"information\"}. These are names of the document-icons list of app.yaml.\n  - STATUS_WORDS: ClassVar[Dict[LessonStatus, str]] = {OPEN: \"Open\", WORKED_AROUND: \"Worked around\", CLOSED: \"Closed\", BY_DESIGN: \"By design\"}\n  - PARTS: ClassVar[Tuple[str, ...]] = (\"Status\", \"Seen\", \"What happened\", \"Cause\", \"Fix\", \"Test\", \"Rule\")\n  - REQUIRED: ClassVar[Tuple[str, ...]] = (\"Status\", \"Seen\", \"What happened\", \"Cause\", \"Fix\")\n  - __init__(self, icons: Optional[DocumentIcons] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - status_label(self, status: LessonStatus) -> str: f\"{icons.icon(STATUS_ICONS[status])} {STATUS_WORDS[status]}\", such as \"✅ Closed\".\n  - render(self, lessons: List[Lesson]) -> str\n  - numbers(self, text: str) -> List[int]\n  - findings(self, text: str, file: str) -> List[RuleFinding]\n  - parse(self, text: str) -> List[Lesson]\n  - read(self, path: Path) -> List[Lesson]\n  - write(self, path: Path, lessons: List[Lesson]) -> None\n\nThe page render writes: lines joined by \"\\n\", ending with exactly one \"\\n\", in three parts.\n1. The template conf/templates/rule/lesson-page.md filled by DocumentIcons.fill, its trailing new lines stripped. It holds:\n   - the title \"# {{icon:rule}} Harness lessons\" and a short introduction;\n   - a \"## {{icon:how-to-read}} How this page works\" section naming hscaffold rule lesson add, update, list --open and hscaffold rule check;\n   - the table of the four statuses: \"| {{icon:not-started}} Open | ... |\", \"| {{icon:warning}} Worked around | ... |\", \"| {{icon:done}} Closed | ... |\", \"| {{icon:information}} By design | ... |\".\n2. The summary, in this order:\n   - \"\", then \"## \" + icon(\"summary\") + \" Summary\", then \"\";\n   - then \"| ID | Date | Problem | Status |\", \"| --- | --- | --- | --- |\" and one row per lesson, by number: \"| [L-01](#l-01) | 2026-12-29 | <title> | <status_label> |\";\n   - or the line NO_LESSON when there is none.\n3. The lessons:\n   - \"\", then \"## \" + icon(\"contents\") + \" Lessons\";\n   - then, for each lesson by number: \"\", '### <a id=\"l-01\"></a>' + icon(STATUS_ICONS[status]) + \" L-01: <title>\", \"\" and one bullet per part:\n     - \"- **Status:** <status_label>\";\n     - \"- **Seen:** ...\";\n     - \"- **What happened:** ...\";\n     - \"- **Cause:** ...\";\n     - \"- **Fix:** ...\", with NO_FIX when the fix is empty;\n     - \"- **Test:** `a`, `b`\", only when there are tests;\n     - \"- **Rule:** `RULE-1`, `RULE-2`\", only when there are rules.\n   - Each bullet has its white space made single and is wrapped at WIDTH_COLS with textwrap.fill, subsequent_indent two spaces, break_long_words=False and break_on_hyphens=False.\n   - The anchor uses the number written with two digits, as Lesson.ident does.\n\nThe other methods:\n- numbers: the numbers of every lesson heading, in page order, even when the page is out of shape.\n- findings: [] when the page is in its shape. Otherwise one RuleFinding (file=file) per fault:\n  - LESSON_ID_REPEATED: once per ID used twice, the subject naming it (\"L-03\");\n  - LESSON_PART_MISSING: one per missing REQUIRED part (subject \"L-01: Cause\"), and \"L-01: Test\" or \"L-01: Rule\" for a closed lesson that lacks them;\n  - LESSON_PAGE_UNREADABLE: an unknown status label, an unknown or repeated part, a line that belongs to no part, an anchor that differs from its ID, a lesson with no summary row, or a value the Lesson model refuses.\n- parse: the lessons, in section order, the date taken from the summary row. It raises SERuleLessonPageUnreadableError, naming the first fault, when findings is not empty.\n- read: [] when the path is no file, writing nothing; otherwise parse(TextFile.read(path)).\n- write: TextFile.write(path, render(lessons)), with the parent folders created. The same lessons give the same bytes on every OS.\n- No icon is written in Python: every icon comes from DocumentIcons.\n\nModule hscaffold.module.rule.lesson.exception\n- Re-exports, in a sorted __all__, the classes of rule_lesson_errors.py. Each is constructed as SEError(cause, action), like hscaffold.module.rule.exception.\n  - SERuleLessonError(SERuleError): EXIT_CODE ExitCode.FAILURE.\n  - SERuleLessonInputMissingError(SERuleLessonError): EXIT_CODE ExitCode.USAGE.\n  - SERuleLessonPageUnreadableError(SERuleLessonError): EXIT_CODE ExitCode.FAILURE.\n  - SERuleLessonUnknownError(SERuleLessonError): EXIT_CODE ExitCode.USAGE.\n\nIt builds on:\n- hscaffold.model.module.rule.lesson.lesson.Lesson (number, title, date, status, seen, what, cause, fix, tests, rules, ident);\n- hscaffold.model.module.rule.lesson.enums.LessonStatus;\n- FindingKind.LESSON_ID_REPEATED, LESSON_PART_MISSING and LESSON_PAGE_UNREADABLE;\n- RuleFinding;\n- DocumentIcons (icon(name), fill(text), every_icon());\n- TextFile (read, write);\n- hscaffold.core.config.app.file.AppConfigFile().templates().",
    "done_when": "`uv run pytest tests/module/rule/lesson/page tests/module/rule/lesson/exception tests/module/document -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/rule/lesson` and `uv run mypy src/hscaffold/module/rule/lesson` report nothing.",
    "interface": "Module hscaffold.module.rule.lesson.page.page\n- class LessonPageFile: the lessons page, read and written by this class only.\n  - TEMPLATE: ClassVar[str] = \"rule/lesson-page.md\" (relative to AppConfigFile().templates())\n  - WIDTH_COLS: ClassVar[int] = 120\n  - NO_FIX: ClassVar[str] = \"None yet.\"\n  - NO_LESSON: ClassVar[str] = \"No lesson yet.\"\n  - STATUS_ICONS: ClassVar[Dict[LessonStatus, str]] = {OPEN: \"not-started\", WORKED_AROUND: \"warning\", CLOSED: \"done\", BY_DESIGN: \"information\"}. These are names of the document-icons list of app.yaml.\n  - STATUS_WORDS: ClassVar[Dict[LessonStatus, str]] = {OPEN: \"Open\", WORKED_AROUND: \"Worked around\", CLOSED: \"Closed\", BY_DESIGN: \"By design\"}\n  - PARTS: ClassVar[Tuple[str, ...]] = (\"Status\", \"Seen\", \"What happened\", \"Cause\", \"Fix\", \"Test\", \"Rule\")\n  - REQUIRED: ClassVar[Tuple[str, ...]] = (\"Status\", \"Seen\", \"What happened\", \"Cause\", \"Fix\")\n  - __init__(self, icons: Optional[DocumentIcons] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - status_label(self, status: LessonStatus) -> str: f\"{icons.icon(STATUS_ICONS[status])} {STATUS_WORDS[status]}\", such as \"✅ Closed\".\n  - render(self, lessons: List[Lesson]) -> str\n  - numbers(self, text: str) -> List[int]\n  - findings(self, text: str, file: str) -> List[RuleFinding]\n  - parse(self, text: str) -> List[Lesson]\n  - read(self, path: Path) -> List[Lesson]\n  - write(self, path: Path, lessons: List[Lesson]) -> None\n\nThe page render writes: lines joined by \"\\n\", ending with exactly one \"\\n\", in three parts.\n1. The template conf/templates/rule/lesson-page.md filled by DocumentIcons.fill, its trailing new lines stripped. It holds:\n   - the title \"# {{icon:rule}} Harness lessons\" and a short introduction;\n   - a \"## {{icon:how-to-read}} How this page works\" section naming hscaffold rule lesson add, update, list --open and hscaffold rule check;\n   - the table of the four statuses: \"| {{icon:not-started}} Open | ... |\", \"| {{icon:warning}} Worked around | ... |\", \"| {{icon:done}} Closed | ... |\", \"| {{icon:information}} By design | ... |\".\n2. The summary, in this order:\n   - \"\", then \"## \" + icon(\"summary\") + \" Summary\", then \"\";\n   - then \"| ID | Date | Problem | Status |\", \"| --- | --- | --- | --- |\" and one row per lesson, by number: \"| [L-01](#l-01) | 2026-12-29 | <title> | <status_label> |\";\n   - or the line NO_LESSON when there is none.\n3. The lessons:\n   - \"\", then \"## \" + icon(\"contents\") + \" Lessons\";\n   - then, for each lesson by number: \"\", '### <a id=\"l-01\"></a>' + icon(STATUS_ICONS[status]) + \" L-01: <title>\", \"\" and one bullet per part:\n     - \"- **Status:** <status_label>\";\n     - \"- **Seen:** ...\";\n     - \"- **What happened:** ...\";\n     - \"- **Cause:** ...\";\n     - \"- **Fix:** ...\", with NO_FIX when the fix is empty;\n     - \"- **Test:** `a`, `b`\", only when there are tests;\n     - \"- **Rule:** `RULE-1`, `RULE-2`\", only when there are rules.\n   - Each bullet has its white space made single and is wrapped at WIDTH_COLS with textwrap.fill, subsequent_indent two spaces, break_long_words=False and break_on_hyphens=False.\n   - The anchor uses the number written with two digits, as Lesson.ident does.\n\nThe other methods:\n- numbers: the numbers of every lesson heading, in page order, even when the page is out of shape.\n- findings: [] when the page is in its shape. Otherwise one RuleFinding (file=file) per fault:\n  - LESSON_ID_REPEATED: once per ID used twice, the subject naming it (\"L-03\");\n  - LESSON_PART_MISSING: one per missing REQUIRED part (subject \"L-01: Cause\"), and \"L-01: Test\" or \"L-01: Rule\" for a closed lesson that lacks them;\n  - LESSON_PAGE_UNREADABLE: an unknown status label, an unknown or repeated part, a line that belongs to no part, an anchor that differs from its ID, a lesson with no summary row, or a value the Lesson model refuses.\n- parse: the lessons, in section order, the date taken from the summary row. It raises SERuleLessonPageUnreadableError, naming the first fault, when findings is not empty.\n- read: [] when the path is no file, writing nothing; otherwise parse(TextFile.read(path)).\n- write: TextFile.write(path, render(lessons)), with the parent folders created. The same lessons give the same bytes on every OS.\n- No icon is written in Python: every icon comes from DocumentIcons.\n\nModule hscaffold.module.rule.lesson.exception\n- Re-exports, in a sorted __all__, the classes of rule_lesson_errors.py. Each is constructed as SEError(cause, action), like hscaffold.module.rule.exception.\n  - SERuleLessonError(SERuleError): EXIT_CODE ExitCode.FAILURE.\n  - SERuleLessonInputMissingError(SERuleLessonError): EXIT_CODE ExitCode.USAGE.\n  - SERuleLessonPageUnreadableError(SERuleLessonError): EXIT_CODE ExitCode.FAILURE.\n  - SERuleLessonUnknownError(SERuleLessonError): EXIT_CODE ExitCode.USAGE.\n\nIt builds on:\n- hscaffold.model.module.rule.lesson.lesson.Lesson (number, title, date, status, seen, what, cause, fix, tests, rules, ident);\n- hscaffold.model.module.rule.lesson.enums.LessonStatus;\n- FindingKind.LESSON_ID_REPEATED, LESSON_PART_MISSING and LESSON_PAGE_UNREADABLE;\n- RuleFinding;\n- DocumentIcons (icon(name), fill(text), every_icon());\n- TextFile (read, write);\n- hscaffold.core.config.app.file.AppConfigFile().templates().",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "The proof of a closed lesson",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K08",
      "K09",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/rule/lesson/proof/__init__.py",
      "src/hscaffold/module/rule/lesson/proof/proof.py"
    ],
    "brief": "Build LessonProof, which tells what a closed lesson lacks of its proof: its fix, a test that exists, and a rule whose enforcers list that test.\n\nSpecifications:\n- REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md), criteria 2 and 3.\n- UC-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md): a gap is closed with the fix, a test that fails without it and the rule with its enforcers in the registry.\n- BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md).\n- E-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md): the registry entry at rules.registry-path.\n\nUse EnforcementRegistryFile of module/rule/enforcer/registry/ and read how its load treats a missing file. A registry file that does not exist must list no test, which gives a LESSON_PROOF_MISSING finding. Log at WARNING when a closed lesson lacks its proof, with its ID and the count only. Follow AGENT.md. This task's tests are tests/module/rule/lesson/proof/test_proof.py: make them pass unchanged.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.lesson.proof.proof\n- class LessonProof: what a closed lesson must have, its fix, a test that exists and a rule that lists it.\n  - __init__(self, root: Path, registry: Optional[EnforcementRegistryFile] = None, logger: Optional[Logger] = None) -> None\n  - problems(self, lesson: Lesson, settings: RulesConfig) -> List[RuleFinding]\n    - Gives [] unless lesson.status is LessonStatus.CLOSED.\n    - Otherwise one RuleFinding(kind=FindingKind.LESSON_PROOF_MISSING, subject=<one sentence naming lesson.ident and what it lacks>, file=settings.lessons_file) per gap, in this order:\n      - the fix is empty;\n      - there is no test;\n      - there is no rule;\n      - a test's file does not exist below root (POSIX path);\n      - an existing test is listed by no rule of lesson.rules as an enforcer of kind EnforcerKind.TEST with that path, in the registry read by EnforcementRegistryFile.load(root / settings.registry_path). A registry file that does not exist lists no test.\n  - Raises SERuleRegistryUnreadableError when the registry exists and cannot be read.\n\nModule hscaffold.module.rule.lesson.check.check\n- class LessonCheck: the check of the lessons page and of the lessons the harness cites.\n  - CITATION: ClassVar[Pattern[str]] = re.compile(r\"\\bL-(\\d+)\\b\")\n  - CITING_FOLDERS: ClassVar[Tuple[str, ...]] = (\"skills\", \"agents\")\n  - __init__(self, root: Path, page: Optional[LessonPageFile] = None, proof: Optional[LessonProof] = None, icons: Optional[PageIconCheck] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - findings(self, settings: RulesConfig) -> List[RuleFinding], in this order:\n    1. When the file settings.lessons_file exists:\n       - page.findings(text, settings.lessons_file);\n       - when those are empty, one LESSON_PAGE_RESHAPED finding (file=lessons_file) when page.render(page.parse(text)) != text;\n       - then icons.findings(text, settings.lessons_file);\n       - then proof.problems(lesson, settings) for each lesson.\n    2. The citations:\n       - The citing files, sorted by relative POSIX path, are settings.index_path, every file below settings.pages_dir, and every *.md file below root with a path segment in CITING_FOLDERS. Nothing below .git is read, and the lessons page is left out.\n       - Each number cited that page.numbers(text) does not hold gives one LESSON_CITATION_UNKNOWN finding (file=<citing file>, subject=\"L-<nn>\", line=<first line citing it>). No number is held when the page does not exist, and numbers are compared as integers.\n    - No page and no citation give []. It reads only and never writes.\n\nModule hscaffold.module.rule.check.check, class RuleCheck, changes:\n- LESSON_KINDS: ClassVar[Tuple[FindingKind, ...]] = (FindingKind.ICON_MISSING, FindingKind.LESSON_CITATION_UNKNOWN, FindingKind.LESSON_ID_REPEATED, FindingKind.LESSON_PAGE_RESHAPED, FindingKind.LESSON_PAGE_UNREADABLE, FindingKind.LESSON_PART_MISSING, FindingKind.LESSON_PROOF_MISSING)\n- LESSON_LINE: ClassVar[str] = \"Lesson  {file}: {kind}: {subject}  FAIL\"\n- __init__ gains lessons: Optional[LessonCheck] = None, placed after packs and before logger. The attribute is lessons, LessonCheck(root) by default.\n- inspect is unchanged.\n- check(only), when only is None, appends self.lessons.findings(settings) to the report's findings, after the pack findings and before the budget is measured.\n- show prints one LESSON_LINE per finding whose kind is in LESSON_KINDS (kind = finding.kind.words), after the backlog lines.\n- The failed last line is printed whenever the report did not pass, also when the index holds no rule.\n- A project with no lessons page and no citation is judged exactly as today.\n\nIt builds on:\n- hscaffold.module.rule.lesson.page.page.LessonPageFile (render, parse, numbers, findings, read, write);\n- hscaffold.module.rule.icon.icon.PageIconCheck (findings(text, file));\n- hscaffold.module.rule.enforcer.registry.file.EnforcementRegistryFile (load(path) -> EnforcementRegistry, whose enforcers(rule_id) gives Enforcer with kind: EnforcerKind and path: Optional[str]);\n- hscaffold.model.core.config.rule.config.RulesConfig (lessons_file, index_path, pages_dir, registry_path);\n- Lesson and LessonStatus;\n- RuleFinding and FindingKind;\n- TextFile.",
    "done_when": "`uv run pytest tests/module/rule/lesson/proof -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/rule/lesson/proof` and `uv run mypy src/hscaffold/module/rule/lesson/proof` report nothing.",
    "interface": "Module hscaffold.module.rule.lesson.proof.proof\n- class LessonProof: what a closed lesson must have, its fix, a test that exists and a rule that lists it.\n  - __init__(self, root: Path, registry: Optional[EnforcementRegistryFile] = None, logger: Optional[Logger] = None) -> None\n  - problems(self, lesson: Lesson, settings: RulesConfig) -> List[RuleFinding]\n    - Gives [] unless lesson.status is LessonStatus.CLOSED.\n    - Otherwise one RuleFinding(kind=FindingKind.LESSON_PROOF_MISSING, subject=<one sentence naming lesson.ident and what it lacks>, file=settings.lessons_file) per gap, in this order:\n      - the fix is empty;\n      - there is no test;\n      - there is no rule;\n      - a test's file does not exist below root (POSIX path);\n      - an existing test is listed by no rule of lesson.rules as an enforcer of kind EnforcerKind.TEST with that path, in the registry read by EnforcementRegistryFile.load(root / settings.registry_path). A registry file that does not exist lists no test.\n  - Raises SERuleRegistryUnreadableError when the registry exists and cannot be read.\n\nModule hscaffold.module.rule.lesson.check.check\n- class LessonCheck: the check of the lessons page and of the lessons the harness cites.\n  - CITATION: ClassVar[Pattern[str]] = re.compile(r\"\\bL-(\\d+)\\b\")\n  - CITING_FOLDERS: ClassVar[Tuple[str, ...]] = (\"skills\", \"agents\")\n  - __init__(self, root: Path, page: Optional[LessonPageFile] = None, proof: Optional[LessonProof] = None, icons: Optional[PageIconCheck] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - findings(self, settings: RulesConfig) -> List[RuleFinding], in this order:\n    1. When the file settings.lessons_file exists:\n       - page.findings(text, settings.lessons_file);\n       - when those are empty, one LESSON_PAGE_RESHAPED finding (file=lessons_file) when page.render(page.parse(text)) != text;\n       - then icons.findings(text, settings.lessons_file);\n       - then proof.problems(lesson, settings) for each lesson.\n    2. The citations:\n       - The citing files, sorted by relative POSIX path, are settings.index_path, every file below settings.pages_dir, and every *.md file below root with a path segment in CITING_FOLDERS. Nothing below .git is read, and the lessons page is left out.\n       - Each number cited that page.numbers(text) does not hold gives one LESSON_CITATION_UNKNOWN finding (file=<citing file>, subject=\"L-<nn>\", line=<first line citing it>). No number is held when the page does not exist, and numbers are compared as integers.\n    - No page and no citation give []. It reads only and never writes.\n\nModule hscaffold.module.rule.check.check, class RuleCheck, changes:\n- LESSON_KINDS: ClassVar[Tuple[FindingKind, ...]] = (FindingKind.ICON_MISSING, FindingKind.LESSON_CITATION_UNKNOWN, FindingKind.LESSON_ID_REPEATED, FindingKind.LESSON_PAGE_RESHAPED, FindingKind.LESSON_PAGE_UNREADABLE, FindingKind.LESSON_PART_MISSING, FindingKind.LESSON_PROOF_MISSING)\n- LESSON_LINE: ClassVar[str] = \"Lesson  {file}: {kind}: {subject}  FAIL\"\n- __init__ gains lessons: Optional[LessonCheck] = None, placed after packs and before logger. The attribute is lessons, LessonCheck(root) by default.\n- inspect is unchanged.\n- check(only), when only is None, appends self.lessons.findings(settings) to the report's findings, after the pack findings and before the budget is measured.\n- show prints one LESSON_LINE per finding whose kind is in LESSON_KINDS (kind = finding.kind.words), after the backlog lines.\n- The failed last line is printed whenever the report did not pass, also when the index holds no rule.\n- A project with no lessons page and no citation is judged exactly as today.\n\nIt builds on:\n- hscaffold.module.rule.lesson.page.page.LessonPageFile (render, parse, numbers, findings, read, write);\n- hscaffold.module.rule.icon.icon.PageIconCheck (findings(text, file));\n- hscaffold.module.rule.enforcer.registry.file.EnforcementRegistryFile (load(path) -> EnforcementRegistry, whose enforcers(rule_id) gives Enforcer with kind: EnforcerKind and path: Optional[str]);\n- hscaffold.model.core.config.rule.config.RulesConfig (lessons_file, index_path, pages_dir, registry_path);\n- Lesson and LessonStatus;\n- RuleFinding and FindingKind;\n- TextFile.",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "The check of the lessons page and of the lessons the harness cites",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K10",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/rule/lesson/check/__init__.py",
      "src/hscaffold/module/rule/lesson/check/check.py"
    ],
    "brief": "Build LessonCheck, which `hscaffold rule check` runs. It finds:\n- a lessons page edited by hand into another shape;\n- a lesson that lacks a part, its proof included;\n- an ID used twice;\n- a heading of the page without its icon;\n- a rule, skill or agent of the harness that cites an L-<n> the page does not hold.\n\nSpecifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md):\n- criterion 4;\n- criterion 7: no page and no citation pass;\n- Measure: lessons cited that the page does not hold, 0.\nREQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md): the page takes its icons from the one list. UC-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md). The bootstrap's equivalent, for reference: .claude/scripts/bootstrap_harness/reports/lessons/lessons_checker.py, which reads tracked files with git. This one walks the project's files with pathlib and skips .git, so it needs no Git.\n\nRead every file through TextFile. Skip, with a DEBUG log, a file that is not UTF-8 text. Log counts and paths, never file text. Follow AGENT.md. The tests are tests/module/rule/lesson/check/test_check.py: make them pass unchanged.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.lesson.proof.proof\n- class LessonProof: what a closed lesson must have, its fix, a test that exists and a rule that lists it.\n  - __init__(self, root: Path, registry: Optional[EnforcementRegistryFile] = None, logger: Optional[Logger] = None) -> None\n  - problems(self, lesson: Lesson, settings: RulesConfig) -> List[RuleFinding]\n    - Gives [] unless lesson.status is LessonStatus.CLOSED.\n    - Otherwise one RuleFinding(kind=FindingKind.LESSON_PROOF_MISSING, subject=<one sentence naming lesson.ident and what it lacks>, file=settings.lessons_file) per gap, in this order:\n      - the fix is empty;\n      - there is no test;\n      - there is no rule;\n      - a test's file does not exist below root (POSIX path);\n      - an existing test is listed by no rule of lesson.rules as an enforcer of kind EnforcerKind.TEST with that path, in the registry read by EnforcementRegistryFile.load(root / settings.registry_path). A registry file that does not exist lists no test.\n  - Raises SERuleRegistryUnreadableError when the registry exists and cannot be read.\n\nModule hscaffold.module.rule.lesson.check.check\n- class LessonCheck: the check of the lessons page and of the lessons the harness cites.\n  - CITATION: ClassVar[Pattern[str]] = re.compile(r\"\\bL-(\\d+)\\b\")\n  - CITING_FOLDERS: ClassVar[Tuple[str, ...]] = (\"skills\", \"agents\")\n  - __init__(self, root: Path, page: Optional[LessonPageFile] = None, proof: Optional[LessonProof] = None, icons: Optional[PageIconCheck] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - findings(self, settings: RulesConfig) -> List[RuleFinding], in this order:\n    1. When the file settings.lessons_file exists:\n       - page.findings(text, settings.lessons_file);\n       - when those are empty, one LESSON_PAGE_RESHAPED finding (file=lessons_file) when page.render(page.parse(text)) != text;\n       - then icons.findings(text, settings.lessons_file);\n       - then proof.problems(lesson, settings) for each lesson.\n    2. The citations:\n       - The citing files, sorted by relative POSIX path, are settings.index_path, every file below settings.pages_dir, and every *.md file below root with a path segment in CITING_FOLDERS. Nothing below .git is read, and the lessons page is left out.\n       - Each number cited that page.numbers(text) does not hold gives one LESSON_CITATION_UNKNOWN finding (file=<citing file>, subject=\"L-<nn>\", line=<first line citing it>). No number is held when the page does not exist, and numbers are compared as integers.\n    - No page and no citation give []. It reads only and never writes.\n\nModule hscaffold.module.rule.check.check, class RuleCheck, changes:\n- LESSON_KINDS: ClassVar[Tuple[FindingKind, ...]] = (FindingKind.ICON_MISSING, FindingKind.LESSON_CITATION_UNKNOWN, FindingKind.LESSON_ID_REPEATED, FindingKind.LESSON_PAGE_RESHAPED, FindingKind.LESSON_PAGE_UNREADABLE, FindingKind.LESSON_PART_MISSING, FindingKind.LESSON_PROOF_MISSING)\n- LESSON_LINE: ClassVar[str] = \"Lesson  {file}: {kind}: {subject}  FAIL\"\n- __init__ gains lessons: Optional[LessonCheck] = None, placed after packs and before logger. The attribute is lessons, LessonCheck(root) by default.\n- inspect is unchanged.\n- check(only), when only is None, appends self.lessons.findings(settings) to the report's findings, after the pack findings and before the budget is measured.\n- show prints one LESSON_LINE per finding whose kind is in LESSON_KINDS (kind = finding.kind.words), after the backlog lines.\n- The failed last line is printed whenever the report did not pass, also when the index holds no rule.\n- A project with no lessons page and no citation is judged exactly as today.\n\nIt builds on:\n- hscaffold.module.rule.lesson.page.page.LessonPageFile (render, parse, numbers, findings, read, write);\n- hscaffold.module.rule.icon.icon.PageIconCheck (findings(text, file));\n- hscaffold.module.rule.enforcer.registry.file.EnforcementRegistryFile (load(path) -> EnforcementRegistry, whose enforcers(rule_id) gives Enforcer with kind: EnforcerKind and path: Optional[str]);\n- hscaffold.model.core.config.rule.config.RulesConfig (lessons_file, index_path, pages_dir, registry_path);\n- Lesson and LessonStatus;\n- RuleFinding and FindingKind;\n- TextFile.",
    "done_when": "`uv run pytest tests/module/rule/lesson/check -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/rule/lesson/check` and `uv run mypy src/hscaffold/module/rule/lesson/check` report nothing.",
    "interface": "Module hscaffold.module.rule.lesson.proof.proof\n- class LessonProof: what a closed lesson must have, its fix, a test that exists and a rule that lists it.\n  - __init__(self, root: Path, registry: Optional[EnforcementRegistryFile] = None, logger: Optional[Logger] = None) -> None\n  - problems(self, lesson: Lesson, settings: RulesConfig) -> List[RuleFinding]\n    - Gives [] unless lesson.status is LessonStatus.CLOSED.\n    - Otherwise one RuleFinding(kind=FindingKind.LESSON_PROOF_MISSING, subject=<one sentence naming lesson.ident and what it lacks>, file=settings.lessons_file) per gap, in this order:\n      - the fix is empty;\n      - there is no test;\n      - there is no rule;\n      - a test's file does not exist below root (POSIX path);\n      - an existing test is listed by no rule of lesson.rules as an enforcer of kind EnforcerKind.TEST with that path, in the registry read by EnforcementRegistryFile.load(root / settings.registry_path). A registry file that does not exist lists no test.\n  - Raises SERuleRegistryUnreadableError when the registry exists and cannot be read.\n\nModule hscaffold.module.rule.lesson.check.check\n- class LessonCheck: the check of the lessons page and of the lessons the harness cites.\n  - CITATION: ClassVar[Pattern[str]] = re.compile(r\"\\bL-(\\d+)\\b\")\n  - CITING_FOLDERS: ClassVar[Tuple[str, ...]] = (\"skills\", \"agents\")\n  - __init__(self, root: Path, page: Optional[LessonPageFile] = None, proof: Optional[LessonProof] = None, icons: Optional[PageIconCheck] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - findings(self, settings: RulesConfig) -> List[RuleFinding], in this order:\n    1. When the file settings.lessons_file exists:\n       - page.findings(text, settings.lessons_file);\n       - when those are empty, one LESSON_PAGE_RESHAPED finding (file=lessons_file) when page.render(page.parse(text)) != text;\n       - then icons.findings(text, settings.lessons_file);\n       - then proof.problems(lesson, settings) for each lesson.\n    2. The citations:\n       - The citing files, sorted by relative POSIX path, are settings.index_path, every file below settings.pages_dir, and every *.md file below root with a path segment in CITING_FOLDERS. Nothing below .git is read, and the lessons page is left out.\n       - Each number cited that page.numbers(text) does not hold gives one LESSON_CITATION_UNKNOWN finding (file=<citing file>, subject=\"L-<nn>\", line=<first line citing it>). No number is held when the page does not exist, and numbers are compared as integers.\n    - No page and no citation give []. It reads only and never writes.\n\nModule hscaffold.module.rule.check.check, class RuleCheck, changes:\n- LESSON_KINDS: ClassVar[Tuple[FindingKind, ...]] = (FindingKind.ICON_MISSING, FindingKind.LESSON_CITATION_UNKNOWN, FindingKind.LESSON_ID_REPEATED, FindingKind.LESSON_PAGE_RESHAPED, FindingKind.LESSON_PAGE_UNREADABLE, FindingKind.LESSON_PART_MISSING, FindingKind.LESSON_PROOF_MISSING)\n- LESSON_LINE: ClassVar[str] = \"Lesson  {file}: {kind}: {subject}  FAIL\"\n- __init__ gains lessons: Optional[LessonCheck] = None, placed after packs and before logger. The attribute is lessons, LessonCheck(root) by default.\n- inspect is unchanged.\n- check(only), when only is None, appends self.lessons.findings(settings) to the report's findings, after the pack findings and before the budget is measured.\n- show prints one LESSON_LINE per finding whose kind is in LESSON_KINDS (kind = finding.kind.words), after the backlog lines.\n- The failed last line is printed whenever the report did not pass, also when the index holds no rule.\n- A project with no lessons page and no citation is judged exactly as today.\n\nIt builds on:\n- hscaffold.module.rule.lesson.page.page.LessonPageFile (render, parse, numbers, findings, read, write);\n- hscaffold.module.rule.icon.icon.PageIconCheck (findings(text, file));\n- hscaffold.module.rule.enforcer.registry.file.EnforcementRegistryFile (load(path) -> EnforcementRegistry, whose enforcers(rule_id) gives Enforcer with kind: EnforcerKind and path: Optional[str]);\n- hscaffold.model.core.config.rule.config.RulesConfig (lessons_file, index_path, pages_dir, registry_path);\n- Lesson and LessonStatus;\n- RuleFinding and FindingKind;\n- TextFile.",
    "wave": 5
  },
  {
    "id": "K15",
    "title": "The lessons flow: add, update and list",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K09",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/rule/lesson/lesson.py"
    ],
    "brief": "Build LessonLog, the flow behind `hscaffold rule lesson add`, `update` and `list --open`. It is the only writer of the lessons page, through LessonPageFile.\n\nSpecifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md):\n- criterion 1: the next free L-<n>, the day's date, the status open;\n- criterion 2: closing without proof exits 1 and changes nothing;\n- criterion 3: worked around and by design, never closed without a test;\n- criterion 5: list --open;\n- criterion 6: same bytes;\n- criterion 7: no page until the first lesson.\nUC-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md). BR-F7-01 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md).\n\nSubclass RulesFlow of module/rule/flow.py, as RuleCheck does. Print through self.console only. Log at INFO what was done, with IDs and counts, never lesson text. Log at ERROR before each raise. Write the messages with the exception-and-log-messages skill. Follow AGENT.md. The tests are tests/module/rule/lesson/test_add.py, test_update.py and test_list.py: make them pass unchanged.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.lesson.lesson\n- class LessonLog(RulesFlow): the lessons of the project, added, updated and listed through the lessons page.\n  - NONE: ClassVar[str] = \"No lesson yet.\"\n  - ADDED: ClassVar[str] = \"Recorded {ident}: {title}.\"\n  - UPDATED: ClassVar[str] = \"Updated {ident}: {status}.\"\n  - REFUSED: ClassVar[str] = \"{ident} stays {status}: it cannot be closed without its proof. Exit code 1.\"\n  - LINE: ClassVar[str] = \"{ident}  {status}  {title}\"\n  - __init__(self, root: Path, console: Optional[TerminalConsole] = None, page: Optional[LessonPageFile] = None, proof: Optional[LessonProof] = None, today: Optional[date] = None, logger: Optional[Logger] = None) -> None\n  - lessons(self) -> List[Lesson]\n  - add(self, title: str, seen: Optional[str] = None, what: Optional[str] = None, cause: Optional[str] = None) -> ExitCode\n  - update(self, lesson_id: str, status: Optional[LessonStatus] = None, fix: Optional[str] = None, tests: Optional[List[str]] = None, rules: Optional[List[str]] = None) -> ExitCode\n  - show(self, open_only: bool = False) -> ExitCode\n\nBehaviour:\n- The page is at self.project_path(settings.lessons_file), where settings = self.settings(self.harness()).\n- lessons: page.read(path).\n- add:\n  - raises SERuleLessonInputMissingError (exit 2), writing nothing, when title, seen, what or cause is None or blank;\n  - otherwise appends Lesson(number=<highest number + 1, or 1>, title, date=(today or date.today()).isoformat(), status=LessonStatus.OPEN, seen, what, cause) and writes the page with page.write. The first lesson creates the page;\n  - prints ADDED through the console and returns ExitCode.SUCCESS.\n- update:\n  - lesson_id matches the regex L-<digits>, in any case. It is matched by number, so L-7 and L-07 are the same;\n  - raises SERuleLessonUnknownError (exit 2) when it is malformed or no lesson has it;\n  - the lesson is copied with each value given: status, fix, tests (replacing the list) and rules (replacing the list);\n  - when the result is CLOSED and proof.problems(result, settings) is not empty, it prints each finding's subject and then REFUSED (status = page.status_label of the unchanged status), returns ExitCode.FAILURE and leaves the page's bytes unchanged;\n  - otherwise it writes the page, prints UPDATED (status = page.status_label of the new status) and returns ExitCode.SUCCESS;\n  - WORKED_AROUND and BY_DESIGN need no test.\n- show:\n  - prints one LINE per lesson, in page order (status = status.value): every lesson, or with open_only those whose status is not CLOSED;\n  - prints NONE when there are none;\n  - returns ExitCode.SUCCESS and never writes.\n- Propagates:\n  - SERuleLessonPageUnreadableError when the page exists out of shape;\n  - SERuleConfigRefusedError and SERuleModuleOffError from RulesFlow.\n\nIt builds on:\n- hscaffold.module.rule.flow.RulesFlow (root, console, harness(), settings(config), project_path(relative));\n- hscaffold.module.rule.lesson.page.page.LessonPageFile (read, write, status_label);\n- hscaffold.module.rule.lesson.proof.proof.LessonProof (problems(lesson, settings) -> List[RuleFinding]);\n- hscaffold.module.rule.lesson.exception (SERuleLessonInputMissingError, SERuleLessonPageUnreadableError, SERuleLessonUnknownError);\n- hscaffold.model.module.rule.lesson.lesson.Lesson and hscaffold.model.module.rule.lesson.enums.LessonStatus;\n- RulesConfig.lessons_file (default docs/tickets/LESSONS.md);\n- hscaffold.core.exception.enums.ExitCode.",
    "done_when": "`uv run pytest tests/module/rule/lesson -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/rule/lesson` and `uv run mypy src/hscaffold/module/rule/lesson` report nothing.",
    "interface": "Module hscaffold.module.rule.lesson.lesson\n- class LessonLog(RulesFlow): the lessons of the project, added, updated and listed through the lessons page.\n  - NONE: ClassVar[str] = \"No lesson yet.\"\n  - ADDED: ClassVar[str] = \"Recorded {ident}: {title}.\"\n  - UPDATED: ClassVar[str] = \"Updated {ident}: {status}.\"\n  - REFUSED: ClassVar[str] = \"{ident} stays {status}: it cannot be closed without its proof. Exit code 1.\"\n  - LINE: ClassVar[str] = \"{ident}  {status}  {title}\"\n  - __init__(self, root: Path, console: Optional[TerminalConsole] = None, page: Optional[LessonPageFile] = None, proof: Optional[LessonProof] = None, today: Optional[date] = None, logger: Optional[Logger] = None) -> None\n  - lessons(self) -> List[Lesson]\n  - add(self, title: str, seen: Optional[str] = None, what: Optional[str] = None, cause: Optional[str] = None) -> ExitCode\n  - update(self, lesson_id: str, status: Optional[LessonStatus] = None, fix: Optional[str] = None, tests: Optional[List[str]] = None, rules: Optional[List[str]] = None) -> ExitCode\n  - show(self, open_only: bool = False) -> ExitCode\n\nBehaviour:\n- The page is at self.project_path(settings.lessons_file), where settings = self.settings(self.harness()).\n- lessons: page.read(path).\n- add:\n  - raises SERuleLessonInputMissingError (exit 2), writing nothing, when title, seen, what or cause is None or blank;\n  - otherwise appends Lesson(number=<highest number + 1, or 1>, title, date=(today or date.today()).isoformat(), status=LessonStatus.OPEN, seen, what, cause) and writes the page with page.write. The first lesson creates the page;\n  - prints ADDED through the console and returns ExitCode.SUCCESS.\n- update:\n  - lesson_id matches the regex L-<digits>, in any case. It is matched by number, so L-7 and L-07 are the same;\n  - raises SERuleLessonUnknownError (exit 2) when it is malformed or no lesson has it;\n  - the lesson is copied with each value given: status, fix, tests (replacing the list) and rules (replacing the list);\n  - when the result is CLOSED and proof.problems(result, settings) is not empty, it prints each finding's subject and then REFUSED (status = page.status_label of the unchanged status), returns ExitCode.FAILURE and leaves the page's bytes unchanged;\n  - otherwise it writes the page, prints UPDATED (status = page.status_label of the new status) and returns ExitCode.SUCCESS;\n  - WORKED_AROUND and BY_DESIGN need no test.\n- show:\n  - prints one LINE per lesson, in page order (status = status.value): every lesson, or with open_only those whose status is not CLOSED;\n  - prints NONE when there are none;\n  - returns ExitCode.SUCCESS and never writes.\n- Propagates:\n  - SERuleLessonPageUnreadableError when the page exists out of shape;\n  - SERuleConfigRefusedError and SERuleModuleOffError from RulesFlow.\n\nIt builds on:\n- hscaffold.module.rule.flow.RulesFlow (root, console, harness(), settings(config), project_path(relative));\n- hscaffold.module.rule.lesson.page.page.LessonPageFile (read, write, status_label);\n- hscaffold.module.rule.lesson.proof.proof.LessonProof (problems(lesson, settings) -> List[RuleFinding]);\n- hscaffold.module.rule.lesson.exception (SERuleLessonInputMissingError, SERuleLessonPageUnreadableError, SERuleLessonUnknownError);\n- hscaffold.model.module.rule.lesson.lesson.Lesson and hscaffold.model.module.rule.lesson.enums.LessonStatus;\n- RulesConfig.lessons_file (default docs/tickets/LESSONS.md);\n- hscaffold.core.exception.enums.ExitCode.",
    "wave": 5
  },
  {
    "id": "K14",
    "title": "Report the lessons check in hscaffold rule check",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/rule/check/check.py"
    ],
    "brief": "Make RuleCheck.check, the flow of `hscaffold rule check`, run LessonCheck when every rule is checked, and print its findings. A project with no lessons page and no citation must be judged exactly as today (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nSpecifications: REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md), criterion 4: `hscaffold rule check` fails and names each problem. UC-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md). REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md) for ICON_MISSING.\n\nAdd the constructor argument and its docstring entries, the two ClassVars, the lines in show and the fix to the last line of a failed report with an empty index. Keep inspect unchanged, so that `rule enforce` and the parity tests that call inspect print and find what they did. Follow AGENT.md: banners, docstrings, sync methods before async ones. The tests are the new tests of tests/module/rule/check/test_run.py, and every existing test of tests/module/rule and tests/command/rule must still pass.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.rule.lesson.proof.proof\n- class LessonProof: what a closed lesson must have, its fix, a test that exists and a rule that lists it.\n  - __init__(self, root: Path, registry: Optional[EnforcementRegistryFile] = None, logger: Optional[Logger] = None) -> None\n  - problems(self, lesson: Lesson, settings: RulesConfig) -> List[RuleFinding]\n    - Gives [] unless lesson.status is LessonStatus.CLOSED.\n    - Otherwise one RuleFinding(kind=FindingKind.LESSON_PROOF_MISSING, subject=<one sentence naming lesson.ident and what it lacks>, file=settings.lessons_file) per gap, in this order:\n      - the fix is empty;\n      - there is no test;\n      - there is no rule;\n      - a test's file does not exist below root (POSIX path);\n      - an existing test is listed by no rule of lesson.rules as an enforcer of kind EnforcerKind.TEST with that path, in the registry read by EnforcementRegistryFile.load(root / settings.registry_path). A registry file that does not exist lists no test.\n  - Raises SERuleRegistryUnreadableError when the registry exists and cannot be read.\n\nModule hscaffold.module.rule.lesson.check.check\n- class LessonCheck: the check of the lessons page and of the lessons the harness cites.\n  - CITATION: ClassVar[Pattern[str]] = re.compile(r\"\\bL-(\\d+)\\b\")\n  - CITING_FOLDERS: ClassVar[Tuple[str, ...]] = (\"skills\", \"agents\")\n  - __init__(self, root: Path, page: Optional[LessonPageFile] = None, proof: Optional[LessonProof] = None, icons: Optional[PageIconCheck] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - findings(self, settings: RulesConfig) -> List[RuleFinding], in this order:\n    1. When the file settings.lessons_file exists:\n       - page.findings(text, settings.lessons_file);\n       - when those are empty, one LESSON_PAGE_RESHAPED finding (file=lessons_file) when page.render(page.parse(text)) != text;\n       - then icons.findings(text, settings.lessons_file);\n       - then proof.problems(lesson, settings) for each lesson.\n    2. The citations:\n       - The citing files, sorted by relative POSIX path, are settings.index_path, every file below settings.pages_dir, and every *.md file below root with a path segment in CITING_FOLDERS. Nothing below .git is read, and the lessons page is left out.\n       - Each number cited that page.numbers(text) does not hold gives one LESSON_CITATION_UNKNOWN finding (file=<citing file>, subject=\"L-<nn>\", line=<first line citing it>). No number is held when the page does not exist, and numbers are compared as integers.\n    - No page and no citation give []. It reads only and never writes.\n\nModule hscaffold.module.rule.check.check, class RuleCheck, changes:\n- LESSON_KINDS: ClassVar[Tuple[FindingKind, ...]] = (FindingKind.ICON_MISSING, FindingKind.LESSON_CITATION_UNKNOWN, FindingKind.LESSON_ID_REPEATED, FindingKind.LESSON_PAGE_RESHAPED, FindingKind.LESSON_PAGE_UNREADABLE, FindingKind.LESSON_PART_MISSING, FindingKind.LESSON_PROOF_MISSING)\n- LESSON_LINE: ClassVar[str] = \"Lesson  {file}: {kind}: {subject}  FAIL\"\n- __init__ gains lessons: Optional[LessonCheck] = None, placed after packs and before logger. The attribute is lessons, LessonCheck(root) by default.\n- inspect is unchanged.\n- check(only), when only is None, appends self.lessons.findings(settings) to the report's findings, after the pack findings and before the budget is measured.\n- show prints one LESSON_LINE per finding whose kind is in LESSON_KINDS (kind = finding.kind.words), after the backlog lines.\n- The failed last line is printed whenever the report did not pass, also when the index holds no rule.\n- A project with no lessons page and no citation is judged exactly as today.\n\nIt builds on:\n- hscaffold.module.rule.lesson.page.page.LessonPageFile (render, parse, numbers, findings, read, write);\n- hscaffold.module.rule.icon.icon.PageIconCheck (findings(text, file));\n- hscaffold.module.rule.enforcer.registry.file.EnforcementRegistryFile (load(path) -> EnforcementRegistry, whose enforcers(rule_id) gives Enforcer with kind: EnforcerKind and path: Optional[str]);\n- hscaffold.model.core.config.rule.config.RulesConfig (lessons_file, index_path, pages_dir, registry_path);\n- Lesson and LessonStatus;\n- RuleFinding and FindingKind;\n- TextFile.",
    "done_when": "`uv run pytest tests/module/rule tests/command/rule tests/e2e/parity/hook -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/module/rule/check` and `uv run mypy src/hscaffold/module/rule/check` report nothing.",
    "interface": "Module hscaffold.module.rule.lesson.proof.proof\n- class LessonProof: what a closed lesson must have, its fix, a test that exists and a rule that lists it.\n  - __init__(self, root: Path, registry: Optional[EnforcementRegistryFile] = None, logger: Optional[Logger] = None) -> None\n  - problems(self, lesson: Lesson, settings: RulesConfig) -> List[RuleFinding]\n    - Gives [] unless lesson.status is LessonStatus.CLOSED.\n    - Otherwise one RuleFinding(kind=FindingKind.LESSON_PROOF_MISSING, subject=<one sentence naming lesson.ident and what it lacks>, file=settings.lessons_file) per gap, in this order:\n      - the fix is empty;\n      - there is no test;\n      - there is no rule;\n      - a test's file does not exist below root (POSIX path);\n      - an existing test is listed by no rule of lesson.rules as an enforcer of kind EnforcerKind.TEST with that path, in the registry read by EnforcementRegistryFile.load(root / settings.registry_path). A registry file that does not exist lists no test.\n  - Raises SERuleRegistryUnreadableError when the registry exists and cannot be read.\n\nModule hscaffold.module.rule.lesson.check.check\n- class LessonCheck: the check of the lessons page and of the lessons the harness cites.\n  - CITATION: ClassVar[Pattern[str]] = re.compile(r\"\\bL-(\\d+)\\b\")\n  - CITING_FOLDERS: ClassVar[Tuple[str, ...]] = (\"skills\", \"agents\")\n  - __init__(self, root: Path, page: Optional[LessonPageFile] = None, proof: Optional[LessonProof] = None, icons: Optional[PageIconCheck] = None, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n  - findings(self, settings: RulesConfig) -> List[RuleFinding], in this order:\n    1. When the file settings.lessons_file exists:\n       - page.findings(text, settings.lessons_file);\n       - when those are empty, one LESSON_PAGE_RESHAPED finding (file=lessons_file) when page.render(page.parse(text)) != text;\n       - then icons.findings(text, settings.lessons_file);\n       - then proof.problems(lesson, settings) for each lesson.\n    2. The citations:\n       - The citing files, sorted by relative POSIX path, are settings.index_path, every file below settings.pages_dir, and every *.md file below root with a path segment in CITING_FOLDERS. Nothing below .git is read, and the lessons page is left out.\n       - Each number cited that page.numbers(text) does not hold gives one LESSON_CITATION_UNKNOWN finding (file=<citing file>, subject=\"L-<nn>\", line=<first line citing it>). No number is held when the page does not exist, and numbers are compared as integers.\n    - No page and no citation give []. It reads only and never writes.\n\nModule hscaffold.module.rule.check.check, class RuleCheck, changes:\n- LESSON_KINDS: ClassVar[Tuple[FindingKind, ...]] = (FindingKind.ICON_MISSING, FindingKind.LESSON_CITATION_UNKNOWN, FindingKind.LESSON_ID_REPEATED, FindingKind.LESSON_PAGE_RESHAPED, FindingKind.LESSON_PAGE_UNREADABLE, FindingKind.LESSON_PART_MISSING, FindingKind.LESSON_PROOF_MISSING)\n- LESSON_LINE: ClassVar[str] = \"Lesson  {file}: {kind}: {subject}  FAIL\"\n- __init__ gains lessons: Optional[LessonCheck] = None, placed after packs and before logger. The attribute is lessons, LessonCheck(root) by default.\n- inspect is unchanged.\n- check(only), when only is None, appends self.lessons.findings(settings) to the report's findings, after the pack findings and before the budget is measured.\n- show prints one LESSON_LINE per finding whose kind is in LESSON_KINDS (kind = finding.kind.words), after the backlog lines.\n- The failed last line is printed whenever the report did not pass, also when the index holds no rule.\n- A project with no lessons page and no citation is judged exactly as today.\n\nIt builds on:\n- hscaffold.module.rule.lesson.page.page.LessonPageFile (render, parse, numbers, findings, read, write);\n- hscaffold.module.rule.icon.icon.PageIconCheck (findings(text, file));\n- hscaffold.module.rule.enforcer.registry.file.EnforcementRegistryFile (load(path) -> EnforcementRegistry, whose enforcers(rule_id) gives Enforcer with kind: EnforcerKind and path: Optional[str]);\n- hscaffold.model.core.config.rule.config.RulesConfig (lessons_file, index_path, pages_dir, registry_path);\n- Lesson and LessonStatus;\n- RuleFinding and FindingKind;\n- TextFile.",
    "wave": 6
  },
  {
    "id": "K16",
    "title": "The hscaffold rule lesson commands and their catalogue entries",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K15"
    ],
    "files": [
      "src/hscaffold/command/rule/lesson.py",
      "src/hscaffold/command/rule/rule.py",
      "src/hscaffold/conf/app.yaml",
      "tests/core/skill/catalog/test_catalog.py"
    ],
    "brief": "Add the Typer command group `hscaffold rule lesson` with add, update and list. Register it under `hscaffold rule`, and add its three entries to the harness-commands catalogue of app.yaml. Together these turn the parity row of .claude/scripts/reports/lessons.py to passing.\n\nSpecifications:\n- REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md): the command names, Proposed, built as written.\n- REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) and D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).\n- UC-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md).\n- Layout: docs/specs/03-technical/repository-layout.md.\n\nRules (AGENT.md, the section of Harness-Scaffold at the top):\n- Typer only in command/;\n- a command class holds no logic (no branch, loop, try, with or comprehension) and calls a module;\n- take command/rule/pack.py as the pattern;\n- in rule.py, add RuleLessonCommand().register(group) beside RulePackCommand and update the register docstring.\n\nIn app.yaml, add the three entries at the end of the harness-commands section, as kind terminal. A terminal command is rendered as no skill, so what every session loads does not grow (BR-F7-02). Change nothing else in app.yaml.\n\nThe tests are tests/command/rule/lesson/ and tests/e2e/parity/hook/test_enforcer.py. tests/core/skill, tests/contract/ai/skill and tests/command must still pass. If a test of a file this task does not own breaks because of the new catalogue entries, report it in blocked_by (TKT-19).\n\nInterface (the tests and the code meet on it): Module hscaffold.command.rule.lesson\n- class RuleLessonCommand(LifecycleCommand): the command class of hscaffold rule lesson. It holds no logic and calls LessonLog.\n  - NAME: ClassVar[str] = \"lesson\"\n  - HELP, ADD_HELP, UPDATE_HELP, LIST_HELP, TITLE_HELP, SEEN_HELP, WHAT_HELP, CAUSE_HELP, ID_HELP, STATUS_HELP, FIX_HELP, TEST_HELP, RULE_HELP, OPEN_HELP: ClassVar[str]\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - callback(self) -> Callable[..., None]: the bound show method.\n  - register(self, app: typer.Typer) -> None: adds the group \"lesson\" (no_args_is_help=True) with the commands \"add\" (self.add), \"update\" (self.update) and \"list\" (self.show).\n  - add(self, ctx: typer.Context, title: Annotated[str, typer.Argument(metavar=\"TITLE\")], seen: Annotated[Optional[str], typer.Option(\"--seen\")] = None, what: Annotated[Optional[str], typer.Option(\"--what\")] = None, cause: Annotated[Optional[str], typer.Option(\"--cause\")] = None) -> None\n    - calls LessonLog(self._roots().project).add(title, seen, what, cause).\n  - update(self, ctx: typer.Context, lesson_id: Annotated[str, typer.Argument(metavar=\"ID\")], status: Annotated[Optional[LessonStatus], typer.Option(\"--status\")] = None, fix: Annotated[Optional[str], typer.Option(\"--fix\")] = None, test: Annotated[Optional[List[str]], typer.Option(\"--test\")] = None, rule: Annotated[Optional[List[str]], typer.Option(\"--rule\")] = None) -> None\n    - calls LessonLog(self._roots().project).update(lesson_id, status, fix, test, rule).\n  - show(self, ctx: typer.Context, open_only: Annotated[bool, typer.Option(\"--open\")] = False) -> None\n    - calls LessonLog(self._roots().project).show(open_only).\n  - Each method ends with self._leave(ctx, code).\n- Exit codes: 0 on success, 1 for a refused close (ExitCode.FAILURE), 2 for a usage error (SERuleLessonInputMissingError, SERuleLessonUnknownError).\n\nhscaffold.command.rule.rule.RuleCommand.register also calls RuleLessonCommand().register(group), so the commands are hscaffold rule lesson add|update|list.\n\nsrc/hscaffold/conf/app.yaml, section harness-commands, gains three entries, each with kind terminal and confirms false:\n- name rule-lesson-add, words [rule, lesson, add], arguments \"<title> --seen <text> --what <text> --cause <text>\", summary \"Record a lesson of the harness the day it is met.\"\n- name rule-lesson-update, words [rule, lesson, update], arguments \"<id> [--status <status>] [--fix <text>] [--test <path>] [--rule <id>]\", summary \"Change a lesson, closing it only with its fix, its test and the rule that lists it.\"\n- name rule-lesson-list, words [rule, lesson, list], arguments \"[--open]\", summary \"List the lessons, or only those not closed.\"\n\nIt builds on:\n- hscaffold.module.rule.lesson.lesson.LessonLog (add, update, show), which writes RulesConfig.lessons_file (default docs/tickets/LESSONS.md);\n- hscaffold.model.module.rule.lesson.enums.LessonStatus (by-design, closed, open, worked-around);\n- hscaffold.command.lifecycle.lifecycle.LifecycleCommand (_roots(), _leave(ctx, code));\n- hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile;\n- hscaffold.command.hscaffold.HscaffoldCommand.",
    "done_when": "`uv run pytest tests/command tests/core/skill tests/e2e/parity/hook tests/contract/ai/skill -n 2` passes, `uv run pytest tests/convention -n 2` passes, `uv run ruff check src/hscaffold/command/rule` and `uv run mypy src/hscaffold/command/rule` report nothing.",
    "interface": "Module hscaffold.command.rule.lesson\n- class RuleLessonCommand(LifecycleCommand): the command class of hscaffold rule lesson. It holds no logic and calls LessonLog.\n  - NAME: ClassVar[str] = \"lesson\"\n  - HELP, ADD_HELP, UPDATE_HELP, LIST_HELP, TITLE_HELP, SEEN_HELP, WHAT_HELP, CAUSE_HELP, ID_HELP, STATUS_HELP, FIX_HELP, TEST_HELP, RULE_HELP, OPEN_HELP: ClassVar[str]\n  - __init__(self, logger: Optional[Logger] = None) -> None\n  - callback(self) -> Callable[..., None]: the bound show method.\n  - register(self, app: typer.Typer) -> None: adds the group \"lesson\" (no_args_is_help=True) with the commands \"add\" (self.add), \"update\" (self.update) and \"list\" (self.show).\n  - add(self, ctx: typer.Context, title: Annotated[str, typer.Argument(metavar=\"TITLE\")], seen: Annotated[Optional[str], typer.Option(\"--seen\")] = None, what: Annotated[Optional[str], typer.Option(\"--what\")] = None, cause: Annotated[Optional[str], typer.Option(\"--cause\")] = None) -> None\n    - calls LessonLog(self._roots().project).add(title, seen, what, cause).\n  - update(self, ctx: typer.Context, lesson_id: Annotated[str, typer.Argument(metavar=\"ID\")], status: Annotated[Optional[LessonStatus], typer.Option(\"--status\")] = None, fix: Annotated[Optional[str], typer.Option(\"--fix\")] = None, test: Annotated[Optional[List[str]], typer.Option(\"--test\")] = None, rule: Annotated[Optional[List[str]], typer.Option(\"--rule\")] = None) -> None\n    - calls LessonLog(self._roots().project).update(lesson_id, status, fix, test, rule).\n  - show(self, ctx: typer.Context, open_only: Annotated[bool, typer.Option(\"--open\")] = False) -> None\n    - calls LessonLog(self._roots().project).show(open_only).\n  - Each method ends with self._leave(ctx, code).\n- Exit codes: 0 on success, 1 for a refused close (ExitCode.FAILURE), 2 for a usage error (SERuleLessonInputMissingError, SERuleLessonUnknownError).\n\nhscaffold.command.rule.rule.RuleCommand.register also calls RuleLessonCommand().register(group), so the commands are hscaffold rule lesson add|update|list.\n\nsrc/hscaffold/conf/app.yaml, section harness-commands, gains three entries, each with kind terminal and confirms false:\n- name rule-lesson-add, words [rule, lesson, add], arguments \"<title> --seen <text> --what <text> --cause <text>\", summary \"Record a lesson of the harness the day it is met.\"\n- name rule-lesson-update, words [rule, lesson, update], arguments \"<id> [--status <status>] [--fix <text>] [--test <path>] [--rule <id>]\", summary \"Change a lesson, closing it only with its fix, its test and the rule that lists it.\"\n- name rule-lesson-list, words [rule, lesson, list], arguments \"[--open]\", summary \"List the lessons, or only those not closed.\"\n\nIt builds on:\n- hscaffold.module.rule.lesson.lesson.LessonLog (add, update, show), which writes RulesConfig.lessons_file (default docs/tickets/LESSONS.md);\n- hscaffold.model.module.rule.lesson.enums.LessonStatus (by-design, closed, open, worked-around);\n- hscaffold.command.lifecycle.lifecycle.LifecycleCommand (_roots(), _leave(ctx, code));\n- hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile;\n- hscaffold.command.hscaffold.HscaffoldCommand.",
    "wave": 6
  },
  {
    "id": "K17",
    "title": "READMEs of the rules module, the rules models and the configuration models",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K09",
      "K10",
      "K11",
      "K12",
      "K13",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/rule/README.md",
      "src/hscaffold/model/module/rule/README.md",
      "src/hscaffold/model/core/config/README.md"
    ],
    "brief": "Update the READMEs of the three folders whose code this ticket changes. Use the shape of the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md): the root README's header, the sections in order, prose on how it works, and a Mermaid diagram.\n\n- src/hscaffold/module/rule/README.md: describe the new features.\n  - module/rule/lesson/ is the lessons page. LessonPageFile is its only reader and writer, from the template conf/templates/rule/lesson-page.md. LessonLog backs hscaffold rule lesson add, update and list --open. LessonProof is the proof a closed lesson needs. LessonCheck runs in hscaffold rule check.\n  - module/rule/icon/ holds PageIconCheck, the icons check of a page.\n  - Add both to the Mermaid diagram and the file list.\n- src/hscaffold/model/module/rule/README.md: the Lesson model and LessonStatus in model/module/rule/lesson/, and the new FindingKind values.\n- src/hscaffold/model/core/config/README.md: the setting rules.lessons-file, default docs/tickets/LESSONS.md.\n\nSpecifications to link, as relative paths from each README:\n- REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md);\n- REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md);\n- D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md);\n- UC-F7-05 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md).\n\nRead the code as built. Write plain British English, with no em dash. Draw no graph, and do not touch any .graphify/ folder or backend/models/importers.yaml (TKT-16, TKT-29).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` print nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K18",
    "title": "READMEs of command and conf, and the two parity rows carried",
    "agent": "doc-writer",
    "depends_on": [
      "K03",
      "K07",
      "K10",
      "K11",
      "K16"
    ],
    "files": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/conf/README.md",
      "docs/technical/parity.md",
      "docs/manual/f07-rules-and-enforcement.md"
    ],
    "brief": "Update the READMEs of the command and conf folders and the parity checklist page.\n\n- src/hscaffold/command/README.md: the new group hscaffold rule lesson, with add, update and list --open, in command/rule/lesson.py (RuleLessonCommand, registered by RuleCommand). Give its exit codes: 0 on success, 1 for a close refused for lack of proof, 2 for a usage error. Follow the shape of the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md).\n- src/hscaffold/conf/README.md: the new template templates/rule/lesson-page.md, filled with the document icons, and the three rule-lesson-* entries of the harness-commands section of app.yaml.\n- docs/technical/parity.md: move two rows from failing to carried, filling their feature and ticket columns as the other carried rows do (feature, T9.63):\n  - the row of .claude/scripts/docs/icons.py (test TestIconParity.test_a_heading_without_its_icon_is_reported): the feature is the icons check PageIconCheck of src/hscaffold/module/rule/icon/, also run by hscaffold rule check on the lessons page;\n  - the row of .claude/scripts/reports/lessons.py (test TestEnforcerParity.test_the_engine_has_a_command_that_records_the_lessons): the feature is hscaffold rule lesson and the lessons check of hscaffold rule check.\n  - Remove both scripts from the list of what the engine lacks.\n  - Change no other row.\n\nSpecifications to link:\n- REQ-T06-19 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md);\n- D63 (docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md);\n- REQ-T07-12 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-12-the-lessons-page-is-written-only-by-its-command-each-lesson-closed-with-its-proof.md);\n- REQ-T07-09 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md).\n\nWrite plain British English, with no em dash. Draw no graph, and do not touch any .graphify/ folder (TKT-16, TKT-29).\n\nAlso update the user manual page docs/manual/f07-rules-and-enforcement.md for the new `hscaffold rule lesson` group, so that tests/layout/documentation/manual/help/test_coverage.py and tests/layout/documentation/manual/run/test_run.py pass (both guard tests stay unchanged):\n1. In the `$ hscaffold rule --help` transcript, add the `lesson` line exactly as `hscaffold rule --help` prints it now.\n2. Under `## Show the rule commands`, the count of the group's commands and the sentence name the `rule lesson` group and its three commands add, update and list.\n3. Add a section, `## Record the lessons`, that names `hscaffold rule lesson`, `hscaffold rule lesson add` with --seen, --what and --cause, `hscaffold rule lesson update` with --status, --fix, --test and --rule, and `hscaffold rule lesson list` with --open.\nEvery `console` block of the page is run by test_run.py: copy each output exactly from the real command (`uv run hscaffold rule lesson <cmd> --help`), never write it by hand. Run `uv run pytest tests/layout/documentation -n 2` before handing off.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing, and `uv run pytest tests/e2e/parity -n 2` passes with both rows carried and no xfail on their tests. `uv run pytest tests/layout/documentation -n 2` passes.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
