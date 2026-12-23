# 🎫 T2.12 plan

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📏 BR-F11-01](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)
- [📝 UC-F11-05](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)
- [🖥️ S-F11-02](../../specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md)
- [📝 UC-F11-04](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)
- [📝 UC-F11-06](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)
- [🔀 FL-F11-02](../../specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md)
- [📏 BR-F11-07](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)
- [📝 UC-F11-07 Interview the team of an existing project](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md)
- [🗃️ E-F11-01 Interview record](../../specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)
- [🗃️ E-F11-03 Topic](../../specs/02-functional/f11-requirements-interview/data/e-f11-03-topic.md)
- [🗃️ E-F11-04 Answer](../../specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md)
- [🗃️ E-F1-01 Harness configuration (`harness.yaml`)](../../specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)
- [📌 REQ-T01-02 `harness.yaml` validated with clear errors](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [📌 REQ-T09-06 Errors that say what to do](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T2.12 has 25 tasks. Ten test-writer tasks come first, all in wave 1. Ten implementer tasks follow, each one class or entity, and five doc-writer tasks update the READMEs that are not containers.

- **Models (K11):** each interview answer gets a `history` of earlier answers. The record gets `confirmed-by` and `confirmed-on` (E-F11-01, E-F11-04), plus `unsettled_topics` and `is_confirmable`.
- **harness.yaml (K12):** `HarnessConfigFile.write_keys` writes dotted keys to `harness.yaml` after validation. It writes atomically, only when a value changes, refuses credentials, and refuses a bad value with exit 2 (REQ-T09-06).
- **Interview record file (K13):** `InterviewRecordFile.read` reads `docs/INTERVIEW.md` and refuses a missing file, Git conflict markers, or a file that does not parse, naming the line. The file also shows the confirmation, and the new interview errors are added.
- **Carrying answers into harness.yaml (K14):** `InterviewKeyCarrier` writes the answers that have a key into `harness.yaml` and lists every key where the file and the record disagree (FL-F11-02, BR-F11-07).
- **The check and the coverage screen (K15):** `InterviewReport` and `InterviewReportScreen` implement `--report` and screen S-F11-02. The check exits 1 and names the topics with no state. It says when a record is not confirmed.
- **Resume, revisit, review (K16 to K18):**
  - `InterviewResume` resumes an interview at its next question and never rewrites the record (UC-F11-04).
  - `InterviewRevisit` changes an answer and moves the old one to its history, and puts the record back in review (UC-F11-06).
  - `InterviewReview` asks the person to confirm and records their name and the date (UC-F11-05).
- **Dispatch and command (K19, K20):** `Interview.dispatch` and the command add `--report`, `--resume`, `--review` and `--topic`. The command still holds no logic.
- **End-to-end tests (K10):** one file covers the six acceptance criteria, including a scripted interview after which `hscaffold init` asks none of the answered keys.

Each test-writer task and its implementer task carry the same interface text, written in full. No file is shared within a wave. No open ticket holds any of these files. New code goes into new sub-folders of `modules/setup/interviews/` (`keys`, `reports`, `reports/screens`, `resumes`, `revisits`, `reviews`), and the full `src/hscaffold/commands` folder gets no new file. No front end changes, so there is no Playwright task: the states of screen S-F11-02, a terminal screen, are tested with pytest in K05.

## 🧐 Assumptions

- TICKET.md and PROGRESS.md already existed and were complete; kept unchanged.
- The roadmap row names no screen page; S-F11-02 is the only F11 screen it mentions. S-F11-01 belongs to T2.11.
- The names `hscaffold interview --review`, `--resume` and `--topic` are Proposed in the use cases and are not fixed beyond the roadmap row.
- UC-F11-07 is taken from the phase table, which lists T2.12 for it with T2.11.
- The reliability page is Proposed; the ticket keeps its measures only for the writes of the record and of `harness.yaml`.
- The specifications give no exit code for an unconfirmed record, so none is fixed.
- The ticket's areas do not include `src/hscaffold/models/`, but the answer history (E-F11-04) and the record's confirmation fields `confirmed-by` and `confirmed-on` (E-F11-01) can only live in the interview models. So K11 changes `src/hscaffold/models/interviews/`, and K21 updates its README. No other ticket is open on those files.
- "The check" in the acceptance criteria is `hscaffold interview --report` (S-F11-02). It exits 1 when the record cannot be confirmed: a topic pending, in progress or to review, or a proposal left. Otherwise it exits 0. A complete record that is not confirmed exits 0 and prints "The record is not confirmed: nothing is generated from it.", since the specifications give no exit code for that case.
- The option names `--report`, `--resume`, `--review` and `--topic <id>` are the Proposed names of UC-F11-04, UC-F11-05, UC-F11-06 and S-F11-02. They cannot be combined: two at once raise SEInterviewOptionsConflict (exit 2). `--report` runs without a terminal; the others need one, as `hscaffold interview` does.
- The engine writes the technical answers into `harness.yaml` when the interview is resumed or a topic is revisited, never during `--report`. The review only compares the record with the file. Only keys of the sections the wizard reads (WizardAnswers.INTERVIEW_KEYS) are carried. `ai-tools` is left out because an answer gives no scope. Keys such as `gui`, `board` or `qa` stay in the record only, because HarnessConfig would refuse them.
- When `harness.yaml` and the record disagree on a key, the engine lists the key and overwrites nothing (UC-F11-04 6b, UC-F11-05 step 7). The review refuses to confirm until the person changes the file or revisits the topic. Choosing interactively which value stands is left out. A revisit overwrites the key it changed.
- An invalid value for a key writes nothing to either file: SEHarnessFileKeyInvalid, exit 2, naming the field, the value and the expected values (REQ-T09-06, UC-F11-06 AC4).
- A resume never writes `INTERVIEW.md`. Writing the resume date and a "Paused on" line into the header is Proposed in UC-F11-04 and is left out, so the earlier answers stay byte for byte the same. Adding new catalogue topics as `pending` and keeping removed ones as `retired` (6a) are also left out: TopicState has no `retired` state.
- A revisit does not set dependent topics to `to-review`: the catalogue of T2.10 has no `depends-on` field. Topics that a condition gates are not changed either. The revisit clears `confirmed-by` and `confirmed-on` and sets the record to `in-review`. `--topic <id>` shows the topic and points to the interview skill, which asks the questions; `InterviewRevisit.save` writes the new answer.
- The review does not go through each proposal and open topic one by one: proposals are settled in the skill's session, as T2.11 built it. The review refuses while proposals or unsettled topics remain, then asks for a yes and the confirming person's name in the terminal.
- The record stays at `docs/INTERVIEW.md` (InterviewRecordFile.RECORD_PATH). `specs.interview.record` is a Proposed key that HarnessConfig does not hold.
- The coverage report prints no `c r t q` keys line: its actions are command options. Its counts and lines follow the S-F11-02 mock-up as pinned in K05 and K15. The record's `Done on` line is left out because nothing is generated yet (T5.13).
- S-F11-02 is a terminal screen and the ticket changes no front end, so there is no Playwright test. Its states (Loading, Empty, Partial, Complete, Confirmed, Error, plus the narrow and plain layouts) are tested with pytest in K05.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | 8 of 10 |
| 2 | [K11](#k11), [K12](#k12) | 2 of 2 |
| 3 | [K13](#k13), [K21](#k21), [K22](#k22) | 3 of 3 |
| 4 | [K14](#k14), [K15](#k15) | 2 of 2 |
| 5 | [K16](#k16), [K17](#k17), [K18](#k18) | 3 of 3 |
| 6 | [K19](#k19) | 1 of 1 |
| 7 | [K20](#k20), [K23](#k23) | 2 of 2 |
| 8 | [K24](#k24), [K25](#k25) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the answer history and the record confirmation in the interview models | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K02](#k02) Tests of writing interview keys to harness.yaml | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K03](#k03) Tests of reading the interview record and of the new interview errors | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K04](#k04) Tests of carrying the technical answers into harness.yaml | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K05](#k05) Tests of the interview check and of the coverage report screen S-F11-02 | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K06](#k06) Tests of resuming a paused interview | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K07](#k07) Tests of revisiting a topic after a change | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K08](#k08) Tests of reviewing and confirming the interview record | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K09](#k09) Tests of the interview modes and of the hscaffold interview options | 🧪 test-writer | none | [K19](#k19), [K20](#k20) |
| 1 | [K10](#k10) End-to-end tests of the interview check, resume, revisit and keys carried into hscaffold init | 🧪 test-writer | none | [K19](#k19), [K20](#k20), [K25](#k25) |
| 2 | [K11](#k11) Answer history and record confirmation in the interview models | 🐍 implementer | [K01](#k01) | [K13](#k13), [K21](#k21), [K15](#k15) |
| 2 | [K12](#k12) Write validated interview keys to harness.yaml | 🐍 implementer | [K02](#k02) | [K22](#k22), [K14](#k14) |
| 3 | [K13](#k13) Read the interview record, show its confirmation, and the new interview errors | 🐍 implementer | [K03](#k03), [K11](#k11) | [K14](#k14), [K15](#k15), [K23](#k23) |
| 3 | [K21](#k21) README of the interview models | 📝 doc-writer | [K11](#k11) | none |
| 3 | [K22](#k22) README of the configuration package | 📝 doc-writer | [K12](#k12) | none |
| 4 | [K14](#k14) Carry the technical answers of the record into harness.yaml | 🐍 implementer | [K04](#k04), [K12](#k12), [K13](#k13) | [K16](#k16), [K17](#k17), [K18](#k18), [K23](#k23) |
| 4 | [K15](#k15) The interview check and the coverage report screen S-F11-02 | 🐍 implementer | [K05](#k05), [K11](#k11), [K13](#k13) | [K16](#k16), [K18](#k18), [K19](#k19), [K23](#k23) |
| 5 | [K16](#k16) Resume a paused interview at its next question | 🐍 implementer | [K06](#k06), [K14](#k14), [K15](#k15) | [K19](#k19), [K23](#k23) |
| 5 | [K17](#k17) Revisit a topic: new answer, old one kept in its history, record back in review | 🐍 implementer | [K07](#k07), [K14](#k14) | [K19](#k19), [K23](#k23) |
| 5 | [K18](#k18) Review and confirm the interview record | 🐍 implementer | [K08](#k08), [K14](#k14), [K15](#k15) | [K19](#k19), [K23](#k23) |
| 6 | [K19](#k19) Dispatch the interview modes in the interview module | 🐍 implementer | [K09](#k09), [K10](#k10), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18) | [K20](#k20), [K23](#k23) |
| 7 | [K20](#k20) The --report, --resume, --review and --topic options of hscaffold interview | 🐍 implementer | [K09](#k09), [K10](#k10), [K19](#k19) | [K24](#k24), [K25](#k25) |
| 7 | [K23](#k23) README of the setup module: check, report, resume, revisit, review and keys | 📝 doc-writer | [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19) | none |
| 8 | [K24](#k24) README of the commands: the new options of hscaffold interview | 📝 doc-writer | [K20](#k20) | none |
| 8 | [K25](#k25) README of the end-to-end tests: the interview flow | 📝 doc-writer | [K10](#k10), [K20](#k20) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the answer history and the record confirmation in the interview models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of writing interview keys to harness.yaml"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of reading the interview record and of the new interview errors"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of carrying the technical answers into harness.yaml"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the interview check and of the coverage report screen S-F11-02"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of resuming a paused interview"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of revisiting a topic after a change"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of reviewing and confirming the interview record"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of the interview modes and of the hscaffold interview options"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>End-to-end tests of the interview check, resume, revisit and keys carried into hscaffold init"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Answer history and record confirmation in the interview models"]:::implementer
    K12["K12 · 🐍 implementer<br/>Write validated interview keys to harness.yaml"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K13["K13 · 🐍 implementer<br/>Read the interview record, show its confirmation, and the new interview errors"]:::implementer
    K21["K21 · 📝 doc-writer<br/>README of the interview models"]:::doc_writer
    K22["K22 · 📝 doc-writer<br/>README of the configuration package"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Carry the technical answers of the record into harness.yaml"]:::implementer
    K15["K15 · 🐍 implementer<br/>The interview check and the coverage report screen S-F11-02"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K16["K16 · 🐍 implementer<br/>Resume a paused interview at its next question"]:::implementer
    K17["K17 · 🐍 implementer<br/>Revisit a topic: new answer, old one kept in its history, record back in review"]:::implementer
    K18["K18 · 🐍 implementer<br/>Review and confirm the interview record"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K19["K19 · 🐍 implementer<br/>Dispatch the interview modes in the interview module"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K20["K20 · 🐍 implementer<br/>The --report, --resume, --review and --topic options of hscaffold interview"]:::implementer
    K23["K23 · 📝 doc-writer<br/>README of the setup module: check, report, resume, revisit, review and keys"]:::doc_writer
  end
  subgraph W8["Wave 8"]
    direction TB
    K24["K24 · 📝 doc-writer<br/>README of the commands: the new options of hscaffold interview"]:::doc_writer
    K25["K25 · 📝 doc-writer<br/>README of the end-to-end tests: the interview flow"]:::doc_writer
  end
  K01 --> K11
  K02 --> K12
  K03 --> K13
  K11 --> K13
  K11 --> K21
  K12 --> K22
  K04 --> K14
  K12 --> K14
  K13 --> K14
  K05 --> K15
  K11 --> K15
  K13 --> K15
  K06 --> K16
  K14 --> K16
  K15 --> K16
  K07 --> K17
  K14 --> K17
  K08 --> K18
  K14 --> K18
  K15 --> K18
  K09 --> K19
  K10 --> K19
  K15 --> K19
  K16 --> K19
  K17 --> K19
  K18 --> K19
  K09 --> K20
  K10 --> K20
  K19 --> K20
  K13 --> K23
  K14 --> K23
  K15 --> K23
  K16 --> K23
  K17 --> K23
  K18 --> K23
  K19 --> K23
  K20 --> K24
  K10 --> K25
  K20 --> K25
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the answer history and the record confirmation in the interview models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/models/interviews/answers/test_answer.py`
- `tests/models/interviews/records/test_record.py`

**Done when:** `uv run ruff check tests/models/interviews` passes. `uv run pytest tests/models/interviews -n 2` fails only on the names of the interface that do not exist yet (ImportError or AttributeError), never on a syntax or fixture error.

**Brief:**

Write the tests, before the code, of the model changes that the resume, the revisit and the confirmation need. Extend the existing `TestInterviewAnswer` and `TestInterviewRecord` classes in their files; keep the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`) and extend them for the new fields.

Test:
- the `history` of an answer: its default is an empty list, `None` becomes `[]`, a non-list is refused with `SEInterviewAnswerInvalidHistory`, an entry with another id or with its own history is refused, and a round trip through `model_dump(mode="json", by_alias=True)` keeps it;
- `confirmed-by` and `confirmed-on` of the record: their kebab-case keys, a blank name refused, a datetime or a bad ISO string refused, and the rule that a `confirmed` record has both and any other status has neither (`SEInterviewRecordInvalidConfirmation`);
- `unsettled_topics` returns the `pending`, `in-progress` and `to-review` topics in record order;
- `is_confirmable` is False with no topic, with an unsettled topic or with a proposal, and True when every topic is answered, open or not applicable with its reason (BR-F11-01).

Applies to:
- E-F11-01 Interview record: docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md
- E-F11-03 Topic: docs/specs/02-functional/f11-requirements-interview/data/e-f11-03-topic.md
- E-F11-04 Answer: docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md
- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md
- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md

Use `pytest.raises` with the specific exception. Use no mock and add no `__init__.py`, following the Tests section of AGENT.md.

Interface (the tests and the code meet on it): Module hscaffold.models.interviews.answers.answer: class InterviewAnswer(BaseModel). The existing fields stay unchanged (id, question, answer, option, state, given_by, proposed_by, source, on, harness_key, reason; frozen, extra forbidden, kebab-case aliases). It gains:
- history: List[InterviewAnswer] = Field(default=[], description="The earlier answers of this question, oldest first."), dumped under the key "history".
- @field_validator("history", mode="before") def validate_history(cls, value: JsonValue) -> JsonValue: None becomes []; a value that is not a list raises SEInterviewAnswerInvalidHistory.
- @model_validator(mode="after") def validate_history_entries(self) -> InterviewAnswer: every history entry has the same id as the answer and an empty history of its own, else SEInterviewAnswerInvalidHistory.

Package hscaffold.models.interviews.answers.exceptions (re-exports, sorted __all__) adds SEInterviewAnswerInvalidHistory(SEInvalidInterviewAnswerException), defined in interview_answer_exceptions.py.

Module hscaffold.models.interviews.records.record: class InterviewRecord(BaseModel). The existing fields and properties stay unchanged (project_name, status, catalogue_version, started, ai_tool, topics, decisions, proposals, open_topics, not_applicable_topics, topic()). It gains:
- confirmed_by: Optional[str] = Field(default=None, description="The person who confirmed the record."), alias "confirmed-by".
- confirmed_on: Optional[date] = Field(default=None, description="The date the record was confirmed."), alias "confirmed-on".
- @field_validator("confirmed_by", mode="before") def validate_confirmed_by(cls, value: JsonValue) -> Optional[str]: None stays None; otherwise a non-empty string, stripped, else SEInterviewRecordInvalidConfirmedBy.
- @field_validator("confirmed_on", mode="before") def validate_confirmed_on(cls, value: JsonValue) -> Optional[date]: None stays None; a date that is not a datetime, or an ISO 8601 date string; anything else raises SEInterviewRecordInvalidConfirmedOn.
- @model_validator(mode="after") def validate_confirmation(self) -> InterviewRecord: status RecordStatus.CONFIRMED needs both confirmed_by and confirmed_on; any other status needs both None; else SEInterviewRecordInvalidConfirmation.
- @property def unsettled_topics(self) -> List[InterviewTopic]: the topics whose state is TopicState.PENDING, IN_PROGRESS or TO_REVIEW, in record order.
- @property def is_confirmable(self) -> bool: True when the record has at least one topic, no unsettled topic and no proposal (self.proposals empty).

Package hscaffold.models.interviews.records.exceptions (re-exports, sorted __all__) adds SEInterviewRecordInvalidConfirmation, SEInterviewRecordInvalidConfirmedBy and SEInterviewRecordInvalidConfirmedOn, each a subclass of SEInvalidInterviewRecordException, defined in interview_record_exceptions.py.

### <a id="k02"></a>K02: Tests of writing interview keys to harness.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/config/test_harness_config_file.py`

**Done when:** `uv run ruff check tests/config` passes. `uv run pytest tests/config/test_harness_config_file.py -n 2` fails only on the names of the interface that do not exist yet; the existing tests still pass.

**Brief:**

Write the tests, before the code, of `HarnessConfigFile.write_keys`. It writes the technical answers that have a `harness.yaml` key into the file after validating them, so that the wizard does not ask them again. Add them to the existing `TestHarnessConfigFile` class in tests/config/test_harness_config_file.py, without changing its existing tests.

Test, in `tmp_path`:
- a missing file is created with only the keys given (`git.host: gitlab` gives `git: {host: gitlab}`, `languages: [python]`);
- an existing file keeps its other keys and their order;
- a dotted key merges into an existing mapping;
- a second call with the same values returns False and leaves the file byte for byte the same (REQ-T01-03);
- an invalid value (`git.host: nowhere`) raises `SEHarnessFileKeyInvalid`, whose cause names the key and the value, whose `EXIT_CODE` is `ExitCode.USAGE`, and nothing is written;
- a top-level key that `HarnessConfig` does not have (`gui`) is refused;
- a credential key is refused with `SEHarnessConfigCredential` and nothing is written;
- a file that is not a mapping is refused;
- the text uses UTF-8 and LF line ends.

Applies to:
- FL-F11-02: docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md
- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md
- E-F1-01: docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md
- REQ-T01-02: docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md
- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md
- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md
- the reliability measures: docs/specs/05-non-functional/reliability-and-repeatability.md

Interface (the tests and the code meet on it): Module hscaffold.config.harness_config_file: class HarnessConfigFile. load, read_data, validate, dump and write are unchanged. It gains:
- def write_keys(self, values: Mapping[str, JsonValue], path: Path) -> bool
  - values maps dotted keys of harness.yaml ("git.host", "languages", "project.name") to their values.
  - Reads the file with read_data when it exists; otherwise, or for an empty file, starts from an empty mapping. A file that holds no mapping raises SEHarnessFileKeyInvalid.
  - Sets each dotted key and creates the mappings on its path. Existing keys keep their order; new top-level keys are appended in the order given. A path through a value that is not a mapping raises SEHarnessFileKeyInvalid.
  - Refuses a credential key anywhere in the result with SEHarnessConfigCredential (hscaffold.models.config.harness_config.exceptions). Its value is never logged.
  - Validates each top-level section it changed against the field of HarnessConfig whose alias is that key (project, languages, git, project-management, ai-tools, modules). A top-level key that is not a HarnessConfig field, or a value the field's model refuses, raises SEHarnessFileKeyInvalid. Its cause reads "Invalid &lt;dotted key>: &lt;value!r>." and its action says what is expected.
  - Writes atomically, as write does: UTF-8, LF line ends, yaml.safe_dump with allow_unicode=True, default_flow_style=False, sort_keys=False, width=4096. It writes only when the data changed and returns True when the file was written. It returns False when the file already held every value, and the file is then left byte for byte the same.
  - On any refusal nothing is written. SEHarnessFileUnwritable is raised as write raises it; SEHarnessFileUnparsable and SEHarnessFileUnreadable come from read_data.

Package hscaffold.config.exceptions (re-exports, sorted __all__) adds SEHarnessFileKeyInvalid(SEHarnessFileError), defined in harness_file_errors.py, with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (exit 2, REQ-T09-06).

### <a id="k03"></a>K03: Tests of reading the interview record and of the new interview errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/setup/interviews/records/test_interview_record_file.py`
- `tests/setup/interviews/exceptions/test_interview_errors.py`

**Done when:** `uv run ruff check tests/setup/interviews` passes. `uv run pytest tests/setup/interviews/records tests/setup/interviews/exceptions -n 2` fails only on the names of the interface that do not exist yet; the existing tests still pass.

**Brief:**

Write the tests, before the code, of `InterviewRecordFile.read` and of the record's new header lines. Extend the existing `TestInterviewRecordFile` without changing what its existing tests assert: a record with no history and no confirmation is still written byte for byte as before. Also extend the existing test class of tests/setup/interviews/exceptions/test_interview_errors.py for the six new errors: each subclasses `SEInterviewError`, has its `EXIT_CODE`, and is re-exported by the package.

Test `read`:
- it returns a record equal to the one written, including history and confirmation;
- a missing file raises `SEInterviewRecordMissing`;
- Git conflict markers raise `SEInterviewRecordConflicted`, whose cause names the line;
- a file with no machine-readable block, broken YAML, or data the model refuses raises `SEInterviewRecordUnparsable`, whose cause names the file and the line;
- `read` never changes the file.

Test `to_text`:
- a confirmed record shows `- confirmed-by:` and `- confirmed-on:` in its header and `CONFIRMED_NEXT_STEP` under `## Next step`;
- an answer with no history has no `history` key in the block.

Build records with the existing `AnswerRecorder` and `tests/setup/interviews/sample_source.py`.

Applies to:
- E-F11-01: docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md
- E-F11-04: docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md
- UC-F11-04 (error flows 3): docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md
- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md
- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md

Interface (the tests and the code meet on it): Package hscaffold.modules.setup.interviews.exceptions (re-exports, sorted __all__). Its file interview_errors.py adds these subclasses of SEInterviewError (constructor SEError(cause: str, action: str)), each with EXIT_CODE: ClassVar[ExitCode]:
- SEInterviewConfirmerMissing: EXIT_CODE = ExitCode.USAGE. A confirmation with no name.
- SEInterviewOptionsConflict: EXIT_CODE = ExitCode.USAGE. More than one of --report, --resume, --review and --topic.
- SEInterviewRecordConflicted: EXIT_CODE = ExitCode.FAILURE. Git conflict markers in the record.
- SEInterviewRecordMissing: EXIT_CODE = ExitCode.FAILURE. No record.
- SEInterviewRecordUnparsable: EXIT_CODE = ExitCode.FAILURE. The record cannot be read or parsed; names the line and the reason.
- SEInterviewRecordUnsettled: EXIT_CODE = ExitCode.FAILURE. A confirmation of a record that still has unsettled topics or proposals.

Module hscaffold.modules.setup.interviews.records.interview_record_file: class InterviewRecordFile. RECORD_PATH ("docs/INTERVIEW.md"), BLOCK_NAME ("interview-record"), PROPOSED_MARK, EMPTY, NEXT_STEP, to_text and write are kept. It gains:
- CONFIRMED_NEXT_STEP: ClassVar[str] = "Generate the specifications from this record, then run hscaffold init."
- CONFLICT_MARKERS: ClassVar[Tuple[str, ...]] = ("&lt;&lt;&lt;&lt;&lt;&lt;&lt; ", "=======", ">>>>>>> ")
- def read(self, path: Path) -> InterviewRecord
  - Raises SEInterviewRecordMissing when the path does not exist. Its action tells the person to start the interview with hscaffold interview.
  - Raises SEInterviewRecordConflicted when a line starts with "&lt;&lt;&lt;&lt;&lt;&lt;&lt; " or ">>>>>>> ", or is exactly "=======". Its cause names the file and the 1-based line. This is checked before parsing.
  - Raises SEInterviewRecordUnparsable when the file cannot be read as UTF-8, holds no fenced &#96;&#96;&#96;yaml block whose top key is BLOCK_NAME, holds YAML that does not parse, or holds data InterviewRecord refuses (SEInvalidModelException or pydantic ValidationError). Its cause names the file, the 1-based line in the file (the YAML error's line, or else the block's first line) and the reason.
  - Only reads, never writes. read(path) after write(path, record) returns a record equal to record.

Changes to to_text(record):
- When the record is confirmed, the header adds "- confirmed-by: &lt;name>" and "- confirmed-on: &lt;ISO date>" after "- ai-tool: ...".
- The "## Next step" section holds CONFIRMED_NEXT_STEP when the record is confirmed, and NEXT_STEP otherwise.
- In the machine-readable block, an answer whose history is empty has no "history" key. A record with no history and no confirmation is therefore written byte for byte as before this ticket.

### <a id="k04"></a>K04: Tests of carrying the technical answers into harness.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/setup/interviews/keys/test_interview_key_carrier.py`

**Done when:** `uv run ruff check tests/setup/interviews/keys` passes. `uv run pytest tests/setup/interviews/keys -n 2` fails only on the names of the interface that do not exist yet.

**Brief:**

Write the tests, before the code, of `InterviewKeyCarrier`. It turns the record's answered technical answers that have a `harness.yaml` key into keys of `harness.yaml`, so that `hscaffold init` does not ask them again. Use one `TestInterviewKeyCarrier` class.

Build records with the existing `AnswerRecorder` (`begin`, `choose`, `type_answer`, `propose`, `leave_open`) and `tests/setup/interviews/sample_source.py`, whose questions carry the keys `languages` (TT-01.1) and `git.host` (TT-02.1). Work in `tmp_path`.

Test:
- `values` maps an answered `languages` answer to `["python"]` and `git.host` to `"gitlab"`;
- proposed, open and not-applicable answers are never carried;
- a key outside the sections the wizard reads (`gui`) and `ai-tools` are left out;
- `carry` creates `harness.yaml` holding only those keys;
- a second `carry` writes nothing and keeps the bytes;
- a key `harness.yaml` holds with another value is returned as a difference and not written, unless it is in `overwrite`;
- `differences` reads only;
- an invalid value raises `SEHarnessFileKeyInvalid` and writes nothing;
- `InterviewAnswers().read(folder)` (hscaffold.modules.setup.interviews.interview_answers) then lists the carried keys in `from_interview`, so the wizard skips them (BR-F11-07).

Applies to:
- FL-F11-02: docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md
- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md
- UC-F11-07 (error flow 5): docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md
- E-F1-01: docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md
- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.keys.interview_key_carrier: class InterviewKeyCarrier.
- CONFIG_FILE: ClassVar[str] = "harness.yaml"
- LIST_SECTIONS: ClassVar[Tuple[str, ...]] = ("languages",)
- def __init__(self, logger: Optional[Logger] = None) -> None
- def values(self, record: InterviewRecord) -> Dict[str, JsonValue]
  - Gives one entry per harness key of the record's ANSWERED answers whose top-level section (the key before the first ".") is in WizardAnswers.INTERVIEW_KEYS (hscaffold.models.setup.wizard_answers.wizard_answers). A list section other than LIST_SECTIONS is left out, so "ai-tools" is never carried.
  - The value of an answer is its option when it has one other than AnswerRecorder.FREE_OPTION ("free"), else its answer text.
  - "languages" maps to the list of those values, in record order, each once. Any other key maps to the value of its last answered answer in record order.
  - Open, not-applicable and proposed answers are never carried.
- def differences(self, record: InterviewRecord, folder: Path) -> List[str]
  - Gives the keys of values(record) that folder/harness.yaml holds with another value, sorted. A missing file or a missing key is not a difference. Only reads.
- def carry(self, record: InterviewRecord, folder: Path, overwrite: Sequence[str] = ()) -> Tuple[List[str], List[str]]
  - Through HarnessConfigFile().write_keys, writes to folder/harness.yaml every key of values(record) the file lacks, and every key in overwrite whose value differs. A file that does not exist is created holding only those keys.
  - Returns (the keys written, sorted; the differing keys not in overwrite, sorted). A differing key that is not in overwrite is never written.
  - When there is nothing to write, the file is not touched.
  - Raises SEHarnessFileKeyInvalid (hscaffold.config.exceptions) or SEHarnessConfigCredential, and then writes nothing.

### <a id="k05"></a>K05: Tests of the interview check and of the coverage report screen S-F11-02

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/setup/interviews/reports/test_interview_report.py`
- `tests/setup/interviews/reports/screens/test_interview_report_screen.py`

**Done when:** `uv run ruff check tests/setup/interviews/reports` passes. `uv run pytest tests/setup/interviews/reports -n 2` fails only on the names of the interface that do not exist yet.

**Brief:**

Write the tests, before the code, of the interview check (`hscaffold interview --report`) and of its screen S-F11-02. This ticket changes no front end, so the screen is a terminal screen: test one case per state of its screen page (Loading, Empty, Partial, Complete, Confirmed, Error), plus the narrow layout under 80 columns and plain output with `NO_COLOR`. Use one `TestInterviewReportScreen` class and one `TestInterviewReport` class.

To capture the output, build a `TerminalConsole(probe=ModeProbe(environment={"NO_COLOR": "1"}, stdout=stream, stdin=io.StringIO(""), non_interactive=True))` that writes to an `io.StringIO`, as tests/e2e/generations/helpers.py does. Set `COLUMNS` in the environment for the narrow case. Build records with `AnswerRecorder` and `tests/setup/interviews/sample_source.py`, write them with `InterviewRecordFile().write` under `tmp_path/project/docs/INTERVIEW.md`, and use `ScopeRoots(project=..., home=...)`.

Test:
- `counts`: each topic is counted once, and the totals add up;
- `display`: the lines and their order as pinned, lists left out when empty, reasons shown, and never a value of `harness.yaml` in the keys line;
- `report`:
  - acceptance criterion 1: a topic with no answer and no reason makes it return `ExitCode.FAILURE` and names the topic;
  - acceptance criterion 2: a settled record shows the coverage and returns `SUCCESS`;
  - acceptance criterion 6: a record that is not confirmed prints "The record is not confirmed: nothing is generated from it.";
  - it works without a terminal and never changes a file;
  - an unparsable record raises `SEInterviewRecordUnparsable` with no counts printed;
  - a missing record raises `SEInterviewRecordMissing`.

Applies to:
- S-F11-02: docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md
- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md
- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md
- E-F11-03: docs/specs/02-functional/f11-requirements-interview/data/e-f11-03-topic.md
- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.reports.screens.interview_report_screen: class InterviewReportScreen.
- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. TerminalConsole comes from hscaffold.terminal.consoles.console; each line is printed with console.write.
- def counts(self, record: InterviewRecord) -> Dict[str, Dict[str, int]]
  - The keys are "functional", "technical" (the InterviewPart values) and "total". Each maps "topics", "answered", "proposed", "open", "not-applicable" and "to-do" to a count.
  - Each topic counts once: ANSWERED counts as answered, OPEN as open, NOT_APPLICABLE as not-applicable. A topic in any other state counts as proposed when it holds a PROPOSED answer, and as to-do otherwise. "topics" is the sum.
- def display(self, record: InterviewRecord, record_path: str, keys: Sequence[str]) -> None. It prints these lines, in this order:
  1. "Interview coverage   &lt;project_name>   record: &lt;record_path>   status: &lt;status>". The status is the status value, or "confirmed on &lt;ISO date> by &lt;name>" when the record is confirmed.
  2. The table of counts. A heading line holds "Part", "Topics", "Answered", "Proposed", "Open", "Not appl." and "To do", then one line each for "Functional", "Technical" and "Total". When the console's probe width is under 80 columns, each part is one line instead: "&lt;Part>: &lt;topics> topics, answered &lt;n>, proposed &lt;n>, open &lt;n>, not applicable &lt;n>, to do &lt;n>".
  3. "Proposals to confirm (&lt;n>)", then one line per proposal: "&lt;answer id>  &lt;question>  (Proposed, from &lt;source, or else proposed_by>)". Left out when n is 0.
  4. "Open topics (&lt;n>)", then one line per open topic: "&lt;topic id>  &lt;title>  &lt;reason>". Left out when n is 0.
  5. "Not applicable (&lt;n>)", then one line per distinct reason: "&lt;topic ids joined by ', '>: &lt;reason>". Left out when n is 0.
  6. "To do (&lt;n>)", then one line per topic of record.unsettled_topics: "&lt;topic id>  &lt;title>  &lt;state>". Left out when n is 0.
  7. "Keys written to harness.yaml: &lt;keys joined by ', '>", or "Keys written to harness.yaml: none". Names only, never values.
  8. "Technical coverage of the catalogue: &lt;asked> of &lt;total> topics asked", where asked counts the technical topics whose state is not PENDING.
  9. The next action line, the first that applies:
     - a confirmed record: "Next step: generate the specifications from the record, then run hscaffold init."
     - no topic holds any answer: "No question answered yet. Start with `/interview`."
     - unsettled topics: "To confirm: give a state to the &lt;n> topics still to do."
     - proposals: "To confirm: answer or accept the &lt;n> proposals."
     - otherwise: "Every topic has a state. The record can be confirmed."
  10. When the status is not CONFIRMED: "The record is not confirmed: nothing is generated from it."
  Each state is shown as a word. There is no keys line.

Module hscaffold.modules.setup.interviews.reports.interview_report: class InterviewReport.
- CONFIG_FILE: ClassVar[str] = "harness.yaml"
- LOADING: ClassVar[str] = "Reading {path}..."
- def __init__(self, roots: ScopeRoots, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. ScopeRoots comes from hscaffold.models.lifecycle.roots.roots. The record is roots.project / InterviewRecordFile.RECORD_PATH.
- def keys_written(self, record: InterviewRecord) -> List[str]: the harness keys of the record's ANSWERED answers that roots.project/harness.yaml holds at their dotted path, sorted, each once. [] when the file is missing.
- def report(self) -> ExitCode
  - Works with or without a terminal, and never writes a file.
  - Prints LOADING with the record path, then reads the record with InterviewRecordFile().read. SEInterviewRecordMissing, SEInterviewRecordConflicted and SEInterviewRecordUnparsable propagate, and then no count is printed.
  - Then calls InterviewReportScreen(console).display(record, InterviewRecordFile.RECORD_PATH, self.keys_written(record)).
  - Returns ExitCode.SUCCESS when the record is CONFIRMED or record.is_confirmable is True, else ExitCode.FAILURE.

### <a id="k06"></a>K06: Tests of resuming a paused interview

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/setup/interviews/resumes/test_interview_resume.py`

**Done when:** `uv run ruff check tests/setup/interviews/resumes` passes. `uv run pytest tests/setup/interviews/resumes -n 2` fails only on the names of the interface that do not exist yet.

**Brief:**

Write the tests, before the code, of `InterviewResume` (UC-F11-04), in one `TestInterviewResume` class.

Build a record with `AnswerRecorder` and `tests/setup/interviews/sample_source.py`, write it with `InterviewRecordFile().write` under `tmp_path/project/docs/INTERVIEW.md`, and use `ScopeRoots(project=..., home=...)`. For the interactive cases, use a `TerminalConsole` over a `ModeProbe` whose stdin is interactive; follow how tests/setup/interviews/interview/conftest.py and tests/setup/wizards/wizard/conftest.py build their consoles.

Test:
- `next_topic`: an in-progress topic first, then the first pending one, then the first to-review one;
- `next_question` skips answered questions and keeps a proposed one to ask;
- `resume`, acceptance criterion 3: after one answer, the next question shown is the next one in the catalogue, and the record file is byte for byte unchanged;
- the earlier answers of an in-progress topic are shown;
- the coverage is shown;
- answered keys are carried into `harness.yaml`, and a key changed by hand in `harness.yaml` is listed as a difference and not overwritten;
- a confirmed record offers the revisit and writes nothing;
- with no terminal, `SETerminalNonInteractiveError` is raised and nothing is read or written;
- a record with conflict markers or an unparsable block raises its error and the file is unchanged;
- with no source, the next topic is named.

Applies to:
- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md
- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md
- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md
- S-F11-02: docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md
- the reliability measures: docs/specs/05-non-functional/reliability-and-repeatability.md

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.resumes.interview_resume: class InterviewResume.
- ClassVar[str] texts:
  - NON_INTERACTIVE = "Resuming the interview needs a person: run it in a terminal."
  - CONFIRMED = "The interview is confirmed. Revisit a topic with hscaffold interview --topic &lt;id>."
  - LAST_ANSWER = "Last answer: {answer} on {on}."
  - NEXT_QUESTION = "Next question: {question} {text}"
  - NEXT_TOPIC = "Next topic: {topic} {title}"
  - ALL_STATED = "Every topic has a state: review the record with hscaffold interview --review."
  - WROTE_KEY = "Wrote {key} to harness.yaml."
  - DIFFERENT_KEY = "harness.yaml and the record differ on {key}: change harness.yaml, or revisit its topic with hscaffold interview --topic."
  - NEXT_STEP = "Next: start the interview skill in {tool}."
- def __init__(self, roots: ScopeRoots, source: Optional[QuestionSource] = None, tool: Optional[AiToolId] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. QuestionSource comes from hscaffold.modules.setup.interviews.sources.interview_source and AiToolId from hscaffold.models.config.ai_tools.enums.
- def next_topic(self, record: InterviewRecord) -> Optional[InterviewTopic]: the first IN_PROGRESS topic in record order, else the first PENDING one, else the first TO_REVIEW one, else None.
- def next_question(self, record: InterviewRecord) -> Optional[InterviewQuestion]: among source.questions(next_topic.id), the first whose id has no answer in the topic in state ANSWERED, OPEN or NOT_APPLICABLE. A PROPOSED answer is still to ask. None when there is no source, no next topic or no such question.
- def resume(self) -> ExitCode
  - With no terminal (console.probe.is_interactive() is False), raises SETerminalNonInteractiveError (hscaffold.terminal.exceptions) with NON_INTERACTIVE, and reads and writes nothing.
  - Reads roots.project / InterviewRecordFile.RECORD_PATH with InterviewRecordFile().read. Its errors propagate and nothing is written.
  - A CONFIRMED record: prints CONFIRMED, returns ExitCode.SUCCESS and writes nothing.
  - Otherwise, in this order:
    1. Calls InterviewReportScreen(console).display(record, InterviewRecordFile.RECORD_PATH, InterviewReport(roots, console).keys_written(record)).
    2. Calls InterviewKeyCarrier().carry(record, roots.project), and prints WROTE_KEY for each key written and DIFFERENT_KEY for each difference.
    3. Prints LAST_ANSWER for the latest ANSWERED answer by date (on a tie, the last in record order). Left out when there is none.
    4. When next_question gives a question: one line "  &lt;answer id>  &lt;answer text or reason>  &lt;state>" per answer already in its topic, then NEXT_QUESTION. Else NEXT_TOPIC when next_topic gives a topic. Else ALL_STATED.
    5. NEXT_STEP, with self.tool or else the record's ai_tool.
  - Never writes INTERVIEW.md: the record is byte for byte the same after a resume. Returns ExitCode.SUCCESS.

### <a id="k07"></a>K07: Tests of revisiting a topic after a change

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/setup/interviews/revisits/test_interview_revisit.py`
- `tests/setup/interviews/revisits/helpers.py`

**Done when:** `uv run ruff check tests/setup/interviews/revisits` passes. `uv run pytest tests/setup/interviews/revisits -n 2` fails only on the names of the interface that do not exist yet.

**Brief:**

Write the tests, before the code, of `InterviewRevisit` (UC-F11-06), in one `TestInterviewRevisit` class.

Build a confirmed record with `AnswerRecorder` and `tests/setup/interviews/sample_source.py`, then `model_copy(update={"status": RecordStatus.CONFIRMED, "confirmed_by": "Ana", "confirmed_on": date(...)})`. Write it under `tmp_path/project/docs/INTERVIEW.md`.

Test:
- `revise`, acceptance criterion 4: a new option is written, the old answer is the last entry of its history with its date and author, the topic is answered, and the record is `in-review` with no confirmation;
- a typed answer is recorded with option `free`;
- the same answer returns the very same record object;
- a blank answer raises `SEInterviewOptionUnknown`;
- a topic the record lacks raises `SEInterviewTopicUnknown`;
- `save` writes the record and, for a harness question (TT-02.1, `git.host`), `harness.yaml` with the new value even when it held the old one;
- an invalid value (`nowhere` typed for `git.host`) raises `SEHarnessFileKeyInvalid`, and neither file changes byte for byte;
- keeping the answer returns False and writes nothing;
- `show` lists the topic's answers, dates and authors and the next step;
- `show` on an unknown id raises `SEInterviewTopicUnknown`, names the nearest topics and writes nothing;
- `show` with no terminal raises `SETerminalNonInteractiveError`.

Applies to:
- UC-F11-06: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md
- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md
- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md
- E-F11-04: docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md
- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.revisits.interview_revisit: class InterviewRevisit.
- NEAREST_MAX: ClassVar[int] = 3
- NEXT_STEP: ClassVar[str] = "Next: start the interview skill in {tool} to revisit {topic}."
- def __init__(self, roots: ScopeRoots, tool: Optional[AiToolId] = None, today: Optional[date] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. today defaults to date.today().
- def nearest(self, record: InterviewRecord, topic_id: str) -> List[str]: up to NEAREST_MAX entries "&lt;id> &lt;title>" of the record's topics closest to topic_id, closest first. It uses difflib.get_close_matches on the ids, then on the titles.
- def revise(self, record: InterviewRecord, question: InterviewQuestion, answer: str, person: str, on: date) -> InterviewRecord
  - Raises SEInterviewTopicUnknown when the record lacks question.topic_id, and SEInterviewOptionUnknown when answer is blank.
  - answer is an option id when the question offers it: the new answer then holds option=&lt;id>, answer=&lt;option label> and source=&lt;option.proposed_from>. Otherwise it is a typed text: option "free", answer stripped.
  - When the question's current answer is ANSWERED with the same option and the same answer text, returns the record given, unchanged (the same object).
  - Otherwise the new answer (state ANSWERED, given_by person, on, harness_key question.harness_key) replaces the current one. Its history is the current answer's history followed by the current answer itself with an empty history, oldest first. The topic is ANSWERED with no reason. The record's status becomes IN_REVIEW, with confirmed_by and confirmed_on None.
- def save(self, question: InterviewQuestion, answer: str, person: str) -> bool
  - Reads the record of roots.project with InterviewRecordFile().read and calls revise with self.today. When the record is unchanged, returns False and writes nothing.
  - Otherwise, when question.harness_key is set, it first carries the keys with InterviewKeyCarrier().carry(new_record, roots.project, overwrite=[question.harness_key]). An invalid value (SEHarnessFileKeyInvalid) therefore changes neither file. Then it writes the record with InterviewRecordFile().write and returns True.
- def show(self, topic_id: str) -> ExitCode
  - With no terminal, raises SETerminalNonInteractiveError and reads and writes nothing.
  - Reads the record. A topic the record lacks raises SEInterviewTopicUnknown whose cause is "Invalid topic: &lt;topic_id!r>." and whose action names nearest(record, topic_id). Nothing is written.
  - Otherwise prints "&lt;id> &lt;title>   state: &lt;state>", then one line per answer: "&lt;answer id>  &lt;question>  &lt;answer text or reason>  &lt;state>  &lt;given_by, or proposed_by: source>  &lt;ISO date>". For an answer with a history it adds "  earlier answers: &lt;n>". Then it prints NEXT_STEP with self.tool or else the record's ai_tool. Writes nothing and returns ExitCode.SUCCESS.

### <a id="k08"></a>K08: Tests of reviewing and confirming the interview record

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/setup/interviews/reviews/test_interview_review.py`

**Done when:** `uv run ruff check tests/setup/interviews/reviews` passes. `uv run pytest tests/setup/interviews/reviews -n 2` fails only on the names of the interface that do not exist yet.

**Brief:**

Write the tests, before the code, of `InterviewReview` (UC-F11-05), in one `TestInterviewReview` class.

Build records with `AnswerRecorder` and `tests/setup/interviews/sample_source.py`, and write them under `tmp_path/project/docs/INTERVIEW.md`. For the interactive cases, use a `TerminalConsole` whose interactive stdin is scripted ("yes\nAna\n", "no\n"...); follow how tests/setup/wizards/wizard/conftest.py builds its scripted console.

Test:
- `confirm` sets the status, the name and the date, and refuses a record with an unsettled topic or a proposal (`SEInterviewRecordUnsettled`) or a blank name (`SEInterviewConfirmerMissing`);
- `review` with a pending topic prints the coverage and the refusal, returns `FAILURE` and writes nothing;
- a settled record declined stays `in-review`, and a second declined review leaves the file byte for byte the same (REQ-T01-03);
- "yes" and a name write `confirmed` with the name and the date, and the next step line;
- a blank name keeps the record in review and returns `FAILURE`;
- a `harness.yaml` key that differs from the record is listed and blocks the confirmation;
- an already confirmed record is reported and not written;
- with no terminal, `SETerminalNonInteractiveError` is raised.

Applies to:
- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md
- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md
- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md
- E-F11-01: docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md
- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.reviews.interview_review: class InterviewReview.
- ClassVars:
  - CONFIRM_QUESTION: ClassVar[str] = "Confirm the record? (yes/no)"
  - NAME_QUESTION: ClassVar[str] = "Name of the person who confirms:"
  - YES: ClassVar[Tuple[str, ...]] = ("y", "yes")
  - NON_INTERACTIVE: ClassVar[str] = "Confirming the interview record needs a person: run it in a terminal."
  - ALREADY_CONFIRMED: ClassVar[str] = "The record is confirmed on {on} by {name}."
  - NOT_YET: ClassVar[str] = "The record cannot be confirmed yet."
  - DIFFERENT_KEY: ClassVar[str] = "harness.yaml and the record differ on {key}: change harness.yaml, or revisit its topic with hscaffold interview --topic."
  - STAYS: ClassVar[str] = "The record stays in review."
  - NO_NAME: ClassVar[str] = "A confirmation needs the name of the person who confirms."
  - CONFIRMED: ClassVar[str] = "Confirmed {path} on {on} by {name}."
  - NEXT_STEP: ClassVar[str] = "Next step: generate the specifications from the record, then run hscaffold init."
- def __init__(self, roots: ScopeRoots, today: Optional[date] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. today defaults to date.today().
- def confirm(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord
  - Raises SEInterviewRecordUnsettled when record.is_confirmable is False. Its cause names the unsettled topic ids, or the number of proposals left.
  - Raises SEInterviewConfirmerMissing when person is blank.
  - Returns the record with status CONFIRMED, confirmed_by set to person stripped, and confirmed_on set to on.
- def review(self) -> ExitCode
  - With no terminal, raises SETerminalNonInteractiveError with NON_INTERACTIVE, and reads and writes nothing.
  - Reads the record with InterviewRecordFile().read; its errors propagate. An already CONFIRMED record: prints ALREADY_CONFIRMED, returns SUCCESS and writes nothing.
  - Calls InterviewReportScreen(console).display(record, InterviewRecordFile.RECORD_PATH, InterviewReport(roots, console).keys_written(record)).
  - Unsettled topics or proposals: prints NOT_YET, returns ExitCode.FAILURE and writes nothing.
  - InterviewKeyCarrier().differences(record, roots.project) is not empty: prints DIFFERENT_KEY per key, returns ExitCode.FAILURE and writes nothing.
  - Otherwise writes the record with status IN_REVIEW, unless it already is in review, then asks CONFIRM_QUESTION with console.read. An answer not in YES (case and surrounding spaces ignored), or None, prints STAYS and returns ExitCode.SUCCESS.
  - On yes, asks NAME_QUESTION. A blank or None name prints NO_NAME and returns ExitCode.FAILURE, and the record stays in review.
  - Otherwise writes confirm(record, name, self.today) with InterviewRecordFile().write, prints CONFIRMED and NEXT_STEP, and returns ExitCode.SUCCESS.
  - A review run twice with no change leaves the file byte for byte the same.

### <a id="k09"></a>K09: Tests of the interview modes and of the hscaffold interview options

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/setup/interviews/interview/test_interview_dispatch.py`
- `tests/setup/interviews/interview/test_interview_start.py`
- `tests/setup/commands/test_interview.py`

**Done when:** `uv run ruff check tests/setup/interviews/interview tests/setup/commands` passes. `uv run pytest tests/setup/interviews/interview tests/setup/commands/test_interview.py -n 2` fails only on the interface still to write; the existing tests still pass.

**Brief:**

Write the tests, before the code, of `Interview.dispatch` and of the new options of `hscaffold interview`.

In a new file `test_interview_dispatch.py` with one `TestInterviewDispatch` class, reuse the fixtures of tests/setup/interviews/interview/conftest.py. Test:
- two modes at once raise `SEInterviewOptionsConflict` with exit code 2 and touch nothing;
- no mode starts the interview as before;
- `report=True` returns the check's exit code without a terminal;
- resume, review and topic reach their flows: the record is unchanged after resume, and the topic's lines are printed;
- when the record already exists, the plain interview prints `RESUME_OFFER` after `RECORD_KEPT`.

In test_interview_start.py, change an existing assertion only if it breaks on the added `RESUME_OFFER` line.

In tests/setup/commands/test_interview.py (class `TestInterviewCommand`, which runs the installed `hscaffold` script as a child process), add:
- `--help` lists `--report`, `--resume`, `--review` and `--topic`;
- acceptance criterion 1: `hscaffold interview --report` on a record written into the folder with a pending topic exits 1 and names the topic;
- acceptance criterion 2: a settled record exits 0 and shows the coverage;
- acceptance criterion 6: an unconfirmed record says "not confirmed";
- no record exits non-zero with a message;
- `--resume` and `--review` without a terminal exit 2 and write nothing;
- `--report --resume` exits 2.

Write the records with `InterviewRecordFile().write` and `AnswerRecorder`.

Applies to:
- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md
- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md
- UC-F11-06: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md
- S-F11-02: docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md
- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md
- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md
- the repository layout: docs/specs/03-technical/repository-layout.md

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.interview: class Interview. Its constructor (roots, engine_version, tool, source, today, toolset, console, logger) and interview() are unchanged. It gains:
- RESUME_OFFER: ClassVar[str] = "Resume it with hscaffold interview --resume, or review it with hscaffold interview --review."
- def dispatch(self, report: bool = False, resume: bool = False, review: bool = False, topic: Optional[str] = None) -> ExitCode
  - When more than one of report, resume, review and topic (not None) is given, raises SEInterviewOptionsConflict (exit 2), and reads and writes nothing.
  - When none is given, returns self.interview().
  - report: returns InterviewReport(self.roots, self.console).report().
  - resume: returns InterviewResume(self.roots, self.source, self.tool, self.console).resume().
  - review: returns InterviewReview(self.roots, self.today, self.console).review().
  - topic: returns InterviewRevisit(self.roots, self.tool, self.today, self.console).show(topic).
- interview(): when the record already exists, prints RECORD_KEPT, then RESUME_OFFER.

Module hscaffold.commands.interviews.interview: class InterviewCommand(LifecycleCommand). NAME, HELP, TOOL_HELP, __init__ and callback are unchanged. It gains:
- REPORT_HELP, RESUME_HELP, REVIEW_HELP and TOPIC_HELP: ClassVar[str], the help of each new option.
- def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option("--tool", help=InterviewCommand.TOOL_HELP)] = None, report: Annotated[bool, typer.Option("--report", help=InterviewCommand.REPORT_HELP)] = False, resume: Annotated[bool, typer.Option("--resume", help=InterviewCommand.RESUME_HELP)] = False, review: Annotated[bool, typer.Option("--review", help=InterviewCommand.REVIEW_HELP)] = False, topic: Annotated[Optional[str], typer.Option("--topic", help=InterviewCommand.TOPIC_HELP)] = None) -> None
  - Holds no logic: code = Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).dispatch(report, resume, review, topic), then self._leave(ctx, code).
- `hscaffold interview --report` runs without a terminal and exits 0 or 1. The other modes exit 2 without a terminal, as `hscaffold interview` does.

### <a id="k10"></a>K10: End-to-end tests of the interview check, resume, revisit and keys carried into hscaffold init

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19), [K20](#k20), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `tests/e2e/interviews/test_interview_flow.py`

**Done when:** `uv run ruff check tests/e2e/interviews` passes. `uv run pytest tests/e2e/interviews -n 2` fails only on the interface still to write, never on a syntax or fixture error.

**Brief:**

Write the end-to-end tests of the six acceptance criteria of T2.12 in tests/e2e/interviews/test_interview_flow.py, with one `TestInterviewFlow` class. Work in `tmp_path` and reuse `roots`, `plain_console` and `write_config` of tests/e2e/generations/helpers.py by their full import path.

1. A record with a pending topic: running the installed `hscaffold interview --report` as a child process in the project folder (as tests/setup/commands/test_interview.py does) exits non-zero and names the topic.
2. A settled record: `--report` shows the coverage and exits 0.
3. An interview killed midway: write the record after one answer, leave a stray `docs/.INTERVIEW.md.*.tmp` beside it as a killed write would, then `InterviewResume(roots, SampleQuestionSource(), console=<interactive console>).next_question(record)` gives the next unanswered question. A resume leaves the earlier answers and the file's bytes unchanged.
4. A confirmed record revisited with `InterviewRevisit(roots).save(question, "gitlab", "Ana")`: the record read back holds the new answer, the old one in its history, and the status `in-review`.
5. A scripted interview: `AnswerRecorder.choose` for TT-01.1 python and TT-02.1 gitlab, the record written, then `InterviewKeyCarrier().carry(record, project)`. `harness.yaml` then holds `languages` and `git.host`, `InterviewAnswers().read(project).from_interview` lists `languages` and `git`, and the wizard of `hscaffold init` skips both steps, as tests/setup/wizards/wizard/test_wizard_interview.py shows.
6. An unconfirmed record: `--report` prints "not confirmed".

The module calls use these pinned names:
- `InterviewResume.next_question(record) -> Optional[InterviewQuestion]` in hscaffold.modules.setup.interviews.resumes.interview_resume
- `InterviewRevisit(roots: ScopeRoots, tool=None, today=None, console=None).save(question, answer: str, person: str) -> bool` in hscaffold.modules.setup.interviews.revisits.interview_revisit
- `InterviewKeyCarrier().carry(record, folder: Path, overwrite=()) -> Tuple[List[str], List[str]]` in hscaffold.modules.setup.interviews.keys.interview_key_carrier
- `InterviewRecordFile().read(path) -> InterviewRecord`
- the record fields `confirmed_by`, `confirmed_on` and `InterviewAnswer.history`

The command itself is pinned below.

Applies to:
- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md
- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md
- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md
- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md
- UC-F11-06: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md
- FL-F11-02: docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md
- the reliability measures: docs/specs/05-non-functional/reliability-and-repeatability.md

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.interview: class Interview. Its constructor (roots, engine_version, tool, source, today, toolset, console, logger) and interview() are unchanged. It gains:
- RESUME_OFFER: ClassVar[str] = "Resume it with hscaffold interview --resume, or review it with hscaffold interview --review."
- def dispatch(self, report: bool = False, resume: bool = False, review: bool = False, topic: Optional[str] = None) -> ExitCode
  - When more than one of report, resume, review and topic (not None) is given, raises SEInterviewOptionsConflict (exit 2), and reads and writes nothing.
  - When none is given, returns self.interview().
  - report: returns InterviewReport(self.roots, self.console).report().
  - resume: returns InterviewResume(self.roots, self.source, self.tool, self.console).resume().
  - review: returns InterviewReview(self.roots, self.today, self.console).review().
  - topic: returns InterviewRevisit(self.roots, self.tool, self.today, self.console).show(topic).
- interview(): when the record already exists, prints RECORD_KEPT, then RESUME_OFFER.

Module hscaffold.commands.interviews.interview: class InterviewCommand(LifecycleCommand). NAME, HELP, TOOL_HELP, __init__ and callback are unchanged. It gains:
- REPORT_HELP, RESUME_HELP, REVIEW_HELP and TOPIC_HELP: ClassVar[str], the help of each new option.
- def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option("--tool", help=InterviewCommand.TOOL_HELP)] = None, report: Annotated[bool, typer.Option("--report", help=InterviewCommand.REPORT_HELP)] = False, resume: Annotated[bool, typer.Option("--resume", help=InterviewCommand.RESUME_HELP)] = False, review: Annotated[bool, typer.Option("--review", help=InterviewCommand.REVIEW_HELP)] = False, topic: Annotated[Optional[str], typer.Option("--topic", help=InterviewCommand.TOPIC_HELP)] = None) -> None
  - Holds no logic: code = Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).dispatch(report, resume, review, topic), then self._leave(ctx, code).
- `hscaffold interview --report` runs without a terminal and exits 0 or 1. The other modes exit 2 without a terminal, as `hscaffold interview` does.

### <a id="k11"></a>K11: Answer history and record confirmation in the interview models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K13](#k13), [K21](#k21), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/interviews/answers/answer.py`
- `src/hscaffold/models/interviews/answers/exceptions/interview_answer_exceptions.py`
- `src/hscaffold/models/interviews/answers/exceptions/__init__.py`
- `src/hscaffold/models/interviews/records/record.py`
- `src/hscaffold/models/interviews/records/exceptions/interview_record_exceptions.py`
- `src/hscaffold/models/interviews/records/exceptions/__init__.py`

**Done when:** `uv run pytest tests/models/interviews tests/setup/interviews -n 2` passes for the tests of K01 and the existing tests. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/models/interviews` and `uv run mypy src/hscaffold` pass.

**Brief:**

Make the tests of K01 pass by adding to the Pydantic models of the interview:
- the `history` of an answer (E-F11-04: the earlier answers, with their date and author);
- the confirmation of the record (E-F11-01: `confirmed-by`, `confirmed-on`);
- the properties `unsettled_topics` and `is_confirmable` (BR-F11-01).

Follow the rules of AGENT.md and D37:
- every field has a `Field(description=...)` and a `validate_<field>` with `mode="before"` that raises its own exception;
- `None` becomes the default;
- each new exception starts with `SE`, sits in its grouped `*_exceptions.py` after the base class, sorted by name, and is re-exported in the package's sorted `__all__`;
- the models import only `hscaffold.models` and `hscaffold.exceptions`, and never log.

`history` refers to `InterviewAnswer` itself. Pydantic resolves the self-reference, and nothing may sit at module level, so call no `model_rebuild()` there. Keep every existing field and behaviour: a record of T2.11 still validates.

Applies to:
- E-F11-01: docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md
- E-F11-03: docs/specs/02-functional/f11-requirements-interview/data/e-f11-03-topic.md
- E-F11-04: docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md
- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md
- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md

Interface (the tests and the code meet on it): Module hscaffold.models.interviews.answers.answer: class InterviewAnswer(BaseModel). The existing fields stay unchanged (id, question, answer, option, state, given_by, proposed_by, source, on, harness_key, reason; frozen, extra forbidden, kebab-case aliases). It gains:
- history: List[InterviewAnswer] = Field(default=[], description="The earlier answers of this question, oldest first."), dumped under the key "history".
- @field_validator("history", mode="before") def validate_history(cls, value: JsonValue) -> JsonValue: None becomes []; a value that is not a list raises SEInterviewAnswerInvalidHistory.
- @model_validator(mode="after") def validate_history_entries(self) -> InterviewAnswer: every history entry has the same id as the answer and an empty history of its own, else SEInterviewAnswerInvalidHistory.

Package hscaffold.models.interviews.answers.exceptions (re-exports, sorted __all__) adds SEInterviewAnswerInvalidHistory(SEInvalidInterviewAnswerException), defined in interview_answer_exceptions.py.

Module hscaffold.models.interviews.records.record: class InterviewRecord(BaseModel). The existing fields and properties stay unchanged (project_name, status, catalogue_version, started, ai_tool, topics, decisions, proposals, open_topics, not_applicable_topics, topic()). It gains:
- confirmed_by: Optional[str] = Field(default=None, description="The person who confirmed the record."), alias "confirmed-by".
- confirmed_on: Optional[date] = Field(default=None, description="The date the record was confirmed."), alias "confirmed-on".
- @field_validator("confirmed_by", mode="before") def validate_confirmed_by(cls, value: JsonValue) -> Optional[str]: None stays None; otherwise a non-empty string, stripped, else SEInterviewRecordInvalidConfirmedBy.
- @field_validator("confirmed_on", mode="before") def validate_confirmed_on(cls, value: JsonValue) -> Optional[date]: None stays None; a date that is not a datetime, or an ISO 8601 date string; anything else raises SEInterviewRecordInvalidConfirmedOn.
- @model_validator(mode="after") def validate_confirmation(self) -> InterviewRecord: status RecordStatus.CONFIRMED needs both confirmed_by and confirmed_on; any other status needs both None; else SEInterviewRecordInvalidConfirmation.
- @property def unsettled_topics(self) -> List[InterviewTopic]: the topics whose state is TopicState.PENDING, IN_PROGRESS or TO_REVIEW, in record order.
- @property def is_confirmable(self) -> bool: True when the record has at least one topic, no unsettled topic and no proposal (self.proposals empty).

Package hscaffold.models.interviews.records.exceptions (re-exports, sorted __all__) adds SEInterviewRecordInvalidConfirmation, SEInterviewRecordInvalidConfirmedBy and SEInterviewRecordInvalidConfirmedOn, each a subclass of SEInvalidInterviewRecordException, defined in interview_record_exceptions.py.

### <a id="k12"></a>K12: Write validated interview keys to harness.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K22](#k22), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/config/harness_config_file.py`
- `src/hscaffold/config/exceptions/harness_file_errors.py`
- `src/hscaffold/config/exceptions/__init__.py`

**Done when:** `uv run pytest tests/config -n 2` passes. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/config` and `uv run mypy src/hscaffold` pass.

**Brief:**

Make the tests of K02 pass. Add `write_keys` to `HarnessConfigFile`, the one class that reads and writes `harness.yaml`, and add the `SEHarnessFileKeyInvalid` error.

Reuse the existing private helpers: `_parse` and `_read` through `read_data`, `_find_credential` for the credential check, and `_replace` for the atomic write. Never log a value, a YAML text or an exception message: only paths, key names and type names. Log at ERROR just before each raise. Use lazy log arguments. Write messages one sentence per line, the first ending with `# noqa: E501` when there are two. The new `ClassVar` EXIT_CODE needs the `ExitCode` import of `hscaffold.exceptions.enums` in harness_file_errors.py.

Applies to:
- FL-F11-02: docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md
- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md
- E-F1-01: docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md
- REQ-T01-02: docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md
- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md
- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md
- the reliability measures: docs/specs/05-non-functional/reliability-and-repeatability.md

Interface (the tests and the code meet on it): Module hscaffold.config.harness_config_file: class HarnessConfigFile. load, read_data, validate, dump and write are unchanged. It gains:
- def write_keys(self, values: Mapping[str, JsonValue], path: Path) -> bool
  - values maps dotted keys of harness.yaml ("git.host", "languages", "project.name") to their values.
  - Reads the file with read_data when it exists; otherwise, or for an empty file, starts from an empty mapping. A file that holds no mapping raises SEHarnessFileKeyInvalid.
  - Sets each dotted key and creates the mappings on its path. Existing keys keep their order; new top-level keys are appended in the order given. A path through a value that is not a mapping raises SEHarnessFileKeyInvalid.
  - Refuses a credential key anywhere in the result with SEHarnessConfigCredential (hscaffold.models.config.harness_config.exceptions). Its value is never logged.
  - Validates each top-level section it changed against the field of HarnessConfig whose alias is that key (project, languages, git, project-management, ai-tools, modules). A top-level key that is not a HarnessConfig field, or a value the field's model refuses, raises SEHarnessFileKeyInvalid. Its cause reads "Invalid &lt;dotted key>: &lt;value!r>." and its action says what is expected.
  - Writes atomically, as write does: UTF-8, LF line ends, yaml.safe_dump with allow_unicode=True, default_flow_style=False, sort_keys=False, width=4096. It writes only when the data changed and returns True when the file was written. It returns False when the file already held every value, and the file is then left byte for byte the same.
  - On any refusal nothing is written. SEHarnessFileUnwritable is raised as write raises it; SEHarnessFileUnparsable and SEHarnessFileUnreadable come from read_data.

Package hscaffold.config.exceptions (re-exports, sorted __all__) adds SEHarnessFileKeyInvalid(SEHarnessFileError), defined in harness_file_errors.py, with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (exit 2, REQ-T09-06).

### <a id="k13"></a>K13: Read the interview record, show its confirmation, and the new interview errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K11](#k11) | [K14](#k14), [K15](#k15), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/interviews/exceptions/interview_errors.py`
- `src/hscaffold/modules/setup/interviews/exceptions/__init__.py`
- `src/hscaffold/modules/setup/interviews/records/interview_record_file.py`

**Done when:** `uv run pytest tests/setup/interviews -n 2` passes for the tests of K03 and the existing tests. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/modules/setup/interviews` and `uv run mypy src/hscaffold` pass.

**Brief:**

Make the tests of K03 pass.

- Add the six errors to the interview's error family. Keep the family's order: the base class first, the others sorted by name.
- Add `read` to `InterviewRecordFile`, the one class of the `docs/INTERVIEW.md` file. A reader beside the writer would break the one-class-per-entity rule of AGENT.md.
- Update `to_text` for the confirmation and the history, so that a record with neither is written byte for byte as before.

Rules:
- Open files with `encoding="utf-8"`.
- Never log an answer's text: only paths, line numbers, counts and type names.
- Log at ERROR before each raise, and keep the cause with `raise ... from error`.
- Name the line and the reason in an unparsable record's cause (REQ-T09-06).
- Refuse Git conflict markers before parsing (UC-F11-04, error flow 3).
- The record's model is `InterviewRecord`, with its new fields from K11.

Applies to:
- E-F11-01: docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md
- E-F11-04: docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md
- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md
- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md
- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md

Interface (the tests and the code meet on it): Package hscaffold.modules.setup.interviews.exceptions (re-exports, sorted __all__). Its file interview_errors.py adds these subclasses of SEInterviewError (constructor SEError(cause: str, action: str)), each with EXIT_CODE: ClassVar[ExitCode]:
- SEInterviewConfirmerMissing: EXIT_CODE = ExitCode.USAGE. A confirmation with no name.
- SEInterviewOptionsConflict: EXIT_CODE = ExitCode.USAGE. More than one of --report, --resume, --review and --topic.
- SEInterviewRecordConflicted: EXIT_CODE = ExitCode.FAILURE. Git conflict markers in the record.
- SEInterviewRecordMissing: EXIT_CODE = ExitCode.FAILURE. No record.
- SEInterviewRecordUnparsable: EXIT_CODE = ExitCode.FAILURE. The record cannot be read or parsed; names the line and the reason.
- SEInterviewRecordUnsettled: EXIT_CODE = ExitCode.FAILURE. A confirmation of a record that still has unsettled topics or proposals.

Module hscaffold.modules.setup.interviews.records.interview_record_file: class InterviewRecordFile. RECORD_PATH ("docs/INTERVIEW.md"), BLOCK_NAME ("interview-record"), PROPOSED_MARK, EMPTY, NEXT_STEP, to_text and write are kept. It gains:
- CONFIRMED_NEXT_STEP: ClassVar[str] = "Generate the specifications from this record, then run hscaffold init."
- CONFLICT_MARKERS: ClassVar[Tuple[str, ...]] = ("&lt;&lt;&lt;&lt;&lt;&lt;&lt; ", "=======", ">>>>>>> ")
- def read(self, path: Path) -> InterviewRecord
  - Raises SEInterviewRecordMissing when the path does not exist. Its action tells the person to start the interview with hscaffold interview.
  - Raises SEInterviewRecordConflicted when a line starts with "&lt;&lt;&lt;&lt;&lt;&lt;&lt; " or ">>>>>>> ", or is exactly "=======". Its cause names the file and the 1-based line. This is checked before parsing.
  - Raises SEInterviewRecordUnparsable when the file cannot be read as UTF-8, holds no fenced &#96;&#96;&#96;yaml block whose top key is BLOCK_NAME, holds YAML that does not parse, or holds data InterviewRecord refuses (SEInvalidModelException or pydantic ValidationError). Its cause names the file, the 1-based line in the file (the YAML error's line, or else the block's first line) and the reason.
  - Only reads, never writes. read(path) after write(path, record) returns a record equal to record.

Changes to to_text(record):
- When the record is confirmed, the header adds "- confirmed-by: &lt;name>" and "- confirmed-on: &lt;ISO date>" after "- ai-tool: ...".
- The "## Next step" section holds CONFIRMED_NEXT_STEP when the record is confirmed, and NEXT_STEP otherwise.
- In the machine-readable block, an answer whose history is empty has no "history" key. A record with no history and no confirmation is therefore written byte for byte as before this ticket.

### <a id="k21"></a>K21: README of the interview models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K11](#k11) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/interviews/README.md`
- `src/hscaffold/models/interviews/.graphify/graph.svg`
- `src/hscaffold/models/interviews/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models/interviews` prints nothing.

**Brief:**

Update src/hscaffold/models/interviews/README.md for the answer's `history` and the record's confirmation (`confirmed-by`, `confirmed-on`, `unsettled_topics`, `is_confirmable`) added by K11. Follow the shape the `readme` skill gives (.claude/skills/readme/): the header of the root README, the sections in order, prose on how it works, and a Mermaid diagram. Show the record's statuses draft, in-review and confirmed, and how a revisit moves an answer into its history.

Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/interviews`. Leave src/hscaffold/models/README.md alone: it is a container, which the integration redraws (TKT-29).

Applies to:
- E-F11-01: docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md
- E-F11-04: docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md
- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md

### <a id="k22"></a>K22: README of the configuration package

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/config/README.md`
- `src/hscaffold/config/.graphify/graph.svg`
- `src/hscaffold/config/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/config` prints nothing.

**Brief:**

Update src/hscaffold/config/README.md for `HarnessConfigFile.write_keys` and `SEHarnessFileKeyInvalid` (K12). Explain how the interview's technical answers reach `harness.yaml`: dotted keys, validation per section, refusal of credentials, an atomic write made only when a value changes, and exit 2 with the field, the value and the expected values. Follow the shape of the `readme` skill (.claude/skills/readme/), with a Mermaid diagram of FL-F11-02 as far as this package goes.

Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/config`.

Applies to:
- FL-F11-02: docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md
- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md
- REQ-T01-02: docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md
- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md

### <a id="k14"></a>K14: Carry the technical answers of the record into harness.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K12](#k12), [K13](#k13) | [K16](#k16), [K17](#k17), [K18](#k18), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/interviews/keys/__init__.py`
- `src/hscaffold/modules/setup/interviews/keys/interview_key_carrier.py`
- `src/hscaffold/modules/setup/folders/folder_check.py`

**Done when:** `uv run pytest tests/setup/interviews/keys -n 2` passes. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/modules/setup/interviews` and `uv run mypy src/hscaffold` pass.

**Brief:**

Make the tests of K04 pass. Create the package `hscaffold.modules.setup.interviews.keys` (an empty `__init__.py`) and the class `InterviewKeyCarrier`, built on `HarnessConfigFile.read_data` and `HarnessConfigFile.write_keys` (K12), `WizardAnswers.INTERVIEW_KEYS` and `AnswerRecorder.FREE_OPTION`.

The class:
- takes its logger as last argument and stores it itself;
- logs key names and counts, never values;
- raises the config's own exceptions unchanged;
- writes nothing when there is nothing to write (REQ-T01-03).

A write is whole or not at all: compute every key first, then call `write_keys` once.

Applies to:
- FL-F11-02: docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md
- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md
- UC-F11-07 (error flow 5): docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md
- E-F1-01: docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md
- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md
- the repository layout: docs/specs/03-technical/repository-layout.md

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.keys.interview_key_carrier: class InterviewKeyCarrier.
- CONFIG_FILE: ClassVar[str] = "harness.yaml"
- LIST_SECTIONS: ClassVar[Tuple[str, ...]] = ("languages",)
- def __init__(self, logger: Optional[Logger] = None) -> None
- def values(self, record: InterviewRecord) -> Dict[str, JsonValue]
  - Gives one entry per harness key of the record's ANSWERED answers whose top-level section (the key before the first ".") is in WizardAnswers.INTERVIEW_KEYS (hscaffold.models.setup.wizard_answers.wizard_answers). A list section other than LIST_SECTIONS is left out, so "ai-tools" is never carried.
  - The value of an answer is its option when it has one other than AnswerRecorder.FREE_OPTION ("free"), else its answer text.
  - "languages" maps to the list of those values, in record order, each once. Any other key maps to the value of its last answered answer in record order.
  - Open, not-applicable and proposed answers are never carried.
- def differences(self, record: InterviewRecord, folder: Path) -> List[str]
  - Gives the keys of values(record) that folder/harness.yaml holds with another value, sorted. A missing file or a missing key is not a difference. Only reads.
- def carry(self, record: InterviewRecord, folder: Path, overwrite: Sequence[str] = ()) -> Tuple[List[str], List[str]]
  - Through HarnessConfigFile().write_keys, writes to folder/harness.yaml every key of values(record) the file lacks, and every key in overwrite whose value differs. A file that does not exist is created holding only those keys.
  - Returns (the keys written, sorted; the differing keys not in overwrite, sorted). A differing key that is not in overwrite is never written.
  - When there is nothing to write, the file is not touched.
  - Raises SEHarnessFileKeyInvalid (hscaffold.config.exceptions) or SEHarnessConfigCredential, and then writes nothing.

### <a id="k15"></a>K15: The interview check and the coverage report screen S-F11-02

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K11](#k11), [K13](#k13) | [K16](#k16), [K18](#k18), [K19](#k19), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/interviews/reports/__init__.py`
- `src/hscaffold/modules/setup/interviews/reports/interview_report.py`
- `src/hscaffold/modules/setup/interviews/reports/screens/__init__.py`
- `src/hscaffold/modules/setup/interviews/reports/screens/interview_report_screen.py`

**Done when:** `uv run pytest tests/setup/interviews/reports -n 2` passes. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/modules/setup/interviews` and `uv run mypy src/hscaffold` pass.

**Brief:**

Make the tests of K05 pass. Create the packages `hscaffold.modules.setup.interviews.reports` and `hscaffold.modules.setup.interviews.reports.screens`, each with an empty `__init__.py`:
- `InterviewReport` holds the check of `hscaffold interview --report`;
- `InterviewReportScreen` prints screen S-F11-02 through `TerminalConsole.write`.

Keep every text in `ClassVar` constants. Never print or log a value of `harness.yaml`: key names only. Plain output with `NO_COLOR` or without a terminal needs no colour to carry meaning, and each state is a word. Under 80 columns, use the narrow line form, reading the width from the console's `ModeProbe`. The check never writes a file and works without a terminal.

Applies to:
- S-F11-02: docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md
- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md
- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md
- E-F11-03: docs/specs/02-functional/f11-requirements-interview/data/e-f11-03-topic.md
- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.reports.screens.interview_report_screen: class InterviewReportScreen.
- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. TerminalConsole comes from hscaffold.terminal.consoles.console; each line is printed with console.write.
- def counts(self, record: InterviewRecord) -> Dict[str, Dict[str, int]]
  - The keys are "functional", "technical" (the InterviewPart values) and "total". Each maps "topics", "answered", "proposed", "open", "not-applicable" and "to-do" to a count.
  - Each topic counts once: ANSWERED counts as answered, OPEN as open, NOT_APPLICABLE as not-applicable. A topic in any other state counts as proposed when it holds a PROPOSED answer, and as to-do otherwise. "topics" is the sum.
- def display(self, record: InterviewRecord, record_path: str, keys: Sequence[str]) -> None. It prints these lines, in this order:
  1. "Interview coverage   &lt;project_name>   record: &lt;record_path>   status: &lt;status>". The status is the status value, or "confirmed on &lt;ISO date> by &lt;name>" when the record is confirmed.
  2. The table of counts. A heading line holds "Part", "Topics", "Answered", "Proposed", "Open", "Not appl." and "To do", then one line each for "Functional", "Technical" and "Total". When the console's probe width is under 80 columns, each part is one line instead: "&lt;Part>: &lt;topics> topics, answered &lt;n>, proposed &lt;n>, open &lt;n>, not applicable &lt;n>, to do &lt;n>".
  3. "Proposals to confirm (&lt;n>)", then one line per proposal: "&lt;answer id>  &lt;question>  (Proposed, from &lt;source, or else proposed_by>)". Left out when n is 0.
  4. "Open topics (&lt;n>)", then one line per open topic: "&lt;topic id>  &lt;title>  &lt;reason>". Left out when n is 0.
  5. "Not applicable (&lt;n>)", then one line per distinct reason: "&lt;topic ids joined by ', '>: &lt;reason>". Left out when n is 0.
  6. "To do (&lt;n>)", then one line per topic of record.unsettled_topics: "&lt;topic id>  &lt;title>  &lt;state>". Left out when n is 0.
  7. "Keys written to harness.yaml: &lt;keys joined by ', '>", or "Keys written to harness.yaml: none". Names only, never values.
  8. "Technical coverage of the catalogue: &lt;asked> of &lt;total> topics asked", where asked counts the technical topics whose state is not PENDING.
  9. The next action line, the first that applies:
     - a confirmed record: "Next step: generate the specifications from the record, then run hscaffold init."
     - no topic holds any answer: "No question answered yet. Start with `/interview`."
     - unsettled topics: "To confirm: give a state to the &lt;n> topics still to do."
     - proposals: "To confirm: answer or accept the &lt;n> proposals."
     - otherwise: "Every topic has a state. The record can be confirmed."
  10. When the status is not CONFIRMED: "The record is not confirmed: nothing is generated from it."
  Each state is shown as a word. There is no keys line.

Module hscaffold.modules.setup.interviews.reports.interview_report: class InterviewReport.
- CONFIG_FILE: ClassVar[str] = "harness.yaml"
- LOADING: ClassVar[str] = "Reading {path}..."
- def __init__(self, roots: ScopeRoots, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. ScopeRoots comes from hscaffold.models.lifecycle.roots.roots. The record is roots.project / InterviewRecordFile.RECORD_PATH.
- def keys_written(self, record: InterviewRecord) -> List[str]: the harness keys of the record's ANSWERED answers that roots.project/harness.yaml holds at their dotted path, sorted, each once. [] when the file is missing.
- def report(self) -> ExitCode
  - Works with or without a terminal, and never writes a file.
  - Prints LOADING with the record path, then reads the record with InterviewRecordFile().read. SEInterviewRecordMissing, SEInterviewRecordConflicted and SEInterviewRecordUnparsable propagate, and then no count is printed.
  - Then calls InterviewReportScreen(console).display(record, InterviewRecordFile.RECORD_PATH, self.keys_written(record)).
  - Returns ExitCode.SUCCESS when the record is CONFIRMED or record.is_confirmable is True, else ExitCode.FAILURE.

### <a id="k16"></a>K16: Resume a paused interview at its next question

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K14](#k14), [K15](#k15) | [K19](#k19), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/interviews/resumes/__init__.py`
- `src/hscaffold/modules/setup/interviews/resumes/interview_resume.py`

**Done when:** `uv run pytest tests/setup/interviews/resumes -n 2` passes. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/modules/setup/interviews` and `uv run mypy src/hscaffold` pass.

**Brief:**

Make the tests of K06 pass. Create the package `hscaffold.modules.setup.interviews.resumes` (an empty `__init__.py`) and `InterviewResume` (UC-F11-04).

It reads the record with `InterviewRecordFile.read` (K13), shows the coverage with `InterviewReportScreen` and `InterviewReport.keys_written` (K15), carries the keys with `InterviewKeyCarrier.carry` (K14), and names the next question from the `QuestionSource`.

Rules:
- The record is the only state: never write `INTERVIEW.md` during a resume, so that the earlier answers stay byte for byte the same.
- Refuse without a terminal, as `Interview.interview` does, with `SETerminalNonInteractiveError`.
- Never log an answer's text.
- The sub-flows build their helpers without passing a logger (AGENT.md, Logging).

Applies to:
- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md
- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md
- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md
- S-F11-02: docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md
- the reliability measures: docs/specs/05-non-functional/reliability-and-repeatability.md

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.resumes.interview_resume: class InterviewResume.
- ClassVar[str] texts:
  - NON_INTERACTIVE = "Resuming the interview needs a person: run it in a terminal."
  - CONFIRMED = "The interview is confirmed. Revisit a topic with hscaffold interview --topic &lt;id>."
  - LAST_ANSWER = "Last answer: {answer} on {on}."
  - NEXT_QUESTION = "Next question: {question} {text}"
  - NEXT_TOPIC = "Next topic: {topic} {title}"
  - ALL_STATED = "Every topic has a state: review the record with hscaffold interview --review."
  - WROTE_KEY = "Wrote {key} to harness.yaml."
  - DIFFERENT_KEY = "harness.yaml and the record differ on {key}: change harness.yaml, or revisit its topic with hscaffold interview --topic."
  - NEXT_STEP = "Next: start the interview skill in {tool}."
- def __init__(self, roots: ScopeRoots, source: Optional[QuestionSource] = None, tool: Optional[AiToolId] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. QuestionSource comes from hscaffold.modules.setup.interviews.sources.interview_source and AiToolId from hscaffold.models.config.ai_tools.enums.
- def next_topic(self, record: InterviewRecord) -> Optional[InterviewTopic]: the first IN_PROGRESS topic in record order, else the first PENDING one, else the first TO_REVIEW one, else None.
- def next_question(self, record: InterviewRecord) -> Optional[InterviewQuestion]: among source.questions(next_topic.id), the first whose id has no answer in the topic in state ANSWERED, OPEN or NOT_APPLICABLE. A PROPOSED answer is still to ask. None when there is no source, no next topic or no such question.
- def resume(self) -> ExitCode
  - With no terminal (console.probe.is_interactive() is False), raises SETerminalNonInteractiveError (hscaffold.terminal.exceptions) with NON_INTERACTIVE, and reads and writes nothing.
  - Reads roots.project / InterviewRecordFile.RECORD_PATH with InterviewRecordFile().read. Its errors propagate and nothing is written.
  - A CONFIRMED record: prints CONFIRMED, returns ExitCode.SUCCESS and writes nothing.
  - Otherwise, in this order:
    1. Calls InterviewReportScreen(console).display(record, InterviewRecordFile.RECORD_PATH, InterviewReport(roots, console).keys_written(record)).
    2. Calls InterviewKeyCarrier().carry(record, roots.project), and prints WROTE_KEY for each key written and DIFFERENT_KEY for each difference.
    3. Prints LAST_ANSWER for the latest ANSWERED answer by date (on a tie, the last in record order). Left out when there is none.
    4. When next_question gives a question: one line "  &lt;answer id>  &lt;answer text or reason>  &lt;state>" per answer already in its topic, then NEXT_QUESTION. Else NEXT_TOPIC when next_topic gives a topic. Else ALL_STATED.
    5. NEXT_STEP, with self.tool or else the record's ai_tool.
  - Never writes INTERVIEW.md: the record is byte for byte the same after a resume. Returns ExitCode.SUCCESS.

### <a id="k17"></a>K17: Revisit a topic: new answer, old one kept in its history, record back in review

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K07](#k07), [K14](#k14) | [K19](#k19), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/interviews/revisits/__init__.py`
- `src/hscaffold/modules/setup/interviews/revisits/interview_revisit.py`

**Done when:** `uv run pytest tests/setup/interviews/revisits -n 2` passes. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/modules/setup/interviews` and `uv run mypy src/hscaffold` pass.

**Brief:**

Make the tests of K07 pass. Create the package `hscaffold.modules.setup.interviews.revisits` (an empty `__init__.py`) and `InterviewRevisit` (UC-F11-06).

It builds on:
- `InterviewRecordFile.read` and `InterviewRecordFile.write` (K13);
- `InterviewKeyCarrier.carry` with `overwrite` (K14);
- the model fields `InterviewAnswer.history`, `confirmed_by` and `confirmed_on` (K11);
- the existing errors `SEInterviewTopicUnknown` and `SEInterviewOptionUnknown`.

The old answer is never deleted, only moved into the history. A harness answer is validated and written to `harness.yaml` before the record, so that an invalid value changes neither file. Keeping the current answer writes nothing (REQ-T01-03). Do not set dependent topics to `to-review`: the catalogue of T2.10 has no `depends-on` (assumption of the plan). Use `difflib` for the nearest topics. Never log an answer's text.

Applies to:
- UC-F11-06: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md
- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md
- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md
- E-F11-04: docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md
- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md
- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.revisits.interview_revisit: class InterviewRevisit.
- NEAREST_MAX: ClassVar[int] = 3
- NEXT_STEP: ClassVar[str] = "Next: start the interview skill in {tool} to revisit {topic}."
- def __init__(self, roots: ScopeRoots, tool: Optional[AiToolId] = None, today: Optional[date] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. today defaults to date.today().
- def nearest(self, record: InterviewRecord, topic_id: str) -> List[str]: up to NEAREST_MAX entries "&lt;id> &lt;title>" of the record's topics closest to topic_id, closest first. It uses difflib.get_close_matches on the ids, then on the titles.
- def revise(self, record: InterviewRecord, question: InterviewQuestion, answer: str, person: str, on: date) -> InterviewRecord
  - Raises SEInterviewTopicUnknown when the record lacks question.topic_id, and SEInterviewOptionUnknown when answer is blank.
  - answer is an option id when the question offers it: the new answer then holds option=&lt;id>, answer=&lt;option label> and source=&lt;option.proposed_from>. Otherwise it is a typed text: option "free", answer stripped.
  - When the question's current answer is ANSWERED with the same option and the same answer text, returns the record given, unchanged (the same object).
  - Otherwise the new answer (state ANSWERED, given_by person, on, harness_key question.harness_key) replaces the current one. Its history is the current answer's history followed by the current answer itself with an empty history, oldest first. The topic is ANSWERED with no reason. The record's status becomes IN_REVIEW, with confirmed_by and confirmed_on None.
- def save(self, question: InterviewQuestion, answer: str, person: str) -> bool
  - Reads the record of roots.project with InterviewRecordFile().read and calls revise with self.today. When the record is unchanged, returns False and writes nothing.
  - Otherwise, when question.harness_key is set, it first carries the keys with InterviewKeyCarrier().carry(new_record, roots.project, overwrite=[question.harness_key]). An invalid value (SEHarnessFileKeyInvalid) therefore changes neither file. Then it writes the record with InterviewRecordFile().write and returns True.
- def show(self, topic_id: str) -> ExitCode
  - With no terminal, raises SETerminalNonInteractiveError and reads and writes nothing.
  - Reads the record. A topic the record lacks raises SEInterviewTopicUnknown whose cause is "Invalid topic: &lt;topic_id!r>." and whose action names nearest(record, topic_id). Nothing is written.
  - Otherwise prints "&lt;id> &lt;title>   state: &lt;state>", then one line per answer: "&lt;answer id>  &lt;question>  &lt;answer text or reason>  &lt;state>  &lt;given_by, or proposed_by: source>  &lt;ISO date>". For an answer with a history it adds "  earlier answers: &lt;n>". Then it prints NEXT_STEP with self.tool or else the record's ai_tool. Writes nothing and returns ExitCode.SUCCESS.

### <a id="k18"></a>K18: Review and confirm the interview record

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K08](#k08), [K14](#k14), [K15](#k15) | [K19](#k19), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/interviews/reviews/__init__.py`
- `src/hscaffold/modules/setup/interviews/reviews/interview_review.py`

**Done when:** `uv run pytest tests/setup/interviews/reviews -n 2` passes. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/modules/setup/interviews` and `uv run mypy src/hscaffold` pass.

**Brief:**

Make the tests of K08 pass. Create the package `hscaffold.modules.setup.interviews.reviews` (an empty `__init__.py`) and `InterviewReview` (UC-F11-05).

It builds on:
- `InterviewRecordFile.read` and `InterviewRecordFile.write` (K13);
- `InterviewReportScreen` and `InterviewReport.keys_written` (K15);
- `InterviewKeyCarrier.differences` (K14);
- `record.is_confirmable` and the confirmation fields (K11);
- the errors `SEInterviewRecordUnsettled` and `SEInterviewConfirmerMissing` (K13).

Confirming is a person's act. It works only in a terminal and asks the person through `console.read`; the agent never confirms. A record with unsettled topics, proposals or a difference with `harness.yaml` is never confirmed. The review writes nothing in that case, and the record's answers never change. A review run twice with no change leaves the file byte for byte the same (REQ-T01-03).

Applies to:
- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md
- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md
- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md
- E-F11-01: docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md
- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.reviews.interview_review: class InterviewReview.
- ClassVars:
  - CONFIRM_QUESTION: ClassVar[str] = "Confirm the record? (yes/no)"
  - NAME_QUESTION: ClassVar[str] = "Name of the person who confirms:"
  - YES: ClassVar[Tuple[str, ...]] = ("y", "yes")
  - NON_INTERACTIVE: ClassVar[str] = "Confirming the interview record needs a person: run it in a terminal."
  - ALREADY_CONFIRMED: ClassVar[str] = "The record is confirmed on {on} by {name}."
  - NOT_YET: ClassVar[str] = "The record cannot be confirmed yet."
  - DIFFERENT_KEY: ClassVar[str] = "harness.yaml and the record differ on {key}: change harness.yaml, or revisit its topic with hscaffold interview --topic."
  - STAYS: ClassVar[str] = "The record stays in review."
  - NO_NAME: ClassVar[str] = "A confirmation needs the name of the person who confirms."
  - CONFIRMED: ClassVar[str] = "Confirmed {path} on {on} by {name}."
  - NEXT_STEP: ClassVar[str] = "Next step: generate the specifications from the record, then run hscaffold init."
- def __init__(self, roots: ScopeRoots, today: Optional[date] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. today defaults to date.today().
- def confirm(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord
  - Raises SEInterviewRecordUnsettled when record.is_confirmable is False. Its cause names the unsettled topic ids, or the number of proposals left.
  - Raises SEInterviewConfirmerMissing when person is blank.
  - Returns the record with status CONFIRMED, confirmed_by set to person stripped, and confirmed_on set to on.
- def review(self) -> ExitCode
  - With no terminal, raises SETerminalNonInteractiveError with NON_INTERACTIVE, and reads and writes nothing.
  - Reads the record with InterviewRecordFile().read; its errors propagate. An already CONFIRMED record: prints ALREADY_CONFIRMED, returns SUCCESS and writes nothing.
  - Calls InterviewReportScreen(console).display(record, InterviewRecordFile.RECORD_PATH, InterviewReport(roots, console).keys_written(record)).
  - Unsettled topics or proposals: prints NOT_YET, returns ExitCode.FAILURE and writes nothing.
  - InterviewKeyCarrier().differences(record, roots.project) is not empty: prints DIFFERENT_KEY per key, returns ExitCode.FAILURE and writes nothing.
  - Otherwise writes the record with status IN_REVIEW, unless it already is in review, then asks CONFIRM_QUESTION with console.read. An answer not in YES (case and surrounding spaces ignored), or None, prints STAYS and returns ExitCode.SUCCESS.
  - On yes, asks NAME_QUESTION. A blank or None name prints NO_NAME and returns ExitCode.FAILURE, and the record stays in review.
  - Otherwise writes confirm(record, name, self.today) with InterviewRecordFile().write, prints CONFIRMED and NEXT_STEP, and returns ExitCode.SUCCESS.
  - A review run twice with no change leaves the file byte for byte the same.

### <a id="k19"></a>K19: Dispatch the interview modes in the interview module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K09](#k09), [K10](#k10), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18) | [K20](#k20), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/interviews/interview.py`

**Done when:** `uv run pytest tests/setup/interviews -n 2` passes. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/modules/setup/interviews` and `uv run mypy src/hscaffold` pass.

**Brief:**

Make the module part of the tests of K09 pass, and the end-to-end tests of K10 that do not need the command. Add `dispatch` and `RESUME_OFFER` to `Interview` in src/hscaffold/modules/setup/interviews/interview.py:
- `dispatch` branches on the four modes and builds `InterviewReport` (K15), `InterviewResume` (K16), `InterviewRevisit` (K17) or `InterviewReview` (K18) from its own attributes, without passing a logger;
- `interview()` prints `RESUME_OFFER` after `RECORD_KEPT` when the record exists.

The command class may hold no branch, so this module is where the modes are chosen. Keep the existing behaviour of `interview()` otherwise.

Applies to:
- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md
- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md
- UC-F11-06: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md
- UC-F11-07: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md
- S-F11-02: docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md
- the repository layout: docs/specs/03-technical/repository-layout.md

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.interview: class Interview. Its constructor (roots, engine_version, tool, source, today, toolset, console, logger) and interview() are unchanged. It gains:
- RESUME_OFFER: ClassVar[str] = "Resume it with hscaffold interview --resume, or review it with hscaffold interview --review."
- def dispatch(self, report: bool = False, resume: bool = False, review: bool = False, topic: Optional[str] = None) -> ExitCode
  - When more than one of report, resume, review and topic (not None) is given, raises SEInterviewOptionsConflict (exit 2), and reads and writes nothing.
  - When none is given, returns self.interview().
  - report: returns InterviewReport(self.roots, self.console).report().
  - resume: returns InterviewResume(self.roots, self.source, self.tool, self.console).resume().
  - review: returns InterviewReview(self.roots, self.today, self.console).review().
  - topic: returns InterviewRevisit(self.roots, self.tool, self.today, self.console).show(topic).
- interview(): when the record already exists, prints RECORD_KEPT, then RESUME_OFFER.

Module hscaffold.commands.interviews.interview: class InterviewCommand(LifecycleCommand). NAME, HELP, TOOL_HELP, __init__ and callback are unchanged. It gains:
- REPORT_HELP, RESUME_HELP, REVIEW_HELP and TOPIC_HELP: ClassVar[str], the help of each new option.
- def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option("--tool", help=InterviewCommand.TOOL_HELP)] = None, report: Annotated[bool, typer.Option("--report", help=InterviewCommand.REPORT_HELP)] = False, resume: Annotated[bool, typer.Option("--resume", help=InterviewCommand.RESUME_HELP)] = False, review: Annotated[bool, typer.Option("--review", help=InterviewCommand.REVIEW_HELP)] = False, topic: Annotated[Optional[str], typer.Option("--topic", help=InterviewCommand.TOPIC_HELP)] = None) -> None
  - Holds no logic: code = Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).dispatch(report, resume, review, topic), then self._leave(ctx, code).
- `hscaffold interview --report` runs without a terminal and exits 0 or 1. The other modes exit 2 without a terminal, as `hscaffold interview` does.

### <a id="k20"></a>K20: The --report, --resume, --review and --topic options of hscaffold interview

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K09](#k09), [K10](#k10), [K19](#k19) | [K24](#k24), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/commands/interviews/interview.py`

**Done when:** `uv run pytest tests/setup/commands/test_interview.py tests/e2e/interviews -n 2` passes. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/commands` and `uv run mypy src/hscaffold` pass.

**Brief:**

Make the command tests of K09 and the end-to-end tests of K10 pass. In `InterviewCommand`, add the four Typer options and their help texts, and call `Interview(...).dispatch(report, resume, review, topic)` (K19).

The class holds no logic, as AGENT.md requires (Harness-Scaffold section): no branch, loop, `try`, `with` or comprehension; its one `if` is the logger default. Typer is imported only in `src/hscaffold/commands/`. The folder src/hscaffold/commands already holds five Python files; this task adds none and changes only commands/interviews/interview.py.

Applies to:
- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md
- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md
- UC-F11-06: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md
- S-F11-02: docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md
- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md
- the repository layout: docs/specs/03-technical/repository-layout.md

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.interview: class Interview. Its constructor (roots, engine_version, tool, source, today, toolset, console, logger) and interview() are unchanged. It gains:
- RESUME_OFFER: ClassVar[str] = "Resume it with hscaffold interview --resume, or review it with hscaffold interview --review."
- def dispatch(self, report: bool = False, resume: bool = False, review: bool = False, topic: Optional[str] = None) -> ExitCode
  - When more than one of report, resume, review and topic (not None) is given, raises SEInterviewOptionsConflict (exit 2), and reads and writes nothing.
  - When none is given, returns self.interview().
  - report: returns InterviewReport(self.roots, self.console).report().
  - resume: returns InterviewResume(self.roots, self.source, self.tool, self.console).resume().
  - review: returns InterviewReview(self.roots, self.today, self.console).review().
  - topic: returns InterviewRevisit(self.roots, self.tool, self.today, self.console).show(topic).
- interview(): when the record already exists, prints RECORD_KEPT, then RESUME_OFFER.

Module hscaffold.commands.interviews.interview: class InterviewCommand(LifecycleCommand). NAME, HELP, TOOL_HELP, __init__ and callback are unchanged. It gains:
- REPORT_HELP, RESUME_HELP, REVIEW_HELP and TOPIC_HELP: ClassVar[str], the help of each new option.
- def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option("--tool", help=InterviewCommand.TOOL_HELP)] = None, report: Annotated[bool, typer.Option("--report", help=InterviewCommand.REPORT_HELP)] = False, resume: Annotated[bool, typer.Option("--resume", help=InterviewCommand.RESUME_HELP)] = False, review: Annotated[bool, typer.Option("--review", help=InterviewCommand.REVIEW_HELP)] = False, topic: Annotated[Optional[str], typer.Option("--topic", help=InterviewCommand.TOPIC_HELP)] = None) -> None
  - Holds no logic: code = Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).dispatch(report, resume, review, topic), then self._leave(ctx, code).
- `hscaffold interview --report` runs without a terminal and exits 0 or 1. The other modes exit 2 without a terminal, as `hscaffold interview` does.

### <a id="k23"></a>K23: README of the setup module: check, report, resume, revisit, review and keys

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/README.md`
- `src/hscaffold/modules/setup/.graphify/graph.svg`
- `src/hscaffold/modules/setup/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/modules/setup` prints nothing.

**Brief:**

Update src/hscaffold/modules/setup/README.md, in its Status note, overview, business logic, how it works, structure and usage, for the new parts of the requirements interview:
- reading the record (`InterviewRecordFile.read`);
- the check and coverage report (`InterviewReport`, `InterviewReportScreen`, S-F11-02);
- the resume (`InterviewResume`);
- the revisit (`InterviewRevisit`);
- the review and confirmation (`InterviewReview`);
- the carrying of the technical answers into `harness.yaml` (`InterviewKeyCarrier`);
- `Interview.dispatch`.

Add a Mermaid diagram of the record's life (draft, in-review, confirmed, back to in-review after a revisit) and of the answers flowing into `harness.yaml` and the wizard. State the plan's assumptions that the specifications leave open: keys carried only for the sections the wizard reads, differences listed rather than settled, no write of the record on resume. Follow the shape of the `readme` skill (.claude/skills/readme/).

Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/modules/setup`. Leave src/hscaffold/modules/README.md and src/hscaffold/README.md to the integration: they are containers.

Applies to:
- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md
- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md
- UC-F11-06: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md
- UC-F11-07: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md
- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md
- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md
- FL-F11-02: docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md
- S-F11-02: docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md
- the repository layout: docs/specs/03-technical/repository-layout.md

### <a id="k24"></a>K24: README of the commands: the new options of hscaffold interview

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K20](#k20) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/commands/README.md`
- `src/hscaffold/commands/.graphify/graph.svg`
- `src/hscaffold/commands/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/commands` prints nothing.

**Brief:**

Update src/hscaffold/commands/README.md with the new options of `hscaffold interview`:
- `--report`: prints the coverage report and exits 0, or 1 when the record cannot be confirmed; it runs without a terminal and changes nothing;
- `--resume`, `--review` and `--topic <id>`: these need a terminal;
- the options cannot be combined: two at once exit 2.

Give usage examples and keep the shape of the `readme` skill (.claude/skills/readme/), with its Mermaid diagram showing the command calling `Interview.dispatch`. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/commands`.

Applies to:
- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md
- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md
- UC-F11-06: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md
- S-F11-02: docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md

### <a id="k25"></a>K25: README of the end-to-end tests: the interview flow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K10](#k10), [K20](#k20) | none |

**Files** (only this task may change them in its wave):

- `tests/e2e/README.md`
- `tests/e2e/.graphify/graph.svg`
- `tests/e2e/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder tests/e2e` prints nothing.

**Brief:**

Update tests/e2e/README.md for the new folder tests/e2e/interviews/, beside generations/. Explain what each test of tests/e2e/interviews/test_interview_flow.py proves, mapped to the six acceptance criteria of T2.12:
- the check names a topic with no state;
- the coverage is shown;
- a killed interview resumes at its next question;
- a revisit keeps the old answer in its history;
- the keys of a scripted interview are skipped by `hscaffold init`;
- an unconfirmed record is reported.

Also say how to run the tests (`uv run pytest tests/e2e/interviews -n 2`). Keep the shape of the `readme` skill (.claude/skills/readme/). Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder tests/e2e`.

Applies to:
- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md
- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md
- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md
- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md
- UC-F11-06: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the answer history and the record confirmation in the interview models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/interviews/answers/test_answer.py",
      "tests/models/interviews/records/test_record.py"
    ],
    "brief": "Write the tests, before the code, of the model changes that the resume, the revisit and the confirmation need. Extend the existing `TestInterviewAnswer` and `TestInterviewRecord` classes in their files; keep the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`) and extend them for the new fields.\n\nTest:\n- the `history` of an answer: its default is an empty list, `None` becomes `[]`, a non-list is refused with `SEInterviewAnswerInvalidHistory`, an entry with another id or with its own history is refused, and a round trip through `model_dump(mode=\"json\", by_alias=True)` keeps it;\n- `confirmed-by` and `confirmed-on` of the record: their kebab-case keys, a blank name refused, a datetime or a bad ISO string refused, and the rule that a `confirmed` record has both and any other status has neither (`SEInterviewRecordInvalidConfirmation`);\n- `unsettled_topics` returns the `pending`, `in-progress` and `to-review` topics in record order;\n- `is_confirmable` is False with no topic, with an unsettled topic or with a proposal, and True when every topic is answered, open or not applicable with its reason (BR-F11-01).\n\nApplies to:\n- E-F11-01 Interview record: docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md\n- E-F11-03 Topic: docs/specs/02-functional/f11-requirements-interview/data/e-f11-03-topic.md\n- E-F11-04 Answer: docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md\n- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md\n- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md\n\nUse `pytest.raises` with the specific exception. Use no mock and add no `__init__.py`, following the Tests section of AGENT.md.\n\nInterface (the tests and the code meet on it): Module hscaffold.models.interviews.answers.answer: class InterviewAnswer(BaseModel). The existing fields stay unchanged (id, question, answer, option, state, given_by, proposed_by, source, on, harness_key, reason; frozen, extra forbidden, kebab-case aliases). It gains:\n- history: List[InterviewAnswer] = Field(default=[], description=\"The earlier answers of this question, oldest first.\"), dumped under the key \"history\".\n- @field_validator(\"history\", mode=\"before\") def validate_history(cls, value: JsonValue) -> JsonValue: None becomes []; a value that is not a list raises SEInterviewAnswerInvalidHistory.\n- @model_validator(mode=\"after\") def validate_history_entries(self) -> InterviewAnswer: every history entry has the same id as the answer and an empty history of its own, else SEInterviewAnswerInvalidHistory.\n\nPackage hscaffold.models.interviews.answers.exceptions (re-exports, sorted __all__) adds SEInterviewAnswerInvalidHistory(SEInvalidInterviewAnswerException), defined in interview_answer_exceptions.py.\n\nModule hscaffold.models.interviews.records.record: class InterviewRecord(BaseModel). The existing fields and properties stay unchanged (project_name, status, catalogue_version, started, ai_tool, topics, decisions, proposals, open_topics, not_applicable_topics, topic()). It gains:\n- confirmed_by: Optional[str] = Field(default=None, description=\"The person who confirmed the record.\"), alias \"confirmed-by\".\n- confirmed_on: Optional[date] = Field(default=None, description=\"The date the record was confirmed.\"), alias \"confirmed-on\".\n- @field_validator(\"confirmed_by\", mode=\"before\") def validate_confirmed_by(cls, value: JsonValue) -> Optional[str]: None stays None; otherwise a non-empty string, stripped, else SEInterviewRecordInvalidConfirmedBy.\n- @field_validator(\"confirmed_on\", mode=\"before\") def validate_confirmed_on(cls, value: JsonValue) -> Optional[date]: None stays None; a date that is not a datetime, or an ISO 8601 date string; anything else raises SEInterviewRecordInvalidConfirmedOn.\n- @model_validator(mode=\"after\") def validate_confirmation(self) -> InterviewRecord: status RecordStatus.CONFIRMED needs both confirmed_by and confirmed_on; any other status needs both None; else SEInterviewRecordInvalidConfirmation.\n- @property def unsettled_topics(self) -> List[InterviewTopic]: the topics whose state is TopicState.PENDING, IN_PROGRESS or TO_REVIEW, in record order.\n- @property def is_confirmable(self) -> bool: True when the record has at least one topic, no unsettled topic and no proposal (self.proposals empty).\n\nPackage hscaffold.models.interviews.records.exceptions (re-exports, sorted __all__) adds SEInterviewRecordInvalidConfirmation, SEInterviewRecordInvalidConfirmedBy and SEInterviewRecordInvalidConfirmedOn, each a subclass of SEInvalidInterviewRecordException, defined in interview_record_exceptions.py.",
    "done_when": "`uv run ruff check tests/models/interviews` passes. `uv run pytest tests/models/interviews -n 2` fails only on the names of the interface that do not exist yet (ImportError or AttributeError), never on a syntax or fixture error.",
    "interface": "Module hscaffold.models.interviews.answers.answer: class InterviewAnswer(BaseModel). The existing fields stay unchanged (id, question, answer, option, state, given_by, proposed_by, source, on, harness_key, reason; frozen, extra forbidden, kebab-case aliases). It gains:\n- history: List[InterviewAnswer] = Field(default=[], description=\"The earlier answers of this question, oldest first.\"), dumped under the key \"history\".\n- @field_validator(\"history\", mode=\"before\") def validate_history(cls, value: JsonValue) -> JsonValue: None becomes []; a value that is not a list raises SEInterviewAnswerInvalidHistory.\n- @model_validator(mode=\"after\") def validate_history_entries(self) -> InterviewAnswer: every history entry has the same id as the answer and an empty history of its own, else SEInterviewAnswerInvalidHistory.\n\nPackage hscaffold.models.interviews.answers.exceptions (re-exports, sorted __all__) adds SEInterviewAnswerInvalidHistory(SEInvalidInterviewAnswerException), defined in interview_answer_exceptions.py.\n\nModule hscaffold.models.interviews.records.record: class InterviewRecord(BaseModel). The existing fields and properties stay unchanged (project_name, status, catalogue_version, started, ai_tool, topics, decisions, proposals, open_topics, not_applicable_topics, topic()). It gains:\n- confirmed_by: Optional[str] = Field(default=None, description=\"The person who confirmed the record.\"), alias \"confirmed-by\".\n- confirmed_on: Optional[date] = Field(default=None, description=\"The date the record was confirmed.\"), alias \"confirmed-on\".\n- @field_validator(\"confirmed_by\", mode=\"before\") def validate_confirmed_by(cls, value: JsonValue) -> Optional[str]: None stays None; otherwise a non-empty string, stripped, else SEInterviewRecordInvalidConfirmedBy.\n- @field_validator(\"confirmed_on\", mode=\"before\") def validate_confirmed_on(cls, value: JsonValue) -> Optional[date]: None stays None; a date that is not a datetime, or an ISO 8601 date string; anything else raises SEInterviewRecordInvalidConfirmedOn.\n- @model_validator(mode=\"after\") def validate_confirmation(self) -> InterviewRecord: status RecordStatus.CONFIRMED needs both confirmed_by and confirmed_on; any other status needs both None; else SEInterviewRecordInvalidConfirmation.\n- @property def unsettled_topics(self) -> List[InterviewTopic]: the topics whose state is TopicState.PENDING, IN_PROGRESS or TO_REVIEW, in record order.\n- @property def is_confirmable(self) -> bool: True when the record has at least one topic, no unsettled topic and no proposal (self.proposals empty).\n\nPackage hscaffold.models.interviews.records.exceptions (re-exports, sorted __all__) adds SEInterviewRecordInvalidConfirmation, SEInterviewRecordInvalidConfirmedBy and SEInterviewRecordInvalidConfirmedOn, each a subclass of SEInvalidInterviewRecordException, defined in interview_record_exceptions.py.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of writing interview keys to harness.yaml",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/config/test_harness_config_file.py"
    ],
    "brief": "Write the tests, before the code, of `HarnessConfigFile.write_keys`. It writes the technical answers that have a `harness.yaml` key into the file after validating them, so that the wizard does not ask them again. Add them to the existing `TestHarnessConfigFile` class in tests/config/test_harness_config_file.py, without changing its existing tests.\n\nTest, in `tmp_path`:\n- a missing file is created with only the keys given (`git.host: gitlab` gives `git: {host: gitlab}`, `languages: [python]`);\n- an existing file keeps its other keys and their order;\n- a dotted key merges into an existing mapping;\n- a second call with the same values returns False and leaves the file byte for byte the same (REQ-T01-03);\n- an invalid value (`git.host: nowhere`) raises `SEHarnessFileKeyInvalid`, whose cause names the key and the value, whose `EXIT_CODE` is `ExitCode.USAGE`, and nothing is written;\n- a top-level key that `HarnessConfig` does not have (`gui`) is refused;\n- a credential key is refused with `SEHarnessConfigCredential` and nothing is written;\n- a file that is not a mapping is refused;\n- the text uses UTF-8 and LF line ends.\n\nApplies to:\n- FL-F11-02: docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md\n- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md\n- E-F1-01: docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md\n- REQ-T01-02: docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md\n- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md\n- the reliability measures: docs/specs/05-non-functional/reliability-and-repeatability.md\n\nInterface (the tests and the code meet on it): Module hscaffold.config.harness_config_file: class HarnessConfigFile. load, read_data, validate, dump and write are unchanged. It gains:\n- def write_keys(self, values: Mapping[str, JsonValue], path: Path) -> bool\n  - values maps dotted keys of harness.yaml (\"git.host\", \"languages\", \"project.name\") to their values.\n  - Reads the file with read_data when it exists; otherwise, or for an empty file, starts from an empty mapping. A file that holds no mapping raises SEHarnessFileKeyInvalid.\n  - Sets each dotted key and creates the mappings on its path. Existing keys keep their order; new top-level keys are appended in the order given. A path through a value that is not a mapping raises SEHarnessFileKeyInvalid.\n  - Refuses a credential key anywhere in the result with SEHarnessConfigCredential (hscaffold.models.config.harness_config.exceptions). Its value is never logged.\n  - Validates each top-level section it changed against the field of HarnessConfig whose alias is that key (project, languages, git, project-management, ai-tools, modules). A top-level key that is not a HarnessConfig field, or a value the field's model refuses, raises SEHarnessFileKeyInvalid. Its cause reads \"Invalid <dotted key>: <value!r>.\" and its action says what is expected.\n  - Writes atomically, as write does: UTF-8, LF line ends, yaml.safe_dump with allow_unicode=True, default_flow_style=False, sort_keys=False, width=4096. It writes only when the data changed and returns True when the file was written. It returns False when the file already held every value, and the file is then left byte for byte the same.\n  - On any refusal nothing is written. SEHarnessFileUnwritable is raised as write raises it; SEHarnessFileUnparsable and SEHarnessFileUnreadable come from read_data.\n\nPackage hscaffold.config.exceptions (re-exports, sorted __all__) adds SEHarnessFileKeyInvalid(SEHarnessFileError), defined in harness_file_errors.py, with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (exit 2, REQ-T09-06).",
    "done_when": "`uv run ruff check tests/config` passes. `uv run pytest tests/config/test_harness_config_file.py -n 2` fails only on the names of the interface that do not exist yet; the existing tests still pass.",
    "interface": "Module hscaffold.config.harness_config_file: class HarnessConfigFile. load, read_data, validate, dump and write are unchanged. It gains:\n- def write_keys(self, values: Mapping[str, JsonValue], path: Path) -> bool\n  - values maps dotted keys of harness.yaml (\"git.host\", \"languages\", \"project.name\") to their values.\n  - Reads the file with read_data when it exists; otherwise, or for an empty file, starts from an empty mapping. A file that holds no mapping raises SEHarnessFileKeyInvalid.\n  - Sets each dotted key and creates the mappings on its path. Existing keys keep their order; new top-level keys are appended in the order given. A path through a value that is not a mapping raises SEHarnessFileKeyInvalid.\n  - Refuses a credential key anywhere in the result with SEHarnessConfigCredential (hscaffold.models.config.harness_config.exceptions). Its value is never logged.\n  - Validates each top-level section it changed against the field of HarnessConfig whose alias is that key (project, languages, git, project-management, ai-tools, modules). A top-level key that is not a HarnessConfig field, or a value the field's model refuses, raises SEHarnessFileKeyInvalid. Its cause reads \"Invalid <dotted key>: <value!r>.\" and its action says what is expected.\n  - Writes atomically, as write does: UTF-8, LF line ends, yaml.safe_dump with allow_unicode=True, default_flow_style=False, sort_keys=False, width=4096. It writes only when the data changed and returns True when the file was written. It returns False when the file already held every value, and the file is then left byte for byte the same.\n  - On any refusal nothing is written. SEHarnessFileUnwritable is raised as write raises it; SEHarnessFileUnparsable and SEHarnessFileUnreadable come from read_data.\n\nPackage hscaffold.config.exceptions (re-exports, sorted __all__) adds SEHarnessFileKeyInvalid(SEHarnessFileError), defined in harness_file_errors.py, with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (exit 2, REQ-T09-06).",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of reading the interview record and of the new interview errors",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/interviews/records/test_interview_record_file.py",
      "tests/setup/interviews/exceptions/test_interview_errors.py"
    ],
    "brief": "Write the tests, before the code, of `InterviewRecordFile.read` and of the record's new header lines. Extend the existing `TestInterviewRecordFile` without changing what its existing tests assert: a record with no history and no confirmation is still written byte for byte as before. Also extend the existing test class of tests/setup/interviews/exceptions/test_interview_errors.py for the six new errors: each subclasses `SEInterviewError`, has its `EXIT_CODE`, and is re-exported by the package.\n\nTest `read`:\n- it returns a record equal to the one written, including history and confirmation;\n- a missing file raises `SEInterviewRecordMissing`;\n- Git conflict markers raise `SEInterviewRecordConflicted`, whose cause names the line;\n- a file with no machine-readable block, broken YAML, or data the model refuses raises `SEInterviewRecordUnparsable`, whose cause names the file and the line;\n- `read` never changes the file.\n\nTest `to_text`:\n- a confirmed record shows `- confirmed-by:` and `- confirmed-on:` in its header and `CONFIRMED_NEXT_STEP` under `## Next step`;\n- an answer with no history has no `history` key in the block.\n\nBuild records with the existing `AnswerRecorder` and `tests/setup/interviews/sample_source.py`.\n\nApplies to:\n- E-F11-01: docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md\n- E-F11-04: docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md\n- UC-F11-04 (error flows 3): docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md\n- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md\n- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md\n\nInterface (the tests and the code meet on it): Package hscaffold.modules.setup.interviews.exceptions (re-exports, sorted __all__). Its file interview_errors.py adds these subclasses of SEInterviewError (constructor SEError(cause: str, action: str)), each with EXIT_CODE: ClassVar[ExitCode]:\n- SEInterviewConfirmerMissing: EXIT_CODE = ExitCode.USAGE. A confirmation with no name.\n- SEInterviewOptionsConflict: EXIT_CODE = ExitCode.USAGE. More than one of --report, --resume, --review and --topic.\n- SEInterviewRecordConflicted: EXIT_CODE = ExitCode.FAILURE. Git conflict markers in the record.\n- SEInterviewRecordMissing: EXIT_CODE = ExitCode.FAILURE. No record.\n- SEInterviewRecordUnparsable: EXIT_CODE = ExitCode.FAILURE. The record cannot be read or parsed; names the line and the reason.\n- SEInterviewRecordUnsettled: EXIT_CODE = ExitCode.FAILURE. A confirmation of a record that still has unsettled topics or proposals.\n\nModule hscaffold.modules.setup.interviews.records.interview_record_file: class InterviewRecordFile. RECORD_PATH (\"docs/INTERVIEW.md\"), BLOCK_NAME (\"interview-record\"), PROPOSED_MARK, EMPTY, NEXT_STEP, to_text and write are kept. It gains:\n- CONFIRMED_NEXT_STEP: ClassVar[str] = \"Generate the specifications from this record, then run hscaffold init.\"\n- CONFLICT_MARKERS: ClassVar[Tuple[str, ...]] = (\"<<<<<<< \", \"=======\", \">>>>>>> \")\n- def read(self, path: Path) -> InterviewRecord\n  - Raises SEInterviewRecordMissing when the path does not exist. Its action tells the person to start the interview with hscaffold interview.\n  - Raises SEInterviewRecordConflicted when a line starts with \"<<<<<<< \" or \">>>>>>> \", or is exactly \"=======\". Its cause names the file and the 1-based line. This is checked before parsing.\n  - Raises SEInterviewRecordUnparsable when the file cannot be read as UTF-8, holds no fenced ```yaml block whose top key is BLOCK_NAME, holds YAML that does not parse, or holds data InterviewRecord refuses (SEInvalidModelException or pydantic ValidationError). Its cause names the file, the 1-based line in the file (the YAML error's line, or else the block's first line) and the reason.\n  - Only reads, never writes. read(path) after write(path, record) returns a record equal to record.\n\nChanges to to_text(record):\n- When the record is confirmed, the header adds \"- confirmed-by: <name>\" and \"- confirmed-on: <ISO date>\" after \"- ai-tool: ...\".\n- The \"## Next step\" section holds CONFIRMED_NEXT_STEP when the record is confirmed, and NEXT_STEP otherwise.\n- In the machine-readable block, an answer whose history is empty has no \"history\" key. A record with no history and no confirmation is therefore written byte for byte as before this ticket.",
    "done_when": "`uv run ruff check tests/setup/interviews` passes. `uv run pytest tests/setup/interviews/records tests/setup/interviews/exceptions -n 2` fails only on the names of the interface that do not exist yet; the existing tests still pass.",
    "interface": "Package hscaffold.modules.setup.interviews.exceptions (re-exports, sorted __all__). Its file interview_errors.py adds these subclasses of SEInterviewError (constructor SEError(cause: str, action: str)), each with EXIT_CODE: ClassVar[ExitCode]:\n- SEInterviewConfirmerMissing: EXIT_CODE = ExitCode.USAGE. A confirmation with no name.\n- SEInterviewOptionsConflict: EXIT_CODE = ExitCode.USAGE. More than one of --report, --resume, --review and --topic.\n- SEInterviewRecordConflicted: EXIT_CODE = ExitCode.FAILURE. Git conflict markers in the record.\n- SEInterviewRecordMissing: EXIT_CODE = ExitCode.FAILURE. No record.\n- SEInterviewRecordUnparsable: EXIT_CODE = ExitCode.FAILURE. The record cannot be read or parsed; names the line and the reason.\n- SEInterviewRecordUnsettled: EXIT_CODE = ExitCode.FAILURE. A confirmation of a record that still has unsettled topics or proposals.\n\nModule hscaffold.modules.setup.interviews.records.interview_record_file: class InterviewRecordFile. RECORD_PATH (\"docs/INTERVIEW.md\"), BLOCK_NAME (\"interview-record\"), PROPOSED_MARK, EMPTY, NEXT_STEP, to_text and write are kept. It gains:\n- CONFIRMED_NEXT_STEP: ClassVar[str] = \"Generate the specifications from this record, then run hscaffold init.\"\n- CONFLICT_MARKERS: ClassVar[Tuple[str, ...]] = (\"<<<<<<< \", \"=======\", \">>>>>>> \")\n- def read(self, path: Path) -> InterviewRecord\n  - Raises SEInterviewRecordMissing when the path does not exist. Its action tells the person to start the interview with hscaffold interview.\n  - Raises SEInterviewRecordConflicted when a line starts with \"<<<<<<< \" or \">>>>>>> \", or is exactly \"=======\". Its cause names the file and the 1-based line. This is checked before parsing.\n  - Raises SEInterviewRecordUnparsable when the file cannot be read as UTF-8, holds no fenced ```yaml block whose top key is BLOCK_NAME, holds YAML that does not parse, or holds data InterviewRecord refuses (SEInvalidModelException or pydantic ValidationError). Its cause names the file, the 1-based line in the file (the YAML error's line, or else the block's first line) and the reason.\n  - Only reads, never writes. read(path) after write(path, record) returns a record equal to record.\n\nChanges to to_text(record):\n- When the record is confirmed, the header adds \"- confirmed-by: <name>\" and \"- confirmed-on: <ISO date>\" after \"- ai-tool: ...\".\n- The \"## Next step\" section holds CONFIRMED_NEXT_STEP when the record is confirmed, and NEXT_STEP otherwise.\n- In the machine-readable block, an answer whose history is empty has no \"history\" key. A record with no history and no confirmation is therefore written byte for byte as before this ticket.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of carrying the technical answers into harness.yaml",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/interviews/keys/test_interview_key_carrier.py"
    ],
    "brief": "Write the tests, before the code, of `InterviewKeyCarrier`. It turns the record's answered technical answers that have a `harness.yaml` key into keys of `harness.yaml`, so that `hscaffold init` does not ask them again. Use one `TestInterviewKeyCarrier` class.\n\nBuild records with the existing `AnswerRecorder` (`begin`, `choose`, `type_answer`, `propose`, `leave_open`) and `tests/setup/interviews/sample_source.py`, whose questions carry the keys `languages` (TT-01.1) and `git.host` (TT-02.1). Work in `tmp_path`.\n\nTest:\n- `values` maps an answered `languages` answer to `[\"python\"]` and `git.host` to `\"gitlab\"`;\n- proposed, open and not-applicable answers are never carried;\n- a key outside the sections the wizard reads (`gui`) and `ai-tools` are left out;\n- `carry` creates `harness.yaml` holding only those keys;\n- a second `carry` writes nothing and keeps the bytes;\n- a key `harness.yaml` holds with another value is returned as a difference and not written, unless it is in `overwrite`;\n- `differences` reads only;\n- an invalid value raises `SEHarnessFileKeyInvalid` and writes nothing;\n- `InterviewAnswers().read(folder)` (hscaffold.modules.setup.interviews.interview_answers) then lists the carried keys in `from_interview`, so the wizard skips them (BR-F11-07).\n\nApplies to:\n- FL-F11-02: docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md\n- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md\n- UC-F11-07 (error flow 5): docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md\n- E-F1-01: docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md\n- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.keys.interview_key_carrier: class InterviewKeyCarrier.\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- LIST_SECTIONS: ClassVar[Tuple[str, ...]] = (\"languages\",)\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def values(self, record: InterviewRecord) -> Dict[str, JsonValue]\n  - Gives one entry per harness key of the record's ANSWERED answers whose top-level section (the key before the first \".\") is in WizardAnswers.INTERVIEW_KEYS (hscaffold.models.setup.wizard_answers.wizard_answers). A list section other than LIST_SECTIONS is left out, so \"ai-tools\" is never carried.\n  - The value of an answer is its option when it has one other than AnswerRecorder.FREE_OPTION (\"free\"), else its answer text.\n  - \"languages\" maps to the list of those values, in record order, each once. Any other key maps to the value of its last answered answer in record order.\n  - Open, not-applicable and proposed answers are never carried.\n- def differences(self, record: InterviewRecord, folder: Path) -> List[str]\n  - Gives the keys of values(record) that folder/harness.yaml holds with another value, sorted. A missing file or a missing key is not a difference. Only reads.\n- def carry(self, record: InterviewRecord, folder: Path, overwrite: Sequence[str] = ()) -> Tuple[List[str], List[str]]\n  - Through HarnessConfigFile().write_keys, writes to folder/harness.yaml every key of values(record) the file lacks, and every key in overwrite whose value differs. A file that does not exist is created holding only those keys.\n  - Returns (the keys written, sorted; the differing keys not in overwrite, sorted). A differing key that is not in overwrite is never written.\n  - When there is nothing to write, the file is not touched.\n  - Raises SEHarnessFileKeyInvalid (hscaffold.config.exceptions) or SEHarnessConfigCredential, and then writes nothing.",
    "done_when": "`uv run ruff check tests/setup/interviews/keys` passes. `uv run pytest tests/setup/interviews/keys -n 2` fails only on the names of the interface that do not exist yet.",
    "interface": "Module hscaffold.modules.setup.interviews.keys.interview_key_carrier: class InterviewKeyCarrier.\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- LIST_SECTIONS: ClassVar[Tuple[str, ...]] = (\"languages\",)\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def values(self, record: InterviewRecord) -> Dict[str, JsonValue]\n  - Gives one entry per harness key of the record's ANSWERED answers whose top-level section (the key before the first \".\") is in WizardAnswers.INTERVIEW_KEYS (hscaffold.models.setup.wizard_answers.wizard_answers). A list section other than LIST_SECTIONS is left out, so \"ai-tools\" is never carried.\n  - The value of an answer is its option when it has one other than AnswerRecorder.FREE_OPTION (\"free\"), else its answer text.\n  - \"languages\" maps to the list of those values, in record order, each once. Any other key maps to the value of its last answered answer in record order.\n  - Open, not-applicable and proposed answers are never carried.\n- def differences(self, record: InterviewRecord, folder: Path) -> List[str]\n  - Gives the keys of values(record) that folder/harness.yaml holds with another value, sorted. A missing file or a missing key is not a difference. Only reads.\n- def carry(self, record: InterviewRecord, folder: Path, overwrite: Sequence[str] = ()) -> Tuple[List[str], List[str]]\n  - Through HarnessConfigFile().write_keys, writes to folder/harness.yaml every key of values(record) the file lacks, and every key in overwrite whose value differs. A file that does not exist is created holding only those keys.\n  - Returns (the keys written, sorted; the differing keys not in overwrite, sorted). A differing key that is not in overwrite is never written.\n  - When there is nothing to write, the file is not touched.\n  - Raises SEHarnessFileKeyInvalid (hscaffold.config.exceptions) or SEHarnessConfigCredential, and then writes nothing.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the interview check and of the coverage report screen S-F11-02",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/interviews/reports/test_interview_report.py",
      "tests/setup/interviews/reports/screens/test_interview_report_screen.py"
    ],
    "brief": "Write the tests, before the code, of the interview check (`hscaffold interview --report`) and of its screen S-F11-02. This ticket changes no front end, so the screen is a terminal screen: test one case per state of its screen page (Loading, Empty, Partial, Complete, Confirmed, Error), plus the narrow layout under 80 columns and plain output with `NO_COLOR`. Use one `TestInterviewReportScreen` class and one `TestInterviewReport` class.\n\nTo capture the output, build a `TerminalConsole(probe=ModeProbe(environment={\"NO_COLOR\": \"1\"}, stdout=stream, stdin=io.StringIO(\"\"), non_interactive=True))` that writes to an `io.StringIO`, as tests/e2e/generations/helpers.py does. Set `COLUMNS` in the environment for the narrow case. Build records with `AnswerRecorder` and `tests/setup/interviews/sample_source.py`, write them with `InterviewRecordFile().write` under `tmp_path/project/docs/INTERVIEW.md`, and use `ScopeRoots(project=..., home=...)`.\n\nTest:\n- `counts`: each topic is counted once, and the totals add up;\n- `display`: the lines and their order as pinned, lists left out when empty, reasons shown, and never a value of `harness.yaml` in the keys line;\n- `report`:\n  - acceptance criterion 1: a topic with no answer and no reason makes it return `ExitCode.FAILURE` and names the topic;\n  - acceptance criterion 2: a settled record shows the coverage and returns `SUCCESS`;\n  - acceptance criterion 6: a record that is not confirmed prints \"The record is not confirmed: nothing is generated from it.\";\n  - it works without a terminal and never changes a file;\n  - an unparsable record raises `SEInterviewRecordUnparsable` with no counts printed;\n  - a missing record raises `SEInterviewRecordMissing`.\n\nApplies to:\n- S-F11-02: docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md\n- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md\n- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md\n- E-F11-03: docs/specs/02-functional/f11-requirements-interview/data/e-f11-03-topic.md\n- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.reports.screens.interview_report_screen: class InterviewReportScreen.\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. TerminalConsole comes from hscaffold.terminal.consoles.console; each line is printed with console.write.\n- def counts(self, record: InterviewRecord) -> Dict[str, Dict[str, int]]\n  - The keys are \"functional\", \"technical\" (the InterviewPart values) and \"total\". Each maps \"topics\", \"answered\", \"proposed\", \"open\", \"not-applicable\" and \"to-do\" to a count.\n  - Each topic counts once: ANSWERED counts as answered, OPEN as open, NOT_APPLICABLE as not-applicable. A topic in any other state counts as proposed when it holds a PROPOSED answer, and as to-do otherwise. \"topics\" is the sum.\n- def display(self, record: InterviewRecord, record_path: str, keys: Sequence[str]) -> None. It prints these lines, in this order:\n  1. \"Interview coverage   <project_name>   record: <record_path>   status: <status>\". The status is the status value, or \"confirmed on <ISO date> by <name>\" when the record is confirmed.\n  2. The table of counts. A heading line holds \"Part\", \"Topics\", \"Answered\", \"Proposed\", \"Open\", \"Not appl.\" and \"To do\", then one line each for \"Functional\", \"Technical\" and \"Total\". When the console's probe width is under 80 columns, each part is one line instead: \"<Part>: <topics> topics, answered <n>, proposed <n>, open <n>, not applicable <n>, to do <n>\".\n  3. \"Proposals to confirm (<n>)\", then one line per proposal: \"<answer id>  <question>  (Proposed, from <source, or else proposed_by>)\". Left out when n is 0.\n  4. \"Open topics (<n>)\", then one line per open topic: \"<topic id>  <title>  <reason>\". Left out when n is 0.\n  5. \"Not applicable (<n>)\", then one line per distinct reason: \"<topic ids joined by ', '>: <reason>\". Left out when n is 0.\n  6. \"To do (<n>)\", then one line per topic of record.unsettled_topics: \"<topic id>  <title>  <state>\". Left out when n is 0.\n  7. \"Keys written to harness.yaml: <keys joined by ', '>\", or \"Keys written to harness.yaml: none\". Names only, never values.\n  8. \"Technical coverage of the catalogue: <asked> of <total> topics asked\", where asked counts the technical topics whose state is not PENDING.\n  9. The next action line, the first that applies:\n     - a confirmed record: \"Next step: generate the specifications from the record, then run hscaffold init.\"\n     - no topic holds any answer: \"No question answered yet. Start with `/interview`.\"\n     - unsettled topics: \"To confirm: give a state to the <n> topics still to do.\"\n     - proposals: \"To confirm: answer or accept the <n> proposals.\"\n     - otherwise: \"Every topic has a state. The record can be confirmed.\"\n  10. When the status is not CONFIRMED: \"The record is not confirmed: nothing is generated from it.\"\n  Each state is shown as a word. There is no keys line.\n\nModule hscaffold.modules.setup.interviews.reports.interview_report: class InterviewReport.\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- LOADING: ClassVar[str] = \"Reading {path}...\"\n- def __init__(self, roots: ScopeRoots, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. ScopeRoots comes from hscaffold.models.lifecycle.roots.roots. The record is roots.project / InterviewRecordFile.RECORD_PATH.\n- def keys_written(self, record: InterviewRecord) -> List[str]: the harness keys of the record's ANSWERED answers that roots.project/harness.yaml holds at their dotted path, sorted, each once. [] when the file is missing.\n- def report(self) -> ExitCode\n  - Works with or without a terminal, and never writes a file.\n  - Prints LOADING with the record path, then reads the record with InterviewRecordFile().read. SEInterviewRecordMissing, SEInterviewRecordConflicted and SEInterviewRecordUnparsable propagate, and then no count is printed.\n  - Then calls InterviewReportScreen(console).display(record, InterviewRecordFile.RECORD_PATH, self.keys_written(record)).\n  - Returns ExitCode.SUCCESS when the record is CONFIRMED or record.is_confirmable is True, else ExitCode.FAILURE.",
    "done_when": "`uv run ruff check tests/setup/interviews/reports` passes. `uv run pytest tests/setup/interviews/reports -n 2` fails only on the names of the interface that do not exist yet.",
    "interface": "Module hscaffold.modules.setup.interviews.reports.screens.interview_report_screen: class InterviewReportScreen.\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. TerminalConsole comes from hscaffold.terminal.consoles.console; each line is printed with console.write.\n- def counts(self, record: InterviewRecord) -> Dict[str, Dict[str, int]]\n  - The keys are \"functional\", \"technical\" (the InterviewPart values) and \"total\". Each maps \"topics\", \"answered\", \"proposed\", \"open\", \"not-applicable\" and \"to-do\" to a count.\n  - Each topic counts once: ANSWERED counts as answered, OPEN as open, NOT_APPLICABLE as not-applicable. A topic in any other state counts as proposed when it holds a PROPOSED answer, and as to-do otherwise. \"topics\" is the sum.\n- def display(self, record: InterviewRecord, record_path: str, keys: Sequence[str]) -> None. It prints these lines, in this order:\n  1. \"Interview coverage   <project_name>   record: <record_path>   status: <status>\". The status is the status value, or \"confirmed on <ISO date> by <name>\" when the record is confirmed.\n  2. The table of counts. A heading line holds \"Part\", \"Topics\", \"Answered\", \"Proposed\", \"Open\", \"Not appl.\" and \"To do\", then one line each for \"Functional\", \"Technical\" and \"Total\". When the console's probe width is under 80 columns, each part is one line instead: \"<Part>: <topics> topics, answered <n>, proposed <n>, open <n>, not applicable <n>, to do <n>\".\n  3. \"Proposals to confirm (<n>)\", then one line per proposal: \"<answer id>  <question>  (Proposed, from <source, or else proposed_by>)\". Left out when n is 0.\n  4. \"Open topics (<n>)\", then one line per open topic: \"<topic id>  <title>  <reason>\". Left out when n is 0.\n  5. \"Not applicable (<n>)\", then one line per distinct reason: \"<topic ids joined by ', '>: <reason>\". Left out when n is 0.\n  6. \"To do (<n>)\", then one line per topic of record.unsettled_topics: \"<topic id>  <title>  <state>\". Left out when n is 0.\n  7. \"Keys written to harness.yaml: <keys joined by ', '>\", or \"Keys written to harness.yaml: none\". Names only, never values.\n  8. \"Technical coverage of the catalogue: <asked> of <total> topics asked\", where asked counts the technical topics whose state is not PENDING.\n  9. The next action line, the first that applies:\n     - a confirmed record: \"Next step: generate the specifications from the record, then run hscaffold init.\"\n     - no topic holds any answer: \"No question answered yet. Start with `/interview`.\"\n     - unsettled topics: \"To confirm: give a state to the <n> topics still to do.\"\n     - proposals: \"To confirm: answer or accept the <n> proposals.\"\n     - otherwise: \"Every topic has a state. The record can be confirmed.\"\n  10. When the status is not CONFIRMED: \"The record is not confirmed: nothing is generated from it.\"\n  Each state is shown as a word. There is no keys line.\n\nModule hscaffold.modules.setup.interviews.reports.interview_report: class InterviewReport.\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- LOADING: ClassVar[str] = \"Reading {path}...\"\n- def __init__(self, roots: ScopeRoots, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. ScopeRoots comes from hscaffold.models.lifecycle.roots.roots. The record is roots.project / InterviewRecordFile.RECORD_PATH.\n- def keys_written(self, record: InterviewRecord) -> List[str]: the harness keys of the record's ANSWERED answers that roots.project/harness.yaml holds at their dotted path, sorted, each once. [] when the file is missing.\n- def report(self) -> ExitCode\n  - Works with or without a terminal, and never writes a file.\n  - Prints LOADING with the record path, then reads the record with InterviewRecordFile().read. SEInterviewRecordMissing, SEInterviewRecordConflicted and SEInterviewRecordUnparsable propagate, and then no count is printed.\n  - Then calls InterviewReportScreen(console).display(record, InterviewRecordFile.RECORD_PATH, self.keys_written(record)).\n  - Returns ExitCode.SUCCESS when the record is CONFIRMED or record.is_confirmable is True, else ExitCode.FAILURE.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of resuming a paused interview",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/interviews/resumes/test_interview_resume.py"
    ],
    "brief": "Write the tests, before the code, of `InterviewResume` (UC-F11-04), in one `TestInterviewResume` class.\n\nBuild a record with `AnswerRecorder` and `tests/setup/interviews/sample_source.py`, write it with `InterviewRecordFile().write` under `tmp_path/project/docs/INTERVIEW.md`, and use `ScopeRoots(project=..., home=...)`. For the interactive cases, use a `TerminalConsole` over a `ModeProbe` whose stdin is interactive; follow how tests/setup/interviews/interview/conftest.py and tests/setup/wizards/wizard/conftest.py build their consoles.\n\nTest:\n- `next_topic`: an in-progress topic first, then the first pending one, then the first to-review one;\n- `next_question` skips answered questions and keeps a proposed one to ask;\n- `resume`, acceptance criterion 3: after one answer, the next question shown is the next one in the catalogue, and the record file is byte for byte unchanged;\n- the earlier answers of an in-progress topic are shown;\n- the coverage is shown;\n- answered keys are carried into `harness.yaml`, and a key changed by hand in `harness.yaml` is listed as a difference and not overwritten;\n- a confirmed record offers the revisit and writes nothing;\n- with no terminal, `SETerminalNonInteractiveError` is raised and nothing is read or written;\n- a record with conflict markers or an unparsable block raises its error and the file is unchanged;\n- with no source, the next topic is named.\n\nApplies to:\n- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md\n- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md\n- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md\n- S-F11-02: docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md\n- the reliability measures: docs/specs/05-non-functional/reliability-and-repeatability.md\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.resumes.interview_resume: class InterviewResume.\n- ClassVar[str] texts:\n  - NON_INTERACTIVE = \"Resuming the interview needs a person: run it in a terminal.\"\n  - CONFIRMED = \"The interview is confirmed. Revisit a topic with hscaffold interview --topic <id>.\"\n  - LAST_ANSWER = \"Last answer: {answer} on {on}.\"\n  - NEXT_QUESTION = \"Next question: {question} {text}\"\n  - NEXT_TOPIC = \"Next topic: {topic} {title}\"\n  - ALL_STATED = \"Every topic has a state: review the record with hscaffold interview --review.\"\n  - WROTE_KEY = \"Wrote {key} to harness.yaml.\"\n  - DIFFERENT_KEY = \"harness.yaml and the record differ on {key}: change harness.yaml, or revisit its topic with hscaffold interview --topic.\"\n  - NEXT_STEP = \"Next: start the interview skill in {tool}.\"\n- def __init__(self, roots: ScopeRoots, source: Optional[QuestionSource] = None, tool: Optional[AiToolId] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. QuestionSource comes from hscaffold.modules.setup.interviews.sources.interview_source and AiToolId from hscaffold.models.config.ai_tools.enums.\n- def next_topic(self, record: InterviewRecord) -> Optional[InterviewTopic]: the first IN_PROGRESS topic in record order, else the first PENDING one, else the first TO_REVIEW one, else None.\n- def next_question(self, record: InterviewRecord) -> Optional[InterviewQuestion]: among source.questions(next_topic.id), the first whose id has no answer in the topic in state ANSWERED, OPEN or NOT_APPLICABLE. A PROPOSED answer is still to ask. None when there is no source, no next topic or no such question.\n- def resume(self) -> ExitCode\n  - With no terminal (console.probe.is_interactive() is False), raises SETerminalNonInteractiveError (hscaffold.terminal.exceptions) with NON_INTERACTIVE, and reads and writes nothing.\n  - Reads roots.project / InterviewRecordFile.RECORD_PATH with InterviewRecordFile().read. Its errors propagate and nothing is written.\n  - A CONFIRMED record: prints CONFIRMED, returns ExitCode.SUCCESS and writes nothing.\n  - Otherwise, in this order:\n    1. Calls InterviewReportScreen(console).display(record, InterviewRecordFile.RECORD_PATH, InterviewReport(roots, console).keys_written(record)).\n    2. Calls InterviewKeyCarrier().carry(record, roots.project), and prints WROTE_KEY for each key written and DIFFERENT_KEY for each difference.\n    3. Prints LAST_ANSWER for the latest ANSWERED answer by date (on a tie, the last in record order). Left out when there is none.\n    4. When next_question gives a question: one line \"  <answer id>  <answer text or reason>  <state>\" per answer already in its topic, then NEXT_QUESTION. Else NEXT_TOPIC when next_topic gives a topic. Else ALL_STATED.\n    5. NEXT_STEP, with self.tool or else the record's ai_tool.\n  - Never writes INTERVIEW.md: the record is byte for byte the same after a resume. Returns ExitCode.SUCCESS.",
    "done_when": "`uv run ruff check tests/setup/interviews/resumes` passes. `uv run pytest tests/setup/interviews/resumes -n 2` fails only on the names of the interface that do not exist yet.",
    "interface": "Module hscaffold.modules.setup.interviews.resumes.interview_resume: class InterviewResume.\n- ClassVar[str] texts:\n  - NON_INTERACTIVE = \"Resuming the interview needs a person: run it in a terminal.\"\n  - CONFIRMED = \"The interview is confirmed. Revisit a topic with hscaffold interview --topic <id>.\"\n  - LAST_ANSWER = \"Last answer: {answer} on {on}.\"\n  - NEXT_QUESTION = \"Next question: {question} {text}\"\n  - NEXT_TOPIC = \"Next topic: {topic} {title}\"\n  - ALL_STATED = \"Every topic has a state: review the record with hscaffold interview --review.\"\n  - WROTE_KEY = \"Wrote {key} to harness.yaml.\"\n  - DIFFERENT_KEY = \"harness.yaml and the record differ on {key}: change harness.yaml, or revisit its topic with hscaffold interview --topic.\"\n  - NEXT_STEP = \"Next: start the interview skill in {tool}.\"\n- def __init__(self, roots: ScopeRoots, source: Optional[QuestionSource] = None, tool: Optional[AiToolId] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. QuestionSource comes from hscaffold.modules.setup.interviews.sources.interview_source and AiToolId from hscaffold.models.config.ai_tools.enums.\n- def next_topic(self, record: InterviewRecord) -> Optional[InterviewTopic]: the first IN_PROGRESS topic in record order, else the first PENDING one, else the first TO_REVIEW one, else None.\n- def next_question(self, record: InterviewRecord) -> Optional[InterviewQuestion]: among source.questions(next_topic.id), the first whose id has no answer in the topic in state ANSWERED, OPEN or NOT_APPLICABLE. A PROPOSED answer is still to ask. None when there is no source, no next topic or no such question.\n- def resume(self) -> ExitCode\n  - With no terminal (console.probe.is_interactive() is False), raises SETerminalNonInteractiveError (hscaffold.terminal.exceptions) with NON_INTERACTIVE, and reads and writes nothing.\n  - Reads roots.project / InterviewRecordFile.RECORD_PATH with InterviewRecordFile().read. Its errors propagate and nothing is written.\n  - A CONFIRMED record: prints CONFIRMED, returns ExitCode.SUCCESS and writes nothing.\n  - Otherwise, in this order:\n    1. Calls InterviewReportScreen(console).display(record, InterviewRecordFile.RECORD_PATH, InterviewReport(roots, console).keys_written(record)).\n    2. Calls InterviewKeyCarrier().carry(record, roots.project), and prints WROTE_KEY for each key written and DIFFERENT_KEY for each difference.\n    3. Prints LAST_ANSWER for the latest ANSWERED answer by date (on a tie, the last in record order). Left out when there is none.\n    4. When next_question gives a question: one line \"  <answer id>  <answer text or reason>  <state>\" per answer already in its topic, then NEXT_QUESTION. Else NEXT_TOPIC when next_topic gives a topic. Else ALL_STATED.\n    5. NEXT_STEP, with self.tool or else the record's ai_tool.\n  - Never writes INTERVIEW.md: the record is byte for byte the same after a resume. Returns ExitCode.SUCCESS.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of revisiting a topic after a change",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/interviews/revisits/test_interview_revisit.py",
      "tests/setup/interviews/revisits/helpers.py"
    ],
    "brief": "Write the tests, before the code, of `InterviewRevisit` (UC-F11-06), in one `TestInterviewRevisit` class.\n\nBuild a confirmed record with `AnswerRecorder` and `tests/setup/interviews/sample_source.py`, then `model_copy(update={\"status\": RecordStatus.CONFIRMED, \"confirmed_by\": \"Ana\", \"confirmed_on\": date(...)})`. Write it under `tmp_path/project/docs/INTERVIEW.md`.\n\nTest:\n- `revise`, acceptance criterion 4: a new option is written, the old answer is the last entry of its history with its date and author, the topic is answered, and the record is `in-review` with no confirmation;\n- a typed answer is recorded with option `free`;\n- the same answer returns the very same record object;\n- a blank answer raises `SEInterviewOptionUnknown`;\n- a topic the record lacks raises `SEInterviewTopicUnknown`;\n- `save` writes the record and, for a harness question (TT-02.1, `git.host`), `harness.yaml` with the new value even when it held the old one;\n- an invalid value (`nowhere` typed for `git.host`) raises `SEHarnessFileKeyInvalid`, and neither file changes byte for byte;\n- keeping the answer returns False and writes nothing;\n- `show` lists the topic's answers, dates and authors and the next step;\n- `show` on an unknown id raises `SEInterviewTopicUnknown`, names the nearest topics and writes nothing;\n- `show` with no terminal raises `SETerminalNonInteractiveError`.\n\nApplies to:\n- UC-F11-06: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md\n- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md\n- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md\n- E-F11-04: docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md\n- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.revisits.interview_revisit: class InterviewRevisit.\n- NEAREST_MAX: ClassVar[int] = 3\n- NEXT_STEP: ClassVar[str] = \"Next: start the interview skill in {tool} to revisit {topic}.\"\n- def __init__(self, roots: ScopeRoots, tool: Optional[AiToolId] = None, today: Optional[date] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. today defaults to date.today().\n- def nearest(self, record: InterviewRecord, topic_id: str) -> List[str]: up to NEAREST_MAX entries \"<id> <title>\" of the record's topics closest to topic_id, closest first. It uses difflib.get_close_matches on the ids, then on the titles.\n- def revise(self, record: InterviewRecord, question: InterviewQuestion, answer: str, person: str, on: date) -> InterviewRecord\n  - Raises SEInterviewTopicUnknown when the record lacks question.topic_id, and SEInterviewOptionUnknown when answer is blank.\n  - answer is an option id when the question offers it: the new answer then holds option=<id>, answer=<option label> and source=<option.proposed_from>. Otherwise it is a typed text: option \"free\", answer stripped.\n  - When the question's current answer is ANSWERED with the same option and the same answer text, returns the record given, unchanged (the same object).\n  - Otherwise the new answer (state ANSWERED, given_by person, on, harness_key question.harness_key) replaces the current one. Its history is the current answer's history followed by the current answer itself with an empty history, oldest first. The topic is ANSWERED with no reason. The record's status becomes IN_REVIEW, with confirmed_by and confirmed_on None.\n- def save(self, question: InterviewQuestion, answer: str, person: str) -> bool\n  - Reads the record of roots.project with InterviewRecordFile().read and calls revise with self.today. When the record is unchanged, returns False and writes nothing.\n  - Otherwise, when question.harness_key is set, it first carries the keys with InterviewKeyCarrier().carry(new_record, roots.project, overwrite=[question.harness_key]). An invalid value (SEHarnessFileKeyInvalid) therefore changes neither file. Then it writes the record with InterviewRecordFile().write and returns True.\n- def show(self, topic_id: str) -> ExitCode\n  - With no terminal, raises SETerminalNonInteractiveError and reads and writes nothing.\n  - Reads the record. A topic the record lacks raises SEInterviewTopicUnknown whose cause is \"Invalid topic: <topic_id!r>.\" and whose action names nearest(record, topic_id). Nothing is written.\n  - Otherwise prints \"<id> <title>   state: <state>\", then one line per answer: \"<answer id>  <question>  <answer text or reason>  <state>  <given_by, or proposed_by: source>  <ISO date>\". For an answer with a history it adds \"  earlier answers: <n>\". Then it prints NEXT_STEP with self.tool or else the record's ai_tool. Writes nothing and returns ExitCode.SUCCESS.",
    "done_when": "`uv run ruff check tests/setup/interviews/revisits` passes. `uv run pytest tests/setup/interviews/revisits -n 2` fails only on the names of the interface that do not exist yet.",
    "interface": "Module hscaffold.modules.setup.interviews.revisits.interview_revisit: class InterviewRevisit.\n- NEAREST_MAX: ClassVar[int] = 3\n- NEXT_STEP: ClassVar[str] = \"Next: start the interview skill in {tool} to revisit {topic}.\"\n- def __init__(self, roots: ScopeRoots, tool: Optional[AiToolId] = None, today: Optional[date] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. today defaults to date.today().\n- def nearest(self, record: InterviewRecord, topic_id: str) -> List[str]: up to NEAREST_MAX entries \"<id> <title>\" of the record's topics closest to topic_id, closest first. It uses difflib.get_close_matches on the ids, then on the titles.\n- def revise(self, record: InterviewRecord, question: InterviewQuestion, answer: str, person: str, on: date) -> InterviewRecord\n  - Raises SEInterviewTopicUnknown when the record lacks question.topic_id, and SEInterviewOptionUnknown when answer is blank.\n  - answer is an option id when the question offers it: the new answer then holds option=<id>, answer=<option label> and source=<option.proposed_from>. Otherwise it is a typed text: option \"free\", answer stripped.\n  - When the question's current answer is ANSWERED with the same option and the same answer text, returns the record given, unchanged (the same object).\n  - Otherwise the new answer (state ANSWERED, given_by person, on, harness_key question.harness_key) replaces the current one. Its history is the current answer's history followed by the current answer itself with an empty history, oldest first. The topic is ANSWERED with no reason. The record's status becomes IN_REVIEW, with confirmed_by and confirmed_on None.\n- def save(self, question: InterviewQuestion, answer: str, person: str) -> bool\n  - Reads the record of roots.project with InterviewRecordFile().read and calls revise with self.today. When the record is unchanged, returns False and writes nothing.\n  - Otherwise, when question.harness_key is set, it first carries the keys with InterviewKeyCarrier().carry(new_record, roots.project, overwrite=[question.harness_key]). An invalid value (SEHarnessFileKeyInvalid) therefore changes neither file. Then it writes the record with InterviewRecordFile().write and returns True.\n- def show(self, topic_id: str) -> ExitCode\n  - With no terminal, raises SETerminalNonInteractiveError and reads and writes nothing.\n  - Reads the record. A topic the record lacks raises SEInterviewTopicUnknown whose cause is \"Invalid topic: <topic_id!r>.\" and whose action names nearest(record, topic_id). Nothing is written.\n  - Otherwise prints \"<id> <title>   state: <state>\", then one line per answer: \"<answer id>  <question>  <answer text or reason>  <state>  <given_by, or proposed_by: source>  <ISO date>\". For an answer with a history it adds \"  earlier answers: <n>\". Then it prints NEXT_STEP with self.tool or else the record's ai_tool. Writes nothing and returns ExitCode.SUCCESS.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of reviewing and confirming the interview record",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/interviews/reviews/test_interview_review.py"
    ],
    "brief": "Write the tests, before the code, of `InterviewReview` (UC-F11-05), in one `TestInterviewReview` class.\n\nBuild records with `AnswerRecorder` and `tests/setup/interviews/sample_source.py`, and write them under `tmp_path/project/docs/INTERVIEW.md`. For the interactive cases, use a `TerminalConsole` whose interactive stdin is scripted (\"yes\\nAna\\n\", \"no\\n\"...); follow how tests/setup/wizards/wizard/conftest.py builds its scripted console.\n\nTest:\n- `confirm` sets the status, the name and the date, and refuses a record with an unsettled topic or a proposal (`SEInterviewRecordUnsettled`) or a blank name (`SEInterviewConfirmerMissing`);\n- `review` with a pending topic prints the coverage and the refusal, returns `FAILURE` and writes nothing;\n- a settled record declined stays `in-review`, and a second declined review leaves the file byte for byte the same (REQ-T01-03);\n- \"yes\" and a name write `confirmed` with the name and the date, and the next step line;\n- a blank name keeps the record in review and returns `FAILURE`;\n- a `harness.yaml` key that differs from the record is listed and blocks the confirmation;\n- an already confirmed record is reported and not written;\n- with no terminal, `SETerminalNonInteractiveError` is raised.\n\nApplies to:\n- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md\n- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md\n- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md\n- E-F11-01: docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md\n- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.reviews.interview_review: class InterviewReview.\n- ClassVars:\n  - CONFIRM_QUESTION: ClassVar[str] = \"Confirm the record? (yes/no)\"\n  - NAME_QUESTION: ClassVar[str] = \"Name of the person who confirms:\"\n  - YES: ClassVar[Tuple[str, ...]] = (\"y\", \"yes\")\n  - NON_INTERACTIVE: ClassVar[str] = \"Confirming the interview record needs a person: run it in a terminal.\"\n  - ALREADY_CONFIRMED: ClassVar[str] = \"The record is confirmed on {on} by {name}.\"\n  - NOT_YET: ClassVar[str] = \"The record cannot be confirmed yet.\"\n  - DIFFERENT_KEY: ClassVar[str] = \"harness.yaml and the record differ on {key}: change harness.yaml, or revisit its topic with hscaffold interview --topic.\"\n  - STAYS: ClassVar[str] = \"The record stays in review.\"\n  - NO_NAME: ClassVar[str] = \"A confirmation needs the name of the person who confirms.\"\n  - CONFIRMED: ClassVar[str] = \"Confirmed {path} on {on} by {name}.\"\n  - NEXT_STEP: ClassVar[str] = \"Next step: generate the specifications from the record, then run hscaffold init.\"\n- def __init__(self, roots: ScopeRoots, today: Optional[date] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. today defaults to date.today().\n- def confirm(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord\n  - Raises SEInterviewRecordUnsettled when record.is_confirmable is False. Its cause names the unsettled topic ids, or the number of proposals left.\n  - Raises SEInterviewConfirmerMissing when person is blank.\n  - Returns the record with status CONFIRMED, confirmed_by set to person stripped, and confirmed_on set to on.\n- def review(self) -> ExitCode\n  - With no terminal, raises SETerminalNonInteractiveError with NON_INTERACTIVE, and reads and writes nothing.\n  - Reads the record with InterviewRecordFile().read; its errors propagate. An already CONFIRMED record: prints ALREADY_CONFIRMED, returns SUCCESS and writes nothing.\n  - Calls InterviewReportScreen(console).display(record, InterviewRecordFile.RECORD_PATH, InterviewReport(roots, console).keys_written(record)).\n  - Unsettled topics or proposals: prints NOT_YET, returns ExitCode.FAILURE and writes nothing.\n  - InterviewKeyCarrier().differences(record, roots.project) is not empty: prints DIFFERENT_KEY per key, returns ExitCode.FAILURE and writes nothing.\n  - Otherwise writes the record with status IN_REVIEW, unless it already is in review, then asks CONFIRM_QUESTION with console.read. An answer not in YES (case and surrounding spaces ignored), or None, prints STAYS and returns ExitCode.SUCCESS.\n  - On yes, asks NAME_QUESTION. A blank or None name prints NO_NAME and returns ExitCode.FAILURE, and the record stays in review.\n  - Otherwise writes confirm(record, name, self.today) with InterviewRecordFile().write, prints CONFIRMED and NEXT_STEP, and returns ExitCode.SUCCESS.\n  - A review run twice with no change leaves the file byte for byte the same.",
    "done_when": "`uv run ruff check tests/setup/interviews/reviews` passes. `uv run pytest tests/setup/interviews/reviews -n 2` fails only on the names of the interface that do not exist yet.",
    "interface": "Module hscaffold.modules.setup.interviews.reviews.interview_review: class InterviewReview.\n- ClassVars:\n  - CONFIRM_QUESTION: ClassVar[str] = \"Confirm the record? (yes/no)\"\n  - NAME_QUESTION: ClassVar[str] = \"Name of the person who confirms:\"\n  - YES: ClassVar[Tuple[str, ...]] = (\"y\", \"yes\")\n  - NON_INTERACTIVE: ClassVar[str] = \"Confirming the interview record needs a person: run it in a terminal.\"\n  - ALREADY_CONFIRMED: ClassVar[str] = \"The record is confirmed on {on} by {name}.\"\n  - NOT_YET: ClassVar[str] = \"The record cannot be confirmed yet.\"\n  - DIFFERENT_KEY: ClassVar[str] = \"harness.yaml and the record differ on {key}: change harness.yaml, or revisit its topic with hscaffold interview --topic.\"\n  - STAYS: ClassVar[str] = \"The record stays in review.\"\n  - NO_NAME: ClassVar[str] = \"A confirmation needs the name of the person who confirms.\"\n  - CONFIRMED: ClassVar[str] = \"Confirmed {path} on {on} by {name}.\"\n  - NEXT_STEP: ClassVar[str] = \"Next step: generate the specifications from the record, then run hscaffold init.\"\n- def __init__(self, roots: ScopeRoots, today: Optional[date] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. today defaults to date.today().\n- def confirm(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord\n  - Raises SEInterviewRecordUnsettled when record.is_confirmable is False. Its cause names the unsettled topic ids, or the number of proposals left.\n  - Raises SEInterviewConfirmerMissing when person is blank.\n  - Returns the record with status CONFIRMED, confirmed_by set to person stripped, and confirmed_on set to on.\n- def review(self) -> ExitCode\n  - With no terminal, raises SETerminalNonInteractiveError with NON_INTERACTIVE, and reads and writes nothing.\n  - Reads the record with InterviewRecordFile().read; its errors propagate. An already CONFIRMED record: prints ALREADY_CONFIRMED, returns SUCCESS and writes nothing.\n  - Calls InterviewReportScreen(console).display(record, InterviewRecordFile.RECORD_PATH, InterviewReport(roots, console).keys_written(record)).\n  - Unsettled topics or proposals: prints NOT_YET, returns ExitCode.FAILURE and writes nothing.\n  - InterviewKeyCarrier().differences(record, roots.project) is not empty: prints DIFFERENT_KEY per key, returns ExitCode.FAILURE and writes nothing.\n  - Otherwise writes the record with status IN_REVIEW, unless it already is in review, then asks CONFIRM_QUESTION with console.read. An answer not in YES (case and surrounding spaces ignored), or None, prints STAYS and returns ExitCode.SUCCESS.\n  - On yes, asks NAME_QUESTION. A blank or None name prints NO_NAME and returns ExitCode.FAILURE, and the record stays in review.\n  - Otherwise writes confirm(record, name, self.today) with InterviewRecordFile().write, prints CONFIRMED and NEXT_STEP, and returns ExitCode.SUCCESS.\n  - A review run twice with no change leaves the file byte for byte the same.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of the interview modes and of the hscaffold interview options",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/interviews/interview/test_interview_dispatch.py",
      "tests/setup/interviews/interview/test_interview_start.py",
      "tests/setup/commands/test_interview.py"
    ],
    "brief": "Write the tests, before the code, of `Interview.dispatch` and of the new options of `hscaffold interview`.\n\nIn a new file `test_interview_dispatch.py` with one `TestInterviewDispatch` class, reuse the fixtures of tests/setup/interviews/interview/conftest.py. Test:\n- two modes at once raise `SEInterviewOptionsConflict` with exit code 2 and touch nothing;\n- no mode starts the interview as before;\n- `report=True` returns the check's exit code without a terminal;\n- resume, review and topic reach their flows: the record is unchanged after resume, and the topic's lines are printed;\n- when the record already exists, the plain interview prints `RESUME_OFFER` after `RECORD_KEPT`.\n\nIn test_interview_start.py, change an existing assertion only if it breaks on the added `RESUME_OFFER` line.\n\nIn tests/setup/commands/test_interview.py (class `TestInterviewCommand`, which runs the installed `hscaffold` script as a child process), add:\n- `--help` lists `--report`, `--resume`, `--review` and `--topic`;\n- acceptance criterion 1: `hscaffold interview --report` on a record written into the folder with a pending topic exits 1 and names the topic;\n- acceptance criterion 2: a settled record exits 0 and shows the coverage;\n- acceptance criterion 6: an unconfirmed record says \"not confirmed\";\n- no record exits non-zero with a message;\n- `--resume` and `--review` without a terminal exit 2 and write nothing;\n- `--report --resume` exits 2.\n\nWrite the records with `InterviewRecordFile().write` and `AnswerRecorder`.\n\nApplies to:\n- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md\n- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md\n- UC-F11-06: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md\n- S-F11-02: docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md\n- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md\n- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md\n- the repository layout: docs/specs/03-technical/repository-layout.md\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.interview: class Interview. Its constructor (roots, engine_version, tool, source, today, toolset, console, logger) and interview() are unchanged. It gains:\n- RESUME_OFFER: ClassVar[str] = \"Resume it with hscaffold interview --resume, or review it with hscaffold interview --review.\"\n- def dispatch(self, report: bool = False, resume: bool = False, review: bool = False, topic: Optional[str] = None) -> ExitCode\n  - When more than one of report, resume, review and topic (not None) is given, raises SEInterviewOptionsConflict (exit 2), and reads and writes nothing.\n  - When none is given, returns self.interview().\n  - report: returns InterviewReport(self.roots, self.console).report().\n  - resume: returns InterviewResume(self.roots, self.source, self.tool, self.console).resume().\n  - review: returns InterviewReview(self.roots, self.today, self.console).review().\n  - topic: returns InterviewRevisit(self.roots, self.tool, self.today, self.console).show(topic).\n- interview(): when the record already exists, prints RECORD_KEPT, then RESUME_OFFER.\n\nModule hscaffold.commands.interviews.interview: class InterviewCommand(LifecycleCommand). NAME, HELP, TOOL_HELP, __init__ and callback are unchanged. It gains:\n- REPORT_HELP, RESUME_HELP, REVIEW_HELP and TOPIC_HELP: ClassVar[str], the help of each new option.\n- def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option(\"--tool\", help=InterviewCommand.TOOL_HELP)] = None, report: Annotated[bool, typer.Option(\"--report\", help=InterviewCommand.REPORT_HELP)] = False, resume: Annotated[bool, typer.Option(\"--resume\", help=InterviewCommand.RESUME_HELP)] = False, review: Annotated[bool, typer.Option(\"--review\", help=InterviewCommand.REVIEW_HELP)] = False, topic: Annotated[Optional[str], typer.Option(\"--topic\", help=InterviewCommand.TOPIC_HELP)] = None) -> None\n  - Holds no logic: code = Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).dispatch(report, resume, review, topic), then self._leave(ctx, code).\n- `hscaffold interview --report` runs without a terminal and exits 0 or 1. The other modes exit 2 without a terminal, as `hscaffold interview` does.",
    "done_when": "`uv run ruff check tests/setup/interviews/interview tests/setup/commands` passes. `uv run pytest tests/setup/interviews/interview tests/setup/commands/test_interview.py -n 2` fails only on the interface still to write; the existing tests still pass.",
    "interface": "Module hscaffold.modules.setup.interviews.interview: class Interview. Its constructor (roots, engine_version, tool, source, today, toolset, console, logger) and interview() are unchanged. It gains:\n- RESUME_OFFER: ClassVar[str] = \"Resume it with hscaffold interview --resume, or review it with hscaffold interview --review.\"\n- def dispatch(self, report: bool = False, resume: bool = False, review: bool = False, topic: Optional[str] = None) -> ExitCode\n  - When more than one of report, resume, review and topic (not None) is given, raises SEInterviewOptionsConflict (exit 2), and reads and writes nothing.\n  - When none is given, returns self.interview().\n  - report: returns InterviewReport(self.roots, self.console).report().\n  - resume: returns InterviewResume(self.roots, self.source, self.tool, self.console).resume().\n  - review: returns InterviewReview(self.roots, self.today, self.console).review().\n  - topic: returns InterviewRevisit(self.roots, self.tool, self.today, self.console).show(topic).\n- interview(): when the record already exists, prints RECORD_KEPT, then RESUME_OFFER.\n\nModule hscaffold.commands.interviews.interview: class InterviewCommand(LifecycleCommand). NAME, HELP, TOOL_HELP, __init__ and callback are unchanged. It gains:\n- REPORT_HELP, RESUME_HELP, REVIEW_HELP and TOPIC_HELP: ClassVar[str], the help of each new option.\n- def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option(\"--tool\", help=InterviewCommand.TOOL_HELP)] = None, report: Annotated[bool, typer.Option(\"--report\", help=InterviewCommand.REPORT_HELP)] = False, resume: Annotated[bool, typer.Option(\"--resume\", help=InterviewCommand.RESUME_HELP)] = False, review: Annotated[bool, typer.Option(\"--review\", help=InterviewCommand.REVIEW_HELP)] = False, topic: Annotated[Optional[str], typer.Option(\"--topic\", help=InterviewCommand.TOPIC_HELP)] = None) -> None\n  - Holds no logic: code = Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).dispatch(report, resume, review, topic), then self._leave(ctx, code).\n- `hscaffold interview --report` runs without a terminal and exits 0 or 1. The other modes exit 2 without a terminal, as `hscaffold interview` does.",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "End-to-end tests of the interview check, resume, revisit and keys carried into hscaffold init",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/interviews/test_interview_flow.py"
    ],
    "brief": "Write the end-to-end tests of the six acceptance criteria of T2.12 in tests/e2e/interviews/test_interview_flow.py, with one `TestInterviewFlow` class. Work in `tmp_path` and reuse `roots`, `plain_console` and `write_config` of tests/e2e/generations/helpers.py by their full import path.\n\n1. A record with a pending topic: running the installed `hscaffold interview --report` as a child process in the project folder (as tests/setup/commands/test_interview.py does) exits non-zero and names the topic.\n2. A settled record: `--report` shows the coverage and exits 0.\n3. An interview killed midway: write the record after one answer, leave a stray `docs/.INTERVIEW.md.*.tmp` beside it as a killed write would, then `InterviewResume(roots, SampleQuestionSource(), console=<interactive console>).next_question(record)` gives the next unanswered question. A resume leaves the earlier answers and the file's bytes unchanged.\n4. A confirmed record revisited with `InterviewRevisit(roots).save(question, \"gitlab\", \"Ana\")`: the record read back holds the new answer, the old one in its history, and the status `in-review`.\n5. A scripted interview: `AnswerRecorder.choose` for TT-01.1 python and TT-02.1 gitlab, the record written, then `InterviewKeyCarrier().carry(record, project)`. `harness.yaml` then holds `languages` and `git.host`, `InterviewAnswers().read(project).from_interview` lists `languages` and `git`, and the wizard of `hscaffold init` skips both steps, as tests/setup/wizards/wizard/test_wizard_interview.py shows.\n6. An unconfirmed record: `--report` prints \"not confirmed\".\n\nThe module calls use these pinned names:\n- `InterviewResume.next_question(record) -> Optional[InterviewQuestion]` in hscaffold.modules.setup.interviews.resumes.interview_resume\n- `InterviewRevisit(roots: ScopeRoots, tool=None, today=None, console=None).save(question, answer: str, person: str) -> bool` in hscaffold.modules.setup.interviews.revisits.interview_revisit\n- `InterviewKeyCarrier().carry(record, folder: Path, overwrite=()) -> Tuple[List[str], List[str]]` in hscaffold.modules.setup.interviews.keys.interview_key_carrier\n- `InterviewRecordFile().read(path) -> InterviewRecord`\n- the record fields `confirmed_by`, `confirmed_on` and `InterviewAnswer.history`\n\nThe command itself is pinned below.\n\nApplies to:\n- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md\n- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md\n- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md\n- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md\n- UC-F11-06: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md\n- FL-F11-02: docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md\n- the reliability measures: docs/specs/05-non-functional/reliability-and-repeatability.md\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.interview: class Interview. Its constructor (roots, engine_version, tool, source, today, toolset, console, logger) and interview() are unchanged. It gains:\n- RESUME_OFFER: ClassVar[str] = \"Resume it with hscaffold interview --resume, or review it with hscaffold interview --review.\"\n- def dispatch(self, report: bool = False, resume: bool = False, review: bool = False, topic: Optional[str] = None) -> ExitCode\n  - When more than one of report, resume, review and topic (not None) is given, raises SEInterviewOptionsConflict (exit 2), and reads and writes nothing.\n  - When none is given, returns self.interview().\n  - report: returns InterviewReport(self.roots, self.console).report().\n  - resume: returns InterviewResume(self.roots, self.source, self.tool, self.console).resume().\n  - review: returns InterviewReview(self.roots, self.today, self.console).review().\n  - topic: returns InterviewRevisit(self.roots, self.tool, self.today, self.console).show(topic).\n- interview(): when the record already exists, prints RECORD_KEPT, then RESUME_OFFER.\n\nModule hscaffold.commands.interviews.interview: class InterviewCommand(LifecycleCommand). NAME, HELP, TOOL_HELP, __init__ and callback are unchanged. It gains:\n- REPORT_HELP, RESUME_HELP, REVIEW_HELP and TOPIC_HELP: ClassVar[str], the help of each new option.\n- def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option(\"--tool\", help=InterviewCommand.TOOL_HELP)] = None, report: Annotated[bool, typer.Option(\"--report\", help=InterviewCommand.REPORT_HELP)] = False, resume: Annotated[bool, typer.Option(\"--resume\", help=InterviewCommand.RESUME_HELP)] = False, review: Annotated[bool, typer.Option(\"--review\", help=InterviewCommand.REVIEW_HELP)] = False, topic: Annotated[Optional[str], typer.Option(\"--topic\", help=InterviewCommand.TOPIC_HELP)] = None) -> None\n  - Holds no logic: code = Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).dispatch(report, resume, review, topic), then self._leave(ctx, code).\n- `hscaffold interview --report` runs without a terminal and exits 0 or 1. The other modes exit 2 without a terminal, as `hscaffold interview` does.",
    "done_when": "`uv run ruff check tests/e2e/interviews` passes. `uv run pytest tests/e2e/interviews -n 2` fails only on the interface still to write, never on a syntax or fixture error.",
    "interface": "Module hscaffold.modules.setup.interviews.interview: class Interview. Its constructor (roots, engine_version, tool, source, today, toolset, console, logger) and interview() are unchanged. It gains:\n- RESUME_OFFER: ClassVar[str] = \"Resume it with hscaffold interview --resume, or review it with hscaffold interview --review.\"\n- def dispatch(self, report: bool = False, resume: bool = False, review: bool = False, topic: Optional[str] = None) -> ExitCode\n  - When more than one of report, resume, review and topic (not None) is given, raises SEInterviewOptionsConflict (exit 2), and reads and writes nothing.\n  - When none is given, returns self.interview().\n  - report: returns InterviewReport(self.roots, self.console).report().\n  - resume: returns InterviewResume(self.roots, self.source, self.tool, self.console).resume().\n  - review: returns InterviewReview(self.roots, self.today, self.console).review().\n  - topic: returns InterviewRevisit(self.roots, self.tool, self.today, self.console).show(topic).\n- interview(): when the record already exists, prints RECORD_KEPT, then RESUME_OFFER.\n\nModule hscaffold.commands.interviews.interview: class InterviewCommand(LifecycleCommand). NAME, HELP, TOOL_HELP, __init__ and callback are unchanged. It gains:\n- REPORT_HELP, RESUME_HELP, REVIEW_HELP and TOPIC_HELP: ClassVar[str], the help of each new option.\n- def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option(\"--tool\", help=InterviewCommand.TOOL_HELP)] = None, report: Annotated[bool, typer.Option(\"--report\", help=InterviewCommand.REPORT_HELP)] = False, resume: Annotated[bool, typer.Option(\"--resume\", help=InterviewCommand.RESUME_HELP)] = False, review: Annotated[bool, typer.Option(\"--review\", help=InterviewCommand.REVIEW_HELP)] = False, topic: Annotated[Optional[str], typer.Option(\"--topic\", help=InterviewCommand.TOPIC_HELP)] = None) -> None\n  - Holds no logic: code = Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).dispatch(report, resume, review, topic), then self._leave(ctx, code).\n- `hscaffold interview --report` runs without a terminal and exits 0 or 1. The other modes exit 2 without a terminal, as `hscaffold interview` does.",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Answer history and record confirmation in the interview models",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/models/interviews/answers/answer.py",
      "src/hscaffold/models/interviews/answers/exceptions/interview_answer_exceptions.py",
      "src/hscaffold/models/interviews/answers/exceptions/__init__.py",
      "src/hscaffold/models/interviews/records/record.py",
      "src/hscaffold/models/interviews/records/exceptions/interview_record_exceptions.py",
      "src/hscaffold/models/interviews/records/exceptions/__init__.py"
    ],
    "brief": "Make the tests of K01 pass by adding to the Pydantic models of the interview:\n- the `history` of an answer (E-F11-04: the earlier answers, with their date and author);\n- the confirmation of the record (E-F11-01: `confirmed-by`, `confirmed-on`);\n- the properties `unsettled_topics` and `is_confirmable` (BR-F11-01).\n\nFollow the rules of AGENT.md and D37:\n- every field has a `Field(description=...)` and a `validate_<field>` with `mode=\"before\"` that raises its own exception;\n- `None` becomes the default;\n- each new exception starts with `SE`, sits in its grouped `*_exceptions.py` after the base class, sorted by name, and is re-exported in the package's sorted `__all__`;\n- the models import only `hscaffold.models` and `hscaffold.exceptions`, and never log.\n\n`history` refers to `InterviewAnswer` itself. Pydantic resolves the self-reference, and nothing may sit at module level, so call no `model_rebuild()` there. Keep every existing field and behaviour: a record of T2.11 still validates.\n\nApplies to:\n- E-F11-01: docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md\n- E-F11-03: docs/specs/02-functional/f11-requirements-interview/data/e-f11-03-topic.md\n- E-F11-04: docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md\n- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md\n- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md\n\nInterface (the tests and the code meet on it): Module hscaffold.models.interviews.answers.answer: class InterviewAnswer(BaseModel). The existing fields stay unchanged (id, question, answer, option, state, given_by, proposed_by, source, on, harness_key, reason; frozen, extra forbidden, kebab-case aliases). It gains:\n- history: List[InterviewAnswer] = Field(default=[], description=\"The earlier answers of this question, oldest first.\"), dumped under the key \"history\".\n- @field_validator(\"history\", mode=\"before\") def validate_history(cls, value: JsonValue) -> JsonValue: None becomes []; a value that is not a list raises SEInterviewAnswerInvalidHistory.\n- @model_validator(mode=\"after\") def validate_history_entries(self) -> InterviewAnswer: every history entry has the same id as the answer and an empty history of its own, else SEInterviewAnswerInvalidHistory.\n\nPackage hscaffold.models.interviews.answers.exceptions (re-exports, sorted __all__) adds SEInterviewAnswerInvalidHistory(SEInvalidInterviewAnswerException), defined in interview_answer_exceptions.py.\n\nModule hscaffold.models.interviews.records.record: class InterviewRecord(BaseModel). The existing fields and properties stay unchanged (project_name, status, catalogue_version, started, ai_tool, topics, decisions, proposals, open_topics, not_applicable_topics, topic()). It gains:\n- confirmed_by: Optional[str] = Field(default=None, description=\"The person who confirmed the record.\"), alias \"confirmed-by\".\n- confirmed_on: Optional[date] = Field(default=None, description=\"The date the record was confirmed.\"), alias \"confirmed-on\".\n- @field_validator(\"confirmed_by\", mode=\"before\") def validate_confirmed_by(cls, value: JsonValue) -> Optional[str]: None stays None; otherwise a non-empty string, stripped, else SEInterviewRecordInvalidConfirmedBy.\n- @field_validator(\"confirmed_on\", mode=\"before\") def validate_confirmed_on(cls, value: JsonValue) -> Optional[date]: None stays None; a date that is not a datetime, or an ISO 8601 date string; anything else raises SEInterviewRecordInvalidConfirmedOn.\n- @model_validator(mode=\"after\") def validate_confirmation(self) -> InterviewRecord: status RecordStatus.CONFIRMED needs both confirmed_by and confirmed_on; any other status needs both None; else SEInterviewRecordInvalidConfirmation.\n- @property def unsettled_topics(self) -> List[InterviewTopic]: the topics whose state is TopicState.PENDING, IN_PROGRESS or TO_REVIEW, in record order.\n- @property def is_confirmable(self) -> bool: True when the record has at least one topic, no unsettled topic and no proposal (self.proposals empty).\n\nPackage hscaffold.models.interviews.records.exceptions (re-exports, sorted __all__) adds SEInterviewRecordInvalidConfirmation, SEInterviewRecordInvalidConfirmedBy and SEInterviewRecordInvalidConfirmedOn, each a subclass of SEInvalidInterviewRecordException, defined in interview_record_exceptions.py.",
    "done_when": "`uv run pytest tests/models/interviews tests/setup/interviews -n 2` passes for the tests of K01 and the existing tests. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/models/interviews` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.models.interviews.answers.answer: class InterviewAnswer(BaseModel). The existing fields stay unchanged (id, question, answer, option, state, given_by, proposed_by, source, on, harness_key, reason; frozen, extra forbidden, kebab-case aliases). It gains:\n- history: List[InterviewAnswer] = Field(default=[], description=\"The earlier answers of this question, oldest first.\"), dumped under the key \"history\".\n- @field_validator(\"history\", mode=\"before\") def validate_history(cls, value: JsonValue) -> JsonValue: None becomes []; a value that is not a list raises SEInterviewAnswerInvalidHistory.\n- @model_validator(mode=\"after\") def validate_history_entries(self) -> InterviewAnswer: every history entry has the same id as the answer and an empty history of its own, else SEInterviewAnswerInvalidHistory.\n\nPackage hscaffold.models.interviews.answers.exceptions (re-exports, sorted __all__) adds SEInterviewAnswerInvalidHistory(SEInvalidInterviewAnswerException), defined in interview_answer_exceptions.py.\n\nModule hscaffold.models.interviews.records.record: class InterviewRecord(BaseModel). The existing fields and properties stay unchanged (project_name, status, catalogue_version, started, ai_tool, topics, decisions, proposals, open_topics, not_applicable_topics, topic()). It gains:\n- confirmed_by: Optional[str] = Field(default=None, description=\"The person who confirmed the record.\"), alias \"confirmed-by\".\n- confirmed_on: Optional[date] = Field(default=None, description=\"The date the record was confirmed.\"), alias \"confirmed-on\".\n- @field_validator(\"confirmed_by\", mode=\"before\") def validate_confirmed_by(cls, value: JsonValue) -> Optional[str]: None stays None; otherwise a non-empty string, stripped, else SEInterviewRecordInvalidConfirmedBy.\n- @field_validator(\"confirmed_on\", mode=\"before\") def validate_confirmed_on(cls, value: JsonValue) -> Optional[date]: None stays None; a date that is not a datetime, or an ISO 8601 date string; anything else raises SEInterviewRecordInvalidConfirmedOn.\n- @model_validator(mode=\"after\") def validate_confirmation(self) -> InterviewRecord: status RecordStatus.CONFIRMED needs both confirmed_by and confirmed_on; any other status needs both None; else SEInterviewRecordInvalidConfirmation.\n- @property def unsettled_topics(self) -> List[InterviewTopic]: the topics whose state is TopicState.PENDING, IN_PROGRESS or TO_REVIEW, in record order.\n- @property def is_confirmable(self) -> bool: True when the record has at least one topic, no unsettled topic and no proposal (self.proposals empty).\n\nPackage hscaffold.models.interviews.records.exceptions (re-exports, sorted __all__) adds SEInterviewRecordInvalidConfirmation, SEInterviewRecordInvalidConfirmedBy and SEInterviewRecordInvalidConfirmedOn, each a subclass of SEInvalidInterviewRecordException, defined in interview_record_exceptions.py.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "Write validated interview keys to harness.yaml",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/config/harness_config_file.py",
      "src/hscaffold/config/exceptions/harness_file_errors.py",
      "src/hscaffold/config/exceptions/__init__.py"
    ],
    "brief": "Make the tests of K02 pass. Add `write_keys` to `HarnessConfigFile`, the one class that reads and writes `harness.yaml`, and add the `SEHarnessFileKeyInvalid` error.\n\nReuse the existing private helpers: `_parse` and `_read` through `read_data`, `_find_credential` for the credential check, and `_replace` for the atomic write. Never log a value, a YAML text or an exception message: only paths, key names and type names. Log at ERROR just before each raise. Use lazy log arguments. Write messages one sentence per line, the first ending with `# noqa: E501` when there are two. The new `ClassVar` EXIT_CODE needs the `ExitCode` import of `hscaffold.exceptions.enums` in harness_file_errors.py.\n\nApplies to:\n- FL-F11-02: docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md\n- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md\n- E-F1-01: docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md\n- REQ-T01-02: docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md\n- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md\n- the reliability measures: docs/specs/05-non-functional/reliability-and-repeatability.md\n\nInterface (the tests and the code meet on it): Module hscaffold.config.harness_config_file: class HarnessConfigFile. load, read_data, validate, dump and write are unchanged. It gains:\n- def write_keys(self, values: Mapping[str, JsonValue], path: Path) -> bool\n  - values maps dotted keys of harness.yaml (\"git.host\", \"languages\", \"project.name\") to their values.\n  - Reads the file with read_data when it exists; otherwise, or for an empty file, starts from an empty mapping. A file that holds no mapping raises SEHarnessFileKeyInvalid.\n  - Sets each dotted key and creates the mappings on its path. Existing keys keep their order; new top-level keys are appended in the order given. A path through a value that is not a mapping raises SEHarnessFileKeyInvalid.\n  - Refuses a credential key anywhere in the result with SEHarnessConfigCredential (hscaffold.models.config.harness_config.exceptions). Its value is never logged.\n  - Validates each top-level section it changed against the field of HarnessConfig whose alias is that key (project, languages, git, project-management, ai-tools, modules). A top-level key that is not a HarnessConfig field, or a value the field's model refuses, raises SEHarnessFileKeyInvalid. Its cause reads \"Invalid <dotted key>: <value!r>.\" and its action says what is expected.\n  - Writes atomically, as write does: UTF-8, LF line ends, yaml.safe_dump with allow_unicode=True, default_flow_style=False, sort_keys=False, width=4096. It writes only when the data changed and returns True when the file was written. It returns False when the file already held every value, and the file is then left byte for byte the same.\n  - On any refusal nothing is written. SEHarnessFileUnwritable is raised as write raises it; SEHarnessFileUnparsable and SEHarnessFileUnreadable come from read_data.\n\nPackage hscaffold.config.exceptions (re-exports, sorted __all__) adds SEHarnessFileKeyInvalid(SEHarnessFileError), defined in harness_file_errors.py, with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (exit 2, REQ-T09-06).",
    "done_when": "`uv run pytest tests/config -n 2` passes. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/config` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.config.harness_config_file: class HarnessConfigFile. load, read_data, validate, dump and write are unchanged. It gains:\n- def write_keys(self, values: Mapping[str, JsonValue], path: Path) -> bool\n  - values maps dotted keys of harness.yaml (\"git.host\", \"languages\", \"project.name\") to their values.\n  - Reads the file with read_data when it exists; otherwise, or for an empty file, starts from an empty mapping. A file that holds no mapping raises SEHarnessFileKeyInvalid.\n  - Sets each dotted key and creates the mappings on its path. Existing keys keep their order; new top-level keys are appended in the order given. A path through a value that is not a mapping raises SEHarnessFileKeyInvalid.\n  - Refuses a credential key anywhere in the result with SEHarnessConfigCredential (hscaffold.models.config.harness_config.exceptions). Its value is never logged.\n  - Validates each top-level section it changed against the field of HarnessConfig whose alias is that key (project, languages, git, project-management, ai-tools, modules). A top-level key that is not a HarnessConfig field, or a value the field's model refuses, raises SEHarnessFileKeyInvalid. Its cause reads \"Invalid <dotted key>: <value!r>.\" and its action says what is expected.\n  - Writes atomically, as write does: UTF-8, LF line ends, yaml.safe_dump with allow_unicode=True, default_flow_style=False, sort_keys=False, width=4096. It writes only when the data changed and returns True when the file was written. It returns False when the file already held every value, and the file is then left byte for byte the same.\n  - On any refusal nothing is written. SEHarnessFileUnwritable is raised as write raises it; SEHarnessFileUnparsable and SEHarnessFileUnreadable come from read_data.\n\nPackage hscaffold.config.exceptions (re-exports, sorted __all__) adds SEHarnessFileKeyInvalid(SEHarnessFileError), defined in harness_file_errors.py, with EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (exit 2, REQ-T09-06).",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "Read the interview record, show its confirmation, and the new interview errors",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K11"
    ],
    "files": [
      "src/hscaffold/modules/setup/interviews/exceptions/interview_errors.py",
      "src/hscaffold/modules/setup/interviews/exceptions/__init__.py",
      "src/hscaffold/modules/setup/interviews/records/interview_record_file.py"
    ],
    "brief": "Make the tests of K03 pass.\n\n- Add the six errors to the interview's error family. Keep the family's order: the base class first, the others sorted by name.\n- Add `read` to `InterviewRecordFile`, the one class of the `docs/INTERVIEW.md` file. A reader beside the writer would break the one-class-per-entity rule of AGENT.md.\n- Update `to_text` for the confirmation and the history, so that a record with neither is written byte for byte as before.\n\nRules:\n- Open files with `encoding=\"utf-8\"`.\n- Never log an answer's text: only paths, line numbers, counts and type names.\n- Log at ERROR before each raise, and keep the cause with `raise ... from error`.\n- Name the line and the reason in an unparsable record's cause (REQ-T09-06).\n- Refuse Git conflict markers before parsing (UC-F11-04, error flow 3).\n- The record's model is `InterviewRecord`, with its new fields from K11.\n\nApplies to:\n- E-F11-01: docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md\n- E-F11-04: docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md\n- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md\n- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md\n- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md\n\nInterface (the tests and the code meet on it): Package hscaffold.modules.setup.interviews.exceptions (re-exports, sorted __all__). Its file interview_errors.py adds these subclasses of SEInterviewError (constructor SEError(cause: str, action: str)), each with EXIT_CODE: ClassVar[ExitCode]:\n- SEInterviewConfirmerMissing: EXIT_CODE = ExitCode.USAGE. A confirmation with no name.\n- SEInterviewOptionsConflict: EXIT_CODE = ExitCode.USAGE. More than one of --report, --resume, --review and --topic.\n- SEInterviewRecordConflicted: EXIT_CODE = ExitCode.FAILURE. Git conflict markers in the record.\n- SEInterviewRecordMissing: EXIT_CODE = ExitCode.FAILURE. No record.\n- SEInterviewRecordUnparsable: EXIT_CODE = ExitCode.FAILURE. The record cannot be read or parsed; names the line and the reason.\n- SEInterviewRecordUnsettled: EXIT_CODE = ExitCode.FAILURE. A confirmation of a record that still has unsettled topics or proposals.\n\nModule hscaffold.modules.setup.interviews.records.interview_record_file: class InterviewRecordFile. RECORD_PATH (\"docs/INTERVIEW.md\"), BLOCK_NAME (\"interview-record\"), PROPOSED_MARK, EMPTY, NEXT_STEP, to_text and write are kept. It gains:\n- CONFIRMED_NEXT_STEP: ClassVar[str] = \"Generate the specifications from this record, then run hscaffold init.\"\n- CONFLICT_MARKERS: ClassVar[Tuple[str, ...]] = (\"<<<<<<< \", \"=======\", \">>>>>>> \")\n- def read(self, path: Path) -> InterviewRecord\n  - Raises SEInterviewRecordMissing when the path does not exist. Its action tells the person to start the interview with hscaffold interview.\n  - Raises SEInterviewRecordConflicted when a line starts with \"<<<<<<< \" or \">>>>>>> \", or is exactly \"=======\". Its cause names the file and the 1-based line. This is checked before parsing.\n  - Raises SEInterviewRecordUnparsable when the file cannot be read as UTF-8, holds no fenced ```yaml block whose top key is BLOCK_NAME, holds YAML that does not parse, or holds data InterviewRecord refuses (SEInvalidModelException or pydantic ValidationError). Its cause names the file, the 1-based line in the file (the YAML error's line, or else the block's first line) and the reason.\n  - Only reads, never writes. read(path) after write(path, record) returns a record equal to record.\n\nChanges to to_text(record):\n- When the record is confirmed, the header adds \"- confirmed-by: <name>\" and \"- confirmed-on: <ISO date>\" after \"- ai-tool: ...\".\n- The \"## Next step\" section holds CONFIRMED_NEXT_STEP when the record is confirmed, and NEXT_STEP otherwise.\n- In the machine-readable block, an answer whose history is empty has no \"history\" key. A record with no history and no confirmation is therefore written byte for byte as before this ticket.",
    "done_when": "`uv run pytest tests/setup/interviews -n 2` passes for the tests of K03 and the existing tests. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/modules/setup/interviews` and `uv run mypy src/hscaffold` pass.",
    "interface": "Package hscaffold.modules.setup.interviews.exceptions (re-exports, sorted __all__). Its file interview_errors.py adds these subclasses of SEInterviewError (constructor SEError(cause: str, action: str)), each with EXIT_CODE: ClassVar[ExitCode]:\n- SEInterviewConfirmerMissing: EXIT_CODE = ExitCode.USAGE. A confirmation with no name.\n- SEInterviewOptionsConflict: EXIT_CODE = ExitCode.USAGE. More than one of --report, --resume, --review and --topic.\n- SEInterviewRecordConflicted: EXIT_CODE = ExitCode.FAILURE. Git conflict markers in the record.\n- SEInterviewRecordMissing: EXIT_CODE = ExitCode.FAILURE. No record.\n- SEInterviewRecordUnparsable: EXIT_CODE = ExitCode.FAILURE. The record cannot be read or parsed; names the line and the reason.\n- SEInterviewRecordUnsettled: EXIT_CODE = ExitCode.FAILURE. A confirmation of a record that still has unsettled topics or proposals.\n\nModule hscaffold.modules.setup.interviews.records.interview_record_file: class InterviewRecordFile. RECORD_PATH (\"docs/INTERVIEW.md\"), BLOCK_NAME (\"interview-record\"), PROPOSED_MARK, EMPTY, NEXT_STEP, to_text and write are kept. It gains:\n- CONFIRMED_NEXT_STEP: ClassVar[str] = \"Generate the specifications from this record, then run hscaffold init.\"\n- CONFLICT_MARKERS: ClassVar[Tuple[str, ...]] = (\"<<<<<<< \", \"=======\", \">>>>>>> \")\n- def read(self, path: Path) -> InterviewRecord\n  - Raises SEInterviewRecordMissing when the path does not exist. Its action tells the person to start the interview with hscaffold interview.\n  - Raises SEInterviewRecordConflicted when a line starts with \"<<<<<<< \" or \">>>>>>> \", or is exactly \"=======\". Its cause names the file and the 1-based line. This is checked before parsing.\n  - Raises SEInterviewRecordUnparsable when the file cannot be read as UTF-8, holds no fenced ```yaml block whose top key is BLOCK_NAME, holds YAML that does not parse, or holds data InterviewRecord refuses (SEInvalidModelException or pydantic ValidationError). Its cause names the file, the 1-based line in the file (the YAML error's line, or else the block's first line) and the reason.\n  - Only reads, never writes. read(path) after write(path, record) returns a record equal to record.\n\nChanges to to_text(record):\n- When the record is confirmed, the header adds \"- confirmed-by: <name>\" and \"- confirmed-on: <ISO date>\" after \"- ai-tool: ...\".\n- The \"## Next step\" section holds CONFIRMED_NEXT_STEP when the record is confirmed, and NEXT_STEP otherwise.\n- In the machine-readable block, an answer whose history is empty has no \"history\" key. A record with no history and no confirmation is therefore written byte for byte as before this ticket.",
    "wave": 3
  },
  {
    "id": "K21",
    "title": "README of the interview models",
    "agent": "doc-writer",
    "depends_on": [
      "K11"
    ],
    "files": [
      "src/hscaffold/models/interviews/README.md",
      "src/hscaffold/models/interviews/.graphify/graph.svg",
      "src/hscaffold/models/interviews/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update src/hscaffold/models/interviews/README.md for the answer's `history` and the record's confirmation (`confirmed-by`, `confirmed-on`, `unsettled_topics`, `is_confirmable`) added by K11. Follow the shape the `readme` skill gives (.claude/skills/readme/): the header of the root README, the sections in order, prose on how it works, and a Mermaid diagram. Show the record's statuses draft, in-review and confirmed, and how a revisit moves an answer into its history.\n\nRedraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/models/interviews`. Leave src/hscaffold/models/README.md alone: it is a container, which the integration redraws (TKT-29).\n\nApplies to:\n- E-F11-01: docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md\n- E-F11-04: docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md\n- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models/interviews` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K22",
    "title": "README of the configuration package",
    "agent": "doc-writer",
    "depends_on": [
      "K12"
    ],
    "files": [
      "src/hscaffold/config/README.md",
      "src/hscaffold/config/.graphify/graph.svg",
      "src/hscaffold/config/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update src/hscaffold/config/README.md for `HarnessConfigFile.write_keys` and `SEHarnessFileKeyInvalid` (K12). Explain how the interview's technical answers reach `harness.yaml`: dotted keys, validation per section, refusal of credentials, an atomic write made only when a value changes, and exit 2 with the field, the value and the expected values. Follow the shape of the `readme` skill (.claude/skills/readme/), with a Mermaid diagram of FL-F11-02 as far as this package goes.\n\nRedraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/config`.\n\nApplies to:\n- FL-F11-02: docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md\n- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md\n- REQ-T01-02: docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md\n- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/config` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "Carry the technical answers of the record into harness.yaml",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/modules/setup/interviews/keys/__init__.py",
      "src/hscaffold/modules/setup/interviews/keys/interview_key_carrier.py",
      "src/hscaffold/modules/setup/folders/folder_check.py"
    ],
    "brief": "Make the tests of K04 pass. Create the package `hscaffold.modules.setup.interviews.keys` (an empty `__init__.py`) and the class `InterviewKeyCarrier`, built on `HarnessConfigFile.read_data` and `HarnessConfigFile.write_keys` (K12), `WizardAnswers.INTERVIEW_KEYS` and `AnswerRecorder.FREE_OPTION`.\n\nThe class:\n- takes its logger as last argument and stores it itself;\n- logs key names and counts, never values;\n- raises the config's own exceptions unchanged;\n- writes nothing when there is nothing to write (REQ-T01-03).\n\nA write is whole or not at all: compute every key first, then call `write_keys` once.\n\nApplies to:\n- FL-F11-02: docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md\n- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md\n- UC-F11-07 (error flow 5): docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md\n- E-F1-01: docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md\n- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n- the repository layout: docs/specs/03-technical/repository-layout.md\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.keys.interview_key_carrier: class InterviewKeyCarrier.\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- LIST_SECTIONS: ClassVar[Tuple[str, ...]] = (\"languages\",)\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def values(self, record: InterviewRecord) -> Dict[str, JsonValue]\n  - Gives one entry per harness key of the record's ANSWERED answers whose top-level section (the key before the first \".\") is in WizardAnswers.INTERVIEW_KEYS (hscaffold.models.setup.wizard_answers.wizard_answers). A list section other than LIST_SECTIONS is left out, so \"ai-tools\" is never carried.\n  - The value of an answer is its option when it has one other than AnswerRecorder.FREE_OPTION (\"free\"), else its answer text.\n  - \"languages\" maps to the list of those values, in record order, each once. Any other key maps to the value of its last answered answer in record order.\n  - Open, not-applicable and proposed answers are never carried.\n- def differences(self, record: InterviewRecord, folder: Path) -> List[str]\n  - Gives the keys of values(record) that folder/harness.yaml holds with another value, sorted. A missing file or a missing key is not a difference. Only reads.\n- def carry(self, record: InterviewRecord, folder: Path, overwrite: Sequence[str] = ()) -> Tuple[List[str], List[str]]\n  - Through HarnessConfigFile().write_keys, writes to folder/harness.yaml every key of values(record) the file lacks, and every key in overwrite whose value differs. A file that does not exist is created holding only those keys.\n  - Returns (the keys written, sorted; the differing keys not in overwrite, sorted). A differing key that is not in overwrite is never written.\n  - When there is nothing to write, the file is not touched.\n  - Raises SEHarnessFileKeyInvalid (hscaffold.config.exceptions) or SEHarnessConfigCredential, and then writes nothing.",
    "done_when": "`uv run pytest tests/setup/interviews/keys -n 2` passes. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/modules/setup/interviews` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.modules.setup.interviews.keys.interview_key_carrier: class InterviewKeyCarrier.\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- LIST_SECTIONS: ClassVar[Tuple[str, ...]] = (\"languages\",)\n- def __init__(self, logger: Optional[Logger] = None) -> None\n- def values(self, record: InterviewRecord) -> Dict[str, JsonValue]\n  - Gives one entry per harness key of the record's ANSWERED answers whose top-level section (the key before the first \".\") is in WizardAnswers.INTERVIEW_KEYS (hscaffold.models.setup.wizard_answers.wizard_answers). A list section other than LIST_SECTIONS is left out, so \"ai-tools\" is never carried.\n  - The value of an answer is its option when it has one other than AnswerRecorder.FREE_OPTION (\"free\"), else its answer text.\n  - \"languages\" maps to the list of those values, in record order, each once. Any other key maps to the value of its last answered answer in record order.\n  - Open, not-applicable and proposed answers are never carried.\n- def differences(self, record: InterviewRecord, folder: Path) -> List[str]\n  - Gives the keys of values(record) that folder/harness.yaml holds with another value, sorted. A missing file or a missing key is not a difference. Only reads.\n- def carry(self, record: InterviewRecord, folder: Path, overwrite: Sequence[str] = ()) -> Tuple[List[str], List[str]]\n  - Through HarnessConfigFile().write_keys, writes to folder/harness.yaml every key of values(record) the file lacks, and every key in overwrite whose value differs. A file that does not exist is created holding only those keys.\n  - Returns (the keys written, sorted; the differing keys not in overwrite, sorted). A differing key that is not in overwrite is never written.\n  - When there is nothing to write, the file is not touched.\n  - Raises SEHarnessFileKeyInvalid (hscaffold.config.exceptions) or SEHarnessConfigCredential, and then writes nothing.",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "The interview check and the coverage report screen S-F11-02",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K11",
      "K13"
    ],
    "files": [
      "src/hscaffold/modules/setup/interviews/reports/__init__.py",
      "src/hscaffold/modules/setup/interviews/reports/interview_report.py",
      "src/hscaffold/modules/setup/interviews/reports/screens/__init__.py",
      "src/hscaffold/modules/setup/interviews/reports/screens/interview_report_screen.py"
    ],
    "brief": "Make the tests of K05 pass. Create the packages `hscaffold.modules.setup.interviews.reports` and `hscaffold.modules.setup.interviews.reports.screens`, each with an empty `__init__.py`:\n- `InterviewReport` holds the check of `hscaffold interview --report`;\n- `InterviewReportScreen` prints screen S-F11-02 through `TerminalConsole.write`.\n\nKeep every text in `ClassVar` constants. Never print or log a value of `harness.yaml`: key names only. Plain output with `NO_COLOR` or without a terminal needs no colour to carry meaning, and each state is a word. Under 80 columns, use the narrow line form, reading the width from the console's `ModeProbe`. The check never writes a file and works without a terminal.\n\nApplies to:\n- S-F11-02: docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md\n- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md\n- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md\n- E-F11-03: docs/specs/02-functional/f11-requirements-interview/data/e-f11-03-topic.md\n- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.reports.screens.interview_report_screen: class InterviewReportScreen.\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. TerminalConsole comes from hscaffold.terminal.consoles.console; each line is printed with console.write.\n- def counts(self, record: InterviewRecord) -> Dict[str, Dict[str, int]]\n  - The keys are \"functional\", \"technical\" (the InterviewPart values) and \"total\". Each maps \"topics\", \"answered\", \"proposed\", \"open\", \"not-applicable\" and \"to-do\" to a count.\n  - Each topic counts once: ANSWERED counts as answered, OPEN as open, NOT_APPLICABLE as not-applicable. A topic in any other state counts as proposed when it holds a PROPOSED answer, and as to-do otherwise. \"topics\" is the sum.\n- def display(self, record: InterviewRecord, record_path: str, keys: Sequence[str]) -> None. It prints these lines, in this order:\n  1. \"Interview coverage   <project_name>   record: <record_path>   status: <status>\". The status is the status value, or \"confirmed on <ISO date> by <name>\" when the record is confirmed.\n  2. The table of counts. A heading line holds \"Part\", \"Topics\", \"Answered\", \"Proposed\", \"Open\", \"Not appl.\" and \"To do\", then one line each for \"Functional\", \"Technical\" and \"Total\". When the console's probe width is under 80 columns, each part is one line instead: \"<Part>: <topics> topics, answered <n>, proposed <n>, open <n>, not applicable <n>, to do <n>\".\n  3. \"Proposals to confirm (<n>)\", then one line per proposal: \"<answer id>  <question>  (Proposed, from <source, or else proposed_by>)\". Left out when n is 0.\n  4. \"Open topics (<n>)\", then one line per open topic: \"<topic id>  <title>  <reason>\". Left out when n is 0.\n  5. \"Not applicable (<n>)\", then one line per distinct reason: \"<topic ids joined by ', '>: <reason>\". Left out when n is 0.\n  6. \"To do (<n>)\", then one line per topic of record.unsettled_topics: \"<topic id>  <title>  <state>\". Left out when n is 0.\n  7. \"Keys written to harness.yaml: <keys joined by ', '>\", or \"Keys written to harness.yaml: none\". Names only, never values.\n  8. \"Technical coverage of the catalogue: <asked> of <total> topics asked\", where asked counts the technical topics whose state is not PENDING.\n  9. The next action line, the first that applies:\n     - a confirmed record: \"Next step: generate the specifications from the record, then run hscaffold init.\"\n     - no topic holds any answer: \"No question answered yet. Start with `/interview`.\"\n     - unsettled topics: \"To confirm: give a state to the <n> topics still to do.\"\n     - proposals: \"To confirm: answer or accept the <n> proposals.\"\n     - otherwise: \"Every topic has a state. The record can be confirmed.\"\n  10. When the status is not CONFIRMED: \"The record is not confirmed: nothing is generated from it.\"\n  Each state is shown as a word. There is no keys line.\n\nModule hscaffold.modules.setup.interviews.reports.interview_report: class InterviewReport.\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- LOADING: ClassVar[str] = \"Reading {path}...\"\n- def __init__(self, roots: ScopeRoots, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. ScopeRoots comes from hscaffold.models.lifecycle.roots.roots. The record is roots.project / InterviewRecordFile.RECORD_PATH.\n- def keys_written(self, record: InterviewRecord) -> List[str]: the harness keys of the record's ANSWERED answers that roots.project/harness.yaml holds at their dotted path, sorted, each once. [] when the file is missing.\n- def report(self) -> ExitCode\n  - Works with or without a terminal, and never writes a file.\n  - Prints LOADING with the record path, then reads the record with InterviewRecordFile().read. SEInterviewRecordMissing, SEInterviewRecordConflicted and SEInterviewRecordUnparsable propagate, and then no count is printed.\n  - Then calls InterviewReportScreen(console).display(record, InterviewRecordFile.RECORD_PATH, self.keys_written(record)).\n  - Returns ExitCode.SUCCESS when the record is CONFIRMED or record.is_confirmable is True, else ExitCode.FAILURE.",
    "done_when": "`uv run pytest tests/setup/interviews/reports -n 2` passes. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/modules/setup/interviews` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.modules.setup.interviews.reports.screens.interview_report_screen: class InterviewReportScreen.\n- def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. TerminalConsole comes from hscaffold.terminal.consoles.console; each line is printed with console.write.\n- def counts(self, record: InterviewRecord) -> Dict[str, Dict[str, int]]\n  - The keys are \"functional\", \"technical\" (the InterviewPart values) and \"total\". Each maps \"topics\", \"answered\", \"proposed\", \"open\", \"not-applicable\" and \"to-do\" to a count.\n  - Each topic counts once: ANSWERED counts as answered, OPEN as open, NOT_APPLICABLE as not-applicable. A topic in any other state counts as proposed when it holds a PROPOSED answer, and as to-do otherwise. \"topics\" is the sum.\n- def display(self, record: InterviewRecord, record_path: str, keys: Sequence[str]) -> None. It prints these lines, in this order:\n  1. \"Interview coverage   <project_name>   record: <record_path>   status: <status>\". The status is the status value, or \"confirmed on <ISO date> by <name>\" when the record is confirmed.\n  2. The table of counts. A heading line holds \"Part\", \"Topics\", \"Answered\", \"Proposed\", \"Open\", \"Not appl.\" and \"To do\", then one line each for \"Functional\", \"Technical\" and \"Total\". When the console's probe width is under 80 columns, each part is one line instead: \"<Part>: <topics> topics, answered <n>, proposed <n>, open <n>, not applicable <n>, to do <n>\".\n  3. \"Proposals to confirm (<n>)\", then one line per proposal: \"<answer id>  <question>  (Proposed, from <source, or else proposed_by>)\". Left out when n is 0.\n  4. \"Open topics (<n>)\", then one line per open topic: \"<topic id>  <title>  <reason>\". Left out when n is 0.\n  5. \"Not applicable (<n>)\", then one line per distinct reason: \"<topic ids joined by ', '>: <reason>\". Left out when n is 0.\n  6. \"To do (<n>)\", then one line per topic of record.unsettled_topics: \"<topic id>  <title>  <state>\". Left out when n is 0.\n  7. \"Keys written to harness.yaml: <keys joined by ', '>\", or \"Keys written to harness.yaml: none\". Names only, never values.\n  8. \"Technical coverage of the catalogue: <asked> of <total> topics asked\", where asked counts the technical topics whose state is not PENDING.\n  9. The next action line, the first that applies:\n     - a confirmed record: \"Next step: generate the specifications from the record, then run hscaffold init.\"\n     - no topic holds any answer: \"No question answered yet. Start with `/interview`.\"\n     - unsettled topics: \"To confirm: give a state to the <n> topics still to do.\"\n     - proposals: \"To confirm: answer or accept the <n> proposals.\"\n     - otherwise: \"Every topic has a state. The record can be confirmed.\"\n  10. When the status is not CONFIRMED: \"The record is not confirmed: nothing is generated from it.\"\n  Each state is shown as a word. There is no keys line.\n\nModule hscaffold.modules.setup.interviews.reports.interview_report: class InterviewReport.\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- LOADING: ClassVar[str] = \"Reading {path}...\"\n- def __init__(self, roots: ScopeRoots, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. ScopeRoots comes from hscaffold.models.lifecycle.roots.roots. The record is roots.project / InterviewRecordFile.RECORD_PATH.\n- def keys_written(self, record: InterviewRecord) -> List[str]: the harness keys of the record's ANSWERED answers that roots.project/harness.yaml holds at their dotted path, sorted, each once. [] when the file is missing.\n- def report(self) -> ExitCode\n  - Works with or without a terminal, and never writes a file.\n  - Prints LOADING with the record path, then reads the record with InterviewRecordFile().read. SEInterviewRecordMissing, SEInterviewRecordConflicted and SEInterviewRecordUnparsable propagate, and then no count is printed.\n  - Then calls InterviewReportScreen(console).display(record, InterviewRecordFile.RECORD_PATH, self.keys_written(record)).\n  - Returns ExitCode.SUCCESS when the record is CONFIRMED or record.is_confirmable is True, else ExitCode.FAILURE.",
    "wave": 4
  },
  {
    "id": "K16",
    "title": "Resume a paused interview at its next question",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/modules/setup/interviews/resumes/__init__.py",
      "src/hscaffold/modules/setup/interviews/resumes/interview_resume.py"
    ],
    "brief": "Make the tests of K06 pass. Create the package `hscaffold.modules.setup.interviews.resumes` (an empty `__init__.py`) and `InterviewResume` (UC-F11-04).\n\nIt reads the record with `InterviewRecordFile.read` (K13), shows the coverage with `InterviewReportScreen` and `InterviewReport.keys_written` (K15), carries the keys with `InterviewKeyCarrier.carry` (K14), and names the next question from the `QuestionSource`.\n\nRules:\n- The record is the only state: never write `INTERVIEW.md` during a resume, so that the earlier answers stay byte for byte the same.\n- Refuse without a terminal, as `Interview.interview` does, with `SETerminalNonInteractiveError`.\n- Never log an answer's text.\n- The sub-flows build their helpers without passing a logger (AGENT.md, Logging).\n\nApplies to:\n- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md\n- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md\n- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md\n- S-F11-02: docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md\n- the reliability measures: docs/specs/05-non-functional/reliability-and-repeatability.md\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.resumes.interview_resume: class InterviewResume.\n- ClassVar[str] texts:\n  - NON_INTERACTIVE = \"Resuming the interview needs a person: run it in a terminal.\"\n  - CONFIRMED = \"The interview is confirmed. Revisit a topic with hscaffold interview --topic <id>.\"\n  - LAST_ANSWER = \"Last answer: {answer} on {on}.\"\n  - NEXT_QUESTION = \"Next question: {question} {text}\"\n  - NEXT_TOPIC = \"Next topic: {topic} {title}\"\n  - ALL_STATED = \"Every topic has a state: review the record with hscaffold interview --review.\"\n  - WROTE_KEY = \"Wrote {key} to harness.yaml.\"\n  - DIFFERENT_KEY = \"harness.yaml and the record differ on {key}: change harness.yaml, or revisit its topic with hscaffold interview --topic.\"\n  - NEXT_STEP = \"Next: start the interview skill in {tool}.\"\n- def __init__(self, roots: ScopeRoots, source: Optional[QuestionSource] = None, tool: Optional[AiToolId] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. QuestionSource comes from hscaffold.modules.setup.interviews.sources.interview_source and AiToolId from hscaffold.models.config.ai_tools.enums.\n- def next_topic(self, record: InterviewRecord) -> Optional[InterviewTopic]: the first IN_PROGRESS topic in record order, else the first PENDING one, else the first TO_REVIEW one, else None.\n- def next_question(self, record: InterviewRecord) -> Optional[InterviewQuestion]: among source.questions(next_topic.id), the first whose id has no answer in the topic in state ANSWERED, OPEN or NOT_APPLICABLE. A PROPOSED answer is still to ask. None when there is no source, no next topic or no such question.\n- def resume(self) -> ExitCode\n  - With no terminal (console.probe.is_interactive() is False), raises SETerminalNonInteractiveError (hscaffold.terminal.exceptions) with NON_INTERACTIVE, and reads and writes nothing.\n  - Reads roots.project / InterviewRecordFile.RECORD_PATH with InterviewRecordFile().read. Its errors propagate and nothing is written.\n  - A CONFIRMED record: prints CONFIRMED, returns ExitCode.SUCCESS and writes nothing.\n  - Otherwise, in this order:\n    1. Calls InterviewReportScreen(console).display(record, InterviewRecordFile.RECORD_PATH, InterviewReport(roots, console).keys_written(record)).\n    2. Calls InterviewKeyCarrier().carry(record, roots.project), and prints WROTE_KEY for each key written and DIFFERENT_KEY for each difference.\n    3. Prints LAST_ANSWER for the latest ANSWERED answer by date (on a tie, the last in record order). Left out when there is none.\n    4. When next_question gives a question: one line \"  <answer id>  <answer text or reason>  <state>\" per answer already in its topic, then NEXT_QUESTION. Else NEXT_TOPIC when next_topic gives a topic. Else ALL_STATED.\n    5. NEXT_STEP, with self.tool or else the record's ai_tool.\n  - Never writes INTERVIEW.md: the record is byte for byte the same after a resume. Returns ExitCode.SUCCESS.",
    "done_when": "`uv run pytest tests/setup/interviews/resumes -n 2` passes. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/modules/setup/interviews` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.modules.setup.interviews.resumes.interview_resume: class InterviewResume.\n- ClassVar[str] texts:\n  - NON_INTERACTIVE = \"Resuming the interview needs a person: run it in a terminal.\"\n  - CONFIRMED = \"The interview is confirmed. Revisit a topic with hscaffold interview --topic <id>.\"\n  - LAST_ANSWER = \"Last answer: {answer} on {on}.\"\n  - NEXT_QUESTION = \"Next question: {question} {text}\"\n  - NEXT_TOPIC = \"Next topic: {topic} {title}\"\n  - ALL_STATED = \"Every topic has a state: review the record with hscaffold interview --review.\"\n  - WROTE_KEY = \"Wrote {key} to harness.yaml.\"\n  - DIFFERENT_KEY = \"harness.yaml and the record differ on {key}: change harness.yaml, or revisit its topic with hscaffold interview --topic.\"\n  - NEXT_STEP = \"Next: start the interview skill in {tool}.\"\n- def __init__(self, roots: ScopeRoots, source: Optional[QuestionSource] = None, tool: Optional[AiToolId] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. QuestionSource comes from hscaffold.modules.setup.interviews.sources.interview_source and AiToolId from hscaffold.models.config.ai_tools.enums.\n- def next_topic(self, record: InterviewRecord) -> Optional[InterviewTopic]: the first IN_PROGRESS topic in record order, else the first PENDING one, else the first TO_REVIEW one, else None.\n- def next_question(self, record: InterviewRecord) -> Optional[InterviewQuestion]: among source.questions(next_topic.id), the first whose id has no answer in the topic in state ANSWERED, OPEN or NOT_APPLICABLE. A PROPOSED answer is still to ask. None when there is no source, no next topic or no such question.\n- def resume(self) -> ExitCode\n  - With no terminal (console.probe.is_interactive() is False), raises SETerminalNonInteractiveError (hscaffold.terminal.exceptions) with NON_INTERACTIVE, and reads and writes nothing.\n  - Reads roots.project / InterviewRecordFile.RECORD_PATH with InterviewRecordFile().read. Its errors propagate and nothing is written.\n  - A CONFIRMED record: prints CONFIRMED, returns ExitCode.SUCCESS and writes nothing.\n  - Otherwise, in this order:\n    1. Calls InterviewReportScreen(console).display(record, InterviewRecordFile.RECORD_PATH, InterviewReport(roots, console).keys_written(record)).\n    2. Calls InterviewKeyCarrier().carry(record, roots.project), and prints WROTE_KEY for each key written and DIFFERENT_KEY for each difference.\n    3. Prints LAST_ANSWER for the latest ANSWERED answer by date (on a tie, the last in record order). Left out when there is none.\n    4. When next_question gives a question: one line \"  <answer id>  <answer text or reason>  <state>\" per answer already in its topic, then NEXT_QUESTION. Else NEXT_TOPIC when next_topic gives a topic. Else ALL_STATED.\n    5. NEXT_STEP, with self.tool or else the record's ai_tool.\n  - Never writes INTERVIEW.md: the record is byte for byte the same after a resume. Returns ExitCode.SUCCESS.",
    "wave": 5
  },
  {
    "id": "K17",
    "title": "Revisit a topic: new answer, old one kept in its history, record back in review",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K14"
    ],
    "files": [
      "src/hscaffold/modules/setup/interviews/revisits/__init__.py",
      "src/hscaffold/modules/setup/interviews/revisits/interview_revisit.py"
    ],
    "brief": "Make the tests of K07 pass. Create the package `hscaffold.modules.setup.interviews.revisits` (an empty `__init__.py`) and `InterviewRevisit` (UC-F11-06).\n\nIt builds on:\n- `InterviewRecordFile.read` and `InterviewRecordFile.write` (K13);\n- `InterviewKeyCarrier.carry` with `overwrite` (K14);\n- the model fields `InterviewAnswer.history`, `confirmed_by` and `confirmed_on` (K11);\n- the existing errors `SEInterviewTopicUnknown` and `SEInterviewOptionUnknown`.\n\nThe old answer is never deleted, only moved into the history. A harness answer is validated and written to `harness.yaml` before the record, so that an invalid value changes neither file. Keeping the current answer writes nothing (REQ-T01-03). Do not set dependent topics to `to-review`: the catalogue of T2.10 has no `depends-on` (assumption of the plan). Use `difflib` for the nearest topics. Never log an answer's text.\n\nApplies to:\n- UC-F11-06: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md\n- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md\n- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md\n- E-F11-04: docs/specs/02-functional/f11-requirements-interview/data/e-f11-04-answer.md\n- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.revisits.interview_revisit: class InterviewRevisit.\n- NEAREST_MAX: ClassVar[int] = 3\n- NEXT_STEP: ClassVar[str] = \"Next: start the interview skill in {tool} to revisit {topic}.\"\n- def __init__(self, roots: ScopeRoots, tool: Optional[AiToolId] = None, today: Optional[date] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. today defaults to date.today().\n- def nearest(self, record: InterviewRecord, topic_id: str) -> List[str]: up to NEAREST_MAX entries \"<id> <title>\" of the record's topics closest to topic_id, closest first. It uses difflib.get_close_matches on the ids, then on the titles.\n- def revise(self, record: InterviewRecord, question: InterviewQuestion, answer: str, person: str, on: date) -> InterviewRecord\n  - Raises SEInterviewTopicUnknown when the record lacks question.topic_id, and SEInterviewOptionUnknown when answer is blank.\n  - answer is an option id when the question offers it: the new answer then holds option=<id>, answer=<option label> and source=<option.proposed_from>. Otherwise it is a typed text: option \"free\", answer stripped.\n  - When the question's current answer is ANSWERED with the same option and the same answer text, returns the record given, unchanged (the same object).\n  - Otherwise the new answer (state ANSWERED, given_by person, on, harness_key question.harness_key) replaces the current one. Its history is the current answer's history followed by the current answer itself with an empty history, oldest first. The topic is ANSWERED with no reason. The record's status becomes IN_REVIEW, with confirmed_by and confirmed_on None.\n- def save(self, question: InterviewQuestion, answer: str, person: str) -> bool\n  - Reads the record of roots.project with InterviewRecordFile().read and calls revise with self.today. When the record is unchanged, returns False and writes nothing.\n  - Otherwise, when question.harness_key is set, it first carries the keys with InterviewKeyCarrier().carry(new_record, roots.project, overwrite=[question.harness_key]). An invalid value (SEHarnessFileKeyInvalid) therefore changes neither file. Then it writes the record with InterviewRecordFile().write and returns True.\n- def show(self, topic_id: str) -> ExitCode\n  - With no terminal, raises SETerminalNonInteractiveError and reads and writes nothing.\n  - Reads the record. A topic the record lacks raises SEInterviewTopicUnknown whose cause is \"Invalid topic: <topic_id!r>.\" and whose action names nearest(record, topic_id). Nothing is written.\n  - Otherwise prints \"<id> <title>   state: <state>\", then one line per answer: \"<answer id>  <question>  <answer text or reason>  <state>  <given_by, or proposed_by: source>  <ISO date>\". For an answer with a history it adds \"  earlier answers: <n>\". Then it prints NEXT_STEP with self.tool or else the record's ai_tool. Writes nothing and returns ExitCode.SUCCESS.",
    "done_when": "`uv run pytest tests/setup/interviews/revisits -n 2` passes. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/modules/setup/interviews` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.modules.setup.interviews.revisits.interview_revisit: class InterviewRevisit.\n- NEAREST_MAX: ClassVar[int] = 3\n- NEXT_STEP: ClassVar[str] = \"Next: start the interview skill in {tool} to revisit {topic}.\"\n- def __init__(self, roots: ScopeRoots, tool: Optional[AiToolId] = None, today: Optional[date] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. today defaults to date.today().\n- def nearest(self, record: InterviewRecord, topic_id: str) -> List[str]: up to NEAREST_MAX entries \"<id> <title>\" of the record's topics closest to topic_id, closest first. It uses difflib.get_close_matches on the ids, then on the titles.\n- def revise(self, record: InterviewRecord, question: InterviewQuestion, answer: str, person: str, on: date) -> InterviewRecord\n  - Raises SEInterviewTopicUnknown when the record lacks question.topic_id, and SEInterviewOptionUnknown when answer is blank.\n  - answer is an option id when the question offers it: the new answer then holds option=<id>, answer=<option label> and source=<option.proposed_from>. Otherwise it is a typed text: option \"free\", answer stripped.\n  - When the question's current answer is ANSWERED with the same option and the same answer text, returns the record given, unchanged (the same object).\n  - Otherwise the new answer (state ANSWERED, given_by person, on, harness_key question.harness_key) replaces the current one. Its history is the current answer's history followed by the current answer itself with an empty history, oldest first. The topic is ANSWERED with no reason. The record's status becomes IN_REVIEW, with confirmed_by and confirmed_on None.\n- def save(self, question: InterviewQuestion, answer: str, person: str) -> bool\n  - Reads the record of roots.project with InterviewRecordFile().read and calls revise with self.today. When the record is unchanged, returns False and writes nothing.\n  - Otherwise, when question.harness_key is set, it first carries the keys with InterviewKeyCarrier().carry(new_record, roots.project, overwrite=[question.harness_key]). An invalid value (SEHarnessFileKeyInvalid) therefore changes neither file. Then it writes the record with InterviewRecordFile().write and returns True.\n- def show(self, topic_id: str) -> ExitCode\n  - With no terminal, raises SETerminalNonInteractiveError and reads and writes nothing.\n  - Reads the record. A topic the record lacks raises SEInterviewTopicUnknown whose cause is \"Invalid topic: <topic_id!r>.\" and whose action names nearest(record, topic_id). Nothing is written.\n  - Otherwise prints \"<id> <title>   state: <state>\", then one line per answer: \"<answer id>  <question>  <answer text or reason>  <state>  <given_by, or proposed_by: source>  <ISO date>\". For an answer with a history it adds \"  earlier answers: <n>\". Then it prints NEXT_STEP with self.tool or else the record's ai_tool. Writes nothing and returns ExitCode.SUCCESS.",
    "wave": 5
  },
  {
    "id": "K18",
    "title": "Review and confirm the interview record",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/modules/setup/interviews/reviews/__init__.py",
      "src/hscaffold/modules/setup/interviews/reviews/interview_review.py"
    ],
    "brief": "Make the tests of K08 pass. Create the package `hscaffold.modules.setup.interviews.reviews` (an empty `__init__.py`) and `InterviewReview` (UC-F11-05).\n\nIt builds on:\n- `InterviewRecordFile.read` and `InterviewRecordFile.write` (K13);\n- `InterviewReportScreen` and `InterviewReport.keys_written` (K15);\n- `InterviewKeyCarrier.differences` (K14);\n- `record.is_confirmable` and the confirmation fields (K11);\n- the errors `SEInterviewRecordUnsettled` and `SEInterviewConfirmerMissing` (K13).\n\nConfirming is a person's act. It works only in a terminal and asks the person through `console.read`; the agent never confirms. A record with unsettled topics, proposals or a difference with `harness.yaml` is never confirmed. The review writes nothing in that case, and the record's answers never change. A review run twice with no change leaves the file byte for byte the same (REQ-T01-03).\n\nApplies to:\n- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md\n- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md\n- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md\n- E-F11-01: docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md\n- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.reviews.interview_review: class InterviewReview.\n- ClassVars:\n  - CONFIRM_QUESTION: ClassVar[str] = \"Confirm the record? (yes/no)\"\n  - NAME_QUESTION: ClassVar[str] = \"Name of the person who confirms:\"\n  - YES: ClassVar[Tuple[str, ...]] = (\"y\", \"yes\")\n  - NON_INTERACTIVE: ClassVar[str] = \"Confirming the interview record needs a person: run it in a terminal.\"\n  - ALREADY_CONFIRMED: ClassVar[str] = \"The record is confirmed on {on} by {name}.\"\n  - NOT_YET: ClassVar[str] = \"The record cannot be confirmed yet.\"\n  - DIFFERENT_KEY: ClassVar[str] = \"harness.yaml and the record differ on {key}: change harness.yaml, or revisit its topic with hscaffold interview --topic.\"\n  - STAYS: ClassVar[str] = \"The record stays in review.\"\n  - NO_NAME: ClassVar[str] = \"A confirmation needs the name of the person who confirms.\"\n  - CONFIRMED: ClassVar[str] = \"Confirmed {path} on {on} by {name}.\"\n  - NEXT_STEP: ClassVar[str] = \"Next step: generate the specifications from the record, then run hscaffold init.\"\n- def __init__(self, roots: ScopeRoots, today: Optional[date] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. today defaults to date.today().\n- def confirm(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord\n  - Raises SEInterviewRecordUnsettled when record.is_confirmable is False. Its cause names the unsettled topic ids, or the number of proposals left.\n  - Raises SEInterviewConfirmerMissing when person is blank.\n  - Returns the record with status CONFIRMED, confirmed_by set to person stripped, and confirmed_on set to on.\n- def review(self) -> ExitCode\n  - With no terminal, raises SETerminalNonInteractiveError with NON_INTERACTIVE, and reads and writes nothing.\n  - Reads the record with InterviewRecordFile().read; its errors propagate. An already CONFIRMED record: prints ALREADY_CONFIRMED, returns SUCCESS and writes nothing.\n  - Calls InterviewReportScreen(console).display(record, InterviewRecordFile.RECORD_PATH, InterviewReport(roots, console).keys_written(record)).\n  - Unsettled topics or proposals: prints NOT_YET, returns ExitCode.FAILURE and writes nothing.\n  - InterviewKeyCarrier().differences(record, roots.project) is not empty: prints DIFFERENT_KEY per key, returns ExitCode.FAILURE and writes nothing.\n  - Otherwise writes the record with status IN_REVIEW, unless it already is in review, then asks CONFIRM_QUESTION with console.read. An answer not in YES (case and surrounding spaces ignored), or None, prints STAYS and returns ExitCode.SUCCESS.\n  - On yes, asks NAME_QUESTION. A blank or None name prints NO_NAME and returns ExitCode.FAILURE, and the record stays in review.\n  - Otherwise writes confirm(record, name, self.today) with InterviewRecordFile().write, prints CONFIRMED and NEXT_STEP, and returns ExitCode.SUCCESS.\n  - A review run twice with no change leaves the file byte for byte the same.",
    "done_when": "`uv run pytest tests/setup/interviews/reviews -n 2` passes. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/modules/setup/interviews` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.modules.setup.interviews.reviews.interview_review: class InterviewReview.\n- ClassVars:\n  - CONFIRM_QUESTION: ClassVar[str] = \"Confirm the record? (yes/no)\"\n  - NAME_QUESTION: ClassVar[str] = \"Name of the person who confirms:\"\n  - YES: ClassVar[Tuple[str, ...]] = (\"y\", \"yes\")\n  - NON_INTERACTIVE: ClassVar[str] = \"Confirming the interview record needs a person: run it in a terminal.\"\n  - ALREADY_CONFIRMED: ClassVar[str] = \"The record is confirmed on {on} by {name}.\"\n  - NOT_YET: ClassVar[str] = \"The record cannot be confirmed yet.\"\n  - DIFFERENT_KEY: ClassVar[str] = \"harness.yaml and the record differ on {key}: change harness.yaml, or revisit its topic with hscaffold interview --topic.\"\n  - STAYS: ClassVar[str] = \"The record stays in review.\"\n  - NO_NAME: ClassVar[str] = \"A confirmation needs the name of the person who confirms.\"\n  - CONFIRMED: ClassVar[str] = \"Confirmed {path} on {on} by {name}.\"\n  - NEXT_STEP: ClassVar[str] = \"Next step: generate the specifications from the record, then run hscaffold init.\"\n- def __init__(self, roots: ScopeRoots, today: Optional[date] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None. today defaults to date.today().\n- def confirm(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord\n  - Raises SEInterviewRecordUnsettled when record.is_confirmable is False. Its cause names the unsettled topic ids, or the number of proposals left.\n  - Raises SEInterviewConfirmerMissing when person is blank.\n  - Returns the record with status CONFIRMED, confirmed_by set to person stripped, and confirmed_on set to on.\n- def review(self) -> ExitCode\n  - With no terminal, raises SETerminalNonInteractiveError with NON_INTERACTIVE, and reads and writes nothing.\n  - Reads the record with InterviewRecordFile().read; its errors propagate. An already CONFIRMED record: prints ALREADY_CONFIRMED, returns SUCCESS and writes nothing.\n  - Calls InterviewReportScreen(console).display(record, InterviewRecordFile.RECORD_PATH, InterviewReport(roots, console).keys_written(record)).\n  - Unsettled topics or proposals: prints NOT_YET, returns ExitCode.FAILURE and writes nothing.\n  - InterviewKeyCarrier().differences(record, roots.project) is not empty: prints DIFFERENT_KEY per key, returns ExitCode.FAILURE and writes nothing.\n  - Otherwise writes the record with status IN_REVIEW, unless it already is in review, then asks CONFIRM_QUESTION with console.read. An answer not in YES (case and surrounding spaces ignored), or None, prints STAYS and returns ExitCode.SUCCESS.\n  - On yes, asks NAME_QUESTION. A blank or None name prints NO_NAME and returns ExitCode.FAILURE, and the record stays in review.\n  - Otherwise writes confirm(record, name, self.today) with InterviewRecordFile().write, prints CONFIRMED and NEXT_STEP, and returns ExitCode.SUCCESS.\n  - A review run twice with no change leaves the file byte for byte the same.",
    "wave": 5
  },
  {
    "id": "K19",
    "title": "Dispatch the interview modes in the interview module",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K10",
      "K15",
      "K16",
      "K17",
      "K18"
    ],
    "files": [
      "src/hscaffold/modules/setup/interviews/interview.py"
    ],
    "brief": "Make the module part of the tests of K09 pass, and the end-to-end tests of K10 that do not need the command. Add `dispatch` and `RESUME_OFFER` to `Interview` in src/hscaffold/modules/setup/interviews/interview.py:\n- `dispatch` branches on the four modes and builds `InterviewReport` (K15), `InterviewResume` (K16), `InterviewRevisit` (K17) or `InterviewReview` (K18) from its own attributes, without passing a logger;\n- `interview()` prints `RESUME_OFFER` after `RECORD_KEPT` when the record exists.\n\nThe command class may hold no branch, so this module is where the modes are chosen. Keep the existing behaviour of `interview()` otherwise.\n\nApplies to:\n- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md\n- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md\n- UC-F11-06: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md\n- UC-F11-07: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md\n- S-F11-02: docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md\n- the repository layout: docs/specs/03-technical/repository-layout.md\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.interview: class Interview. Its constructor (roots, engine_version, tool, source, today, toolset, console, logger) and interview() are unchanged. It gains:\n- RESUME_OFFER: ClassVar[str] = \"Resume it with hscaffold interview --resume, or review it with hscaffold interview --review.\"\n- def dispatch(self, report: bool = False, resume: bool = False, review: bool = False, topic: Optional[str] = None) -> ExitCode\n  - When more than one of report, resume, review and topic (not None) is given, raises SEInterviewOptionsConflict (exit 2), and reads and writes nothing.\n  - When none is given, returns self.interview().\n  - report: returns InterviewReport(self.roots, self.console).report().\n  - resume: returns InterviewResume(self.roots, self.source, self.tool, self.console).resume().\n  - review: returns InterviewReview(self.roots, self.today, self.console).review().\n  - topic: returns InterviewRevisit(self.roots, self.tool, self.today, self.console).show(topic).\n- interview(): when the record already exists, prints RECORD_KEPT, then RESUME_OFFER.\n\nModule hscaffold.commands.interviews.interview: class InterviewCommand(LifecycleCommand). NAME, HELP, TOOL_HELP, __init__ and callback are unchanged. It gains:\n- REPORT_HELP, RESUME_HELP, REVIEW_HELP and TOPIC_HELP: ClassVar[str], the help of each new option.\n- def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option(\"--tool\", help=InterviewCommand.TOOL_HELP)] = None, report: Annotated[bool, typer.Option(\"--report\", help=InterviewCommand.REPORT_HELP)] = False, resume: Annotated[bool, typer.Option(\"--resume\", help=InterviewCommand.RESUME_HELP)] = False, review: Annotated[bool, typer.Option(\"--review\", help=InterviewCommand.REVIEW_HELP)] = False, topic: Annotated[Optional[str], typer.Option(\"--topic\", help=InterviewCommand.TOPIC_HELP)] = None) -> None\n  - Holds no logic: code = Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).dispatch(report, resume, review, topic), then self._leave(ctx, code).\n- `hscaffold interview --report` runs without a terminal and exits 0 or 1. The other modes exit 2 without a terminal, as `hscaffold interview` does.",
    "done_when": "`uv run pytest tests/setup/interviews -n 2` passes. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/modules/setup/interviews` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.modules.setup.interviews.interview: class Interview. Its constructor (roots, engine_version, tool, source, today, toolset, console, logger) and interview() are unchanged. It gains:\n- RESUME_OFFER: ClassVar[str] = \"Resume it with hscaffold interview --resume, or review it with hscaffold interview --review.\"\n- def dispatch(self, report: bool = False, resume: bool = False, review: bool = False, topic: Optional[str] = None) -> ExitCode\n  - When more than one of report, resume, review and topic (not None) is given, raises SEInterviewOptionsConflict (exit 2), and reads and writes nothing.\n  - When none is given, returns self.interview().\n  - report: returns InterviewReport(self.roots, self.console).report().\n  - resume: returns InterviewResume(self.roots, self.source, self.tool, self.console).resume().\n  - review: returns InterviewReview(self.roots, self.today, self.console).review().\n  - topic: returns InterviewRevisit(self.roots, self.tool, self.today, self.console).show(topic).\n- interview(): when the record already exists, prints RECORD_KEPT, then RESUME_OFFER.\n\nModule hscaffold.commands.interviews.interview: class InterviewCommand(LifecycleCommand). NAME, HELP, TOOL_HELP, __init__ and callback are unchanged. It gains:\n- REPORT_HELP, RESUME_HELP, REVIEW_HELP and TOPIC_HELP: ClassVar[str], the help of each new option.\n- def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option(\"--tool\", help=InterviewCommand.TOOL_HELP)] = None, report: Annotated[bool, typer.Option(\"--report\", help=InterviewCommand.REPORT_HELP)] = False, resume: Annotated[bool, typer.Option(\"--resume\", help=InterviewCommand.RESUME_HELP)] = False, review: Annotated[bool, typer.Option(\"--review\", help=InterviewCommand.REVIEW_HELP)] = False, topic: Annotated[Optional[str], typer.Option(\"--topic\", help=InterviewCommand.TOPIC_HELP)] = None) -> None\n  - Holds no logic: code = Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).dispatch(report, resume, review, topic), then self._leave(ctx, code).\n- `hscaffold interview --report` runs without a terminal and exits 0 or 1. The other modes exit 2 without a terminal, as `hscaffold interview` does.",
    "wave": 6
  },
  {
    "id": "K20",
    "title": "The --report, --resume, --review and --topic options of hscaffold interview",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K10",
      "K19"
    ],
    "files": [
      "src/hscaffold/commands/interviews/interview.py"
    ],
    "brief": "Make the command tests of K09 and the end-to-end tests of K10 pass. In `InterviewCommand`, add the four Typer options and their help texts, and call `Interview(...).dispatch(report, resume, review, topic)` (K19).\n\nThe class holds no logic, as AGENT.md requires (Harness-Scaffold section): no branch, loop, `try`, `with` or comprehension; its one `if` is the logger default. Typer is imported only in `src/hscaffold/commands/`. The folder src/hscaffold/commands already holds five Python files; this task adds none and changes only commands/interviews/interview.py.\n\nApplies to:\n- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md\n- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md\n- UC-F11-06: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md\n- S-F11-02: docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md\n- REQ-T09-06: docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md\n- the repository layout: docs/specs/03-technical/repository-layout.md\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.interviews.interview: class Interview. Its constructor (roots, engine_version, tool, source, today, toolset, console, logger) and interview() are unchanged. It gains:\n- RESUME_OFFER: ClassVar[str] = \"Resume it with hscaffold interview --resume, or review it with hscaffold interview --review.\"\n- def dispatch(self, report: bool = False, resume: bool = False, review: bool = False, topic: Optional[str] = None) -> ExitCode\n  - When more than one of report, resume, review and topic (not None) is given, raises SEInterviewOptionsConflict (exit 2), and reads and writes nothing.\n  - When none is given, returns self.interview().\n  - report: returns InterviewReport(self.roots, self.console).report().\n  - resume: returns InterviewResume(self.roots, self.source, self.tool, self.console).resume().\n  - review: returns InterviewReview(self.roots, self.today, self.console).review().\n  - topic: returns InterviewRevisit(self.roots, self.tool, self.today, self.console).show(topic).\n- interview(): when the record already exists, prints RECORD_KEPT, then RESUME_OFFER.\n\nModule hscaffold.commands.interviews.interview: class InterviewCommand(LifecycleCommand). NAME, HELP, TOOL_HELP, __init__ and callback are unchanged. It gains:\n- REPORT_HELP, RESUME_HELP, REVIEW_HELP and TOPIC_HELP: ClassVar[str], the help of each new option.\n- def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option(\"--tool\", help=InterviewCommand.TOOL_HELP)] = None, report: Annotated[bool, typer.Option(\"--report\", help=InterviewCommand.REPORT_HELP)] = False, resume: Annotated[bool, typer.Option(\"--resume\", help=InterviewCommand.RESUME_HELP)] = False, review: Annotated[bool, typer.Option(\"--review\", help=InterviewCommand.REVIEW_HELP)] = False, topic: Annotated[Optional[str], typer.Option(\"--topic\", help=InterviewCommand.TOPIC_HELP)] = None) -> None\n  - Holds no logic: code = Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).dispatch(report, resume, review, topic), then self._leave(ctx, code).\n- `hscaffold interview --report` runs without a terminal and exits 0 or 1. The other modes exit 2 without a terminal, as `hscaffold interview` does.",
    "done_when": "`uv run pytest tests/setup/commands/test_interview.py tests/e2e/interviews -n 2` passes. `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/commands` and `uv run mypy src/hscaffold` pass.",
    "interface": "Module hscaffold.modules.setup.interviews.interview: class Interview. Its constructor (roots, engine_version, tool, source, today, toolset, console, logger) and interview() are unchanged. It gains:\n- RESUME_OFFER: ClassVar[str] = \"Resume it with hscaffold interview --resume, or review it with hscaffold interview --review.\"\n- def dispatch(self, report: bool = False, resume: bool = False, review: bool = False, topic: Optional[str] = None) -> ExitCode\n  - When more than one of report, resume, review and topic (not None) is given, raises SEInterviewOptionsConflict (exit 2), and reads and writes nothing.\n  - When none is given, returns self.interview().\n  - report: returns InterviewReport(self.roots, self.console).report().\n  - resume: returns InterviewResume(self.roots, self.source, self.tool, self.console).resume().\n  - review: returns InterviewReview(self.roots, self.today, self.console).review().\n  - topic: returns InterviewRevisit(self.roots, self.tool, self.today, self.console).show(topic).\n- interview(): when the record already exists, prints RECORD_KEPT, then RESUME_OFFER.\n\nModule hscaffold.commands.interviews.interview: class InterviewCommand(LifecycleCommand). NAME, HELP, TOOL_HELP, __init__ and callback are unchanged. It gains:\n- REPORT_HELP, RESUME_HELP, REVIEW_HELP and TOPIC_HELP: ClassVar[str], the help of each new option.\n- def interview(self, ctx: typer.Context, tool: Annotated[Optional[AiToolId], typer.Option(\"--tool\", help=InterviewCommand.TOOL_HELP)] = None, report: Annotated[bool, typer.Option(\"--report\", help=InterviewCommand.REPORT_HELP)] = False, resume: Annotated[bool, typer.Option(\"--resume\", help=InterviewCommand.RESUME_HELP)] = False, review: Annotated[bool, typer.Option(\"--review\", help=InterviewCommand.REVIEW_HELP)] = False, topic: Annotated[Optional[str], typer.Option(\"--topic\", help=InterviewCommand.TOPIC_HELP)] = None) -> None\n  - Holds no logic: code = Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).dispatch(report, resume, review, topic), then self._leave(ctx, code).\n- `hscaffold interview --report` runs without a terminal and exits 0 or 1. The other modes exit 2 without a terminal, as `hscaffold interview` does.",
    "wave": 7
  },
  {
    "id": "K23",
    "title": "README of the setup module: check, report, resume, revisit, review and keys",
    "agent": "doc-writer",
    "depends_on": [
      "K13",
      "K14",
      "K15",
      "K16",
      "K17",
      "K18",
      "K19"
    ],
    "files": [
      "src/hscaffold/modules/setup/README.md",
      "src/hscaffold/modules/setup/.graphify/graph.svg",
      "src/hscaffold/modules/setup/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update src/hscaffold/modules/setup/README.md, in its Status note, overview, business logic, how it works, structure and usage, for the new parts of the requirements interview:\n- reading the record (`InterviewRecordFile.read`);\n- the check and coverage report (`InterviewReport`, `InterviewReportScreen`, S-F11-02);\n- the resume (`InterviewResume`);\n- the revisit (`InterviewRevisit`);\n- the review and confirmation (`InterviewReview`);\n- the carrying of the technical answers into `harness.yaml` (`InterviewKeyCarrier`);\n- `Interview.dispatch`.\n\nAdd a Mermaid diagram of the record's life (draft, in-review, confirmed, back to in-review after a revisit) and of the answers flowing into `harness.yaml` and the wizard. State the plan's assumptions that the specifications leave open: keys carried only for the sections the wizard reads, differences listed rather than settled, no write of the record on resume. Follow the shape of the `readme` skill (.claude/skills/readme/).\n\nRedraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/modules/setup`. Leave src/hscaffold/modules/README.md and src/hscaffold/README.md to the integration: they are containers.\n\nApplies to:\n- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md\n- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md\n- UC-F11-06: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md\n- UC-F11-07: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md\n- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md\n- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md\n- FL-F11-02: docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-02-from-the-technical-answers-to-the-project-setup.md\n- S-F11-02: docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md\n- the repository layout: docs/specs/03-technical/repository-layout.md",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/modules/setup` prints nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K24",
    "title": "README of the commands: the new options of hscaffold interview",
    "agent": "doc-writer",
    "depends_on": [
      "K20"
    ],
    "files": [
      "src/hscaffold/commands/README.md",
      "src/hscaffold/commands/.graphify/graph.svg",
      "src/hscaffold/commands/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update src/hscaffold/commands/README.md with the new options of `hscaffold interview`:\n- `--report`: prints the coverage report and exits 0, or 1 when the record cannot be confirmed; it runs without a terminal and changes nothing;\n- `--resume`, `--review` and `--topic <id>`: these need a terminal;\n- the options cannot be combined: two at once exit 2.\n\nGive usage examples and keep the shape of the `readme` skill (.claude/skills/readme/), with its Mermaid diagram showing the command calling `Interview.dispatch`. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/commands`.\n\nApplies to:\n- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md\n- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md\n- UC-F11-06: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md\n- S-F11-02: docs/specs/02-functional/f11-requirements-interview/screens/s-f11-02-interview-coverage-report.md",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/commands` prints nothing.",
    "interface": "",
    "wave": 8
  },
  {
    "id": "K25",
    "title": "README of the end-to-end tests: the interview flow",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K20"
    ],
    "files": [
      "tests/e2e/README.md",
      "tests/e2e/.graphify/graph.svg",
      "tests/e2e/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update tests/e2e/README.md for the new folder tests/e2e/interviews/, beside generations/. Explain what each test of tests/e2e/interviews/test_interview_flow.py proves, mapped to the six acceptance criteria of T2.12:\n- the check names a topic with no state;\n- the coverage is shown;\n- a killed interview resumes at its next question;\n- a revisit keeps the old answer in its history;\n- the keys of a scripted interview are skipped by `hscaffold init`;\n- an unconfirmed record is reported.\n\nAlso say how to run the tests (`uv run pytest tests/e2e/interviews -n 2`). Keep the shape of the `readme` skill (.claude/skills/readme/). Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder tests/e2e`.\n\nApplies to:\n- BR-F11-01: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md\n- BR-F11-07: docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md\n- UC-F11-04: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md\n- UC-F11-05: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md\n- UC-F11-06: docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder tests/e2e` prints nothing.",
    "interface": "",
    "wave": 8
  }
]
```

</details>
