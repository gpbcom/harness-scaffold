# 🎫 T9.59: Review and verdicts

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F5-05 Verify a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)
- [📜 D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)
- [📝 UC-F5-06 Review a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- [📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md)
- [📏 BR-F5-04 Workers hand off uncommitted patches from their own worktrees](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)
- [📏 BR-F5-07 A person reviews the code before the push](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)
- [Parity checklist](../../technical/parity.md#the-checklist)
- [📌 REQ-T06-03 Fixed commands run by the engine, their exit code deciding](../../specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md)
- [📌 REQ-T06-17 Review lenses run in parallel](../../specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [Performance](../../specs/05-non-functional/performance.md#measure)
- [Security](../../specs/05-non-functional/security.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.59 brings four bootstrap features into the engine: reusing a passed done-check verdict while the code is unchanged, voiding a verdict once the code it judged changes, a confirm-only review over the diff of the fixes (from the Git tree the last review saw), and the explainer's EXPLAIN.md and IMPLEMENTATION.md written after an approved review, followed by a second done check before the run stops awaiting the code review. Wave 1 has eleven test-writer tasks: three models (VerdictRecord fingerprint fields, DoneReport.reused, the new ExplanationAnswer), the verdict package (CodeFingerprint, VerdictFile voiding, VerdictRecordBuilder), the documents link check, the DoneCheck reuse, the ReviewDiff snapshot and since, the TicketReview confirm scope, TicketExplanation, the TicketRun wiring with its stand-in explainer answer, and removing the xfail marks of the four parity tests. Wave 2 onwards has ten implementer tasks, one per layer and entity, each depending on its tests and on the interfaces it builds on. The last tasks are three doc-writer tasks: parity.md rows to carried, and the READMEs of module/ticket and model/module/ticket and the folders above them. New tests go in sub-folders wherever a folder is at five files (done/check/reuse, done/check/link, verdict/verdict/void, review/review/scope, run/run/explanation).

## 🧐 Assumptions

- The roadmap row names no parity row by name. The rows taken are those whose missing feature D63 gives to UC-F5-05 and UC-F5-06: `TKT-6`, `TKT-12`, `TKT-14`, `.claude/scripts/tickets/checks.py` and `.claude/scripts/verification/verification.py`.
- `tests/e2e/parity/review/test_done.py` also holds `xfail` tests of a finder of weakened tests and of an image build and scan, whose docstrings name `TKT-6`, `checks.py` or `verification.py`. Neither UC-F5-05, UC-F5-06 nor D63 states these features, so they are not built here and keep their marks. Whether the rows can then read `carried` is for the person to decide.
- The `xfail` test of a ticket without its documents not being committed (`TKT-14`, `test_review.py`) concerns the check before the commit, so it is left to T9.60.
- The parity tests in `tests/e2e/parity/review/` and `docs/technical/parity.md` are outside the area the roadmap row names. They are changed only for the rows of this ticket, since the row asks for those rows to pass.
- The code a verdict judges is the ticket's own files outside its folder `docs/tickets/<ID>/`. The documents in that folder are not code, so writing `EXPLAIN.md` or `IMPLEMENTATION.md` keeps a verdict reusable. The fingerprint is the SHA-256 of each file's relative POSIX path and exact bytes.
- A verdict is reused only when the last record has passed, its fingerprint and its list of code files are the same, and the checked tree starts at the same commit (`DoneTree.start_commit`). The tree is still built, so a development branch that has moved since runs every check again. This is the conservative reading of UC-F5-05's 'the code is unchanged since the last passing run'.
- A passed verdict is voided when it is read (`VerdictFile.read()` gives `passed` False once the code it judged changes), without rewriting `verdict.json`. A record written before this ticket, with no `code`, is never voided or reused.
- 'Only the documents being checked' means a `documents` verdict checking that every link of `REVIEW.md`, `EXPLAIN.md` and `IMPLEMENTATION.md` resolves, `#L<n>` line fragments included. The verdict is added to every done check, full or reused, only when at least one of those documents exists, so the done checks run during the fix rounds are unchanged.
- The confirm-only review compares Git trees: each review records the Git tree ID of the own files it saw, made in a temporary index file below the Git directory and removed afterwards, in the existing field `ReviewRecord.tree`. The next confirm review reads `git diff <that tree> <now>`. A saved value Git does not know as a tree falls back to the whole diff.
- The explainer answers with the Markdown of both documents as one JSON object, through `TicketAgent` with read-only tools like the reviewer, and the engine writes the files after checking that their links resolve. It is asked at most twice. If both attempts fail, the run stops with no document written.
- A done check that has not passed after the explanation documents stops the run with the new `SETicketRunDoneFailed`, and the push line awaiting the code review is not written.
- As `TICKET.md` says, the parity tests of the finder of weakened tests, of the image build and scan, and of the documents before the commit (T9.60) keep their `xfail` marks. Only the five rows naming the four tests of this ticket (`TKT-6`, `checks.py`, `verification.py`, `TKT-12`, `TKT-14`) move to `carried`.
- Several test folders already hold 5 Python files (`tests/module/ticket/done/check`, `tests/module/ticket/verdict/verdict`, `tests/module/ticket/review/review`, `tests/module/ticket/run/run`). New tests go in the new sub-folders `reuse/`, `link/`, `void/`, `scope/` and `explanation/` rather than moving files.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11) | 8 of 11 |
| 2 | [K12](#k12), [K13](#k13), [K14](#k14), [K16](#k16), [K18](#k18) | 5 of 5 |
| 3 | [K15](#k15), [K19](#k19), [K20](#k20), [K24](#k24) | 4 of 4 |
| 4 | [K17](#k17) | 1 of 1 |
| 5 | [K21](#k21) | 1 of 1 |
| 6 | [K22](#k22), [K23](#k23) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the fingerprint fields of VerdictRecord | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K02](#k02) Tests of DoneReport.reused | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K03](#k03) Tests of the ExplanationAnswer model | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K04](#k04) Tests of the code fingerprint, the voided verdict and the record builder | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K05](#k05) Tests of the documents link check | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K06](#k06) Tests of the done check reusing a passed verdict | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K07](#k07) Tests of the review diff snapshot and the diff since a tree | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K08](#k08) Tests of the confirm-only review over the diff of the fixes | 🧪 test-writer | none | [K19](#k19) |
| 1 | [K09](#k09) Tests of the explanation documents | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K10](#k10) Tests of the run writing the documents and checking again | 🧪 test-writer | none | [K21](#k21) |
| 1 | [K11](#k11) Parity tests of the review and verdict rows without their xfail marks | 🧪 test-writer | none | [K22](#k22) |
| 2 | [K12](#k12) VerdictRecord holds the fingerprint of the code it judged | 🐍 implementer | [K01](#k01) | [K15](#k15), [K24](#k24) |
| 2 | [K13](#k13) DoneReport tells a reused verdict | 🐍 implementer | [K02](#k02) | [K24](#k24), [K17](#k17) |
| 2 | [K14](#k14) The ExplanationAnswer model | 🐍 implementer | [K03](#k03) | [K20](#k20), [K24](#k24) |
| 2 | [K16](#k16) The documents link check | 🐍 implementer | [K05](#k05) | [K20](#k20), [K17](#k17), [K23](#k23) |
| 2 | [K18](#k18) The review diff takes snapshots and gives the diff since a tree | 🐍 implementer | [K07](#k07) | [K19](#k19), [K20](#k20), [K23](#k23) |
| 3 | [K15](#k15) The code fingerprint, the voided verdict and the record builder | 🐍 implementer | [K04](#k04), [K12](#k12) | [K17](#k17), [K22](#k22), [K23](#k23) |
| 3 | [K19](#k19) Confirm reviews read only the diff of the fixes | 🐍 implementer | [K08](#k08), [K18](#k18) | [K21](#k21), [K22](#k22), [K23](#k23) |
| 3 | [K20](#k20) The explanation documents of a ticket | 🐍 implementer | [K09](#k09), [K14](#k14), [K16](#k16), [K18](#k18) | [K21](#k21), [K22](#k22), [K23](#k23) |
| 3 | [K24](#k24) READMEs of the ticket models and the models folder | 📝 doc-writer | [K12](#k12), [K13](#k13), [K14](#k14) | none |
| 4 | [K17](#k17) The done check reuses a passed verdict while the code is unchanged | 🐍 implementer | [K06](#k06), [K13](#k13), [K15](#k15), [K16](#k16) | [K21](#k21), [K22](#k22), [K23](#k23) |
| 5 | [K21](#k21) The run writes the explanation documents and runs the done check again | 🐍 implementer | [K10](#k10), [K17](#k17), [K19](#k19), [K20](#k20) | [K22](#k22), [K23](#k23) |
| 6 | [K22](#k22) The review and verdict rows of the parity checklist read carried | 📝 doc-writer | [K11](#k11), [K15](#k15), [K17](#k17), [K19](#k19), [K20](#k20), [K21](#k21) | none |
| 6 | [K23](#k23) READMEs of the ticket module and the folders above it | 📝 doc-writer | [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20), [K21](#k21) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the fingerprint fields of VerdictRecord"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of DoneReport.reused"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the ExplanationAnswer model"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the code fingerprint, the voided verdict and the record builder"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the documents link check"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the done check reusing a passed verdict"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the review diff snapshot and the diff since a tree"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the confirm-only review over the diff of the fixes"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of the explanation documents"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests of the run writing the documents and checking again"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Parity tests of the review and verdict rows without their xfail marks"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K12["K12 · 🐍 implementer<br/>VerdictRecord holds the fingerprint of the code it judged"]:::implementer
    K13["K13 · 🐍 implementer<br/>DoneReport tells a reused verdict"]:::implementer
    K14["K14 · 🐍 implementer<br/>The ExplanationAnswer model"]:::implementer
    K16["K16 · 🐍 implementer<br/>The documents link check"]:::implementer
    K18["K18 · 🐍 implementer<br/>The review diff takes snapshots and gives the diff since a tree"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K15["K15 · 🐍 implementer<br/>The code fingerprint, the voided verdict and the record builder"]:::implementer
    K19["K19 · 🐍 implementer<br/>Confirm reviews read only the diff of the fixes"]:::implementer
    K20["K20 · 🐍 implementer<br/>The explanation documents of a ticket"]:::implementer
    K24["K24 · 📝 doc-writer<br/>READMEs of the ticket models and the models folder"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K17["K17 · 🐍 implementer<br/>The done check reuses a passed verdict while the code is unchanged"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K21["K21 · 🐍 implementer<br/>The run writes the explanation documents and runs the done check again"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K22["K22 · 📝 doc-writer<br/>The review and verdict rows of the parity checklist read carried"]:::doc_writer
    K23["K23 · 📝 doc-writer<br/>READMEs of the ticket module and the folders above it"]:::doc_writer
  end
  K01 --> K12
  K02 --> K13
  K03 --> K14
  K05 --> K16
  K07 --> K18
  K04 --> K15
  K12 --> K15
  K08 --> K19
  K18 --> K19
  K09 --> K20
  K14 --> K20
  K16 --> K20
  K18 --> K20
  K12 --> K24
  K13 --> K24
  K14 --> K24
  K06 --> K17
  K13 --> K17
  K15 --> K17
  K16 --> K17
  K10 --> K21
  K17 --> K21
  K19 --> K21
  K20 --> K21
  K11 --> K22
  K15 --> K22
  K17 --> K22
  K19 --> K22
  K20 --> K22
  K21 --> K22
  K15 --> K23
  K16 --> K23
  K17 --> K23
  K18 --> K23
  K19 --> K23
  K20 --> K23
  K21 --> K23
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the fingerprint fields of VerdictRecord

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/model/module/ticket/verdict/record/test_record.py`

**Done when:** `uv run pytest --collect-only tests/model/module/ticket/verdict/record -q` collects the tests with no error, and the new tests fail only on the missing fields, not on an import error of an existing module.

**Brief:**

Extend the tests of the `VerdictRecord` model (`src/hscaffold/model/module/ticket/verdict/record/record.py`) for its three new fields `code`, `files` and `base_commit` (key `base-commit`). A passed verdict now records the code it judged, so the done check can reuse it while that code is unchanged and void it once one byte changes ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)).

Keep the existing `TestVerdictRecord` class and its six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`), and extend them for the new fields. The defaults are `code=None`, `files=[]` and `base_commit=None`, and `None` becomes those defaults. Use `pytest.mark.parametrize` for the bad values: a code that is not 64 lowercase hexadecimal characters, a file that is empty, holds a backslash, starts with `/` or has a `..` segment, a base commit that is not 40 or 64 lowercase hexadecimal characters, and a non-string. Assert the specific exception (`SEVerdictRecordInvalidCode`, `SEVerdictRecordInvalidFiles`, `SEVerdictRecordInvalidBaseCommit`, imported from `hscaffold.model.module.ticket.verdict.record.exception`). The round trip goes through `model_dump(mode="json", by_alias=True)` and reads back the key `base-commit`. Follow the Tests section of `AGENT.md`: one class, tests named as sentences, no mocks.

The new tests fail until the model is built: they must load.

Interface (the tests and the code meet on it): Module: src/hscaffold/model/module/ticket/verdict/record/record.py

class VerdictRecord(BaseModel)
    model_config unchanged: extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True
    TICKET_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"  (existing)
    CODE_PATTERN: ClassVar[str] = r"^[0-9a-f]{64}$"
    COMMIT_PATTERN: ClassVar[str] = r"^[0-9a-f]{40}([0-9a-f]{24})?$"
    ticket: str  (existing, unchanged)
    passed: bool  (existing, unchanged)
    checks: List[VerdictCheck]  (existing, unchanged)
    code: Optional[str] = Field(default=None, description=...)  key "code": the SHA-256 hexadecimal fingerprint of the code files the verdict judged, None when none was taken
    files: List[str] = Field(default=[], description=...)  key "files": the relative POSIX paths the fingerprint covers, in the order given (a path ending in "/" is a folder)
    base_commit: Optional[str] = Field(default=None, description=...)  key "base-commit": the commit the checked tree started at

    @field_validator("code", mode="before") def validate_code(cls, value: Optional[JsonValue]) -> Optional[str]: None stays None; a str is stripped and must match CODE_PATTERN; anything else raises SEVerdictRecordInvalidCode
    @field_validator("files", mode="before") def validate_files(cls, value: Optional[JsonValue]) -> List[str]: None becomes []; a list of non-empty str, each stripped, holding no backslash, not starting with "/" and with no ".." segment; anything else raises SEVerdictRecordInvalidFiles
    @field_validator("base_commit", mode="before") def validate_base_commit(cls, value: Optional[JsonValue]) -> Optional[str]: None stays None; a str is stripped and must match COMMIT_PATTERN; anything else raises SEVerdictRecordInvalidBaseCommit
    validate_ticket, validate_passed, validate_checks, validate_passed_and_checks and the property failing: unchanged

Exceptions: src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py adds, after its base SEInvalidVerdictRecordException(SEInvalidModelException) and sorted by name with the existing ones:
    class SEVerdictRecordInvalidBaseCommit(SEInvalidVerdictRecordException)
    class SEVerdictRecordInvalidCode(SEInvalidVerdictRecordException)
    class SEVerdictRecordInvalidFiles(SEInvalidVerdictRecordException)
each built (message, action), for example SEVerdictRecordInvalidCode(f"Invalid code: {value!r}.", "Must be 64 lowercase hexadecimal characters."), and re-exported from hscaffold.model.module.ticket.verdict.record.exception in its sorted __all__.

### <a id="k02"></a>K02: Tests of DoneReport.reused

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/model/module/ticket/done/report/test_report.py`

**Done when:** `uv run pytest --collect-only tests/model/module/ticket/done/report -q` collects the tests with no error, and the new tests fail only on the missing field.

**Brief:**

Extend the tests of the `DoneReport` model (`src/hscaffold/model/module/ticket/done/report/report.py`) for its new field `reused`. The field tells that the done check reused the verdict of the last passing run because the code was unchanged, and checked only the documents ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)).

Keep the existing class and its six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`), and extend them. `reused` defaults to `False`, `None` becomes `False`, and a non-boolean, `1` and `"true"` included, raises `SEDoneReportInvalidReused` (from `hscaffold.model.module.ticket.done.report.exception`). The round trip keeps the key `reused`. Change nothing else of the file's tests. Follow the Tests section of `AGENT.md`.

Interface (the tests and the code meet on it): Module: src/hscaffold/model/module/ticket/done/report/report.py

class DoneReport(BaseModel)
    model_config unchanged (extra="forbid", frozen=True, validate_default=True, kebab-case aliases)
    ticket: str; base: Optional[str] = None; changed: List[str] = []; verdicts: List[DoneVerdict]  (existing, unchanged)
    reused: bool = Field(default=False, description="Whether the verdict of the last passing run was reused, the code being unchanged.")  key "reused"
    @field_validator("reused", mode="before") def validate_reused(cls, value: Optional[JsonValue]) -> bool: None becomes False; a bool is kept; anything else, an int included, raises SEDoneReportInvalidReused
    every existing validator and property (passed, failed...) unchanged

Exceptions: src/hscaffold/model/module/ticket/done/report/exception/done_report_exceptions.py adds class SEDoneReportInvalidReused(SEInvalidDoneReportException), sorted by name after the base, built (message, action) like the others (f"Invalid reused: {value!r}.", "Must be a boolean."), re-exported from hscaffold.model.module.ticket.done.report.exception in its sorted __all__.

### <a id="k03"></a>K03: Tests of the ExplanationAnswer model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/model/module/ticket/explanation/answer/test_answer.py`

**Done when:** `uv run pytest --collect-only tests/model/module/ticket/explanation -q` runs; the tests fail only because `hscaffold.model.module.ticket.explanation.answer` does not exist yet.

**Brief:**

Write the tests of the new `ExplanationAnswer` model, the structured answer of the `explainer` agent. It holds the Markdown of `EXPLAIN.md` (how the ticket works, file by file) and of `IMPLEMENTATION.md` (each choice against its alternatives), which the engine writes once the review approves ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-14](docs/harness/rules/tkt-14.md)).

Write one `TestExplanationAnswer` class with the six model tests of `AGENT.md`:

- `test_defaults`: both fields are required.
- `test_full_valid_construction`: both texts are kept, stripped.
- `test_none_becomes_the_default`: there is no default, so `None` is refused with the field's exception.
- `test_rejects_bad_values`: parametrised over an empty string, a blank string and a non-string, for each field.
- `test_rejects_unknown_keys`.
- `test_round_trip`, through `model_dump(mode="json", by_alias=True)`.

Assert the specific exceptions.

Interface (the tests and the code meet on it): Modules:
- src/hscaffold/model/module/ticket/explanation/__init__.py (empty)
- src/hscaffold/model/module/ticket/explanation/answer/__init__.py (empty)
- src/hscaffold/model/module/ticket/explanation/answer/answer.py
- src/hscaffold/model/module/ticket/explanation/answer/exception/__init__.py
- src/hscaffold/model/module/ticket/explanation/answer/exception/explanation_answer_exceptions.py

class ExplanationAnswer(BaseModel)
    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)
    explain: str = Field(description="The Markdown of EXPLAIN.md: how the ticket works, file by file.")  required, key "explain"
    implementation: str = Field(description="The Markdown of IMPLEMENTATION.md: each choice against its alternatives.")  required, key "implementation"
    @field_validator("explain", mode="before") def validate_explain(cls, value: JsonValue) -> str: a str, stripped, non-empty; anything else, None included, raises SEExplanationAnswerInvalidExplain
    @field_validator("implementation", mode="before") def validate_implementation(cls, value: JsonValue) -> str: same rule, raises SEExplanationAnswerInvalidImplementation

Exceptions, in explanation_answer_exceptions.py, the base first then sorted by name, each built (message, action) such as (f"Invalid explain: {value!r}.", "Must be a non-empty string."):
    class SEInvalidExplanationAnswerException(SEInvalidModelException)   (SEInvalidModelException from hscaffold.core.exception)
    class SEExplanationAnswerInvalidExplain(SEInvalidExplanationAnswerException)
    class SEExplanationAnswerInvalidImplementation(SEInvalidExplanationAnswerException)
exception/__init__.py re-exports the three in a sorted __all__; callers import them from hscaffold.model.module.ticket.explanation.answer.exception.

### <a id="k04"></a>K04: Tests of the code fingerprint, the voided verdict and the record builder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/verdict/fingerprint/test_fingerprint.py`
- `tests/module/ticket/verdict/verdict/void/test_void.py`
- `tests/module/ticket/verdict/record/test_record.py`

**Done when:** `uv run pytest --collect-only tests/module/ticket/verdict -q` runs; the new tests fail only on the missing `CodeFingerprint`, `VerdictFile.changed`, the `root` parameter and the new builder methods.

**Brief:**

Write the tests of the verdict package's new behaviour: a passed verdict is bound to the code it judged, and it no longer stands once one byte of that code changes ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md)).

**`tests/module/ticket/verdict/fingerprint/test_fingerprint.py`**, class `TestCodeFingerprint`, on files written in `tmp_path`:

- The same files and bytes give the same digest twice.
- One changed byte, an added file and a removed file each change it.
- A missing file counts as absent and raises nothing.
- A folder path ending in `/` covers the files below it.
- `files()` gives sorted relative POSIX paths, each once.
- The digest never writes a file.

Use bytes with `\r\n` to prove there is no newline conversion.

**`tests/module/ticket/verdict/verdict/void/test_void.py`**, class `TestVerdictVoid`: the folder `tests/module/ticket/verdict/verdict/` holds 5 Python files, so this test goes in the sub-folder `void/`. Reuse `tests/module/ticket/verdict/verdict/helpers.py` by its full path where it fits. The tests:

- A passed record whose `code` is the digest of its `files` is read back with `passed` True.
- After one byte of one of its files changes, `read()` gives `passed` False, `changed()` is True and the file on disk is unchanged.
- A record with `code=None` is never voided.
- A failed record stays failed.
- `root` defaults to `git_dir.parent`.

**`tests/module/ticket/verdict/record/test_record.py`**: extend the existing class.

- `build()` copies `code`, `files` and `base_commit` to the record, with `files` `[]` when `None`.
- `check()` gives one check of a verdict.
- `verdict()` maps each `CheckStatus` back: `PASSED` to `PASSED`, `SKIPPED` to `NOT_APPLICABLE`, and `FAILED` and `TIMED_OUT` to `FAILED`. It keeps the name, the exit code, the reason and the failures, with evidence `None`.

Use real files, no mocks (`AGENT.md`, Tests). Write the paths with `pathlib` so that the tests pass on Windows, macOS and Linux.

Interface (the tests and the code meet on it): Module A: src/hscaffold/module/ticket/verdict/fingerprint/fingerprint.py (with an empty src/hscaffold/module/ticket/verdict/fingerprint/__init__.py)
class CodeFingerprint:
    ABSENT: ClassVar[str] = "absent"
    root (Path), logger (Logger)
    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
    def files(self, paths: Sequence[str]) -> List[str]: each path is relative POSIX to root; a path ending in "/" is expanded to every file below it, recursively, as relative POSIX paths; the others are kept as given; each once; the result is sorted.
    def digest(self, paths: Sequence[str]) -> str: the hexadecimal SHA-256 over, for each file of files(paths) in order, its relative POSIX path, then its exact bytes (read_bytes, no newline conversion) or ABSENT when it does not exist. The same files and bytes always give the same digest on Windows, macOS and Linux; one changed byte, an added file or a removed file changes it. Raises nothing for a missing file and never writes a file.

Module B: src/hscaffold/module/ticket/verdict/verdict.py
class VerdictFile:  (FILE_NAME, FOLDER, PAGE_SIZE_ITEMS, TEMPORARY_PREFIX, TEMPORARY_SUFFIX unchanged)
    def __init__(self, git_dir: Path, ticket: str, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None: root (attribute self.root) is the checkout the code files are read from, git_dir.parent when None
    path (property), exists(), write(record) -> Path, page(), pages(), blockers(): unchanged
    def changed(self, record: VerdictRecord) -> bool: True when record.code is not None and CodeFingerprint(self.root).digest(record.files) != record.code
    def read(self) -> VerdictRecord: as today (raises SEVerdictFileMissing, SEVerdictFileUnreadable); when the record has passed and changed(record) is True, it returns the record with passed=False, logged at INFO as a void verdict, and the file on disk is not rewritten

Module C: src/hscaffold/module/ticket/verdict/record/record.py
class VerdictRecordBuilder:
    def __init__(self, logger: Optional[Logger] = None) -> None
    def status_of(self, verdict: DoneVerdict) -> CheckStatus: unchanged
    def check(self, verdict: DoneVerdict, command: Sequence[str], output: Optional[str]) -> VerdictCheck: one check with the verdict's name, list(command), exit_code, status_of(verdict), output, reason and failures
    def verdict(self, check: VerdictCheck) -> DoneVerdict: back to a verdict: CheckStatus.PASSED -> DoneStatus.PASSED, SKIPPED -> NOT_APPLICABLE, FAILED and TIMED_OUT -> FAILED; name, exit_code, reason and failures kept; evidence None
    def build(self, report: DoneReport, commands: Mapping[str, Sequence[str]], outputs: Mapping[str, str], code: Optional[str] = None, files: Optional[Sequence[str]] = None, base_commit: Optional[str] = None) -> VerdictRecord: one check per verdict, in order, through check(); passed=report.passed; code, files (list, [] when None) and base_commit copied to the record

Models used: VerdictRecord (src/hscaffold/model/module/ticket/verdict/record/record.py) with the new fields code: Optional[str] (64 lowercase hex), files: List[str] and base_commit: Optional[str] (key "base-commit", 40 or 64 lowercase hex); VerdictCheck, CheckStatus, DoneVerdict, DoneStatus and DoneReport as they are.

### <a id="k05"></a>K05: Tests of the documents link check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/done/check/link/test_link.py`

**Done when:** `uv run pytest --collect-only tests/module/ticket/done/check/link -q` runs; the tests fail only because `hscaffold.module.ticket.done.check.link.link` does not exist yet.

**Brief:**

Write `TestDocumentLinkCheck` for the new `DocumentLinkCheck`. Once the review approves, `REVIEW.md`, `EXPLAIN.md` and `IMPLEMENTATION.md` exist, and every link in them must resolve. This is also what the done check looks at when it reuses a verdict ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [TKT-14](docs/harness/rules/tkt-14.md)).

The folder `tests/module/ticket/done/check/` holds 5 Python files, so this test goes in the sub-folder `link/`. Build a small tree in `tmp_path` (a root, `docs/tickets/T1.01/`, `src/app.py` of three lines) and use parametrised cases:

- A relative link to an existing file or folder resolves.
- A link to a missing file is one failure, with the document's relative POSIX path, the line of the link and the message.
- `#L2` and `#L2-L3` resolve on a three-line file, and `#L9` does not.
- `http(s)://` and `mailto:` links and pure `#anchor` links are not checked.
- A link that leaves the root is broken.
- `broken()` works on a text whose document does not exist yet.
- `verdict()` gives `None` when none of the three documents exists, `PASSED` with exit code 0 when all links resolve, and `FAILED` with exit code 1 and the failures of every existing document, in `DOCUMENTS` order.
- A document that is not UTF-8 is one failure.

Use real files, no mocks. Write the paths with `pathlib` so that the tests pass on Windows, macOS and Linux.

Interface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/done/check/link/link.py (with an empty src/hscaffold/module/ticket/done/check/link/__init__.py)
class DocumentLinkCheck:
    NAME: ClassVar[str] = "documents"
    DOCUMENTS: ClassVar[Tuple[str, ...]] = ("REVIEW.md", "EXPLAIN.md", "IMPLEMENTATION.md")
    root (Path), logger (Logger)
    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
    def broken(self, text: str, document: Path) -> List[DoneFailure]: one DoneFailure per Markdown link or image [label](target) of text whose target does not resolve, in order of appearance. Each failure has file = document relative to root as POSIX, line = the line in text (from 1) and message = f"The link {target} does not resolve.". Rules:
        - A target with a scheme (http:, https:, mailto:...) and a target that is only "#anchor" are not checked.
        - Surrounding "&lt;...>" and a "title" are removed.
        - The target resolves relative to document.parent; its file or folder must exist and stay inside root.
        - A fragment #L&lt;n> or #L&lt;n>-L&lt;m> also needs the file to hold at least that many lines; other fragments are not checked.
        - document need not exist.
    def verdict(self, folder: Path) -> Optional[DoneVerdict]: None when none of DOCUMENTS exists in folder. Otherwise DoneVerdict(name=NAME, status=DoneStatus.PASSED, exit_code=0) when every link of the existing documents resolves, or DoneVerdict(name=NAME, status=DoneStatus.FAILED, exit_code=1, failures=&lt;the broken links of every existing document, in DOCUMENTS order>); evidence is None. The documents are read with encoding="utf-8", and a document that cannot be read as UTF-8 is one failure on that file.
Models used: DoneVerdict (hscaffold.model.module.ticket.done.verdict.verdict), DoneFailure (hscaffold.model.module.ticket.done.failure.failure: file, line, message), DoneStatus (hscaffold.model.module.ticket.done.enums).

### <a id="k06"></a>K06: Tests of the done check reusing a passed verdict

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/done/check/reuse/test_reuse.py`
- `tests/module/ticket/done/check/reuse/helpers.py`

**Done when:** `uv run pytest --collect-only tests/module/ticket/done/check/reuse -q` runs; the tests fail only on the missing reuse behaviour (`report.reused`, `code_files`, the record fields).

**Brief:**

Write `TestDoneCheckReuse` for the reuse of a passed verdict by `DoneCheck.check`: while the code is unchanged since the last passing run, the engine reuses that verdict and checks only the documents, and one changed byte runs every check ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), [TKT-6](docs/harness/rules/tkt-6.md), [NFR-REL](docs/specs/05-non-functional/reliability-and-repeatability.md)).

The folder `tests/module/ticket/done/check/` holds 5 Python files, so this test goes in `reuse/`. Build on `tests/module/ticket/done/check/helpers.py` (`a_project`, `a_done_check`, `run_check`, `write`, `CLEAN`, `PLANTED`, `TICKET_ID`, `state`), imported by full path, and put any helper of your own in `reuse/helpers.py`. The tests:

1. A second check on unchanged code gives `report.reused` True. It runs no check command: overwrite a check's evidence file between the runs and assert that it is kept. It writes the record again with the same checks, `code`, `files` and `base_commit`.
2. One changed byte of an own file gives `reused` False and runs every check again.
3. A failed first run is never reused.
4. A change only below `docs/tickets/<ID>/` keeps the reuse: documents are no code.
5. When `EXPLAIN.md` holds a broken link, the reused report ends with a FAILED `documents` verdict and has not passed. Without `REVIEW.md`, `EXPLAIN.md` and `IMPLEMENTATION.md`, no `documents` verdict is added.
6. `code_files()` leaves out the ticket's folder.
7. The record of a full run holds `code`, `files` (the code files) and `base_commit`.
8. An unreadable `verdict.json` means no reuse, and every check runs.
9. The checkout is left unchanged (`state`).

Use a real Git sample repository, no mocks.

Interface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/done/check/check.py
class DoneCheck(TicketFlow): the existing constants (EVIDENCE_FOLDER, MERGE_CHECK, EVENT, SLOT_FOLDER) and the constructor DoneCheck(root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) are unchanged
    REUSED_EVENT: ClassVar[str] = "Done check: verdict reused, {passed} passed, {failed} failed, {skipped} not applicable"
    def own_files(self, ticket_id: str) -> List[str]: unchanged
    def code_files(self, ticket_id: str, own_files: Sequence[str]) -> List[str]: the own files that are neither the ticket's folder (docs/tickets/&lt;ID>/) nor below it, in order
    def show(self, report: DoneReport) -> None: as today, plus one line saying that the verdict was reused when report.reused
    async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None) -> DoneReport: the same raises as today, in this order:
        - Build the tree.
        - When the tree has no conflict, take the fingerprint CodeFingerprint(root).digest(code_files) and the last record VerdictFile(&lt;common Git dir>, ID).read(); a missing or unreadable file means there is no previous verdict, logged at WARNING when unreadable.
        - The verdict is reused when that record has passed (read() already voids it when the code changed), its code equals the fingerprint, its files equal the code files and its base_commit equals tree.start_commit.
        - Reused: no gate runs and no evidence file of a check is written again. report.verdicts is VerdictRecordBuilder().verdict(check) for each previous check but the one named DocumentLinkCheck.NAME, then the verdict DocumentLinkCheck(root).verdict(&lt;ticket folder>) when it is not None; report.reused is True. The record written keeps every previous check unchanged (command, exit code, output) but the documents one, which is replaced, with the same code, files and base_commit, and passed=report.passed. The event is REUSED_EVENT.
        - Not reused: every check runs as today, then the documents verdict is appended when it is not None. The record is built with code=&lt;fingerprint>, files=&lt;code files> and base_commit=tree.start_commit. The event is EVENT.
        - The tree is removed whatever happens.
Used:
    - CodeFingerprint (src/hscaffold/module/ticket/verdict/fingerprint/fingerprint.py): digest(paths: Sequence[str]) -> str
    - VerdictFile(git_dir, ticket, root=None) (src/hscaffold/module/ticket/verdict/verdict.py): read() -> VerdictRecord, write(record) -> Path
    - VerdictRecordBuilder (src/hscaffold/module/ticket/verdict/record/record.py): check(verdict, command, output) -> VerdictCheck, verdict(check) -> DoneVerdict, build(report, commands, outputs, code=None, files=None, base_commit=None) -> VerdictRecord
    - DocumentLinkCheck (src/hscaffold/module/ticket/done/check/link/link.py): NAME == "documents", verdict(folder) -> Optional[DoneVerdict]
    - DoneReport.reused: bool (default False)
    - VerdictRecord.code: Optional[str], VerdictRecord.files: List[str], VerdictRecord.base_commit: Optional[str]

### <a id="k07"></a>K07: Tests of the review diff snapshot and the diff since a tree

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/review/diff/test_snapshot.py`

**Done when:** `uv run pytest --collect-only tests/module/ticket/review/diff -q` runs; the new tests fail only on the missing `snapshot` and `since` methods, and `tests/module/ticket/review/diff/test_diff.py` still passes.

**Brief:**

Write `TestReviewDiffSnapshot` for the two new methods of `ReviewDiff`, `snapshot()` and `since()`. After the fixes, and on a re-run after a stop on blocking findings, only the fixes of those findings are reviewed, from the tree the last review saw ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-12](docs/harness/rules/tkt-12.md), [NFR-REL](docs/specs/05-non-functional/reliability-and-repeatability.md)).

Use a real Git repository (`tests/core/git/sample_repository.py` `SampleRepository`) with own files `src/app.py` and `tests/test_app.py`. The tests:

1. `snapshot()` gives a tree ID, the same one twice on the same content.
2. It leaves `git status --porcelain`, the index (`git diff --cached`), `HEAD` and the list of files below the Git dir's `hscaffold/` unchanged: no temporary index is left.
3. A new untracked own file and a deleted own file change the tree.
4. A missing own file that was never tracked is no error.
5. `since(tree, own_files)` after one file changes holds the new line and not the unchanged file's content.
6. `since()` with nothing changed gives `ReviewDiff.NO_CHANGE`.
7. `since()` with a tree Git does not know (a 64-character hexadecimal fingerprint) gives `text(own_files)`.

Run the asynchronous calls through `asyncio.run` (the `async-test` convention). Use no mocks, and write the paths with `pathlib` so that the tests pass on Windows, macOS and Linux.

Interface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/review/diff/diff.py
class ReviewDiff:
    NO_CHANGE: ClassVar[str] = "No change."  (existing)
    INDEX_FOLDER: ClassVar[str] = "hscaffold"
    INDEX_PREFIX: ClassVar[str] = ".review-index."
    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None: unchanged
    def fingerprint(self, text: str) -> str: unchanged
    async def text(self, own_files: Sequence[str]) -> str: unchanged
    async def snapshot(self, own_files: Sequence[str]) -> str: the Git tree ID (hexadecimal) of HEAD with the own files as they are now in the working tree, new untracked ones included and deleted ones removed.
        - It is built in a temporary index file: GIT_INDEX_FILE is set, through GitProcess's environment argument, to an absolute path made with tempfile.mkstemp in &lt;git dir>/INDEX_FOLDER/ with prefix INDEX_PREFIX.
        - The steps are read-tree HEAD (an empty index when HEAD has no commit), add -A -- &lt;the own paths that exist or are tracked>, then write-tree.
        - The temporary index is removed whatever happens; the real index, the working tree, HEAD and the refs never change.
        - The same content gives the same ID.
        - Raises SEGitError when Git fails.
    async def since(self, tree: str, own_files: Sequence[str]) -> str: the diff from tree to snapshot(own_files), limited to the own files (git diff &lt;tree> &lt;new tree> -- &lt;own files>), or NO_CHANGE when it is empty. When Git does not know tree as a tree object, it logs a WARNING and returns text(own_files).

### <a id="k08"></a>K08: Tests of the confirm-only review over the diff of the fixes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/review/review/scope/test_scope.py`
- `tests/module/ticket/review/review/scope/stand_in_diff_agent.py`
- `tests/module/ticket/review/review/scope/stand_in_writing_fixer.py`

**Done when:** `uv run pytest --collect-only tests/module/ticket/review/review/scope -q` runs; the new tests fail only because the confirm review still reads the whole diff, and the other tests of `tests/module/ticket/review` still pass.

**Brief:**

Write `TestReviewScope` for `TicketReview.review()`. Blocking findings get fix rounds, follow-ups are listed and never hold the ticket, and later rounds confirm only the fixes: each confirm review reads the diff since the tree the review before it saw, also on a re-run after a stop ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [REQ-T06-17](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-12](docs/harness/rules/tkt-12.md)).

The folder `tests/module/ticket/review/review/` holds 5 Python files and `lensed/` 4, so these tests go in the new sub-folder `scope/`, each helper class in its own file:

- `stand_in_diff_agent.py`: a `ReviewAgent` subclass, built like `tests/module/ticket/review/review/stand_in_agent.py`, that records `(mode, diff, findings)` for each call and answers from a list.
- `stand_in_writing_fixer.py`: a fixer whose `fix(findings) -> List[str]` writes a given content to a given own file in the checkout.

Use `tests/module/ticket/review/review/helpers.py` (`a_repository`, `a_finding`, `changes`, `approval`, `record_file`, `ticket_folder`) by full path, with own files `src/app.py` and `tests/test_app.py`, both written before the review. The tests:

1. A stand-in reviewer that returns one blocking and one follow-up finding. The blocking one gets one fix round, and the confirm review's diff holds the fixed line of `src/app.py` and not the content of `tests/test_app.py`. The follow-up is listed in the record and `PROGRESS.md`, and `REVIEW.md` is written.
2. `record.tree` is the Git tree ID that the last review saw.
3. A re-run after a stop on blocking findings is confirm-only on those findings. Its diff starts from the saved record's tree: change one file between the two runs and assert that only that change is shown.
4. A saved record whose tree is `None` falls back to the whole diff.

Run the coroutines through `asyncio.run`, and use no mocks.

Interface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/review/review.py
class TicketReview(TicketFlow): the constants FIX_ROUNDS_MAX = 2, FULL_EVENT, CONFIRM_EVENT, APPROVED_EVENT and STOPPED_EVENT and the constructor TicketReview(root: Path, ticket_id: str, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console: Optional[TerminalConsole] = None, agent: Optional[ReviewAgent] = None, diff: Optional[ReviewDiff] = None, lenses: Optional[ReviewLensChoice] = None, logger: Optional[Logger] = None) are unchanged
    async def review(self) -> ReviewRecord: the same raises as today.
        - The full review reads ReviewDiff.text(own_files).
        - Each confirm review reads ReviewDiff.since(&lt;the tree the review before it saw>, own_files): after a fix round, the tree of the review just before. On a run whose saved record holds blocking findings, it is the saved record's tree, or the whole text(own_files) when that tree is None.
        - Each review takes ReviewDiff.snapshot(own_files) of what it saw, and ReviewRecord.tree holds that Git tree ID (the field keeps its name and its type, Optional[str]).
        - Modes, fix rounds, follow-ups, REVIEW.md, the events of PROGRESS.md and SETicketReviewBlocked are unchanged.
    async def _ask(self, mode: ReviewMode, findings: List[ReviewFinding], progress: TicketProgressFile, lenses: List[ReviewLens], since: Optional[str]) -> Tuple[ReviewAnswer, str]: private; gives the merged answer and the tree ID the review saw
Used: ReviewDiff (src/hscaffold/module/ticket/review/diff/diff.py): text(own_files: Sequence[str]) -> str, snapshot(own_files: Sequence[str]) -> str, since(tree: str, own_files: Sequence[str]) -> str, NO_CHANGE; ReviewAgent.review(config, ticket_id, mode, diff, assumptions, findings) -> ReviewAnswer and for_lens(lens) -> ReviewAgent as today.

### <a id="k09"></a>K09: Tests of the explanation documents

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/explanation/test_explanation.py`
- `tests/module/ticket/explanation/stand_in_explainer.py`
- `tests/module/ticket/explanation/exception/test_ticket_explanation_errors.py`

**Done when:** `uv run pytest --collect-only tests/module/ticket/explanation -q` runs; the tests fail only because `hscaffold.module.ticket.explanation` does not exist yet.

**Brief:**

Write the tests of the new `TicketExplanation`: once the review approves, the `explainer` agent writes `EXPLAIN.md` and `IMPLEMENTATION.md`, and every link in them resolves ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-14](docs/harness/rules/tkt-14.md), [NFR-SEC](docs/specs/05-non-functional/security.md)).

**`stand_in_explainer.py`**: a `TicketAgent` subclass that records each `(kind, template, values)` call of `ask` and answers from a list of `ExplanationAnswer` or exceptions. Base it on how `tests/module/ticket/review/review/stand_in_agent.py` stands in for a reviewer.

**`test_explanation.py`**, class `TestTicketExplanation`, on `tests/module/ticket/review/review/helpers.py` `a_repository`, by full path:

1. A valid answer writes both documents in `docs/tickets/T1.01/`, as UTF-8, each ending with one newline, returns their two paths and adds the event to `PROGRESS.md`.
2. The agent is asked with `AgentKind.EXPLAINER`, the template `conf/templates/ticket/explanation/explain.md`, and values holding `ticket`, `ticket-file`, `review-file`, `diff` and `broken` (`None.` on the first attempt). The real template's first lines read `Agent: explainer`, `Ticket: ` and `Task: explain`.
3. An answer with a broken link is asked again, with the broken link in `broken`. A second broken answer raises `SETicketExplanationLinkBroken`, and no document is written.
4. Two refused answers (`SETicketAgentAnswerInvalid`) raise `SETicketExplanationNoAnswer`, and nothing is written.
5. A link to an existing file of the repository resolves and is kept.

**`exception/test_ticket_explanation_errors.py`**: follow `tests/module/ticket/review/exception/test_ticket_review_errors.py`. Each error subclasses `SETicketExplanationError`, which subclasses `SETicketError`, with `ExitCode.FAILURE`, and the `__all__` is sorted.

Run the coroutines through `asyncio.run`, and use no `unittest.mock`.

Interface (the tests and the code meet on it): Modules:
- src/hscaffold/module/ticket/explanation/__init__.py (empty)
- src/hscaffold/module/ticket/explanation/explanation.py
- src/hscaffold/module/ticket/explanation/exception/__init__.py
- src/hscaffold/module/ticket/explanation/exception/ticket_explanation_errors.py
- the template src/hscaffold/conf/templates/ticket/explanation/explain.md. Its first three lines are "Agent: explainer", "Ticket: {{ticket}}" and "Task: explain". Its placeholders are {{ticket}}, {{ticket-file}}, {{review-file}}, {{diff}} and {{broken}}. It asks for one JSON object {"explain": "&lt;Markdown of EXPLAIN.md>", "implementation": "&lt;Markdown of IMPLEMENTATION.md>"}, says that the tools are read-only and that every file and line is a relative link that resolves.

class TicketExplanation(TicketFlow):
    TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("ticket", "explanation")
    TEMPLATE_FILE: ClassVar[str] = "explain.md"
    EXPLAIN_FILE: ClassVar[str] = "EXPLAIN.md"
    IMPLEMENTATION_FILE: ClassVar[str] = "IMPLEMENTATION.md"
    ATTEMPTS_MAX: ClassVar[int] = 2
    NONE: ClassVar[str] = "None."
    EVENT: ClassVar[str] = "Explanation: EXPLAIN.md and IMPLEMENTATION.md written"
    attributes: ticket (str), own_files (List[str]), agent (TicketAgent), diff (ReviewDiff), links (DocumentLinkCheck), logger (Logger)
    def __init__(self, root: Path, ticket_id: str, own_files: List[str], console: Optional[TerminalConsole] = None, agent: Optional[TicketAgent] = None, diff: Optional[ReviewDiff] = None, links: Optional[DocumentLinkCheck] = None, logger: Optional[Logger] = None) -> None: the defaults are TicketAgent(root), ReviewDiff(root) and DocumentLinkCheck(root)
    async def explain(self) -> List[Path]:
        - Asks TicketAgent.ask(config, AgentKind.EXPLAINER, &lt;ID>, AppConfigFile().templates(*TEMPLATE_OWNER) / TEMPLATE_FILE, values, ExplanationAnswer).
        - values: ticket=&lt;ID>, ticket-file=docs/tickets/&lt;ID>/TICKET.md, review-file=docs/tickets/&lt;ID>/REVIEW.md, diff=ReviewDiff.text(own_files), and broken = NONE on the first attempt, then one "- &lt;file>:&lt;line> &lt;message>" line per broken link of the attempt before.
        - Checks both texts with links.broken(text, &lt;ticket folder>/EXPLAIN_FILE or IMPLEMENTATION_FILE) before writing anything.
        - Writes EXPLAIN.md and IMPLEMENTATION.md in the ticket's folder as UTF-8, each ending with one newline, adds EVENT to PROGRESS.md (TicketProgressFile.add_event) and returns [&lt;EXPLAIN.md path>, &lt;IMPLEMENTATION.md path>].
        - An attempt whose answer is refused (SETicketAgentAnswerInvalid) or whose links do not resolve is asked again, up to ATTEMPTS_MAX.
        - Raises SETicketIdInvalid, SETicketConfigRefused and SETicketModuleOff (TicketFlow), and SETicketToolMissing. It raises SETicketExplanationNoAnswer when no attempt gives a valid answer, and SETicketExplanationLinkBroken when links still do not resolve after ATTEMPTS_MAX; in both cases no document is written.
        - It never logs the prompt, the answer or a document's text.
Exceptions in ticket_explanation_errors.py, the base first then sorted by name; each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE and is built (message, action):
    class SETicketExplanationError(SETicketError)   (SETicketError from hscaffold.module.ticket.exception)
    class SETicketExplanationLinkBroken(SETicketExplanationError)
    class SETicketExplanationNoAnswer(SETicketExplanationError)
exception/__init__.py re-exports the three in a sorted __all__.
Used:
    - ExplanationAnswer (src/hscaffold/model/module/ticket/explanation/answer/answer.py): explain: str, implementation: str
    - DocumentLinkCheck (src/hscaffold/module/ticket/done/check/link/link.py): broken(text: str, document: Path) -> List[DoneFailure]
    - ReviewDiff.text(own_files) -> str (src/hscaffold/module/ticket/review/diff/diff.py)
    - TicketAgent (src/hscaffold/module/ticket/agent/agent.py): ask(config, kind, ticket_id, template, values, answer) -> AnswerT

### <a id="k10"></a>K10: Tests of the run writing the documents and checking again

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/run/explanation/test_explanation.py`
- `tests/module/ticket/run/stand_in_worker.py`
- `tests/module/ticket/run/exception/test_ticket_run_errors.py`
- `tests/module/ticket/run/run/test_waves.py`
- `tests/module/ticket/run/run/test_routing.py`
- `tests/module/ticket/run/tool/first.py`
- `tests/module/ticket/run/tool/second.py`

**Done when:** `uv run pytest --collect-only tests/module/ticket/run -q` runs; the new tests fail only on the missing explanation step and `SETicketRunDoneFailed`, and the existing run tests that do not reach the explainer still pass.

**Brief:**

Write `TestRunExplanation` for `TicketRun`. Once the review approves, the run writes `REVIEW.md`, `EXPLAIN.md` and `IMPLEMENTATION.md`, every link in them resolves, the done check runs again, and the run stops awaiting the code review ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-14](docs/harness/rules/tkt-14.md), [NFR-PERF](docs/specs/05-non-functional/performance.md)).

**Stand-in.** Change `tests/module/ticket/run/stand_in_worker.py` so that an `explainer` agent with no step left for its key answers the default object of the interface below and writes no file. A test can still give `steps["explain"]`.

**Tests.** The folder `tests/module/ticket/run/run/` holds 5 Python files, so the new test goes in `run/explanation/test_explanation.py`. Build it on `tests/module/ticket/run/helpers.py` (`a_ticket_run`, `a_ready_repository`, `a_task`, `TICKET`, `git`), imported by full path. The tests:

1. A complete run writes the three documents, and every link in them resolves.
2. The explainer is started once, after the reviewer.
3. The done check runs again after the documents: the event `Done check: verdict reused` or `Done check:` comes after the explanation event in `PROGRESS.md`.
4. The push line of the plan awaits the code review, and nothing is committed.
5. An explainer answer with a broken link twice stops the run with `SETicketExplanationLinkBroken`, and the push line is not written.

**Existing tests.** In `tests/module/ticket/run/exception/test_ticket_run_errors.py`, add `SETicketRunDoneFailed`. In `test_waves.py`, `test_routing.py`, `tool/first.py` and `tool/second.py`, change only what must now hold the explainer's run: an exact list of started agents, or a stand-in tool's answer to an `explainer` prompt.

Run the runs through `asyncio.run`, and use no mocks.

Interface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/run/run.py
class TicketRun(AsyncRunnable): the constructor TicketRun(root, ticket_id, console=None, adapter=None, load=None, limit=None, routing=None, logger=None), the constants and the attributes are unchanged
    async def initialize(self) -> None: as today, but routing.check_available also lists AgentKind.EXPLAINER
    async def run(self) -> None, after TicketReview(...).review() approves:
        - await TicketExplanation(root, ticket_id, &lt;own files>, console, TicketAgent(root, &lt;the adapter routed for AgentKind.EXPLAINER>)).explain()
        - then report = await DoneCheck(root, console).check(ticket_id)
        - When report.passed is False, it logs at ERROR and raises SETicketRunDoneFailed, and the push line is not written.
        - Otherwise PushApprovalGate(root, console).await_review(ticket_id), the DONE_LINE and ExitCode.SUCCESS, as today.
        - New raises of run(): SETicketExplanationLinkBroken, SETicketExplanationNoAnswer, SETicketRunDoneFailed.
Module: src/hscaffold/module/ticket/run/exception/ticket_run_errors.py
    class SETicketRunDoneFailed(SETicketRunError): "Raised when the done check after the explanation documents has not passed."; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE; built (message, action); sorted by name among the family after the base, and re-exported from hscaffold.module.ticket.run.exception in its sorted __all__.
Test stand-in: tests/module/ticket/run/stand_in_worker.py StandInWorkerAdapter: when the prompt's agent is "explainer" and no step is left for its key (the prompt's task, "explain"), it answers {"explain": "# Explanation of the ticket\n\nHow it works.\n", "implementation": "# Implementation of the ticket\n\nWhy it is built this way.\n"} (no link) and writes no file.
Used:
    - TicketExplanation (src/hscaffold/module/ticket/explanation/explanation.py): TicketExplanation(root, ticket_id, own_files, console=None, agent=None, diff=None, links=None, logger=None).explain() -> List[Path]; its prompt starts "Agent: explainer" / "Ticket: &lt;ID>" / "Task: explain"
    - DoneCheck(root, console).check(ticket_id) -> DoneReport, with passed and reused
    - SETicketExplanationLinkBroken and SETicketExplanationNoAnswer from hscaffold.module.ticket.explanation.exception

### <a id="k11"></a>K11: Parity tests of the review and verdict rows without their xfail marks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/review/test_done.py`
- `tests/e2e/parity/review/test_review.py`

**Done when:** `uv run pytest --collect-only tests/e2e/parity/review -q` runs; the four tests are no longer marked `xfail`, and the three other `xfail` tests keep their marks.

**Brief:**

Turn the parity tests of this ticket's rows from expected failures into plain tests, so that each one proves the engine's feature on a sample project ([REQ-T06-19](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), the [parity checklist](docs/technical/parity.md)).

Remove the `@pytest.mark.xfail(...)` decorator, and only it, from these four tests:

- In `tests/e2e/parity/review/test_done.py`: `TestDoneParity.test_a_passed_verdict_is_reused_while_the_code_is_unchanged` and `TestDoneParity.test_a_passed_verdict_is_void_once_the_code_it_judged_changes`.
- In `tests/e2e/parity/review/test_review.py`: `TestReviewParity.test_a_confirm_review_reads_only_what_the_fixes_changed` and `TestReviewParity.test_a_complete_run_writes_how_the_ticket_works_and_why`.

Keep their bodies, unless a body does not prove what its row says once the feature exists; then make the smallest change, and say why in the hand-off. These tests leave their marks, as `TICKET.md`'s assumptions say: `test_an_assertion_removed_to_pass_the_checks_is_reported`, `test_a_changed_image_folder_is_built_and_scanned` and `test_a_ticket_without_its_documents_is_not_committed` (T9.60).

The tests must pass on Windows, macOS and Linux. `tests/e2e/parity/check/test_repository.py` fails until `docs/technical/parity.md` moves the rows to `carried`, which another task does.

Interface (the tests and the code meet on it): No new module. The parity tests call these public interfaces as they stand once the ticket is built:
- DoneCheck(root, console).check(ticket_id, own_files=None) -> DoneReport (src/hscaffold/module/ticket/done/check/check.py). It reuses a passed verdict while the code is unchanged, and writes no evidence file again.
- VerdictFile(git_dir, ticket, root=None).read() -> VerdictRecord (src/hscaffold/module/ticket/verdict/verdict.py), whose passed is False once the code it judged changed.
- TicketRun(...).execute() through tests.module.ticket.run.helpers.a_ticket_run (src/hscaffold/module/ticket/run/run.py). It gives the confirm reviewer only the diff of the fixes, then writes EXPLAIN.md and IMPLEMENTATION.md in docs/tickets/&lt;ID>/.

### <a id="k12"></a>K12: VerdictRecord holds the fingerprint of the code it judged

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K15](#k15), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/verdict/record/record.py`
- `src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py`
- `src/hscaffold/model/module/ticket/verdict/record/exception/__init__.py`

**Done when:** `uv run pytest tests/model/module/ticket/verdict -n 2` and `uv run pytest tests/module/ticket/verdict -n 2 -k "not void and not fingerprint"` pass, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Add the fields `code`, `files` and `base_commit` to `VerdictRecord`, with their validators and exceptions, exactly as the interface says. A passed verdict is then bound to the code it judged, so that it can be reused while that code is unchanged and voided once it changes ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)).

Follow the Pydantic models, Exceptions and Messages sections of `AGENT.md`:

- One `validate_<field>` per field, in `mode="before"`, with no `@classmethod`.
- `None` becomes the default.
- A `Field(description=...)` on each field.
- The new `ClassVar` patterns go under `Attributes:`.
- The exceptions are sorted by name after the base and re-exported in a sorted `__all__`.
- The model never logs.

A record written before this ticket, with none of the keys, still validates.

Interface (the tests and the code meet on it): Module: src/hscaffold/model/module/ticket/verdict/record/record.py

class VerdictRecord(BaseModel)
    model_config unchanged: extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True
    TICKET_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"  (existing)
    CODE_PATTERN: ClassVar[str] = r"^[0-9a-f]{64}$"
    COMMIT_PATTERN: ClassVar[str] = r"^[0-9a-f]{40}([0-9a-f]{24})?$"
    ticket: str  (existing, unchanged)
    passed: bool  (existing, unchanged)
    checks: List[VerdictCheck]  (existing, unchanged)
    code: Optional[str] = Field(default=None, description=...)  key "code": the SHA-256 hexadecimal fingerprint of the code files the verdict judged, None when none was taken
    files: List[str] = Field(default=[], description=...)  key "files": the relative POSIX paths the fingerprint covers, in the order given (a path ending in "/" is a folder)
    base_commit: Optional[str] = Field(default=None, description=...)  key "base-commit": the commit the checked tree started at

    @field_validator("code", mode="before") def validate_code(cls, value: Optional[JsonValue]) -> Optional[str]: None stays None; a str is stripped and must match CODE_PATTERN; anything else raises SEVerdictRecordInvalidCode
    @field_validator("files", mode="before") def validate_files(cls, value: Optional[JsonValue]) -> List[str]: None becomes []; a list of non-empty str, each stripped, holding no backslash, not starting with "/" and with no ".." segment; anything else raises SEVerdictRecordInvalidFiles
    @field_validator("base_commit", mode="before") def validate_base_commit(cls, value: Optional[JsonValue]) -> Optional[str]: None stays None; a str is stripped and must match COMMIT_PATTERN; anything else raises SEVerdictRecordInvalidBaseCommit
    validate_ticket, validate_passed, validate_checks, validate_passed_and_checks and the property failing: unchanged

Exceptions: src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py adds, after its base SEInvalidVerdictRecordException(SEInvalidModelException) and sorted by name with the existing ones:
    class SEVerdictRecordInvalidBaseCommit(SEInvalidVerdictRecordException)
    class SEVerdictRecordInvalidCode(SEInvalidVerdictRecordException)
    class SEVerdictRecordInvalidFiles(SEInvalidVerdictRecordException)
each built (message, action), for example SEVerdictRecordInvalidCode(f"Invalid code: {value!r}.", "Must be 64 lowercase hexadecimal characters."), and re-exported from hscaffold.model.module.ticket.verdict.record.exception in its sorted __all__.

### <a id="k13"></a>K13: DoneReport tells a reused verdict

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K24](#k24), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/done/report/report.py`
- `src/hscaffold/model/module/ticket/done/report/exception/done_report_exceptions.py`
- `src/hscaffold/model/module/ticket/done/report/exception/__init__.py`

**Done when:** `uv run pytest tests/model/module/ticket/done -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Add the field `reused` to `DoneReport`, with `validate_reused` and `SEDoneReportInvalidReused`, as the interface says. The done check sets it when it reuses the verdict of the last passing run, the code being unchanged ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)).

Follow the Pydantic models and Exceptions sections of `AGENT.md`: a `Field(description=...)`, a validator in `mode="before"` that rejects an `int` as a boolean, `None` turned into the default, the exception sorted and re-exported, and no logging.

Interface (the tests and the code meet on it): Module: src/hscaffold/model/module/ticket/done/report/report.py

class DoneReport(BaseModel)
    model_config unchanged (extra="forbid", frozen=True, validate_default=True, kebab-case aliases)
    ticket: str; base: Optional[str] = None; changed: List[str] = []; verdicts: List[DoneVerdict]  (existing, unchanged)
    reused: bool = Field(default=False, description="Whether the verdict of the last passing run was reused, the code being unchanged.")  key "reused"
    @field_validator("reused", mode="before") def validate_reused(cls, value: Optional[JsonValue]) -> bool: None becomes False; a bool is kept; anything else, an int included, raises SEDoneReportInvalidReused
    every existing validator and property (passed, failed...) unchanged

Exceptions: src/hscaffold/model/module/ticket/done/report/exception/done_report_exceptions.py adds class SEDoneReportInvalidReused(SEInvalidDoneReportException), sorted by name after the base, built (message, action) like the others (f"Invalid reused: {value!r}.", "Must be a boolean."), re-exported from hscaffold.model.module.ticket.done.report.exception in its sorted __all__.

### <a id="k14"></a>K14: The ExplanationAnswer model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K20](#k20), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/explanation/__init__.py`
- `src/hscaffold/model/module/ticket/explanation/answer/__init__.py`
- `src/hscaffold/model/module/ticket/explanation/answer/answer.py`
- `src/hscaffold/model/module/ticket/explanation/answer/exception/__init__.py`
- `src/hscaffold/model/module/ticket/explanation/answer/exception/explanation_answer_exceptions.py`

**Done when:** `uv run pytest tests/model/module/ticket/explanation -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Create the `ExplanationAnswer` model and its exceptions, as the interface says. It is the structured answer of the `explainer` agent: the Markdown of `EXPLAIN.md` and of `IMPLEMENTATION.md`, which the engine writes once the review approves ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-14](docs/harness/rules/tkt-14.md)).

Model it on `src/hscaffold/model/module/ticket/review/answer/answer.py` and its exception package, following the Pydantic models, Exceptions, Docstrings and Imports sections of `AGENT.md`:

- Only `hscaffold.model` and `hscaffold.core.exception` are imported.
- The model never logs.
- Google docstrings, with `Attributes:` listing `model_config` and both fields.
- `from __future__ import annotations` first, and each import group under its comment.

Interface (the tests and the code meet on it): Modules:
- src/hscaffold/model/module/ticket/explanation/__init__.py (empty)
- src/hscaffold/model/module/ticket/explanation/answer/__init__.py (empty)
- src/hscaffold/model/module/ticket/explanation/answer/answer.py
- src/hscaffold/model/module/ticket/explanation/answer/exception/__init__.py
- src/hscaffold/model/module/ticket/explanation/answer/exception/explanation_answer_exceptions.py

class ExplanationAnswer(BaseModel)
    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)
    explain: str = Field(description="The Markdown of EXPLAIN.md: how the ticket works, file by file.")  required, key "explain"
    implementation: str = Field(description="The Markdown of IMPLEMENTATION.md: each choice against its alternatives.")  required, key "implementation"
    @field_validator("explain", mode="before") def validate_explain(cls, value: JsonValue) -> str: a str, stripped, non-empty; anything else, None included, raises SEExplanationAnswerInvalidExplain
    @field_validator("implementation", mode="before") def validate_implementation(cls, value: JsonValue) -> str: same rule, raises SEExplanationAnswerInvalidImplementation

Exceptions, in explanation_answer_exceptions.py, the base first then sorted by name, each built (message, action) such as (f"Invalid explain: {value!r}.", "Must be a non-empty string."):
    class SEInvalidExplanationAnswerException(SEInvalidModelException)   (SEInvalidModelException from hscaffold.core.exception)
    class SEExplanationAnswerInvalidExplain(SEInvalidExplanationAnswerException)
    class SEExplanationAnswerInvalidImplementation(SEInvalidExplanationAnswerException)
exception/__init__.py re-exports the three in a sorted __all__; callers import them from hscaffold.model.module.ticket.explanation.answer.exception.

### <a id="k16"></a>K16: The documents link check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K20](#k20), [K17](#k17), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/done/check/link/__init__.py`
- `src/hscaffold/module/ticket/done/check/link/link.py`

**Done when:** `uv run pytest tests/module/ticket/done/check/link -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Create `DocumentLinkCheck`, as the interface says. It checks that every link of a ticket's `REVIEW.md`, `EXPLAIN.md` and `IMPLEMENTATION.md` resolves, files and `#L` lines included. It gives the done check its `documents` verdict, and the explanation step uses it before it writes the documents ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [TKT-14](docs/harness/rules/tkt-14.md)).

The link pattern is a `ClassVar` (no module-level constant). Follow `AGENT.md`:

- One class, its two banners and Google docstrings on every method.
- The logger last.
- `DEBUG` for decisions and `WARNING` for a document it cannot read.
- `encoding="utf-8"`.
- Paths through `pathlib`, so that it behaves the same on Windows, macOS and Linux.
- `match`/`case` where it branches on an enum.
- It returns models, never a dictionary.

Interface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/done/check/link/link.py (with an empty src/hscaffold/module/ticket/done/check/link/__init__.py)
class DocumentLinkCheck:
    NAME: ClassVar[str] = "documents"
    DOCUMENTS: ClassVar[Tuple[str, ...]] = ("REVIEW.md", "EXPLAIN.md", "IMPLEMENTATION.md")
    root (Path), logger (Logger)
    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
    def broken(self, text: str, document: Path) -> List[DoneFailure]: one DoneFailure per Markdown link or image [label](target) of text whose target does not resolve, in order of appearance. Each failure has file = document relative to root as POSIX, line = the line in text (from 1) and message = f"The link {target} does not resolve.". Rules:
        - A target with a scheme (http:, https:, mailto:...) and a target that is only "#anchor" are not checked.
        - Surrounding "&lt;...>" and a "title" are removed.
        - The target resolves relative to document.parent; its file or folder must exist and stay inside root.
        - A fragment #L&lt;n> or #L&lt;n>-L&lt;m> also needs the file to hold at least that many lines; other fragments are not checked.
        - document need not exist.
    def verdict(self, folder: Path) -> Optional[DoneVerdict]: None when none of DOCUMENTS exists in folder. Otherwise DoneVerdict(name=NAME, status=DoneStatus.PASSED, exit_code=0) when every link of the existing documents resolves, or DoneVerdict(name=NAME, status=DoneStatus.FAILED, exit_code=1, failures=&lt;the broken links of every existing document, in DOCUMENTS order>); evidence is None. The documents are read with encoding="utf-8", and a document that cannot be read as UTF-8 is one failure on that file.
Models used: DoneVerdict (hscaffold.model.module.ticket.done.verdict.verdict), DoneFailure (hscaffold.model.module.ticket.done.failure.failure: file, line, message), DoneStatus (hscaffold.model.module.ticket.done.enums).

### <a id="k18"></a>K18: The review diff takes snapshots and gives the diff since a tree

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K07](#k07) | [K19](#k19), [K20](#k20), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/review/diff/diff.py`

**Done when:** `uv run pytest tests/module/ticket/review/diff -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Add `snapshot()` and `since()` to `ReviewDiff`, as the interface says. They let a confirm review read only what changed since the tree the last review saw ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-12](docs/harness/rules/tkt-12.md), [NFR-REL](docs/specs/05-non-functional/reliability-and-repeatability.md)).

- The snapshot is built in a temporary index file, passed through the `environment` argument of `GitProcess.call`. That file lives below the Git directory, never in `/tmp` (TKT-27), and is removed in a `finally`, so that a failed run leaves nothing behind (NFR-REL-08).
- The real index, the working tree, `HEAD` and the refs never change: update the class's `Notes:`.
- Leave out the own paths that neither exist nor are tracked, so that `git add` gets no unmatched pathspec.
- Follow `AGENT.md`: async methods after the sync ones, an `ERROR` log before a `raise`, a `WARNING` on the fallback of `since()`, and `type(error).__name__` rather than a message that could quote content.

Interface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/review/diff/diff.py
class ReviewDiff:
    NO_CHANGE: ClassVar[str] = "No change."  (existing)
    INDEX_FOLDER: ClassVar[str] = "hscaffold"
    INDEX_PREFIX: ClassVar[str] = ".review-index."
    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None: unchanged
    def fingerprint(self, text: str) -> str: unchanged
    async def text(self, own_files: Sequence[str]) -> str: unchanged
    async def snapshot(self, own_files: Sequence[str]) -> str: the Git tree ID (hexadecimal) of HEAD with the own files as they are now in the working tree, new untracked ones included and deleted ones removed.
        - It is built in a temporary index file: GIT_INDEX_FILE is set, through GitProcess's environment argument, to an absolute path made with tempfile.mkstemp in &lt;git dir>/INDEX_FOLDER/ with prefix INDEX_PREFIX.
        - The steps are read-tree HEAD (an empty index when HEAD has no commit), add -A -- &lt;the own paths that exist or are tracked>, then write-tree.
        - The temporary index is removed whatever happens; the real index, the working tree, HEAD and the refs never change.
        - The same content gives the same ID.
        - Raises SEGitError when Git fails.
    async def since(self, tree: str, own_files: Sequence[str]) -> str: the diff from tree to snapshot(own_files), limited to the own files (git diff &lt;tree> &lt;new tree> -- &lt;own files>), or NO_CHANGE when it is empty. When Git does not know tree as a tree object, it logs a WARNING and returns text(own_files).

### <a id="k15"></a>K15: The code fingerprint, the voided verdict and the record builder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K12](#k12) | [K17](#k17), [K22](#k22), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/verdict/fingerprint/__init__.py`
- `src/hscaffold/module/ticket/verdict/fingerprint/fingerprint.py`
- `src/hscaffold/module/ticket/verdict/verdict.py`
- `src/hscaffold/module/ticket/verdict/record/record.py`

**Done when:** `uv run pytest tests/module/ticket/verdict -n 2`, `uv run pytest tests/model/module/ticket/verdict -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Build the verdict package's part of the reuse and of the voided verdict, as the interface says. `CodeFingerprint` hashes the exact bytes of the code files. `VerdictFile.read()` voids a passed verdict once one byte of the code it judged changes, without rewriting the file. `VerdictRecordBuilder` gains `check()`, `verdict()` and the fingerprint arguments of `build()` ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), [NFR-REL](docs/specs/05-non-functional/reliability-and-repeatability.md)).

Follow `AGENT.md`:

- One class per file, with the two banners, sync methods before async ones in each.
- The logger last and stored by the class itself.
- Lazy log arguments, an `ERROR` log before each `raise`.
- `encoding="utf-8"` where text is read.
- No content of a verdict or of a file is ever logged, only paths and counts.
- Constants as `ClassVar` with `Attributes:`.

The digest must be the same on Windows, macOS and Linux: sort the relative POSIX paths and read the bytes.

Interface (the tests and the code meet on it): Module A: src/hscaffold/module/ticket/verdict/fingerprint/fingerprint.py (with an empty src/hscaffold/module/ticket/verdict/fingerprint/__init__.py)
class CodeFingerprint:
    ABSENT: ClassVar[str] = "absent"
    root (Path), logger (Logger)
    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None
    def files(self, paths: Sequence[str]) -> List[str]: each path is relative POSIX to root; a path ending in "/" is expanded to every file below it, recursively, as relative POSIX paths; the others are kept as given; each once; the result is sorted.
    def digest(self, paths: Sequence[str]) -> str: the hexadecimal SHA-256 over, for each file of files(paths) in order, its relative POSIX path, then its exact bytes (read_bytes, no newline conversion) or ABSENT when it does not exist. The same files and bytes always give the same digest on Windows, macOS and Linux; one changed byte, an added file or a removed file changes it. Raises nothing for a missing file and never writes a file.

Module B: src/hscaffold/module/ticket/verdict/verdict.py
class VerdictFile:  (FILE_NAME, FOLDER, PAGE_SIZE_ITEMS, TEMPORARY_PREFIX, TEMPORARY_SUFFIX unchanged)
    def __init__(self, git_dir: Path, ticket: str, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None: root (attribute self.root) is the checkout the code files are read from, git_dir.parent when None
    path (property), exists(), write(record) -> Path, page(), pages(), blockers(): unchanged
    def changed(self, record: VerdictRecord) -> bool: True when record.code is not None and CodeFingerprint(self.root).digest(record.files) != record.code
    def read(self) -> VerdictRecord: as today (raises SEVerdictFileMissing, SEVerdictFileUnreadable); when the record has passed and changed(record) is True, it returns the record with passed=False, logged at INFO as a void verdict, and the file on disk is not rewritten

Module C: src/hscaffold/module/ticket/verdict/record/record.py
class VerdictRecordBuilder:
    def __init__(self, logger: Optional[Logger] = None) -> None
    def status_of(self, verdict: DoneVerdict) -> CheckStatus: unchanged
    def check(self, verdict: DoneVerdict, command: Sequence[str], output: Optional[str]) -> VerdictCheck: one check with the verdict's name, list(command), exit_code, status_of(verdict), output, reason and failures
    def verdict(self, check: VerdictCheck) -> DoneVerdict: back to a verdict: CheckStatus.PASSED -> DoneStatus.PASSED, SKIPPED -> NOT_APPLICABLE, FAILED and TIMED_OUT -> FAILED; name, exit_code, reason and failures kept; evidence None
    def build(self, report: DoneReport, commands: Mapping[str, Sequence[str]], outputs: Mapping[str, str], code: Optional[str] = None, files: Optional[Sequence[str]] = None, base_commit: Optional[str] = None) -> VerdictRecord: one check per verdict, in order, through check(); passed=report.passed; code, files (list, [] when None) and base_commit copied to the record

Models used: VerdictRecord (src/hscaffold/model/module/ticket/verdict/record/record.py) with the new fields code: Optional[str] (64 lowercase hex), files: List[str] and base_commit: Optional[str] (key "base-commit", 40 or 64 lowercase hex); VerdictCheck, CheckStatus, DoneVerdict, DoneStatus and DoneReport as they are.

### <a id="k19"></a>K19: Confirm reviews read only the diff of the fixes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K08](#k08), [K18](#k18) | [K21](#k21), [K22](#k22), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/review/review.py`

**Done when:** `uv run pytest tests/module/ticket/review -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Change `TicketReview.review()` so that each confirm review, after a fix round or on a re-run after a stop, reads only the diff since the tree the review before it saw, and records that tree in `ReviewRecord.tree`, as the interface says ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [REQ-T06-17](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-12](docs/harness/rules/tkt-12.md)).

The full review still reads the whole diff of the own files. Fix rounds, follow-ups, `REVIEW.md`, events and the stop with `SETicketReviewBlocked` are unchanged, and so are the lenses run at once through `ReviewPanel` (NFR-PERF-07). The reviewer keeps its read-only tools (NFR-SEC-06).

Update the docstrings of `_ask` and `review` and the class's `Notes:`. The existing tests of `tests/module/ticket/review` must still pass unchanged.

Interface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/review/review.py
class TicketReview(TicketFlow): the constants FIX_ROUNDS_MAX = 2, FULL_EVENT, CONFIRM_EVENT, APPROVED_EVENT and STOPPED_EVENT and the constructor TicketReview(root: Path, ticket_id: str, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console: Optional[TerminalConsole] = None, agent: Optional[ReviewAgent] = None, diff: Optional[ReviewDiff] = None, lenses: Optional[ReviewLensChoice] = None, logger: Optional[Logger] = None) are unchanged
    async def review(self) -> ReviewRecord: the same raises as today.
        - The full review reads ReviewDiff.text(own_files).
        - Each confirm review reads ReviewDiff.since(&lt;the tree the review before it saw>, own_files): after a fix round, the tree of the review just before. On a run whose saved record holds blocking findings, it is the saved record's tree, or the whole text(own_files) when that tree is None.
        - Each review takes ReviewDiff.snapshot(own_files) of what it saw, and ReviewRecord.tree holds that Git tree ID (the field keeps its name and its type, Optional[str]).
        - Modes, fix rounds, follow-ups, REVIEW.md, the events of PROGRESS.md and SETicketReviewBlocked are unchanged.
    async def _ask(self, mode: ReviewMode, findings: List[ReviewFinding], progress: TicketProgressFile, lenses: List[ReviewLens], since: Optional[str]) -> Tuple[ReviewAnswer, str]: private; gives the merged answer and the tree ID the review saw
Used: ReviewDiff (src/hscaffold/module/ticket/review/diff/diff.py): text(own_files: Sequence[str]) -> str, snapshot(own_files: Sequence[str]) -> str, since(tree: str, own_files: Sequence[str]) -> str, NO_CHANGE; ReviewAgent.review(config, ticket_id, mode, diff, assumptions, findings) -> ReviewAnswer and for_lens(lens) -> ReviewAgent as today.

### <a id="k20"></a>K20: The explanation documents of a ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K09](#k09), [K14](#k14), [K16](#k16), [K18](#k18) | [K21](#k21), [K22](#k22), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/explanation/__init__.py`
- `src/hscaffold/module/ticket/explanation/explanation.py`
- `src/hscaffold/module/ticket/explanation/exception/__init__.py`
- `src/hscaffold/module/ticket/explanation/exception/ticket_explanation_errors.py`
- `src/hscaffold/conf/templates/ticket/explanation/explain.md`

**Done when:** `uv run pytest tests/module/ticket/explanation -n 2`, `uv run pytest tests/model/module/ticket/explanation -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Create `TicketExplanation`, its error family and its prompt template, as the interface says. Once the review approves, the `explainer` agent answers with the Markdown of `EXPLAIN.md` (how it works, file by file and line by line) and `IMPLEMENTATION.md` (each choice against its alternatives). The engine checks that every link resolves, then writes both documents in the ticket's folder ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-14](docs/harness/rules/tkt-14.md), [NFR-SEC](docs/specs/05-non-functional/security.md)).

- Ask through `TicketAgent.ask`, which gives the agent read-only tools, as `ReviewAgent` does in `src/hscaffold/module/ticket/review/agent/agent.py`. Model the retry loop and the template filling on that class.
- Write the template in the plain British English of the review templates, with the placeholders of the interface and its first three lines exactly as given. The stand-in tool of the tests reads `Agent:` and `Task:` from them.
- Model the error family on `src/hscaffold/module/ticket/review/exception/ticket_review_errors.py`.
- Follow `AGENT.md`: one class per file, the banners, the logger last, an `ERROR` log before each `raise`, messages through the `exception-and-log-messages` skill, and the documents written with `encoding="utf-8"`. Never log the prompt, the answer or a document.

Interface (the tests and the code meet on it): Modules:
- src/hscaffold/module/ticket/explanation/__init__.py (empty)
- src/hscaffold/module/ticket/explanation/explanation.py
- src/hscaffold/module/ticket/explanation/exception/__init__.py
- src/hscaffold/module/ticket/explanation/exception/ticket_explanation_errors.py
- the template src/hscaffold/conf/templates/ticket/explanation/explain.md. Its first three lines are "Agent: explainer", "Ticket: {{ticket}}" and "Task: explain". Its placeholders are {{ticket}}, {{ticket-file}}, {{review-file}}, {{diff}} and {{broken}}. It asks for one JSON object {"explain": "&lt;Markdown of EXPLAIN.md>", "implementation": "&lt;Markdown of IMPLEMENTATION.md>"}, says that the tools are read-only and that every file and line is a relative link that resolves.

class TicketExplanation(TicketFlow):
    TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("ticket", "explanation")
    TEMPLATE_FILE: ClassVar[str] = "explain.md"
    EXPLAIN_FILE: ClassVar[str] = "EXPLAIN.md"
    IMPLEMENTATION_FILE: ClassVar[str] = "IMPLEMENTATION.md"
    ATTEMPTS_MAX: ClassVar[int] = 2
    NONE: ClassVar[str] = "None."
    EVENT: ClassVar[str] = "Explanation: EXPLAIN.md and IMPLEMENTATION.md written"
    attributes: ticket (str), own_files (List[str]), agent (TicketAgent), diff (ReviewDiff), links (DocumentLinkCheck), logger (Logger)
    def __init__(self, root: Path, ticket_id: str, own_files: List[str], console: Optional[TerminalConsole] = None, agent: Optional[TicketAgent] = None, diff: Optional[ReviewDiff] = None, links: Optional[DocumentLinkCheck] = None, logger: Optional[Logger] = None) -> None: the defaults are TicketAgent(root), ReviewDiff(root) and DocumentLinkCheck(root)
    async def explain(self) -> List[Path]:
        - Asks TicketAgent.ask(config, AgentKind.EXPLAINER, &lt;ID>, AppConfigFile().templates(*TEMPLATE_OWNER) / TEMPLATE_FILE, values, ExplanationAnswer).
        - values: ticket=&lt;ID>, ticket-file=docs/tickets/&lt;ID>/TICKET.md, review-file=docs/tickets/&lt;ID>/REVIEW.md, diff=ReviewDiff.text(own_files), and broken = NONE on the first attempt, then one "- &lt;file>:&lt;line> &lt;message>" line per broken link of the attempt before.
        - Checks both texts with links.broken(text, &lt;ticket folder>/EXPLAIN_FILE or IMPLEMENTATION_FILE) before writing anything.
        - Writes EXPLAIN.md and IMPLEMENTATION.md in the ticket's folder as UTF-8, each ending with one newline, adds EVENT to PROGRESS.md (TicketProgressFile.add_event) and returns [&lt;EXPLAIN.md path>, &lt;IMPLEMENTATION.md path>].
        - An attempt whose answer is refused (SETicketAgentAnswerInvalid) or whose links do not resolve is asked again, up to ATTEMPTS_MAX.
        - Raises SETicketIdInvalid, SETicketConfigRefused and SETicketModuleOff (TicketFlow), and SETicketToolMissing. It raises SETicketExplanationNoAnswer when no attempt gives a valid answer, and SETicketExplanationLinkBroken when links still do not resolve after ATTEMPTS_MAX; in both cases no document is written.
        - It never logs the prompt, the answer or a document's text.
Exceptions in ticket_explanation_errors.py, the base first then sorted by name; each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE and is built (message, action):
    class SETicketExplanationError(SETicketError)   (SETicketError from hscaffold.module.ticket.exception)
    class SETicketExplanationLinkBroken(SETicketExplanationError)
    class SETicketExplanationNoAnswer(SETicketExplanationError)
exception/__init__.py re-exports the three in a sorted __all__.
Used:
    - ExplanationAnswer (src/hscaffold/model/module/ticket/explanation/answer/answer.py): explain: str, implementation: str
    - DocumentLinkCheck (src/hscaffold/module/ticket/done/check/link/link.py): broken(text: str, document: Path) -> List[DoneFailure]
    - ReviewDiff.text(own_files) -> str (src/hscaffold/module/ticket/review/diff/diff.py)
    - TicketAgent (src/hscaffold/module/ticket/agent/agent.py): ask(config, kind, ticket_id, template, values, answer) -> AnswerT

### <a id="k24"></a>K24: READMEs of the ticket models and the models folder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K12](#k12), [K13](#k13), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/README.md`
- `src/hscaffold/model/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model` print nothing.

**Brief:**

Update the READMEs of the changed ticket models (TKT-29, using the `readme` skill in `.claude/skills/readme/`).

**`src/hscaffold/model/module/ticket/README.md`** describes:

- the new fields of `VerdictRecord` (`code`, `files`, `base-commit`), which bind a passed verdict to the code it judged;
- `DoneReport.reused`;
- the new `ExplanationAnswer`, the explainer's answer with the Markdown of `EXPLAIN.md` and `IMPLEMENTATION.md`;
- their exceptions.

Keep its tables, prose and Mermaid diagram in the existing shape. Base the text on [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md) and [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), and on the models as built.

**`src/hscaffold/model/README.md`**: add or update only the rows that list the ticket models.

Draw no graph and change no `.graphify/` folder. Write plain British English with no em dash.

### <a id="k17"></a>K17: The done check reuses a passed verdict while the code is unchanged

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K13](#k13), [K15](#k15), [K16](#k16) | [K21](#k21), [K22](#k22), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/done/check/check.py`

**Done when:** `uv run pytest tests/module/ticket/done -n 2`, `uv run pytest tests/module/ticket/verdict -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Change `DoneCheck.check` so that it reuses the verdict of the last passing run while the code is unchanged, and then checks only the documents. One changed byte, a moved development branch or a failed last run runs every check again ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), [TKT-6](docs/harness/rules/tkt-6.md), [NFR-REL](docs/specs/05-non-functional/reliability-and-repeatability.md), [NFR-PERF](docs/specs/05-non-functional/performance.md)).

Also add `code_files()`, and a reuse line in `show()`. Keep every existing behaviour:

- The merge verdict comes first.
- A failing check raises nothing.
- The tree is removed whatever happens.
- The main checkout never moves.
- The heavy slots stay as they are.

Add the new steps as private helpers under the Internal banner, with the async ones after the sync ones. Keep the class's `Notes:` up to date, and log the reuse decision at `DEBUG` and the reuse at `INFO`. The existing tests of `tests/module/ticket/done` must still pass unchanged, so a run with none of the three documents adds no `documents` verdict.

Interface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/done/check/check.py
class DoneCheck(TicketFlow): the existing constants (EVIDENCE_FOLDER, MERGE_CHECK, EVENT, SLOT_FOLDER) and the constructor DoneCheck(root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) are unchanged
    REUSED_EVENT: ClassVar[str] = "Done check: verdict reused, {passed} passed, {failed} failed, {skipped} not applicable"
    def own_files(self, ticket_id: str) -> List[str]: unchanged
    def code_files(self, ticket_id: str, own_files: Sequence[str]) -> List[str]: the own files that are neither the ticket's folder (docs/tickets/&lt;ID>/) nor below it, in order
    def show(self, report: DoneReport) -> None: as today, plus one line saying that the verdict was reused when report.reused
    async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None) -> DoneReport: the same raises as today, in this order:
        - Build the tree.
        - When the tree has no conflict, take the fingerprint CodeFingerprint(root).digest(code_files) and the last record VerdictFile(&lt;common Git dir>, ID).read(); a missing or unreadable file means there is no previous verdict, logged at WARNING when unreadable.
        - The verdict is reused when that record has passed (read() already voids it when the code changed), its code equals the fingerprint, its files equal the code files and its base_commit equals tree.start_commit.
        - Reused: no gate runs and no evidence file of a check is written again. report.verdicts is VerdictRecordBuilder().verdict(check) for each previous check but the one named DocumentLinkCheck.NAME, then the verdict DocumentLinkCheck(root).verdict(&lt;ticket folder>) when it is not None; report.reused is True. The record written keeps every previous check unchanged (command, exit code, output) but the documents one, which is replaced, with the same code, files and base_commit, and passed=report.passed. The event is REUSED_EVENT.
        - Not reused: every check runs as today, then the documents verdict is appended when it is not None. The record is built with code=&lt;fingerprint>, files=&lt;code files> and base_commit=tree.start_commit. The event is EVENT.
        - The tree is removed whatever happens.
Used:
    - CodeFingerprint (src/hscaffold/module/ticket/verdict/fingerprint/fingerprint.py): digest(paths: Sequence[str]) -> str
    - VerdictFile(git_dir, ticket, root=None) (src/hscaffold/module/ticket/verdict/verdict.py): read() -> VerdictRecord, write(record) -> Path
    - VerdictRecordBuilder (src/hscaffold/module/ticket/verdict/record/record.py): check(verdict, command, output) -> VerdictCheck, verdict(check) -> DoneVerdict, build(report, commands, outputs, code=None, files=None, base_commit=None) -> VerdictRecord
    - DocumentLinkCheck (src/hscaffold/module/ticket/done/check/link/link.py): NAME == "documents", verdict(folder) -> Optional[DoneVerdict]
    - DoneReport.reused: bool (default False)
    - VerdictRecord.code: Optional[str], VerdictRecord.files: List[str], VerdictRecord.base_commit: Optional[str]

### <a id="k21"></a>K21: The run writes the explanation documents and runs the done check again

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K10](#k10), [K17](#k17), [K19](#k19), [K20](#k20) | [K22](#k22), [K23](#k23) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/run.py`
- `src/hscaffold/module/ticket/run/exception/ticket_run_errors.py`
- `src/hscaffold/module/ticket/run/exception/__init__.py`
- `tests/command/ticket/helpers.py`
- `tests/command/ticket/test_run.py`
- `tests/e2e/parity/run/test_fix.py`
- `tests/e2e/parity/run/test_wave.py`
- `tests/module/ticket/group/run/test_assignee.py`
- `tests/module/ticket/group/run/test_run.py`
- `tests/module/ticket/review/fix/test_fix.py`
- `tests/module/ticket/review/fix/test_routing.py`
- `tests/e2e/parity/start/test_rule.py`

**Done when:** `uv run pytest tests/module/ticket/run -n 2`, `uv run pytest tests/e2e/parity/review tests/e2e/parity/run -n 2` (but `tests/e2e/parity/check`, which waits for the parity page) and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Wire the explanation step into `TicketRun.run()` and add `SETicketRunDoneFailed`, as the interface says. Once the review approves, the explainer writes `EXPLAIN.md` and `IMPLEMENTATION.md`, the done check runs again (it reuses the verdict while the code is unchanged and checks only the documents), and only then does the run write the push line awaiting the code review ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-14](docs/harness/rules/tkt-14.md), [TKT-6](docs/harness/rules/tkt-6.md)).

- Route the explainer with `_routed(AgentKind.EXPLAINER, self.adapter)`, as the reviewer is routed, and list `AgentKind.EXPLAINER` in `check_available`.
- The run still commits and pushes nothing.
- Update the `Raises:` of `run()` and the class's `Notes:`.
- Follow `AGENT.md`'s Exceptions section for the new error: sorted in its family, and re-exported in the sorted `__all__`.
- K21 now owns `tests/e2e/parity/start/test_rule.py` too. T9.57, which runs at the same time, removes `xfail` marks further down this file, so touch only the lines of the one test named here: in `test_tickets_with_their_own_files_run_at_once`, write `a_config()` (no language) to `harness.yaml` and commit it before the group run, as in the other group-run tests, so that the done check after the explanation can pass. Change nothing else in that file.

Interface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/run/run.py
class TicketRun(AsyncRunnable): the constructor TicketRun(root, ticket_id, console=None, adapter=None, load=None, limit=None, routing=None, logger=None), the constants and the attributes are unchanged
    async def initialize(self) -> None: as today, but routing.check_available also lists AgentKind.EXPLAINER
    async def run(self) -> None, after TicketReview(...).review() approves:
        - await TicketExplanation(root, ticket_id, &lt;own files>, console, TicketAgent(root, &lt;the adapter routed for AgentKind.EXPLAINER>)).explain()
        - then report = await DoneCheck(root, console).check(ticket_id)
        - When report.passed is False, it logs at ERROR and raises SETicketRunDoneFailed, and the push line is not written.
        - Otherwise PushApprovalGate(root, console).await_review(ticket_id), the DONE_LINE and ExitCode.SUCCESS, as today.
        - New raises of run(): SETicketExplanationLinkBroken, SETicketExplanationNoAnswer, SETicketRunDoneFailed.
Module: src/hscaffold/module/ticket/run/exception/ticket_run_errors.py
    class SETicketRunDoneFailed(SETicketRunError): "Raised when the done check after the explanation documents has not passed."; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE; built (message, action); sorted by name among the family after the base, and re-exported from hscaffold.module.ticket.run.exception in its sorted __all__.
Test stand-in: tests/module/ticket/run/stand_in_worker.py StandInWorkerAdapter: when the prompt's agent is "explainer" and no step is left for its key (the prompt's task, "explain"), it answers {"explain": "# Explanation of the ticket\n\nHow it works.\n", "implementation": "# Implementation of the ticket\n\nWhy it is built this way.\n"} (no link) and writes no file.
Used:
    - TicketExplanation (src/hscaffold/module/ticket/explanation/explanation.py): TicketExplanation(root, ticket_id, own_files, console=None, agent=None, diff=None, links=None, logger=None).explain() -> List[Path]; its prompt starts "Agent: explainer" / "Ticket: &lt;ID>" / "Task: explain"
    - DoneCheck(root, console).check(ticket_id) -> DoneReport, with passed and reused
    - SETicketExplanationLinkBroken and SETicketExplanationNoAnswer from hscaffold.module.ticket.explanation.exception

### <a id="k22"></a>K22: The review and verdict rows of the parity checklist read carried

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K11](#k11), [K15](#k15), [K17](#k17), [K19](#k19), [K20](#k20), [K21](#k21) | none |

**Files** (only this task may change them in its wave):

- `docs/technical/parity.md`

**Done when:** `uv run pytest tests/e2e/parity -n 2` passes, `tests/e2e/parity/check/test_repository.py` included.

**Brief:**

Move this ticket's rows of the parity checklist from `failing` to `carried` ([REQ-T06-19](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)).

In `docs/technical/parity.md`, set the State to `carried` and the Engine feature to the class that proves each row, keeping the Test file and Test columns as they are:

| Row | Engine feature |
| --- | --- |
| `TKT-6` | `hscaffold.module.ticket.done.check.check.DoneCheck` |
| `.claude/scripts/tickets/checks.py` | `hscaffold.module.ticket.done.check.check.DoneCheck` |
| `.claude/scripts/verification/verification.py` | `hscaffold.module.ticket.verdict.verdict.VerdictFile` |
| `TKT-12` | `hscaffold.module.ticket.review.review.TicketReview` |
| `TKT-14` | `hscaffold.module.ticket.explanation.explanation.TicketExplanation` |

Remove those five bullets from "The rows that fail today". Change no other row, and follow the page's existing format: one row per line, plain British English, no em dash.

### <a id="k23"></a>K23: READMEs of the ticket module and the folders above it

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19), [K20](#k20), [K21](#k21) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`
- `src/hscaffold/module/README.md`
- `src/hscaffold/conf/README.md`
- `src/hscaffold/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold` print nothing.

**Brief:**

Update the READMEs that describe the changed ticket module (TKT-29, using the `readme` skill in `.claude/skills/readme/`).

**`src/hscaffold/module/ticket/README.md`** gets prose on how it works and its Mermaid diagram for:

- the reuse of a passed verdict while the code is unchanged, with only the documents checked, and the verdict voided once one byte of the code changes (`CodeFingerprint`, `VerdictFile`, `DoneCheck`, `DocumentLinkCheck`);
- the confirm-only review over the diff since the tree the last review saw (`ReviewDiff.snapshot` and `since`, `TicketReview`);
- the explainer's `EXPLAIN.md` and `IMPLEMENTATION.md` (`TicketExplanation`), followed by the done check run again before the run stops awaiting the code review (`TicketRun`).

Base the text on [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md) and [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), and on the code as built.

**The other READMEs.** Update `src/hscaffold/conf/README.md` where it lists the prompt templates (the new `templates/ticket/explanation/explain.md`). Update `src/hscaffold/module/README.md` and `src/hscaffold/README.md` only where they describe the ticket flow, the review or the done check. Leave a container folder's README unchanged when it holds no such text.

Draw no graph and change no `.graphify/` folder. Write plain British English with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the fingerprint fields of VerdictRecord",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/ticket/verdict/record/test_record.py"
    ],
    "brief": "Extend the tests of the `VerdictRecord` model (`src/hscaffold/model/module/ticket/verdict/record/record.py`) for its three new fields `code`, `files` and `base_commit` (key `base-commit`). A passed verdict now records the code it judged, so the done check can reuse it while that code is unchanged and void it once one byte changes ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)).\n\nKeep the existing `TestVerdictRecord` class and its six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`), and extend them for the new fields. The defaults are `code=None`, `files=[]` and `base_commit=None`, and `None` becomes those defaults. Use `pytest.mark.parametrize` for the bad values: a code that is not 64 lowercase hexadecimal characters, a file that is empty, holds a backslash, starts with `/` or has a `..` segment, a base commit that is not 40 or 64 lowercase hexadecimal characters, and a non-string. Assert the specific exception (`SEVerdictRecordInvalidCode`, `SEVerdictRecordInvalidFiles`, `SEVerdictRecordInvalidBaseCommit`, imported from `hscaffold.model.module.ticket.verdict.record.exception`). The round trip goes through `model_dump(mode=\"json\", by_alias=True)` and reads back the key `base-commit`. Follow the Tests section of `AGENT.md`: one class, tests named as sentences, no mocks.\n\nThe new tests fail until the model is built: they must load.\n\nInterface (the tests and the code meet on it): Module: src/hscaffold/model/module/ticket/verdict/record/record.py\n\nclass VerdictRecord(BaseModel)\n    model_config unchanged: extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True\n    TICKET_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"  (existing)\n    CODE_PATTERN: ClassVar[str] = r\"^[0-9a-f]{64}$\"\n    COMMIT_PATTERN: ClassVar[str] = r\"^[0-9a-f]{40}([0-9a-f]{24})?$\"\n    ticket: str  (existing, unchanged)\n    passed: bool  (existing, unchanged)\n    checks: List[VerdictCheck]  (existing, unchanged)\n    code: Optional[str] = Field(default=None, description=...)  key \"code\": the SHA-256 hexadecimal fingerprint of the code files the verdict judged, None when none was taken\n    files: List[str] = Field(default=[], description=...)  key \"files\": the relative POSIX paths the fingerprint covers, in the order given (a path ending in \"/\" is a folder)\n    base_commit: Optional[str] = Field(default=None, description=...)  key \"base-commit\": the commit the checked tree started at\n\n    @field_validator(\"code\", mode=\"before\") def validate_code(cls, value: Optional[JsonValue]) -> Optional[str]: None stays None; a str is stripped and must match CODE_PATTERN; anything else raises SEVerdictRecordInvalidCode\n    @field_validator(\"files\", mode=\"before\") def validate_files(cls, value: Optional[JsonValue]) -> List[str]: None becomes []; a list of non-empty str, each stripped, holding no backslash, not starting with \"/\" and with no \"..\" segment; anything else raises SEVerdictRecordInvalidFiles\n    @field_validator(\"base_commit\", mode=\"before\") def validate_base_commit(cls, value: Optional[JsonValue]) -> Optional[str]: None stays None; a str is stripped and must match COMMIT_PATTERN; anything else raises SEVerdictRecordInvalidBaseCommit\n    validate_ticket, validate_passed, validate_checks, validate_passed_and_checks and the property failing: unchanged\n\nExceptions: src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py adds, after its base SEInvalidVerdictRecordException(SEInvalidModelException) and sorted by name with the existing ones:\n    class SEVerdictRecordInvalidBaseCommit(SEInvalidVerdictRecordException)\n    class SEVerdictRecordInvalidCode(SEInvalidVerdictRecordException)\n    class SEVerdictRecordInvalidFiles(SEInvalidVerdictRecordException)\neach built (message, action), for example SEVerdictRecordInvalidCode(f\"Invalid code: {value!r}.\", \"Must be 64 lowercase hexadecimal characters.\"), and re-exported from hscaffold.model.module.ticket.verdict.record.exception in its sorted __all__.",
    "done_when": "`uv run pytest --collect-only tests/model/module/ticket/verdict/record -q` collects the tests with no error, and the new tests fail only on the missing fields, not on an import error of an existing module.",
    "interface": "Module: src/hscaffold/model/module/ticket/verdict/record/record.py\n\nclass VerdictRecord(BaseModel)\n    model_config unchanged: extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True\n    TICKET_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"  (existing)\n    CODE_PATTERN: ClassVar[str] = r\"^[0-9a-f]{64}$\"\n    COMMIT_PATTERN: ClassVar[str] = r\"^[0-9a-f]{40}([0-9a-f]{24})?$\"\n    ticket: str  (existing, unchanged)\n    passed: bool  (existing, unchanged)\n    checks: List[VerdictCheck]  (existing, unchanged)\n    code: Optional[str] = Field(default=None, description=...)  key \"code\": the SHA-256 hexadecimal fingerprint of the code files the verdict judged, None when none was taken\n    files: List[str] = Field(default=[], description=...)  key \"files\": the relative POSIX paths the fingerprint covers, in the order given (a path ending in \"/\" is a folder)\n    base_commit: Optional[str] = Field(default=None, description=...)  key \"base-commit\": the commit the checked tree started at\n\n    @field_validator(\"code\", mode=\"before\") def validate_code(cls, value: Optional[JsonValue]) -> Optional[str]: None stays None; a str is stripped and must match CODE_PATTERN; anything else raises SEVerdictRecordInvalidCode\n    @field_validator(\"files\", mode=\"before\") def validate_files(cls, value: Optional[JsonValue]) -> List[str]: None becomes []; a list of non-empty str, each stripped, holding no backslash, not starting with \"/\" and with no \"..\" segment; anything else raises SEVerdictRecordInvalidFiles\n    @field_validator(\"base_commit\", mode=\"before\") def validate_base_commit(cls, value: Optional[JsonValue]) -> Optional[str]: None stays None; a str is stripped and must match COMMIT_PATTERN; anything else raises SEVerdictRecordInvalidBaseCommit\n    validate_ticket, validate_passed, validate_checks, validate_passed_and_checks and the property failing: unchanged\n\nExceptions: src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py adds, after its base SEInvalidVerdictRecordException(SEInvalidModelException) and sorted by name with the existing ones:\n    class SEVerdictRecordInvalidBaseCommit(SEInvalidVerdictRecordException)\n    class SEVerdictRecordInvalidCode(SEInvalidVerdictRecordException)\n    class SEVerdictRecordInvalidFiles(SEInvalidVerdictRecordException)\neach built (message, action), for example SEVerdictRecordInvalidCode(f\"Invalid code: {value!r}.\", \"Must be 64 lowercase hexadecimal characters.\"), and re-exported from hscaffold.model.module.ticket.verdict.record.exception in its sorted __all__.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of DoneReport.reused",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/ticket/done/report/test_report.py"
    ],
    "brief": "Extend the tests of the `DoneReport` model (`src/hscaffold/model/module/ticket/done/report/report.py`) for its new field `reused`. The field tells that the done check reused the verdict of the last passing run because the code was unchanged, and checked only the documents ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)).\n\nKeep the existing class and its six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`), and extend them. `reused` defaults to `False`, `None` becomes `False`, and a non-boolean, `1` and `\"true\"` included, raises `SEDoneReportInvalidReused` (from `hscaffold.model.module.ticket.done.report.exception`). The round trip keeps the key `reused`. Change nothing else of the file's tests. Follow the Tests section of `AGENT.md`.\n\nInterface (the tests and the code meet on it): Module: src/hscaffold/model/module/ticket/done/report/report.py\n\nclass DoneReport(BaseModel)\n    model_config unchanged (extra=\"forbid\", frozen=True, validate_default=True, kebab-case aliases)\n    ticket: str; base: Optional[str] = None; changed: List[str] = []; verdicts: List[DoneVerdict]  (existing, unchanged)\n    reused: bool = Field(default=False, description=\"Whether the verdict of the last passing run was reused, the code being unchanged.\")  key \"reused\"\n    @field_validator(\"reused\", mode=\"before\") def validate_reused(cls, value: Optional[JsonValue]) -> bool: None becomes False; a bool is kept; anything else, an int included, raises SEDoneReportInvalidReused\n    every existing validator and property (passed, failed...) unchanged\n\nExceptions: src/hscaffold/model/module/ticket/done/report/exception/done_report_exceptions.py adds class SEDoneReportInvalidReused(SEInvalidDoneReportException), sorted by name after the base, built (message, action) like the others (f\"Invalid reused: {value!r}.\", \"Must be a boolean.\"), re-exported from hscaffold.model.module.ticket.done.report.exception in its sorted __all__.",
    "done_when": "`uv run pytest --collect-only tests/model/module/ticket/done/report -q` collects the tests with no error, and the new tests fail only on the missing field.",
    "interface": "Module: src/hscaffold/model/module/ticket/done/report/report.py\n\nclass DoneReport(BaseModel)\n    model_config unchanged (extra=\"forbid\", frozen=True, validate_default=True, kebab-case aliases)\n    ticket: str; base: Optional[str] = None; changed: List[str] = []; verdicts: List[DoneVerdict]  (existing, unchanged)\n    reused: bool = Field(default=False, description=\"Whether the verdict of the last passing run was reused, the code being unchanged.\")  key \"reused\"\n    @field_validator(\"reused\", mode=\"before\") def validate_reused(cls, value: Optional[JsonValue]) -> bool: None becomes False; a bool is kept; anything else, an int included, raises SEDoneReportInvalidReused\n    every existing validator and property (passed, failed...) unchanged\n\nExceptions: src/hscaffold/model/module/ticket/done/report/exception/done_report_exceptions.py adds class SEDoneReportInvalidReused(SEInvalidDoneReportException), sorted by name after the base, built (message, action) like the others (f\"Invalid reused: {value!r}.\", \"Must be a boolean.\"), re-exported from hscaffold.model.module.ticket.done.report.exception in its sorted __all__.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the ExplanationAnswer model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/ticket/explanation/answer/test_answer.py"
    ],
    "brief": "Write the tests of the new `ExplanationAnswer` model, the structured answer of the `explainer` agent. It holds the Markdown of `EXPLAIN.md` (how the ticket works, file by file) and of `IMPLEMENTATION.md` (each choice against its alternatives), which the engine writes once the review approves ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-14](docs/harness/rules/tkt-14.md)).\n\nWrite one `TestExplanationAnswer` class with the six model tests of `AGENT.md`:\n\n- `test_defaults`: both fields are required.\n- `test_full_valid_construction`: both texts are kept, stripped.\n- `test_none_becomes_the_default`: there is no default, so `None` is refused with the field's exception.\n- `test_rejects_bad_values`: parametrised over an empty string, a blank string and a non-string, for each field.\n- `test_rejects_unknown_keys`.\n- `test_round_trip`, through `model_dump(mode=\"json\", by_alias=True)`.\n\nAssert the specific exceptions.\n\nInterface (the tests and the code meet on it): Modules:\n- src/hscaffold/model/module/ticket/explanation/__init__.py (empty)\n- src/hscaffold/model/module/ticket/explanation/answer/__init__.py (empty)\n- src/hscaffold/model/module/ticket/explanation/answer/answer.py\n- src/hscaffold/model/module/ticket/explanation/answer/exception/__init__.py\n- src/hscaffold/model/module/ticket/explanation/answer/exception/explanation_answer_exceptions.py\n\nclass ExplanationAnswer(BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    explain: str = Field(description=\"The Markdown of EXPLAIN.md: how the ticket works, file by file.\")  required, key \"explain\"\n    implementation: str = Field(description=\"The Markdown of IMPLEMENTATION.md: each choice against its alternatives.\")  required, key \"implementation\"\n    @field_validator(\"explain\", mode=\"before\") def validate_explain(cls, value: JsonValue) -> str: a str, stripped, non-empty; anything else, None included, raises SEExplanationAnswerInvalidExplain\n    @field_validator(\"implementation\", mode=\"before\") def validate_implementation(cls, value: JsonValue) -> str: same rule, raises SEExplanationAnswerInvalidImplementation\n\nExceptions, in explanation_answer_exceptions.py, the base first then sorted by name, each built (message, action) such as (f\"Invalid explain: {value!r}.\", \"Must be a non-empty string.\"):\n    class SEInvalidExplanationAnswerException(SEInvalidModelException)   (SEInvalidModelException from hscaffold.core.exception)\n    class SEExplanationAnswerInvalidExplain(SEInvalidExplanationAnswerException)\n    class SEExplanationAnswerInvalidImplementation(SEInvalidExplanationAnswerException)\nexception/__init__.py re-exports the three in a sorted __all__; callers import them from hscaffold.model.module.ticket.explanation.answer.exception.",
    "done_when": "`uv run pytest --collect-only tests/model/module/ticket/explanation -q` runs; the tests fail only because `hscaffold.model.module.ticket.explanation.answer` does not exist yet.",
    "interface": "Modules:\n- src/hscaffold/model/module/ticket/explanation/__init__.py (empty)\n- src/hscaffold/model/module/ticket/explanation/answer/__init__.py (empty)\n- src/hscaffold/model/module/ticket/explanation/answer/answer.py\n- src/hscaffold/model/module/ticket/explanation/answer/exception/__init__.py\n- src/hscaffold/model/module/ticket/explanation/answer/exception/explanation_answer_exceptions.py\n\nclass ExplanationAnswer(BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    explain: str = Field(description=\"The Markdown of EXPLAIN.md: how the ticket works, file by file.\")  required, key \"explain\"\n    implementation: str = Field(description=\"The Markdown of IMPLEMENTATION.md: each choice against its alternatives.\")  required, key \"implementation\"\n    @field_validator(\"explain\", mode=\"before\") def validate_explain(cls, value: JsonValue) -> str: a str, stripped, non-empty; anything else, None included, raises SEExplanationAnswerInvalidExplain\n    @field_validator(\"implementation\", mode=\"before\") def validate_implementation(cls, value: JsonValue) -> str: same rule, raises SEExplanationAnswerInvalidImplementation\n\nExceptions, in explanation_answer_exceptions.py, the base first then sorted by name, each built (message, action) such as (f\"Invalid explain: {value!r}.\", \"Must be a non-empty string.\"):\n    class SEInvalidExplanationAnswerException(SEInvalidModelException)   (SEInvalidModelException from hscaffold.core.exception)\n    class SEExplanationAnswerInvalidExplain(SEInvalidExplanationAnswerException)\n    class SEExplanationAnswerInvalidImplementation(SEInvalidExplanationAnswerException)\nexception/__init__.py re-exports the three in a sorted __all__; callers import them from hscaffold.model.module.ticket.explanation.answer.exception.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the code fingerprint, the voided verdict and the record builder",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/verdict/fingerprint/test_fingerprint.py",
      "tests/module/ticket/verdict/verdict/void/test_void.py",
      "tests/module/ticket/verdict/record/test_record.py"
    ],
    "brief": "Write the tests of the verdict package's new behaviour: a passed verdict is bound to the code it judged, and it no longer stands once one byte of that code changes ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md)).\n\n**`tests/module/ticket/verdict/fingerprint/test_fingerprint.py`**, class `TestCodeFingerprint`, on files written in `tmp_path`:\n\n- The same files and bytes give the same digest twice.\n- One changed byte, an added file and a removed file each change it.\n- A missing file counts as absent and raises nothing.\n- A folder path ending in `/` covers the files below it.\n- `files()` gives sorted relative POSIX paths, each once.\n- The digest never writes a file.\n\nUse bytes with `\\r\\n` to prove there is no newline conversion.\n\n**`tests/module/ticket/verdict/verdict/void/test_void.py`**, class `TestVerdictVoid`: the folder `tests/module/ticket/verdict/verdict/` holds 5 Python files, so this test goes in the sub-folder `void/`. Reuse `tests/module/ticket/verdict/verdict/helpers.py` by its full path where it fits. The tests:\n\n- A passed record whose `code` is the digest of its `files` is read back with `passed` True.\n- After one byte of one of its files changes, `read()` gives `passed` False, `changed()` is True and the file on disk is unchanged.\n- A record with `code=None` is never voided.\n- A failed record stays failed.\n- `root` defaults to `git_dir.parent`.\n\n**`tests/module/ticket/verdict/record/test_record.py`**: extend the existing class.\n\n- `build()` copies `code`, `files` and `base_commit` to the record, with `files` `[]` when `None`.\n- `check()` gives one check of a verdict.\n- `verdict()` maps each `CheckStatus` back: `PASSED` to `PASSED`, `SKIPPED` to `NOT_APPLICABLE`, and `FAILED` and `TIMED_OUT` to `FAILED`. It keeps the name, the exit code, the reason and the failures, with evidence `None`.\n\nUse real files, no mocks (`AGENT.md`, Tests). Write the paths with `pathlib` so that the tests pass on Windows, macOS and Linux.\n\nInterface (the tests and the code meet on it): Module A: src/hscaffold/module/ticket/verdict/fingerprint/fingerprint.py (with an empty src/hscaffold/module/ticket/verdict/fingerprint/__init__.py)\nclass CodeFingerprint:\n    ABSENT: ClassVar[str] = \"absent\"\n    root (Path), logger (Logger)\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    def files(self, paths: Sequence[str]) -> List[str]: each path is relative POSIX to root; a path ending in \"/\" is expanded to every file below it, recursively, as relative POSIX paths; the others are kept as given; each once; the result is sorted.\n    def digest(self, paths: Sequence[str]) -> str: the hexadecimal SHA-256 over, for each file of files(paths) in order, its relative POSIX path, then its exact bytes (read_bytes, no newline conversion) or ABSENT when it does not exist. The same files and bytes always give the same digest on Windows, macOS and Linux; one changed byte, an added file or a removed file changes it. Raises nothing for a missing file and never writes a file.\n\nModule B: src/hscaffold/module/ticket/verdict/verdict.py\nclass VerdictFile:  (FILE_NAME, FOLDER, PAGE_SIZE_ITEMS, TEMPORARY_PREFIX, TEMPORARY_SUFFIX unchanged)\n    def __init__(self, git_dir: Path, ticket: str, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None: root (attribute self.root) is the checkout the code files are read from, git_dir.parent when None\n    path (property), exists(), write(record) -> Path, page(), pages(), blockers(): unchanged\n    def changed(self, record: VerdictRecord) -> bool: True when record.code is not None and CodeFingerprint(self.root).digest(record.files) != record.code\n    def read(self) -> VerdictRecord: as today (raises SEVerdictFileMissing, SEVerdictFileUnreadable); when the record has passed and changed(record) is True, it returns the record with passed=False, logged at INFO as a void verdict, and the file on disk is not rewritten\n\nModule C: src/hscaffold/module/ticket/verdict/record/record.py\nclass VerdictRecordBuilder:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def status_of(self, verdict: DoneVerdict) -> CheckStatus: unchanged\n    def check(self, verdict: DoneVerdict, command: Sequence[str], output: Optional[str]) -> VerdictCheck: one check with the verdict's name, list(command), exit_code, status_of(verdict), output, reason and failures\n    def verdict(self, check: VerdictCheck) -> DoneVerdict: back to a verdict: CheckStatus.PASSED -> DoneStatus.PASSED, SKIPPED -> NOT_APPLICABLE, FAILED and TIMED_OUT -> FAILED; name, exit_code, reason and failures kept; evidence None\n    def build(self, report: DoneReport, commands: Mapping[str, Sequence[str]], outputs: Mapping[str, str], code: Optional[str] = None, files: Optional[Sequence[str]] = None, base_commit: Optional[str] = None) -> VerdictRecord: one check per verdict, in order, through check(); passed=report.passed; code, files (list, [] when None) and base_commit copied to the record\n\nModels used: VerdictRecord (src/hscaffold/model/module/ticket/verdict/record/record.py) with the new fields code: Optional[str] (64 lowercase hex), files: List[str] and base_commit: Optional[str] (key \"base-commit\", 40 or 64 lowercase hex); VerdictCheck, CheckStatus, DoneVerdict, DoneStatus and DoneReport as they are.",
    "done_when": "`uv run pytest --collect-only tests/module/ticket/verdict -q` runs; the new tests fail only on the missing `CodeFingerprint`, `VerdictFile.changed`, the `root` parameter and the new builder methods.",
    "interface": "Module A: src/hscaffold/module/ticket/verdict/fingerprint/fingerprint.py (with an empty src/hscaffold/module/ticket/verdict/fingerprint/__init__.py)\nclass CodeFingerprint:\n    ABSENT: ClassVar[str] = \"absent\"\n    root (Path), logger (Logger)\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    def files(self, paths: Sequence[str]) -> List[str]: each path is relative POSIX to root; a path ending in \"/\" is expanded to every file below it, recursively, as relative POSIX paths; the others are kept as given; each once; the result is sorted.\n    def digest(self, paths: Sequence[str]) -> str: the hexadecimal SHA-256 over, for each file of files(paths) in order, its relative POSIX path, then its exact bytes (read_bytes, no newline conversion) or ABSENT when it does not exist. The same files and bytes always give the same digest on Windows, macOS and Linux; one changed byte, an added file or a removed file changes it. Raises nothing for a missing file and never writes a file.\n\nModule B: src/hscaffold/module/ticket/verdict/verdict.py\nclass VerdictFile:  (FILE_NAME, FOLDER, PAGE_SIZE_ITEMS, TEMPORARY_PREFIX, TEMPORARY_SUFFIX unchanged)\n    def __init__(self, git_dir: Path, ticket: str, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None: root (attribute self.root) is the checkout the code files are read from, git_dir.parent when None\n    path (property), exists(), write(record) -> Path, page(), pages(), blockers(): unchanged\n    def changed(self, record: VerdictRecord) -> bool: True when record.code is not None and CodeFingerprint(self.root).digest(record.files) != record.code\n    def read(self) -> VerdictRecord: as today (raises SEVerdictFileMissing, SEVerdictFileUnreadable); when the record has passed and changed(record) is True, it returns the record with passed=False, logged at INFO as a void verdict, and the file on disk is not rewritten\n\nModule C: src/hscaffold/module/ticket/verdict/record/record.py\nclass VerdictRecordBuilder:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def status_of(self, verdict: DoneVerdict) -> CheckStatus: unchanged\n    def check(self, verdict: DoneVerdict, command: Sequence[str], output: Optional[str]) -> VerdictCheck: one check with the verdict's name, list(command), exit_code, status_of(verdict), output, reason and failures\n    def verdict(self, check: VerdictCheck) -> DoneVerdict: back to a verdict: CheckStatus.PASSED -> DoneStatus.PASSED, SKIPPED -> NOT_APPLICABLE, FAILED and TIMED_OUT -> FAILED; name, exit_code, reason and failures kept; evidence None\n    def build(self, report: DoneReport, commands: Mapping[str, Sequence[str]], outputs: Mapping[str, str], code: Optional[str] = None, files: Optional[Sequence[str]] = None, base_commit: Optional[str] = None) -> VerdictRecord: one check per verdict, in order, through check(); passed=report.passed; code, files (list, [] when None) and base_commit copied to the record\n\nModels used: VerdictRecord (src/hscaffold/model/module/ticket/verdict/record/record.py) with the new fields code: Optional[str] (64 lowercase hex), files: List[str] and base_commit: Optional[str] (key \"base-commit\", 40 or 64 lowercase hex); VerdictCheck, CheckStatus, DoneVerdict, DoneStatus and DoneReport as they are.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the documents link check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/done/check/link/test_link.py"
    ],
    "brief": "Write `TestDocumentLinkCheck` for the new `DocumentLinkCheck`. Once the review approves, `REVIEW.md`, `EXPLAIN.md` and `IMPLEMENTATION.md` exist, and every link in them must resolve. This is also what the done check looks at when it reuses a verdict ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [TKT-14](docs/harness/rules/tkt-14.md)).\n\nThe folder `tests/module/ticket/done/check/` holds 5 Python files, so this test goes in the sub-folder `link/`. Build a small tree in `tmp_path` (a root, `docs/tickets/T1.01/`, `src/app.py` of three lines) and use parametrised cases:\n\n- A relative link to an existing file or folder resolves.\n- A link to a missing file is one failure, with the document's relative POSIX path, the line of the link and the message.\n- `#L2` and `#L2-L3` resolve on a three-line file, and `#L9` does not.\n- `http(s)://` and `mailto:` links and pure `#anchor` links are not checked.\n- A link that leaves the root is broken.\n- `broken()` works on a text whose document does not exist yet.\n- `verdict()` gives `None` when none of the three documents exists, `PASSED` with exit code 0 when all links resolve, and `FAILED` with exit code 1 and the failures of every existing document, in `DOCUMENTS` order.\n- A document that is not UTF-8 is one failure.\n\nUse real files, no mocks. Write the paths with `pathlib` so that the tests pass on Windows, macOS and Linux.\n\nInterface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/done/check/link/link.py (with an empty src/hscaffold/module/ticket/done/check/link/__init__.py)\nclass DocumentLinkCheck:\n    NAME: ClassVar[str] = \"documents\"\n    DOCUMENTS: ClassVar[Tuple[str, ...]] = (\"REVIEW.md\", \"EXPLAIN.md\", \"IMPLEMENTATION.md\")\n    root (Path), logger (Logger)\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    def broken(self, text: str, document: Path) -> List[DoneFailure]: one DoneFailure per Markdown link or image [label](target) of text whose target does not resolve, in order of appearance. Each failure has file = document relative to root as POSIX, line = the line in text (from 1) and message = f\"The link {target} does not resolve.\". Rules:\n        - A target with a scheme (http:, https:, mailto:...) and a target that is only \"#anchor\" are not checked.\n        - Surrounding \"<...>\" and a \"title\" are removed.\n        - The target resolves relative to document.parent; its file or folder must exist and stay inside root.\n        - A fragment #L<n> or #L<n>-L<m> also needs the file to hold at least that many lines; other fragments are not checked.\n        - document need not exist.\n    def verdict(self, folder: Path) -> Optional[DoneVerdict]: None when none of DOCUMENTS exists in folder. Otherwise DoneVerdict(name=NAME, status=DoneStatus.PASSED, exit_code=0) when every link of the existing documents resolves, or DoneVerdict(name=NAME, status=DoneStatus.FAILED, exit_code=1, failures=<the broken links of every existing document, in DOCUMENTS order>); evidence is None. The documents are read with encoding=\"utf-8\", and a document that cannot be read as UTF-8 is one failure on that file.\nModels used: DoneVerdict (hscaffold.model.module.ticket.done.verdict.verdict), DoneFailure (hscaffold.model.module.ticket.done.failure.failure: file, line, message), DoneStatus (hscaffold.model.module.ticket.done.enums).",
    "done_when": "`uv run pytest --collect-only tests/module/ticket/done/check/link -q` runs; the tests fail only because `hscaffold.module.ticket.done.check.link.link` does not exist yet.",
    "interface": "Module: src/hscaffold/module/ticket/done/check/link/link.py (with an empty src/hscaffold/module/ticket/done/check/link/__init__.py)\nclass DocumentLinkCheck:\n    NAME: ClassVar[str] = \"documents\"\n    DOCUMENTS: ClassVar[Tuple[str, ...]] = (\"REVIEW.md\", \"EXPLAIN.md\", \"IMPLEMENTATION.md\")\n    root (Path), logger (Logger)\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    def broken(self, text: str, document: Path) -> List[DoneFailure]: one DoneFailure per Markdown link or image [label](target) of text whose target does not resolve, in order of appearance. Each failure has file = document relative to root as POSIX, line = the line in text (from 1) and message = f\"The link {target} does not resolve.\". Rules:\n        - A target with a scheme (http:, https:, mailto:...) and a target that is only \"#anchor\" are not checked.\n        - Surrounding \"<...>\" and a \"title\" are removed.\n        - The target resolves relative to document.parent; its file or folder must exist and stay inside root.\n        - A fragment #L<n> or #L<n>-L<m> also needs the file to hold at least that many lines; other fragments are not checked.\n        - document need not exist.\n    def verdict(self, folder: Path) -> Optional[DoneVerdict]: None when none of DOCUMENTS exists in folder. Otherwise DoneVerdict(name=NAME, status=DoneStatus.PASSED, exit_code=0) when every link of the existing documents resolves, or DoneVerdict(name=NAME, status=DoneStatus.FAILED, exit_code=1, failures=<the broken links of every existing document, in DOCUMENTS order>); evidence is None. The documents are read with encoding=\"utf-8\", and a document that cannot be read as UTF-8 is one failure on that file.\nModels used: DoneVerdict (hscaffold.model.module.ticket.done.verdict.verdict), DoneFailure (hscaffold.model.module.ticket.done.failure.failure: file, line, message), DoneStatus (hscaffold.model.module.ticket.done.enums).",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the done check reusing a passed verdict",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/done/check/reuse/test_reuse.py",
      "tests/module/ticket/done/check/reuse/helpers.py"
    ],
    "brief": "Write `TestDoneCheckReuse` for the reuse of a passed verdict by `DoneCheck.check`: while the code is unchanged since the last passing run, the engine reuses that verdict and checks only the documents, and one changed byte runs every check ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), [TKT-6](docs/harness/rules/tkt-6.md), [NFR-REL](docs/specs/05-non-functional/reliability-and-repeatability.md)).\n\nThe folder `tests/module/ticket/done/check/` holds 5 Python files, so this test goes in `reuse/`. Build on `tests/module/ticket/done/check/helpers.py` (`a_project`, `a_done_check`, `run_check`, `write`, `CLEAN`, `PLANTED`, `TICKET_ID`, `state`), imported by full path, and put any helper of your own in `reuse/helpers.py`. The tests:\n\n1. A second check on unchanged code gives `report.reused` True. It runs no check command: overwrite a check's evidence file between the runs and assert that it is kept. It writes the record again with the same checks, `code`, `files` and `base_commit`.\n2. One changed byte of an own file gives `reused` False and runs every check again.\n3. A failed first run is never reused.\n4. A change only below `docs/tickets/<ID>/` keeps the reuse: documents are no code.\n5. When `EXPLAIN.md` holds a broken link, the reused report ends with a FAILED `documents` verdict and has not passed. Without `REVIEW.md`, `EXPLAIN.md` and `IMPLEMENTATION.md`, no `documents` verdict is added.\n6. `code_files()` leaves out the ticket's folder.\n7. The record of a full run holds `code`, `files` (the code files) and `base_commit`.\n8. An unreadable `verdict.json` means no reuse, and every check runs.\n9. The checkout is left unchanged (`state`).\n\nUse a real Git sample repository, no mocks.\n\nInterface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/done/check/check.py\nclass DoneCheck(TicketFlow): the existing constants (EVIDENCE_FOLDER, MERGE_CHECK, EVENT, SLOT_FOLDER) and the constructor DoneCheck(root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) are unchanged\n    REUSED_EVENT: ClassVar[str] = \"Done check: verdict reused, {passed} passed, {failed} failed, {skipped} not applicable\"\n    def own_files(self, ticket_id: str) -> List[str]: unchanged\n    def code_files(self, ticket_id: str, own_files: Sequence[str]) -> List[str]: the own files that are neither the ticket's folder (docs/tickets/<ID>/) nor below it, in order\n    def show(self, report: DoneReport) -> None: as today, plus one line saying that the verdict was reused when report.reused\n    async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None) -> DoneReport: the same raises as today, in this order:\n        - Build the tree.\n        - When the tree has no conflict, take the fingerprint CodeFingerprint(root).digest(code_files) and the last record VerdictFile(<common Git dir>, ID).read(); a missing or unreadable file means there is no previous verdict, logged at WARNING when unreadable.\n        - The verdict is reused when that record has passed (read() already voids it when the code changed), its code equals the fingerprint, its files equal the code files and its base_commit equals tree.start_commit.\n        - Reused: no gate runs and no evidence file of a check is written again. report.verdicts is VerdictRecordBuilder().verdict(check) for each previous check but the one named DocumentLinkCheck.NAME, then the verdict DocumentLinkCheck(root).verdict(<ticket folder>) when it is not None; report.reused is True. The record written keeps every previous check unchanged (command, exit code, output) but the documents one, which is replaced, with the same code, files and base_commit, and passed=report.passed. The event is REUSED_EVENT.\n        - Not reused: every check runs as today, then the documents verdict is appended when it is not None. The record is built with code=<fingerprint>, files=<code files> and base_commit=tree.start_commit. The event is EVENT.\n        - The tree is removed whatever happens.\nUsed:\n    - CodeFingerprint (src/hscaffold/module/ticket/verdict/fingerprint/fingerprint.py): digest(paths: Sequence[str]) -> str\n    - VerdictFile(git_dir, ticket, root=None) (src/hscaffold/module/ticket/verdict/verdict.py): read() -> VerdictRecord, write(record) -> Path\n    - VerdictRecordBuilder (src/hscaffold/module/ticket/verdict/record/record.py): check(verdict, command, output) -> VerdictCheck, verdict(check) -> DoneVerdict, build(report, commands, outputs, code=None, files=None, base_commit=None) -> VerdictRecord\n    - DocumentLinkCheck (src/hscaffold/module/ticket/done/check/link/link.py): NAME == \"documents\", verdict(folder) -> Optional[DoneVerdict]\n    - DoneReport.reused: bool (default False)\n    - VerdictRecord.code: Optional[str], VerdictRecord.files: List[str], VerdictRecord.base_commit: Optional[str]",
    "done_when": "`uv run pytest --collect-only tests/module/ticket/done/check/reuse -q` runs; the tests fail only on the missing reuse behaviour (`report.reused`, `code_files`, the record fields).",
    "interface": "Module: src/hscaffold/module/ticket/done/check/check.py\nclass DoneCheck(TicketFlow): the existing constants (EVIDENCE_FOLDER, MERGE_CHECK, EVENT, SLOT_FOLDER) and the constructor DoneCheck(root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) are unchanged\n    REUSED_EVENT: ClassVar[str] = \"Done check: verdict reused, {passed} passed, {failed} failed, {skipped} not applicable\"\n    def own_files(self, ticket_id: str) -> List[str]: unchanged\n    def code_files(self, ticket_id: str, own_files: Sequence[str]) -> List[str]: the own files that are neither the ticket's folder (docs/tickets/<ID>/) nor below it, in order\n    def show(self, report: DoneReport) -> None: as today, plus one line saying that the verdict was reused when report.reused\n    async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None) -> DoneReport: the same raises as today, in this order:\n        - Build the tree.\n        - When the tree has no conflict, take the fingerprint CodeFingerprint(root).digest(code_files) and the last record VerdictFile(<common Git dir>, ID).read(); a missing or unreadable file means there is no previous verdict, logged at WARNING when unreadable.\n        - The verdict is reused when that record has passed (read() already voids it when the code changed), its code equals the fingerprint, its files equal the code files and its base_commit equals tree.start_commit.\n        - Reused: no gate runs and no evidence file of a check is written again. report.verdicts is VerdictRecordBuilder().verdict(check) for each previous check but the one named DocumentLinkCheck.NAME, then the verdict DocumentLinkCheck(root).verdict(<ticket folder>) when it is not None; report.reused is True. The record written keeps every previous check unchanged (command, exit code, output) but the documents one, which is replaced, with the same code, files and base_commit, and passed=report.passed. The event is REUSED_EVENT.\n        - Not reused: every check runs as today, then the documents verdict is appended when it is not None. The record is built with code=<fingerprint>, files=<code files> and base_commit=tree.start_commit. The event is EVENT.\n        - The tree is removed whatever happens.\nUsed:\n    - CodeFingerprint (src/hscaffold/module/ticket/verdict/fingerprint/fingerprint.py): digest(paths: Sequence[str]) -> str\n    - VerdictFile(git_dir, ticket, root=None) (src/hscaffold/module/ticket/verdict/verdict.py): read() -> VerdictRecord, write(record) -> Path\n    - VerdictRecordBuilder (src/hscaffold/module/ticket/verdict/record/record.py): check(verdict, command, output) -> VerdictCheck, verdict(check) -> DoneVerdict, build(report, commands, outputs, code=None, files=None, base_commit=None) -> VerdictRecord\n    - DocumentLinkCheck (src/hscaffold/module/ticket/done/check/link/link.py): NAME == \"documents\", verdict(folder) -> Optional[DoneVerdict]\n    - DoneReport.reused: bool (default False)\n    - VerdictRecord.code: Optional[str], VerdictRecord.files: List[str], VerdictRecord.base_commit: Optional[str]",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the review diff snapshot and the diff since a tree",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/review/diff/test_snapshot.py"
    ],
    "brief": "Write `TestReviewDiffSnapshot` for the two new methods of `ReviewDiff`, `snapshot()` and `since()`. After the fixes, and on a re-run after a stop on blocking findings, only the fixes of those findings are reviewed, from the tree the last review saw ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-12](docs/harness/rules/tkt-12.md), [NFR-REL](docs/specs/05-non-functional/reliability-and-repeatability.md)).\n\nUse a real Git repository (`tests/core/git/sample_repository.py` `SampleRepository`) with own files `src/app.py` and `tests/test_app.py`. The tests:\n\n1. `snapshot()` gives a tree ID, the same one twice on the same content.\n2. It leaves `git status --porcelain`, the index (`git diff --cached`), `HEAD` and the list of files below the Git dir's `hscaffold/` unchanged: no temporary index is left.\n3. A new untracked own file and a deleted own file change the tree.\n4. A missing own file that was never tracked is no error.\n5. `since(tree, own_files)` after one file changes holds the new line and not the unchanged file's content.\n6. `since()` with nothing changed gives `ReviewDiff.NO_CHANGE`.\n7. `since()` with a tree Git does not know (a 64-character hexadecimal fingerprint) gives `text(own_files)`.\n\nRun the asynchronous calls through `asyncio.run` (the `async-test` convention). Use no mocks, and write the paths with `pathlib` so that the tests pass on Windows, macOS and Linux.\n\nInterface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/review/diff/diff.py\nclass ReviewDiff:\n    NO_CHANGE: ClassVar[str] = \"No change.\"  (existing)\n    INDEX_FOLDER: ClassVar[str] = \"hscaffold\"\n    INDEX_PREFIX: ClassVar[str] = \".review-index.\"\n    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None: unchanged\n    def fingerprint(self, text: str) -> str: unchanged\n    async def text(self, own_files: Sequence[str]) -> str: unchanged\n    async def snapshot(self, own_files: Sequence[str]) -> str: the Git tree ID (hexadecimal) of HEAD with the own files as they are now in the working tree, new untracked ones included and deleted ones removed.\n        - It is built in a temporary index file: GIT_INDEX_FILE is set, through GitProcess's environment argument, to an absolute path made with tempfile.mkstemp in <git dir>/INDEX_FOLDER/ with prefix INDEX_PREFIX.\n        - The steps are read-tree HEAD (an empty index when HEAD has no commit), add -A -- <the own paths that exist or are tracked>, then write-tree.\n        - The temporary index is removed whatever happens; the real index, the working tree, HEAD and the refs never change.\n        - The same content gives the same ID.\n        - Raises SEGitError when Git fails.\n    async def since(self, tree: str, own_files: Sequence[str]) -> str: the diff from tree to snapshot(own_files), limited to the own files (git diff <tree> <new tree> -- <own files>), or NO_CHANGE when it is empty. When Git does not know tree as a tree object, it logs a WARNING and returns text(own_files).",
    "done_when": "`uv run pytest --collect-only tests/module/ticket/review/diff -q` runs; the new tests fail only on the missing `snapshot` and `since` methods, and `tests/module/ticket/review/diff/test_diff.py` still passes.",
    "interface": "Module: src/hscaffold/module/ticket/review/diff/diff.py\nclass ReviewDiff:\n    NO_CHANGE: ClassVar[str] = \"No change.\"  (existing)\n    INDEX_FOLDER: ClassVar[str] = \"hscaffold\"\n    INDEX_PREFIX: ClassVar[str] = \".review-index.\"\n    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None: unchanged\n    def fingerprint(self, text: str) -> str: unchanged\n    async def text(self, own_files: Sequence[str]) -> str: unchanged\n    async def snapshot(self, own_files: Sequence[str]) -> str: the Git tree ID (hexadecimal) of HEAD with the own files as they are now in the working tree, new untracked ones included and deleted ones removed.\n        - It is built in a temporary index file: GIT_INDEX_FILE is set, through GitProcess's environment argument, to an absolute path made with tempfile.mkstemp in <git dir>/INDEX_FOLDER/ with prefix INDEX_PREFIX.\n        - The steps are read-tree HEAD (an empty index when HEAD has no commit), add -A -- <the own paths that exist or are tracked>, then write-tree.\n        - The temporary index is removed whatever happens; the real index, the working tree, HEAD and the refs never change.\n        - The same content gives the same ID.\n        - Raises SEGitError when Git fails.\n    async def since(self, tree: str, own_files: Sequence[str]) -> str: the diff from tree to snapshot(own_files), limited to the own files (git diff <tree> <new tree> -- <own files>), or NO_CHANGE when it is empty. When Git does not know tree as a tree object, it logs a WARNING and returns text(own_files).",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the confirm-only review over the diff of the fixes",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/review/review/scope/test_scope.py",
      "tests/module/ticket/review/review/scope/stand_in_diff_agent.py",
      "tests/module/ticket/review/review/scope/stand_in_writing_fixer.py"
    ],
    "brief": "Write `TestReviewScope` for `TicketReview.review()`. Blocking findings get fix rounds, follow-ups are listed and never hold the ticket, and later rounds confirm only the fixes: each confirm review reads the diff since the tree the review before it saw, also on a re-run after a stop ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [REQ-T06-17](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-12](docs/harness/rules/tkt-12.md)).\n\nThe folder `tests/module/ticket/review/review/` holds 5 Python files and `lensed/` 4, so these tests go in the new sub-folder `scope/`, each helper class in its own file:\n\n- `stand_in_diff_agent.py`: a `ReviewAgent` subclass, built like `tests/module/ticket/review/review/stand_in_agent.py`, that records `(mode, diff, findings)` for each call and answers from a list.\n- `stand_in_writing_fixer.py`: a fixer whose `fix(findings) -> List[str]` writes a given content to a given own file in the checkout.\n\nUse `tests/module/ticket/review/review/helpers.py` (`a_repository`, `a_finding`, `changes`, `approval`, `record_file`, `ticket_folder`) by full path, with own files `src/app.py` and `tests/test_app.py`, both written before the review. The tests:\n\n1. A stand-in reviewer that returns one blocking and one follow-up finding. The blocking one gets one fix round, and the confirm review's diff holds the fixed line of `src/app.py` and not the content of `tests/test_app.py`. The follow-up is listed in the record and `PROGRESS.md`, and `REVIEW.md` is written.\n2. `record.tree` is the Git tree ID that the last review saw.\n3. A re-run after a stop on blocking findings is confirm-only on those findings. Its diff starts from the saved record's tree: change one file between the two runs and assert that only that change is shown.\n4. A saved record whose tree is `None` falls back to the whole diff.\n\nRun the coroutines through `asyncio.run`, and use no mocks.\n\nInterface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/review/review.py\nclass TicketReview(TicketFlow): the constants FIX_ROUNDS_MAX = 2, FULL_EVENT, CONFIRM_EVENT, APPROVED_EVENT and STOPPED_EVENT and the constructor TicketReview(root: Path, ticket_id: str, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console: Optional[TerminalConsole] = None, agent: Optional[ReviewAgent] = None, diff: Optional[ReviewDiff] = None, lenses: Optional[ReviewLensChoice] = None, logger: Optional[Logger] = None) are unchanged\n    async def review(self) -> ReviewRecord: the same raises as today.\n        - The full review reads ReviewDiff.text(own_files).\n        - Each confirm review reads ReviewDiff.since(<the tree the review before it saw>, own_files): after a fix round, the tree of the review just before. On a run whose saved record holds blocking findings, it is the saved record's tree, or the whole text(own_files) when that tree is None.\n        - Each review takes ReviewDiff.snapshot(own_files) of what it saw, and ReviewRecord.tree holds that Git tree ID (the field keeps its name and its type, Optional[str]).\n        - Modes, fix rounds, follow-ups, REVIEW.md, the events of PROGRESS.md and SETicketReviewBlocked are unchanged.\n    async def _ask(self, mode: ReviewMode, findings: List[ReviewFinding], progress: TicketProgressFile, lenses: List[ReviewLens], since: Optional[str]) -> Tuple[ReviewAnswer, str]: private; gives the merged answer and the tree ID the review saw\nUsed: ReviewDiff (src/hscaffold/module/ticket/review/diff/diff.py): text(own_files: Sequence[str]) -> str, snapshot(own_files: Sequence[str]) -> str, since(tree: str, own_files: Sequence[str]) -> str, NO_CHANGE; ReviewAgent.review(config, ticket_id, mode, diff, assumptions, findings) -> ReviewAnswer and for_lens(lens) -> ReviewAgent as today.",
    "done_when": "`uv run pytest --collect-only tests/module/ticket/review/review/scope -q` runs; the new tests fail only because the confirm review still reads the whole diff, and the other tests of `tests/module/ticket/review` still pass.",
    "interface": "Module: src/hscaffold/module/ticket/review/review.py\nclass TicketReview(TicketFlow): the constants FIX_ROUNDS_MAX = 2, FULL_EVENT, CONFIRM_EVENT, APPROVED_EVENT and STOPPED_EVENT and the constructor TicketReview(root: Path, ticket_id: str, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console: Optional[TerminalConsole] = None, agent: Optional[ReviewAgent] = None, diff: Optional[ReviewDiff] = None, lenses: Optional[ReviewLensChoice] = None, logger: Optional[Logger] = None) are unchanged\n    async def review(self) -> ReviewRecord: the same raises as today.\n        - The full review reads ReviewDiff.text(own_files).\n        - Each confirm review reads ReviewDiff.since(<the tree the review before it saw>, own_files): after a fix round, the tree of the review just before. On a run whose saved record holds blocking findings, it is the saved record's tree, or the whole text(own_files) when that tree is None.\n        - Each review takes ReviewDiff.snapshot(own_files) of what it saw, and ReviewRecord.tree holds that Git tree ID (the field keeps its name and its type, Optional[str]).\n        - Modes, fix rounds, follow-ups, REVIEW.md, the events of PROGRESS.md and SETicketReviewBlocked are unchanged.\n    async def _ask(self, mode: ReviewMode, findings: List[ReviewFinding], progress: TicketProgressFile, lenses: List[ReviewLens], since: Optional[str]) -> Tuple[ReviewAnswer, str]: private; gives the merged answer and the tree ID the review saw\nUsed: ReviewDiff (src/hscaffold/module/ticket/review/diff/diff.py): text(own_files: Sequence[str]) -> str, snapshot(own_files: Sequence[str]) -> str, since(tree: str, own_files: Sequence[str]) -> str, NO_CHANGE; ReviewAgent.review(config, ticket_id, mode, diff, assumptions, findings) -> ReviewAnswer and for_lens(lens) -> ReviewAgent as today.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of the explanation documents",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/explanation/test_explanation.py",
      "tests/module/ticket/explanation/stand_in_explainer.py",
      "tests/module/ticket/explanation/exception/test_ticket_explanation_errors.py"
    ],
    "brief": "Write the tests of the new `TicketExplanation`: once the review approves, the `explainer` agent writes `EXPLAIN.md` and `IMPLEMENTATION.md`, and every link in them resolves ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-14](docs/harness/rules/tkt-14.md), [NFR-SEC](docs/specs/05-non-functional/security.md)).\n\n**`stand_in_explainer.py`**: a `TicketAgent` subclass that records each `(kind, template, values)` call of `ask` and answers from a list of `ExplanationAnswer` or exceptions. Base it on how `tests/module/ticket/review/review/stand_in_agent.py` stands in for a reviewer.\n\n**`test_explanation.py`**, class `TestTicketExplanation`, on `tests/module/ticket/review/review/helpers.py` `a_repository`, by full path:\n\n1. A valid answer writes both documents in `docs/tickets/T1.01/`, as UTF-8, each ending with one newline, returns their two paths and adds the event to `PROGRESS.md`.\n2. The agent is asked with `AgentKind.EXPLAINER`, the template `conf/templates/ticket/explanation/explain.md`, and values holding `ticket`, `ticket-file`, `review-file`, `diff` and `broken` (`None.` on the first attempt). The real template's first lines read `Agent: explainer`, `Ticket: ` and `Task: explain`.\n3. An answer with a broken link is asked again, with the broken link in `broken`. A second broken answer raises `SETicketExplanationLinkBroken`, and no document is written.\n4. Two refused answers (`SETicketAgentAnswerInvalid`) raise `SETicketExplanationNoAnswer`, and nothing is written.\n5. A link to an existing file of the repository resolves and is kept.\n\n**`exception/test_ticket_explanation_errors.py`**: follow `tests/module/ticket/review/exception/test_ticket_review_errors.py`. Each error subclasses `SETicketExplanationError`, which subclasses `SETicketError`, with `ExitCode.FAILURE`, and the `__all__` is sorted.\n\nRun the coroutines through `asyncio.run`, and use no `unittest.mock`.\n\nInterface (the tests and the code meet on it): Modules:\n- src/hscaffold/module/ticket/explanation/__init__.py (empty)\n- src/hscaffold/module/ticket/explanation/explanation.py\n- src/hscaffold/module/ticket/explanation/exception/__init__.py\n- src/hscaffold/module/ticket/explanation/exception/ticket_explanation_errors.py\n- the template src/hscaffold/conf/templates/ticket/explanation/explain.md. Its first three lines are \"Agent: explainer\", \"Ticket: {{ticket}}\" and \"Task: explain\". Its placeholders are {{ticket}}, {{ticket-file}}, {{review-file}}, {{diff}} and {{broken}}. It asks for one JSON object {\"explain\": \"<Markdown of EXPLAIN.md>\", \"implementation\": \"<Markdown of IMPLEMENTATION.md>\"}, says that the tools are read-only and that every file and line is a relative link that resolves.\n\nclass TicketExplanation(TicketFlow):\n    TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"ticket\", \"explanation\")\n    TEMPLATE_FILE: ClassVar[str] = \"explain.md\"\n    EXPLAIN_FILE: ClassVar[str] = \"EXPLAIN.md\"\n    IMPLEMENTATION_FILE: ClassVar[str] = \"IMPLEMENTATION.md\"\n    ATTEMPTS_MAX: ClassVar[int] = 2\n    NONE: ClassVar[str] = \"None.\"\n    EVENT: ClassVar[str] = \"Explanation: EXPLAIN.md and IMPLEMENTATION.md written\"\n    attributes: ticket (str), own_files (List[str]), agent (TicketAgent), diff (ReviewDiff), links (DocumentLinkCheck), logger (Logger)\n    def __init__(self, root: Path, ticket_id: str, own_files: List[str], console: Optional[TerminalConsole] = None, agent: Optional[TicketAgent] = None, diff: Optional[ReviewDiff] = None, links: Optional[DocumentLinkCheck] = None, logger: Optional[Logger] = None) -> None: the defaults are TicketAgent(root), ReviewDiff(root) and DocumentLinkCheck(root)\n    async def explain(self) -> List[Path]:\n        - Asks TicketAgent.ask(config, AgentKind.EXPLAINER, <ID>, AppConfigFile().templates(*TEMPLATE_OWNER) / TEMPLATE_FILE, values, ExplanationAnswer).\n        - values: ticket=<ID>, ticket-file=docs/tickets/<ID>/TICKET.md, review-file=docs/tickets/<ID>/REVIEW.md, diff=ReviewDiff.text(own_files), and broken = NONE on the first attempt, then one \"- <file>:<line> <message>\" line per broken link of the attempt before.\n        - Checks both texts with links.broken(text, <ticket folder>/EXPLAIN_FILE or IMPLEMENTATION_FILE) before writing anything.\n        - Writes EXPLAIN.md and IMPLEMENTATION.md in the ticket's folder as UTF-8, each ending with one newline, adds EVENT to PROGRESS.md (TicketProgressFile.add_event) and returns [<EXPLAIN.md path>, <IMPLEMENTATION.md path>].\n        - An attempt whose answer is refused (SETicketAgentAnswerInvalid) or whose links do not resolve is asked again, up to ATTEMPTS_MAX.\n        - Raises SETicketIdInvalid, SETicketConfigRefused and SETicketModuleOff (TicketFlow), and SETicketToolMissing. It raises SETicketExplanationNoAnswer when no attempt gives a valid answer, and SETicketExplanationLinkBroken when links still do not resolve after ATTEMPTS_MAX; in both cases no document is written.\n        - It never logs the prompt, the answer or a document's text.\nExceptions in ticket_explanation_errors.py, the base first then sorted by name; each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE and is built (message, action):\n    class SETicketExplanationError(SETicketError)   (SETicketError from hscaffold.module.ticket.exception)\n    class SETicketExplanationLinkBroken(SETicketExplanationError)\n    class SETicketExplanationNoAnswer(SETicketExplanationError)\nexception/__init__.py re-exports the three in a sorted __all__.\nUsed:\n    - ExplanationAnswer (src/hscaffold/model/module/ticket/explanation/answer/answer.py): explain: str, implementation: str\n    - DocumentLinkCheck (src/hscaffold/module/ticket/done/check/link/link.py): broken(text: str, document: Path) -> List[DoneFailure]\n    - ReviewDiff.text(own_files) -> str (src/hscaffold/module/ticket/review/diff/diff.py)\n    - TicketAgent (src/hscaffold/module/ticket/agent/agent.py): ask(config, kind, ticket_id, template, values, answer) -> AnswerT",
    "done_when": "`uv run pytest --collect-only tests/module/ticket/explanation -q` runs; the tests fail only because `hscaffold.module.ticket.explanation` does not exist yet.",
    "interface": "Modules:\n- src/hscaffold/module/ticket/explanation/__init__.py (empty)\n- src/hscaffold/module/ticket/explanation/explanation.py\n- src/hscaffold/module/ticket/explanation/exception/__init__.py\n- src/hscaffold/module/ticket/explanation/exception/ticket_explanation_errors.py\n- the template src/hscaffold/conf/templates/ticket/explanation/explain.md. Its first three lines are \"Agent: explainer\", \"Ticket: {{ticket}}\" and \"Task: explain\". Its placeholders are {{ticket}}, {{ticket-file}}, {{review-file}}, {{diff}} and {{broken}}. It asks for one JSON object {\"explain\": \"<Markdown of EXPLAIN.md>\", \"implementation\": \"<Markdown of IMPLEMENTATION.md>\"}, says that the tools are read-only and that every file and line is a relative link that resolves.\n\nclass TicketExplanation(TicketFlow):\n    TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"ticket\", \"explanation\")\n    TEMPLATE_FILE: ClassVar[str] = \"explain.md\"\n    EXPLAIN_FILE: ClassVar[str] = \"EXPLAIN.md\"\n    IMPLEMENTATION_FILE: ClassVar[str] = \"IMPLEMENTATION.md\"\n    ATTEMPTS_MAX: ClassVar[int] = 2\n    NONE: ClassVar[str] = \"None.\"\n    EVENT: ClassVar[str] = \"Explanation: EXPLAIN.md and IMPLEMENTATION.md written\"\n    attributes: ticket (str), own_files (List[str]), agent (TicketAgent), diff (ReviewDiff), links (DocumentLinkCheck), logger (Logger)\n    def __init__(self, root: Path, ticket_id: str, own_files: List[str], console: Optional[TerminalConsole] = None, agent: Optional[TicketAgent] = None, diff: Optional[ReviewDiff] = None, links: Optional[DocumentLinkCheck] = None, logger: Optional[Logger] = None) -> None: the defaults are TicketAgent(root), ReviewDiff(root) and DocumentLinkCheck(root)\n    async def explain(self) -> List[Path]:\n        - Asks TicketAgent.ask(config, AgentKind.EXPLAINER, <ID>, AppConfigFile().templates(*TEMPLATE_OWNER) / TEMPLATE_FILE, values, ExplanationAnswer).\n        - values: ticket=<ID>, ticket-file=docs/tickets/<ID>/TICKET.md, review-file=docs/tickets/<ID>/REVIEW.md, diff=ReviewDiff.text(own_files), and broken = NONE on the first attempt, then one \"- <file>:<line> <message>\" line per broken link of the attempt before.\n        - Checks both texts with links.broken(text, <ticket folder>/EXPLAIN_FILE or IMPLEMENTATION_FILE) before writing anything.\n        - Writes EXPLAIN.md and IMPLEMENTATION.md in the ticket's folder as UTF-8, each ending with one newline, adds EVENT to PROGRESS.md (TicketProgressFile.add_event) and returns [<EXPLAIN.md path>, <IMPLEMENTATION.md path>].\n        - An attempt whose answer is refused (SETicketAgentAnswerInvalid) or whose links do not resolve is asked again, up to ATTEMPTS_MAX.\n        - Raises SETicketIdInvalid, SETicketConfigRefused and SETicketModuleOff (TicketFlow), and SETicketToolMissing. It raises SETicketExplanationNoAnswer when no attempt gives a valid answer, and SETicketExplanationLinkBroken when links still do not resolve after ATTEMPTS_MAX; in both cases no document is written.\n        - It never logs the prompt, the answer or a document's text.\nExceptions in ticket_explanation_errors.py, the base first then sorted by name; each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE and is built (message, action):\n    class SETicketExplanationError(SETicketError)   (SETicketError from hscaffold.module.ticket.exception)\n    class SETicketExplanationLinkBroken(SETicketExplanationError)\n    class SETicketExplanationNoAnswer(SETicketExplanationError)\nexception/__init__.py re-exports the three in a sorted __all__.\nUsed:\n    - ExplanationAnswer (src/hscaffold/model/module/ticket/explanation/answer/answer.py): explain: str, implementation: str\n    - DocumentLinkCheck (src/hscaffold/module/ticket/done/check/link/link.py): broken(text: str, document: Path) -> List[DoneFailure]\n    - ReviewDiff.text(own_files) -> str (src/hscaffold/module/ticket/review/diff/diff.py)\n    - TicketAgent (src/hscaffold/module/ticket/agent/agent.py): ask(config, kind, ticket_id, template, values, answer) -> AnswerT",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests of the run writing the documents and checking again",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/run/explanation/test_explanation.py",
      "tests/module/ticket/run/stand_in_worker.py",
      "tests/module/ticket/run/exception/test_ticket_run_errors.py",
      "tests/module/ticket/run/run/test_waves.py",
      "tests/module/ticket/run/run/test_routing.py",
      "tests/module/ticket/run/tool/first.py",
      "tests/module/ticket/run/tool/second.py"
    ],
    "brief": "Write `TestRunExplanation` for `TicketRun`. Once the review approves, the run writes `REVIEW.md`, `EXPLAIN.md` and `IMPLEMENTATION.md`, every link in them resolves, the done check runs again, and the run stops awaiting the code review ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-14](docs/harness/rules/tkt-14.md), [NFR-PERF](docs/specs/05-non-functional/performance.md)).\n\n**Stand-in.** Change `tests/module/ticket/run/stand_in_worker.py` so that an `explainer` agent with no step left for its key answers the default object of the interface below and writes no file. A test can still give `steps[\"explain\"]`.\n\n**Tests.** The folder `tests/module/ticket/run/run/` holds 5 Python files, so the new test goes in `run/explanation/test_explanation.py`. Build it on `tests/module/ticket/run/helpers.py` (`a_ticket_run`, `a_ready_repository`, `a_task`, `TICKET`, `git`), imported by full path. The tests:\n\n1. A complete run writes the three documents, and every link in them resolves.\n2. The explainer is started once, after the reviewer.\n3. The done check runs again after the documents: the event `Done check: verdict reused` or `Done check:` comes after the explanation event in `PROGRESS.md`.\n4. The push line of the plan awaits the code review, and nothing is committed.\n5. An explainer answer with a broken link twice stops the run with `SETicketExplanationLinkBroken`, and the push line is not written.\n\n**Existing tests.** In `tests/module/ticket/run/exception/test_ticket_run_errors.py`, add `SETicketRunDoneFailed`. In `test_waves.py`, `test_routing.py`, `tool/first.py` and `tool/second.py`, change only what must now hold the explainer's run: an exact list of started agents, or a stand-in tool's answer to an `explainer` prompt.\n\nRun the runs through `asyncio.run`, and use no mocks.\n\nInterface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/run/run.py\nclass TicketRun(AsyncRunnable): the constructor TicketRun(root, ticket_id, console=None, adapter=None, load=None, limit=None, routing=None, logger=None), the constants and the attributes are unchanged\n    async def initialize(self) -> None: as today, but routing.check_available also lists AgentKind.EXPLAINER\n    async def run(self) -> None, after TicketReview(...).review() approves:\n        - await TicketExplanation(root, ticket_id, <own files>, console, TicketAgent(root, <the adapter routed for AgentKind.EXPLAINER>)).explain()\n        - then report = await DoneCheck(root, console).check(ticket_id)\n        - When report.passed is False, it logs at ERROR and raises SETicketRunDoneFailed, and the push line is not written.\n        - Otherwise PushApprovalGate(root, console).await_review(ticket_id), the DONE_LINE and ExitCode.SUCCESS, as today.\n        - New raises of run(): SETicketExplanationLinkBroken, SETicketExplanationNoAnswer, SETicketRunDoneFailed.\nModule: src/hscaffold/module/ticket/run/exception/ticket_run_errors.py\n    class SETicketRunDoneFailed(SETicketRunError): \"Raised when the done check after the explanation documents has not passed.\"; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE; built (message, action); sorted by name among the family after the base, and re-exported from hscaffold.module.ticket.run.exception in its sorted __all__.\nTest stand-in: tests/module/ticket/run/stand_in_worker.py StandInWorkerAdapter: when the prompt's agent is \"explainer\" and no step is left for its key (the prompt's task, \"explain\"), it answers {\"explain\": \"# Explanation of the ticket\\n\\nHow it works.\\n\", \"implementation\": \"# Implementation of the ticket\\n\\nWhy it is built this way.\\n\"} (no link) and writes no file.\nUsed:\n    - TicketExplanation (src/hscaffold/module/ticket/explanation/explanation.py): TicketExplanation(root, ticket_id, own_files, console=None, agent=None, diff=None, links=None, logger=None).explain() -> List[Path]; its prompt starts \"Agent: explainer\" / \"Ticket: <ID>\" / \"Task: explain\"\n    - DoneCheck(root, console).check(ticket_id) -> DoneReport, with passed and reused\n    - SETicketExplanationLinkBroken and SETicketExplanationNoAnswer from hscaffold.module.ticket.explanation.exception",
    "done_when": "`uv run pytest --collect-only tests/module/ticket/run -q` runs; the new tests fail only on the missing explanation step and `SETicketRunDoneFailed`, and the existing run tests that do not reach the explainer still pass.",
    "interface": "Module: src/hscaffold/module/ticket/run/run.py\nclass TicketRun(AsyncRunnable): the constructor TicketRun(root, ticket_id, console=None, adapter=None, load=None, limit=None, routing=None, logger=None), the constants and the attributes are unchanged\n    async def initialize(self) -> None: as today, but routing.check_available also lists AgentKind.EXPLAINER\n    async def run(self) -> None, after TicketReview(...).review() approves:\n        - await TicketExplanation(root, ticket_id, <own files>, console, TicketAgent(root, <the adapter routed for AgentKind.EXPLAINER>)).explain()\n        - then report = await DoneCheck(root, console).check(ticket_id)\n        - When report.passed is False, it logs at ERROR and raises SETicketRunDoneFailed, and the push line is not written.\n        - Otherwise PushApprovalGate(root, console).await_review(ticket_id), the DONE_LINE and ExitCode.SUCCESS, as today.\n        - New raises of run(): SETicketExplanationLinkBroken, SETicketExplanationNoAnswer, SETicketRunDoneFailed.\nModule: src/hscaffold/module/ticket/run/exception/ticket_run_errors.py\n    class SETicketRunDoneFailed(SETicketRunError): \"Raised when the done check after the explanation documents has not passed.\"; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE; built (message, action); sorted by name among the family after the base, and re-exported from hscaffold.module.ticket.run.exception in its sorted __all__.\nTest stand-in: tests/module/ticket/run/stand_in_worker.py StandInWorkerAdapter: when the prompt's agent is \"explainer\" and no step is left for its key (the prompt's task, \"explain\"), it answers {\"explain\": \"# Explanation of the ticket\\n\\nHow it works.\\n\", \"implementation\": \"# Implementation of the ticket\\n\\nWhy it is built this way.\\n\"} (no link) and writes no file.\nUsed:\n    - TicketExplanation (src/hscaffold/module/ticket/explanation/explanation.py): TicketExplanation(root, ticket_id, own_files, console=None, agent=None, diff=None, links=None, logger=None).explain() -> List[Path]; its prompt starts \"Agent: explainer\" / \"Ticket: <ID>\" / \"Task: explain\"\n    - DoneCheck(root, console).check(ticket_id) -> DoneReport, with passed and reused\n    - SETicketExplanationLinkBroken and SETicketExplanationNoAnswer from hscaffold.module.ticket.explanation.exception",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Parity tests of the review and verdict rows without their xfail marks",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/parity/review/test_done.py",
      "tests/e2e/parity/review/test_review.py"
    ],
    "brief": "Turn the parity tests of this ticket's rows from expected failures into plain tests, so that each one proves the engine's feature on a sample project ([REQ-T06-19](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), the [parity checklist](docs/technical/parity.md)).\n\nRemove the `@pytest.mark.xfail(...)` decorator, and only it, from these four tests:\n\n- In `tests/e2e/parity/review/test_done.py`: `TestDoneParity.test_a_passed_verdict_is_reused_while_the_code_is_unchanged` and `TestDoneParity.test_a_passed_verdict_is_void_once_the_code_it_judged_changes`.\n- In `tests/e2e/parity/review/test_review.py`: `TestReviewParity.test_a_confirm_review_reads_only_what_the_fixes_changed` and `TestReviewParity.test_a_complete_run_writes_how_the_ticket_works_and_why`.\n\nKeep their bodies, unless a body does not prove what its row says once the feature exists; then make the smallest change, and say why in the hand-off. These tests leave their marks, as `TICKET.md`'s assumptions say: `test_an_assertion_removed_to_pass_the_checks_is_reported`, `test_a_changed_image_folder_is_built_and_scanned` and `test_a_ticket_without_its_documents_is_not_committed` (T9.60).\n\nThe tests must pass on Windows, macOS and Linux. `tests/e2e/parity/check/test_repository.py` fails until `docs/technical/parity.md` moves the rows to `carried`, which another task does.\n\nInterface (the tests and the code meet on it): No new module. The parity tests call these public interfaces as they stand once the ticket is built:\n- DoneCheck(root, console).check(ticket_id, own_files=None) -> DoneReport (src/hscaffold/module/ticket/done/check/check.py). It reuses a passed verdict while the code is unchanged, and writes no evidence file again.\n- VerdictFile(git_dir, ticket, root=None).read() -> VerdictRecord (src/hscaffold/module/ticket/verdict/verdict.py), whose passed is False once the code it judged changed.\n- TicketRun(...).execute() through tests.module.ticket.run.helpers.a_ticket_run (src/hscaffold/module/ticket/run/run.py). It gives the confirm reviewer only the diff of the fixes, then writes EXPLAIN.md and IMPLEMENTATION.md in docs/tickets/<ID>/.",
    "done_when": "`uv run pytest --collect-only tests/e2e/parity/review -q` runs; the four tests are no longer marked `xfail`, and the three other `xfail` tests keep their marks.",
    "interface": "No new module. The parity tests call these public interfaces as they stand once the ticket is built:\n- DoneCheck(root, console).check(ticket_id, own_files=None) -> DoneReport (src/hscaffold/module/ticket/done/check/check.py). It reuses a passed verdict while the code is unchanged, and writes no evidence file again.\n- VerdictFile(git_dir, ticket, root=None).read() -> VerdictRecord (src/hscaffold/module/ticket/verdict/verdict.py), whose passed is False once the code it judged changed.\n- TicketRun(...).execute() through tests.module.ticket.run.helpers.a_ticket_run (src/hscaffold/module/ticket/run/run.py). It gives the confirm reviewer only the diff of the fixes, then writes EXPLAIN.md and IMPLEMENTATION.md in docs/tickets/<ID>/.",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "VerdictRecord holds the fingerprint of the code it judged",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/verdict/record/record.py",
      "src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py",
      "src/hscaffold/model/module/ticket/verdict/record/exception/__init__.py"
    ],
    "brief": "Add the fields `code`, `files` and `base_commit` to `VerdictRecord`, with their validators and exceptions, exactly as the interface says. A passed verdict is then bound to the code it judged, so that it can be reused while that code is unchanged and voided once it changes ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)).\n\nFollow the Pydantic models, Exceptions and Messages sections of `AGENT.md`:\n\n- One `validate_<field>` per field, in `mode=\"before\"`, with no `@classmethod`.\n- `None` becomes the default.\n- A `Field(description=...)` on each field.\n- The new `ClassVar` patterns go under `Attributes:`.\n- The exceptions are sorted by name after the base and re-exported in a sorted `__all__`.\n- The model never logs.\n\nA record written before this ticket, with none of the keys, still validates.\n\nInterface (the tests and the code meet on it): Module: src/hscaffold/model/module/ticket/verdict/record/record.py\n\nclass VerdictRecord(BaseModel)\n    model_config unchanged: extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True\n    TICKET_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"  (existing)\n    CODE_PATTERN: ClassVar[str] = r\"^[0-9a-f]{64}$\"\n    COMMIT_PATTERN: ClassVar[str] = r\"^[0-9a-f]{40}([0-9a-f]{24})?$\"\n    ticket: str  (existing, unchanged)\n    passed: bool  (existing, unchanged)\n    checks: List[VerdictCheck]  (existing, unchanged)\n    code: Optional[str] = Field(default=None, description=...)  key \"code\": the SHA-256 hexadecimal fingerprint of the code files the verdict judged, None when none was taken\n    files: List[str] = Field(default=[], description=...)  key \"files\": the relative POSIX paths the fingerprint covers, in the order given (a path ending in \"/\" is a folder)\n    base_commit: Optional[str] = Field(default=None, description=...)  key \"base-commit\": the commit the checked tree started at\n\n    @field_validator(\"code\", mode=\"before\") def validate_code(cls, value: Optional[JsonValue]) -> Optional[str]: None stays None; a str is stripped and must match CODE_PATTERN; anything else raises SEVerdictRecordInvalidCode\n    @field_validator(\"files\", mode=\"before\") def validate_files(cls, value: Optional[JsonValue]) -> List[str]: None becomes []; a list of non-empty str, each stripped, holding no backslash, not starting with \"/\" and with no \"..\" segment; anything else raises SEVerdictRecordInvalidFiles\n    @field_validator(\"base_commit\", mode=\"before\") def validate_base_commit(cls, value: Optional[JsonValue]) -> Optional[str]: None stays None; a str is stripped and must match COMMIT_PATTERN; anything else raises SEVerdictRecordInvalidBaseCommit\n    validate_ticket, validate_passed, validate_checks, validate_passed_and_checks and the property failing: unchanged\n\nExceptions: src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py adds, after its base SEInvalidVerdictRecordException(SEInvalidModelException) and sorted by name with the existing ones:\n    class SEVerdictRecordInvalidBaseCommit(SEInvalidVerdictRecordException)\n    class SEVerdictRecordInvalidCode(SEInvalidVerdictRecordException)\n    class SEVerdictRecordInvalidFiles(SEInvalidVerdictRecordException)\neach built (message, action), for example SEVerdictRecordInvalidCode(f\"Invalid code: {value!r}.\", \"Must be 64 lowercase hexadecimal characters.\"), and re-exported from hscaffold.model.module.ticket.verdict.record.exception in its sorted __all__.",
    "done_when": "`uv run pytest tests/model/module/ticket/verdict -n 2` and `uv run pytest tests/module/ticket/verdict -n 2 -k \"not void and not fingerprint\"` pass, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module: src/hscaffold/model/module/ticket/verdict/record/record.py\n\nclass VerdictRecord(BaseModel)\n    model_config unchanged: extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True\n    TICKET_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"  (existing)\n    CODE_PATTERN: ClassVar[str] = r\"^[0-9a-f]{64}$\"\n    COMMIT_PATTERN: ClassVar[str] = r\"^[0-9a-f]{40}([0-9a-f]{24})?$\"\n    ticket: str  (existing, unchanged)\n    passed: bool  (existing, unchanged)\n    checks: List[VerdictCheck]  (existing, unchanged)\n    code: Optional[str] = Field(default=None, description=...)  key \"code\": the SHA-256 hexadecimal fingerprint of the code files the verdict judged, None when none was taken\n    files: List[str] = Field(default=[], description=...)  key \"files\": the relative POSIX paths the fingerprint covers, in the order given (a path ending in \"/\" is a folder)\n    base_commit: Optional[str] = Field(default=None, description=...)  key \"base-commit\": the commit the checked tree started at\n\n    @field_validator(\"code\", mode=\"before\") def validate_code(cls, value: Optional[JsonValue]) -> Optional[str]: None stays None; a str is stripped and must match CODE_PATTERN; anything else raises SEVerdictRecordInvalidCode\n    @field_validator(\"files\", mode=\"before\") def validate_files(cls, value: Optional[JsonValue]) -> List[str]: None becomes []; a list of non-empty str, each stripped, holding no backslash, not starting with \"/\" and with no \"..\" segment; anything else raises SEVerdictRecordInvalidFiles\n    @field_validator(\"base_commit\", mode=\"before\") def validate_base_commit(cls, value: Optional[JsonValue]) -> Optional[str]: None stays None; a str is stripped and must match COMMIT_PATTERN; anything else raises SEVerdictRecordInvalidBaseCommit\n    validate_ticket, validate_passed, validate_checks, validate_passed_and_checks and the property failing: unchanged\n\nExceptions: src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py adds, after its base SEInvalidVerdictRecordException(SEInvalidModelException) and sorted by name with the existing ones:\n    class SEVerdictRecordInvalidBaseCommit(SEInvalidVerdictRecordException)\n    class SEVerdictRecordInvalidCode(SEInvalidVerdictRecordException)\n    class SEVerdictRecordInvalidFiles(SEInvalidVerdictRecordException)\neach built (message, action), for example SEVerdictRecordInvalidCode(f\"Invalid code: {value!r}.\", \"Must be 64 lowercase hexadecimal characters.\"), and re-exported from hscaffold.model.module.ticket.verdict.record.exception in its sorted __all__.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "DoneReport tells a reused verdict",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/done/report/report.py",
      "src/hscaffold/model/module/ticket/done/report/exception/done_report_exceptions.py",
      "src/hscaffold/model/module/ticket/done/report/exception/__init__.py"
    ],
    "brief": "Add the field `reused` to `DoneReport`, with `validate_reused` and `SEDoneReportInvalidReused`, as the interface says. The done check sets it when it reuses the verdict of the last passing run, the code being unchanged ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)).\n\nFollow the Pydantic models and Exceptions sections of `AGENT.md`: a `Field(description=...)`, a validator in `mode=\"before\"` that rejects an `int` as a boolean, `None` turned into the default, the exception sorted and re-exported, and no logging.\n\nInterface (the tests and the code meet on it): Module: src/hscaffold/model/module/ticket/done/report/report.py\n\nclass DoneReport(BaseModel)\n    model_config unchanged (extra=\"forbid\", frozen=True, validate_default=True, kebab-case aliases)\n    ticket: str; base: Optional[str] = None; changed: List[str] = []; verdicts: List[DoneVerdict]  (existing, unchanged)\n    reused: bool = Field(default=False, description=\"Whether the verdict of the last passing run was reused, the code being unchanged.\")  key \"reused\"\n    @field_validator(\"reused\", mode=\"before\") def validate_reused(cls, value: Optional[JsonValue]) -> bool: None becomes False; a bool is kept; anything else, an int included, raises SEDoneReportInvalidReused\n    every existing validator and property (passed, failed...) unchanged\n\nExceptions: src/hscaffold/model/module/ticket/done/report/exception/done_report_exceptions.py adds class SEDoneReportInvalidReused(SEInvalidDoneReportException), sorted by name after the base, built (message, action) like the others (f\"Invalid reused: {value!r}.\", \"Must be a boolean.\"), re-exported from hscaffold.model.module.ticket.done.report.exception in its sorted __all__.",
    "done_when": "`uv run pytest tests/model/module/ticket/done -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module: src/hscaffold/model/module/ticket/done/report/report.py\n\nclass DoneReport(BaseModel)\n    model_config unchanged (extra=\"forbid\", frozen=True, validate_default=True, kebab-case aliases)\n    ticket: str; base: Optional[str] = None; changed: List[str] = []; verdicts: List[DoneVerdict]  (existing, unchanged)\n    reused: bool = Field(default=False, description=\"Whether the verdict of the last passing run was reused, the code being unchanged.\")  key \"reused\"\n    @field_validator(\"reused\", mode=\"before\") def validate_reused(cls, value: Optional[JsonValue]) -> bool: None becomes False; a bool is kept; anything else, an int included, raises SEDoneReportInvalidReused\n    every existing validator and property (passed, failed...) unchanged\n\nExceptions: src/hscaffold/model/module/ticket/done/report/exception/done_report_exceptions.py adds class SEDoneReportInvalidReused(SEInvalidDoneReportException), sorted by name after the base, built (message, action) like the others (f\"Invalid reused: {value!r}.\", \"Must be a boolean.\"), re-exported from hscaffold.model.module.ticket.done.report.exception in its sorted __all__.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "The ExplanationAnswer model",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/explanation/__init__.py",
      "src/hscaffold/model/module/ticket/explanation/answer/__init__.py",
      "src/hscaffold/model/module/ticket/explanation/answer/answer.py",
      "src/hscaffold/model/module/ticket/explanation/answer/exception/__init__.py",
      "src/hscaffold/model/module/ticket/explanation/answer/exception/explanation_answer_exceptions.py"
    ],
    "brief": "Create the `ExplanationAnswer` model and its exceptions, as the interface says. It is the structured answer of the `explainer` agent: the Markdown of `EXPLAIN.md` and of `IMPLEMENTATION.md`, which the engine writes once the review approves ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-14](docs/harness/rules/tkt-14.md)).\n\nModel it on `src/hscaffold/model/module/ticket/review/answer/answer.py` and its exception package, following the Pydantic models, Exceptions, Docstrings and Imports sections of `AGENT.md`:\n\n- Only `hscaffold.model` and `hscaffold.core.exception` are imported.\n- The model never logs.\n- Google docstrings, with `Attributes:` listing `model_config` and both fields.\n- `from __future__ import annotations` first, and each import group under its comment.\n\nInterface (the tests and the code meet on it): Modules:\n- src/hscaffold/model/module/ticket/explanation/__init__.py (empty)\n- src/hscaffold/model/module/ticket/explanation/answer/__init__.py (empty)\n- src/hscaffold/model/module/ticket/explanation/answer/answer.py\n- src/hscaffold/model/module/ticket/explanation/answer/exception/__init__.py\n- src/hscaffold/model/module/ticket/explanation/answer/exception/explanation_answer_exceptions.py\n\nclass ExplanationAnswer(BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    explain: str = Field(description=\"The Markdown of EXPLAIN.md: how the ticket works, file by file.\")  required, key \"explain\"\n    implementation: str = Field(description=\"The Markdown of IMPLEMENTATION.md: each choice against its alternatives.\")  required, key \"implementation\"\n    @field_validator(\"explain\", mode=\"before\") def validate_explain(cls, value: JsonValue) -> str: a str, stripped, non-empty; anything else, None included, raises SEExplanationAnswerInvalidExplain\n    @field_validator(\"implementation\", mode=\"before\") def validate_implementation(cls, value: JsonValue) -> str: same rule, raises SEExplanationAnswerInvalidImplementation\n\nExceptions, in explanation_answer_exceptions.py, the base first then sorted by name, each built (message, action) such as (f\"Invalid explain: {value!r}.\", \"Must be a non-empty string.\"):\n    class SEInvalidExplanationAnswerException(SEInvalidModelException)   (SEInvalidModelException from hscaffold.core.exception)\n    class SEExplanationAnswerInvalidExplain(SEInvalidExplanationAnswerException)\n    class SEExplanationAnswerInvalidImplementation(SEInvalidExplanationAnswerException)\nexception/__init__.py re-exports the three in a sorted __all__; callers import them from hscaffold.model.module.ticket.explanation.answer.exception.",
    "done_when": "`uv run pytest tests/model/module/ticket/explanation -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Modules:\n- src/hscaffold/model/module/ticket/explanation/__init__.py (empty)\n- src/hscaffold/model/module/ticket/explanation/answer/__init__.py (empty)\n- src/hscaffold/model/module/ticket/explanation/answer/answer.py\n- src/hscaffold/model/module/ticket/explanation/answer/exception/__init__.py\n- src/hscaffold/model/module/ticket/explanation/answer/exception/explanation_answer_exceptions.py\n\nclass ExplanationAnswer(BaseModel)\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    explain: str = Field(description=\"The Markdown of EXPLAIN.md: how the ticket works, file by file.\")  required, key \"explain\"\n    implementation: str = Field(description=\"The Markdown of IMPLEMENTATION.md: each choice against its alternatives.\")  required, key \"implementation\"\n    @field_validator(\"explain\", mode=\"before\") def validate_explain(cls, value: JsonValue) -> str: a str, stripped, non-empty; anything else, None included, raises SEExplanationAnswerInvalidExplain\n    @field_validator(\"implementation\", mode=\"before\") def validate_implementation(cls, value: JsonValue) -> str: same rule, raises SEExplanationAnswerInvalidImplementation\n\nExceptions, in explanation_answer_exceptions.py, the base first then sorted by name, each built (message, action) such as (f\"Invalid explain: {value!r}.\", \"Must be a non-empty string.\"):\n    class SEInvalidExplanationAnswerException(SEInvalidModelException)   (SEInvalidModelException from hscaffold.core.exception)\n    class SEExplanationAnswerInvalidExplain(SEInvalidExplanationAnswerException)\n    class SEExplanationAnswerInvalidImplementation(SEInvalidExplanationAnswerException)\nexception/__init__.py re-exports the three in a sorted __all__; callers import them from hscaffold.model.module.ticket.explanation.answer.exception.",
    "wave": 2
  },
  {
    "id": "K16",
    "title": "The documents link check",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/module/ticket/done/check/link/__init__.py",
      "src/hscaffold/module/ticket/done/check/link/link.py"
    ],
    "brief": "Create `DocumentLinkCheck`, as the interface says. It checks that every link of a ticket's `REVIEW.md`, `EXPLAIN.md` and `IMPLEMENTATION.md` resolves, files and `#L` lines included. It gives the done check its `documents` verdict, and the explanation step uses it before it writes the documents ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [TKT-14](docs/harness/rules/tkt-14.md)).\n\nThe link pattern is a `ClassVar` (no module-level constant). Follow `AGENT.md`:\n\n- One class, its two banners and Google docstrings on every method.\n- The logger last.\n- `DEBUG` for decisions and `WARNING` for a document it cannot read.\n- `encoding=\"utf-8\"`.\n- Paths through `pathlib`, so that it behaves the same on Windows, macOS and Linux.\n- `match`/`case` where it branches on an enum.\n- It returns models, never a dictionary.\n\nInterface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/done/check/link/link.py (with an empty src/hscaffold/module/ticket/done/check/link/__init__.py)\nclass DocumentLinkCheck:\n    NAME: ClassVar[str] = \"documents\"\n    DOCUMENTS: ClassVar[Tuple[str, ...]] = (\"REVIEW.md\", \"EXPLAIN.md\", \"IMPLEMENTATION.md\")\n    root (Path), logger (Logger)\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    def broken(self, text: str, document: Path) -> List[DoneFailure]: one DoneFailure per Markdown link or image [label](target) of text whose target does not resolve, in order of appearance. Each failure has file = document relative to root as POSIX, line = the line in text (from 1) and message = f\"The link {target} does not resolve.\". Rules:\n        - A target with a scheme (http:, https:, mailto:...) and a target that is only \"#anchor\" are not checked.\n        - Surrounding \"<...>\" and a \"title\" are removed.\n        - The target resolves relative to document.parent; its file or folder must exist and stay inside root.\n        - A fragment #L<n> or #L<n>-L<m> also needs the file to hold at least that many lines; other fragments are not checked.\n        - document need not exist.\n    def verdict(self, folder: Path) -> Optional[DoneVerdict]: None when none of DOCUMENTS exists in folder. Otherwise DoneVerdict(name=NAME, status=DoneStatus.PASSED, exit_code=0) when every link of the existing documents resolves, or DoneVerdict(name=NAME, status=DoneStatus.FAILED, exit_code=1, failures=<the broken links of every existing document, in DOCUMENTS order>); evidence is None. The documents are read with encoding=\"utf-8\", and a document that cannot be read as UTF-8 is one failure on that file.\nModels used: DoneVerdict (hscaffold.model.module.ticket.done.verdict.verdict), DoneFailure (hscaffold.model.module.ticket.done.failure.failure: file, line, message), DoneStatus (hscaffold.model.module.ticket.done.enums).",
    "done_when": "`uv run pytest tests/module/ticket/done/check/link -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module: src/hscaffold/module/ticket/done/check/link/link.py (with an empty src/hscaffold/module/ticket/done/check/link/__init__.py)\nclass DocumentLinkCheck:\n    NAME: ClassVar[str] = \"documents\"\n    DOCUMENTS: ClassVar[Tuple[str, ...]] = (\"REVIEW.md\", \"EXPLAIN.md\", \"IMPLEMENTATION.md\")\n    root (Path), logger (Logger)\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    def broken(self, text: str, document: Path) -> List[DoneFailure]: one DoneFailure per Markdown link or image [label](target) of text whose target does not resolve, in order of appearance. Each failure has file = document relative to root as POSIX, line = the line in text (from 1) and message = f\"The link {target} does not resolve.\". Rules:\n        - A target with a scheme (http:, https:, mailto:...) and a target that is only \"#anchor\" are not checked.\n        - Surrounding \"<...>\" and a \"title\" are removed.\n        - The target resolves relative to document.parent; its file or folder must exist and stay inside root.\n        - A fragment #L<n> or #L<n>-L<m> also needs the file to hold at least that many lines; other fragments are not checked.\n        - document need not exist.\n    def verdict(self, folder: Path) -> Optional[DoneVerdict]: None when none of DOCUMENTS exists in folder. Otherwise DoneVerdict(name=NAME, status=DoneStatus.PASSED, exit_code=0) when every link of the existing documents resolves, or DoneVerdict(name=NAME, status=DoneStatus.FAILED, exit_code=1, failures=<the broken links of every existing document, in DOCUMENTS order>); evidence is None. The documents are read with encoding=\"utf-8\", and a document that cannot be read as UTF-8 is one failure on that file.\nModels used: DoneVerdict (hscaffold.model.module.ticket.done.verdict.verdict), DoneFailure (hscaffold.model.module.ticket.done.failure.failure: file, line, message), DoneStatus (hscaffold.model.module.ticket.done.enums).",
    "wave": 2
  },
  {
    "id": "K18",
    "title": "The review diff takes snapshots and gives the diff since a tree",
    "agent": "implementer",
    "depends_on": [
      "K07"
    ],
    "files": [
      "src/hscaffold/module/ticket/review/diff/diff.py"
    ],
    "brief": "Add `snapshot()` and `since()` to `ReviewDiff`, as the interface says. They let a confirm review read only what changed since the tree the last review saw ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-12](docs/harness/rules/tkt-12.md), [NFR-REL](docs/specs/05-non-functional/reliability-and-repeatability.md)).\n\n- The snapshot is built in a temporary index file, passed through the `environment` argument of `GitProcess.call`. That file lives below the Git directory, never in `/tmp` (TKT-27), and is removed in a `finally`, so that a failed run leaves nothing behind (NFR-REL-08).\n- The real index, the working tree, `HEAD` and the refs never change: update the class's `Notes:`.\n- Leave out the own paths that neither exist nor are tracked, so that `git add` gets no unmatched pathspec.\n- Follow `AGENT.md`: async methods after the sync ones, an `ERROR` log before a `raise`, a `WARNING` on the fallback of `since()`, and `type(error).__name__` rather than a message that could quote content.\n\nInterface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/review/diff/diff.py\nclass ReviewDiff:\n    NO_CHANGE: ClassVar[str] = \"No change.\"  (existing)\n    INDEX_FOLDER: ClassVar[str] = \"hscaffold\"\n    INDEX_PREFIX: ClassVar[str] = \".review-index.\"\n    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None: unchanged\n    def fingerprint(self, text: str) -> str: unchanged\n    async def text(self, own_files: Sequence[str]) -> str: unchanged\n    async def snapshot(self, own_files: Sequence[str]) -> str: the Git tree ID (hexadecimal) of HEAD with the own files as they are now in the working tree, new untracked ones included and deleted ones removed.\n        - It is built in a temporary index file: GIT_INDEX_FILE is set, through GitProcess's environment argument, to an absolute path made with tempfile.mkstemp in <git dir>/INDEX_FOLDER/ with prefix INDEX_PREFIX.\n        - The steps are read-tree HEAD (an empty index when HEAD has no commit), add -A -- <the own paths that exist or are tracked>, then write-tree.\n        - The temporary index is removed whatever happens; the real index, the working tree, HEAD and the refs never change.\n        - The same content gives the same ID.\n        - Raises SEGitError when Git fails.\n    async def since(self, tree: str, own_files: Sequence[str]) -> str: the diff from tree to snapshot(own_files), limited to the own files (git diff <tree> <new tree> -- <own files>), or NO_CHANGE when it is empty. When Git does not know tree as a tree object, it logs a WARNING and returns text(own_files).",
    "done_when": "`uv run pytest tests/module/ticket/review/diff -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module: src/hscaffold/module/ticket/review/diff/diff.py\nclass ReviewDiff:\n    NO_CHANGE: ClassVar[str] = \"No change.\"  (existing)\n    INDEX_FOLDER: ClassVar[str] = \"hscaffold\"\n    INDEX_PREFIX: ClassVar[str] = \".review-index.\"\n    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None: unchanged\n    def fingerprint(self, text: str) -> str: unchanged\n    async def text(self, own_files: Sequence[str]) -> str: unchanged\n    async def snapshot(self, own_files: Sequence[str]) -> str: the Git tree ID (hexadecimal) of HEAD with the own files as they are now in the working tree, new untracked ones included and deleted ones removed.\n        - It is built in a temporary index file: GIT_INDEX_FILE is set, through GitProcess's environment argument, to an absolute path made with tempfile.mkstemp in <git dir>/INDEX_FOLDER/ with prefix INDEX_PREFIX.\n        - The steps are read-tree HEAD (an empty index when HEAD has no commit), add -A -- <the own paths that exist or are tracked>, then write-tree.\n        - The temporary index is removed whatever happens; the real index, the working tree, HEAD and the refs never change.\n        - The same content gives the same ID.\n        - Raises SEGitError when Git fails.\n    async def since(self, tree: str, own_files: Sequence[str]) -> str: the diff from tree to snapshot(own_files), limited to the own files (git diff <tree> <new tree> -- <own files>), or NO_CHANGE when it is empty. When Git does not know tree as a tree object, it logs a WARNING and returns text(own_files).",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "The code fingerprint, the voided verdict and the record builder",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/ticket/verdict/fingerprint/__init__.py",
      "src/hscaffold/module/ticket/verdict/fingerprint/fingerprint.py",
      "src/hscaffold/module/ticket/verdict/verdict.py",
      "src/hscaffold/module/ticket/verdict/record/record.py"
    ],
    "brief": "Build the verdict package's part of the reuse and of the voided verdict, as the interface says. `CodeFingerprint` hashes the exact bytes of the code files. `VerdictFile.read()` voids a passed verdict once one byte of the code it judged changes, without rewriting the file. `VerdictRecordBuilder` gains `check()`, `verdict()` and the fingerprint arguments of `build()` ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), [NFR-REL](docs/specs/05-non-functional/reliability-and-repeatability.md)).\n\nFollow `AGENT.md`:\n\n- One class per file, with the two banners, sync methods before async ones in each.\n- The logger last and stored by the class itself.\n- Lazy log arguments, an `ERROR` log before each `raise`.\n- `encoding=\"utf-8\"` where text is read.\n- No content of a verdict or of a file is ever logged, only paths and counts.\n- Constants as `ClassVar` with `Attributes:`.\n\nThe digest must be the same on Windows, macOS and Linux: sort the relative POSIX paths and read the bytes.\n\nInterface (the tests and the code meet on it): Module A: src/hscaffold/module/ticket/verdict/fingerprint/fingerprint.py (with an empty src/hscaffold/module/ticket/verdict/fingerprint/__init__.py)\nclass CodeFingerprint:\n    ABSENT: ClassVar[str] = \"absent\"\n    root (Path), logger (Logger)\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    def files(self, paths: Sequence[str]) -> List[str]: each path is relative POSIX to root; a path ending in \"/\" is expanded to every file below it, recursively, as relative POSIX paths; the others are kept as given; each once; the result is sorted.\n    def digest(self, paths: Sequence[str]) -> str: the hexadecimal SHA-256 over, for each file of files(paths) in order, its relative POSIX path, then its exact bytes (read_bytes, no newline conversion) or ABSENT when it does not exist. The same files and bytes always give the same digest on Windows, macOS and Linux; one changed byte, an added file or a removed file changes it. Raises nothing for a missing file and never writes a file.\n\nModule B: src/hscaffold/module/ticket/verdict/verdict.py\nclass VerdictFile:  (FILE_NAME, FOLDER, PAGE_SIZE_ITEMS, TEMPORARY_PREFIX, TEMPORARY_SUFFIX unchanged)\n    def __init__(self, git_dir: Path, ticket: str, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None: root (attribute self.root) is the checkout the code files are read from, git_dir.parent when None\n    path (property), exists(), write(record) -> Path, page(), pages(), blockers(): unchanged\n    def changed(self, record: VerdictRecord) -> bool: True when record.code is not None and CodeFingerprint(self.root).digest(record.files) != record.code\n    def read(self) -> VerdictRecord: as today (raises SEVerdictFileMissing, SEVerdictFileUnreadable); when the record has passed and changed(record) is True, it returns the record with passed=False, logged at INFO as a void verdict, and the file on disk is not rewritten\n\nModule C: src/hscaffold/module/ticket/verdict/record/record.py\nclass VerdictRecordBuilder:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def status_of(self, verdict: DoneVerdict) -> CheckStatus: unchanged\n    def check(self, verdict: DoneVerdict, command: Sequence[str], output: Optional[str]) -> VerdictCheck: one check with the verdict's name, list(command), exit_code, status_of(verdict), output, reason and failures\n    def verdict(self, check: VerdictCheck) -> DoneVerdict: back to a verdict: CheckStatus.PASSED -> DoneStatus.PASSED, SKIPPED -> NOT_APPLICABLE, FAILED and TIMED_OUT -> FAILED; name, exit_code, reason and failures kept; evidence None\n    def build(self, report: DoneReport, commands: Mapping[str, Sequence[str]], outputs: Mapping[str, str], code: Optional[str] = None, files: Optional[Sequence[str]] = None, base_commit: Optional[str] = None) -> VerdictRecord: one check per verdict, in order, through check(); passed=report.passed; code, files (list, [] when None) and base_commit copied to the record\n\nModels used: VerdictRecord (src/hscaffold/model/module/ticket/verdict/record/record.py) with the new fields code: Optional[str] (64 lowercase hex), files: List[str] and base_commit: Optional[str] (key \"base-commit\", 40 or 64 lowercase hex); VerdictCheck, CheckStatus, DoneVerdict, DoneStatus and DoneReport as they are.",
    "done_when": "`uv run pytest tests/module/ticket/verdict -n 2`, `uv run pytest tests/model/module/ticket/verdict -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module A: src/hscaffold/module/ticket/verdict/fingerprint/fingerprint.py (with an empty src/hscaffold/module/ticket/verdict/fingerprint/__init__.py)\nclass CodeFingerprint:\n    ABSENT: ClassVar[str] = \"absent\"\n    root (Path), logger (Logger)\n    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None\n    def files(self, paths: Sequence[str]) -> List[str]: each path is relative POSIX to root; a path ending in \"/\" is expanded to every file below it, recursively, as relative POSIX paths; the others are kept as given; each once; the result is sorted.\n    def digest(self, paths: Sequence[str]) -> str: the hexadecimal SHA-256 over, for each file of files(paths) in order, its relative POSIX path, then its exact bytes (read_bytes, no newline conversion) or ABSENT when it does not exist. The same files and bytes always give the same digest on Windows, macOS and Linux; one changed byte, an added file or a removed file changes it. Raises nothing for a missing file and never writes a file.\n\nModule B: src/hscaffold/module/ticket/verdict/verdict.py\nclass VerdictFile:  (FILE_NAME, FOLDER, PAGE_SIZE_ITEMS, TEMPORARY_PREFIX, TEMPORARY_SUFFIX unchanged)\n    def __init__(self, git_dir: Path, ticket: str, root: Optional[Path] = None, logger: Optional[Logger] = None) -> None: root (attribute self.root) is the checkout the code files are read from, git_dir.parent when None\n    path (property), exists(), write(record) -> Path, page(), pages(), blockers(): unchanged\n    def changed(self, record: VerdictRecord) -> bool: True when record.code is not None and CodeFingerprint(self.root).digest(record.files) != record.code\n    def read(self) -> VerdictRecord: as today (raises SEVerdictFileMissing, SEVerdictFileUnreadable); when the record has passed and changed(record) is True, it returns the record with passed=False, logged at INFO as a void verdict, and the file on disk is not rewritten\n\nModule C: src/hscaffold/module/ticket/verdict/record/record.py\nclass VerdictRecordBuilder:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def status_of(self, verdict: DoneVerdict) -> CheckStatus: unchanged\n    def check(self, verdict: DoneVerdict, command: Sequence[str], output: Optional[str]) -> VerdictCheck: one check with the verdict's name, list(command), exit_code, status_of(verdict), output, reason and failures\n    def verdict(self, check: VerdictCheck) -> DoneVerdict: back to a verdict: CheckStatus.PASSED -> DoneStatus.PASSED, SKIPPED -> NOT_APPLICABLE, FAILED and TIMED_OUT -> FAILED; name, exit_code, reason and failures kept; evidence None\n    def build(self, report: DoneReport, commands: Mapping[str, Sequence[str]], outputs: Mapping[str, str], code: Optional[str] = None, files: Optional[Sequence[str]] = None, base_commit: Optional[str] = None) -> VerdictRecord: one check per verdict, in order, through check(); passed=report.passed; code, files (list, [] when None) and base_commit copied to the record\n\nModels used: VerdictRecord (src/hscaffold/model/module/ticket/verdict/record/record.py) with the new fields code: Optional[str] (64 lowercase hex), files: List[str] and base_commit: Optional[str] (key \"base-commit\", 40 or 64 lowercase hex); VerdictCheck, CheckStatus, DoneVerdict, DoneStatus and DoneReport as they are.",
    "wave": 3
  },
  {
    "id": "K19",
    "title": "Confirm reviews read only the diff of the fixes",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K18"
    ],
    "files": [
      "src/hscaffold/module/ticket/review/review.py"
    ],
    "brief": "Change `TicketReview.review()` so that each confirm review, after a fix round or on a re-run after a stop, reads only the diff since the tree the review before it saw, and records that tree in `ReviewRecord.tree`, as the interface says ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [REQ-T06-17](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-12](docs/harness/rules/tkt-12.md)).\n\nThe full review still reads the whole diff of the own files. Fix rounds, follow-ups, `REVIEW.md`, events and the stop with `SETicketReviewBlocked` are unchanged, and so are the lenses run at once through `ReviewPanel` (NFR-PERF-07). The reviewer keeps its read-only tools (NFR-SEC-06).\n\nUpdate the docstrings of `_ask` and `review` and the class's `Notes:`. The existing tests of `tests/module/ticket/review` must still pass unchanged.\n\nInterface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/review/review.py\nclass TicketReview(TicketFlow): the constants FIX_ROUNDS_MAX = 2, FULL_EVENT, CONFIRM_EVENT, APPROVED_EVENT and STOPPED_EVENT and the constructor TicketReview(root: Path, ticket_id: str, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console: Optional[TerminalConsole] = None, agent: Optional[ReviewAgent] = None, diff: Optional[ReviewDiff] = None, lenses: Optional[ReviewLensChoice] = None, logger: Optional[Logger] = None) are unchanged\n    async def review(self) -> ReviewRecord: the same raises as today.\n        - The full review reads ReviewDiff.text(own_files).\n        - Each confirm review reads ReviewDiff.since(<the tree the review before it saw>, own_files): after a fix round, the tree of the review just before. On a run whose saved record holds blocking findings, it is the saved record's tree, or the whole text(own_files) when that tree is None.\n        - Each review takes ReviewDiff.snapshot(own_files) of what it saw, and ReviewRecord.tree holds that Git tree ID (the field keeps its name and its type, Optional[str]).\n        - Modes, fix rounds, follow-ups, REVIEW.md, the events of PROGRESS.md and SETicketReviewBlocked are unchanged.\n    async def _ask(self, mode: ReviewMode, findings: List[ReviewFinding], progress: TicketProgressFile, lenses: List[ReviewLens], since: Optional[str]) -> Tuple[ReviewAnswer, str]: private; gives the merged answer and the tree ID the review saw\nUsed: ReviewDiff (src/hscaffold/module/ticket/review/diff/diff.py): text(own_files: Sequence[str]) -> str, snapshot(own_files: Sequence[str]) -> str, since(tree: str, own_files: Sequence[str]) -> str, NO_CHANGE; ReviewAgent.review(config, ticket_id, mode, diff, assumptions, findings) -> ReviewAnswer and for_lens(lens) -> ReviewAgent as today.",
    "done_when": "`uv run pytest tests/module/ticket/review -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module: src/hscaffold/module/ticket/review/review.py\nclass TicketReview(TicketFlow): the constants FIX_ROUNDS_MAX = 2, FULL_EVENT, CONFIRM_EVENT, APPROVED_EVENT and STOPPED_EVENT and the constructor TicketReview(root: Path, ticket_id: str, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console: Optional[TerminalConsole] = None, agent: Optional[ReviewAgent] = None, diff: Optional[ReviewDiff] = None, lenses: Optional[ReviewLensChoice] = None, logger: Optional[Logger] = None) are unchanged\n    async def review(self) -> ReviewRecord: the same raises as today.\n        - The full review reads ReviewDiff.text(own_files).\n        - Each confirm review reads ReviewDiff.since(<the tree the review before it saw>, own_files): after a fix round, the tree of the review just before. On a run whose saved record holds blocking findings, it is the saved record's tree, or the whole text(own_files) when that tree is None.\n        - Each review takes ReviewDiff.snapshot(own_files) of what it saw, and ReviewRecord.tree holds that Git tree ID (the field keeps its name and its type, Optional[str]).\n        - Modes, fix rounds, follow-ups, REVIEW.md, the events of PROGRESS.md and SETicketReviewBlocked are unchanged.\n    async def _ask(self, mode: ReviewMode, findings: List[ReviewFinding], progress: TicketProgressFile, lenses: List[ReviewLens], since: Optional[str]) -> Tuple[ReviewAnswer, str]: private; gives the merged answer and the tree ID the review saw\nUsed: ReviewDiff (src/hscaffold/module/ticket/review/diff/diff.py): text(own_files: Sequence[str]) -> str, snapshot(own_files: Sequence[str]) -> str, since(tree: str, own_files: Sequence[str]) -> str, NO_CHANGE; ReviewAgent.review(config, ticket_id, mode, diff, assumptions, findings) -> ReviewAnswer and for_lens(lens) -> ReviewAgent as today.",
    "wave": 3
  },
  {
    "id": "K20",
    "title": "The explanation documents of a ticket",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K14",
      "K16",
      "K18"
    ],
    "files": [
      "src/hscaffold/module/ticket/explanation/__init__.py",
      "src/hscaffold/module/ticket/explanation/explanation.py",
      "src/hscaffold/module/ticket/explanation/exception/__init__.py",
      "src/hscaffold/module/ticket/explanation/exception/ticket_explanation_errors.py",
      "src/hscaffold/conf/templates/ticket/explanation/explain.md"
    ],
    "brief": "Create `TicketExplanation`, its error family and its prompt template, as the interface says. Once the review approves, the `explainer` agent answers with the Markdown of `EXPLAIN.md` (how it works, file by file and line by line) and `IMPLEMENTATION.md` (each choice against its alternatives). The engine checks that every link resolves, then writes both documents in the ticket's folder ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-14](docs/harness/rules/tkt-14.md), [NFR-SEC](docs/specs/05-non-functional/security.md)).\n\n- Ask through `TicketAgent.ask`, which gives the agent read-only tools, as `ReviewAgent` does in `src/hscaffold/module/ticket/review/agent/agent.py`. Model the retry loop and the template filling on that class.\n- Write the template in the plain British English of the review templates, with the placeholders of the interface and its first three lines exactly as given. The stand-in tool of the tests reads `Agent:` and `Task:` from them.\n- Model the error family on `src/hscaffold/module/ticket/review/exception/ticket_review_errors.py`.\n- Follow `AGENT.md`: one class per file, the banners, the logger last, an `ERROR` log before each `raise`, messages through the `exception-and-log-messages` skill, and the documents written with `encoding=\"utf-8\"`. Never log the prompt, the answer or a document.\n\nInterface (the tests and the code meet on it): Modules:\n- src/hscaffold/module/ticket/explanation/__init__.py (empty)\n- src/hscaffold/module/ticket/explanation/explanation.py\n- src/hscaffold/module/ticket/explanation/exception/__init__.py\n- src/hscaffold/module/ticket/explanation/exception/ticket_explanation_errors.py\n- the template src/hscaffold/conf/templates/ticket/explanation/explain.md. Its first three lines are \"Agent: explainer\", \"Ticket: {{ticket}}\" and \"Task: explain\". Its placeholders are {{ticket}}, {{ticket-file}}, {{review-file}}, {{diff}} and {{broken}}. It asks for one JSON object {\"explain\": \"<Markdown of EXPLAIN.md>\", \"implementation\": \"<Markdown of IMPLEMENTATION.md>\"}, says that the tools are read-only and that every file and line is a relative link that resolves.\n\nclass TicketExplanation(TicketFlow):\n    TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"ticket\", \"explanation\")\n    TEMPLATE_FILE: ClassVar[str] = \"explain.md\"\n    EXPLAIN_FILE: ClassVar[str] = \"EXPLAIN.md\"\n    IMPLEMENTATION_FILE: ClassVar[str] = \"IMPLEMENTATION.md\"\n    ATTEMPTS_MAX: ClassVar[int] = 2\n    NONE: ClassVar[str] = \"None.\"\n    EVENT: ClassVar[str] = \"Explanation: EXPLAIN.md and IMPLEMENTATION.md written\"\n    attributes: ticket (str), own_files (List[str]), agent (TicketAgent), diff (ReviewDiff), links (DocumentLinkCheck), logger (Logger)\n    def __init__(self, root: Path, ticket_id: str, own_files: List[str], console: Optional[TerminalConsole] = None, agent: Optional[TicketAgent] = None, diff: Optional[ReviewDiff] = None, links: Optional[DocumentLinkCheck] = None, logger: Optional[Logger] = None) -> None: the defaults are TicketAgent(root), ReviewDiff(root) and DocumentLinkCheck(root)\n    async def explain(self) -> List[Path]:\n        - Asks TicketAgent.ask(config, AgentKind.EXPLAINER, <ID>, AppConfigFile().templates(*TEMPLATE_OWNER) / TEMPLATE_FILE, values, ExplanationAnswer).\n        - values: ticket=<ID>, ticket-file=docs/tickets/<ID>/TICKET.md, review-file=docs/tickets/<ID>/REVIEW.md, diff=ReviewDiff.text(own_files), and broken = NONE on the first attempt, then one \"- <file>:<line> <message>\" line per broken link of the attempt before.\n        - Checks both texts with links.broken(text, <ticket folder>/EXPLAIN_FILE or IMPLEMENTATION_FILE) before writing anything.\n        - Writes EXPLAIN.md and IMPLEMENTATION.md in the ticket's folder as UTF-8, each ending with one newline, adds EVENT to PROGRESS.md (TicketProgressFile.add_event) and returns [<EXPLAIN.md path>, <IMPLEMENTATION.md path>].\n        - An attempt whose answer is refused (SETicketAgentAnswerInvalid) or whose links do not resolve is asked again, up to ATTEMPTS_MAX.\n        - Raises SETicketIdInvalid, SETicketConfigRefused and SETicketModuleOff (TicketFlow), and SETicketToolMissing. It raises SETicketExplanationNoAnswer when no attempt gives a valid answer, and SETicketExplanationLinkBroken when links still do not resolve after ATTEMPTS_MAX; in both cases no document is written.\n        - It never logs the prompt, the answer or a document's text.\nExceptions in ticket_explanation_errors.py, the base first then sorted by name; each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE and is built (message, action):\n    class SETicketExplanationError(SETicketError)   (SETicketError from hscaffold.module.ticket.exception)\n    class SETicketExplanationLinkBroken(SETicketExplanationError)\n    class SETicketExplanationNoAnswer(SETicketExplanationError)\nexception/__init__.py re-exports the three in a sorted __all__.\nUsed:\n    - ExplanationAnswer (src/hscaffold/model/module/ticket/explanation/answer/answer.py): explain: str, implementation: str\n    - DocumentLinkCheck (src/hscaffold/module/ticket/done/check/link/link.py): broken(text: str, document: Path) -> List[DoneFailure]\n    - ReviewDiff.text(own_files) -> str (src/hscaffold/module/ticket/review/diff/diff.py)\n    - TicketAgent (src/hscaffold/module/ticket/agent/agent.py): ask(config, kind, ticket_id, template, values, answer) -> AnswerT",
    "done_when": "`uv run pytest tests/module/ticket/explanation -n 2`, `uv run pytest tests/model/module/ticket/explanation -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Modules:\n- src/hscaffold/module/ticket/explanation/__init__.py (empty)\n- src/hscaffold/module/ticket/explanation/explanation.py\n- src/hscaffold/module/ticket/explanation/exception/__init__.py\n- src/hscaffold/module/ticket/explanation/exception/ticket_explanation_errors.py\n- the template src/hscaffold/conf/templates/ticket/explanation/explain.md. Its first three lines are \"Agent: explainer\", \"Ticket: {{ticket}}\" and \"Task: explain\". Its placeholders are {{ticket}}, {{ticket-file}}, {{review-file}}, {{diff}} and {{broken}}. It asks for one JSON object {\"explain\": \"<Markdown of EXPLAIN.md>\", \"implementation\": \"<Markdown of IMPLEMENTATION.md>\"}, says that the tools are read-only and that every file and line is a relative link that resolves.\n\nclass TicketExplanation(TicketFlow):\n    TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"ticket\", \"explanation\")\n    TEMPLATE_FILE: ClassVar[str] = \"explain.md\"\n    EXPLAIN_FILE: ClassVar[str] = \"EXPLAIN.md\"\n    IMPLEMENTATION_FILE: ClassVar[str] = \"IMPLEMENTATION.md\"\n    ATTEMPTS_MAX: ClassVar[int] = 2\n    NONE: ClassVar[str] = \"None.\"\n    EVENT: ClassVar[str] = \"Explanation: EXPLAIN.md and IMPLEMENTATION.md written\"\n    attributes: ticket (str), own_files (List[str]), agent (TicketAgent), diff (ReviewDiff), links (DocumentLinkCheck), logger (Logger)\n    def __init__(self, root: Path, ticket_id: str, own_files: List[str], console: Optional[TerminalConsole] = None, agent: Optional[TicketAgent] = None, diff: Optional[ReviewDiff] = None, links: Optional[DocumentLinkCheck] = None, logger: Optional[Logger] = None) -> None: the defaults are TicketAgent(root), ReviewDiff(root) and DocumentLinkCheck(root)\n    async def explain(self) -> List[Path]:\n        - Asks TicketAgent.ask(config, AgentKind.EXPLAINER, <ID>, AppConfigFile().templates(*TEMPLATE_OWNER) / TEMPLATE_FILE, values, ExplanationAnswer).\n        - values: ticket=<ID>, ticket-file=docs/tickets/<ID>/TICKET.md, review-file=docs/tickets/<ID>/REVIEW.md, diff=ReviewDiff.text(own_files), and broken = NONE on the first attempt, then one \"- <file>:<line> <message>\" line per broken link of the attempt before.\n        - Checks both texts with links.broken(text, <ticket folder>/EXPLAIN_FILE or IMPLEMENTATION_FILE) before writing anything.\n        - Writes EXPLAIN.md and IMPLEMENTATION.md in the ticket's folder as UTF-8, each ending with one newline, adds EVENT to PROGRESS.md (TicketProgressFile.add_event) and returns [<EXPLAIN.md path>, <IMPLEMENTATION.md path>].\n        - An attempt whose answer is refused (SETicketAgentAnswerInvalid) or whose links do not resolve is asked again, up to ATTEMPTS_MAX.\n        - Raises SETicketIdInvalid, SETicketConfigRefused and SETicketModuleOff (TicketFlow), and SETicketToolMissing. It raises SETicketExplanationNoAnswer when no attempt gives a valid answer, and SETicketExplanationLinkBroken when links still do not resolve after ATTEMPTS_MAX; in both cases no document is written.\n        - It never logs the prompt, the answer or a document's text.\nExceptions in ticket_explanation_errors.py, the base first then sorted by name; each has EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE and is built (message, action):\n    class SETicketExplanationError(SETicketError)   (SETicketError from hscaffold.module.ticket.exception)\n    class SETicketExplanationLinkBroken(SETicketExplanationError)\n    class SETicketExplanationNoAnswer(SETicketExplanationError)\nexception/__init__.py re-exports the three in a sorted __all__.\nUsed:\n    - ExplanationAnswer (src/hscaffold/model/module/ticket/explanation/answer/answer.py): explain: str, implementation: str\n    - DocumentLinkCheck (src/hscaffold/module/ticket/done/check/link/link.py): broken(text: str, document: Path) -> List[DoneFailure]\n    - ReviewDiff.text(own_files) -> str (src/hscaffold/module/ticket/review/diff/diff.py)\n    - TicketAgent (src/hscaffold/module/ticket/agent/agent.py): ask(config, kind, ticket_id, template, values, answer) -> AnswerT",
    "wave": 3
  },
  {
    "id": "K24",
    "title": "READMEs of the ticket models and the models folder",
    "agent": "doc-writer",
    "depends_on": [
      "K12",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/README.md",
      "src/hscaffold/model/README.md"
    ],
    "brief": "Update the READMEs of the changed ticket models (TKT-29, using the `readme` skill in `.claude/skills/readme/`).\n\n**`src/hscaffold/model/module/ticket/README.md`** describes:\n\n- the new fields of `VerdictRecord` (`code`, `files`, `base-commit`), which bind a passed verdict to the code it judged;\n- `DoneReport.reused`;\n- the new `ExplanationAnswer`, the explainer's answer with the Markdown of `EXPLAIN.md` and `IMPLEMENTATION.md`;\n- their exceptions.\n\nKeep its tables, prose and Mermaid diagram in the existing shape. Base the text on [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md) and [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), and on the models as built.\n\n**`src/hscaffold/model/README.md`**: add or update only the rows that list the ticket models.\n\nDraw no graph and change no `.graphify/` folder. Write plain British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model` print nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "The done check reuses a passed verdict while the code is unchanged",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K13",
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/ticket/done/check/check.py"
    ],
    "brief": "Change `DoneCheck.check` so that it reuses the verdict of the last passing run while the code is unchanged, and then checks only the documents. One changed byte, a moved development branch or a failed last run runs every check again ([UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), [TKT-6](docs/harness/rules/tkt-6.md), [NFR-REL](docs/specs/05-non-functional/reliability-and-repeatability.md), [NFR-PERF](docs/specs/05-non-functional/performance.md)).\n\nAlso add `code_files()`, and a reuse line in `show()`. Keep every existing behaviour:\n\n- The merge verdict comes first.\n- A failing check raises nothing.\n- The tree is removed whatever happens.\n- The main checkout never moves.\n- The heavy slots stay as they are.\n\nAdd the new steps as private helpers under the Internal banner, with the async ones after the sync ones. Keep the class's `Notes:` up to date, and log the reuse decision at `DEBUG` and the reuse at `INFO`. The existing tests of `tests/module/ticket/done` must still pass unchanged, so a run with none of the three documents adds no `documents` verdict.\n\nInterface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/done/check/check.py\nclass DoneCheck(TicketFlow): the existing constants (EVIDENCE_FOLDER, MERGE_CHECK, EVENT, SLOT_FOLDER) and the constructor DoneCheck(root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) are unchanged\n    REUSED_EVENT: ClassVar[str] = \"Done check: verdict reused, {passed} passed, {failed} failed, {skipped} not applicable\"\n    def own_files(self, ticket_id: str) -> List[str]: unchanged\n    def code_files(self, ticket_id: str, own_files: Sequence[str]) -> List[str]: the own files that are neither the ticket's folder (docs/tickets/<ID>/) nor below it, in order\n    def show(self, report: DoneReport) -> None: as today, plus one line saying that the verdict was reused when report.reused\n    async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None) -> DoneReport: the same raises as today, in this order:\n        - Build the tree.\n        - When the tree has no conflict, take the fingerprint CodeFingerprint(root).digest(code_files) and the last record VerdictFile(<common Git dir>, ID).read(); a missing or unreadable file means there is no previous verdict, logged at WARNING when unreadable.\n        - The verdict is reused when that record has passed (read() already voids it when the code changed), its code equals the fingerprint, its files equal the code files and its base_commit equals tree.start_commit.\n        - Reused: no gate runs and no evidence file of a check is written again. report.verdicts is VerdictRecordBuilder().verdict(check) for each previous check but the one named DocumentLinkCheck.NAME, then the verdict DocumentLinkCheck(root).verdict(<ticket folder>) when it is not None; report.reused is True. The record written keeps every previous check unchanged (command, exit code, output) but the documents one, which is replaced, with the same code, files and base_commit, and passed=report.passed. The event is REUSED_EVENT.\n        - Not reused: every check runs as today, then the documents verdict is appended when it is not None. The record is built with code=<fingerprint>, files=<code files> and base_commit=tree.start_commit. The event is EVENT.\n        - The tree is removed whatever happens.\nUsed:\n    - CodeFingerprint (src/hscaffold/module/ticket/verdict/fingerprint/fingerprint.py): digest(paths: Sequence[str]) -> str\n    - VerdictFile(git_dir, ticket, root=None) (src/hscaffold/module/ticket/verdict/verdict.py): read() -> VerdictRecord, write(record) -> Path\n    - VerdictRecordBuilder (src/hscaffold/module/ticket/verdict/record/record.py): check(verdict, command, output) -> VerdictCheck, verdict(check) -> DoneVerdict, build(report, commands, outputs, code=None, files=None, base_commit=None) -> VerdictRecord\n    - DocumentLinkCheck (src/hscaffold/module/ticket/done/check/link/link.py): NAME == \"documents\", verdict(folder) -> Optional[DoneVerdict]\n    - DoneReport.reused: bool (default False)\n    - VerdictRecord.code: Optional[str], VerdictRecord.files: List[str], VerdictRecord.base_commit: Optional[str]",
    "done_when": "`uv run pytest tests/module/ticket/done -n 2`, `uv run pytest tests/module/ticket/verdict -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module: src/hscaffold/module/ticket/done/check/check.py\nclass DoneCheck(TicketFlow): the existing constants (EVIDENCE_FOLDER, MERGE_CHECK, EVENT, SLOT_FOLDER) and the constructor DoneCheck(root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) are unchanged\n    REUSED_EVENT: ClassVar[str] = \"Done check: verdict reused, {passed} passed, {failed} failed, {skipped} not applicable\"\n    def own_files(self, ticket_id: str) -> List[str]: unchanged\n    def code_files(self, ticket_id: str, own_files: Sequence[str]) -> List[str]: the own files that are neither the ticket's folder (docs/tickets/<ID>/) nor below it, in order\n    def show(self, report: DoneReport) -> None: as today, plus one line saying that the verdict was reused when report.reused\n    async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None) -> DoneReport: the same raises as today, in this order:\n        - Build the tree.\n        - When the tree has no conflict, take the fingerprint CodeFingerprint(root).digest(code_files) and the last record VerdictFile(<common Git dir>, ID).read(); a missing or unreadable file means there is no previous verdict, logged at WARNING when unreadable.\n        - The verdict is reused when that record has passed (read() already voids it when the code changed), its code equals the fingerprint, its files equal the code files and its base_commit equals tree.start_commit.\n        - Reused: no gate runs and no evidence file of a check is written again. report.verdicts is VerdictRecordBuilder().verdict(check) for each previous check but the one named DocumentLinkCheck.NAME, then the verdict DocumentLinkCheck(root).verdict(<ticket folder>) when it is not None; report.reused is True. The record written keeps every previous check unchanged (command, exit code, output) but the documents one, which is replaced, with the same code, files and base_commit, and passed=report.passed. The event is REUSED_EVENT.\n        - Not reused: every check runs as today, then the documents verdict is appended when it is not None. The record is built with code=<fingerprint>, files=<code files> and base_commit=tree.start_commit. The event is EVENT.\n        - The tree is removed whatever happens.\nUsed:\n    - CodeFingerprint (src/hscaffold/module/ticket/verdict/fingerprint/fingerprint.py): digest(paths: Sequence[str]) -> str\n    - VerdictFile(git_dir, ticket, root=None) (src/hscaffold/module/ticket/verdict/verdict.py): read() -> VerdictRecord, write(record) -> Path\n    - VerdictRecordBuilder (src/hscaffold/module/ticket/verdict/record/record.py): check(verdict, command, output) -> VerdictCheck, verdict(check) -> DoneVerdict, build(report, commands, outputs, code=None, files=None, base_commit=None) -> VerdictRecord\n    - DocumentLinkCheck (src/hscaffold/module/ticket/done/check/link/link.py): NAME == \"documents\", verdict(folder) -> Optional[DoneVerdict]\n    - DoneReport.reused: bool (default False)\n    - VerdictRecord.code: Optional[str], VerdictRecord.files: List[str], VerdictRecord.base_commit: Optional[str]",
    "wave": 4
  },
  {
    "id": "K21",
    "title": "The run writes the explanation documents and runs the done check again",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K17",
      "K19",
      "K20"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/run.py",
      "src/hscaffold/module/ticket/run/exception/ticket_run_errors.py",
      "src/hscaffold/module/ticket/run/exception/__init__.py",
      "tests/command/ticket/helpers.py",
      "tests/command/ticket/test_run.py",
      "tests/e2e/parity/run/test_fix.py",
      "tests/e2e/parity/run/test_wave.py",
      "tests/module/ticket/group/run/test_assignee.py",
      "tests/module/ticket/group/run/test_run.py",
      "tests/module/ticket/review/fix/test_fix.py",
      "tests/module/ticket/review/fix/test_routing.py",
      "tests/e2e/parity/start/test_rule.py"
    ],
    "brief": "Wire the explanation step into `TicketRun.run()` and add `SETicketRunDoneFailed`, as the interface says. Once the review approves, the explainer writes `EXPLAIN.md` and `IMPLEMENTATION.md`, the done check runs again (it reuses the verdict while the code is unchanged and checks only the documents), and only then does the run write the push line awaiting the code review ([UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [TKT-14](docs/harness/rules/tkt-14.md), [TKT-6](docs/harness/rules/tkt-6.md)).\n\n- Route the explainer with `_routed(AgentKind.EXPLAINER, self.adapter)`, as the reviewer is routed, and list `AgentKind.EXPLAINER` in `check_available`.\n- The run still commits and pushes nothing.\n- Update the `Raises:` of `run()` and the class's `Notes:`.\n- Follow `AGENT.md`'s Exceptions section for the new error: sorted in its family, and re-exported in the sorted `__all__`.\n- K21 now owns `tests/e2e/parity/start/test_rule.py` too. T9.57, which runs at the same time, removes `xfail` marks further down this file, so touch only the lines of the one test named here: in `test_tickets_with_their_own_files_run_at_once`, write `a_config()` (no language) to `harness.yaml` and commit it before the group run, as in the other group-run tests, so that the done check after the explanation can pass. Change nothing else in that file.\n\nInterface (the tests and the code meet on it): Module: src/hscaffold/module/ticket/run/run.py\nclass TicketRun(AsyncRunnable): the constructor TicketRun(root, ticket_id, console=None, adapter=None, load=None, limit=None, routing=None, logger=None), the constants and the attributes are unchanged\n    async def initialize(self) -> None: as today, but routing.check_available also lists AgentKind.EXPLAINER\n    async def run(self) -> None, after TicketReview(...).review() approves:\n        - await TicketExplanation(root, ticket_id, <own files>, console, TicketAgent(root, <the adapter routed for AgentKind.EXPLAINER>)).explain()\n        - then report = await DoneCheck(root, console).check(ticket_id)\n        - When report.passed is False, it logs at ERROR and raises SETicketRunDoneFailed, and the push line is not written.\n        - Otherwise PushApprovalGate(root, console).await_review(ticket_id), the DONE_LINE and ExitCode.SUCCESS, as today.\n        - New raises of run(): SETicketExplanationLinkBroken, SETicketExplanationNoAnswer, SETicketRunDoneFailed.\nModule: src/hscaffold/module/ticket/run/exception/ticket_run_errors.py\n    class SETicketRunDoneFailed(SETicketRunError): \"Raised when the done check after the explanation documents has not passed.\"; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE; built (message, action); sorted by name among the family after the base, and re-exported from hscaffold.module.ticket.run.exception in its sorted __all__.\nTest stand-in: tests/module/ticket/run/stand_in_worker.py StandInWorkerAdapter: when the prompt's agent is \"explainer\" and no step is left for its key (the prompt's task, \"explain\"), it answers {\"explain\": \"# Explanation of the ticket\\n\\nHow it works.\\n\", \"implementation\": \"# Implementation of the ticket\\n\\nWhy it is built this way.\\n\"} (no link) and writes no file.\nUsed:\n    - TicketExplanation (src/hscaffold/module/ticket/explanation/explanation.py): TicketExplanation(root, ticket_id, own_files, console=None, agent=None, diff=None, links=None, logger=None).explain() -> List[Path]; its prompt starts \"Agent: explainer\" / \"Ticket: <ID>\" / \"Task: explain\"\n    - DoneCheck(root, console).check(ticket_id) -> DoneReport, with passed and reused\n    - SETicketExplanationLinkBroken and SETicketExplanationNoAnswer from hscaffold.module.ticket.explanation.exception",
    "done_when": "`uv run pytest tests/module/ticket/run -n 2`, `uv run pytest tests/e2e/parity/review tests/e2e/parity/run -n 2` (but `tests/e2e/parity/check`, which waits for the parity page) and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module: src/hscaffold/module/ticket/run/run.py\nclass TicketRun(AsyncRunnable): the constructor TicketRun(root, ticket_id, console=None, adapter=None, load=None, limit=None, routing=None, logger=None), the constants and the attributes are unchanged\n    async def initialize(self) -> None: as today, but routing.check_available also lists AgentKind.EXPLAINER\n    async def run(self) -> None, after TicketReview(...).review() approves:\n        - await TicketExplanation(root, ticket_id, <own files>, console, TicketAgent(root, <the adapter routed for AgentKind.EXPLAINER>)).explain()\n        - then report = await DoneCheck(root, console).check(ticket_id)\n        - When report.passed is False, it logs at ERROR and raises SETicketRunDoneFailed, and the push line is not written.\n        - Otherwise PushApprovalGate(root, console).await_review(ticket_id), the DONE_LINE and ExitCode.SUCCESS, as today.\n        - New raises of run(): SETicketExplanationLinkBroken, SETicketExplanationNoAnswer, SETicketRunDoneFailed.\nModule: src/hscaffold/module/ticket/run/exception/ticket_run_errors.py\n    class SETicketRunDoneFailed(SETicketRunError): \"Raised when the done check after the explanation documents has not passed.\"; EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE; built (message, action); sorted by name among the family after the base, and re-exported from hscaffold.module.ticket.run.exception in its sorted __all__.\nTest stand-in: tests/module/ticket/run/stand_in_worker.py StandInWorkerAdapter: when the prompt's agent is \"explainer\" and no step is left for its key (the prompt's task, \"explain\"), it answers {\"explain\": \"# Explanation of the ticket\\n\\nHow it works.\\n\", \"implementation\": \"# Implementation of the ticket\\n\\nWhy it is built this way.\\n\"} (no link) and writes no file.\nUsed:\n    - TicketExplanation (src/hscaffold/module/ticket/explanation/explanation.py): TicketExplanation(root, ticket_id, own_files, console=None, agent=None, diff=None, links=None, logger=None).explain() -> List[Path]; its prompt starts \"Agent: explainer\" / \"Ticket: <ID>\" / \"Task: explain\"\n    - DoneCheck(root, console).check(ticket_id) -> DoneReport, with passed and reused\n    - SETicketExplanationLinkBroken and SETicketExplanationNoAnswer from hscaffold.module.ticket.explanation.exception",
    "wave": 5
  },
  {
    "id": "K22",
    "title": "The review and verdict rows of the parity checklist read carried",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K15",
      "K17",
      "K19",
      "K20",
      "K21"
    ],
    "files": [
      "docs/technical/parity.md"
    ],
    "brief": "Move this ticket's rows of the parity checklist from `failing` to `carried` ([REQ-T06-19](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)).\n\nIn `docs/technical/parity.md`, set the State to `carried` and the Engine feature to the class that proves each row, keeping the Test file and Test columns as they are:\n\n| Row | Engine feature |\n| --- | --- |\n| `TKT-6` | `hscaffold.module.ticket.done.check.check.DoneCheck` |\n| `.claude/scripts/tickets/checks.py` | `hscaffold.module.ticket.done.check.check.DoneCheck` |\n| `.claude/scripts/verification/verification.py` | `hscaffold.module.ticket.verdict.verdict.VerdictFile` |\n| `TKT-12` | `hscaffold.module.ticket.review.review.TicketReview` |\n| `TKT-14` | `hscaffold.module.ticket.explanation.explanation.TicketExplanation` |\n\nRemove those five bullets from \"The rows that fail today\". Change no other row, and follow the page's existing format: one row per line, plain British English, no em dash.",
    "done_when": "`uv run pytest tests/e2e/parity -n 2` passes, `tests/e2e/parity/check/test_repository.py` included.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K23",
    "title": "READMEs of the ticket module and the folders above it",
    "agent": "doc-writer",
    "depends_on": [
      "K15",
      "K16",
      "K17",
      "K18",
      "K19",
      "K20",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md",
      "src/hscaffold/module/README.md",
      "src/hscaffold/conf/README.md",
      "src/hscaffold/README.md"
    ],
    "brief": "Update the READMEs that describe the changed ticket module (TKT-29, using the `readme` skill in `.claude/skills/readme/`).\n\n**`src/hscaffold/module/ticket/README.md`** gets prose on how it works and its Mermaid diagram for:\n\n- the reuse of a passed verdict while the code is unchanged, with only the documents checked, and the verdict voided once one byte of the code changes (`CodeFingerprint`, `VerdictFile`, `DoneCheck`, `DocumentLinkCheck`);\n- the confirm-only review over the diff since the tree the last review saw (`ReviewDiff.snapshot` and `since`, `TicketReview`);\n- the explainer's `EXPLAIN.md` and `IMPLEMENTATION.md` (`TicketExplanation`), followed by the done check run again before the run stops awaiting the code review (`TicketRun`).\n\nBase the text on [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md) and [D63](docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md), and on the code as built.\n\n**The other READMEs.** Update `src/hscaffold/conf/README.md` where it lists the prompt templates (the new `templates/ticket/explanation/explain.md`). Update `src/hscaffold/module/README.md` and `src/hscaffold/README.md` only where they describe the ticket flow, the review or the done check. Leave a container folder's README unchanged when it holds no such text.\n\nDraw no graph and change no `.graphify/` folder. Write plain British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold` print nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
