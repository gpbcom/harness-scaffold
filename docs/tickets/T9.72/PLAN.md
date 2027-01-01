# 🎫 T9.72: The push run reuses the passing verdict of the ticket's own tree

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-32](../../specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md)
- [📜 D67](../../specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)
- [📝 UC-F5-05 Verify a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)
- [📝 UC-F5-08 Finish a ticket with one commit and its pull request](../../specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)
- [📏 BR-F5-07 A person reviews the code before the push](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)
- [📜 D47 v2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [Parity, speed-ups still to build](../../technical/parity.md#speed-ups-still-to-build)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.72 makes the push run reuse the last passing verdict. The reuse holds while the ticket's own files and the checks' own code are unchanged and the project's CI runs the whole suite on the merge. In that case the push run checks only the merge, the documents and the conventions. The plan has 16 tasks in four waves.

- **Wave 1: tests (K01 to K07).** One test task per behaviour:
  - the new `VerdictReuse` model and the new `VerdictRecord` fields (`suite`, `run`, `reuse`);
  - the new `suite` and `run` arguments of `VerdictRecordBuilder.build`;
  - `SuiteFingerprint`, which hashes the checks' own code;
  - `MergePipeline`, the conservative check of whether CI runs the whole suite on the merge;
  - `ConventionSelection`, the convention steps of the push run;
  - the `DoneCheck` push mode, criteria 1 to 9 in a new `tests/module/ticket/done/check/push/` folder, because `check/` holds 5 of 5 files, plus an update of the existing reuse tests;
  - the finish run, which now runs the done check as the push run.
- **Wave 2: code with no dependency on other new code (K08, K10, K11, K12).** The verdict models, `SuiteFingerprint`, `MergePipeline` and `ConventionSelection`.
- **Wave 3: code that uses wave 2 (K09, K13, K14).** The builder, the `DoneCheck` push mode, and `TicketFinish._check` passing `push=True` with a `MergePipeline` built on its Git host.
- **Wave 4: documents (K15, K16).** The two READMEs TKT-29 asks for and the parity page.

Every interface adds optional parameters or fields and renames or removes nothing, so every `changes` list is empty. The text of `REUSED_EVENT` is kept, and the new `REUSE_SOURCE` text is appended after it.

`check_plan.py` needs a task to own `src/hscaffold/module/ticket/README.md` and `src/hscaffold/model/module/ticket/README.md`, so K15 owns them.

## 🧐 Assumptions

- REQ-T06-32 is proposed, waiting for the owner's confirmation of its "(Proposed)" items: the definition of the checks' own code (criterion 6) and of the whole suite (criterion 8) are built as proposed.
- The specifications list the cases where the project's CI does not run the whole suite on the merge, but not how the engine detects them: when it cannot tell, the checks run again as today (D47).
- The roadmap names only paths of `src/hscaffold/` and `tests/` for this ticket, so the bootstrap harness's own push run (`.claude/`) is not changed.
- REQ-T06-32 criterion 6 (Proposed) is built as proposed. The checks' own code is the engine's version (PackageVersion, or 'unknown'), then each configured pack's id, interface version, toolchain and commands (name, arguments, working folder). It also covers harness.yaml, the .hscaffold/overrides/ folder, and the files of the tree's root and of each pack folder that match the pack's config_files() or mergeable_files() patterns, as the merged tree holds them. These patterns stand for the manifest, the lock file and the test configuration, and no list of file names is written in Python.
- The specifications do not say how the engine detects a pipeline that runs the whole suite on the merge. MergePipeline says yes only when all of these hold: git.host is not plain; the host adapter, when given, does not degrade pipeline_files (hosting features off); the merged tree holds a CI file of that host; every selected pack's test command appears in a job of it. Every other case, an unreadable CI file included, counts as 'cannot tell' and runs the checks again as today (D47, TICKET.md assumption 2). The whole suite (criterion 8, Proposed) is the test command of each pack the change calls for.
- The convention checks the push run still runs (criterion 4) are each pack's convention suite (tests/convention, PackRuleCatalog.TARGET_ROOT), run with the pack's test command after its install command. A pack without a convention suite (TypeScript today) gets no convention step in the push run, because its rules name the linter and criterion 1 forbids running a linter again.
- The specifications do not say what identifies 'the run' of criterion 9. Each done check run is named by its UTC time, '%Y%m%dT%H%M%S%fZ', written to VerdictRecord.run. A reused record names the original full run in reuse.run, and the commit of the base branch the merge was checked onto (the built tree's start commit) in reuse.merge-commit.
- A verdict with no suite fingerprint or no run ID, as written before T9.72, is never reused, so the first push run after the upgrade runs every check (criterion 7).
- Outside the push run, the reuse also requires an unchanged suite fingerprint. This is stricter than today, and the existing rule of an unchanged start commit is kept. In the push run, a reuse always checks the merge, the conventions and the documents again, even when the base did not move.
- The fixup flow (TicketFixup) and the bootstrap harness (.claude/) keep today's done check: only TicketFinish, the run after the push approval, calls the check with push=True (TICKET.md assumption 3).
- REUSED_EVENT keeps its text and a new REUSE_SOURCE is appended to it, and DoneCheck and VerdictRecordBuilder gain only optional arguments. So no public name changes for its callers, and the importers (module/ticket/run/run.py, module/ticket/review/fix/fix.py) need no change.
- TKT-29 and check_plan.py require an owner for src/hscaffold/module/ticket/README.md and src/hscaffold/model/module/ticket/README.md, so K15 owns them.
- MergePipeline goes in src/hscaffold/module/ticket/push/pipeline/, which the roadmap names. Its tests mirror it in tests/module/ticket/push/pipeline/, a folder the roadmap's list of test areas leaves out and no open ticket holds.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08), [K10](#k10), [K11](#k11), [K12](#k12) | 4 of 4 |
| 3 | [K09](#k09) | 1 of 1 |
| 4 | [K13](#k13) | 1 of 1 |
| 5 | [K14](#k14) | 1 of 1 |
| 6 | [K15](#k15), [K16](#k16) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the VerdictReuse model and the new VerdictRecord fields | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Tests of the suite and run arguments of VerdictRecordBuilder.build | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests of SuiteFingerprint, the fingerprint of the checks' own code | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K04](#k04) Tests of MergePipeline, whether CI runs the whole suite on the merge | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K05](#k05) Tests of ConventionSelection, the convention steps of the push run | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K06](#k06) Tests of the push mode of DoneCheck (REQ-T06-32 criteria 1 to 9) | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K07](#k07) Tests of the finish run as the push run | 🧪 test-writer | none | [K14](#k14) |
| 2 | [K08](#k08) VerdictReuse model and the suite, run and reuse fields of VerdictRecord | 🐍 implementer | [K01](#k01) | [K09](#k09), [K13](#k13), [K15](#k15) |
| 2 | [K10](#k10) SuiteFingerprint, the fingerprint of the checks' own code | 🐍 implementer | [K03](#k03) | [K13](#k13), [K15](#k15) |
| 2 | [K11](#k11) MergePipeline, whether the project's CI runs the whole suite on the merge | 🐍 implementer | [K04](#k04) | [K13](#k13), [K14](#k14), [K15](#k15) |
| 2 | [K12](#k12) ConventionSelection, the convention steps of the push run | 🐍 implementer | [K05](#k05) | [K13](#k13), [K15](#k15) |
| 3 | [K09](#k09) VerdictRecordBuilder.build writes the suite and the run | 🐍 implementer | [K02](#k02), [K08](#k08) | [K13](#k13), [K15](#k15) |
| 4 | [K13](#k13) The push mode of DoneCheck: reuse the passing verdict of the ticket's own tree | 🐍 implementer | [K06](#k06), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | [K14](#k14), [K15](#k15), [K16](#k16) |
| 5 | [K14](#k14) The finish runs the done check as the push run | 🐍 implementer | [K07](#k07), [K11](#k11), [K13](#k13) | [K15](#k15), [K16](#k16) |
| 6 | [K15](#k15) READMEs of the ticket module and of its models | 📝 doc-writer | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | none |
| 6 | [K16](#k16) Parity page: the push-run speed-up is built | 📝 doc-writer | [K13](#k13), [K14](#k14) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the VerdictReuse model and the new VerdictRecord fields"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the suite and run arguments of VerdictRecordBuilder.build"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of SuiteFingerprint, the fingerprint of the checks' own code"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of MergePipeline, whether CI runs the whole suite on the merge"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of ConventionSelection, the convention steps of the push run"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the push mode of DoneCheck (REQ-T06-32 criteria 1 to 9)"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the finish run as the push run"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>VerdictReuse model and the suite, run and reuse fields of VerdictRecord"]:::implementer
    K10["K10 · 🐍 implementer<br/>SuiteFingerprint, the fingerprint of the checks' own code"]:::implementer
    K11["K11 · 🐍 implementer<br/>MergePipeline, whether the project's CI runs the whole suite on the merge"]:::implementer
    K12["K12 · 🐍 implementer<br/>ConventionSelection, the convention steps of the push run"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>VerdictRecordBuilder.build writes the suite and the run"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K13["K13 · 🐍 implementer<br/>The push mode of DoneCheck: reuse the passing verdict of the ticket's own tree"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K14["K14 · 🐍 implementer<br/>The finish runs the done check as the push run"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K15["K15 · 📝 doc-writer<br/>READMEs of the ticket module and of its models"]:::doc_writer
    K16["K16 · 📝 doc-writer<br/>Parity page: the push-run speed-up is built"]:::doc_writer
  end
  K01 --> K08
  K03 --> K10
  K04 --> K11
  K05 --> K12
  K02 --> K09
  K08 --> K09
  K06 --> K13
  K08 --> K13
  K09 --> K13
  K10 --> K13
  K11 --> K13
  K12 --> K13
  K07 --> K14
  K11 --> K14
  K13 --> K14
  K08 --> K15
  K09 --> K15
  K10 --> K15
  K11 --> K15
  K12 --> K15
  K13 --> K15
  K14 --> K15
  K13 --> K16
  K14 --> K16
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the VerdictReuse model and the new VerdictRecord fields

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/module/ticket/verdict/reuse/test_reuse.py`
- `tests/model/module/ticket/verdict/record/test_record.py`

**Done when:** `uv run ruff check tests/model/module/ticket/verdict` and `uv run ruff format --check` on the two files pass, and `uv run pytest tests/model/module/ticket/verdict/reuse tests/model/module/ticket/verdict/record -n 2` fails only because the pinned module, fields or exceptions do not exist yet (it passes once K08 is done).

**Brief:**

Write the tests of the verdict models of the push run (REQ-T06-32 criterion 9: a reused verdict says in the verdict file that it was reused, from which run, and onto which commit of the base branch the merge was checked). Specifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, UC-F5-05 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md.

1. Create tests/model/module/ticket/verdict/reuse/test_reuse.py with one class TestVerdictReuse holding the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Both fields are required, so test_defaults and test_none_becomes_the_default assert that a missing or None field raises the field's exception. Parametrise the bad values: a run that is not a string, empty, or not in the RUN_PATTERN shape, a merge commit that is not 40 or 64 lowercase hexadecimal characters, and a bool for either field. Assert the exact exception (pytest.raises(SEVerdictReuseInvalidRun)...). test_round_trip goes through model_dump(mode="json"), checks the key "merge-commit", then goes back through model_validate.
2. Extend tests/model/module/ticket/verdict/record/test_record.py, which has one TestVerdictRecord class. Keep every existing test and add cases for suite, run and reuse:
   - the defaults are None;
   - valid values are kept, stripped;
   - bad values raise SEVerdictRecordInvalidSuite, SEVerdictRecordInvalidRun or SEVerdictRecordInvalidReuse;
   - reuse accepts a dict of VerdictReuse's kebab-case keys;
   - the round trip keeps all three.

Rules: AGENT.md "Tests" (no __init__.py, one Test&lt;Subject> class per file, test names written as sentences, no mocks). Import the exceptions from their packages (hscaffold.model.module.ticket.verdict.reuse.exception, hscaffold.model.module.ticket.verdict.record.exception).

Interface (the tests and the code meet on it): Module hscaffold.model.module.ticket.verdict.reuse.reuse (file src/hscaffold/model/module/ticket/verdict/reuse/reuse.py):
class VerdictReuse(BaseModel):
    RUN_PATTERN: ClassVar[str] = r"^\d{8}T\d{12}Z$"  # a done-check run ID: its UTC time written with "%Y%m%dT%H%M%S%fZ", such as "20270101T120000123456Z"
    COMMIT_PATTERN: ClassVar[str] = r"^[0-9a-f]{40}([0-9a-f]{24})?$"
    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)
    run: str = Field(description=...)  # required: the run whose passing verdict was reused, stripped
    merge_commit: str = Field(description=...)  # required, JSON key "merge-commit": the commit of the base branch the merge was checked onto, stripped
    @field_validator("run", mode="before") validate_run(cls, value: JsonValue) -> str: raises SEVerdictReuseInvalidRun when the value is not a str (a bool included) or does not match RUN_PATTERN once stripped
    @field_validator("merge_commit", mode="before") validate_merge_commit(cls, value: JsonValue) -> str: raises SEVerdictReuseInvalidMergeCommit when the value is not a str or does not match COMMIT_PATTERN once stripped

Package hscaffold.model.module.ticket.verdict.reuse.exception (file src/hscaffold/model/module/ticket/verdict/reuse/exception/verdict_reuse_exceptions.py, re-exported by exception/__init__.py in a sorted __all__):
    class SEInvalidVerdictReuseException(SEInvalidModelException)  # SEInvalidModelException from hscaffold.core.exception
    class SEVerdictReuseInvalidMergeCommit(SEInvalidVerdictReuseException)
    class SEVerdictReuseInvalidRun(SEInvalidVerdictReuseException)
    Each is built with two arguments, the message then the action, as SEVerdictRecordInvalidTicket is.

Module hscaffold.model.module.ticket.verdict.record.record: class VerdictRecord(BaseModel). Its ClassVars (TICKET_PATTERN, CODE_PATTERN, COMMIT_PATTERN), fields (ticket: str, passed: bool, checks: List[VerdictCheck], code: Optional[str] = None, files: List[str] = [], base_commit: Optional[str] = None), validators and property failing stay unchanged. After base_commit it gains:
    suite: Optional[str] = None  # the SHA-256 of the checks' own code. validate_suite (mode="before") returns None for None, else the stripped value, and raises SEVerdictRecordInvalidSuite when it is not a str matching CODE_PATTERN
    run: Optional[str] = None  # the ID of the done-check run that wrote the record. validate_run (mode="before") returns None for None, else the stripped value, and raises SEVerdictRecordInvalidRun when it is not a str matching VerdictReuse.RUN_PATTERN
    reuse: Optional[VerdictReuse] = None  # None when the checks ran, else where the verdict was reused from. validate_reuse (mode="before") accepts None, a VerdictReuse or a dict of its keys. It raises SEVerdictRecordInvalidReuse on any other value, and on a dict that VerdictReuse refuses (ValidationError or SEInvalidModelException, re-raised with from error)
    JSON keys: "suite", "run", and "reuse" holding {"run", "merge-commit"}.

Package hscaffold.model.module.ticket.verdict.record.exception: adds to its sorted __all__ three new classes of verdict_record_exceptions.py, each a subclass of SEInvalidVerdictRecordException and built with (message, action): SEVerdictRecordInvalidReuse, SEVerdictRecordInvalidRun, SEVerdictRecordInvalidSuite.

### <a id="k02"></a>K02: Tests of the suite and run arguments of VerdictRecordBuilder.build

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/verdict/record/test_record.py`

**Done when:** `uv run ruff check tests/module/ticket/verdict/record/test_record.py` passes, and `uv run pytest tests/module/ticket/verdict/record -n 2` fails only on the missing suite and run arguments (it passes once K08 and K09 are done).

**Brief:**

Extend the tests of VerdictRecordBuilder in tests/module/ticket/verdict/record/test_record.py, which has one TestVerdictRecordBuilder class or the existing Test class. Keep every existing test. Add tests that build() copies the new suite and run arguments into the record and always leaves reuse at None, that both default to None, and that a bad suite or run raises SEVerdictRecordInvalidSuite or SEVerdictRecordInvalidRun. Use a real DoneReport and DoneVerdict, as the existing tests do. This serves REQ-T06-32 criteria 6 and 9 (the record keeps the fingerprint of the checks' own code and the run that wrote it).

Specifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, UC-F5-05 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md. Rules: AGENT.md "Tests".

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.verdict.record.record: class VerdictRecordBuilder. __init__(self, logger: Optional[Logger] = None), status_of, check and verdict stay unchanged. build gains two arguments:
    def build(self, report: DoneReport, commands: Mapping[str, Sequence[str]], outputs: Mapping[str, str], code: Optional[str] = None, files: Optional[Sequence[str]] = None, base_commit: Optional[str] = None, suite: Optional[str] = None, run: Optional[str] = None) -> VerdictRecord
    It returns the same record as today, plus VerdictRecord.suite == suite and VerdictRecord.run == run, with VerdictRecord.reuse None. It raises what VerdictRecord raises on a bad suite or run: SEVerdictRecordInvalidSuite, SEVerdictRecordInvalidRun (package hscaffold.model.module.ticket.verdict.record.exception).

Built on VerdictRecord (hscaffold.model.module.ticket.verdict.record.record), whose new fields are suite: Optional[str] (64 lowercase hexadecimal characters), run: Optional[str] (pattern r"^\d{8}T\d{12}Z$", such as "20270101T120000123456Z") and reuse: Optional[VerdictReuse]. VerdictReuse is in hscaffold.model.module.ticket.verdict.reuse.reuse, with fields run and merge_commit. DoneReport is in hscaffold.model.module.ticket.done.report.report and DoneVerdict in hscaffold.model.module.ticket.done.verdict.verdict.

### <a id="k03"></a>K03: Tests of SuiteFingerprint, the fingerprint of the checks' own code

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/verdict/fingerprint/suite/test_suite.py`

**Done when:** `uv run ruff check tests/module/ticket/verdict/fingerprint/suite` passes, and `uv run pytest tests/module/ticket/verdict/fingerprint/suite -n 2` fails only because hscaffold.module.ticket.verdict.fingerprint.suite.suite does not exist yet (it passes once K10 is done).

**Brief:**

Create tests/module/ticket/verdict/fingerprint/suite/test_suite.py with one TestSuiteFingerprint class. It tests the fingerprint of the checks' own code, which REQ-T06-32 criterion 6 (Proposed) defines: the engine's version, the version of each language pack and the commands of its checks, harness.yaml with its overrides, and the project's root files that configure a run (its manifest, its lock file and its test configuration) as the tree holds them.

Build a real sample tree in tmp_path: a harness.yaml with the Python pack, a pyproject.toml, a uv.lock and a src file. Use the real PackSet. For another engine version, pass a PackageVersion subclass whose read() returns a fixed text, a stand-in rather than a mock. Test that:
- the digest is 64 lowercase hexadecimal characters, and the same for the same tree;
- it changes when one byte of harness.yaml, of a file below .hscaffold/overrides/, of pyproject.toml or of uv.lock changes;
- it changes with another engine version;
- it changes with another toolchain or command of the pack;
- it does not change when src/feature.py changes;
- files(config) lists harness.yaml and .hscaffold/overrides/ and the existing root files that match, sorted;
- a PackageVersion whose read() raises PackageNotFoundError gives a digest and raises nothing.

The tests run on Windows, macOS and Linux: write bytes, not text with platform line endings.

Specifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, UC-F5-05 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, Platforms docs/specs/05-non-functional/platforms.md. Rules: AGENT.md "Tests". A coroutine, if any, runs through asyncio.run.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.verdict.fingerprint.suite.suite (file src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py):
class SuiteFingerprint:
    HARNESS_FILE: ClassVar[str] = "harness.yaml"
    OVERRIDES_FOLDER: ClassVar[str] = ".hscaffold/overrides/"
    UNKNOWN_VERSION: ClassVar[str] = "unknown"
    def __init__(self, tree: Path, packs: Optional[PackSet] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None  # packs defaults to PackSet(), version to PackageVersion()
    def files(self, config: HarnessConfig) -> List[str]
        Gives the relative POSIX paths the digest covers, sorted, each once:
        - HARNESS_FILE and OVERRIDES_FOLDER (a folder, ending in "/"), always listed;
        - each existing file directly in the tree's root, or directly in a folder of PackSet.folders(config, pack) of a pack of PackSet.packs(config), whose relative path matches (PurePosixPath.match) one of pack.config_files() or the pattern of one of pack.mergeable_files() (MergeableFile.pattern).
    def digest(self, config: HarnessConfig) -> str
        Gives the hexadecimal SHA-256 (64 lowercase characters) of, in this order:
        - the engine's version: PackageVersion.read(), or UNKNOWN_VERSION when it raises PackageNotFoundError;
        - for each pack of PackSet.packs(config), in order: describe().id, describe().interface_version, PackSet.toolchain(config, pack), then the name, arguments and working_folder of each command of pack.commands(toolchain);
        - CodeFingerprint(tree).digest(self.files(config)).
        Raises nothing of its own. The same inputs give the same digest on every platform. One changed byte of a covered file, another engine version or another command of a pack gives another digest. A change to a file it does not cover gives the same digest.
Built on:
- PackSet (hscaffold.module.setup.generation.pack.set): packs(config) -> List[LanguagePack], toolchain(config, pack) -> str, folders(config, pack) -> List[str];
- LanguagePack (hscaffold.extension.pack.pack): describe() -> PackDescription with id and interface_version, commands(toolchain) -> List[ToolchainCommand] with name, arguments and working_folder, config_files() -> List[str], mergeable_files() -> List[MergeableFile] with pattern;
- PackageVersion (hscaffold.core.terminal.version.version): read() -> str, which raises PackageNotFoundError;
- CodeFingerprint (hscaffold.module.ticket.verdict.fingerprint.fingerprint): digest(paths: Sequence[str]) -> str;
- HarnessConfig (hscaffold.model.core.config.harness.config.config).

### <a id="k04"></a>K04: Tests of MergePipeline, whether CI runs the whole suite on the merge

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/push/pipeline/test_pipeline.py`

**Done when:** `uv run ruff check tests/module/ticket/push/pipeline` passes, and `uv run pytest tests/module/ticket/push/pipeline -n 2` fails only because hscaffold.module.ticket.push.pipeline.pipeline does not exist yet (it passes once K11 is done).

**Brief:**

Create tests/module/ticket/push/pipeline/test_pipeline.py with one TestMergePipeline class. MergePipeline decides whether the project's pipeline runs the whole suite on the merge before it merges. D67 and REQ-T06-32 make the reuse of a verdict after a moved base branch depend on it. D47 says that when the engine cannot tell, today's behaviour is kept, so every doubtful case must give False.

Use real HarnessConfig values (git.host github, gitlab, bitbucket and plain), real CI files written in tmp_path (.github/workflows/ci.yml, .gitlab-ci.yml, bitbucket-pipelines.yml) and real DonePack and DoneStep values whose test step runs, for example, ["uv", "run", "pytest"]. Cases:
- a plain host is False;
- no CI file is False;
- a CI file with no job running the test command is False, as when an override removed the test job;
- an unparsable or empty CI file is False and raises nothing;
- a host stand-in whose pipeline_files returns a Degradation is False. Write the stand-in as a small GitHostAdapter subclass in its own file only if you need one, and list it as your blocked_by if it needs a file this task does not own;
- a CI file whose job runs the test command of each selected pack is True;
- two packs with only one covered is False;
- a selection without a test step is True once a CI file exists.

Specifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md (criterion 8), D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md, UC-F5-08 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md. Rules: AGENT.md "Tests", no unittest.mock.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.push.pipeline.pipeline (file src/hscaffold/module/ticket/push/pipeline/pipeline.py):
class MergePipeline:
    TEST: ClassVar[str] = "test"
    def __init__(self, readers: Optional[Sequence[ProtectionReader]] = None, host: Optional[GitHostAdapter] = None, logger: Optional[Logger] = None) -> None
        readers defaults to [GitHubProtectionReader(), GitLabProtectionReader(), BitbucketProtectionReader()].
    def covers(self, config: HarnessConfig, tree: Path, selected: Sequence[DonePack]) -> bool
        Tells whether the project's CI runs the whole suite on the merge before it merges. It returns False, in this order, when:
        (1) config.git.host is GitHost.PLAIN;
        (2) host is given and host.pipeline_files(config) returns a Degradation;
        (3) no reader has HOST_ID == config.git.host.value;
        (4) the tree holds no file matching one of that reader's CI_PATHS (tree.glob(pattern), files only);
        (5) reader.read_jobs(tree, &lt;relative POSIX path>) raises SEPipelineReadUnreadableError or SEPipelineReadUnparsableError on one of them. This is logged at WARNING and never raised;
        (6) a DonePack of selected has a step whose command.name == TEST, and no PipelineJob of those files has a command that contains " ".join(step.command.arguments).
        It returns True otherwise: a selection with no test step is covered once a CI file exists. Raises nothing.
Built on:
- ProtectionReader (hscaffold.extension.adapter.git.protection): HOST_ID, CI_PATHS, read_jobs(root: Path, path: str) -> List[PipelineJob];
- GitHubProtectionReader (hscaffold.extension.adapter.git.github.protection.protection, HOST_ID "github", CI_PATHS ".github/workflows/*.yml" and ".github/workflows/*.yaml"), GitLabProtectionReader (hscaffold.extension.adapter.git.gitlab.protection.protection, ".gitlab-ci.yml"), BitbucketProtectionReader (hscaffold.extension.adapter.git.bitbucket.protection.protection, "bitbucket-pipelines.yml");
- GitHostAdapter (hscaffold.extension.adapter.git.host): pipeline_files(config) -> Union[List[PipelineFile], Degradation];
- Degradation (hscaffold.model.extension.adapter.git.degradation.degradation);
- PipelineJob (hscaffold.model.extension.adapter.git.pipeline.job.job): command: str;
- SEPipelineReadUnreadableError and SEPipelineReadUnparsableError (hscaffold.model.extension.adapter.git.exception);
- GitHost (hscaffold.model.core.config.git.enums): GITHUB, GITLAB, BITBUCKET, PLAIN;
- DonePack (hscaffold.model.module.ticket.done.pack.pack): pack: str, steps: List[DoneStep];
- DoneStep (hscaffold.model.module.ticket.done.step.step): pack, command: ToolchainCommand, folder;
- ToolchainCommand (hscaffold.model.extension.pack.toolchain.command.command): name, arguments, working_folder, cost_class;
- HarnessConfig (hscaffold.model.core.config.harness.config.config): git.host.

### <a id="k05"></a>K05: Tests of ConventionSelection, the convention steps of the push run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/done/check/convention/test_convention.py`

**Done when:** `uv run ruff check tests/module/ticket/done/check/convention` passes, and `uv run pytest tests/module/ticket/done/check/convention -n 2` fails only because hscaffold.module.ticket.done.check.convention.convention does not exist yet (it passes once K12 is done).

**Brief:**

Create tests/module/ticket/done/check/convention/test_convention.py with one TestConventionSelection class. In the push run, the convention checks of each language pack (UC-F7-03) are still run on the ticket's changes merged onto the base branch (REQ-T06-32 criterion 4). Criterion 1 forbids running a linter, a type check or a test of the whole suite, so the convention check is the pack's convention suite, tests/convention, run with its test command after its install command.

Use real DonePack, DoneStep and ToolchainCommand values, and a tree in tmp_path. Test that:
- a pack whose folder holds tests/convention gets its install steps, then one step named convention whose arguments are the test arguments followed by tests/convention, with the same folder, working_folder and cost_class;
- a pack whose folder has no tests/convention gets no step;
- a pack without a test step gets no step;
- the result holds one DonePack per input, in order, with the same pack IDs;
- a pack in a sub-folder (folder "backend") looks for backend/tests/convention.

Specifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, UC-F5-08 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md. Rules: AGENT.md "Tests".

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.done.check.convention.convention (file src/hscaffold/module/ticket/done/check/convention/convention.py):
class ConventionSelection:
    SUITE_FOLDER: ClassVar[str] = "tests/convention"
    STEP_NAME: ClassVar[str] = "convention"
    TEST: ClassVar[str] = "test"
    INSTALL: ClassVar[str] = "install"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def select(self, selected: Sequence[DonePack], tree: Path) -> List[DonePack]
        Gives one DonePack per item of selected, in order, with the same pack ID. An item's steps are empty when it has no step whose command.name == TEST, or when tree / &lt;that test step's folder> / SUITE_FOLDER is not a folder (folder "." being the tree's root). Otherwise its steps are:
        - the item's steps whose command.name == INSTALL, in order;
        - then DoneStep(pack=item.pack, folder=test.folder, command=ToolchainCommand(name=STEP_NAME, arguments=[*test.command.arguments, SUITE_FOLDER], working_folder=test.command.working_folder, cost_class=test.command.cost_class)).
        Raises nothing. Runs nothing.
Built on DonePack (hscaffold.model.module.ticket.done.pack.pack: pack: str, steps: List[DoneStep] = []), DoneStep (hscaffold.model.module.ticket.done.step.step: pack: str, command: ToolchainCommand, folder: str = ".") and ToolchainCommand (hscaffold.model.extension.pack.toolchain.command.command: name: str, arguments: List[str], working_folder: str = ".", cost_class: CostClass).

### <a id="k06"></a>K06: Tests of the push mode of DoneCheck (REQ-T06-32 criteria 1 to 9)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/done/check/push/helpers.py`
- `tests/module/ticket/done/check/push/test_reuse.py`
- `tests/module/ticket/done/check/push/test_rerun.py`
- `tests/module/ticket/done/check/push/test_pipeline.py`
- `tests/module/ticket/done/check/reuse/test_reuse.py`
- `tests/module/ticket/done/check/push/suite_pack.py`

**Done when:** `uv run ruff check tests/module/ticket/done/check/push tests/module/ticket/done/check/reuse` passes, and `uv run pytest tests/module/ticket/done/check/push tests/module/ticket/done/check/reuse -n 2` fails only on the missing push argument, REUSE_SOURCE and the new record fields (it passes once K13 is done).

**Brief:**

Write the tests of the push run of the done check, as the Tests section of REQ-T06-32 describes: a sample project with a stand-in pipeline, and a push run after each of these:
- the base branch moved;
- a conflicting merge;
- a broken convention;
- a change of an own file;
- a change of the pack's commands;
- a change of the lock file;
- on plain Git.

All must run on Windows, macOS and Linux. tests/module/ticket/done/check/ already holds 5 of 5 Python files, so the new tests go in a sub-folder, tests/module/ticket/done/check/push/. Reuse the existing helpers by import, without editing them: tests.module.ticket.done.check.helpers (a_project, a_done_check, run_check, git, write, push_to_origin, TICKET_ID...) and tests.module.ticket.done.check.reuse.helpers (a_clean_project, mark_evidence, rewritten, verdict_file, PACK_CHECKS). tests/module/ticket/done/check/stand_in_pack.py is owned by no task of this ticket: read it, never change it.

Files:
- push/helpers.py. Shared helpers:
  - write and commit, on origin/develop, a .github/workflows/ci.yml whose job runs the sample pack's test command;
  - a sample tests/convention suite, with a variant that fails;
  - move the base branch with an unrelated commit;
  - run the check with push=True through asyncio.run.
- push/test_reuse.py, class TestDoneCheckPushReuse:
  - criterion 1: the last verdict passed, nothing changed, the base moved and the CI file covers the test command, so report.reused is True and the lint, typecheck and test evidence files are not written again (mark_evidence and rewritten), while the merge verdict (DoneCheck.MERGE_CHECK) and the &lt;pack>-convention verdict ran;
  - criterion 2: a change on develop that conflicts with an own file fails the merge verdict with one failure per conflicting file;
  - criterion 3: a broken link in a document fails the documents verdict and names it;
  - criterion 4: a failing convention test fails the report;
  - criterion 9: the verdict file holds reuse.run equal to the run of the first, full record and reuse.merge-commit equal to the new origin/develop commit, and the last PROGRESS.md event equals DoneCheck.REUSED_EVENT.format(...) + DoneCheck.REUSE_SOURCE.format(run=..., commit=...).
- push/test_rerun.py, class TestDoneCheckPushRerun:
  - criterion 5: one changed byte of an own file runs every check again;
  - criterion 6: a changed uv.lock or pyproject.toml on develop that the merged tree holds, or a changed harness.yaml, runs every check again;
  - criterion 7: no verdict file, an unreadable one, or a record with no suite or run (as written before T9.72) runs every check again.
- push/test_pipeline.py, class TestDoneCheckPushPipeline. Criterion 8: with git.host plain, without the CI file, or with a CI file that no longer runs the test command, a moved base branch runs every check again, and with the base unchanged the verdict is still reused.
- reuse/test_reuse.py. Update the existing tests of the reuse outside the push run:
  - the reused event is now DoneCheck.REUSED_EVENT.format(passed=..., failed=..., skipped=...) + DoneCheck.REUSE_SOURCE.format(run=&lt;run of the first record>, commit=&lt;start commit>);
  - a full record now holds suite and run, and a reused record holds a reuse object;
  - the start commit that moved outside the push run still runs every check again.
  Keep every other existing test as it is.

Specifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, UC-F5-05 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md, UC-F5-08 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md, Platforms docs/specs/05-non-functional/platforms.md. Rules: AGENT.md "Tests": one Test&lt;Subject> class per file, no __init__.py, coroutines through asyncio.run, no mocks.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.done.check.check: class DoneCheck(TicketFlow).
Unchanged ClassVars: EVIDENCE_FOLDER = "tests-evidences", MERGE_CHECK = "onto-the-development-branch", EVENT = "Done check: {passed} passed, {failed} failed, {skipped} not applicable", REUSED_EVENT = "Done check: verdict reused, {passed} passed, {failed} failed, {skipped} not applicable" (text unchanged), SLOT_FOLDER.
New ClassVars:
    REUSE_SOURCE: ClassVar[str] = " (from run {run}, merge checked onto {commit})"
    RUN_FORMAT: ClassVar[str] = "%Y%m%dT%H%M%S%fZ"
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, pipeline: Optional[MergePipeline] = None, logger: Optional[Logger] = None) -> None  # pipeline defaults to MergePipeline()
own_files, code_files and show are unchanged.
    async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None, push: bool = False) -> DoneReport  # raises what it raises today
Behaviour:
- A full run writes a VerdictRecord with the new fields suite = SuiteFingerprint(&lt;built tree path>, packs).digest(config), run = datetime.now(timezone.utc).strftime(RUN_FORMAT) and reuse = None, then the event EVENT.
- The last record is reusable only when all of these hold:
  - it exists and reads;
  - it passed;
  - its code and files equal the fingerprint and the code files now;
  - its suite equals the new SuiteFingerprint digest (None never does);
  - its run is not None;
  - either its base_commit equals the start commit of the built tree, or push is True and pipeline.covers(config, &lt;tree path>, &lt;DoneSelection of the merged tree>) is True.
  A tree with conflicts is never reused.
- A reuse outside the push run checks only the documents, as today.
- A reuse in the push run runs, in one gate, a fresh merge verdict (MERGE_CHECK), the steps of ConventionSelection().select(&lt;DoneSelection of the merged tree>, &lt;tree path>) (verdicts named "&lt;pack>-install" and "&lt;pack>-convention") and the documents. No lint, typecheck or test step of the whole suite runs. The fresh verdicts replace the previous ones of the same name, and the others keep their order.
- A reused record keeps the previous checks (with the fresh ones replacing theirs), code, files, base_commit and suite. It gets passed from the report, a new run, and reuse = VerdictReuse(run=&lt;previous.reuse.run when previous.reuse else previous.run>, merge_commit=&lt;start commit of the built tree>). report.reused is True.
- On a reuse, the PROGRESS.md event is REUSED_EVENT.format(passed=, failed=, skipped=) + REUSE_SOURCE.format(run=&lt;reuse.run>, commit=&lt;reuse.merge_commit>).
Record fields: VerdictRecord (hscaffold.model.module.ticket.verdict.record.record) gains suite: Optional[str], run: Optional[str] (r"^\d{8}T\d{12}Z$") and reuse: Optional[VerdictReuse]. In JSON, reuse holds {"run", "merge-commit"}. VerdictReuse (hscaffold.model.module.ticket.verdict.reuse.reuse) has fields run: str and merge_commit: str.
MergePipeline (hscaffold.module.ticket.push.pipeline.pipeline): covers(config, tree, selected) -> bool. It is False for a plain git.host, with no CI file of the host in the tree, or when a selected pack's test command (" ".join(arguments)) is in no CI job command.
ConventionSelection (hscaffold.module.ticket.done.check.convention.convention): select(selected, tree) -> List[DonePack]. For a pack whose folder holds tests/convention, it gives its install steps, then a step named "convention" running the test command followed by "tests/convention".
SuiteFingerprint (hscaffold.module.ticket.verdict.fingerprint.suite.suite): digest(config) covers the engine's version, each pack's id, interface version, toolchain and commands, harness.yaml, .hscaffold/overrides/, and the root files that match each pack's config_files() or mergeable_files() patterns.

### <a id="k07"></a>K07: Tests of the finish run as the push run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/finish/finish/check/test_reuse.py`

**Done when:** `uv run ruff check tests/module/ticket/finish/finish/check/test_reuse.py` passes, and `uv run pytest tests/module/ticket/finish/finish/check -n 2` fails only on the reuse cases (they pass once K13 and K14 are done).

**Brief:**

Create tests/module/ticket/finish/finish/check/test_reuse.py with one TestTicketFinishReuse class. It tests that the finish, the run after the person's push approval (BR-F5-07, UC-F5-08 step 1), runs the done check as the push run. Reuse the helpers of tests/module/ticket/finish/finish/helpers.py (a_project, a_finish, a_stand_in, committed_files, events, origin_of) and of tests/module/ticket/finish/finish/check/test_check.py by import. Never edit them: they are not this task's files.

Cases:
- an approved ticket with a passing verdict, and a base branch moved by an unrelated commit whose tree holds a .github/workflows/ci.yml that runs the pack's test command: finish commits and pushes, the done check reports reused, and the lint, typecheck and test evidence files are not written again;
- the same, with a convention test that fails on the merged tree: SETicketFinishCheckFailed is raised and nothing is committed (REQ-T06-32 criterion 4);
- the same, without the CI file: every check runs again (criterion 8).

Check whether the Git host stand-in of a_stand_in returns a Degradation from pipeline_files. If it does, the pipeline never counts with it. Then build the TicketFinish with a host whose pipeline_files returns a list, or report it in blocked_by if that needs a file this task does not own.

Specifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, UC-F5-08 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md. Rules: AGENT.md "Tests", coroutines through asyncio.run.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.finish.finish: class TicketFinish(AsyncRunnable). Its constructor, ClassVars, title, message, initialize, run and close are unchanged:
    def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, host: Optional[GitHostAdapter] = None, mergeable: Optional[MergeableFileSet] = None, git: Optional[GitProcess] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
Changed behaviour of its private _check(): when an own file changed, it runs await DoneCheck(self.root, self.console, self.packs, MergePipeline(host=self.host)).check(self.ticket_id, self.own_files, push=True), keeps the DoneReport in self.report, and raises SETicketFinishCheckFailed (hscaffold.module.ticket.finish.exception) when report.passed is False, so nothing is committed.
DoneCheck (hscaffold.module.ticket.done.check.check):
    __init__(root, console=None, packs=None, pipeline: Optional[MergePipeline] = None, logger=None)
    async check(ticket_id, own_files=None, push: bool = False) -> DoneReport
  In the push run, it reuses the last passing verdict when the own files and the checks' own code are unchanged and either the base commit is unchanged or MergePipeline.covers(...) is True. It then runs only the merge, the install and convention steps (tests/convention with the pack's test command) and the documents, and reports reused = True.
MergePipeline (hscaffold.module.ticket.push.pipeline.pipeline): __init__(readers=None, host: Optional[GitHostAdapter] = None, logger=None). covers(config, tree, selected) -> bool is False when host.pipeline_files(config) returns a Degradation, for a plain git.host, with no CI file, or when no CI job runs a selected pack's test command.

### <a id="k08"></a>K08: VerdictReuse model and the suite, run and reuse fields of VerdictRecord

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K09](#k09), [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/verdict/reuse/__init__.py`
- `src/hscaffold/model/module/ticket/verdict/reuse/reuse.py`
- `src/hscaffold/model/module/ticket/verdict/reuse/exception/__init__.py`
- `src/hscaffold/model/module/ticket/verdict/reuse/exception/verdict_reuse_exceptions.py`
- `src/hscaffold/model/module/ticket/verdict/record/record.py`
- `src/hscaffold/model/module/ticket/verdict/record/exception/__init__.py`
- `src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py`

**Done when:** `uv run pytest tests/model/module/ticket/verdict -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/ticket/verdict` and `uv run mypy src/hscaffold/model/module/ticket/verdict` pass.

**Brief:**

Add the models that let the verdict file say that a verdict was reused, from which run, and onto which commit of the base branch the merge was checked (REQ-T06-32 criterion 9). They also keep the fingerprint of the checks' own code (criterion 6).

1. Create the package hscaffold.model.module.ticket.verdict.reuse with VerdictReuse and its exceptions, exactly as the interface says.
2. Add suite, run and reuse to VerdictRecord, with their validators, after base_commit.
3. Add the three exceptions to verdict_record_exceptions.py, sorted by name after the base class, and re-export them in the sorted __all__ of the package.

Follow AGENT.md "Pydantic models" and "Exceptions":
- Field(description=...) on each field, a validator of mode="before" raising the field's own exception, and no @classmethod;
- a bool is refused, and strings are stripped;
- messages follow the exception-and-log-messages skill: "Invalid &lt;field>: {value!r}." then "Must be ...";
- the model never logs and imports only hscaffold.model and hscaffold.core.exception;
- Google docstrings with Attributes: listing every field and ClassVar.
The old verdict files have no suite, run or reuse key and must still read (the defaults are None).

Specifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, UC-F5-05 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md.

Interface (the tests and the code meet on it): Module hscaffold.model.module.ticket.verdict.reuse.reuse (file src/hscaffold/model/module/ticket/verdict/reuse/reuse.py):
class VerdictReuse(BaseModel):
    RUN_PATTERN: ClassVar[str] = r"^\d{8}T\d{12}Z$"  # a done-check run ID: its UTC time written with "%Y%m%dT%H%M%S%fZ", such as "20270101T120000123456Z"
    COMMIT_PATTERN: ClassVar[str] = r"^[0-9a-f]{40}([0-9a-f]{24})?$"
    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)
    run: str = Field(description=...)  # required: the run whose passing verdict was reused, stripped
    merge_commit: str = Field(description=...)  # required, JSON key "merge-commit": the commit of the base branch the merge was checked onto, stripped
    @field_validator("run", mode="before") validate_run(cls, value: JsonValue) -> str: raises SEVerdictReuseInvalidRun when the value is not a str (a bool included) or does not match RUN_PATTERN once stripped
    @field_validator("merge_commit", mode="before") validate_merge_commit(cls, value: JsonValue) -> str: raises SEVerdictReuseInvalidMergeCommit when the value is not a str or does not match COMMIT_PATTERN once stripped

Package hscaffold.model.module.ticket.verdict.reuse.exception (file src/hscaffold/model/module/ticket/verdict/reuse/exception/verdict_reuse_exceptions.py, re-exported by exception/__init__.py in a sorted __all__):
    class SEInvalidVerdictReuseException(SEInvalidModelException)  # SEInvalidModelException from hscaffold.core.exception
    class SEVerdictReuseInvalidMergeCommit(SEInvalidVerdictReuseException)
    class SEVerdictReuseInvalidRun(SEInvalidVerdictReuseException)
    Each is built with two arguments, the message then the action, as SEVerdictRecordInvalidTicket is.

Module hscaffold.model.module.ticket.verdict.record.record: class VerdictRecord(BaseModel). Its ClassVars (TICKET_PATTERN, CODE_PATTERN, COMMIT_PATTERN), fields (ticket: str, passed: bool, checks: List[VerdictCheck], code: Optional[str] = None, files: List[str] = [], base_commit: Optional[str] = None), validators and property failing stay unchanged. After base_commit it gains:
    suite: Optional[str] = None  # the SHA-256 of the checks' own code. validate_suite (mode="before") returns None for None, else the stripped value, and raises SEVerdictRecordInvalidSuite when it is not a str matching CODE_PATTERN
    run: Optional[str] = None  # the ID of the done-check run that wrote the record. validate_run (mode="before") returns None for None, else the stripped value, and raises SEVerdictRecordInvalidRun when it is not a str matching VerdictReuse.RUN_PATTERN
    reuse: Optional[VerdictReuse] = None  # None when the checks ran, else where the verdict was reused from. validate_reuse (mode="before") accepts None, a VerdictReuse or a dict of its keys. It raises SEVerdictRecordInvalidReuse on any other value, and on a dict that VerdictReuse refuses (ValidationError or SEInvalidModelException, re-raised with from error)
    JSON keys: "suite", "run", and "reuse" holding {"run", "merge-commit"}.

Package hscaffold.model.module.ticket.verdict.record.exception: adds to its sorted __all__ three new classes of verdict_record_exceptions.py, each a subclass of SEInvalidVerdictRecordException and built with (message, action): SEVerdictRecordInvalidReuse, SEVerdictRecordInvalidRun, SEVerdictRecordInvalidSuite.

### <a id="k10"></a>K10: SuiteFingerprint, the fingerprint of the checks' own code

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/verdict/fingerprint/suite/__init__.py`
- `src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py`

**Done when:** `uv run pytest tests/module/ticket/verdict/fingerprint -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/verdict/fingerprint` and `uv run mypy src/hscaffold/module/ticket/verdict/fingerprint` pass.

**Brief:**

Create SuiteFingerprint, which fingerprints the checks' own code as REQ-T06-32 criterion 6 (Proposed) defines it: the engine's version, the version of each language pack and the commands of its checks, harness.yaml with its overrides, and the project's root files that configure a run (manifest, lock file, test configuration) as the merged tree holds them. DoneCheck compares it with the fingerprint of the last passing verdict, and runs the whole suite when it differs.

Implement exactly the interface. Reuse CodeFingerprint for the bytes of the files, so the digest is the same on Windows, macOS and Linux. Name no language: the files come from each pack's config_files() and mergeable_files() patterns, never from a list written in Python (AGENT.md "Data and enums"). The class is no runnable and starts no process. It logs at DEBUG the number of files and packs covered, never a content (AGENT.md "Logging"), and at WARNING an unknown engine version. It has Google docstrings, with Attributes: listing the ClassVars.

Specifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, UC-F5-05 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, Platforms docs/specs/05-non-functional/platforms.md.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.verdict.fingerprint.suite.suite (file src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py):
class SuiteFingerprint:
    HARNESS_FILE: ClassVar[str] = "harness.yaml"
    OVERRIDES_FOLDER: ClassVar[str] = ".hscaffold/overrides/"
    UNKNOWN_VERSION: ClassVar[str] = "unknown"
    def __init__(self, tree: Path, packs: Optional[PackSet] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None  # packs defaults to PackSet(), version to PackageVersion()
    def files(self, config: HarnessConfig) -> List[str]
        Gives the relative POSIX paths the digest covers, sorted, each once:
        - HARNESS_FILE and OVERRIDES_FOLDER (a folder, ending in "/"), always listed;
        - each existing file directly in the tree's root, or directly in a folder of PackSet.folders(config, pack) of a pack of PackSet.packs(config), whose relative path matches (PurePosixPath.match) one of pack.config_files() or the pattern of one of pack.mergeable_files() (MergeableFile.pattern).
    def digest(self, config: HarnessConfig) -> str
        Gives the hexadecimal SHA-256 (64 lowercase characters) of, in this order:
        - the engine's version: PackageVersion.read(), or UNKNOWN_VERSION when it raises PackageNotFoundError;
        - for each pack of PackSet.packs(config), in order: describe().id, describe().interface_version, PackSet.toolchain(config, pack), then the name, arguments and working_folder of each command of pack.commands(toolchain);
        - CodeFingerprint(tree).digest(self.files(config)).
        Raises nothing of its own. The same inputs give the same digest on every platform. One changed byte of a covered file, another engine version or another command of a pack gives another digest. A change to a file it does not cover gives the same digest.
Built on:
- PackSet (hscaffold.module.setup.generation.pack.set): packs(config) -> List[LanguagePack], toolchain(config, pack) -> str, folders(config, pack) -> List[str];
- LanguagePack (hscaffold.extension.pack.pack): describe() -> PackDescription with id and interface_version, commands(toolchain) -> List[ToolchainCommand] with name, arguments and working_folder, config_files() -> List[str], mergeable_files() -> List[MergeableFile] with pattern;
- PackageVersion (hscaffold.core.terminal.version.version): read() -> str, which raises PackageNotFoundError;
- CodeFingerprint (hscaffold.module.ticket.verdict.fingerprint.fingerprint): digest(paths: Sequence[str]) -> str;
- HarnessConfig (hscaffold.model.core.config.harness.config.config).

### <a id="k11"></a>K11: MergePipeline, whether the project's CI runs the whole suite on the merge

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K13](#k13), [K14](#k14), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/push/pipeline/__init__.py`
- `src/hscaffold/module/ticket/push/pipeline/pipeline.py`

**Done when:** `uv run pytest tests/module/ticket/push -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/push` and `uv run mypy src/hscaffold/module/ticket/push` pass.

**Brief:**

Create MergePipeline in the push package. It tells the done check whether the project's pipeline runs the whole suite on the merge before it merges. Only then may the push run reuse a passing verdict after the base branch moved (D67, REQ-T06-32 criterion 8). The specifications list the cases where it does not (plain Git, the hosting features off, no generated test job or one removed by an override) but not how to detect them. So, as D47 and the ticket's assumptions say, every case the class cannot tell is False, and the checks run again as today.

Implement exactly the rules of the interface, in their order. Read the CI files with the host's ProtectionReader, as text, never running them. Log:
- at DEBUG each decision;
- at INFO the result;
- at WARNING an unreadable or unparsable CI file (type(error).__name__ only).
Never log a command, since it may hold a secret. The class is no runnable and starts no process or network call: pipeline_files of a GitHostAdapter is a local, synchronous call. Use match/case on GitHost where you branch on it. Give it Google docstrings.

Specifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md, UC-F5-08 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md. Layers (D54): module may import extension and model, never command.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.push.pipeline.pipeline (file src/hscaffold/module/ticket/push/pipeline/pipeline.py):
class MergePipeline:
    TEST: ClassVar[str] = "test"
    def __init__(self, readers: Optional[Sequence[ProtectionReader]] = None, host: Optional[GitHostAdapter] = None, logger: Optional[Logger] = None) -> None
        readers defaults to [GitHubProtectionReader(), GitLabProtectionReader(), BitbucketProtectionReader()].
    def covers(self, config: HarnessConfig, tree: Path, selected: Sequence[DonePack]) -> bool
        Tells whether the project's CI runs the whole suite on the merge before it merges. It returns False, in this order, when:
        (1) config.git.host is GitHost.PLAIN;
        (2) host is given and host.pipeline_files(config) returns a Degradation;
        (3) no reader has HOST_ID == config.git.host.value;
        (4) the tree holds no file matching one of that reader's CI_PATHS (tree.glob(pattern), files only);
        (5) reader.read_jobs(tree, &lt;relative POSIX path>) raises SEPipelineReadUnreadableError or SEPipelineReadUnparsableError on one of them. This is logged at WARNING and never raised;
        (6) a DonePack of selected has a step whose command.name == TEST, and no PipelineJob of those files has a command that contains " ".join(step.command.arguments).
        It returns True otherwise: a selection with no test step is covered once a CI file exists. Raises nothing.
Built on:
- ProtectionReader (hscaffold.extension.adapter.git.protection): HOST_ID, CI_PATHS, read_jobs(root: Path, path: str) -> List[PipelineJob];
- GitHubProtectionReader (hscaffold.extension.adapter.git.github.protection.protection, HOST_ID "github", CI_PATHS ".github/workflows/*.yml" and ".github/workflows/*.yaml"), GitLabProtectionReader (hscaffold.extension.adapter.git.gitlab.protection.protection, ".gitlab-ci.yml"), BitbucketProtectionReader (hscaffold.extension.adapter.git.bitbucket.protection.protection, "bitbucket-pipelines.yml");
- GitHostAdapter (hscaffold.extension.adapter.git.host): pipeline_files(config) -> Union[List[PipelineFile], Degradation];
- Degradation (hscaffold.model.extension.adapter.git.degradation.degradation);
- PipelineJob (hscaffold.model.extension.adapter.git.pipeline.job.job): command: str;
- SEPipelineReadUnreadableError and SEPipelineReadUnparsableError (hscaffold.model.extension.adapter.git.exception);
- GitHost (hscaffold.model.core.config.git.enums): GITHUB, GITLAB, BITBUCKET, PLAIN;
- DonePack (hscaffold.model.module.ticket.done.pack.pack): pack: str, steps: List[DoneStep];
- DoneStep (hscaffold.model.module.ticket.done.step.step): pack, command: ToolchainCommand, folder;
- ToolchainCommand (hscaffold.model.extension.pack.toolchain.command.command): name, arguments, working_folder, cost_class;
- HarnessConfig (hscaffold.model.core.config.harness.config.config): git.host.

### <a id="k12"></a>K12: ConventionSelection, the convention steps of the push run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/done/check/convention/__init__.py`
- `src/hscaffold/module/ticket/done/check/convention/convention.py`

**Done when:** `uv run pytest tests/module/ticket/done/check/convention -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/done/check/convention` and `uv run mypy src/hscaffold/module/ticket/done/check/convention` pass.

**Brief:**

Create ConventionSelection. From the steps DoneSelection chose for the merged tree, it builds the steps of the convention checks the push run still runs (REQ-T06-32 criterion 4, UC-F7-03). These are each pack's convention suite, tests/convention below its folder (PackRuleCatalog.TARGET_ROOT), run with its test command after its install command. A pack without a convention suite gets no step: its rules name commands such as the linter, which criterion 1 says the push run does not run again.

Implement exactly the interface. Build the new ToolchainCommand from the test step's command, and hard-code no language or command. Log at DEBUG each pack's decision and at INFO the number of steps selected. The class runs nothing. Give it Google docstrings and Attributes:.

Specifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, UC-F5-08 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.done.check.convention.convention (file src/hscaffold/module/ticket/done/check/convention/convention.py):
class ConventionSelection:
    SUITE_FOLDER: ClassVar[str] = "tests/convention"
    STEP_NAME: ClassVar[str] = "convention"
    TEST: ClassVar[str] = "test"
    INSTALL: ClassVar[str] = "install"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def select(self, selected: Sequence[DonePack], tree: Path) -> List[DonePack]
        Gives one DonePack per item of selected, in order, with the same pack ID. An item's steps are empty when it has no step whose command.name == TEST, or when tree / &lt;that test step's folder> / SUITE_FOLDER is not a folder (folder "." being the tree's root). Otherwise its steps are:
        - the item's steps whose command.name == INSTALL, in order;
        - then DoneStep(pack=item.pack, folder=test.folder, command=ToolchainCommand(name=STEP_NAME, arguments=[*test.command.arguments, SUITE_FOLDER], working_folder=test.command.working_folder, cost_class=test.command.cost_class)).
        Raises nothing. Runs nothing.
Built on DonePack (hscaffold.model.module.ticket.done.pack.pack: pack: str, steps: List[DoneStep] = []), DoneStep (hscaffold.model.module.ticket.done.step.step: pack: str, command: ToolchainCommand, folder: str = ".") and ToolchainCommand (hscaffold.model.extension.pack.toolchain.command.command: name: str, arguments: List[str], working_folder: str = ".", cost_class: CostClass).

### <a id="k09"></a>K09: VerdictRecordBuilder.build writes the suite and the run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K08](#k08) | [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/verdict/record/record.py`

**Done when:** `uv run pytest tests/module/ticket/verdict -n 2`, `uv run ruff check src/hscaffold/module/ticket/verdict/record` and `uv run mypy src/hscaffold/module/ticket/verdict/record` pass.

**Brief:**

Give VerdictRecordBuilder.build two optional arguments, suite and run, and copy them into the VerdictRecord it builds, leaving reuse at None. Nothing else changes: the existing callers (DoneCheck, tests/module/ticket/verdict/verdict/helpers.py) keep working unchanged. Update the docstring (Args:, Returns:, Raises:) and log at DEBUG what was built, with lazy arguments. This serves REQ-T06-32 criteria 6 and 9.

Specifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, UC-F5-05 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md. Rules: AGENT.md "Typing", "Docstrings and comments" and "Logging".

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.verdict.record.record: class VerdictRecordBuilder. __init__(self, logger: Optional[Logger] = None), status_of, check and verdict stay unchanged. build gains two arguments:
    def build(self, report: DoneReport, commands: Mapping[str, Sequence[str]], outputs: Mapping[str, str], code: Optional[str] = None, files: Optional[Sequence[str]] = None, base_commit: Optional[str] = None, suite: Optional[str] = None, run: Optional[str] = None) -> VerdictRecord
    It returns the same record as today, plus VerdictRecord.suite == suite and VerdictRecord.run == run, with VerdictRecord.reuse None. It raises what VerdictRecord raises on a bad suite or run: SEVerdictRecordInvalidSuite, SEVerdictRecordInvalidRun (package hscaffold.model.module.ticket.verdict.record.exception).

Built on VerdictRecord (hscaffold.model.module.ticket.verdict.record.record), whose new fields are suite: Optional[str] (64 lowercase hexadecimal characters), run: Optional[str] (pattern r"^\d{8}T\d{12}Z$", such as "20270101T120000123456Z") and reuse: Optional[VerdictReuse]. VerdictReuse is in hscaffold.model.module.ticket.verdict.reuse.reuse, with fields run and merge_commit. DoneReport is in hscaffold.model.module.ticket.done.report.report and DoneVerdict in hscaffold.model.module.ticket.done.verdict.verdict.

### <a id="k13"></a>K13: The push mode of DoneCheck: reuse the passing verdict of the ticket's own tree

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | [K14](#k14), [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/done/check/check.py`

**Done when:** `uv run pytest tests/module/ticket/done -n 2`, `uv run pytest tests/module/ticket/verdict -n 2`, `uv run pytest tests/e2e/parity/review -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/done` and `uv run mypy src/hscaffold/module/ticket/done` pass.

**Brief:**

Give DoneCheck its push mode (REQ-T06-32, D67, UC-F5-05 alternative flow 5). After the person's push approval, the done check reuses the last passing verdict while the ticket's own files and the checks' own code are the ones that passed, even when the base branch moved, provided the project's CI runs the whole suite on the merge. It still checks the merge onto the base branch, the ticket's documents and the conventions. The whole suite runs again when:
- the checks' own code changed;
- an own file changed;
- there is no readable passing verdict;
- the base moved and the pipeline cannot be shown to run the whole suite (D47).

Implement exactly the behaviour of the interface in src/hscaffold/module/ticket/done/check/check.py:
- the pipeline constructor argument;
- the push keyword of check;
- REUSE_SOURCE and RUN_FORMAT;
- suite and run written on each full run;
- the reuse rules;
- the fresh merge, convention and documents verdicts of a push reuse;
- the rewritten record with its VerdictReuse;
- the event.

Use these tools:
- SuiteFingerprint on the built tree's path (as the merged tree holds the files);
- DoneSelection on the merged tree before the reuse decision, since MergePipeline.covers needs it;
- ConventionSelection, with its steps run through the existing _verdicts gate;
- VerdictRecordBuilder.build(..., suite=, run=) for full runs.

Keep the tree removed whatever happens and the main checkout unmoved. A failing check raises nothing: it is a verdict of the report. Update the class docstring's Notes: to the new rules. Update show() so a reused report also says from which run. Log the reuse decision at DEBUG and the reuse at INFO, lazily. Keep the async helpers after the sync ones in each banner section (CLAUDE.md). If a private helper grows past a screen, split it. Do not change the fixup flow or any other file.

Specifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, UC-F5-05 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md, UC-F5-08 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md, Platforms docs/specs/05-non-functional/platforms.md.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.done.check.check: class DoneCheck(TicketFlow).
Unchanged ClassVars: EVIDENCE_FOLDER = "tests-evidences", MERGE_CHECK = "onto-the-development-branch", EVENT = "Done check: {passed} passed, {failed} failed, {skipped} not applicable", REUSED_EVENT = "Done check: verdict reused, {passed} passed, {failed} failed, {skipped} not applicable" (text unchanged), SLOT_FOLDER.
New ClassVars:
    REUSE_SOURCE: ClassVar[str] = " (from run {run}, merge checked onto {commit})"
    RUN_FORMAT: ClassVar[str] = "%Y%m%dT%H%M%S%fZ"
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, pipeline: Optional[MergePipeline] = None, logger: Optional[Logger] = None) -> None  # pipeline defaults to MergePipeline()
own_files, code_files and show are unchanged.
    async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None, push: bool = False) -> DoneReport  # raises what it raises today
Behaviour:
- A full run writes a VerdictRecord with the new fields suite = SuiteFingerprint(&lt;built tree path>, packs).digest(config), run = datetime.now(timezone.utc).strftime(RUN_FORMAT) and reuse = None, then the event EVENT.
- The last record is reusable only when all of these hold:
  - it exists and reads;
  - it passed;
  - its code and files equal the fingerprint and the code files now;
  - its suite equals the new SuiteFingerprint digest (None never does);
  - its run is not None;
  - either its base_commit equals the start commit of the built tree, or push is True and pipeline.covers(config, &lt;tree path>, &lt;DoneSelection of the merged tree>) is True.
  A tree with conflicts is never reused.
- A reuse outside the push run checks only the documents, as today.
- A reuse in the push run runs, in one gate, a fresh merge verdict (MERGE_CHECK), the steps of ConventionSelection().select(&lt;DoneSelection of the merged tree>, &lt;tree path>) (verdicts named "&lt;pack>-install" and "&lt;pack>-convention") and the documents. No lint, typecheck or test step of the whole suite runs. The fresh verdicts replace the previous ones of the same name, and the others keep their order.
- A reused record keeps the previous checks (with the fresh ones replacing theirs), code, files, base_commit and suite. It gets passed from the report, a new run, and reuse = VerdictReuse(run=&lt;previous.reuse.run when previous.reuse else previous.run>, merge_commit=&lt;start commit of the built tree>). report.reused is True.
- On a reuse, the PROGRESS.md event is REUSED_EVENT.format(passed=, failed=, skipped=) + REUSE_SOURCE.format(run=&lt;reuse.run>, commit=&lt;reuse.merge_commit>).
Record fields: VerdictRecord (hscaffold.model.module.ticket.verdict.record.record) gains suite: Optional[str], run: Optional[str] (r"^\d{8}T\d{12}Z$") and reuse: Optional[VerdictReuse]. In JSON, reuse holds {"run", "merge-commit"}. VerdictReuse (hscaffold.model.module.ticket.verdict.reuse.reuse) has fields run: str and merge_commit: str.
MergePipeline (hscaffold.module.ticket.push.pipeline.pipeline): covers(config, tree, selected) -> bool. It is False for a plain git.host, with no CI file of the host in the tree, or when a selected pack's test command (" ".join(arguments)) is in no CI job command.
ConventionSelection (hscaffold.module.ticket.done.check.convention.convention): select(selected, tree) -> List[DonePack]. For a pack whose folder holds tests/convention, it gives its install steps, then a step named "convention" running the test command followed by "tests/convention".
SuiteFingerprint (hscaffold.module.ticket.verdict.fingerprint.suite.suite): digest(config) covers the engine's version, each pack's id, interface version, toolchain and commands, harness.yaml, .hscaffold/overrides/, and the root files that match each pack's config_files() or mergeable_files() patterns.

### <a id="k14"></a>K14: The finish runs the done check as the push run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K07](#k07), [K11](#k11), [K13](#k13) | [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/finish/finish.py`

**Done when:** `uv run pytest tests/module/ticket/finish -n 2`, `uv run pytest tests/e2e/parity/review -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/finish` and `uv run mypy src/hscaffold/module/ticket/finish` pass.

**Brief:**

Make the finish, the run after the person's push approval (BR-F5-07, UC-F5-08 step 1), run the done check as the push run (REQ-T06-32). In TicketFinish._check, build the done check with MergePipeline(host=self.host), so that a host whose hosting features are off (its pipeline_files degrades) keeps today's checks (D47). Call it with push=True. Everything else of the finish stays as it is: the push gate, the lock, the commit, the push and the pull request. A failed report still raises SETicketFinishCheckFailed, so nothing is committed (criteria 2 to 4). Update the docstring of _check (what runs in the push run) and the class Notes: if they describe the check. Log at DEBUG that the push run is checked.

Specifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, UC-F5-08 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md. Do not change src/hscaffold/module/ticket/finish/fixup/fixup.py.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.finish.finish: class TicketFinish(AsyncRunnable). Its constructor, ClassVars, title, message, initialize, run and close are unchanged:
    def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, host: Optional[GitHostAdapter] = None, mergeable: Optional[MergeableFileSet] = None, git: Optional[GitProcess] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None
Changed behaviour of its private _check(): when an own file changed, it runs await DoneCheck(self.root, self.console, self.packs, MergePipeline(host=self.host)).check(self.ticket_id, self.own_files, push=True), keeps the DoneReport in self.report, and raises SETicketFinishCheckFailed (hscaffold.module.ticket.finish.exception) when report.passed is False, so nothing is committed.
DoneCheck (hscaffold.module.ticket.done.check.check):
    __init__(root, console=None, packs=None, pipeline: Optional[MergePipeline] = None, logger=None)
    async check(ticket_id, own_files=None, push: bool = False) -> DoneReport
  In the push run, it reuses the last passing verdict when the own files and the checks' own code are unchanged and either the base commit is unchanged or MergePipeline.covers(...) is True. It then runs only the merge, the install and convention steps (tests/convention with the pack's test command) and the documents, and reports reused = True.
MergePipeline (hscaffold.module.ticket.push.pipeline.pipeline): __init__(readers=None, host: Optional[GitHostAdapter] = None, logger=None). covers(config, tree, selected) -> bool is False when host.pipeline_files(config) returns a Degradation, for a plain git.host, with no CI file, or when no CI job runs a selected pack's test command.

### <a id="k15"></a>K15: READMEs of the ticket module and of its models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`
- `src/hscaffold/model/module/ticket/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` print nothing.

**Brief:**

Update the two READMEs above this ticket's code (TKT-29), following the readme skill (.claude/skills/readme/): the root README's header, the sections in order, prose on how it works and a Mermaid diagram. Draw no graph and touch no .graphify/ folder.

- src/hscaffold/module/ticket/README.md: describe how the push run reuses the passing verdict of the ticket's own tree. Cover:
  - what is compared: the own files' fingerprint, and the SuiteFingerprint of the checks' own code;
  - when the base branch may have moved: MergePipeline, and D47's fallback when the CI cannot be shown to run the whole suite;
  - what still runs: the merge, the convention suite through ConventionSelection, and the documents;
  - what runs the whole suite again;
  - how the verdict file and the PROGRESS.md event name the reused run and the merge commit.
  Add the new folders (done/check/convention, push/pipeline, verdict/fingerprint/suite) to its layout, and update the Mermaid diagram of the done check.
- src/hscaffold/model/module/ticket/README.md: add VerdictReuse and the suite, run and reuse fields of VerdictRecord, with their kebab-case JSON keys.

Rewrite only what this ticket changes.

Specifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, UC-F5-05 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md, UC-F5-08 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md. British English, no em dash.

### <a id="k16"></a>K16: Parity page: the push-run speed-up is built

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K13](#k13), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `docs/technical/parity.md`

**Done when:** docs/technical/parity.md no longer lists T9.72 as still to build, states what the push run now checks, and every link it adds resolves to an existing file.

**Brief:**

Update docs/technical/parity.md, whose "Speed-ups still to build" section lists "The push run reuses the passing verdict of the ticket's own tree: T9.72" beside TKT-6 and TKT-18. Move that row to wherever the page lists what the engine already does, or mark it built by T9.72 in the page's own way. Say in one or two sentences what the engine now does:
- it reuses the passing verdict after the push approval while the own files and the checks' own code are unchanged, even when the base branch moved, provided the project's CI runs the whole suite on the merge;
- it still checks the merge, the documents and the convention suite;
- otherwise it runs every check again (D47).
Link REQ-T06-32 and the code (src/hscaffold/module/ticket/done/check/check.py, src/hscaffold/module/ticket/push/pipeline/pipeline.py) as relative links from the page. Change nothing else.

Specifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md. British English, no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the VerdictReuse model and the new VerdictRecord fields",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/ticket/verdict/reuse/test_reuse.py",
      "tests/model/module/ticket/verdict/record/test_record.py"
    ],
    "brief": "Write the tests of the verdict models of the push run (REQ-T06-32 criterion 9: a reused verdict says in the verdict file that it was reused, from which run, and onto which commit of the base branch the merge was checked). Specifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, UC-F5-05 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md.\n\n1. Create tests/model/module/ticket/verdict/reuse/test_reuse.py with one class TestVerdictReuse holding the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Both fields are required, so test_defaults and test_none_becomes_the_default assert that a missing or None field raises the field's exception. Parametrise the bad values: a run that is not a string, empty, or not in the RUN_PATTERN shape, a merge commit that is not 40 or 64 lowercase hexadecimal characters, and a bool for either field. Assert the exact exception (pytest.raises(SEVerdictReuseInvalidRun)...). test_round_trip goes through model_dump(mode=\"json\"), checks the key \"merge-commit\", then goes back through model_validate.\n2. Extend tests/model/module/ticket/verdict/record/test_record.py, which has one TestVerdictRecord class. Keep every existing test and add cases for suite, run and reuse:\n   - the defaults are None;\n   - valid values are kept, stripped;\n   - bad values raise SEVerdictRecordInvalidSuite, SEVerdictRecordInvalidRun or SEVerdictRecordInvalidReuse;\n   - reuse accepts a dict of VerdictReuse's kebab-case keys;\n   - the round trip keeps all three.\n\nRules: AGENT.md \"Tests\" (no __init__.py, one Test<Subject> class per file, test names written as sentences, no mocks). Import the exceptions from their packages (hscaffold.model.module.ticket.verdict.reuse.exception, hscaffold.model.module.ticket.verdict.record.exception).\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.ticket.verdict.reuse.reuse (file src/hscaffold/model/module/ticket/verdict/reuse/reuse.py):\nclass VerdictReuse(BaseModel):\n    RUN_PATTERN: ClassVar[str] = r\"^\\d{8}T\\d{12}Z$\"  # a done-check run ID: its UTC time written with \"%Y%m%dT%H%M%S%fZ\", such as \"20270101T120000123456Z\"\n    COMMIT_PATTERN: ClassVar[str] = r\"^[0-9a-f]{40}([0-9a-f]{24})?$\"\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    run: str = Field(description=...)  # required: the run whose passing verdict was reused, stripped\n    merge_commit: str = Field(description=...)  # required, JSON key \"merge-commit\": the commit of the base branch the merge was checked onto, stripped\n    @field_validator(\"run\", mode=\"before\") validate_run(cls, value: JsonValue) -> str: raises SEVerdictReuseInvalidRun when the value is not a str (a bool included) or does not match RUN_PATTERN once stripped\n    @field_validator(\"merge_commit\", mode=\"before\") validate_merge_commit(cls, value: JsonValue) -> str: raises SEVerdictReuseInvalidMergeCommit when the value is not a str or does not match COMMIT_PATTERN once stripped\n\nPackage hscaffold.model.module.ticket.verdict.reuse.exception (file src/hscaffold/model/module/ticket/verdict/reuse/exception/verdict_reuse_exceptions.py, re-exported by exception/__init__.py in a sorted __all__):\n    class SEInvalidVerdictReuseException(SEInvalidModelException)  # SEInvalidModelException from hscaffold.core.exception\n    class SEVerdictReuseInvalidMergeCommit(SEInvalidVerdictReuseException)\n    class SEVerdictReuseInvalidRun(SEInvalidVerdictReuseException)\n    Each is built with two arguments, the message then the action, as SEVerdictRecordInvalidTicket is.\n\nModule hscaffold.model.module.ticket.verdict.record.record: class VerdictRecord(BaseModel). Its ClassVars (TICKET_PATTERN, CODE_PATTERN, COMMIT_PATTERN), fields (ticket: str, passed: bool, checks: List[VerdictCheck], code: Optional[str] = None, files: List[str] = [], base_commit: Optional[str] = None), validators and property failing stay unchanged. After base_commit it gains:\n    suite: Optional[str] = None  # the SHA-256 of the checks' own code. validate_suite (mode=\"before\") returns None for None, else the stripped value, and raises SEVerdictRecordInvalidSuite when it is not a str matching CODE_PATTERN\n    run: Optional[str] = None  # the ID of the done-check run that wrote the record. validate_run (mode=\"before\") returns None for None, else the stripped value, and raises SEVerdictRecordInvalidRun when it is not a str matching VerdictReuse.RUN_PATTERN\n    reuse: Optional[VerdictReuse] = None  # None when the checks ran, else where the verdict was reused from. validate_reuse (mode=\"before\") accepts None, a VerdictReuse or a dict of its keys. It raises SEVerdictRecordInvalidReuse on any other value, and on a dict that VerdictReuse refuses (ValidationError or SEInvalidModelException, re-raised with from error)\n    JSON keys: \"suite\", \"run\", and \"reuse\" holding {\"run\", \"merge-commit\"}.\n\nPackage hscaffold.model.module.ticket.verdict.record.exception: adds to its sorted __all__ three new classes of verdict_record_exceptions.py, each a subclass of SEInvalidVerdictRecordException and built with (message, action): SEVerdictRecordInvalidReuse, SEVerdictRecordInvalidRun, SEVerdictRecordInvalidSuite.",
    "done_when": "`uv run ruff check tests/model/module/ticket/verdict` and `uv run ruff format --check` on the two files pass, and `uv run pytest tests/model/module/ticket/verdict/reuse tests/model/module/ticket/verdict/record -n 2` fails only because the pinned module, fields or exceptions do not exist yet (it passes once K08 is done).",
    "interface": "Module hscaffold.model.module.ticket.verdict.reuse.reuse (file src/hscaffold/model/module/ticket/verdict/reuse/reuse.py):\nclass VerdictReuse(BaseModel):\n    RUN_PATTERN: ClassVar[str] = r\"^\\d{8}T\\d{12}Z$\"  # a done-check run ID: its UTC time written with \"%Y%m%dT%H%M%S%fZ\", such as \"20270101T120000123456Z\"\n    COMMIT_PATTERN: ClassVar[str] = r\"^[0-9a-f]{40}([0-9a-f]{24})?$\"\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    run: str = Field(description=...)  # required: the run whose passing verdict was reused, stripped\n    merge_commit: str = Field(description=...)  # required, JSON key \"merge-commit\": the commit of the base branch the merge was checked onto, stripped\n    @field_validator(\"run\", mode=\"before\") validate_run(cls, value: JsonValue) -> str: raises SEVerdictReuseInvalidRun when the value is not a str (a bool included) or does not match RUN_PATTERN once stripped\n    @field_validator(\"merge_commit\", mode=\"before\") validate_merge_commit(cls, value: JsonValue) -> str: raises SEVerdictReuseInvalidMergeCommit when the value is not a str or does not match COMMIT_PATTERN once stripped\n\nPackage hscaffold.model.module.ticket.verdict.reuse.exception (file src/hscaffold/model/module/ticket/verdict/reuse/exception/verdict_reuse_exceptions.py, re-exported by exception/__init__.py in a sorted __all__):\n    class SEInvalidVerdictReuseException(SEInvalidModelException)  # SEInvalidModelException from hscaffold.core.exception\n    class SEVerdictReuseInvalidMergeCommit(SEInvalidVerdictReuseException)\n    class SEVerdictReuseInvalidRun(SEInvalidVerdictReuseException)\n    Each is built with two arguments, the message then the action, as SEVerdictRecordInvalidTicket is.\n\nModule hscaffold.model.module.ticket.verdict.record.record: class VerdictRecord(BaseModel). Its ClassVars (TICKET_PATTERN, CODE_PATTERN, COMMIT_PATTERN), fields (ticket: str, passed: bool, checks: List[VerdictCheck], code: Optional[str] = None, files: List[str] = [], base_commit: Optional[str] = None), validators and property failing stay unchanged. After base_commit it gains:\n    suite: Optional[str] = None  # the SHA-256 of the checks' own code. validate_suite (mode=\"before\") returns None for None, else the stripped value, and raises SEVerdictRecordInvalidSuite when it is not a str matching CODE_PATTERN\n    run: Optional[str] = None  # the ID of the done-check run that wrote the record. validate_run (mode=\"before\") returns None for None, else the stripped value, and raises SEVerdictRecordInvalidRun when it is not a str matching VerdictReuse.RUN_PATTERN\n    reuse: Optional[VerdictReuse] = None  # None when the checks ran, else where the verdict was reused from. validate_reuse (mode=\"before\") accepts None, a VerdictReuse or a dict of its keys. It raises SEVerdictRecordInvalidReuse on any other value, and on a dict that VerdictReuse refuses (ValidationError or SEInvalidModelException, re-raised with from error)\n    JSON keys: \"suite\", \"run\", and \"reuse\" holding {\"run\", \"merge-commit\"}.\n\nPackage hscaffold.model.module.ticket.verdict.record.exception: adds to its sorted __all__ three new classes of verdict_record_exceptions.py, each a subclass of SEInvalidVerdictRecordException and built with (message, action): SEVerdictRecordInvalidReuse, SEVerdictRecordInvalidRun, SEVerdictRecordInvalidSuite.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the suite and run arguments of VerdictRecordBuilder.build",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/verdict/record/test_record.py"
    ],
    "brief": "Extend the tests of VerdictRecordBuilder in tests/module/ticket/verdict/record/test_record.py, which has one TestVerdictRecordBuilder class or the existing Test class. Keep every existing test. Add tests that build() copies the new suite and run arguments into the record and always leaves reuse at None, that both default to None, and that a bad suite or run raises SEVerdictRecordInvalidSuite or SEVerdictRecordInvalidRun. Use a real DoneReport and DoneVerdict, as the existing tests do. This serves REQ-T06-32 criteria 6 and 9 (the record keeps the fingerprint of the checks' own code and the run that wrote it).\n\nSpecifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, UC-F5-05 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md. Rules: AGENT.md \"Tests\".\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.verdict.record.record: class VerdictRecordBuilder. __init__(self, logger: Optional[Logger] = None), status_of, check and verdict stay unchanged. build gains two arguments:\n    def build(self, report: DoneReport, commands: Mapping[str, Sequence[str]], outputs: Mapping[str, str], code: Optional[str] = None, files: Optional[Sequence[str]] = None, base_commit: Optional[str] = None, suite: Optional[str] = None, run: Optional[str] = None) -> VerdictRecord\n    It returns the same record as today, plus VerdictRecord.suite == suite and VerdictRecord.run == run, with VerdictRecord.reuse None. It raises what VerdictRecord raises on a bad suite or run: SEVerdictRecordInvalidSuite, SEVerdictRecordInvalidRun (package hscaffold.model.module.ticket.verdict.record.exception).\n\nBuilt on VerdictRecord (hscaffold.model.module.ticket.verdict.record.record), whose new fields are suite: Optional[str] (64 lowercase hexadecimal characters), run: Optional[str] (pattern r\"^\\d{8}T\\d{12}Z$\", such as \"20270101T120000123456Z\") and reuse: Optional[VerdictReuse]. VerdictReuse is in hscaffold.model.module.ticket.verdict.reuse.reuse, with fields run and merge_commit. DoneReport is in hscaffold.model.module.ticket.done.report.report and DoneVerdict in hscaffold.model.module.ticket.done.verdict.verdict.",
    "done_when": "`uv run ruff check tests/module/ticket/verdict/record/test_record.py` passes, and `uv run pytest tests/module/ticket/verdict/record -n 2` fails only on the missing suite and run arguments (it passes once K08 and K09 are done).",
    "interface": "Module hscaffold.module.ticket.verdict.record.record: class VerdictRecordBuilder. __init__(self, logger: Optional[Logger] = None), status_of, check and verdict stay unchanged. build gains two arguments:\n    def build(self, report: DoneReport, commands: Mapping[str, Sequence[str]], outputs: Mapping[str, str], code: Optional[str] = None, files: Optional[Sequence[str]] = None, base_commit: Optional[str] = None, suite: Optional[str] = None, run: Optional[str] = None) -> VerdictRecord\n    It returns the same record as today, plus VerdictRecord.suite == suite and VerdictRecord.run == run, with VerdictRecord.reuse None. It raises what VerdictRecord raises on a bad suite or run: SEVerdictRecordInvalidSuite, SEVerdictRecordInvalidRun (package hscaffold.model.module.ticket.verdict.record.exception).\n\nBuilt on VerdictRecord (hscaffold.model.module.ticket.verdict.record.record), whose new fields are suite: Optional[str] (64 lowercase hexadecimal characters), run: Optional[str] (pattern r\"^\\d{8}T\\d{12}Z$\", such as \"20270101T120000123456Z\") and reuse: Optional[VerdictReuse]. VerdictReuse is in hscaffold.model.module.ticket.verdict.reuse.reuse, with fields run and merge_commit. DoneReport is in hscaffold.model.module.ticket.done.report.report and DoneVerdict in hscaffold.model.module.ticket.done.verdict.verdict.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of SuiteFingerprint, the fingerprint of the checks' own code",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/verdict/fingerprint/suite/test_suite.py"
    ],
    "brief": "Create tests/module/ticket/verdict/fingerprint/suite/test_suite.py with one TestSuiteFingerprint class. It tests the fingerprint of the checks' own code, which REQ-T06-32 criterion 6 (Proposed) defines: the engine's version, the version of each language pack and the commands of its checks, harness.yaml with its overrides, and the project's root files that configure a run (its manifest, its lock file and its test configuration) as the tree holds them.\n\nBuild a real sample tree in tmp_path: a harness.yaml with the Python pack, a pyproject.toml, a uv.lock and a src file. Use the real PackSet. For another engine version, pass a PackageVersion subclass whose read() returns a fixed text, a stand-in rather than a mock. Test that:\n- the digest is 64 lowercase hexadecimal characters, and the same for the same tree;\n- it changes when one byte of harness.yaml, of a file below .hscaffold/overrides/, of pyproject.toml or of uv.lock changes;\n- it changes with another engine version;\n- it changes with another toolchain or command of the pack;\n- it does not change when src/feature.py changes;\n- files(config) lists harness.yaml and .hscaffold/overrides/ and the existing root files that match, sorted;\n- a PackageVersion whose read() raises PackageNotFoundError gives a digest and raises nothing.\n\nThe tests run on Windows, macOS and Linux: write bytes, not text with platform line endings.\n\nSpecifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, UC-F5-05 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, Platforms docs/specs/05-non-functional/platforms.md. Rules: AGENT.md \"Tests\". A coroutine, if any, runs through asyncio.run.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.verdict.fingerprint.suite.suite (file src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py):\nclass SuiteFingerprint:\n    HARNESS_FILE: ClassVar[str] = \"harness.yaml\"\n    OVERRIDES_FOLDER: ClassVar[str] = \".hscaffold/overrides/\"\n    UNKNOWN_VERSION: ClassVar[str] = \"unknown\"\n    def __init__(self, tree: Path, packs: Optional[PackSet] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None  # packs defaults to PackSet(), version to PackageVersion()\n    def files(self, config: HarnessConfig) -> List[str]\n        Gives the relative POSIX paths the digest covers, sorted, each once:\n        - HARNESS_FILE and OVERRIDES_FOLDER (a folder, ending in \"/\"), always listed;\n        - each existing file directly in the tree's root, or directly in a folder of PackSet.folders(config, pack) of a pack of PackSet.packs(config), whose relative path matches (PurePosixPath.match) one of pack.config_files() or the pattern of one of pack.mergeable_files() (MergeableFile.pattern).\n    def digest(self, config: HarnessConfig) -> str\n        Gives the hexadecimal SHA-256 (64 lowercase characters) of, in this order:\n        - the engine's version: PackageVersion.read(), or UNKNOWN_VERSION when it raises PackageNotFoundError;\n        - for each pack of PackSet.packs(config), in order: describe().id, describe().interface_version, PackSet.toolchain(config, pack), then the name, arguments and working_folder of each command of pack.commands(toolchain);\n        - CodeFingerprint(tree).digest(self.files(config)).\n        Raises nothing of its own. The same inputs give the same digest on every platform. One changed byte of a covered file, another engine version or another command of a pack gives another digest. A change to a file it does not cover gives the same digest.\nBuilt on:\n- PackSet (hscaffold.module.setup.generation.pack.set): packs(config) -> List[LanguagePack], toolchain(config, pack) -> str, folders(config, pack) -> List[str];\n- LanguagePack (hscaffold.extension.pack.pack): describe() -> PackDescription with id and interface_version, commands(toolchain) -> List[ToolchainCommand] with name, arguments and working_folder, config_files() -> List[str], mergeable_files() -> List[MergeableFile] with pattern;\n- PackageVersion (hscaffold.core.terminal.version.version): read() -> str, which raises PackageNotFoundError;\n- CodeFingerprint (hscaffold.module.ticket.verdict.fingerprint.fingerprint): digest(paths: Sequence[str]) -> str;\n- HarnessConfig (hscaffold.model.core.config.harness.config.config).",
    "done_when": "`uv run ruff check tests/module/ticket/verdict/fingerprint/suite` passes, and `uv run pytest tests/module/ticket/verdict/fingerprint/suite -n 2` fails only because hscaffold.module.ticket.verdict.fingerprint.suite.suite does not exist yet (it passes once K10 is done).",
    "interface": "Module hscaffold.module.ticket.verdict.fingerprint.suite.suite (file src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py):\nclass SuiteFingerprint:\n    HARNESS_FILE: ClassVar[str] = \"harness.yaml\"\n    OVERRIDES_FOLDER: ClassVar[str] = \".hscaffold/overrides/\"\n    UNKNOWN_VERSION: ClassVar[str] = \"unknown\"\n    def __init__(self, tree: Path, packs: Optional[PackSet] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None  # packs defaults to PackSet(), version to PackageVersion()\n    def files(self, config: HarnessConfig) -> List[str]\n        Gives the relative POSIX paths the digest covers, sorted, each once:\n        - HARNESS_FILE and OVERRIDES_FOLDER (a folder, ending in \"/\"), always listed;\n        - each existing file directly in the tree's root, or directly in a folder of PackSet.folders(config, pack) of a pack of PackSet.packs(config), whose relative path matches (PurePosixPath.match) one of pack.config_files() or the pattern of one of pack.mergeable_files() (MergeableFile.pattern).\n    def digest(self, config: HarnessConfig) -> str\n        Gives the hexadecimal SHA-256 (64 lowercase characters) of, in this order:\n        - the engine's version: PackageVersion.read(), or UNKNOWN_VERSION when it raises PackageNotFoundError;\n        - for each pack of PackSet.packs(config), in order: describe().id, describe().interface_version, PackSet.toolchain(config, pack), then the name, arguments and working_folder of each command of pack.commands(toolchain);\n        - CodeFingerprint(tree).digest(self.files(config)).\n        Raises nothing of its own. The same inputs give the same digest on every platform. One changed byte of a covered file, another engine version or another command of a pack gives another digest. A change to a file it does not cover gives the same digest.\nBuilt on:\n- PackSet (hscaffold.module.setup.generation.pack.set): packs(config) -> List[LanguagePack], toolchain(config, pack) -> str, folders(config, pack) -> List[str];\n- LanguagePack (hscaffold.extension.pack.pack): describe() -> PackDescription with id and interface_version, commands(toolchain) -> List[ToolchainCommand] with name, arguments and working_folder, config_files() -> List[str], mergeable_files() -> List[MergeableFile] with pattern;\n- PackageVersion (hscaffold.core.terminal.version.version): read() -> str, which raises PackageNotFoundError;\n- CodeFingerprint (hscaffold.module.ticket.verdict.fingerprint.fingerprint): digest(paths: Sequence[str]) -> str;\n- HarnessConfig (hscaffold.model.core.config.harness.config.config).",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of MergePipeline, whether CI runs the whole suite on the merge",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/push/pipeline/test_pipeline.py"
    ],
    "brief": "Create tests/module/ticket/push/pipeline/test_pipeline.py with one TestMergePipeline class. MergePipeline decides whether the project's pipeline runs the whole suite on the merge before it merges. D67 and REQ-T06-32 make the reuse of a verdict after a moved base branch depend on it. D47 says that when the engine cannot tell, today's behaviour is kept, so every doubtful case must give False.\n\nUse real HarnessConfig values (git.host github, gitlab, bitbucket and plain), real CI files written in tmp_path (.github/workflows/ci.yml, .gitlab-ci.yml, bitbucket-pipelines.yml) and real DonePack and DoneStep values whose test step runs, for example, [\"uv\", \"run\", \"pytest\"]. Cases:\n- a plain host is False;\n- no CI file is False;\n- a CI file with no job running the test command is False, as when an override removed the test job;\n- an unparsable or empty CI file is False and raises nothing;\n- a host stand-in whose pipeline_files returns a Degradation is False. Write the stand-in as a small GitHostAdapter subclass in its own file only if you need one, and list it as your blocked_by if it needs a file this task does not own;\n- a CI file whose job runs the test command of each selected pack is True;\n- two packs with only one covered is False;\n- a selection without a test step is True once a CI file exists.\n\nSpecifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md (criterion 8), D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md, UC-F5-08 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md. Rules: AGENT.md \"Tests\", no unittest.mock.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.push.pipeline.pipeline (file src/hscaffold/module/ticket/push/pipeline/pipeline.py):\nclass MergePipeline:\n    TEST: ClassVar[str] = \"test\"\n    def __init__(self, readers: Optional[Sequence[ProtectionReader]] = None, host: Optional[GitHostAdapter] = None, logger: Optional[Logger] = None) -> None\n        readers defaults to [GitHubProtectionReader(), GitLabProtectionReader(), BitbucketProtectionReader()].\n    def covers(self, config: HarnessConfig, tree: Path, selected: Sequence[DonePack]) -> bool\n        Tells whether the project's CI runs the whole suite on the merge before it merges. It returns False, in this order, when:\n        (1) config.git.host is GitHost.PLAIN;\n        (2) host is given and host.pipeline_files(config) returns a Degradation;\n        (3) no reader has HOST_ID == config.git.host.value;\n        (4) the tree holds no file matching one of that reader's CI_PATHS (tree.glob(pattern), files only);\n        (5) reader.read_jobs(tree, <relative POSIX path>) raises SEPipelineReadUnreadableError or SEPipelineReadUnparsableError on one of them. This is logged at WARNING and never raised;\n        (6) a DonePack of selected has a step whose command.name == TEST, and no PipelineJob of those files has a command that contains \" \".join(step.command.arguments).\n        It returns True otherwise: a selection with no test step is covered once a CI file exists. Raises nothing.\nBuilt on:\n- ProtectionReader (hscaffold.extension.adapter.git.protection): HOST_ID, CI_PATHS, read_jobs(root: Path, path: str) -> List[PipelineJob];\n- GitHubProtectionReader (hscaffold.extension.adapter.git.github.protection.protection, HOST_ID \"github\", CI_PATHS \".github/workflows/*.yml\" and \".github/workflows/*.yaml\"), GitLabProtectionReader (hscaffold.extension.adapter.git.gitlab.protection.protection, \".gitlab-ci.yml\"), BitbucketProtectionReader (hscaffold.extension.adapter.git.bitbucket.protection.protection, \"bitbucket-pipelines.yml\");\n- GitHostAdapter (hscaffold.extension.adapter.git.host): pipeline_files(config) -> Union[List[PipelineFile], Degradation];\n- Degradation (hscaffold.model.extension.adapter.git.degradation.degradation);\n- PipelineJob (hscaffold.model.extension.adapter.git.pipeline.job.job): command: str;\n- SEPipelineReadUnreadableError and SEPipelineReadUnparsableError (hscaffold.model.extension.adapter.git.exception);\n- GitHost (hscaffold.model.core.config.git.enums): GITHUB, GITLAB, BITBUCKET, PLAIN;\n- DonePack (hscaffold.model.module.ticket.done.pack.pack): pack: str, steps: List[DoneStep];\n- DoneStep (hscaffold.model.module.ticket.done.step.step): pack, command: ToolchainCommand, folder;\n- ToolchainCommand (hscaffold.model.extension.pack.toolchain.command.command): name, arguments, working_folder, cost_class;\n- HarnessConfig (hscaffold.model.core.config.harness.config.config): git.host.",
    "done_when": "`uv run ruff check tests/module/ticket/push/pipeline` passes, and `uv run pytest tests/module/ticket/push/pipeline -n 2` fails only because hscaffold.module.ticket.push.pipeline.pipeline does not exist yet (it passes once K11 is done).",
    "interface": "Module hscaffold.module.ticket.push.pipeline.pipeline (file src/hscaffold/module/ticket/push/pipeline/pipeline.py):\nclass MergePipeline:\n    TEST: ClassVar[str] = \"test\"\n    def __init__(self, readers: Optional[Sequence[ProtectionReader]] = None, host: Optional[GitHostAdapter] = None, logger: Optional[Logger] = None) -> None\n        readers defaults to [GitHubProtectionReader(), GitLabProtectionReader(), BitbucketProtectionReader()].\n    def covers(self, config: HarnessConfig, tree: Path, selected: Sequence[DonePack]) -> bool\n        Tells whether the project's CI runs the whole suite on the merge before it merges. It returns False, in this order, when:\n        (1) config.git.host is GitHost.PLAIN;\n        (2) host is given and host.pipeline_files(config) returns a Degradation;\n        (3) no reader has HOST_ID == config.git.host.value;\n        (4) the tree holds no file matching one of that reader's CI_PATHS (tree.glob(pattern), files only);\n        (5) reader.read_jobs(tree, <relative POSIX path>) raises SEPipelineReadUnreadableError or SEPipelineReadUnparsableError on one of them. This is logged at WARNING and never raised;\n        (6) a DonePack of selected has a step whose command.name == TEST, and no PipelineJob of those files has a command that contains \" \".join(step.command.arguments).\n        It returns True otherwise: a selection with no test step is covered once a CI file exists. Raises nothing.\nBuilt on:\n- ProtectionReader (hscaffold.extension.adapter.git.protection): HOST_ID, CI_PATHS, read_jobs(root: Path, path: str) -> List[PipelineJob];\n- GitHubProtectionReader (hscaffold.extension.adapter.git.github.protection.protection, HOST_ID \"github\", CI_PATHS \".github/workflows/*.yml\" and \".github/workflows/*.yaml\"), GitLabProtectionReader (hscaffold.extension.adapter.git.gitlab.protection.protection, \".gitlab-ci.yml\"), BitbucketProtectionReader (hscaffold.extension.adapter.git.bitbucket.protection.protection, \"bitbucket-pipelines.yml\");\n- GitHostAdapter (hscaffold.extension.adapter.git.host): pipeline_files(config) -> Union[List[PipelineFile], Degradation];\n- Degradation (hscaffold.model.extension.adapter.git.degradation.degradation);\n- PipelineJob (hscaffold.model.extension.adapter.git.pipeline.job.job): command: str;\n- SEPipelineReadUnreadableError and SEPipelineReadUnparsableError (hscaffold.model.extension.adapter.git.exception);\n- GitHost (hscaffold.model.core.config.git.enums): GITHUB, GITLAB, BITBUCKET, PLAIN;\n- DonePack (hscaffold.model.module.ticket.done.pack.pack): pack: str, steps: List[DoneStep];\n- DoneStep (hscaffold.model.module.ticket.done.step.step): pack, command: ToolchainCommand, folder;\n- ToolchainCommand (hscaffold.model.extension.pack.toolchain.command.command): name, arguments, working_folder, cost_class;\n- HarnessConfig (hscaffold.model.core.config.harness.config.config): git.host.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of ConventionSelection, the convention steps of the push run",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/done/check/convention/test_convention.py"
    ],
    "brief": "Create tests/module/ticket/done/check/convention/test_convention.py with one TestConventionSelection class. In the push run, the convention checks of each language pack (UC-F7-03) are still run on the ticket's changes merged onto the base branch (REQ-T06-32 criterion 4). Criterion 1 forbids running a linter, a type check or a test of the whole suite, so the convention check is the pack's convention suite, tests/convention, run with its test command after its install command.\n\nUse real DonePack, DoneStep and ToolchainCommand values, and a tree in tmp_path. Test that:\n- a pack whose folder holds tests/convention gets its install steps, then one step named convention whose arguments are the test arguments followed by tests/convention, with the same folder, working_folder and cost_class;\n- a pack whose folder has no tests/convention gets no step;\n- a pack without a test step gets no step;\n- the result holds one DonePack per input, in order, with the same pack IDs;\n- a pack in a sub-folder (folder \"backend\") looks for backend/tests/convention.\n\nSpecifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, UC-F5-08 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md. Rules: AGENT.md \"Tests\".\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.done.check.convention.convention (file src/hscaffold/module/ticket/done/check/convention/convention.py):\nclass ConventionSelection:\n    SUITE_FOLDER: ClassVar[str] = \"tests/convention\"\n    STEP_NAME: ClassVar[str] = \"convention\"\n    TEST: ClassVar[str] = \"test\"\n    INSTALL: ClassVar[str] = \"install\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def select(self, selected: Sequence[DonePack], tree: Path) -> List[DonePack]\n        Gives one DonePack per item of selected, in order, with the same pack ID. An item's steps are empty when it has no step whose command.name == TEST, or when tree / <that test step's folder> / SUITE_FOLDER is not a folder (folder \".\" being the tree's root). Otherwise its steps are:\n        - the item's steps whose command.name == INSTALL, in order;\n        - then DoneStep(pack=item.pack, folder=test.folder, command=ToolchainCommand(name=STEP_NAME, arguments=[*test.command.arguments, SUITE_FOLDER], working_folder=test.command.working_folder, cost_class=test.command.cost_class)).\n        Raises nothing. Runs nothing.\nBuilt on DonePack (hscaffold.model.module.ticket.done.pack.pack: pack: str, steps: List[DoneStep] = []), DoneStep (hscaffold.model.module.ticket.done.step.step: pack: str, command: ToolchainCommand, folder: str = \".\") and ToolchainCommand (hscaffold.model.extension.pack.toolchain.command.command: name: str, arguments: List[str], working_folder: str = \".\", cost_class: CostClass).",
    "done_when": "`uv run ruff check tests/module/ticket/done/check/convention` passes, and `uv run pytest tests/module/ticket/done/check/convention -n 2` fails only because hscaffold.module.ticket.done.check.convention.convention does not exist yet (it passes once K12 is done).",
    "interface": "Module hscaffold.module.ticket.done.check.convention.convention (file src/hscaffold/module/ticket/done/check/convention/convention.py):\nclass ConventionSelection:\n    SUITE_FOLDER: ClassVar[str] = \"tests/convention\"\n    STEP_NAME: ClassVar[str] = \"convention\"\n    TEST: ClassVar[str] = \"test\"\n    INSTALL: ClassVar[str] = \"install\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def select(self, selected: Sequence[DonePack], tree: Path) -> List[DonePack]\n        Gives one DonePack per item of selected, in order, with the same pack ID. An item's steps are empty when it has no step whose command.name == TEST, or when tree / <that test step's folder> / SUITE_FOLDER is not a folder (folder \".\" being the tree's root). Otherwise its steps are:\n        - the item's steps whose command.name == INSTALL, in order;\n        - then DoneStep(pack=item.pack, folder=test.folder, command=ToolchainCommand(name=STEP_NAME, arguments=[*test.command.arguments, SUITE_FOLDER], working_folder=test.command.working_folder, cost_class=test.command.cost_class)).\n        Raises nothing. Runs nothing.\nBuilt on DonePack (hscaffold.model.module.ticket.done.pack.pack: pack: str, steps: List[DoneStep] = []), DoneStep (hscaffold.model.module.ticket.done.step.step: pack: str, command: ToolchainCommand, folder: str = \".\") and ToolchainCommand (hscaffold.model.extension.pack.toolchain.command.command: name: str, arguments: List[str], working_folder: str = \".\", cost_class: CostClass).",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the push mode of DoneCheck (REQ-T06-32 criteria 1 to 9)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/done/check/push/helpers.py",
      "tests/module/ticket/done/check/push/test_reuse.py",
      "tests/module/ticket/done/check/push/test_rerun.py",
      "tests/module/ticket/done/check/push/test_pipeline.py",
      "tests/module/ticket/done/check/reuse/test_reuse.py",
      "tests/module/ticket/done/check/push/suite_pack.py"
    ],
    "brief": "Write the tests of the push run of the done check, as the Tests section of REQ-T06-32 describes: a sample project with a stand-in pipeline, and a push run after each of these:\n- the base branch moved;\n- a conflicting merge;\n- a broken convention;\n- a change of an own file;\n- a change of the pack's commands;\n- a change of the lock file;\n- on plain Git.\n\nAll must run on Windows, macOS and Linux. tests/module/ticket/done/check/ already holds 5 of 5 Python files, so the new tests go in a sub-folder, tests/module/ticket/done/check/push/. Reuse the existing helpers by import, without editing them: tests.module.ticket.done.check.helpers (a_project, a_done_check, run_check, git, write, push_to_origin, TICKET_ID...) and tests.module.ticket.done.check.reuse.helpers (a_clean_project, mark_evidence, rewritten, verdict_file, PACK_CHECKS). tests/module/ticket/done/check/stand_in_pack.py is owned by no task of this ticket: read it, never change it.\n\nFiles:\n- push/helpers.py. Shared helpers:\n  - write and commit, on origin/develop, a .github/workflows/ci.yml whose job runs the sample pack's test command;\n  - a sample tests/convention suite, with a variant that fails;\n  - move the base branch with an unrelated commit;\n  - run the check with push=True through asyncio.run.\n- push/test_reuse.py, class TestDoneCheckPushReuse:\n  - criterion 1: the last verdict passed, nothing changed, the base moved and the CI file covers the test command, so report.reused is True and the lint, typecheck and test evidence files are not written again (mark_evidence and rewritten), while the merge verdict (DoneCheck.MERGE_CHECK) and the <pack>-convention verdict ran;\n  - criterion 2: a change on develop that conflicts with an own file fails the merge verdict with one failure per conflicting file;\n  - criterion 3: a broken link in a document fails the documents verdict and names it;\n  - criterion 4: a failing convention test fails the report;\n  - criterion 9: the verdict file holds reuse.run equal to the run of the first, full record and reuse.merge-commit equal to the new origin/develop commit, and the last PROGRESS.md event equals DoneCheck.REUSED_EVENT.format(...) + DoneCheck.REUSE_SOURCE.format(run=..., commit=...).\n- push/test_rerun.py, class TestDoneCheckPushRerun:\n  - criterion 5: one changed byte of an own file runs every check again;\n  - criterion 6: a changed uv.lock or pyproject.toml on develop that the merged tree holds, or a changed harness.yaml, runs every check again;\n  - criterion 7: no verdict file, an unreadable one, or a record with no suite or run (as written before T9.72) runs every check again.\n- push/test_pipeline.py, class TestDoneCheckPushPipeline. Criterion 8: with git.host plain, without the CI file, or with a CI file that no longer runs the test command, a moved base branch runs every check again, and with the base unchanged the verdict is still reused.\n- reuse/test_reuse.py. Update the existing tests of the reuse outside the push run:\n  - the reused event is now DoneCheck.REUSED_EVENT.format(passed=..., failed=..., skipped=...) + DoneCheck.REUSE_SOURCE.format(run=<run of the first record>, commit=<start commit>);\n  - a full record now holds suite and run, and a reused record holds a reuse object;\n  - the start commit that moved outside the push run still runs every check again.\n  Keep every other existing test as it is.\n\nSpecifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, UC-F5-05 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md, UC-F5-08 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md, Platforms docs/specs/05-non-functional/platforms.md. Rules: AGENT.md \"Tests\": one Test<Subject> class per file, no __init__.py, coroutines through asyncio.run, no mocks.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.done.check.check: class DoneCheck(TicketFlow).\nUnchanged ClassVars: EVIDENCE_FOLDER = \"tests-evidences\", MERGE_CHECK = \"onto-the-development-branch\", EVENT = \"Done check: {passed} passed, {failed} failed, {skipped} not applicable\", REUSED_EVENT = \"Done check: verdict reused, {passed} passed, {failed} failed, {skipped} not applicable\" (text unchanged), SLOT_FOLDER.\nNew ClassVars:\n    REUSE_SOURCE: ClassVar[str] = \" (from run {run}, merge checked onto {commit})\"\n    RUN_FORMAT: ClassVar[str] = \"%Y%m%dT%H%M%S%fZ\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, pipeline: Optional[MergePipeline] = None, logger: Optional[Logger] = None) -> None  # pipeline defaults to MergePipeline()\nown_files, code_files and show are unchanged.\n    async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None, push: bool = False) -> DoneReport  # raises what it raises today\nBehaviour:\n- A full run writes a VerdictRecord with the new fields suite = SuiteFingerprint(<built tree path>, packs).digest(config), run = datetime.now(timezone.utc).strftime(RUN_FORMAT) and reuse = None, then the event EVENT.\n- The last record is reusable only when all of these hold:\n  - it exists and reads;\n  - it passed;\n  - its code and files equal the fingerprint and the code files now;\n  - its suite equals the new SuiteFingerprint digest (None never does);\n  - its run is not None;\n  - either its base_commit equals the start commit of the built tree, or push is True and pipeline.covers(config, <tree path>, <DoneSelection of the merged tree>) is True.\n  A tree with conflicts is never reused.\n- A reuse outside the push run checks only the documents, as today.\n- A reuse in the push run runs, in one gate, a fresh merge verdict (MERGE_CHECK), the steps of ConventionSelection().select(<DoneSelection of the merged tree>, <tree path>) (verdicts named \"<pack>-install\" and \"<pack>-convention\") and the documents. No lint, typecheck or test step of the whole suite runs. The fresh verdicts replace the previous ones of the same name, and the others keep their order.\n- A reused record keeps the previous checks (with the fresh ones replacing theirs), code, files, base_commit and suite. It gets passed from the report, a new run, and reuse = VerdictReuse(run=<previous.reuse.run when previous.reuse else previous.run>, merge_commit=<start commit of the built tree>). report.reused is True.\n- On a reuse, the PROGRESS.md event is REUSED_EVENT.format(passed=, failed=, skipped=) + REUSE_SOURCE.format(run=<reuse.run>, commit=<reuse.merge_commit>).\nRecord fields: VerdictRecord (hscaffold.model.module.ticket.verdict.record.record) gains suite: Optional[str], run: Optional[str] (r\"^\\d{8}T\\d{12}Z$\") and reuse: Optional[VerdictReuse]. In JSON, reuse holds {\"run\", \"merge-commit\"}. VerdictReuse (hscaffold.model.module.ticket.verdict.reuse.reuse) has fields run: str and merge_commit: str.\nMergePipeline (hscaffold.module.ticket.push.pipeline.pipeline): covers(config, tree, selected) -> bool. It is False for a plain git.host, with no CI file of the host in the tree, or when a selected pack's test command (\" \".join(arguments)) is in no CI job command.\nConventionSelection (hscaffold.module.ticket.done.check.convention.convention): select(selected, tree) -> List[DonePack]. For a pack whose folder holds tests/convention, it gives its install steps, then a step named \"convention\" running the test command followed by \"tests/convention\".\nSuiteFingerprint (hscaffold.module.ticket.verdict.fingerprint.suite.suite): digest(config) covers the engine's version, each pack's id, interface version, toolchain and commands, harness.yaml, .hscaffold/overrides/, and the root files that match each pack's config_files() or mergeable_files() patterns.",
    "done_when": "`uv run ruff check tests/module/ticket/done/check/push tests/module/ticket/done/check/reuse` passes, and `uv run pytest tests/module/ticket/done/check/push tests/module/ticket/done/check/reuse -n 2` fails only on the missing push argument, REUSE_SOURCE and the new record fields (it passes once K13 is done).",
    "interface": "Module hscaffold.module.ticket.done.check.check: class DoneCheck(TicketFlow).\nUnchanged ClassVars: EVIDENCE_FOLDER = \"tests-evidences\", MERGE_CHECK = \"onto-the-development-branch\", EVENT = \"Done check: {passed} passed, {failed} failed, {skipped} not applicable\", REUSED_EVENT = \"Done check: verdict reused, {passed} passed, {failed} failed, {skipped} not applicable\" (text unchanged), SLOT_FOLDER.\nNew ClassVars:\n    REUSE_SOURCE: ClassVar[str] = \" (from run {run}, merge checked onto {commit})\"\n    RUN_FORMAT: ClassVar[str] = \"%Y%m%dT%H%M%S%fZ\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, pipeline: Optional[MergePipeline] = None, logger: Optional[Logger] = None) -> None  # pipeline defaults to MergePipeline()\nown_files, code_files and show are unchanged.\n    async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None, push: bool = False) -> DoneReport  # raises what it raises today\nBehaviour:\n- A full run writes a VerdictRecord with the new fields suite = SuiteFingerprint(<built tree path>, packs).digest(config), run = datetime.now(timezone.utc).strftime(RUN_FORMAT) and reuse = None, then the event EVENT.\n- The last record is reusable only when all of these hold:\n  - it exists and reads;\n  - it passed;\n  - its code and files equal the fingerprint and the code files now;\n  - its suite equals the new SuiteFingerprint digest (None never does);\n  - its run is not None;\n  - either its base_commit equals the start commit of the built tree, or push is True and pipeline.covers(config, <tree path>, <DoneSelection of the merged tree>) is True.\n  A tree with conflicts is never reused.\n- A reuse outside the push run checks only the documents, as today.\n- A reuse in the push run runs, in one gate, a fresh merge verdict (MERGE_CHECK), the steps of ConventionSelection().select(<DoneSelection of the merged tree>, <tree path>) (verdicts named \"<pack>-install\" and \"<pack>-convention\") and the documents. No lint, typecheck or test step of the whole suite runs. The fresh verdicts replace the previous ones of the same name, and the others keep their order.\n- A reused record keeps the previous checks (with the fresh ones replacing theirs), code, files, base_commit and suite. It gets passed from the report, a new run, and reuse = VerdictReuse(run=<previous.reuse.run when previous.reuse else previous.run>, merge_commit=<start commit of the built tree>). report.reused is True.\n- On a reuse, the PROGRESS.md event is REUSED_EVENT.format(passed=, failed=, skipped=) + REUSE_SOURCE.format(run=<reuse.run>, commit=<reuse.merge_commit>).\nRecord fields: VerdictRecord (hscaffold.model.module.ticket.verdict.record.record) gains suite: Optional[str], run: Optional[str] (r\"^\\d{8}T\\d{12}Z$\") and reuse: Optional[VerdictReuse]. In JSON, reuse holds {\"run\", \"merge-commit\"}. VerdictReuse (hscaffold.model.module.ticket.verdict.reuse.reuse) has fields run: str and merge_commit: str.\nMergePipeline (hscaffold.module.ticket.push.pipeline.pipeline): covers(config, tree, selected) -> bool. It is False for a plain git.host, with no CI file of the host in the tree, or when a selected pack's test command (\" \".join(arguments)) is in no CI job command.\nConventionSelection (hscaffold.module.ticket.done.check.convention.convention): select(selected, tree) -> List[DonePack]. For a pack whose folder holds tests/convention, it gives its install steps, then a step named \"convention\" running the test command followed by \"tests/convention\".\nSuiteFingerprint (hscaffold.module.ticket.verdict.fingerprint.suite.suite): digest(config) covers the engine's version, each pack's id, interface version, toolchain and commands, harness.yaml, .hscaffold/overrides/, and the root files that match each pack's config_files() or mergeable_files() patterns.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the finish run as the push run",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/finish/finish/check/test_reuse.py"
    ],
    "brief": "Create tests/module/ticket/finish/finish/check/test_reuse.py with one TestTicketFinishReuse class. It tests that the finish, the run after the person's push approval (BR-F5-07, UC-F5-08 step 1), runs the done check as the push run. Reuse the helpers of tests/module/ticket/finish/finish/helpers.py (a_project, a_finish, a_stand_in, committed_files, events, origin_of) and of tests/module/ticket/finish/finish/check/test_check.py by import. Never edit them: they are not this task's files.\n\nCases:\n- an approved ticket with a passing verdict, and a base branch moved by an unrelated commit whose tree holds a .github/workflows/ci.yml that runs the pack's test command: finish commits and pushes, the done check reports reused, and the lint, typecheck and test evidence files are not written again;\n- the same, with a convention test that fails on the merged tree: SETicketFinishCheckFailed is raised and nothing is committed (REQ-T06-32 criterion 4);\n- the same, without the CI file: every check runs again (criterion 8).\n\nCheck whether the Git host stand-in of a_stand_in returns a Degradation from pipeline_files. If it does, the pipeline never counts with it. Then build the TicketFinish with a host whose pipeline_files returns a list, or report it in blocked_by if that needs a file this task does not own.\n\nSpecifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, UC-F5-08 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md. Rules: AGENT.md \"Tests\", coroutines through asyncio.run.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.finish.finish: class TicketFinish(AsyncRunnable). Its constructor, ClassVars, title, message, initialize, run and close are unchanged:\n    def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, host: Optional[GitHostAdapter] = None, mergeable: Optional[MergeableFileSet] = None, git: Optional[GitProcess] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\nChanged behaviour of its private _check(): when an own file changed, it runs await DoneCheck(self.root, self.console, self.packs, MergePipeline(host=self.host)).check(self.ticket_id, self.own_files, push=True), keeps the DoneReport in self.report, and raises SETicketFinishCheckFailed (hscaffold.module.ticket.finish.exception) when report.passed is False, so nothing is committed.\nDoneCheck (hscaffold.module.ticket.done.check.check):\n    __init__(root, console=None, packs=None, pipeline: Optional[MergePipeline] = None, logger=None)\n    async check(ticket_id, own_files=None, push: bool = False) -> DoneReport\n  In the push run, it reuses the last passing verdict when the own files and the checks' own code are unchanged and either the base commit is unchanged or MergePipeline.covers(...) is True. It then runs only the merge, the install and convention steps (tests/convention with the pack's test command) and the documents, and reports reused = True.\nMergePipeline (hscaffold.module.ticket.push.pipeline.pipeline): __init__(readers=None, host: Optional[GitHostAdapter] = None, logger=None). covers(config, tree, selected) -> bool is False when host.pipeline_files(config) returns a Degradation, for a plain git.host, with no CI file, or when no CI job runs a selected pack's test command.",
    "done_when": "`uv run ruff check tests/module/ticket/finish/finish/check/test_reuse.py` passes, and `uv run pytest tests/module/ticket/finish/finish/check -n 2` fails only on the reuse cases (they pass once K13 and K14 are done).",
    "interface": "Module hscaffold.module.ticket.finish.finish: class TicketFinish(AsyncRunnable). Its constructor, ClassVars, title, message, initialize, run and close are unchanged:\n    def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, host: Optional[GitHostAdapter] = None, mergeable: Optional[MergeableFileSet] = None, git: Optional[GitProcess] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\nChanged behaviour of its private _check(): when an own file changed, it runs await DoneCheck(self.root, self.console, self.packs, MergePipeline(host=self.host)).check(self.ticket_id, self.own_files, push=True), keeps the DoneReport in self.report, and raises SETicketFinishCheckFailed (hscaffold.module.ticket.finish.exception) when report.passed is False, so nothing is committed.\nDoneCheck (hscaffold.module.ticket.done.check.check):\n    __init__(root, console=None, packs=None, pipeline: Optional[MergePipeline] = None, logger=None)\n    async check(ticket_id, own_files=None, push: bool = False) -> DoneReport\n  In the push run, it reuses the last passing verdict when the own files and the checks' own code are unchanged and either the base commit is unchanged or MergePipeline.covers(...) is True. It then runs only the merge, the install and convention steps (tests/convention with the pack's test command) and the documents, and reports reused = True.\nMergePipeline (hscaffold.module.ticket.push.pipeline.pipeline): __init__(readers=None, host: Optional[GitHostAdapter] = None, logger=None). covers(config, tree, selected) -> bool is False when host.pipeline_files(config) returns a Degradation, for a plain git.host, with no CI file, or when no CI job runs a selected pack's test command.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K08",
    "title": "VerdictReuse model and the suite, run and reuse fields of VerdictRecord",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/verdict/reuse/__init__.py",
      "src/hscaffold/model/module/ticket/verdict/reuse/reuse.py",
      "src/hscaffold/model/module/ticket/verdict/reuse/exception/__init__.py",
      "src/hscaffold/model/module/ticket/verdict/reuse/exception/verdict_reuse_exceptions.py",
      "src/hscaffold/model/module/ticket/verdict/record/record.py",
      "src/hscaffold/model/module/ticket/verdict/record/exception/__init__.py",
      "src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py"
    ],
    "brief": "Add the models that let the verdict file say that a verdict was reused, from which run, and onto which commit of the base branch the merge was checked (REQ-T06-32 criterion 9). They also keep the fingerprint of the checks' own code (criterion 6).\n\n1. Create the package hscaffold.model.module.ticket.verdict.reuse with VerdictReuse and its exceptions, exactly as the interface says.\n2. Add suite, run and reuse to VerdictRecord, with their validators, after base_commit.\n3. Add the three exceptions to verdict_record_exceptions.py, sorted by name after the base class, and re-export them in the sorted __all__ of the package.\n\nFollow AGENT.md \"Pydantic models\" and \"Exceptions\":\n- Field(description=...) on each field, a validator of mode=\"before\" raising the field's own exception, and no @classmethod;\n- a bool is refused, and strings are stripped;\n- messages follow the exception-and-log-messages skill: \"Invalid <field>: {value!r}.\" then \"Must be ...\";\n- the model never logs and imports only hscaffold.model and hscaffold.core.exception;\n- Google docstrings with Attributes: listing every field and ClassVar.\nThe old verdict files have no suite, run or reuse key and must still read (the defaults are None).\n\nSpecifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, UC-F5-05 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.module.ticket.verdict.reuse.reuse (file src/hscaffold/model/module/ticket/verdict/reuse/reuse.py):\nclass VerdictReuse(BaseModel):\n    RUN_PATTERN: ClassVar[str] = r\"^\\d{8}T\\d{12}Z$\"  # a done-check run ID: its UTC time written with \"%Y%m%dT%H%M%S%fZ\", such as \"20270101T120000123456Z\"\n    COMMIT_PATTERN: ClassVar[str] = r\"^[0-9a-f]{40}([0-9a-f]{24})?$\"\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    run: str = Field(description=...)  # required: the run whose passing verdict was reused, stripped\n    merge_commit: str = Field(description=...)  # required, JSON key \"merge-commit\": the commit of the base branch the merge was checked onto, stripped\n    @field_validator(\"run\", mode=\"before\") validate_run(cls, value: JsonValue) -> str: raises SEVerdictReuseInvalidRun when the value is not a str (a bool included) or does not match RUN_PATTERN once stripped\n    @field_validator(\"merge_commit\", mode=\"before\") validate_merge_commit(cls, value: JsonValue) -> str: raises SEVerdictReuseInvalidMergeCommit when the value is not a str or does not match COMMIT_PATTERN once stripped\n\nPackage hscaffold.model.module.ticket.verdict.reuse.exception (file src/hscaffold/model/module/ticket/verdict/reuse/exception/verdict_reuse_exceptions.py, re-exported by exception/__init__.py in a sorted __all__):\n    class SEInvalidVerdictReuseException(SEInvalidModelException)  # SEInvalidModelException from hscaffold.core.exception\n    class SEVerdictReuseInvalidMergeCommit(SEInvalidVerdictReuseException)\n    class SEVerdictReuseInvalidRun(SEInvalidVerdictReuseException)\n    Each is built with two arguments, the message then the action, as SEVerdictRecordInvalidTicket is.\n\nModule hscaffold.model.module.ticket.verdict.record.record: class VerdictRecord(BaseModel). Its ClassVars (TICKET_PATTERN, CODE_PATTERN, COMMIT_PATTERN), fields (ticket: str, passed: bool, checks: List[VerdictCheck], code: Optional[str] = None, files: List[str] = [], base_commit: Optional[str] = None), validators and property failing stay unchanged. After base_commit it gains:\n    suite: Optional[str] = None  # the SHA-256 of the checks' own code. validate_suite (mode=\"before\") returns None for None, else the stripped value, and raises SEVerdictRecordInvalidSuite when it is not a str matching CODE_PATTERN\n    run: Optional[str] = None  # the ID of the done-check run that wrote the record. validate_run (mode=\"before\") returns None for None, else the stripped value, and raises SEVerdictRecordInvalidRun when it is not a str matching VerdictReuse.RUN_PATTERN\n    reuse: Optional[VerdictReuse] = None  # None when the checks ran, else where the verdict was reused from. validate_reuse (mode=\"before\") accepts None, a VerdictReuse or a dict of its keys. It raises SEVerdictRecordInvalidReuse on any other value, and on a dict that VerdictReuse refuses (ValidationError or SEInvalidModelException, re-raised with from error)\n    JSON keys: \"suite\", \"run\", and \"reuse\" holding {\"run\", \"merge-commit\"}.\n\nPackage hscaffold.model.module.ticket.verdict.record.exception: adds to its sorted __all__ three new classes of verdict_record_exceptions.py, each a subclass of SEInvalidVerdictRecordException and built with (message, action): SEVerdictRecordInvalidReuse, SEVerdictRecordInvalidRun, SEVerdictRecordInvalidSuite.",
    "done_when": "`uv run pytest tests/model/module/ticket/verdict -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/ticket/verdict` and `uv run mypy src/hscaffold/model/module/ticket/verdict` pass.",
    "interface": "Module hscaffold.model.module.ticket.verdict.reuse.reuse (file src/hscaffold/model/module/ticket/verdict/reuse/reuse.py):\nclass VerdictReuse(BaseModel):\n    RUN_PATTERN: ClassVar[str] = r\"^\\d{8}T\\d{12}Z$\"  # a done-check run ID: its UTC time written with \"%Y%m%dT%H%M%S%fZ\", such as \"20270101T120000123456Z\"\n    COMMIT_PATTERN: ClassVar[str] = r\"^[0-9a-f]{40}([0-9a-f]{24})?$\"\n    model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)\n    run: str = Field(description=...)  # required: the run whose passing verdict was reused, stripped\n    merge_commit: str = Field(description=...)  # required, JSON key \"merge-commit\": the commit of the base branch the merge was checked onto, stripped\n    @field_validator(\"run\", mode=\"before\") validate_run(cls, value: JsonValue) -> str: raises SEVerdictReuseInvalidRun when the value is not a str (a bool included) or does not match RUN_PATTERN once stripped\n    @field_validator(\"merge_commit\", mode=\"before\") validate_merge_commit(cls, value: JsonValue) -> str: raises SEVerdictReuseInvalidMergeCommit when the value is not a str or does not match COMMIT_PATTERN once stripped\n\nPackage hscaffold.model.module.ticket.verdict.reuse.exception (file src/hscaffold/model/module/ticket/verdict/reuse/exception/verdict_reuse_exceptions.py, re-exported by exception/__init__.py in a sorted __all__):\n    class SEInvalidVerdictReuseException(SEInvalidModelException)  # SEInvalidModelException from hscaffold.core.exception\n    class SEVerdictReuseInvalidMergeCommit(SEInvalidVerdictReuseException)\n    class SEVerdictReuseInvalidRun(SEInvalidVerdictReuseException)\n    Each is built with two arguments, the message then the action, as SEVerdictRecordInvalidTicket is.\n\nModule hscaffold.model.module.ticket.verdict.record.record: class VerdictRecord(BaseModel). Its ClassVars (TICKET_PATTERN, CODE_PATTERN, COMMIT_PATTERN), fields (ticket: str, passed: bool, checks: List[VerdictCheck], code: Optional[str] = None, files: List[str] = [], base_commit: Optional[str] = None), validators and property failing stay unchanged. After base_commit it gains:\n    suite: Optional[str] = None  # the SHA-256 of the checks' own code. validate_suite (mode=\"before\") returns None for None, else the stripped value, and raises SEVerdictRecordInvalidSuite when it is not a str matching CODE_PATTERN\n    run: Optional[str] = None  # the ID of the done-check run that wrote the record. validate_run (mode=\"before\") returns None for None, else the stripped value, and raises SEVerdictRecordInvalidRun when it is not a str matching VerdictReuse.RUN_PATTERN\n    reuse: Optional[VerdictReuse] = None  # None when the checks ran, else where the verdict was reused from. validate_reuse (mode=\"before\") accepts None, a VerdictReuse or a dict of its keys. It raises SEVerdictRecordInvalidReuse on any other value, and on a dict that VerdictReuse refuses (ValidationError or SEInvalidModelException, re-raised with from error)\n    JSON keys: \"suite\", \"run\", and \"reuse\" holding {\"run\", \"merge-commit\"}.\n\nPackage hscaffold.model.module.ticket.verdict.record.exception: adds to its sorted __all__ three new classes of verdict_record_exceptions.py, each a subclass of SEInvalidVerdictRecordException and built with (message, action): SEVerdictRecordInvalidReuse, SEVerdictRecordInvalidRun, SEVerdictRecordInvalidSuite.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K10",
    "title": "SuiteFingerprint, the fingerprint of the checks' own code",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/module/ticket/verdict/fingerprint/suite/__init__.py",
      "src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py"
    ],
    "brief": "Create SuiteFingerprint, which fingerprints the checks' own code as REQ-T06-32 criterion 6 (Proposed) defines it: the engine's version, the version of each language pack and the commands of its checks, harness.yaml with its overrides, and the project's root files that configure a run (manifest, lock file, test configuration) as the merged tree holds them. DoneCheck compares it with the fingerprint of the last passing verdict, and runs the whole suite when it differs.\n\nImplement exactly the interface. Reuse CodeFingerprint for the bytes of the files, so the digest is the same on Windows, macOS and Linux. Name no language: the files come from each pack's config_files() and mergeable_files() patterns, never from a list written in Python (AGENT.md \"Data and enums\"). The class is no runnable and starts no process. It logs at DEBUG the number of files and packs covered, never a content (AGENT.md \"Logging\"), and at WARNING an unknown engine version. It has Google docstrings, with Attributes: listing the ClassVars.\n\nSpecifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, UC-F5-05 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, Platforms docs/specs/05-non-functional/platforms.md.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.verdict.fingerprint.suite.suite (file src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py):\nclass SuiteFingerprint:\n    HARNESS_FILE: ClassVar[str] = \"harness.yaml\"\n    OVERRIDES_FOLDER: ClassVar[str] = \".hscaffold/overrides/\"\n    UNKNOWN_VERSION: ClassVar[str] = \"unknown\"\n    def __init__(self, tree: Path, packs: Optional[PackSet] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None  # packs defaults to PackSet(), version to PackageVersion()\n    def files(self, config: HarnessConfig) -> List[str]\n        Gives the relative POSIX paths the digest covers, sorted, each once:\n        - HARNESS_FILE and OVERRIDES_FOLDER (a folder, ending in \"/\"), always listed;\n        - each existing file directly in the tree's root, or directly in a folder of PackSet.folders(config, pack) of a pack of PackSet.packs(config), whose relative path matches (PurePosixPath.match) one of pack.config_files() or the pattern of one of pack.mergeable_files() (MergeableFile.pattern).\n    def digest(self, config: HarnessConfig) -> str\n        Gives the hexadecimal SHA-256 (64 lowercase characters) of, in this order:\n        - the engine's version: PackageVersion.read(), or UNKNOWN_VERSION when it raises PackageNotFoundError;\n        - for each pack of PackSet.packs(config), in order: describe().id, describe().interface_version, PackSet.toolchain(config, pack), then the name, arguments and working_folder of each command of pack.commands(toolchain);\n        - CodeFingerprint(tree).digest(self.files(config)).\n        Raises nothing of its own. The same inputs give the same digest on every platform. One changed byte of a covered file, another engine version or another command of a pack gives another digest. A change to a file it does not cover gives the same digest.\nBuilt on:\n- PackSet (hscaffold.module.setup.generation.pack.set): packs(config) -> List[LanguagePack], toolchain(config, pack) -> str, folders(config, pack) -> List[str];\n- LanguagePack (hscaffold.extension.pack.pack): describe() -> PackDescription with id and interface_version, commands(toolchain) -> List[ToolchainCommand] with name, arguments and working_folder, config_files() -> List[str], mergeable_files() -> List[MergeableFile] with pattern;\n- PackageVersion (hscaffold.core.terminal.version.version): read() -> str, which raises PackageNotFoundError;\n- CodeFingerprint (hscaffold.module.ticket.verdict.fingerprint.fingerprint): digest(paths: Sequence[str]) -> str;\n- HarnessConfig (hscaffold.model.core.config.harness.config.config).",
    "done_when": "`uv run pytest tests/module/ticket/verdict/fingerprint -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/verdict/fingerprint` and `uv run mypy src/hscaffold/module/ticket/verdict/fingerprint` pass.",
    "interface": "Module hscaffold.module.ticket.verdict.fingerprint.suite.suite (file src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py):\nclass SuiteFingerprint:\n    HARNESS_FILE: ClassVar[str] = \"harness.yaml\"\n    OVERRIDES_FOLDER: ClassVar[str] = \".hscaffold/overrides/\"\n    UNKNOWN_VERSION: ClassVar[str] = \"unknown\"\n    def __init__(self, tree: Path, packs: Optional[PackSet] = None, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None) -> None  # packs defaults to PackSet(), version to PackageVersion()\n    def files(self, config: HarnessConfig) -> List[str]\n        Gives the relative POSIX paths the digest covers, sorted, each once:\n        - HARNESS_FILE and OVERRIDES_FOLDER (a folder, ending in \"/\"), always listed;\n        - each existing file directly in the tree's root, or directly in a folder of PackSet.folders(config, pack) of a pack of PackSet.packs(config), whose relative path matches (PurePosixPath.match) one of pack.config_files() or the pattern of one of pack.mergeable_files() (MergeableFile.pattern).\n    def digest(self, config: HarnessConfig) -> str\n        Gives the hexadecimal SHA-256 (64 lowercase characters) of, in this order:\n        - the engine's version: PackageVersion.read(), or UNKNOWN_VERSION when it raises PackageNotFoundError;\n        - for each pack of PackSet.packs(config), in order: describe().id, describe().interface_version, PackSet.toolchain(config, pack), then the name, arguments and working_folder of each command of pack.commands(toolchain);\n        - CodeFingerprint(tree).digest(self.files(config)).\n        Raises nothing of its own. The same inputs give the same digest on every platform. One changed byte of a covered file, another engine version or another command of a pack gives another digest. A change to a file it does not cover gives the same digest.\nBuilt on:\n- PackSet (hscaffold.module.setup.generation.pack.set): packs(config) -> List[LanguagePack], toolchain(config, pack) -> str, folders(config, pack) -> List[str];\n- LanguagePack (hscaffold.extension.pack.pack): describe() -> PackDescription with id and interface_version, commands(toolchain) -> List[ToolchainCommand] with name, arguments and working_folder, config_files() -> List[str], mergeable_files() -> List[MergeableFile] with pattern;\n- PackageVersion (hscaffold.core.terminal.version.version): read() -> str, which raises PackageNotFoundError;\n- CodeFingerprint (hscaffold.module.ticket.verdict.fingerprint.fingerprint): digest(paths: Sequence[str]) -> str;\n- HarnessConfig (hscaffold.model.core.config.harness.config.config).",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K11",
    "title": "MergePipeline, whether the project's CI runs the whole suite on the merge",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/module/ticket/push/pipeline/__init__.py",
      "src/hscaffold/module/ticket/push/pipeline/pipeline.py"
    ],
    "brief": "Create MergePipeline in the push package. It tells the done check whether the project's pipeline runs the whole suite on the merge before it merges. Only then may the push run reuse a passing verdict after the base branch moved (D67, REQ-T06-32 criterion 8). The specifications list the cases where it does not (plain Git, the hosting features off, no generated test job or one removed by an override) but not how to detect them. So, as D47 and the ticket's assumptions say, every case the class cannot tell is False, and the checks run again as today.\n\nImplement exactly the rules of the interface, in their order. Read the CI files with the host's ProtectionReader, as text, never running them. Log:\n- at DEBUG each decision;\n- at INFO the result;\n- at WARNING an unreadable or unparsable CI file (type(error).__name__ only).\nNever log a command, since it may hold a secret. The class is no runnable and starts no process or network call: pipeline_files of a GitHostAdapter is a local, synchronous call. Use match/case on GitHost where you branch on it. Give it Google docstrings.\n\nSpecifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md, UC-F5-08 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md. Layers (D54): module may import extension and model, never command.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.push.pipeline.pipeline (file src/hscaffold/module/ticket/push/pipeline/pipeline.py):\nclass MergePipeline:\n    TEST: ClassVar[str] = \"test\"\n    def __init__(self, readers: Optional[Sequence[ProtectionReader]] = None, host: Optional[GitHostAdapter] = None, logger: Optional[Logger] = None) -> None\n        readers defaults to [GitHubProtectionReader(), GitLabProtectionReader(), BitbucketProtectionReader()].\n    def covers(self, config: HarnessConfig, tree: Path, selected: Sequence[DonePack]) -> bool\n        Tells whether the project's CI runs the whole suite on the merge before it merges. It returns False, in this order, when:\n        (1) config.git.host is GitHost.PLAIN;\n        (2) host is given and host.pipeline_files(config) returns a Degradation;\n        (3) no reader has HOST_ID == config.git.host.value;\n        (4) the tree holds no file matching one of that reader's CI_PATHS (tree.glob(pattern), files only);\n        (5) reader.read_jobs(tree, <relative POSIX path>) raises SEPipelineReadUnreadableError or SEPipelineReadUnparsableError on one of them. This is logged at WARNING and never raised;\n        (6) a DonePack of selected has a step whose command.name == TEST, and no PipelineJob of those files has a command that contains \" \".join(step.command.arguments).\n        It returns True otherwise: a selection with no test step is covered once a CI file exists. Raises nothing.\nBuilt on:\n- ProtectionReader (hscaffold.extension.adapter.git.protection): HOST_ID, CI_PATHS, read_jobs(root: Path, path: str) -> List[PipelineJob];\n- GitHubProtectionReader (hscaffold.extension.adapter.git.github.protection.protection, HOST_ID \"github\", CI_PATHS \".github/workflows/*.yml\" and \".github/workflows/*.yaml\"), GitLabProtectionReader (hscaffold.extension.adapter.git.gitlab.protection.protection, \".gitlab-ci.yml\"), BitbucketProtectionReader (hscaffold.extension.adapter.git.bitbucket.protection.protection, \"bitbucket-pipelines.yml\");\n- GitHostAdapter (hscaffold.extension.adapter.git.host): pipeline_files(config) -> Union[List[PipelineFile], Degradation];\n- Degradation (hscaffold.model.extension.adapter.git.degradation.degradation);\n- PipelineJob (hscaffold.model.extension.adapter.git.pipeline.job.job): command: str;\n- SEPipelineReadUnreadableError and SEPipelineReadUnparsableError (hscaffold.model.extension.adapter.git.exception);\n- GitHost (hscaffold.model.core.config.git.enums): GITHUB, GITLAB, BITBUCKET, PLAIN;\n- DonePack (hscaffold.model.module.ticket.done.pack.pack): pack: str, steps: List[DoneStep];\n- DoneStep (hscaffold.model.module.ticket.done.step.step): pack, command: ToolchainCommand, folder;\n- ToolchainCommand (hscaffold.model.extension.pack.toolchain.command.command): name, arguments, working_folder, cost_class;\n- HarnessConfig (hscaffold.model.core.config.harness.config.config): git.host.",
    "done_when": "`uv run pytest tests/module/ticket/push -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/push` and `uv run mypy src/hscaffold/module/ticket/push` pass.",
    "interface": "Module hscaffold.module.ticket.push.pipeline.pipeline (file src/hscaffold/module/ticket/push/pipeline/pipeline.py):\nclass MergePipeline:\n    TEST: ClassVar[str] = \"test\"\n    def __init__(self, readers: Optional[Sequence[ProtectionReader]] = None, host: Optional[GitHostAdapter] = None, logger: Optional[Logger] = None) -> None\n        readers defaults to [GitHubProtectionReader(), GitLabProtectionReader(), BitbucketProtectionReader()].\n    def covers(self, config: HarnessConfig, tree: Path, selected: Sequence[DonePack]) -> bool\n        Tells whether the project's CI runs the whole suite on the merge before it merges. It returns False, in this order, when:\n        (1) config.git.host is GitHost.PLAIN;\n        (2) host is given and host.pipeline_files(config) returns a Degradation;\n        (3) no reader has HOST_ID == config.git.host.value;\n        (4) the tree holds no file matching one of that reader's CI_PATHS (tree.glob(pattern), files only);\n        (5) reader.read_jobs(tree, <relative POSIX path>) raises SEPipelineReadUnreadableError or SEPipelineReadUnparsableError on one of them. This is logged at WARNING and never raised;\n        (6) a DonePack of selected has a step whose command.name == TEST, and no PipelineJob of those files has a command that contains \" \".join(step.command.arguments).\n        It returns True otherwise: a selection with no test step is covered once a CI file exists. Raises nothing.\nBuilt on:\n- ProtectionReader (hscaffold.extension.adapter.git.protection): HOST_ID, CI_PATHS, read_jobs(root: Path, path: str) -> List[PipelineJob];\n- GitHubProtectionReader (hscaffold.extension.adapter.git.github.protection.protection, HOST_ID \"github\", CI_PATHS \".github/workflows/*.yml\" and \".github/workflows/*.yaml\"), GitLabProtectionReader (hscaffold.extension.adapter.git.gitlab.protection.protection, \".gitlab-ci.yml\"), BitbucketProtectionReader (hscaffold.extension.adapter.git.bitbucket.protection.protection, \"bitbucket-pipelines.yml\");\n- GitHostAdapter (hscaffold.extension.adapter.git.host): pipeline_files(config) -> Union[List[PipelineFile], Degradation];\n- Degradation (hscaffold.model.extension.adapter.git.degradation.degradation);\n- PipelineJob (hscaffold.model.extension.adapter.git.pipeline.job.job): command: str;\n- SEPipelineReadUnreadableError and SEPipelineReadUnparsableError (hscaffold.model.extension.adapter.git.exception);\n- GitHost (hscaffold.model.core.config.git.enums): GITHUB, GITLAB, BITBUCKET, PLAIN;\n- DonePack (hscaffold.model.module.ticket.done.pack.pack): pack: str, steps: List[DoneStep];\n- DoneStep (hscaffold.model.module.ticket.done.step.step): pack, command: ToolchainCommand, folder;\n- ToolchainCommand (hscaffold.model.extension.pack.toolchain.command.command): name, arguments, working_folder, cost_class;\n- HarnessConfig (hscaffold.model.core.config.harness.config.config): git.host.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K12",
    "title": "ConventionSelection, the convention steps of the push run",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/module/ticket/done/check/convention/__init__.py",
      "src/hscaffold/module/ticket/done/check/convention/convention.py"
    ],
    "brief": "Create ConventionSelection. From the steps DoneSelection chose for the merged tree, it builds the steps of the convention checks the push run still runs (REQ-T06-32 criterion 4, UC-F7-03). These are each pack's convention suite, tests/convention below its folder (PackRuleCatalog.TARGET_ROOT), run with its test command after its install command. A pack without a convention suite gets no step: its rules name commands such as the linter, which criterion 1 says the push run does not run again.\n\nImplement exactly the interface. Build the new ToolchainCommand from the test step's command, and hard-code no language or command. Log at DEBUG each pack's decision and at INFO the number of steps selected. The class runs nothing. Give it Google docstrings and Attributes:.\n\nSpecifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, UC-F5-08 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.done.check.convention.convention (file src/hscaffold/module/ticket/done/check/convention/convention.py):\nclass ConventionSelection:\n    SUITE_FOLDER: ClassVar[str] = \"tests/convention\"\n    STEP_NAME: ClassVar[str] = \"convention\"\n    TEST: ClassVar[str] = \"test\"\n    INSTALL: ClassVar[str] = \"install\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def select(self, selected: Sequence[DonePack], tree: Path) -> List[DonePack]\n        Gives one DonePack per item of selected, in order, with the same pack ID. An item's steps are empty when it has no step whose command.name == TEST, or when tree / <that test step's folder> / SUITE_FOLDER is not a folder (folder \".\" being the tree's root). Otherwise its steps are:\n        - the item's steps whose command.name == INSTALL, in order;\n        - then DoneStep(pack=item.pack, folder=test.folder, command=ToolchainCommand(name=STEP_NAME, arguments=[*test.command.arguments, SUITE_FOLDER], working_folder=test.command.working_folder, cost_class=test.command.cost_class)).\n        Raises nothing. Runs nothing.\nBuilt on DonePack (hscaffold.model.module.ticket.done.pack.pack: pack: str, steps: List[DoneStep] = []), DoneStep (hscaffold.model.module.ticket.done.step.step: pack: str, command: ToolchainCommand, folder: str = \".\") and ToolchainCommand (hscaffold.model.extension.pack.toolchain.command.command: name: str, arguments: List[str], working_folder: str = \".\", cost_class: CostClass).",
    "done_when": "`uv run pytest tests/module/ticket/done/check/convention -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/done/check/convention` and `uv run mypy src/hscaffold/module/ticket/done/check/convention` pass.",
    "interface": "Module hscaffold.module.ticket.done.check.convention.convention (file src/hscaffold/module/ticket/done/check/convention/convention.py):\nclass ConventionSelection:\n    SUITE_FOLDER: ClassVar[str] = \"tests/convention\"\n    STEP_NAME: ClassVar[str] = \"convention\"\n    TEST: ClassVar[str] = \"test\"\n    INSTALL: ClassVar[str] = \"install\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def select(self, selected: Sequence[DonePack], tree: Path) -> List[DonePack]\n        Gives one DonePack per item of selected, in order, with the same pack ID. An item's steps are empty when it has no step whose command.name == TEST, or when tree / <that test step's folder> / SUITE_FOLDER is not a folder (folder \".\" being the tree's root). Otherwise its steps are:\n        - the item's steps whose command.name == INSTALL, in order;\n        - then DoneStep(pack=item.pack, folder=test.folder, command=ToolchainCommand(name=STEP_NAME, arguments=[*test.command.arguments, SUITE_FOLDER], working_folder=test.command.working_folder, cost_class=test.command.cost_class)).\n        Raises nothing. Runs nothing.\nBuilt on DonePack (hscaffold.model.module.ticket.done.pack.pack: pack: str, steps: List[DoneStep] = []), DoneStep (hscaffold.model.module.ticket.done.step.step: pack: str, command: ToolchainCommand, folder: str = \".\") and ToolchainCommand (hscaffold.model.extension.pack.toolchain.command.command: name: str, arguments: List[str], working_folder: str = \".\", cost_class: CostClass).",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K09",
    "title": "VerdictRecordBuilder.build writes the suite and the run",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/ticket/verdict/record/record.py"
    ],
    "brief": "Give VerdictRecordBuilder.build two optional arguments, suite and run, and copy them into the VerdictRecord it builds, leaving reuse at None. Nothing else changes: the existing callers (DoneCheck, tests/module/ticket/verdict/verdict/helpers.py) keep working unchanged. Update the docstring (Args:, Returns:, Raises:) and log at DEBUG what was built, with lazy arguments. This serves REQ-T06-32 criteria 6 and 9.\n\nSpecifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, UC-F5-05 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md. Rules: AGENT.md \"Typing\", \"Docstrings and comments\" and \"Logging\".\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.verdict.record.record: class VerdictRecordBuilder. __init__(self, logger: Optional[Logger] = None), status_of, check and verdict stay unchanged. build gains two arguments:\n    def build(self, report: DoneReport, commands: Mapping[str, Sequence[str]], outputs: Mapping[str, str], code: Optional[str] = None, files: Optional[Sequence[str]] = None, base_commit: Optional[str] = None, suite: Optional[str] = None, run: Optional[str] = None) -> VerdictRecord\n    It returns the same record as today, plus VerdictRecord.suite == suite and VerdictRecord.run == run, with VerdictRecord.reuse None. It raises what VerdictRecord raises on a bad suite or run: SEVerdictRecordInvalidSuite, SEVerdictRecordInvalidRun (package hscaffold.model.module.ticket.verdict.record.exception).\n\nBuilt on VerdictRecord (hscaffold.model.module.ticket.verdict.record.record), whose new fields are suite: Optional[str] (64 lowercase hexadecimal characters), run: Optional[str] (pattern r\"^\\d{8}T\\d{12}Z$\", such as \"20270101T120000123456Z\") and reuse: Optional[VerdictReuse]. VerdictReuse is in hscaffold.model.module.ticket.verdict.reuse.reuse, with fields run and merge_commit. DoneReport is in hscaffold.model.module.ticket.done.report.report and DoneVerdict in hscaffold.model.module.ticket.done.verdict.verdict.",
    "done_when": "`uv run pytest tests/module/ticket/verdict -n 2`, `uv run ruff check src/hscaffold/module/ticket/verdict/record` and `uv run mypy src/hscaffold/module/ticket/verdict/record` pass.",
    "interface": "Module hscaffold.module.ticket.verdict.record.record: class VerdictRecordBuilder. __init__(self, logger: Optional[Logger] = None), status_of, check and verdict stay unchanged. build gains two arguments:\n    def build(self, report: DoneReport, commands: Mapping[str, Sequence[str]], outputs: Mapping[str, str], code: Optional[str] = None, files: Optional[Sequence[str]] = None, base_commit: Optional[str] = None, suite: Optional[str] = None, run: Optional[str] = None) -> VerdictRecord\n    It returns the same record as today, plus VerdictRecord.suite == suite and VerdictRecord.run == run, with VerdictRecord.reuse None. It raises what VerdictRecord raises on a bad suite or run: SEVerdictRecordInvalidSuite, SEVerdictRecordInvalidRun (package hscaffold.model.module.ticket.verdict.record.exception).\n\nBuilt on VerdictRecord (hscaffold.model.module.ticket.verdict.record.record), whose new fields are suite: Optional[str] (64 lowercase hexadecimal characters), run: Optional[str] (pattern r\"^\\d{8}T\\d{12}Z$\", such as \"20270101T120000123456Z\") and reuse: Optional[VerdictReuse]. VerdictReuse is in hscaffold.model.module.ticket.verdict.reuse.reuse, with fields run and merge_commit. DoneReport is in hscaffold.model.module.ticket.done.report.report and DoneVerdict in hscaffold.model.module.ticket.done.verdict.verdict.",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K13",
    "title": "The push mode of DoneCheck: reuse the passing verdict of the ticket's own tree",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K08",
      "K09",
      "K10",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/ticket/done/check/check.py"
    ],
    "brief": "Give DoneCheck its push mode (REQ-T06-32, D67, UC-F5-05 alternative flow 5). After the person's push approval, the done check reuses the last passing verdict while the ticket's own files and the checks' own code are the ones that passed, even when the base branch moved, provided the project's CI runs the whole suite on the merge. It still checks the merge onto the base branch, the ticket's documents and the conventions. The whole suite runs again when:\n- the checks' own code changed;\n- an own file changed;\n- there is no readable passing verdict;\n- the base moved and the pipeline cannot be shown to run the whole suite (D47).\n\nImplement exactly the behaviour of the interface in src/hscaffold/module/ticket/done/check/check.py:\n- the pipeline constructor argument;\n- the push keyword of check;\n- REUSE_SOURCE and RUN_FORMAT;\n- suite and run written on each full run;\n- the reuse rules;\n- the fresh merge, convention and documents verdicts of a push reuse;\n- the rewritten record with its VerdictReuse;\n- the event.\n\nUse these tools:\n- SuiteFingerprint on the built tree's path (as the merged tree holds the files);\n- DoneSelection on the merged tree before the reuse decision, since MergePipeline.covers needs it;\n- ConventionSelection, with its steps run through the existing _verdicts gate;\n- VerdictRecordBuilder.build(..., suite=, run=) for full runs.\n\nKeep the tree removed whatever happens and the main checkout unmoved. A failing check raises nothing: it is a verdict of the report. Update the class docstring's Notes: to the new rules. Update show() so a reused report also says from which run. Log the reuse decision at DEBUG and the reuse at INFO, lazily. Keep the async helpers after the sync ones in each banner section (CLAUDE.md). If a private helper grows past a screen, split it. Do not change the fixup flow or any other file.\n\nSpecifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, UC-F5-05 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md, UC-F5-08 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md, Platforms docs/specs/05-non-functional/platforms.md.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.done.check.check: class DoneCheck(TicketFlow).\nUnchanged ClassVars: EVIDENCE_FOLDER = \"tests-evidences\", MERGE_CHECK = \"onto-the-development-branch\", EVENT = \"Done check: {passed} passed, {failed} failed, {skipped} not applicable\", REUSED_EVENT = \"Done check: verdict reused, {passed} passed, {failed} failed, {skipped} not applicable\" (text unchanged), SLOT_FOLDER.\nNew ClassVars:\n    REUSE_SOURCE: ClassVar[str] = \" (from run {run}, merge checked onto {commit})\"\n    RUN_FORMAT: ClassVar[str] = \"%Y%m%dT%H%M%S%fZ\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, pipeline: Optional[MergePipeline] = None, logger: Optional[Logger] = None) -> None  # pipeline defaults to MergePipeline()\nown_files, code_files and show are unchanged.\n    async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None, push: bool = False) -> DoneReport  # raises what it raises today\nBehaviour:\n- A full run writes a VerdictRecord with the new fields suite = SuiteFingerprint(<built tree path>, packs).digest(config), run = datetime.now(timezone.utc).strftime(RUN_FORMAT) and reuse = None, then the event EVENT.\n- The last record is reusable only when all of these hold:\n  - it exists and reads;\n  - it passed;\n  - its code and files equal the fingerprint and the code files now;\n  - its suite equals the new SuiteFingerprint digest (None never does);\n  - its run is not None;\n  - either its base_commit equals the start commit of the built tree, or push is True and pipeline.covers(config, <tree path>, <DoneSelection of the merged tree>) is True.\n  A tree with conflicts is never reused.\n- A reuse outside the push run checks only the documents, as today.\n- A reuse in the push run runs, in one gate, a fresh merge verdict (MERGE_CHECK), the steps of ConventionSelection().select(<DoneSelection of the merged tree>, <tree path>) (verdicts named \"<pack>-install\" and \"<pack>-convention\") and the documents. No lint, typecheck or test step of the whole suite runs. The fresh verdicts replace the previous ones of the same name, and the others keep their order.\n- A reused record keeps the previous checks (with the fresh ones replacing theirs), code, files, base_commit and suite. It gets passed from the report, a new run, and reuse = VerdictReuse(run=<previous.reuse.run when previous.reuse else previous.run>, merge_commit=<start commit of the built tree>). report.reused is True.\n- On a reuse, the PROGRESS.md event is REUSED_EVENT.format(passed=, failed=, skipped=) + REUSE_SOURCE.format(run=<reuse.run>, commit=<reuse.merge_commit>).\nRecord fields: VerdictRecord (hscaffold.model.module.ticket.verdict.record.record) gains suite: Optional[str], run: Optional[str] (r\"^\\d{8}T\\d{12}Z$\") and reuse: Optional[VerdictReuse]. In JSON, reuse holds {\"run\", \"merge-commit\"}. VerdictReuse (hscaffold.model.module.ticket.verdict.reuse.reuse) has fields run: str and merge_commit: str.\nMergePipeline (hscaffold.module.ticket.push.pipeline.pipeline): covers(config, tree, selected) -> bool. It is False for a plain git.host, with no CI file of the host in the tree, or when a selected pack's test command (\" \".join(arguments)) is in no CI job command.\nConventionSelection (hscaffold.module.ticket.done.check.convention.convention): select(selected, tree) -> List[DonePack]. For a pack whose folder holds tests/convention, it gives its install steps, then a step named \"convention\" running the test command followed by \"tests/convention\".\nSuiteFingerprint (hscaffold.module.ticket.verdict.fingerprint.suite.suite): digest(config) covers the engine's version, each pack's id, interface version, toolchain and commands, harness.yaml, .hscaffold/overrides/, and the root files that match each pack's config_files() or mergeable_files() patterns.",
    "done_when": "`uv run pytest tests/module/ticket/done -n 2`, `uv run pytest tests/module/ticket/verdict -n 2`, `uv run pytest tests/e2e/parity/review -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/done` and `uv run mypy src/hscaffold/module/ticket/done` pass.",
    "interface": "Module hscaffold.module.ticket.done.check.check: class DoneCheck(TicketFlow).\nUnchanged ClassVars: EVIDENCE_FOLDER = \"tests-evidences\", MERGE_CHECK = \"onto-the-development-branch\", EVENT = \"Done check: {passed} passed, {failed} failed, {skipped} not applicable\", REUSED_EVENT = \"Done check: verdict reused, {passed} passed, {failed} failed, {skipped} not applicable\" (text unchanged), SLOT_FOLDER.\nNew ClassVars:\n    REUSE_SOURCE: ClassVar[str] = \" (from run {run}, merge checked onto {commit})\"\n    RUN_FORMAT: ClassVar[str] = \"%Y%m%dT%H%M%S%fZ\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, pipeline: Optional[MergePipeline] = None, logger: Optional[Logger] = None) -> None  # pipeline defaults to MergePipeline()\nown_files, code_files and show are unchanged.\n    async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None, push: bool = False) -> DoneReport  # raises what it raises today\nBehaviour:\n- A full run writes a VerdictRecord with the new fields suite = SuiteFingerprint(<built tree path>, packs).digest(config), run = datetime.now(timezone.utc).strftime(RUN_FORMAT) and reuse = None, then the event EVENT.\n- The last record is reusable only when all of these hold:\n  - it exists and reads;\n  - it passed;\n  - its code and files equal the fingerprint and the code files now;\n  - its suite equals the new SuiteFingerprint digest (None never does);\n  - its run is not None;\n  - either its base_commit equals the start commit of the built tree, or push is True and pipeline.covers(config, <tree path>, <DoneSelection of the merged tree>) is True.\n  A tree with conflicts is never reused.\n- A reuse outside the push run checks only the documents, as today.\n- A reuse in the push run runs, in one gate, a fresh merge verdict (MERGE_CHECK), the steps of ConventionSelection().select(<DoneSelection of the merged tree>, <tree path>) (verdicts named \"<pack>-install\" and \"<pack>-convention\") and the documents. No lint, typecheck or test step of the whole suite runs. The fresh verdicts replace the previous ones of the same name, and the others keep their order.\n- A reused record keeps the previous checks (with the fresh ones replacing theirs), code, files, base_commit and suite. It gets passed from the report, a new run, and reuse = VerdictReuse(run=<previous.reuse.run when previous.reuse else previous.run>, merge_commit=<start commit of the built tree>). report.reused is True.\n- On a reuse, the PROGRESS.md event is REUSED_EVENT.format(passed=, failed=, skipped=) + REUSE_SOURCE.format(run=<reuse.run>, commit=<reuse.merge_commit>).\nRecord fields: VerdictRecord (hscaffold.model.module.ticket.verdict.record.record) gains suite: Optional[str], run: Optional[str] (r\"^\\d{8}T\\d{12}Z$\") and reuse: Optional[VerdictReuse]. In JSON, reuse holds {\"run\", \"merge-commit\"}. VerdictReuse (hscaffold.model.module.ticket.verdict.reuse.reuse) has fields run: str and merge_commit: str.\nMergePipeline (hscaffold.module.ticket.push.pipeline.pipeline): covers(config, tree, selected) -> bool. It is False for a plain git.host, with no CI file of the host in the tree, or when a selected pack's test command (\" \".join(arguments)) is in no CI job command.\nConventionSelection (hscaffold.module.ticket.done.check.convention.convention): select(selected, tree) -> List[DonePack]. For a pack whose folder holds tests/convention, it gives its install steps, then a step named \"convention\" running the test command followed by \"tests/convention\".\nSuiteFingerprint (hscaffold.module.ticket.verdict.fingerprint.suite.suite): digest(config) covers the engine's version, each pack's id, interface version, toolchain and commands, harness.yaml, .hscaffold/overrides/, and the root files that match each pack's config_files() or mergeable_files() patterns.",
    "changes": [],
    "wave": 4
  },
  {
    "id": "K14",
    "title": "The finish runs the done check as the push run",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K11",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/ticket/finish/finish.py"
    ],
    "brief": "Make the finish, the run after the person's push approval (BR-F5-07, UC-F5-08 step 1), run the done check as the push run (REQ-T06-32). In TicketFinish._check, build the done check with MergePipeline(host=self.host), so that a host whose hosting features are off (its pipeline_files degrades) keeps today's checks (D47). Call it with push=True. Everything else of the finish stays as it is: the push gate, the lock, the commit, the push and the pull request. A failed report still raises SETicketFinishCheckFailed, so nothing is committed (criteria 2 to 4). Update the docstring of _check (what runs in the push run) and the class Notes: if they describe the check. Log at DEBUG that the push run is checked.\n\nSpecifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, UC-F5-08 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md. Do not change src/hscaffold/module/ticket/finish/fixup/fixup.py.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.finish.finish: class TicketFinish(AsyncRunnable). Its constructor, ClassVars, title, message, initialize, run and close are unchanged:\n    def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, host: Optional[GitHostAdapter] = None, mergeable: Optional[MergeableFileSet] = None, git: Optional[GitProcess] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\nChanged behaviour of its private _check(): when an own file changed, it runs await DoneCheck(self.root, self.console, self.packs, MergePipeline(host=self.host)).check(self.ticket_id, self.own_files, push=True), keeps the DoneReport in self.report, and raises SETicketFinishCheckFailed (hscaffold.module.ticket.finish.exception) when report.passed is False, so nothing is committed.\nDoneCheck (hscaffold.module.ticket.done.check.check):\n    __init__(root, console=None, packs=None, pipeline: Optional[MergePipeline] = None, logger=None)\n    async check(ticket_id, own_files=None, push: bool = False) -> DoneReport\n  In the push run, it reuses the last passing verdict when the own files and the checks' own code are unchanged and either the base commit is unchanged or MergePipeline.covers(...) is True. It then runs only the merge, the install and convention steps (tests/convention with the pack's test command) and the documents, and reports reused = True.\nMergePipeline (hscaffold.module.ticket.push.pipeline.pipeline): __init__(readers=None, host: Optional[GitHostAdapter] = None, logger=None). covers(config, tree, selected) -> bool is False when host.pipeline_files(config) returns a Degradation, for a plain git.host, with no CI file, or when no CI job runs a selected pack's test command.",
    "done_when": "`uv run pytest tests/module/ticket/finish -n 2`, `uv run pytest tests/e2e/parity/review -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/finish` and `uv run mypy src/hscaffold/module/ticket/finish` pass.",
    "interface": "Module hscaffold.module.ticket.finish.finish: class TicketFinish(AsyncRunnable). Its constructor, ClassVars, title, message, initialize, run and close are unchanged:\n    def __init__(self, root: Path, ticket_id: str, console: Optional[TerminalConsole] = None, host: Optional[GitHostAdapter] = None, mergeable: Optional[MergeableFileSet] = None, git: Optional[GitProcess] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None\nChanged behaviour of its private _check(): when an own file changed, it runs await DoneCheck(self.root, self.console, self.packs, MergePipeline(host=self.host)).check(self.ticket_id, self.own_files, push=True), keeps the DoneReport in self.report, and raises SETicketFinishCheckFailed (hscaffold.module.ticket.finish.exception) when report.passed is False, so nothing is committed.\nDoneCheck (hscaffold.module.ticket.done.check.check):\n    __init__(root, console=None, packs=None, pipeline: Optional[MergePipeline] = None, logger=None)\n    async check(ticket_id, own_files=None, push: bool = False) -> DoneReport\n  In the push run, it reuses the last passing verdict when the own files and the checks' own code are unchanged and either the base commit is unchanged or MergePipeline.covers(...) is True. It then runs only the merge, the install and convention steps (tests/convention with the pack's test command) and the documents, and reports reused = True.\nMergePipeline (hscaffold.module.ticket.push.pipeline.pipeline): __init__(readers=None, host: Optional[GitHostAdapter] = None, logger=None). covers(config, tree, selected) -> bool is False when host.pipeline_files(config) returns a Degradation, for a plain git.host, with no CI file, or when no CI job runs a selected pack's test command.",
    "changes": [],
    "wave": 5
  },
  {
    "id": "K15",
    "title": "READMEs of the ticket module and of its models",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K09",
      "K10",
      "K11",
      "K12",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md",
      "src/hscaffold/model/module/ticket/README.md"
    ],
    "brief": "Update the two READMEs above this ticket's code (TKT-29), following the readme skill (.claude/skills/readme/): the root README's header, the sections in order, prose on how it works and a Mermaid diagram. Draw no graph and touch no .graphify/ folder.\n\n- src/hscaffold/module/ticket/README.md: describe how the push run reuses the passing verdict of the ticket's own tree. Cover:\n  - what is compared: the own files' fingerprint, and the SuiteFingerprint of the checks' own code;\n  - when the base branch may have moved: MergePipeline, and D47's fallback when the CI cannot be shown to run the whole suite;\n  - what still runs: the merge, the convention suite through ConventionSelection, and the documents;\n  - what runs the whole suite again;\n  - how the verdict file and the PROGRESS.md event name the reused run and the merge commit.\n  Add the new folders (done/check/convention, push/pipeline, verdict/fingerprint/suite) to its layout, and update the Mermaid diagram of the done check.\n- src/hscaffold/model/module/ticket/README.md: add VerdictReuse and the suite, run and reuse fields of VerdictRecord, with their kebab-case JSON keys.\n\nRewrite only what this ticket changes.\n\nSpecifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, UC-F5-05 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md, UC-F5-08 docs/specs/02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md. British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` print nothing.",
    "interface": "",
    "changes": [],
    "wave": 6
  },
  {
    "id": "K16",
    "title": "Parity page: the push-run speed-up is built",
    "agent": "doc-writer",
    "depends_on": [
      "K13",
      "K14"
    ],
    "files": [
      "docs/technical/parity.md"
    ],
    "brief": "Update docs/technical/parity.md, whose \"Speed-ups still to build\" section lists \"The push run reuses the passing verdict of the ticket's own tree: T9.72\" beside TKT-6 and TKT-18. Move that row to wherever the page lists what the engine already does, or mark it built by T9.72 in the page's own way. Say in one or two sentences what the engine now does:\n- it reuses the passing verdict after the push approval while the own files and the checks' own code are unchanged, even when the base branch moved, provided the project's CI runs the whole suite on the merge;\n- it still checks the merge, the documents and the convention suite;\n- otherwise it runs every check again (D47).\nLink REQ-T06-32 and the code (src/hscaffold/module/ticket/done/check/check.py, src/hscaffold/module/ticket/push/pipeline/pipeline.py) as relative links from the page. Change nothing else.\n\nSpecifications: REQ-T06-32 docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md, D67 docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md, BR-F5-07 docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md, D47 docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md. British English, no em dash.",
    "done_when": "docs/technical/parity.md no longer lists T9.72 as still to build, states what the push run now checks, and every link it adds resolves to an existing file.",
    "interface": "",
    "changes": [],
    "wave": 6
  }
]
```

</details>
