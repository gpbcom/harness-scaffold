# 🎫 Plan: T2.11, Interview skill rendered for each AI coding tool, writing `INTERVIEW.md`

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🔌 I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [📌 REQ-T07-01](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)
- [📝 UC-F11-01](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)
- [📝 UC-F11-07](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md)
- [📏 BR-F11-04](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)
- [🖥️ S-F11-01](../../specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md)
- [🗃️ E-F11-01](../../specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)
- [🗃️ E-F11-04](../../specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md)
- [📏 BR-F11-03](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)
- [📝 UC-F11-02 Define the functional requirements](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md)
- [📝 UC-F11-03 Define the technical requirements](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)
- [📏 BR-F11-01 Every topic is answered, left open or not applicable with its reason](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)
- [📜 D30 A requirements interview skill whose record generates the specifications](../../specs/06-decisions/product/d30-requirements-interview-skill.md)
- [📌 REQ-T05-06 Project and global scopes](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T09-02 Non-interactive mode asks nothing](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)
<!-- /ticket:specs -->

## 📑 Summary

T2.11 is planned as 24 tasks in 7 waves. Wave 1 has 9 test-writer tasks:

- the record models (answers, topics, records)
- the question and option models
- the scan findings and markers models
- the answer recorder, the INTERVIEW.md writer and the interview errors, with a sample question source
- the S-F11-01 plain question screen
- the read-only proposal scan
- the interview skill install and a contract over the four AI coding tools (AC1 and AC8: the skill is rendered, listed in the manifest and reported healthy by doctor)
- the existing Gemini CLI and Cursor file-list tests, updated
- the `hscaffold interview` flow and command (AC6 and AC7), written against the sample source its interface pins

The implementation is layered:

1. Pydantic models in `src/hscaffold/models/interviews/`.
2. The interview skill templates for Claude Code, Codex, Gemini CLI and Cursor (both `.cursor` and `.grok`).
3. The modules in `src/hscaffold/modules/setup/interviews/`: errors, proposal scan, skill install, answer recorder with the record writer and the `QuestionSource` protocol, question screen.
4. The `Interview` flow.
5. `InterviewCommand`, in the new sub-folder `src/hscaffold/commands/interviews/`, because `commands/` already holds 5 of 5 files.

Two doc-writer tasks update the READMEs of the four adapter folders, `modules/setup`, `commands`, the new `models/interviews` and `tests/contracts`; the container READMEs are left to `integrate`. No other ticket holds a file. The relayed `/issue-plan P2` request was for the coordinator; nothing was done for it here.

## 🧐 Assumptions

- The names /interview and hscaffold interview are Proposed in the specifications and are kept as written until the owner confirms them.
- BR-F11-01 is added to the roadmap row's references because the roadmap's done-when states its rule (a topic left open or not applicable only with its reason).
- Tests use a sample catalogue, as the roadmap row says, so the ticket does not wait for the catalogue of T2.10.
- The four AI coding tools are those whose adapters P1 delivers (Claude Code, Codex, Gemini CLI, Cursor); the Antigravity CLI adapter is not counted.
- The adoption scan of UC-F11-07 belongs to P7: the ticket proposes answers only where the specification gives the mapping, and a scan not built is reported, not invented.
- S-F11-01 is a terminal screen shown by the AI tool's structured question, not a frontend/ screen, so no Playwright test applies.
- `hscaffold doctor` is built in P1 and reports skill files like any managed file.
- The ticket touches no budget, since neither the roadmap row nor the specifications give it a non-functional measure.
- `docs/technical/` holds only an index, so the technical pages are those of `docs/specs/03-technical/`.
- The relayed request `/issue-plan P2` was addressed to the coordinator. This planner planned T2.11 only and did nothing for that request (TKT-19).
- I-T05-01 defines no adapter method that starts an AI coding tool's interactive session, and no adapter offers one. `hscaffold interview` therefore installs the missing interview skill, creates `docs/INTERVIEW.md`, shows the scan's proposals and prints which skill to start in each tool. It starts no session itself. The UC-F11-01 sequence in which hscaffold starts the session is left until the interface defines how.
- The record lives at `docs/INTERVIEW.md`, the default of E-F11-01. The key `specs.interview.record` is Proposed and absent from `HarnessConfig`, and adding it belongs to `src/hscaffold/config/` (T2.12).
- T2.10's catalogue is not built and its interface is not known. The interview reads its catalogue through the `QuestionSource` protocol of this ticket, and the tests use a sample source. The command passes no source yet: the record lists no topic and says the catalogue is not shipped. Wiring T2.10's catalogue as the command's source is left to the later of T2.10 and T2.12.
- Criterion 4 refuses a topic left open without a reason. The BR-F11-01 example instead records 'later' with no reason as `open` with the reason 'to be decided'. The ticket's criterion is followed: a blank reason is refused (`SEInterviewReasonMissing`), and the skill asks the person for one.
- The adoption scan of UC-F11-07 is P7's. The scan here checks only that files exist, opens none and changes none. It proposes only the mapping the specifications state: `pyproject.toml` gives `languages` `python` (UC-F11-07 criterion 1). A folder holds a project when it has any entry but `.git` and `harness.yaml`.
- Without `harness.yaml`, `hscaffold interview` writes no skill, because rendering needs the project's configuration (REQ-T07-01). It says to run `hscaffold init`, then `hscaffold upgrade`, and still creates the record. With `harness.yaml`, only missing skill files are written. An out-of-date or hand-edited skill is left to `hscaffold upgrade`, per UC-F11-01 alternative 5a.
- The four tools are Claude Code, Codex, Gemini CLI and Cursor, as TICKET.md states. Antigravity gets no interview skill here. The Cursor adapter, which writes every skill for both `.cursor` and `.grok`, gets the interview skill in both.
- Each of the four tools declares the `skill` kind, so no lack is degraded under REQ-T05-07. Codex and Cursor, which have no structured questions, are told to ask in numbered plain text (S-F11-01, Q9).
- E-F11-01 does not fix the header layout of `INTERVIEW.md`. It is written as bullet lines (`- status:`, `- catalogue-version:`, `- started:`, `- ai-tool:`), each topic section opens with `- state:` and, when it has one, `- reason:`, and a Decisions row joins the topic's answered texts with ', '. When the catalogue or the tool is unknown, `catalogue-version` and `ai-tool` read `none`.
- After a recorded answer, a topic becomes `answered`, `open` or `not-applicable` as the answer is. A proposal makes a `pending` topic `in-progress`. Counting a topic's questions (several per topic), the answer history and the confirmation fields are left to T2.12.
- Pydantic models must live in `src/hscaffold/models/` (D37), so the interview models are in `src/hscaffold/models/interviews/`, with their tests in `tests/models/interviews/`. The Gemini CLI and Cursor adapter tests in `tests/adapters/ai/` are updated for the new skill rows. These folders are outside the roadmap row's areas.
- `src/hscaffold/commands/` holds 5 of 5 Python files. The command goes in the new entity folder `commands/interviews/`, on the `LifecycleCommand` base it shares with the other sub-commands. It reads the current folder as they do, so the Proposed `[FOLDER]` argument is not added; the Proposed `--tool` option is kept.
- S-F11-01 is a terminal screen, not a `frontend/` one. It is tested by a pytest test of its plain-text form, and no Playwright test applies (TKT-21).
- Container READMEs (`src/hscaffold/README.md`, `src/hscaffold/adapters/ai/README.md`, `src/hscaffold/models/README.md`, `src/hscaffold/modules/README.md`) belong to no task: `ticket_tree.py integrate` redraws them (TKT-29).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09) | 8 of 9 |
| 2 | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | 6 of 6 |
| 3 | [K16](#k16), [K23](#k23) | 2 of 2 |
| 4 | [K25](#k25) | 1 of 1 |
| 5 | [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20) | 4 of 4 |
| 6 | [K21](#k21) | 1 of 1 |
| 7 | [K22](#k22) | 1 of 1 |
| 8 | [K24](#k24) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the interview record models: answers, topics and records | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K02](#k02) Tests of the question and option models of S-F11-01 | 🧪 test-writer | none | [K16](#k16), [K25](#k25) |
| 1 | [K03](#k03) Tests of the scan finding and marker models | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of the answer recorder, the INTERVIEW.md writer and the interview errors, with a sample catalogue | 🧪 test-writer | none | [K12](#k12), [K19](#k19), [K25](#k25) |
| 1 | [K05](#k05) Tests of the S-F11-01 question screen in plain text | 🧪 test-writer | none | [K20](#k20), [K25](#k25) |
| 1 | [K06](#k06) Tests of the read-only proposal scan of an existing project | 🧪 test-writer | none | [K17](#k17), [K25](#k25) |
| 1 | [K07](#k07) Tests of the interview skill: its install and its contract over the four AI coding tools | 🧪 test-writer | none | [K13](#k13), [K14](#k14), [K15](#k15), [K18](#k18), [K24](#k24), [K25](#k25) |
| 1 | [K08](#k08) Update the Gemini CLI and Cursor adapter tests for the interview skill | 🧪 test-writer | none | [K13](#k13), [K14](#k14) |
| 1 | [K09](#k09) Tests of the interview start flow and of the hscaffold interview command | 🧪 test-writer | none | [K21](#k21), [K22](#k22) |
| 2 | [K10](#k10) Models of the interview record: answers, topics and records | 🐍 implementer | [K01](#k01) | [K16](#k16), [K19](#k19), [K24](#k24) |
| 2 | [K11](#k11) Models of the scan findings and markers | 🐍 implementer | [K03](#k03) | [K17](#k17), [K24](#k24) |
| 2 | [K12](#k12) The interview module package and its error family | 🐍 implementer | [K04](#k04) | [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20) |
| 2 | [K13](#k13) Gemini CLI adapter: the interview skill | 🐍 implementer | [K07](#k07), [K08](#k08) | [K23](#k23) |
| 2 | [K14](#k14) Cursor adapter: the interview skill for Cursor and its command line | 🐍 implementer | [K07](#k07), [K08](#k08) | [K23](#k23) |
| 2 | [K15](#k15) Claude Code and Codex: the text of the interview skill | 🐍 implementer | [K07](#k07) | [K23](#k23) |
| 3 | [K16](#k16) Models of the question and its options | 🐍 implementer | [K02](#k02), [K10](#k10) | [K19](#k19), [K20](#k20), [K24](#k24), [K25](#k25) |
| 5 | [K17](#k17) The read-only proposal scan and its markers catalogue | 🐍 implementer | [K06](#k06), [K11](#k11), [K12](#k12), [K25](#k25) | [K21](#k21), [K24](#k24) |
| 5 | [K18](#k18) InterviewSkillInstall: render and write the missing interview skill of each tool | 🐍 implementer | [K07](#k07), [K12](#k12), [K25](#k25) | [K21](#k21), [K24](#k24) |
| 3 | [K23](#k23) READMEs of the four AI coding tool adapters: the interview skill | 📝 doc-writer | [K13](#k13), [K14](#k14), [K15](#k15) | none |
| 5 | [K19](#k19) The question source, the answer recorder and the INTERVIEW.md writer | 🐍 implementer | [K04](#k04), [K10](#k10), [K12](#k12), [K16](#k16), [K25](#k25) | [K21](#k21), [K24](#k24) |
| 5 | [K20](#k20) QuestionScreen: the plain-text form of S-F11-01 | 🐍 implementer | [K05](#k05), [K12](#k12), [K16](#k16), [K25](#k25) | [K24](#k24) |
| 6 | [K21](#k21) The Interview flow: start the interview on an empty or an existing project | 🐍 implementer | [K09](#k09), [K17](#k17), [K18](#k18), [K19](#k19) | [K22](#k22), [K24](#k24) |
| 7 | [K22](#k22) The hscaffold interview command and its registration | 🐍 implementer | [K09](#k09), [K21](#k21) | [K24](#k24) |
| 8 | [K24](#k24) READMEs of the setup module, the commands, the interview models and the contract tests | 📝 doc-writer | [K07](#k07), [K10](#k10), [K11](#k11), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20), [K21](#k21), [K22](#k22), [K25](#k25) | none |
| 4 | [K25](#k25) Entity-folder names for the interview: QuestionOption and the interview tests renamed | 🐍 implementer | [K02](#k02), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K16](#k16) | [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20), [K24](#k24) |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the interview record models: answers, topics and records"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the question and option models of S-F11-01"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the scan finding and marker models"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the answer recorder, the INTERVIEW.md writer and the interview errors, with a sample catalogue"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the S-F11-01 question screen in plain text"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the read-only proposal scan of an existing project"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the interview skill: its install and its contract over the four AI coding tools"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Update the Gemini CLI and Cursor adapter tests for the interview skill"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of the interview start flow and of the hscaffold interview command"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Models of the interview record: answers, topics and records"]:::implementer
    K11["K11 · 🐍 implementer<br/>Models of the scan findings and markers"]:::implementer
    K12["K12 · 🐍 implementer<br/>The interview module package and its error family"]:::implementer
    K13["K13 · 🐍 implementer<br/>Gemini CLI adapter: the interview skill"]:::implementer
    K14["K14 · 🐍 implementer<br/>Cursor adapter: the interview skill for Cursor and its command line"]:::implementer
    K15["K15 · 🐍 implementer<br/>Claude Code and Codex: the text of the interview skill"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K16["K16 · 🐍 implementer<br/>Models of the question and its options"]:::implementer
    K23["K23 · 📝 doc-writer<br/>READMEs of the four AI coding tool adapters: the interview skill"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K25["K25 · 🐍 implementer<br/>Entity-folder names for the interview: QuestionOption and the interview tests renamed"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K17["K17 · 🐍 implementer<br/>The read-only proposal scan and its markers catalogue"]:::implementer
    K18["K18 · 🐍 implementer<br/>InterviewSkillInstall: render and write the missing interview skill of each tool"]:::implementer
    K19["K19 · 🐍 implementer<br/>The question source, the answer recorder and the INTERVIEW.md writer"]:::implementer
    K20["K20 · 🐍 implementer<br/>QuestionScreen: the plain-text form of S-F11-01"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K21["K21 · 🐍 implementer<br/>The Interview flow: start the interview on an empty or an existing project"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K22["K22 · 🐍 implementer<br/>The hscaffold interview command and its registration"]:::implementer
  end
  subgraph W8["Wave 8"]
    direction TB
    K24["K24 · 📝 doc-writer<br/>READMEs of the setup module, the commands, the interview models and the contract tests"]:::doc_writer
  end
  K01 --> K10
  K03 --> K11
  K04 --> K12
  K07 --> K13
  K08 --> K13
  K07 --> K14
  K08 --> K14
  K07 --> K15
  K02 --> K16
  K10 --> K16
  K06 --> K17
  K11 --> K17
  K12 --> K17
  K25 --> K17
  K07 --> K18
  K12 --> K18
  K25 --> K18
  K13 --> K23
  K14 --> K23
  K15 --> K23
  K04 --> K19
  K10 --> K19
  K12 --> K19
  K16 --> K19
  K25 --> K19
  K05 --> K20
  K12 --> K20
  K16 --> K20
  K25 --> K20
  K09 --> K21
  K17 --> K21
  K18 --> K21
  K19 --> K21
  K09 --> K22
  K21 --> K22
  K07 --> K24
  K10 --> K24
  K11 --> K24
  K16 --> K24
  K17 --> K24
  K18 --> K24
  K19 --> K24
  K20 --> K24
  K21 --> K24
  K22 --> K24
  K25 --> K24
  K02 --> K25
  K04 --> K25
  K05 --> K25
  K06 --> K25
  K07 --> K25
  K16 --> K25
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the interview record models: answers, topics and records

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/models/interviews/answers/test_answer.py`
- `tests/models/interviews/answers/test_enums.py`
- `tests/models/interviews/topics/test_topic.py`
- `tests/models/interviews/topics/test_enums.py`
- `tests/models/interviews/records/test_record.py`
- `tests/models/interviews/records/test_enums.py`

**Done when:** `uv run pytest tests/models/interviews/answers tests/models/interviews/topics tests/models/interviews/records -n 2` collects every test and fails only because `hscaffold.models.interviews` does not exist yet; `uv run ruff check tests/models/interviews` and `uv run ruff format --check tests/models/interviews` pass.

**Brief:**

Write the tests, before the code, of the Pydantic models that hold the interview record: `InterviewAnswer`, `InterviewTopic`, `InterviewRecord` and their enums, as pinned in the interface. Write one `Test<Model>` class per file with the six tests AGENT.md requires (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`), plus one `TestEnums` per `enums.py`. Add the behaviour tests the specifications ask for, named as sentences, with `pytest.mark.parametrize` and the exact exception:
- an `answered` answer with no author or no text is refused, BR-F11-03;
- a `proposed` answer with no `proposed_by` is refused;
- an `open` or `not-applicable` answer or topic with no reason is refused, and with a reason it is accepted (BR-F11-01, criterion 4);
- an answer of another topic or a duplicate answer id in a topic is refused;
- a duplicate topic in a record is refused;
- `decisions`, `proposals`, `open_topics` and `not_applicable_topics` give what E-F11-01 lists;
- the kebab-case aliases (`given-by`, `harness-key`, `catalogue-version`, `ai-tool`, `project-name`) are what `model_dump(by_alias=True)` writes and what validation reads.

The specifications are [E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md), [E-F11-04](docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md), [BR-F11-01](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md) and [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md).

Rules: follow the Tests section of AGENT.md: no `__init__.py`, no mocks. See `tests/models/lifecycle/changes/test_change.py` for the house style. The code does not exist yet, so the tests fail on import until K10 lands.

Interface (the tests and the code meet on it): Package `hscaffold.models.interviews` (`src/hscaffold/models/interviews/`).

Shared rules for every model:
- Pydantic v2 `BaseModel`; never logs; no `@classmethod`.
- `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`, as `hscaffold.models.managed.manifests.manifest.Manifest` declares it. Python builds the models by field name, and files use the kebab-case aliases.
- Every field has `Field(description=...)` and a `validate_<field>` `@field_validator(mode='before')` that raises its own exception.
- Strings are stripped and an empty one is refused. `None` becomes the default when the field has one. `bool` is refused where a number is expected.
- Exceptions use the constructor of `hscaffold.exceptions.SEInvalidModelException`.

1. `hscaffold.models.interviews.answers.enums`: `@unique class AnswerState(StrEnum)` with `ANSWERED = 'answered'`, `NOT_APPLICABLE = 'not-applicable'`, `OPEN = 'open'`, `PROPOSED = 'proposed'`.
2. `hscaffold.models.interviews.answers.answer`: `class InterviewAnswer(BaseModel)`. Fields in this order:
   - `id: str`: `<topic id>.<n>`, where n is a positive integer and there is no whitespace, e.g. `TT-02.1`. Otherwise `SEInterviewAnswerInvalidId`.
   - `question: str`
   - `answer: Optional[str] = None`
   - `option: Optional[str] = None`: an option id, or `free`.
   - `state: AnswerState`
   - `given_by: Optional[str] = None`
   - `proposed_by: Optional[str] = None`: `agent`, `scan` or a pack id.
   - `source: Optional[str] = None`: a file, optionally followed by `:<line>`.
   - `on: date`: a `date` or an ISO 8601 date string. A `datetime` is refused.
   - `harness_key: Optional[str] = None`: no whitespace.
   - `reason: Optional[str] = None`

   `@property def topic_id(self) -> str` gives the id before its last `.`.

   `@model_validator(mode='after')` refuses:
   - `answered` with no `answer`: `SEInterviewAnswerNoText`;
   - `answered` with no `given_by`: `SEInterviewAnswerNoAuthor`;
   - `proposed` with no `answer`: `SEInterviewAnswerNoText`;
   - `proposed` with no `proposed_by`: `SEInterviewAnswerNoSource`;
   - `open` or `not-applicable` with no `reason`: `SEInterviewAnswerNoReason`.

   Exceptions are in `hscaffold.models.interviews.answers.exceptions`, file `interview_answer_exceptions.py`, re-exported by its `__init__.py` in a sorted `__all__`. `SEInvalidInterviewAnswerException(SEInvalidModelException)` comes first, then its subclasses, sorted by name: `SEInterviewAnswerInvalidAnswer`, `SEInterviewAnswerInvalidGivenBy`, `SEInterviewAnswerInvalidHarnessKey`, `SEInterviewAnswerInvalidId`, `SEInterviewAnswerInvalidOn`, `SEInterviewAnswerInvalidOption`, `SEInterviewAnswerInvalidProposedBy`, `SEInterviewAnswerInvalidQuestion`, `SEInterviewAnswerInvalidReason`, `SEInterviewAnswerInvalidSource`, `SEInterviewAnswerInvalidState`, `SEInterviewAnswerNoAuthor`, `SEInterviewAnswerNoReason`, `SEInterviewAnswerNoSource`, `SEInterviewAnswerNoText`.
3. `hscaffold.models.interviews.topics.enums`, in this order:
   - `@unique class InterviewPart(StrEnum)` with `FUNCTIONAL = 'functional'`, `TECHNICAL = 'technical'`;
   - `@unique class TopicState(StrEnum)` with `ANSWERED = 'answered'`, `IN_PROGRESS = 'in-progress'`, `NOT_APPLICABLE = 'not-applicable'`, `OPEN = 'open'`, `PENDING = 'pending'`, `TO_REVIEW = 'to-review'`.
4. `hscaffold.models.interviews.topics.topic`: `class InterviewTopic(BaseModel)`. Fields:
   - `id: str`: no whitespace and no `.`, e.g. `TT-02`.
   - `title: str`
   - `part: InterviewPart`
   - `state: TopicState = TopicState.PENDING`
   - `reason: Optional[str] = None`
   - `answers: List[InterviewAnswer] = []`

   `@model_validator(mode='after')` refuses:
   - `open` or `not-applicable` with no reason: `SEInterviewTopicNoReason`;
   - an answer whose `topic_id` is not `id`: `SEInterviewTopicForeignAnswer`;
   - two answers with one id: `SEInterviewTopicDuplicateAnswer`.

   Exceptions are in `hscaffold.models.interviews.topics.exceptions`, file `interview_topic_exceptions.py`. `SEInvalidInterviewTopicException(SEInvalidModelException)` comes first, then, sorted: `SEInterviewTopicDuplicateAnswer`, `SEInterviewTopicForeignAnswer`, `SEInterviewTopicInvalidAnswers`, `SEInterviewTopicInvalidId`, `SEInterviewTopicInvalidPart`, `SEInterviewTopicInvalidReason`, `SEInterviewTopicInvalidState`, `SEInterviewTopicInvalidTitle`, `SEInterviewTopicNoReason`.
5. `hscaffold.models.interviews.records.enums`: `@unique class RecordStatus(StrEnum)` with `CONFIRMED = 'confirmed'`, `DRAFT = 'draft'`, `IN_REVIEW = 'in-review'`.
6. `hscaffold.models.interviews.records.record`: `class InterviewRecord(BaseModel)`. Fields:
   - `project_name: str`
   - `status: RecordStatus = RecordStatus.DRAFT`
   - `catalogue_version: str`: an int (never a bool) becomes its string.
   - `started: date`
   - `ai_tool: str`
   - `topics: List[InterviewTopic] = []`

   `@model_validator(mode='after')` refuses a duplicate topic id with `SEInterviewRecordDuplicateTopic`.

   Public members:
   - `@property decisions -> List[InterviewTopic]`: the `answered` topics, sorted by id;
   - `@property proposals -> List[InterviewAnswer]`: every `proposed` answer, in topic order;
   - `@property open_topics -> List[InterviewTopic]`: sorted by id;
   - `@property not_applicable_topics -> List[InterviewTopic]`: sorted by id;
   - `def topic(self, topic_id: str) -> Optional[InterviewTopic]`.

   Exceptions are in `hscaffold.models.interviews.records.exceptions`, file `interview_record_exceptions.py`. `SEInvalidInterviewRecordException(SEInvalidModelException)` comes first, then, sorted: `SEInterviewRecordDuplicateTopic`, `SEInterviewRecordInvalidAiTool`, `SEInterviewRecordInvalidCatalogueVersion`, `SEInterviewRecordInvalidProjectName`, `SEInterviewRecordInvalidStarted`, `SEInterviewRecordInvalidStatus`, `SEInterviewRecordInvalidTopics`.

### <a id="k02"></a>K02: Tests of the question and option models of S-F11-01

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `tests/models/interviews/questions/test_question.py`
- `tests/models/interviews/questions/options/test_option.py`

**Done when:** `uv run pytest tests/models/interviews/questions -n 2` collects every test and fails only because the modules under test do not exist yet; `uv run ruff check tests/models/interviews/questions` and `uv run ruff format --check tests/models/interviews/questions` pass.

**Brief:**

Write the tests, before the code, of `InterviewQuestion` and `QuestionOption`, the question as the screen asks it, as pinned in the interface. Write one `Test<Model>` class per file with the six model tests of AGENT.md, plus behaviour tests named as sentences:
- a question has zero options (a free answer only) or two to four, and one or five options are refused (BR-F11-04);
- the recommended option must come first, and the proposed one before it when there is one;
- at most one option is recommended and at most one is proposed;
- duplicate option ids are refused;
- an option id `free` is refused;
- `position` cannot exceed `total`;
- the question id must start with its topic id and a `.`.

The specifications are [BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md), [S-F11-01](docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md), [UC-F11-03](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md) and [UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md), where a proposal comes first.

Rules: follow the Tests section of AGENT.md, with no mocks and no `__init__.py`. `InterviewPart` comes from `hscaffold.models.interviews.topics.enums`, which K10 builds.

Interface (the tests and the code meet on it): These models follow the shared model rules of `hscaffold.models.interviews`:
- Pydantic v2; never logs; no `@classmethod`.
- `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`, as `Manifest` declares it.
- Every field has a `Field(description=...)` and a `validate_<field>` `@field_validator(mode='before')` raising its own exception.
- Strings are stripped, and empty ones are refused. `None` becomes the default. `bool` is refused where a number is expected.

They use `InterviewPart` of `hscaffold.models.interviews.topics.enums` (`FUNCTIONAL = 'functional'`, `TECHNICAL = 'technical'`).

1. `hscaffold.models.interviews.questions.options.option`: `class QuestionOption(BaseModel)`.
   - `FREE_ID: ClassVar[str] = 'free'`.
   - Fields:
     - `id: str`: no whitespace, never `FREE_ID`, otherwise `SEQuestionOptionInvalidId`.
     - `label: str`
     - `description: Optional[str] = None`
     - `recommended: bool = False`: a non-bool is refused.
     - `proposed_from: Optional[str] = None`: the source of a proposal.
   - `@property def is_proposed(self) -> bool`: `proposed_from is not None`.

   Exceptions are in `hscaffold.models.interviews.questions.options.exceptions`, file `question_option_exceptions.py`, re-exported in a sorted `__all__`. `SEInvalidQuestionOptionException(SEInvalidModelException)` comes first, then, sorted: `SEQuestionOptionInvalidDescription`, `SEQuestionOptionInvalidId`, `SEQuestionOptionInvalidLabel`, `SEQuestionOptionInvalidProposedFrom`, `SEQuestionOptionInvalidRecommended`.
2. `hscaffold.models.interviews.questions.question`: `class InterviewQuestion(BaseModel)`.
   - `OPTIONS_MIN: ClassVar[int] = 2` and `OPTIONS_MAX: ClassVar[int] = 4`.
   - Fields:
     - `id: str`: `<topic id>.<n>`, e.g. `TT-02.1`.
     - `topic_id: str`
     - `topic_title: str`
     - `part: InterviewPart`
     - `position: int`: at least 1, the topic's rank in its part.
     - `total: int`: at least 1, the number of topics of the part.
     - `text: str`
     - `options: List[QuestionOption] = []`
     - `harness_key: Optional[str] = None`: no whitespace.
   - `@model_validator(mode='after')` refuses:
     - an `id` that does not start with `topic_id + '.'`: `SEInterviewQuestionInvalidId`;
     - `position > total`: `SEInterviewQuestionInvalidPosition`;
     - an option count that is neither 0 nor in `[OPTIONS_MIN, OPTIONS_MAX]`: `SEInterviewQuestionOptionCount`;
     - two options with one id: `SEInterviewQuestionDuplicateOption`;
     - more than one recommended or more than one proposed option: `SEInterviewQuestionOptionOrder`;
     - a proposed option that is not first, or, when no option is proposed, a recommended option that is not first: `SEInterviewQuestionOptionOrder`.
   - `@property def recommended(self) -> Optional[QuestionOption]` and `@property def proposal(self) -> Optional[QuestionOption]`.

   Exceptions are in `hscaffold.models.interviews.questions.exceptions`, file `interview_question_exceptions.py`. `SEInvalidInterviewQuestionException(SEInvalidModelException)` comes first, then, sorted: `SEInterviewQuestionDuplicateOption`, `SEInterviewQuestionInvalidHarnessKey`, `SEInterviewQuestionInvalidId`, `SEInterviewQuestionInvalidOptions`, `SEInterviewQuestionInvalidPart`, `SEInterviewQuestionInvalidPosition`, `SEInterviewQuestionInvalidText`, `SEInterviewQuestionInvalidTopicId`, `SEInterviewQuestionInvalidTopicTitle`, `SEInterviewQuestionInvalidTotal`, `SEInterviewQuestionOptionCount`, `SEInterviewQuestionOptionOrder`.

### <a id="k03"></a>K03: Tests of the scan finding and marker models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/models/interviews/findings/test_finding.py`
- `tests/models/interviews/markers/test_marker.py`

**Done when:** `uv run pytest tests/models/interviews/findings tests/models/interviews/markers -n 2` collects every test and fails only because the modules under test do not exist yet; `uv run ruff check` and `uv run ruff format --check` pass on both folders.

**Brief:**

Write the tests, before the code, of `ScanFinding`, a fact the read-only scan found, and `ScanMarker`, one row of the scan's YAML catalogue, as pinned in the interface. Write one `Test<Model>` class per file with the six model tests of AGENT.md, plus these behaviour tests:
- a marker file that is absolute or climbs out with `..` is refused;
- a harness key with whitespace is refused;
- the kebab-case alias `harness-key` is read and written.

The specification is [UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md): each finding is a proposal with its source file, for the `harness.yaml` key of its topic.

Rules: follow the Tests section of AGENT.md.

Interface (the tests and the code meet on it): These models follow the shared model rules of `hscaffold.models.interviews`:
- Pydantic v2; never logs; no `@classmethod`.
- `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`, as `Manifest` declares it.
- Every field has a `Field(description=...)` and a `validate_<field>` `@field_validator(mode='before')` raising its own exception.
- Strings are stripped, and empty ones are refused.

1. `hscaffold.models.interviews.findings.finding`: `class ScanFinding(BaseModel)`. Fields:
   - `harness_key: str`: no whitespace, e.g. `languages`.
   - `value: str`: e.g. `python`.
   - `source: str`: a relative path with `/` separators, optionally followed by `:<line>`, e.g. `pyproject.toml`.

   Exceptions are in `hscaffold.models.interviews.findings.exceptions`, file `scan_finding_exceptions.py`, re-exported in a sorted `__all__`. `SEInvalidScanFindingException(SEInvalidModelException)` comes first, then, sorted: `SEScanFindingInvalidHarnessKey`, `SEScanFindingInvalidSource`, `SEScanFindingInvalidValue`.
2. `hscaffold.models.interviews.markers.marker`: `class ScanMarker(BaseModel)`. Fields:
   - `file: str`: a relative path with `/` separators; absolute, or holding a `..` part, is refused with `SEScanMarkerInvalidFile`.
   - `harness_key: str`: no whitespace.
   - `value: str`

   Exceptions are in `hscaffold.models.interviews.markers.exceptions`, file `scan_marker_exceptions.py`. `SEInvalidScanMarkerException(SEInvalidModelException)` comes first, then, sorted: `SEScanMarkerInvalidFile`, `SEScanMarkerInvalidHarnessKey`, `SEScanMarkerInvalidValue`.

### <a id="k04"></a>K04: Tests of the answer recorder, the INTERVIEW.md writer and the interview errors, with a sample catalogue

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K19](#k19), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `tests/setup/interviews/sample_source.py`
- `tests/setup/interviews/answers/test_answer_recorder.py`
- `tests/setup/interviews/records/test_record_file.py`
- `tests/setup/interviews/exceptions/test_interview_errors.py`

**Done when:** `uv run pytest tests/setup/interviews/answers tests/setup/interviews/records tests/setup/interviews/exceptions -n 2` collects every test and fails only because the modules under test do not exist yet; `uv run ruff check tests/setup/interviews` and `uv run ruff format --check tests/setup/interviews` pass.

**Brief:**

Write the tests, before the code, of the recording side of the interview, as pinned in the interface. Write `tests/setup/interviews/sample_source.py`, the `SampleQuestionSource` of the interface: the sample catalogue the roadmap row asks for, so that the ticket does not wait for T2.10. Another test task of the same wave (the interview flow tests) imports it by that path, so keep its name and shape exactly as pinned.

TestAnswerRecorder covers:
- criterion 2: a scripted interview over the sample catalogue (`begin`, then `choose`, `type_answer`, `leave_open` with a reason, and `not_applicable` with a reason) leaves each topic in the expected state with its answers;
- criterion 3: a `propose` the person never chose stays `proposed` and is not a decision, and choosing the proposed option makes it `answered` by the person, with its source kept;
- criterion 4: `leave_open` and `not_applicable` with an empty or blank reason raise `SEInterviewReasonMissing`;
- an unknown option raises `SEInterviewOptionUnknown`;
- an unknown topic raises `SEInterviewTopicUnknown`;
- the record given is never changed.

TestInterviewRecordFile covers criteria 2 and 3:
- the text holds the header lines, one `## <id> <title>` section per topic, the `## Decisions` row of each answered topic, `## Open topics` with each open topic and its reason, `## Not applicable`, `## Proposals to confirm` with the `(Proposed, from ...)` bullet, `None` for an empty section, `## Next step`, and the `interview-record` YAML block, whose `yaml.safe_load` equals `record.model_dump(mode='json', by_alias=True, exclude_none=True)` under `interview-record`;
- a proposal is written `(Proposed)` in its table and never under Decisions;
- `write` creates `docs/`, writes UTF-8 with `\n` line endings, and a run with the same record leaves identical bytes;
- an unwritable path (a file where the folder should be) raises `SEInterviewRecordUnwritable`.

TestInterviewErrors checks the hierarchy and the `EXIT_CODE` of each error.

The specifications are:
- [🗃️ E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)
- [🗃️ E-F11-04](docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md)
- [📏 BR-F11-01](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)
- [📏 BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)
- [📝 UC-F11-02](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md)
- [📝 UC-F11-03](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)

Rules: follow the Tests section of AGENT.md: real files in `tmp_path`, no mocks, one Test class per file.

Interface (the tests and the code meet on it): The models come from `hscaffold.models.interviews`:
- `answers.answer.InterviewAnswer`, with `id`, `question`, `answer`, `option`, `state`, `given_by`, `proposed_by`, `source`, `on`, `harness_key`, `reason` and the property `topic_id`;
- `answers.enums.AnswerState`: answered, not-applicable, open, proposed;
- `topics.topic.InterviewTopic`, with `id`, `title`, `part`, `state`, `reason`, `answers`;
- `topics.enums.InterviewPart`: functional, technical;
- `topics.enums.TopicState`: answered, in-progress, not-applicable, open, pending, to-review;
- `records.record.InterviewRecord`, with `project_name`, `status`, `catalogue_version`, `started`, `ai_tool`, `topics`, the properties `decisions`, `proposals`, `open_topics`, `not_applicable_topics`, and `topic(topic_id)`;
- `records.enums.RecordStatus`: confirmed, draft, in-review;
- `questions.question.InterviewQuestion`, with `id`, `topic_id`, `topic_title`, `part`, `position`, `total`, `text`, `options`, `harness_key`;
- `questions.options.option.QuestionOption`, with `id`, `label`, `description`, `recommended`, `proposed_from`.

1. `hscaffold.modules.setup.interviews.exceptions`, file `interview_errors.py`, re-exported in a sorted `__all__`. `class SEInterviewError(SEError)` has `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`. Its subclasses, sorted by name, each with its own `EXIT_CODE`:
   - `SEInterviewMarkersUnreadable`, FAILURE: the markers catalogue of the scan cannot be read or is invalid;
   - `SEInterviewOptionUnknown`, USAGE;
   - `SEInterviewReasonMissing`, USAGE: a topic left open or not applicable with no reason;
   - `SEInterviewRecordUnwritable`, FAILURE;
   - `SEInterviewToolMissing`, USAGE: no AI coding tool to interview with;
   - `SEInterviewTopicUnknown`, USAGE.

   Their constructor is that of `hscaffold.modules.lifecycle.exceptions.SELifecycleError`.
2. `hscaffold.modules.setup.interviews.sources.source`: `class QuestionSource(Protocol)` with:
   - `def catalogue_version(self) -> str`;
   - `def topics(self) -> List[InterviewTopic]`: every topic, functional first, each `pending` with no answer;
   - `def questions(self, topic_id: str) -> List[InterviewQuestion]`: the topic's questions, in order.
3. `hscaffold.modules.setup.interviews.answers.answer_recorder`: `class AnswerRecorder`, with `FREE_OPTION: ClassVar[str] = 'free'` and `def __init__(self, logger: Optional[Logger] = None) -> None`. Its methods:
   - `def begin(self, project_name: str, catalogue_version: str, ai_tool: str, started: date, topics: Sequence[InterviewTopic]) -> InterviewRecord`: status `draft`, and every topic copied in order as `pending`, with no answer and no reason.
   - `def choose(self, record: InterviewRecord, question: InterviewQuestion, option_id: str, person: str, on: date) -> InterviewRecord`: the answer is `answered`, with `answer` set to the option's label, `option` to its id, `given_by` to the person, `source` to the option's `proposed_from` (a confirmed proposal keeps its source), and `proposed_by` None. An id the question does not offer raises `SEInterviewOptionUnknown`.
   - `def type_answer(self, record: InterviewRecord, question: InterviewQuestion, text: str, person: str, on: date) -> InterviewRecord`: the answer is `answered`, with `option` set to `free` and the text stripped. For a blank text, the model's own exception propagates.
   - `def propose(self, record: InterviewRecord, question: InterviewQuestion, answer: str, proposed_by: str, source: Optional[str], on: date) -> InterviewRecord`: the answer is `proposed`, with `given_by` None.
   - `def leave_open(self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date) -> InterviewRecord`: the answer is `open`, with its reason and `given_by` set to the person.
   - `def not_applicable(self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date) -> InterviewRecord`: the same, as `not-applicable`.

   Rules for every method:
   - A blank reason raises `SEInterviewReasonMissing`, logged at ERROR first.
   - A `question.topic_id` the record lacks raises `SEInterviewTopicUnknown`.
   - The answer's `id` is `question.id`, its `question` is `question.text`, its `harness_key` is `question.harness_key`, and its `on` is `on`.
   - An answer with the same id replaces the earlier one in place.
   - The topic's state after the answer: `answered` makes it `answered`. `proposed` makes it `in-progress` when it was `pending`, and otherwise leaves it unchanged. `open` and `not-applicable` set that state with the answer's reason.
   - Each method returns a new record, never changes the one given, and writes nothing.
4. `hscaffold.modules.setup.interviews.records.record_file`: `class InterviewRecordFile`.
   - Constants: `RECORD_PATH: ClassVar[str] = 'docs/INTERVIEW.md'`, `BLOCK_NAME: ClassVar[str] = 'interview-record'`, `PROPOSED_MARK: ClassVar[str] = '(Proposed)'`, `EMPTY: ClassVar[str] = 'None'`, and `NEXT_STEP: ClassVar[str] = 'Review and confirm this record, then generate the specifications from it and run hscaffold init.'`.
   - `def __init__(self, logger: Optional[Logger] = None) -> None`.
   - `def to_text(self, record: InterviewRecord) -> str`.
   - `def write(self, path: Path, record: InterviewRecord) -> None`: creates the missing parent folders and writes `to_text` in UTF-8 with `\n` line endings, atomically (a temporary file in the same folder, then `os.replace`). An `OSError` raises `SEInterviewRecordUnwritable`.

   The text, in this order, with the sections separated by one blank line and the file ending with one `\n`:
   - `# Interview record: <project_name>`, a blank line, then `- status: <status>`, `- catalogue-version: <catalogue_version>`, `- started: <ISO date>`, `- ai-tool: <ai_tool>`.
   - Per topic, in record order:
     - `## <id> <title>`, a blank line, `- state: <state>`, and `- reason: <reason>` only when the topic has a reason.
     - When the topic has answers: a blank line, then `| Question | Answer | State | Given by | On | Key |` and `| --- | --- | --- | --- | --- | --- |`.
     - One row per answer:
       - Question: `<answer id> <question>`.
       - Answer: the text. A `proposed` one is followed by ` (Proposed)`, and an open or not-applicable one shows its reason.
       - State: the state value.
       - Given by: `given_by`. A proposed answer shows `<proposed_by>: <source>`, or `<proposed_by>` when it has no source.
       - On: the ISO date.
       - Key: the key in backticks, or empty.
     - A `|` inside a cell is written `\|`.
   - `## Decisions`: a `| Topic | Decision |` table with one row per `record.decisions` topic: `<id> <title>`, then its answered texts joined by `, `.
   - `## Proposals to confirm`: one bullet per `record.proposals` answer, `- <answer id> <question>: <answer> (Proposed, from <source or proposed_by>)`.
   - `## Open topics`: a `| Topic | Reason |` table.
   - `## Not applicable`: a `| Topic | Reason |` table.
   - Decisions, Proposals to confirm, Open topics and Not applicable each read `None` when empty.
   - `## Next step`: `NEXT_STEP`.
   - `## Machine-readable record`: a fenced block that opens with three backticks and `yaml`, holds `yaml.safe_dump({'interview-record': record.model_dump(mode='json', by_alias=True, exclude_none=True)}, sort_keys=False, allow_unicode=True)`, and closes with three backticks.
5. The test helper `tests/setup/interviews/sample_source.py`: `class SampleQuestionSource`, which satisfies `QuestionSource`.
   - `catalogue_version()` returns `'1'`.
   - Its topics: `FT-01` 'Product vision' (functional), `TT-01` 'Languages' (technical), `TT-02` 'Git host' (technical).
   - Its questions:
     - `FT-01.1` 'What does the product do?': no option, position 1 of 1.
     - `TT-01.1` 'Which languages will the project use?': options `python` 'Python' (recommended) and `typescript` 'TypeScript'; harness_key `languages`; position 1 of 2.
     - `TT-02.1` 'Which Git host will the project use?': options `github` 'GitHub' (recommended), `gitlab` 'GitLab' and `bitbucket` 'Bitbucket'; harness_key `git.host`; position 2 of 2.

### <a id="k05"></a>K05: Tests of the S-F11-01 question screen in plain text

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `tests/setup/interviews/questions/test_question_screen.py`

**Done when:** `uv run pytest tests/setup/interviews/questions -n 2` collects every test and fails only because the module under test does not exist yet; `uv run ruff check tests/setup/interviews/questions` and `uv run ruff format --check tests/setup/interviews/questions` pass.

**Brief:**

Write the tests, before the code, of `QuestionScreen`, the plain-text form of [S-F11-01](docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md), as pinned in the interface. They cover criterion 5 ([BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md), [UC-F11-03](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)) and the proposal of [UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md) and [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md):
- the screen shows one question line;
- the options are numbered from 1, two to four of them, the first marked `(Recommended)`, then `0. Other: type your own answer`;
- the key line appears only when the question has a harness key;
- a proposed first option reads `(Proposed, from <source>)` and is followed by the proposal note;
- a question with no option shows only the free answer;
- `display` writes exactly `lines()` through the console.

Build the console as `TerminalConsole(probe=ModeProbe(stdout=io.StringIO(), plain=True))`, and build questions directly with `InterviewQuestion` and `QuestionOption`. Rules: follow the Tests section of AGENT.md.

Interface (the tests and the code meet on it): It uses:
- `InterviewQuestion` (`hscaffold.models.interviews.questions.question`), with `id`, `topic_id`, `topic_title`, `part`, `position`, `total`, `text`, `options`, `harness_key`;
- `QuestionOption` (`hscaffold.models.interviews.questions.options.option`), with `id`, `label`, `description`, `recommended`, `proposed_from`, `is_proposed`;
- `InterviewPart` (`hscaffold.models.interviews.topics.enums`): FUNCTIONAL `functional`, TECHNICAL `technical`;
- `TerminalView[ShownT]` (`hscaffold.terminal.views.view`), `TerminalConsole` (`hscaffold.terminal.consoles.console`, whose `write(text)` writes one line) and `ModeProbe` (`hscaffold.terminal.modes.mode`).

`hscaffold.modules.setup.interviews.questions.question_screen`: `class QuestionScreen(TerminalView[InterviewQuestion])`.
- Constants:
  - `PART_WORDS: ClassVar[Dict[InterviewPart, str]] = {InterviewPart.FUNCTIONAL: 'Functional', InterviewPart.TECHNICAL: 'Technical'}`
  - `RECOMMENDED: ClassVar[str] = '(Recommended)'`
  - `PROPOSED: ClassVar[str] = '(Proposed, from {source})'`
  - `FREE: ClassVar[str] = '0. Other: type your own answer'`
  - `PROPOSAL_NOTE: ClassVar[str] = 'A proposal counts as an answer only when you choose it.'`
  - `KEY_LINE: ClassVar[str] = 'Used for: harness.yaml key {key}. Not asked again by hscaffold init.'`
  - `ACTIONS: ClassVar[str] = 'Type a number, or "later", "not applicable" or "back".'`
- `def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`.
- `def lines(self, question: InterviewQuestion) -> List[str]` returns, in order:
  1. `<PART_WORDS[part]> <position> of <total>. <topic_id> <topic_title>.`
  2. `<text>`
  3. Per option, n counting from 1: `  <n>. <label>`, then ` (Proposed, from <proposed_from>)` when it is proposed, then ` (Recommended)` when it is recommended, then two spaces and `<description>` when it has one.
  4. `  ` + `FREE`.
  5. `PROPOSAL_NOTE`, when an option is proposed.
  6. `KEY_LINE`, formatted with `harness_key`, when there is one.
  7. `ACTIONS`.
- `def display(self, question: InterviewQuestion) -> None` writes each line of `lines(question)` with `self.console.write`.

For example: `Technical 2 of 2. TT-02 Git host.`, then `Which Git host will the project use?`, then `  1. GitHub (Recommended)`, `  2. GitLab`, `  3. Bitbucket`, `  0. Other: type your own answer`, `Used for: harness.yaml key git.host. Not asked again by hscaffold init.` and `Type a number, or "later", "not applicable" or "back".`

### <a id="k06"></a>K06: Tests of the read-only proposal scan of an existing project

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `tests/setup/interviews/proposals/test_proposal_scan.py`

**Done when:** `uv run pytest tests/setup/interviews/proposals -n 2` collects every test and fails only because the module under test does not exist yet; `uv run ruff check tests/setup/interviews/proposals` and `uv run ruff format --check tests/setup/interviews/proposals` pass.

**Brief:**

Write the tests, before the code, of `ProposalScan`, as pinned in the interface. They cover criterion 6 and [UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md):
- a folder with `pyproject.toml` gives the finding `languages` = `python` from `pyproject.toml` (UC-F11-07 criterion 1);
- a folder with no recognised file gives no finding;
- an empty folder, or one holding only `.git` and `harness.yaml`, holds no project, and one with any other file holds one;
- two markers of one key with different values both give a finding (a markers file written in `tmp_path`);
- the scan changes no file: the SHA-256 of every file of the folder, and the list of files, are the same before and after (UC-F11-07 criterion 5);
- a markers file that is unreadable, not YAML, or holds an invalid marker raises `SEInterviewMarkersUnreadable`;
- the shipped `proposal-markers.yaml` loads.

The specifications are [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md) and [UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), alternative 3a. Rules: follow the Tests section of AGENT.md, with real folders in `tmp_path`.

Interface (the tests and the code meet on it): It uses these models:
- `ScanFinding` (`hscaffold.models.interviews.findings.finding`), with `harness_key: str`, `value: str`, `source: str`;
- `ScanMarker` (`hscaffold.models.interviews.markers.marker`), with `file: str`, `harness_key: str`, `value: str`, whose YAML keys are `file`, `harness-key`, `value`.

It raises `SEInterviewMarkersUnreadable`, from `hscaffold.modules.setup.interviews.exceptions`, a subclass of `SEInterviewError(SEError)` with `EXIT_CODE` FAILURE.

`hscaffold.modules.setup.interviews.proposals.proposal_scan`: `class ProposalScan`.
- Constants:
  - `MARKERS_FILE: ClassVar[str] = 'proposal-markers.yaml'`: a file beside the module, `src/hscaffold/modules/setup/interviews/proposals/proposal-markers.yaml`.
  - `IGNORED: ClassVar[Tuple[str, ...]] = ('.git', 'harness.yaml')`.
- `def __init__(self, folder: Path, markers_path: Optional[Path] = None, logger: Optional[Logger] = None) -> None`: `markers_path` is the shipped `MARKERS_FILE` when `None`.
- `def markers(self) -> List[ScanMarker]`: reads the YAML mapping `markers:`, a list of `{file, harness-key, value}`, into `ScanMarker`s, in order. A file that cannot be read, is not YAML, has no `markers` list, or holds an invalid marker raises `SEInterviewMarkersUnreadable`, logged at ERROR first.
- `def holds_project(self) -> bool`: True when the folder holds any entry but those of `IGNORED`.
- `def findings(self) -> List[ScanFinding]`:
  - one finding per marker whose `file` exists as a file in the folder, with `source` set to the marker's `file`;
  - sorted by `harness_key`, then `value`;
  - two markers of one key with different values are both kept;
  - it opens and changes no file of the folder, and only checks that the files exist.

The shipped `proposal-markers.yaml` holds one marker: `file: pyproject.toml`, `harness-key: languages`, `value: python`.

### <a id="k07"></a>K07: Tests of the interview skill: its install and its contract over the four AI coding tools

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13), [K14](#k14), [K15](#k15), [K18](#k18), [K24](#k24), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `tests/setup/interviews/skills/test_skill_install.py`
- `tests/contracts/interview_skills/conftest.py`
- `tests/contracts/interview_skills/test_interview_skill.py`
- `src/hscaffold/modules/lifecycle/upgrades/upgrade_scope_render.py`

**Done when:** `uv run pytest tests/setup/interviews/skills -n 2` collects every test and fails only because `hscaffold.modules.setup.interviews.skills` does not exist yet. `uv run pytest tests/contracts/interview_skills -n 2 -k 'claude_code or codex'` collects, and its failures come only from the skill texts not written yet. `uv run ruff check` and `uv run ruff format --check` pass on both folders.

**Brief:**

Write the tests, before the code, of the `interview` skill, as pinned in the interface.

`tests/contracts/interview_skills/` covers criteria 1 and 8 for each of the four tools of the roadmap row (Claude Code, Codex, Gemini CLI, Cursor; not Antigravity). Parametrize with the ids `claude_code`, `codex`, `gemini` and `cursor`, and add a global-scope case for `claude_code` and `gemini`. For each case, a `HarnessConfig` lists that one tool at its scope. Then:
- the files `ScopeRender(...).render(config)` gives hold the interview skill at the paths of item 1;
- `Generation(...).generate(files)` lists those paths in the manifest;
- `Doctor(roots, engine_version, scope).diagnose()` reports the check of each path with `CheckStatus.OK`;
- the rendered text holds the texts of item 2.

Build the config the way `tests/contracts/ai_adapters/conftest.py` and `tests/lifecycle/` do, with `ScopeRoots(project=tmp_path / 'project', home=tmp_path / 'home')`.

`tests/setup/interviews/skills/test_skill_install.py` tests `InterviewSkillInstall` with Claude Code and Codex only, whose templates already exist, so that it does not wait for the Gemini CLI and Cursor tasks:
- `skill_files` keeps only the interview skill, of the given tool when one is given;
- `install` writes the missing skill files, which the manifest then lists with every other entry kept;
- a second `install` returns `[]` and leaves the bytes and the modification times unchanged;
- an installed skill edited by hand is not rewritten.

The specifications are:
- [🔌 I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [📌 REQ-T05-06](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)
- [📌 REQ-T07-01](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)
- [📝 UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)
- [📏 BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)
- [📜 D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md)

Rules: follow the Tests section of AGENT.md, with real files and no mocks.

Interface (the tests and the code meet on it): 1. Each adapter's `interview` skill is a managed file of kind skill (`FileKind.SKILL`, `ManagedFileKind.SKILL`) whose template id ends with `interview`:
   - Claude Code (`ClaudeCodeAdapter`, already in `SKILL_NAMES`):
     - template `claude-code/skills/interview`, file `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`;
     - path `.claude/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.
   - Codex (`CodexAdapter`, already in `SKILL_NAMES`):
     - template `codex-skill-interview`, file `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`;
     - path `.agents/skills/interview/SKILL.md` at the project scope.
   - Gemini CLI (`GeminiAdapter`):
     - a new `TEMPLATES` row `(FileKind.SKILL, 'interview', 'gemini-skill-interview', False)`, right after `gemini-skill-hscaffold`;
     - its entry in `templates/templates.yaml`: `id: gemini-skill-interview`, `version: '1'`, `kind: skill`, `name: interview`, `file: skills/interview/SKILL.md`, `repository-only: false`, `scopes: [project, global]`;
     - the file `templates/skills/interview/SKILL.md`;
     - path `.gemini/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.
   - Cursor (`CursorAdapter`):
     - new `TEMPLATES` rows `(FileKind.SKILL, 'cursor-interview', 'cursor-skill-interview', False)` and `(FileKind.SKILL, 'grok-interview', 'grok-skill-interview', False)`, right after `grok-skill-hscaffold`;
     - `PATHS` `.cursor/skills/interview/SKILL.md` and `.grok/skills/interview/SKILL.md`;
     - their `templates/templates.yaml` entries: `file: cursor/skills/interview/SKILL.md` and `file: grok/skills/interview/SKILL.md`, `scopes: [project]`, `repository-only: false`;
     - the files `templates/cursor/skills/interview/SKILL.md` and `templates/grok/skills/interview/SKILL.md`;
     - the project scope only.
2. Every rendered interview skill opens with a front matter holding `name: interview` and a `description:`. Its body holds each of these texts: `docs/INTERVIEW.md`, `one question at a time`, `(Recommended)`, `(Proposed)`, `not applicable`, `Only the person answers`. The Claude Code skill also names the `AskUserQuestion` tool. A template may use `{{ project.name }}`.
3. `hscaffold.modules.setup.interviews.skills.skill_install`: `class InterviewSkillInstall`.
   - `SKILL_NAME: ClassVar[str] = 'interview'`.
   - `def __init__(self, roots: ScopeRoots, engine_version: str, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`. Its types are `ScopeRoots` (`hscaffold.models.lifecycle.roots.roots`, with `of(scope) -> Path`) and `Toolset` (`hscaffold.modules.lifecycle.toolsets.toolset`, with `scopes(config, chosen)` and `adapters(config, scope, chosen)`).
   - `def skill_files(self, config: HarnessConfig, scope: AiToolScope, tool: Optional[AiToolId] = None) -> List[Tuple[ManagedFile, bytes]]`: renders the scope with `ScopeRender(roots.of(scope), scope, toolset).render(config)`, and keeps the files of kind `ManagedFileKind.SKILL` whose `template` ends with `interview`. When `tool` is given it keeps only that tool's files. The files are sorted by path, and nothing is written.
   - `def install(self, config: HarnessConfig, tool: Optional[AiToolId] = None) -> List[str]`:
     - for each scope of `toolset.scopes(config, None)`, writes with `Generation(roots.of(scope), scope, engine_version).generate(batch)` only the interview skill files whose target file does not exist yet, so that the manifest of the scope lists them and keeps its other entries;
     - returns the relative paths written, sorted;
     - a second run returns `[]` and rewrites nothing;
     - an installed skill that is out of date, or was edited by hand, is left as it is: `hscaffold upgrade` updates it;
     - the errors of `ScopeRender` and `Generation` propagate.
4. The contract, in `tests/contracts/interview_skills/`, is parametrized with the ids `claude_code`, `codex`, `gemini` and `cursor`, plus global-scope cases for `claude_code` and `gemini`:
   - the rendered files hold the skill at the item 1 paths;
   - `Generation` lists the skill in the manifest;
   - `Doctor(roots, engine_version, scope).diagnose()` reports the skill's check with `CheckStatus.OK`;
   - the text holds the item 2 texts.

### <a id="k08"></a>K08: Update the Gemini CLI and Cursor adapter tests for the interview skill

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/adapters/ai/gemini/gemini/test_gemini_files.py`
- `tests/adapters/ai/gemini/templates/test_template_catalog.py`
- `tests/adapters/ai/cursor/cursor/test_cursor_files.py`
- `tests/adapters/ai/cursor/templates/test_templates_catalog.py`
- `tests/adapters/ai/cursor/templates/test_templates_rendering.py`

**Done when:** `uv run pytest tests/adapters/ai/gemini tests/adapters/ai/cursor -n 2` fails only on the new interview expectations, and every other test still passes; `uv run ruff check` and `uv run ruff format --check` pass on the five files.

**Brief:**

Update the existing tests of the Gemini CLI and Cursor adapters so that they expect the new `interview` skill of item 1 of the interface, before the code changes. Change the tests themselves:
- in `test_gemini_files.py`, add the `FileSpec` of the interview skill at the project and global scopes;
- in `test_template_catalog.py` (Gemini CLI), add the `gemini-skill-interview` entry and its front matter `name: interview`;
- in `test_cursor_files.py`, add the two Cursor skills;
- in `test_templates_catalog.py` (Cursor), add the two template ids and their files;
- in `test_templates_rendering.py`, add `cursor-skill-interview` and `grok-skill-interview` to the rendered-skill parametrization.

Keep every other expectation as it is.

The specifications are [I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) (a FileSpec of kind `skill` installs the skill), [REQ-T05-06](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md) and [UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md). These files are outside the roadmap row's areas. They are listed here because the adapters' own tests must follow the new rows, an assumption of the plan.

Interface (the tests and the code meet on it): 1. Each adapter's `interview` skill is a managed file of kind skill (`FileKind.SKILL`, `ManagedFileKind.SKILL`) whose template id ends with `interview`:
   - Claude Code (`ClaudeCodeAdapter`, already in `SKILL_NAMES`):
     - template `claude-code/skills/interview`, file `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`;
     - path `.claude/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.
   - Codex (`CodexAdapter`, already in `SKILL_NAMES`):
     - template `codex-skill-interview`, file `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`;
     - path `.agents/skills/interview/SKILL.md` at the project scope.
   - Gemini CLI (`GeminiAdapter`):
     - a new `TEMPLATES` row `(FileKind.SKILL, 'interview', 'gemini-skill-interview', False)`, right after `gemini-skill-hscaffold`;
     - its entry in `templates/templates.yaml`: `id: gemini-skill-interview`, `version: '1'`, `kind: skill`, `name: interview`, `file: skills/interview/SKILL.md`, `repository-only: false`, `scopes: [project, global]`;
     - the file `templates/skills/interview/SKILL.md`;
     - path `.gemini/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.
   - Cursor (`CursorAdapter`):
     - new `TEMPLATES` rows `(FileKind.SKILL, 'cursor-interview', 'cursor-skill-interview', False)` and `(FileKind.SKILL, 'grok-interview', 'grok-skill-interview', False)`, right after `grok-skill-hscaffold`;
     - `PATHS` `.cursor/skills/interview/SKILL.md` and `.grok/skills/interview/SKILL.md`;
     - their `templates/templates.yaml` entries: `file: cursor/skills/interview/SKILL.md` and `file: grok/skills/interview/SKILL.md`, `scopes: [project]`, `repository-only: false`;
     - the files `templates/cursor/skills/interview/SKILL.md` and `templates/grok/skills/interview/SKILL.md`;
     - the project scope only.
2. Every rendered interview skill opens with a front matter holding `name: interview` and a `description:`. Its body holds each of these texts: `docs/INTERVIEW.md`, `one question at a time`, `(Recommended)`, `(Proposed)`, `not applicable`, `Only the person answers`. The Claude Code skill also names the `AskUserQuestion` tool. A template may use `{{ project.name }}`.
3. `hscaffold.modules.setup.interviews.skills.skill_install`: `class InterviewSkillInstall`.
   - `SKILL_NAME: ClassVar[str] = 'interview'`.
   - `def __init__(self, roots: ScopeRoots, engine_version: str, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.
   - `def skill_files(self, config: HarnessConfig, scope: AiToolScope, tool: Optional[AiToolId] = None) -> List[Tuple[ManagedFile, bytes]]`: renders the scope with `ScopeRender(roots.of(scope), scope, toolset).render(config)`, and keeps the files of kind `ManagedFileKind.SKILL` whose `template` ends with `interview`. When `tool` is given it keeps only that tool's files. The files are sorted by path, and nothing is written.
   - `def install(self, config: HarnessConfig, tool: Optional[AiToolId] = None) -> List[str]`:
     - for each scope of `toolset.scopes(config, None)`, writes with `Generation(roots.of(scope), scope, engine_version).generate(batch)` only the interview skill files whose target file does not exist yet, so that the manifest of the scope lists them and keeps its other entries;
     - returns the relative paths written, sorted;
     - a second run returns `[]` and rewrites nothing;
     - an installed skill that is out of date, or was edited by hand, is left as it is;
     - the errors of `ScopeRender` and `Generation` propagate.
4. The contract, in `tests/contracts/interview_skills/`, is parametrized with the ids `claude_code`, `codex`, `gemini` and `cursor`, plus global-scope cases for `claude_code` and `gemini`:
   - the rendered files hold the skill at the item 1 paths;
   - `Generation` lists the skill in the manifest;
   - `Doctor(roots, engine_version, scope).diagnose()` reports the skill's check with `CheckStatus.OK`;
   - the text holds the item 2 texts.

### <a id="k09"></a>K09: Tests of the interview start flow and of the hscaffold interview command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21), [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/setup/interviews/interview/conftest.py`
- `tests/setup/interviews/interview/test_interview_start.py`
- `tests/setup/interviews/interview/test_interview_existing_project.py`
- `tests/setup/commands/test_interview.py`
- `tests/commands/test_hscaffold.py`

**Done when:** `uv run pytest tests/setup/interviews/interview tests/setup/commands -n 2` collects every test and fails only because `Interview` and `InterviewCommand` (or, before its sibling task is integrated, `tests.setup.interviews.sample_source`) do not exist yet; `uv run pytest tests/commands -n 2` fails only on the new `interview` expectation; `uv run ruff check` and `uv run ruff format --check` pass on the five files.

**Brief:**

Write the tests, before the code, of the `Interview` flow and of `InterviewCommand`, as pinned in the interface. Use `tests.setup.interviews.sample_source.SampleQuestionSource`, item 3 of the interface: another test task of this same wave writes that file, so import it by that path and do not write it yourself. For an interactive console, use the TTY stand-in of `tests/lifecycle/tty.py`, e.g. `TerminalConsole(probe=ModeProbe(stdin=<tty stand-in>, stdout=io.StringIO(), plain=True))`. Write `harness.yaml` with `HarnessConfigFile().write`, listing `claude-code` at the project scope, as `tests/lifecycle/` does.

`test_interview_start.py` (TestInterviewStart) covers:
- criterion 7: a non-interactive console raises `SETerminalNonInteractiveError`, and the folder is left byte for byte as it was;
- with `harness.yaml` and the sample source: the Claude Code interview skill is written and listed in the manifest, `docs/INTERVIEW.md` is created with every sample topic `pending` and the header of the config, and `interview()` returns `ExitCode.SUCCESS`;
- a second run writes no skill file, keeps `INTERVIEW.md` byte for byte, and prints `RECORD_KEPT`;
- `ai-tools` empty, or a `--tool` not among them, raises `SEInterviewToolMissing`;
- with no `harness.yaml`: `NO_CONFIG` is printed, no skill is written, and the record is created;
- with no source: `NO_CATALOGUE` is printed and the record lists no topic.

`test_interview_existing_project.py` (TestInterviewExistingProject) covers criterion 6 and UC-F11-07:
- a folder with `pyproject.toml` prints `languages: python (Proposed, from pyproject.toml)`, and the record holds `TT-01.1` as `proposed` by `scan` from `pyproject.toml`, under Proposals to confirm and not under Decisions;
- every file that existed before is unchanged (SHA-256);
- a folder holding only `README.md` prints `NOTHING_FOUND`.

`tests/setup/commands/test_interview.py` (TestInterviewCommand) covers:
- criterion 7 end to end: the console script `hscaffold interview`, run as a child process with `stdin=subprocess.DEVNULL` in `tmp_path`, exits with code 2, creates no `docs/INTERVIEW.md` and no `.claude`, and asks nothing;
- `hscaffold --help` lists `interview`, and `hscaffold interview --help` lists `--tool`.

See `tests/commands/test_console_script.py` and `tests/lifecycle/commands/` for how they run the command. In `tests/commands/test_hscaffold.py`, add `interview` only where the test lists the sub-commands, and change nothing else.

The specifications are:
- [📝 UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)
- [📝 UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md)
- [📏 BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)
- [📌 REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)
- [🗃️ E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)
- [📜 D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md)

Rules: follow the Tests section of AGENT.md, with real files and no mocks.

Interface (the tests and the code meet on it): 1. `hscaffold.modules.setup.interviews.interview`: `class Interview`.
   - Constants:
     - `CONFIG_FILE: ClassVar[str] = 'harness.yaml'`
     - `PROPOSED_BY: ClassVar[str] = 'scan'`
     - `NO_CATALOGUE_VERSION: ClassVar[str] = 'none'`
     - `NO_TOOL: ClassVar[str] = 'none'`
     - `NON_INTERACTIVE: ClassVar[str] = 'The interview needs a person: run hscaffold interview in a terminal.'`
     - `NO_CONFIG: ClassVar[str] = 'No harness.yaml: run hscaffold init, then hscaffold upgrade, to install the interview skill.'`
     - `NO_CATALOGUE: ClassVar[str] = 'The question catalogue is not shipped yet, so the record lists no topic.'`
     - `RECORD_KEPT: ClassVar[str] = '{path} already exists and is kept as it is.'`
     - `RECORD_CREATED: ClassVar[str] = 'Created {path}.'`
     - `SKILL_WRITTEN: ClassVar[str] = 'Wrote {path}.'`
     - `NOTHING_FOUND: ClassVar[str] = 'The scan found nothing it recognises.'`
     - `PROPOSAL: ClassVar[str] = '{key}: {value} (Proposed, from {source})'`
     - `NEXT_STEP: ClassVar[str] = 'Next: start the interview skill in {tool}.'`
   - `def __init__(self, roots: ScopeRoots, engine_version: str, tool: Optional[AiToolId] = None, source: Optional[QuestionSource] = None, today: Optional[date] = None, toolset: Optional[Toolset] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`. The defaults are `date.today()`, a new `Toolset()` and a new `TerminalConsole()`.
   - `def interview(self) -> ExitCode` does, in order:
     1. When `self.console.probe.is_interactive()` is False, it logs at ERROR and raises `SETerminalNonInteractiveError` (`hscaffold.terminal.exceptions`, `EXIT_CODE` USAGE) with `NON_INTERACTIVE`. Nothing is read or written.
     2. `config` is `HarnessConfigFile().load(roots.project / CONFIG_FILE)` when that file exists, else None.
     3. `ProposalScan(roots.project)` gives `findings()` and `holds_project()`, before anything is written.
     4. With a config:
        - an empty `config.ai_tools`, or a `tool` not among the `id`s of `config.ai_tools`, raises `SEInterviewToolMissing`, whose message names the values of `AiToolId`;
        - otherwise `InterviewSkillInstall(roots, engine_version, toolset).install(config, tool)` runs, and one `SKILL_WRITTEN` line is printed per path.

        Without a config, the `NO_CONFIG` line is printed and no skill is written.
     5. The record is at `roots.project / InterviewRecordFile.RECORD_PATH` (`docs/INTERVIEW.md`).
        - When it exists, the `RECORD_KEPT` line is printed and the file is untouched.
        - Otherwise the record is built with `AnswerRecorder().begin(...)`:
          - `project_name`: `config.project.name`, else `roots.project.name`;
          - `catalogue_version`: `source.catalogue_version()`, else `NO_CATALOGUE_VERSION`;
          - `ai_tool`: `tool.value`, else the first `config.ai_tools` id value, else `NO_TOOL`;
          - `started`: `today`;
          - `topics`: `source.topics()`, else `[]`.
        - Each finding is then proposed on every source question with the same `harness_key`, with `propose(record, question, finding.value, PROPOSED_BY, finding.source, today)`.
        - The record is written with `InterviewRecordFile().write`, and the `RECORD_CREATED` line is printed. Without a source, the `NO_CATALOGUE` line is printed too.
     6. One `PROPOSAL` line is printed per finding. When `holds_project()` is True and there is no finding, the `NOTHING_FOUND` line is printed.
     7. With a config, one `NEXT_STEP` line is printed per tool interviewed, with its id value.
     8. It returns `ExitCode.SUCCESS`.

     Lines are printed through `console.line` or `console.write`. Tests look for these texts as substrings of the output.

   It relies on:
   - `hscaffold.modules.setup.interviews.sources.source.QuestionSource` (Protocol: `catalogue_version() -> str`, `topics() -> List[InterviewTopic]`, `questions(topic_id) -> List[InterviewQuestion]`);
   - `hscaffold.modules.setup.interviews.answers.answer_recorder.AnswerRecorder` (`begin`, `propose`);
   - `hscaffold.modules.setup.interviews.records.record_file.InterviewRecordFile` (`RECORD_PATH`, `write`);
   - `hscaffold.modules.setup.interviews.proposals.proposal_scan.ProposalScan` (`findings() -> List[ScanFinding]`, `holds_project() -> bool`);
   - `hscaffold.modules.setup.interviews.skills.skill_install.InterviewSkillInstall` (`install(config, tool) -> List[str]`);
   - `hscaffold.modules.setup.interviews.exceptions.SEInterviewToolMissing` (`EXIT_CODE` USAGE);
   - `hscaffold.config.harness_config_file.HarnessConfigFile` (`load(path) -> HarnessConfig`);
   - `ScopeRoots` (`project`, `home`, `of(scope)`).
2. `hscaffold.commands.interviews.interview`: `class InterviewCommand(LifecycleCommand)` (`hscaffold.commands.lifecycle.LifecycleCommand`, with `_roots()` and `_leave(ctx, code)`).
   - Constants:
     - `NAME: ClassVar[str] = 'interview'`
     - `HELP: ClassVar[str] = 'Start the requirements interview: install its skill, create INTERVIEW.md and propose what the folder shows.'`
     - `TOOL_HELP: ClassVar[str] = 'AI coding tool to interview with, one of the ai-tools of harness.yaml. Every one when omitted.'`
   - `def __init__(self, version: Optional[PackageVersion] = None, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.
   - `def callback(self) -> Callable[..., None]` returns `self.interview`.
   - `def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option('--tool', help=InterviewCommand.TOOL_HELP)] = None) -> None` calls `Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).interview()`, then `self._leave(ctx, code)`. It holds no branch.
   - `HscaffoldCommand.application()` (`src/hscaffold/commands/hscaffold.py`) registers it with `InterviewCommand(version=self.version).register(app)`, after doctor.
   - `SETerminalNonInteractiveError` reaches `ErrorReport.guard`, which exits with code 2.
3. The test helper `tests/setup/interviews/sample_source.py`, written by a sibling test task of the same wave: `class SampleQuestionSource`, which satisfies `QuestionSource`.
   - `catalogue_version()` returns `'1'`.
   - Its topics: `FT-01` 'Product vision' (functional), `TT-01` 'Languages' (technical), `TT-02` 'Git host' (technical).
   - Its questions:
     - `FT-01.1` 'What does the product do?': no option, position 1 of 1.
     - `TT-01.1` 'Which languages will the project use?': options `python` 'Python' (recommended) and `typescript` 'TypeScript'; harness_key `languages`; position 1 of 2.
     - `TT-02.1` 'Which Git host will the project use?': options `github` 'GitHub' (recommended), `gitlab` 'GitLab' and `bitbucket` 'Bitbucket'; harness_key `git.host`; position 2 of 2.

### <a id="k10"></a>K10: Models of the interview record: answers, topics and records

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K16](#k16), [K19](#k19), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/interviews/__init__.py`
- `src/hscaffold/models/interviews/answers/__init__.py`
- `src/hscaffold/models/interviews/answers/enums.py`
- `src/hscaffold/models/interviews/answers/answer.py`
- `src/hscaffold/models/interviews/answers/exceptions/__init__.py`
- `src/hscaffold/models/interviews/answers/exceptions/interview_answer_exceptions.py`
- `src/hscaffold/models/interviews/topics/__init__.py`
- `src/hscaffold/models/interviews/topics/enums.py`
- `src/hscaffold/models/interviews/topics/topic.py`
- `src/hscaffold/models/interviews/topics/exceptions/__init__.py`
- `src/hscaffold/models/interviews/topics/exceptions/interview_topic_exceptions.py`
- `src/hscaffold/models/interviews/records/__init__.py`
- `src/hscaffold/models/interviews/records/enums.py`
- `src/hscaffold/models/interviews/records/record.py`
- `src/hscaffold/models/interviews/records/exceptions/__init__.py`
- `src/hscaffold/models/interviews/records/exceptions/interview_record_exceptions.py`

**Done when:** `uv run pytest tests/models/interviews/answers tests/models/interviews/topics tests/models/interviews/records -n 2` passes; `uv run ruff check src/hscaffold/models/interviews`, `uv run ruff format --check src/hscaffold/models/interviews` and `uv run mypy src` pass; `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Create the package `hscaffold.models.interviews` with the models of the interview record, exactly as pinned in the interface, so that the tests of K01 pass.

They apply:
- [🗃️ E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)
- [🗃️ E-F11-04](docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md)
- [📏 BR-F11-01](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md): no open or not-applicable topic without its reason;
- [📏 BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md): no answer without its author.

Follow `AGENT.md` (its Harness-Scaffold section first) and D37:
- models import only `hscaffold.models` and `hscaffold.exceptions`, and never log;
- no `@classmethod`;
- one class per file, the enums in `enums.py` sorted with `@unique`, and the exceptions grouped with their base first and re-exported in a sorted `__all__`;
- Google docstrings with `Attributes:` listing every field and constant;
- one sentence per message line, `Invalid <field>: {value!r}.` then `Must be ...`.

Copy the model shape from `src/hscaffold/models/lifecycle/changes/` and the alias configuration from `src/hscaffold/models/managed/manifests/manifest.py`. You own `src/hscaffold/models/interviews/__init__.py`. Other tasks add sibling folders.

Interface (the tests and the code meet on it): Package `hscaffold.models.interviews` (`src/hscaffold/models/interviews/`).

Shared rules for every model:
- Pydantic v2 `BaseModel`; never logs; no `@classmethod`.
- `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`, as `hscaffold.models.managed.manifests.manifest.Manifest` declares it. Python builds the models by field name, and files use the kebab-case aliases.
- Every field has `Field(description=...)` and a `validate_<field>` `@field_validator(mode='before')` that raises its own exception.
- Strings are stripped and an empty one is refused. `None` becomes the default when the field has one. `bool` is refused where a number is expected.
- Exceptions use the constructor of `hscaffold.exceptions.SEInvalidModelException`.

1. `hscaffold.models.interviews.answers.enums`: `@unique class AnswerState(StrEnum)` with `ANSWERED = 'answered'`, `NOT_APPLICABLE = 'not-applicable'`, `OPEN = 'open'`, `PROPOSED = 'proposed'`.
2. `hscaffold.models.interviews.answers.answer`: `class InterviewAnswer(BaseModel)`. Fields in this order:
   - `id: str`: `<topic id>.<n>`, where n is a positive integer and there is no whitespace, e.g. `TT-02.1`. Otherwise `SEInterviewAnswerInvalidId`.
   - `question: str`
   - `answer: Optional[str] = None`
   - `option: Optional[str] = None`: an option id, or `free`.
   - `state: AnswerState`
   - `given_by: Optional[str] = None`
   - `proposed_by: Optional[str] = None`: `agent`, `scan` or a pack id.
   - `source: Optional[str] = None`: a file, optionally followed by `:<line>`.
   - `on: date`: a `date` or an ISO 8601 date string. A `datetime` is refused.
   - `harness_key: Optional[str] = None`: no whitespace.
   - `reason: Optional[str] = None`

   `@property def topic_id(self) -> str` gives the id before its last `.`.

   `@model_validator(mode='after')` refuses:
   - `answered` with no `answer`: `SEInterviewAnswerNoText`;
   - `answered` with no `given_by`: `SEInterviewAnswerNoAuthor`;
   - `proposed` with no `answer`: `SEInterviewAnswerNoText`;
   - `proposed` with no `proposed_by`: `SEInterviewAnswerNoSource`;
   - `open` or `not-applicable` with no `reason`: `SEInterviewAnswerNoReason`.

   Exceptions are in `hscaffold.models.interviews.answers.exceptions`, file `interview_answer_exceptions.py`, re-exported by its `__init__.py` in a sorted `__all__`. `SEInvalidInterviewAnswerException(SEInvalidModelException)` comes first, then its subclasses, sorted by name: `SEInterviewAnswerInvalidAnswer`, `SEInterviewAnswerInvalidGivenBy`, `SEInterviewAnswerInvalidHarnessKey`, `SEInterviewAnswerInvalidId`, `SEInterviewAnswerInvalidOn`, `SEInterviewAnswerInvalidOption`, `SEInterviewAnswerInvalidProposedBy`, `SEInterviewAnswerInvalidQuestion`, `SEInterviewAnswerInvalidReason`, `SEInterviewAnswerInvalidSource`, `SEInterviewAnswerInvalidState`, `SEInterviewAnswerNoAuthor`, `SEInterviewAnswerNoReason`, `SEInterviewAnswerNoSource`, `SEInterviewAnswerNoText`.
3. `hscaffold.models.interviews.topics.enums`, in this order:
   - `@unique class InterviewPart(StrEnum)` with `FUNCTIONAL = 'functional'`, `TECHNICAL = 'technical'`;
   - `@unique class TopicState(StrEnum)` with `ANSWERED = 'answered'`, `IN_PROGRESS = 'in-progress'`, `NOT_APPLICABLE = 'not-applicable'`, `OPEN = 'open'`, `PENDING = 'pending'`, `TO_REVIEW = 'to-review'`.
4. `hscaffold.models.interviews.topics.topic`: `class InterviewTopic(BaseModel)`. Fields:
   - `id: str`: no whitespace and no `.`, e.g. `TT-02`.
   - `title: str`
   - `part: InterviewPart`
   - `state: TopicState = TopicState.PENDING`
   - `reason: Optional[str] = None`
   - `answers: List[InterviewAnswer] = []`

   `@model_validator(mode='after')` refuses:
   - `open` or `not-applicable` with no reason: `SEInterviewTopicNoReason`;
   - an answer whose `topic_id` is not `id`: `SEInterviewTopicForeignAnswer`;
   - two answers with one id: `SEInterviewTopicDuplicateAnswer`.

   Exceptions are in `hscaffold.models.interviews.topics.exceptions`, file `interview_topic_exceptions.py`. `SEInvalidInterviewTopicException(SEInvalidModelException)` comes first, then, sorted: `SEInterviewTopicDuplicateAnswer`, `SEInterviewTopicForeignAnswer`, `SEInterviewTopicInvalidAnswers`, `SEInterviewTopicInvalidId`, `SEInterviewTopicInvalidPart`, `SEInterviewTopicInvalidReason`, `SEInterviewTopicInvalidState`, `SEInterviewTopicInvalidTitle`, `SEInterviewTopicNoReason`.
5. `hscaffold.models.interviews.records.enums`: `@unique class RecordStatus(StrEnum)` with `CONFIRMED = 'confirmed'`, `DRAFT = 'draft'`, `IN_REVIEW = 'in-review'`.
6. `hscaffold.models.interviews.records.record`: `class InterviewRecord(BaseModel)`. Fields:
   - `project_name: str`
   - `status: RecordStatus = RecordStatus.DRAFT`
   - `catalogue_version: str`: an int (never a bool) becomes its string.
   - `started: date`
   - `ai_tool: str`
   - `topics: List[InterviewTopic] = []`

   `@model_validator(mode='after')` refuses a duplicate topic id with `SEInterviewRecordDuplicateTopic`.

   Public members:
   - `@property decisions -> List[InterviewTopic]`: the `answered` topics, sorted by id;
   - `@property proposals -> List[InterviewAnswer]`: every `proposed` answer, in topic order;
   - `@property open_topics -> List[InterviewTopic]`: sorted by id;
   - `@property not_applicable_topics -> List[InterviewTopic]`: sorted by id;
   - `def topic(self, topic_id: str) -> Optional[InterviewTopic]`.

   Exceptions are in `hscaffold.models.interviews.records.exceptions`, file `interview_record_exceptions.py`. `SEInvalidInterviewRecordException(SEInvalidModelException)` comes first, then, sorted: `SEInterviewRecordDuplicateTopic`, `SEInterviewRecordInvalidAiTool`, `SEInterviewRecordInvalidCatalogueVersion`, `SEInterviewRecordInvalidProjectName`, `SEInterviewRecordInvalidStarted`, `SEInterviewRecordInvalidStatus`, `SEInterviewRecordInvalidTopics`.

### <a id="k11"></a>K11: Models of the scan findings and markers

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K17](#k17), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/interviews/findings/__init__.py`
- `src/hscaffold/models/interviews/findings/finding.py`
- `src/hscaffold/models/interviews/findings/exceptions/__init__.py`
- `src/hscaffold/models/interviews/findings/exceptions/scan_finding_exceptions.py`
- `src/hscaffold/models/interviews/markers/__init__.py`
- `src/hscaffold/models/interviews/markers/marker.py`
- `src/hscaffold/models/interviews/markers/exceptions/__init__.py`
- `src/hscaffold/models/interviews/markers/exceptions/scan_marker_exceptions.py`

**Done when:** `uv run pytest tests/models/interviews/findings tests/models/interviews/markers -n 2` passes; `uv run ruff check`, `uv run ruff format --check` and `uv run mypy src` pass; `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Create `ScanFinding` and `ScanMarker` in `src/hscaffold/models/interviews/`, exactly as pinned in the interface, so that the tests of K03 pass. They carry what the read-only scan of an existing project proposes, with its source ([UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md), [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).

Follow `AGENT.md` (its Harness-Scaffold section first) and D37:
- models import only `hscaffold.models` and `hscaffold.exceptions`, and never log;
- no `@classmethod`;
- the exceptions are grouped with their base first and re-exported in a sorted `__all__`;
- Google docstrings.

Copy the shape from `src/hscaffold/models/lifecycle/changes/`. `src/hscaffold/models/interviews/__init__.py` belongs to K10: do not create it. When your tests cannot import without it, report it in `blocked_by`.

Interface (the tests and the code meet on it): These models follow the shared model rules of `hscaffold.models.interviews`:
- Pydantic v2; never logs; no `@classmethod`.
- `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`, as `Manifest` declares it.
- Every field has a `Field(description=...)` and a `validate_<field>` `@field_validator(mode='before')` raising its own exception.
- Strings are stripped, and empty ones are refused.

1. `hscaffold.models.interviews.findings.finding`: `class ScanFinding(BaseModel)`. Fields:
   - `harness_key: str`: no whitespace, e.g. `languages`.
   - `value: str`: e.g. `python`.
   - `source: str`: a relative path with `/` separators, optionally followed by `:<line>`, e.g. `pyproject.toml`.

   Exceptions are in `hscaffold.models.interviews.findings.exceptions`, file `scan_finding_exceptions.py`, re-exported in a sorted `__all__`. `SEInvalidScanFindingException(SEInvalidModelException)` comes first, then, sorted: `SEScanFindingInvalidHarnessKey`, `SEScanFindingInvalidSource`, `SEScanFindingInvalidValue`.
2. `hscaffold.models.interviews.markers.marker`: `class ScanMarker(BaseModel)`. Fields:
   - `file: str`: a relative path with `/` separators; absolute, or holding a `..` part, is refused with `SEScanMarkerInvalidFile`.
   - `harness_key: str`: no whitespace.
   - `value: str`

   Exceptions are in `hscaffold.models.interviews.markers.exceptions`, file `scan_marker_exceptions.py`. `SEInvalidScanMarkerException(SEInvalidModelException)` comes first, then, sorted: `SEScanMarkerInvalidFile`, `SEScanMarkerInvalidHarnessKey`, `SEScanMarkerInvalidValue`.

### <a id="k12"></a>K12: The interview module package and its error family

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/interviews/__init__.py`
- `src/hscaffold/modules/setup/interviews/exceptions/__init__.py`
- `src/hscaffold/modules/setup/interviews/exceptions/interview_errors.py`

**Done when:** `uv run pytest tests/setup/interviews/exceptions -n 2` passes; `uv run ruff check src/hscaffold/modules/setup/interviews`, `uv run ruff format --check` on the three files and `uv run mypy src` pass; `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Create the package `hscaffold.modules.setup.interviews` and its error family `SEInterviewError`, with only item 1 of the interface, so that `tests/setup/interviews/exceptions/test_interview_errors.py` (K04) passes. Items 2 to 5 of the interface are built by K19 and are given here only so that you see how the errors are used.

Copy the shape of `src/hscaffold/modules/lifecycle/exceptions/lifecycle_errors.py`: one family per file, the base first, an `EXIT_CODE` per class, the docstrings `Raised when ...`, and a sorted `__all__`. Only `hscaffold/exceptions/base_exceptions.py` defines roots.

The errors serve:
- [📝 UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), error flows 1 and 6: no tool, and a record that cannot be created;
- [📏 BR-F11-01](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md): a reason is required;
- [📏 BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md): the options offered.

Rules: AGENT.md, its Harness-Scaffold section first.

Interface (the tests and the code meet on it): The models come from `hscaffold.models.interviews`:
- `answers.answer.InterviewAnswer`, with `id`, `question`, `answer`, `option`, `state`, `given_by`, `proposed_by`, `source`, `on`, `harness_key`, `reason` and the property `topic_id`;
- `answers.enums.AnswerState`: answered, not-applicable, open, proposed;
- `topics.topic.InterviewTopic`, with `id`, `title`, `part`, `state`, `reason`, `answers`;
- `topics.enums.InterviewPart`: functional, technical;
- `topics.enums.TopicState`: answered, in-progress, not-applicable, open, pending, to-review;
- `records.record.InterviewRecord`, with `project_name`, `status`, `catalogue_version`, `started`, `ai_tool`, `topics`, the properties `decisions`, `proposals`, `open_topics`, `not_applicable_topics`, and `topic(topic_id)`;
- `records.enums.RecordStatus`: confirmed, draft, in-review;
- `questions.question.InterviewQuestion`, with `id`, `topic_id`, `topic_title`, `part`, `position`, `total`, `text`, `options`, `harness_key`;
- `questions.options.option.QuestionOption`, with `id`, `label`, `description`, `recommended`, `proposed_from`.

1. `hscaffold.modules.setup.interviews.exceptions`, file `interview_errors.py`, re-exported in a sorted `__all__`. `class SEInterviewError(SEError)` has `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`. Its subclasses, sorted by name, each with its own `EXIT_CODE`:
   - `SEInterviewMarkersUnreadable`, FAILURE: the markers catalogue of the scan cannot be read or is invalid;
   - `SEInterviewOptionUnknown`, USAGE;
   - `SEInterviewReasonMissing`, USAGE: a topic left open or not applicable with no reason;
   - `SEInterviewRecordUnwritable`, FAILURE;
   - `SEInterviewToolMissing`, USAGE: no AI coding tool to interview with;
   - `SEInterviewTopicUnknown`, USAGE.

   Their constructor is that of `hscaffold.modules.lifecycle.exceptions.SELifecycleError`.
2. `hscaffold.modules.setup.interviews.sources.source`: `class QuestionSource(Protocol)` with:
   - `def catalogue_version(self) -> str`;
   - `def topics(self) -> List[InterviewTopic]`: every topic, functional first, each `pending` with no answer;
   - `def questions(self, topic_id: str) -> List[InterviewQuestion]`: the topic's questions, in order.
3. `hscaffold.modules.setup.interviews.answers.answer_recorder`: `class AnswerRecorder`, with `FREE_OPTION: ClassVar[str] = 'free'` and `def __init__(self, logger: Optional[Logger] = None) -> None`. Its methods:
   - `def begin(self, project_name: str, catalogue_version: str, ai_tool: str, started: date, topics: Sequence[InterviewTopic]) -> InterviewRecord`: status `draft`, and every topic copied in order as `pending`, with no answer and no reason.
   - `def choose(self, record: InterviewRecord, question: InterviewQuestion, option_id: str, person: str, on: date) -> InterviewRecord`: the answer is `answered`, with `answer` set to the option's label, `option` to its id, `given_by` to the person, `source` to the option's `proposed_from` (a confirmed proposal keeps its source), and `proposed_by` None. An id the question does not offer raises `SEInterviewOptionUnknown`.
   - `def type_answer(self, record: InterviewRecord, question: InterviewQuestion, text: str, person: str, on: date) -> InterviewRecord`: the answer is `answered`, with `option` set to `free` and the text stripped. For a blank text, the model's own exception propagates.
   - `def propose(self, record: InterviewRecord, question: InterviewQuestion, answer: str, proposed_by: str, source: Optional[str], on: date) -> InterviewRecord`: the answer is `proposed`, with `given_by` None.
   - `def leave_open(self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date) -> InterviewRecord`: the answer is `open`, with its reason and `given_by` set to the person.
   - `def not_applicable(self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date) -> InterviewRecord`: the same, as `not-applicable`.

   Rules for every method:
   - A blank reason raises `SEInterviewReasonMissing`, logged at ERROR first.
   - A `question.topic_id` the record lacks raises `SEInterviewTopicUnknown`.
   - The answer's `id` is `question.id`, its `question` is `question.text`, its `harness_key` is `question.harness_key`, and its `on` is `on`.
   - An answer with the same id replaces the earlier one in place.
   - The topic's state after the answer: `answered` makes it `answered`. `proposed` makes it `in-progress` when it was `pending`, and otherwise leaves it unchanged. `open` and `not-applicable` set that state with the answer's reason.
   - Each method returns a new record, never changes the one given, and writes nothing.
4. `hscaffold.modules.setup.interviews.records.record_file`: `class InterviewRecordFile`.
   - Constants: `RECORD_PATH: ClassVar[str] = 'docs/INTERVIEW.md'`, `BLOCK_NAME: ClassVar[str] = 'interview-record'`, `PROPOSED_MARK: ClassVar[str] = '(Proposed)'`, `EMPTY: ClassVar[str] = 'None'`, and `NEXT_STEP: ClassVar[str] = 'Review and confirm this record, then generate the specifications from it and run hscaffold init.'`.
   - `def __init__(self, logger: Optional[Logger] = None) -> None`.
   - `def to_text(self, record: InterviewRecord) -> str`.
   - `def write(self, path: Path, record: InterviewRecord) -> None`: creates the missing parent folders and writes `to_text` in UTF-8 with `\n` line endings, atomically (a temporary file in the same folder, then `os.replace`). An `OSError` raises `SEInterviewRecordUnwritable`.

   The text, in this order, with the sections separated by one blank line and the file ending with one `\n`:
   - `# Interview record: <project_name>`, a blank line, then `- status: <status>`, `- catalogue-version: <catalogue_version>`, `- started: <ISO date>`, `- ai-tool: <ai_tool>`.
   - Per topic, in record order:
     - `## <id> <title>`, a blank line, `- state: <state>`, and `- reason: <reason>` only when the topic has a reason.
     - When the topic has answers: a blank line, then `| Question | Answer | State | Given by | On | Key |` and `| --- | --- | --- | --- | --- | --- |`.
     - One row per answer:
       - Question: `<answer id> <question>`.
       - Answer: the text. A `proposed` one is followed by ` (Proposed)`, and an open or not-applicable one shows its reason.
       - State: the state value.
       - Given by: `given_by`. A proposed answer shows `<proposed_by>: <source>`, or `<proposed_by>` when it has no source.
       - On: the ISO date.
       - Key: the key in backticks, or empty.
     - A `|` inside a cell is written `\|`.
   - `## Decisions`: a `| Topic | Decision |` table with one row per `record.decisions` topic: `<id> <title>`, then its answered texts joined by `, `.
   - `## Proposals to confirm`: one bullet per `record.proposals` answer, `- <answer id> <question>: <answer> (Proposed, from <source or proposed_by>)`.
   - `## Open topics`: a `| Topic | Reason |` table.
   - `## Not applicable`: a `| Topic | Reason |` table.
   - Decisions, Proposals to confirm, Open topics and Not applicable each read `None` when empty.
   - `## Next step`: `NEXT_STEP`.
   - `## Machine-readable record`: a fenced block that opens with three backticks and `yaml`, holds `yaml.safe_dump({'interview-record': record.model_dump(mode='json', by_alias=True, exclude_none=True)}, sort_keys=False, allow_unicode=True)`, and closes with three backticks.
5. The test helper `tests/setup/interviews/sample_source.py`: `class SampleQuestionSource`, which satisfies `QuestionSource`.
   - `catalogue_version()` returns `'1'`.
   - Its topics: `FT-01` 'Product vision' (functional), `TT-01` 'Languages' (technical), `TT-02` 'Git host' (technical).
   - Its questions:
     - `FT-01.1` 'What does the product do?': no option, position 1 of 1.
     - `TT-01.1` 'Which languages will the project use?': options `python` 'Python' (recommended) and `typescript` 'TypeScript'; harness_key `languages`; position 1 of 2.
     - `TT-02.1` 'Which Git host will the project use?': options `github` 'GitHub' (recommended), `gitlab` 'GitLab' and `bitbucket` 'Bitbucket'; harness_key `git.host`; position 2 of 2.

### <a id="k13"></a>K13: Gemini CLI adapter: the interview skill

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K07](#k07), [K08](#k08) | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/adapters/ai/gemini/gemini.py`
- `src/hscaffold/adapters/ai/gemini/templates/templates.yaml`
- `src/hscaffold/adapters/ai/gemini/templates/skills/interview/SKILL.md`

**Done when:** `uv run pytest tests/adapters/ai/gemini -n 2` passes; `uv run pytest tests/contracts/interview_skills tests/contracts/ai_adapters -n 2 -k gemini` passes; `uv run ruff check src/hscaffold/adapters/ai/gemini`, `uv run mypy src` and `uv run pytest tests/conventions -n 2` pass.

**Brief:**

Add the `interview` skill to the Gemini CLI adapter, as item 1 of the interface states:
- a new `TEMPLATES` row in `gemini.py`, right after `gemini-skill-hscaffold`, with its docstring kept true;
- the matching entry in `templates/templates.yaml`;
- the template `templates/skills/interview/SKILL.md`.

Write the skill text from item 2, in this shape. Use a front matter `name: interview` and a description `Run the requirements interview of {{ project.name }} and write its answers to docs/INTERVIEW.md.`. The body is the instructions to the agent:
- ask one question at a time, with two to four options, the recommended one first and marked `(Recommended)`, and always a free answer; group independent questions only, at most four;
- Only the person answers: never answer for them, never choose an option on their behalf, and never take the recommended option as an answer when they say nothing;
- a proposal made by the agent, a scan or a pack is marked `(Proposed)` with its source, and stays a proposal until the person chooses it;
- a topic the person cannot answer yet is left open, and one that does not apply is marked not applicable: ask the reason in one line and record it (no reason, no record);
- write each answer as soon as it is given, with the person's name and the date, in the topic's table of `docs/INTERVIEW.md`, and keep its machine-readable record in step;
- without structured questions, print the options numbered, `0` for a free answer, and accept `later`, `not applicable` or `back`;
- never start the generation of the specifications.

Use plain British English, no em dash.

The specifications are:
- [🔌 I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [📌 REQ-T05-06](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)
- [📌 REQ-T07-01](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)
- [📏 BR-F11-01](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)
- [📏 BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)
- [📏 BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)
- [🗃️ E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)
- [📜 D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md)

Rules: AGENT.md, its Harness-Scaffold section first. The kebab-case file names follow D38.

Interface (the tests and the code meet on it): 1. Each adapter's `interview` skill is a managed file of kind skill (`FileKind.SKILL`, `ManagedFileKind.SKILL`) whose template id ends with `interview`:
   - Claude Code (`ClaudeCodeAdapter`, already in `SKILL_NAMES`):
     - template `claude-code/skills/interview`, file `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`;
     - path `.claude/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.
   - Codex (`CodexAdapter`, already in `SKILL_NAMES`):
     - template `codex-skill-interview`, file `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`;
     - path `.agents/skills/interview/SKILL.md` at the project scope.
   - Gemini CLI (`GeminiAdapter`):
     - a new `TEMPLATES` row `(FileKind.SKILL, 'interview', 'gemini-skill-interview', False)`, right after `gemini-skill-hscaffold`;
     - its entry in `templates/templates.yaml`: `id: gemini-skill-interview`, `version: '1'`, `kind: skill`, `name: interview`, `file: skills/interview/SKILL.md`, `repository-only: false`, `scopes: [project, global]`;
     - the file `templates/skills/interview/SKILL.md`;
     - path `.gemini/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.
   - Cursor (`CursorAdapter`):
     - new `TEMPLATES` rows `(FileKind.SKILL, 'cursor-interview', 'cursor-skill-interview', False)` and `(FileKind.SKILL, 'grok-interview', 'grok-skill-interview', False)`, right after `grok-skill-hscaffold`;
     - `PATHS` `.cursor/skills/interview/SKILL.md` and `.grok/skills/interview/SKILL.md`;
     - their `templates/templates.yaml` entries: `file: cursor/skills/interview/SKILL.md` and `file: grok/skills/interview/SKILL.md`, `scopes: [project]`, `repository-only: false`;
     - the files `templates/cursor/skills/interview/SKILL.md` and `templates/grok/skills/interview/SKILL.md`;
     - the project scope only.
2. Every rendered interview skill opens with a front matter holding `name: interview` and a `description:`. Its body holds each of these texts: `docs/INTERVIEW.md`, `one question at a time`, `(Recommended)`, `(Proposed)`, `not applicable`, `Only the person answers`. The Claude Code skill also names the `AskUserQuestion` tool. A template may use `{{ project.name }}`.
3. `hscaffold.modules.setup.interviews.skills.skill_install`: `class InterviewSkillInstall`.
   - `SKILL_NAME: ClassVar[str] = 'interview'`.
   - `def __init__(self, roots: ScopeRoots, engine_version: str, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.
   - `def skill_files(self, config: HarnessConfig, scope: AiToolScope, tool: Optional[AiToolId] = None) -> List[Tuple[ManagedFile, bytes]]`: renders the scope with `ScopeRender(roots.of(scope), scope, toolset).render(config)`, and keeps the files of kind `ManagedFileKind.SKILL` whose `template` ends with `interview`. When `tool` is given it keeps only that tool's files. The files are sorted by path, and nothing is written.
   - `def install(self, config: HarnessConfig, tool: Optional[AiToolId] = None) -> List[str]`:
     - for each scope of `toolset.scopes(config, None)`, writes with `Generation(roots.of(scope), scope, engine_version).generate(batch)` only the interview skill files whose target file does not exist yet, so that the manifest of the scope lists them and keeps its other entries;
     - returns the relative paths written, sorted;
     - a second run returns `[]` and rewrites nothing;
     - an installed skill that is out of date, or was edited by hand, is left as it is;
     - the errors of `ScopeRender` and `Generation` propagate.
4. The contract, in `tests/contracts/interview_skills/`, is parametrized with the ids `claude_code`, `codex`, `gemini` and `cursor`, plus global-scope cases for `claude_code` and `gemini`:
   - the rendered files hold the skill at the item 1 paths;
   - `Generation` lists the skill in the manifest;
   - `Doctor(roots, engine_version, scope).diagnose()` reports the skill's check with `CheckStatus.OK`;
   - the text holds the item 2 texts.

### <a id="k14"></a>K14: Cursor adapter: the interview skill for Cursor and its command line

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K07](#k07), [K08](#k08) | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/adapters/ai/cursor/cursor.py`
- `src/hscaffold/adapters/ai/cursor/templates/templates.yaml`
- `src/hscaffold/adapters/ai/cursor/templates/cursor/skills/interview/SKILL.md`
- `src/hscaffold/adapters/ai/cursor/templates/grok/skills/interview/SKILL.md`
- `tests/adapters/ai/cursor/cursor/test_cursor_headless.py`
- `tests/adapters/ai/cursor/templates/test_templates_generation.py`

**Done when:** `uv run pytest tests/adapters/ai/cursor -n 2` passes; `uv run pytest tests/contracts/interview_skills tests/contracts/ai_adapters -n 2 -k cursor` passes; `uv run ruff check src/hscaffold/adapters/ai/cursor`, `uv run mypy src` and `uv run pytest tests/conventions -n 2` pass.

**Brief:**

Add the `interview` skill to the Cursor adapter (`CursorAdapter` in `src/hscaffold/adapters/ai/cursor/cursor.py`, module `hscaffold.adapters.ai.cursor.cursor`), as item 1 of the interface states:
- the two new `TEMPLATES` rows and their `PATHS` in `cursor.py`, right after `grok-skill-hscaffold`, with the docstrings kept true;
- the two entries in `templates/templates.yaml`;
- the two templates `cursor/skills/interview/SKILL.md` and `grok/skills/interview/SKILL.md`, as every other skill of this adapter has one per folder.

Write each skill text from item 2. Use a front matter `name: interview` and a description `Run the requirements interview of {{ project.name }} and write its answers to docs/INTERVIEW.md.`. The body is the instructions to the agent:
- ask one question at a time, with two to four options, the recommended one first and marked `(Recommended)`, and always a free answer; group independent questions only, at most four;
- Only the person answers: never answer for them, never choose an option on their behalf, and never take the recommended option as an answer when they say nothing;
- a proposal made by the agent, a scan or a pack is marked `(Proposed)` with its source, and stays a proposal until the person chooses it;
- a topic the person cannot answer yet is left open, and one that does not apply is marked not applicable: ask the reason in one line and record it (no reason, no record);
- write each answer as soon as it is given, with the person's name and the date, in the topic's table of `docs/INTERVIEW.md`, and keep its machine-readable record in step;
- Cursor has no structured questions, so print the options numbered, `0` for a free answer, and accept `later`, `not applicable` or `back` (S-F11-01, Q9);
- never start the generation of the specifications.

Use plain British English, no em dash.

The specifications are:
- [🔌 I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [📌 REQ-T05-06](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)
- [📌 REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T07-01](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)
- [🖥️ S-F11-01](docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md)
- [📏 BR-F11-01](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)
- [📏 BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)
- [📏 BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)
- [🗃️ E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)
- [📜 D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md)

Rules: AGENT.md, its Harness-Scaffold section first.

Interface (the tests and the code meet on it): 1. Each adapter's `interview` skill is a managed file of kind skill (`FileKind.SKILL`, `ManagedFileKind.SKILL`) whose template id ends with `interview`:
   - Claude Code (`ClaudeCodeAdapter`, already in `SKILL_NAMES`):
     - template `claude-code/skills/interview`, file `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`;
     - path `.claude/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.
   - Codex (`CodexAdapter`, already in `SKILL_NAMES`):
     - template `codex-skill-interview`, file `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`;
     - path `.agents/skills/interview/SKILL.md` at the project scope.
   - Gemini CLI (`GeminiAdapter`):
     - a new `TEMPLATES` row `(FileKind.SKILL, 'interview', 'gemini-skill-interview', False)`, right after `gemini-skill-hscaffold`;
     - its entry in `templates/templates.yaml`: `id: gemini-skill-interview`, `version: '1'`, `kind: skill`, `name: interview`, `file: skills/interview/SKILL.md`, `repository-only: false`, `scopes: [project, global]`;
     - the file `templates/skills/interview/SKILL.md`;
     - path `.gemini/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.
   - Cursor (`CursorAdapter`, module `hscaffold.adapters.ai.cursor.cursor`):
     - new `TEMPLATES` rows `(FileKind.SKILL, 'cursor-interview', 'cursor-skill-interview', False)` and `(FileKind.SKILL, 'grok-interview', 'grok-skill-interview', False)`, right after `grok-skill-hscaffold`;
     - `PATHS` `.cursor/skills/interview/SKILL.md` and `.grok/skills/interview/SKILL.md`;
     - their `templates/templates.yaml` entries: `file: cursor/skills/interview/SKILL.md` and `file: grok/skills/interview/SKILL.md`, `scopes: [project]`, `repository-only: false`;
     - the files `templates/cursor/skills/interview/SKILL.md` and `templates/grok/skills/interview/SKILL.md`;
     - the project scope only.
2. Every rendered interview skill opens with a front matter holding `name: interview` and a `description:`. Its body holds each of these texts: `docs/INTERVIEW.md`, `one question at a time`, `(Recommended)`, `(Proposed)`, `not applicable`, `Only the person answers`. The Claude Code skill also names the `AskUserQuestion` tool. A template may use `{{ project.name }}`.
3. `hscaffold.modules.setup.interviews.skills.skill_install`: `class InterviewSkillInstall`.
   - `SKILL_NAME: ClassVar[str] = 'interview'`.
   - `def __init__(self, roots: ScopeRoots, engine_version: str, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.
   - `def skill_files(self, config: HarnessConfig, scope: AiToolScope, tool: Optional[AiToolId] = None) -> List[Tuple[ManagedFile, bytes]]`: renders the scope with `ScopeRender(roots.of(scope), scope, toolset).render(config)`, and keeps the files of kind `ManagedFileKind.SKILL` whose `template` ends with `interview`. When `tool` is given it keeps only that tool's files. The files are sorted by path, and nothing is written.
   - `def install(self, config: HarnessConfig, tool: Optional[AiToolId] = None) -> List[str]`:
     - for each scope of `toolset.scopes(config, None)`, writes with `Generation(roots.of(scope), scope, engine_version).generate(batch)` only the interview skill files whose target file does not exist yet, so that the manifest of the scope lists them and keeps its other entries;
     - returns the relative paths written, sorted;
     - a second run returns `[]` and rewrites nothing;
     - an installed skill that is out of date, or was edited by hand, is left as it is;
     - the errors of `ScopeRender` and `Generation` propagate.
4. The contract, in `tests/contracts/interview_skills/`, is parametrized with the ids `claude_code`, `codex`, `gemini` and `cursor`, plus global-scope cases for `claude_code` and `gemini`:
   - the rendered files hold the skill at the item 1 paths;
   - `Generation` lists the skill in the manifest;
   - `Doctor(roots, engine_version, scope).diagnose()` reports the skill's check with `CheckStatus.OK`;
   - the text holds the item 2 texts.

### <a id="k15"></a>K15: Claude Code and Codex: the text of the interview skill

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K07](#k07) | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`
- `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`
- `tests/adapters/ai/gemini/templates/test_template_generation.py`

**Done when:** `uv run pytest tests/contracts/interview_skills -n 2 -k 'claude_code or codex'` passes; `uv run pytest tests/adapters/ai/claude_code tests/adapters/ai/codex -n 2` passes.

**Brief:**

Claude Code and Codex already list the `interview` skill. Their templates only say that the skill runs `hscaffold interview`. Replace both texts with the instructions of item 2 of the interface. Keep the front matter `name: interview`, and use the description `Run the requirements interview of {{ project.name }} and write its answers to docs/INTERVIEW.md.`. The body tells the agent:
- ask one question at a time, with two to four options, the recommended one first and marked `(Recommended)`, and always a free answer; group independent questions only, at most four;
- for Claude Code only: ask each question with the `AskUserQuestion` tool;
- Only the person answers: never answer for them, never choose an option on their behalf, and never take the recommended option as an answer when they say nothing;
- a proposal made by the agent, a scan or a pack is marked `(Proposed)` with its source, and stays a proposal until the person chooses it;
- a topic the person cannot answer yet is left open, and one that does not apply is marked not applicable: ask the reason in one line and record it (no reason, no record);
- write each answer as soon as it is given, with the person's name and the date, in the topic's table of `docs/INTERVIEW.md`, and keep its machine-readable record in step;
- without structured questions (Codex), print the options numbered, `0` for a free answer, and accept `later`, `not applicable` or `back`;
- never start the generation of the specifications.

Use plain British English, no em dash. Change no Python file.

The specifications are:
- [📏 BR-F11-01](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)
- [📏 BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)
- [📏 BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)
- [🖥️ S-F11-01](docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md)
- [🗃️ E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)
- [📝 UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)
- [📌 REQ-T07-01](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)
- [📜 D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md)

Interface (the tests and the code meet on it): 1. Each adapter's `interview` skill is a managed file of kind skill (`FileKind.SKILL`, `ManagedFileKind.SKILL`) whose template id ends with `interview`:
   - Claude Code (`ClaudeCodeAdapter`, already in `SKILL_NAMES`):
     - template `claude-code/skills/interview`, file `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`;
     - path `.claude/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.
   - Codex (`CodexAdapter`, already in `SKILL_NAMES`):
     - template `codex-skill-interview`, file `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`;
     - path `.agents/skills/interview/SKILL.md` at the project scope.
   - Gemini CLI (`GeminiAdapter`):
     - a new `TEMPLATES` row `(FileKind.SKILL, 'interview', 'gemini-skill-interview', False)`, right after `gemini-skill-hscaffold`;
     - its entry in `templates/templates.yaml`: `id: gemini-skill-interview`, `version: '1'`, `kind: skill`, `name: interview`, `file: skills/interview/SKILL.md`, `repository-only: false`, `scopes: [project, global]`;
     - the file `templates/skills/interview/SKILL.md`;
     - path `.gemini/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.
   - Cursor (`CursorAdapter`):
     - new `TEMPLATES` rows `(FileKind.SKILL, 'cursor-interview', 'cursor-skill-interview', False)` and `(FileKind.SKILL, 'grok-interview', 'grok-skill-interview', False)`, right after `grok-skill-hscaffold`;
     - `PATHS` `.cursor/skills/interview/SKILL.md` and `.grok/skills/interview/SKILL.md`;
     - their `templates/templates.yaml` entries: `file: cursor/skills/interview/SKILL.md` and `file: grok/skills/interview/SKILL.md`, `scopes: [project]`, `repository-only: false`;
     - the files `templates/cursor/skills/interview/SKILL.md` and `templates/grok/skills/interview/SKILL.md`;
     - the project scope only.
2. Every rendered interview skill opens with a front matter holding `name: interview` and a `description:`. Its body holds each of these texts: `docs/INTERVIEW.md`, `one question at a time`, `(Recommended)`, `(Proposed)`, `not applicable`, `Only the person answers`. The Claude Code skill also names the `AskUserQuestion` tool. A template may use `{{ project.name }}`.
3. `hscaffold.modules.setup.interviews.skills.skill_install`: `class InterviewSkillInstall`.
   - `SKILL_NAME: ClassVar[str] = 'interview'`.
   - `def __init__(self, roots: ScopeRoots, engine_version: str, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.
   - `def skill_files(self, config: HarnessConfig, scope: AiToolScope, tool: Optional[AiToolId] = None) -> List[Tuple[ManagedFile, bytes]]`: renders the scope with `ScopeRender(roots.of(scope), scope, toolset).render(config)`, and keeps the files of kind `ManagedFileKind.SKILL` whose `template` ends with `interview`. When `tool` is given it keeps only that tool's files. The files are sorted by path, and nothing is written.
   - `def install(self, config: HarnessConfig, tool: Optional[AiToolId] = None) -> List[str]`:
     - for each scope of `toolset.scopes(config, None)`, writes with `Generation(roots.of(scope), scope, engine_version).generate(batch)` only the interview skill files whose target file does not exist yet, so that the manifest of the scope lists them and keeps its other entries;
     - returns the relative paths written, sorted;
     - a second run returns `[]` and rewrites nothing;
     - an installed skill that is out of date, or was edited by hand, is left as it is;
     - the errors of `ScopeRender` and `Generation` propagate.
4. The contract, in `tests/contracts/interview_skills/`, is parametrized with the ids `claude_code`, `codex`, `gemini` and `cursor`, plus global-scope cases for `claude_code` and `gemini`:
   - the rendered files hold the skill at the item 1 paths;
   - `Generation` lists the skill in the manifest;
   - `Doctor(roots, engine_version, scope).diagnose()` reports the skill's check with `CheckStatus.OK`;
   - the text holds the item 2 texts.

### <a id="k16"></a>K16: Models of the question and its options

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K10](#k10) | [K19](#k19), [K20](#k20), [K24](#k24), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/interviews/questions/__init__.py`
- `src/hscaffold/models/interviews/questions/question.py`
- `src/hscaffold/models/interviews/questions/exceptions/__init__.py`
- `src/hscaffold/models/interviews/questions/exceptions/interview_question_exceptions.py`
- `src/hscaffold/models/interviews/questions/options/__init__.py`
- `src/hscaffold/models/interviews/questions/options/option.py`
- `src/hscaffold/models/interviews/questions/options/exceptions/__init__.py`
- `src/hscaffold/models/interviews/questions/options/exceptions/question_option_exceptions.py`
- `tests/conventions/helpers.py`

**Done when:** `uv run pytest tests/models/interviews/questions -n 2` passes; `uv run ruff check src/hscaffold/models/interviews/questions`, `uv run ruff format --check` and `uv run mypy src` pass; `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Create `InterviewQuestion` and `QuestionOption`, exactly as pinned in the interface, so that the tests of K02 pass. They hold one question as the screen asks it:
- zero options (a free answer only) or two to four;
- the proposal first when there is one, else the recommended option first;
- one at a time.

These rules come from [BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md), [S-F11-01](docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md), [UC-F11-03](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md) and [UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md).

Follow `AGENT.md` (its Harness-Scaffold section first) and D37:
- models import only `hscaffold.models` and `hscaffold.exceptions`, and never log;
- no `@classmethod`;
- the bounds are `OPTIONS_MIN` and `OPTIONS_MAX`;
- the exceptions are grouped and re-exported in a sorted `__all__`;
- Google docstrings.

Copy the shape and the alias configuration from `src/hscaffold/models/managed/manifests/manifest.py`.

Interface (the tests and the code meet on it): These models follow the shared model rules of `hscaffold.models.interviews`:
- Pydantic v2; never logs; no `@classmethod`.
- `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`, as `Manifest` declares it.
- Every field has a `Field(description=...)` and a `validate_<field>` `@field_validator(mode='before')` raising its own exception.
- Strings are stripped, and empty ones are refused. `None` becomes the default. `bool` is refused where a number is expected.

They use `InterviewPart` of `hscaffold.models.interviews.topics.enums` (`FUNCTIONAL = 'functional'`, `TECHNICAL = 'technical'`).

1. `hscaffold.models.interviews.questions.options.option`: `class QuestionOption(BaseModel)`.
   - `FREE_ID: ClassVar[str] = 'free'`.
   - Fields:
     - `id: str`: no whitespace, never `FREE_ID`, otherwise `SEQuestionOptionInvalidId`.
     - `label: str`
     - `description: Optional[str] = None`
     - `recommended: bool = False`: a non-bool is refused.
     - `proposed_from: Optional[str] = None`: the source of a proposal.
   - `@property def is_proposed(self) -> bool`: `proposed_from is not None`.

   Exceptions are in `hscaffold.models.interviews.questions.options.exceptions`, file `question_option_exceptions.py`, re-exported in a sorted `__all__`. `SEInvalidQuestionOptionException(SEInvalidModelException)` comes first, then, sorted: `SEQuestionOptionInvalidDescription`, `SEQuestionOptionInvalidId`, `SEQuestionOptionInvalidLabel`, `SEQuestionOptionInvalidProposedFrom`, `SEQuestionOptionInvalidRecommended`.
2. `hscaffold.models.interviews.questions.question`: `class InterviewQuestion(BaseModel)`.
   - `OPTIONS_MIN: ClassVar[int] = 2` and `OPTIONS_MAX: ClassVar[int] = 4`.
   - Fields:
     - `id: str`: `<topic id>.<n>`, e.g. `TT-02.1`.
     - `topic_id: str`
     - `topic_title: str`
     - `part: InterviewPart`
     - `position: int`: at least 1, the topic's rank in its part.
     - `total: int`: at least 1, the number of topics of the part.
     - `text: str`
     - `options: List[QuestionOption] = []`
     - `harness_key: Optional[str] = None`: no whitespace.
   - `@model_validator(mode='after')` refuses:
     - an `id` that does not start with `topic_id + '.'`: `SEInterviewQuestionInvalidId`;
     - `position > total`: `SEInterviewQuestionInvalidPosition`;
     - an option count that is neither 0 nor in `[OPTIONS_MIN, OPTIONS_MAX]`: `SEInterviewQuestionOptionCount`;
     - two options with one id: `SEInterviewQuestionDuplicateOption`;
     - more than one recommended or more than one proposed option: `SEInterviewQuestionOptionOrder`;
     - a proposed option that is not first, or, when no option is proposed, a recommended option that is not first: `SEInterviewQuestionOptionOrder`.
   - `@property def recommended(self) -> Optional[QuestionOption]` and `@property def proposal(self) -> Optional[QuestionOption]`.

   Exceptions are in `hscaffold.models.interviews.questions.exceptions`, file `interview_question_exceptions.py`. `SEInvalidInterviewQuestionException(SEInvalidModelException)` comes first, then, sorted: `SEInterviewQuestionDuplicateOption`, `SEInterviewQuestionInvalidHarnessKey`, `SEInterviewQuestionInvalidId`, `SEInterviewQuestionInvalidOptions`, `SEInterviewQuestionInvalidPart`, `SEInterviewQuestionInvalidPosition`, `SEInterviewQuestionInvalidText`, `SEInterviewQuestionInvalidTopicId`, `SEInterviewQuestionInvalidTopicTitle`, `SEInterviewQuestionInvalidTotal`, `SEInterviewQuestionOptionCount`, `SEInterviewQuestionOptionOrder`.

### <a id="k17"></a>K17: The read-only proposal scan and its markers catalogue

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K11](#k11), [K12](#k12), [K25](#k25) | [K21](#k21), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/interviews/proposals/__init__.py`
- `src/hscaffold/modules/setup/interviews/proposals/interview_proposal_scan.py`
- `src/hscaffold/modules/setup/interviews/proposals/proposal-markers.yaml`

**Done when:** `uv run pytest tests/setup/interviews/proposals -n 2` passes; `uv run ruff check src/hscaffold/modules/setup/interviews/proposals`, `uv run ruff format --check` and `uv run mypy src` pass; `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Build `ProposalScan` and its YAML catalogue `proposal-markers.yaml`, exactly as pinned in the interface, so that the tests of K06 pass. The scan proposes, from the files an existing project holds, answers marked "(Proposed)" with their source, and changes no file. This follows [UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md) steps 1 to 3 and criteria 1, 4, 5 and 6, [UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md) alternative 3a, and [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md).

The catalogue holds only the mapping the specifications give: `pyproject.toml` gives `languages` `python`, from UC-F11-07 criterion 1. Add no other marker. A wider scan is P7's adoption scan.

Rules:
- the data is in YAML, not in Python;
- open the markers file with `encoding='utf-8'`;
- only check that the project's files exist, and never open them;
- log DEBUG for each decision and INFO for the count found;
- log ERROR before raising `SEInterviewMarkersUnreadable`, keeping the cause with `from error`;
- one class per file, banners, Google docstrings, and AGENT.md with its Harness-Scaffold section first.

Make sure the YAML file is shipped with the package, as the adapters' `templates.yaml` files are.

Interface (the tests and the code meet on it): It uses these models:
- `ScanFinding` (`hscaffold.models.interviews.findings.finding`), with `harness_key: str`, `value: str`, `source: str`;
- `ScanMarker` (`hscaffold.models.interviews.markers.marker`), with `file: str`, `harness_key: str`, `value: str`, whose YAML keys are `file`, `harness-key`, `value`.

It raises `SEInterviewMarkersUnreadable`, from `hscaffold.modules.setup.interviews.exceptions`, a subclass of `SEInterviewError(SEError)` with `EXIT_CODE` FAILURE.

`hscaffold.modules.setup.interviews.proposals.interview_proposal_scan`: `class ProposalScan`.
- Constants:
  - `MARKERS_FILE: ClassVar[str] = 'proposal-markers.yaml'`: a file beside the module, `src/hscaffold/modules/setup/interviews/proposals/proposal-markers.yaml`.
  - `IGNORED: ClassVar[Tuple[str, ...]] = ('.git', 'harness.yaml')`.
- `def __init__(self, folder: Path, markers_path: Optional[Path] = None, logger: Optional[Logger] = None) -> None`: `markers_path` is the shipped `MARKERS_FILE` when `None`.
- `def markers(self) -> List[ScanMarker]`: reads the YAML mapping `markers:`, a list of `{file, harness-key, value}`, into `ScanMarker`s, in order. A file that cannot be read, is not YAML, has no `markers` list, or holds an invalid marker raises `SEInterviewMarkersUnreadable`, logged at ERROR first.
- `def holds_project(self) -> bool`: True when the folder holds any entry but those of `IGNORED`.
- `def findings(self) -> List[ScanFinding]`:
  - one finding per marker whose `file` exists as a file in the folder, with `source` set to the marker's `file`;
  - sorted by `harness_key`, then `value`;
  - two markers of one key with different values are both kept;
  - it opens and changes no file of the folder, and only checks that the files exist.

The shipped `proposal-markers.yaml` holds one marker: `file: pyproject.toml`, `harness-key: languages`, `value: python`.

### <a id="k18"></a>K18: InterviewSkillInstall: render and write the missing interview skill of each tool

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K07](#k07), [K12](#k12), [K25](#k25) | [K21](#k21), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/interviews/skills/__init__.py`
- `src/hscaffold/modules/setup/interviews/skills/interview_skill_install.py`

**Done when:** `uv run pytest tests/setup/interviews/skills -n 2` passes; `uv run pytest tests/contracts/interview_skills -n 2 -k 'claude_code or codex'` passes once K15 is integrated; `uv run ruff check src/hscaffold/modules/setup/interviews/skills`, `uv run mypy src` and `uv run pytest tests/conventions -n 2` pass.

**Brief:**

Build `InterviewSkillInstall`, item 3 of the interface, so that `tests/setup/interviews/skills` (K07) passes. The class renders the `interview` skill of each AI coding tool of `harness.yaml` at its scope, from its template and with the project's configuration, using the P1 pieces:
- `ScopeRender` (`hscaffold.modules.lifecycle.upgrades.upgrade_scope_render`);
- `Generation` (`hscaffold.managed.generations.generation`), which writes only its batch and merges the manifest;
- `Toolset` and `ScopeRoots`.

It writes only the skill files that are missing, so the manifest lists them. An installed skill, current or not, is never rewritten: `hscaffold upgrade` updates it, per UC-F11-01 alternative 5a.

This follows:
- [📝 UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), step 5 and criterion 5;
- [🔌 I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md);
- [📌 REQ-T05-06](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md);
- [📌 REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): each of the four tools has a skill mechanism, so nothing is degraded here;
- [📌 REQ-T07-01](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md).

Rules:
- no file content is logged, only paths and counts;
- DEBUG for each decision and INFO for what was written;
- constructor dependencies default to new instances, and no logger is passed;
- AGENT.md, its Harness-Scaffold section first.

Items 1, 2 and 4 of the interface are other tasks' and are given for context.

Interface (the tests and the code meet on it): 1. Each adapter's `interview` skill is a managed file of kind skill (`FileKind.SKILL`, `ManagedFileKind.SKILL`) whose template id ends with `interview`:
   - Claude Code (`ClaudeCodeAdapter`, already in `SKILL_NAMES`):
     - template `claude-code/skills/interview`, file `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`;
     - path `.claude/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.
   - Codex (`CodexAdapter`, already in `SKILL_NAMES`):
     - template `codex-skill-interview`, file `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`;
     - path `.agents/skills/interview/SKILL.md` at the project scope.
   - Gemini CLI (`GeminiAdapter`):
     - a new `TEMPLATES` row `(FileKind.SKILL, 'interview', 'gemini-skill-interview', False)`, right after `gemini-skill-hscaffold`;
     - its entry in `templates/templates.yaml`: `id: gemini-skill-interview`, `version: '1'`, `kind: skill`, `name: interview`, `file: skills/interview/SKILL.md`, `repository-only: false`, `scopes: [project, global]`;
     - the file `templates/skills/interview/SKILL.md`;
     - path `.gemini/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.
   - Cursor (`CursorAdapter`):
     - new `TEMPLATES` rows `(FileKind.SKILL, 'cursor-interview', 'cursor-skill-interview', False)` and `(FileKind.SKILL, 'grok-interview', 'grok-skill-interview', False)`, right after `grok-skill-hscaffold`;
     - `PATHS` `.cursor/skills/interview/SKILL.md` and `.grok/skills/interview/SKILL.md`;
     - their `templates/templates.yaml` entries: `file: cursor/skills/interview/SKILL.md` and `file: grok/skills/interview/SKILL.md`, `scopes: [project]`, `repository-only: false`;
     - the files `templates/cursor/skills/interview/SKILL.md` and `templates/grok/skills/interview/SKILL.md`;
     - the project scope only.
2. Every rendered interview skill opens with a front matter holding `name: interview` and a `description:`. Its body holds each of these texts: `docs/INTERVIEW.md`, `one question at a time`, `(Recommended)`, `(Proposed)`, `not applicable`, `Only the person answers`. The Claude Code skill also names the `AskUserQuestion` tool. A template may use `{{ project.name }}`.
3. `hscaffold.modules.setup.interviews.skills.interview_skill_install`: `class InterviewSkillInstall`.
   - `SKILL_NAME: ClassVar[str] = 'interview'`.
   - `def __init__(self, roots: ScopeRoots, engine_version: str, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`. Its types are `ScopeRoots` (`hscaffold.models.lifecycle.roots.roots`, with `of(scope) -> Path`) and `Toolset` (`hscaffold.modules.lifecycle.toolsets.toolset`, with `scopes(config, chosen)` and `adapters(config, scope, chosen)`).
   - `def skill_files(self, config: HarnessConfig, scope: AiToolScope, tool: Optional[AiToolId] = None) -> List[Tuple[ManagedFile, bytes]]`: renders the scope with `ScopeRender(roots.of(scope), scope, toolset).render(config)`, and keeps the files of kind `ManagedFileKind.SKILL` whose `template` ends with `interview`. When `tool` is given it keeps only that tool's files. The files are sorted by path, and nothing is written.
   - `def install(self, config: HarnessConfig, tool: Optional[AiToolId] = None) -> List[str]`:
     - for each scope of `toolset.scopes(config, None)`, writes with `Generation(roots.of(scope), scope, engine_version).generate(batch)` only the interview skill files whose target file does not exist yet, so that the manifest of the scope lists them and keeps its other entries;
     - returns the relative paths written, sorted;
     - a second run returns `[]` and rewrites nothing;
     - an installed skill that is out of date, or was edited by hand, is left as it is: `hscaffold upgrade` updates it;
     - the errors of `ScopeRender` and `Generation` propagate.
4. The contract, in `tests/contracts/interview_skills/`, is parametrized with the ids `claude_code`, `codex`, `gemini` and `cursor`, plus global-scope cases for `claude_code` and `gemini`:
   - the rendered files hold the skill at the item 1 paths;
   - `Generation` lists the skill in the manifest;
   - `Doctor(roots, engine_version, scope).diagnose()` reports the skill's check with `CheckStatus.OK`;
   - the text holds the item 2 texts.

### <a id="k23"></a>K23: READMEs of the four AI coding tool adapters: the interview skill

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K13](#k13), [K14](#k14), [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/adapters/ai/claude_code/README.md`
- `src/hscaffold/adapters/ai/claude_code/.graphify/`
- `src/hscaffold/adapters/ai/codex/README.md`
- `src/hscaffold/adapters/ai/codex/.graphify/`
- `src/hscaffold/adapters/ai/gemini/README.md`
- `src/hscaffold/adapters/ai/gemini/.graphify/`
- `src/hscaffold/adapters/ai/cursor/README.md`
- `src/hscaffold/adapters/ai/cursor/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/adapters/ai/claude_code`, `--folder src/hscaffold/adapters/ai/codex`, `--folder src/hscaffold/adapters/ai/gemini` and `--folder src/hscaffold/adapters/ai/cursor` each print nothing.

**Brief:**

Update the READMEs of the Claude Code, Codex, Gemini CLI and Cursor adapters, with the shape of the `readme` skill (`.claude/skills/readme/`, TKT-29):
- say that each adapter installs the `interview` skill, where it is written at each scope, and how the tool starts it (`/interview` in Claude Code, Proposed in [UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md));
- for Codex and Cursor, which have no structured question, say that the questions come as numbered options in plain text ([S-F11-01](docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md));
- update the Mermaid diagram where it lists the files;
- redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`, or write `> No code graph: <why>` when the graph is empty.

Link [I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), [REQ-T05-06](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md) and [D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md).

Read the adapters' code and templates as they are now. Do not touch the container README `src/hscaffold/adapters/ai/README.md`: `ticket_tree.py integrate` redraws it. Use plain British English, no em dash.

### <a id="k19"></a>K19: The question source, the answer recorder and the INTERVIEW.md writer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K04](#k04), [K10](#k10), [K12](#k12), [K16](#k16), [K25](#k25) | [K21](#k21), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/interviews/sources/__init__.py`
- `src/hscaffold/modules/setup/interviews/sources/interview_source.py`
- `src/hscaffold/modules/setup/interviews/answers/__init__.py`
- `src/hscaffold/modules/setup/interviews/answers/interview_answer_recorder.py`
- `src/hscaffold/modules/setup/interviews/records/__init__.py`
- `src/hscaffold/modules/setup/interviews/records/interview_record_file.py`

**Done when:** `uv run pytest tests/setup/interviews/answers tests/setup/interviews/records -n 2` passes; `uv run ruff check src/hscaffold/modules/setup/interviews`, `uv run ruff format --check` on your files and `uv run mypy src` pass; `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Build items 2 to 4 of the interface so that `tests/setup/interviews/answers` and `tests/setup/interviews/records` (K04) pass:
- `QuestionSource`, the protocol through which the interview reads a catalogue, so that it does not wait for T2.10;
- `AnswerRecorder`, which turns each choice of the person into an answer of the record, and keeps a proposal a proposal until it is chosen;
- `InterviewRecordFile`, which writes `docs/INTERVIEW.md` with one section per topic, its Decisions, Proposals to confirm, Open topics, Not applicable, Next step and the `interview-record` YAML block.

Item 1 (the errors) is K12's, and item 5 (the sample source) is a test helper of K04.

This follows:
- [🗃️ E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)
- [🗃️ E-F11-04](docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md)
- [📏 BR-F11-01](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md): criterion 4, a reason is required;
- [📏 BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md): criterion 3;
- [📝 UC-F11-02](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md) and [UC-F11-03](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md): criterion 2;
- [📌 REQ-T07-05](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md): UTF-8 and `\n`.

Rules:
- the `Protocol` is a data holder and stays silent;
- the recorder and the file class log DEBUG for decisions and INFO for what was written, but never an answer's text;
- log ERROR before each `raise`, keeping the cause with `from error`;
- `encoding='utf-8'`, and `newline='\n'` on write;
- no module-level code, one class per file, Google docstrings, and AGENT.md with its Harness-Scaffold section first.

Models are frozen: build new ones, and never mutate the ones given.

Interface (the tests and the code meet on it): The models come from `hscaffold.models.interviews`:
- `answers.answer.InterviewAnswer`, with `id`, `question`, `answer`, `option`, `state`, `given_by`, `proposed_by`, `source`, `on`, `harness_key`, `reason` and the property `topic_id`;
- `answers.enums.AnswerState`: answered, not-applicable, open, proposed;
- `topics.topic.InterviewTopic`, with `id`, `title`, `part`, `state`, `reason`, `answers`;
- `topics.enums.InterviewPart`: functional, technical;
- `topics.enums.TopicState`: answered, in-progress, not-applicable, open, pending, to-review;
- `records.record.InterviewRecord`, with `project_name`, `status`, `catalogue_version`, `started`, `ai_tool`, `topics`, the properties `decisions`, `proposals`, `open_topics`, `not_applicable_topics`, and `topic(topic_id)`;
- `records.enums.RecordStatus`: confirmed, draft, in-review;
- `questions.question.InterviewQuestion`, with `id`, `topic_id`, `topic_title`, `part`, `position`, `total`, `text`, `options`, `harness_key`;
- `questions.options.question_option.QuestionOption`, with `id`, `label`, `description`, `recommended`, `proposed_from`.

1. `hscaffold.modules.setup.interviews.exceptions`, file `interview_errors.py`, re-exported in a sorted `__all__`. `class SEInterviewError(SEError)` has `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`. Its subclasses, sorted by name, each with its own `EXIT_CODE`:
   - `SEInterviewMarkersUnreadable`, FAILURE: the markers catalogue of the scan cannot be read or is invalid;
   - `SEInterviewOptionUnknown`, USAGE;
   - `SEInterviewReasonMissing`, USAGE: a topic left open or not applicable with no reason;
   - `SEInterviewRecordUnwritable`, FAILURE;
   - `SEInterviewToolMissing`, USAGE: no AI coding tool to interview with;
   - `SEInterviewTopicUnknown`, USAGE.

   Their constructor is that of `hscaffold.modules.lifecycle.exceptions.SELifecycleError`.
2. `hscaffold.modules.setup.interviews.sources.interview_source`: `class QuestionSource(Protocol)` with:
   - `def catalogue_version(self) -> str`;
   - `def topics(self) -> List[InterviewTopic]`: every topic, functional first, each `pending` with no answer;
   - `def questions(self, topic_id: str) -> List[InterviewQuestion]`: the topic's questions, in order.
3. `hscaffold.modules.setup.interviews.answers.interview_answer_recorder`: `class AnswerRecorder`, with `FREE_OPTION: ClassVar[str] = 'free'` and `def __init__(self, logger: Optional[Logger] = None) -> None`. Its methods:
   - `def begin(self, project_name: str, catalogue_version: str, ai_tool: str, started: date, topics: Sequence[InterviewTopic]) -> InterviewRecord`: status `draft`, and every topic copied in order as `pending`, with no answer and no reason.
   - `def choose(self, record: InterviewRecord, question: InterviewQuestion, option_id: str, person: str, on: date) -> InterviewRecord`: the answer is `answered`, with `answer` set to the option's label, `option` to its id, `given_by` to the person, `source` to the option's `proposed_from` (a confirmed proposal keeps its source), and `proposed_by` None. An id the question does not offer raises `SEInterviewOptionUnknown`.
   - `def type_answer(self, record: InterviewRecord, question: InterviewQuestion, text: str, person: str, on: date) -> InterviewRecord`: the answer is `answered`, with `option` set to `free` and the text stripped. For a blank text, the model's own exception propagates.
   - `def propose(self, record: InterviewRecord, question: InterviewQuestion, answer: str, proposed_by: str, source: Optional[str], on: date) -> InterviewRecord`: the answer is `proposed`, with `given_by` None.
   - `def leave_open(self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date) -> InterviewRecord`: the answer is `open`, with its reason and `given_by` set to the person.
   - `def not_applicable(self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date) -> InterviewRecord`: the same, as `not-applicable`.

   Rules for every method:
   - A blank reason raises `SEInterviewReasonMissing`, logged at ERROR first.
   - A `question.topic_id` the record lacks raises `SEInterviewTopicUnknown`.
   - The answer's `id` is `question.id`, its `question` is `question.text`, its `harness_key` is `question.harness_key`, and its `on` is `on`.
   - An answer with the same id replaces the earlier one in place.
   - The topic's state after the answer: `answered` makes it `answered`. `proposed` makes it `in-progress` when it was `pending`, and otherwise leaves it unchanged. `open` and `not-applicable` set that state with the answer's reason.
   - Each method returns a new record, never changes the one given, and writes nothing.
4. `hscaffold.modules.setup.interviews.records.interview_record_file`: `class InterviewRecordFile`.
   - Constants: `RECORD_PATH: ClassVar[str] = 'docs/INTERVIEW.md'`, `BLOCK_NAME: ClassVar[str] = 'interview-record'`, `PROPOSED_MARK: ClassVar[str] = '(Proposed)'`, `EMPTY: ClassVar[str] = 'None'`, and `NEXT_STEP: ClassVar[str] = 'Review and confirm this record, then generate the specifications from it and run hscaffold init.'`.
   - `def __init__(self, logger: Optional[Logger] = None) -> None`.
   - `def to_text(self, record: InterviewRecord) -> str`.
   - `def write(self, path: Path, record: InterviewRecord) -> None`: creates the missing parent folders and writes `to_text` in UTF-8 with `\n` line endings, atomically (a temporary file in the same folder, then `os.replace`). An `OSError` raises `SEInterviewRecordUnwritable`.

   The text, in this order, with the sections separated by one blank line and the file ending with one `\n`:
   - `# Interview record: <project_name>`, a blank line, then `- status: <status>`, `- catalogue-version: <catalogue_version>`, `- started: <ISO date>`, `- ai-tool: <ai_tool>`.
   - Per topic, in record order:
     - `## <id> <title>`, a blank line, `- state: <state>`, and `- reason: <reason>` only when the topic has a reason.
     - When the topic has answers: a blank line, then `| Question | Answer | State | Given by | On | Key |` and `| --- | --- | --- | --- | --- | --- |`.
     - One row per answer:
       - Question: `<answer id> <question>`.
       - Answer: the text. A `proposed` one is followed by ` (Proposed)`, and an open or not-applicable one shows its reason.
       - State: the state value.
       - Given by: `given_by`. A proposed answer shows `<proposed_by>: <source>`, or `<proposed_by>` when it has no source.
       - On: the ISO date.
       - Key: the key in backticks, or empty.
     - A `|` inside a cell is written `\|`.
   - `## Decisions`: a `| Topic | Decision |` table with one row per `record.decisions` topic: `<id> <title>`, then its answered texts joined by `, `.
   - `## Proposals to confirm`: one bullet per `record.proposals` answer, `- <answer id> <question>: <answer> (Proposed, from <source or proposed_by>)`.
   - `## Open topics`: a `| Topic | Reason |` table.
   - `## Not applicable`: a `| Topic | Reason |` table.
   - Decisions, Proposals to confirm, Open topics and Not applicable each read `None` when empty.
   - `## Next step`: `NEXT_STEP`.
   - `## Machine-readable record`: a fenced block that opens with three backticks and `yaml`, holds `yaml.safe_dump({'interview-record': record.model_dump(mode='json', by_alias=True, exclude_none=True)}, sort_keys=False, allow_unicode=True)`, and closes with three backticks.
5. The test helper `tests/setup/interviews/sample_source.py`: `class SampleQuestionSource`, which satisfies `QuestionSource`.
   - `catalogue_version()` returns `'1'`.
   - Its topics: `FT-01` 'Product vision' (functional), `TT-01` 'Languages' (technical), `TT-02` 'Git host' (technical).
   - Its questions:
     - `FT-01.1` 'What does the product do?': no option, position 1 of 1.
     - `TT-01.1` 'Which languages will the project use?': options `python` 'Python' (recommended) and `typescript` 'TypeScript'; harness_key `languages`; position 1 of 2.
     - `TT-02.1` 'Which Git host will the project use?': options `github` 'GitHub' (recommended), `gitlab` 'GitLab' and `bitbucket` 'Bitbucket'; harness_key `git.host`; position 2 of 2.

### <a id="k20"></a>K20: QuestionScreen: the plain-text form of S-F11-01

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K12](#k12), [K16](#k16), [K25](#k25) | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/interviews/questions/__init__.py`
- `src/hscaffold/modules/setup/interviews/questions/interview_question_screen.py`

**Done when:** `uv run pytest tests/setup/interviews/questions -n 2` passes; `uv run ruff check src/hscaffold/modules/setup/interviews/questions`, `uv run ruff format --check` and `uv run mypy src` pass; `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Build `QuestionScreen`, exactly as pinned in the interface, so that `tests/setup/interviews/questions` (K05) passes. It is the plain-text form of [S-F11-01](docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md):
- one question, with its numbered options and the recommended one first and marked `(Recommended)`;
- a proposal marked `(Proposed, from <source)` with the note that it counts only when chosen;
- the free answer `0`;
- the key line;
- the actions.

This follows [BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md) (criterion 5), [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md) and [UC-F11-03](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md).

Rules:
- subclass `TerminalView[InterviewQuestion]` as `hscaffold.modules.lifecycle.previews.preview_screen.PreviewScreen` does;
- print only through the console;
- the marks are words, never colours (REQ-T09-03);
- DEBUG logs;
- the texts are `ClassVar`s;
- AGENT.md, its Harness-Scaffold section first.

`src/hscaffold/modules/setup/interviews/__init__.py` is K12's.

Interface (the tests and the code meet on it): It uses:
- `InterviewQuestion` (`hscaffold.models.interviews.questions.question`), with `id`, `topic_id`, `topic_title`, `part`, `position`, `total`, `text`, `options`, `harness_key`;
- `QuestionOption` (`hscaffold.models.interviews.questions.options.question_option`), with `id`, `label`, `description`, `recommended`, `proposed_from`, `is_proposed`;
- `InterviewPart` (`hscaffold.models.interviews.topics.enums`): FUNCTIONAL `functional`, TECHNICAL `technical`;
- `TerminalView[ShownT]` (`hscaffold.terminal.views.view`), `TerminalConsole` (`hscaffold.terminal.consoles.console`, whose `write(text)` writes one line) and `ModeProbe` (`hscaffold.terminal.modes.mode`).

`hscaffold.modules.setup.interviews.questions.interview_question_screen`: `class QuestionScreen(TerminalView[InterviewQuestion])`.
- Constants:
  - `PART_WORDS: ClassVar[Dict[InterviewPart, str]] = {InterviewPart.FUNCTIONAL: 'Functional', InterviewPart.TECHNICAL: 'Technical'}`
  - `RECOMMENDED: ClassVar[str] = '(Recommended)'`
  - `PROPOSED: ClassVar[str] = '(Proposed, from {source})'`
  - `FREE: ClassVar[str] = '0. Other: type your own answer'`
  - `PROPOSAL_NOTE: ClassVar[str] = 'A proposal counts as an answer only when you choose it.'`
  - `KEY_LINE: ClassVar[str] = 'Used for: harness.yaml key {key}. Not asked again by hscaffold init.'`
  - `ACTIONS: ClassVar[str] = 'Type a number, or "later", "not applicable" or "back".'`
- `def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`.
- `def lines(self, question: InterviewQuestion) -> List[str]` returns, in order:
  1. `<PART_WORDS[part]> <position> of <total>. <topic_id> <topic_title>.`
  2. `<text>`
  3. Per option, n counting from 1: `  <n>. <label>`, then ` (Proposed, from <proposed_from>)` when it is proposed, then ` (Recommended)` when it is recommended, then two spaces and `<description>` when it has one.
  4. `  ` + `FREE`.
  5. `PROPOSAL_NOTE`, when an option is proposed.
  6. `KEY_LINE`, formatted with `harness_key`, when there is one.
  7. `ACTIONS`.
- `def display(self, question: InterviewQuestion) -> None` writes each line of `lines(question)` with `self.console.write`.

For example: `Technical 2 of 2. TT-02 Git host.`, then `Which Git host will the project use?`, then `  1. GitHub (Recommended)`, `  2. GitLab`, `  3. Bitbucket`, `  0. Other: type your own answer`, `Used for: harness.yaml key git.host. Not asked again by hscaffold init.` and `Type a number, or "later", "not applicable" or "back".`

### <a id="k21"></a>K21: The Interview flow: start the interview on an empty or an existing project

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K09](#k09), [K17](#k17), [K18](#k18), [K19](#k19) | [K22](#k22), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/interviews/interview.py`

**Done when:** `uv run pytest tests/setup/interviews -n 2` passes; `uv run ruff check src/hscaffold/modules/setup/interviews`, `uv run ruff format --check src/hscaffold/modules/setup/interviews/interview.py` and `uv run mypy src` pass; `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Build `Interview`, item 1 of the interface, so that `tests/setup/interviews/interview` (K09) passes. The flow is [UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), done the conservative way:
1. With no terminal, stop with code 2 and ask and write nothing: criterion 7, [REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md) and [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md).
2. Read `harness.yaml`.
3. Scan the folder read-only: [UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md), criterion 6.
4. Install the missing interview skill of each tool ([I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), [REQ-T07-01](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)).
5. Create `docs/INTERVIEW.md` ([E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)), with every topic of the source `pending` and the scan's findings as proposals, or keep an existing record untouched.
6. Print the findings `(Proposed, from <source>)` and the next step.

I-T05-01 defines no method that starts a tool's interactive session, so the flow starts none: it prints which skill to start ([D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md)). Item 3 of the interface is the tests' sample source, given for context.

Rules:
- the public method is `interview()`, never `run` or `start` (the runnable-lifecycle rule);
- log DEBUG for decisions, INFO for what was written and ERROR before each raise;
- no logger is passed to the classes it creates;
- the texts are the pinned `ClassVar`s;
- AGENT.md, its Harness-Scaffold section first.

Interface (the tests and the code meet on it): 1. `hscaffold.modules.setup.interviews.interview`: `class Interview`.
   - Constants:
     - `CONFIG_FILE: ClassVar[str] = 'harness.yaml'`
     - `PROPOSED_BY: ClassVar[str] = 'scan'`
     - `NO_CATALOGUE_VERSION: ClassVar[str] = 'none'`
     - `NO_TOOL: ClassVar[str] = 'none'`
     - `NON_INTERACTIVE: ClassVar[str] = 'The interview needs a person: run hscaffold interview in a terminal.'`
     - `NO_CONFIG: ClassVar[str] = 'No harness.yaml: run hscaffold init, then hscaffold upgrade, to install the interview skill.'`
     - `NO_CATALOGUE: ClassVar[str] = 'The question catalogue is not shipped yet, so the record lists no topic.'`
     - `RECORD_KEPT: ClassVar[str] = '{path} already exists and is kept as it is.'`
     - `RECORD_CREATED: ClassVar[str] = 'Created {path}.'`
     - `SKILL_WRITTEN: ClassVar[str] = 'Wrote {path}.'`
     - `NOTHING_FOUND: ClassVar[str] = 'The scan found nothing it recognises.'`
     - `PROPOSAL: ClassVar[str] = '{key}: {value} (Proposed, from {source})'`
     - `NEXT_STEP: ClassVar[str] = 'Next: start the interview skill in {tool}.'`
   - `def __init__(self, roots: ScopeRoots, engine_version: str, tool: Optional[AiToolId] = None, source: Optional[QuestionSource] = None, today: Optional[date] = None, toolset: Optional[Toolset] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`. The defaults are `date.today()`, a new `Toolset()` and a new `TerminalConsole()`.
   - `def interview(self) -> ExitCode` does, in order:
     1. When `self.console.probe.is_interactive()` is False, it logs at ERROR and raises `SETerminalNonInteractiveError` (`hscaffold.terminal.exceptions`, `EXIT_CODE` USAGE) with `NON_INTERACTIVE`. Nothing is read or written.
     2. `config` is `HarnessConfigFile().load(roots.project / CONFIG_FILE)` when that file exists, else None.
     3. `ProposalScan(roots.project)` gives `findings()` and `holds_project()`, before anything is written.
     4. With a config:
        - an empty `config.ai_tools`, or a `tool` not among the `id`s of `config.ai_tools`, raises `SEInterviewToolMissing`, whose message names the values of `AiToolId`;
        - otherwise `InterviewSkillInstall(roots, engine_version, toolset).install(config, tool)` runs, and one `SKILL_WRITTEN` line is printed per path.

        Without a config, the `NO_CONFIG` line is printed and no skill is written.
     5. The record is at `roots.project / InterviewRecordFile.RECORD_PATH` (`docs/INTERVIEW.md`).
        - When it exists, the `RECORD_KEPT` line is printed and the file is untouched.
        - Otherwise the record is built with `AnswerRecorder().begin(...)`:
          - `project_name`: `config.project.name`, else `roots.project.name`;
          - `catalogue_version`: `source.catalogue_version()`, else `NO_CATALOGUE_VERSION`;
          - `ai_tool`: `tool.value`, else the first `config.ai_tools` id value, else `NO_TOOL`;
          - `started`: `today`;
          - `topics`: `source.topics()`, else `[]`.
        - Each finding is then proposed on every source question with the same `harness_key`, with `propose(record, question, finding.value, PROPOSED_BY, finding.source, today)`.
        - The record is written with `InterviewRecordFile().write`, and the `RECORD_CREATED` line is printed. Without a source, the `NO_CATALOGUE` line is printed too.
     6. One `PROPOSAL` line is printed per finding. When `holds_project()` is True and there is no finding, the `NOTHING_FOUND` line is printed.
     7. With a config, one `NEXT_STEP` line is printed per tool interviewed, with its id value.
     8. It returns `ExitCode.SUCCESS`.

     Lines are printed through `console.line` or `console.write`. Tests look for these texts as substrings of the output.

   It relies on:
   - `hscaffold.modules.setup.interviews.sources.interview_source.QuestionSource` (Protocol: `catalogue_version() -> str`, `topics() -> List[InterviewTopic]`, `questions(topic_id) -> List[InterviewQuestion]`);
   - `hscaffold.modules.setup.interviews.answers.interview_answer_recorder.AnswerRecorder` (`begin`, `propose`);
   - `hscaffold.modules.setup.interviews.records.interview_record_file.InterviewRecordFile` (`RECORD_PATH`, `write`);
   - `hscaffold.modules.setup.interviews.proposals.interview_proposal_scan.ProposalScan` (`findings() -> List[ScanFinding]`, `holds_project() -> bool`);
   - `hscaffold.modules.setup.interviews.skills.interview_skill_install.InterviewSkillInstall` (`install(config, tool) -> List[str]`);
   - `hscaffold.modules.setup.interviews.exceptions.SEInterviewToolMissing` (`EXIT_CODE` USAGE);
   - `hscaffold.config.harness_config_file.HarnessConfigFile` (`load(path) -> HarnessConfig`);
   - `ScopeRoots` (`project`, `home`, `of(scope)`).
2. `hscaffold.commands.interviews.interview`: `class InterviewCommand(LifecycleCommand)` (`hscaffold.commands.lifecycle.LifecycleCommand`, with `_roots()` and `_leave(ctx, code)`).
   - Constants:
     - `NAME: ClassVar[str] = 'interview'`
     - `HELP: ClassVar[str] = 'Start the requirements interview: install its skill, create INTERVIEW.md and propose what the folder shows.'`
     - `TOOL_HELP: ClassVar[str] = 'AI coding tool to interview with, one of the ai-tools of harness.yaml. Every one when omitted.'`
   - `def __init__(self, version: Optional[PackageVersion] = None, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.
   - `def callback(self) -> Callable[..., None]` returns `self.interview`.
   - `def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option('--tool', help=InterviewCommand.TOOL_HELP)] = None) -> None` calls `Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).interview()`, then `self._leave(ctx, code)`. It holds no branch.
   - `HscaffoldCommand.application()` (`src/hscaffold/commands/hscaffold.py`) registers it with `InterviewCommand(version=self.version).register(app)`, after doctor.
   - `SETerminalNonInteractiveError` reaches `ErrorReport.guard`, which exits with code 2.
3. The test helper `tests/setup/interviews/sample_source.py`, written by a sibling test task of the same wave: `class SampleQuestionSource`, which satisfies `QuestionSource`.
   - `catalogue_version()` returns `'1'`.
   - Its topics: `FT-01` 'Product vision' (functional), `TT-01` 'Languages' (technical), `TT-02` 'Git host' (technical).
   - Its questions:
     - `FT-01.1` 'What does the product do?': no option, position 1 of 1.
     - `TT-01.1` 'Which languages will the project use?': options `python` 'Python' (recommended) and `typescript` 'TypeScript'; harness_key `languages`; position 1 of 2.
     - `TT-02.1` 'Which Git host will the project use?': options `github` 'GitHub' (recommended), `gitlab` 'GitLab' and `bitbucket` 'Bitbucket'; harness_key `git.host`; position 2 of 2.

### <a id="k22"></a>K22: The hscaffold interview command and its registration

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K09](#k09), [K21](#k21) | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/commands/interviews/__init__.py`
- `src/hscaffold/commands/interviews/interview.py`
- `src/hscaffold/commands/hscaffold.py`

**Done when:** `uv run pytest tests/setup/commands tests/commands tests/lifecycle/commands -n 2` passes; `uv run ruff check src/hscaffold/commands`, `uv run ruff format --check` on the three files and `uv run mypy src` pass; `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Add `hscaffold interview [--tool <id>]`, item 2 of the interface, so that `tests/setup/commands` and `tests/commands` (K09) pass. Do three things:
- create `InterviewCommand` in the new sub-folder `src/hscaffold/commands/interviews/`, because `src/hscaffold/commands/` already holds 5 of 5 Python files;
- register the command in `HscaffoldCommand.application()`;
- update that method's docstring, which lists the commands.

The command class holds no logic: no branch, loop, `try`, `with` or comprehension. It calls the `Interview` module and leaves with its exit code, as `DoctorCommand` does.

The names `hscaffold interview` and `--tool` are Proposed in [UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md) and kept as written. With no terminal it exits with code 2 and asks nothing: [REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), criterion 7.

Rules:
- Typer only in `commands/`;
- no `sys.argv`;
- the command-logic rule;
- AGENT.md, its Harness-Scaffold section first.

For the layout, see [Repository layout](docs/specs/03-technical/repository-layout.md): `commands/` holds no logic. Items 1 and 3 of the interface are other tasks' and are given for context.

Interface (the tests and the code meet on it): 1. `hscaffold.modules.setup.interviews.interview`: `class Interview`.
   - Constants:
     - `CONFIG_FILE: ClassVar[str] = 'harness.yaml'`
     - `PROPOSED_BY: ClassVar[str] = 'scan'`
     - `NO_CATALOGUE_VERSION: ClassVar[str] = 'none'`
     - `NO_TOOL: ClassVar[str] = 'none'`
     - `NON_INTERACTIVE: ClassVar[str] = 'The interview needs a person: run hscaffold interview in a terminal.'`
     - `NO_CONFIG: ClassVar[str] = 'No harness.yaml: run hscaffold init, then hscaffold upgrade, to install the interview skill.'`
     - `NO_CATALOGUE: ClassVar[str] = 'The question catalogue is not shipped yet, so the record lists no topic.'`
     - `RECORD_KEPT: ClassVar[str] = '{path} already exists and is kept as it is.'`
     - `RECORD_CREATED: ClassVar[str] = 'Created {path}.'`
     - `SKILL_WRITTEN: ClassVar[str] = 'Wrote {path}.'`
     - `NOTHING_FOUND: ClassVar[str] = 'The scan found nothing it recognises.'`
     - `PROPOSAL: ClassVar[str] = '{key}: {value} (Proposed, from {source})'`
     - `NEXT_STEP: ClassVar[str] = 'Next: start the interview skill in {tool}.'`
   - `def __init__(self, roots: ScopeRoots, engine_version: str, tool: Optional[AiToolId] = None, source: Optional[QuestionSource] = None, today: Optional[date] = None, toolset: Optional[Toolset] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`. The defaults are `date.today()`, a new `Toolset()` and a new `TerminalConsole()`.
   - `def interview(self) -> ExitCode` does, in order:
     1. When `self.console.probe.is_interactive()` is False, it logs at ERROR and raises `SETerminalNonInteractiveError` (`hscaffold.terminal.exceptions`, `EXIT_CODE` USAGE) with `NON_INTERACTIVE`. Nothing is read or written.
     2. `config` is `HarnessConfigFile().load(roots.project / CONFIG_FILE)` when that file exists, else None.
     3. `ProposalScan(roots.project)` gives `findings()` and `holds_project()`, before anything is written.
     4. With a config:
        - an empty `config.ai_tools`, or a `tool` not among the `id`s of `config.ai_tools`, raises `SEInterviewToolMissing`, whose message names the values of `AiToolId`;
        - otherwise `InterviewSkillInstall(roots, engine_version, toolset).install(config, tool)` runs, and one `SKILL_WRITTEN` line is printed per path.

        Without a config, the `NO_CONFIG` line is printed and no skill is written.
     5. The record is at `roots.project / InterviewRecordFile.RECORD_PATH` (`docs/INTERVIEW.md`).
        - When it exists, the `RECORD_KEPT` line is printed and the file is untouched.
        - Otherwise the record is built with `AnswerRecorder().begin(...)`:
          - `project_name`: `config.project.name`, else `roots.project.name`;
          - `catalogue_version`: `source.catalogue_version()`, else `NO_CATALOGUE_VERSION`;
          - `ai_tool`: `tool.value`, else the first `config.ai_tools` id value, else `NO_TOOL`;
          - `started`: `today`;
          - `topics`: `source.topics()`, else `[]`.
        - Each finding is then proposed on every source question with the same `harness_key`, with `propose(record, question, finding.value, PROPOSED_BY, finding.source, today)`.
        - The record is written with `InterviewRecordFile().write`, and the `RECORD_CREATED` line is printed. Without a source, the `NO_CATALOGUE` line is printed too.
     6. One `PROPOSAL` line is printed per finding. When `holds_project()` is True and there is no finding, the `NOTHING_FOUND` line is printed.
     7. With a config, one `NEXT_STEP` line is printed per tool interviewed, with its id value.
     8. It returns `ExitCode.SUCCESS`.

     Lines are printed through `console.line` or `console.write`. Tests look for these texts as substrings of the output.

   It relies on:
   - `hscaffold.modules.setup.interviews.sources.interview_source.QuestionSource` (Protocol: `catalogue_version() -> str`, `topics() -> List[InterviewTopic]`, `questions(topic_id) -> List[InterviewQuestion]`);
   - `hscaffold.modules.setup.interviews.answers.interview_answer_recorder.AnswerRecorder` (`begin`, `propose`);
   - `hscaffold.modules.setup.interviews.records.interview_record_file.InterviewRecordFile` (`RECORD_PATH`, `write`);
   - `hscaffold.modules.setup.interviews.proposals.interview_proposal_scan.ProposalScan` (`findings() -> List[ScanFinding]`, `holds_project() -> bool`);
   - `hscaffold.modules.setup.interviews.skills.interview_skill_install.InterviewSkillInstall` (`install(config, tool) -> List[str]`);
   - `hscaffold.modules.setup.interviews.exceptions.SEInterviewToolMissing` (`EXIT_CODE` USAGE);
   - `hscaffold.config.harness_config_file.HarnessConfigFile` (`load(path) -> HarnessConfig`);
   - `ScopeRoots` (`project`, `home`, `of(scope)`).
2. `hscaffold.commands.interviews.interview`: `class InterviewCommand(LifecycleCommand)` (`hscaffold.commands.lifecycle.LifecycleCommand`, with `_roots()` and `_leave(ctx, code)`).
   - Constants:
     - `NAME: ClassVar[str] = 'interview'`
     - `HELP: ClassVar[str] = 'Start the requirements interview: install its skill, create INTERVIEW.md and propose what the folder shows.'`
     - `TOOL_HELP: ClassVar[str] = 'AI coding tool to interview with, one of the ai-tools of harness.yaml. Every one when omitted.'`
   - `def __init__(self, version: Optional[PackageVersion] = None, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.
   - `def callback(self) -> Callable[..., None]` returns `self.interview`.
   - `def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option('--tool', help=InterviewCommand.TOOL_HELP)] = None) -> None` calls `Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).interview()`, then `self._leave(ctx, code)`. It holds no branch.
   - `HscaffoldCommand.application()` (`src/hscaffold/commands/hscaffold.py`) registers it with `InterviewCommand(version=self.version).register(app)`, after doctor.
   - `SETerminalNonInteractiveError` reaches `ErrorReport.guard`, which exits with code 2.
3. The test helper `tests/setup/interviews/sample_source.py`, written by a sibling test task of the same wave: `class SampleQuestionSource`, which satisfies `QuestionSource`.
   - `catalogue_version()` returns `'1'`.
   - Its topics: `FT-01` 'Product vision' (functional), `TT-01` 'Languages' (technical), `TT-02` 'Git host' (technical).
   - Its questions:
     - `FT-01.1` 'What does the product do?': no option, position 1 of 1.
     - `TT-01.1` 'Which languages will the project use?': options `python` 'Python' (recommended) and `typescript` 'TypeScript'; harness_key `languages`; position 1 of 2.
     - `TT-02.1` 'Which Git host will the project use?': options `github` 'GitHub' (recommended), `gitlab` 'GitLab' and `bitbucket` 'Bitbucket'; harness_key `git.host`; position 2 of 2.

### <a id="k24"></a>K24: READMEs of the setup module, the commands, the interview models and the contract tests

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K07](#k07), [K10](#k10), [K11](#k11), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20), [K21](#k21), [K22](#k22), [K25](#k25) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/README.md`
- `src/hscaffold/modules/setup/.graphify/`
- `src/hscaffold/commands/README.md`
- `src/hscaffold/commands/.graphify/`
- `src/hscaffold/models/interviews/README.md`
- `src/hscaffold/models/interviews/.graphify/`
- `tests/contracts/README.md`
- `tests/contracts/.graphify/`
- `src/hscaffold/modules/lifecycle/README.md`
- `src/hscaffold/modules/lifecycle/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/modules/setup`, `--folder src/hscaffold/commands`, `--folder src/hscaffold/models/interviews` and `--folder tests/contracts` each print nothing.

**Brief:**

Write or update four READMEs, with the shape of the `readme` skill (`.claude/skills/readme/`, TKT-29): the root README's header, the sections in order, prose on how the folder works, a Mermaid diagram and a fresh graph (`python3 .claude/scripts/docs/readmes.py graph --folder <folder>`).
- `src/hscaffold/modules/setup/README.md`: the interview of `interviews/`:
  - the flow of `hscaffold interview`;
  - the read-only proposal scan;
  - the skill install;
  - the answer recorder;
  - `docs/INTERVIEW.md` and its sections;
  - the plain question screen;
  - the `QuestionSource` that T2.10's catalogue will fill;
  - a Mermaid flowchart of the start.
- `src/hscaffold/commands/README.md`: the `interview` command, in `commands/interviews/`.
- `src/hscaffold/models/interviews/README.md`, new: the answer, topic, record, question, option, finding and marker models, their states and their rules.
- `tests/contracts/README.md`: the new `interview_skills` contract.

Link the specifications by their IDs:
- [📝 UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)
- [📝 UC-F11-02](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md)
- [📝 UC-F11-03](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)
- [📝 UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md)
- [📏 BR-F11-01](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)
- [📏 BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)
- [📏 BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)
- [🗃️ E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)
- [🗃️ E-F11-04](docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md)
- [🖥️ S-F11-01](docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md)
- [📜 D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md)

Describe the code as it is. Do not touch the container READMEs (`src/hscaffold/README.md`, `src/hscaffold/models/README.md`, `src/hscaffold/modules/README.md`): `ticket_tree.py integrate` redraws them. If `readmes.py check` names another folder of this ticket, report it in `blocked_by`. Use plain British English, no em dash.

Also `src/hscaffold/modules/lifecycle/README.md` and its graph: the run changed `src/hscaffold/modules/lifecycle/upgrades/upgrade_scope_render.py` (K07's blocker), so its README says what changed there and its graph is drawn again (TKT-29).

### <a id="k25"></a>K25: Entity-folder names for the interview: QuestionOption and the interview tests renamed

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K02](#k02), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K16](#k16) | [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/interviews/questions/options/option.py`
- `src/hscaffold/models/interviews/questions/options/question_option.py`
- `src/hscaffold/models/interviews/questions/question.py`
- `tests/conventions/helpers.py`
- `tests/models/interviews/questions/test_question.py`
- `tests/models/interviews/questions/options/test_option.py`
- `tests/models/interviews/questions/options/test_question_option.py`
- `tests/setup/interviews/sample_source.py`
- `tests/setup/interviews/answers/test_answer_recorder.py`
- `tests/setup/interviews/answers/test_interview_answer_recorder.py`
- `tests/setup/interviews/records/test_record_file.py`
- `tests/setup/interviews/records/test_interview_record_file.py`
- `tests/setup/interviews/questions/test_question_screen.py`
- `tests/setup/interviews/questions/test_interview_question_screen.py`
- `tests/setup/interviews/proposals/test_proposal_scan.py`
- `tests/setup/interviews/proposals/test_interview_proposal_scan.py`
- `tests/setup/interviews/skills/test_skill_install.py`
- `tests/setup/interviews/skills/test_interview_skill_install.py`

**Done when:** `uv run pytest tests/models/interviews tests/conventions -n 2` passes; `grep -rn 'options\.option\b' src tests` prints nothing; NO_ENTITY_FOLDERS is as on develop.

**Brief:**

Bring the files of the interview to the entity-folder rule (D580, AGENT.md "One folder per entity"), as `models/managed/manifests/entries/manifest_entry.py` does: a file in a part folder of an entity starts with the entity's name. The person chose renaming over exempting the folders (plan change after the stop of wave 3).

1. `git mv` `src/hscaffold/models/interviews/questions/options/option.py` to `question_option.py` in the same folder, and change the import in `src/hscaffold/models/interviews/questions/question.py`. The class and its docstring do not change.
2. Remove the line `"src/hscaffold/models/interviews/questions/options": ...` that K16 added to `NO_ENTITY_FOLDERS` in `tests/conventions/helpers.py`, and nothing else of that file.
3. `git mv` each test module to its new name and change its imports, and the imports of `tests/models/interviews/questions/test_question.py` and `tests/setup/interviews/sample_source.py`: test_option.py to test_question_option.py, test_answer_recorder.py to test_interview_answer_recorder.py, test_record_file.py to test_interview_record_file.py, test_question_screen.py to test_interview_question_screen.py, test_proposal_scan.py to test_interview_proposal_scan.py, test_skill_install.py to test_interview_skill_install.py. Change no assertion: the tests of modules K17 to K20 have not been built yet still fail on their import, as tests written first do.

Interface written in full:
`QuestionOption` moves, unchanged, to `hscaffold.models.interviews.questions.options.question_option`; `hscaffold.models.interviews.questions.options.option` no longer exists. The test modules of the interview are named after their entity: `tests/models/interviews/questions/options/test_question_option.py`, `tests/setup/interviews/answers/test_interview_answer_recorder.py`, `tests/setup/interviews/records/test_interview_record_file.py`, `tests/setup/interviews/questions/test_interview_question_screen.py`, `tests/setup/interviews/proposals/test_interview_proposal_scan.py` and `tests/setup/interviews/skills/test_interview_skill_install.py`, and they import `hscaffold.modules.setup.interviews.answers.interview_answer_recorder.AnswerRecorder`, `hscaffold.modules.setup.interviews.records.interview_record_file.InterviewRecordFile`, `hscaffold.modules.setup.interviews.questions.interview_question_screen.QuestionScreen`, `hscaffold.modules.setup.interviews.proposals.interview_proposal_scan.ProposalScan` and `hscaffold.modules.setup.interviews.skills.interview_skill_install.InterviewSkillInstall`. `NO_ENTITY_FOLDERS` of `tests/conventions/helpers.py` holds only `src/hscaffold/runnables/factories` again.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the interview record models: answers, topics and records",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/interviews/answers/test_answer.py",
      "tests/models/interviews/answers/test_enums.py",
      "tests/models/interviews/topics/test_topic.py",
      "tests/models/interviews/topics/test_enums.py",
      "tests/models/interviews/records/test_record.py",
      "tests/models/interviews/records/test_enums.py"
    ],
    "brief": "Write the tests, before the code, of the Pydantic models that hold the interview record: `InterviewAnswer`, `InterviewTopic`, `InterviewRecord` and their enums, as pinned in the interface. Write one `Test<Model>` class per file with the six tests AGENT.md requires (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`), plus one `TestEnums` per `enums.py`. Add the behaviour tests the specifications ask for, named as sentences, with `pytest.mark.parametrize` and the exact exception:\n- an `answered` answer with no author or no text is refused, BR-F11-03;\n- a `proposed` answer with no `proposed_by` is refused;\n- an `open` or `not-applicable` answer or topic with no reason is refused, and with a reason it is accepted (BR-F11-01, criterion 4);\n- an answer of another topic or a duplicate answer id in a topic is refused;\n- a duplicate topic in a record is refused;\n- `decisions`, `proposals`, `open_topics` and `not_applicable_topics` give what E-F11-01 lists;\n- the kebab-case aliases (`given-by`, `harness-key`, `catalogue-version`, `ai-tool`, `project-name`) are what `model_dump(by_alias=True)` writes and what validation reads.\n\nThe specifications are [E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md), [E-F11-04](docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md), [BR-F11-01](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md) and [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md).\n\nRules: follow the Tests section of AGENT.md: no `__init__.py`, no mocks. See `tests/models/lifecycle/changes/test_change.py` for the house style. The code does not exist yet, so the tests fail on import until K10 lands.\n\nInterface (the tests and the code meet on it): Package `hscaffold.models.interviews` (`src/hscaffold/models/interviews/`).\n\nShared rules for every model:\n- Pydantic v2 `BaseModel`; never logs; no `@classmethod`.\n- `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`, as `hscaffold.models.managed.manifests.manifest.Manifest` declares it. Python builds the models by field name, and files use the kebab-case aliases.\n- Every field has `Field(description=...)` and a `validate_<field>` `@field_validator(mode='before')` that raises its own exception.\n- Strings are stripped and an empty one is refused. `None` becomes the default when the field has one. `bool` is refused where a number is expected.\n- Exceptions use the constructor of `hscaffold.exceptions.SEInvalidModelException`.\n\n1. `hscaffold.models.interviews.answers.enums`: `@unique class AnswerState(StrEnum)` with `ANSWERED = 'answered'`, `NOT_APPLICABLE = 'not-applicable'`, `OPEN = 'open'`, `PROPOSED = 'proposed'`.\n2. `hscaffold.models.interviews.answers.answer`: `class InterviewAnswer(BaseModel)`. Fields in this order:\n   - `id: str`: `<topic id>.<n>`, where n is a positive integer and there is no whitespace, e.g. `TT-02.1`. Otherwise `SEInterviewAnswerInvalidId`.\n   - `question: str`\n   - `answer: Optional[str] = None`\n   - `option: Optional[str] = None`: an option id, or `free`.\n   - `state: AnswerState`\n   - `given_by: Optional[str] = None`\n   - `proposed_by: Optional[str] = None`: `agent`, `scan` or a pack id.\n   - `source: Optional[str] = None`: a file, optionally followed by `:<line>`.\n   - `on: date`: a `date` or an ISO 8601 date string. A `datetime` is refused.\n   - `harness_key: Optional[str] = None`: no whitespace.\n   - `reason: Optional[str] = None`\n\n   `@property def topic_id(self) -> str` gives the id before its last `.`.\n\n   `@model_validator(mode='after')` refuses:\n   - `answered` with no `answer`: `SEInterviewAnswerNoText`;\n   - `answered` with no `given_by`: `SEInterviewAnswerNoAuthor`;\n   - `proposed` with no `answer`: `SEInterviewAnswerNoText`;\n   - `proposed` with no `proposed_by`: `SEInterviewAnswerNoSource`;\n   - `open` or `not-applicable` with no `reason`: `SEInterviewAnswerNoReason`.\n\n   Exceptions are in `hscaffold.models.interviews.answers.exceptions`, file `interview_answer_exceptions.py`, re-exported by its `__init__.py` in a sorted `__all__`. `SEInvalidInterviewAnswerException(SEInvalidModelException)` comes first, then its subclasses, sorted by name: `SEInterviewAnswerInvalidAnswer`, `SEInterviewAnswerInvalidGivenBy`, `SEInterviewAnswerInvalidHarnessKey`, `SEInterviewAnswerInvalidId`, `SEInterviewAnswerInvalidOn`, `SEInterviewAnswerInvalidOption`, `SEInterviewAnswerInvalidProposedBy`, `SEInterviewAnswerInvalidQuestion`, `SEInterviewAnswerInvalidReason`, `SEInterviewAnswerInvalidSource`, `SEInterviewAnswerInvalidState`, `SEInterviewAnswerNoAuthor`, `SEInterviewAnswerNoReason`, `SEInterviewAnswerNoSource`, `SEInterviewAnswerNoText`.\n3. `hscaffold.models.interviews.topics.enums`, in this order:\n   - `@unique class InterviewPart(StrEnum)` with `FUNCTIONAL = 'functional'`, `TECHNICAL = 'technical'`;\n   - `@unique class TopicState(StrEnum)` with `ANSWERED = 'answered'`, `IN_PROGRESS = 'in-progress'`, `NOT_APPLICABLE = 'not-applicable'`, `OPEN = 'open'`, `PENDING = 'pending'`, `TO_REVIEW = 'to-review'`.\n4. `hscaffold.models.interviews.topics.topic`: `class InterviewTopic(BaseModel)`. Fields:\n   - `id: str`: no whitespace and no `.`, e.g. `TT-02`.\n   - `title: str`\n   - `part: InterviewPart`\n   - `state: TopicState = TopicState.PENDING`\n   - `reason: Optional[str] = None`\n   - `answers: List[InterviewAnswer] = []`\n\n   `@model_validator(mode='after')` refuses:\n   - `open` or `not-applicable` with no reason: `SEInterviewTopicNoReason`;\n   - an answer whose `topic_id` is not `id`: `SEInterviewTopicForeignAnswer`;\n   - two answers with one id: `SEInterviewTopicDuplicateAnswer`.\n\n   Exceptions are in `hscaffold.models.interviews.topics.exceptions`, file `interview_topic_exceptions.py`. `SEInvalidInterviewTopicException(SEInvalidModelException)` comes first, then, sorted: `SEInterviewTopicDuplicateAnswer`, `SEInterviewTopicForeignAnswer`, `SEInterviewTopicInvalidAnswers`, `SEInterviewTopicInvalidId`, `SEInterviewTopicInvalidPart`, `SEInterviewTopicInvalidReason`, `SEInterviewTopicInvalidState`, `SEInterviewTopicInvalidTitle`, `SEInterviewTopicNoReason`.\n5. `hscaffold.models.interviews.records.enums`: `@unique class RecordStatus(StrEnum)` with `CONFIRMED = 'confirmed'`, `DRAFT = 'draft'`, `IN_REVIEW = 'in-review'`.\n6. `hscaffold.models.interviews.records.record`: `class InterviewRecord(BaseModel)`. Fields:\n   - `project_name: str`\n   - `status: RecordStatus = RecordStatus.DRAFT`\n   - `catalogue_version: str`: an int (never a bool) becomes its string.\n   - `started: date`\n   - `ai_tool: str`\n   - `topics: List[InterviewTopic] = []`\n\n   `@model_validator(mode='after')` refuses a duplicate topic id with `SEInterviewRecordDuplicateTopic`.\n\n   Public members:\n   - `@property decisions -> List[InterviewTopic]`: the `answered` topics, sorted by id;\n   - `@property proposals -> List[InterviewAnswer]`: every `proposed` answer, in topic order;\n   - `@property open_topics -> List[InterviewTopic]`: sorted by id;\n   - `@property not_applicable_topics -> List[InterviewTopic]`: sorted by id;\n   - `def topic(self, topic_id: str) -> Optional[InterviewTopic]`.\n\n   Exceptions are in `hscaffold.models.interviews.records.exceptions`, file `interview_record_exceptions.py`. `SEInvalidInterviewRecordException(SEInvalidModelException)` comes first, then, sorted: `SEInterviewRecordDuplicateTopic`, `SEInterviewRecordInvalidAiTool`, `SEInterviewRecordInvalidCatalogueVersion`, `SEInterviewRecordInvalidProjectName`, `SEInterviewRecordInvalidStarted`, `SEInterviewRecordInvalidStatus`, `SEInterviewRecordInvalidTopics`.",
    "done_when": "`uv run pytest tests/models/interviews/answers tests/models/interviews/topics tests/models/interviews/records -n 2` collects every test and fails only because `hscaffold.models.interviews` does not exist yet; `uv run ruff check tests/models/interviews` and `uv run ruff format --check tests/models/interviews` pass.",
    "interface": "Package `hscaffold.models.interviews` (`src/hscaffold/models/interviews/`).\n\nShared rules for every model:\n- Pydantic v2 `BaseModel`; never logs; no `@classmethod`.\n- `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`, as `hscaffold.models.managed.manifests.manifest.Manifest` declares it. Python builds the models by field name, and files use the kebab-case aliases.\n- Every field has `Field(description=...)` and a `validate_<field>` `@field_validator(mode='before')` that raises its own exception.\n- Strings are stripped and an empty one is refused. `None` becomes the default when the field has one. `bool` is refused where a number is expected.\n- Exceptions use the constructor of `hscaffold.exceptions.SEInvalidModelException`.\n\n1. `hscaffold.models.interviews.answers.enums`: `@unique class AnswerState(StrEnum)` with `ANSWERED = 'answered'`, `NOT_APPLICABLE = 'not-applicable'`, `OPEN = 'open'`, `PROPOSED = 'proposed'`.\n2. `hscaffold.models.interviews.answers.answer`: `class InterviewAnswer(BaseModel)`. Fields in this order:\n   - `id: str`: `<topic id>.<n>`, where n is a positive integer and there is no whitespace, e.g. `TT-02.1`. Otherwise `SEInterviewAnswerInvalidId`.\n   - `question: str`\n   - `answer: Optional[str] = None`\n   - `option: Optional[str] = None`: an option id, or `free`.\n   - `state: AnswerState`\n   - `given_by: Optional[str] = None`\n   - `proposed_by: Optional[str] = None`: `agent`, `scan` or a pack id.\n   - `source: Optional[str] = None`: a file, optionally followed by `:<line>`.\n   - `on: date`: a `date` or an ISO 8601 date string. A `datetime` is refused.\n   - `harness_key: Optional[str] = None`: no whitespace.\n   - `reason: Optional[str] = None`\n\n   `@property def topic_id(self) -> str` gives the id before its last `.`.\n\n   `@model_validator(mode='after')` refuses:\n   - `answered` with no `answer`: `SEInterviewAnswerNoText`;\n   - `answered` with no `given_by`: `SEInterviewAnswerNoAuthor`;\n   - `proposed` with no `answer`: `SEInterviewAnswerNoText`;\n   - `proposed` with no `proposed_by`: `SEInterviewAnswerNoSource`;\n   - `open` or `not-applicable` with no `reason`: `SEInterviewAnswerNoReason`.\n\n   Exceptions are in `hscaffold.models.interviews.answers.exceptions`, file `interview_answer_exceptions.py`, re-exported by its `__init__.py` in a sorted `__all__`. `SEInvalidInterviewAnswerException(SEInvalidModelException)` comes first, then its subclasses, sorted by name: `SEInterviewAnswerInvalidAnswer`, `SEInterviewAnswerInvalidGivenBy`, `SEInterviewAnswerInvalidHarnessKey`, `SEInterviewAnswerInvalidId`, `SEInterviewAnswerInvalidOn`, `SEInterviewAnswerInvalidOption`, `SEInterviewAnswerInvalidProposedBy`, `SEInterviewAnswerInvalidQuestion`, `SEInterviewAnswerInvalidReason`, `SEInterviewAnswerInvalidSource`, `SEInterviewAnswerInvalidState`, `SEInterviewAnswerNoAuthor`, `SEInterviewAnswerNoReason`, `SEInterviewAnswerNoSource`, `SEInterviewAnswerNoText`.\n3. `hscaffold.models.interviews.topics.enums`, in this order:\n   - `@unique class InterviewPart(StrEnum)` with `FUNCTIONAL = 'functional'`, `TECHNICAL = 'technical'`;\n   - `@unique class TopicState(StrEnum)` with `ANSWERED = 'answered'`, `IN_PROGRESS = 'in-progress'`, `NOT_APPLICABLE = 'not-applicable'`, `OPEN = 'open'`, `PENDING = 'pending'`, `TO_REVIEW = 'to-review'`.\n4. `hscaffold.models.interviews.topics.topic`: `class InterviewTopic(BaseModel)`. Fields:\n   - `id: str`: no whitespace and no `.`, e.g. `TT-02`.\n   - `title: str`\n   - `part: InterviewPart`\n   - `state: TopicState = TopicState.PENDING`\n   - `reason: Optional[str] = None`\n   - `answers: List[InterviewAnswer] = []`\n\n   `@model_validator(mode='after')` refuses:\n   - `open` or `not-applicable` with no reason: `SEInterviewTopicNoReason`;\n   - an answer whose `topic_id` is not `id`: `SEInterviewTopicForeignAnswer`;\n   - two answers with one id: `SEInterviewTopicDuplicateAnswer`.\n\n   Exceptions are in `hscaffold.models.interviews.topics.exceptions`, file `interview_topic_exceptions.py`. `SEInvalidInterviewTopicException(SEInvalidModelException)` comes first, then, sorted: `SEInterviewTopicDuplicateAnswer`, `SEInterviewTopicForeignAnswer`, `SEInterviewTopicInvalidAnswers`, `SEInterviewTopicInvalidId`, `SEInterviewTopicInvalidPart`, `SEInterviewTopicInvalidReason`, `SEInterviewTopicInvalidState`, `SEInterviewTopicInvalidTitle`, `SEInterviewTopicNoReason`.\n5. `hscaffold.models.interviews.records.enums`: `@unique class RecordStatus(StrEnum)` with `CONFIRMED = 'confirmed'`, `DRAFT = 'draft'`, `IN_REVIEW = 'in-review'`.\n6. `hscaffold.models.interviews.records.record`: `class InterviewRecord(BaseModel)`. Fields:\n   - `project_name: str`\n   - `status: RecordStatus = RecordStatus.DRAFT`\n   - `catalogue_version: str`: an int (never a bool) becomes its string.\n   - `started: date`\n   - `ai_tool: str`\n   - `topics: List[InterviewTopic] = []`\n\n   `@model_validator(mode='after')` refuses a duplicate topic id with `SEInterviewRecordDuplicateTopic`.\n\n   Public members:\n   - `@property decisions -> List[InterviewTopic]`: the `answered` topics, sorted by id;\n   - `@property proposals -> List[InterviewAnswer]`: every `proposed` answer, in topic order;\n   - `@property open_topics -> List[InterviewTopic]`: sorted by id;\n   - `@property not_applicable_topics -> List[InterviewTopic]`: sorted by id;\n   - `def topic(self, topic_id: str) -> Optional[InterviewTopic]`.\n\n   Exceptions are in `hscaffold.models.interviews.records.exceptions`, file `interview_record_exceptions.py`. `SEInvalidInterviewRecordException(SEInvalidModelException)` comes first, then, sorted: `SEInterviewRecordDuplicateTopic`, `SEInterviewRecordInvalidAiTool`, `SEInterviewRecordInvalidCatalogueVersion`, `SEInterviewRecordInvalidProjectName`, `SEInterviewRecordInvalidStarted`, `SEInterviewRecordInvalidStatus`, `SEInterviewRecordInvalidTopics`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the question and option models of S-F11-01",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/interviews/questions/test_question.py",
      "tests/models/interviews/questions/options/test_option.py"
    ],
    "brief": "Write the tests, before the code, of `InterviewQuestion` and `QuestionOption`, the question as the screen asks it, as pinned in the interface. Write one `Test<Model>` class per file with the six model tests of AGENT.md, plus behaviour tests named as sentences:\n- a question has zero options (a free answer only) or two to four, and one or five options are refused (BR-F11-04);\n- the recommended option must come first, and the proposed one before it when there is one;\n- at most one option is recommended and at most one is proposed;\n- duplicate option ids are refused;\n- an option id `free` is refused;\n- `position` cannot exceed `total`;\n- the question id must start with its topic id and a `.`.\n\nThe specifications are [BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md), [S-F11-01](docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md), [UC-F11-03](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md) and [UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md), where a proposal comes first.\n\nRules: follow the Tests section of AGENT.md, with no mocks and no `__init__.py`. `InterviewPart` comes from `hscaffold.models.interviews.topics.enums`, which K10 builds.\n\nInterface (the tests and the code meet on it): These models follow the shared model rules of `hscaffold.models.interviews`:\n- Pydantic v2; never logs; no `@classmethod`.\n- `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`, as `Manifest` declares it.\n- Every field has a `Field(description=...)` and a `validate_<field>` `@field_validator(mode='before')` raising its own exception.\n- Strings are stripped, and empty ones are refused. `None` becomes the default. `bool` is refused where a number is expected.\n\nThey use `InterviewPart` of `hscaffold.models.interviews.topics.enums` (`FUNCTIONAL = 'functional'`, `TECHNICAL = 'technical'`).\n\n1. `hscaffold.models.interviews.questions.options.option`: `class QuestionOption(BaseModel)`.\n   - `FREE_ID: ClassVar[str] = 'free'`.\n   - Fields:\n     - `id: str`: no whitespace, never `FREE_ID`, otherwise `SEQuestionOptionInvalidId`.\n     - `label: str`\n     - `description: Optional[str] = None`\n     - `recommended: bool = False`: a non-bool is refused.\n     - `proposed_from: Optional[str] = None`: the source of a proposal.\n   - `@property def is_proposed(self) -> bool`: `proposed_from is not None`.\n\n   Exceptions are in `hscaffold.models.interviews.questions.options.exceptions`, file `question_option_exceptions.py`, re-exported in a sorted `__all__`. `SEInvalidQuestionOptionException(SEInvalidModelException)` comes first, then, sorted: `SEQuestionOptionInvalidDescription`, `SEQuestionOptionInvalidId`, `SEQuestionOptionInvalidLabel`, `SEQuestionOptionInvalidProposedFrom`, `SEQuestionOptionInvalidRecommended`.\n2. `hscaffold.models.interviews.questions.question`: `class InterviewQuestion(BaseModel)`.\n   - `OPTIONS_MIN: ClassVar[int] = 2` and `OPTIONS_MAX: ClassVar[int] = 4`.\n   - Fields:\n     - `id: str`: `<topic id>.<n>`, e.g. `TT-02.1`.\n     - `topic_id: str`\n     - `topic_title: str`\n     - `part: InterviewPart`\n     - `position: int`: at least 1, the topic's rank in its part.\n     - `total: int`: at least 1, the number of topics of the part.\n     - `text: str`\n     - `options: List[QuestionOption] = []`\n     - `harness_key: Optional[str] = None`: no whitespace.\n   - `@model_validator(mode='after')` refuses:\n     - an `id` that does not start with `topic_id + '.'`: `SEInterviewQuestionInvalidId`;\n     - `position > total`: `SEInterviewQuestionInvalidPosition`;\n     - an option count that is neither 0 nor in `[OPTIONS_MIN, OPTIONS_MAX]`: `SEInterviewQuestionOptionCount`;\n     - two options with one id: `SEInterviewQuestionDuplicateOption`;\n     - more than one recommended or more than one proposed option: `SEInterviewQuestionOptionOrder`;\n     - a proposed option that is not first, or, when no option is proposed, a recommended option that is not first: `SEInterviewQuestionOptionOrder`.\n   - `@property def recommended(self) -> Optional[QuestionOption]` and `@property def proposal(self) -> Optional[QuestionOption]`.\n\n   Exceptions are in `hscaffold.models.interviews.questions.exceptions`, file `interview_question_exceptions.py`. `SEInvalidInterviewQuestionException(SEInvalidModelException)` comes first, then, sorted: `SEInterviewQuestionDuplicateOption`, `SEInterviewQuestionInvalidHarnessKey`, `SEInterviewQuestionInvalidId`, `SEInterviewQuestionInvalidOptions`, `SEInterviewQuestionInvalidPart`, `SEInterviewQuestionInvalidPosition`, `SEInterviewQuestionInvalidText`, `SEInterviewQuestionInvalidTopicId`, `SEInterviewQuestionInvalidTopicTitle`, `SEInterviewQuestionInvalidTotal`, `SEInterviewQuestionOptionCount`, `SEInterviewQuestionOptionOrder`.",
    "done_when": "`uv run pytest tests/models/interviews/questions -n 2` collects every test and fails only because the modules under test do not exist yet; `uv run ruff check tests/models/interviews/questions` and `uv run ruff format --check tests/models/interviews/questions` pass.",
    "interface": "These models follow the shared model rules of `hscaffold.models.interviews`:\n- Pydantic v2; never logs; no `@classmethod`.\n- `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`, as `Manifest` declares it.\n- Every field has a `Field(description=...)` and a `validate_<field>` `@field_validator(mode='before')` raising its own exception.\n- Strings are stripped, and empty ones are refused. `None` becomes the default. `bool` is refused where a number is expected.\n\nThey use `InterviewPart` of `hscaffold.models.interviews.topics.enums` (`FUNCTIONAL = 'functional'`, `TECHNICAL = 'technical'`).\n\n1. `hscaffold.models.interviews.questions.options.option`: `class QuestionOption(BaseModel)`.\n   - `FREE_ID: ClassVar[str] = 'free'`.\n   - Fields:\n     - `id: str`: no whitespace, never `FREE_ID`, otherwise `SEQuestionOptionInvalidId`.\n     - `label: str`\n     - `description: Optional[str] = None`\n     - `recommended: bool = False`: a non-bool is refused.\n     - `proposed_from: Optional[str] = None`: the source of a proposal.\n   - `@property def is_proposed(self) -> bool`: `proposed_from is not None`.\n\n   Exceptions are in `hscaffold.models.interviews.questions.options.exceptions`, file `question_option_exceptions.py`, re-exported in a sorted `__all__`. `SEInvalidQuestionOptionException(SEInvalidModelException)` comes first, then, sorted: `SEQuestionOptionInvalidDescription`, `SEQuestionOptionInvalidId`, `SEQuestionOptionInvalidLabel`, `SEQuestionOptionInvalidProposedFrom`, `SEQuestionOptionInvalidRecommended`.\n2. `hscaffold.models.interviews.questions.question`: `class InterviewQuestion(BaseModel)`.\n   - `OPTIONS_MIN: ClassVar[int] = 2` and `OPTIONS_MAX: ClassVar[int] = 4`.\n   - Fields:\n     - `id: str`: `<topic id>.<n>`, e.g. `TT-02.1`.\n     - `topic_id: str`\n     - `topic_title: str`\n     - `part: InterviewPart`\n     - `position: int`: at least 1, the topic's rank in its part.\n     - `total: int`: at least 1, the number of topics of the part.\n     - `text: str`\n     - `options: List[QuestionOption] = []`\n     - `harness_key: Optional[str] = None`: no whitespace.\n   - `@model_validator(mode='after')` refuses:\n     - an `id` that does not start with `topic_id + '.'`: `SEInterviewQuestionInvalidId`;\n     - `position > total`: `SEInterviewQuestionInvalidPosition`;\n     - an option count that is neither 0 nor in `[OPTIONS_MIN, OPTIONS_MAX]`: `SEInterviewQuestionOptionCount`;\n     - two options with one id: `SEInterviewQuestionDuplicateOption`;\n     - more than one recommended or more than one proposed option: `SEInterviewQuestionOptionOrder`;\n     - a proposed option that is not first, or, when no option is proposed, a recommended option that is not first: `SEInterviewQuestionOptionOrder`.\n   - `@property def recommended(self) -> Optional[QuestionOption]` and `@property def proposal(self) -> Optional[QuestionOption]`.\n\n   Exceptions are in `hscaffold.models.interviews.questions.exceptions`, file `interview_question_exceptions.py`. `SEInvalidInterviewQuestionException(SEInvalidModelException)` comes first, then, sorted: `SEInterviewQuestionDuplicateOption`, `SEInterviewQuestionInvalidHarnessKey`, `SEInterviewQuestionInvalidId`, `SEInterviewQuestionInvalidOptions`, `SEInterviewQuestionInvalidPart`, `SEInterviewQuestionInvalidPosition`, `SEInterviewQuestionInvalidText`, `SEInterviewQuestionInvalidTopicId`, `SEInterviewQuestionInvalidTopicTitle`, `SEInterviewQuestionInvalidTotal`, `SEInterviewQuestionOptionCount`, `SEInterviewQuestionOptionOrder`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the scan finding and marker models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/interviews/findings/test_finding.py",
      "tests/models/interviews/markers/test_marker.py"
    ],
    "brief": "Write the tests, before the code, of `ScanFinding`, a fact the read-only scan found, and `ScanMarker`, one row of the scan's YAML catalogue, as pinned in the interface. Write one `Test<Model>` class per file with the six model tests of AGENT.md, plus these behaviour tests:\n- a marker file that is absolute or climbs out with `..` is refused;\n- a harness key with whitespace is refused;\n- the kebab-case alias `harness-key` is read and written.\n\nThe specification is [UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md): each finding is a proposal with its source file, for the `harness.yaml` key of its topic.\n\nRules: follow the Tests section of AGENT.md.\n\nInterface (the tests and the code meet on it): These models follow the shared model rules of `hscaffold.models.interviews`:\n- Pydantic v2; never logs; no `@classmethod`.\n- `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`, as `Manifest` declares it.\n- Every field has a `Field(description=...)` and a `validate_<field>` `@field_validator(mode='before')` raising its own exception.\n- Strings are stripped, and empty ones are refused.\n\n1. `hscaffold.models.interviews.findings.finding`: `class ScanFinding(BaseModel)`. Fields:\n   - `harness_key: str`: no whitespace, e.g. `languages`.\n   - `value: str`: e.g. `python`.\n   - `source: str`: a relative path with `/` separators, optionally followed by `:<line>`, e.g. `pyproject.toml`.\n\n   Exceptions are in `hscaffold.models.interviews.findings.exceptions`, file `scan_finding_exceptions.py`, re-exported in a sorted `__all__`. `SEInvalidScanFindingException(SEInvalidModelException)` comes first, then, sorted: `SEScanFindingInvalidHarnessKey`, `SEScanFindingInvalidSource`, `SEScanFindingInvalidValue`.\n2. `hscaffold.models.interviews.markers.marker`: `class ScanMarker(BaseModel)`. Fields:\n   - `file: str`: a relative path with `/` separators; absolute, or holding a `..` part, is refused with `SEScanMarkerInvalidFile`.\n   - `harness_key: str`: no whitespace.\n   - `value: str`\n\n   Exceptions are in `hscaffold.models.interviews.markers.exceptions`, file `scan_marker_exceptions.py`. `SEInvalidScanMarkerException(SEInvalidModelException)` comes first, then, sorted: `SEScanMarkerInvalidFile`, `SEScanMarkerInvalidHarnessKey`, `SEScanMarkerInvalidValue`.",
    "done_when": "`uv run pytest tests/models/interviews/findings tests/models/interviews/markers -n 2` collects every test and fails only because the modules under test do not exist yet; `uv run ruff check` and `uv run ruff format --check` pass on both folders.",
    "interface": "These models follow the shared model rules of `hscaffold.models.interviews`:\n- Pydantic v2; never logs; no `@classmethod`.\n- `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`, as `Manifest` declares it.\n- Every field has a `Field(description=...)` and a `validate_<field>` `@field_validator(mode='before')` raising its own exception.\n- Strings are stripped, and empty ones are refused.\n\n1. `hscaffold.models.interviews.findings.finding`: `class ScanFinding(BaseModel)`. Fields:\n   - `harness_key: str`: no whitespace, e.g. `languages`.\n   - `value: str`: e.g. `python`.\n   - `source: str`: a relative path with `/` separators, optionally followed by `:<line>`, e.g. `pyproject.toml`.\n\n   Exceptions are in `hscaffold.models.interviews.findings.exceptions`, file `scan_finding_exceptions.py`, re-exported in a sorted `__all__`. `SEInvalidScanFindingException(SEInvalidModelException)` comes first, then, sorted: `SEScanFindingInvalidHarnessKey`, `SEScanFindingInvalidSource`, `SEScanFindingInvalidValue`.\n2. `hscaffold.models.interviews.markers.marker`: `class ScanMarker(BaseModel)`. Fields:\n   - `file: str`: a relative path with `/` separators; absolute, or holding a `..` part, is refused with `SEScanMarkerInvalidFile`.\n   - `harness_key: str`: no whitespace.\n   - `value: str`\n\n   Exceptions are in `hscaffold.models.interviews.markers.exceptions`, file `scan_marker_exceptions.py`. `SEInvalidScanMarkerException(SEInvalidModelException)` comes first, then, sorted: `SEScanMarkerInvalidFile`, `SEScanMarkerInvalidHarnessKey`, `SEScanMarkerInvalidValue`.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the answer recorder, the INTERVIEW.md writer and the interview errors, with a sample catalogue",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/interviews/sample_source.py",
      "tests/setup/interviews/answers/test_answer_recorder.py",
      "tests/setup/interviews/records/test_record_file.py",
      "tests/setup/interviews/exceptions/test_interview_errors.py"
    ],
    "brief": "Write the tests, before the code, of the recording side of the interview, as pinned in the interface. Write `tests/setup/interviews/sample_source.py`, the `SampleQuestionSource` of the interface: the sample catalogue the roadmap row asks for, so that the ticket does not wait for T2.10. Another test task of the same wave (the interview flow tests) imports it by that path, so keep its name and shape exactly as pinned.\n\nTestAnswerRecorder covers:\n- criterion 2: a scripted interview over the sample catalogue (`begin`, then `choose`, `type_answer`, `leave_open` with a reason, and `not_applicable` with a reason) leaves each topic in the expected state with its answers;\n- criterion 3: a `propose` the person never chose stays `proposed` and is not a decision, and choosing the proposed option makes it `answered` by the person, with its source kept;\n- criterion 4: `leave_open` and `not_applicable` with an empty or blank reason raise `SEInterviewReasonMissing`;\n- an unknown option raises `SEInterviewOptionUnknown`;\n- an unknown topic raises `SEInterviewTopicUnknown`;\n- the record given is never changed.\n\nTestInterviewRecordFile covers criteria 2 and 3:\n- the text holds the header lines, one `## <id> <title>` section per topic, the `## Decisions` row of each answered topic, `## Open topics` with each open topic and its reason, `## Not applicable`, `## Proposals to confirm` with the `(Proposed, from ...)` bullet, `None` for an empty section, `## Next step`, and the `interview-record` YAML block, whose `yaml.safe_load` equals `record.model_dump(mode='json', by_alias=True, exclude_none=True)` under `interview-record`;\n- a proposal is written `(Proposed)` in its table and never under Decisions;\n- `write` creates `docs/`, writes UTF-8 with `\\n` line endings, and a run with the same record leaves identical bytes;\n- an unwritable path (a file where the folder should be) raises `SEInterviewRecordUnwritable`.\n\nTestInterviewErrors checks the hierarchy and the `EXIT_CODE` of each error.\n\nThe specifications are:\n- [E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)\n- [E-F11-04](docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md)\n- [BR-F11-01](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)\n- [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)\n- [UC-F11-02](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md)\n- [UC-F11-03](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)\n\nRules: follow the Tests section of AGENT.md: real files in `tmp_path`, no mocks, one Test class per file.\n\nInterface (the tests and the code meet on it): The models come from `hscaffold.models.interviews`:\n- `answers.answer.InterviewAnswer`, with `id`, `question`, `answer`, `option`, `state`, `given_by`, `proposed_by`, `source`, `on`, `harness_key`, `reason` and the property `topic_id`;\n- `answers.enums.AnswerState`: answered, not-applicable, open, proposed;\n- `topics.topic.InterviewTopic`, with `id`, `title`, `part`, `state`, `reason`, `answers`;\n- `topics.enums.InterviewPart`: functional, technical;\n- `topics.enums.TopicState`: answered, in-progress, not-applicable, open, pending, to-review;\n- `records.record.InterviewRecord`, with `project_name`, `status`, `catalogue_version`, `started`, `ai_tool`, `topics`, the properties `decisions`, `proposals`, `open_topics`, `not_applicable_topics`, and `topic(topic_id)`;\n- `records.enums.RecordStatus`: confirmed, draft, in-review;\n- `questions.question.InterviewQuestion`, with `id`, `topic_id`, `topic_title`, `part`, `position`, `total`, `text`, `options`, `harness_key`;\n- `questions.options.option.QuestionOption`, with `id`, `label`, `description`, `recommended`, `proposed_from`.\n\n1. `hscaffold.modules.setup.interviews.exceptions`, file `interview_errors.py`, re-exported in a sorted `__all__`. `class SEInterviewError(SEError)` has `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`. Its subclasses, sorted by name, each with its own `EXIT_CODE`:\n   - `SEInterviewMarkersUnreadable`, FAILURE: the markers catalogue of the scan cannot be read or is invalid;\n   - `SEInterviewOptionUnknown`, USAGE;\n   - `SEInterviewReasonMissing`, USAGE: a topic left open or not applicable with no reason;\n   - `SEInterviewRecordUnwritable`, FAILURE;\n   - `SEInterviewToolMissing`, USAGE: no AI coding tool to interview with;\n   - `SEInterviewTopicUnknown`, USAGE.\n\n   Their constructor is that of `hscaffold.modules.lifecycle.exceptions.SELifecycleError`.\n2. `hscaffold.modules.setup.interviews.sources.source`: `class QuestionSource(Protocol)` with:\n   - `def catalogue_version(self) -> str`;\n   - `def topics(self) -> List[InterviewTopic]`: every topic, functional first, each `pending` with no answer;\n   - `def questions(self, topic_id: str) -> List[InterviewQuestion]`: the topic's questions, in order.\n3. `hscaffold.modules.setup.interviews.answers.answer_recorder`: `class AnswerRecorder`, with `FREE_OPTION: ClassVar[str] = 'free'` and `def __init__(self, logger: Optional[Logger] = None) -> None`. Its methods:\n   - `def begin(self, project_name: str, catalogue_version: str, ai_tool: str, started: date, topics: Sequence[InterviewTopic]) -> InterviewRecord`: status `draft`, and every topic copied in order as `pending`, with no answer and no reason.\n   - `def choose(self, record: InterviewRecord, question: InterviewQuestion, option_id: str, person: str, on: date) -> InterviewRecord`: the answer is `answered`, with `answer` set to the option's label, `option` to its id, `given_by` to the person, `source` to the option's `proposed_from` (a confirmed proposal keeps its source), and `proposed_by` None. An id the question does not offer raises `SEInterviewOptionUnknown`.\n   - `def type_answer(self, record: InterviewRecord, question: InterviewQuestion, text: str, person: str, on: date) -> InterviewRecord`: the answer is `answered`, with `option` set to `free` and the text stripped. For a blank text, the model's own exception propagates.\n   - `def propose(self, record: InterviewRecord, question: InterviewQuestion, answer: str, proposed_by: str, source: Optional[str], on: date) -> InterviewRecord`: the answer is `proposed`, with `given_by` None.\n   - `def leave_open(self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date) -> InterviewRecord`: the answer is `open`, with its reason and `given_by` set to the person.\n   - `def not_applicable(self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date) -> InterviewRecord`: the same, as `not-applicable`.\n\n   Rules for every method:\n   - A blank reason raises `SEInterviewReasonMissing`, logged at ERROR first.\n   - A `question.topic_id` the record lacks raises `SEInterviewTopicUnknown`.\n   - The answer's `id` is `question.id`, its `question` is `question.text`, its `harness_key` is `question.harness_key`, and its `on` is `on`.\n   - An answer with the same id replaces the earlier one in place.\n   - The topic's state after the answer: `answered` makes it `answered`. `proposed` makes it `in-progress` when it was `pending`, and otherwise leaves it unchanged. `open` and `not-applicable` set that state with the answer's reason.\n   - Each method returns a new record, never changes the one given, and writes nothing.\n4. `hscaffold.modules.setup.interviews.records.record_file`: `class InterviewRecordFile`.\n   - Constants: `RECORD_PATH: ClassVar[str] = 'docs/INTERVIEW.md'`, `BLOCK_NAME: ClassVar[str] = 'interview-record'`, `PROPOSED_MARK: ClassVar[str] = '(Proposed)'`, `EMPTY: ClassVar[str] = 'None'`, and `NEXT_STEP: ClassVar[str] = 'Review and confirm this record, then generate the specifications from it and run hscaffold init.'`.\n   - `def __init__(self, logger: Optional[Logger] = None) -> None`.\n   - `def to_text(self, record: InterviewRecord) -> str`.\n   - `def write(self, path: Path, record: InterviewRecord) -> None`: creates the missing parent folders and writes `to_text` in UTF-8 with `\\n` line endings, atomically (a temporary file in the same folder, then `os.replace`). An `OSError` raises `SEInterviewRecordUnwritable`.\n\n   The text, in this order, with the sections separated by one blank line and the file ending with one `\\n`:\n   - `# Interview record: <project_name>`, a blank line, then `- status: <status>`, `- catalogue-version: <catalogue_version>`, `- started: <ISO date>`, `- ai-tool: <ai_tool>`.\n   - Per topic, in record order:\n     - `## <id> <title>`, a blank line, `- state: <state>`, and `- reason: <reason>` only when the topic has a reason.\n     - When the topic has answers: a blank line, then `| Question | Answer | State | Given by | On | Key |` and `| --- | --- | --- | --- | --- | --- |`.\n     - One row per answer:\n       - Question: `<answer id> <question>`.\n       - Answer: the text. A `proposed` one is followed by ` (Proposed)`, and an open or not-applicable one shows its reason.\n       - State: the state value.\n       - Given by: `given_by`. A proposed answer shows `<proposed_by>: <source>`, or `<proposed_by>` when it has no source.\n       - On: the ISO date.\n       - Key: the key in backticks, or empty.\n     - A `|` inside a cell is written `\\|`.\n   - `## Decisions`: a `| Topic | Decision |` table with one row per `record.decisions` topic: `<id> <title>`, then its answered texts joined by `, `.\n   - `## Proposals to confirm`: one bullet per `record.proposals` answer, `- <answer id> <question>: <answer> (Proposed, from <source or proposed_by>)`.\n   - `## Open topics`: a `| Topic | Reason |` table.\n   - `## Not applicable`: a `| Topic | Reason |` table.\n   - Decisions, Proposals to confirm, Open topics and Not applicable each read `None` when empty.\n   - `## Next step`: `NEXT_STEP`.\n   - `## Machine-readable record`: a fenced block that opens with three backticks and `yaml`, holds `yaml.safe_dump({'interview-record': record.model_dump(mode='json', by_alias=True, exclude_none=True)}, sort_keys=False, allow_unicode=True)`, and closes with three backticks.\n5. The test helper `tests/setup/interviews/sample_source.py`: `class SampleQuestionSource`, which satisfies `QuestionSource`.\n   - `catalogue_version()` returns `'1'`.\n   - Its topics: `FT-01` 'Product vision' (functional), `TT-01` 'Languages' (technical), `TT-02` 'Git host' (technical).\n   - Its questions:\n     - `FT-01.1` 'What does the product do?': no option, position 1 of 1.\n     - `TT-01.1` 'Which languages will the project use?': options `python` 'Python' (recommended) and `typescript` 'TypeScript'; harness_key `languages`; position 1 of 2.\n     - `TT-02.1` 'Which Git host will the project use?': options `github` 'GitHub' (recommended), `gitlab` 'GitLab' and `bitbucket` 'Bitbucket'; harness_key `git.host`; position 2 of 2.",
    "done_when": "`uv run pytest tests/setup/interviews/answers tests/setup/interviews/records tests/setup/interviews/exceptions -n 2` collects every test and fails only because the modules under test do not exist yet; `uv run ruff check tests/setup/interviews` and `uv run ruff format --check tests/setup/interviews` pass.",
    "interface": "The models come from `hscaffold.models.interviews`:\n- `answers.answer.InterviewAnswer`, with `id`, `question`, `answer`, `option`, `state`, `given_by`, `proposed_by`, `source`, `on`, `harness_key`, `reason` and the property `topic_id`;\n- `answers.enums.AnswerState`: answered, not-applicable, open, proposed;\n- `topics.topic.InterviewTopic`, with `id`, `title`, `part`, `state`, `reason`, `answers`;\n- `topics.enums.InterviewPart`: functional, technical;\n- `topics.enums.TopicState`: answered, in-progress, not-applicable, open, pending, to-review;\n- `records.record.InterviewRecord`, with `project_name`, `status`, `catalogue_version`, `started`, `ai_tool`, `topics`, the properties `decisions`, `proposals`, `open_topics`, `not_applicable_topics`, and `topic(topic_id)`;\n- `records.enums.RecordStatus`: confirmed, draft, in-review;\n- `questions.question.InterviewQuestion`, with `id`, `topic_id`, `topic_title`, `part`, `position`, `total`, `text`, `options`, `harness_key`;\n- `questions.options.option.QuestionOption`, with `id`, `label`, `description`, `recommended`, `proposed_from`.\n\n1. `hscaffold.modules.setup.interviews.exceptions`, file `interview_errors.py`, re-exported in a sorted `__all__`. `class SEInterviewError(SEError)` has `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`. Its subclasses, sorted by name, each with its own `EXIT_CODE`:\n   - `SEInterviewMarkersUnreadable`, FAILURE: the markers catalogue of the scan cannot be read or is invalid;\n   - `SEInterviewOptionUnknown`, USAGE;\n   - `SEInterviewReasonMissing`, USAGE: a topic left open or not applicable with no reason;\n   - `SEInterviewRecordUnwritable`, FAILURE;\n   - `SEInterviewToolMissing`, USAGE: no AI coding tool to interview with;\n   - `SEInterviewTopicUnknown`, USAGE.\n\n   Their constructor is that of `hscaffold.modules.lifecycle.exceptions.SELifecycleError`.\n2. `hscaffold.modules.setup.interviews.sources.source`: `class QuestionSource(Protocol)` with:\n   - `def catalogue_version(self) -> str`;\n   - `def topics(self) -> List[InterviewTopic]`: every topic, functional first, each `pending` with no answer;\n   - `def questions(self, topic_id: str) -> List[InterviewQuestion]`: the topic's questions, in order.\n3. `hscaffold.modules.setup.interviews.answers.answer_recorder`: `class AnswerRecorder`, with `FREE_OPTION: ClassVar[str] = 'free'` and `def __init__(self, logger: Optional[Logger] = None) -> None`. Its methods:\n   - `def begin(self, project_name: str, catalogue_version: str, ai_tool: str, started: date, topics: Sequence[InterviewTopic]) -> InterviewRecord`: status `draft`, and every topic copied in order as `pending`, with no answer and no reason.\n   - `def choose(self, record: InterviewRecord, question: InterviewQuestion, option_id: str, person: str, on: date) -> InterviewRecord`: the answer is `answered`, with `answer` set to the option's label, `option` to its id, `given_by` to the person, `source` to the option's `proposed_from` (a confirmed proposal keeps its source), and `proposed_by` None. An id the question does not offer raises `SEInterviewOptionUnknown`.\n   - `def type_answer(self, record: InterviewRecord, question: InterviewQuestion, text: str, person: str, on: date) -> InterviewRecord`: the answer is `answered`, with `option` set to `free` and the text stripped. For a blank text, the model's own exception propagates.\n   - `def propose(self, record: InterviewRecord, question: InterviewQuestion, answer: str, proposed_by: str, source: Optional[str], on: date) -> InterviewRecord`: the answer is `proposed`, with `given_by` None.\n   - `def leave_open(self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date) -> InterviewRecord`: the answer is `open`, with its reason and `given_by` set to the person.\n   - `def not_applicable(self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date) -> InterviewRecord`: the same, as `not-applicable`.\n\n   Rules for every method:\n   - A blank reason raises `SEInterviewReasonMissing`, logged at ERROR first.\n   - A `question.topic_id` the record lacks raises `SEInterviewTopicUnknown`.\n   - The answer's `id` is `question.id`, its `question` is `question.text`, its `harness_key` is `question.harness_key`, and its `on` is `on`.\n   - An answer with the same id replaces the earlier one in place.\n   - The topic's state after the answer: `answered` makes it `answered`. `proposed` makes it `in-progress` when it was `pending`, and otherwise leaves it unchanged. `open` and `not-applicable` set that state with the answer's reason.\n   - Each method returns a new record, never changes the one given, and writes nothing.\n4. `hscaffold.modules.setup.interviews.records.record_file`: `class InterviewRecordFile`.\n   - Constants: `RECORD_PATH: ClassVar[str] = 'docs/INTERVIEW.md'`, `BLOCK_NAME: ClassVar[str] = 'interview-record'`, `PROPOSED_MARK: ClassVar[str] = '(Proposed)'`, `EMPTY: ClassVar[str] = 'None'`, and `NEXT_STEP: ClassVar[str] = 'Review and confirm this record, then generate the specifications from it and run hscaffold init.'`.\n   - `def __init__(self, logger: Optional[Logger] = None) -> None`.\n   - `def to_text(self, record: InterviewRecord) -> str`.\n   - `def write(self, path: Path, record: InterviewRecord) -> None`: creates the missing parent folders and writes `to_text` in UTF-8 with `\\n` line endings, atomically (a temporary file in the same folder, then `os.replace`). An `OSError` raises `SEInterviewRecordUnwritable`.\n\n   The text, in this order, with the sections separated by one blank line and the file ending with one `\\n`:\n   - `# Interview record: <project_name>`, a blank line, then `- status: <status>`, `- catalogue-version: <catalogue_version>`, `- started: <ISO date>`, `- ai-tool: <ai_tool>`.\n   - Per topic, in record order:\n     - `## <id> <title>`, a blank line, `- state: <state>`, and `- reason: <reason>` only when the topic has a reason.\n     - When the topic has answers: a blank line, then `| Question | Answer | State | Given by | On | Key |` and `| --- | --- | --- | --- | --- | --- |`.\n     - One row per answer:\n       - Question: `<answer id> <question>`.\n       - Answer: the text. A `proposed` one is followed by ` (Proposed)`, and an open or not-applicable one shows its reason.\n       - State: the state value.\n       - Given by: `given_by`. A proposed answer shows `<proposed_by>: <source>`, or `<proposed_by>` when it has no source.\n       - On: the ISO date.\n       - Key: the key in backticks, or empty.\n     - A `|` inside a cell is written `\\|`.\n   - `## Decisions`: a `| Topic | Decision |` table with one row per `record.decisions` topic: `<id> <title>`, then its answered texts joined by `, `.\n   - `## Proposals to confirm`: one bullet per `record.proposals` answer, `- <answer id> <question>: <answer> (Proposed, from <source or proposed_by>)`.\n   - `## Open topics`: a `| Topic | Reason |` table.\n   - `## Not applicable`: a `| Topic | Reason |` table.\n   - Decisions, Proposals to confirm, Open topics and Not applicable each read `None` when empty.\n   - `## Next step`: `NEXT_STEP`.\n   - `## Machine-readable record`: a fenced block that opens with three backticks and `yaml`, holds `yaml.safe_dump({'interview-record': record.model_dump(mode='json', by_alias=True, exclude_none=True)}, sort_keys=False, allow_unicode=True)`, and closes with three backticks.\n5. The test helper `tests/setup/interviews/sample_source.py`: `class SampleQuestionSource`, which satisfies `QuestionSource`.\n   - `catalogue_version()` returns `'1'`.\n   - Its topics: `FT-01` 'Product vision' (functional), `TT-01` 'Languages' (technical), `TT-02` 'Git host' (technical).\n   - Its questions:\n     - `FT-01.1` 'What does the product do?': no option, position 1 of 1.\n     - `TT-01.1` 'Which languages will the project use?': options `python` 'Python' (recommended) and `typescript` 'TypeScript'; harness_key `languages`; position 1 of 2.\n     - `TT-02.1` 'Which Git host will the project use?': options `github` 'GitHub' (recommended), `gitlab` 'GitLab' and `bitbucket` 'Bitbucket'; harness_key `git.host`; position 2 of 2.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the S-F11-01 question screen in plain text",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/interviews/questions/test_question_screen.py"
    ],
    "brief": "Write the tests, before the code, of `QuestionScreen`, the plain-text form of [S-F11-01](docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md), as pinned in the interface. They cover criterion 5 ([BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md), [UC-F11-03](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)) and the proposal of [UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md) and [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md):\n- the screen shows one question line;\n- the options are numbered from 1, two to four of them, the first marked `(Recommended)`, then `0. Other: type your own answer`;\n- the key line appears only when the question has a harness key;\n- a proposed first option reads `(Proposed, from <source>)` and is followed by the proposal note;\n- a question with no option shows only the free answer;\n- `display` writes exactly `lines()` through the console.\n\nBuild the console as `TerminalConsole(probe=ModeProbe(stdout=io.StringIO(), plain=True))`, and build questions directly with `InterviewQuestion` and `QuestionOption`. Rules: follow the Tests section of AGENT.md.\n\nInterface (the tests and the code meet on it): It uses:\n- `InterviewQuestion` (`hscaffold.models.interviews.questions.question`), with `id`, `topic_id`, `topic_title`, `part`, `position`, `total`, `text`, `options`, `harness_key`;\n- `QuestionOption` (`hscaffold.models.interviews.questions.options.option`), with `id`, `label`, `description`, `recommended`, `proposed_from`, `is_proposed`;\n- `InterviewPart` (`hscaffold.models.interviews.topics.enums`): FUNCTIONAL `functional`, TECHNICAL `technical`;\n- `TerminalView[ShownT]` (`hscaffold.terminal.views.view`), `TerminalConsole` (`hscaffold.terminal.consoles.console`, whose `write(text)` writes one line) and `ModeProbe` (`hscaffold.terminal.modes.mode`).\n\n`hscaffold.modules.setup.interviews.questions.question_screen`: `class QuestionScreen(TerminalView[InterviewQuestion])`.\n- Constants:\n  - `PART_WORDS: ClassVar[Dict[InterviewPart, str]] = {InterviewPart.FUNCTIONAL: 'Functional', InterviewPart.TECHNICAL: 'Technical'}`\n  - `RECOMMENDED: ClassVar[str] = '(Recommended)'`\n  - `PROPOSED: ClassVar[str] = '(Proposed, from {source})'`\n  - `FREE: ClassVar[str] = '0. Other: type your own answer'`\n  - `PROPOSAL_NOTE: ClassVar[str] = 'A proposal counts as an answer only when you choose it.'`\n  - `KEY_LINE: ClassVar[str] = 'Used for: harness.yaml key {key}. Not asked again by hscaffold init.'`\n  - `ACTIONS: ClassVar[str] = 'Type a number, or \"later\", \"not applicable\" or \"back\".'`\n- `def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`.\n- `def lines(self, question: InterviewQuestion) -> List[str]` returns, in order:\n  1. `<PART_WORDS[part]> <position> of <total>. <topic_id> <topic_title>.`\n  2. `<text>`\n  3. Per option, n counting from 1: `  <n>. <label>`, then ` (Proposed, from <proposed_from>)` when it is proposed, then ` (Recommended)` when it is recommended, then two spaces and `<description>` when it has one.\n  4. `  ` + `FREE`.\n  5. `PROPOSAL_NOTE`, when an option is proposed.\n  6. `KEY_LINE`, formatted with `harness_key`, when there is one.\n  7. `ACTIONS`.\n- `def display(self, question: InterviewQuestion) -> None` writes each line of `lines(question)` with `self.console.write`.\n\nFor example: `Technical 2 of 2. TT-02 Git host.`, then `Which Git host will the project use?`, then `  1. GitHub (Recommended)`, `  2. GitLab`, `  3. Bitbucket`, `  0. Other: type your own answer`, `Used for: harness.yaml key git.host. Not asked again by hscaffold init.` and `Type a number, or \"later\", \"not applicable\" or \"back\".`",
    "done_when": "`uv run pytest tests/setup/interviews/questions -n 2` collects every test and fails only because the module under test does not exist yet; `uv run ruff check tests/setup/interviews/questions` and `uv run ruff format --check tests/setup/interviews/questions` pass.",
    "interface": "It uses:\n- `InterviewQuestion` (`hscaffold.models.interviews.questions.question`), with `id`, `topic_id`, `topic_title`, `part`, `position`, `total`, `text`, `options`, `harness_key`;\n- `QuestionOption` (`hscaffold.models.interviews.questions.options.option`), with `id`, `label`, `description`, `recommended`, `proposed_from`, `is_proposed`;\n- `InterviewPart` (`hscaffold.models.interviews.topics.enums`): FUNCTIONAL `functional`, TECHNICAL `technical`;\n- `TerminalView[ShownT]` (`hscaffold.terminal.views.view`), `TerminalConsole` (`hscaffold.terminal.consoles.console`, whose `write(text)` writes one line) and `ModeProbe` (`hscaffold.terminal.modes.mode`).\n\n`hscaffold.modules.setup.interviews.questions.question_screen`: `class QuestionScreen(TerminalView[InterviewQuestion])`.\n- Constants:\n  - `PART_WORDS: ClassVar[Dict[InterviewPart, str]] = {InterviewPart.FUNCTIONAL: 'Functional', InterviewPart.TECHNICAL: 'Technical'}`\n  - `RECOMMENDED: ClassVar[str] = '(Recommended)'`\n  - `PROPOSED: ClassVar[str] = '(Proposed, from {source})'`\n  - `FREE: ClassVar[str] = '0. Other: type your own answer'`\n  - `PROPOSAL_NOTE: ClassVar[str] = 'A proposal counts as an answer only when you choose it.'`\n  - `KEY_LINE: ClassVar[str] = 'Used for: harness.yaml key {key}. Not asked again by hscaffold init.'`\n  - `ACTIONS: ClassVar[str] = 'Type a number, or \"later\", \"not applicable\" or \"back\".'`\n- `def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`.\n- `def lines(self, question: InterviewQuestion) -> List[str]` returns, in order:\n  1. `<PART_WORDS[part]> <position> of <total>. <topic_id> <topic_title>.`\n  2. `<text>`\n  3. Per option, n counting from 1: `  <n>. <label>`, then ` (Proposed, from <proposed_from>)` when it is proposed, then ` (Recommended)` when it is recommended, then two spaces and `<description>` when it has one.\n  4. `  ` + `FREE`.\n  5. `PROPOSAL_NOTE`, when an option is proposed.\n  6. `KEY_LINE`, formatted with `harness_key`, when there is one.\n  7. `ACTIONS`.\n- `def display(self, question: InterviewQuestion) -> None` writes each line of `lines(question)` with `self.console.write`.\n\nFor example: `Technical 2 of 2. TT-02 Git host.`, then `Which Git host will the project use?`, then `  1. GitHub (Recommended)`, `  2. GitLab`, `  3. Bitbucket`, `  0. Other: type your own answer`, `Used for: harness.yaml key git.host. Not asked again by hscaffold init.` and `Type a number, or \"later\", \"not applicable\" or \"back\".`",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the read-only proposal scan of an existing project",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/interviews/proposals/test_proposal_scan.py"
    ],
    "brief": "Write the tests, before the code, of `ProposalScan`, as pinned in the interface. They cover criterion 6 and [UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md):\n- a folder with `pyproject.toml` gives the finding `languages` = `python` from `pyproject.toml` (UC-F11-07 criterion 1);\n- a folder with no recognised file gives no finding;\n- an empty folder, or one holding only `.git` and `harness.yaml`, holds no project, and one with any other file holds one;\n- two markers of one key with different values both give a finding (a markers file written in `tmp_path`);\n- the scan changes no file: the SHA-256 of every file of the folder, and the list of files, are the same before and after (UC-F11-07 criterion 5);\n- a markers file that is unreadable, not YAML, or holds an invalid marker raises `SEInterviewMarkersUnreadable`;\n- the shipped `proposal-markers.yaml` loads.\n\nThe specifications are [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md) and [UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), alternative 3a. Rules: follow the Tests section of AGENT.md, with real folders in `tmp_path`.\n\nInterface (the tests and the code meet on it): It uses these models:\n- `ScanFinding` (`hscaffold.models.interviews.findings.finding`), with `harness_key: str`, `value: str`, `source: str`;\n- `ScanMarker` (`hscaffold.models.interviews.markers.marker`), with `file: str`, `harness_key: str`, `value: str`, whose YAML keys are `file`, `harness-key`, `value`.\n\nIt raises `SEInterviewMarkersUnreadable`, from `hscaffold.modules.setup.interviews.exceptions`, a subclass of `SEInterviewError(SEError)` with `EXIT_CODE` FAILURE.\n\n`hscaffold.modules.setup.interviews.proposals.proposal_scan`: `class ProposalScan`.\n- Constants:\n  - `MARKERS_FILE: ClassVar[str] = 'proposal-markers.yaml'`: a file beside the module, `src/hscaffold/modules/setup/interviews/proposals/proposal-markers.yaml`.\n  - `IGNORED: ClassVar[Tuple[str, ...]] = ('.git', 'harness.yaml')`.\n- `def __init__(self, folder: Path, markers_path: Optional[Path] = None, logger: Optional[Logger] = None) -> None`: `markers_path` is the shipped `MARKERS_FILE` when `None`.\n- `def markers(self) -> List[ScanMarker]`: reads the YAML mapping `markers:`, a list of `{file, harness-key, value}`, into `ScanMarker`s, in order. A file that cannot be read, is not YAML, has no `markers` list, or holds an invalid marker raises `SEInterviewMarkersUnreadable`, logged at ERROR first.\n- `def holds_project(self) -> bool`: True when the folder holds any entry but those of `IGNORED`.\n- `def findings(self) -> List[ScanFinding]`:\n  - one finding per marker whose `file` exists as a file in the folder, with `source` set to the marker's `file`;\n  - sorted by `harness_key`, then `value`;\n  - two markers of one key with different values are both kept;\n  - it opens and changes no file of the folder, and only checks that the files exist.\n\nThe shipped `proposal-markers.yaml` holds one marker: `file: pyproject.toml`, `harness-key: languages`, `value: python`.",
    "done_when": "`uv run pytest tests/setup/interviews/proposals -n 2` collects every test and fails only because the module under test does not exist yet; `uv run ruff check tests/setup/interviews/proposals` and `uv run ruff format --check tests/setup/interviews/proposals` pass.",
    "interface": "It uses these models:\n- `ScanFinding` (`hscaffold.models.interviews.findings.finding`), with `harness_key: str`, `value: str`, `source: str`;\n- `ScanMarker` (`hscaffold.models.interviews.markers.marker`), with `file: str`, `harness_key: str`, `value: str`, whose YAML keys are `file`, `harness-key`, `value`.\n\nIt raises `SEInterviewMarkersUnreadable`, from `hscaffold.modules.setup.interviews.exceptions`, a subclass of `SEInterviewError(SEError)` with `EXIT_CODE` FAILURE.\n\n`hscaffold.modules.setup.interviews.proposals.proposal_scan`: `class ProposalScan`.\n- Constants:\n  - `MARKERS_FILE: ClassVar[str] = 'proposal-markers.yaml'`: a file beside the module, `src/hscaffold/modules/setup/interviews/proposals/proposal-markers.yaml`.\n  - `IGNORED: ClassVar[Tuple[str, ...]] = ('.git', 'harness.yaml')`.\n- `def __init__(self, folder: Path, markers_path: Optional[Path] = None, logger: Optional[Logger] = None) -> None`: `markers_path` is the shipped `MARKERS_FILE` when `None`.\n- `def markers(self) -> List[ScanMarker]`: reads the YAML mapping `markers:`, a list of `{file, harness-key, value}`, into `ScanMarker`s, in order. A file that cannot be read, is not YAML, has no `markers` list, or holds an invalid marker raises `SEInterviewMarkersUnreadable`, logged at ERROR first.\n- `def holds_project(self) -> bool`: True when the folder holds any entry but those of `IGNORED`.\n- `def findings(self) -> List[ScanFinding]`:\n  - one finding per marker whose `file` exists as a file in the folder, with `source` set to the marker's `file`;\n  - sorted by `harness_key`, then `value`;\n  - two markers of one key with different values are both kept;\n  - it opens and changes no file of the folder, and only checks that the files exist.\n\nThe shipped `proposal-markers.yaml` holds one marker: `file: pyproject.toml`, `harness-key: languages`, `value: python`.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the interview skill: its install and its contract over the four AI coding tools",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/interviews/skills/test_skill_install.py",
      "tests/contracts/interview_skills/conftest.py",
      "tests/contracts/interview_skills/test_interview_skill.py",
      "src/hscaffold/modules/lifecycle/upgrades/upgrade_scope_render.py"
    ],
    "brief": "Write the tests, before the code, of the `interview` skill, as pinned in the interface.\n\n`tests/contracts/interview_skills/` covers criteria 1 and 8 for each of the four tools of the roadmap row (Claude Code, Codex, Gemini CLI, Cursor; not Antigravity). Parametrize with the ids `claude_code`, `codex`, `gemini` and `cursor`, and add a global-scope case for `claude_code` and `gemini`. For each case, a `HarnessConfig` lists that one tool at its scope. Then:\n- the files `ScopeRender(...).render(config)` gives hold the interview skill at the paths of item 1;\n- `Generation(...).generate(files)` lists those paths in the manifest;\n- `Doctor(roots, engine_version, scope).diagnose()` reports the check of each path with `CheckStatus.OK`;\n- the rendered text holds the texts of item 2.\n\nBuild the config the way `tests/contracts/ai_adapters/conftest.py` and `tests/lifecycle/` do, with `ScopeRoots(project=tmp_path / 'project', home=tmp_path / 'home')`.\n\n`tests/setup/interviews/skills/test_skill_install.py` tests `InterviewSkillInstall` with Claude Code and Codex only, whose templates already exist, so that it does not wait for the Gemini CLI and Cursor tasks:\n- `skill_files` keeps only the interview skill, of the given tool when one is given;\n- `install` writes the missing skill files, which the manifest then lists with every other entry kept;\n- a second `install` returns `[]` and leaves the bytes and the modification times unchanged;\n- an installed skill edited by hand is not rewritten.\n\nThe specifications are:\n- [I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)\n- [REQ-T05-06](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)\n- [REQ-T07-01](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)\n- [UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)\n- [BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)\n- [D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md)\n\nRules: follow the Tests section of AGENT.md, with real files and no mocks.\n\nInterface (the tests and the code meet on it): 1. Each adapter's `interview` skill is a managed file of kind skill (`FileKind.SKILL`, `ManagedFileKind.SKILL`) whose template id ends with `interview`:\n   - Claude Code (`ClaudeCodeAdapter`, already in `SKILL_NAMES`):\n     - template `claude-code/skills/interview`, file `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`;\n     - path `.claude/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Codex (`CodexAdapter`, already in `SKILL_NAMES`):\n     - template `codex-skill-interview`, file `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`;\n     - path `.agents/skills/interview/SKILL.md` at the project scope.\n   - Gemini CLI (`GeminiAdapter`):\n     - a new `TEMPLATES` row `(FileKind.SKILL, 'interview', 'gemini-skill-interview', False)`, right after `gemini-skill-hscaffold`;\n     - its entry in `templates/templates.yaml`: `id: gemini-skill-interview`, `version: '1'`, `kind: skill`, `name: interview`, `file: skills/interview/SKILL.md`, `repository-only: false`, `scopes: [project, global]`;\n     - the file `templates/skills/interview/SKILL.md`;\n     - path `.gemini/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Cursor (`CursorAdapter`):\n     - new `TEMPLATES` rows `(FileKind.SKILL, 'cursor-interview', 'cursor-skill-interview', False)` and `(FileKind.SKILL, 'grok-interview', 'grok-skill-interview', False)`, right after `grok-skill-hscaffold`;\n     - `PATHS` `.cursor/skills/interview/SKILL.md` and `.grok/skills/interview/SKILL.md`;\n     - their `templates/templates.yaml` entries: `file: cursor/skills/interview/SKILL.md` and `file: grok/skills/interview/SKILL.md`, `scopes: [project]`, `repository-only: false`;\n     - the files `templates/cursor/skills/interview/SKILL.md` and `templates/grok/skills/interview/SKILL.md`;\n     - the project scope only.\n2. Every rendered interview skill opens with a front matter holding `name: interview` and a `description:`. Its body holds each of these texts: `docs/INTERVIEW.md`, `one question at a time`, `(Recommended)`, `(Proposed)`, `not applicable`, `Only the person answers`. The Claude Code skill also names the `AskUserQuestion` tool. A template may use `{{ project.name }}`.\n3. `hscaffold.modules.setup.interviews.skills.skill_install`: `class InterviewSkillInstall`.\n   - `SKILL_NAME: ClassVar[str] = 'interview'`.\n   - `def __init__(self, roots: ScopeRoots, engine_version: str, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`. Its types are `ScopeRoots` (`hscaffold.models.lifecycle.roots.roots`, with `of(scope) -> Path`) and `Toolset` (`hscaffold.modules.lifecycle.toolsets.toolset`, with `scopes(config, chosen)` and `adapters(config, scope, chosen)`).\n   - `def skill_files(self, config: HarnessConfig, scope: AiToolScope, tool: Optional[AiToolId] = None) -> List[Tuple[ManagedFile, bytes]]`: renders the scope with `ScopeRender(roots.of(scope), scope, toolset).render(config)`, and keeps the files of kind `ManagedFileKind.SKILL` whose `template` ends with `interview`. When `tool` is given it keeps only that tool's files. The files are sorted by path, and nothing is written.\n   - `def install(self, config: HarnessConfig, tool: Optional[AiToolId] = None) -> List[str]`:\n     - for each scope of `toolset.scopes(config, None)`, writes with `Generation(roots.of(scope), scope, engine_version).generate(batch)` only the interview skill files whose target file does not exist yet, so that the manifest of the scope lists them and keeps its other entries;\n     - returns the relative paths written, sorted;\n     - a second run returns `[]` and rewrites nothing;\n     - an installed skill that is out of date, or was edited by hand, is left as it is: `hscaffold upgrade` updates it;\n     - the errors of `ScopeRender` and `Generation` propagate.\n4. The contract, in `tests/contracts/interview_skills/`, is parametrized with the ids `claude_code`, `codex`, `gemini` and `cursor`, plus global-scope cases for `claude_code` and `gemini`:\n   - the rendered files hold the skill at the item 1 paths;\n   - `Generation` lists the skill in the manifest;\n   - `Doctor(roots, engine_version, scope).diagnose()` reports the skill's check with `CheckStatus.OK`;\n   - the text holds the item 2 texts.",
    "done_when": "`uv run pytest tests/setup/interviews/skills -n 2` collects every test and fails only because `hscaffold.modules.setup.interviews.skills` does not exist yet. `uv run pytest tests/contracts/interview_skills -n 2 -k 'claude_code or codex'` collects, and its failures come only from the skill texts not written yet. `uv run ruff check` and `uv run ruff format --check` pass on both folders.",
    "interface": "1. Each adapter's `interview` skill is a managed file of kind skill (`FileKind.SKILL`, `ManagedFileKind.SKILL`) whose template id ends with `interview`:\n   - Claude Code (`ClaudeCodeAdapter`, already in `SKILL_NAMES`):\n     - template `claude-code/skills/interview`, file `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`;\n     - path `.claude/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Codex (`CodexAdapter`, already in `SKILL_NAMES`):\n     - template `codex-skill-interview`, file `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`;\n     - path `.agents/skills/interview/SKILL.md` at the project scope.\n   - Gemini CLI (`GeminiAdapter`):\n     - a new `TEMPLATES` row `(FileKind.SKILL, 'interview', 'gemini-skill-interview', False)`, right after `gemini-skill-hscaffold`;\n     - its entry in `templates/templates.yaml`: `id: gemini-skill-interview`, `version: '1'`, `kind: skill`, `name: interview`, `file: skills/interview/SKILL.md`, `repository-only: false`, `scopes: [project, global]`;\n     - the file `templates/skills/interview/SKILL.md`;\n     - path `.gemini/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Cursor (`CursorAdapter`):\n     - new `TEMPLATES` rows `(FileKind.SKILL, 'cursor-interview', 'cursor-skill-interview', False)` and `(FileKind.SKILL, 'grok-interview', 'grok-skill-interview', False)`, right after `grok-skill-hscaffold`;\n     - `PATHS` `.cursor/skills/interview/SKILL.md` and `.grok/skills/interview/SKILL.md`;\n     - their `templates/templates.yaml` entries: `file: cursor/skills/interview/SKILL.md` and `file: grok/skills/interview/SKILL.md`, `scopes: [project]`, `repository-only: false`;\n     - the files `templates/cursor/skills/interview/SKILL.md` and `templates/grok/skills/interview/SKILL.md`;\n     - the project scope only.\n2. Every rendered interview skill opens with a front matter holding `name: interview` and a `description:`. Its body holds each of these texts: `docs/INTERVIEW.md`, `one question at a time`, `(Recommended)`, `(Proposed)`, `not applicable`, `Only the person answers`. The Claude Code skill also names the `AskUserQuestion` tool. A template may use `{{ project.name }}`.\n3. `hscaffold.modules.setup.interviews.skills.skill_install`: `class InterviewSkillInstall`.\n   - `SKILL_NAME: ClassVar[str] = 'interview'`.\n   - `def __init__(self, roots: ScopeRoots, engine_version: str, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`. Its types are `ScopeRoots` (`hscaffold.models.lifecycle.roots.roots`, with `of(scope) -> Path`) and `Toolset` (`hscaffold.modules.lifecycle.toolsets.toolset`, with `scopes(config, chosen)` and `adapters(config, scope, chosen)`).\n   - `def skill_files(self, config: HarnessConfig, scope: AiToolScope, tool: Optional[AiToolId] = None) -> List[Tuple[ManagedFile, bytes]]`: renders the scope with `ScopeRender(roots.of(scope), scope, toolset).render(config)`, and keeps the files of kind `ManagedFileKind.SKILL` whose `template` ends with `interview`. When `tool` is given it keeps only that tool's files. The files are sorted by path, and nothing is written.\n   - `def install(self, config: HarnessConfig, tool: Optional[AiToolId] = None) -> List[str]`:\n     - for each scope of `toolset.scopes(config, None)`, writes with `Generation(roots.of(scope), scope, engine_version).generate(batch)` only the interview skill files whose target file does not exist yet, so that the manifest of the scope lists them and keeps its other entries;\n     - returns the relative paths written, sorted;\n     - a second run returns `[]` and rewrites nothing;\n     - an installed skill that is out of date, or was edited by hand, is left as it is: `hscaffold upgrade` updates it;\n     - the errors of `ScopeRender` and `Generation` propagate.\n4. The contract, in `tests/contracts/interview_skills/`, is parametrized with the ids `claude_code`, `codex`, `gemini` and `cursor`, plus global-scope cases for `claude_code` and `gemini`:\n   - the rendered files hold the skill at the item 1 paths;\n   - `Generation` lists the skill in the manifest;\n   - `Doctor(roots, engine_version, scope).diagnose()` reports the skill's check with `CheckStatus.OK`;\n   - the text holds the item 2 texts.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Update the Gemini CLI and Cursor adapter tests for the interview skill",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/adapters/ai/gemini/gemini/test_gemini_files.py",
      "tests/adapters/ai/gemini/templates/test_template_catalog.py",
      "tests/adapters/ai/cursor/cursor/test_cursor_files.py",
      "tests/adapters/ai/cursor/templates/test_templates_catalog.py",
      "tests/adapters/ai/cursor/templates/test_templates_rendering.py"
    ],
    "brief": "Update the existing tests of the Gemini CLI and Cursor adapters so that they expect the new `interview` skill of item 1 of the interface, before the code changes. Change the tests themselves:\n- in `test_gemini_files.py`, add the `FileSpec` of the interview skill at the project and global scopes;\n- in `test_template_catalog.py` (Gemini CLI), add the `gemini-skill-interview` entry and its front matter `name: interview`;\n- in `test_cursor_files.py`, add the two Cursor skills;\n- in `test_templates_catalog.py` (Cursor), add the two template ids and their files;\n- in `test_templates_rendering.py`, add `cursor-skill-interview` and `grok-skill-interview` to the rendered-skill parametrization.\n\nKeep every other expectation as it is.\n\nThe specifications are [I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) (a FileSpec of kind `skill` installs the skill), [REQ-T05-06](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md) and [UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md). These files are outside the roadmap row's areas. They are listed here because the adapters' own tests must follow the new rows, an assumption of the plan.\n\nInterface (the tests and the code meet on it): 1. Each adapter's `interview` skill is a managed file of kind skill (`FileKind.SKILL`, `ManagedFileKind.SKILL`) whose template id ends with `interview`:\n   - Claude Code (`ClaudeCodeAdapter`, already in `SKILL_NAMES`):\n     - template `claude-code/skills/interview`, file `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`;\n     - path `.claude/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Codex (`CodexAdapter`, already in `SKILL_NAMES`):\n     - template `codex-skill-interview`, file `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`;\n     - path `.agents/skills/interview/SKILL.md` at the project scope.\n   - Gemini CLI (`GeminiAdapter`):\n     - a new `TEMPLATES` row `(FileKind.SKILL, 'interview', 'gemini-skill-interview', False)`, right after `gemini-skill-hscaffold`;\n     - its entry in `templates/templates.yaml`: `id: gemini-skill-interview`, `version: '1'`, `kind: skill`, `name: interview`, `file: skills/interview/SKILL.md`, `repository-only: false`, `scopes: [project, global]`;\n     - the file `templates/skills/interview/SKILL.md`;\n     - path `.gemini/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Cursor (`CursorAdapter`):\n     - new `TEMPLATES` rows `(FileKind.SKILL, 'cursor-interview', 'cursor-skill-interview', False)` and `(FileKind.SKILL, 'grok-interview', 'grok-skill-interview', False)`, right after `grok-skill-hscaffold`;\n     - `PATHS` `.cursor/skills/interview/SKILL.md` and `.grok/skills/interview/SKILL.md`;\n     - their `templates/templates.yaml` entries: `file: cursor/skills/interview/SKILL.md` and `file: grok/skills/interview/SKILL.md`, `scopes: [project]`, `repository-only: false`;\n     - the files `templates/cursor/skills/interview/SKILL.md` and `templates/grok/skills/interview/SKILL.md`;\n     - the project scope only.\n2. Every rendered interview skill opens with a front matter holding `name: interview` and a `description:`. Its body holds each of these texts: `docs/INTERVIEW.md`, `one question at a time`, `(Recommended)`, `(Proposed)`, `not applicable`, `Only the person answers`. The Claude Code skill also names the `AskUserQuestion` tool. A template may use `{{ project.name }}`.\n3. `hscaffold.modules.setup.interviews.skills.skill_install`: `class InterviewSkillInstall`.\n   - `SKILL_NAME: ClassVar[str] = 'interview'`.\n   - `def __init__(self, roots: ScopeRoots, engine_version: str, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.\n   - `def skill_files(self, config: HarnessConfig, scope: AiToolScope, tool: Optional[AiToolId] = None) -> List[Tuple[ManagedFile, bytes]]`: renders the scope with `ScopeRender(roots.of(scope), scope, toolset).render(config)`, and keeps the files of kind `ManagedFileKind.SKILL` whose `template` ends with `interview`. When `tool` is given it keeps only that tool's files. The files are sorted by path, and nothing is written.\n   - `def install(self, config: HarnessConfig, tool: Optional[AiToolId] = None) -> List[str]`:\n     - for each scope of `toolset.scopes(config, None)`, writes with `Generation(roots.of(scope), scope, engine_version).generate(batch)` only the interview skill files whose target file does not exist yet, so that the manifest of the scope lists them and keeps its other entries;\n     - returns the relative paths written, sorted;\n     - a second run returns `[]` and rewrites nothing;\n     - an installed skill that is out of date, or was edited by hand, is left as it is;\n     - the errors of `ScopeRender` and `Generation` propagate.\n4. The contract, in `tests/contracts/interview_skills/`, is parametrized with the ids `claude_code`, `codex`, `gemini` and `cursor`, plus global-scope cases for `claude_code` and `gemini`:\n   - the rendered files hold the skill at the item 1 paths;\n   - `Generation` lists the skill in the manifest;\n   - `Doctor(roots, engine_version, scope).diagnose()` reports the skill's check with `CheckStatus.OK`;\n   - the text holds the item 2 texts.",
    "done_when": "`uv run pytest tests/adapters/ai/gemini tests/adapters/ai/cursor -n 2` fails only on the new interview expectations, and every other test still passes; `uv run ruff check` and `uv run ruff format --check` pass on the five files.",
    "interface": "1. Each adapter's `interview` skill is a managed file of kind skill (`FileKind.SKILL`, `ManagedFileKind.SKILL`) whose template id ends with `interview`:\n   - Claude Code (`ClaudeCodeAdapter`, already in `SKILL_NAMES`):\n     - template `claude-code/skills/interview`, file `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`;\n     - path `.claude/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Codex (`CodexAdapter`, already in `SKILL_NAMES`):\n     - template `codex-skill-interview`, file `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`;\n     - path `.agents/skills/interview/SKILL.md` at the project scope.\n   - Gemini CLI (`GeminiAdapter`):\n     - a new `TEMPLATES` row `(FileKind.SKILL, 'interview', 'gemini-skill-interview', False)`, right after `gemini-skill-hscaffold`;\n     - its entry in `templates/templates.yaml`: `id: gemini-skill-interview`, `version: '1'`, `kind: skill`, `name: interview`, `file: skills/interview/SKILL.md`, `repository-only: false`, `scopes: [project, global]`;\n     - the file `templates/skills/interview/SKILL.md`;\n     - path `.gemini/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Cursor (`CursorAdapter`):\n     - new `TEMPLATES` rows `(FileKind.SKILL, 'cursor-interview', 'cursor-skill-interview', False)` and `(FileKind.SKILL, 'grok-interview', 'grok-skill-interview', False)`, right after `grok-skill-hscaffold`;\n     - `PATHS` `.cursor/skills/interview/SKILL.md` and `.grok/skills/interview/SKILL.md`;\n     - their `templates/templates.yaml` entries: `file: cursor/skills/interview/SKILL.md` and `file: grok/skills/interview/SKILL.md`, `scopes: [project]`, `repository-only: false`;\n     - the files `templates/cursor/skills/interview/SKILL.md` and `templates/grok/skills/interview/SKILL.md`;\n     - the project scope only.\n2. Every rendered interview skill opens with a front matter holding `name: interview` and a `description:`. Its body holds each of these texts: `docs/INTERVIEW.md`, `one question at a time`, `(Recommended)`, `(Proposed)`, `not applicable`, `Only the person answers`. The Claude Code skill also names the `AskUserQuestion` tool. A template may use `{{ project.name }}`.\n3. `hscaffold.modules.setup.interviews.skills.skill_install`: `class InterviewSkillInstall`.\n   - `SKILL_NAME: ClassVar[str] = 'interview'`.\n   - `def __init__(self, roots: ScopeRoots, engine_version: str, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.\n   - `def skill_files(self, config: HarnessConfig, scope: AiToolScope, tool: Optional[AiToolId] = None) -> List[Tuple[ManagedFile, bytes]]`: renders the scope with `ScopeRender(roots.of(scope), scope, toolset).render(config)`, and keeps the files of kind `ManagedFileKind.SKILL` whose `template` ends with `interview`. When `tool` is given it keeps only that tool's files. The files are sorted by path, and nothing is written.\n   - `def install(self, config: HarnessConfig, tool: Optional[AiToolId] = None) -> List[str]`:\n     - for each scope of `toolset.scopes(config, None)`, writes with `Generation(roots.of(scope), scope, engine_version).generate(batch)` only the interview skill files whose target file does not exist yet, so that the manifest of the scope lists them and keeps its other entries;\n     - returns the relative paths written, sorted;\n     - a second run returns `[]` and rewrites nothing;\n     - an installed skill that is out of date, or was edited by hand, is left as it is;\n     - the errors of `ScopeRender` and `Generation` propagate.\n4. The contract, in `tests/contracts/interview_skills/`, is parametrized with the ids `claude_code`, `codex`, `gemini` and `cursor`, plus global-scope cases for `claude_code` and `gemini`:\n   - the rendered files hold the skill at the item 1 paths;\n   - `Generation` lists the skill in the manifest;\n   - `Doctor(roots, engine_version, scope).diagnose()` reports the skill's check with `CheckStatus.OK`;\n   - the text holds the item 2 texts.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of the interview start flow and of the hscaffold interview command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/interviews/interview/conftest.py",
      "tests/setup/interviews/interview/test_interview_start.py",
      "tests/setup/interviews/interview/test_interview_existing_project.py",
      "tests/setup/commands/test_interview.py",
      "tests/commands/test_hscaffold.py"
    ],
    "brief": "Write the tests, before the code, of the `Interview` flow and of `InterviewCommand`, as pinned in the interface. Use `tests.setup.interviews.sample_source.SampleQuestionSource`, item 3 of the interface: another test task of this same wave writes that file, so import it by that path and do not write it yourself. For an interactive console, use the TTY stand-in of `tests/lifecycle/tty.py`, e.g. `TerminalConsole(probe=ModeProbe(stdin=<tty stand-in>, stdout=io.StringIO(), plain=True))`. Write `harness.yaml` with `HarnessConfigFile().write`, listing `claude-code` at the project scope, as `tests/lifecycle/` does.\n\n`test_interview_start.py` (TestInterviewStart) covers:\n- criterion 7: a non-interactive console raises `SETerminalNonInteractiveError`, and the folder is left byte for byte as it was;\n- with `harness.yaml` and the sample source: the Claude Code interview skill is written and listed in the manifest, `docs/INTERVIEW.md` is created with every sample topic `pending` and the header of the config, and `interview()` returns `ExitCode.SUCCESS`;\n- a second run writes no skill file, keeps `INTERVIEW.md` byte for byte, and prints `RECORD_KEPT`;\n- `ai-tools` empty, or a `--tool` not among them, raises `SEInterviewToolMissing`;\n- with no `harness.yaml`: `NO_CONFIG` is printed, no skill is written, and the record is created;\n- with no source: `NO_CATALOGUE` is printed and the record lists no topic.\n\n`test_interview_existing_project.py` (TestInterviewExistingProject) covers criterion 6 and UC-F11-07:\n- a folder with `pyproject.toml` prints `languages: python (Proposed, from pyproject.toml)`, and the record holds `TT-01.1` as `proposed` by `scan` from `pyproject.toml`, under Proposals to confirm and not under Decisions;\n- every file that existed before is unchanged (SHA-256);\n- a folder holding only `README.md` prints `NOTHING_FOUND`.\n\n`tests/setup/commands/test_interview.py` (TestInterviewCommand) covers:\n- criterion 7 end to end: the console script `hscaffold interview`, run as a child process with `stdin=subprocess.DEVNULL` in `tmp_path`, exits with code 2, creates no `docs/INTERVIEW.md` and no `.claude`, and asks nothing;\n- `hscaffold --help` lists `interview`, and `hscaffold interview --help` lists `--tool`.\n\nSee `tests/commands/test_console_script.py` and `tests/lifecycle/commands/` for how they run the command. In `tests/commands/test_hscaffold.py`, add `interview` only where the test lists the sub-commands, and change nothing else.\n\nThe specifications are:\n- [UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)\n- [UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md)\n- [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)\n- [REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)\n- [E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)\n- [D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md)\n\nRules: follow the Tests section of AGENT.md, with real files and no mocks.\n\nInterface (the tests and the code meet on it): 1. `hscaffold.modules.setup.interviews.interview`: `class Interview`.\n   - Constants:\n     - `CONFIG_FILE: ClassVar[str] = 'harness.yaml'`\n     - `PROPOSED_BY: ClassVar[str] = 'scan'`\n     - `NO_CATALOGUE_VERSION: ClassVar[str] = 'none'`\n     - `NO_TOOL: ClassVar[str] = 'none'`\n     - `NON_INTERACTIVE: ClassVar[str] = 'The interview needs a person: run hscaffold interview in a terminal.'`\n     - `NO_CONFIG: ClassVar[str] = 'No harness.yaml: run hscaffold init, then hscaffold upgrade, to install the interview skill.'`\n     - `NO_CATALOGUE: ClassVar[str] = 'The question catalogue is not shipped yet, so the record lists no topic.'`\n     - `RECORD_KEPT: ClassVar[str] = '{path} already exists and is kept as it is.'`\n     - `RECORD_CREATED: ClassVar[str] = 'Created {path}.'`\n     - `SKILL_WRITTEN: ClassVar[str] = 'Wrote {path}.'`\n     - `NOTHING_FOUND: ClassVar[str] = 'The scan found nothing it recognises.'`\n     - `PROPOSAL: ClassVar[str] = '{key}: {value} (Proposed, from {source})'`\n     - `NEXT_STEP: ClassVar[str] = 'Next: start the interview skill in {tool}.'`\n   - `def __init__(self, roots: ScopeRoots, engine_version: str, tool: Optional[AiToolId] = None, source: Optional[QuestionSource] = None, today: Optional[date] = None, toolset: Optional[Toolset] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`. The defaults are `date.today()`, a new `Toolset()` and a new `TerminalConsole()`.\n   - `def interview(self) -> ExitCode` does, in order:\n     1. When `self.console.probe.is_interactive()` is False, it logs at ERROR and raises `SETerminalNonInteractiveError` (`hscaffold.terminal.exceptions`, `EXIT_CODE` USAGE) with `NON_INTERACTIVE`. Nothing is read or written.\n     2. `config` is `HarnessConfigFile().load(roots.project / CONFIG_FILE)` when that file exists, else None.\n     3. `ProposalScan(roots.project)` gives `findings()` and `holds_project()`, before anything is written.\n     4. With a config:\n        - an empty `config.ai_tools`, or a `tool` not among the `id`s of `config.ai_tools`, raises `SEInterviewToolMissing`, whose message names the values of `AiToolId`;\n        - otherwise `InterviewSkillInstall(roots, engine_version, toolset).install(config, tool)` runs, and one `SKILL_WRITTEN` line is printed per path.\n\n        Without a config, the `NO_CONFIG` line is printed and no skill is written.\n     5. The record is at `roots.project / InterviewRecordFile.RECORD_PATH` (`docs/INTERVIEW.md`).\n        - When it exists, the `RECORD_KEPT` line is printed and the file is untouched.\n        - Otherwise the record is built with `AnswerRecorder().begin(...)`:\n          - `project_name`: `config.project.name`, else `roots.project.name`;\n          - `catalogue_version`: `source.catalogue_version()`, else `NO_CATALOGUE_VERSION`;\n          - `ai_tool`: `tool.value`, else the first `config.ai_tools` id value, else `NO_TOOL`;\n          - `started`: `today`;\n          - `topics`: `source.topics()`, else `[]`.\n        - Each finding is then proposed on every source question with the same `harness_key`, with `propose(record, question, finding.value, PROPOSED_BY, finding.source, today)`.\n        - The record is written with `InterviewRecordFile().write`, and the `RECORD_CREATED` line is printed. Without a source, the `NO_CATALOGUE` line is printed too.\n     6. One `PROPOSAL` line is printed per finding. When `holds_project()` is True and there is no finding, the `NOTHING_FOUND` line is printed.\n     7. With a config, one `NEXT_STEP` line is printed per tool interviewed, with its id value.\n     8. It returns `ExitCode.SUCCESS`.\n\n     Lines are printed through `console.line` or `console.write`. Tests look for these texts as substrings of the output.\n\n   It relies on:\n   - `hscaffold.modules.setup.interviews.sources.source.QuestionSource` (Protocol: `catalogue_version() -> str`, `topics() -> List[InterviewTopic]`, `questions(topic_id) -> List[InterviewQuestion]`);\n   - `hscaffold.modules.setup.interviews.answers.answer_recorder.AnswerRecorder` (`begin`, `propose`);\n   - `hscaffold.modules.setup.interviews.records.record_file.InterviewRecordFile` (`RECORD_PATH`, `write`);\n   - `hscaffold.modules.setup.interviews.proposals.proposal_scan.ProposalScan` (`findings() -> List[ScanFinding]`, `holds_project() -> bool`);\n   - `hscaffold.modules.setup.interviews.skills.skill_install.InterviewSkillInstall` (`install(config, tool) -> List[str]`);\n   - `hscaffold.modules.setup.interviews.exceptions.SEInterviewToolMissing` (`EXIT_CODE` USAGE);\n   - `hscaffold.config.harness_config_file.HarnessConfigFile` (`load(path) -> HarnessConfig`);\n   - `ScopeRoots` (`project`, `home`, `of(scope)`).\n2. `hscaffold.commands.interviews.interview`: `class InterviewCommand(LifecycleCommand)` (`hscaffold.commands.lifecycle.LifecycleCommand`, with `_roots()` and `_leave(ctx, code)`).\n   - Constants:\n     - `NAME: ClassVar[str] = 'interview'`\n     - `HELP: ClassVar[str] = 'Start the requirements interview: install its skill, create INTERVIEW.md and propose what the folder shows.'`\n     - `TOOL_HELP: ClassVar[str] = 'AI coding tool to interview with, one of the ai-tools of harness.yaml. Every one when omitted.'`\n   - `def __init__(self, version: Optional[PackageVersion] = None, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.\n   - `def callback(self) -> Callable[..., None]` returns `self.interview`.\n   - `def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option('--tool', help=InterviewCommand.TOOL_HELP)] = None) -> None` calls `Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).interview()`, then `self._leave(ctx, code)`. It holds no branch.\n   - `HscaffoldCommand.application()` (`src/hscaffold/commands/hscaffold.py`) registers it with `InterviewCommand(version=self.version).register(app)`, after doctor.\n   - `SETerminalNonInteractiveError` reaches `ErrorReport.guard`, which exits with code 2.\n3. The test helper `tests/setup/interviews/sample_source.py`, written by a sibling test task of the same wave: `class SampleQuestionSource`, which satisfies `QuestionSource`.\n   - `catalogue_version()` returns `'1'`.\n   - Its topics: `FT-01` 'Product vision' (functional), `TT-01` 'Languages' (technical), `TT-02` 'Git host' (technical).\n   - Its questions:\n     - `FT-01.1` 'What does the product do?': no option, position 1 of 1.\n     - `TT-01.1` 'Which languages will the project use?': options `python` 'Python' (recommended) and `typescript` 'TypeScript'; harness_key `languages`; position 1 of 2.\n     - `TT-02.1` 'Which Git host will the project use?': options `github` 'GitHub' (recommended), `gitlab` 'GitLab' and `bitbucket` 'Bitbucket'; harness_key `git.host`; position 2 of 2.",
    "done_when": "`uv run pytest tests/setup/interviews/interview tests/setup/commands -n 2` collects every test and fails only because `Interview` and `InterviewCommand` (or, before its sibling task is integrated, `tests.setup.interviews.sample_source`) do not exist yet; `uv run pytest tests/commands -n 2` fails only on the new `interview` expectation; `uv run ruff check` and `uv run ruff format --check` pass on the five files.",
    "interface": "1. `hscaffold.modules.setup.interviews.interview`: `class Interview`.\n   - Constants:\n     - `CONFIG_FILE: ClassVar[str] = 'harness.yaml'`\n     - `PROPOSED_BY: ClassVar[str] = 'scan'`\n     - `NO_CATALOGUE_VERSION: ClassVar[str] = 'none'`\n     - `NO_TOOL: ClassVar[str] = 'none'`\n     - `NON_INTERACTIVE: ClassVar[str] = 'The interview needs a person: run hscaffold interview in a terminal.'`\n     - `NO_CONFIG: ClassVar[str] = 'No harness.yaml: run hscaffold init, then hscaffold upgrade, to install the interview skill.'`\n     - `NO_CATALOGUE: ClassVar[str] = 'The question catalogue is not shipped yet, so the record lists no topic.'`\n     - `RECORD_KEPT: ClassVar[str] = '{path} already exists and is kept as it is.'`\n     - `RECORD_CREATED: ClassVar[str] = 'Created {path}.'`\n     - `SKILL_WRITTEN: ClassVar[str] = 'Wrote {path}.'`\n     - `NOTHING_FOUND: ClassVar[str] = 'The scan found nothing it recognises.'`\n     - `PROPOSAL: ClassVar[str] = '{key}: {value} (Proposed, from {source})'`\n     - `NEXT_STEP: ClassVar[str] = 'Next: start the interview skill in {tool}.'`\n   - `def __init__(self, roots: ScopeRoots, engine_version: str, tool: Optional[AiToolId] = None, source: Optional[QuestionSource] = None, today: Optional[date] = None, toolset: Optional[Toolset] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`. The defaults are `date.today()`, a new `Toolset()` and a new `TerminalConsole()`.\n   - `def interview(self) -> ExitCode` does, in order:\n     1. When `self.console.probe.is_interactive()` is False, it logs at ERROR and raises `SETerminalNonInteractiveError` (`hscaffold.terminal.exceptions`, `EXIT_CODE` USAGE) with `NON_INTERACTIVE`. Nothing is read or written.\n     2. `config` is `HarnessConfigFile().load(roots.project / CONFIG_FILE)` when that file exists, else None.\n     3. `ProposalScan(roots.project)` gives `findings()` and `holds_project()`, before anything is written.\n     4. With a config:\n        - an empty `config.ai_tools`, or a `tool` not among the `id`s of `config.ai_tools`, raises `SEInterviewToolMissing`, whose message names the values of `AiToolId`;\n        - otherwise `InterviewSkillInstall(roots, engine_version, toolset).install(config, tool)` runs, and one `SKILL_WRITTEN` line is printed per path.\n\n        Without a config, the `NO_CONFIG` line is printed and no skill is written.\n     5. The record is at `roots.project / InterviewRecordFile.RECORD_PATH` (`docs/INTERVIEW.md`).\n        - When it exists, the `RECORD_KEPT` line is printed and the file is untouched.\n        - Otherwise the record is built with `AnswerRecorder().begin(...)`:\n          - `project_name`: `config.project.name`, else `roots.project.name`;\n          - `catalogue_version`: `source.catalogue_version()`, else `NO_CATALOGUE_VERSION`;\n          - `ai_tool`: `tool.value`, else the first `config.ai_tools` id value, else `NO_TOOL`;\n          - `started`: `today`;\n          - `topics`: `source.topics()`, else `[]`.\n        - Each finding is then proposed on every source question with the same `harness_key`, with `propose(record, question, finding.value, PROPOSED_BY, finding.source, today)`.\n        - The record is written with `InterviewRecordFile().write`, and the `RECORD_CREATED` line is printed. Without a source, the `NO_CATALOGUE` line is printed too.\n     6. One `PROPOSAL` line is printed per finding. When `holds_project()` is True and there is no finding, the `NOTHING_FOUND` line is printed.\n     7. With a config, one `NEXT_STEP` line is printed per tool interviewed, with its id value.\n     8. It returns `ExitCode.SUCCESS`.\n\n     Lines are printed through `console.line` or `console.write`. Tests look for these texts as substrings of the output.\n\n   It relies on:\n   - `hscaffold.modules.setup.interviews.sources.source.QuestionSource` (Protocol: `catalogue_version() -> str`, `topics() -> List[InterviewTopic]`, `questions(topic_id) -> List[InterviewQuestion]`);\n   - `hscaffold.modules.setup.interviews.answers.answer_recorder.AnswerRecorder` (`begin`, `propose`);\n   - `hscaffold.modules.setup.interviews.records.record_file.InterviewRecordFile` (`RECORD_PATH`, `write`);\n   - `hscaffold.modules.setup.interviews.proposals.proposal_scan.ProposalScan` (`findings() -> List[ScanFinding]`, `holds_project() -> bool`);\n   - `hscaffold.modules.setup.interviews.skills.skill_install.InterviewSkillInstall` (`install(config, tool) -> List[str]`);\n   - `hscaffold.modules.setup.interviews.exceptions.SEInterviewToolMissing` (`EXIT_CODE` USAGE);\n   - `hscaffold.config.harness_config_file.HarnessConfigFile` (`load(path) -> HarnessConfig`);\n   - `ScopeRoots` (`project`, `home`, `of(scope)`).\n2. `hscaffold.commands.interviews.interview`: `class InterviewCommand(LifecycleCommand)` (`hscaffold.commands.lifecycle.LifecycleCommand`, with `_roots()` and `_leave(ctx, code)`).\n   - Constants:\n     - `NAME: ClassVar[str] = 'interview'`\n     - `HELP: ClassVar[str] = 'Start the requirements interview: install its skill, create INTERVIEW.md and propose what the folder shows.'`\n     - `TOOL_HELP: ClassVar[str] = 'AI coding tool to interview with, one of the ai-tools of harness.yaml. Every one when omitted.'`\n   - `def __init__(self, version: Optional[PackageVersion] = None, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.\n   - `def callback(self) -> Callable[..., None]` returns `self.interview`.\n   - `def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option('--tool', help=InterviewCommand.TOOL_HELP)] = None) -> None` calls `Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).interview()`, then `self._leave(ctx, code)`. It holds no branch.\n   - `HscaffoldCommand.application()` (`src/hscaffold/commands/hscaffold.py`) registers it with `InterviewCommand(version=self.version).register(app)`, after doctor.\n   - `SETerminalNonInteractiveError` reaches `ErrorReport.guard`, which exits with code 2.\n3. The test helper `tests/setup/interviews/sample_source.py`, written by a sibling test task of the same wave: `class SampleQuestionSource`, which satisfies `QuestionSource`.\n   - `catalogue_version()` returns `'1'`.\n   - Its topics: `FT-01` 'Product vision' (functional), `TT-01` 'Languages' (technical), `TT-02` 'Git host' (technical).\n   - Its questions:\n     - `FT-01.1` 'What does the product do?': no option, position 1 of 1.\n     - `TT-01.1` 'Which languages will the project use?': options `python` 'Python' (recommended) and `typescript` 'TypeScript'; harness_key `languages`; position 1 of 2.\n     - `TT-02.1` 'Which Git host will the project use?': options `github` 'GitHub' (recommended), `gitlab` 'GitLab' and `bitbucket` 'Bitbucket'; harness_key `git.host`; position 2 of 2.",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Models of the interview record: answers, topics and records",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/models/interviews/__init__.py",
      "src/hscaffold/models/interviews/answers/__init__.py",
      "src/hscaffold/models/interviews/answers/enums.py",
      "src/hscaffold/models/interviews/answers/answer.py",
      "src/hscaffold/models/interviews/answers/exceptions/__init__.py",
      "src/hscaffold/models/interviews/answers/exceptions/interview_answer_exceptions.py",
      "src/hscaffold/models/interviews/topics/__init__.py",
      "src/hscaffold/models/interviews/topics/enums.py",
      "src/hscaffold/models/interviews/topics/topic.py",
      "src/hscaffold/models/interviews/topics/exceptions/__init__.py",
      "src/hscaffold/models/interviews/topics/exceptions/interview_topic_exceptions.py",
      "src/hscaffold/models/interviews/records/__init__.py",
      "src/hscaffold/models/interviews/records/enums.py",
      "src/hscaffold/models/interviews/records/record.py",
      "src/hscaffold/models/interviews/records/exceptions/__init__.py",
      "src/hscaffold/models/interviews/records/exceptions/interview_record_exceptions.py"
    ],
    "brief": "Create the package `hscaffold.models.interviews` with the models of the interview record, exactly as pinned in the interface, so that the tests of K01 pass.\n\nThey apply:\n- [E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)\n- [E-F11-04](docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md)\n- [BR-F11-01](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md): no open or not-applicable topic without its reason;\n- [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md): no answer without its author.\n\nFollow `AGENT.md` (its Harness-Scaffold section first) and D37:\n- models import only `hscaffold.models` and `hscaffold.exceptions`, and never log;\n- no `@classmethod`;\n- one class per file, the enums in `enums.py` sorted with `@unique`, and the exceptions grouped with their base first and re-exported in a sorted `__all__`;\n- Google docstrings with `Attributes:` listing every field and constant;\n- one sentence per message line, `Invalid <field>: {value!r}.` then `Must be ...`.\n\nCopy the model shape from `src/hscaffold/models/lifecycle/changes/` and the alias configuration from `src/hscaffold/models/managed/manifests/manifest.py`. You own `src/hscaffold/models/interviews/__init__.py`. Other tasks add sibling folders.\n\nInterface (the tests and the code meet on it): Package `hscaffold.models.interviews` (`src/hscaffold/models/interviews/`).\n\nShared rules for every model:\n- Pydantic v2 `BaseModel`; never logs; no `@classmethod`.\n- `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`, as `hscaffold.models.managed.manifests.manifest.Manifest` declares it. Python builds the models by field name, and files use the kebab-case aliases.\n- Every field has `Field(description=...)` and a `validate_<field>` `@field_validator(mode='before')` that raises its own exception.\n- Strings are stripped and an empty one is refused. `None` becomes the default when the field has one. `bool` is refused where a number is expected.\n- Exceptions use the constructor of `hscaffold.exceptions.SEInvalidModelException`.\n\n1. `hscaffold.models.interviews.answers.enums`: `@unique class AnswerState(StrEnum)` with `ANSWERED = 'answered'`, `NOT_APPLICABLE = 'not-applicable'`, `OPEN = 'open'`, `PROPOSED = 'proposed'`.\n2. `hscaffold.models.interviews.answers.answer`: `class InterviewAnswer(BaseModel)`. Fields in this order:\n   - `id: str`: `<topic id>.<n>`, where n is a positive integer and there is no whitespace, e.g. `TT-02.1`. Otherwise `SEInterviewAnswerInvalidId`.\n   - `question: str`\n   - `answer: Optional[str] = None`\n   - `option: Optional[str] = None`: an option id, or `free`.\n   - `state: AnswerState`\n   - `given_by: Optional[str] = None`\n   - `proposed_by: Optional[str] = None`: `agent`, `scan` or a pack id.\n   - `source: Optional[str] = None`: a file, optionally followed by `:<line>`.\n   - `on: date`: a `date` or an ISO 8601 date string. A `datetime` is refused.\n   - `harness_key: Optional[str] = None`: no whitespace.\n   - `reason: Optional[str] = None`\n\n   `@property def topic_id(self) -> str` gives the id before its last `.`.\n\n   `@model_validator(mode='after')` refuses:\n   - `answered` with no `answer`: `SEInterviewAnswerNoText`;\n   - `answered` with no `given_by`: `SEInterviewAnswerNoAuthor`;\n   - `proposed` with no `answer`: `SEInterviewAnswerNoText`;\n   - `proposed` with no `proposed_by`: `SEInterviewAnswerNoSource`;\n   - `open` or `not-applicable` with no `reason`: `SEInterviewAnswerNoReason`.\n\n   Exceptions are in `hscaffold.models.interviews.answers.exceptions`, file `interview_answer_exceptions.py`, re-exported by its `__init__.py` in a sorted `__all__`. `SEInvalidInterviewAnswerException(SEInvalidModelException)` comes first, then its subclasses, sorted by name: `SEInterviewAnswerInvalidAnswer`, `SEInterviewAnswerInvalidGivenBy`, `SEInterviewAnswerInvalidHarnessKey`, `SEInterviewAnswerInvalidId`, `SEInterviewAnswerInvalidOn`, `SEInterviewAnswerInvalidOption`, `SEInterviewAnswerInvalidProposedBy`, `SEInterviewAnswerInvalidQuestion`, `SEInterviewAnswerInvalidReason`, `SEInterviewAnswerInvalidSource`, `SEInterviewAnswerInvalidState`, `SEInterviewAnswerNoAuthor`, `SEInterviewAnswerNoReason`, `SEInterviewAnswerNoSource`, `SEInterviewAnswerNoText`.\n3. `hscaffold.models.interviews.topics.enums`, in this order:\n   - `@unique class InterviewPart(StrEnum)` with `FUNCTIONAL = 'functional'`, `TECHNICAL = 'technical'`;\n   - `@unique class TopicState(StrEnum)` with `ANSWERED = 'answered'`, `IN_PROGRESS = 'in-progress'`, `NOT_APPLICABLE = 'not-applicable'`, `OPEN = 'open'`, `PENDING = 'pending'`, `TO_REVIEW = 'to-review'`.\n4. `hscaffold.models.interviews.topics.topic`: `class InterviewTopic(BaseModel)`. Fields:\n   - `id: str`: no whitespace and no `.`, e.g. `TT-02`.\n   - `title: str`\n   - `part: InterviewPart`\n   - `state: TopicState = TopicState.PENDING`\n   - `reason: Optional[str] = None`\n   - `answers: List[InterviewAnswer] = []`\n\n   `@model_validator(mode='after')` refuses:\n   - `open` or `not-applicable` with no reason: `SEInterviewTopicNoReason`;\n   - an answer whose `topic_id` is not `id`: `SEInterviewTopicForeignAnswer`;\n   - two answers with one id: `SEInterviewTopicDuplicateAnswer`.\n\n   Exceptions are in `hscaffold.models.interviews.topics.exceptions`, file `interview_topic_exceptions.py`. `SEInvalidInterviewTopicException(SEInvalidModelException)` comes first, then, sorted: `SEInterviewTopicDuplicateAnswer`, `SEInterviewTopicForeignAnswer`, `SEInterviewTopicInvalidAnswers`, `SEInterviewTopicInvalidId`, `SEInterviewTopicInvalidPart`, `SEInterviewTopicInvalidReason`, `SEInterviewTopicInvalidState`, `SEInterviewTopicInvalidTitle`, `SEInterviewTopicNoReason`.\n5. `hscaffold.models.interviews.records.enums`: `@unique class RecordStatus(StrEnum)` with `CONFIRMED = 'confirmed'`, `DRAFT = 'draft'`, `IN_REVIEW = 'in-review'`.\n6. `hscaffold.models.interviews.records.record`: `class InterviewRecord(BaseModel)`. Fields:\n   - `project_name: str`\n   - `status: RecordStatus = RecordStatus.DRAFT`\n   - `catalogue_version: str`: an int (never a bool) becomes its string.\n   - `started: date`\n   - `ai_tool: str`\n   - `topics: List[InterviewTopic] = []`\n\n   `@model_validator(mode='after')` refuses a duplicate topic id with `SEInterviewRecordDuplicateTopic`.\n\n   Public members:\n   - `@property decisions -> List[InterviewTopic]`: the `answered` topics, sorted by id;\n   - `@property proposals -> List[InterviewAnswer]`: every `proposed` answer, in topic order;\n   - `@property open_topics -> List[InterviewTopic]`: sorted by id;\n   - `@property not_applicable_topics -> List[InterviewTopic]`: sorted by id;\n   - `def topic(self, topic_id: str) -> Optional[InterviewTopic]`.\n\n   Exceptions are in `hscaffold.models.interviews.records.exceptions`, file `interview_record_exceptions.py`. `SEInvalidInterviewRecordException(SEInvalidModelException)` comes first, then, sorted: `SEInterviewRecordDuplicateTopic`, `SEInterviewRecordInvalidAiTool`, `SEInterviewRecordInvalidCatalogueVersion`, `SEInterviewRecordInvalidProjectName`, `SEInterviewRecordInvalidStarted`, `SEInterviewRecordInvalidStatus`, `SEInterviewRecordInvalidTopics`.",
    "done_when": "`uv run pytest tests/models/interviews/answers tests/models/interviews/topics tests/models/interviews/records -n 2` passes; `uv run ruff check src/hscaffold/models/interviews`, `uv run ruff format --check src/hscaffold/models/interviews` and `uv run mypy src` pass; `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Package `hscaffold.models.interviews` (`src/hscaffold/models/interviews/`).\n\nShared rules for every model:\n- Pydantic v2 `BaseModel`; never logs; no `@classmethod`.\n- `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`, as `hscaffold.models.managed.manifests.manifest.Manifest` declares it. Python builds the models by field name, and files use the kebab-case aliases.\n- Every field has `Field(description=...)` and a `validate_<field>` `@field_validator(mode='before')` that raises its own exception.\n- Strings are stripped and an empty one is refused. `None` becomes the default when the field has one. `bool` is refused where a number is expected.\n- Exceptions use the constructor of `hscaffold.exceptions.SEInvalidModelException`.\n\n1. `hscaffold.models.interviews.answers.enums`: `@unique class AnswerState(StrEnum)` with `ANSWERED = 'answered'`, `NOT_APPLICABLE = 'not-applicable'`, `OPEN = 'open'`, `PROPOSED = 'proposed'`.\n2. `hscaffold.models.interviews.answers.answer`: `class InterviewAnswer(BaseModel)`. Fields in this order:\n   - `id: str`: `<topic id>.<n>`, where n is a positive integer and there is no whitespace, e.g. `TT-02.1`. Otherwise `SEInterviewAnswerInvalidId`.\n   - `question: str`\n   - `answer: Optional[str] = None`\n   - `option: Optional[str] = None`: an option id, or `free`.\n   - `state: AnswerState`\n   - `given_by: Optional[str] = None`\n   - `proposed_by: Optional[str] = None`: `agent`, `scan` or a pack id.\n   - `source: Optional[str] = None`: a file, optionally followed by `:<line>`.\n   - `on: date`: a `date` or an ISO 8601 date string. A `datetime` is refused.\n   - `harness_key: Optional[str] = None`: no whitespace.\n   - `reason: Optional[str] = None`\n\n   `@property def topic_id(self) -> str` gives the id before its last `.`.\n\n   `@model_validator(mode='after')` refuses:\n   - `answered` with no `answer`: `SEInterviewAnswerNoText`;\n   - `answered` with no `given_by`: `SEInterviewAnswerNoAuthor`;\n   - `proposed` with no `answer`: `SEInterviewAnswerNoText`;\n   - `proposed` with no `proposed_by`: `SEInterviewAnswerNoSource`;\n   - `open` or `not-applicable` with no `reason`: `SEInterviewAnswerNoReason`.\n\n   Exceptions are in `hscaffold.models.interviews.answers.exceptions`, file `interview_answer_exceptions.py`, re-exported by its `__init__.py` in a sorted `__all__`. `SEInvalidInterviewAnswerException(SEInvalidModelException)` comes first, then its subclasses, sorted by name: `SEInterviewAnswerInvalidAnswer`, `SEInterviewAnswerInvalidGivenBy`, `SEInterviewAnswerInvalidHarnessKey`, `SEInterviewAnswerInvalidId`, `SEInterviewAnswerInvalidOn`, `SEInterviewAnswerInvalidOption`, `SEInterviewAnswerInvalidProposedBy`, `SEInterviewAnswerInvalidQuestion`, `SEInterviewAnswerInvalidReason`, `SEInterviewAnswerInvalidSource`, `SEInterviewAnswerInvalidState`, `SEInterviewAnswerNoAuthor`, `SEInterviewAnswerNoReason`, `SEInterviewAnswerNoSource`, `SEInterviewAnswerNoText`.\n3. `hscaffold.models.interviews.topics.enums`, in this order:\n   - `@unique class InterviewPart(StrEnum)` with `FUNCTIONAL = 'functional'`, `TECHNICAL = 'technical'`;\n   - `@unique class TopicState(StrEnum)` with `ANSWERED = 'answered'`, `IN_PROGRESS = 'in-progress'`, `NOT_APPLICABLE = 'not-applicable'`, `OPEN = 'open'`, `PENDING = 'pending'`, `TO_REVIEW = 'to-review'`.\n4. `hscaffold.models.interviews.topics.topic`: `class InterviewTopic(BaseModel)`. Fields:\n   - `id: str`: no whitespace and no `.`, e.g. `TT-02`.\n   - `title: str`\n   - `part: InterviewPart`\n   - `state: TopicState = TopicState.PENDING`\n   - `reason: Optional[str] = None`\n   - `answers: List[InterviewAnswer] = []`\n\n   `@model_validator(mode='after')` refuses:\n   - `open` or `not-applicable` with no reason: `SEInterviewTopicNoReason`;\n   - an answer whose `topic_id` is not `id`: `SEInterviewTopicForeignAnswer`;\n   - two answers with one id: `SEInterviewTopicDuplicateAnswer`.\n\n   Exceptions are in `hscaffold.models.interviews.topics.exceptions`, file `interview_topic_exceptions.py`. `SEInvalidInterviewTopicException(SEInvalidModelException)` comes first, then, sorted: `SEInterviewTopicDuplicateAnswer`, `SEInterviewTopicForeignAnswer`, `SEInterviewTopicInvalidAnswers`, `SEInterviewTopicInvalidId`, `SEInterviewTopicInvalidPart`, `SEInterviewTopicInvalidReason`, `SEInterviewTopicInvalidState`, `SEInterviewTopicInvalidTitle`, `SEInterviewTopicNoReason`.\n5. `hscaffold.models.interviews.records.enums`: `@unique class RecordStatus(StrEnum)` with `CONFIRMED = 'confirmed'`, `DRAFT = 'draft'`, `IN_REVIEW = 'in-review'`.\n6. `hscaffold.models.interviews.records.record`: `class InterviewRecord(BaseModel)`. Fields:\n   - `project_name: str`\n   - `status: RecordStatus = RecordStatus.DRAFT`\n   - `catalogue_version: str`: an int (never a bool) becomes its string.\n   - `started: date`\n   - `ai_tool: str`\n   - `topics: List[InterviewTopic] = []`\n\n   `@model_validator(mode='after')` refuses a duplicate topic id with `SEInterviewRecordDuplicateTopic`.\n\n   Public members:\n   - `@property decisions -> List[InterviewTopic]`: the `answered` topics, sorted by id;\n   - `@property proposals -> List[InterviewAnswer]`: every `proposed` answer, in topic order;\n   - `@property open_topics -> List[InterviewTopic]`: sorted by id;\n   - `@property not_applicable_topics -> List[InterviewTopic]`: sorted by id;\n   - `def topic(self, topic_id: str) -> Optional[InterviewTopic]`.\n\n   Exceptions are in `hscaffold.models.interviews.records.exceptions`, file `interview_record_exceptions.py`. `SEInvalidInterviewRecordException(SEInvalidModelException)` comes first, then, sorted: `SEInterviewRecordDuplicateTopic`, `SEInterviewRecordInvalidAiTool`, `SEInterviewRecordInvalidCatalogueVersion`, `SEInterviewRecordInvalidProjectName`, `SEInterviewRecordInvalidStarted`, `SEInterviewRecordInvalidStatus`, `SEInterviewRecordInvalidTopics`.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Models of the scan findings and markers",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/models/interviews/findings/__init__.py",
      "src/hscaffold/models/interviews/findings/finding.py",
      "src/hscaffold/models/interviews/findings/exceptions/__init__.py",
      "src/hscaffold/models/interviews/findings/exceptions/scan_finding_exceptions.py",
      "src/hscaffold/models/interviews/markers/__init__.py",
      "src/hscaffold/models/interviews/markers/marker.py",
      "src/hscaffold/models/interviews/markers/exceptions/__init__.py",
      "src/hscaffold/models/interviews/markers/exceptions/scan_marker_exceptions.py"
    ],
    "brief": "Create `ScanFinding` and `ScanMarker` in `src/hscaffold/models/interviews/`, exactly as pinned in the interface, so that the tests of K03 pass. They carry what the read-only scan of an existing project proposes, with its source ([UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md), [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).\n\nFollow `AGENT.md` (its Harness-Scaffold section first) and D37:\n- models import only `hscaffold.models` and `hscaffold.exceptions`, and never log;\n- no `@classmethod`;\n- the exceptions are grouped with their base first and re-exported in a sorted `__all__`;\n- Google docstrings.\n\nCopy the shape from `src/hscaffold/models/lifecycle/changes/`. `src/hscaffold/models/interviews/__init__.py` belongs to K10: do not create it. When your tests cannot import without it, report it in `blocked_by`.\n\nInterface (the tests and the code meet on it): These models follow the shared model rules of `hscaffold.models.interviews`:\n- Pydantic v2; never logs; no `@classmethod`.\n- `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`, as `Manifest` declares it.\n- Every field has a `Field(description=...)` and a `validate_<field>` `@field_validator(mode='before')` raising its own exception.\n- Strings are stripped, and empty ones are refused.\n\n1. `hscaffold.models.interviews.findings.finding`: `class ScanFinding(BaseModel)`. Fields:\n   - `harness_key: str`: no whitespace, e.g. `languages`.\n   - `value: str`: e.g. `python`.\n   - `source: str`: a relative path with `/` separators, optionally followed by `:<line>`, e.g. `pyproject.toml`.\n\n   Exceptions are in `hscaffold.models.interviews.findings.exceptions`, file `scan_finding_exceptions.py`, re-exported in a sorted `__all__`. `SEInvalidScanFindingException(SEInvalidModelException)` comes first, then, sorted: `SEScanFindingInvalidHarnessKey`, `SEScanFindingInvalidSource`, `SEScanFindingInvalidValue`.\n2. `hscaffold.models.interviews.markers.marker`: `class ScanMarker(BaseModel)`. Fields:\n   - `file: str`: a relative path with `/` separators; absolute, or holding a `..` part, is refused with `SEScanMarkerInvalidFile`.\n   - `harness_key: str`: no whitespace.\n   - `value: str`\n\n   Exceptions are in `hscaffold.models.interviews.markers.exceptions`, file `scan_marker_exceptions.py`. `SEInvalidScanMarkerException(SEInvalidModelException)` comes first, then, sorted: `SEScanMarkerInvalidFile`, `SEScanMarkerInvalidHarnessKey`, `SEScanMarkerInvalidValue`.",
    "done_when": "`uv run pytest tests/models/interviews/findings tests/models/interviews/markers -n 2` passes; `uv run ruff check`, `uv run ruff format --check` and `uv run mypy src` pass; `uv run pytest tests/conventions -n 2` passes.",
    "interface": "These models follow the shared model rules of `hscaffold.models.interviews`:\n- Pydantic v2; never logs; no `@classmethod`.\n- `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`, as `Manifest` declares it.\n- Every field has a `Field(description=...)` and a `validate_<field>` `@field_validator(mode='before')` raising its own exception.\n- Strings are stripped, and empty ones are refused.\n\n1. `hscaffold.models.interviews.findings.finding`: `class ScanFinding(BaseModel)`. Fields:\n   - `harness_key: str`: no whitespace, e.g. `languages`.\n   - `value: str`: e.g. `python`.\n   - `source: str`: a relative path with `/` separators, optionally followed by `:<line>`, e.g. `pyproject.toml`.\n\n   Exceptions are in `hscaffold.models.interviews.findings.exceptions`, file `scan_finding_exceptions.py`, re-exported in a sorted `__all__`. `SEInvalidScanFindingException(SEInvalidModelException)` comes first, then, sorted: `SEScanFindingInvalidHarnessKey`, `SEScanFindingInvalidSource`, `SEScanFindingInvalidValue`.\n2. `hscaffold.models.interviews.markers.marker`: `class ScanMarker(BaseModel)`. Fields:\n   - `file: str`: a relative path with `/` separators; absolute, or holding a `..` part, is refused with `SEScanMarkerInvalidFile`.\n   - `harness_key: str`: no whitespace.\n   - `value: str`\n\n   Exceptions are in `hscaffold.models.interviews.markers.exceptions`, file `scan_marker_exceptions.py`. `SEInvalidScanMarkerException(SEInvalidModelException)` comes first, then, sorted: `SEScanMarkerInvalidFile`, `SEScanMarkerInvalidHarnessKey`, `SEScanMarkerInvalidValue`.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "The interview module package and its error family",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/modules/setup/interviews/__init__.py",
      "src/hscaffold/modules/setup/interviews/exceptions/__init__.py",
      "src/hscaffold/modules/setup/interviews/exceptions/interview_errors.py"
    ],
    "brief": "Create the package `hscaffold.modules.setup.interviews` and its error family `SEInterviewError`, with only item 1 of the interface, so that `tests/setup/interviews/exceptions/test_interview_errors.py` (K04) passes. Items 2 to 5 of the interface are built by K19 and are given here only so that you see how the errors are used.\n\nCopy the shape of `src/hscaffold/modules/lifecycle/exceptions/lifecycle_errors.py`: one family per file, the base first, an `EXIT_CODE` per class, the docstrings `Raised when ...`, and a sorted `__all__`. Only `hscaffold/exceptions/base_exceptions.py` defines roots.\n\nThe errors serve:\n- [UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), error flows 1 and 6: no tool, and a record that cannot be created;\n- [BR-F11-01](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md): a reason is required;\n- [BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md): the options offered.\n\nRules: AGENT.md, its Harness-Scaffold section first.\n\nInterface (the tests and the code meet on it): The models come from `hscaffold.models.interviews`:\n- `answers.answer.InterviewAnswer`, with `id`, `question`, `answer`, `option`, `state`, `given_by`, `proposed_by`, `source`, `on`, `harness_key`, `reason` and the property `topic_id`;\n- `answers.enums.AnswerState`: answered, not-applicable, open, proposed;\n- `topics.topic.InterviewTopic`, with `id`, `title`, `part`, `state`, `reason`, `answers`;\n- `topics.enums.InterviewPart`: functional, technical;\n- `topics.enums.TopicState`: answered, in-progress, not-applicable, open, pending, to-review;\n- `records.record.InterviewRecord`, with `project_name`, `status`, `catalogue_version`, `started`, `ai_tool`, `topics`, the properties `decisions`, `proposals`, `open_topics`, `not_applicable_topics`, and `topic(topic_id)`;\n- `records.enums.RecordStatus`: confirmed, draft, in-review;\n- `questions.question.InterviewQuestion`, with `id`, `topic_id`, `topic_title`, `part`, `position`, `total`, `text`, `options`, `harness_key`;\n- `questions.options.option.QuestionOption`, with `id`, `label`, `description`, `recommended`, `proposed_from`.\n\n1. `hscaffold.modules.setup.interviews.exceptions`, file `interview_errors.py`, re-exported in a sorted `__all__`. `class SEInterviewError(SEError)` has `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`. Its subclasses, sorted by name, each with its own `EXIT_CODE`:\n   - `SEInterviewMarkersUnreadable`, FAILURE: the markers catalogue of the scan cannot be read or is invalid;\n   - `SEInterviewOptionUnknown`, USAGE;\n   - `SEInterviewReasonMissing`, USAGE: a topic left open or not applicable with no reason;\n   - `SEInterviewRecordUnwritable`, FAILURE;\n   - `SEInterviewToolMissing`, USAGE: no AI coding tool to interview with;\n   - `SEInterviewTopicUnknown`, USAGE.\n\n   Their constructor is that of `hscaffold.modules.lifecycle.exceptions.SELifecycleError`.\n2. `hscaffold.modules.setup.interviews.sources.source`: `class QuestionSource(Protocol)` with:\n   - `def catalogue_version(self) -> str`;\n   - `def topics(self) -> List[InterviewTopic]`: every topic, functional first, each `pending` with no answer;\n   - `def questions(self, topic_id: str) -> List[InterviewQuestion]`: the topic's questions, in order.\n3. `hscaffold.modules.setup.interviews.answers.answer_recorder`: `class AnswerRecorder`, with `FREE_OPTION: ClassVar[str] = 'free'` and `def __init__(self, logger: Optional[Logger] = None) -> None`. Its methods:\n   - `def begin(self, project_name: str, catalogue_version: str, ai_tool: str, started: date, topics: Sequence[InterviewTopic]) -> InterviewRecord`: status `draft`, and every topic copied in order as `pending`, with no answer and no reason.\n   - `def choose(self, record: InterviewRecord, question: InterviewQuestion, option_id: str, person: str, on: date) -> InterviewRecord`: the answer is `answered`, with `answer` set to the option's label, `option` to its id, `given_by` to the person, `source` to the option's `proposed_from` (a confirmed proposal keeps its source), and `proposed_by` None. An id the question does not offer raises `SEInterviewOptionUnknown`.\n   - `def type_answer(self, record: InterviewRecord, question: InterviewQuestion, text: str, person: str, on: date) -> InterviewRecord`: the answer is `answered`, with `option` set to `free` and the text stripped. For a blank text, the model's own exception propagates.\n   - `def propose(self, record: InterviewRecord, question: InterviewQuestion, answer: str, proposed_by: str, source: Optional[str], on: date) -> InterviewRecord`: the answer is `proposed`, with `given_by` None.\n   - `def leave_open(self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date) -> InterviewRecord`: the answer is `open`, with its reason and `given_by` set to the person.\n   - `def not_applicable(self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date) -> InterviewRecord`: the same, as `not-applicable`.\n\n   Rules for every method:\n   - A blank reason raises `SEInterviewReasonMissing`, logged at ERROR first.\n   - A `question.topic_id` the record lacks raises `SEInterviewTopicUnknown`.\n   - The answer's `id` is `question.id`, its `question` is `question.text`, its `harness_key` is `question.harness_key`, and its `on` is `on`.\n   - An answer with the same id replaces the earlier one in place.\n   - The topic's state after the answer: `answered` makes it `answered`. `proposed` makes it `in-progress` when it was `pending`, and otherwise leaves it unchanged. `open` and `not-applicable` set that state with the answer's reason.\n   - Each method returns a new record, never changes the one given, and writes nothing.\n4. `hscaffold.modules.setup.interviews.records.record_file`: `class InterviewRecordFile`.\n   - Constants: `RECORD_PATH: ClassVar[str] = 'docs/INTERVIEW.md'`, `BLOCK_NAME: ClassVar[str] = 'interview-record'`, `PROPOSED_MARK: ClassVar[str] = '(Proposed)'`, `EMPTY: ClassVar[str] = 'None'`, and `NEXT_STEP: ClassVar[str] = 'Review and confirm this record, then generate the specifications from it and run hscaffold init.'`.\n   - `def __init__(self, logger: Optional[Logger] = None) -> None`.\n   - `def to_text(self, record: InterviewRecord) -> str`.\n   - `def write(self, path: Path, record: InterviewRecord) -> None`: creates the missing parent folders and writes `to_text` in UTF-8 with `\\n` line endings, atomically (a temporary file in the same folder, then `os.replace`). An `OSError` raises `SEInterviewRecordUnwritable`.\n\n   The text, in this order, with the sections separated by one blank line and the file ending with one `\\n`:\n   - `# Interview record: <project_name>`, a blank line, then `- status: <status>`, `- catalogue-version: <catalogue_version>`, `- started: <ISO date>`, `- ai-tool: <ai_tool>`.\n   - Per topic, in record order:\n     - `## <id> <title>`, a blank line, `- state: <state>`, and `- reason: <reason>` only when the topic has a reason.\n     - When the topic has answers: a blank line, then `| Question | Answer | State | Given by | On | Key |` and `| --- | --- | --- | --- | --- | --- |`.\n     - One row per answer:\n       - Question: `<answer id> <question>`.\n       - Answer: the text. A `proposed` one is followed by ` (Proposed)`, and an open or not-applicable one shows its reason.\n       - State: the state value.\n       - Given by: `given_by`. A proposed answer shows `<proposed_by>: <source>`, or `<proposed_by>` when it has no source.\n       - On: the ISO date.\n       - Key: the key in backticks, or empty.\n     - A `|` inside a cell is written `\\|`.\n   - `## Decisions`: a `| Topic | Decision |` table with one row per `record.decisions` topic: `<id> <title>`, then its answered texts joined by `, `.\n   - `## Proposals to confirm`: one bullet per `record.proposals` answer, `- <answer id> <question>: <answer> (Proposed, from <source or proposed_by>)`.\n   - `## Open topics`: a `| Topic | Reason |` table.\n   - `## Not applicable`: a `| Topic | Reason |` table.\n   - Decisions, Proposals to confirm, Open topics and Not applicable each read `None` when empty.\n   - `## Next step`: `NEXT_STEP`.\n   - `## Machine-readable record`: a fenced block that opens with three backticks and `yaml`, holds `yaml.safe_dump({'interview-record': record.model_dump(mode='json', by_alias=True, exclude_none=True)}, sort_keys=False, allow_unicode=True)`, and closes with three backticks.\n5. The test helper `tests/setup/interviews/sample_source.py`: `class SampleQuestionSource`, which satisfies `QuestionSource`.\n   - `catalogue_version()` returns `'1'`.\n   - Its topics: `FT-01` 'Product vision' (functional), `TT-01` 'Languages' (technical), `TT-02` 'Git host' (technical).\n   - Its questions:\n     - `FT-01.1` 'What does the product do?': no option, position 1 of 1.\n     - `TT-01.1` 'Which languages will the project use?': options `python` 'Python' (recommended) and `typescript` 'TypeScript'; harness_key `languages`; position 1 of 2.\n     - `TT-02.1` 'Which Git host will the project use?': options `github` 'GitHub' (recommended), `gitlab` 'GitLab' and `bitbucket` 'Bitbucket'; harness_key `git.host`; position 2 of 2.",
    "done_when": "`uv run pytest tests/setup/interviews/exceptions -n 2` passes; `uv run ruff check src/hscaffold/modules/setup/interviews`, `uv run ruff format --check` on the three files and `uv run mypy src` pass; `uv run pytest tests/conventions -n 2` passes.",
    "interface": "The models come from `hscaffold.models.interviews`:\n- `answers.answer.InterviewAnswer`, with `id`, `question`, `answer`, `option`, `state`, `given_by`, `proposed_by`, `source`, `on`, `harness_key`, `reason` and the property `topic_id`;\n- `answers.enums.AnswerState`: answered, not-applicable, open, proposed;\n- `topics.topic.InterviewTopic`, with `id`, `title`, `part`, `state`, `reason`, `answers`;\n- `topics.enums.InterviewPart`: functional, technical;\n- `topics.enums.TopicState`: answered, in-progress, not-applicable, open, pending, to-review;\n- `records.record.InterviewRecord`, with `project_name`, `status`, `catalogue_version`, `started`, `ai_tool`, `topics`, the properties `decisions`, `proposals`, `open_topics`, `not_applicable_topics`, and `topic(topic_id)`;\n- `records.enums.RecordStatus`: confirmed, draft, in-review;\n- `questions.question.InterviewQuestion`, with `id`, `topic_id`, `topic_title`, `part`, `position`, `total`, `text`, `options`, `harness_key`;\n- `questions.options.option.QuestionOption`, with `id`, `label`, `description`, `recommended`, `proposed_from`.\n\n1. `hscaffold.modules.setup.interviews.exceptions`, file `interview_errors.py`, re-exported in a sorted `__all__`. `class SEInterviewError(SEError)` has `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`. Its subclasses, sorted by name, each with its own `EXIT_CODE`:\n   - `SEInterviewMarkersUnreadable`, FAILURE: the markers catalogue of the scan cannot be read or is invalid;\n   - `SEInterviewOptionUnknown`, USAGE;\n   - `SEInterviewReasonMissing`, USAGE: a topic left open or not applicable with no reason;\n   - `SEInterviewRecordUnwritable`, FAILURE;\n   - `SEInterviewToolMissing`, USAGE: no AI coding tool to interview with;\n   - `SEInterviewTopicUnknown`, USAGE.\n\n   Their constructor is that of `hscaffold.modules.lifecycle.exceptions.SELifecycleError`.\n2. `hscaffold.modules.setup.interviews.sources.source`: `class QuestionSource(Protocol)` with:\n   - `def catalogue_version(self) -> str`;\n   - `def topics(self) -> List[InterviewTopic]`: every topic, functional first, each `pending` with no answer;\n   - `def questions(self, topic_id: str) -> List[InterviewQuestion]`: the topic's questions, in order.\n3. `hscaffold.modules.setup.interviews.answers.answer_recorder`: `class AnswerRecorder`, with `FREE_OPTION: ClassVar[str] = 'free'` and `def __init__(self, logger: Optional[Logger] = None) -> None`. Its methods:\n   - `def begin(self, project_name: str, catalogue_version: str, ai_tool: str, started: date, topics: Sequence[InterviewTopic]) -> InterviewRecord`: status `draft`, and every topic copied in order as `pending`, with no answer and no reason.\n   - `def choose(self, record: InterviewRecord, question: InterviewQuestion, option_id: str, person: str, on: date) -> InterviewRecord`: the answer is `answered`, with `answer` set to the option's label, `option` to its id, `given_by` to the person, `source` to the option's `proposed_from` (a confirmed proposal keeps its source), and `proposed_by` None. An id the question does not offer raises `SEInterviewOptionUnknown`.\n   - `def type_answer(self, record: InterviewRecord, question: InterviewQuestion, text: str, person: str, on: date) -> InterviewRecord`: the answer is `answered`, with `option` set to `free` and the text stripped. For a blank text, the model's own exception propagates.\n   - `def propose(self, record: InterviewRecord, question: InterviewQuestion, answer: str, proposed_by: str, source: Optional[str], on: date) -> InterviewRecord`: the answer is `proposed`, with `given_by` None.\n   - `def leave_open(self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date) -> InterviewRecord`: the answer is `open`, with its reason and `given_by` set to the person.\n   - `def not_applicable(self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date) -> InterviewRecord`: the same, as `not-applicable`.\n\n   Rules for every method:\n   - A blank reason raises `SEInterviewReasonMissing`, logged at ERROR first.\n   - A `question.topic_id` the record lacks raises `SEInterviewTopicUnknown`.\n   - The answer's `id` is `question.id`, its `question` is `question.text`, its `harness_key` is `question.harness_key`, and its `on` is `on`.\n   - An answer with the same id replaces the earlier one in place.\n   - The topic's state after the answer: `answered` makes it `answered`. `proposed` makes it `in-progress` when it was `pending`, and otherwise leaves it unchanged. `open` and `not-applicable` set that state with the answer's reason.\n   - Each method returns a new record, never changes the one given, and writes nothing.\n4. `hscaffold.modules.setup.interviews.records.record_file`: `class InterviewRecordFile`.\n   - Constants: `RECORD_PATH: ClassVar[str] = 'docs/INTERVIEW.md'`, `BLOCK_NAME: ClassVar[str] = 'interview-record'`, `PROPOSED_MARK: ClassVar[str] = '(Proposed)'`, `EMPTY: ClassVar[str] = 'None'`, and `NEXT_STEP: ClassVar[str] = 'Review and confirm this record, then generate the specifications from it and run hscaffold init.'`.\n   - `def __init__(self, logger: Optional[Logger] = None) -> None`.\n   - `def to_text(self, record: InterviewRecord) -> str`.\n   - `def write(self, path: Path, record: InterviewRecord) -> None`: creates the missing parent folders and writes `to_text` in UTF-8 with `\\n` line endings, atomically (a temporary file in the same folder, then `os.replace`). An `OSError` raises `SEInterviewRecordUnwritable`.\n\n   The text, in this order, with the sections separated by one blank line and the file ending with one `\\n`:\n   - `# Interview record: <project_name>`, a blank line, then `- status: <status>`, `- catalogue-version: <catalogue_version>`, `- started: <ISO date>`, `- ai-tool: <ai_tool>`.\n   - Per topic, in record order:\n     - `## <id> <title>`, a blank line, `- state: <state>`, and `- reason: <reason>` only when the topic has a reason.\n     - When the topic has answers: a blank line, then `| Question | Answer | State | Given by | On | Key |` and `| --- | --- | --- | --- | --- | --- |`.\n     - One row per answer:\n       - Question: `<answer id> <question>`.\n       - Answer: the text. A `proposed` one is followed by ` (Proposed)`, and an open or not-applicable one shows its reason.\n       - State: the state value.\n       - Given by: `given_by`. A proposed answer shows `<proposed_by>: <source>`, or `<proposed_by>` when it has no source.\n       - On: the ISO date.\n       - Key: the key in backticks, or empty.\n     - A `|` inside a cell is written `\\|`.\n   - `## Decisions`: a `| Topic | Decision |` table with one row per `record.decisions` topic: `<id> <title>`, then its answered texts joined by `, `.\n   - `## Proposals to confirm`: one bullet per `record.proposals` answer, `- <answer id> <question>: <answer> (Proposed, from <source or proposed_by>)`.\n   - `## Open topics`: a `| Topic | Reason |` table.\n   - `## Not applicable`: a `| Topic | Reason |` table.\n   - Decisions, Proposals to confirm, Open topics and Not applicable each read `None` when empty.\n   - `## Next step`: `NEXT_STEP`.\n   - `## Machine-readable record`: a fenced block that opens with three backticks and `yaml`, holds `yaml.safe_dump({'interview-record': record.model_dump(mode='json', by_alias=True, exclude_none=True)}, sort_keys=False, allow_unicode=True)`, and closes with three backticks.\n5. The test helper `tests/setup/interviews/sample_source.py`: `class SampleQuestionSource`, which satisfies `QuestionSource`.\n   - `catalogue_version()` returns `'1'`.\n   - Its topics: `FT-01` 'Product vision' (functional), `TT-01` 'Languages' (technical), `TT-02` 'Git host' (technical).\n   - Its questions:\n     - `FT-01.1` 'What does the product do?': no option, position 1 of 1.\n     - `TT-01.1` 'Which languages will the project use?': options `python` 'Python' (recommended) and `typescript` 'TypeScript'; harness_key `languages`; position 1 of 2.\n     - `TT-02.1` 'Which Git host will the project use?': options `github` 'GitHub' (recommended), `gitlab` 'GitLab' and `bitbucket` 'Bitbucket'; harness_key `git.host`; position 2 of 2.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "Gemini CLI adapter: the interview skill",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/adapters/ai/gemini/gemini.py",
      "src/hscaffold/adapters/ai/gemini/templates/templates.yaml",
      "src/hscaffold/adapters/ai/gemini/templates/skills/interview/SKILL.md"
    ],
    "brief": "Add the `interview` skill to the Gemini CLI adapter, as item 1 of the interface states:\n- a new `TEMPLATES` row in `gemini.py`, right after `gemini-skill-hscaffold`, with its docstring kept true;\n- the matching entry in `templates/templates.yaml`;\n- the template `templates/skills/interview/SKILL.md`.\n\nWrite the skill text from item 2, in this shape. Use a front matter `name: interview` and a description `Run the requirements interview of {{ project.name }} and write its answers to docs/INTERVIEW.md.`. The body is the instructions to the agent:\n- ask one question at a time, with two to four options, the recommended one first and marked `(Recommended)`, and always a free answer; group independent questions only, at most four;\n- Only the person answers: never answer for them, never choose an option on their behalf, and never take the recommended option as an answer when they say nothing;\n- a proposal made by the agent, a scan or a pack is marked `(Proposed)` with its source, and stays a proposal until the person chooses it;\n- a topic the person cannot answer yet is left open, and one that does not apply is marked not applicable: ask the reason in one line and record it (no reason, no record);\n- write each answer as soon as it is given, with the person's name and the date, in the topic's table of `docs/INTERVIEW.md`, and keep its machine-readable record in step;\n- without structured questions, print the options numbered, `0` for a free answer, and accept `later`, `not applicable` or `back`;\n- never start the generation of the specifications.\n\nUse plain British English, no em dash.\n\nThe specifications are:\n- [I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)\n- [REQ-T05-06](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)\n- [REQ-T07-01](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)\n- [BR-F11-01](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)\n- [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)\n- [BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)\n- [E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)\n- [D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md)\n\nRules: AGENT.md, its Harness-Scaffold section first. The kebab-case file names follow D38.\n\nInterface (the tests and the code meet on it): 1. Each adapter's `interview` skill is a managed file of kind skill (`FileKind.SKILL`, `ManagedFileKind.SKILL`) whose template id ends with `interview`:\n   - Claude Code (`ClaudeCodeAdapter`, already in `SKILL_NAMES`):\n     - template `claude-code/skills/interview`, file `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`;\n     - path `.claude/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Codex (`CodexAdapter`, already in `SKILL_NAMES`):\n     - template `codex-skill-interview`, file `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`;\n     - path `.agents/skills/interview/SKILL.md` at the project scope.\n   - Gemini CLI (`GeminiAdapter`):\n     - a new `TEMPLATES` row `(FileKind.SKILL, 'interview', 'gemini-skill-interview', False)`, right after `gemini-skill-hscaffold`;\n     - its entry in `templates/templates.yaml`: `id: gemini-skill-interview`, `version: '1'`, `kind: skill`, `name: interview`, `file: skills/interview/SKILL.md`, `repository-only: false`, `scopes: [project, global]`;\n     - the file `templates/skills/interview/SKILL.md`;\n     - path `.gemini/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Cursor (`CursorAdapter`):\n     - new `TEMPLATES` rows `(FileKind.SKILL, 'cursor-interview', 'cursor-skill-interview', False)` and `(FileKind.SKILL, 'grok-interview', 'grok-skill-interview', False)`, right after `grok-skill-hscaffold`;\n     - `PATHS` `.cursor/skills/interview/SKILL.md` and `.grok/skills/interview/SKILL.md`;\n     - their `templates/templates.yaml` entries: `file: cursor/skills/interview/SKILL.md` and `file: grok/skills/interview/SKILL.md`, `scopes: [project]`, `repository-only: false`;\n     - the files `templates/cursor/skills/interview/SKILL.md` and `templates/grok/skills/interview/SKILL.md`;\n     - the project scope only.\n2. Every rendered interview skill opens with a front matter holding `name: interview` and a `description:`. Its body holds each of these texts: `docs/INTERVIEW.md`, `one question at a time`, `(Recommended)`, `(Proposed)`, `not applicable`, `Only the person answers`. The Claude Code skill also names the `AskUserQuestion` tool. A template may use `{{ project.name }}`.\n3. `hscaffold.modules.setup.interviews.skills.skill_install`: `class InterviewSkillInstall`.\n   - `SKILL_NAME: ClassVar[str] = 'interview'`.\n   - `def __init__(self, roots: ScopeRoots, engine_version: str, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.\n   - `def skill_files(self, config: HarnessConfig, scope: AiToolScope, tool: Optional[AiToolId] = None) -> List[Tuple[ManagedFile, bytes]]`: renders the scope with `ScopeRender(roots.of(scope), scope, toolset).render(config)`, and keeps the files of kind `ManagedFileKind.SKILL` whose `template` ends with `interview`. When `tool` is given it keeps only that tool's files. The files are sorted by path, and nothing is written.\n   - `def install(self, config: HarnessConfig, tool: Optional[AiToolId] = None) -> List[str]`:\n     - for each scope of `toolset.scopes(config, None)`, writes with `Generation(roots.of(scope), scope, engine_version).generate(batch)` only the interview skill files whose target file does not exist yet, so that the manifest of the scope lists them and keeps its other entries;\n     - returns the relative paths written, sorted;\n     - a second run returns `[]` and rewrites nothing;\n     - an installed skill that is out of date, or was edited by hand, is left as it is;\n     - the errors of `ScopeRender` and `Generation` propagate.\n4. The contract, in `tests/contracts/interview_skills/`, is parametrized with the ids `claude_code`, `codex`, `gemini` and `cursor`, plus global-scope cases for `claude_code` and `gemini`:\n   - the rendered files hold the skill at the item 1 paths;\n   - `Generation` lists the skill in the manifest;\n   - `Doctor(roots, engine_version, scope).diagnose()` reports the skill's check with `CheckStatus.OK`;\n   - the text holds the item 2 texts.",
    "done_when": "`uv run pytest tests/adapters/ai/gemini -n 2` passes; `uv run pytest tests/contracts/interview_skills tests/contracts/ai_adapters -n 2 -k gemini` passes; `uv run ruff check src/hscaffold/adapters/ai/gemini`, `uv run mypy src` and `uv run pytest tests/conventions -n 2` pass.",
    "interface": "1. Each adapter's `interview` skill is a managed file of kind skill (`FileKind.SKILL`, `ManagedFileKind.SKILL`) whose template id ends with `interview`:\n   - Claude Code (`ClaudeCodeAdapter`, already in `SKILL_NAMES`):\n     - template `claude-code/skills/interview`, file `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`;\n     - path `.claude/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Codex (`CodexAdapter`, already in `SKILL_NAMES`):\n     - template `codex-skill-interview`, file `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`;\n     - path `.agents/skills/interview/SKILL.md` at the project scope.\n   - Gemini CLI (`GeminiAdapter`):\n     - a new `TEMPLATES` row `(FileKind.SKILL, 'interview', 'gemini-skill-interview', False)`, right after `gemini-skill-hscaffold`;\n     - its entry in `templates/templates.yaml`: `id: gemini-skill-interview`, `version: '1'`, `kind: skill`, `name: interview`, `file: skills/interview/SKILL.md`, `repository-only: false`, `scopes: [project, global]`;\n     - the file `templates/skills/interview/SKILL.md`;\n     - path `.gemini/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Cursor (`CursorAdapter`):\n     - new `TEMPLATES` rows `(FileKind.SKILL, 'cursor-interview', 'cursor-skill-interview', False)` and `(FileKind.SKILL, 'grok-interview', 'grok-skill-interview', False)`, right after `grok-skill-hscaffold`;\n     - `PATHS` `.cursor/skills/interview/SKILL.md` and `.grok/skills/interview/SKILL.md`;\n     - their `templates/templates.yaml` entries: `file: cursor/skills/interview/SKILL.md` and `file: grok/skills/interview/SKILL.md`, `scopes: [project]`, `repository-only: false`;\n     - the files `templates/cursor/skills/interview/SKILL.md` and `templates/grok/skills/interview/SKILL.md`;\n     - the project scope only.\n2. Every rendered interview skill opens with a front matter holding `name: interview` and a `description:`. Its body holds each of these texts: `docs/INTERVIEW.md`, `one question at a time`, `(Recommended)`, `(Proposed)`, `not applicable`, `Only the person answers`. The Claude Code skill also names the `AskUserQuestion` tool. A template may use `{{ project.name }}`.\n3. `hscaffold.modules.setup.interviews.skills.skill_install`: `class InterviewSkillInstall`.\n   - `SKILL_NAME: ClassVar[str] = 'interview'`.\n   - `def __init__(self, roots: ScopeRoots, engine_version: str, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.\n   - `def skill_files(self, config: HarnessConfig, scope: AiToolScope, tool: Optional[AiToolId] = None) -> List[Tuple[ManagedFile, bytes]]`: renders the scope with `ScopeRender(roots.of(scope), scope, toolset).render(config)`, and keeps the files of kind `ManagedFileKind.SKILL` whose `template` ends with `interview`. When `tool` is given it keeps only that tool's files. The files are sorted by path, and nothing is written.\n   - `def install(self, config: HarnessConfig, tool: Optional[AiToolId] = None) -> List[str]`:\n     - for each scope of `toolset.scopes(config, None)`, writes with `Generation(roots.of(scope), scope, engine_version).generate(batch)` only the interview skill files whose target file does not exist yet, so that the manifest of the scope lists them and keeps its other entries;\n     - returns the relative paths written, sorted;\n     - a second run returns `[]` and rewrites nothing;\n     - an installed skill that is out of date, or was edited by hand, is left as it is;\n     - the errors of `ScopeRender` and `Generation` propagate.\n4. The contract, in `tests/contracts/interview_skills/`, is parametrized with the ids `claude_code`, `codex`, `gemini` and `cursor`, plus global-scope cases for `claude_code` and `gemini`:\n   - the rendered files hold the skill at the item 1 paths;\n   - `Generation` lists the skill in the manifest;\n   - `Doctor(roots, engine_version, scope).diagnose()` reports the skill's check with `CheckStatus.OK`;\n   - the text holds the item 2 texts.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "Cursor adapter: the interview skill for Cursor and its command line",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/adapters/ai/cursor/cursor.py",
      "src/hscaffold/adapters/ai/cursor/templates/templates.yaml",
      "src/hscaffold/adapters/ai/cursor/templates/cursor/skills/interview/SKILL.md",
      "src/hscaffold/adapters/ai/cursor/templates/grok/skills/interview/SKILL.md",
      "tests/adapters/ai/cursor/cursor/test_cursor_headless.py",
      "tests/adapters/ai/cursor/templates/test_templates_generation.py"
    ],
    "brief": "Add the `interview` skill to the Cursor adapter (`CursorAdapter` in `src/hscaffold/adapters/ai/cursor/cursor.py`, module `hscaffold.adapters.ai.cursor.cursor`), as item 1 of the interface states:\n- the two new `TEMPLATES` rows and their `PATHS` in `cursor.py`, right after `grok-skill-hscaffold`, with the docstrings kept true;\n- the two entries in `templates/templates.yaml`;\n- the two templates `cursor/skills/interview/SKILL.md` and `grok/skills/interview/SKILL.md`, as every other skill of this adapter has one per folder.\n\nWrite each skill text from item 2. Use a front matter `name: interview` and a description `Run the requirements interview of {{ project.name }} and write its answers to docs/INTERVIEW.md.`. The body is the instructions to the agent:\n- ask one question at a time, with two to four options, the recommended one first and marked `(Recommended)`, and always a free answer; group independent questions only, at most four;\n- Only the person answers: never answer for them, never choose an option on their behalf, and never take the recommended option as an answer when they say nothing;\n- a proposal made by the agent, a scan or a pack is marked `(Proposed)` with its source, and stays a proposal until the person chooses it;\n- a topic the person cannot answer yet is left open, and one that does not apply is marked not applicable: ask the reason in one line and record it (no reason, no record);\n- write each answer as soon as it is given, with the person's name and the date, in the topic's table of `docs/INTERVIEW.md`, and keep its machine-readable record in step;\n- Cursor has no structured questions, so print the options numbered, `0` for a free answer, and accept `later`, `not applicable` or `back` (S-F11-01, Q9);\n- never start the generation of the specifications.\n\nUse plain British English, no em dash.\n\nThe specifications are:\n- [I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)\n- [REQ-T05-06](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)\n- [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)\n- [REQ-T07-01](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)\n- [S-F11-01](docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md)\n- [BR-F11-01](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)\n- [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)\n- [BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)\n- [E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)\n- [D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md)\n\nRules: AGENT.md, its Harness-Scaffold section first.\n\nInterface (the tests and the code meet on it): 1. Each adapter's `interview` skill is a managed file of kind skill (`FileKind.SKILL`, `ManagedFileKind.SKILL`) whose template id ends with `interview`:\n   - Claude Code (`ClaudeCodeAdapter`, already in `SKILL_NAMES`):\n     - template `claude-code/skills/interview`, file `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`;\n     - path `.claude/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Codex (`CodexAdapter`, already in `SKILL_NAMES`):\n     - template `codex-skill-interview`, file `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`;\n     - path `.agents/skills/interview/SKILL.md` at the project scope.\n   - Gemini CLI (`GeminiAdapter`):\n     - a new `TEMPLATES` row `(FileKind.SKILL, 'interview', 'gemini-skill-interview', False)`, right after `gemini-skill-hscaffold`;\n     - its entry in `templates/templates.yaml`: `id: gemini-skill-interview`, `version: '1'`, `kind: skill`, `name: interview`, `file: skills/interview/SKILL.md`, `repository-only: false`, `scopes: [project, global]`;\n     - the file `templates/skills/interview/SKILL.md`;\n     - path `.gemini/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Cursor (`CursorAdapter`, module `hscaffold.adapters.ai.cursor.cursor`):\n     - new `TEMPLATES` rows `(FileKind.SKILL, 'cursor-interview', 'cursor-skill-interview', False)` and `(FileKind.SKILL, 'grok-interview', 'grok-skill-interview', False)`, right after `grok-skill-hscaffold`;\n     - `PATHS` `.cursor/skills/interview/SKILL.md` and `.grok/skills/interview/SKILL.md`;\n     - their `templates/templates.yaml` entries: `file: cursor/skills/interview/SKILL.md` and `file: grok/skills/interview/SKILL.md`, `scopes: [project]`, `repository-only: false`;\n     - the files `templates/cursor/skills/interview/SKILL.md` and `templates/grok/skills/interview/SKILL.md`;\n     - the project scope only.\n2. Every rendered interview skill opens with a front matter holding `name: interview` and a `description:`. Its body holds each of these texts: `docs/INTERVIEW.md`, `one question at a time`, `(Recommended)`, `(Proposed)`, `not applicable`, `Only the person answers`. The Claude Code skill also names the `AskUserQuestion` tool. A template may use `{{ project.name }}`.\n3. `hscaffold.modules.setup.interviews.skills.skill_install`: `class InterviewSkillInstall`.\n   - `SKILL_NAME: ClassVar[str] = 'interview'`.\n   - `def __init__(self, roots: ScopeRoots, engine_version: str, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.\n   - `def skill_files(self, config: HarnessConfig, scope: AiToolScope, tool: Optional[AiToolId] = None) -> List[Tuple[ManagedFile, bytes]]`: renders the scope with `ScopeRender(roots.of(scope), scope, toolset).render(config)`, and keeps the files of kind `ManagedFileKind.SKILL` whose `template` ends with `interview`. When `tool` is given it keeps only that tool's files. The files are sorted by path, and nothing is written.\n   - `def install(self, config: HarnessConfig, tool: Optional[AiToolId] = None) -> List[str]`:\n     - for each scope of `toolset.scopes(config, None)`, writes with `Generation(roots.of(scope), scope, engine_version).generate(batch)` only the interview skill files whose target file does not exist yet, so that the manifest of the scope lists them and keeps its other entries;\n     - returns the relative paths written, sorted;\n     - a second run returns `[]` and rewrites nothing;\n     - an installed skill that is out of date, or was edited by hand, is left as it is;\n     - the errors of `ScopeRender` and `Generation` propagate.\n4. The contract, in `tests/contracts/interview_skills/`, is parametrized with the ids `claude_code`, `codex`, `gemini` and `cursor`, plus global-scope cases for `claude_code` and `gemini`:\n   - the rendered files hold the skill at the item 1 paths;\n   - `Generation` lists the skill in the manifest;\n   - `Doctor(roots, engine_version, scope).diagnose()` reports the skill's check with `CheckStatus.OK`;\n   - the text holds the item 2 texts.",
    "done_when": "`uv run pytest tests/adapters/ai/cursor -n 2` passes; `uv run pytest tests/contracts/interview_skills tests/contracts/ai_adapters -n 2 -k cursor` passes; `uv run ruff check src/hscaffold/adapters/ai/cursor`, `uv run mypy src` and `uv run pytest tests/conventions -n 2` pass.",
    "interface": "1. Each adapter's `interview` skill is a managed file of kind skill (`FileKind.SKILL`, `ManagedFileKind.SKILL`) whose template id ends with `interview`:\n   - Claude Code (`ClaudeCodeAdapter`, already in `SKILL_NAMES`):\n     - template `claude-code/skills/interview`, file `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`;\n     - path `.claude/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Codex (`CodexAdapter`, already in `SKILL_NAMES`):\n     - template `codex-skill-interview`, file `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`;\n     - path `.agents/skills/interview/SKILL.md` at the project scope.\n   - Gemini CLI (`GeminiAdapter`):\n     - a new `TEMPLATES` row `(FileKind.SKILL, 'interview', 'gemini-skill-interview', False)`, right after `gemini-skill-hscaffold`;\n     - its entry in `templates/templates.yaml`: `id: gemini-skill-interview`, `version: '1'`, `kind: skill`, `name: interview`, `file: skills/interview/SKILL.md`, `repository-only: false`, `scopes: [project, global]`;\n     - the file `templates/skills/interview/SKILL.md`;\n     - path `.gemini/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Cursor (`CursorAdapter`, module `hscaffold.adapters.ai.cursor.cursor`):\n     - new `TEMPLATES` rows `(FileKind.SKILL, 'cursor-interview', 'cursor-skill-interview', False)` and `(FileKind.SKILL, 'grok-interview', 'grok-skill-interview', False)`, right after `grok-skill-hscaffold`;\n     - `PATHS` `.cursor/skills/interview/SKILL.md` and `.grok/skills/interview/SKILL.md`;\n     - their `templates/templates.yaml` entries: `file: cursor/skills/interview/SKILL.md` and `file: grok/skills/interview/SKILL.md`, `scopes: [project]`, `repository-only: false`;\n     - the files `templates/cursor/skills/interview/SKILL.md` and `templates/grok/skills/interview/SKILL.md`;\n     - the project scope only.\n2. Every rendered interview skill opens with a front matter holding `name: interview` and a `description:`. Its body holds each of these texts: `docs/INTERVIEW.md`, `one question at a time`, `(Recommended)`, `(Proposed)`, `not applicable`, `Only the person answers`. The Claude Code skill also names the `AskUserQuestion` tool. A template may use `{{ project.name }}`.\n3. `hscaffold.modules.setup.interviews.skills.skill_install`: `class InterviewSkillInstall`.\n   - `SKILL_NAME: ClassVar[str] = 'interview'`.\n   - `def __init__(self, roots: ScopeRoots, engine_version: str, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.\n   - `def skill_files(self, config: HarnessConfig, scope: AiToolScope, tool: Optional[AiToolId] = None) -> List[Tuple[ManagedFile, bytes]]`: renders the scope with `ScopeRender(roots.of(scope), scope, toolset).render(config)`, and keeps the files of kind `ManagedFileKind.SKILL` whose `template` ends with `interview`. When `tool` is given it keeps only that tool's files. The files are sorted by path, and nothing is written.\n   - `def install(self, config: HarnessConfig, tool: Optional[AiToolId] = None) -> List[str]`:\n     - for each scope of `toolset.scopes(config, None)`, writes with `Generation(roots.of(scope), scope, engine_version).generate(batch)` only the interview skill files whose target file does not exist yet, so that the manifest of the scope lists them and keeps its other entries;\n     - returns the relative paths written, sorted;\n     - a second run returns `[]` and rewrites nothing;\n     - an installed skill that is out of date, or was edited by hand, is left as it is;\n     - the errors of `ScopeRender` and `Generation` propagate.\n4. The contract, in `tests/contracts/interview_skills/`, is parametrized with the ids `claude_code`, `codex`, `gemini` and `cursor`, plus global-scope cases for `claude_code` and `gemini`:\n   - the rendered files hold the skill at the item 1 paths;\n   - `Generation` lists the skill in the manifest;\n   - `Doctor(roots, engine_version, scope).diagnose()` reports the skill's check with `CheckStatus.OK`;\n   - the text holds the item 2 texts.",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "Claude Code and Codex: the text of the interview skill",
    "agent": "implementer",
    "depends_on": [
      "K07"
    ],
    "files": [
      "src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md",
      "src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md",
      "tests/adapters/ai/gemini/templates/test_template_generation.py"
    ],
    "brief": "Claude Code and Codex already list the `interview` skill. Their templates only say that the skill runs `hscaffold interview`. Replace both texts with the instructions of item 2 of the interface. Keep the front matter `name: interview`, and use the description `Run the requirements interview of {{ project.name }} and write its answers to docs/INTERVIEW.md.`. The body tells the agent:\n- ask one question at a time, with two to four options, the recommended one first and marked `(Recommended)`, and always a free answer; group independent questions only, at most four;\n- for Claude Code only: ask each question with the `AskUserQuestion` tool;\n- Only the person answers: never answer for them, never choose an option on their behalf, and never take the recommended option as an answer when they say nothing;\n- a proposal made by the agent, a scan or a pack is marked `(Proposed)` with its source, and stays a proposal until the person chooses it;\n- a topic the person cannot answer yet is left open, and one that does not apply is marked not applicable: ask the reason in one line and record it (no reason, no record);\n- write each answer as soon as it is given, with the person's name and the date, in the topic's table of `docs/INTERVIEW.md`, and keep its machine-readable record in step;\n- without structured questions (Codex), print the options numbered, `0` for a free answer, and accept `later`, `not applicable` or `back`;\n- never start the generation of the specifications.\n\nUse plain British English, no em dash. Change no Python file.\n\nThe specifications are:\n- [BR-F11-01](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)\n- [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)\n- [BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)\n- [S-F11-01](docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md)\n- [E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)\n- [UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)\n- [REQ-T07-01](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)\n- [D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md)\n\nInterface (the tests and the code meet on it): 1. Each adapter's `interview` skill is a managed file of kind skill (`FileKind.SKILL`, `ManagedFileKind.SKILL`) whose template id ends with `interview`:\n   - Claude Code (`ClaudeCodeAdapter`, already in `SKILL_NAMES`):\n     - template `claude-code/skills/interview`, file `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`;\n     - path `.claude/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Codex (`CodexAdapter`, already in `SKILL_NAMES`):\n     - template `codex-skill-interview`, file `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`;\n     - path `.agents/skills/interview/SKILL.md` at the project scope.\n   - Gemini CLI (`GeminiAdapter`):\n     - a new `TEMPLATES` row `(FileKind.SKILL, 'interview', 'gemini-skill-interview', False)`, right after `gemini-skill-hscaffold`;\n     - its entry in `templates/templates.yaml`: `id: gemini-skill-interview`, `version: '1'`, `kind: skill`, `name: interview`, `file: skills/interview/SKILL.md`, `repository-only: false`, `scopes: [project, global]`;\n     - the file `templates/skills/interview/SKILL.md`;\n     - path `.gemini/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Cursor (`CursorAdapter`):\n     - new `TEMPLATES` rows `(FileKind.SKILL, 'cursor-interview', 'cursor-skill-interview', False)` and `(FileKind.SKILL, 'grok-interview', 'grok-skill-interview', False)`, right after `grok-skill-hscaffold`;\n     - `PATHS` `.cursor/skills/interview/SKILL.md` and `.grok/skills/interview/SKILL.md`;\n     - their `templates/templates.yaml` entries: `file: cursor/skills/interview/SKILL.md` and `file: grok/skills/interview/SKILL.md`, `scopes: [project]`, `repository-only: false`;\n     - the files `templates/cursor/skills/interview/SKILL.md` and `templates/grok/skills/interview/SKILL.md`;\n     - the project scope only.\n2. Every rendered interview skill opens with a front matter holding `name: interview` and a `description:`. Its body holds each of these texts: `docs/INTERVIEW.md`, `one question at a time`, `(Recommended)`, `(Proposed)`, `not applicable`, `Only the person answers`. The Claude Code skill also names the `AskUserQuestion` tool. A template may use `{{ project.name }}`.\n3. `hscaffold.modules.setup.interviews.skills.skill_install`: `class InterviewSkillInstall`.\n   - `SKILL_NAME: ClassVar[str] = 'interview'`.\n   - `def __init__(self, roots: ScopeRoots, engine_version: str, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.\n   - `def skill_files(self, config: HarnessConfig, scope: AiToolScope, tool: Optional[AiToolId] = None) -> List[Tuple[ManagedFile, bytes]]`: renders the scope with `ScopeRender(roots.of(scope), scope, toolset).render(config)`, and keeps the files of kind `ManagedFileKind.SKILL` whose `template` ends with `interview`. When `tool` is given it keeps only that tool's files. The files are sorted by path, and nothing is written.\n   - `def install(self, config: HarnessConfig, tool: Optional[AiToolId] = None) -> List[str]`:\n     - for each scope of `toolset.scopes(config, None)`, writes with `Generation(roots.of(scope), scope, engine_version).generate(batch)` only the interview skill files whose target file does not exist yet, so that the manifest of the scope lists them and keeps its other entries;\n     - returns the relative paths written, sorted;\n     - a second run returns `[]` and rewrites nothing;\n     - an installed skill that is out of date, or was edited by hand, is left as it is;\n     - the errors of `ScopeRender` and `Generation` propagate.\n4. The contract, in `tests/contracts/interview_skills/`, is parametrized with the ids `claude_code`, `codex`, `gemini` and `cursor`, plus global-scope cases for `claude_code` and `gemini`:\n   - the rendered files hold the skill at the item 1 paths;\n   - `Generation` lists the skill in the manifest;\n   - `Doctor(roots, engine_version, scope).diagnose()` reports the skill's check with `CheckStatus.OK`;\n   - the text holds the item 2 texts.",
    "done_when": "`uv run pytest tests/contracts/interview_skills -n 2 -k 'claude_code or codex'` passes; `uv run pytest tests/adapters/ai/claude_code tests/adapters/ai/codex -n 2` passes.",
    "interface": "1. Each adapter's `interview` skill is a managed file of kind skill (`FileKind.SKILL`, `ManagedFileKind.SKILL`) whose template id ends with `interview`:\n   - Claude Code (`ClaudeCodeAdapter`, already in `SKILL_NAMES`):\n     - template `claude-code/skills/interview`, file `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`;\n     - path `.claude/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Codex (`CodexAdapter`, already in `SKILL_NAMES`):\n     - template `codex-skill-interview`, file `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`;\n     - path `.agents/skills/interview/SKILL.md` at the project scope.\n   - Gemini CLI (`GeminiAdapter`):\n     - a new `TEMPLATES` row `(FileKind.SKILL, 'interview', 'gemini-skill-interview', False)`, right after `gemini-skill-hscaffold`;\n     - its entry in `templates/templates.yaml`: `id: gemini-skill-interview`, `version: '1'`, `kind: skill`, `name: interview`, `file: skills/interview/SKILL.md`, `repository-only: false`, `scopes: [project, global]`;\n     - the file `templates/skills/interview/SKILL.md`;\n     - path `.gemini/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Cursor (`CursorAdapter`):\n     - new `TEMPLATES` rows `(FileKind.SKILL, 'cursor-interview', 'cursor-skill-interview', False)` and `(FileKind.SKILL, 'grok-interview', 'grok-skill-interview', False)`, right after `grok-skill-hscaffold`;\n     - `PATHS` `.cursor/skills/interview/SKILL.md` and `.grok/skills/interview/SKILL.md`;\n     - their `templates/templates.yaml` entries: `file: cursor/skills/interview/SKILL.md` and `file: grok/skills/interview/SKILL.md`, `scopes: [project]`, `repository-only: false`;\n     - the files `templates/cursor/skills/interview/SKILL.md` and `templates/grok/skills/interview/SKILL.md`;\n     - the project scope only.\n2. Every rendered interview skill opens with a front matter holding `name: interview` and a `description:`. Its body holds each of these texts: `docs/INTERVIEW.md`, `one question at a time`, `(Recommended)`, `(Proposed)`, `not applicable`, `Only the person answers`. The Claude Code skill also names the `AskUserQuestion` tool. A template may use `{{ project.name }}`.\n3. `hscaffold.modules.setup.interviews.skills.skill_install`: `class InterviewSkillInstall`.\n   - `SKILL_NAME: ClassVar[str] = 'interview'`.\n   - `def __init__(self, roots: ScopeRoots, engine_version: str, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.\n   - `def skill_files(self, config: HarnessConfig, scope: AiToolScope, tool: Optional[AiToolId] = None) -> List[Tuple[ManagedFile, bytes]]`: renders the scope with `ScopeRender(roots.of(scope), scope, toolset).render(config)`, and keeps the files of kind `ManagedFileKind.SKILL` whose `template` ends with `interview`. When `tool` is given it keeps only that tool's files. The files are sorted by path, and nothing is written.\n   - `def install(self, config: HarnessConfig, tool: Optional[AiToolId] = None) -> List[str]`:\n     - for each scope of `toolset.scopes(config, None)`, writes with `Generation(roots.of(scope), scope, engine_version).generate(batch)` only the interview skill files whose target file does not exist yet, so that the manifest of the scope lists them and keeps its other entries;\n     - returns the relative paths written, sorted;\n     - a second run returns `[]` and rewrites nothing;\n     - an installed skill that is out of date, or was edited by hand, is left as it is;\n     - the errors of `ScopeRender` and `Generation` propagate.\n4. The contract, in `tests/contracts/interview_skills/`, is parametrized with the ids `claude_code`, `codex`, `gemini` and `cursor`, plus global-scope cases for `claude_code` and `gemini`:\n   - the rendered files hold the skill at the item 1 paths;\n   - `Generation` lists the skill in the manifest;\n   - `Doctor(roots, engine_version, scope).diagnose()` reports the skill's check with `CheckStatus.OK`;\n   - the text holds the item 2 texts.",
    "wave": 2
  },
  {
    "id": "K16",
    "title": "Models of the question and its options",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K10"
    ],
    "files": [
      "src/hscaffold/models/interviews/questions/__init__.py",
      "src/hscaffold/models/interviews/questions/question.py",
      "src/hscaffold/models/interviews/questions/exceptions/__init__.py",
      "src/hscaffold/models/interviews/questions/exceptions/interview_question_exceptions.py",
      "src/hscaffold/models/interviews/questions/options/__init__.py",
      "src/hscaffold/models/interviews/questions/options/option.py",
      "src/hscaffold/models/interviews/questions/options/exceptions/__init__.py",
      "src/hscaffold/models/interviews/questions/options/exceptions/question_option_exceptions.py",
      "tests/conventions/helpers.py"
    ],
    "brief": "Create `InterviewQuestion` and `QuestionOption`, exactly as pinned in the interface, so that the tests of K02 pass. They hold one question as the screen asks it:\n- zero options (a free answer only) or two to four;\n- the proposal first when there is one, else the recommended option first;\n- one at a time.\n\nThese rules come from [BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md), [S-F11-01](docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md), [UC-F11-03](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md) and [UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md).\n\nFollow `AGENT.md` (its Harness-Scaffold section first) and D37:\n- models import only `hscaffold.models` and `hscaffold.exceptions`, and never log;\n- no `@classmethod`;\n- the bounds are `OPTIONS_MIN` and `OPTIONS_MAX`;\n- the exceptions are grouped and re-exported in a sorted `__all__`;\n- Google docstrings.\n\nCopy the shape and the alias configuration from `src/hscaffold/models/managed/manifests/manifest.py`.\n\nInterface (the tests and the code meet on it): These models follow the shared model rules of `hscaffold.models.interviews`:\n- Pydantic v2; never logs; no `@classmethod`.\n- `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`, as `Manifest` declares it.\n- Every field has a `Field(description=...)` and a `validate_<field>` `@field_validator(mode='before')` raising its own exception.\n- Strings are stripped, and empty ones are refused. `None` becomes the default. `bool` is refused where a number is expected.\n\nThey use `InterviewPart` of `hscaffold.models.interviews.topics.enums` (`FUNCTIONAL = 'functional'`, `TECHNICAL = 'technical'`).\n\n1. `hscaffold.models.interviews.questions.options.option`: `class QuestionOption(BaseModel)`.\n   - `FREE_ID: ClassVar[str] = 'free'`.\n   - Fields:\n     - `id: str`: no whitespace, never `FREE_ID`, otherwise `SEQuestionOptionInvalidId`.\n     - `label: str`\n     - `description: Optional[str] = None`\n     - `recommended: bool = False`: a non-bool is refused.\n     - `proposed_from: Optional[str] = None`: the source of a proposal.\n   - `@property def is_proposed(self) -> bool`: `proposed_from is not None`.\n\n   Exceptions are in `hscaffold.models.interviews.questions.options.exceptions`, file `question_option_exceptions.py`, re-exported in a sorted `__all__`. `SEInvalidQuestionOptionException(SEInvalidModelException)` comes first, then, sorted: `SEQuestionOptionInvalidDescription`, `SEQuestionOptionInvalidId`, `SEQuestionOptionInvalidLabel`, `SEQuestionOptionInvalidProposedFrom`, `SEQuestionOptionInvalidRecommended`.\n2. `hscaffold.models.interviews.questions.question`: `class InterviewQuestion(BaseModel)`.\n   - `OPTIONS_MIN: ClassVar[int] = 2` and `OPTIONS_MAX: ClassVar[int] = 4`.\n   - Fields:\n     - `id: str`: `<topic id>.<n>`, e.g. `TT-02.1`.\n     - `topic_id: str`\n     - `topic_title: str`\n     - `part: InterviewPart`\n     - `position: int`: at least 1, the topic's rank in its part.\n     - `total: int`: at least 1, the number of topics of the part.\n     - `text: str`\n     - `options: List[QuestionOption] = []`\n     - `harness_key: Optional[str] = None`: no whitespace.\n   - `@model_validator(mode='after')` refuses:\n     - an `id` that does not start with `topic_id + '.'`: `SEInterviewQuestionInvalidId`;\n     - `position > total`: `SEInterviewQuestionInvalidPosition`;\n     - an option count that is neither 0 nor in `[OPTIONS_MIN, OPTIONS_MAX]`: `SEInterviewQuestionOptionCount`;\n     - two options with one id: `SEInterviewQuestionDuplicateOption`;\n     - more than one recommended or more than one proposed option: `SEInterviewQuestionOptionOrder`;\n     - a proposed option that is not first, or, when no option is proposed, a recommended option that is not first: `SEInterviewQuestionOptionOrder`.\n   - `@property def recommended(self) -> Optional[QuestionOption]` and `@property def proposal(self) -> Optional[QuestionOption]`.\n\n   Exceptions are in `hscaffold.models.interviews.questions.exceptions`, file `interview_question_exceptions.py`. `SEInvalidInterviewQuestionException(SEInvalidModelException)` comes first, then, sorted: `SEInterviewQuestionDuplicateOption`, `SEInterviewQuestionInvalidHarnessKey`, `SEInterviewQuestionInvalidId`, `SEInterviewQuestionInvalidOptions`, `SEInterviewQuestionInvalidPart`, `SEInterviewQuestionInvalidPosition`, `SEInterviewQuestionInvalidText`, `SEInterviewQuestionInvalidTopicId`, `SEInterviewQuestionInvalidTopicTitle`, `SEInterviewQuestionInvalidTotal`, `SEInterviewQuestionOptionCount`, `SEInterviewQuestionOptionOrder`.",
    "done_when": "`uv run pytest tests/models/interviews/questions -n 2` passes; `uv run ruff check src/hscaffold/models/interviews/questions`, `uv run ruff format --check` and `uv run mypy src` pass; `uv run pytest tests/conventions -n 2` passes.",
    "interface": "These models follow the shared model rules of `hscaffold.models.interviews`:\n- Pydantic v2; never logs; no `@classmethod`.\n- `model_config = ConfigDict(extra='forbid', frozen=True, validate_default=True, alias_generator=lambda name: name.replace('_', '-'), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`, as `Manifest` declares it.\n- Every field has a `Field(description=...)` and a `validate_<field>` `@field_validator(mode='before')` raising its own exception.\n- Strings are stripped, and empty ones are refused. `None` becomes the default. `bool` is refused where a number is expected.\n\nThey use `InterviewPart` of `hscaffold.models.interviews.topics.enums` (`FUNCTIONAL = 'functional'`, `TECHNICAL = 'technical'`).\n\n1. `hscaffold.models.interviews.questions.options.option`: `class QuestionOption(BaseModel)`.\n   - `FREE_ID: ClassVar[str] = 'free'`.\n   - Fields:\n     - `id: str`: no whitespace, never `FREE_ID`, otherwise `SEQuestionOptionInvalidId`.\n     - `label: str`\n     - `description: Optional[str] = None`\n     - `recommended: bool = False`: a non-bool is refused.\n     - `proposed_from: Optional[str] = None`: the source of a proposal.\n   - `@property def is_proposed(self) -> bool`: `proposed_from is not None`.\n\n   Exceptions are in `hscaffold.models.interviews.questions.options.exceptions`, file `question_option_exceptions.py`, re-exported in a sorted `__all__`. `SEInvalidQuestionOptionException(SEInvalidModelException)` comes first, then, sorted: `SEQuestionOptionInvalidDescription`, `SEQuestionOptionInvalidId`, `SEQuestionOptionInvalidLabel`, `SEQuestionOptionInvalidProposedFrom`, `SEQuestionOptionInvalidRecommended`.\n2. `hscaffold.models.interviews.questions.question`: `class InterviewQuestion(BaseModel)`.\n   - `OPTIONS_MIN: ClassVar[int] = 2` and `OPTIONS_MAX: ClassVar[int] = 4`.\n   - Fields:\n     - `id: str`: `<topic id>.<n>`, e.g. `TT-02.1`.\n     - `topic_id: str`\n     - `topic_title: str`\n     - `part: InterviewPart`\n     - `position: int`: at least 1, the topic's rank in its part.\n     - `total: int`: at least 1, the number of topics of the part.\n     - `text: str`\n     - `options: List[QuestionOption] = []`\n     - `harness_key: Optional[str] = None`: no whitespace.\n   - `@model_validator(mode='after')` refuses:\n     - an `id` that does not start with `topic_id + '.'`: `SEInterviewQuestionInvalidId`;\n     - `position > total`: `SEInterviewQuestionInvalidPosition`;\n     - an option count that is neither 0 nor in `[OPTIONS_MIN, OPTIONS_MAX]`: `SEInterviewQuestionOptionCount`;\n     - two options with one id: `SEInterviewQuestionDuplicateOption`;\n     - more than one recommended or more than one proposed option: `SEInterviewQuestionOptionOrder`;\n     - a proposed option that is not first, or, when no option is proposed, a recommended option that is not first: `SEInterviewQuestionOptionOrder`.\n   - `@property def recommended(self) -> Optional[QuestionOption]` and `@property def proposal(self) -> Optional[QuestionOption]`.\n\n   Exceptions are in `hscaffold.models.interviews.questions.exceptions`, file `interview_question_exceptions.py`. `SEInvalidInterviewQuestionException(SEInvalidModelException)` comes first, then, sorted: `SEInterviewQuestionDuplicateOption`, `SEInterviewQuestionInvalidHarnessKey`, `SEInterviewQuestionInvalidId`, `SEInterviewQuestionInvalidOptions`, `SEInterviewQuestionInvalidPart`, `SEInterviewQuestionInvalidPosition`, `SEInterviewQuestionInvalidText`, `SEInterviewQuestionInvalidTopicId`, `SEInterviewQuestionInvalidTopicTitle`, `SEInterviewQuestionInvalidTotal`, `SEInterviewQuestionOptionCount`, `SEInterviewQuestionOptionOrder`.",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "The read-only proposal scan and its markers catalogue",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K11",
      "K12",
      "K25"
    ],
    "files": [
      "src/hscaffold/modules/setup/interviews/proposals/__init__.py",
      "src/hscaffold/modules/setup/interviews/proposals/interview_proposal_scan.py",
      "src/hscaffold/modules/setup/interviews/proposals/proposal-markers.yaml"
    ],
    "brief": "Build `ProposalScan` and its YAML catalogue `proposal-markers.yaml`, exactly as pinned in the interface, so that the tests of K06 pass. The scan proposes, from the files an existing project holds, answers marked \"(Proposed)\" with their source, and changes no file. This follows [UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md) steps 1 to 3 and criteria 1, 4, 5 and 6, [UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md) alternative 3a, and [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md).\n\nThe catalogue holds only the mapping the specifications give: `pyproject.toml` gives `languages` `python`, from UC-F11-07 criterion 1. Add no other marker. A wider scan is P7's adoption scan.\n\nRules:\n- the data is in YAML, not in Python;\n- open the markers file with `encoding='utf-8'`;\n- only check that the project's files exist, and never open them;\n- log DEBUG for each decision and INFO for the count found;\n- log ERROR before raising `SEInterviewMarkersUnreadable`, keeping the cause with `from error`;\n- one class per file, banners, Google docstrings, and AGENT.md with its Harness-Scaffold section first.\n\nMake sure the YAML file is shipped with the package, as the adapters' `templates.yaml` files are.\n\nInterface (the tests and the code meet on it): It uses these models:\n- `ScanFinding` (`hscaffold.models.interviews.findings.finding`), with `harness_key: str`, `value: str`, `source: str`;\n- `ScanMarker` (`hscaffold.models.interviews.markers.marker`), with `file: str`, `harness_key: str`, `value: str`, whose YAML keys are `file`, `harness-key`, `value`.\n\nIt raises `SEInterviewMarkersUnreadable`, from `hscaffold.modules.setup.interviews.exceptions`, a subclass of `SEInterviewError(SEError)` with `EXIT_CODE` FAILURE.\n\n`hscaffold.modules.setup.interviews.proposals.interview_proposal_scan`: `class ProposalScan`.\n- Constants:\n  - `MARKERS_FILE: ClassVar[str] = 'proposal-markers.yaml'`: a file beside the module, `src/hscaffold/modules/setup/interviews/proposals/proposal-markers.yaml`.\n  - `IGNORED: ClassVar[Tuple[str, ...]] = ('.git', 'harness.yaml')`.\n- `def __init__(self, folder: Path, markers_path: Optional[Path] = None, logger: Optional[Logger] = None) -> None`: `markers_path` is the shipped `MARKERS_FILE` when `None`.\n- `def markers(self) -> List[ScanMarker]`: reads the YAML mapping `markers:`, a list of `{file, harness-key, value}`, into `ScanMarker`s, in order. A file that cannot be read, is not YAML, has no `markers` list, or holds an invalid marker raises `SEInterviewMarkersUnreadable`, logged at ERROR first.\n- `def holds_project(self) -> bool`: True when the folder holds any entry but those of `IGNORED`.\n- `def findings(self) -> List[ScanFinding]`:\n  - one finding per marker whose `file` exists as a file in the folder, with `source` set to the marker's `file`;\n  - sorted by `harness_key`, then `value`;\n  - two markers of one key with different values are both kept;\n  - it opens and changes no file of the folder, and only checks that the files exist.\n\nThe shipped `proposal-markers.yaml` holds one marker: `file: pyproject.toml`, `harness-key: languages`, `value: python`.",
    "done_when": "`uv run pytest tests/setup/interviews/proposals -n 2` passes; `uv run ruff check src/hscaffold/modules/setup/interviews/proposals`, `uv run ruff format --check` and `uv run mypy src` pass; `uv run pytest tests/conventions -n 2` passes.",
    "interface": "It uses these models:\n- `ScanFinding` (`hscaffold.models.interviews.findings.finding`), with `harness_key: str`, `value: str`, `source: str`;\n- `ScanMarker` (`hscaffold.models.interviews.markers.marker`), with `file: str`, `harness_key: str`, `value: str`, whose YAML keys are `file`, `harness-key`, `value`.\n\nIt raises `SEInterviewMarkersUnreadable`, from `hscaffold.modules.setup.interviews.exceptions`, a subclass of `SEInterviewError(SEError)` with `EXIT_CODE` FAILURE.\n\n`hscaffold.modules.setup.interviews.proposals.interview_proposal_scan`: `class ProposalScan`.\n- Constants:\n  - `MARKERS_FILE: ClassVar[str] = 'proposal-markers.yaml'`: a file beside the module, `src/hscaffold/modules/setup/interviews/proposals/proposal-markers.yaml`.\n  - `IGNORED: ClassVar[Tuple[str, ...]] = ('.git', 'harness.yaml')`.\n- `def __init__(self, folder: Path, markers_path: Optional[Path] = None, logger: Optional[Logger] = None) -> None`: `markers_path` is the shipped `MARKERS_FILE` when `None`.\n- `def markers(self) -> List[ScanMarker]`: reads the YAML mapping `markers:`, a list of `{file, harness-key, value}`, into `ScanMarker`s, in order. A file that cannot be read, is not YAML, has no `markers` list, or holds an invalid marker raises `SEInterviewMarkersUnreadable`, logged at ERROR first.\n- `def holds_project(self) -> bool`: True when the folder holds any entry but those of `IGNORED`.\n- `def findings(self) -> List[ScanFinding]`:\n  - one finding per marker whose `file` exists as a file in the folder, with `source` set to the marker's `file`;\n  - sorted by `harness_key`, then `value`;\n  - two markers of one key with different values are both kept;\n  - it opens and changes no file of the folder, and only checks that the files exist.\n\nThe shipped `proposal-markers.yaml` holds one marker: `file: pyproject.toml`, `harness-key: languages`, `value: python`.",
    "wave": 5
  },
  {
    "id": "K18",
    "title": "InterviewSkillInstall: render and write the missing interview skill of each tool",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K12",
      "K25"
    ],
    "files": [
      "src/hscaffold/modules/setup/interviews/skills/__init__.py",
      "src/hscaffold/modules/setup/interviews/skills/interview_skill_install.py"
    ],
    "brief": "Build `InterviewSkillInstall`, item 3 of the interface, so that `tests/setup/interviews/skills` (K07) passes. The class renders the `interview` skill of each AI coding tool of `harness.yaml` at its scope, from its template and with the project's configuration, using the P1 pieces:\n- `ScopeRender` (`hscaffold.modules.lifecycle.upgrades.upgrade_scope_render`);\n- `Generation` (`hscaffold.managed.generations.generation`), which writes only its batch and merges the manifest;\n- `Toolset` and `ScopeRoots`.\n\nIt writes only the skill files that are missing, so the manifest lists them. An installed skill, current or not, is never rewritten: `hscaffold upgrade` updates it, per UC-F11-01 alternative 5a.\n\nThis follows:\n- [UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), step 5 and criterion 5;\n- [I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md);\n- [REQ-T05-06](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md);\n- [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): each of the four tools has a skill mechanism, so nothing is degraded here;\n- [REQ-T07-01](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md).\n\nRules:\n- no file content is logged, only paths and counts;\n- DEBUG for each decision and INFO for what was written;\n- constructor dependencies default to new instances, and no logger is passed;\n- AGENT.md, its Harness-Scaffold section first.\n\nItems 1, 2 and 4 of the interface are other tasks' and are given for context.\n\nInterface (the tests and the code meet on it): 1. Each adapter's `interview` skill is a managed file of kind skill (`FileKind.SKILL`, `ManagedFileKind.SKILL`) whose template id ends with `interview`:\n   - Claude Code (`ClaudeCodeAdapter`, already in `SKILL_NAMES`):\n     - template `claude-code/skills/interview`, file `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`;\n     - path `.claude/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Codex (`CodexAdapter`, already in `SKILL_NAMES`):\n     - template `codex-skill-interview`, file `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`;\n     - path `.agents/skills/interview/SKILL.md` at the project scope.\n   - Gemini CLI (`GeminiAdapter`):\n     - a new `TEMPLATES` row `(FileKind.SKILL, 'interview', 'gemini-skill-interview', False)`, right after `gemini-skill-hscaffold`;\n     - its entry in `templates/templates.yaml`: `id: gemini-skill-interview`, `version: '1'`, `kind: skill`, `name: interview`, `file: skills/interview/SKILL.md`, `repository-only: false`, `scopes: [project, global]`;\n     - the file `templates/skills/interview/SKILL.md`;\n     - path `.gemini/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Cursor (`CursorAdapter`):\n     - new `TEMPLATES` rows `(FileKind.SKILL, 'cursor-interview', 'cursor-skill-interview', False)` and `(FileKind.SKILL, 'grok-interview', 'grok-skill-interview', False)`, right after `grok-skill-hscaffold`;\n     - `PATHS` `.cursor/skills/interview/SKILL.md` and `.grok/skills/interview/SKILL.md`;\n     - their `templates/templates.yaml` entries: `file: cursor/skills/interview/SKILL.md` and `file: grok/skills/interview/SKILL.md`, `scopes: [project]`, `repository-only: false`;\n     - the files `templates/cursor/skills/interview/SKILL.md` and `templates/grok/skills/interview/SKILL.md`;\n     - the project scope only.\n2. Every rendered interview skill opens with a front matter holding `name: interview` and a `description:`. Its body holds each of these texts: `docs/INTERVIEW.md`, `one question at a time`, `(Recommended)`, `(Proposed)`, `not applicable`, `Only the person answers`. The Claude Code skill also names the `AskUserQuestion` tool. A template may use `{{ project.name }}`.\n3. `hscaffold.modules.setup.interviews.skills.interview_skill_install`: `class InterviewSkillInstall`.\n   - `SKILL_NAME: ClassVar[str] = 'interview'`.\n   - `def __init__(self, roots: ScopeRoots, engine_version: str, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`. Its types are `ScopeRoots` (`hscaffold.models.lifecycle.roots.roots`, with `of(scope) -> Path`) and `Toolset` (`hscaffold.modules.lifecycle.toolsets.toolset`, with `scopes(config, chosen)` and `adapters(config, scope, chosen)`).\n   - `def skill_files(self, config: HarnessConfig, scope: AiToolScope, tool: Optional[AiToolId] = None) -> List[Tuple[ManagedFile, bytes]]`: renders the scope with `ScopeRender(roots.of(scope), scope, toolset).render(config)`, and keeps the files of kind `ManagedFileKind.SKILL` whose `template` ends with `interview`. When `tool` is given it keeps only that tool's files. The files are sorted by path, and nothing is written.\n   - `def install(self, config: HarnessConfig, tool: Optional[AiToolId] = None) -> List[str]`:\n     - for each scope of `toolset.scopes(config, None)`, writes with `Generation(roots.of(scope), scope, engine_version).generate(batch)` only the interview skill files whose target file does not exist yet, so that the manifest of the scope lists them and keeps its other entries;\n     - returns the relative paths written, sorted;\n     - a second run returns `[]` and rewrites nothing;\n     - an installed skill that is out of date, or was edited by hand, is left as it is: `hscaffold upgrade` updates it;\n     - the errors of `ScopeRender` and `Generation` propagate.\n4. The contract, in `tests/contracts/interview_skills/`, is parametrized with the ids `claude_code`, `codex`, `gemini` and `cursor`, plus global-scope cases for `claude_code` and `gemini`:\n   - the rendered files hold the skill at the item 1 paths;\n   - `Generation` lists the skill in the manifest;\n   - `Doctor(roots, engine_version, scope).diagnose()` reports the skill's check with `CheckStatus.OK`;\n   - the text holds the item 2 texts.",
    "done_when": "`uv run pytest tests/setup/interviews/skills -n 2` passes; `uv run pytest tests/contracts/interview_skills -n 2 -k 'claude_code or codex'` passes once K15 is integrated; `uv run ruff check src/hscaffold/modules/setup/interviews/skills`, `uv run mypy src` and `uv run pytest tests/conventions -n 2` pass.",
    "interface": "1. Each adapter's `interview` skill is a managed file of kind skill (`FileKind.SKILL`, `ManagedFileKind.SKILL`) whose template id ends with `interview`:\n   - Claude Code (`ClaudeCodeAdapter`, already in `SKILL_NAMES`):\n     - template `claude-code/skills/interview`, file `src/hscaffold/adapters/ai/claude_code/templates/skills/interview.md`;\n     - path `.claude/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Codex (`CodexAdapter`, already in `SKILL_NAMES`):\n     - template `codex-skill-interview`, file `src/hscaffold/adapters/ai/codex/templates/skills/interview/SKILL.md`;\n     - path `.agents/skills/interview/SKILL.md` at the project scope.\n   - Gemini CLI (`GeminiAdapter`):\n     - a new `TEMPLATES` row `(FileKind.SKILL, 'interview', 'gemini-skill-interview', False)`, right after `gemini-skill-hscaffold`;\n     - its entry in `templates/templates.yaml`: `id: gemini-skill-interview`, `version: '1'`, `kind: skill`, `name: interview`, `file: skills/interview/SKILL.md`, `repository-only: false`, `scopes: [project, global]`;\n     - the file `templates/skills/interview/SKILL.md`;\n     - path `.gemini/skills/interview/SKILL.md` at the project scope and `skills/interview/SKILL.md` at the global scope.\n   - Cursor (`CursorAdapter`):\n     - new `TEMPLATES` rows `(FileKind.SKILL, 'cursor-interview', 'cursor-skill-interview', False)` and `(FileKind.SKILL, 'grok-interview', 'grok-skill-interview', False)`, right after `grok-skill-hscaffold`;\n     - `PATHS` `.cursor/skills/interview/SKILL.md` and `.grok/skills/interview/SKILL.md`;\n     - their `templates/templates.yaml` entries: `file: cursor/skills/interview/SKILL.md` and `file: grok/skills/interview/SKILL.md`, `scopes: [project]`, `repository-only: false`;\n     - the files `templates/cursor/skills/interview/SKILL.md` and `templates/grok/skills/interview/SKILL.md`;\n     - the project scope only.\n2. Every rendered interview skill opens with a front matter holding `name: interview` and a `description:`. Its body holds each of these texts: `docs/INTERVIEW.md`, `one question at a time`, `(Recommended)`, `(Proposed)`, `not applicable`, `Only the person answers`. The Claude Code skill also names the `AskUserQuestion` tool. A template may use `{{ project.name }}`.\n3. `hscaffold.modules.setup.interviews.skills.interview_skill_install`: `class InterviewSkillInstall`.\n   - `SKILL_NAME: ClassVar[str] = 'interview'`.\n   - `def __init__(self, roots: ScopeRoots, engine_version: str, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`. Its types are `ScopeRoots` (`hscaffold.models.lifecycle.roots.roots`, with `of(scope) -> Path`) and `Toolset` (`hscaffold.modules.lifecycle.toolsets.toolset`, with `scopes(config, chosen)` and `adapters(config, scope, chosen)`).\n   - `def skill_files(self, config: HarnessConfig, scope: AiToolScope, tool: Optional[AiToolId] = None) -> List[Tuple[ManagedFile, bytes]]`: renders the scope with `ScopeRender(roots.of(scope), scope, toolset).render(config)`, and keeps the files of kind `ManagedFileKind.SKILL` whose `template` ends with `interview`. When `tool` is given it keeps only that tool's files. The files are sorted by path, and nothing is written.\n   - `def install(self, config: HarnessConfig, tool: Optional[AiToolId] = None) -> List[str]`:\n     - for each scope of `toolset.scopes(config, None)`, writes with `Generation(roots.of(scope), scope, engine_version).generate(batch)` only the interview skill files whose target file does not exist yet, so that the manifest of the scope lists them and keeps its other entries;\n     - returns the relative paths written, sorted;\n     - a second run returns `[]` and rewrites nothing;\n     - an installed skill that is out of date, or was edited by hand, is left as it is: `hscaffold upgrade` updates it;\n     - the errors of `ScopeRender` and `Generation` propagate.\n4. The contract, in `tests/contracts/interview_skills/`, is parametrized with the ids `claude_code`, `codex`, `gemini` and `cursor`, plus global-scope cases for `claude_code` and `gemini`:\n   - the rendered files hold the skill at the item 1 paths;\n   - `Generation` lists the skill in the manifest;\n   - `Doctor(roots, engine_version, scope).diagnose()` reports the skill's check with `CheckStatus.OK`;\n   - the text holds the item 2 texts.",
    "wave": 5
  },
  {
    "id": "K23",
    "title": "READMEs of the four AI coding tool adapters: the interview skill",
    "agent": "doc-writer",
    "depends_on": [
      "K13",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/adapters/ai/claude_code/README.md",
      "src/hscaffold/adapters/ai/claude_code/.graphify/",
      "src/hscaffold/adapters/ai/codex/README.md",
      "src/hscaffold/adapters/ai/codex/.graphify/",
      "src/hscaffold/adapters/ai/gemini/README.md",
      "src/hscaffold/adapters/ai/gemini/.graphify/",
      "src/hscaffold/adapters/ai/cursor/README.md",
      "src/hscaffold/adapters/ai/cursor/.graphify/"
    ],
    "brief": "Update the READMEs of the Claude Code, Codex, Gemini CLI and Cursor adapters, with the shape of the `readme` skill (`.claude/skills/readme/`, TKT-29):\n- say that each adapter installs the `interview` skill, where it is written at each scope, and how the tool starts it (`/interview` in Claude Code, Proposed in [UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md));\n- for Codex and Cursor, which have no structured question, say that the questions come as numbered options in plain text ([S-F11-01](docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md));\n- update the Mermaid diagram where it lists the files;\n- redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`, or write `> No code graph: <why>` when the graph is empty.\n\nLink [I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), [REQ-T05-06](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md) and [D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md).\n\nRead the adapters' code and templates as they are now. Do not touch the container README `src/hscaffold/adapters/ai/README.md`: `ticket_tree.py integrate` redraws it. Use plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/adapters/ai/claude_code`, `--folder src/hscaffold/adapters/ai/codex`, `--folder src/hscaffold/adapters/ai/gemini` and `--folder src/hscaffold/adapters/ai/cursor` each print nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K19",
    "title": "The question source, the answer recorder and the INTERVIEW.md writer",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K10",
      "K12",
      "K16",
      "K25"
    ],
    "files": [
      "src/hscaffold/modules/setup/interviews/sources/__init__.py",
      "src/hscaffold/modules/setup/interviews/sources/interview_source.py",
      "src/hscaffold/modules/setup/interviews/answers/__init__.py",
      "src/hscaffold/modules/setup/interviews/answers/interview_answer_recorder.py",
      "src/hscaffold/modules/setup/interviews/records/__init__.py",
      "src/hscaffold/modules/setup/interviews/records/interview_record_file.py"
    ],
    "brief": "Build items 2 to 4 of the interface so that `tests/setup/interviews/answers` and `tests/setup/interviews/records` (K04) pass:\n- `QuestionSource`, the protocol through which the interview reads a catalogue, so that it does not wait for T2.10;\n- `AnswerRecorder`, which turns each choice of the person into an answer of the record, and keeps a proposal a proposal until it is chosen;\n- `InterviewRecordFile`, which writes `docs/INTERVIEW.md` with one section per topic, its Decisions, Proposals to confirm, Open topics, Not applicable, Next step and the `interview-record` YAML block.\n\nItem 1 (the errors) is K12's, and item 5 (the sample source) is a test helper of K04.\n\nThis follows:\n- [E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)\n- [E-F11-04](docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md)\n- [BR-F11-01](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md): criterion 4, a reason is required;\n- [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md): criterion 3;\n- [UC-F11-02](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md) and [UC-F11-03](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md): criterion 2;\n- [REQ-T07-05](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md): UTF-8 and `\\n`.\n\nRules:\n- the `Protocol` is a data holder and stays silent;\n- the recorder and the file class log DEBUG for decisions and INFO for what was written, but never an answer's text;\n- log ERROR before each `raise`, keeping the cause with `from error`;\n- `encoding='utf-8'`, and `newline='\\n'` on write;\n- no module-level code, one class per file, Google docstrings, and AGENT.md with its Harness-Scaffold section first.\n\nModels are frozen: build new ones, and never mutate the ones given.\n\nInterface (the tests and the code meet on it): The models come from `hscaffold.models.interviews`:\n- `answers.answer.InterviewAnswer`, with `id`, `question`, `answer`, `option`, `state`, `given_by`, `proposed_by`, `source`, `on`, `harness_key`, `reason` and the property `topic_id`;\n- `answers.enums.AnswerState`: answered, not-applicable, open, proposed;\n- `topics.topic.InterviewTopic`, with `id`, `title`, `part`, `state`, `reason`, `answers`;\n- `topics.enums.InterviewPart`: functional, technical;\n- `topics.enums.TopicState`: answered, in-progress, not-applicable, open, pending, to-review;\n- `records.record.InterviewRecord`, with `project_name`, `status`, `catalogue_version`, `started`, `ai_tool`, `topics`, the properties `decisions`, `proposals`, `open_topics`, `not_applicable_topics`, and `topic(topic_id)`;\n- `records.enums.RecordStatus`: confirmed, draft, in-review;\n- `questions.question.InterviewQuestion`, with `id`, `topic_id`, `topic_title`, `part`, `position`, `total`, `text`, `options`, `harness_key`;\n- `questions.options.question_option.QuestionOption`, with `id`, `label`, `description`, `recommended`, `proposed_from`.\n\n1. `hscaffold.modules.setup.interviews.exceptions`, file `interview_errors.py`, re-exported in a sorted `__all__`. `class SEInterviewError(SEError)` has `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`. Its subclasses, sorted by name, each with its own `EXIT_CODE`:\n   - `SEInterviewMarkersUnreadable`, FAILURE: the markers catalogue of the scan cannot be read or is invalid;\n   - `SEInterviewOptionUnknown`, USAGE;\n   - `SEInterviewReasonMissing`, USAGE: a topic left open or not applicable with no reason;\n   - `SEInterviewRecordUnwritable`, FAILURE;\n   - `SEInterviewToolMissing`, USAGE: no AI coding tool to interview with;\n   - `SEInterviewTopicUnknown`, USAGE.\n\n   Their constructor is that of `hscaffold.modules.lifecycle.exceptions.SELifecycleError`.\n2. `hscaffold.modules.setup.interviews.sources.interview_source`: `class QuestionSource(Protocol)` with:\n   - `def catalogue_version(self) -> str`;\n   - `def topics(self) -> List[InterviewTopic]`: every topic, functional first, each `pending` with no answer;\n   - `def questions(self, topic_id: str) -> List[InterviewQuestion]`: the topic's questions, in order.\n3. `hscaffold.modules.setup.interviews.answers.interview_answer_recorder`: `class AnswerRecorder`, with `FREE_OPTION: ClassVar[str] = 'free'` and `def __init__(self, logger: Optional[Logger] = None) -> None`. Its methods:\n   - `def begin(self, project_name: str, catalogue_version: str, ai_tool: str, started: date, topics: Sequence[InterviewTopic]) -> InterviewRecord`: status `draft`, and every topic copied in order as `pending`, with no answer and no reason.\n   - `def choose(self, record: InterviewRecord, question: InterviewQuestion, option_id: str, person: str, on: date) -> InterviewRecord`: the answer is `answered`, with `answer` set to the option's label, `option` to its id, `given_by` to the person, `source` to the option's `proposed_from` (a confirmed proposal keeps its source), and `proposed_by` None. An id the question does not offer raises `SEInterviewOptionUnknown`.\n   - `def type_answer(self, record: InterviewRecord, question: InterviewQuestion, text: str, person: str, on: date) -> InterviewRecord`: the answer is `answered`, with `option` set to `free` and the text stripped. For a blank text, the model's own exception propagates.\n   - `def propose(self, record: InterviewRecord, question: InterviewQuestion, answer: str, proposed_by: str, source: Optional[str], on: date) -> InterviewRecord`: the answer is `proposed`, with `given_by` None.\n   - `def leave_open(self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date) -> InterviewRecord`: the answer is `open`, with its reason and `given_by` set to the person.\n   - `def not_applicable(self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date) -> InterviewRecord`: the same, as `not-applicable`.\n\n   Rules for every method:\n   - A blank reason raises `SEInterviewReasonMissing`, logged at ERROR first.\n   - A `question.topic_id` the record lacks raises `SEInterviewTopicUnknown`.\n   - The answer's `id` is `question.id`, its `question` is `question.text`, its `harness_key` is `question.harness_key`, and its `on` is `on`.\n   - An answer with the same id replaces the earlier one in place.\n   - The topic's state after the answer: `answered` makes it `answered`. `proposed` makes it `in-progress` when it was `pending`, and otherwise leaves it unchanged. `open` and `not-applicable` set that state with the answer's reason.\n   - Each method returns a new record, never changes the one given, and writes nothing.\n4. `hscaffold.modules.setup.interviews.records.interview_record_file`: `class InterviewRecordFile`.\n   - Constants: `RECORD_PATH: ClassVar[str] = 'docs/INTERVIEW.md'`, `BLOCK_NAME: ClassVar[str] = 'interview-record'`, `PROPOSED_MARK: ClassVar[str] = '(Proposed)'`, `EMPTY: ClassVar[str] = 'None'`, and `NEXT_STEP: ClassVar[str] = 'Review and confirm this record, then generate the specifications from it and run hscaffold init.'`.\n   - `def __init__(self, logger: Optional[Logger] = None) -> None`.\n   - `def to_text(self, record: InterviewRecord) -> str`.\n   - `def write(self, path: Path, record: InterviewRecord) -> None`: creates the missing parent folders and writes `to_text` in UTF-8 with `\\n` line endings, atomically (a temporary file in the same folder, then `os.replace`). An `OSError` raises `SEInterviewRecordUnwritable`.\n\n   The text, in this order, with the sections separated by one blank line and the file ending with one `\\n`:\n   - `# Interview record: <project_name>`, a blank line, then `- status: <status>`, `- catalogue-version: <catalogue_version>`, `- started: <ISO date>`, `- ai-tool: <ai_tool>`.\n   - Per topic, in record order:\n     - `## <id> <title>`, a blank line, `- state: <state>`, and `- reason: <reason>` only when the topic has a reason.\n     - When the topic has answers: a blank line, then `| Question | Answer | State | Given by | On | Key |` and `| --- | --- | --- | --- | --- | --- |`.\n     - One row per answer:\n       - Question: `<answer id> <question>`.\n       - Answer: the text. A `proposed` one is followed by ` (Proposed)`, and an open or not-applicable one shows its reason.\n       - State: the state value.\n       - Given by: `given_by`. A proposed answer shows `<proposed_by>: <source>`, or `<proposed_by>` when it has no source.\n       - On: the ISO date.\n       - Key: the key in backticks, or empty.\n     - A `|` inside a cell is written `\\|`.\n   - `## Decisions`: a `| Topic | Decision |` table with one row per `record.decisions` topic: `<id> <title>`, then its answered texts joined by `, `.\n   - `## Proposals to confirm`: one bullet per `record.proposals` answer, `- <answer id> <question>: <answer> (Proposed, from <source or proposed_by>)`.\n   - `## Open topics`: a `| Topic | Reason |` table.\n   - `## Not applicable`: a `| Topic | Reason |` table.\n   - Decisions, Proposals to confirm, Open topics and Not applicable each read `None` when empty.\n   - `## Next step`: `NEXT_STEP`.\n   - `## Machine-readable record`: a fenced block that opens with three backticks and `yaml`, holds `yaml.safe_dump({'interview-record': record.model_dump(mode='json', by_alias=True, exclude_none=True)}, sort_keys=False, allow_unicode=True)`, and closes with three backticks.\n5. The test helper `tests/setup/interviews/sample_source.py`: `class SampleQuestionSource`, which satisfies `QuestionSource`.\n   - `catalogue_version()` returns `'1'`.\n   - Its topics: `FT-01` 'Product vision' (functional), `TT-01` 'Languages' (technical), `TT-02` 'Git host' (technical).\n   - Its questions:\n     - `FT-01.1` 'What does the product do?': no option, position 1 of 1.\n     - `TT-01.1` 'Which languages will the project use?': options `python` 'Python' (recommended) and `typescript` 'TypeScript'; harness_key `languages`; position 1 of 2.\n     - `TT-02.1` 'Which Git host will the project use?': options `github` 'GitHub' (recommended), `gitlab` 'GitLab' and `bitbucket` 'Bitbucket'; harness_key `git.host`; position 2 of 2.",
    "done_when": "`uv run pytest tests/setup/interviews/answers tests/setup/interviews/records -n 2` passes; `uv run ruff check src/hscaffold/modules/setup/interviews`, `uv run ruff format --check` on your files and `uv run mypy src` pass; `uv run pytest tests/conventions -n 2` passes.",
    "interface": "The models come from `hscaffold.models.interviews`:\n- `answers.answer.InterviewAnswer`, with `id`, `question`, `answer`, `option`, `state`, `given_by`, `proposed_by`, `source`, `on`, `harness_key`, `reason` and the property `topic_id`;\n- `answers.enums.AnswerState`: answered, not-applicable, open, proposed;\n- `topics.topic.InterviewTopic`, with `id`, `title`, `part`, `state`, `reason`, `answers`;\n- `topics.enums.InterviewPart`: functional, technical;\n- `topics.enums.TopicState`: answered, in-progress, not-applicable, open, pending, to-review;\n- `records.record.InterviewRecord`, with `project_name`, `status`, `catalogue_version`, `started`, `ai_tool`, `topics`, the properties `decisions`, `proposals`, `open_topics`, `not_applicable_topics`, and `topic(topic_id)`;\n- `records.enums.RecordStatus`: confirmed, draft, in-review;\n- `questions.question.InterviewQuestion`, with `id`, `topic_id`, `topic_title`, `part`, `position`, `total`, `text`, `options`, `harness_key`;\n- `questions.options.question_option.QuestionOption`, with `id`, `label`, `description`, `recommended`, `proposed_from`.\n\n1. `hscaffold.modules.setup.interviews.exceptions`, file `interview_errors.py`, re-exported in a sorted `__all__`. `class SEInterviewError(SEError)` has `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`. Its subclasses, sorted by name, each with its own `EXIT_CODE`:\n   - `SEInterviewMarkersUnreadable`, FAILURE: the markers catalogue of the scan cannot be read or is invalid;\n   - `SEInterviewOptionUnknown`, USAGE;\n   - `SEInterviewReasonMissing`, USAGE: a topic left open or not applicable with no reason;\n   - `SEInterviewRecordUnwritable`, FAILURE;\n   - `SEInterviewToolMissing`, USAGE: no AI coding tool to interview with;\n   - `SEInterviewTopicUnknown`, USAGE.\n\n   Their constructor is that of `hscaffold.modules.lifecycle.exceptions.SELifecycleError`.\n2. `hscaffold.modules.setup.interviews.sources.interview_source`: `class QuestionSource(Protocol)` with:\n   - `def catalogue_version(self) -> str`;\n   - `def topics(self) -> List[InterviewTopic]`: every topic, functional first, each `pending` with no answer;\n   - `def questions(self, topic_id: str) -> List[InterviewQuestion]`: the topic's questions, in order.\n3. `hscaffold.modules.setup.interviews.answers.interview_answer_recorder`: `class AnswerRecorder`, with `FREE_OPTION: ClassVar[str] = 'free'` and `def __init__(self, logger: Optional[Logger] = None) -> None`. Its methods:\n   - `def begin(self, project_name: str, catalogue_version: str, ai_tool: str, started: date, topics: Sequence[InterviewTopic]) -> InterviewRecord`: status `draft`, and every topic copied in order as `pending`, with no answer and no reason.\n   - `def choose(self, record: InterviewRecord, question: InterviewQuestion, option_id: str, person: str, on: date) -> InterviewRecord`: the answer is `answered`, with `answer` set to the option's label, `option` to its id, `given_by` to the person, `source` to the option's `proposed_from` (a confirmed proposal keeps its source), and `proposed_by` None. An id the question does not offer raises `SEInterviewOptionUnknown`.\n   - `def type_answer(self, record: InterviewRecord, question: InterviewQuestion, text: str, person: str, on: date) -> InterviewRecord`: the answer is `answered`, with `option` set to `free` and the text stripped. For a blank text, the model's own exception propagates.\n   - `def propose(self, record: InterviewRecord, question: InterviewQuestion, answer: str, proposed_by: str, source: Optional[str], on: date) -> InterviewRecord`: the answer is `proposed`, with `given_by` None.\n   - `def leave_open(self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date) -> InterviewRecord`: the answer is `open`, with its reason and `given_by` set to the person.\n   - `def not_applicable(self, record: InterviewRecord, question: InterviewQuestion, reason: str, person: str, on: date) -> InterviewRecord`: the same, as `not-applicable`.\n\n   Rules for every method:\n   - A blank reason raises `SEInterviewReasonMissing`, logged at ERROR first.\n   - A `question.topic_id` the record lacks raises `SEInterviewTopicUnknown`.\n   - The answer's `id` is `question.id`, its `question` is `question.text`, its `harness_key` is `question.harness_key`, and its `on` is `on`.\n   - An answer with the same id replaces the earlier one in place.\n   - The topic's state after the answer: `answered` makes it `answered`. `proposed` makes it `in-progress` when it was `pending`, and otherwise leaves it unchanged. `open` and `not-applicable` set that state with the answer's reason.\n   - Each method returns a new record, never changes the one given, and writes nothing.\n4. `hscaffold.modules.setup.interviews.records.interview_record_file`: `class InterviewRecordFile`.\n   - Constants: `RECORD_PATH: ClassVar[str] = 'docs/INTERVIEW.md'`, `BLOCK_NAME: ClassVar[str] = 'interview-record'`, `PROPOSED_MARK: ClassVar[str] = '(Proposed)'`, `EMPTY: ClassVar[str] = 'None'`, and `NEXT_STEP: ClassVar[str] = 'Review and confirm this record, then generate the specifications from it and run hscaffold init.'`.\n   - `def __init__(self, logger: Optional[Logger] = None) -> None`.\n   - `def to_text(self, record: InterviewRecord) -> str`.\n   - `def write(self, path: Path, record: InterviewRecord) -> None`: creates the missing parent folders and writes `to_text` in UTF-8 with `\\n` line endings, atomically (a temporary file in the same folder, then `os.replace`). An `OSError` raises `SEInterviewRecordUnwritable`.\n\n   The text, in this order, with the sections separated by one blank line and the file ending with one `\\n`:\n   - `# Interview record: <project_name>`, a blank line, then `- status: <status>`, `- catalogue-version: <catalogue_version>`, `- started: <ISO date>`, `- ai-tool: <ai_tool>`.\n   - Per topic, in record order:\n     - `## <id> <title>`, a blank line, `- state: <state>`, and `- reason: <reason>` only when the topic has a reason.\n     - When the topic has answers: a blank line, then `| Question | Answer | State | Given by | On | Key |` and `| --- | --- | --- | --- | --- | --- |`.\n     - One row per answer:\n       - Question: `<answer id> <question>`.\n       - Answer: the text. A `proposed` one is followed by ` (Proposed)`, and an open or not-applicable one shows its reason.\n       - State: the state value.\n       - Given by: `given_by`. A proposed answer shows `<proposed_by>: <source>`, or `<proposed_by>` when it has no source.\n       - On: the ISO date.\n       - Key: the key in backticks, or empty.\n     - A `|` inside a cell is written `\\|`.\n   - `## Decisions`: a `| Topic | Decision |` table with one row per `record.decisions` topic: `<id> <title>`, then its answered texts joined by `, `.\n   - `## Proposals to confirm`: one bullet per `record.proposals` answer, `- <answer id> <question>: <answer> (Proposed, from <source or proposed_by>)`.\n   - `## Open topics`: a `| Topic | Reason |` table.\n   - `## Not applicable`: a `| Topic | Reason |` table.\n   - Decisions, Proposals to confirm, Open topics and Not applicable each read `None` when empty.\n   - `## Next step`: `NEXT_STEP`.\n   - `## Machine-readable record`: a fenced block that opens with three backticks and `yaml`, holds `yaml.safe_dump({'interview-record': record.model_dump(mode='json', by_alias=True, exclude_none=True)}, sort_keys=False, allow_unicode=True)`, and closes with three backticks.\n5. The test helper `tests/setup/interviews/sample_source.py`: `class SampleQuestionSource`, which satisfies `QuestionSource`.\n   - `catalogue_version()` returns `'1'`.\n   - Its topics: `FT-01` 'Product vision' (functional), `TT-01` 'Languages' (technical), `TT-02` 'Git host' (technical).\n   - Its questions:\n     - `FT-01.1` 'What does the product do?': no option, position 1 of 1.\n     - `TT-01.1` 'Which languages will the project use?': options `python` 'Python' (recommended) and `typescript` 'TypeScript'; harness_key `languages`; position 1 of 2.\n     - `TT-02.1` 'Which Git host will the project use?': options `github` 'GitHub' (recommended), `gitlab` 'GitLab' and `bitbucket` 'Bitbucket'; harness_key `git.host`; position 2 of 2.",
    "wave": 5
  },
  {
    "id": "K20",
    "title": "QuestionScreen: the plain-text form of S-F11-01",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K12",
      "K16",
      "K25"
    ],
    "files": [
      "src/hscaffold/modules/setup/interviews/questions/__init__.py",
      "src/hscaffold/modules/setup/interviews/questions/interview_question_screen.py"
    ],
    "brief": "Build `QuestionScreen`, exactly as pinned in the interface, so that `tests/setup/interviews/questions` (K05) passes. It is the plain-text form of [S-F11-01](docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md):\n- one question, with its numbered options and the recommended one first and marked `(Recommended)`;\n- a proposal marked `(Proposed, from <source)` with the note that it counts only when chosen;\n- the free answer `0`;\n- the key line;\n- the actions.\n\nThis follows [BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md) (criterion 5), [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md) and [UC-F11-03](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md).\n\nRules:\n- subclass `TerminalView[InterviewQuestion]` as `hscaffold.modules.lifecycle.previews.preview_screen.PreviewScreen` does;\n- print only through the console;\n- the marks are words, never colours (REQ-T09-03);\n- DEBUG logs;\n- the texts are `ClassVar`s;\n- AGENT.md, its Harness-Scaffold section first.\n\n`src/hscaffold/modules/setup/interviews/__init__.py` is K12's.\n\nInterface (the tests and the code meet on it): It uses:\n- `InterviewQuestion` (`hscaffold.models.interviews.questions.question`), with `id`, `topic_id`, `topic_title`, `part`, `position`, `total`, `text`, `options`, `harness_key`;\n- `QuestionOption` (`hscaffold.models.interviews.questions.options.question_option`), with `id`, `label`, `description`, `recommended`, `proposed_from`, `is_proposed`;\n- `InterviewPart` (`hscaffold.models.interviews.topics.enums`): FUNCTIONAL `functional`, TECHNICAL `technical`;\n- `TerminalView[ShownT]` (`hscaffold.terminal.views.view`), `TerminalConsole` (`hscaffold.terminal.consoles.console`, whose `write(text)` writes one line) and `ModeProbe` (`hscaffold.terminal.modes.mode`).\n\n`hscaffold.modules.setup.interviews.questions.interview_question_screen`: `class QuestionScreen(TerminalView[InterviewQuestion])`.\n- Constants:\n  - `PART_WORDS: ClassVar[Dict[InterviewPart, str]] = {InterviewPart.FUNCTIONAL: 'Functional', InterviewPart.TECHNICAL: 'Technical'}`\n  - `RECOMMENDED: ClassVar[str] = '(Recommended)'`\n  - `PROPOSED: ClassVar[str] = '(Proposed, from {source})'`\n  - `FREE: ClassVar[str] = '0. Other: type your own answer'`\n  - `PROPOSAL_NOTE: ClassVar[str] = 'A proposal counts as an answer only when you choose it.'`\n  - `KEY_LINE: ClassVar[str] = 'Used for: harness.yaml key {key}. Not asked again by hscaffold init.'`\n  - `ACTIONS: ClassVar[str] = 'Type a number, or \"later\", \"not applicable\" or \"back\".'`\n- `def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`.\n- `def lines(self, question: InterviewQuestion) -> List[str]` returns, in order:\n  1. `<PART_WORDS[part]> <position> of <total>. <topic_id> <topic_title>.`\n  2. `<text>`\n  3. Per option, n counting from 1: `  <n>. <label>`, then ` (Proposed, from <proposed_from>)` when it is proposed, then ` (Recommended)` when it is recommended, then two spaces and `<description>` when it has one.\n  4. `  ` + `FREE`.\n  5. `PROPOSAL_NOTE`, when an option is proposed.\n  6. `KEY_LINE`, formatted with `harness_key`, when there is one.\n  7. `ACTIONS`.\n- `def display(self, question: InterviewQuestion) -> None` writes each line of `lines(question)` with `self.console.write`.\n\nFor example: `Technical 2 of 2. TT-02 Git host.`, then `Which Git host will the project use?`, then `  1. GitHub (Recommended)`, `  2. GitLab`, `  3. Bitbucket`, `  0. Other: type your own answer`, `Used for: harness.yaml key git.host. Not asked again by hscaffold init.` and `Type a number, or \"later\", \"not applicable\" or \"back\".`",
    "done_when": "`uv run pytest tests/setup/interviews/questions -n 2` passes; `uv run ruff check src/hscaffold/modules/setup/interviews/questions`, `uv run ruff format --check` and `uv run mypy src` pass; `uv run pytest tests/conventions -n 2` passes.",
    "interface": "It uses:\n- `InterviewQuestion` (`hscaffold.models.interviews.questions.question`), with `id`, `topic_id`, `topic_title`, `part`, `position`, `total`, `text`, `options`, `harness_key`;\n- `QuestionOption` (`hscaffold.models.interviews.questions.options.question_option`), with `id`, `label`, `description`, `recommended`, `proposed_from`, `is_proposed`;\n- `InterviewPart` (`hscaffold.models.interviews.topics.enums`): FUNCTIONAL `functional`, TECHNICAL `technical`;\n- `TerminalView[ShownT]` (`hscaffold.terminal.views.view`), `TerminalConsole` (`hscaffold.terminal.consoles.console`, whose `write(text)` writes one line) and `ModeProbe` (`hscaffold.terminal.modes.mode`).\n\n`hscaffold.modules.setup.interviews.questions.interview_question_screen`: `class QuestionScreen(TerminalView[InterviewQuestion])`.\n- Constants:\n  - `PART_WORDS: ClassVar[Dict[InterviewPart, str]] = {InterviewPart.FUNCTIONAL: 'Functional', InterviewPart.TECHNICAL: 'Technical'}`\n  - `RECOMMENDED: ClassVar[str] = '(Recommended)'`\n  - `PROPOSED: ClassVar[str] = '(Proposed, from {source})'`\n  - `FREE: ClassVar[str] = '0. Other: type your own answer'`\n  - `PROPOSAL_NOTE: ClassVar[str] = 'A proposal counts as an answer only when you choose it.'`\n  - `KEY_LINE: ClassVar[str] = 'Used for: harness.yaml key {key}. Not asked again by hscaffold init.'`\n  - `ACTIONS: ClassVar[str] = 'Type a number, or \"later\", \"not applicable\" or \"back\".'`\n- `def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`.\n- `def lines(self, question: InterviewQuestion) -> List[str]` returns, in order:\n  1. `<PART_WORDS[part]> <position> of <total>. <topic_id> <topic_title>.`\n  2. `<text>`\n  3. Per option, n counting from 1: `  <n>. <label>`, then ` (Proposed, from <proposed_from>)` when it is proposed, then ` (Recommended)` when it is recommended, then two spaces and `<description>` when it has one.\n  4. `  ` + `FREE`.\n  5. `PROPOSAL_NOTE`, when an option is proposed.\n  6. `KEY_LINE`, formatted with `harness_key`, when there is one.\n  7. `ACTIONS`.\n- `def display(self, question: InterviewQuestion) -> None` writes each line of `lines(question)` with `self.console.write`.\n\nFor example: `Technical 2 of 2. TT-02 Git host.`, then `Which Git host will the project use?`, then `  1. GitHub (Recommended)`, `  2. GitLab`, `  3. Bitbucket`, `  0. Other: type your own answer`, `Used for: harness.yaml key git.host. Not asked again by hscaffold init.` and `Type a number, or \"later\", \"not applicable\" or \"back\".`",
    "wave": 5
  },
  {
    "id": "K21",
    "title": "The Interview flow: start the interview on an empty or an existing project",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K17",
      "K18",
      "K19"
    ],
    "files": [
      "src/hscaffold/modules/setup/interviews/interview.py"
    ],
    "brief": "Build `Interview`, item 1 of the interface, so that `tests/setup/interviews/interview` (K09) passes. The flow is [UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), done the conservative way:\n1. With no terminal, stop with code 2 and ask and write nothing: criterion 7, [REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md) and [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md).\n2. Read `harness.yaml`.\n3. Scan the folder read-only: [UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md), criterion 6.\n4. Install the missing interview skill of each tool ([I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), [REQ-T07-01](docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md)).\n5. Create `docs/INTERVIEW.md` ([E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)), with every topic of the source `pending` and the scan's findings as proposals, or keep an existing record untouched.\n6. Print the findings `(Proposed, from <source>)` and the next step.\n\nI-T05-01 defines no method that starts a tool's interactive session, so the flow starts none: it prints which skill to start ([D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md)). Item 3 of the interface is the tests' sample source, given for context.\n\nRules:\n- the public method is `interview()`, never `run` or `start` (the runnable-lifecycle rule);\n- log DEBUG for decisions, INFO for what was written and ERROR before each raise;\n- no logger is passed to the classes it creates;\n- the texts are the pinned `ClassVar`s;\n- AGENT.md, its Harness-Scaffold section first.\n\nInterface (the tests and the code meet on it): 1. `hscaffold.modules.setup.interviews.interview`: `class Interview`.\n   - Constants:\n     - `CONFIG_FILE: ClassVar[str] = 'harness.yaml'`\n     - `PROPOSED_BY: ClassVar[str] = 'scan'`\n     - `NO_CATALOGUE_VERSION: ClassVar[str] = 'none'`\n     - `NO_TOOL: ClassVar[str] = 'none'`\n     - `NON_INTERACTIVE: ClassVar[str] = 'The interview needs a person: run hscaffold interview in a terminal.'`\n     - `NO_CONFIG: ClassVar[str] = 'No harness.yaml: run hscaffold init, then hscaffold upgrade, to install the interview skill.'`\n     - `NO_CATALOGUE: ClassVar[str] = 'The question catalogue is not shipped yet, so the record lists no topic.'`\n     - `RECORD_KEPT: ClassVar[str] = '{path} already exists and is kept as it is.'`\n     - `RECORD_CREATED: ClassVar[str] = 'Created {path}.'`\n     - `SKILL_WRITTEN: ClassVar[str] = 'Wrote {path}.'`\n     - `NOTHING_FOUND: ClassVar[str] = 'The scan found nothing it recognises.'`\n     - `PROPOSAL: ClassVar[str] = '{key}: {value} (Proposed, from {source})'`\n     - `NEXT_STEP: ClassVar[str] = 'Next: start the interview skill in {tool}.'`\n   - `def __init__(self, roots: ScopeRoots, engine_version: str, tool: Optional[AiToolId] = None, source: Optional[QuestionSource] = None, today: Optional[date] = None, toolset: Optional[Toolset] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`. The defaults are `date.today()`, a new `Toolset()` and a new `TerminalConsole()`.\n   - `def interview(self) -> ExitCode` does, in order:\n     1. When `self.console.probe.is_interactive()` is False, it logs at ERROR and raises `SETerminalNonInteractiveError` (`hscaffold.terminal.exceptions`, `EXIT_CODE` USAGE) with `NON_INTERACTIVE`. Nothing is read or written.\n     2. `config` is `HarnessConfigFile().load(roots.project / CONFIG_FILE)` when that file exists, else None.\n     3. `ProposalScan(roots.project)` gives `findings()` and `holds_project()`, before anything is written.\n     4. With a config:\n        - an empty `config.ai_tools`, or a `tool` not among the `id`s of `config.ai_tools`, raises `SEInterviewToolMissing`, whose message names the values of `AiToolId`;\n        - otherwise `InterviewSkillInstall(roots, engine_version, toolset).install(config, tool)` runs, and one `SKILL_WRITTEN` line is printed per path.\n\n        Without a config, the `NO_CONFIG` line is printed and no skill is written.\n     5. The record is at `roots.project / InterviewRecordFile.RECORD_PATH` (`docs/INTERVIEW.md`).\n        - When it exists, the `RECORD_KEPT` line is printed and the file is untouched.\n        - Otherwise the record is built with `AnswerRecorder().begin(...)`:\n          - `project_name`: `config.project.name`, else `roots.project.name`;\n          - `catalogue_version`: `source.catalogue_version()`, else `NO_CATALOGUE_VERSION`;\n          - `ai_tool`: `tool.value`, else the first `config.ai_tools` id value, else `NO_TOOL`;\n          - `started`: `today`;\n          - `topics`: `source.topics()`, else `[]`.\n        - Each finding is then proposed on every source question with the same `harness_key`, with `propose(record, question, finding.value, PROPOSED_BY, finding.source, today)`.\n        - The record is written with `InterviewRecordFile().write`, and the `RECORD_CREATED` line is printed. Without a source, the `NO_CATALOGUE` line is printed too.\n     6. One `PROPOSAL` line is printed per finding. When `holds_project()` is True and there is no finding, the `NOTHING_FOUND` line is printed.\n     7. With a config, one `NEXT_STEP` line is printed per tool interviewed, with its id value.\n     8. It returns `ExitCode.SUCCESS`.\n\n     Lines are printed through `console.line` or `console.write`. Tests look for these texts as substrings of the output.\n\n   It relies on:\n   - `hscaffold.modules.setup.interviews.sources.interview_source.QuestionSource` (Protocol: `catalogue_version() -> str`, `topics() -> List[InterviewTopic]`, `questions(topic_id) -> List[InterviewQuestion]`);\n   - `hscaffold.modules.setup.interviews.answers.interview_answer_recorder.AnswerRecorder` (`begin`, `propose`);\n   - `hscaffold.modules.setup.interviews.records.interview_record_file.InterviewRecordFile` (`RECORD_PATH`, `write`);\n   - `hscaffold.modules.setup.interviews.proposals.interview_proposal_scan.ProposalScan` (`findings() -> List[ScanFinding]`, `holds_project() -> bool`);\n   - `hscaffold.modules.setup.interviews.skills.interview_skill_install.InterviewSkillInstall` (`install(config, tool) -> List[str]`);\n   - `hscaffold.modules.setup.interviews.exceptions.SEInterviewToolMissing` (`EXIT_CODE` USAGE);\n   - `hscaffold.config.harness_config_file.HarnessConfigFile` (`load(path) -> HarnessConfig`);\n   - `ScopeRoots` (`project`, `home`, `of(scope)`).\n2. `hscaffold.commands.interviews.interview`: `class InterviewCommand(LifecycleCommand)` (`hscaffold.commands.lifecycle.LifecycleCommand`, with `_roots()` and `_leave(ctx, code)`).\n   - Constants:\n     - `NAME: ClassVar[str] = 'interview'`\n     - `HELP: ClassVar[str] = 'Start the requirements interview: install its skill, create INTERVIEW.md and propose what the folder shows.'`\n     - `TOOL_HELP: ClassVar[str] = 'AI coding tool to interview with, one of the ai-tools of harness.yaml. Every one when omitted.'`\n   - `def __init__(self, version: Optional[PackageVersion] = None, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.\n   - `def callback(self) -> Callable[..., None]` returns `self.interview`.\n   - `def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option('--tool', help=InterviewCommand.TOOL_HELP)] = None) -> None` calls `Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).interview()`, then `self._leave(ctx, code)`. It holds no branch.\n   - `HscaffoldCommand.application()` (`src/hscaffold/commands/hscaffold.py`) registers it with `InterviewCommand(version=self.version).register(app)`, after doctor.\n   - `SETerminalNonInteractiveError` reaches `ErrorReport.guard`, which exits with code 2.\n3. The test helper `tests/setup/interviews/sample_source.py`, written by a sibling test task of the same wave: `class SampleQuestionSource`, which satisfies `QuestionSource`.\n   - `catalogue_version()` returns `'1'`.\n   - Its topics: `FT-01` 'Product vision' (functional), `TT-01` 'Languages' (technical), `TT-02` 'Git host' (technical).\n   - Its questions:\n     - `FT-01.1` 'What does the product do?': no option, position 1 of 1.\n     - `TT-01.1` 'Which languages will the project use?': options `python` 'Python' (recommended) and `typescript` 'TypeScript'; harness_key `languages`; position 1 of 2.\n     - `TT-02.1` 'Which Git host will the project use?': options `github` 'GitHub' (recommended), `gitlab` 'GitLab' and `bitbucket` 'Bitbucket'; harness_key `git.host`; position 2 of 2.",
    "done_when": "`uv run pytest tests/setup/interviews -n 2` passes; `uv run ruff check src/hscaffold/modules/setup/interviews`, `uv run ruff format --check src/hscaffold/modules/setup/interviews/interview.py` and `uv run mypy src` pass; `uv run pytest tests/conventions -n 2` passes.",
    "interface": "1. `hscaffold.modules.setup.interviews.interview`: `class Interview`.\n   - Constants:\n     - `CONFIG_FILE: ClassVar[str] = 'harness.yaml'`\n     - `PROPOSED_BY: ClassVar[str] = 'scan'`\n     - `NO_CATALOGUE_VERSION: ClassVar[str] = 'none'`\n     - `NO_TOOL: ClassVar[str] = 'none'`\n     - `NON_INTERACTIVE: ClassVar[str] = 'The interview needs a person: run hscaffold interview in a terminal.'`\n     - `NO_CONFIG: ClassVar[str] = 'No harness.yaml: run hscaffold init, then hscaffold upgrade, to install the interview skill.'`\n     - `NO_CATALOGUE: ClassVar[str] = 'The question catalogue is not shipped yet, so the record lists no topic.'`\n     - `RECORD_KEPT: ClassVar[str] = '{path} already exists and is kept as it is.'`\n     - `RECORD_CREATED: ClassVar[str] = 'Created {path}.'`\n     - `SKILL_WRITTEN: ClassVar[str] = 'Wrote {path}.'`\n     - `NOTHING_FOUND: ClassVar[str] = 'The scan found nothing it recognises.'`\n     - `PROPOSAL: ClassVar[str] = '{key}: {value} (Proposed, from {source})'`\n     - `NEXT_STEP: ClassVar[str] = 'Next: start the interview skill in {tool}.'`\n   - `def __init__(self, roots: ScopeRoots, engine_version: str, tool: Optional[AiToolId] = None, source: Optional[QuestionSource] = None, today: Optional[date] = None, toolset: Optional[Toolset] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`. The defaults are `date.today()`, a new `Toolset()` and a new `TerminalConsole()`.\n   - `def interview(self) -> ExitCode` does, in order:\n     1. When `self.console.probe.is_interactive()` is False, it logs at ERROR and raises `SETerminalNonInteractiveError` (`hscaffold.terminal.exceptions`, `EXIT_CODE` USAGE) with `NON_INTERACTIVE`. Nothing is read or written.\n     2. `config` is `HarnessConfigFile().load(roots.project / CONFIG_FILE)` when that file exists, else None.\n     3. `ProposalScan(roots.project)` gives `findings()` and `holds_project()`, before anything is written.\n     4. With a config:\n        - an empty `config.ai_tools`, or a `tool` not among the `id`s of `config.ai_tools`, raises `SEInterviewToolMissing`, whose message names the values of `AiToolId`;\n        - otherwise `InterviewSkillInstall(roots, engine_version, toolset).install(config, tool)` runs, and one `SKILL_WRITTEN` line is printed per path.\n\n        Without a config, the `NO_CONFIG` line is printed and no skill is written.\n     5. The record is at `roots.project / InterviewRecordFile.RECORD_PATH` (`docs/INTERVIEW.md`).\n        - When it exists, the `RECORD_KEPT` line is printed and the file is untouched.\n        - Otherwise the record is built with `AnswerRecorder().begin(...)`:\n          - `project_name`: `config.project.name`, else `roots.project.name`;\n          - `catalogue_version`: `source.catalogue_version()`, else `NO_CATALOGUE_VERSION`;\n          - `ai_tool`: `tool.value`, else the first `config.ai_tools` id value, else `NO_TOOL`;\n          - `started`: `today`;\n          - `topics`: `source.topics()`, else `[]`.\n        - Each finding is then proposed on every source question with the same `harness_key`, with `propose(record, question, finding.value, PROPOSED_BY, finding.source, today)`.\n        - The record is written with `InterviewRecordFile().write`, and the `RECORD_CREATED` line is printed. Without a source, the `NO_CATALOGUE` line is printed too.\n     6. One `PROPOSAL` line is printed per finding. When `holds_project()` is True and there is no finding, the `NOTHING_FOUND` line is printed.\n     7. With a config, one `NEXT_STEP` line is printed per tool interviewed, with its id value.\n     8. It returns `ExitCode.SUCCESS`.\n\n     Lines are printed through `console.line` or `console.write`. Tests look for these texts as substrings of the output.\n\n   It relies on:\n   - `hscaffold.modules.setup.interviews.sources.interview_source.QuestionSource` (Protocol: `catalogue_version() -> str`, `topics() -> List[InterviewTopic]`, `questions(topic_id) -> List[InterviewQuestion]`);\n   - `hscaffold.modules.setup.interviews.answers.interview_answer_recorder.AnswerRecorder` (`begin`, `propose`);\n   - `hscaffold.modules.setup.interviews.records.interview_record_file.InterviewRecordFile` (`RECORD_PATH`, `write`);\n   - `hscaffold.modules.setup.interviews.proposals.interview_proposal_scan.ProposalScan` (`findings() -> List[ScanFinding]`, `holds_project() -> bool`);\n   - `hscaffold.modules.setup.interviews.skills.interview_skill_install.InterviewSkillInstall` (`install(config, tool) -> List[str]`);\n   - `hscaffold.modules.setup.interviews.exceptions.SEInterviewToolMissing` (`EXIT_CODE` USAGE);\n   - `hscaffold.config.harness_config_file.HarnessConfigFile` (`load(path) -> HarnessConfig`);\n   - `ScopeRoots` (`project`, `home`, `of(scope)`).\n2. `hscaffold.commands.interviews.interview`: `class InterviewCommand(LifecycleCommand)` (`hscaffold.commands.lifecycle.LifecycleCommand`, with `_roots()` and `_leave(ctx, code)`).\n   - Constants:\n     - `NAME: ClassVar[str] = 'interview'`\n     - `HELP: ClassVar[str] = 'Start the requirements interview: install its skill, create INTERVIEW.md and propose what the folder shows.'`\n     - `TOOL_HELP: ClassVar[str] = 'AI coding tool to interview with, one of the ai-tools of harness.yaml. Every one when omitted.'`\n   - `def __init__(self, version: Optional[PackageVersion] = None, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.\n   - `def callback(self) -> Callable[..., None]` returns `self.interview`.\n   - `def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option('--tool', help=InterviewCommand.TOOL_HELP)] = None) -> None` calls `Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).interview()`, then `self._leave(ctx, code)`. It holds no branch.\n   - `HscaffoldCommand.application()` (`src/hscaffold/commands/hscaffold.py`) registers it with `InterviewCommand(version=self.version).register(app)`, after doctor.\n   - `SETerminalNonInteractiveError` reaches `ErrorReport.guard`, which exits with code 2.\n3. The test helper `tests/setup/interviews/sample_source.py`, written by a sibling test task of the same wave: `class SampleQuestionSource`, which satisfies `QuestionSource`.\n   - `catalogue_version()` returns `'1'`.\n   - Its topics: `FT-01` 'Product vision' (functional), `TT-01` 'Languages' (technical), `TT-02` 'Git host' (technical).\n   - Its questions:\n     - `FT-01.1` 'What does the product do?': no option, position 1 of 1.\n     - `TT-01.1` 'Which languages will the project use?': options `python` 'Python' (recommended) and `typescript` 'TypeScript'; harness_key `languages`; position 1 of 2.\n     - `TT-02.1` 'Which Git host will the project use?': options `github` 'GitHub' (recommended), `gitlab` 'GitLab' and `bitbucket` 'Bitbucket'; harness_key `git.host`; position 2 of 2.",
    "wave": 6
  },
  {
    "id": "K22",
    "title": "The hscaffold interview command and its registration",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K21"
    ],
    "files": [
      "src/hscaffold/commands/interviews/__init__.py",
      "src/hscaffold/commands/interviews/interview.py",
      "src/hscaffold/commands/hscaffold.py"
    ],
    "brief": "Add `hscaffold interview [--tool <id>]`, item 2 of the interface, so that `tests/setup/commands` and `tests/commands` (K09) pass. Do three things:\n- create `InterviewCommand` in the new sub-folder `src/hscaffold/commands/interviews/`, because `src/hscaffold/commands/` already holds 5 of 5 Python files;\n- register the command in `HscaffoldCommand.application()`;\n- update that method's docstring, which lists the commands.\n\nThe command class holds no logic: no branch, loop, `try`, `with` or comprehension. It calls the `Interview` module and leaves with its exit code, as `DoctorCommand` does.\n\nThe names `hscaffold interview` and `--tool` are Proposed in [UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md) and kept as written. With no terminal it exits with code 2 and asks nothing: [REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md), criterion 7.\n\nRules:\n- Typer only in `commands/`;\n- no `sys.argv`;\n- the command-logic rule;\n- AGENT.md, its Harness-Scaffold section first.\n\nFor the layout, see [Repository layout](docs/specs/03-technical/repository-layout.md): `commands/` holds no logic. Items 1 and 3 of the interface are other tasks' and are given for context.\n\nInterface (the tests and the code meet on it): 1. `hscaffold.modules.setup.interviews.interview`: `class Interview`.\n   - Constants:\n     - `CONFIG_FILE: ClassVar[str] = 'harness.yaml'`\n     - `PROPOSED_BY: ClassVar[str] = 'scan'`\n     - `NO_CATALOGUE_VERSION: ClassVar[str] = 'none'`\n     - `NO_TOOL: ClassVar[str] = 'none'`\n     - `NON_INTERACTIVE: ClassVar[str] = 'The interview needs a person: run hscaffold interview in a terminal.'`\n     - `NO_CONFIG: ClassVar[str] = 'No harness.yaml: run hscaffold init, then hscaffold upgrade, to install the interview skill.'`\n     - `NO_CATALOGUE: ClassVar[str] = 'The question catalogue is not shipped yet, so the record lists no topic.'`\n     - `RECORD_KEPT: ClassVar[str] = '{path} already exists and is kept as it is.'`\n     - `RECORD_CREATED: ClassVar[str] = 'Created {path}.'`\n     - `SKILL_WRITTEN: ClassVar[str] = 'Wrote {path}.'`\n     - `NOTHING_FOUND: ClassVar[str] = 'The scan found nothing it recognises.'`\n     - `PROPOSAL: ClassVar[str] = '{key}: {value} (Proposed, from {source})'`\n     - `NEXT_STEP: ClassVar[str] = 'Next: start the interview skill in {tool}.'`\n   - `def __init__(self, roots: ScopeRoots, engine_version: str, tool: Optional[AiToolId] = None, source: Optional[QuestionSource] = None, today: Optional[date] = None, toolset: Optional[Toolset] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`. The defaults are `date.today()`, a new `Toolset()` and a new `TerminalConsole()`.\n   - `def interview(self) -> ExitCode` does, in order:\n     1. When `self.console.probe.is_interactive()` is False, it logs at ERROR and raises `SETerminalNonInteractiveError` (`hscaffold.terminal.exceptions`, `EXIT_CODE` USAGE) with `NON_INTERACTIVE`. Nothing is read or written.\n     2. `config` is `HarnessConfigFile().load(roots.project / CONFIG_FILE)` when that file exists, else None.\n     3. `ProposalScan(roots.project)` gives `findings()` and `holds_project()`, before anything is written.\n     4. With a config:\n        - an empty `config.ai_tools`, or a `tool` not among the `id`s of `config.ai_tools`, raises `SEInterviewToolMissing`, whose message names the values of `AiToolId`;\n        - otherwise `InterviewSkillInstall(roots, engine_version, toolset).install(config, tool)` runs, and one `SKILL_WRITTEN` line is printed per path.\n\n        Without a config, the `NO_CONFIG` line is printed and no skill is written.\n     5. The record is at `roots.project / InterviewRecordFile.RECORD_PATH` (`docs/INTERVIEW.md`).\n        - When it exists, the `RECORD_KEPT` line is printed and the file is untouched.\n        - Otherwise the record is built with `AnswerRecorder().begin(...)`:\n          - `project_name`: `config.project.name`, else `roots.project.name`;\n          - `catalogue_version`: `source.catalogue_version()`, else `NO_CATALOGUE_VERSION`;\n          - `ai_tool`: `tool.value`, else the first `config.ai_tools` id value, else `NO_TOOL`;\n          - `started`: `today`;\n          - `topics`: `source.topics()`, else `[]`.\n        - Each finding is then proposed on every source question with the same `harness_key`, with `propose(record, question, finding.value, PROPOSED_BY, finding.source, today)`.\n        - The record is written with `InterviewRecordFile().write`, and the `RECORD_CREATED` line is printed. Without a source, the `NO_CATALOGUE` line is printed too.\n     6. One `PROPOSAL` line is printed per finding. When `holds_project()` is True and there is no finding, the `NOTHING_FOUND` line is printed.\n     7. With a config, one `NEXT_STEP` line is printed per tool interviewed, with its id value.\n     8. It returns `ExitCode.SUCCESS`.\n\n     Lines are printed through `console.line` or `console.write`. Tests look for these texts as substrings of the output.\n\n   It relies on:\n   - `hscaffold.modules.setup.interviews.sources.interview_source.QuestionSource` (Protocol: `catalogue_version() -> str`, `topics() -> List[InterviewTopic]`, `questions(topic_id) -> List[InterviewQuestion]`);\n   - `hscaffold.modules.setup.interviews.answers.interview_answer_recorder.AnswerRecorder` (`begin`, `propose`);\n   - `hscaffold.modules.setup.interviews.records.interview_record_file.InterviewRecordFile` (`RECORD_PATH`, `write`);\n   - `hscaffold.modules.setup.interviews.proposals.interview_proposal_scan.ProposalScan` (`findings() -> List[ScanFinding]`, `holds_project() -> bool`);\n   - `hscaffold.modules.setup.interviews.skills.interview_skill_install.InterviewSkillInstall` (`install(config, tool) -> List[str]`);\n   - `hscaffold.modules.setup.interviews.exceptions.SEInterviewToolMissing` (`EXIT_CODE` USAGE);\n   - `hscaffold.config.harness_config_file.HarnessConfigFile` (`load(path) -> HarnessConfig`);\n   - `ScopeRoots` (`project`, `home`, `of(scope)`).\n2. `hscaffold.commands.interviews.interview`: `class InterviewCommand(LifecycleCommand)` (`hscaffold.commands.lifecycle.LifecycleCommand`, with `_roots()` and `_leave(ctx, code)`).\n   - Constants:\n     - `NAME: ClassVar[str] = 'interview'`\n     - `HELP: ClassVar[str] = 'Start the requirements interview: install its skill, create INTERVIEW.md and propose what the folder shows.'`\n     - `TOOL_HELP: ClassVar[str] = 'AI coding tool to interview with, one of the ai-tools of harness.yaml. Every one when omitted.'`\n   - `def __init__(self, version: Optional[PackageVersion] = None, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.\n   - `def callback(self) -> Callable[..., None]` returns `self.interview`.\n   - `def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option('--tool', help=InterviewCommand.TOOL_HELP)] = None) -> None` calls `Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).interview()`, then `self._leave(ctx, code)`. It holds no branch.\n   - `HscaffoldCommand.application()` (`src/hscaffold/commands/hscaffold.py`) registers it with `InterviewCommand(version=self.version).register(app)`, after doctor.\n   - `SETerminalNonInteractiveError` reaches `ErrorReport.guard`, which exits with code 2.\n3. The test helper `tests/setup/interviews/sample_source.py`, written by a sibling test task of the same wave: `class SampleQuestionSource`, which satisfies `QuestionSource`.\n   - `catalogue_version()` returns `'1'`.\n   - Its topics: `FT-01` 'Product vision' (functional), `TT-01` 'Languages' (technical), `TT-02` 'Git host' (technical).\n   - Its questions:\n     - `FT-01.1` 'What does the product do?': no option, position 1 of 1.\n     - `TT-01.1` 'Which languages will the project use?': options `python` 'Python' (recommended) and `typescript` 'TypeScript'; harness_key `languages`; position 1 of 2.\n     - `TT-02.1` 'Which Git host will the project use?': options `github` 'GitHub' (recommended), `gitlab` 'GitLab' and `bitbucket` 'Bitbucket'; harness_key `git.host`; position 2 of 2.",
    "done_when": "`uv run pytest tests/setup/commands tests/commands tests/lifecycle/commands -n 2` passes; `uv run ruff check src/hscaffold/commands`, `uv run ruff format --check` on the three files and `uv run mypy src` pass; `uv run pytest tests/conventions -n 2` passes.",
    "interface": "1. `hscaffold.modules.setup.interviews.interview`: `class Interview`.\n   - Constants:\n     - `CONFIG_FILE: ClassVar[str] = 'harness.yaml'`\n     - `PROPOSED_BY: ClassVar[str] = 'scan'`\n     - `NO_CATALOGUE_VERSION: ClassVar[str] = 'none'`\n     - `NO_TOOL: ClassVar[str] = 'none'`\n     - `NON_INTERACTIVE: ClassVar[str] = 'The interview needs a person: run hscaffold interview in a terminal.'`\n     - `NO_CONFIG: ClassVar[str] = 'No harness.yaml: run hscaffold init, then hscaffold upgrade, to install the interview skill.'`\n     - `NO_CATALOGUE: ClassVar[str] = 'The question catalogue is not shipped yet, so the record lists no topic.'`\n     - `RECORD_KEPT: ClassVar[str] = '{path} already exists and is kept as it is.'`\n     - `RECORD_CREATED: ClassVar[str] = 'Created {path}.'`\n     - `SKILL_WRITTEN: ClassVar[str] = 'Wrote {path}.'`\n     - `NOTHING_FOUND: ClassVar[str] = 'The scan found nothing it recognises.'`\n     - `PROPOSAL: ClassVar[str] = '{key}: {value} (Proposed, from {source})'`\n     - `NEXT_STEP: ClassVar[str] = 'Next: start the interview skill in {tool}.'`\n   - `def __init__(self, roots: ScopeRoots, engine_version: str, tool: Optional[AiToolId] = None, source: Optional[QuestionSource] = None, today: Optional[date] = None, toolset: Optional[Toolset] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None`. The defaults are `date.today()`, a new `Toolset()` and a new `TerminalConsole()`.\n   - `def interview(self) -> ExitCode` does, in order:\n     1. When `self.console.probe.is_interactive()` is False, it logs at ERROR and raises `SETerminalNonInteractiveError` (`hscaffold.terminal.exceptions`, `EXIT_CODE` USAGE) with `NON_INTERACTIVE`. Nothing is read or written.\n     2. `config` is `HarnessConfigFile().load(roots.project / CONFIG_FILE)` when that file exists, else None.\n     3. `ProposalScan(roots.project)` gives `findings()` and `holds_project()`, before anything is written.\n     4. With a config:\n        - an empty `config.ai_tools`, or a `tool` not among the `id`s of `config.ai_tools`, raises `SEInterviewToolMissing`, whose message names the values of `AiToolId`;\n        - otherwise `InterviewSkillInstall(roots, engine_version, toolset).install(config, tool)` runs, and one `SKILL_WRITTEN` line is printed per path.\n\n        Without a config, the `NO_CONFIG` line is printed and no skill is written.\n     5. The record is at `roots.project / InterviewRecordFile.RECORD_PATH` (`docs/INTERVIEW.md`).\n        - When it exists, the `RECORD_KEPT` line is printed and the file is untouched.\n        - Otherwise the record is built with `AnswerRecorder().begin(...)`:\n          - `project_name`: `config.project.name`, else `roots.project.name`;\n          - `catalogue_version`: `source.catalogue_version()`, else `NO_CATALOGUE_VERSION`;\n          - `ai_tool`: `tool.value`, else the first `config.ai_tools` id value, else `NO_TOOL`;\n          - `started`: `today`;\n          - `topics`: `source.topics()`, else `[]`.\n        - Each finding is then proposed on every source question with the same `harness_key`, with `propose(record, question, finding.value, PROPOSED_BY, finding.source, today)`.\n        - The record is written with `InterviewRecordFile().write`, and the `RECORD_CREATED` line is printed. Without a source, the `NO_CATALOGUE` line is printed too.\n     6. One `PROPOSAL` line is printed per finding. When `holds_project()` is True and there is no finding, the `NOTHING_FOUND` line is printed.\n     7. With a config, one `NEXT_STEP` line is printed per tool interviewed, with its id value.\n     8. It returns `ExitCode.SUCCESS`.\n\n     Lines are printed through `console.line` or `console.write`. Tests look for these texts as substrings of the output.\n\n   It relies on:\n   - `hscaffold.modules.setup.interviews.sources.interview_source.QuestionSource` (Protocol: `catalogue_version() -> str`, `topics() -> List[InterviewTopic]`, `questions(topic_id) -> List[InterviewQuestion]`);\n   - `hscaffold.modules.setup.interviews.answers.interview_answer_recorder.AnswerRecorder` (`begin`, `propose`);\n   - `hscaffold.modules.setup.interviews.records.interview_record_file.InterviewRecordFile` (`RECORD_PATH`, `write`);\n   - `hscaffold.modules.setup.interviews.proposals.interview_proposal_scan.ProposalScan` (`findings() -> List[ScanFinding]`, `holds_project() -> bool`);\n   - `hscaffold.modules.setup.interviews.skills.interview_skill_install.InterviewSkillInstall` (`install(config, tool) -> List[str]`);\n   - `hscaffold.modules.setup.interviews.exceptions.SEInterviewToolMissing` (`EXIT_CODE` USAGE);\n   - `hscaffold.config.harness_config_file.HarnessConfigFile` (`load(path) -> HarnessConfig`);\n   - `ScopeRoots` (`project`, `home`, `of(scope)`).\n2. `hscaffold.commands.interviews.interview`: `class InterviewCommand(LifecycleCommand)` (`hscaffold.commands.lifecycle.LifecycleCommand`, with `_roots()` and `_leave(ctx, code)`).\n   - Constants:\n     - `NAME: ClassVar[str] = 'interview'`\n     - `HELP: ClassVar[str] = 'Start the requirements interview: install its skill, create INTERVIEW.md and propose what the folder shows.'`\n     - `TOOL_HELP: ClassVar[str] = 'AI coding tool to interview with, one of the ai-tools of harness.yaml. Every one when omitted.'`\n   - `def __init__(self, version: Optional[PackageVersion] = None, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None`.\n   - `def callback(self) -> Callable[..., None]` returns `self.interview`.\n   - `def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option('--tool', help=InterviewCommand.TOOL_HELP)] = None) -> None` calls `Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).interview()`, then `self._leave(ctx, code)`. It holds no branch.\n   - `HscaffoldCommand.application()` (`src/hscaffold/commands/hscaffold.py`) registers it with `InterviewCommand(version=self.version).register(app)`, after doctor.\n   - `SETerminalNonInteractiveError` reaches `ErrorReport.guard`, which exits with code 2.\n3. The test helper `tests/setup/interviews/sample_source.py`, written by a sibling test task of the same wave: `class SampleQuestionSource`, which satisfies `QuestionSource`.\n   - `catalogue_version()` returns `'1'`.\n   - Its topics: `FT-01` 'Product vision' (functional), `TT-01` 'Languages' (technical), `TT-02` 'Git host' (technical).\n   - Its questions:\n     - `FT-01.1` 'What does the product do?': no option, position 1 of 1.\n     - `TT-01.1` 'Which languages will the project use?': options `python` 'Python' (recommended) and `typescript` 'TypeScript'; harness_key `languages`; position 1 of 2.\n     - `TT-02.1` 'Which Git host will the project use?': options `github` 'GitHub' (recommended), `gitlab` 'GitLab' and `bitbucket` 'Bitbucket'; harness_key `git.host`; position 2 of 2.",
    "wave": 7
  },
  {
    "id": "K24",
    "title": "READMEs of the setup module, the commands, the interview models and the contract tests",
    "agent": "doc-writer",
    "depends_on": [
      "K07",
      "K10",
      "K11",
      "K16",
      "K17",
      "K18",
      "K19",
      "K20",
      "K21",
      "K22",
      "K25"
    ],
    "files": [
      "src/hscaffold/modules/setup/README.md",
      "src/hscaffold/modules/setup/.graphify/",
      "src/hscaffold/commands/README.md",
      "src/hscaffold/commands/.graphify/",
      "src/hscaffold/models/interviews/README.md",
      "src/hscaffold/models/interviews/.graphify/",
      "tests/contracts/README.md",
      "tests/contracts/.graphify/",
      "src/hscaffold/modules/lifecycle/README.md",
      "src/hscaffold/modules/lifecycle/.graphify/"
    ],
    "brief": "Write or update four READMEs, with the shape of the `readme` skill (`.claude/skills/readme/`, TKT-29): the root README's header, the sections in order, prose on how the folder works, a Mermaid diagram and a fresh graph (`python3 .claude/scripts/docs/readmes.py graph --folder <folder>`).\n- `src/hscaffold/modules/setup/README.md`: the interview of `interviews/`:\n  - the flow of `hscaffold interview`;\n  - the read-only proposal scan;\n  - the skill install;\n  - the answer recorder;\n  - `docs/INTERVIEW.md` and its sections;\n  - the plain question screen;\n  - the `QuestionSource` that T2.10's catalogue will fill;\n  - a Mermaid flowchart of the start.\n- `src/hscaffold/commands/README.md`: the `interview` command, in `commands/interviews/`.\n- `src/hscaffold/models/interviews/README.md`, new: the answer, topic, record, question, option, finding and marker models, their states and their rules.\n- `tests/contracts/README.md`: the new `interview_skills` contract.\n\nLink the specifications by their IDs:\n- [UC-F11-01](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)\n- [UC-F11-02](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md)\n- [UC-F11-03](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)\n- [UC-F11-07](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md)\n- [BR-F11-01](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)\n- [BR-F11-03](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)\n- [BR-F11-04](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)\n- [E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)\n- [E-F11-04](docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md)\n- [S-F11-01](docs/specs/02-functional/f11-requirements-interview/screens/s-f11-01-interview-question.md)\n- [D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md)\n\nDescribe the code as it is. Do not touch the container READMEs (`src/hscaffold/README.md`, `src/hscaffold/models/README.md`, `src/hscaffold/modules/README.md`): `ticket_tree.py integrate` redraws them. If `readmes.py check` names another folder of this ticket, report it in `blocked_by`. Use plain British English, no em dash.\n\nAlso `src/hscaffold/modules/lifecycle/README.md` and its graph: the run changed `src/hscaffold/modules/lifecycle/upgrades/upgrade_scope_render.py` (K07's blocker), so its README says what changed there and its graph is drawn again (TKT-29).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/modules/setup`, `--folder src/hscaffold/commands`, `--folder src/hscaffold/models/interviews` and `--folder tests/contracts` each print nothing.",
    "interface": "",
    "wave": 8
  },
  {
    "id": "K25",
    "title": "Entity-folder names for the interview: QuestionOption and the interview tests renamed",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K04",
      "K05",
      "K06",
      "K07",
      "K16"
    ],
    "files": [
      "src/hscaffold/models/interviews/questions/options/option.py",
      "src/hscaffold/models/interviews/questions/options/question_option.py",
      "src/hscaffold/models/interviews/questions/question.py",
      "tests/conventions/helpers.py",
      "tests/models/interviews/questions/test_question.py",
      "tests/models/interviews/questions/options/test_option.py",
      "tests/models/interviews/questions/options/test_question_option.py",
      "tests/setup/interviews/sample_source.py",
      "tests/setup/interviews/answers/test_answer_recorder.py",
      "tests/setup/interviews/answers/test_interview_answer_recorder.py",
      "tests/setup/interviews/records/test_record_file.py",
      "tests/setup/interviews/records/test_interview_record_file.py",
      "tests/setup/interviews/questions/test_question_screen.py",
      "tests/setup/interviews/questions/test_interview_question_screen.py",
      "tests/setup/interviews/proposals/test_proposal_scan.py",
      "tests/setup/interviews/proposals/test_interview_proposal_scan.py",
      "tests/setup/interviews/skills/test_skill_install.py",
      "tests/setup/interviews/skills/test_interview_skill_install.py"
    ],
    "brief": "Bring the files of the interview to the entity-folder rule (D580, AGENT.md \"One folder per entity\"), as `models/managed/manifests/entries/manifest_entry.py` does: a file in a part folder of an entity starts with the entity's name. The person chose renaming over exempting the folders (plan change after the stop of wave 3).\n\n1. `git mv` `src/hscaffold/models/interviews/questions/options/option.py` to `question_option.py` in the same folder, and change the import in `src/hscaffold/models/interviews/questions/question.py`. The class and its docstring do not change.\n2. Remove the line `\"src/hscaffold/models/interviews/questions/options\": ...` that K16 added to `NO_ENTITY_FOLDERS` in `tests/conventions/helpers.py`, and nothing else of that file.\n3. `git mv` each test module to its new name and change its imports, and the imports of `tests/models/interviews/questions/test_question.py` and `tests/setup/interviews/sample_source.py`: test_option.py to test_question_option.py, test_answer_recorder.py to test_interview_answer_recorder.py, test_record_file.py to test_interview_record_file.py, test_question_screen.py to test_interview_question_screen.py, test_proposal_scan.py to test_interview_proposal_scan.py, test_skill_install.py to test_interview_skill_install.py. Change no assertion: the tests of modules K17 to K20 have not been built yet still fail on their import, as tests written first do.\n\nInterface written in full:\n`QuestionOption` moves, unchanged, to `hscaffold.models.interviews.questions.options.question_option`; `hscaffold.models.interviews.questions.options.option` no longer exists. The test modules of the interview are named after their entity: `tests/models/interviews/questions/options/test_question_option.py`, `tests/setup/interviews/answers/test_interview_answer_recorder.py`, `tests/setup/interviews/records/test_interview_record_file.py`, `tests/setup/interviews/questions/test_interview_question_screen.py`, `tests/setup/interviews/proposals/test_interview_proposal_scan.py` and `tests/setup/interviews/skills/test_interview_skill_install.py`, and they import `hscaffold.modules.setup.interviews.answers.interview_answer_recorder.AnswerRecorder`, `hscaffold.modules.setup.interviews.records.interview_record_file.InterviewRecordFile`, `hscaffold.modules.setup.interviews.questions.interview_question_screen.QuestionScreen`, `hscaffold.modules.setup.interviews.proposals.interview_proposal_scan.ProposalScan` and `hscaffold.modules.setup.interviews.skills.interview_skill_install.InterviewSkillInstall`. `NO_ENTITY_FOLDERS` of `tests/conventions/helpers.py` holds only `src/hscaffold/runnables/factories` again.",
    "done_when": "`uv run pytest tests/models/interviews tests/conventions -n 2` passes; `grep -rn 'options\\.option\\b' src tests` prints nothing; NO_ENTITY_FOLDERS is as on develop.",
    "interface": "`QuestionOption` moves, unchanged, to `hscaffold.models.interviews.questions.options.question_option`; `hscaffold.models.interviews.questions.options.option` no longer exists. The test modules of the interview are named after their entity: `tests/models/interviews/questions/options/test_question_option.py`, `tests/setup/interviews/answers/test_interview_answer_recorder.py`, `tests/setup/interviews/records/test_interview_record_file.py`, `tests/setup/interviews/questions/test_interview_question_screen.py`, `tests/setup/interviews/proposals/test_interview_proposal_scan.py` and `tests/setup/interviews/skills/test_interview_skill_install.py`, and they import `hscaffold.modules.setup.interviews.answers.interview_answer_recorder.AnswerRecorder`, `hscaffold.modules.setup.interviews.records.interview_record_file.InterviewRecordFile`, `hscaffold.modules.setup.interviews.questions.interview_question_screen.QuestionScreen`, `hscaffold.modules.setup.interviews.proposals.interview_proposal_scan.ProposalScan` and `hscaffold.modules.setup.interviews.skills.interview_skill_install.InterviewSkillInstall`. `NO_ENTITY_FOLDERS` of `tests/conventions/helpers.py` holds only `src/hscaffold/runnables/factories` again.",
    "wave": 4
  }
]
```

</details>
