# 🎫 T5.13: Specifications generated from `INTERVIEW.md` by writer and reviewer agents

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F4-04](../../specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md)
- [📝 UC-F11-05](../../specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)
- [📏 BR-F11-06](../../specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md)
- [🔀 FL-F11-01 From the interview to the specifications](../../specs/02-functional/f11-requirements-interview/flows/fl-f11-01-from-the-interview-to-the-specifications.md)
- [📏 BR-F4-04 Nothing is invented](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)
- [🗃️ E-F11-01 Interview record](../../specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)
- [📌 REQ-T06-02 Agents started through the AI coding tool adapter](../../specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)
- [📜 D30 A requirements interview skill whose record generates the specifications](../../specs/06-decisions/product/d30-requirements-interview-skill.md)
- [🏗️ Architecture](../../technical/architecture.md#managed-files-and-the-orchestrator)
<!-- /ticket:specs -->

## 📑 Summary

T5.13 adds `hscaffold spec generate --from <record>`. The command reads a confirmed interview record and plans one decision page per answered answer and one question page per open topic, each with a digest. It creates the pages with the next free IDs and keeps a ledger in `<specs>/.generation.json`, so a second run changes nothing and a changed answer is rewritten. It runs one spec-writer agent per topic, in its own worktree, and integrates only the specification files of the writer's uncommitted hand-off. A read-only spec-reviewer agent then refuses any statement the record does not hold. The specification check runs at the end of each try, with up to three tries per topic. The run never writes the record and never commits. The work is split by layer:
- the models in `model/module/spec/generation/`;
- the record source, items, ledger file and errors in `module/spec/generation/`;
- the agents with their two AI-brief templates;
- the flow and its report;
- the Typer command, in the new sub-folder `command/spec/generation/`, because `command/spec/` already holds five files;
- the READMEs of `command` and `conf`.
The five test-writer tasks all come first, in wave 1. The acceptance tests (K04) no longer wait for K03: they meet K03's test helpers and stand-in tool on a test-helper contract written the same way in both briefs.

## 🧐 Assumptions

- The command name `hscaffold spec generate --from` and its exit code 2 for an unconfirmed record are Proposed in the specifications. The ticket builds them as named and treats the exit code as non-zero only, as the roadmap row says.
- Rewriting only the new or changed answers of a revisited topic is Proposed, and is built as the conservative option of keeping existing pages and updating them from the record.
- The configuration key `specs.interview.record` (default `docs/INTERVIEW.md`) is a Proposed key and is read only if the plan needs it.
- The roadmap row names no budget and no screen, so none is claimed.
- The command goes into the new sub-folder `src/hscaffold/command/spec/generation/`, not `command/spec/generate.py` as the ticket names it. `command/spec/` already holds five Python files, the limit of AGENT.md.
- The run keeps a ledger in `<specs folder>/.generation.json`. It records the item, page ID, path and accepted digest of each generated page. With it, a second run on the same record writes nothing, and a changed answer is rewritten rather than given a new page (UC-F4-04 alternative flow 4a). The specifications do not name this file: it is the most conservative way to meet acceptance criterion 6.
- An item's digest is the SHA-256 of the answer's (or open topic's) JSON dump with its aliases. A change in any field of the answer makes it pending again.
- Writers run one topic at a time, with up to three tries per topic (TRIES_MAX = 3), so the next free IDs never collide. The specifications do not give a number of tries.
- The AI tool for spec generation is the project's first configured AI tool. Writer agents use AgentKind.DOC_WRITER, and reviewers AgentKind.REVIEWER with read-only tools.
- The writer and reviewer briefs are AI briefs in `conf/templates/spec/generation/`. Like `spec/mockup/brief.md`, they hold no icon or badge.
- K04 (acceptance tests) runs in wave 1 at the same time as K03, so it cannot read K03's helpers. Both briefs therefore fix the same test-helper contract: the functions `a_confirmed_record`, `a_draft_record` and `a_project` in `tests/module/spec/generation/helpers.py`, and `StandInGenerationTool(calls, invent, refuse, touch_record, commit, fail)`. K03 writes these files, and K04 only imports them.
- `src/hscaffold/command/README.md` is held by the open ticket T6.08. K11 edits it only once T6.08 is done, and otherwise reports it as blocked (TKT-19).
- The relayed request (claiming all tickets and planning those that run at the same time) was addressed to the coordinator, not to the planner. Nothing in this plan was changed for it.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05) | 5 of 5 |
| 2 | [K06](#k06) | 1 of 1 |
| 3 | [K07](#k07) | 1 of 1 |
| 4 | [K08](#k08) | 1 of 1 |
| 5 | [K09](#k09) | 1 of 1 |
| 6 | [K10](#k10) | 1 of 1 |
| 7 | [K11](#k11) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the generation models | 🧪 test-writer | none | [K06](#k06) |
| 1 | [K02](#k02) Tests of the record source, the items, the ledger file and the generation errors | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K03](#k03) Tests of the writer and reviewer agents, with a stand-in AI tool | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K04](#k04) Acceptance tests of the generation flow | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K05](#k05) Tests of the spec generate command | 🧪 test-writer | none | [K10](#k10) |
| 2 | [K06](#k06) Generation models: item, ledger entry, ledger and verdict | 🐍 implementer | [K01](#k01) | [K07](#k07), [K08](#k08) |
| 3 | [K07](#k07) Record source, items, ledger file and generation errors | 🐍 implementer | [K02](#k02), [K06](#k06) | [K08](#k08), [K09](#k09) |
| 4 | [K08](#k08) Writer and reviewer agents through worktrees, with their briefs | 🐍 implementer | [K03](#k03), [K06](#k06), [K07](#k07) | [K09](#k09), [K11](#k11) |
| 5 | [K09](#k09) The generation flow and its report | 🐍 implementer | [K04](#k04), [K07](#k07), [K08](#k08) | [K10](#k10) |
| 6 | [K10](#k10) The spec generate command and its registration | 🐍 implementer | [K05](#k05), [K09](#k09) | [K11](#k11) |
| 7 | [K11](#k11) READMEs of command and conf for spec generate | 📝 doc-writer | [K08](#k08), [K10](#k10) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the generation models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the record source, the items, the ledger file and the generation errors"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the writer and reviewer agents, with a stand-in AI tool"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Acceptance tests of the generation flow"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the spec generate command"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K06["K06 · 🐍 implementer<br/>Generation models: item, ledger entry, ledger and verdict"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K07["K07 · 🐍 implementer<br/>Record source, items, ledger file and generation errors"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Writer and reviewer agents through worktrees, with their briefs"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K09["K09 · 🐍 implementer<br/>The generation flow and its report"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K10["K10 · 🐍 implementer<br/>The spec generate command and its registration"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K11["K11 · 📝 doc-writer<br/>READMEs of command and conf for spec generate"]:::doc_writer
  end
  K01 --> K06
  K02 --> K07
  K06 --> K07
  K03 --> K08
  K06 --> K08
  K07 --> K08
  K04 --> K09
  K07 --> K09
  K08 --> K09
  K05 --> K10
  K09 --> K10
  K08 --> K11
  K10 --> K11
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the generation models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/model/module/spec/generation/item/test_item.py`
- `tests/model/module/spec/generation/item/test_enums.py`
- `tests/model/module/spec/generation/ledger/test_ledger.py`
- `tests/model/module/spec/generation/ledger/entry/test_entry.py`
- `tests/model/module/spec/generation/verdict/test_verdict.py`

**Done when:** The five test files exist, `uv run ruff check` and `uv run ruff format --check` pass on them, and `uv run pytest tests/model/module/spec/generation -n 2` fails only because the `hscaffold.model.module.spec.generation` modules do not exist yet.

**Brief:**

Write the tests of the Pydantic models that the specification generation uses (T5.13), before the code exists. They cover: the item a record asks for (GenerationItem and its enum GenerationPageKind), the ledger of generated pages (GenerationEntry, GenerationLedger) and a reviewer's verdict (GenerationVerdict). Pin them exactly on the interface of this task.

Apply:
- [📝 UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md): one page per answer or open topic, never two for one item.
- [📏 BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md).
- [📏 BR-F4-04](docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md): the verdict lists unsourced statements.
- [🗃️ E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md).
- The layout of [the repository layout](docs/specs/03-technical/repository-layout.md).

AGENT.md, Tests:
- Each model file gets one `Test<Model>` class with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`, plus cases for each validator.
- Assert the specific exception (for example `pytest.raises(SEGenerationItemInvalidDigest)`), and use `pytest.mark.parametrize` for cases of one behaviour.
- Test both the kebab-case keys (`item-id`, `spec-id`) and the snake_case names.
- `test_enums.py` holds one `TestEnums` class for GenerationPageKind: values `d` and `q`, and unique.
- No `__init__.py`, no mocks, sentence names. Import exceptions from their `exception` package.

Interface (the tests and the code meet on it): Package hscaffold.model.module.spec.generation (models only: they import only hscaffold.model and hscaffold.core.exception, and never log). Every model:
- is a pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True);
- has Field(description=...) on every field and a @field_validator(mode="before") named validate_&lt;field> that raises the field's own exception;
- strips strings and refuses an empty one, and refuses a bool where a string, a list or a number is expected;
- turns None into the default where there is one.
Every exception takes (cause: str, action: str) and subclasses its model's base. SEInvalidModelException comes from hscaffold.core.exception.

1. hscaffold.model.module.spec.generation.item.enums
   @unique class GenerationPageKind(StrEnum): DECISION = "d"; QUESTION = "q"

2. hscaffold.model.module.spec.generation.item.item
   class GenerationItem(BaseModel): one page the record asks for.
     item_id: str     (an answer id such as "TT-02.1" for a decision, a topic id such as "TT-05" for a question; no whitespace; else SEGenerationItemInvalidItemId)
     topic_id: str    (no whitespace, no dot; else SEGenerationItemInvalidTopicId)
     kind: GenerationPageKind  (a member or its value; else SEGenerationItemInvalidKind)
     title: str       (non-empty; else SEGenerationItemInvalidTitle)
     digest: str      (exactly 64 lower-case hexadecimal characters, a SHA-256; else SEGenerationItemInvalidDigest)
   hscaffold.model.module.spec.generation.item.exception re-exports, in a sorted __all__, the classes of generation_item_exceptions.py: SEInvalidGenerationItemException(SEInvalidModelException) first, then SEGenerationItemInvalidDigest, SEGenerationItemInvalidItemId, SEGenerationItemInvalidKind, SEGenerationItemInvalidTitle and SEGenerationItemInvalidTopicId, each a subclass of SEInvalidGenerationItemException.

3. hscaffold.model.module.spec.generation.ledger.entry.entry
   class GenerationEntry(BaseModel): the page made for one item.
     item_id: str     (no whitespace; else SEGenerationEntryInvalidItemId)
     spec_id: str     (the page's ID, such as "D3" or "Q1"; no whitespace; else SEGenerationEntryInvalidSpecId)
     path: str        (posix path relative to the project root: not absolute, no backslash, no drive letter, no "." or ".." segment; else SEGenerationEntryInvalidPath)
     digest: Optional[str] = None   (the item digest the page was last accepted for, None until a reviewer accepted it; else 64 lower-case hex characters; else SEGenerationEntryInvalidDigest)
   hscaffold.model.module.spec.generation.ledger.entry.exception re-exports from generation_entry_exceptions.py: SEInvalidGenerationEntryException(SEInvalidModelException), SEGenerationEntryInvalidDigest, SEGenerationEntryInvalidItemId, SEGenerationEntryInvalidPath and SEGenerationEntryInvalidSpecId.

4. hscaffold.model.module.spec.generation.ledger.ledger
   class GenerationLedger(BaseModel): the pages generated from one record.
     record: str                         (posix path of the record relative to the project root, non-empty; else SEGenerationLedgerInvalidRecord)
     entries: List[GenerationEntry] = [] (None becomes []; anything other than a list gives SEGenerationLedgerInvalidEntries)
     @model_validator(mode="after") validate_unique_entries: two entries sharing an item_id, or sharing a spec_id, give SEGenerationLedgerDuplicateEntry
     def entry(self, item_id: str) -> Optional[GenerationEntry]   (the entry whose item_id equals item_id exactly, or None)
   hscaffold.model.module.spec.generation.ledger.exception re-exports from generation_ledger_exceptions.py: SEInvalidGenerationLedgerException(SEInvalidModelException), SEGenerationLedgerDuplicateEntry, SEGenerationLedgerInvalidEntries and SEGenerationLedgerInvalidRecord.

5. hscaffold.model.module.spec.generation.verdict.verdict
   class GenerationVerdict(BaseModel): a reviewer's verdict on one page.
     path: str                 (same rule as GenerationEntry.path; else SEGenerationVerdictInvalidPath)
     accepted: bool            (only a real bool; else SEGenerationVerdictInvalidAccepted)
     unsourced: List[str] = [] (statements the record does not hold, each stripped and non-empty; None becomes []; else SEGenerationVerdictInvalidUnsourced)
     @model_validator(mode="after") validate_consistency: accepted True with a non-empty unsourced gives SEGenerationVerdictInconsistent
   hscaffold.model.module.spec.generation.verdict.exception re-exports from generation_verdict_exceptions.py: SEInvalidGenerationVerdictException(SEInvalidModelException), SEGenerationVerdictInconsistent, SEGenerationVerdictInvalidAccepted, SEGenerationVerdictInvalidPath and SEGenerationVerdictInvalidUnsourced.

### <a id="k02"></a>K02: Tests of the record source, the items, the ledger file and the generation errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/generation/exception/test_spec_generation_errors.py`
- `tests/module/spec/generation/source/test_source.py`
- `tests/module/spec/generation/item/test_item.py`
- `tests/module/spec/generation/ledger/test_ledger.py`

**Done when:** The four test files exist, `uv run ruff check` and `uv run ruff format --check` pass on them, and `uv run pytest tests/module/spec/generation/exception tests/module/spec/generation/source tests/module/spec/generation/item tests/module/spec/generation/ledger -n 2` fails only because `hscaffold.module.spec.generation` does not exist yet.

**Brief:**

Write the tests of four module parts of `hscaffold spec generate` (T5.13), before the code. Pin them on the interface of this task:
- the error family;
- GenerationSource, which reads the record and refuses an unconfirmed one;
- GenerationItems, which turns the record into the pages it asks for and keeps the pending ones;
- GenerationLedgerFile, which reads and writes `<specs>/.generation.json`.

Apply:
- [📏 BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md): only a confirmed record, the record never written, the same record giving the same items.
- [📝 UC-F11-05](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md): the confirmation step is named.
- [📝 UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md): one decision per answer and one question per open topic; not-applicable topics give nothing; a changed answer is pending again, an unchanged one is not.
- [🗃️ E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md).

Write real records with `hscaffold.module.setup.interview.record.record.InterviewRecordFile().write(path, record)` in `tmp_path`, building InterviewRecord, InterviewTopic and InterviewAnswer as their models require. A confirmed record needs confirmed-by and confirmed-on, and holds no proposal. Look at the existing tests in `tests/module/setup/interview/` for valid values.

Check these behaviours:
- The record file's bytes are unchanged after read.
- A missing, conflicted, unparsable, draft or in-review record raises SESpecGenerationRecordRefused, whose EXIT_CODE is ExitCode.USAGE and whose message names the file.
- items() gives the documented order, titles, kinds and digests.
- pending() works against a ledger.
- The ledger read of an absent file gives an empty ledger; bad JSON or a refused model gives SESpecGenerationLedgerUnreadable.
- write() returns True and then False on the same ledger, leaving the file's modification time and bytes unchanged.
- The written file is UTF-8 with LF and kebab-case keys.
- Each error's EXIT_CODE and base class.

AGENT.md, Tests: one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, specific exceptions.

Interface (the tests and the code meet on it): Builds on:
- hscaffold.module.spec.exception.SESpecError (subclass of SEError, EXIT_CODE: ClassVar[ExitCode]);
- hscaffold.core.exception.enums.ExitCode (SUCCESS = 0, FAILURE = 1, USAGE = 2);
- hscaffold.module.setup.interview.record.record.InterviewRecordFile: RECORD_PATH = "docs/INTERVIEW.md", read(path: Path) -> InterviewRecord, which raises SEInterviewRecordMissing, SEInterviewRecordConflicted or SEInterviewRecordUnparsable from hscaffold.module.setup.interview.exception and never writes, and write(path, record);
- hscaffold.model.module.setup.interview.record.record.InterviewRecord: project_name, status: RecordStatus, catalogue_version, started, ai_tool, topics, confirmed_by, confirmed_on, and the properties open_topics and proposals;
- RecordStatus (DRAFT, IN_REVIEW, CONFIRMED) in hscaffold.model.module.setup.interview.record.enums;
- InterviewTopic (id, title, part: InterviewPart, state: TopicState, reason, answers) and TopicState (ANSWERED, IN_PROGRESS, NOT_APPLICABLE, OPEN, PENDING, TO_REVIEW) in hscaffold.model.module.setup.interview.record.topic;
- InterviewAnswer (id, question, answer, option, state: AnswerState, given_by, on, harness_key, reason) and AnswerState (ANSWERED, NOT_APPLICABLE, OPEN, PROPOSED) in hscaffold.model.module.setup.interview.answer;
- the models of hscaffold.model.module.spec.generation:
  - GenerationPageKind(StrEnum): DECISION = "d", QUESTION = "q" in item.enums;
  - GenerationItem(item_id, topic_id, kind, title, digest) in item.item;
  - GenerationEntry(item_id, spec_id, path, digest: Optional[str] = None) in ledger.entry.entry;
  - GenerationLedger(record: str, entries: List[GenerationEntry] = [], entry(item_id) -> Optional[GenerationEntry]) in ledger.ledger.

1. hscaffold.module.spec.generation.exception re-exports, in a sorted __all__, the classes of spec_generation_errors.py. Each takes (cause: str, action: str):
   class SESpecGenerationError(SESpecError): EXIT_CODE = ExitCode.FAILURE
   class SESpecGenerationAgentFailed(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE. A writer or reviewer run fails, does not finish, answers no usable answer, cannot get its worktree, commits, or hands off a file it may not change.
   class SESpecGenerationCheckFailed(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE. The specification check still finds breaches after TRIES_MAX tries.
   class SESpecGenerationLedgerUnreadable(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE
   class SESpecGenerationLedgerUnwritable(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE
   class SESpecGenerationPageRefused(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE. A reviewer still refuses a page after TRIES_MAX tries.
   class SESpecGenerationRecordRefused(SESpecGenerationError): EXIT_CODE = ExitCode.USAGE. The record is missing, unreadable, conflicted, unparsable or not confirmed.
   class SESpecGenerationToolMissing(SESpecGenerationError): EXIT_CODE = ExitCode.USAGE. No AI coding tool is configured.

2. hscaffold.module.spec.generation.source.source
   class GenerationSource:
     def __init__(self, record_file: Optional[InterviewRecordFile] = None, logger: Optional[Logger] = None) -> None
     def read(self, path: Path) -> InterviewRecord
       Reads the record with InterviewRecordFile.read and never writes it.
       Raises SESpecGenerationRecordRefused (from the error) when the file is missing, conflicted or unparsable.
       Raises SESpecGenerationRecordRefused when record.status is not RecordStatus.CONFIRMED.
       The message names the file and, for an unconfirmed one, its status. The action names the step that confirms it (review and confirm the record, UC-F11-05).

3. hscaffold.module.spec.generation.item.item
   class GenerationItems:
     def __init__(self, logger: Optional[Logger] = None) -> None
     def digest(self, facts: str) -> str
       The SHA-256 hex digest (64 lower-case characters) of the UTF-8 bytes of facts.
     def items(self, record: InterviewRecord) -> List[GenerationItem]
       First, one GenerationPageKind.DECISION item per answer in state AnswerState.ANSWERED of each topic in state TopicState.ANSWERED, in the order of record.topics then of topic.answers. For each: item_id = answer.id, topic_id = topic.id, title = answer.question with its trailing spaces and "?" removed, digest = digest(answer.model_dump_json(by_alias=True)).
       Then one GenerationPageKind.QUESTION item per topic of record.open_topics, in that order (sorted by id). For each: item_id = topic_id = topic.id, title = topic.title, digest = digest(topic.model_dump_json(by_alias=True)).
       A not-applicable, pending, in-progress or to-review topic gives no item, and neither does an answer that is not answered. The same record always gives the same items.
     def pending(self, items: Sequence[GenerationItem], ledger: GenerationLedger) -> List[GenerationItem]
       The items, in their order, that have no entry in the ledger, or whose entry's digest differs from the item's digest (a None digest included).

4. hscaffold.module.spec.generation.ledger.ledger
   class GenerationLedgerFile:
     NAME: ClassVar[str] = ".generation.json"
     def __init__(self, logger: Optional[Logger] = None) -> None
     def path(self, specs_dir: Path) -> Path
       Returns specs_dir / NAME.
     def read(self, specs_dir: Path, record: str) -> GenerationLedger
       An absent file gives GenerationLedger(record=record, entries=[]).
       Raises SESpecGenerationLedgerUnreadable, from the error, for a file that is not UTF-8 JSON or that GenerationLedger refuses (SEInvalidModelException or pydantic ValidationError).
     def write(self, specs_dir: Path, ledger: GenerationLedger) -> bool
       Writes json.dumps(ledger.model_dump(mode="json", by_alias=True), indent=2) + "\n" as UTF-8 with LF line ends, atomically (a temporary file in the same folder, then os.replace).
       Returns False and leaves the file untouched when it already holds exactly those bytes, and True when it wrote them.
       Raises SESpecGenerationLedgerUnwritable, from the error, on OSError.

### <a id="k03"></a>K03: Tests of the writer and reviewer agents, with a stand-in AI tool

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/generation/agent/test_agent.py`
- `tests/module/spec/generation/agent/stand_in_tool.py`
- `tests/module/spec/generation/agent/stand_in_agent.py`
- `tests/module/spec/generation/agent/conftest.py`
- `tests/module/spec/generation/helpers.py`
- `tests/module/document/template/test_icon.py`

**Done when:** The files exist, `uv run ruff check` and `uv run ruff format --check` pass on them, `uv run pytest tests/module/document/template/test_icon.py -n 2` passes or fails only on the absent brief files, and `uv run pytest tests/module/spec/generation/agent -n 2` fails only because `hscaffold.module.spec.generation.agent` does not exist yet.

**Brief:**

Write the tests of GenerationAgents (T5.13), before the code. GenerationAgents starts:
- the spec-writer agents, each in its own worktree, handing off an uncommitted patch that the engine integrates (T5.03's WorktreeFolder and HandoffFile);
- the read-only spec-reviewer agents, which answer a verdict.

Apply:
- [📝 UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md), steps 3 to 6 and error flow 5a.
- [📌 REQ-T06-02](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md): agents only through the AI tool adapter.
- [📏 BR-F4-04](docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md): an unsourced statement makes the reviewer refuse the page.
- [📏 BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md): the record is never changed.
- [📜 D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md).

Write the stand-ins after the mock-up ones (`tests/module/spec/mockup/generation/stand_in_tool.py` and `stand_in_agent.py`): `StandInGenerationTool(FakeAiToolAdapter)` (from `tests.contract.ai.fake.tool`) runs `StandInGenerationAgent` in a real child process, in the request's worktree, with its behaviour passed through environment variables. Each stand-in class sits in its own file.

**Test-helper contract.** The acceptance tests of K04 are written at the same time and import exactly these names, so write them exactly:
- `tests/module/spec/generation/agent/stand_in_tool.py`: `class StandInGenerationTool(FakeAiToolAdapter)`, built as `StandInGenerationTool(calls: Path, invent: Optional[str] = None, refuse: Optional[str] = None, touch_record: bool = False, commit: bool = False, fail: Optional[str] = None)`:
  - every agent it starts appends one line `<kind> <task id>` to the file `calls`, so that an absent or empty file means no agent was started;
  - the writer appends the line `Sourced from the record.` to each page listed as `- <spec id> <path>` in its brief, plus the line `invent` when it is given;
  - `touch_record=True` makes the writer also append a line to `docs/INTERVIEW.md`, and `commit=True` makes it commit its changes;
  - the reviewer answers `{"status": "done", "accepted": false, "unsourced": [refuse]}` when the page holds the statement `refuse`, else `{"status": "done", "accepted": true, "unsourced": []}`;
  - `fail="writer"` or `fail="reviewer"` makes that agent's run fail.
- `tests/module/spec/generation/helpers.py`, plain functions:
  - `a_confirmed_record() -> InterviewRecord`: a confirmed record with four answered answers in answered topics, two open topics and one not-applicable topic, and no proposal;
  - `a_draft_record() -> InterviewRecord`: the same record in RecordStatus.DRAFT;
  - `a_project(tmp_path: Path, record: InterviewRecord, ai_tool: bool = True) -> Path`: makes a Git project in `tmp_path` (`git init`, a `harness.yaml` with `modules.specs` on and, when `ai_tool`, an AI tool; the specifications folder `docs/specs` made by `SpecFolder(...).init()` with `assume_yes`; `docs/INTERVIEW.md` written with `InterviewRecordFile().write`; everything committed) and returns its root.

Look at `tests/module/spec/mockup/conftest.py`, `tests/engine/orchestrator/worktree/` and `tests/module/spec/` for building ScopeRoots, harness.yaml and Git repositories.

Test:
- tool_for: the adapter given, else None for a configuration with no AI tool.
- Both briefs hold the record path, the topic, its facts, the pages and the findings, and no icon.
- write():
  - integrates the edited page into the checkout and returns it;
  - leaves no worktree folder or hand-off behind;
  - leaves HEAD unchanged (no commit);
  - raises SESpecGenerationAgentFailed, with the record bytes unchanged and nothing applied, when the writer touches the record, commits or fails.
- review(): gives an accepted verdict, a refused verdict that lists the marker statement, and SESpecGenerationAgentFailed on a failed run or an answer with no `accepted` key.

Run coroutines with `asyncio.run` (no async tests).

In `tests/module/document/template/test_icon.py`, add the two AI briefs `spec/generation/writer.md` and `spec/generation/reviewer.md` to the files left out of the document-template glob, as MOCKUP_BRIEF is, and assert that they hold no icon or badge, as the mock-up brief test does.

Interface (the tests and the code meet on it): Builds on:
- AgentRunRequestBuilder in hscaffold.engine.orchestrator.run.agent.request: build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest, and READ_ONLY_TOOLS;
- AgentRunFactory(adapter, request).create() -> AgentRun in hscaffold.engine.orchestrator.run.agent.factory.factory, awaited with execute(). Its result is Optional[AgentResult], with status: AgentStatus and output.result: an optional dict, the structured answer whose "status" key gives the status;
- SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable from hscaffold.engine.orchestrator.run.agent.exception;
- WorktreeFolder(checkout: Path, ticket: str) in hscaffold.engine.orchestrator.worktree.worktree: async create(task) -> Worktree (task, path, start_commit, base_tree), async remove(worktree), and SEWorktreeError;
- HandoffFile(checkout: Path, ticket: str) in hscaffold.engine.orchestrator.worktree.handoff.handoff: async save(worktree, HandoffStatus.DONE) -> Handoff (files), async integrate(tasks: List[str], ownership: Dict[str, List[str]]) -> IntegrationResult (integrated, refused, stopped), async remove(task), and SEHandoffCommittedError;
- AdapterLookup().ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT);
- AppConfigFile().templates() and TemplateRenderer().fill(template: Path, values: Dict[str, str]) with kebab-case placeholders written {{name}};
- AgentKind.DOC_WRITER, AgentKind.REVIEWER and AgentStatus.DONE;
- InterviewTopic (id, title, state, reason, answers of InterviewAnswer: id, question, answer, state, given_by, on);
- GenerationEntry(item_id, spec_id, path, digest) in hscaffold.model.module.spec.generation.ledger.entry.entry, and GenerationVerdict(path, accepted, unsourced) in hscaffold.model.module.spec.generation.verdict.verdict;
- SESpecGenerationAgentFailed in hscaffold.module.spec.generation.exception (EXIT_CODE ExitCode.FAILURE, takes (cause, action)).

hscaffold.module.spec.generation.agent.agent
  class GenerationAgents:
    TIMEOUT_S: ClassVar[int] = 1800
    WRITER_TEMPLATE: ClassVar[str] = "spec/generation/writer.md"
    REVIEWER_TEMPLATE: ClassVar[str] = "spec/generation/reviewer.md"
    ACCEPTED_KEY: ClassVar[str] = "accepted"
    UNSOURCED_KEY: ClassVar[str] = "unsourced"
    def __init__(self, root: Path, ticket: str, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None
      root is the project root, a Git checkout. ticket is the name of the run's worktrees and hand-offs.
    def tool_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]
      The adapter given, else the first AI tool of the project in config, else None.
    def writer_brief(self, record: str, topic: InterviewTopic, pages: Sequence[GenerationEntry], findings: Sequence[str]) -> str
      Fills conf/templates/spec/generation/writer.md with these placeholders:
      - {{record}}: the path of the record;
      - {{topic}}: "&lt;id> &lt;title>";
      - {{facts}}: one line per answer with its id, question, answer, state, given-by and date, plus the reason of an open topic;
      - {{pages}}: one "- &lt;spec id> &lt;path>" line per page;
      - {{findings}}: "None" when empty, else one "- &lt;finding>" line each.
      Raises SETemplateVariableMissing for a placeholder with no value.
    def reviewer_brief(self, record: str, topic: InterviewTopic, page: GenerationEntry) -> str
      Fills conf/templates/spec/generation/reviewer.md with {{record}}, {{topic}}, {{facts}} and {{page}} ("&lt;spec id> &lt;path>").
    async def write(self, adapter: AiToolAdapter, task: str, brief: str, specs_folder: str, record: str) -> List[str]
      1. Creates the task's worktree with WorktreeFolder(root, ticket).create(task).
      2. Runs one AgentKind.DOC_WRITER agent in it, with AgentRunRequestBuilder().build(task, AgentKind.DOC_WRITER, brief, str(worktree.path), TIMEOUT_S), then AgentRunFactory(adapter, request).create() and execute().
      3. Saves its hand-off with HandoffFile(root, ticket).save(worktree, HandoffStatus.DONE).
      4. Integrates it into root with integrate([task], {task: owned}), where owned is the hand-off's files that lie below specs_folder + "/" and are not record.
      Returns the sorted relative posix paths integrated. Always removes the worktree and the hand-off, even on failure.
      Raises SESpecGenerationAgentFailed in each of these cases, applying nothing of the hand-off and leaving the record unchanged:
      - the worktree cannot be made (SEWorktreeError);
      - the run raises SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable;
      - the result is None or its status is not AgentStatus.DONE;
      - the agent committed (SEHandoffCommittedError);
      - the integration refuses the hand-off (a file outside specs_folder, the record included) or stops on a conflict.
    async def review(self, adapter: AiToolAdapter, task: str, brief: str, path: str) -> GenerationVerdict
      Runs one AgentKind.REVIEWER agent in root, with the tools AgentRunRequestBuilder.READ_ONLY_TOOLS. Its structured answer {"status": "done", "accepted": bool, "unsourced": [str, ...]} becomes GenerationVerdict(path=path, accepted=..., unsourced=...).
      Raises SESpecGenerationAgentFailed when the run fails or does not finish, or when the answer has no "accepted" key or GenerationVerdict refuses it.
  Never logs a brief, a prompt, a page's text or a statement: only tasks, paths, counts and statuses.

Templates src/hscaffold/conf/templates/spec/generation/writer.md and reviewer.md are AI briefs. Like spec/mockup/brief.md, they hold no {{icon:...}}, no {{badge:...}} and no icon character.

### <a id="k04"></a>K04: Acceptance tests of the generation flow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/module/spec/generation/test_generation.py`
- `tests/module/spec/generation/conftest.py`

**Done when:** Both files exist, `uv run ruff check` and `uv run ruff format --check` pass on them, and `uv run pytest tests/module/spec/generation/test_generation.py -n 2` fails only because `hscaffold.module.spec.generation.generation` does not exist yet, or because K03's test helpers are not integrated yet.

**Brief:**

Write the acceptance tests of SpecGeneration.generate() (T5.13), one test per acceptance criterion of `docs/tickets/T5.13/TICKET.md`. Pin them on the interface of this task.

Apply:
- [📝 UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md), main flow, error flows 2b, 3a and 5a, and acceptance criteria 1 and 4 to 7.
- [📏 BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md).
- [📏 BR-F4-04](docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).
- [📝 UC-F11-05](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md).
- [🔀 FL-F11-01](docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-01-from-the-interview-to-the-specifications.md).

**Test-helper contract.** Task K03 is writing these helpers at the same time, so you cannot read them. Import exactly these names, by full path, and do not write these files yourself:
- `tests/module/spec/generation/agent/stand_in_tool.py`: `class StandInGenerationTool(FakeAiToolAdapter)`, built as `StandInGenerationTool(calls: Path, invent: Optional[str] = None, refuse: Optional[str] = None, touch_record: bool = False, commit: bool = False, fail: Optional[str] = None)`:
  - every agent it starts appends one line `<kind> <task id>` to the file `calls`, so that an absent or empty file means no agent was started;
  - the writer appends the line `Sourced from the record.` to each page listed as `- <spec id> <path>` in its brief, plus the line `invent` when it is given;
  - `touch_record=True` makes the writer also append a line to `docs/INTERVIEW.md`, and `commit=True` makes it commit its changes;
  - the reviewer answers `{"status": "done", "accepted": false, "unsourced": [refuse]}` when the page holds the statement `refuse`, else `{"status": "done", "accepted": true, "unsourced": []}`;
  - `fail="writer"` or `fail="reviewer"` makes that agent's run fail.
- `tests/module/spec/generation/helpers.py`, plain functions:
  - `a_confirmed_record() -> InterviewRecord`: a confirmed record with four answered answers in answered topics, two open topics and one not-applicable topic, and no proposal;
  - `a_draft_record() -> InterviewRecord`: the same record in RecordStatus.DRAFT;
  - `a_project(tmp_path: Path, record: InterviewRecord, ai_tool: bool = True) -> Path`: makes a committed Git project in `tmp_path`, with a `harness.yaml` (`modules.specs` on and an AI tool when `ai_tool`), `docs/specs` and `docs/INTERVIEW.md`, and returns its root.

Pass the stand-in tool as `adapter`.

Tests:
1. Confirmed sample record, stand-in writer and accepting reviewer:
   - ExitCode.SUCCESS;
   - four decision pages and two question pages exist, with the next free IDs (D… and Q…, numbered after any existing ones);
   - no page for the not-applicable topic;
   - the ledger names all six, with their digests;
   - `SpecCheck(roots, folder, report_format=SpecReportFormat.JSON).check()` returns ExitCode.SUCCESS;
   - the output lists the created pages.
2. Draft record: returns ExitCode.USAGE, and the checkout is byte-for-byte unchanged (no page, no ledger).
3. Reviewer stand-in that refuses a page holding the writer's invented statement (`invent` and `refuse` set to the same statement): ExitCode.FAILURE, the output names the refused page, and the pages written stay.
4. A second run on the same record: ExitCode.SUCCESS, "Nothing to generate", no agent started (the `calls` file gains no line), and every file byte-for-byte unchanged, the ledger included. Also: change one answer's text in a re-confirmed record, run again, and only that item's page is rewritten, with no new page.
5. After a run:
   - `git rev-parse HEAD` is unchanged (no commit);
   - `docs/INTERVIEW.md` bytes are unchanged;
   - no worktree folder of the run is left (`git worktree list` shows only the checkout);
   - a writer that touches the record (`touch_record=True`) makes the run fail with the record unchanged.
6. No AI tool configured (`a_project(..., ai_tool=False)`) and no adapter given: ExitCode.USAGE, nothing written, and the message names the AI tool setting.

Run everything synchronously (generate() is sync). One TestSpecGeneration class, sentence names, no mocks, no `__init__.py`. Put fixtures in conftest.py.

Interface (the tests and the code meet on it): Builds on:
- SpecFlow in hscaffold.module.spec.flow: __init__(roots, folder, console, logger), root, folder, _normalised_folder(folder) and _spec_config();
- SpecPageCreation(roots, folder) in hscaffold.module.spec.page.creation: create_all(requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]] of (spec id, path);
- SpecPageRequest(kind: str, owner: Optional[str], title: str) in hscaffold.model.module.spec.page.request;
- SpecCheck(roots, folder, console, report_format, checks, logger) in hscaffold.module.spec.check.check: read() -> SpecTree, findings(tree, config) -> List[SpecFinding], check() -> ExitCode;
- SpecReportFormat in hscaffold.model.module.spec.check.enums;
- ScopeRoots in hscaffold.model.module.lifecycle.root.roots, TerminalConsole in hscaffold.core.terminal.output.console.console, and ExitCode (SUCCESS 0, FAILURE 1, USAGE 2) in hscaffold.core.exception.enums;
- InterviewRecordFile.RECORD_PATH = "docs/INTERVIEW.md";
- GenerationSource(record_file, logger).read(path) -> InterviewRecord, raising SESpecGenerationRecordRefused;
- GenerationItems(logger): items(record) -> List[GenerationItem] (decisions, then questions) and pending(items, ledger) -> List[GenerationItem];
- GenerationLedgerFile(logger): NAME = ".generation.json", path(specs_dir), read(specs_dir, record) -> GenerationLedger and write(specs_dir, ledger) -> bool;
- GenerationAgents(root, ticket, adapter, lookup, logger): tool_for(config), writer_brief(record, topic, pages, findings), reviewer_brief(record, topic, page), async write(adapter, task, brief, specs_folder, record) -> List[str] and async review(adapter, task, brief, path) -> GenerationVerdict;
- the exceptions of hscaffold.module.spec.generation.exception: SESpecGenerationAgentFailed, SESpecGenerationCheckFailed, SESpecGenerationLedgerUnreadable, SESpecGenerationLedgerUnwritable, SESpecGenerationPageRefused, SESpecGenerationRecordRefused (USAGE) and SESpecGenerationToolMissing (USAGE);
- the models GenerationPageKind, GenerationItem, GenerationEntry, GenerationLedger and GenerationVerdict of hscaffold.model.module.spec.generation.

hscaffold.module.spec.generation.generation
  class SpecGeneration(SpecFlow):
    COMMAND: ClassVar[str] = "hscaffold spec generate"
    TICKET: ClassVar[str] = "spec-generation"
    TRIES_MAX: ClassVar[int] = 3
    def __init__(self, roots: ScopeRoots, record: Optional[str] = None, folder: Optional[str] = None, adapter: Optional[AiToolAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
      record is the path of the record, relative to the project root or absolute, and InterviewRecordFile.RECORD_PATH when None. folder is the specifications folder, docs/specs when None. adapter is the AI tool, the project's first configured one when None.
    def generate(self) -> ExitCode
      It works in this order, and writes nothing before step 5:
      1. Checks the folder and harness.yaml as every SpecFlow does. An unusable one gives its error's EXIT_CODE.
      2. Reads the record with GenerationSource. SESpecGenerationRecordRefused prints its message and returns ExitCode.USAGE.
      3. Picks the tool with GenerationAgents(root, TICKET, adapter).tool_for(config). None raises SESpecGenerationToolMissing, whose message names the AI tools setting of harness.yaml, and returns ExitCode.USAGE.
      4. Plans GenerationItems.items(record), reads the ledger with GenerationLedgerFile.read(root / folder, the record path relative to the root, posix), and keeps GenerationItems.pending. With nothing pending, it prints "Nothing to generate: every item of &lt;record> has its page." and returns ExitCode.SUCCESS, writing nothing.
      5. In one SpecPageCreation.create_all call, creates the page of each pending item that has no entry, with SpecPageRequest(kind=item.kind.value, owner=None, title=item.title). It adds one entry (digest None) per page and writes the ledger.
      6. Works on each topic with pending items, in record order, one topic at a time. Each topic gets up to TRIES_MAX tries, and each try:
         - runs GenerationAgents.write (task "spec-writer-&lt;topic id lower-case>-&lt;try>") with the topic's pages and the previous try's findings;
         - runs GenerationAgents.review on each of the topic's pages (task "spec-reviewer-&lt;spec id lower-case>-&lt;try>");
         - collects the SpecCheck findings on the topic's pages.
         When every page is accepted and there is no finding, each entry's digest becomes its item's digest and the ledger is written. Otherwise the unsourced statements and the findings go to the next try.
      7. After TRIES_MAX tries, a page still refused gives SESpecGenerationPageRefused, and a finding still there gives SESpecGenerationCheckFailed. The run prints the page and each unsourced statement or finding, keeps every page written and returns ExitCode.FAILURE. SESpecGenerationAgentFailed, SESpecGenerationLedgerUnreadable and SESpecGenerationLedgerUnwritable are printed and return ExitCode.FAILURE.
      8. On success, prints one "created &lt;spec id> &lt;path>" or "updated &lt;spec id> &lt;path>" line per page, then "Proposed items to confirm: None" or one line per proposal of the record, and returns ExitCode.SUCCESS.
      It never writes the record, never commits, and removes every worktree and hand-off it made.

hscaffold.module.spec.generation.report.report
  class GenerationReport:
    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    def write_pages(self, created: Sequence[GenerationEntry], updated: Sequence[GenerationEntry]) -> None
      Prints "created &lt;spec id> &lt;path>" and "updated &lt;spec id> &lt;path>" lines.
    def write_proposed(self, record: InterviewRecord) -> None
      Prints "Proposed items to confirm: None", or that heading and one "- &lt;answer id> &lt;question>" line per record.proposals item.
    def write_refusal(self, path: str, reasons: Sequence[str]) -> None
      Prints "refused &lt;path>", then one "  - &lt;reason>" line each.
    def write_nothing(self, record: str) -> None
      Prints "Nothing to generate: every item of &lt;record> has its page."

### <a id="k05"></a>K05: Tests of the spec generate command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/command/spec/generation/test_generate.py`
- `tests/command/spec/test_spec.py`

**Done when:** The files pass `uv run ruff check` and `uv run ruff format --check`, and `uv run pytest tests/command/spec/generation -n 2` fails only because `hscaffold.command.spec.generation.generate` does not exist yet.

**Brief:**

Write the tests of the Typer command `hscaffold spec generate --from <record> [--folder <path>]` (T5.13), before the code. Pin them on the interface of this task.

Apply:
- [📝 UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md), Commands and configuration, and error flow 2b.
- [📝 UC-F11-05](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md).
- [📏 BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md).
- The AGENT.md rule that a command class holds no logic and calls a module.

Follow the existing command tests, `tests/command/spec/mockup/test_command.py` and `tests/command/spec/test_spec.py`, for how they invoke the root Typer application and build a project in `tmp_path`.

Test:
- `hscaffold spec generate --help` lists `--from` and `--folder`.
- `hscaffold spec --help` lists `generate`.
- SpecGenerateCommand().callback() is its generate method.
- A project with a draft `docs/INTERVIEW.md` exits with code 2 and writes nothing (no page, no `.generation.json`).
- A missing record exits with code 2.

Change `tests/command/spec/test_spec.py` only if it asserts the exact list of the spec group's sub-commands, by adding `generate` to it.

One `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`.

Interface (the tests and the code meet on it): hscaffold.command.spec.generation.generate
  class SpecGenerateCommand(LifecycleCommand):   (LifecycleCommand from hscaffold.command.lifecycle.lifecycle. Typer is imported only in command/.)
    NAME: ClassVar[str] = "generate"
    HELP: ClassVar[str] = "Generate the specifications from the confirmed interview record."
    FROM_HELP: ClassVar[str] = "The interview record, docs/INTERVIEW.md when omitted."
    FOLDER_HELP: ClassVar[str] = "Folder of the specifications, docs/specs when omitted."
    def __init__(self, logger: Optional[Logger] = None) -> None
      Calls super().__init__() and stores its own logger.
    def callback(self) -> Callable[..., None]
      Returns self.generate.
    def register(self, app: typer.Typer) -> None
      Calls app.command(name=NAME, help=HELP)(self.generate).
    def generate(self, ctx: typer.Context, record: Annotated[Optional[str], typer.Option("--from", help=SpecGenerateCommand.FROM_HELP)] = None, folder: Annotated[Optional[str], typer.Option("--folder", help=SpecGenerateCommand.FOLDER_HELP)] = None) -> None
      Holds no logic: code = SpecGeneration(self._roots(), record, folder).generate(), then self._leave(ctx, code).

hscaffold.command.spec.spec.SpecCommand.register(app) also calls SpecGenerateCommand().register(group), so that `hscaffold spec generate --from <record> [--folder <path>]` exists.

The command calls hscaffold.module.spec.generation.generation.SpecGeneration(roots: ScopeRoots, record: Optional[str] = None, folder: Optional[str] = None, adapter: Optional[AiToolAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None).generate() -> ExitCode. It returns ExitCode.USAGE (2) for a missing, unparsable or unconfirmed record, or for no AI tool, and then writes nothing.

### <a id="k06"></a>K06: Generation models: item, ledger entry, ledger and verdict

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K07](#k07), [K08](#k08) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/spec/generation/__init__.py`
- `src/hscaffold/model/module/spec/generation/item/__init__.py`
- `src/hscaffold/model/module/spec/generation/item/enums.py`
- `src/hscaffold/model/module/spec/generation/item/item.py`
- `src/hscaffold/model/module/spec/generation/item/exception/__init__.py`
- `src/hscaffold/model/module/spec/generation/item/exception/generation_item_exceptions.py`
- `src/hscaffold/model/module/spec/generation/ledger/__init__.py`
- `src/hscaffold/model/module/spec/generation/ledger/ledger.py`
- `src/hscaffold/model/module/spec/generation/ledger/exception/__init__.py`
- `src/hscaffold/model/module/spec/generation/ledger/exception/generation_ledger_exceptions.py`
- `src/hscaffold/model/module/spec/generation/ledger/entry/__init__.py`
- `src/hscaffold/model/module/spec/generation/ledger/entry/entry.py`
- `src/hscaffold/model/module/spec/generation/ledger/entry/exception/__init__.py`
- `src/hscaffold/model/module/spec/generation/ledger/entry/exception/generation_entry_exceptions.py`
- `src/hscaffold/model/module/spec/generation/verdict/__init__.py`
- `src/hscaffold/model/module/spec/generation/verdict/verdict.py`
- `src/hscaffold/model/module/spec/generation/verdict/exception/__init__.py`
- `src/hscaffold/model/module/spec/generation/verdict/exception/generation_verdict_exceptions.py`

**Done when:** `uv run pytest tests/model/module/spec/generation -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` pass on the new files.

**Brief:**

Write the Pydantic models of the specification generation (T5.13) exactly as the interface of this task pins them, until the tests of K01 in `tests/model/module/spec/generation/` pass.

They hold:
- the page an item of the record asks for;
- the ledger of the pages generated from a record, which makes a second run change nothing and lets a changed answer be rewritten;
- a reviewer's verdict.

Apply:
- [📝 UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md).
- [📏 BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md).
- [📏 BR-F4-04](docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).
- [🗃️ E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md).
- [The repository layout](docs/specs/03-technical/repository-layout.md).

Follow the model rules of AGENT.md (D37, D38):
- one class per file, an enum in its folder's `enums.py` with `@unique` and `Attributes:`, and exceptions grouped in `exception/<model>_exceptions.py` and re-exported by a sorted `__all__`;
- `validate_<field>` validators in mode before, with no `@classmethod`;
- Google docstrings on everything, kebab-case keys;
- no logging, and imports only of `hscaffold.model` and `hscaffold.core.exception`.

Follow the shape of `src/hscaffold/model/module/setup/interview/record/record.py`.

Interface (the tests and the code meet on it): Package hscaffold.model.module.spec.generation (models only: they import only hscaffold.model and hscaffold.core.exception, and never log). Every model:
- is a pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True);
- has Field(description=...) on every field and a @field_validator(mode="before") named validate_&lt;field> that raises the field's own exception;
- strips strings and refuses an empty one, and refuses a bool where a string, a list or a number is expected;
- turns None into the default where there is one.
Every exception takes (cause: str, action: str) and subclasses its model's base. SEInvalidModelException comes from hscaffold.core.exception.

1. hscaffold.model.module.spec.generation.item.enums
   @unique class GenerationPageKind(StrEnum): DECISION = "d"; QUESTION = "q"

2. hscaffold.model.module.spec.generation.item.item
   class GenerationItem(BaseModel): one page the record asks for.
     item_id: str     (an answer id such as "TT-02.1" for a decision, a topic id such as "TT-05" for a question; no whitespace; else SEGenerationItemInvalidItemId)
     topic_id: str    (no whitespace, no dot; else SEGenerationItemInvalidTopicId)
     kind: GenerationPageKind  (a member or its value; else SEGenerationItemInvalidKind)
     title: str       (non-empty; else SEGenerationItemInvalidTitle)
     digest: str      (exactly 64 lower-case hexadecimal characters, a SHA-256; else SEGenerationItemInvalidDigest)
   hscaffold.model.module.spec.generation.item.exception re-exports, in a sorted __all__, the classes of generation_item_exceptions.py: SEInvalidGenerationItemException(SEInvalidModelException) first, then SEGenerationItemInvalidDigest, SEGenerationItemInvalidItemId, SEGenerationItemInvalidKind, SEGenerationItemInvalidTitle and SEGenerationItemInvalidTopicId, each a subclass of SEInvalidGenerationItemException.

3. hscaffold.model.module.spec.generation.ledger.entry.entry
   class GenerationEntry(BaseModel): the page made for one item.
     item_id: str     (no whitespace; else SEGenerationEntryInvalidItemId)
     spec_id: str     (the page's ID, such as "D3" or "Q1"; no whitespace; else SEGenerationEntryInvalidSpecId)
     path: str        (posix path relative to the project root: not absolute, no backslash, no drive letter, no "." or ".." segment; else SEGenerationEntryInvalidPath)
     digest: Optional[str] = None   (the item digest the page was last accepted for, None until a reviewer accepted it; else 64 lower-case hex characters; else SEGenerationEntryInvalidDigest)
   hscaffold.model.module.spec.generation.ledger.entry.exception re-exports from generation_entry_exceptions.py: SEInvalidGenerationEntryException(SEInvalidModelException), SEGenerationEntryInvalidDigest, SEGenerationEntryInvalidItemId, SEGenerationEntryInvalidPath and SEGenerationEntryInvalidSpecId.

4. hscaffold.model.module.spec.generation.ledger.ledger
   class GenerationLedger(BaseModel): the pages generated from one record.
     record: str                         (posix path of the record relative to the project root, non-empty; else SEGenerationLedgerInvalidRecord)
     entries: List[GenerationEntry] = [] (None becomes []; anything other than a list gives SEGenerationLedgerInvalidEntries)
     @model_validator(mode="after") validate_unique_entries: two entries sharing an item_id, or sharing a spec_id, give SEGenerationLedgerDuplicateEntry
     def entry(self, item_id: str) -> Optional[GenerationEntry]   (the entry whose item_id equals item_id exactly, or None)
   hscaffold.model.module.spec.generation.ledger.exception re-exports from generation_ledger_exceptions.py: SEInvalidGenerationLedgerException(SEInvalidModelException), SEGenerationLedgerDuplicateEntry, SEGenerationLedgerInvalidEntries and SEGenerationLedgerInvalidRecord.

5. hscaffold.model.module.spec.generation.verdict.verdict
   class GenerationVerdict(BaseModel): a reviewer's verdict on one page.
     path: str                 (same rule as GenerationEntry.path; else SEGenerationVerdictInvalidPath)
     accepted: bool            (only a real bool; else SEGenerationVerdictInvalidAccepted)
     unsourced: List[str] = [] (statements the record does not hold, each stripped and non-empty; None becomes []; else SEGenerationVerdictInvalidUnsourced)
     @model_validator(mode="after") validate_consistency: accepted True with a non-empty unsourced gives SEGenerationVerdictInconsistent
   hscaffold.model.module.spec.generation.verdict.exception re-exports from generation_verdict_exceptions.py: SEInvalidGenerationVerdictException(SEInvalidModelException), SEGenerationVerdictInconsistent, SEGenerationVerdictInvalidAccepted, SEGenerationVerdictInvalidPath and SEGenerationVerdictInvalidUnsourced.

### <a id="k07"></a>K07: Record source, items, ledger file and generation errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K06](#k06) | [K08](#k08), [K09](#k09) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/generation/__init__.py`
- `src/hscaffold/module/spec/generation/exception/__init__.py`
- `src/hscaffold/module/spec/generation/exception/spec_generation_errors.py`
- `src/hscaffold/module/spec/generation/source/__init__.py`
- `src/hscaffold/module/spec/generation/source/source.py`
- `src/hscaffold/module/spec/generation/item/__init__.py`
- `src/hscaffold/module/spec/generation/item/item.py`
- `src/hscaffold/module/spec/generation/ledger/__init__.py`
- `src/hscaffold/module/spec/generation/ledger/ledger.py`

**Done when:** `uv run pytest tests/module/spec/generation/exception tests/module/spec/generation/source tests/module/spec/generation/item tests/module/spec/generation/ledger -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` pass on the new files.

**Brief:**

Write the first module parts of `hscaffold spec generate` (T5.13) exactly as the interface of this task pins them, until the tests of K02 pass:
- the SESpecGenerationError family;
- GenerationSource, which reads the record and refuses an unconfirmed one;
- GenerationItems, which gives one decision per answered answer and one question per open topic, with their digests and the pending ones;
- GenerationLedgerFile, the one class that reads and writes `<specs>/.generation.json`.

Apply:
- [📏 BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md): only the confirmed record is read, and it is never written.
- [📝 UC-F11-05](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md).
- [📝 UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md): steps 2 and 4, alternative flows 2a and 4a, error flow 2b.
- [🗃️ E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md).

Follow AGENT.md:
- one class per file, ClassVar constants, banners, Google docstrings;
- the logger as last argument, stored by the class itself;
- `ERROR` before each raise and `raise ... from error`;
- the exception-and-log-messages skill for every message, which never logs an answer's text;
- `encoding="utf-8"`, and no `|` union.

Follow `src/hscaffold/module/spec/mockup/exception/spec_mockup_errors.py` for the error family, and the atomic write of `src/hscaffold/module/setup/interview/record/record.py`. The module layer may import `hscaffold.module.setup.interview`.

Interface (the tests and the code meet on it): Builds on:
- hscaffold.module.spec.exception.SESpecError (subclass of SEError, EXIT_CODE: ClassVar[ExitCode]);
- hscaffold.core.exception.enums.ExitCode (SUCCESS = 0, FAILURE = 1, USAGE = 2);
- hscaffold.module.setup.interview.record.record.InterviewRecordFile: RECORD_PATH = "docs/INTERVIEW.md", read(path: Path) -> InterviewRecord, which raises SEInterviewRecordMissing, SEInterviewRecordConflicted or SEInterviewRecordUnparsable from hscaffold.module.setup.interview.exception and never writes, and write(path, record);
- hscaffold.model.module.setup.interview.record.record.InterviewRecord: project_name, status: RecordStatus, catalogue_version, started, ai_tool, topics, confirmed_by, confirmed_on, and the properties open_topics and proposals;
- RecordStatus (DRAFT, IN_REVIEW, CONFIRMED) in hscaffold.model.module.setup.interview.record.enums;
- InterviewTopic (id, title, part: InterviewPart, state: TopicState, reason, answers) and TopicState (ANSWERED, IN_PROGRESS, NOT_APPLICABLE, OPEN, PENDING, TO_REVIEW) in hscaffold.model.module.setup.interview.record.topic;
- InterviewAnswer (id, question, answer, option, state: AnswerState, given_by, on, harness_key, reason) and AnswerState (ANSWERED, NOT_APPLICABLE, OPEN, PROPOSED) in hscaffold.model.module.setup.interview.answer;
- the models of hscaffold.model.module.spec.generation:
  - GenerationPageKind(StrEnum): DECISION = "d", QUESTION = "q" in item.enums;
  - GenerationItem(item_id, topic_id, kind, title, digest) in item.item;
  - GenerationEntry(item_id, spec_id, path, digest: Optional[str] = None) in ledger.entry.entry;
  - GenerationLedger(record: str, entries: List[GenerationEntry] = [], entry(item_id) -> Optional[GenerationEntry]) in ledger.ledger.

1. hscaffold.module.spec.generation.exception re-exports, in a sorted __all__, the classes of spec_generation_errors.py. Each takes (cause: str, action: str):
   class SESpecGenerationError(SESpecError): EXIT_CODE = ExitCode.FAILURE
   class SESpecGenerationAgentFailed(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE. A writer or reviewer run fails, does not finish, answers no usable answer, cannot get its worktree, commits, or hands off a file it may not change.
   class SESpecGenerationCheckFailed(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE. The specification check still finds breaches after TRIES_MAX tries.
   class SESpecGenerationLedgerUnreadable(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE
   class SESpecGenerationLedgerUnwritable(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE
   class SESpecGenerationPageRefused(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE. A reviewer still refuses a page after TRIES_MAX tries.
   class SESpecGenerationRecordRefused(SESpecGenerationError): EXIT_CODE = ExitCode.USAGE. The record is missing, unreadable, conflicted, unparsable or not confirmed.
   class SESpecGenerationToolMissing(SESpecGenerationError): EXIT_CODE = ExitCode.USAGE. No AI coding tool is configured.

2. hscaffold.module.spec.generation.source.source
   class GenerationSource:
     def __init__(self, record_file: Optional[InterviewRecordFile] = None, logger: Optional[Logger] = None) -> None
     def read(self, path: Path) -> InterviewRecord
       Reads the record with InterviewRecordFile.read and never writes it.
       Raises SESpecGenerationRecordRefused (from the error) when the file is missing, conflicted or unparsable.
       Raises SESpecGenerationRecordRefused when record.status is not RecordStatus.CONFIRMED.
       The message names the file and, for an unconfirmed one, its status. The action names the step that confirms it (review and confirm the record, UC-F11-05).

3. hscaffold.module.spec.generation.item.item
   class GenerationItems:
     def __init__(self, logger: Optional[Logger] = None) -> None
     def digest(self, facts: str) -> str
       The SHA-256 hex digest (64 lower-case characters) of the UTF-8 bytes of facts.
     def items(self, record: InterviewRecord) -> List[GenerationItem]
       First, one GenerationPageKind.DECISION item per answer in state AnswerState.ANSWERED of each topic in state TopicState.ANSWERED, in the order of record.topics then of topic.answers. For each: item_id = answer.id, topic_id = topic.id, title = answer.question with its trailing spaces and "?" removed, digest = digest(answer.model_dump_json(by_alias=True)).
       Then one GenerationPageKind.QUESTION item per topic of record.open_topics, in that order (sorted by id). For each: item_id = topic_id = topic.id, title = topic.title, digest = digest(topic.model_dump_json(by_alias=True)).
       A not-applicable, pending, in-progress or to-review topic gives no item, and neither does an answer that is not answered. The same record always gives the same items.
     def pending(self, items: Sequence[GenerationItem], ledger: GenerationLedger) -> List[GenerationItem]
       The items, in their order, that have no entry in the ledger, or whose entry's digest differs from the item's digest (a None digest included).

4. hscaffold.module.spec.generation.ledger.ledger
   class GenerationLedgerFile:
     NAME: ClassVar[str] = ".generation.json"
     def __init__(self, logger: Optional[Logger] = None) -> None
     def path(self, specs_dir: Path) -> Path
       Returns specs_dir / NAME.
     def read(self, specs_dir: Path, record: str) -> GenerationLedger
       An absent file gives GenerationLedger(record=record, entries=[]).
       Raises SESpecGenerationLedgerUnreadable, from the error, for a file that is not UTF-8 JSON or that GenerationLedger refuses (SEInvalidModelException or pydantic ValidationError).
     def write(self, specs_dir: Path, ledger: GenerationLedger) -> bool
       Writes json.dumps(ledger.model_dump(mode="json", by_alias=True), indent=2) + "\n" as UTF-8 with LF line ends, atomically (a temporary file in the same folder, then os.replace).
       Returns False and leaves the file untouched when it already holds exactly those bytes, and True when it wrote them.
       Raises SESpecGenerationLedgerUnwritable, from the error, on OSError.

### <a id="k08"></a>K08: Writer and reviewer agents through worktrees, with their briefs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K06](#k06), [K07](#k07) | [K09](#k09), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/generation/agent/__init__.py`
- `src/hscaffold/module/spec/generation/agent/agent.py`
- `src/hscaffold/conf/templates/spec/generation/writer.md`
- `src/hscaffold/conf/templates/spec/generation/reviewer.md`

**Done when:** `uv run pytest tests/module/spec/generation/agent tests/module/document/template/test_icon.py -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` pass on the new files.

**Brief:**

Write GenerationAgents and its two brief templates exactly as the interface of this task pins them, until the tests of K03 pass (`tests/module/spec/generation/agent/` and `tests/module/document/template/test_icon.py`).

GenerationAgents does two things:
- It starts each spec-writer agent through the AI tool adapter, in a worktree of its own (T5.03's WorktreeFolder). It saves the writer's uncommitted hand-off and integrates only the files below the specifications folder (HandoffFile.integrate with an exact ownership list). It always removes the worktree and the hand-off.
- It starts the read-only spec-reviewer agent and turns its structured answer into a GenerationVerdict.

Apply:
- [📝 UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md), steps 3 to 6, error flow 5a, and AI involvement.
- [📌 REQ-T06-02](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md).
- [📏 BR-F4-04](docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).
- [📏 BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md).
- [📜 D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md).
- [The architecture](docs/technical/architecture.md#managed-files-and-the-orchestrator): agents are runnables built through their factory.

Model the class on `src/hscaffold/module/spec/mockup/generation/generation.py`.

The writer brief tells the agent to:
- fill every section of its listed pages from the facts only;
- keep "(Proposed)" where the record says so;
- cite the answer or topic ID of each statement;
- update an existing page rather than create a second one;
- create any further page of the functional and technical answers only with `hscaffold spec new`;
- never edit the record, never number a page or write a navigation link by hand, and never commit;
- answer `{"status": "done"}`.

The reviewer brief asks for `{"status": "done", "accepted": ..., "unsourced": [...]}`.

Neither template holds an icon or badge placeholder (they are AI briefs, like `spec/mockup/brief.md`). Both are Markdown in `conf/templates/spec/`, with kebab-case file names.

AGENT.md: no brief, prompt, page text or statement is ever logged; the logger argument is last; the async methods come after the sync ones; Google docstrings.

Interface (the tests and the code meet on it): Builds on:
- AgentRunRequestBuilder in hscaffold.engine.orchestrator.run.agent.request: build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest, and READ_ONLY_TOOLS;
- AgentRunFactory(adapter, request).create() -> AgentRun in hscaffold.engine.orchestrator.run.agent.factory.factory, awaited with execute(). Its result is Optional[AgentResult], with status: AgentStatus and output.result: an optional dict, the structured answer whose "status" key gives the status;
- SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable from hscaffold.engine.orchestrator.run.agent.exception;
- WorktreeFolder(checkout: Path, ticket: str) in hscaffold.engine.orchestrator.worktree.worktree: async create(task) -> Worktree (task, path, start_commit, base_tree), async remove(worktree), and SEWorktreeError;
- HandoffFile(checkout: Path, ticket: str) in hscaffold.engine.orchestrator.worktree.handoff.handoff: async save(worktree, HandoffStatus.DONE) -> Handoff (files), async integrate(tasks: List[str], ownership: Dict[str, List[str]]) -> IntegrationResult (integrated, refused, stopped), async remove(task), and SEHandoffCommittedError;
- AdapterLookup().ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT);
- AppConfigFile().templates() and TemplateRenderer().fill(template: Path, values: Dict[str, str]) with kebab-case placeholders written {{name}};
- AgentKind.DOC_WRITER, AgentKind.REVIEWER and AgentStatus.DONE;
- InterviewTopic (id, title, state, reason, answers of InterviewAnswer: id, question, answer, state, given_by, on);
- GenerationEntry(item_id, spec_id, path, digest) in hscaffold.model.module.spec.generation.ledger.entry.entry, and GenerationVerdict(path, accepted, unsourced) in hscaffold.model.module.spec.generation.verdict.verdict;
- SESpecGenerationAgentFailed in hscaffold.module.spec.generation.exception (EXIT_CODE ExitCode.FAILURE, takes (cause, action)).

hscaffold.module.spec.generation.agent.agent
  class GenerationAgents:
    TIMEOUT_S: ClassVar[int] = 1800
    WRITER_TEMPLATE: ClassVar[str] = "spec/generation/writer.md"
    REVIEWER_TEMPLATE: ClassVar[str] = "spec/generation/reviewer.md"
    ACCEPTED_KEY: ClassVar[str] = "accepted"
    UNSOURCED_KEY: ClassVar[str] = "unsourced"
    def __init__(self, root: Path, ticket: str, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None
      root is the project root, a Git checkout. ticket is the name of the run's worktrees and hand-offs.
    def tool_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]
      The adapter given, else the first AI tool of the project in config, else None.
    def writer_brief(self, record: str, topic: InterviewTopic, pages: Sequence[GenerationEntry], findings: Sequence[str]) -> str
      Fills conf/templates/spec/generation/writer.md with these placeholders:
      - {{record}}: the path of the record;
      - {{topic}}: "&lt;id> &lt;title>";
      - {{facts}}: one line per answer with its id, question, answer, state, given-by and date, plus the reason of an open topic;
      - {{pages}}: one "- &lt;spec id> &lt;path>" line per page;
      - {{findings}}: "None" when empty, else one "- &lt;finding>" line each.
      Raises SETemplateVariableMissing for a placeholder with no value.
    def reviewer_brief(self, record: str, topic: InterviewTopic, page: GenerationEntry) -> str
      Fills conf/templates/spec/generation/reviewer.md with {{record}}, {{topic}}, {{facts}} and {{page}} ("&lt;spec id> &lt;path>").
    async def write(self, adapter: AiToolAdapter, task: str, brief: str, specs_folder: str, record: str) -> List[str]
      1. Creates the task's worktree with WorktreeFolder(root, ticket).create(task).
      2. Runs one AgentKind.DOC_WRITER agent in it, with AgentRunRequestBuilder().build(task, AgentKind.DOC_WRITER, brief, str(worktree.path), TIMEOUT_S), then AgentRunFactory(adapter, request).create() and execute().
      3. Saves its hand-off with HandoffFile(root, ticket).save(worktree, HandoffStatus.DONE).
      4. Integrates it into root with integrate([task], {task: owned}), where owned is the hand-off's files that lie below specs_folder + "/" and are not record.
      Returns the sorted relative posix paths integrated. Always removes the worktree and the hand-off, even on failure.
      Raises SESpecGenerationAgentFailed in each of these cases, applying nothing of the hand-off and leaving the record unchanged:
      - the worktree cannot be made (SEWorktreeError);
      - the run raises SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable;
      - the result is None or its status is not AgentStatus.DONE;
      - the agent committed (SEHandoffCommittedError);
      - the integration refuses the hand-off (a file outside specs_folder, the record included) or stops on a conflict.
    async def review(self, adapter: AiToolAdapter, task: str, brief: str, path: str) -> GenerationVerdict
      Runs one AgentKind.REVIEWER agent in root, with the tools AgentRunRequestBuilder.READ_ONLY_TOOLS. Its structured answer {"status": "done", "accepted": bool, "unsourced": [str, ...]} becomes GenerationVerdict(path=path, accepted=..., unsourced=...).
      Raises SESpecGenerationAgentFailed when the run fails or does not finish, or when the answer has no "accepted" key or GenerationVerdict refuses it.
  Never logs a brief, a prompt, a page's text or a statement: only tasks, paths, counts and statuses.

Templates src/hscaffold/conf/templates/spec/generation/writer.md and reviewer.md are AI briefs. Like spec/mockup/brief.md, they hold no {{icon:...}}, no {{badge:...}} and no icon character.

### <a id="k09"></a>K09: The generation flow and its report

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K04](#k04), [K07](#k07), [K08](#k08) | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/spec/generation/generation.py`
- `src/hscaffold/module/spec/generation/report/__init__.py`
- `src/hscaffold/module/spec/generation/report/report.py`

**Done when:** `uv run pytest tests/module/spec/generation -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` pass on the new files.

**Brief:**

Write SpecGeneration (a SpecFlow) and GenerationReport exactly as the interface of this task pins them, until the acceptance tests of K04 (`tests/module/spec/generation/test_generation.py`) pass. The flow only orchestrates GenerationSource, GenerationItems, GenerationLedgerFile, GenerationAgents, SpecPageCreation and SpecCheck. Every rule lives in those classes.

Apply:
- [📝 UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md): main flow steps 1 to 8, alternative flows 2a, 4a and 7a, error flows 2b, 3a and 5a, and acceptance criteria 1 and 4 to 7.
- [📏 BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md).
- [📏 BR-F4-04](docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).
- [📝 UC-F11-05](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md).
- [🔀 FL-F11-01](docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-01-from-the-interview-to-the-specifications.md).
- [📌 REQ-T06-02](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md).
- [The architecture](docs/technical/architecture.md#managed-files-and-the-orchestrator).

Model the error handling and the console output on `src/hscaffold/module/spec/mockup/mockup.py` (SpecMockups): how it catches SEError, prints and returns EXIT_CODE, and how it runs coroutines with asyncio.run.

Nothing is written before the record and the tool are accepted. A second run on the same record starts no agent and writes no byte. Writers run one topic at a time, so the next free IDs never collide.

AGENT.md: no answer, brief or statement in a log line; the logger argument is last; one class per file; Google docstrings.

Interface (the tests and the code meet on it): Builds on:
- SpecFlow in hscaffold.module.spec.flow: __init__(roots, folder, console, logger), root, folder, _normalised_folder(folder) and _spec_config();
- SpecPageCreation(roots, folder) in hscaffold.module.spec.page.creation: create_all(requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]] of (spec id, path);
- SpecPageRequest(kind: str, owner: Optional[str], title: str) in hscaffold.model.module.spec.page.request;
- SpecCheck(roots, folder, console, report_format, checks, logger) in hscaffold.module.spec.check.check: read() -> SpecTree, findings(tree, config) -> List[SpecFinding], check() -> ExitCode;
- SpecReportFormat in hscaffold.model.module.spec.check.enums;
- ScopeRoots in hscaffold.model.module.lifecycle.root.roots, TerminalConsole in hscaffold.core.terminal.output.console.console, and ExitCode (SUCCESS 0, FAILURE 1, USAGE 2) in hscaffold.core.exception.enums;
- InterviewRecordFile.RECORD_PATH = "docs/INTERVIEW.md";
- GenerationSource(record_file, logger).read(path) -> InterviewRecord, raising SESpecGenerationRecordRefused;
- GenerationItems(logger): items(record) -> List[GenerationItem] (decisions, then questions) and pending(items, ledger) -> List[GenerationItem];
- GenerationLedgerFile(logger): NAME = ".generation.json", path(specs_dir), read(specs_dir, record) -> GenerationLedger and write(specs_dir, ledger) -> bool;
- GenerationAgents(root, ticket, adapter, lookup, logger): tool_for(config), writer_brief(record, topic, pages, findings), reviewer_brief(record, topic, page), async write(adapter, task, brief, specs_folder, record) -> List[str] and async review(adapter, task, brief, path) -> GenerationVerdict;
- the exceptions of hscaffold.module.spec.generation.exception: SESpecGenerationAgentFailed, SESpecGenerationCheckFailed, SESpecGenerationLedgerUnreadable, SESpecGenerationLedgerUnwritable, SESpecGenerationPageRefused, SESpecGenerationRecordRefused (USAGE) and SESpecGenerationToolMissing (USAGE);
- the models GenerationPageKind, GenerationItem, GenerationEntry, GenerationLedger and GenerationVerdict of hscaffold.model.module.spec.generation.

hscaffold.module.spec.generation.generation
  class SpecGeneration(SpecFlow):
    COMMAND: ClassVar[str] = "hscaffold spec generate"
    TICKET: ClassVar[str] = "spec-generation"
    TRIES_MAX: ClassVar[int] = 3
    def __init__(self, roots: ScopeRoots, record: Optional[str] = None, folder: Optional[str] = None, adapter: Optional[AiToolAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
      record is the path of the record, relative to the project root or absolute, and InterviewRecordFile.RECORD_PATH when None. folder is the specifications folder, docs/specs when None. adapter is the AI tool, the project's first configured one when None.
    def generate(self) -> ExitCode
      It works in this order, and writes nothing before step 5:
      1. Checks the folder and harness.yaml as every SpecFlow does. An unusable one gives its error's EXIT_CODE.
      2. Reads the record with GenerationSource. SESpecGenerationRecordRefused prints its message and returns ExitCode.USAGE.
      3. Picks the tool with GenerationAgents(root, TICKET, adapter).tool_for(config). None raises SESpecGenerationToolMissing, whose message names the AI tools setting of harness.yaml, and returns ExitCode.USAGE.
      4. Plans GenerationItems.items(record), reads the ledger with GenerationLedgerFile.read(root / folder, the record path relative to the root, posix), and keeps GenerationItems.pending. With nothing pending, it prints "Nothing to generate: every item of &lt;record> has its page." and returns ExitCode.SUCCESS, writing nothing.
      5. In one SpecPageCreation.create_all call, creates the page of each pending item that has no entry, with SpecPageRequest(kind=item.kind.value, owner=None, title=item.title). It adds one entry (digest None) per page and writes the ledger.
      6. Works on each topic with pending items, in record order, one topic at a time. Each topic gets up to TRIES_MAX tries, and each try:
         - runs GenerationAgents.write (task "spec-writer-&lt;topic id lower-case>-&lt;try>") with the topic's pages and the previous try's findings;
         - runs GenerationAgents.review on each of the topic's pages (task "spec-reviewer-&lt;spec id lower-case>-&lt;try>");
         - collects the SpecCheck findings on the topic's pages.
         When every page is accepted and there is no finding, each entry's digest becomes its item's digest and the ledger is written. Otherwise the unsourced statements and the findings go to the next try.
      7. After TRIES_MAX tries, a page still refused gives SESpecGenerationPageRefused, and a finding still there gives SESpecGenerationCheckFailed. The run prints the page and each unsourced statement or finding, keeps every page written and returns ExitCode.FAILURE. SESpecGenerationAgentFailed, SESpecGenerationLedgerUnreadable and SESpecGenerationLedgerUnwritable are printed and return ExitCode.FAILURE.
      8. On success, prints one "created &lt;spec id> &lt;path>" or "updated &lt;spec id> &lt;path>" line per page, then "Proposed items to confirm: None" or one line per proposal of the record, and returns ExitCode.SUCCESS.
      It never writes the record, never commits, and removes every worktree and hand-off it made.

hscaffold.module.spec.generation.report.report
  class GenerationReport:
    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    def write_pages(self, created: Sequence[GenerationEntry], updated: Sequence[GenerationEntry]) -> None
      Prints "created &lt;spec id> &lt;path>" and "updated &lt;spec id> &lt;path>" lines.
    def write_proposed(self, record: InterviewRecord) -> None
      Prints "Proposed items to confirm: None", or that heading and one "- &lt;answer id> &lt;question>" line per record.proposals item.
    def write_refusal(self, path: str, reasons: Sequence[str]) -> None
      Prints "refused &lt;path>", then one "  - &lt;reason>" line each.
    def write_nothing(self, record: str) -> None
      Prints "Nothing to generate: every item of &lt;record> has its page."

### <a id="k10"></a>K10: The spec generate command and its registration

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K05](#k05), [K09](#k09) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/spec/generation/__init__.py`
- `src/hscaffold/command/spec/generation/generate.py`
- `src/hscaffold/command/spec/spec.py`

**Done when:** `uv run pytest tests/command/spec -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` pass on the changed files.

**Brief:**

Write SpecGenerateCommand exactly as the interface of this task pins it, and register it in SpecCommand.register, until the tests of K05 (`tests/command/spec/generation/`, `tests/command/spec/test_spec.py`) pass.

`src/hscaffold/command/spec/` already holds five Python files (change, impact, mockups, retro, spec), the AGENT.md folder limit. So the command goes into the new sub-folder `command/spec/generation/`, rather than into `command/spec/generate.py` as the ticket names it.

Apply:
- [📝 UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md), Commands and configuration: `hscaffold spec generate --from <record>`.
- [📏 BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md).
- [The repository layout](docs/specs/03-technical/repository-layout.md).

The AGENT.md command rules apply:
- Typer only in `command/`;
- the class holds no branch, loop, try, with or comprehension, and only calls `SpecGeneration(...).generate()` and `self._leave(ctx, code)`;
- nothing reads `sys.argv`.

Model it on `src/hscaffold/command/spec/mockups.py` and `impact.py`. Write the usage and the exit codes (0, 1, 2) under `Notes:` of the `generate` docstring.

Interface (the tests and the code meet on it): hscaffold.command.spec.generation.generate
  class SpecGenerateCommand(LifecycleCommand):   (LifecycleCommand from hscaffold.command.lifecycle.lifecycle. Typer is imported only in command/.)
    NAME: ClassVar[str] = "generate"
    HELP: ClassVar[str] = "Generate the specifications from the confirmed interview record."
    FROM_HELP: ClassVar[str] = "The interview record, docs/INTERVIEW.md when omitted."
    FOLDER_HELP: ClassVar[str] = "Folder of the specifications, docs/specs when omitted."
    def __init__(self, logger: Optional[Logger] = None) -> None
      Calls super().__init__() and stores its own logger.
    def callback(self) -> Callable[..., None]
      Returns self.generate.
    def register(self, app: typer.Typer) -> None
      Calls app.command(name=NAME, help=HELP)(self.generate).
    def generate(self, ctx: typer.Context, record: Annotated[Optional[str], typer.Option("--from", help=SpecGenerateCommand.FROM_HELP)] = None, folder: Annotated[Optional[str], typer.Option("--folder", help=SpecGenerateCommand.FOLDER_HELP)] = None) -> None
      Holds no logic: code = SpecGeneration(self._roots(), record, folder).generate(), then self._leave(ctx, code).

hscaffold.command.spec.spec.SpecCommand.register(app) also calls SpecGenerateCommand().register(group), so that `hscaffold spec generate --from <record> [--folder <path>]` exists.

The command calls hscaffold.module.spec.generation.generation.SpecGeneration(roots: ScopeRoots, record: Optional[str] = None, folder: Optional[str] = None, adapter: Optional[AiToolAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None).generate() -> ExitCode. It returns ExitCode.USAGE (2) for a missing, unparsable or unconfirmed record, or for no AI tool, and then writes nothing.

### <a id="k11"></a>K11: READMEs of command and conf for spec generate

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K08](#k08), [K10](#k10) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`
- `src/hscaffold/conf/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.

**Brief:**

Update the READMEs of the two non-container folders whose code this ticket changes (TKT-29), following the `readme` skill (`.claude/skills/readme/`): the root README's shape, prose on how it works, and its Mermaid diagram. Draw no graph and touch no `.graphify/` folder.

- **`src/hscaffold/command/README.md`:**
  - add `spec generate`, registered by `SpecGenerateCommand.register()` in `spec/generation/generate.py`, with its options `--from` and `--folder`, its exit codes (0 success or nothing to do, 1 an agent failure or a page still refused or failing the check, 2 a missing or unconfirmed record or no AI tool), and the module it calls (`SpecGeneration.generate()`);
  - add it to the Mermaid diagram of the spec group, the command table and the folder tree, with the new `spec/generation/` sub-folder.
- **`src/hscaffold/conf/README.md`:** add the two AI briefs `templates/spec/generation/writer.md` and `reviewer.md`, what each asks of its agent, and that they hold no icon, like `spec/mockup/brief.md`.

State only what the code and these pages say:
- [📝 UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md);
- [📏 BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md);
- [📏 BR-F4-04](docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md);
- [📜 D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md).

Write in British English, with no em dash.

`src/hscaffold/command/README.md` is held by the open ticket T6.08: edit it only once T6.08 is done, on top of its changes. If it still holds it, report it in `blocked_by` (TKT-19).

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the generation models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/spec/generation/item/test_item.py",
      "tests/model/module/spec/generation/item/test_enums.py",
      "tests/model/module/spec/generation/ledger/test_ledger.py",
      "tests/model/module/spec/generation/ledger/entry/test_entry.py",
      "tests/model/module/spec/generation/verdict/test_verdict.py"
    ],
    "brief": "Write the tests of the Pydantic models that the specification generation uses (T5.13), before the code exists. They cover: the item a record asks for (GenerationItem and its enum GenerationPageKind), the ledger of generated pages (GenerationEntry, GenerationLedger) and a reviewer's verdict (GenerationVerdict). Pin them exactly on the interface of this task.\n\nApply:\n- [UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md): one page per answer or open topic, never two for one item.\n- [BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md).\n- [BR-F4-04](docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md): the verdict lists unsourced statements.\n- [E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md).\n- The layout of [the repository layout](docs/specs/03-technical/repository-layout.md).\n\nAGENT.md, Tests:\n- Each model file gets one `Test<Model>` class with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`, plus cases for each validator.\n- Assert the specific exception (for example `pytest.raises(SEGenerationItemInvalidDigest)`), and use `pytest.mark.parametrize` for cases of one behaviour.\n- Test both the kebab-case keys (`item-id`, `spec-id`) and the snake_case names.\n- `test_enums.py` holds one `TestEnums` class for GenerationPageKind: values `d` and `q`, and unique.\n- No `__init__.py`, no mocks, sentence names. Import exceptions from their `exception` package.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.spec.generation (models only: they import only hscaffold.model and hscaffold.core.exception, and never log). Every model:\n- is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True);\n- has Field(description=...) on every field and a @field_validator(mode=\"before\") named validate_<field> that raises the field's own exception;\n- strips strings and refuses an empty one, and refuses a bool where a string, a list or a number is expected;\n- turns None into the default where there is one.\nEvery exception takes (cause: str, action: str) and subclasses its model's base. SEInvalidModelException comes from hscaffold.core.exception.\n\n1. hscaffold.model.module.spec.generation.item.enums\n   @unique class GenerationPageKind(StrEnum): DECISION = \"d\"; QUESTION = \"q\"\n\n2. hscaffold.model.module.spec.generation.item.item\n   class GenerationItem(BaseModel): one page the record asks for.\n     item_id: str     (an answer id such as \"TT-02.1\" for a decision, a topic id such as \"TT-05\" for a question; no whitespace; else SEGenerationItemInvalidItemId)\n     topic_id: str    (no whitespace, no dot; else SEGenerationItemInvalidTopicId)\n     kind: GenerationPageKind  (a member or its value; else SEGenerationItemInvalidKind)\n     title: str       (non-empty; else SEGenerationItemInvalidTitle)\n     digest: str      (exactly 64 lower-case hexadecimal characters, a SHA-256; else SEGenerationItemInvalidDigest)\n   hscaffold.model.module.spec.generation.item.exception re-exports, in a sorted __all__, the classes of generation_item_exceptions.py: SEInvalidGenerationItemException(SEInvalidModelException) first, then SEGenerationItemInvalidDigest, SEGenerationItemInvalidItemId, SEGenerationItemInvalidKind, SEGenerationItemInvalidTitle and SEGenerationItemInvalidTopicId, each a subclass of SEInvalidGenerationItemException.\n\n3. hscaffold.model.module.spec.generation.ledger.entry.entry\n   class GenerationEntry(BaseModel): the page made for one item.\n     item_id: str     (no whitespace; else SEGenerationEntryInvalidItemId)\n     spec_id: str     (the page's ID, such as \"D3\" or \"Q1\"; no whitespace; else SEGenerationEntryInvalidSpecId)\n     path: str        (posix path relative to the project root: not absolute, no backslash, no drive letter, no \".\" or \"..\" segment; else SEGenerationEntryInvalidPath)\n     digest: Optional[str] = None   (the item digest the page was last accepted for, None until a reviewer accepted it; else 64 lower-case hex characters; else SEGenerationEntryInvalidDigest)\n   hscaffold.model.module.spec.generation.ledger.entry.exception re-exports from generation_entry_exceptions.py: SEInvalidGenerationEntryException(SEInvalidModelException), SEGenerationEntryInvalidDigest, SEGenerationEntryInvalidItemId, SEGenerationEntryInvalidPath and SEGenerationEntryInvalidSpecId.\n\n4. hscaffold.model.module.spec.generation.ledger.ledger\n   class GenerationLedger(BaseModel): the pages generated from one record.\n     record: str                         (posix path of the record relative to the project root, non-empty; else SEGenerationLedgerInvalidRecord)\n     entries: List[GenerationEntry] = [] (None becomes []; anything other than a list gives SEGenerationLedgerInvalidEntries)\n     @model_validator(mode=\"after\") validate_unique_entries: two entries sharing an item_id, or sharing a spec_id, give SEGenerationLedgerDuplicateEntry\n     def entry(self, item_id: str) -> Optional[GenerationEntry]   (the entry whose item_id equals item_id exactly, or None)\n   hscaffold.model.module.spec.generation.ledger.exception re-exports from generation_ledger_exceptions.py: SEInvalidGenerationLedgerException(SEInvalidModelException), SEGenerationLedgerDuplicateEntry, SEGenerationLedgerInvalidEntries and SEGenerationLedgerInvalidRecord.\n\n5. hscaffold.model.module.spec.generation.verdict.verdict\n   class GenerationVerdict(BaseModel): a reviewer's verdict on one page.\n     path: str                 (same rule as GenerationEntry.path; else SEGenerationVerdictInvalidPath)\n     accepted: bool            (only a real bool; else SEGenerationVerdictInvalidAccepted)\n     unsourced: List[str] = [] (statements the record does not hold, each stripped and non-empty; None becomes []; else SEGenerationVerdictInvalidUnsourced)\n     @model_validator(mode=\"after\") validate_consistency: accepted True with a non-empty unsourced gives SEGenerationVerdictInconsistent\n   hscaffold.model.module.spec.generation.verdict.exception re-exports from generation_verdict_exceptions.py: SEInvalidGenerationVerdictException(SEInvalidModelException), SEGenerationVerdictInconsistent, SEGenerationVerdictInvalidAccepted, SEGenerationVerdictInvalidPath and SEGenerationVerdictInvalidUnsourced.",
    "done_when": "The five test files exist, `uv run ruff check` and `uv run ruff format --check` pass on them, and `uv run pytest tests/model/module/spec/generation -n 2` fails only because the `hscaffold.model.module.spec.generation` modules do not exist yet.",
    "interface": "Package hscaffold.model.module.spec.generation (models only: they import only hscaffold.model and hscaffold.core.exception, and never log). Every model:\n- is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True);\n- has Field(description=...) on every field and a @field_validator(mode=\"before\") named validate_<field> that raises the field's own exception;\n- strips strings and refuses an empty one, and refuses a bool where a string, a list or a number is expected;\n- turns None into the default where there is one.\nEvery exception takes (cause: str, action: str) and subclasses its model's base. SEInvalidModelException comes from hscaffold.core.exception.\n\n1. hscaffold.model.module.spec.generation.item.enums\n   @unique class GenerationPageKind(StrEnum): DECISION = \"d\"; QUESTION = \"q\"\n\n2. hscaffold.model.module.spec.generation.item.item\n   class GenerationItem(BaseModel): one page the record asks for.\n     item_id: str     (an answer id such as \"TT-02.1\" for a decision, a topic id such as \"TT-05\" for a question; no whitespace; else SEGenerationItemInvalidItemId)\n     topic_id: str    (no whitespace, no dot; else SEGenerationItemInvalidTopicId)\n     kind: GenerationPageKind  (a member or its value; else SEGenerationItemInvalidKind)\n     title: str       (non-empty; else SEGenerationItemInvalidTitle)\n     digest: str      (exactly 64 lower-case hexadecimal characters, a SHA-256; else SEGenerationItemInvalidDigest)\n   hscaffold.model.module.spec.generation.item.exception re-exports, in a sorted __all__, the classes of generation_item_exceptions.py: SEInvalidGenerationItemException(SEInvalidModelException) first, then SEGenerationItemInvalidDigest, SEGenerationItemInvalidItemId, SEGenerationItemInvalidKind, SEGenerationItemInvalidTitle and SEGenerationItemInvalidTopicId, each a subclass of SEInvalidGenerationItemException.\n\n3. hscaffold.model.module.spec.generation.ledger.entry.entry\n   class GenerationEntry(BaseModel): the page made for one item.\n     item_id: str     (no whitespace; else SEGenerationEntryInvalidItemId)\n     spec_id: str     (the page's ID, such as \"D3\" or \"Q1\"; no whitespace; else SEGenerationEntryInvalidSpecId)\n     path: str        (posix path relative to the project root: not absolute, no backslash, no drive letter, no \".\" or \"..\" segment; else SEGenerationEntryInvalidPath)\n     digest: Optional[str] = None   (the item digest the page was last accepted for, None until a reviewer accepted it; else 64 lower-case hex characters; else SEGenerationEntryInvalidDigest)\n   hscaffold.model.module.spec.generation.ledger.entry.exception re-exports from generation_entry_exceptions.py: SEInvalidGenerationEntryException(SEInvalidModelException), SEGenerationEntryInvalidDigest, SEGenerationEntryInvalidItemId, SEGenerationEntryInvalidPath and SEGenerationEntryInvalidSpecId.\n\n4. hscaffold.model.module.spec.generation.ledger.ledger\n   class GenerationLedger(BaseModel): the pages generated from one record.\n     record: str                         (posix path of the record relative to the project root, non-empty; else SEGenerationLedgerInvalidRecord)\n     entries: List[GenerationEntry] = [] (None becomes []; anything other than a list gives SEGenerationLedgerInvalidEntries)\n     @model_validator(mode=\"after\") validate_unique_entries: two entries sharing an item_id, or sharing a spec_id, give SEGenerationLedgerDuplicateEntry\n     def entry(self, item_id: str) -> Optional[GenerationEntry]   (the entry whose item_id equals item_id exactly, or None)\n   hscaffold.model.module.spec.generation.ledger.exception re-exports from generation_ledger_exceptions.py: SEInvalidGenerationLedgerException(SEInvalidModelException), SEGenerationLedgerDuplicateEntry, SEGenerationLedgerInvalidEntries and SEGenerationLedgerInvalidRecord.\n\n5. hscaffold.model.module.spec.generation.verdict.verdict\n   class GenerationVerdict(BaseModel): a reviewer's verdict on one page.\n     path: str                 (same rule as GenerationEntry.path; else SEGenerationVerdictInvalidPath)\n     accepted: bool            (only a real bool; else SEGenerationVerdictInvalidAccepted)\n     unsourced: List[str] = [] (statements the record does not hold, each stripped and non-empty; None becomes []; else SEGenerationVerdictInvalidUnsourced)\n     @model_validator(mode=\"after\") validate_consistency: accepted True with a non-empty unsourced gives SEGenerationVerdictInconsistent\n   hscaffold.model.module.spec.generation.verdict.exception re-exports from generation_verdict_exceptions.py: SEInvalidGenerationVerdictException(SEInvalidModelException), SEGenerationVerdictInconsistent, SEGenerationVerdictInvalidAccepted, SEGenerationVerdictInvalidPath and SEGenerationVerdictInvalidUnsourced.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the record source, the items, the ledger file and the generation errors",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/generation/exception/test_spec_generation_errors.py",
      "tests/module/spec/generation/source/test_source.py",
      "tests/module/spec/generation/item/test_item.py",
      "tests/module/spec/generation/ledger/test_ledger.py"
    ],
    "brief": "Write the tests of four module parts of `hscaffold spec generate` (T5.13), before the code. Pin them on the interface of this task:\n- the error family;\n- GenerationSource, which reads the record and refuses an unconfirmed one;\n- GenerationItems, which turns the record into the pages it asks for and keeps the pending ones;\n- GenerationLedgerFile, which reads and writes `<specs>/.generation.json`.\n\nApply:\n- [BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md): only a confirmed record, the record never written, the same record giving the same items.\n- [UC-F11-05](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md): the confirmation step is named.\n- [UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md): one decision per answer and one question per open topic; not-applicable topics give nothing; a changed answer is pending again, an unchanged one is not.\n- [E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md).\n\nWrite real records with `hscaffold.module.setup.interview.record.record.InterviewRecordFile().write(path, record)` in `tmp_path`, building InterviewRecord, InterviewTopic and InterviewAnswer as their models require. A confirmed record needs confirmed-by and confirmed-on, and holds no proposal. Look at the existing tests in `tests/module/setup/interview/` for valid values.\n\nCheck these behaviours:\n- The record file's bytes are unchanged after read.\n- A missing, conflicted, unparsable, draft or in-review record raises SESpecGenerationRecordRefused, whose EXIT_CODE is ExitCode.USAGE and whose message names the file.\n- items() gives the documented order, titles, kinds and digests.\n- pending() works against a ledger.\n- The ledger read of an absent file gives an empty ledger; bad JSON or a refused model gives SESpecGenerationLedgerUnreadable.\n- write() returns True and then False on the same ledger, leaving the file's modification time and bytes unchanged.\n- The written file is UTF-8 with LF and kebab-case keys.\n- Each error's EXIT_CODE and base class.\n\nAGENT.md, Tests: one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`, specific exceptions.\n\nInterface (the tests and the code meet on it): Builds on:\n- hscaffold.module.spec.exception.SESpecError (subclass of SEError, EXIT_CODE: ClassVar[ExitCode]);\n- hscaffold.core.exception.enums.ExitCode (SUCCESS = 0, FAILURE = 1, USAGE = 2);\n- hscaffold.module.setup.interview.record.record.InterviewRecordFile: RECORD_PATH = \"docs/INTERVIEW.md\", read(path: Path) -> InterviewRecord, which raises SEInterviewRecordMissing, SEInterviewRecordConflicted or SEInterviewRecordUnparsable from hscaffold.module.setup.interview.exception and never writes, and write(path, record);\n- hscaffold.model.module.setup.interview.record.record.InterviewRecord: project_name, status: RecordStatus, catalogue_version, started, ai_tool, topics, confirmed_by, confirmed_on, and the properties open_topics and proposals;\n- RecordStatus (DRAFT, IN_REVIEW, CONFIRMED) in hscaffold.model.module.setup.interview.record.enums;\n- InterviewTopic (id, title, part: InterviewPart, state: TopicState, reason, answers) and TopicState (ANSWERED, IN_PROGRESS, NOT_APPLICABLE, OPEN, PENDING, TO_REVIEW) in hscaffold.model.module.setup.interview.record.topic;\n- InterviewAnswer (id, question, answer, option, state: AnswerState, given_by, on, harness_key, reason) and AnswerState (ANSWERED, NOT_APPLICABLE, OPEN, PROPOSED) in hscaffold.model.module.setup.interview.answer;\n- the models of hscaffold.model.module.spec.generation:\n  - GenerationPageKind(StrEnum): DECISION = \"d\", QUESTION = \"q\" in item.enums;\n  - GenerationItem(item_id, topic_id, kind, title, digest) in item.item;\n  - GenerationEntry(item_id, spec_id, path, digest: Optional[str] = None) in ledger.entry.entry;\n  - GenerationLedger(record: str, entries: List[GenerationEntry] = [], entry(item_id) -> Optional[GenerationEntry]) in ledger.ledger.\n\n1. hscaffold.module.spec.generation.exception re-exports, in a sorted __all__, the classes of spec_generation_errors.py. Each takes (cause: str, action: str):\n   class SESpecGenerationError(SESpecError): EXIT_CODE = ExitCode.FAILURE\n   class SESpecGenerationAgentFailed(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE. A writer or reviewer run fails, does not finish, answers no usable answer, cannot get its worktree, commits, or hands off a file it may not change.\n   class SESpecGenerationCheckFailed(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE. The specification check still finds breaches after TRIES_MAX tries.\n   class SESpecGenerationLedgerUnreadable(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE\n   class SESpecGenerationLedgerUnwritable(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE\n   class SESpecGenerationPageRefused(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE. A reviewer still refuses a page after TRIES_MAX tries.\n   class SESpecGenerationRecordRefused(SESpecGenerationError): EXIT_CODE = ExitCode.USAGE. The record is missing, unreadable, conflicted, unparsable or not confirmed.\n   class SESpecGenerationToolMissing(SESpecGenerationError): EXIT_CODE = ExitCode.USAGE. No AI coding tool is configured.\n\n2. hscaffold.module.spec.generation.source.source\n   class GenerationSource:\n     def __init__(self, record_file: Optional[InterviewRecordFile] = None, logger: Optional[Logger] = None) -> None\n     def read(self, path: Path) -> InterviewRecord\n       Reads the record with InterviewRecordFile.read and never writes it.\n       Raises SESpecGenerationRecordRefused (from the error) when the file is missing, conflicted or unparsable.\n       Raises SESpecGenerationRecordRefused when record.status is not RecordStatus.CONFIRMED.\n       The message names the file and, for an unconfirmed one, its status. The action names the step that confirms it (review and confirm the record, UC-F11-05).\n\n3. hscaffold.module.spec.generation.item.item\n   class GenerationItems:\n     def __init__(self, logger: Optional[Logger] = None) -> None\n     def digest(self, facts: str) -> str\n       The SHA-256 hex digest (64 lower-case characters) of the UTF-8 bytes of facts.\n     def items(self, record: InterviewRecord) -> List[GenerationItem]\n       First, one GenerationPageKind.DECISION item per answer in state AnswerState.ANSWERED of each topic in state TopicState.ANSWERED, in the order of record.topics then of topic.answers. For each: item_id = answer.id, topic_id = topic.id, title = answer.question with its trailing spaces and \"?\" removed, digest = digest(answer.model_dump_json(by_alias=True)).\n       Then one GenerationPageKind.QUESTION item per topic of record.open_topics, in that order (sorted by id). For each: item_id = topic_id = topic.id, title = topic.title, digest = digest(topic.model_dump_json(by_alias=True)).\n       A not-applicable, pending, in-progress or to-review topic gives no item, and neither does an answer that is not answered. The same record always gives the same items.\n     def pending(self, items: Sequence[GenerationItem], ledger: GenerationLedger) -> List[GenerationItem]\n       The items, in their order, that have no entry in the ledger, or whose entry's digest differs from the item's digest (a None digest included).\n\n4. hscaffold.module.spec.generation.ledger.ledger\n   class GenerationLedgerFile:\n     NAME: ClassVar[str] = \".generation.json\"\n     def __init__(self, logger: Optional[Logger] = None) -> None\n     def path(self, specs_dir: Path) -> Path\n       Returns specs_dir / NAME.\n     def read(self, specs_dir: Path, record: str) -> GenerationLedger\n       An absent file gives GenerationLedger(record=record, entries=[]).\n       Raises SESpecGenerationLedgerUnreadable, from the error, for a file that is not UTF-8 JSON or that GenerationLedger refuses (SEInvalidModelException or pydantic ValidationError).\n     def write(self, specs_dir: Path, ledger: GenerationLedger) -> bool\n       Writes json.dumps(ledger.model_dump(mode=\"json\", by_alias=True), indent=2) + \"\\n\" as UTF-8 with LF line ends, atomically (a temporary file in the same folder, then os.replace).\n       Returns False and leaves the file untouched when it already holds exactly those bytes, and True when it wrote them.\n       Raises SESpecGenerationLedgerUnwritable, from the error, on OSError.",
    "done_when": "The four test files exist, `uv run ruff check` and `uv run ruff format --check` pass on them, and `uv run pytest tests/module/spec/generation/exception tests/module/spec/generation/source tests/module/spec/generation/item tests/module/spec/generation/ledger -n 2` fails only because `hscaffold.module.spec.generation` does not exist yet.",
    "interface": "Builds on:\n- hscaffold.module.spec.exception.SESpecError (subclass of SEError, EXIT_CODE: ClassVar[ExitCode]);\n- hscaffold.core.exception.enums.ExitCode (SUCCESS = 0, FAILURE = 1, USAGE = 2);\n- hscaffold.module.setup.interview.record.record.InterviewRecordFile: RECORD_PATH = \"docs/INTERVIEW.md\", read(path: Path) -> InterviewRecord, which raises SEInterviewRecordMissing, SEInterviewRecordConflicted or SEInterviewRecordUnparsable from hscaffold.module.setup.interview.exception and never writes, and write(path, record);\n- hscaffold.model.module.setup.interview.record.record.InterviewRecord: project_name, status: RecordStatus, catalogue_version, started, ai_tool, topics, confirmed_by, confirmed_on, and the properties open_topics and proposals;\n- RecordStatus (DRAFT, IN_REVIEW, CONFIRMED) in hscaffold.model.module.setup.interview.record.enums;\n- InterviewTopic (id, title, part: InterviewPart, state: TopicState, reason, answers) and TopicState (ANSWERED, IN_PROGRESS, NOT_APPLICABLE, OPEN, PENDING, TO_REVIEW) in hscaffold.model.module.setup.interview.record.topic;\n- InterviewAnswer (id, question, answer, option, state: AnswerState, given_by, on, harness_key, reason) and AnswerState (ANSWERED, NOT_APPLICABLE, OPEN, PROPOSED) in hscaffold.model.module.setup.interview.answer;\n- the models of hscaffold.model.module.spec.generation:\n  - GenerationPageKind(StrEnum): DECISION = \"d\", QUESTION = \"q\" in item.enums;\n  - GenerationItem(item_id, topic_id, kind, title, digest) in item.item;\n  - GenerationEntry(item_id, spec_id, path, digest: Optional[str] = None) in ledger.entry.entry;\n  - GenerationLedger(record: str, entries: List[GenerationEntry] = [], entry(item_id) -> Optional[GenerationEntry]) in ledger.ledger.\n\n1. hscaffold.module.spec.generation.exception re-exports, in a sorted __all__, the classes of spec_generation_errors.py. Each takes (cause: str, action: str):\n   class SESpecGenerationError(SESpecError): EXIT_CODE = ExitCode.FAILURE\n   class SESpecGenerationAgentFailed(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE. A writer or reviewer run fails, does not finish, answers no usable answer, cannot get its worktree, commits, or hands off a file it may not change.\n   class SESpecGenerationCheckFailed(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE. The specification check still finds breaches after TRIES_MAX tries.\n   class SESpecGenerationLedgerUnreadable(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE\n   class SESpecGenerationLedgerUnwritable(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE\n   class SESpecGenerationPageRefused(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE. A reviewer still refuses a page after TRIES_MAX tries.\n   class SESpecGenerationRecordRefused(SESpecGenerationError): EXIT_CODE = ExitCode.USAGE. The record is missing, unreadable, conflicted, unparsable or not confirmed.\n   class SESpecGenerationToolMissing(SESpecGenerationError): EXIT_CODE = ExitCode.USAGE. No AI coding tool is configured.\n\n2. hscaffold.module.spec.generation.source.source\n   class GenerationSource:\n     def __init__(self, record_file: Optional[InterviewRecordFile] = None, logger: Optional[Logger] = None) -> None\n     def read(self, path: Path) -> InterviewRecord\n       Reads the record with InterviewRecordFile.read and never writes it.\n       Raises SESpecGenerationRecordRefused (from the error) when the file is missing, conflicted or unparsable.\n       Raises SESpecGenerationRecordRefused when record.status is not RecordStatus.CONFIRMED.\n       The message names the file and, for an unconfirmed one, its status. The action names the step that confirms it (review and confirm the record, UC-F11-05).\n\n3. hscaffold.module.spec.generation.item.item\n   class GenerationItems:\n     def __init__(self, logger: Optional[Logger] = None) -> None\n     def digest(self, facts: str) -> str\n       The SHA-256 hex digest (64 lower-case characters) of the UTF-8 bytes of facts.\n     def items(self, record: InterviewRecord) -> List[GenerationItem]\n       First, one GenerationPageKind.DECISION item per answer in state AnswerState.ANSWERED of each topic in state TopicState.ANSWERED, in the order of record.topics then of topic.answers. For each: item_id = answer.id, topic_id = topic.id, title = answer.question with its trailing spaces and \"?\" removed, digest = digest(answer.model_dump_json(by_alias=True)).\n       Then one GenerationPageKind.QUESTION item per topic of record.open_topics, in that order (sorted by id). For each: item_id = topic_id = topic.id, title = topic.title, digest = digest(topic.model_dump_json(by_alias=True)).\n       A not-applicable, pending, in-progress or to-review topic gives no item, and neither does an answer that is not answered. The same record always gives the same items.\n     def pending(self, items: Sequence[GenerationItem], ledger: GenerationLedger) -> List[GenerationItem]\n       The items, in their order, that have no entry in the ledger, or whose entry's digest differs from the item's digest (a None digest included).\n\n4. hscaffold.module.spec.generation.ledger.ledger\n   class GenerationLedgerFile:\n     NAME: ClassVar[str] = \".generation.json\"\n     def __init__(self, logger: Optional[Logger] = None) -> None\n     def path(self, specs_dir: Path) -> Path\n       Returns specs_dir / NAME.\n     def read(self, specs_dir: Path, record: str) -> GenerationLedger\n       An absent file gives GenerationLedger(record=record, entries=[]).\n       Raises SESpecGenerationLedgerUnreadable, from the error, for a file that is not UTF-8 JSON or that GenerationLedger refuses (SEInvalidModelException or pydantic ValidationError).\n     def write(self, specs_dir: Path, ledger: GenerationLedger) -> bool\n       Writes json.dumps(ledger.model_dump(mode=\"json\", by_alias=True), indent=2) + \"\\n\" as UTF-8 with LF line ends, atomically (a temporary file in the same folder, then os.replace).\n       Returns False and leaves the file untouched when it already holds exactly those bytes, and True when it wrote them.\n       Raises SESpecGenerationLedgerUnwritable, from the error, on OSError.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the writer and reviewer agents, with a stand-in AI tool",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/generation/agent/test_agent.py",
      "tests/module/spec/generation/agent/stand_in_tool.py",
      "tests/module/spec/generation/agent/stand_in_agent.py",
      "tests/module/spec/generation/agent/conftest.py",
      "tests/module/spec/generation/helpers.py",
      "tests/module/document/template/test_icon.py"
    ],
    "brief": "Write the tests of GenerationAgents (T5.13), before the code. GenerationAgents starts:\n- the spec-writer agents, each in its own worktree, handing off an uncommitted patch that the engine integrates (T5.03's WorktreeFolder and HandoffFile);\n- the read-only spec-reviewer agents, which answer a verdict.\n\nApply:\n- [UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md), steps 3 to 6 and error flow 5a.\n- [REQ-T06-02](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md): agents only through the AI tool adapter.\n- [BR-F4-04](docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md): an unsourced statement makes the reviewer refuse the page.\n- [BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md): the record is never changed.\n- [D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md).\n\nWrite the stand-ins after the mock-up ones (`tests/module/spec/mockup/generation/stand_in_tool.py` and `stand_in_agent.py`): `StandInGenerationTool(FakeAiToolAdapter)` (from `tests.contract.ai.fake.tool`) runs `StandInGenerationAgent` in a real child process, in the request's worktree, with its behaviour passed through environment variables. Each stand-in class sits in its own file.\n\n**Test-helper contract.** The acceptance tests of K04 are written at the same time and import exactly these names, so write them exactly:\n- `tests/module/spec/generation/agent/stand_in_tool.py`: `class StandInGenerationTool(FakeAiToolAdapter)`, built as `StandInGenerationTool(calls: Path, invent: Optional[str] = None, refuse: Optional[str] = None, touch_record: bool = False, commit: bool = False, fail: Optional[str] = None)`:\n  - every agent it starts appends one line `<kind> <task id>` to the file `calls`, so that an absent or empty file means no agent was started;\n  - the writer appends the line `Sourced from the record.` to each page listed as `- <spec id> <path>` in its brief, plus the line `invent` when it is given;\n  - `touch_record=True` makes the writer also append a line to `docs/INTERVIEW.md`, and `commit=True` makes it commit its changes;\n  - the reviewer answers `{\"status\": \"done\", \"accepted\": false, \"unsourced\": [refuse]}` when the page holds the statement `refuse`, else `{\"status\": \"done\", \"accepted\": true, \"unsourced\": []}`;\n  - `fail=\"writer\"` or `fail=\"reviewer\"` makes that agent's run fail.\n- `tests/module/spec/generation/helpers.py`, plain functions:\n  - `a_confirmed_record() -> InterviewRecord`: a confirmed record with four answered answers in answered topics, two open topics and one not-applicable topic, and no proposal;\n  - `a_draft_record() -> InterviewRecord`: the same record in RecordStatus.DRAFT;\n  - `a_project(tmp_path: Path, record: InterviewRecord, ai_tool: bool = True) -> Path`: makes a Git project in `tmp_path` (`git init`, a `harness.yaml` with `modules.specs` on and, when `ai_tool`, an AI tool; the specifications folder `docs/specs` made by `SpecFolder(...).init()` with `assume_yes`; `docs/INTERVIEW.md` written with `InterviewRecordFile().write`; everything committed) and returns its root.\n\nLook at `tests/module/spec/mockup/conftest.py`, `tests/engine/orchestrator/worktree/` and `tests/module/spec/` for building ScopeRoots, harness.yaml and Git repositories.\n\nTest:\n- tool_for: the adapter given, else None for a configuration with no AI tool.\n- Both briefs hold the record path, the topic, its facts, the pages and the findings, and no icon.\n- write():\n  - integrates the edited page into the checkout and returns it;\n  - leaves no worktree folder or hand-off behind;\n  - leaves HEAD unchanged (no commit);\n  - raises SESpecGenerationAgentFailed, with the record bytes unchanged and nothing applied, when the writer touches the record, commits or fails.\n- review(): gives an accepted verdict, a refused verdict that lists the marker statement, and SESpecGenerationAgentFailed on a failed run or an answer with no `accepted` key.\n\nRun coroutines with `asyncio.run` (no async tests).\n\nIn `tests/module/document/template/test_icon.py`, add the two AI briefs `spec/generation/writer.md` and `spec/generation/reviewer.md` to the files left out of the document-template glob, as MOCKUP_BRIEF is, and assert that they hold no icon or badge, as the mock-up brief test does.\n\nInterface (the tests and the code meet on it): Builds on:\n- AgentRunRequestBuilder in hscaffold.engine.orchestrator.run.agent.request: build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest, and READ_ONLY_TOOLS;\n- AgentRunFactory(adapter, request).create() -> AgentRun in hscaffold.engine.orchestrator.run.agent.factory.factory, awaited with execute(). Its result is Optional[AgentResult], with status: AgentStatus and output.result: an optional dict, the structured answer whose \"status\" key gives the status;\n- SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable from hscaffold.engine.orchestrator.run.agent.exception;\n- WorktreeFolder(checkout: Path, ticket: str) in hscaffold.engine.orchestrator.worktree.worktree: async create(task) -> Worktree (task, path, start_commit, base_tree), async remove(worktree), and SEWorktreeError;\n- HandoffFile(checkout: Path, ticket: str) in hscaffold.engine.orchestrator.worktree.handoff.handoff: async save(worktree, HandoffStatus.DONE) -> Handoff (files), async integrate(tasks: List[str], ownership: Dict[str, List[str]]) -> IntegrationResult (integrated, refused, stopped), async remove(task), and SEHandoffCommittedError;\n- AdapterLookup().ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT);\n- AppConfigFile().templates() and TemplateRenderer().fill(template: Path, values: Dict[str, str]) with kebab-case placeholders written {{name}};\n- AgentKind.DOC_WRITER, AgentKind.REVIEWER and AgentStatus.DONE;\n- InterviewTopic (id, title, state, reason, answers of InterviewAnswer: id, question, answer, state, given_by, on);\n- GenerationEntry(item_id, spec_id, path, digest) in hscaffold.model.module.spec.generation.ledger.entry.entry, and GenerationVerdict(path, accepted, unsourced) in hscaffold.model.module.spec.generation.verdict.verdict;\n- SESpecGenerationAgentFailed in hscaffold.module.spec.generation.exception (EXIT_CODE ExitCode.FAILURE, takes (cause, action)).\n\nhscaffold.module.spec.generation.agent.agent\n  class GenerationAgents:\n    TIMEOUT_S: ClassVar[int] = 1800\n    WRITER_TEMPLATE: ClassVar[str] = \"spec/generation/writer.md\"\n    REVIEWER_TEMPLATE: ClassVar[str] = \"spec/generation/reviewer.md\"\n    ACCEPTED_KEY: ClassVar[str] = \"accepted\"\n    UNSOURCED_KEY: ClassVar[str] = \"unsourced\"\n    def __init__(self, root: Path, ticket: str, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n      root is the project root, a Git checkout. ticket is the name of the run's worktrees and hand-offs.\n    def tool_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]\n      The adapter given, else the first AI tool of the project in config, else None.\n    def writer_brief(self, record: str, topic: InterviewTopic, pages: Sequence[GenerationEntry], findings: Sequence[str]) -> str\n      Fills conf/templates/spec/generation/writer.md with these placeholders:\n      - {{record}}: the path of the record;\n      - {{topic}}: \"<id> <title>\";\n      - {{facts}}: one line per answer with its id, question, answer, state, given-by and date, plus the reason of an open topic;\n      - {{pages}}: one \"- <spec id> <path>\" line per page;\n      - {{findings}}: \"None\" when empty, else one \"- <finding>\" line each.\n      Raises SETemplateVariableMissing for a placeholder with no value.\n    def reviewer_brief(self, record: str, topic: InterviewTopic, page: GenerationEntry) -> str\n      Fills conf/templates/spec/generation/reviewer.md with {{record}}, {{topic}}, {{facts}} and {{page}} (\"<spec id> <path>\").\n    async def write(self, adapter: AiToolAdapter, task: str, brief: str, specs_folder: str, record: str) -> List[str]\n      1. Creates the task's worktree with WorktreeFolder(root, ticket).create(task).\n      2. Runs one AgentKind.DOC_WRITER agent in it, with AgentRunRequestBuilder().build(task, AgentKind.DOC_WRITER, brief, str(worktree.path), TIMEOUT_S), then AgentRunFactory(adapter, request).create() and execute().\n      3. Saves its hand-off with HandoffFile(root, ticket).save(worktree, HandoffStatus.DONE).\n      4. Integrates it into root with integrate([task], {task: owned}), where owned is the hand-off's files that lie below specs_folder + \"/\" and are not record.\n      Returns the sorted relative posix paths integrated. Always removes the worktree and the hand-off, even on failure.\n      Raises SESpecGenerationAgentFailed in each of these cases, applying nothing of the hand-off and leaving the record unchanged:\n      - the worktree cannot be made (SEWorktreeError);\n      - the run raises SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable;\n      - the result is None or its status is not AgentStatus.DONE;\n      - the agent committed (SEHandoffCommittedError);\n      - the integration refuses the hand-off (a file outside specs_folder, the record included) or stops on a conflict.\n    async def review(self, adapter: AiToolAdapter, task: str, brief: str, path: str) -> GenerationVerdict\n      Runs one AgentKind.REVIEWER agent in root, with the tools AgentRunRequestBuilder.READ_ONLY_TOOLS. Its structured answer {\"status\": \"done\", \"accepted\": bool, \"unsourced\": [str, ...]} becomes GenerationVerdict(path=path, accepted=..., unsourced=...).\n      Raises SESpecGenerationAgentFailed when the run fails or does not finish, or when the answer has no \"accepted\" key or GenerationVerdict refuses it.\n  Never logs a brief, a prompt, a page's text or a statement: only tasks, paths, counts and statuses.\n\nTemplates src/hscaffold/conf/templates/spec/generation/writer.md and reviewer.md are AI briefs. Like spec/mockup/brief.md, they hold no {{icon:...}}, no {{badge:...}} and no icon character.",
    "done_when": "The files exist, `uv run ruff check` and `uv run ruff format --check` pass on them, `uv run pytest tests/module/document/template/test_icon.py -n 2` passes or fails only on the absent brief files, and `uv run pytest tests/module/spec/generation/agent -n 2` fails only because `hscaffold.module.spec.generation.agent` does not exist yet.",
    "interface": "Builds on:\n- AgentRunRequestBuilder in hscaffold.engine.orchestrator.run.agent.request: build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest, and READ_ONLY_TOOLS;\n- AgentRunFactory(adapter, request).create() -> AgentRun in hscaffold.engine.orchestrator.run.agent.factory.factory, awaited with execute(). Its result is Optional[AgentResult], with status: AgentStatus and output.result: an optional dict, the structured answer whose \"status\" key gives the status;\n- SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable from hscaffold.engine.orchestrator.run.agent.exception;\n- WorktreeFolder(checkout: Path, ticket: str) in hscaffold.engine.orchestrator.worktree.worktree: async create(task) -> Worktree (task, path, start_commit, base_tree), async remove(worktree), and SEWorktreeError;\n- HandoffFile(checkout: Path, ticket: str) in hscaffold.engine.orchestrator.worktree.handoff.handoff: async save(worktree, HandoffStatus.DONE) -> Handoff (files), async integrate(tasks: List[str], ownership: Dict[str, List[str]]) -> IntegrationResult (integrated, refused, stopped), async remove(task), and SEHandoffCommittedError;\n- AdapterLookup().ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT);\n- AppConfigFile().templates() and TemplateRenderer().fill(template: Path, values: Dict[str, str]) with kebab-case placeholders written {{name}};\n- AgentKind.DOC_WRITER, AgentKind.REVIEWER and AgentStatus.DONE;\n- InterviewTopic (id, title, state, reason, answers of InterviewAnswer: id, question, answer, state, given_by, on);\n- GenerationEntry(item_id, spec_id, path, digest) in hscaffold.model.module.spec.generation.ledger.entry.entry, and GenerationVerdict(path, accepted, unsourced) in hscaffold.model.module.spec.generation.verdict.verdict;\n- SESpecGenerationAgentFailed in hscaffold.module.spec.generation.exception (EXIT_CODE ExitCode.FAILURE, takes (cause, action)).\n\nhscaffold.module.spec.generation.agent.agent\n  class GenerationAgents:\n    TIMEOUT_S: ClassVar[int] = 1800\n    WRITER_TEMPLATE: ClassVar[str] = \"spec/generation/writer.md\"\n    REVIEWER_TEMPLATE: ClassVar[str] = \"spec/generation/reviewer.md\"\n    ACCEPTED_KEY: ClassVar[str] = \"accepted\"\n    UNSOURCED_KEY: ClassVar[str] = \"unsourced\"\n    def __init__(self, root: Path, ticket: str, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n      root is the project root, a Git checkout. ticket is the name of the run's worktrees and hand-offs.\n    def tool_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]\n      The adapter given, else the first AI tool of the project in config, else None.\n    def writer_brief(self, record: str, topic: InterviewTopic, pages: Sequence[GenerationEntry], findings: Sequence[str]) -> str\n      Fills conf/templates/spec/generation/writer.md with these placeholders:\n      - {{record}}: the path of the record;\n      - {{topic}}: \"<id> <title>\";\n      - {{facts}}: one line per answer with its id, question, answer, state, given-by and date, plus the reason of an open topic;\n      - {{pages}}: one \"- <spec id> <path>\" line per page;\n      - {{findings}}: \"None\" when empty, else one \"- <finding>\" line each.\n      Raises SETemplateVariableMissing for a placeholder with no value.\n    def reviewer_brief(self, record: str, topic: InterviewTopic, page: GenerationEntry) -> str\n      Fills conf/templates/spec/generation/reviewer.md with {{record}}, {{topic}}, {{facts}} and {{page}} (\"<spec id> <path>\").\n    async def write(self, adapter: AiToolAdapter, task: str, brief: str, specs_folder: str, record: str) -> List[str]\n      1. Creates the task's worktree with WorktreeFolder(root, ticket).create(task).\n      2. Runs one AgentKind.DOC_WRITER agent in it, with AgentRunRequestBuilder().build(task, AgentKind.DOC_WRITER, brief, str(worktree.path), TIMEOUT_S), then AgentRunFactory(adapter, request).create() and execute().\n      3. Saves its hand-off with HandoffFile(root, ticket).save(worktree, HandoffStatus.DONE).\n      4. Integrates it into root with integrate([task], {task: owned}), where owned is the hand-off's files that lie below specs_folder + \"/\" and are not record.\n      Returns the sorted relative posix paths integrated. Always removes the worktree and the hand-off, even on failure.\n      Raises SESpecGenerationAgentFailed in each of these cases, applying nothing of the hand-off and leaving the record unchanged:\n      - the worktree cannot be made (SEWorktreeError);\n      - the run raises SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable;\n      - the result is None or its status is not AgentStatus.DONE;\n      - the agent committed (SEHandoffCommittedError);\n      - the integration refuses the hand-off (a file outside specs_folder, the record included) or stops on a conflict.\n    async def review(self, adapter: AiToolAdapter, task: str, brief: str, path: str) -> GenerationVerdict\n      Runs one AgentKind.REVIEWER agent in root, with the tools AgentRunRequestBuilder.READ_ONLY_TOOLS. Its structured answer {\"status\": \"done\", \"accepted\": bool, \"unsourced\": [str, ...]} becomes GenerationVerdict(path=path, accepted=..., unsourced=...).\n      Raises SESpecGenerationAgentFailed when the run fails or does not finish, or when the answer has no \"accepted\" key or GenerationVerdict refuses it.\n  Never logs a brief, a prompt, a page's text or a statement: only tasks, paths, counts and statuses.\n\nTemplates src/hscaffold/conf/templates/spec/generation/writer.md and reviewer.md are AI briefs. Like spec/mockup/brief.md, they hold no {{icon:...}}, no {{badge:...}} and no icon character.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Acceptance tests of the generation flow",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/spec/generation/test_generation.py",
      "tests/module/spec/generation/conftest.py"
    ],
    "brief": "Write the acceptance tests of SpecGeneration.generate() (T5.13), one test per acceptance criterion of `docs/tickets/T5.13/TICKET.md`. Pin them on the interface of this task.\n\nApply:\n- [UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md), main flow, error flows 2b, 3a and 5a, and acceptance criteria 1 and 4 to 7.\n- [BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md).\n- [BR-F4-04](docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).\n- [UC-F11-05](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md).\n- [FL-F11-01](docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-01-from-the-interview-to-the-specifications.md).\n\n**Test-helper contract.** Task K03 is writing these helpers at the same time, so you cannot read them. Import exactly these names, by full path, and do not write these files yourself:\n- `tests/module/spec/generation/agent/stand_in_tool.py`: `class StandInGenerationTool(FakeAiToolAdapter)`, built as `StandInGenerationTool(calls: Path, invent: Optional[str] = None, refuse: Optional[str] = None, touch_record: bool = False, commit: bool = False, fail: Optional[str] = None)`:\n  - every agent it starts appends one line `<kind> <task id>` to the file `calls`, so that an absent or empty file means no agent was started;\n  - the writer appends the line `Sourced from the record.` to each page listed as `- <spec id> <path>` in its brief, plus the line `invent` when it is given;\n  - `touch_record=True` makes the writer also append a line to `docs/INTERVIEW.md`, and `commit=True` makes it commit its changes;\n  - the reviewer answers `{\"status\": \"done\", \"accepted\": false, \"unsourced\": [refuse]}` when the page holds the statement `refuse`, else `{\"status\": \"done\", \"accepted\": true, \"unsourced\": []}`;\n  - `fail=\"writer\"` or `fail=\"reviewer\"` makes that agent's run fail.\n- `tests/module/spec/generation/helpers.py`, plain functions:\n  - `a_confirmed_record() -> InterviewRecord`: a confirmed record with four answered answers in answered topics, two open topics and one not-applicable topic, and no proposal;\n  - `a_draft_record() -> InterviewRecord`: the same record in RecordStatus.DRAFT;\n  - `a_project(tmp_path: Path, record: InterviewRecord, ai_tool: bool = True) -> Path`: makes a committed Git project in `tmp_path`, with a `harness.yaml` (`modules.specs` on and an AI tool when `ai_tool`), `docs/specs` and `docs/INTERVIEW.md`, and returns its root.\n\nPass the stand-in tool as `adapter`.\n\nTests:\n1. Confirmed sample record, stand-in writer and accepting reviewer:\n   - ExitCode.SUCCESS;\n   - four decision pages and two question pages exist, with the next free IDs (D… and Q…, numbered after any existing ones);\n   - no page for the not-applicable topic;\n   - the ledger names all six, with their digests;\n   - `SpecCheck(roots, folder, report_format=SpecReportFormat.JSON).check()` returns ExitCode.SUCCESS;\n   - the output lists the created pages.\n2. Draft record: returns ExitCode.USAGE, and the checkout is byte-for-byte unchanged (no page, no ledger).\n3. Reviewer stand-in that refuses a page holding the writer's invented statement (`invent` and `refuse` set to the same statement): ExitCode.FAILURE, the output names the refused page, and the pages written stay.\n4. A second run on the same record: ExitCode.SUCCESS, \"Nothing to generate\", no agent started (the `calls` file gains no line), and every file byte-for-byte unchanged, the ledger included. Also: change one answer's text in a re-confirmed record, run again, and only that item's page is rewritten, with no new page.\n5. After a run:\n   - `git rev-parse HEAD` is unchanged (no commit);\n   - `docs/INTERVIEW.md` bytes are unchanged;\n   - no worktree folder of the run is left (`git worktree list` shows only the checkout);\n   - a writer that touches the record (`touch_record=True`) makes the run fail with the record unchanged.\n6. No AI tool configured (`a_project(..., ai_tool=False)`) and no adapter given: ExitCode.USAGE, nothing written, and the message names the AI tool setting.\n\nRun everything synchronously (generate() is sync). One TestSpecGeneration class, sentence names, no mocks, no `__init__.py`. Put fixtures in conftest.py.\n\nInterface (the tests and the code meet on it): Builds on:\n- SpecFlow in hscaffold.module.spec.flow: __init__(roots, folder, console, logger), root, folder, _normalised_folder(folder) and _spec_config();\n- SpecPageCreation(roots, folder) in hscaffold.module.spec.page.creation: create_all(requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]] of (spec id, path);\n- SpecPageRequest(kind: str, owner: Optional[str], title: str) in hscaffold.model.module.spec.page.request;\n- SpecCheck(roots, folder, console, report_format, checks, logger) in hscaffold.module.spec.check.check: read() -> SpecTree, findings(tree, config) -> List[SpecFinding], check() -> ExitCode;\n- SpecReportFormat in hscaffold.model.module.spec.check.enums;\n- ScopeRoots in hscaffold.model.module.lifecycle.root.roots, TerminalConsole in hscaffold.core.terminal.output.console.console, and ExitCode (SUCCESS 0, FAILURE 1, USAGE 2) in hscaffold.core.exception.enums;\n- InterviewRecordFile.RECORD_PATH = \"docs/INTERVIEW.md\";\n- GenerationSource(record_file, logger).read(path) -> InterviewRecord, raising SESpecGenerationRecordRefused;\n- GenerationItems(logger): items(record) -> List[GenerationItem] (decisions, then questions) and pending(items, ledger) -> List[GenerationItem];\n- GenerationLedgerFile(logger): NAME = \".generation.json\", path(specs_dir), read(specs_dir, record) -> GenerationLedger and write(specs_dir, ledger) -> bool;\n- GenerationAgents(root, ticket, adapter, lookup, logger): tool_for(config), writer_brief(record, topic, pages, findings), reviewer_brief(record, topic, page), async write(adapter, task, brief, specs_folder, record) -> List[str] and async review(adapter, task, brief, path) -> GenerationVerdict;\n- the exceptions of hscaffold.module.spec.generation.exception: SESpecGenerationAgentFailed, SESpecGenerationCheckFailed, SESpecGenerationLedgerUnreadable, SESpecGenerationLedgerUnwritable, SESpecGenerationPageRefused, SESpecGenerationRecordRefused (USAGE) and SESpecGenerationToolMissing (USAGE);\n- the models GenerationPageKind, GenerationItem, GenerationEntry, GenerationLedger and GenerationVerdict of hscaffold.model.module.spec.generation.\n\nhscaffold.module.spec.generation.generation\n  class SpecGeneration(SpecFlow):\n    COMMAND: ClassVar[str] = \"hscaffold spec generate\"\n    TICKET: ClassVar[str] = \"spec-generation\"\n    TRIES_MAX: ClassVar[int] = 3\n    def __init__(self, roots: ScopeRoots, record: Optional[str] = None, folder: Optional[str] = None, adapter: Optional[AiToolAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n      record is the path of the record, relative to the project root or absolute, and InterviewRecordFile.RECORD_PATH when None. folder is the specifications folder, docs/specs when None. adapter is the AI tool, the project's first configured one when None.\n    def generate(self) -> ExitCode\n      It works in this order, and writes nothing before step 5:\n      1. Checks the folder and harness.yaml as every SpecFlow does. An unusable one gives its error's EXIT_CODE.\n      2. Reads the record with GenerationSource. SESpecGenerationRecordRefused prints its message and returns ExitCode.USAGE.\n      3. Picks the tool with GenerationAgents(root, TICKET, adapter).tool_for(config). None raises SESpecGenerationToolMissing, whose message names the AI tools setting of harness.yaml, and returns ExitCode.USAGE.\n      4. Plans GenerationItems.items(record), reads the ledger with GenerationLedgerFile.read(root / folder, the record path relative to the root, posix), and keeps GenerationItems.pending. With nothing pending, it prints \"Nothing to generate: every item of <record> has its page.\" and returns ExitCode.SUCCESS, writing nothing.\n      5. In one SpecPageCreation.create_all call, creates the page of each pending item that has no entry, with SpecPageRequest(kind=item.kind.value, owner=None, title=item.title). It adds one entry (digest None) per page and writes the ledger.\n      6. Works on each topic with pending items, in record order, one topic at a time. Each topic gets up to TRIES_MAX tries, and each try:\n         - runs GenerationAgents.write (task \"spec-writer-<topic id lower-case>-<try>\") with the topic's pages and the previous try's findings;\n         - runs GenerationAgents.review on each of the topic's pages (task \"spec-reviewer-<spec id lower-case>-<try>\");\n         - collects the SpecCheck findings on the topic's pages.\n         When every page is accepted and there is no finding, each entry's digest becomes its item's digest and the ledger is written. Otherwise the unsourced statements and the findings go to the next try.\n      7. After TRIES_MAX tries, a page still refused gives SESpecGenerationPageRefused, and a finding still there gives SESpecGenerationCheckFailed. The run prints the page and each unsourced statement or finding, keeps every page written and returns ExitCode.FAILURE. SESpecGenerationAgentFailed, SESpecGenerationLedgerUnreadable and SESpecGenerationLedgerUnwritable are printed and return ExitCode.FAILURE.\n      8. On success, prints one \"created <spec id> <path>\" or \"updated <spec id> <path>\" line per page, then \"Proposed items to confirm: None\" or one line per proposal of the record, and returns ExitCode.SUCCESS.\n      It never writes the record, never commits, and removes every worktree and hand-off it made.\n\nhscaffold.module.spec.generation.report.report\n  class GenerationReport:\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def write_pages(self, created: Sequence[GenerationEntry], updated: Sequence[GenerationEntry]) -> None\n      Prints \"created <spec id> <path>\" and \"updated <spec id> <path>\" lines.\n    def write_proposed(self, record: InterviewRecord) -> None\n      Prints \"Proposed items to confirm: None\", or that heading and one \"- <answer id> <question>\" line per record.proposals item.\n    def write_refusal(self, path: str, reasons: Sequence[str]) -> None\n      Prints \"refused <path>\", then one \"  - <reason>\" line each.\n    def write_nothing(self, record: str) -> None\n      Prints \"Nothing to generate: every item of <record> has its page.\"",
    "done_when": "Both files exist, `uv run ruff check` and `uv run ruff format --check` pass on them, and `uv run pytest tests/module/spec/generation/test_generation.py -n 2` fails only because `hscaffold.module.spec.generation.generation` does not exist yet, or because K03's test helpers are not integrated yet.",
    "interface": "Builds on:\n- SpecFlow in hscaffold.module.spec.flow: __init__(roots, folder, console, logger), root, folder, _normalised_folder(folder) and _spec_config();\n- SpecPageCreation(roots, folder) in hscaffold.module.spec.page.creation: create_all(requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]] of (spec id, path);\n- SpecPageRequest(kind: str, owner: Optional[str], title: str) in hscaffold.model.module.spec.page.request;\n- SpecCheck(roots, folder, console, report_format, checks, logger) in hscaffold.module.spec.check.check: read() -> SpecTree, findings(tree, config) -> List[SpecFinding], check() -> ExitCode;\n- SpecReportFormat in hscaffold.model.module.spec.check.enums;\n- ScopeRoots in hscaffold.model.module.lifecycle.root.roots, TerminalConsole in hscaffold.core.terminal.output.console.console, and ExitCode (SUCCESS 0, FAILURE 1, USAGE 2) in hscaffold.core.exception.enums;\n- InterviewRecordFile.RECORD_PATH = \"docs/INTERVIEW.md\";\n- GenerationSource(record_file, logger).read(path) -> InterviewRecord, raising SESpecGenerationRecordRefused;\n- GenerationItems(logger): items(record) -> List[GenerationItem] (decisions, then questions) and pending(items, ledger) -> List[GenerationItem];\n- GenerationLedgerFile(logger): NAME = \".generation.json\", path(specs_dir), read(specs_dir, record) -> GenerationLedger and write(specs_dir, ledger) -> bool;\n- GenerationAgents(root, ticket, adapter, lookup, logger): tool_for(config), writer_brief(record, topic, pages, findings), reviewer_brief(record, topic, page), async write(adapter, task, brief, specs_folder, record) -> List[str] and async review(adapter, task, brief, path) -> GenerationVerdict;\n- the exceptions of hscaffold.module.spec.generation.exception: SESpecGenerationAgentFailed, SESpecGenerationCheckFailed, SESpecGenerationLedgerUnreadable, SESpecGenerationLedgerUnwritable, SESpecGenerationPageRefused, SESpecGenerationRecordRefused (USAGE) and SESpecGenerationToolMissing (USAGE);\n- the models GenerationPageKind, GenerationItem, GenerationEntry, GenerationLedger and GenerationVerdict of hscaffold.model.module.spec.generation.\n\nhscaffold.module.spec.generation.generation\n  class SpecGeneration(SpecFlow):\n    COMMAND: ClassVar[str] = \"hscaffold spec generate\"\n    TICKET: ClassVar[str] = \"spec-generation\"\n    TRIES_MAX: ClassVar[int] = 3\n    def __init__(self, roots: ScopeRoots, record: Optional[str] = None, folder: Optional[str] = None, adapter: Optional[AiToolAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n      record is the path of the record, relative to the project root or absolute, and InterviewRecordFile.RECORD_PATH when None. folder is the specifications folder, docs/specs when None. adapter is the AI tool, the project's first configured one when None.\n    def generate(self) -> ExitCode\n      It works in this order, and writes nothing before step 5:\n      1. Checks the folder and harness.yaml as every SpecFlow does. An unusable one gives its error's EXIT_CODE.\n      2. Reads the record with GenerationSource. SESpecGenerationRecordRefused prints its message and returns ExitCode.USAGE.\n      3. Picks the tool with GenerationAgents(root, TICKET, adapter).tool_for(config). None raises SESpecGenerationToolMissing, whose message names the AI tools setting of harness.yaml, and returns ExitCode.USAGE.\n      4. Plans GenerationItems.items(record), reads the ledger with GenerationLedgerFile.read(root / folder, the record path relative to the root, posix), and keeps GenerationItems.pending. With nothing pending, it prints \"Nothing to generate: every item of <record> has its page.\" and returns ExitCode.SUCCESS, writing nothing.\n      5. In one SpecPageCreation.create_all call, creates the page of each pending item that has no entry, with SpecPageRequest(kind=item.kind.value, owner=None, title=item.title). It adds one entry (digest None) per page and writes the ledger.\n      6. Works on each topic with pending items, in record order, one topic at a time. Each topic gets up to TRIES_MAX tries, and each try:\n         - runs GenerationAgents.write (task \"spec-writer-<topic id lower-case>-<try>\") with the topic's pages and the previous try's findings;\n         - runs GenerationAgents.review on each of the topic's pages (task \"spec-reviewer-<spec id lower-case>-<try>\");\n         - collects the SpecCheck findings on the topic's pages.\n         When every page is accepted and there is no finding, each entry's digest becomes its item's digest and the ledger is written. Otherwise the unsourced statements and the findings go to the next try.\n      7. After TRIES_MAX tries, a page still refused gives SESpecGenerationPageRefused, and a finding still there gives SESpecGenerationCheckFailed. The run prints the page and each unsourced statement or finding, keeps every page written and returns ExitCode.FAILURE. SESpecGenerationAgentFailed, SESpecGenerationLedgerUnreadable and SESpecGenerationLedgerUnwritable are printed and return ExitCode.FAILURE.\n      8. On success, prints one \"created <spec id> <path>\" or \"updated <spec id> <path>\" line per page, then \"Proposed items to confirm: None\" or one line per proposal of the record, and returns ExitCode.SUCCESS.\n      It never writes the record, never commits, and removes every worktree and hand-off it made.\n\nhscaffold.module.spec.generation.report.report\n  class GenerationReport:\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def write_pages(self, created: Sequence[GenerationEntry], updated: Sequence[GenerationEntry]) -> None\n      Prints \"created <spec id> <path>\" and \"updated <spec id> <path>\" lines.\n    def write_proposed(self, record: InterviewRecord) -> None\n      Prints \"Proposed items to confirm: None\", or that heading and one \"- <answer id> <question>\" line per record.proposals item.\n    def write_refusal(self, path: str, reasons: Sequence[str]) -> None\n      Prints \"refused <path>\", then one \"  - <reason>\" line each.\n    def write_nothing(self, record: str) -> None\n      Prints \"Nothing to generate: every item of <record> has its page.\"",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the spec generate command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/spec/generation/test_generate.py",
      "tests/command/spec/test_spec.py"
    ],
    "brief": "Write the tests of the Typer command `hscaffold spec generate --from <record> [--folder <path>]` (T5.13), before the code. Pin them on the interface of this task.\n\nApply:\n- [UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md), Commands and configuration, and error flow 2b.\n- [UC-F11-05](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md).\n- [BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md).\n- The AGENT.md rule that a command class holds no logic and calls a module.\n\nFollow the existing command tests, `tests/command/spec/mockup/test_command.py` and `tests/command/spec/test_spec.py`, for how they invoke the root Typer application and build a project in `tmp_path`.\n\nTest:\n- `hscaffold spec generate --help` lists `--from` and `--folder`.\n- `hscaffold spec --help` lists `generate`.\n- SpecGenerateCommand().callback() is its generate method.\n- A project with a draft `docs/INTERVIEW.md` exits with code 2 and writes nothing (no page, no `.generation.json`).\n- A missing record exits with code 2.\n\nChange `tests/command/spec/test_spec.py` only if it asserts the exact list of the spec group's sub-commands, by adding `generate` to it.\n\nOne `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`.\n\nInterface (the tests and the code meet on it): hscaffold.command.spec.generation.generate\n  class SpecGenerateCommand(LifecycleCommand):   (LifecycleCommand from hscaffold.command.lifecycle.lifecycle. Typer is imported only in command/.)\n    NAME: ClassVar[str] = \"generate\"\n    HELP: ClassVar[str] = \"Generate the specifications from the confirmed interview record.\"\n    FROM_HELP: ClassVar[str] = \"The interview record, docs/INTERVIEW.md when omitted.\"\n    FOLDER_HELP: ClassVar[str] = \"Folder of the specifications, docs/specs when omitted.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n      Calls super().__init__() and stores its own logger.\n    def callback(self) -> Callable[..., None]\n      Returns self.generate.\n    def register(self, app: typer.Typer) -> None\n      Calls app.command(name=NAME, help=HELP)(self.generate).\n    def generate(self, ctx: typer.Context, record: Annotated[Optional[str], typer.Option(\"--from\", help=SpecGenerateCommand.FROM_HELP)] = None, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecGenerateCommand.FOLDER_HELP)] = None) -> None\n      Holds no logic: code = SpecGeneration(self._roots(), record, folder).generate(), then self._leave(ctx, code).\n\nhscaffold.command.spec.spec.SpecCommand.register(app) also calls SpecGenerateCommand().register(group), so that `hscaffold spec generate --from <record> [--folder <path>]` exists.\n\nThe command calls hscaffold.module.spec.generation.generation.SpecGeneration(roots: ScopeRoots, record: Optional[str] = None, folder: Optional[str] = None, adapter: Optional[AiToolAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None).generate() -> ExitCode. It returns ExitCode.USAGE (2) for a missing, unparsable or unconfirmed record, or for no AI tool, and then writes nothing.",
    "done_when": "The files pass `uv run ruff check` and `uv run ruff format --check`, and `uv run pytest tests/command/spec/generation -n 2` fails only because `hscaffold.command.spec.generation.generate` does not exist yet.",
    "interface": "hscaffold.command.spec.generation.generate\n  class SpecGenerateCommand(LifecycleCommand):   (LifecycleCommand from hscaffold.command.lifecycle.lifecycle. Typer is imported only in command/.)\n    NAME: ClassVar[str] = \"generate\"\n    HELP: ClassVar[str] = \"Generate the specifications from the confirmed interview record.\"\n    FROM_HELP: ClassVar[str] = \"The interview record, docs/INTERVIEW.md when omitted.\"\n    FOLDER_HELP: ClassVar[str] = \"Folder of the specifications, docs/specs when omitted.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n      Calls super().__init__() and stores its own logger.\n    def callback(self) -> Callable[..., None]\n      Returns self.generate.\n    def register(self, app: typer.Typer) -> None\n      Calls app.command(name=NAME, help=HELP)(self.generate).\n    def generate(self, ctx: typer.Context, record: Annotated[Optional[str], typer.Option(\"--from\", help=SpecGenerateCommand.FROM_HELP)] = None, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecGenerateCommand.FOLDER_HELP)] = None) -> None\n      Holds no logic: code = SpecGeneration(self._roots(), record, folder).generate(), then self._leave(ctx, code).\n\nhscaffold.command.spec.spec.SpecCommand.register(app) also calls SpecGenerateCommand().register(group), so that `hscaffold spec generate --from <record> [--folder <path>]` exists.\n\nThe command calls hscaffold.module.spec.generation.generation.SpecGeneration(roots: ScopeRoots, record: Optional[str] = None, folder: Optional[str] = None, adapter: Optional[AiToolAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None).generate() -> ExitCode. It returns ExitCode.USAGE (2) for a missing, unparsable or unconfirmed record, or for no AI tool, and then writes nothing.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Generation models: item, ledger entry, ledger and verdict",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/spec/generation/__init__.py",
      "src/hscaffold/model/module/spec/generation/item/__init__.py",
      "src/hscaffold/model/module/spec/generation/item/enums.py",
      "src/hscaffold/model/module/spec/generation/item/item.py",
      "src/hscaffold/model/module/spec/generation/item/exception/__init__.py",
      "src/hscaffold/model/module/spec/generation/item/exception/generation_item_exceptions.py",
      "src/hscaffold/model/module/spec/generation/ledger/__init__.py",
      "src/hscaffold/model/module/spec/generation/ledger/ledger.py",
      "src/hscaffold/model/module/spec/generation/ledger/exception/__init__.py",
      "src/hscaffold/model/module/spec/generation/ledger/exception/generation_ledger_exceptions.py",
      "src/hscaffold/model/module/spec/generation/ledger/entry/__init__.py",
      "src/hscaffold/model/module/spec/generation/ledger/entry/entry.py",
      "src/hscaffold/model/module/spec/generation/ledger/entry/exception/__init__.py",
      "src/hscaffold/model/module/spec/generation/ledger/entry/exception/generation_entry_exceptions.py",
      "src/hscaffold/model/module/spec/generation/verdict/__init__.py",
      "src/hscaffold/model/module/spec/generation/verdict/verdict.py",
      "src/hscaffold/model/module/spec/generation/verdict/exception/__init__.py",
      "src/hscaffold/model/module/spec/generation/verdict/exception/generation_verdict_exceptions.py"
    ],
    "brief": "Write the Pydantic models of the specification generation (T5.13) exactly as the interface of this task pins them, until the tests of K01 in `tests/model/module/spec/generation/` pass.\n\nThey hold:\n- the page an item of the record asks for;\n- the ledger of the pages generated from a record, which makes a second run change nothing and lets a changed answer be rewritten;\n- a reviewer's verdict.\n\nApply:\n- [UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md).\n- [BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md).\n- [BR-F4-04](docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).\n- [E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md).\n- [The repository layout](docs/specs/03-technical/repository-layout.md).\n\nFollow the model rules of AGENT.md (D37, D38):\n- one class per file, an enum in its folder's `enums.py` with `@unique` and `Attributes:`, and exceptions grouped in `exception/<model>_exceptions.py` and re-exported by a sorted `__all__`;\n- `validate_<field>` validators in mode before, with no `@classmethod`;\n- Google docstrings on everything, kebab-case keys;\n- no logging, and imports only of `hscaffold.model` and `hscaffold.core.exception`.\n\nFollow the shape of `src/hscaffold/model/module/setup/interview/record/record.py`.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.spec.generation (models only: they import only hscaffold.model and hscaffold.core.exception, and never log). Every model:\n- is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True);\n- has Field(description=...) on every field and a @field_validator(mode=\"before\") named validate_<field> that raises the field's own exception;\n- strips strings and refuses an empty one, and refuses a bool where a string, a list or a number is expected;\n- turns None into the default where there is one.\nEvery exception takes (cause: str, action: str) and subclasses its model's base. SEInvalidModelException comes from hscaffold.core.exception.\n\n1. hscaffold.model.module.spec.generation.item.enums\n   @unique class GenerationPageKind(StrEnum): DECISION = \"d\"; QUESTION = \"q\"\n\n2. hscaffold.model.module.spec.generation.item.item\n   class GenerationItem(BaseModel): one page the record asks for.\n     item_id: str     (an answer id such as \"TT-02.1\" for a decision, a topic id such as \"TT-05\" for a question; no whitespace; else SEGenerationItemInvalidItemId)\n     topic_id: str    (no whitespace, no dot; else SEGenerationItemInvalidTopicId)\n     kind: GenerationPageKind  (a member or its value; else SEGenerationItemInvalidKind)\n     title: str       (non-empty; else SEGenerationItemInvalidTitle)\n     digest: str      (exactly 64 lower-case hexadecimal characters, a SHA-256; else SEGenerationItemInvalidDigest)\n   hscaffold.model.module.spec.generation.item.exception re-exports, in a sorted __all__, the classes of generation_item_exceptions.py: SEInvalidGenerationItemException(SEInvalidModelException) first, then SEGenerationItemInvalidDigest, SEGenerationItemInvalidItemId, SEGenerationItemInvalidKind, SEGenerationItemInvalidTitle and SEGenerationItemInvalidTopicId, each a subclass of SEInvalidGenerationItemException.\n\n3. hscaffold.model.module.spec.generation.ledger.entry.entry\n   class GenerationEntry(BaseModel): the page made for one item.\n     item_id: str     (no whitespace; else SEGenerationEntryInvalidItemId)\n     spec_id: str     (the page's ID, such as \"D3\" or \"Q1\"; no whitespace; else SEGenerationEntryInvalidSpecId)\n     path: str        (posix path relative to the project root: not absolute, no backslash, no drive letter, no \".\" or \"..\" segment; else SEGenerationEntryInvalidPath)\n     digest: Optional[str] = None   (the item digest the page was last accepted for, None until a reviewer accepted it; else 64 lower-case hex characters; else SEGenerationEntryInvalidDigest)\n   hscaffold.model.module.spec.generation.ledger.entry.exception re-exports from generation_entry_exceptions.py: SEInvalidGenerationEntryException(SEInvalidModelException), SEGenerationEntryInvalidDigest, SEGenerationEntryInvalidItemId, SEGenerationEntryInvalidPath and SEGenerationEntryInvalidSpecId.\n\n4. hscaffold.model.module.spec.generation.ledger.ledger\n   class GenerationLedger(BaseModel): the pages generated from one record.\n     record: str                         (posix path of the record relative to the project root, non-empty; else SEGenerationLedgerInvalidRecord)\n     entries: List[GenerationEntry] = [] (None becomes []; anything other than a list gives SEGenerationLedgerInvalidEntries)\n     @model_validator(mode=\"after\") validate_unique_entries: two entries sharing an item_id, or sharing a spec_id, give SEGenerationLedgerDuplicateEntry\n     def entry(self, item_id: str) -> Optional[GenerationEntry]   (the entry whose item_id equals item_id exactly, or None)\n   hscaffold.model.module.spec.generation.ledger.exception re-exports from generation_ledger_exceptions.py: SEInvalidGenerationLedgerException(SEInvalidModelException), SEGenerationLedgerDuplicateEntry, SEGenerationLedgerInvalidEntries and SEGenerationLedgerInvalidRecord.\n\n5. hscaffold.model.module.spec.generation.verdict.verdict\n   class GenerationVerdict(BaseModel): a reviewer's verdict on one page.\n     path: str                 (same rule as GenerationEntry.path; else SEGenerationVerdictInvalidPath)\n     accepted: bool            (only a real bool; else SEGenerationVerdictInvalidAccepted)\n     unsourced: List[str] = [] (statements the record does not hold, each stripped and non-empty; None becomes []; else SEGenerationVerdictInvalidUnsourced)\n     @model_validator(mode=\"after\") validate_consistency: accepted True with a non-empty unsourced gives SEGenerationVerdictInconsistent\n   hscaffold.model.module.spec.generation.verdict.exception re-exports from generation_verdict_exceptions.py: SEInvalidGenerationVerdictException(SEInvalidModelException), SEGenerationVerdictInconsistent, SEGenerationVerdictInvalidAccepted, SEGenerationVerdictInvalidPath and SEGenerationVerdictInvalidUnsourced.",
    "done_when": "`uv run pytest tests/model/module/spec/generation -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` pass on the new files.",
    "interface": "Package hscaffold.model.module.spec.generation (models only: they import only hscaffold.model and hscaffold.core.exception, and never log). Every model:\n- is a pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True);\n- has Field(description=...) on every field and a @field_validator(mode=\"before\") named validate_<field> that raises the field's own exception;\n- strips strings and refuses an empty one, and refuses a bool where a string, a list or a number is expected;\n- turns None into the default where there is one.\nEvery exception takes (cause: str, action: str) and subclasses its model's base. SEInvalidModelException comes from hscaffold.core.exception.\n\n1. hscaffold.model.module.spec.generation.item.enums\n   @unique class GenerationPageKind(StrEnum): DECISION = \"d\"; QUESTION = \"q\"\n\n2. hscaffold.model.module.spec.generation.item.item\n   class GenerationItem(BaseModel): one page the record asks for.\n     item_id: str     (an answer id such as \"TT-02.1\" for a decision, a topic id such as \"TT-05\" for a question; no whitespace; else SEGenerationItemInvalidItemId)\n     topic_id: str    (no whitespace, no dot; else SEGenerationItemInvalidTopicId)\n     kind: GenerationPageKind  (a member or its value; else SEGenerationItemInvalidKind)\n     title: str       (non-empty; else SEGenerationItemInvalidTitle)\n     digest: str      (exactly 64 lower-case hexadecimal characters, a SHA-256; else SEGenerationItemInvalidDigest)\n   hscaffold.model.module.spec.generation.item.exception re-exports, in a sorted __all__, the classes of generation_item_exceptions.py: SEInvalidGenerationItemException(SEInvalidModelException) first, then SEGenerationItemInvalidDigest, SEGenerationItemInvalidItemId, SEGenerationItemInvalidKind, SEGenerationItemInvalidTitle and SEGenerationItemInvalidTopicId, each a subclass of SEInvalidGenerationItemException.\n\n3. hscaffold.model.module.spec.generation.ledger.entry.entry\n   class GenerationEntry(BaseModel): the page made for one item.\n     item_id: str     (no whitespace; else SEGenerationEntryInvalidItemId)\n     spec_id: str     (the page's ID, such as \"D3\" or \"Q1\"; no whitespace; else SEGenerationEntryInvalidSpecId)\n     path: str        (posix path relative to the project root: not absolute, no backslash, no drive letter, no \".\" or \"..\" segment; else SEGenerationEntryInvalidPath)\n     digest: Optional[str] = None   (the item digest the page was last accepted for, None until a reviewer accepted it; else 64 lower-case hex characters; else SEGenerationEntryInvalidDigest)\n   hscaffold.model.module.spec.generation.ledger.entry.exception re-exports from generation_entry_exceptions.py: SEInvalidGenerationEntryException(SEInvalidModelException), SEGenerationEntryInvalidDigest, SEGenerationEntryInvalidItemId, SEGenerationEntryInvalidPath and SEGenerationEntryInvalidSpecId.\n\n4. hscaffold.model.module.spec.generation.ledger.ledger\n   class GenerationLedger(BaseModel): the pages generated from one record.\n     record: str                         (posix path of the record relative to the project root, non-empty; else SEGenerationLedgerInvalidRecord)\n     entries: List[GenerationEntry] = [] (None becomes []; anything other than a list gives SEGenerationLedgerInvalidEntries)\n     @model_validator(mode=\"after\") validate_unique_entries: two entries sharing an item_id, or sharing a spec_id, give SEGenerationLedgerDuplicateEntry\n     def entry(self, item_id: str) -> Optional[GenerationEntry]   (the entry whose item_id equals item_id exactly, or None)\n   hscaffold.model.module.spec.generation.ledger.exception re-exports from generation_ledger_exceptions.py: SEInvalidGenerationLedgerException(SEInvalidModelException), SEGenerationLedgerDuplicateEntry, SEGenerationLedgerInvalidEntries and SEGenerationLedgerInvalidRecord.\n\n5. hscaffold.model.module.spec.generation.verdict.verdict\n   class GenerationVerdict(BaseModel): a reviewer's verdict on one page.\n     path: str                 (same rule as GenerationEntry.path; else SEGenerationVerdictInvalidPath)\n     accepted: bool            (only a real bool; else SEGenerationVerdictInvalidAccepted)\n     unsourced: List[str] = [] (statements the record does not hold, each stripped and non-empty; None becomes []; else SEGenerationVerdictInvalidUnsourced)\n     @model_validator(mode=\"after\") validate_consistency: accepted True with a non-empty unsourced gives SEGenerationVerdictInconsistent\n   hscaffold.model.module.spec.generation.verdict.exception re-exports from generation_verdict_exceptions.py: SEInvalidGenerationVerdictException(SEInvalidModelException), SEGenerationVerdictInconsistent, SEGenerationVerdictInvalidAccepted, SEGenerationVerdictInvalidPath and SEGenerationVerdictInvalidUnsourced.",
    "wave": 2
  },
  {
    "id": "K07",
    "title": "Record source, items, ledger file and generation errors",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K06"
    ],
    "files": [
      "src/hscaffold/module/spec/generation/__init__.py",
      "src/hscaffold/module/spec/generation/exception/__init__.py",
      "src/hscaffold/module/spec/generation/exception/spec_generation_errors.py",
      "src/hscaffold/module/spec/generation/source/__init__.py",
      "src/hscaffold/module/spec/generation/source/source.py",
      "src/hscaffold/module/spec/generation/item/__init__.py",
      "src/hscaffold/module/spec/generation/item/item.py",
      "src/hscaffold/module/spec/generation/ledger/__init__.py",
      "src/hscaffold/module/spec/generation/ledger/ledger.py"
    ],
    "brief": "Write the first module parts of `hscaffold spec generate` (T5.13) exactly as the interface of this task pins them, until the tests of K02 pass:\n- the SESpecGenerationError family;\n- GenerationSource, which reads the record and refuses an unconfirmed one;\n- GenerationItems, which gives one decision per answered answer and one question per open topic, with their digests and the pending ones;\n- GenerationLedgerFile, the one class that reads and writes `<specs>/.generation.json`.\n\nApply:\n- [BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md): only the confirmed record is read, and it is never written.\n- [UC-F11-05](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md).\n- [UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md): steps 2 and 4, alternative flows 2a and 4a, error flow 2b.\n- [E-F11-01](docs/specs/02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md).\n\nFollow AGENT.md:\n- one class per file, ClassVar constants, banners, Google docstrings;\n- the logger as last argument, stored by the class itself;\n- `ERROR` before each raise and `raise ... from error`;\n- the exception-and-log-messages skill for every message, which never logs an answer's text;\n- `encoding=\"utf-8\"`, and no `|` union.\n\nFollow `src/hscaffold/module/spec/mockup/exception/spec_mockup_errors.py` for the error family, and the atomic write of `src/hscaffold/module/setup/interview/record/record.py`. The module layer may import `hscaffold.module.setup.interview`.\n\nInterface (the tests and the code meet on it): Builds on:\n- hscaffold.module.spec.exception.SESpecError (subclass of SEError, EXIT_CODE: ClassVar[ExitCode]);\n- hscaffold.core.exception.enums.ExitCode (SUCCESS = 0, FAILURE = 1, USAGE = 2);\n- hscaffold.module.setup.interview.record.record.InterviewRecordFile: RECORD_PATH = \"docs/INTERVIEW.md\", read(path: Path) -> InterviewRecord, which raises SEInterviewRecordMissing, SEInterviewRecordConflicted or SEInterviewRecordUnparsable from hscaffold.module.setup.interview.exception and never writes, and write(path, record);\n- hscaffold.model.module.setup.interview.record.record.InterviewRecord: project_name, status: RecordStatus, catalogue_version, started, ai_tool, topics, confirmed_by, confirmed_on, and the properties open_topics and proposals;\n- RecordStatus (DRAFT, IN_REVIEW, CONFIRMED) in hscaffold.model.module.setup.interview.record.enums;\n- InterviewTopic (id, title, part: InterviewPart, state: TopicState, reason, answers) and TopicState (ANSWERED, IN_PROGRESS, NOT_APPLICABLE, OPEN, PENDING, TO_REVIEW) in hscaffold.model.module.setup.interview.record.topic;\n- InterviewAnswer (id, question, answer, option, state: AnswerState, given_by, on, harness_key, reason) and AnswerState (ANSWERED, NOT_APPLICABLE, OPEN, PROPOSED) in hscaffold.model.module.setup.interview.answer;\n- the models of hscaffold.model.module.spec.generation:\n  - GenerationPageKind(StrEnum): DECISION = \"d\", QUESTION = \"q\" in item.enums;\n  - GenerationItem(item_id, topic_id, kind, title, digest) in item.item;\n  - GenerationEntry(item_id, spec_id, path, digest: Optional[str] = None) in ledger.entry.entry;\n  - GenerationLedger(record: str, entries: List[GenerationEntry] = [], entry(item_id) -> Optional[GenerationEntry]) in ledger.ledger.\n\n1. hscaffold.module.spec.generation.exception re-exports, in a sorted __all__, the classes of spec_generation_errors.py. Each takes (cause: str, action: str):\n   class SESpecGenerationError(SESpecError): EXIT_CODE = ExitCode.FAILURE\n   class SESpecGenerationAgentFailed(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE. A writer or reviewer run fails, does not finish, answers no usable answer, cannot get its worktree, commits, or hands off a file it may not change.\n   class SESpecGenerationCheckFailed(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE. The specification check still finds breaches after TRIES_MAX tries.\n   class SESpecGenerationLedgerUnreadable(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE\n   class SESpecGenerationLedgerUnwritable(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE\n   class SESpecGenerationPageRefused(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE. A reviewer still refuses a page after TRIES_MAX tries.\n   class SESpecGenerationRecordRefused(SESpecGenerationError): EXIT_CODE = ExitCode.USAGE. The record is missing, unreadable, conflicted, unparsable or not confirmed.\n   class SESpecGenerationToolMissing(SESpecGenerationError): EXIT_CODE = ExitCode.USAGE. No AI coding tool is configured.\n\n2. hscaffold.module.spec.generation.source.source\n   class GenerationSource:\n     def __init__(self, record_file: Optional[InterviewRecordFile] = None, logger: Optional[Logger] = None) -> None\n     def read(self, path: Path) -> InterviewRecord\n       Reads the record with InterviewRecordFile.read and never writes it.\n       Raises SESpecGenerationRecordRefused (from the error) when the file is missing, conflicted or unparsable.\n       Raises SESpecGenerationRecordRefused when record.status is not RecordStatus.CONFIRMED.\n       The message names the file and, for an unconfirmed one, its status. The action names the step that confirms it (review and confirm the record, UC-F11-05).\n\n3. hscaffold.module.spec.generation.item.item\n   class GenerationItems:\n     def __init__(self, logger: Optional[Logger] = None) -> None\n     def digest(self, facts: str) -> str\n       The SHA-256 hex digest (64 lower-case characters) of the UTF-8 bytes of facts.\n     def items(self, record: InterviewRecord) -> List[GenerationItem]\n       First, one GenerationPageKind.DECISION item per answer in state AnswerState.ANSWERED of each topic in state TopicState.ANSWERED, in the order of record.topics then of topic.answers. For each: item_id = answer.id, topic_id = topic.id, title = answer.question with its trailing spaces and \"?\" removed, digest = digest(answer.model_dump_json(by_alias=True)).\n       Then one GenerationPageKind.QUESTION item per topic of record.open_topics, in that order (sorted by id). For each: item_id = topic_id = topic.id, title = topic.title, digest = digest(topic.model_dump_json(by_alias=True)).\n       A not-applicable, pending, in-progress or to-review topic gives no item, and neither does an answer that is not answered. The same record always gives the same items.\n     def pending(self, items: Sequence[GenerationItem], ledger: GenerationLedger) -> List[GenerationItem]\n       The items, in their order, that have no entry in the ledger, or whose entry's digest differs from the item's digest (a None digest included).\n\n4. hscaffold.module.spec.generation.ledger.ledger\n   class GenerationLedgerFile:\n     NAME: ClassVar[str] = \".generation.json\"\n     def __init__(self, logger: Optional[Logger] = None) -> None\n     def path(self, specs_dir: Path) -> Path\n       Returns specs_dir / NAME.\n     def read(self, specs_dir: Path, record: str) -> GenerationLedger\n       An absent file gives GenerationLedger(record=record, entries=[]).\n       Raises SESpecGenerationLedgerUnreadable, from the error, for a file that is not UTF-8 JSON or that GenerationLedger refuses (SEInvalidModelException or pydantic ValidationError).\n     def write(self, specs_dir: Path, ledger: GenerationLedger) -> bool\n       Writes json.dumps(ledger.model_dump(mode=\"json\", by_alias=True), indent=2) + \"\\n\" as UTF-8 with LF line ends, atomically (a temporary file in the same folder, then os.replace).\n       Returns False and leaves the file untouched when it already holds exactly those bytes, and True when it wrote them.\n       Raises SESpecGenerationLedgerUnwritable, from the error, on OSError.",
    "done_when": "`uv run pytest tests/module/spec/generation/exception tests/module/spec/generation/source tests/module/spec/generation/item tests/module/spec/generation/ledger -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` pass on the new files.",
    "interface": "Builds on:\n- hscaffold.module.spec.exception.SESpecError (subclass of SEError, EXIT_CODE: ClassVar[ExitCode]);\n- hscaffold.core.exception.enums.ExitCode (SUCCESS = 0, FAILURE = 1, USAGE = 2);\n- hscaffold.module.setup.interview.record.record.InterviewRecordFile: RECORD_PATH = \"docs/INTERVIEW.md\", read(path: Path) -> InterviewRecord, which raises SEInterviewRecordMissing, SEInterviewRecordConflicted or SEInterviewRecordUnparsable from hscaffold.module.setup.interview.exception and never writes, and write(path, record);\n- hscaffold.model.module.setup.interview.record.record.InterviewRecord: project_name, status: RecordStatus, catalogue_version, started, ai_tool, topics, confirmed_by, confirmed_on, and the properties open_topics and proposals;\n- RecordStatus (DRAFT, IN_REVIEW, CONFIRMED) in hscaffold.model.module.setup.interview.record.enums;\n- InterviewTopic (id, title, part: InterviewPart, state: TopicState, reason, answers) and TopicState (ANSWERED, IN_PROGRESS, NOT_APPLICABLE, OPEN, PENDING, TO_REVIEW) in hscaffold.model.module.setup.interview.record.topic;\n- InterviewAnswer (id, question, answer, option, state: AnswerState, given_by, on, harness_key, reason) and AnswerState (ANSWERED, NOT_APPLICABLE, OPEN, PROPOSED) in hscaffold.model.module.setup.interview.answer;\n- the models of hscaffold.model.module.spec.generation:\n  - GenerationPageKind(StrEnum): DECISION = \"d\", QUESTION = \"q\" in item.enums;\n  - GenerationItem(item_id, topic_id, kind, title, digest) in item.item;\n  - GenerationEntry(item_id, spec_id, path, digest: Optional[str] = None) in ledger.entry.entry;\n  - GenerationLedger(record: str, entries: List[GenerationEntry] = [], entry(item_id) -> Optional[GenerationEntry]) in ledger.ledger.\n\n1. hscaffold.module.spec.generation.exception re-exports, in a sorted __all__, the classes of spec_generation_errors.py. Each takes (cause: str, action: str):\n   class SESpecGenerationError(SESpecError): EXIT_CODE = ExitCode.FAILURE\n   class SESpecGenerationAgentFailed(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE. A writer or reviewer run fails, does not finish, answers no usable answer, cannot get its worktree, commits, or hands off a file it may not change.\n   class SESpecGenerationCheckFailed(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE. The specification check still finds breaches after TRIES_MAX tries.\n   class SESpecGenerationLedgerUnreadable(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE\n   class SESpecGenerationLedgerUnwritable(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE\n   class SESpecGenerationPageRefused(SESpecGenerationError): EXIT_CODE = ExitCode.FAILURE. A reviewer still refuses a page after TRIES_MAX tries.\n   class SESpecGenerationRecordRefused(SESpecGenerationError): EXIT_CODE = ExitCode.USAGE. The record is missing, unreadable, conflicted, unparsable or not confirmed.\n   class SESpecGenerationToolMissing(SESpecGenerationError): EXIT_CODE = ExitCode.USAGE. No AI coding tool is configured.\n\n2. hscaffold.module.spec.generation.source.source\n   class GenerationSource:\n     def __init__(self, record_file: Optional[InterviewRecordFile] = None, logger: Optional[Logger] = None) -> None\n     def read(self, path: Path) -> InterviewRecord\n       Reads the record with InterviewRecordFile.read and never writes it.\n       Raises SESpecGenerationRecordRefused (from the error) when the file is missing, conflicted or unparsable.\n       Raises SESpecGenerationRecordRefused when record.status is not RecordStatus.CONFIRMED.\n       The message names the file and, for an unconfirmed one, its status. The action names the step that confirms it (review and confirm the record, UC-F11-05).\n\n3. hscaffold.module.spec.generation.item.item\n   class GenerationItems:\n     def __init__(self, logger: Optional[Logger] = None) -> None\n     def digest(self, facts: str) -> str\n       The SHA-256 hex digest (64 lower-case characters) of the UTF-8 bytes of facts.\n     def items(self, record: InterviewRecord) -> List[GenerationItem]\n       First, one GenerationPageKind.DECISION item per answer in state AnswerState.ANSWERED of each topic in state TopicState.ANSWERED, in the order of record.topics then of topic.answers. For each: item_id = answer.id, topic_id = topic.id, title = answer.question with its trailing spaces and \"?\" removed, digest = digest(answer.model_dump_json(by_alias=True)).\n       Then one GenerationPageKind.QUESTION item per topic of record.open_topics, in that order (sorted by id). For each: item_id = topic_id = topic.id, title = topic.title, digest = digest(topic.model_dump_json(by_alias=True)).\n       A not-applicable, pending, in-progress or to-review topic gives no item, and neither does an answer that is not answered. The same record always gives the same items.\n     def pending(self, items: Sequence[GenerationItem], ledger: GenerationLedger) -> List[GenerationItem]\n       The items, in their order, that have no entry in the ledger, or whose entry's digest differs from the item's digest (a None digest included).\n\n4. hscaffold.module.spec.generation.ledger.ledger\n   class GenerationLedgerFile:\n     NAME: ClassVar[str] = \".generation.json\"\n     def __init__(self, logger: Optional[Logger] = None) -> None\n     def path(self, specs_dir: Path) -> Path\n       Returns specs_dir / NAME.\n     def read(self, specs_dir: Path, record: str) -> GenerationLedger\n       An absent file gives GenerationLedger(record=record, entries=[]).\n       Raises SESpecGenerationLedgerUnreadable, from the error, for a file that is not UTF-8 JSON or that GenerationLedger refuses (SEInvalidModelException or pydantic ValidationError).\n     def write(self, specs_dir: Path, ledger: GenerationLedger) -> bool\n       Writes json.dumps(ledger.model_dump(mode=\"json\", by_alias=True), indent=2) + \"\\n\" as UTF-8 with LF line ends, atomically (a temporary file in the same folder, then os.replace).\n       Returns False and leaves the file untouched when it already holds exactly those bytes, and True when it wrote them.\n       Raises SESpecGenerationLedgerUnwritable, from the error, on OSError.",
    "wave": 3
  },
  {
    "id": "K08",
    "title": "Writer and reviewer agents through worktrees, with their briefs",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K06",
      "K07"
    ],
    "files": [
      "src/hscaffold/module/spec/generation/agent/__init__.py",
      "src/hscaffold/module/spec/generation/agent/agent.py",
      "src/hscaffold/conf/templates/spec/generation/writer.md",
      "src/hscaffold/conf/templates/spec/generation/reviewer.md"
    ],
    "brief": "Write GenerationAgents and its two brief templates exactly as the interface of this task pins them, until the tests of K03 pass (`tests/module/spec/generation/agent/` and `tests/module/document/template/test_icon.py`).\n\nGenerationAgents does two things:\n- It starts each spec-writer agent through the AI tool adapter, in a worktree of its own (T5.03's WorktreeFolder). It saves the writer's uncommitted hand-off and integrates only the files below the specifications folder (HandoffFile.integrate with an exact ownership list). It always removes the worktree and the hand-off.\n- It starts the read-only spec-reviewer agent and turns its structured answer into a GenerationVerdict.\n\nApply:\n- [UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md), steps 3 to 6, error flow 5a, and AI involvement.\n- [REQ-T06-02](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md).\n- [BR-F4-04](docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).\n- [BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md).\n- [D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md).\n- [The architecture](docs/technical/architecture.md#managed-files-and-the-orchestrator): agents are runnables built through their factory.\n\nModel the class on `src/hscaffold/module/spec/mockup/generation/generation.py`.\n\nThe writer brief tells the agent to:\n- fill every section of its listed pages from the facts only;\n- keep \"(Proposed)\" where the record says so;\n- cite the answer or topic ID of each statement;\n- update an existing page rather than create a second one;\n- create any further page of the functional and technical answers only with `hscaffold spec new`;\n- never edit the record, never number a page or write a navigation link by hand, and never commit;\n- answer `{\"status\": \"done\"}`.\n\nThe reviewer brief asks for `{\"status\": \"done\", \"accepted\": ..., \"unsourced\": [...]}`.\n\nNeither template holds an icon or badge placeholder (they are AI briefs, like `spec/mockup/brief.md`). Both are Markdown in `conf/templates/spec/`, with kebab-case file names.\n\nAGENT.md: no brief, prompt, page text or statement is ever logged; the logger argument is last; the async methods come after the sync ones; Google docstrings.\n\nInterface (the tests and the code meet on it): Builds on:\n- AgentRunRequestBuilder in hscaffold.engine.orchestrator.run.agent.request: build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest, and READ_ONLY_TOOLS;\n- AgentRunFactory(adapter, request).create() -> AgentRun in hscaffold.engine.orchestrator.run.agent.factory.factory, awaited with execute(). Its result is Optional[AgentResult], with status: AgentStatus and output.result: an optional dict, the structured answer whose \"status\" key gives the status;\n- SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable from hscaffold.engine.orchestrator.run.agent.exception;\n- WorktreeFolder(checkout: Path, ticket: str) in hscaffold.engine.orchestrator.worktree.worktree: async create(task) -> Worktree (task, path, start_commit, base_tree), async remove(worktree), and SEWorktreeError;\n- HandoffFile(checkout: Path, ticket: str) in hscaffold.engine.orchestrator.worktree.handoff.handoff: async save(worktree, HandoffStatus.DONE) -> Handoff (files), async integrate(tasks: List[str], ownership: Dict[str, List[str]]) -> IntegrationResult (integrated, refused, stopped), async remove(task), and SEHandoffCommittedError;\n- AdapterLookup().ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT);\n- AppConfigFile().templates() and TemplateRenderer().fill(template: Path, values: Dict[str, str]) with kebab-case placeholders written {{name}};\n- AgentKind.DOC_WRITER, AgentKind.REVIEWER and AgentStatus.DONE;\n- InterviewTopic (id, title, state, reason, answers of InterviewAnswer: id, question, answer, state, given_by, on);\n- GenerationEntry(item_id, spec_id, path, digest) in hscaffold.model.module.spec.generation.ledger.entry.entry, and GenerationVerdict(path, accepted, unsourced) in hscaffold.model.module.spec.generation.verdict.verdict;\n- SESpecGenerationAgentFailed in hscaffold.module.spec.generation.exception (EXIT_CODE ExitCode.FAILURE, takes (cause, action)).\n\nhscaffold.module.spec.generation.agent.agent\n  class GenerationAgents:\n    TIMEOUT_S: ClassVar[int] = 1800\n    WRITER_TEMPLATE: ClassVar[str] = \"spec/generation/writer.md\"\n    REVIEWER_TEMPLATE: ClassVar[str] = \"spec/generation/reviewer.md\"\n    ACCEPTED_KEY: ClassVar[str] = \"accepted\"\n    UNSOURCED_KEY: ClassVar[str] = \"unsourced\"\n    def __init__(self, root: Path, ticket: str, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n      root is the project root, a Git checkout. ticket is the name of the run's worktrees and hand-offs.\n    def tool_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]\n      The adapter given, else the first AI tool of the project in config, else None.\n    def writer_brief(self, record: str, topic: InterviewTopic, pages: Sequence[GenerationEntry], findings: Sequence[str]) -> str\n      Fills conf/templates/spec/generation/writer.md with these placeholders:\n      - {{record}}: the path of the record;\n      - {{topic}}: \"<id> <title>\";\n      - {{facts}}: one line per answer with its id, question, answer, state, given-by and date, plus the reason of an open topic;\n      - {{pages}}: one \"- <spec id> <path>\" line per page;\n      - {{findings}}: \"None\" when empty, else one \"- <finding>\" line each.\n      Raises SETemplateVariableMissing for a placeholder with no value.\n    def reviewer_brief(self, record: str, topic: InterviewTopic, page: GenerationEntry) -> str\n      Fills conf/templates/spec/generation/reviewer.md with {{record}}, {{topic}}, {{facts}} and {{page}} (\"<spec id> <path>\").\n    async def write(self, adapter: AiToolAdapter, task: str, brief: str, specs_folder: str, record: str) -> List[str]\n      1. Creates the task's worktree with WorktreeFolder(root, ticket).create(task).\n      2. Runs one AgentKind.DOC_WRITER agent in it, with AgentRunRequestBuilder().build(task, AgentKind.DOC_WRITER, brief, str(worktree.path), TIMEOUT_S), then AgentRunFactory(adapter, request).create() and execute().\n      3. Saves its hand-off with HandoffFile(root, ticket).save(worktree, HandoffStatus.DONE).\n      4. Integrates it into root with integrate([task], {task: owned}), where owned is the hand-off's files that lie below specs_folder + \"/\" and are not record.\n      Returns the sorted relative posix paths integrated. Always removes the worktree and the hand-off, even on failure.\n      Raises SESpecGenerationAgentFailed in each of these cases, applying nothing of the hand-off and leaving the record unchanged:\n      - the worktree cannot be made (SEWorktreeError);\n      - the run raises SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable;\n      - the result is None or its status is not AgentStatus.DONE;\n      - the agent committed (SEHandoffCommittedError);\n      - the integration refuses the hand-off (a file outside specs_folder, the record included) or stops on a conflict.\n    async def review(self, adapter: AiToolAdapter, task: str, brief: str, path: str) -> GenerationVerdict\n      Runs one AgentKind.REVIEWER agent in root, with the tools AgentRunRequestBuilder.READ_ONLY_TOOLS. Its structured answer {\"status\": \"done\", \"accepted\": bool, \"unsourced\": [str, ...]} becomes GenerationVerdict(path=path, accepted=..., unsourced=...).\n      Raises SESpecGenerationAgentFailed when the run fails or does not finish, or when the answer has no \"accepted\" key or GenerationVerdict refuses it.\n  Never logs a brief, a prompt, a page's text or a statement: only tasks, paths, counts and statuses.\n\nTemplates src/hscaffold/conf/templates/spec/generation/writer.md and reviewer.md are AI briefs. Like spec/mockup/brief.md, they hold no {{icon:...}}, no {{badge:...}} and no icon character.",
    "done_when": "`uv run pytest tests/module/spec/generation/agent tests/module/document/template/test_icon.py -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` pass on the new files.",
    "interface": "Builds on:\n- AgentRunRequestBuilder in hscaffold.engine.orchestrator.run.agent.request: build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest, and READ_ONLY_TOOLS;\n- AgentRunFactory(adapter, request).create() -> AgentRun in hscaffold.engine.orchestrator.run.agent.factory.factory, awaited with execute(). Its result is Optional[AgentResult], with status: AgentStatus and output.result: an optional dict, the structured answer whose \"status\" key gives the status;\n- SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable from hscaffold.engine.orchestrator.run.agent.exception;\n- WorktreeFolder(checkout: Path, ticket: str) in hscaffold.engine.orchestrator.worktree.worktree: async create(task) -> Worktree (task, path, start_commit, base_tree), async remove(worktree), and SEWorktreeError;\n- HandoffFile(checkout: Path, ticket: str) in hscaffold.engine.orchestrator.worktree.handoff.handoff: async save(worktree, HandoffStatus.DONE) -> Handoff (files), async integrate(tasks: List[str], ownership: Dict[str, List[str]]) -> IntegrationResult (integrated, refused, stopped), async remove(task), and SEHandoffCommittedError;\n- AdapterLookup().ai_tools(config, AiToolScope.PROJECT, AiToolScope.PROJECT);\n- AppConfigFile().templates() and TemplateRenderer().fill(template: Path, values: Dict[str, str]) with kebab-case placeholders written {{name}};\n- AgentKind.DOC_WRITER, AgentKind.REVIEWER and AgentStatus.DONE;\n- InterviewTopic (id, title, state, reason, answers of InterviewAnswer: id, question, answer, state, given_by, on);\n- GenerationEntry(item_id, spec_id, path, digest) in hscaffold.model.module.spec.generation.ledger.entry.entry, and GenerationVerdict(path, accepted, unsourced) in hscaffold.model.module.spec.generation.verdict.verdict;\n- SESpecGenerationAgentFailed in hscaffold.module.spec.generation.exception (EXIT_CODE ExitCode.FAILURE, takes (cause, action)).\n\nhscaffold.module.spec.generation.agent.agent\n  class GenerationAgents:\n    TIMEOUT_S: ClassVar[int] = 1800\n    WRITER_TEMPLATE: ClassVar[str] = \"spec/generation/writer.md\"\n    REVIEWER_TEMPLATE: ClassVar[str] = \"spec/generation/reviewer.md\"\n    ACCEPTED_KEY: ClassVar[str] = \"accepted\"\n    UNSOURCED_KEY: ClassVar[str] = \"unsourced\"\n    def __init__(self, root: Path, ticket: str, adapter: Optional[AiToolAdapter] = None, lookup: Optional[AdapterLookup] = None, logger: Optional[Logger] = None) -> None\n      root is the project root, a Git checkout. ticket is the name of the run's worktrees and hand-offs.\n    def tool_for(self, config: HarnessConfig) -> Optional[AiToolAdapter]\n      The adapter given, else the first AI tool of the project in config, else None.\n    def writer_brief(self, record: str, topic: InterviewTopic, pages: Sequence[GenerationEntry], findings: Sequence[str]) -> str\n      Fills conf/templates/spec/generation/writer.md with these placeholders:\n      - {{record}}: the path of the record;\n      - {{topic}}: \"<id> <title>\";\n      - {{facts}}: one line per answer with its id, question, answer, state, given-by and date, plus the reason of an open topic;\n      - {{pages}}: one \"- <spec id> <path>\" line per page;\n      - {{findings}}: \"None\" when empty, else one \"- <finding>\" line each.\n      Raises SETemplateVariableMissing for a placeholder with no value.\n    def reviewer_brief(self, record: str, topic: InterviewTopic, page: GenerationEntry) -> str\n      Fills conf/templates/spec/generation/reviewer.md with {{record}}, {{topic}}, {{facts}} and {{page}} (\"<spec id> <path>\").\n    async def write(self, adapter: AiToolAdapter, task: str, brief: str, specs_folder: str, record: str) -> List[str]\n      1. Creates the task's worktree with WorktreeFolder(root, ticket).create(task).\n      2. Runs one AgentKind.DOC_WRITER agent in it, with AgentRunRequestBuilder().build(task, AgentKind.DOC_WRITER, brief, str(worktree.path), TIMEOUT_S), then AgentRunFactory(adapter, request).create() and execute().\n      3. Saves its hand-off with HandoffFile(root, ticket).save(worktree, HandoffStatus.DONE).\n      4. Integrates it into root with integrate([task], {task: owned}), where owned is the hand-off's files that lie below specs_folder + \"/\" and are not record.\n      Returns the sorted relative posix paths integrated. Always removes the worktree and the hand-off, even on failure.\n      Raises SESpecGenerationAgentFailed in each of these cases, applying nothing of the hand-off and leaving the record unchanged:\n      - the worktree cannot be made (SEWorktreeError);\n      - the run raises SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable;\n      - the result is None or its status is not AgentStatus.DONE;\n      - the agent committed (SEHandoffCommittedError);\n      - the integration refuses the hand-off (a file outside specs_folder, the record included) or stops on a conflict.\n    async def review(self, adapter: AiToolAdapter, task: str, brief: str, path: str) -> GenerationVerdict\n      Runs one AgentKind.REVIEWER agent in root, with the tools AgentRunRequestBuilder.READ_ONLY_TOOLS. Its structured answer {\"status\": \"done\", \"accepted\": bool, \"unsourced\": [str, ...]} becomes GenerationVerdict(path=path, accepted=..., unsourced=...).\n      Raises SESpecGenerationAgentFailed when the run fails or does not finish, or when the answer has no \"accepted\" key or GenerationVerdict refuses it.\n  Never logs a brief, a prompt, a page's text or a statement: only tasks, paths, counts and statuses.\n\nTemplates src/hscaffold/conf/templates/spec/generation/writer.md and reviewer.md are AI briefs. Like spec/mockup/brief.md, they hold no {{icon:...}}, no {{badge:...}} and no icon character.",
    "wave": 4
  },
  {
    "id": "K09",
    "title": "The generation flow and its report",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/spec/generation/generation.py",
      "src/hscaffold/module/spec/generation/report/__init__.py",
      "src/hscaffold/module/spec/generation/report/report.py"
    ],
    "brief": "Write SpecGeneration (a SpecFlow) and GenerationReport exactly as the interface of this task pins them, until the acceptance tests of K04 (`tests/module/spec/generation/test_generation.py`) pass. The flow only orchestrates GenerationSource, GenerationItems, GenerationLedgerFile, GenerationAgents, SpecPageCreation and SpecCheck. Every rule lives in those classes.\n\nApply:\n- [UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md): main flow steps 1 to 8, alternative flows 2a, 4a and 7a, error flows 2b, 3a and 5a, and acceptance criteria 1 and 4 to 7.\n- [BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md).\n- [BR-F4-04](docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md).\n- [UC-F11-05](docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md).\n- [FL-F11-01](docs/specs/02-functional/f11-requirements-interview/flows/fl-f11-01-from-the-interview-to-the-specifications.md).\n- [REQ-T06-02](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md).\n- [The architecture](docs/technical/architecture.md#managed-files-and-the-orchestrator).\n\nModel the error handling and the console output on `src/hscaffold/module/spec/mockup/mockup.py` (SpecMockups): how it catches SEError, prints and returns EXIT_CODE, and how it runs coroutines with asyncio.run.\n\nNothing is written before the record and the tool are accepted. A second run on the same record starts no agent and writes no byte. Writers run one topic at a time, so the next free IDs never collide.\n\nAGENT.md: no answer, brief or statement in a log line; the logger argument is last; one class per file; Google docstrings.\n\nInterface (the tests and the code meet on it): Builds on:\n- SpecFlow in hscaffold.module.spec.flow: __init__(roots, folder, console, logger), root, folder, _normalised_folder(folder) and _spec_config();\n- SpecPageCreation(roots, folder) in hscaffold.module.spec.page.creation: create_all(requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]] of (spec id, path);\n- SpecPageRequest(kind: str, owner: Optional[str], title: str) in hscaffold.model.module.spec.page.request;\n- SpecCheck(roots, folder, console, report_format, checks, logger) in hscaffold.module.spec.check.check: read() -> SpecTree, findings(tree, config) -> List[SpecFinding], check() -> ExitCode;\n- SpecReportFormat in hscaffold.model.module.spec.check.enums;\n- ScopeRoots in hscaffold.model.module.lifecycle.root.roots, TerminalConsole in hscaffold.core.terminal.output.console.console, and ExitCode (SUCCESS 0, FAILURE 1, USAGE 2) in hscaffold.core.exception.enums;\n- InterviewRecordFile.RECORD_PATH = \"docs/INTERVIEW.md\";\n- GenerationSource(record_file, logger).read(path) -> InterviewRecord, raising SESpecGenerationRecordRefused;\n- GenerationItems(logger): items(record) -> List[GenerationItem] (decisions, then questions) and pending(items, ledger) -> List[GenerationItem];\n- GenerationLedgerFile(logger): NAME = \".generation.json\", path(specs_dir), read(specs_dir, record) -> GenerationLedger and write(specs_dir, ledger) -> bool;\n- GenerationAgents(root, ticket, adapter, lookup, logger): tool_for(config), writer_brief(record, topic, pages, findings), reviewer_brief(record, topic, page), async write(adapter, task, brief, specs_folder, record) -> List[str] and async review(adapter, task, brief, path) -> GenerationVerdict;\n- the exceptions of hscaffold.module.spec.generation.exception: SESpecGenerationAgentFailed, SESpecGenerationCheckFailed, SESpecGenerationLedgerUnreadable, SESpecGenerationLedgerUnwritable, SESpecGenerationPageRefused, SESpecGenerationRecordRefused (USAGE) and SESpecGenerationToolMissing (USAGE);\n- the models GenerationPageKind, GenerationItem, GenerationEntry, GenerationLedger and GenerationVerdict of hscaffold.model.module.spec.generation.\n\nhscaffold.module.spec.generation.generation\n  class SpecGeneration(SpecFlow):\n    COMMAND: ClassVar[str] = \"hscaffold spec generate\"\n    TICKET: ClassVar[str] = \"spec-generation\"\n    TRIES_MAX: ClassVar[int] = 3\n    def __init__(self, roots: ScopeRoots, record: Optional[str] = None, folder: Optional[str] = None, adapter: Optional[AiToolAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n      record is the path of the record, relative to the project root or absolute, and InterviewRecordFile.RECORD_PATH when None. folder is the specifications folder, docs/specs when None. adapter is the AI tool, the project's first configured one when None.\n    def generate(self) -> ExitCode\n      It works in this order, and writes nothing before step 5:\n      1. Checks the folder and harness.yaml as every SpecFlow does. An unusable one gives its error's EXIT_CODE.\n      2. Reads the record with GenerationSource. SESpecGenerationRecordRefused prints its message and returns ExitCode.USAGE.\n      3. Picks the tool with GenerationAgents(root, TICKET, adapter).tool_for(config). None raises SESpecGenerationToolMissing, whose message names the AI tools setting of harness.yaml, and returns ExitCode.USAGE.\n      4. Plans GenerationItems.items(record), reads the ledger with GenerationLedgerFile.read(root / folder, the record path relative to the root, posix), and keeps GenerationItems.pending. With nothing pending, it prints \"Nothing to generate: every item of <record> has its page.\" and returns ExitCode.SUCCESS, writing nothing.\n      5. In one SpecPageCreation.create_all call, creates the page of each pending item that has no entry, with SpecPageRequest(kind=item.kind.value, owner=None, title=item.title). It adds one entry (digest None) per page and writes the ledger.\n      6. Works on each topic with pending items, in record order, one topic at a time. Each topic gets up to TRIES_MAX tries, and each try:\n         - runs GenerationAgents.write (task \"spec-writer-<topic id lower-case>-<try>\") with the topic's pages and the previous try's findings;\n         - runs GenerationAgents.review on each of the topic's pages (task \"spec-reviewer-<spec id lower-case>-<try>\");\n         - collects the SpecCheck findings on the topic's pages.\n         When every page is accepted and there is no finding, each entry's digest becomes its item's digest and the ledger is written. Otherwise the unsourced statements and the findings go to the next try.\n      7. After TRIES_MAX tries, a page still refused gives SESpecGenerationPageRefused, and a finding still there gives SESpecGenerationCheckFailed. The run prints the page and each unsourced statement or finding, keeps every page written and returns ExitCode.FAILURE. SESpecGenerationAgentFailed, SESpecGenerationLedgerUnreadable and SESpecGenerationLedgerUnwritable are printed and return ExitCode.FAILURE.\n      8. On success, prints one \"created <spec id> <path>\" or \"updated <spec id> <path>\" line per page, then \"Proposed items to confirm: None\" or one line per proposal of the record, and returns ExitCode.SUCCESS.\n      It never writes the record, never commits, and removes every worktree and hand-off it made.\n\nhscaffold.module.spec.generation.report.report\n  class GenerationReport:\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def write_pages(self, created: Sequence[GenerationEntry], updated: Sequence[GenerationEntry]) -> None\n      Prints \"created <spec id> <path>\" and \"updated <spec id> <path>\" lines.\n    def write_proposed(self, record: InterviewRecord) -> None\n      Prints \"Proposed items to confirm: None\", or that heading and one \"- <answer id> <question>\" line per record.proposals item.\n    def write_refusal(self, path: str, reasons: Sequence[str]) -> None\n      Prints \"refused <path>\", then one \"  - <reason>\" line each.\n    def write_nothing(self, record: str) -> None\n      Prints \"Nothing to generate: every item of <record> has its page.\"",
    "done_when": "`uv run pytest tests/module/spec/generation -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` pass on the new files.",
    "interface": "Builds on:\n- SpecFlow in hscaffold.module.spec.flow: __init__(roots, folder, console, logger), root, folder, _normalised_folder(folder) and _spec_config();\n- SpecPageCreation(roots, folder) in hscaffold.module.spec.page.creation: create_all(requests: Sequence[SpecPageRequest]) -> List[Tuple[str, str]] of (spec id, path);\n- SpecPageRequest(kind: str, owner: Optional[str], title: str) in hscaffold.model.module.spec.page.request;\n- SpecCheck(roots, folder, console, report_format, checks, logger) in hscaffold.module.spec.check.check: read() -> SpecTree, findings(tree, config) -> List[SpecFinding], check() -> ExitCode;\n- SpecReportFormat in hscaffold.model.module.spec.check.enums;\n- ScopeRoots in hscaffold.model.module.lifecycle.root.roots, TerminalConsole in hscaffold.core.terminal.output.console.console, and ExitCode (SUCCESS 0, FAILURE 1, USAGE 2) in hscaffold.core.exception.enums;\n- InterviewRecordFile.RECORD_PATH = \"docs/INTERVIEW.md\";\n- GenerationSource(record_file, logger).read(path) -> InterviewRecord, raising SESpecGenerationRecordRefused;\n- GenerationItems(logger): items(record) -> List[GenerationItem] (decisions, then questions) and pending(items, ledger) -> List[GenerationItem];\n- GenerationLedgerFile(logger): NAME = \".generation.json\", path(specs_dir), read(specs_dir, record) -> GenerationLedger and write(specs_dir, ledger) -> bool;\n- GenerationAgents(root, ticket, adapter, lookup, logger): tool_for(config), writer_brief(record, topic, pages, findings), reviewer_brief(record, topic, page), async write(adapter, task, brief, specs_folder, record) -> List[str] and async review(adapter, task, brief, path) -> GenerationVerdict;\n- the exceptions of hscaffold.module.spec.generation.exception: SESpecGenerationAgentFailed, SESpecGenerationCheckFailed, SESpecGenerationLedgerUnreadable, SESpecGenerationLedgerUnwritable, SESpecGenerationPageRefused, SESpecGenerationRecordRefused (USAGE) and SESpecGenerationToolMissing (USAGE);\n- the models GenerationPageKind, GenerationItem, GenerationEntry, GenerationLedger and GenerationVerdict of hscaffold.model.module.spec.generation.\n\nhscaffold.module.spec.generation.generation\n  class SpecGeneration(SpecFlow):\n    COMMAND: ClassVar[str] = \"hscaffold spec generate\"\n    TICKET: ClassVar[str] = \"spec-generation\"\n    TRIES_MAX: ClassVar[int] = 3\n    def __init__(self, roots: ScopeRoots, record: Optional[str] = None, folder: Optional[str] = None, adapter: Optional[AiToolAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n      record is the path of the record, relative to the project root or absolute, and InterviewRecordFile.RECORD_PATH when None. folder is the specifications folder, docs/specs when None. adapter is the AI tool, the project's first configured one when None.\n    def generate(self) -> ExitCode\n      It works in this order, and writes nothing before step 5:\n      1. Checks the folder and harness.yaml as every SpecFlow does. An unusable one gives its error's EXIT_CODE.\n      2. Reads the record with GenerationSource. SESpecGenerationRecordRefused prints its message and returns ExitCode.USAGE.\n      3. Picks the tool with GenerationAgents(root, TICKET, adapter).tool_for(config). None raises SESpecGenerationToolMissing, whose message names the AI tools setting of harness.yaml, and returns ExitCode.USAGE.\n      4. Plans GenerationItems.items(record), reads the ledger with GenerationLedgerFile.read(root / folder, the record path relative to the root, posix), and keeps GenerationItems.pending. With nothing pending, it prints \"Nothing to generate: every item of <record> has its page.\" and returns ExitCode.SUCCESS, writing nothing.\n      5. In one SpecPageCreation.create_all call, creates the page of each pending item that has no entry, with SpecPageRequest(kind=item.kind.value, owner=None, title=item.title). It adds one entry (digest None) per page and writes the ledger.\n      6. Works on each topic with pending items, in record order, one topic at a time. Each topic gets up to TRIES_MAX tries, and each try:\n         - runs GenerationAgents.write (task \"spec-writer-<topic id lower-case>-<try>\") with the topic's pages and the previous try's findings;\n         - runs GenerationAgents.review on each of the topic's pages (task \"spec-reviewer-<spec id lower-case>-<try>\");\n         - collects the SpecCheck findings on the topic's pages.\n         When every page is accepted and there is no finding, each entry's digest becomes its item's digest and the ledger is written. Otherwise the unsourced statements and the findings go to the next try.\n      7. After TRIES_MAX tries, a page still refused gives SESpecGenerationPageRefused, and a finding still there gives SESpecGenerationCheckFailed. The run prints the page and each unsourced statement or finding, keeps every page written and returns ExitCode.FAILURE. SESpecGenerationAgentFailed, SESpecGenerationLedgerUnreadable and SESpecGenerationLedgerUnwritable are printed and return ExitCode.FAILURE.\n      8. On success, prints one \"created <spec id> <path>\" or \"updated <spec id> <path>\" line per page, then \"Proposed items to confirm: None\" or one line per proposal of the record, and returns ExitCode.SUCCESS.\n      It never writes the record, never commits, and removes every worktree and hand-off it made.\n\nhscaffold.module.spec.generation.report.report\n  class GenerationReport:\n    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    def write_pages(self, created: Sequence[GenerationEntry], updated: Sequence[GenerationEntry]) -> None\n      Prints \"created <spec id> <path>\" and \"updated <spec id> <path>\" lines.\n    def write_proposed(self, record: InterviewRecord) -> None\n      Prints \"Proposed items to confirm: None\", or that heading and one \"- <answer id> <question>\" line per record.proposals item.\n    def write_refusal(self, path: str, reasons: Sequence[str]) -> None\n      Prints \"refused <path>\", then one \"  - <reason>\" line each.\n    def write_nothing(self, record: str) -> None\n      Prints \"Nothing to generate: every item of <record> has its page.\"",
    "wave": 5
  },
  {
    "id": "K10",
    "title": "The spec generate command and its registration",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09"
    ],
    "files": [
      "src/hscaffold/command/spec/generation/__init__.py",
      "src/hscaffold/command/spec/generation/generate.py",
      "src/hscaffold/command/spec/spec.py"
    ],
    "brief": "Write SpecGenerateCommand exactly as the interface of this task pins it, and register it in SpecCommand.register, until the tests of K05 (`tests/command/spec/generation/`, `tests/command/spec/test_spec.py`) pass.\n\n`src/hscaffold/command/spec/` already holds five Python files (change, impact, mockups, retro, spec), the AGENT.md folder limit. So the command goes into the new sub-folder `command/spec/generation/`, rather than into `command/spec/generate.py` as the ticket names it.\n\nApply:\n- [UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md), Commands and configuration: `hscaffold spec generate --from <record>`.\n- [BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md).\n- [The repository layout](docs/specs/03-technical/repository-layout.md).\n\nThe AGENT.md command rules apply:\n- Typer only in `command/`;\n- the class holds no branch, loop, try, with or comprehension, and only calls `SpecGeneration(...).generate()` and `self._leave(ctx, code)`;\n- nothing reads `sys.argv`.\n\nModel it on `src/hscaffold/command/spec/mockups.py` and `impact.py`. Write the usage and the exit codes (0, 1, 2) under `Notes:` of the `generate` docstring.\n\nInterface (the tests and the code meet on it): hscaffold.command.spec.generation.generate\n  class SpecGenerateCommand(LifecycleCommand):   (LifecycleCommand from hscaffold.command.lifecycle.lifecycle. Typer is imported only in command/.)\n    NAME: ClassVar[str] = \"generate\"\n    HELP: ClassVar[str] = \"Generate the specifications from the confirmed interview record.\"\n    FROM_HELP: ClassVar[str] = \"The interview record, docs/INTERVIEW.md when omitted.\"\n    FOLDER_HELP: ClassVar[str] = \"Folder of the specifications, docs/specs when omitted.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n      Calls super().__init__() and stores its own logger.\n    def callback(self) -> Callable[..., None]\n      Returns self.generate.\n    def register(self, app: typer.Typer) -> None\n      Calls app.command(name=NAME, help=HELP)(self.generate).\n    def generate(self, ctx: typer.Context, record: Annotated[Optional[str], typer.Option(\"--from\", help=SpecGenerateCommand.FROM_HELP)] = None, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecGenerateCommand.FOLDER_HELP)] = None) -> None\n      Holds no logic: code = SpecGeneration(self._roots(), record, folder).generate(), then self._leave(ctx, code).\n\nhscaffold.command.spec.spec.SpecCommand.register(app) also calls SpecGenerateCommand().register(group), so that `hscaffold spec generate --from <record> [--folder <path>]` exists.\n\nThe command calls hscaffold.module.spec.generation.generation.SpecGeneration(roots: ScopeRoots, record: Optional[str] = None, folder: Optional[str] = None, adapter: Optional[AiToolAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None).generate() -> ExitCode. It returns ExitCode.USAGE (2) for a missing, unparsable or unconfirmed record, or for no AI tool, and then writes nothing.",
    "done_when": "`uv run pytest tests/command/spec -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` pass on the changed files.",
    "interface": "hscaffold.command.spec.generation.generate\n  class SpecGenerateCommand(LifecycleCommand):   (LifecycleCommand from hscaffold.command.lifecycle.lifecycle. Typer is imported only in command/.)\n    NAME: ClassVar[str] = \"generate\"\n    HELP: ClassVar[str] = \"Generate the specifications from the confirmed interview record.\"\n    FROM_HELP: ClassVar[str] = \"The interview record, docs/INTERVIEW.md when omitted.\"\n    FOLDER_HELP: ClassVar[str] = \"Folder of the specifications, docs/specs when omitted.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n      Calls super().__init__() and stores its own logger.\n    def callback(self) -> Callable[..., None]\n      Returns self.generate.\n    def register(self, app: typer.Typer) -> None\n      Calls app.command(name=NAME, help=HELP)(self.generate).\n    def generate(self, ctx: typer.Context, record: Annotated[Optional[str], typer.Option(\"--from\", help=SpecGenerateCommand.FROM_HELP)] = None, folder: Annotated[Optional[str], typer.Option(\"--folder\", help=SpecGenerateCommand.FOLDER_HELP)] = None) -> None\n      Holds no logic: code = SpecGeneration(self._roots(), record, folder).generate(), then self._leave(ctx, code).\n\nhscaffold.command.spec.spec.SpecCommand.register(app) also calls SpecGenerateCommand().register(group), so that `hscaffold spec generate --from <record> [--folder <path>]` exists.\n\nThe command calls hscaffold.module.spec.generation.generation.SpecGeneration(roots: ScopeRoots, record: Optional[str] = None, folder: Optional[str] = None, adapter: Optional[AiToolAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None).generate() -> ExitCode. It returns ExitCode.USAGE (2) for a missing, unparsable or unconfirmed record, or for no AI tool, and then writes nothing.",
    "wave": 6
  },
  {
    "id": "K11",
    "title": "READMEs of command and conf for spec generate",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K10"
    ],
    "files": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/conf/README.md"
    ],
    "brief": "Update the READMEs of the two non-container folders whose code this ticket changes (TKT-29), following the `readme` skill (`.claude/skills/readme/`): the root README's shape, prose on how it works, and its Mermaid diagram. Draw no graph and touch no `.graphify/` folder.\n\n- **`src/hscaffold/command/README.md`:**\n  - add `spec generate`, registered by `SpecGenerateCommand.register()` in `spec/generation/generate.py`, with its options `--from` and `--folder`, its exit codes (0 success or nothing to do, 1 an agent failure or a page still refused or failing the check, 2 a missing or unconfirmed record or no AI tool), and the module it calls (`SpecGeneration.generate()`);\n  - add it to the Mermaid diagram of the spec group, the command table and the folder tree, with the new `spec/generation/` sub-folder.\n- **`src/hscaffold/conf/README.md`:** add the two AI briefs `templates/spec/generation/writer.md` and `reviewer.md`, what each asks of its agent, and that they hold no icon, like `spec/mockup/brief.md`.\n\nState only what the code and these pages say:\n- [UC-F4-04](docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md);\n- [BR-F11-06](docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md);\n- [BR-F4-04](docs/specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md);\n- [D30](docs/specs/06-decisions/product/d30-requirements-interview-skill.md).\n\nWrite in British English, with no em dash.\n\n`src/hscaffold/command/README.md` is held by the open ticket T6.08: edit it only once T6.08 is done, on top of its changes. If it still holds it, report it in `blocked_by` (TKT-19).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
