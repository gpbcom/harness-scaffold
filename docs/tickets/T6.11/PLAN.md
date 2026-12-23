# 🎫 T6.11: Approvals by the people named for them

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📏 BR-F9-02](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)
- [📏 BR-F9-03](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md)
- [🗃️ E-F9-04](../../specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md)
- [📌 REQ-T03-07](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md)
- [📝 UC-F9-05](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md)
- [📌 REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [🗃️ E-F9-01 Person](../../specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md)
- [🗃️ E-F9-02 Role](../../specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md)
- [📜 D27 Several people work on one project with the tool](../../specs/06-decisions/product/d27-several-people-work-with-the-tool.md)
- [🏗️ Git host interface](../../technical/interfaces/git-host.md#operations)
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure)
- [🔐 Security](../../specs/05-non-functional/security.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T6.11 makes every approval of a plan, a push or a release come only from a person who holds a role that `team.approvers` names for it (BR-F9-02). Each approval is recorded once and never rewritten (BR-F9-03, E-F9-04).

**New code**
- **Models:** in `model/module/ticket/approval/` there is an `ApprovalKind` enum and a frozen `ApprovalRecord` model.
- **Under `module/ticket/approval/`:**
  - `SEApprovalError`, the error family.
  - `ApprovalFile`, which reads `approvals.json` and only ever appends to it.
  - `Approver`, which finds the person who approves. It refuses an agent. It looks up the verified account through the Git host adapter (REQ-T03-07). If the host has no account lookup, or is degraded or unreachable, it falls back to `git config user.email`.
  - `ApprovalGuard`, which checks roles, refuses with the roles and their holders, writes the record, and formats the `PROGRESS.md` event and the printed line.

**Wiring**
- `PlanApprovalGate.check` becomes async and `TicketRunGate` awaits it. It checks a plan line written by hand at the next run.
- `TicketGroupApproval.approve` (`hscaffold ticket approve`) refuses an agent first. It then writes the record before the status line.
- `PushApprovalGate.check` becomes async and `TicketRun` awaits it.
- `ReleaseFlow` asks the people named for releases before any suite or workflow starts.

A project without a `team` section behaves as in F5.

**Tasks**
- Wave 1: eight test-writer tasks.
- Then the chain of implementation tasks: model, then file and errors, then approver, then guard, then the four wiring tasks in parallel.
- Last, three README tasks: `model/module/ticket`, `module/ticket` and `module/board`.

## 🧐 Assumptions

- The key names `team.approvers.plan`, `team.approvers.push` and `team.approvers.release`, and the path `docs/tickets/<ID>/approvals.json`, are Proposed in the specifications; the ticket follows them as the most conservative option.
- The fall back to the Git user when the host is unreachable (`identity: git config`) is Proposed in BR-F9-03; it is built only as that page says, with the record stating it.
- The detection of an edited past record by its hash is Proposed in BR-F9-03; it is not a criterion here.
- No design page of `docs/technical/` describes the approval record; the Git host interface page and the specifications carry the rules.
- T5.09 is a prerequisite of T6.11 and is committed on feature/tickets but not merged yet. The plan gives tasks some of the files it holds today: `src/hscaffold/module/ticket/push/approval/gate.py`, `src/hscaffold/module/ticket/run/run.py`, `src/hscaffold/module/ticket/README.md`, `src/hscaffold/model/module/ticket/README.md` and the push gate tests in `tests/module/ticket/push/approval/gate/`. The start rule makes T6.11 wait until T5.09 is merged, and from then on it holds none of them.
- `src/hscaffold/module/board/README.md` is also held by the open tickets T6.07 and T6.09. A README is mergeable in every project (D52), so K19 only adds lines to it and the ticket does not have to wait for them.
- A project with no `team` section is a one-person project and works exactly as in F5: no role check and no `approvals.json`. BR-F9-02 says a one-person project changes nothing from F5. The agent refusal still applies.
- `subject-hash` is Proposed in E-F9-04. For a plan and for a push it is `sha256:` followed by `TicketPlanFile.digest()`, the fingerprint of the task graph that the gates already compare. For a release it is the SHA-256 of the development branch's head commit, because the release notes are written after the approval.
- The fallback to the Git user (`account: git config`) matches `git config user.email` against the `email` of the active people of `team.people`. It is used on a host with no `accounts` capability (UC-F9-05, 2a) and on a degraded or unreachable host (BR-F9-03, Proposed). A missing or refused credential is never sent to the fallback: it is refused and points to `hscaffold credentials set`.
- A release's approvals are written to `docs/releases/v<version>/approvals.json`, the folder `ReleaseDocuments.NOTES_FOLDER` gives. E-F9-04 places them in the release notes folder, and no `release.notes-dir` key is read yet.
- The approval role is the first role of `team.approvers.<kind>`, in its listed order, that the person holds. A record covers a later check only while its person is active and still holds that role.
- The `PROGRESS.md` event keeps the gates' existing capitalised prefix, as in `Plan approved by ana (lead) at 2026-12-03T10:42:00Z (graph <digest>)`, so that the events already written are still recognised. BR-F9-03's example is written in lower case. The printed line is in lower case: `plan approved by ana (lead)`.
- `PlanApprovalGate.check` and `PushApprovalGate.check` become coroutines. Reading the Git user runs Git, and only the asynchronous `GitProcess` may start a process. Their callers, `TicketRunGate.check` and `TicketRun.initialize`, are already asynchronous.
- UC-F9-05 step 7 moves the board card through the project-management adapter. It is not built here, because TICKET.md does not list it among its deliverables.
- Spotting a hand-edited past record by its hash is Proposed in BR-F9-03 and is not built, as TICKET.md's assumptions say.
- `hscaffold ticket approve` asks the person's confirmation once for the group, as before. The identity and role check comes after the yes, for each plan, so that a refusal is listed for each ticket (UC-F9-05, 1b).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09) | 1 of 1 |
| 3 | [K10](#k10), [K17](#k17) | 2 of 2 |
| 4 | [K11](#k11) | 1 of 1 |
| 5 | [K12](#k12) | 1 of 1 |
| 6 | [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16) | 4 of 4 |
| 7 | [K18](#k18), [K19](#k19) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the approval record model and its kind enum | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of the approval errors and of approvals.json | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of the approver identity: agent guard, host account and Git user fallback | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of the approval guard: roles named for each kind, records and texts | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of the plan approval gate with named approvers | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of hscaffold ticket approve with named approvers | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Tests of the push approval gate with named approvers | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K08](#k08) Tests of the release asking the people named for releases | 🧪 test-writer | none | [K16](#k16) |
| 2 | [K09](#k09) Approval record model and ApprovalKind enum | 🐍 implementer | [K01](#k01) | [K10](#k10), [K17](#k17) |
| 3 | [K10](#k10) Approval errors and the append-only approvals.json file | 🐍 implementer | [K02](#k02), [K09](#k09) | [K11](#k11), [K18](#k18) |
| 3 | [K17](#k17) README of model/module/ticket: the approval record | 📝 doc-writer | [K09](#k09) | none |
| 4 | [K11](#k11) Approver: the person behind the approval, never an agent | 🐍 implementer | [K03](#k03), [K10](#k10) | [K12](#k12), [K18](#k18) |
| 5 | [K12](#k12) ApprovalGuard: roles named for each kind, records and texts | 🐍 implementer | [K04](#k04), [K11](#k11) | [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K18](#k18) |
| 6 | [K13](#k13) Plan approval gate checks the people named for plans | 🐍 implementer | [K05](#k05), [K12](#k12) | [K18](#k18) |
| 6 | [K14](#k14) hscaffold ticket approve records the approver and refuses the others | 🐍 implementer | [K06](#k06), [K12](#k12) | [K18](#k18) |
| 6 | [K15](#k15) Push approval gate checks the people named for pushes | 🐍 implementer | [K07](#k07), [K12](#k12) | [K18](#k18) |
| 6 | [K16](#k16) Release asks the person named for releases | 🐍 implementer | [K08](#k08), [K12](#k12) | [K19](#k19) |
| 7 | [K18](#k18) README of module/ticket: approvals by the people named for them | 📝 doc-writer | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | none |
| 7 | [K19](#k19) README of module/board: the release approval | 📝 doc-writer | [K16](#k16) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the approval record model and its kind enum"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the approval errors and of approvals.json"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the approver identity: agent guard, host account and Git user fallback"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the approval guard: roles named for each kind, records and texts"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the plan approval gate with named approvers"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of hscaffold ticket approve with named approvers"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the push approval gate with named approvers"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the release asking the people named for releases"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Approval record model and ApprovalKind enum"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Approval errors and the append-only approvals.json file"]:::implementer
    K17["K17 · 📝 doc-writer<br/>README of model/module/ticket: the approval record"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Approver: the person behind the approval, never an agent"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K12["K12 · 🐍 implementer<br/>ApprovalGuard: roles named for each kind, records and texts"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K13["K13 · 🐍 implementer<br/>Plan approval gate checks the people named for plans"]:::implementer
    K14["K14 · 🐍 implementer<br/>hscaffold ticket approve records the approver and refuses the others"]:::implementer
    K15["K15 · 🐍 implementer<br/>Push approval gate checks the people named for pushes"]:::implementer
    K16["K16 · 🐍 implementer<br/>Release asks the person named for releases"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K18["K18 · 📝 doc-writer<br/>README of module/ticket: approvals by the people named for them"]:::doc_writer
    K19["K19 · 📝 doc-writer<br/>README of module/board: the release approval"]:::doc_writer
  end
  K01 --> K09
  K02 --> K10
  K09 --> K10
  K09 --> K17
  K03 --> K11
  K10 --> K11
  K04 --> K12
  K11 --> K12
  K05 --> K13
  K12 --> K13
  K06 --> K14
  K12 --> K14
  K07 --> K15
  K12 --> K15
  K08 --> K16
  K12 --> K16
  K10 --> K18
  K11 --> K18
  K12 --> K18
  K13 --> K18
  K14 --> K18
  K15 --> K18
  K16 --> K19
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the approval record model and its kind enum

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/ticket/approval/test_enums.py`
- `tests/model/module/ticket/approval/record/test_record.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/model/module/ticket/approval/test_enums.py tests/model/module/ticket/approval/record/test_record.py` collects both files. The only collection errors are imports of `hscaffold.model.module.ticket.approval.*` modules that are not written yet, and they are reported.

**Brief:**

Write the tests of the approval record model, before it exists, on the interface pinned below.

Specifications: E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md) gives the fields kind, subject, person, role, at, account and subject-hash. BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md) says a record is never rewritten. The layout is in docs/specs/03-technical/repository-layout.md.

What to write:
- `tests/model/module/ticket/approval/test_enums.py`: one `TestEnums` class. It checks the three members of `ApprovalKind` and their kebab-case values `plan`, `push` and `release`.
- `tests/model/module/ticket/approval/record/test_record.py`: one `TestApprovalRecord` class with the six model tests of AGENT.md (Tests).
  - `test_defaults`: every field is required, so a missing key raises `pydantic.ValidationError`.
  - `test_full_valid_construction`: build from the E-F9-04 example (`plan`, `T6.09`, `ana`, `lead`, `2026-12-03T10:42:00Z`, `ana-martin`, `sha256:` + 64 hex digits), and also with `account` set to `git config`.
  - `test_none_becomes_the_default`: `None` for each field raises that field's own exception.
  - `test_rejects_bad_values`: parametrised over every field's exception, with empty or blank strings, a `bool`, a naive datetime, an unknown kind, and a hash without the `sha256:` prefix or of the wrong length.
  - `test_rejects_unknown_keys`: raises `pydantic.ValidationError`.
  - `test_round_trip`: `model_dump(mode="json", by_alias=True)` has exactly the seven keys, `subject-hash` included, and `at` reads `2026-12-03T10:42:00Z`. A non-UTC aware time comes back in UTC with microseconds set to 0.
- Assert the specific exception classes (`pytest.raises(SEApprovalRecordInvalidAt)`). No mocks, no `__init__.py`, and `pytest.mark.parametrize` for cases of the same behaviour.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.ticket.approval.enums` (src/hscaffold/model/module/ticket/approval/enums.py):
- `@unique class ApprovalKind(StrEnum)`: `PLAN = "plan"`, `PUSH = "push"`, `RELEASE = "release"`.

Module `hscaffold.model.module.ticket.approval.record.record` (src/hscaffold/model/module/ticket/approval/record/record.py):
- `class ApprovalRecord(BaseModel)`, `model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, populate_by_name=True)`.
  - `HASH_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"`
  - `kind: ApprovalKind`: a member or its value. Anything else, `None` included, raises `SEApprovalRecordInvalidKind`.
  - `subject: str`: a stripped, non-empty string (the ticket ID or the release version). Otherwise `SEApprovalRecordInvalidSubject`.
  - `person: str`: a stripped, non-empty person id. Otherwise `SEApprovalRecordInvalidPerson`.
  - `role: str`: a stripped, non-empty role name. Otherwise `SEApprovalRecordInvalidRole`.
  - `at: datetime`: an aware `datetime`, or an ISO 8601 text with a zone (`Z` accepted). It is normalised to UTC with microseconds set to 0. A naive time, a `bool`, `None` or any other value raises `SEApprovalRecordInvalidAt`.
  - `account: str`: a stripped, non-empty string, either the host login or `"git config"`. Otherwise `SEApprovalRecordInvalidAccount`.
  - `subject_hash: str = Field(alias="subject-hash")`: stripped, and must match `HASH_PATTERN`. Otherwise `SEApprovalRecordInvalidSubjectHash`.
  - Every field is required and none has a default. A missing key raises `pydantic.ValidationError`, and so does an unknown key.
  - `record.model_dump(mode="json", by_alias=True)` gives exactly the keys `kind`, `subject`, `person`, `role`, `at`, `account` and `subject-hash`, with `at` written `YYYY-MM-DDTHH:MM:SSZ`. `ApprovalRecord.model_validate(that dict) == record`.

Module `hscaffold.model.module.ticket.approval.record.exception`: its `__init__.py` re-exports, in a sorted `__all__`, the classes of `approval_record_exceptions.py`:
- `SEInvalidApprovalRecordException(SEInvalidModelException)` comes first. It is the base, and `SEInvalidModelException` comes from `hscaffold.core.exception`.
- Then, each a subclass of the base: `SEApprovalRecordInvalidAccount`, `SEApprovalRecordInvalidAt`, `SEApprovalRecordInvalidKind`, `SEApprovalRecordInvalidPerson`, `SEApprovalRecordInvalidRole`, `SEApprovalRecordInvalidSubject`, `SEApprovalRecordInvalidSubjectHash`.

### <a id="k02"></a>K02: Tests of the approval errors and of approvals.json

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/approval/exception/test_approval_errors.py`
- `tests/module/ticket/approval/file/test_file.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/ticket/approval/exception/test_approval_errors.py tests/module/ticket/approval/file/test_file.py` collects both files. The only collection errors are imports of the modules of `hscaffold.module.ticket.approval` and `hscaffold.model.module.ticket.approval` pinned below, and they are reported.

**Brief:**

Write the tests of the approval error family and of `ApprovalFile`, which reads and appends `docs/tickets/<ID>/approvals.json`, before they exist, on the interface pinned below.

Specifications:
- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md): JSON, an append-only list, validated by a model when read.
- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md): a second approval is a second record, and the first is kept.
- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), error flow 6a: the record cannot be written.

What to write:
- `tests/module/ticket/approval/exception/test_approval_errors.py`: one `TestApprovalErrors` class. Every class subclasses `SEApprovalError`, which subclasses `SEError`. Each has `EXIT_CODE == ExitCode.FAILURE`, and keeps the `cause` and `action` it was built with.
- `tests/module/ticket/approval/file/test_file.py`: one `TestApprovalFile` class, using `tmp_path` and real files. It covers:
  - a missing file reads as `[]`;
  - `append` creates the folder and the file;
  - acceptance criterion 5: two appends keep the first record unchanged (equal values, first position) and add the second at the end;
  - the written JSON is a list whose items use the key `subject-hash`;
  - `covering` filters on kind, subject and hash;
  - invalid JSON, a JSON object instead of a list, or an item the model refuses all raise `SEApprovalUnreadable`, and `append` then writes nothing;
  - an unwritable target raises `SEApprovalUnwritable`, for example a folder that is a file. Make it pass on Windows, macOS and Linux (TICKET.md, criterion 8): no chmod-only trick.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.approval.exception`: src/hscaffold/module/ticket/approval/exception/__init__.py re-exports, in a sorted `__all__`, the classes of `approval_errors.py`.
- `SEApprovalError(SEError)`, with `SEError` from `hscaffold.core.exception` and `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE` (`hscaffold.core.exception.enums.ExitCode`).
- Its subclasses, each with `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`:
  - `SEApprovalByAgent`: an agent asked for an approval.
  - `SEApprovalCredentialMissing`: the host credential is missing or refused.
  - `SEApprovalNotInTeam`: the identity is no active person of `team.people`.
  - `SEApprovalNotNamed`: the person holds no role named for the kind.
  - `SEApprovalUnreadable`: `approvals.json` cannot be read, or holds an invalid record.
  - `SEApprovalUnwritable`: `approvals.json` cannot be written.
- Each is built like every `SEError`, for example `SEApprovalNotNamed(cause: str, action: str)`, and exposes `.cause` and `.action`.

Module `hscaffold.module.ticket.approval.file.file` (src/hscaffold/module/ticket/approval/file/file.py):
- `class ApprovalFile`:
  - `FILE_NAME: ClassVar[str] = "approvals.json"`
  - `def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None`: sets `self.path = folder / FILE_NAME`.
  - `def read(self) -> List[ApprovalRecord]`: returns `[]` when the file does not exist, and otherwise the records in file order. Raises `SEApprovalUnreadable` when the file is not UTF-8 JSON, is not a JSON list, or holds an item `ApprovalRecord` refuses. The cause names the file and the index of the item.
  - `def append(self, record: ApprovalRecord) -> None`: reads the records, adds `record` at the end and writes the whole list back, creating `folder` when it is missing. The list is written in UTF-8 as `json.dumps(..., indent=2)` of each record's `model_dump(mode="json", by_alias=True)`, with a trailing newline. Earlier records keep their values and their order: a record is never changed or removed. Raises `SEApprovalUnreadable` as `read` does, writing nothing, and `SEApprovalUnwritable` on an `OSError` while writing.
  - `def covering(self, kind: ApprovalKind, subject: str, subject_hash: str) -> List[ApprovalRecord]`: the records of that kind, subject and hash, in file order. Raises `SEApprovalUnreadable` as `read` does.

Models used:
- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN = "plan"`, `PUSH = "push"`, `RELEASE = "release"`).
- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`. Its fields are `kind`, `subject`, `person`, `role`, `at` (aware datetime, UTC) and `account`, plus `subject_hash` with the alias `subject-hash` matching `^sha256:[0-9a-f]{64}$`. It is frozen, with `extra="forbid"` and `populate_by_name=True`, and an invalid value raises an `SEInvalidApprovalRecordException` subclass.

### <a id="k03"></a>K03: Tests of the approver identity: agent guard, host account and Git user fallback

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/approval/approver/test_approver.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/ticket/approval/approver/test_approver.py` collects the file. The only collection error is the import of `hscaffold.module.ticket.approval.approver.approver` and of the errors package pinned below, not written yet, and it is reported.

**Brief:**

Write the tests of `Approver`, which finds the person who gives an approval, before it exists, on the interface pinned below.

Specifications:
- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md): main flow steps 2 and 3, alternative 2a (a host with no account lookup gives the Git user, and the record says so), and error flows 2b (credential missing) and 1d (an agent).
- REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md).
- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).
- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md): the fallback `identity: git config`.
- The Git host interface: docs/technical/interfaces/git-host.md#operations.
- The Security budget (docs/specs/05-non-functional/security.md): refusals name people, never tokens.

What to write: one `TestApprover` class in `tests/module/ticket/approval/approver/test_approver.py`.
- Build a `TeamConfig` with ana (`lead`, git account `ana-martin`, email `ana@example.com`), ben (`developer`) and an inactive person, the way `tests/module/lifecycle/identity/test_identity.py` builds its team.
- Use the existing stand-in `tests.module.lifecycle.identity.team_host.TeamHost` and do not change it.
- Run coroutines with `asyncio.run`, never as async tests.
- Cases:
  - `HSCAFFOLD_AGENT` set and not empty in `environment` makes both `refuse_agent()` and `find()` raise `SEApprovalByAgent`, and the host is never called. Empty or unset passes.
  - A verified PERSON account of ana gives `(ana, "ana-martin")`.
  - A bot account, an unknown login or an inactive person raises `SEApprovalNotInTeam`.
  - An `SEGitHostUnauthorizedError` from the host raises `SEApprovalCredentialMissing`, and its action names `hscaffold credentials set`.
  - The Git user fallback, using a real `git init` repository in `tmp_path` with `git config user.email`:
    - on a host without `ACCOUNTS`, on a `Degradation`, and on an `SEGitHostError` from the host, ana's email gives `(ana, "git config")`, matched case-insensitively;
    - an email of nobody raises `SEApprovalNotInTeam`, and so does no email at all. Set `GIT_CONFIG_GLOBAL` and `GIT_CONFIG_SYSTEM` to an empty file through `monkeypatch` so that the machine's own Git user cannot leak in.
- Paths through `pathlib`, so that the tests pass on Windows, macOS and Linux (criterion 8).

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.approval.approver.approver` (src/hscaffold/module/ticket/approval/approver/approver.py):
- `class Approver`:
  - `AGENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_AGENT"`
  - `GIT_CONFIG_ACCOUNT: ClassVar[str] = "git config"`
  - `def __init__(self, root: Path, team: TeamConfig, adapter: GitHostAdapter, environment: Mapping[str, str], git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None`. When `git` is `None`, it uses a new `GitProcess()`.
  - `def by_agent(self) -> bool`: `True` when `environment[AGENT_VARIABLE]` is set and not empty.
  - `def refuse_agent(self) -> None`: raises `SEApprovalByAgent` when `by_agent()`, after an ERROR log.
  - `async def find(self) -> Tuple[TeamPerson, str]`: returns the active person who approves, and the account they were found by.
    1. `refuse_agent()` first, before any host or Git call.
    2. When `GitHostCapability.ACCOUNTS` is in `adapter.CAPABILITIES`, it calls `adapter.current_account()` through `asyncio.to_thread`.
       - `SECredentialError` or `SEGitHostUnauthorizedError` raises `SEApprovalCredentialMissing`, whose action names `hscaffold credentials set`. Catch them as `ReleaseFlow._check_access` does.
       - Any other `SEGitHostError`, or a `Degradation`, goes on to step 3.
       - A `GitAccount` of kind `GitAccountKind.PERSON` whose login is an active person's `git_account` (`team.person_of(login)`) gives `(person, account.login)`.
       - Any other account raises `SEApprovalNotInTeam`.
    3. The Git user, used on a host without `ACCOUNTS`, or one that is degraded or unreachable: `await git.call(["config", "user.email"], root)`, stripped. The active person whose `email` equals it case-insensitively gives `(person, "git config")`. No email, a Git failure (`SEGitError`) or no such person raises `SEApprovalNotInTeam`.
  - It logs nothing typed and no email, login or token: only person ids. Messages name people by id.

Errors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)`, with `EXIT_CODE = ExitCode.FAILURE`, and its subclasses `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`. Each is built `(cause: str, action: str)` and exposes `.cause` and `.action`.

Names used:
- `TeamConfig` (`hscaffold.model.core.config.team.config`): `people`, `approvers`, `person(person_id)` and `person_of(login)`.
- `TeamPerson` (`hscaffold.model.core.config.team.person.person`): `id`, `name`, `git_account`, `roles`, `email` and `active`.
- `GitHostAdapter` (`hscaffold.extension.adapter.git.host`).
- `GitAccount` (`hscaffold.model.extension.adapter.git.account.account`): `login` and `kind`.
- `Degradation` (`hscaffold.model.extension.adapter.git.degradation.degradation`).
- `GitAccountKind` and `GitHostCapability` (`hscaffold.model.extension.adapter.git.enums`).
- `SEGitHostError` (`hscaffold.model.extension.adapter.git.exception`).
- `GitProcess` (`hscaffold.core.git.process.process`), with `async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> str`.

Test stand-in: reuse the existing `tests.module.lifecycle.identity.team_host.TeamHost` and do not change it. It is built as `TeamHost.holding(current=..., known=..., accounts=True)(git_config)`, where `current` is a `GitAccount`, a `Degradation` or an `SEGitHostError`, and it keeps the methods called in `.calls`.

### <a id="k04"></a>K04: Tests of the approval guard: roles named for each kind, records and texts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/approval/guard/conftest.py`
- `tests/module/ticket/approval/guard/helpers.py`
- `tests/module/ticket/approval/guard/test_approve.py`
- `tests/module/ticket/approval/guard/test_covering.py`
- `tests/module/ticket/approval/guard/test_text.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/ticket/approval/guard` collects every file. The only collection errors are imports of the `hscaffold.module.ticket.approval` and `hscaffold.model.module.ticket.approval` modules pinned below, not written yet, and they are reported.

**Brief:**

Write the tests of `ApprovalGuard` before it exists, on the interface pinned below. `ApprovalGuard` accepts an approval of a plan, a push or a release only from a person who holds a role `team.approvers` names for it, and records it.

Specifications:
- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).
- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md).
- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md).
- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md).
- E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md) and E-F9-02 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md).
- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).
- D27 (docs/specs/06-decisions/product/d27-several-people-work-with-the-tool.md).

Several classes test `guard.py`, so they share the folder `guard/`.
- `conftest.py` holds the fixtures.
- `helpers.py` builds a `HarnessConfig` whose team has ana (`lead`), ben (`developer`) and rita (`release-manager`), with approvers `plan: [lead]`, `push: [lead]` and `release: [release-manager]`. It also builds the same config without a team section. Load a `harness.yaml` with `HarnessConfigFile().load`, as the T6.08 tests do. It builds a console whose probe environment holds `HSCAFFOLD_AGENT` or not; see how `tests/module/ticket/push/approval/gate/helpers.py` sets it.
- Inject the stand-in host `tests.module.lifecycle.identity.team_host.TeamHost` (existing, do not change it) as `adapter`, and run coroutines with `asyncio.run`.

Classes:
- `TestApprove` (`test_approve.py`):
  - criterion 1: ben approving a plan raises `SEApprovalNotNamed`; its cause names `ben`, the kind and the role `lead`, its action names `ana (lead)`, and no `approvals.json` is written;
  - criterion 2: ana approving gives a record with `person == "ana"`, `role == "lead"`, `account == "ana-martin"`, `at` in UTC within the test's time window, and the given hash. It is appended to `folder/approvals.json`;
  - criterion 3: rita approves a release and ben is refused for it;
  - criterion 5: a second approval adds a second record and the first is unchanged;
  - criterion 7: `HSCAFFOLD_AGENT` raises `SEApprovalByAgent` before any host call, with or without a team;
  - without a team: `approve` returns `None` and writes nothing;
  - neither the refusal message nor the logs hold a token, an email or a login (caplog).
- `TestCovering` (`test_covering.py`):
  - a record of ana covers its own kind, subject and hash, and not another;
  - a record of a person who has since left the team, or who no longer holds the role, covers nothing;
  - an invalid `approvals.json` raises `SEApprovalUnreadable`;
  - without a team, the result is `None`;
  - `roles` and `holders`.
- `TestText` (`test_text.py`): `event` gives `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`, `line` gives `plan approved by ana (lead)`, and `hash_of` gives `sha256:` + 64 hex digits, the same for the same text.

The tests must pass on Windows, macOS and Linux (criterion 8).

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.approval.guard` (src/hscaffold/module/ticket/approval/guard.py):
- `class ApprovalGuard`:
  - `EVENT: ClassVar[str] = "{kind} approved by {person} ({role}) at {at}"` and `LINE: ClassVar[str] = "{kind} approved by {person} ({role})"`.
  - `def __init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None`.
    - `console` `None`: a new `TerminalConsole()`.
    - `adapter` `None`: built on first need with `AdapterLookup().git_host(config, GitCaller.PERSON)`, the way `ReleaseFlow.release` builds its host.
    - `git` `None`: a new `GitProcess()`.
  - `def active(self) -> bool`: `True` when `config.team` is not `None`. Without a team section nothing changes from F5: no check and no record.
  - `def refuse_agent(self) -> None`: raises `SEApprovalByAgent` when `HSCAFFOLD_AGENT` is set and not empty in `self.console.probe.environment`, with or without a team.
  - `def roles(self, kind: ApprovalKind) -> List[str]`: the roles of `team.approvers` for the kind, in their order. `[]` without a team.
  - `def holders(self, kind: ApprovalKind) -> Dict[str, List[str]]`: each role of `roles(kind)` mapped to the ids of the active people who hold it.
  - `def covering(self, kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`: the last record of `ApprovalFile(folder)` with that kind, subject and hash whose person is an active person of the team who still holds the record's role, that role being in `roles(kind)`. Otherwise `None`, and always `None` without a team. Raises `SEApprovalUnreadable`.
  - `def hash_of(self, text: str) -> str`: `"sha256:"` followed by the hexadecimal SHA-256 of the UTF-8 text.
  - `def event(self, record: ApprovalRecord) -> str`: `EVENT` with the kind's value capitalised and `at` written `YYYY-MM-DDTHH:MM:SSZ`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`.
  - `def line(self, record: ApprovalRecord) -> str`: `LINE` with the kind's value, for example `plan approved by ana (lead)`.
  - `async def approve(self, kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`:
    - Without a team, it calls `refuse_agent()`, writes nothing and returns `None`.
    - Otherwise it calls `refuse_agent()`, then `person, account = await Approver(root, team, adapter, console.probe.environment, git).find()`.
    - The role is the first of `roles(kind)` the person holds. If they hold none, it raises `SEApprovalNotNamed`:
      - the cause names the person id and the kind, and lists `roles(kind)` (`ben holds none of the roles that approve a plan: lead.`);
      - the action names, for each role, the ids of the active people who hold it (`Ask one of them: ana (lead).`);
      - neither ever holds a token, an email or a login.
    - Then it builds `ApprovalRecord(kind=kind, subject=subject, person=person.id, role=role, at=now in UTC to the second, account=account, subject_hash=subject_hash)`, appends it with `ApprovalFile(folder).append` and returns it.
    - Raises `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.

Used:
- `hscaffold.module.ticket.approval.approver.approver.Approver`:
  - `__init__(self, root: Path, team: TeamConfig, adapter: GitHostAdapter, environment: Mapping[str, str], git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`;
  - `refuse_agent(self) -> None`;
  - `async find(self) -> Tuple[TeamPerson, str]`, which gives the active person and either the host login or `"git config"`.
- `hscaffold.module.ticket.approval.file.file.ApprovalFile`:
  - `FILE_NAME = "approvals.json"`;
  - `__init__(self, folder: Path, logger: Optional[Logger] = None)`;
  - `read() -> List[ApprovalRecord]`;
  - `append(record) -> None`;
  - `covering(kind, subject, subject_hash) -> List[ApprovalRecord]`.
- `hscaffold.module.ticket.approval.exception`: `SEApprovalError(SEError)`, with `EXIT_CODE = ExitCode.FAILURE`, and its subclasses `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`. Each is built `(cause, action)` and exposes `.cause` and `.action`.
- `hscaffold.model.module.ticket.approval.enums.ApprovalKind`: `PLAN = "plan"`, `PUSH = "push"`, `RELEASE = "release"`.
- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`: fields `kind`, `subject`, `person`, `role`, `at` (UTC), `account`, and `subject_hash` with the alias `subject-hash`.
- `HarnessConfig` (`hscaffold.model.core.config.harness.config.config`), whose `team: Optional[TeamConfig]` has `people`, `roles` and `approvers` (`plan`, `push`, `release`, and `by_kind()`).
- `TerminalConsole` (`hscaffold.core.terminal.output.console.console`) and `GitProcess` (`hscaffold.core.git.process.process`).
- Test stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`, built `TeamHost.holding(current=..., accounts=True)(git_config)`.

### <a id="k05"></a>K05: Tests of the plan approval gate with named approvers

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/approval/test_gate.py`
- `tests/module/ticket/approval/plan/test_gate.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/ticket/plan/approval/test_gate.py tests/module/ticket/approval/plan/test_gate.py` collects both files. The only collection errors are imports of the `hscaffold.module.ticket.approval` and `hscaffold.model.module.ticket.approval` modules pinned below, not written yet, and they are reported.

**Brief:**

`PlanApprovalGate.check` becomes a coroutine. With a team, it checks a plan line written by hand against the people named for plans at the next run, and records the approval with its author. Write its tests on the interface pinned below.

Specifications:
- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), alternative flow 1a and error flows 4a, 5a and 1d.
- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).
- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md).
- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md).
- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).

What to write:
1. Update `tests/module/ticket/plan/approval/test_gate.py`: every `gate.check(...)` becomes `asyncio.run(gate.check(...))`. Its projects have no team section, and their behaviour and assertions are unchanged.
2. Write `tests/module/ticket/approval/plan/test_gate.py`, one `TestPlanGate` class. Use a project whose `harness.yaml` has a team (ana `lead`, ben `developer`, approvers `plan: [lead]`), and an approved, current `PLAN.md` written by `TicketPlanFile`. Inject `ApprovalGuard(root, config, console, adapter=TeamHost...)`, with the existing stand-in `tests.module.lifecycle.identity.team_host.TeamHost`. Cases:
   - criterion 4: the line was written by ben (the host says ben's account). `check` raises `SEApprovalNotNamed`; `PROGRESS.md` gets no `Plan approved` event, no `approvals.json` is written, and the status line stays as written;
   - criterion 2: ana's line is recorded. `approvals.json` holds kind `plan`, subject the ticket, person `ana`, role `lead` and `subject-hash` `sha256:` + `plan.digest()`, and `PROGRESS.md` holds `Plan approved by ana (lead) at <time> (graph <digest>)`;
   - a second `check` adds nothing;
   - an existing covering record, as `ticket approve` writes, passes without any host call (`TeamHost.calls` is empty) and its event is written;
   - criterion 7: `HSCAFFOLD_AGENT` with no covering record raises `SEApprovalByAgent`;
   - criterion 6: a plan changed after its view still raises `SETicketPlanStale`;
   - without a team section, the event is `Plan approved (graph <digest>)` as before.

Run coroutines with `asyncio.run`, and use `pathlib`, so that the tests pass on Windows, macOS and Linux (criterion 8).

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.approval.gate`:
- `class PlanApprovalGate(TicketFlow)`. Its constants are unchanged: `APPROVED_EVENT = "Plan approved"`, `DIGEST_MARK = " (graph "`, `VOID_EVENT`.
  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.
  - `async def check(self, ticket_id: str) -> None`. It was synchronous and is now a coroutine.
    - Unchanged: an invalid ID, `harness.yaml`, a missing plan (`SETicketPlanMissing`), a plan not approved (`SETicketPlanNotApproved`), a plan changed after its view or approval (void, then `SETicketPlanStale`), and the return when the latest gate event approves the current digest.
    - New, before the approval event is written: `guard = self.guard` or `ApprovalGuard(self.root, config, self.console)`, with `config = self.harness()`.
    - When `guard.active()`:
      - `subject_hash = "sha256:" + plan.digest()`;
      - `record = guard.covering(ApprovalKind.PLAN, ticket_id, subject_hash, folder)`, or else `await guard.approve(ApprovalKind.PLAN, ticket_id, subject_hash, folder)`;
      - the event is `f"{guard.event(record)}{DIGEST_MARK}{digest})"`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z (graph 9f2c...)`;
      - an `SEApprovalError` propagates: no event is written and the status line of `PLAN.md` is left as the person wrote it.
    - Without a team, the event is `f"{APPROVED_EVENT}{DIGEST_MARK}{digest})"`, as before.
    - It also raises `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.

Module `hscaffold.module.ticket.run.gate.gate`: `TicketRunGate.check` awaits `PlanApprovalGate(self.root, self.console).check(identifier)`. Nothing else changes.

Module `hscaffold.module.ticket.approval.guard`:
- `class ApprovalGuard`:
  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.
  - `active() -> bool`: `True` when `config.team` is set.
  - `refuse_agent() -> None`: raises `SEApprovalByAgent` when `HSCAFFOLD_AGENT` is set and not empty.
  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.
  - `covering(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`: the last valid record of a person who still holds a named role.
  - `hash_of(text: str) -> str`.
  - `event(record) -> str`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`.
  - `line(record) -> str`, for example `plan approved by ana (lead)`.
  - `async approve(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person through the host account or the Git user, raises `SEApprovalNotNamed` (whose cause lists the roles, and whose action lists the holders by id) when the person holds no named role, and appends the record to `folder/approvals.json`.

Errors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.

Models:
- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).
- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.

File: `docs/tickets/<ID>/approvals.json`, a JSON list.

Test stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`, built `TeamHost.holding(current=GitAccount(...), accounts=True)(git_config)`, with its `.calls`.

### <a id="k06"></a>K06: Tests of hscaffold ticket approve with named approvers

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/approval/group/test_approval.py`
- `tests/module/ticket/group/approval/test_approval.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/ticket/approval/group/test_approval.py tests/module/ticket/group/approval/test_approval.py` collects both files. The only collection errors are imports of the `hscaffold.module.ticket.approval` and `hscaffold.model.module.ticket.approval` modules pinned below, not written yet, and they are reported.

**Brief:**

`TicketGroupApproval.approve`, the flow of `hscaffold ticket approve <refs>`, now refuses an agent first. Once the person answers yes, for each plan it writes the approval record before the status line, adds the event with the person to `PROGRESS.md`, and prints `<ID>: plan approved by ana (lead)`. A person without a named role is refused and the roles are listed. Write its tests on the interface pinned below.

Specifications:
- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md): main flow, alternative 1b, and error flows 4a, 5a, 6a and 1d.
- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).
- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md).
- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md).
- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).

What to write:
1. `tests/module/ticket/approval/group/test_approval.py`, one `TestGroupApproval` class. Base it on how the existing `tests/module/ticket/group/approval/test_approval.py` builds tickets, plans and the person's answer. Use a team in `harness.yaml` (ana `lead`, ben `developer`, approvers `plan: [lead]`), and inject `ApprovalGuard(root, config, console, adapter=...)` with the existing stand-in `tests.module.lifecycle.identity.team_host.TeamHost`. Cases:
   - criterion 1: ben answers yes. The exit code is `FAILURE`; `refused` names the ticket with a cause that lists `lead`; the REFUSED line lists the role and `ana (lead)`; the plan line still awaits approval; no `approvals.json`; no event;
   - criterion 2: ana answers yes. The plan line is approved; the record is ana, `lead`, the time, and `sha256:` + `plan.digest()`; `PROGRESS.md` holds `Plan approved by ana (lead) at <time> (graph <digest>)`; the DONE line is `<ID>: plan approved by ana (lead)`;
   - criterion 5: approve, void the line with `TicketPlanFile.void()`, approve again. There are two records and the first is unchanged;
   - criterion 6: a plan changed after its view is refused and nothing is recorded;
   - criterion 7: `HSCAFFOLD_AGENT` set raises `SEApprovalByAgent` before any question is asked or file written;
   - a record that cannot be written leaves the line unchanged (error flow 6a).
2. Adapt the existing `tests/module/ticket/group/approval/test_approval.py` only if its projects lack what `approve` now reads (`harness.yaml` with the tickets module on). Its projects have no team, and their assertions stay as they are.

Run coroutines with `asyncio.run`, and use `pathlib` (criterion 8: Windows, macOS and Linux).

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.group.approval.approval`:
- `class TicketGroupApproval(TicketFlow)`. Its constants and attributes are unchanged: `QUESTION`, `YES`, `approved`, `refused`, `kept`, `left_out`.
  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, group: Optional[TicketGroup] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.
  - `def problem(self, ticket_id: str) -> Optional[str]`: unchanged.
  - `async def approve(self, refs: Sequence[str]) -> ExitCode`:
    - `guard = self.guard` or `ApprovalGuard(self.root, self.harness(), self.console)`.
    - It calls `guard.refuse_agent()` first, so `SEApprovalByAgent` propagates before anything is resolved, asked or written.
    - Resolving, keeping, checking and asking are unchanged.
    - After the person's yes, for each waiting ticket:
      - `plan = TicketPlanFile(folder, console=self.console)` and `digest = plan.digest()`;
      - `record = await guard.approve(ApprovalKind.PLAN, ticket_id, "sha256:" + digest, folder)`;
      - on an `SEApprovalError`, `refused[ticket_id] = error.cause`, a REFUSED line `f"{ticket_id}: {error.cause} {error.action}"` is printed, and the plan line is left unwritten, with no event;
      - otherwise it calls `plan.approve()`. With a record, it also calls `TicketProgressFile(folder).add_event(f"{guard.event(record)}{PlanApprovalGate.DIGEST_MARK}{digest})")` and prints the DONE line `f"{ticket_id}: {guard.line(record)}"`. Without one (no team), the DONE line is `f"{ticket_id}: plan approved"`, as before.
    - It returns `ExitCode.FAILURE` when any ticket is refused, and `ExitCode.SUCCESS` otherwise.

Module `hscaffold.module.ticket.approval.guard`:
- `class ApprovalGuard`:
  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.
  - `active() -> bool`.
  - `refuse_agent() -> None`: raises `SEApprovalByAgent` when `HSCAFFOLD_AGENT` is set and not empty in `console.probe.environment`.
  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.
  - `covering(kind, subject, subject_hash, folder) -> Optional[ApprovalRecord]`.
  - `hash_of(text) -> str`.
  - `event(record) -> str`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`.
  - `line(record) -> str`, for example `plan approved by ana (lead)`.
  - `async approve(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person through the host account or the Git user, raises `SEApprovalNotNamed` (whose cause names the person and lists the named roles, and whose action lists each role's holders by id, for example `Ask one of them: ana (lead).`) and appends the record to `folder/approvals.json`.

Errors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`, each with `.cause` and `.action`.

Models:
- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).
- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.

Used and unchanged: `PlanApprovalGate.DIGEST_MARK = " (graph "` (`hscaffold.module.ticket.plan.approval.gate`), `TicketPlanFile` (`approve()`, `void()`, `digest()`, `approved()`) and `TicketProgressFile` (`add_event`, `events`).

Test stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`.

### <a id="k07"></a>K07: Tests of the push approval gate with named approvers

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/push/approval/gate/test_check.py`
- `tests/module/ticket/push/approval/gate/helpers.py`
- `tests/module/ticket/approval/push/test_gate.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/ticket/push/approval/gate/test_check.py tests/module/ticket/approval/push/test_gate.py` collects both files. The only collection errors are imports of the `hscaffold.module.ticket.approval` and `hscaffold.model.module.ticket.approval` modules pinned below, not written yet, and they are reported.

**Brief:**

`PushApprovalGate.check` becomes a coroutine. With a team, a push line approved by hand is accepted only from a person named in `team.approvers.push`, and is recorded with that person. Write its tests on the interface pinned below.

Specifications:
- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), alternative 1a.
- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).
- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md).
- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md).
- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).

What to write:
1. Update `tests/module/ticket/push/approval/gate/test_check.py` and its `helpers.py`: every `gate.check(...)` becomes `asyncio.run(gate.check(...))`. Add to the helper project whatever `check` now reads on its approved and complete branch (`harness.yaml` with the tickets module on, no team). The assertions stay as they are.
2. Write `tests/module/ticket/approval/push/test_gate.py`, one `TestPushGate` class. Use a team (ana `lead`, ben `developer`, approvers `push: [lead]`), a complete ticket whose push line was approved by hand, and inject `ApprovalGuard(..., adapter=TeamHost...)` with the existing stand-in `tests.module.lifecycle.identity.team_host.TeamHost`. Cases:
   - criterion 4: ben's line raises `SEApprovalNotNamed`; there is no `Push approved` event, no record, and the push line is left as written;
   - criterion 2: ana's line returns `True`; it writes a `push` record with `sha256:` + `plan.digest()` and the event `Push approved by ana (lead) at <time>`;
   - a second `check` asks the host nothing and adds nothing;
   - an existing covering push record passes with no host call;
   - an agent-written line still raises `SETicketPushRefused`;
   - an incomplete ticket still returns `False`, as before.

Run coroutines with `asyncio.run`, and use `pathlib` (criterion 8: Windows, macOS and Linux).

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.push.approval.gate`:
- `class PushApprovalGate(TicketFlow)`. Its constants are unchanged: `AGENT_VARIABLE`, `EVENT_PREFIX = "Push "`, `AWAITING_EVENT`, `APPROVED_EVENT = "Push approved"`, `EARLY_EVENT`, `REFUSED_EVENT`, `NEXT_STEP`.
  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.
  - `async def check(self, ticket_id: str, complete: bool) -> bool`. It was synchronous and is now a coroutine.
    - Unchanged up to the branch where the line is approved, not written by an agent, and every task is complete: no push line gives `False`; awaiting and incomplete gives `False`; awaiting and complete raises `SETicketPushAwaiting`; written by an agent raises `SETicketPushRefused`; approved early is voided and gives `False`.
    - On that branch, when the last push event already starts with `APPROVED_EVENT`, it returns `True` without asking anything.
    - Otherwise `guard = self.guard` or `ApprovalGuard(self.root, self.harness(), self.console)`.
    - When `guard.active()`:
      - `subject_hash = "sha256:" + plan.digest()`;
      - `record = guard.covering(ApprovalKind.PUSH, ticket_id, subject_hash, folder)`, or else `await guard.approve(ApprovalKind.PUSH, ticket_id, subject_hash, folder)`;
      - the event added is `guard.event(record)`, for example `Push approved by ana (lead) at 2026-12-03T10:42:00Z`;
      - an `SEApprovalError` propagates, and no event is added and the push line is left as written.
    - Without a team, the event added is `APPROVED_EVENT`, as before.
    - It returns `True`.
  - `def await_review(self, ticket_id: str) -> None`: unchanged.

Module `hscaffold.module.ticket.run.run`: `TicketRun.initialize` awaits `PushApprovalGate(self.root, self.console).check(...)`. Nothing else changes.

Module `hscaffold.module.ticket.approval.guard`:
- `class ApprovalGuard`:
  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.
  - `active() -> bool`.
  - `refuse_agent() -> None`.
  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.
  - `covering(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`.
  - `hash_of(text) -> str`.
  - `event(record) -> str`, for example `Push approved by ana (lead) at 2026-12-03T10:42:00Z`.
  - `line(record) -> str`.
  - `async approve(kind, subject, subject_hash, folder) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person, raises `SEApprovalNotNamed` (whose cause lists the named roles and whose action lists their holders) and appends the record to `folder/approvals.json`.

Errors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.

Models:
- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).
- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.

Test stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`.

### <a id="k08"></a>K08: Tests of the release asking the people named for releases

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/board/release/release/test_approval.py`
- `tests/module/board/release/release/conftest.py`
- `tests/module/board/release/release/stand_in_host.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/module/board/release/release` collects every file. The only collection errors are imports of the `hscaffold.module.ticket.approval` and `hscaffold.model.module.ticket.approval` modules pinned below, not written yet, and they are reported.

**Brief:**

`ReleaseFlow.release` now asks the approval of a person named in `team.approvers.release` before any suite runs or any workflow starts. It records the approval in the release notes folder and prints `release approved by rita (release-manager)`. Write its tests on the interface pinned below.

Specifications:
- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), alternative flow 1c.
- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md): only a `release-manager` approves.
- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md): a release's approvals are in the release notes folder.
- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).

What to write: `tests/module/board/release/release/test_approval.py`, one `TestReleaseApproval` class, built on the existing fixtures of this folder.
- If a fixture must gain a team in `harness.yaml`, add a new fixture to `conftest.py`, so that the existing tests (`test_host.py`, `test_plain.py`, `test_refusal.py`) are unchanged.
- If needed, extend `stand_in_host.py` (`current_account`) with an optional account, keeping its current default.
- The team: rita (`release-manager`), ben (`developer`), approvers `release: [release-manager]`.
- Cases:
  - criterion 3, local release: rita's approval writes `docs/releases/v<version>/approvals.json` with kind `release`, subject the version and the `sha256:` hash of the development branch's head commit, and prints `release approved by rita (release-manager)`;
  - criterion 3, refusal: ben raises `SEApprovalNotNamed`; no suite runs, no release document is written, no workflow is started on the stand-in host, and no record is written;
  - host release: a declined confirmation records nothing;
  - a dry run asks nothing and writes nothing;
  - without a team section, nothing changes.

Run coroutines with `asyncio.run`, and use `pathlib` (criterion 8: Windows, macOS and Linux).

Interface (the tests and the code meet on it): Module `hscaffold.module.board.release.release`:
- `class ReleaseFlow(BoardFlow)`. Its constants are unchanged.
  - `def __init__(self, root: Path, version: Optional[str] = None, dry_run: bool = False, local: bool = False, host: Optional[GitHostAdapter] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.
  - `async def release(self) -> int`:
    - The order is unchanged: configuration, then the agent refusal (`SEReleaseReserved`), the host, the version and the plan line. A dry run returns before any approval.
    - Then the approval: `guard = self.guard` or `ApprovalGuard(self.root, config, self.console, adapter)`.
    - It calls `record = await guard.approve(ApprovalKind.RELEASE, version, guard.hash_of(head), self.root / "docs" / "releases" / f"v{version}")`, where `head` is `await ReleaseHistory(self.root).head(config.git.development_branch)` and the folder is `ReleaseDocuments.NOTES_FOLDER` plus `v<version>`.
    - The call comes before the suites on the local path. On the host path it comes after the person's confirmation and before the workflow is started, so a declined confirmation records nothing.
    - With a record, it prints a DONE line `guard.line(record)`, for example `release approved by rita (release-manager)`.
    - An `SEApprovalError` propagates: no suite runs, no document is written and no workflow is started.
    - Without a team, nothing changes.
    - It also raises `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.

Module `hscaffold.module.ticket.approval.guard`:
- `class ApprovalGuard`:
  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.
  - `active() -> bool`.
  - `refuse_agent() -> None`.
  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.
  - `covering(kind, subject, subject_hash, folder) -> Optional[ApprovalRecord]`.
  - `hash_of(text: str) -> str`: `"sha256:"` and the hexadecimal SHA-256 of the UTF-8 text.
  - `event(record) -> str`.
  - `line(record) -> str`, for example `release approved by rita (release-manager)`.
  - `async approve(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person through the host account or the Git user, raises `SEApprovalNotNamed` (whose cause lists the named roles and whose action lists their holders by id) and appends the record to `folder/approvals.json`.

Errors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.

Models:
- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).
- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.

### <a id="k09"></a>K09: Approval record model and ApprovalKind enum

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/approval/__init__.py`
- `src/hscaffold/model/module/ticket/approval/enums.py`
- `src/hscaffold/model/module/ticket/approval/record/__init__.py`
- `src/hscaffold/model/module/ticket/approval/record/record.py`
- `src/hscaffold/model/module/ticket/approval/record/exception/__init__.py`
- `src/hscaffold/model/module/ticket/approval/record/exception/approval_record_exceptions.py`

**Done when:** `uv run pytest tests/model/module/ticket/approval -n 2` passes, and so do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/ticket/approval` and `uv run mypy src/hscaffold/model/module/ticket/approval`.

**Brief:**

Write the approval record model of E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md) and its kind enum, exactly as pinned below, so that the tests of K01 pass. The record is never rewritten, as BR-F9-03 says (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md). The kinds are those of BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).

Follow the Pydantic, Exceptions and File shape sections of AGENT.md, and D37 (models import only `hscaffold.model` and `hscaffold.core.exception`, never log, no `@classmethod`). Model it on `hscaffold.model.module.ticket.review.finding.finding.ReviewFinding` and its exceptions:
- every field has `Field(description=...)` and a `validate_<field>` validator in `mode="before"` that raises the field's own exception;
- `bool` is rejected where it does not belong;
- strings are stripped;
- the `at` serialiser writes `YYYY-MM-DDTHH:MM:SSZ`;
- the `enums.py` holds `@unique` and lists its members under `Attributes:`;
- the exceptions `__init__.py` re-exports in a sorted `__all__`.

The layout is in docs/specs/03-technical/repository-layout.md.

Interface (the tests and the code meet on it): Module `hscaffold.model.module.ticket.approval.enums` (src/hscaffold/model/module/ticket/approval/enums.py):
- `@unique class ApprovalKind(StrEnum)`: `PLAN = "plan"`, `PUSH = "push"`, `RELEASE = "release"`.

Module `hscaffold.model.module.ticket.approval.record.record` (src/hscaffold/model/module/ticket/approval/record/record.py):
- `class ApprovalRecord(BaseModel)`, `model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, populate_by_name=True)`.
  - `HASH_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"`
  - `kind: ApprovalKind`: a member or its value. Anything else, `None` included, raises `SEApprovalRecordInvalidKind`.
  - `subject: str`: a stripped, non-empty string (the ticket ID or the release version). Otherwise `SEApprovalRecordInvalidSubject`.
  - `person: str`: a stripped, non-empty person id. Otherwise `SEApprovalRecordInvalidPerson`.
  - `role: str`: a stripped, non-empty role name. Otherwise `SEApprovalRecordInvalidRole`.
  - `at: datetime`: an aware `datetime`, or an ISO 8601 text with a zone (`Z` accepted). It is normalised to UTC with microseconds set to 0. A naive time, a `bool`, `None` or any other value raises `SEApprovalRecordInvalidAt`.
  - `account: str`: a stripped, non-empty string, either the host login or `"git config"`. Otherwise `SEApprovalRecordInvalidAccount`.
  - `subject_hash: str = Field(alias="subject-hash")`: stripped, and must match `HASH_PATTERN`. Otherwise `SEApprovalRecordInvalidSubjectHash`.
  - Every field is required and none has a default. A missing key raises `pydantic.ValidationError`, and so does an unknown key.
  - `record.model_dump(mode="json", by_alias=True)` gives exactly the keys `kind`, `subject`, `person`, `role`, `at`, `account` and `subject-hash`, with `at` written `YYYY-MM-DDTHH:MM:SSZ`. `ApprovalRecord.model_validate(that dict) == record`.

Module `hscaffold.model.module.ticket.approval.record.exception`: its `__init__.py` re-exports, in a sorted `__all__`, the classes of `approval_record_exceptions.py`:
- `SEInvalidApprovalRecordException(SEInvalidModelException)` comes first. It is the base, and `SEInvalidModelException` comes from `hscaffold.core.exception`.
- Then, each a subclass of the base: `SEApprovalRecordInvalidAccount`, `SEApprovalRecordInvalidAt`, `SEApprovalRecordInvalidKind`, `SEApprovalRecordInvalidPerson`, `SEApprovalRecordInvalidRole`, `SEApprovalRecordInvalidSubject`, `SEApprovalRecordInvalidSubjectHash`.

### <a id="k10"></a>K10: Approval errors and the append-only approvals.json file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K09](#k09) | [K11](#k11), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/approval/__init__.py`
- `src/hscaffold/module/ticket/approval/exception/__init__.py`
- `src/hscaffold/module/ticket/approval/exception/approval_errors.py`
- `src/hscaffold/module/ticket/approval/file/__init__.py`
- `src/hscaffold/module/ticket/approval/file/file.py`

**Done when:** `uv run pytest tests/module/ticket/approval/exception tests/module/ticket/approval/file -n 2` passes, and so do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/approval` and `uv run mypy src/hscaffold/module/ticket/approval`.

**Brief:**

Create the package `src/hscaffold/module/ticket/approval/` with the `SEApprovalError` family and `ApprovalFile`, exactly as pinned below, so that the tests of K02 pass.

`ApprovalFile` reads and appends the approval records of a folder (`docs/tickets/<ID>/approvals.json`, or the release notes folder). It is an append-only JSON list, per E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md) and BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md). A second approval is a second record, and the first is kept. UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), error flow 6a: a record that cannot be written raises, so the caller leaves the line unchanged.

Rules from AGENT.md:
- one class per file;
- errors grouped in `approval_errors.py`, with the base first, each with its `EXIT_CODE` like `hscaffold.module.board.release.exception.release_errors`, and re-exported in a sorted `__all__`;
- the logger is the last constructor argument and stored by the class itself;
- an ERROR log before each `raise`, and lazy log arguments;
- `encoding="utf-8"`;
- no record value is logged, only paths and counts;
- Google docstrings and the two banners.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.approval.exception`: src/hscaffold/module/ticket/approval/exception/__init__.py re-exports, in a sorted `__all__`, the classes of `approval_errors.py`.
- `SEApprovalError(SEError)`, with `SEError` from `hscaffold.core.exception` and `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE` (`hscaffold.core.exception.enums.ExitCode`).
- Its subclasses, each with `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`:
  - `SEApprovalByAgent`: an agent asked for an approval.
  - `SEApprovalCredentialMissing`: the host credential is missing or refused.
  - `SEApprovalNotInTeam`: the identity is no active person of `team.people`.
  - `SEApprovalNotNamed`: the person holds no role named for the kind.
  - `SEApprovalUnreadable`: `approvals.json` cannot be read, or holds an invalid record.
  - `SEApprovalUnwritable`: `approvals.json` cannot be written.
- Each is built like every `SEError`, for example `SEApprovalNotNamed(cause: str, action: str)`, and exposes `.cause` and `.action`.

Module `hscaffold.module.ticket.approval.file.file` (src/hscaffold/module/ticket/approval/file/file.py):
- `class ApprovalFile`:
  - `FILE_NAME: ClassVar[str] = "approvals.json"`
  - `def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None`: sets `self.path = folder / FILE_NAME`.
  - `def read(self) -> List[ApprovalRecord]`: returns `[]` when the file does not exist, and otherwise the records in file order. Raises `SEApprovalUnreadable` when the file is not UTF-8 JSON, is not a JSON list, or holds an item `ApprovalRecord` refuses. The cause names the file and the index of the item.
  - `def append(self, record: ApprovalRecord) -> None`: reads the records, adds `record` at the end and writes the whole list back, creating `folder` when it is missing. The list is written in UTF-8 as `json.dumps(..., indent=2)` of each record's `model_dump(mode="json", by_alias=True)`, with a trailing newline. Earlier records keep their values and their order: a record is never changed or removed. Raises `SEApprovalUnreadable` as `read` does, writing nothing, and `SEApprovalUnwritable` on an `OSError` while writing.
  - `def covering(self, kind: ApprovalKind, subject: str, subject_hash: str) -> List[ApprovalRecord]`: the records of that kind, subject and hash, in file order. Raises `SEApprovalUnreadable` as `read` does.

Models used:
- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN = "plan"`, `PUSH = "push"`, `RELEASE = "release"`).
- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`. Its fields are `kind`, `subject`, `person`, `role`, `at` (aware datetime, UTC) and `account`, plus `subject_hash` with the alias `subject-hash` matching `^sha256:[0-9a-f]{64}$`. It is frozen, with `extra="forbid"` and `populate_by_name=True`, and an invalid value raises an `SEInvalidApprovalRecordException` subclass.

### <a id="k17"></a>K17: README of model/module/ticket: the approval record

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` prints nothing.

**Brief:**

Update `src/hscaffold/model/module/ticket/README.md` (TKT-29, the `readme` skill in `.claude/skills/readme/`) for the new `approval/` package: `ApprovalKind` (plan, push, release) and `ApprovalRecord` with its exceptions.

Add its row to the package table, a paragraph of prose on how a record is validated and never rewritten, the `approvals.json` shape with its kebab-case key `subject-hash`, and the package in the Mermaid diagram. Link the pages it applies:
- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md);
- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md);
- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).

Write in British English, with no em dash. Do not draw or touch any `.graphify/` folder: no ticket draws a graph.

### <a id="k11"></a>K11: Approver: the person behind the approval, never an agent

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K10](#k10) | [K12](#k12), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/approval/approver/__init__.py`
- `src/hscaffold/module/ticket/approval/approver/approver.py`

**Done when:** `uv run pytest tests/module/ticket/approval/approver -n 2` passes, and so do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/approval` and `uv run mypy src/hscaffold/module/ticket/approval`.

**Brief:**

Write `Approver` exactly as pinned below, so that the tests of K03 pass. It refuses an agent, then finds the active person who gives an approval: from the verified account of the Git host adapter, or from the Git user when the host has no account lookup or cannot answer.

Specifications:
- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md): steps 2 and 3, and flows 2a, 2b and 1d.
- REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md).
- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).
- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md): `git config`.
- E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md).
- The Git host interface: docs/technical/interfaces/git-host.md#operations (`current_account`).

Reuse what exists:
- `hscaffold.module.lifecycle.identity.identity.Identity` shows how the verified account maps to a person, and you may call it for the verified path.
- `ReleaseFlow._check_access` (src/hscaffold/module/board/release/release.py) shows which credential errors to catch.
- `GitProcess.call` runs `git config user.email`. Never start a process any other way: the process-runnable convention.

Log only person ids, never an email, a login or a token (the Security budget, docs/specs/05-non-functional/security.md). Follow AGENT.md (logging, messages, docstrings, async after sync). Use `pathlib` only, for Windows, macOS and Linux.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.approval.approver.approver` (src/hscaffold/module/ticket/approval/approver/approver.py):
- `class Approver`:
  - `AGENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_AGENT"`
  - `GIT_CONFIG_ACCOUNT: ClassVar[str] = "git config"`
  - `def __init__(self, root: Path, team: TeamConfig, adapter: GitHostAdapter, environment: Mapping[str, str], git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None`. When `git` is `None`, it uses a new `GitProcess()`.
  - `def by_agent(self) -> bool`: `True` when `environment[AGENT_VARIABLE]` is set and not empty.
  - `def refuse_agent(self) -> None`: raises `SEApprovalByAgent` when `by_agent()`, after an ERROR log.
  - `async def find(self) -> Tuple[TeamPerson, str]`: returns the active person who approves, and the account they were found by.
    1. `refuse_agent()` first, before any host or Git call.
    2. When `GitHostCapability.ACCOUNTS` is in `adapter.CAPABILITIES`, it calls `adapter.current_account()` through `asyncio.to_thread`.
       - `SECredentialError` or `SEGitHostUnauthorizedError` raises `SEApprovalCredentialMissing`, whose action names `hscaffold credentials set`. Catch them as `ReleaseFlow._check_access` does.
       - Any other `SEGitHostError`, or a `Degradation`, goes on to step 3.
       - A `GitAccount` of kind `GitAccountKind.PERSON` whose login is an active person's `git_account` (`team.person_of(login)`) gives `(person, account.login)`.
       - Any other account raises `SEApprovalNotInTeam`.
    3. The Git user, used on a host without `ACCOUNTS`, or one that is degraded or unreachable: `await git.call(["config", "user.email"], root)`, stripped. The active person whose `email` equals it case-insensitively gives `(person, "git config")`. No email, a Git failure (`SEGitError`) or no such person raises `SEApprovalNotInTeam`.
  - It logs nothing typed and no email, login or token: only person ids. Messages name people by id.

Errors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)`, with `EXIT_CODE = ExitCode.FAILURE`, and its subclasses `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`. Each is built `(cause: str, action: str)` and exposes `.cause` and `.action`.

Names used:
- `TeamConfig` (`hscaffold.model.core.config.team.config`): `people`, `approvers`, `person(person_id)` and `person_of(login)`.
- `TeamPerson` (`hscaffold.model.core.config.team.person.person`): `id`, `name`, `git_account`, `roles`, `email` and `active`.
- `GitHostAdapter` (`hscaffold.extension.adapter.git.host`).
- `GitAccount` (`hscaffold.model.extension.adapter.git.account.account`): `login` and `kind`.
- `Degradation` (`hscaffold.model.extension.adapter.git.degradation.degradation`).
- `GitAccountKind` and `GitHostCapability` (`hscaffold.model.extension.adapter.git.enums`).
- `SEGitHostError` (`hscaffold.model.extension.adapter.git.exception`).
- `GitProcess` (`hscaffold.core.git.process.process`), with `async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> str`.

Test stand-in: reuse the existing `tests.module.lifecycle.identity.team_host.TeamHost` and do not change it. It is built as `TeamHost.holding(current=..., known=..., accounts=True)(git_config)`, where `current` is a `GitAccount`, a `Degradation` or an `SEGitHostError`, and it keeps the methods called in `.calls`.

### <a id="k12"></a>K12: ApprovalGuard: roles named for each kind, records and texts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K04](#k04), [K11](#k11) | [K13](#k13), [K14](#k14), [K15](#k15), [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/approval/guard.py`

**Done when:** `uv run pytest tests/module/ticket/approval -n 2` passes, and so do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/approval` and `uv run mypy src/hscaffold/module/ticket/approval`.

**Brief:**

Write `ApprovalGuard` in `src/hscaffold/module/ticket/approval/guard.py`, exactly as pinned below, so that the tests of K04 pass. It is the one place where an approval of a plan, a push or a release is accepted.

Specifications:
- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md): an approval is given only by a person holding a role named in `team.approvers` for its kind.
- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md): who and when, recorded and never rewritten.
- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md): error flow 4a lists the roles and the people who hold them.
- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md).
- E-F9-02 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md).
- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).
- D27 (docs/specs/06-decisions/product/d27-several-people-work-with-the-tool.md).

Without a `team` section nothing changes from F5: BR-F9-02, the one-person project.

The message text follows the exception-and-log-messages skill. The refusal names people by id, never a token (the Security budget, docs/specs/05-non-functional/security.md). Build the adapter only when `approve` needs it, so that `covering` asks no host. Follow AGENT.md: the logger is the last argument and is never passed when this class creates another; async after sync; Google docstrings.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.approval.guard` (src/hscaffold/module/ticket/approval/guard.py):
- `class ApprovalGuard`:
  - `EVENT: ClassVar[str] = "{kind} approved by {person} ({role}) at {at}"` and `LINE: ClassVar[str] = "{kind} approved by {person} ({role})"`.
  - `def __init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None`.
    - `console` `None`: a new `TerminalConsole()`.
    - `adapter` `None`: built on first need with `AdapterLookup().git_host(config, GitCaller.PERSON)`, the way `ReleaseFlow.release` builds its host.
    - `git` `None`: a new `GitProcess()`.
  - `def active(self) -> bool`: `True` when `config.team` is not `None`. Without a team section nothing changes from F5: no check and no record.
  - `def refuse_agent(self) -> None`: raises `SEApprovalByAgent` when `HSCAFFOLD_AGENT` is set and not empty in `self.console.probe.environment`, with or without a team.
  - `def roles(self, kind: ApprovalKind) -> List[str]`: the roles of `team.approvers` for the kind, in their order. `[]` without a team.
  - `def holders(self, kind: ApprovalKind) -> Dict[str, List[str]]`: each role of `roles(kind)` mapped to the ids of the active people who hold it.
  - `def covering(self, kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`: the last record of `ApprovalFile(folder)` with that kind, subject and hash whose person is an active person of the team who still holds the record's role, that role being in `roles(kind)`. Otherwise `None`, and always `None` without a team. Raises `SEApprovalUnreadable`.
  - `def hash_of(self, text: str) -> str`: `"sha256:"` followed by the hexadecimal SHA-256 of the UTF-8 text.
  - `def event(self, record: ApprovalRecord) -> str`: `EVENT` with the kind's value capitalised and `at` written `YYYY-MM-DDTHH:MM:SSZ`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`.
  - `def line(self, record: ApprovalRecord) -> str`: `LINE` with the kind's value, for example `plan approved by ana (lead)`.
  - `async def approve(self, kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`:
    - Without a team, it calls `refuse_agent()`, writes nothing and returns `None`.
    - Otherwise it calls `refuse_agent()`, then `person, account = await Approver(root, team, adapter, console.probe.environment, git).find()`.
    - The role is the first of `roles(kind)` the person holds. If they hold none, it raises `SEApprovalNotNamed`:
      - the cause names the person id and the kind, and lists `roles(kind)` (`ben holds none of the roles that approve a plan: lead.`);
      - the action names, for each role, the ids of the active people who hold it (`Ask one of them: ana (lead).`);
      - neither ever holds a token, an email or a login.
    - Then it builds `ApprovalRecord(kind=kind, subject=subject, person=person.id, role=role, at=now in UTC to the second, account=account, subject_hash=subject_hash)`, appends it with `ApprovalFile(folder).append` and returns it.
    - Raises `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.

Used:
- `hscaffold.module.ticket.approval.approver.approver.Approver`:
  - `__init__(self, root: Path, team: TeamConfig, adapter: GitHostAdapter, environment: Mapping[str, str], git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`;
  - `refuse_agent(self) -> None`;
  - `async find(self) -> Tuple[TeamPerson, str]`, which gives the active person and either the host login or `"git config"`.
- `hscaffold.module.ticket.approval.file.file.ApprovalFile`:
  - `FILE_NAME = "approvals.json"`;
  - `__init__(self, folder: Path, logger: Optional[Logger] = None)`;
  - `read() -> List[ApprovalRecord]`;
  - `append(record) -> None`;
  - `covering(kind, subject, subject_hash) -> List[ApprovalRecord]`.
- `hscaffold.module.ticket.approval.exception`: `SEApprovalError(SEError)`, with `EXIT_CODE = ExitCode.FAILURE`, and its subclasses `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`. Each is built `(cause, action)` and exposes `.cause` and `.action`.
- `hscaffold.model.module.ticket.approval.enums.ApprovalKind`: `PLAN = "plan"`, `PUSH = "push"`, `RELEASE = "release"`.
- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`: fields `kind`, `subject`, `person`, `role`, `at` (UTC), `account`, and `subject_hash` with the alias `subject-hash`.
- `HarnessConfig` (`hscaffold.model.core.config.harness.config.config`), whose `team: Optional[TeamConfig]` has `people`, `roles` and `approvers` (`plan`, `push`, `release`, and `by_kind()`).
- `TerminalConsole` (`hscaffold.core.terminal.output.console.console`) and `GitProcess` (`hscaffold.core.git.process.process`).
- Test stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`, built `TeamHost.holding(current=..., accounts=True)(git_config)`.

### <a id="k13"></a>K13: Plan approval gate checks the people named for plans

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K05](#k05), [K12](#k12) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/approval/gate.py`
- `src/hscaffold/module/ticket/run/gate/gate.py`
- `tests/module/ticket/run/run/test_resume.py`

**Done when:** `uv run pytest tests/module/ticket/plan/approval tests/module/ticket/approval/plan tests/module/ticket/run/gate -n 2` passes, and so do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/plan src/hscaffold/module/ticket/run/gate` and `uv run mypy src/hscaffold/module/ticket`.

**Brief:**

Make `PlanApprovalGate.check` a coroutine. With a team, it accepts a plan approval only from a person named in `team.approvers.plan`, and records it with that person, exactly as pinned below, so that the tests of K05 pass. Then make `TicketRunGate.check` await it.

This is alternative 1a of UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md): a hand-written `**Plan:** 🟢 Approved` is checked at the next run. Also apply:
- error flows 4a, 5a and 1d of UC-F9-05;
- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md);
- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md);
- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md);
- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).

Keep every current behaviour for a project without a team: the event `Plan approved (graph <digest>)`, voiding and the stale refusal. The new event keeps the prefix `Plan approved` and the ` (graph <digest>)` suffix, so `_is_gate_event` and `_approved_digest` still read it. Update the class docstring's `Notes:` (the approval event now holds the person and the role), and the `Raises:` of `check`. The existing `tests/module/ticket/run/gate/test_gate.py` must still pass.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.approval.gate`:
- `class PlanApprovalGate(TicketFlow)`. Its constants are unchanged: `APPROVED_EVENT = "Plan approved"`, `DIGEST_MARK = " (graph "`, `VOID_EVENT`.
  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.
  - `async def check(self, ticket_id: str) -> None`. It was synchronous and is now a coroutine.
    - Unchanged: an invalid ID, `harness.yaml`, a missing plan (`SETicketPlanMissing`), a plan not approved (`SETicketPlanNotApproved`), a plan changed after its view or approval (void, then `SETicketPlanStale`), and the return when the latest gate event approves the current digest.
    - New, before the approval event is written: `guard = self.guard` or `ApprovalGuard(self.root, config, self.console)`, with `config = self.harness()`.
    - When `guard.active()`:
      - `subject_hash = "sha256:" + plan.digest()`;
      - `record = guard.covering(ApprovalKind.PLAN, ticket_id, subject_hash, folder)`, or else `await guard.approve(ApprovalKind.PLAN, ticket_id, subject_hash, folder)`;
      - the event is `f"{guard.event(record)}{DIGEST_MARK}{digest})"`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z (graph 9f2c...)`;
      - an `SEApprovalError` propagates: no event is written and the status line of `PLAN.md` is left as the person wrote it.
    - Without a team, the event is `f"{APPROVED_EVENT}{DIGEST_MARK}{digest})"`, as before.
    - It also raises `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.

Module `hscaffold.module.ticket.run.gate.gate`: `TicketRunGate.check` awaits `PlanApprovalGate(self.root, self.console).check(identifier)`. Nothing else changes.

Module `hscaffold.module.ticket.approval.guard`:
- `class ApprovalGuard`:
  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.
  - `active() -> bool`: `True` when `config.team` is set.
  - `refuse_agent() -> None`: raises `SEApprovalByAgent` when `HSCAFFOLD_AGENT` is set and not empty.
  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.
  - `covering(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`: the last valid record of a person who still holds a named role.
  - `hash_of(text: str) -> str`.
  - `event(record) -> str`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`.
  - `line(record) -> str`, for example `plan approved by ana (lead)`.
  - `async approve(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person through the host account or the Git user, raises `SEApprovalNotNamed` (whose cause lists the roles, and whose action lists the holders by id) when the person holds no named role, and appends the record to `folder/approvals.json`.

Errors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.

Models:
- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).
- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.

File: `docs/tickets/<ID>/approvals.json`, a JSON list.

Test stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`, built `TeamHost.holding(current=GitAccount(...), accounts=True)(git_config)`, with its `.calls`.

Because `PlanApprovalGate.check` becomes a coroutine, `_approve_again` in `tests/module/ticket/run/run/test_resume.py` (line 59) calls it as `asyncio.run(PlanApprovalGate(root).check(TICKET))` inside the same `pytest.raises(SETicketPlanStale)`. That is the only change to that file. `asyncio` is already imported there.

### <a id="k14"></a>K14: hscaffold ticket approve records the approver and refuses the others

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K06](#k06), [K12](#k12) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/group/approval/approval.py`

**Done when:** `uv run pytest tests/module/ticket/approval/group tests/module/ticket/group -n 2` passes, and so do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/group` and `uv run mypy src/hscaffold/module/ticket`.

**Brief:**

Change `TicketGroupApproval` exactly as pinned below, so that the tests of K06 pass. `TicketGroupApproval` is the flow of `hscaffold ticket approve <refs>`. It refuses an agent first. After the person's yes, for each plan it writes the approval record through `ApprovalGuard`, then the status line, then the `PROGRESS.md` event, and prints `<ID>: plan approved by ana (lead)`. A person without a role named for plans is refused with the roles and their holders, and the line is not written.

Specifications:
- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md): main flow steps 1 to 8 (the card move of step 7 is not part of this ticket), alternative 1b, and error flows 4a, 5a, 6a and 1d.
- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).
- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md).
- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md).
- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).

Without a team, keep the current behaviour and output. The command `src/hscaffold/command/ticket/ticket.py` is not changed: it already calls this flow. Follow AGENT.md: the logger is the last argument, lazy logs, docstrings with `Raises:` for `SEApprovalByAgent`.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.group.approval.approval`:
- `class TicketGroupApproval(TicketFlow)`. Its constants and attributes are unchanged: `QUESTION`, `YES`, `approved`, `refused`, `kept`, `left_out`.
  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, group: Optional[TicketGroup] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.
  - `def problem(self, ticket_id: str) -> Optional[str]`: unchanged.
  - `async def approve(self, refs: Sequence[str]) -> ExitCode`:
    - `guard = self.guard` or `ApprovalGuard(self.root, self.harness(), self.console)`.
    - It calls `guard.refuse_agent()` first, so `SEApprovalByAgent` propagates before anything is resolved, asked or written.
    - Resolving, keeping, checking and asking are unchanged.
    - After the person's yes, for each waiting ticket:
      - `plan = TicketPlanFile(folder, console=self.console)` and `digest = plan.digest()`;
      - `record = await guard.approve(ApprovalKind.PLAN, ticket_id, "sha256:" + digest, folder)`;
      - on an `SEApprovalError`, `refused[ticket_id] = error.cause`, a REFUSED line `f"{ticket_id}: {error.cause} {error.action}"` is printed, and the plan line is left unwritten, with no event;
      - otherwise it calls `plan.approve()`. With a record, it also calls `TicketProgressFile(folder).add_event(f"{guard.event(record)}{PlanApprovalGate.DIGEST_MARK}{digest})")` and prints the DONE line `f"{ticket_id}: {guard.line(record)}"`. Without one (no team), the DONE line is `f"{ticket_id}: plan approved"`, as before.
    - It returns `ExitCode.FAILURE` when any ticket is refused, and `ExitCode.SUCCESS` otherwise.

Module `hscaffold.module.ticket.approval.guard`:
- `class ApprovalGuard`:
  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.
  - `active() -> bool`.
  - `refuse_agent() -> None`: raises `SEApprovalByAgent` when `HSCAFFOLD_AGENT` is set and not empty in `console.probe.environment`.
  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.
  - `covering(kind, subject, subject_hash, folder) -> Optional[ApprovalRecord]`.
  - `hash_of(text) -> str`.
  - `event(record) -> str`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`.
  - `line(record) -> str`, for example `plan approved by ana (lead)`.
  - `async approve(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person through the host account or the Git user, raises `SEApprovalNotNamed` (whose cause names the person and lists the named roles, and whose action lists each role's holders by id, for example `Ask one of them: ana (lead).`) and appends the record to `folder/approvals.json`.

Errors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`, each with `.cause` and `.action`.

Models:
- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).
- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.

Used and unchanged: `PlanApprovalGate.DIGEST_MARK = " (graph "` (`hscaffold.module.ticket.plan.approval.gate`), `TicketPlanFile` (`approve()`, `void()`, `digest()`, `approved()`) and `TicketProgressFile` (`add_event`, `events`).

Test stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`.

### <a id="k15"></a>K15: Push approval gate checks the people named for pushes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K07](#k07), [K12](#k12) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/push/approval/gate.py`
- `src/hscaffold/module/ticket/run/run.py`

**Done when:** `uv run pytest tests/module/ticket/push tests/module/ticket/approval/push tests/module/ticket/run -n 2` passes, and so do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/push src/hscaffold/module/ticket/run` and `uv run mypy src/hscaffold/module/ticket`.

**Brief:**

Make `PushApprovalGate.check` a coroutine. With a team, it accepts the approved push line only from a person named in `team.approvers.push` and records it, exactly as pinned below, so that the tests of K07 pass. In `TicketRun.initialize`, await it. That is the only change to `run.py`.

Specifications:
- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), alternative 1a.
- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).
- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md).
- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md).
- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).

The agent refusal (`SETicketPushRefused`) and the early voiding are unchanged and still come first. The run tests `tests/module/ticket/run/run/test_push.py` and `test_resume.py` must keep passing. Update the docstrings (`Raises:`, and `Notes:` on the recorded author).

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.push.approval.gate`:
- `class PushApprovalGate(TicketFlow)`. Its constants are unchanged: `AGENT_VARIABLE`, `EVENT_PREFIX = "Push "`, `AWAITING_EVENT`, `APPROVED_EVENT = "Push approved"`, `EARLY_EVENT`, `REFUSED_EVENT`, `NEXT_STEP`.
  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.
  - `async def check(self, ticket_id: str, complete: bool) -> bool`. It was synchronous and is now a coroutine.
    - Unchanged up to the branch where the line is approved, not written by an agent, and every task is complete: no push line gives `False`; awaiting and incomplete gives `False`; awaiting and complete raises `SETicketPushAwaiting`; written by an agent raises `SETicketPushRefused`; approved early is voided and gives `False`.
    - On that branch, when the last push event already starts with `APPROVED_EVENT`, it returns `True` without asking anything.
    - Otherwise `guard = self.guard` or `ApprovalGuard(self.root, self.harness(), self.console)`.
    - When `guard.active()`:
      - `subject_hash = "sha256:" + plan.digest()`;
      - `record = guard.covering(ApprovalKind.PUSH, ticket_id, subject_hash, folder)`, or else `await guard.approve(ApprovalKind.PUSH, ticket_id, subject_hash, folder)`;
      - the event added is `guard.event(record)`, for example `Push approved by ana (lead) at 2026-12-03T10:42:00Z`;
      - an `SEApprovalError` propagates, and no event is added and the push line is left as written.
    - Without a team, the event added is `APPROVED_EVENT`, as before.
    - It returns `True`.
  - `def await_review(self, ticket_id: str) -> None`: unchanged.

Module `hscaffold.module.ticket.run.run`: `TicketRun.initialize` awaits `PushApprovalGate(self.root, self.console).check(...)`. Nothing else changes.

Module `hscaffold.module.ticket.approval.guard`:
- `class ApprovalGuard`:
  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.
  - `active() -> bool`.
  - `refuse_agent() -> None`.
  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.
  - `covering(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`.
  - `hash_of(text) -> str`.
  - `event(record) -> str`, for example `Push approved by ana (lead) at 2026-12-03T10:42:00Z`.
  - `line(record) -> str`.
  - `async approve(kind, subject, subject_hash, folder) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person, raises `SEApprovalNotNamed` (whose cause lists the named roles and whose action lists their holders) and appends the record to `folder/approvals.json`.

Errors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.

Models:
- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).
- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.

Test stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`.

### <a id="k16"></a>K16: Release asks the person named for releases

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K08](#k08), [K12](#k12) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/release/release.py`

**Done when:** `uv run pytest tests/module/board/release -n 2` passes, and so do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/board/release` and `uv run mypy src/hscaffold/module/board`.

**Brief:**

Change `ReleaseFlow` exactly as pinned below, so that the tests of K08 pass. A release asks the approval of a person named in `team.approvers.release` (a `release-manager`) before any suite runs or any workflow starts. It records the approval in `docs/releases/v<version>/approvals.json` and prints `release approved by rita (release-manager)`.

Specifications:
- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), alternative flow 1c.
- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).
- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md): a release's approvals are in the release notes folder.
- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).

The release itself (changelog, notes, workflow) stays as T6.06 built it. The existing tests of `tests/module/board/release/` must still pass. Keep the logger as the last constructor argument. Update the docstrings (`Args:`, `Raises:`). Build the notes folder from `ReleaseDocuments.NOTES_FOLDER`, never from a new literal.

Interface (the tests and the code meet on it): Module `hscaffold.module.board.release.release`:
- `class ReleaseFlow(BoardFlow)`. Its constants are unchanged.
  - `def __init__(self, root: Path, version: Optional[str] = None, dry_run: bool = False, local: bool = False, host: Optional[GitHostAdapter] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.
  - `async def release(self) -> int`:
    - The order is unchanged: configuration, then the agent refusal (`SEReleaseReserved`), the host, the version and the plan line. A dry run returns before any approval.
    - Then the approval: `guard = self.guard` or `ApprovalGuard(self.root, config, self.console, adapter)`.
    - It calls `record = await guard.approve(ApprovalKind.RELEASE, version, guard.hash_of(head), self.root / "docs" / "releases" / f"v{version}")`, where `head` is `await ReleaseHistory(self.root).head(config.git.development_branch)` and the folder is `ReleaseDocuments.NOTES_FOLDER` plus `v<version>`.
    - The call comes before the suites on the local path. On the host path it comes after the person's confirmation and before the workflow is started, so a declined confirmation records nothing.
    - With a record, it prints a DONE line `guard.line(record)`, for example `release approved by rita (release-manager)`.
    - An `SEApprovalError` propagates: no suite runs, no document is written and no workflow is started.
    - Without a team, nothing changes.
    - It also raises `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.

Module `hscaffold.module.ticket.approval.guard`:
- `class ApprovalGuard`:
  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.
  - `active() -> bool`.
  - `refuse_agent() -> None`.
  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.
  - `covering(kind, subject, subject_hash, folder) -> Optional[ApprovalRecord]`.
  - `hash_of(text: str) -> str`: `"sha256:"` and the hexadecimal SHA-256 of the UTF-8 text.
  - `event(record) -> str`.
  - `line(record) -> str`, for example `release approved by rita (release-manager)`.
  - `async approve(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person through the host account or the Git user, raises `SEApprovalNotNamed` (whose cause lists the named roles and whose action lists their holders by id) and appends the record to `folder/approvals.json`.

Errors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.

Models:
- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).
- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.

### <a id="k18"></a>K18: README of module/ticket: approvals by the people named for them

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.

**Brief:**

Update `src/hscaffold/module/ticket/README.md` (TKT-29, the `readme` skill in `.claude/skills/readme/`) for the approvals of T6.11.

Cover:
- the new `approval/` package (`ApprovalGuard`, `Approver`, `ApprovalFile`, `SEApprovalError` and its family);
- how `hscaffold ticket approve` (`TicketGroupApproval`), the plan gate at the next run (`PlanApprovalGate`, now a coroutine) and the push gate (`PushApprovalGate`, now a coroutine) use it;
- the agent refusal;
- the identity from the host account, or `git config` as the fallback;
- the refusal that lists the roles and their holders;
- the `docs/tickets/<ID>/approvals.json` record;
- the `PROGRESS.md` event `Plan approved by ana (lead) at <time> (graph <digest>)`;
- that a project without a `team` section is unchanged.

Update the Mermaid diagram with the approval step. Link UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md), BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md), E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md), REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md) and REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).

Write in British English, with no em dash. Do not draw or touch any `.graphify/` folder.

### <a id="k19"></a>K19: README of module/board: the release approval

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board` prints nothing.

**Brief:**

Update `src/hscaffold/module/board/README.md` (TKT-29, the `readme` skill in `.claude/skills/readme/`) for the change T6.11 made to `ReleaseFlow`:
- a release now asks the approval of a person named in `team.approvers.release` before the suites (local) or after the confirmation (host);
- the approval is recorded in `docs/releases/v<version>/approvals.json`;
- it prints `release approved by <person> (<role>)`;
- a refusal starts nothing.

Add the step to the release prose and its Mermaid diagram. Link UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), alternative 1c, and BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).

Only add lines; do not rewrite other sections. This README is also changed by T6.07 and T6.09, and a README is mergeable (D52, docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md). Write in British English, with no em dash. Do not draw or touch any `.graphify/` folder.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the approval record model and its kind enum",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/ticket/approval/test_enums.py",
      "tests/model/module/ticket/approval/record/test_record.py"
    ],
    "brief": "Write the tests of the approval record model, before it exists, on the interface pinned below.\n\nSpecifications: E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md) gives the fields kind, subject, person, role, at, account and subject-hash. BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md) says a record is never rewritten. The layout is in docs/specs/03-technical/repository-layout.md.\n\nWhat to write:\n- `tests/model/module/ticket/approval/test_enums.py`: one `TestEnums` class. It checks the three members of `ApprovalKind` and their kebab-case values `plan`, `push` and `release`.\n- `tests/model/module/ticket/approval/record/test_record.py`: one `TestApprovalRecord` class with the six model tests of AGENT.md (Tests).\n  - `test_defaults`: every field is required, so a missing key raises `pydantic.ValidationError`.\n  - `test_full_valid_construction`: build from the E-F9-04 example (`plan`, `T6.09`, `ana`, `lead`, `2026-12-03T10:42:00Z`, `ana-martin`, `sha256:` + 64 hex digits), and also with `account` set to `git config`.\n  - `test_none_becomes_the_default`: `None` for each field raises that field's own exception.\n  - `test_rejects_bad_values`: parametrised over every field's exception, with empty or blank strings, a `bool`, a naive datetime, an unknown kind, and a hash without the `sha256:` prefix or of the wrong length.\n  - `test_rejects_unknown_keys`: raises `pydantic.ValidationError`.\n  - `test_round_trip`: `model_dump(mode=\"json\", by_alias=True)` has exactly the seven keys, `subject-hash` included, and `at` reads `2026-12-03T10:42:00Z`. A non-UTC aware time comes back in UTC with microseconds set to 0.\n- Assert the specific exception classes (`pytest.raises(SEApprovalRecordInvalidAt)`). No mocks, no `__init__.py`, and `pytest.mark.parametrize` for cases of the same behaviour.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.ticket.approval.enums` (src/hscaffold/model/module/ticket/approval/enums.py):\n- `@unique class ApprovalKind(StrEnum)`: `PLAN = \"plan\"`, `PUSH = \"push\"`, `RELEASE = \"release\"`.\n\nModule `hscaffold.model.module.ticket.approval.record.record` (src/hscaffold/model/module/ticket/approval/record/record.py):\n- `class ApprovalRecord(BaseModel)`, `model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, populate_by_name=True)`.\n  - `HASH_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"`\n  - `kind: ApprovalKind`: a member or its value. Anything else, `None` included, raises `SEApprovalRecordInvalidKind`.\n  - `subject: str`: a stripped, non-empty string (the ticket ID or the release version). Otherwise `SEApprovalRecordInvalidSubject`.\n  - `person: str`: a stripped, non-empty person id. Otherwise `SEApprovalRecordInvalidPerson`.\n  - `role: str`: a stripped, non-empty role name. Otherwise `SEApprovalRecordInvalidRole`.\n  - `at: datetime`: an aware `datetime`, or an ISO 8601 text with a zone (`Z` accepted). It is normalised to UTC with microseconds set to 0. A naive time, a `bool`, `None` or any other value raises `SEApprovalRecordInvalidAt`.\n  - `account: str`: a stripped, non-empty string, either the host login or `\"git config\"`. Otherwise `SEApprovalRecordInvalidAccount`.\n  - `subject_hash: str = Field(alias=\"subject-hash\")`: stripped, and must match `HASH_PATTERN`. Otherwise `SEApprovalRecordInvalidSubjectHash`.\n  - Every field is required and none has a default. A missing key raises `pydantic.ValidationError`, and so does an unknown key.\n  - `record.model_dump(mode=\"json\", by_alias=True)` gives exactly the keys `kind`, `subject`, `person`, `role`, `at`, `account` and `subject-hash`, with `at` written `YYYY-MM-DDTHH:MM:SSZ`. `ApprovalRecord.model_validate(that dict) == record`.\n\nModule `hscaffold.model.module.ticket.approval.record.exception`: its `__init__.py` re-exports, in a sorted `__all__`, the classes of `approval_record_exceptions.py`:\n- `SEInvalidApprovalRecordException(SEInvalidModelException)` comes first. It is the base, and `SEInvalidModelException` comes from `hscaffold.core.exception`.\n- Then, each a subclass of the base: `SEApprovalRecordInvalidAccount`, `SEApprovalRecordInvalidAt`, `SEApprovalRecordInvalidKind`, `SEApprovalRecordInvalidPerson`, `SEApprovalRecordInvalidRole`, `SEApprovalRecordInvalidSubject`, `SEApprovalRecordInvalidSubjectHash`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/model/module/ticket/approval/test_enums.py tests/model/module/ticket/approval/record/test_record.py` collects both files. The only collection errors are imports of `hscaffold.model.module.ticket.approval.*` modules that are not written yet, and they are reported.",
    "interface": "Module `hscaffold.model.module.ticket.approval.enums` (src/hscaffold/model/module/ticket/approval/enums.py):\n- `@unique class ApprovalKind(StrEnum)`: `PLAN = \"plan\"`, `PUSH = \"push\"`, `RELEASE = \"release\"`.\n\nModule `hscaffold.model.module.ticket.approval.record.record` (src/hscaffold/model/module/ticket/approval/record/record.py):\n- `class ApprovalRecord(BaseModel)`, `model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, populate_by_name=True)`.\n  - `HASH_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"`\n  - `kind: ApprovalKind`: a member or its value. Anything else, `None` included, raises `SEApprovalRecordInvalidKind`.\n  - `subject: str`: a stripped, non-empty string (the ticket ID or the release version). Otherwise `SEApprovalRecordInvalidSubject`.\n  - `person: str`: a stripped, non-empty person id. Otherwise `SEApprovalRecordInvalidPerson`.\n  - `role: str`: a stripped, non-empty role name. Otherwise `SEApprovalRecordInvalidRole`.\n  - `at: datetime`: an aware `datetime`, or an ISO 8601 text with a zone (`Z` accepted). It is normalised to UTC with microseconds set to 0. A naive time, a `bool`, `None` or any other value raises `SEApprovalRecordInvalidAt`.\n  - `account: str`: a stripped, non-empty string, either the host login or `\"git config\"`. Otherwise `SEApprovalRecordInvalidAccount`.\n  - `subject_hash: str = Field(alias=\"subject-hash\")`: stripped, and must match `HASH_PATTERN`. Otherwise `SEApprovalRecordInvalidSubjectHash`.\n  - Every field is required and none has a default. A missing key raises `pydantic.ValidationError`, and so does an unknown key.\n  - `record.model_dump(mode=\"json\", by_alias=True)` gives exactly the keys `kind`, `subject`, `person`, `role`, `at`, `account` and `subject-hash`, with `at` written `YYYY-MM-DDTHH:MM:SSZ`. `ApprovalRecord.model_validate(that dict) == record`.\n\nModule `hscaffold.model.module.ticket.approval.record.exception`: its `__init__.py` re-exports, in a sorted `__all__`, the classes of `approval_record_exceptions.py`:\n- `SEInvalidApprovalRecordException(SEInvalidModelException)` comes first. It is the base, and `SEInvalidModelException` comes from `hscaffold.core.exception`.\n- Then, each a subclass of the base: `SEApprovalRecordInvalidAccount`, `SEApprovalRecordInvalidAt`, `SEApprovalRecordInvalidKind`, `SEApprovalRecordInvalidPerson`, `SEApprovalRecordInvalidRole`, `SEApprovalRecordInvalidSubject`, `SEApprovalRecordInvalidSubjectHash`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the approval errors and of approvals.json",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/approval/exception/test_approval_errors.py",
      "tests/module/ticket/approval/file/test_file.py"
    ],
    "brief": "Write the tests of the approval error family and of `ApprovalFile`, which reads and appends `docs/tickets/<ID>/approvals.json`, before they exist, on the interface pinned below.\n\nSpecifications:\n- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md): JSON, an append-only list, validated by a model when read.\n- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md): a second approval is a second record, and the first is kept.\n- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), error flow 6a: the record cannot be written.\n\nWhat to write:\n- `tests/module/ticket/approval/exception/test_approval_errors.py`: one `TestApprovalErrors` class. Every class subclasses `SEApprovalError`, which subclasses `SEError`. Each has `EXIT_CODE == ExitCode.FAILURE`, and keeps the `cause` and `action` it was built with.\n- `tests/module/ticket/approval/file/test_file.py`: one `TestApprovalFile` class, using `tmp_path` and real files. It covers:\n  - a missing file reads as `[]`;\n  - `append` creates the folder and the file;\n  - acceptance criterion 5: two appends keep the first record unchanged (equal values, first position) and add the second at the end;\n  - the written JSON is a list whose items use the key `subject-hash`;\n  - `covering` filters on kind, subject and hash;\n  - invalid JSON, a JSON object instead of a list, or an item the model refuses all raise `SEApprovalUnreadable`, and `append` then writes nothing;\n  - an unwritable target raises `SEApprovalUnwritable`, for example a folder that is a file. Make it pass on Windows, macOS and Linux (TICKET.md, criterion 8): no chmod-only trick.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.approval.exception`: src/hscaffold/module/ticket/approval/exception/__init__.py re-exports, in a sorted `__all__`, the classes of `approval_errors.py`.\n- `SEApprovalError(SEError)`, with `SEError` from `hscaffold.core.exception` and `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE` (`hscaffold.core.exception.enums.ExitCode`).\n- Its subclasses, each with `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`:\n  - `SEApprovalByAgent`: an agent asked for an approval.\n  - `SEApprovalCredentialMissing`: the host credential is missing or refused.\n  - `SEApprovalNotInTeam`: the identity is no active person of `team.people`.\n  - `SEApprovalNotNamed`: the person holds no role named for the kind.\n  - `SEApprovalUnreadable`: `approvals.json` cannot be read, or holds an invalid record.\n  - `SEApprovalUnwritable`: `approvals.json` cannot be written.\n- Each is built like every `SEError`, for example `SEApprovalNotNamed(cause: str, action: str)`, and exposes `.cause` and `.action`.\n\nModule `hscaffold.module.ticket.approval.file.file` (src/hscaffold/module/ticket/approval/file/file.py):\n- `class ApprovalFile`:\n  - `FILE_NAME: ClassVar[str] = \"approvals.json\"`\n  - `def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None`: sets `self.path = folder / FILE_NAME`.\n  - `def read(self) -> List[ApprovalRecord]`: returns `[]` when the file does not exist, and otherwise the records in file order. Raises `SEApprovalUnreadable` when the file is not UTF-8 JSON, is not a JSON list, or holds an item `ApprovalRecord` refuses. The cause names the file and the index of the item.\n  - `def append(self, record: ApprovalRecord) -> None`: reads the records, adds `record` at the end and writes the whole list back, creating `folder` when it is missing. The list is written in UTF-8 as `json.dumps(..., indent=2)` of each record's `model_dump(mode=\"json\", by_alias=True)`, with a trailing newline. Earlier records keep their values and their order: a record is never changed or removed. Raises `SEApprovalUnreadable` as `read` does, writing nothing, and `SEApprovalUnwritable` on an `OSError` while writing.\n  - `def covering(self, kind: ApprovalKind, subject: str, subject_hash: str) -> List[ApprovalRecord]`: the records of that kind, subject and hash, in file order. Raises `SEApprovalUnreadable` as `read` does.\n\nModels used:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN = \"plan\"`, `PUSH = \"push\"`, `RELEASE = \"release\"`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`. Its fields are `kind`, `subject`, `person`, `role`, `at` (aware datetime, UTC) and `account`, plus `subject_hash` with the alias `subject-hash` matching `^sha256:[0-9a-f]{64}$`. It is frozen, with `extra=\"forbid\"` and `populate_by_name=True`, and an invalid value raises an `SEInvalidApprovalRecordException` subclass.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/ticket/approval/exception/test_approval_errors.py tests/module/ticket/approval/file/test_file.py` collects both files. The only collection errors are imports of the modules of `hscaffold.module.ticket.approval` and `hscaffold.model.module.ticket.approval` pinned below, and they are reported.",
    "interface": "Module `hscaffold.module.ticket.approval.exception`: src/hscaffold/module/ticket/approval/exception/__init__.py re-exports, in a sorted `__all__`, the classes of `approval_errors.py`.\n- `SEApprovalError(SEError)`, with `SEError` from `hscaffold.core.exception` and `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE` (`hscaffold.core.exception.enums.ExitCode`).\n- Its subclasses, each with `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`:\n  - `SEApprovalByAgent`: an agent asked for an approval.\n  - `SEApprovalCredentialMissing`: the host credential is missing or refused.\n  - `SEApprovalNotInTeam`: the identity is no active person of `team.people`.\n  - `SEApprovalNotNamed`: the person holds no role named for the kind.\n  - `SEApprovalUnreadable`: `approvals.json` cannot be read, or holds an invalid record.\n  - `SEApprovalUnwritable`: `approvals.json` cannot be written.\n- Each is built like every `SEError`, for example `SEApprovalNotNamed(cause: str, action: str)`, and exposes `.cause` and `.action`.\n\nModule `hscaffold.module.ticket.approval.file.file` (src/hscaffold/module/ticket/approval/file/file.py):\n- `class ApprovalFile`:\n  - `FILE_NAME: ClassVar[str] = \"approvals.json\"`\n  - `def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None`: sets `self.path = folder / FILE_NAME`.\n  - `def read(self) -> List[ApprovalRecord]`: returns `[]` when the file does not exist, and otherwise the records in file order. Raises `SEApprovalUnreadable` when the file is not UTF-8 JSON, is not a JSON list, or holds an item `ApprovalRecord` refuses. The cause names the file and the index of the item.\n  - `def append(self, record: ApprovalRecord) -> None`: reads the records, adds `record` at the end and writes the whole list back, creating `folder` when it is missing. The list is written in UTF-8 as `json.dumps(..., indent=2)` of each record's `model_dump(mode=\"json\", by_alias=True)`, with a trailing newline. Earlier records keep their values and their order: a record is never changed or removed. Raises `SEApprovalUnreadable` as `read` does, writing nothing, and `SEApprovalUnwritable` on an `OSError` while writing.\n  - `def covering(self, kind: ApprovalKind, subject: str, subject_hash: str) -> List[ApprovalRecord]`: the records of that kind, subject and hash, in file order. Raises `SEApprovalUnreadable` as `read` does.\n\nModels used:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN = \"plan\"`, `PUSH = \"push\"`, `RELEASE = \"release\"`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`. Its fields are `kind`, `subject`, `person`, `role`, `at` (aware datetime, UTC) and `account`, plus `subject_hash` with the alias `subject-hash` matching `^sha256:[0-9a-f]{64}$`. It is frozen, with `extra=\"forbid\"` and `populate_by_name=True`, and an invalid value raises an `SEInvalidApprovalRecordException` subclass.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the approver identity: agent guard, host account and Git user fallback",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/approval/approver/test_approver.py"
    ],
    "brief": "Write the tests of `Approver`, which finds the person who gives an approval, before it exists, on the interface pinned below.\n\nSpecifications:\n- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md): main flow steps 2 and 3, alternative 2a (a host with no account lookup gives the Git user, and the record says so), and error flows 2b (credential missing) and 1d (an agent).\n- REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md).\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).\n- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md): the fallback `identity: git config`.\n- The Git host interface: docs/technical/interfaces/git-host.md#operations.\n- The Security budget (docs/specs/05-non-functional/security.md): refusals name people, never tokens.\n\nWhat to write: one `TestApprover` class in `tests/module/ticket/approval/approver/test_approver.py`.\n- Build a `TeamConfig` with ana (`lead`, git account `ana-martin`, email `ana@example.com`), ben (`developer`) and an inactive person, the way `tests/module/lifecycle/identity/test_identity.py` builds its team.\n- Use the existing stand-in `tests.module.lifecycle.identity.team_host.TeamHost` and do not change it.\n- Run coroutines with `asyncio.run`, never as async tests.\n- Cases:\n  - `HSCAFFOLD_AGENT` set and not empty in `environment` makes both `refuse_agent()` and `find()` raise `SEApprovalByAgent`, and the host is never called. Empty or unset passes.\n  - A verified PERSON account of ana gives `(ana, \"ana-martin\")`.\n  - A bot account, an unknown login or an inactive person raises `SEApprovalNotInTeam`.\n  - An `SEGitHostUnauthorizedError` from the host raises `SEApprovalCredentialMissing`, and its action names `hscaffold credentials set`.\n  - The Git user fallback, using a real `git init` repository in `tmp_path` with `git config user.email`:\n    - on a host without `ACCOUNTS`, on a `Degradation`, and on an `SEGitHostError` from the host, ana's email gives `(ana, \"git config\")`, matched case-insensitively;\n    - an email of nobody raises `SEApprovalNotInTeam`, and so does no email at all. Set `GIT_CONFIG_GLOBAL` and `GIT_CONFIG_SYSTEM` to an empty file through `monkeypatch` so that the machine's own Git user cannot leak in.\n- Paths through `pathlib`, so that the tests pass on Windows, macOS and Linux (criterion 8).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.approval.approver.approver` (src/hscaffold/module/ticket/approval/approver/approver.py):\n- `class Approver`:\n  - `AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"`\n  - `GIT_CONFIG_ACCOUNT: ClassVar[str] = \"git config\"`\n  - `def __init__(self, root: Path, team: TeamConfig, adapter: GitHostAdapter, environment: Mapping[str, str], git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None`. When `git` is `None`, it uses a new `GitProcess()`.\n  - `def by_agent(self) -> bool`: `True` when `environment[AGENT_VARIABLE]` is set and not empty.\n  - `def refuse_agent(self) -> None`: raises `SEApprovalByAgent` when `by_agent()`, after an ERROR log.\n  - `async def find(self) -> Tuple[TeamPerson, str]`: returns the active person who approves, and the account they were found by.\n    1. `refuse_agent()` first, before any host or Git call.\n    2. When `GitHostCapability.ACCOUNTS` is in `adapter.CAPABILITIES`, it calls `adapter.current_account()` through `asyncio.to_thread`.\n       - `SECredentialError` or `SEGitHostUnauthorizedError` raises `SEApprovalCredentialMissing`, whose action names `hscaffold credentials set`. Catch them as `ReleaseFlow._check_access` does.\n       - Any other `SEGitHostError`, or a `Degradation`, goes on to step 3.\n       - A `GitAccount` of kind `GitAccountKind.PERSON` whose login is an active person's `git_account` (`team.person_of(login)`) gives `(person, account.login)`.\n       - Any other account raises `SEApprovalNotInTeam`.\n    3. The Git user, used on a host without `ACCOUNTS`, or one that is degraded or unreachable: `await git.call([\"config\", \"user.email\"], root)`, stripped. The active person whose `email` equals it case-insensitively gives `(person, \"git config\")`. No email, a Git failure (`SEGitError`) or no such person raises `SEApprovalNotInTeam`.\n  - It logs nothing typed and no email, login or token: only person ids. Messages name people by id.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)`, with `EXIT_CODE = ExitCode.FAILURE`, and its subclasses `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`. Each is built `(cause: str, action: str)` and exposes `.cause` and `.action`.\n\nNames used:\n- `TeamConfig` (`hscaffold.model.core.config.team.config`): `people`, `approvers`, `person(person_id)` and `person_of(login)`.\n- `TeamPerson` (`hscaffold.model.core.config.team.person.person`): `id`, `name`, `git_account`, `roles`, `email` and `active`.\n- `GitHostAdapter` (`hscaffold.extension.adapter.git.host`).\n- `GitAccount` (`hscaffold.model.extension.adapter.git.account.account`): `login` and `kind`.\n- `Degradation` (`hscaffold.model.extension.adapter.git.degradation.degradation`).\n- `GitAccountKind` and `GitHostCapability` (`hscaffold.model.extension.adapter.git.enums`).\n- `SEGitHostError` (`hscaffold.model.extension.adapter.git.exception`).\n- `GitProcess` (`hscaffold.core.git.process.process`), with `async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> str`.\n\nTest stand-in: reuse the existing `tests.module.lifecycle.identity.team_host.TeamHost` and do not change it. It is built as `TeamHost.holding(current=..., known=..., accounts=True)(git_config)`, where `current` is a `GitAccount`, a `Degradation` or an `SEGitHostError`, and it keeps the methods called in `.calls`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/ticket/approval/approver/test_approver.py` collects the file. The only collection error is the import of `hscaffold.module.ticket.approval.approver.approver` and of the errors package pinned below, not written yet, and it is reported.",
    "interface": "Module `hscaffold.module.ticket.approval.approver.approver` (src/hscaffold/module/ticket/approval/approver/approver.py):\n- `class Approver`:\n  - `AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"`\n  - `GIT_CONFIG_ACCOUNT: ClassVar[str] = \"git config\"`\n  - `def __init__(self, root: Path, team: TeamConfig, adapter: GitHostAdapter, environment: Mapping[str, str], git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None`. When `git` is `None`, it uses a new `GitProcess()`.\n  - `def by_agent(self) -> bool`: `True` when `environment[AGENT_VARIABLE]` is set and not empty.\n  - `def refuse_agent(self) -> None`: raises `SEApprovalByAgent` when `by_agent()`, after an ERROR log.\n  - `async def find(self) -> Tuple[TeamPerson, str]`: returns the active person who approves, and the account they were found by.\n    1. `refuse_agent()` first, before any host or Git call.\n    2. When `GitHostCapability.ACCOUNTS` is in `adapter.CAPABILITIES`, it calls `adapter.current_account()` through `asyncio.to_thread`.\n       - `SECredentialError` or `SEGitHostUnauthorizedError` raises `SEApprovalCredentialMissing`, whose action names `hscaffold credentials set`. Catch them as `ReleaseFlow._check_access` does.\n       - Any other `SEGitHostError`, or a `Degradation`, goes on to step 3.\n       - A `GitAccount` of kind `GitAccountKind.PERSON` whose login is an active person's `git_account` (`team.person_of(login)`) gives `(person, account.login)`.\n       - Any other account raises `SEApprovalNotInTeam`.\n    3. The Git user, used on a host without `ACCOUNTS`, or one that is degraded or unreachable: `await git.call([\"config\", \"user.email\"], root)`, stripped. The active person whose `email` equals it case-insensitively gives `(person, \"git config\")`. No email, a Git failure (`SEGitError`) or no such person raises `SEApprovalNotInTeam`.\n  - It logs nothing typed and no email, login or token: only person ids. Messages name people by id.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)`, with `EXIT_CODE = ExitCode.FAILURE`, and its subclasses `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`. Each is built `(cause: str, action: str)` and exposes `.cause` and `.action`.\n\nNames used:\n- `TeamConfig` (`hscaffold.model.core.config.team.config`): `people`, `approvers`, `person(person_id)` and `person_of(login)`.\n- `TeamPerson` (`hscaffold.model.core.config.team.person.person`): `id`, `name`, `git_account`, `roles`, `email` and `active`.\n- `GitHostAdapter` (`hscaffold.extension.adapter.git.host`).\n- `GitAccount` (`hscaffold.model.extension.adapter.git.account.account`): `login` and `kind`.\n- `Degradation` (`hscaffold.model.extension.adapter.git.degradation.degradation`).\n- `GitAccountKind` and `GitHostCapability` (`hscaffold.model.extension.adapter.git.enums`).\n- `SEGitHostError` (`hscaffold.model.extension.adapter.git.exception`).\n- `GitProcess` (`hscaffold.core.git.process.process`), with `async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> str`.\n\nTest stand-in: reuse the existing `tests.module.lifecycle.identity.team_host.TeamHost` and do not change it. It is built as `TeamHost.holding(current=..., known=..., accounts=True)(git_config)`, where `current` is a `GitAccount`, a `Degradation` or an `SEGitHostError`, and it keeps the methods called in `.calls`.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the approval guard: roles named for each kind, records and texts",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/approval/guard/conftest.py",
      "tests/module/ticket/approval/guard/helpers.py",
      "tests/module/ticket/approval/guard/test_approve.py",
      "tests/module/ticket/approval/guard/test_covering.py",
      "tests/module/ticket/approval/guard/test_text.py"
    ],
    "brief": "Write the tests of `ApprovalGuard` before it exists, on the interface pinned below. `ApprovalGuard` accepts an approval of a plan, a push or a release only from a person who holds a role `team.approvers` names for it, and records it.\n\nSpecifications:\n- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).\n- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md).\n- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md).\n- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md).\n- E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md) and E-F9-02 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md).\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).\n- D27 (docs/specs/06-decisions/product/d27-several-people-work-with-the-tool.md).\n\nSeveral classes test `guard.py`, so they share the folder `guard/`.\n- `conftest.py` holds the fixtures.\n- `helpers.py` builds a `HarnessConfig` whose team has ana (`lead`), ben (`developer`) and rita (`release-manager`), with approvers `plan: [lead]`, `push: [lead]` and `release: [release-manager]`. It also builds the same config without a team section. Load a `harness.yaml` with `HarnessConfigFile().load`, as the T6.08 tests do. It builds a console whose probe environment holds `HSCAFFOLD_AGENT` or not; see how `tests/module/ticket/push/approval/gate/helpers.py` sets it.\n- Inject the stand-in host `tests.module.lifecycle.identity.team_host.TeamHost` (existing, do not change it) as `adapter`, and run coroutines with `asyncio.run`.\n\nClasses:\n- `TestApprove` (`test_approve.py`):\n  - criterion 1: ben approving a plan raises `SEApprovalNotNamed`; its cause names `ben`, the kind and the role `lead`, its action names `ana (lead)`, and no `approvals.json` is written;\n  - criterion 2: ana approving gives a record with `person == \"ana\"`, `role == \"lead\"`, `account == \"ana-martin\"`, `at` in UTC within the test's time window, and the given hash. It is appended to `folder/approvals.json`;\n  - criterion 3: rita approves a release and ben is refused for it;\n  - criterion 5: a second approval adds a second record and the first is unchanged;\n  - criterion 7: `HSCAFFOLD_AGENT` raises `SEApprovalByAgent` before any host call, with or without a team;\n  - without a team: `approve` returns `None` and writes nothing;\n  - neither the refusal message nor the logs hold a token, an email or a login (caplog).\n- `TestCovering` (`test_covering.py`):\n  - a record of ana covers its own kind, subject and hash, and not another;\n  - a record of a person who has since left the team, or who no longer holds the role, covers nothing;\n  - an invalid `approvals.json` raises `SEApprovalUnreadable`;\n  - without a team, the result is `None`;\n  - `roles` and `holders`.\n- `TestText` (`test_text.py`): `event` gives `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`, `line` gives `plan approved by ana (lead)`, and `hash_of` gives `sha256:` + 64 hex digits, the same for the same text.\n\nThe tests must pass on Windows, macOS and Linux (criterion 8).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.approval.guard` (src/hscaffold/module/ticket/approval/guard.py):\n- `class ApprovalGuard`:\n  - `EVENT: ClassVar[str] = \"{kind} approved by {person} ({role}) at {at}\"` and `LINE: ClassVar[str] = \"{kind} approved by {person} ({role})\"`.\n  - `def __init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None`.\n    - `console` `None`: a new `TerminalConsole()`.\n    - `adapter` `None`: built on first need with `AdapterLookup().git_host(config, GitCaller.PERSON)`, the way `ReleaseFlow.release` builds its host.\n    - `git` `None`: a new `GitProcess()`.\n  - `def active(self) -> bool`: `True` when `config.team` is not `None`. Without a team section nothing changes from F5: no check and no record.\n  - `def refuse_agent(self) -> None`: raises `SEApprovalByAgent` when `HSCAFFOLD_AGENT` is set and not empty in `self.console.probe.environment`, with or without a team.\n  - `def roles(self, kind: ApprovalKind) -> List[str]`: the roles of `team.approvers` for the kind, in their order. `[]` without a team.\n  - `def holders(self, kind: ApprovalKind) -> Dict[str, List[str]]`: each role of `roles(kind)` mapped to the ids of the active people who hold it.\n  - `def covering(self, kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`: the last record of `ApprovalFile(folder)` with that kind, subject and hash whose person is an active person of the team who still holds the record's role, that role being in `roles(kind)`. Otherwise `None`, and always `None` without a team. Raises `SEApprovalUnreadable`.\n  - `def hash_of(self, text: str) -> str`: `\"sha256:\"` followed by the hexadecimal SHA-256 of the UTF-8 text.\n  - `def event(self, record: ApprovalRecord) -> str`: `EVENT` with the kind's value capitalised and `at` written `YYYY-MM-DDTHH:MM:SSZ`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`.\n  - `def line(self, record: ApprovalRecord) -> str`: `LINE` with the kind's value, for example `plan approved by ana (lead)`.\n  - `async def approve(self, kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`:\n    - Without a team, it calls `refuse_agent()`, writes nothing and returns `None`.\n    - Otherwise it calls `refuse_agent()`, then `person, account = await Approver(root, team, adapter, console.probe.environment, git).find()`.\n    - The role is the first of `roles(kind)` the person holds. If they hold none, it raises `SEApprovalNotNamed`:\n      - the cause names the person id and the kind, and lists `roles(kind)` (`ben holds none of the roles that approve a plan: lead.`);\n      - the action names, for each role, the ids of the active people who hold it (`Ask one of them: ana (lead).`);\n      - neither ever holds a token, an email or a login.\n    - Then it builds `ApprovalRecord(kind=kind, subject=subject, person=person.id, role=role, at=now in UTC to the second, account=account, subject_hash=subject_hash)`, appends it with `ApprovalFile(folder).append` and returns it.\n    - Raises `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nUsed:\n- `hscaffold.module.ticket.approval.approver.approver.Approver`:\n  - `__init__(self, root: Path, team: TeamConfig, adapter: GitHostAdapter, environment: Mapping[str, str], git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`;\n  - `refuse_agent(self) -> None`;\n  - `async find(self) -> Tuple[TeamPerson, str]`, which gives the active person and either the host login or `\"git config\"`.\n- `hscaffold.module.ticket.approval.file.file.ApprovalFile`:\n  - `FILE_NAME = \"approvals.json\"`;\n  - `__init__(self, folder: Path, logger: Optional[Logger] = None)`;\n  - `read() -> List[ApprovalRecord]`;\n  - `append(record) -> None`;\n  - `covering(kind, subject, subject_hash) -> List[ApprovalRecord]`.\n- `hscaffold.module.ticket.approval.exception`: `SEApprovalError(SEError)`, with `EXIT_CODE = ExitCode.FAILURE`, and its subclasses `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`. Each is built `(cause, action)` and exposes `.cause` and `.action`.\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind`: `PLAN = \"plan\"`, `PUSH = \"push\"`, `RELEASE = \"release\"`.\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`: fields `kind`, `subject`, `person`, `role`, `at` (UTC), `account`, and `subject_hash` with the alias `subject-hash`.\n- `HarnessConfig` (`hscaffold.model.core.config.harness.config.config`), whose `team: Optional[TeamConfig]` has `people`, `roles` and `approvers` (`plan`, `push`, `release`, and `by_kind()`).\n- `TerminalConsole` (`hscaffold.core.terminal.output.console.console`) and `GitProcess` (`hscaffold.core.git.process.process`).\n- Test stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`, built `TeamHost.holding(current=..., accounts=True)(git_config)`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/ticket/approval/guard` collects every file. The only collection errors are imports of the `hscaffold.module.ticket.approval` and `hscaffold.model.module.ticket.approval` modules pinned below, not written yet, and they are reported.",
    "interface": "Module `hscaffold.module.ticket.approval.guard` (src/hscaffold/module/ticket/approval/guard.py):\n- `class ApprovalGuard`:\n  - `EVENT: ClassVar[str] = \"{kind} approved by {person} ({role}) at {at}\"` and `LINE: ClassVar[str] = \"{kind} approved by {person} ({role})\"`.\n  - `def __init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None`.\n    - `console` `None`: a new `TerminalConsole()`.\n    - `adapter` `None`: built on first need with `AdapterLookup().git_host(config, GitCaller.PERSON)`, the way `ReleaseFlow.release` builds its host.\n    - `git` `None`: a new `GitProcess()`.\n  - `def active(self) -> bool`: `True` when `config.team` is not `None`. Without a team section nothing changes from F5: no check and no record.\n  - `def refuse_agent(self) -> None`: raises `SEApprovalByAgent` when `HSCAFFOLD_AGENT` is set and not empty in `self.console.probe.environment`, with or without a team.\n  - `def roles(self, kind: ApprovalKind) -> List[str]`: the roles of `team.approvers` for the kind, in their order. `[]` without a team.\n  - `def holders(self, kind: ApprovalKind) -> Dict[str, List[str]]`: each role of `roles(kind)` mapped to the ids of the active people who hold it.\n  - `def covering(self, kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`: the last record of `ApprovalFile(folder)` with that kind, subject and hash whose person is an active person of the team who still holds the record's role, that role being in `roles(kind)`. Otherwise `None`, and always `None` without a team. Raises `SEApprovalUnreadable`.\n  - `def hash_of(self, text: str) -> str`: `\"sha256:\"` followed by the hexadecimal SHA-256 of the UTF-8 text.\n  - `def event(self, record: ApprovalRecord) -> str`: `EVENT` with the kind's value capitalised and `at` written `YYYY-MM-DDTHH:MM:SSZ`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`.\n  - `def line(self, record: ApprovalRecord) -> str`: `LINE` with the kind's value, for example `plan approved by ana (lead)`.\n  - `async def approve(self, kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`:\n    - Without a team, it calls `refuse_agent()`, writes nothing and returns `None`.\n    - Otherwise it calls `refuse_agent()`, then `person, account = await Approver(root, team, adapter, console.probe.environment, git).find()`.\n    - The role is the first of `roles(kind)` the person holds. If they hold none, it raises `SEApprovalNotNamed`:\n      - the cause names the person id and the kind, and lists `roles(kind)` (`ben holds none of the roles that approve a plan: lead.`);\n      - the action names, for each role, the ids of the active people who hold it (`Ask one of them: ana (lead).`);\n      - neither ever holds a token, an email or a login.\n    - Then it builds `ApprovalRecord(kind=kind, subject=subject, person=person.id, role=role, at=now in UTC to the second, account=account, subject_hash=subject_hash)`, appends it with `ApprovalFile(folder).append` and returns it.\n    - Raises `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nUsed:\n- `hscaffold.module.ticket.approval.approver.approver.Approver`:\n  - `__init__(self, root: Path, team: TeamConfig, adapter: GitHostAdapter, environment: Mapping[str, str], git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`;\n  - `refuse_agent(self) -> None`;\n  - `async find(self) -> Tuple[TeamPerson, str]`, which gives the active person and either the host login or `\"git config\"`.\n- `hscaffold.module.ticket.approval.file.file.ApprovalFile`:\n  - `FILE_NAME = \"approvals.json\"`;\n  - `__init__(self, folder: Path, logger: Optional[Logger] = None)`;\n  - `read() -> List[ApprovalRecord]`;\n  - `append(record) -> None`;\n  - `covering(kind, subject, subject_hash) -> List[ApprovalRecord]`.\n- `hscaffold.module.ticket.approval.exception`: `SEApprovalError(SEError)`, with `EXIT_CODE = ExitCode.FAILURE`, and its subclasses `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`. Each is built `(cause, action)` and exposes `.cause` and `.action`.\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind`: `PLAN = \"plan\"`, `PUSH = \"push\"`, `RELEASE = \"release\"`.\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`: fields `kind`, `subject`, `person`, `role`, `at` (UTC), `account`, and `subject_hash` with the alias `subject-hash`.\n- `HarnessConfig` (`hscaffold.model.core.config.harness.config.config`), whose `team: Optional[TeamConfig]` has `people`, `roles` and `approvers` (`plan`, `push`, `release`, and `by_kind()`).\n- `TerminalConsole` (`hscaffold.core.terminal.output.console.console`) and `GitProcess` (`hscaffold.core.git.process.process`).\n- Test stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`, built `TeamHost.holding(current=..., accounts=True)(git_config)`.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the plan approval gate with named approvers",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/approval/test_gate.py",
      "tests/module/ticket/approval/plan/test_gate.py"
    ],
    "brief": "`PlanApprovalGate.check` becomes a coroutine. With a team, it checks a plan line written by hand against the people named for plans at the next run, and records the approval with its author. Write its tests on the interface pinned below.\n\nSpecifications:\n- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), alternative flow 1a and error flows 4a, 5a and 1d.\n- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).\n- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md).\n- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md).\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).\n\nWhat to write:\n1. Update `tests/module/ticket/plan/approval/test_gate.py`: every `gate.check(...)` becomes `asyncio.run(gate.check(...))`. Its projects have no team section, and their behaviour and assertions are unchanged.\n2. Write `tests/module/ticket/approval/plan/test_gate.py`, one `TestPlanGate` class. Use a project whose `harness.yaml` has a team (ana `lead`, ben `developer`, approvers `plan: [lead]`), and an approved, current `PLAN.md` written by `TicketPlanFile`. Inject `ApprovalGuard(root, config, console, adapter=TeamHost...)`, with the existing stand-in `tests.module.lifecycle.identity.team_host.TeamHost`. Cases:\n   - criterion 4: the line was written by ben (the host says ben's account). `check` raises `SEApprovalNotNamed`; `PROGRESS.md` gets no `Plan approved` event, no `approvals.json` is written, and the status line stays as written;\n   - criterion 2: ana's line is recorded. `approvals.json` holds kind `plan`, subject the ticket, person `ana`, role `lead` and `subject-hash` `sha256:` + `plan.digest()`, and `PROGRESS.md` holds `Plan approved by ana (lead) at <time> (graph <digest>)`;\n   - a second `check` adds nothing;\n   - an existing covering record, as `ticket approve` writes, passes without any host call (`TeamHost.calls` is empty) and its event is written;\n   - criterion 7: `HSCAFFOLD_AGENT` with no covering record raises `SEApprovalByAgent`;\n   - criterion 6: a plan changed after its view still raises `SETicketPlanStale`;\n   - without a team section, the event is `Plan approved (graph <digest>)` as before.\n\nRun coroutines with `asyncio.run`, and use `pathlib`, so that the tests pass on Windows, macOS and Linux (criterion 8).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.approval.gate`:\n- `class PlanApprovalGate(TicketFlow)`. Its constants are unchanged: `APPROVED_EVENT = \"Plan approved\"`, `DIGEST_MARK = \" (graph \"`, `VOID_EVENT`.\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.\n  - `async def check(self, ticket_id: str) -> None`. It was synchronous and is now a coroutine.\n    - Unchanged: an invalid ID, `harness.yaml`, a missing plan (`SETicketPlanMissing`), a plan not approved (`SETicketPlanNotApproved`), a plan changed after its view or approval (void, then `SETicketPlanStale`), and the return when the latest gate event approves the current digest.\n    - New, before the approval event is written: `guard = self.guard` or `ApprovalGuard(self.root, config, self.console)`, with `config = self.harness()`.\n    - When `guard.active()`:\n      - `subject_hash = \"sha256:\" + plan.digest()`;\n      - `record = guard.covering(ApprovalKind.PLAN, ticket_id, subject_hash, folder)`, or else `await guard.approve(ApprovalKind.PLAN, ticket_id, subject_hash, folder)`;\n      - the event is `f\"{guard.event(record)}{DIGEST_MARK}{digest})\"`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z (graph 9f2c...)`;\n      - an `SEApprovalError` propagates: no event is written and the status line of `PLAN.md` is left as the person wrote it.\n    - Without a team, the event is `f\"{APPROVED_EVENT}{DIGEST_MARK}{digest})\"`, as before.\n    - It also raises `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModule `hscaffold.module.ticket.run.gate.gate`: `TicketRunGate.check` awaits `PlanApprovalGate(self.root, self.console).check(identifier)`. Nothing else changes.\n\nModule `hscaffold.module.ticket.approval.guard`:\n- `class ApprovalGuard`:\n  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.\n  - `active() -> bool`: `True` when `config.team` is set.\n  - `refuse_agent() -> None`: raises `SEApprovalByAgent` when `HSCAFFOLD_AGENT` is set and not empty.\n  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.\n  - `covering(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`: the last valid record of a person who still holds a named role.\n  - `hash_of(text: str) -> str`.\n  - `event(record) -> str`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`.\n  - `line(record) -> str`, for example `plan approved by ana (lead)`.\n  - `async approve(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person through the host account or the Git user, raises `SEApprovalNotNamed` (whose cause lists the roles, and whose action lists the holders by id) when the person holds no named role, and appends the record to `folder/approvals.json`.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModels:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.\n\nFile: `docs/tickets/<ID>/approvals.json`, a JSON list.\n\nTest stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`, built `TeamHost.holding(current=GitAccount(...), accounts=True)(git_config)`, with its `.calls`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/ticket/plan/approval/test_gate.py tests/module/ticket/approval/plan/test_gate.py` collects both files. The only collection errors are imports of the `hscaffold.module.ticket.approval` and `hscaffold.model.module.ticket.approval` modules pinned below, not written yet, and they are reported.",
    "interface": "Module `hscaffold.module.ticket.plan.approval.gate`:\n- `class PlanApprovalGate(TicketFlow)`. Its constants are unchanged: `APPROVED_EVENT = \"Plan approved\"`, `DIGEST_MARK = \" (graph \"`, `VOID_EVENT`.\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.\n  - `async def check(self, ticket_id: str) -> None`. It was synchronous and is now a coroutine.\n    - Unchanged: an invalid ID, `harness.yaml`, a missing plan (`SETicketPlanMissing`), a plan not approved (`SETicketPlanNotApproved`), a plan changed after its view or approval (void, then `SETicketPlanStale`), and the return when the latest gate event approves the current digest.\n    - New, before the approval event is written: `guard = self.guard` or `ApprovalGuard(self.root, config, self.console)`, with `config = self.harness()`.\n    - When `guard.active()`:\n      - `subject_hash = \"sha256:\" + plan.digest()`;\n      - `record = guard.covering(ApprovalKind.PLAN, ticket_id, subject_hash, folder)`, or else `await guard.approve(ApprovalKind.PLAN, ticket_id, subject_hash, folder)`;\n      - the event is `f\"{guard.event(record)}{DIGEST_MARK}{digest})\"`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z (graph 9f2c...)`;\n      - an `SEApprovalError` propagates: no event is written and the status line of `PLAN.md` is left as the person wrote it.\n    - Without a team, the event is `f\"{APPROVED_EVENT}{DIGEST_MARK}{digest})\"`, as before.\n    - It also raises `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModule `hscaffold.module.ticket.run.gate.gate`: `TicketRunGate.check` awaits `PlanApprovalGate(self.root, self.console).check(identifier)`. Nothing else changes.\n\nModule `hscaffold.module.ticket.approval.guard`:\n- `class ApprovalGuard`:\n  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.\n  - `active() -> bool`: `True` when `config.team` is set.\n  - `refuse_agent() -> None`: raises `SEApprovalByAgent` when `HSCAFFOLD_AGENT` is set and not empty.\n  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.\n  - `covering(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`: the last valid record of a person who still holds a named role.\n  - `hash_of(text: str) -> str`.\n  - `event(record) -> str`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`.\n  - `line(record) -> str`, for example `plan approved by ana (lead)`.\n  - `async approve(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person through the host account or the Git user, raises `SEApprovalNotNamed` (whose cause lists the roles, and whose action lists the holders by id) when the person holds no named role, and appends the record to `folder/approvals.json`.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModels:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.\n\nFile: `docs/tickets/<ID>/approvals.json`, a JSON list.\n\nTest stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`, built `TeamHost.holding(current=GitAccount(...), accounts=True)(git_config)`, with its `.calls`.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of hscaffold ticket approve with named approvers",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/approval/group/test_approval.py",
      "tests/module/ticket/group/approval/test_approval.py"
    ],
    "brief": "`TicketGroupApproval.approve`, the flow of `hscaffold ticket approve <refs>`, now refuses an agent first. Once the person answers yes, for each plan it writes the approval record before the status line, adds the event with the person to `PROGRESS.md`, and prints `<ID>: plan approved by ana (lead)`. A person without a named role is refused and the roles are listed. Write its tests on the interface pinned below.\n\nSpecifications:\n- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md): main flow, alternative 1b, and error flows 4a, 5a, 6a and 1d.\n- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).\n- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md).\n- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md).\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).\n\nWhat to write:\n1. `tests/module/ticket/approval/group/test_approval.py`, one `TestGroupApproval` class. Base it on how the existing `tests/module/ticket/group/approval/test_approval.py` builds tickets, plans and the person's answer. Use a team in `harness.yaml` (ana `lead`, ben `developer`, approvers `plan: [lead]`), and inject `ApprovalGuard(root, config, console, adapter=...)` with the existing stand-in `tests.module.lifecycle.identity.team_host.TeamHost`. Cases:\n   - criterion 1: ben answers yes. The exit code is `FAILURE`; `refused` names the ticket with a cause that lists `lead`; the REFUSED line lists the role and `ana (lead)`; the plan line still awaits approval; no `approvals.json`; no event;\n   - criterion 2: ana answers yes. The plan line is approved; the record is ana, `lead`, the time, and `sha256:` + `plan.digest()`; `PROGRESS.md` holds `Plan approved by ana (lead) at <time> (graph <digest>)`; the DONE line is `<ID>: plan approved by ana (lead)`;\n   - criterion 5: approve, void the line with `TicketPlanFile.void()`, approve again. There are two records and the first is unchanged;\n   - criterion 6: a plan changed after its view is refused and nothing is recorded;\n   - criterion 7: `HSCAFFOLD_AGENT` set raises `SEApprovalByAgent` before any question is asked or file written;\n   - a record that cannot be written leaves the line unchanged (error flow 6a).\n2. Adapt the existing `tests/module/ticket/group/approval/test_approval.py` only if its projects lack what `approve` now reads (`harness.yaml` with the tickets module on). Its projects have no team, and their assertions stay as they are.\n\nRun coroutines with `asyncio.run`, and use `pathlib` (criterion 8: Windows, macOS and Linux).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.group.approval.approval`:\n- `class TicketGroupApproval(TicketFlow)`. Its constants and attributes are unchanged: `QUESTION`, `YES`, `approved`, `refused`, `kept`, `left_out`.\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, group: Optional[TicketGroup] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.\n  - `def problem(self, ticket_id: str) -> Optional[str]`: unchanged.\n  - `async def approve(self, refs: Sequence[str]) -> ExitCode`:\n    - `guard = self.guard` or `ApprovalGuard(self.root, self.harness(), self.console)`.\n    - It calls `guard.refuse_agent()` first, so `SEApprovalByAgent` propagates before anything is resolved, asked or written.\n    - Resolving, keeping, checking and asking are unchanged.\n    - After the person's yes, for each waiting ticket:\n      - `plan = TicketPlanFile(folder, console=self.console)` and `digest = plan.digest()`;\n      - `record = await guard.approve(ApprovalKind.PLAN, ticket_id, \"sha256:\" + digest, folder)`;\n      - on an `SEApprovalError`, `refused[ticket_id] = error.cause`, a REFUSED line `f\"{ticket_id}: {error.cause} {error.action}\"` is printed, and the plan line is left unwritten, with no event;\n      - otherwise it calls `plan.approve()`. With a record, it also calls `TicketProgressFile(folder).add_event(f\"{guard.event(record)}{PlanApprovalGate.DIGEST_MARK}{digest})\")` and prints the DONE line `f\"{ticket_id}: {guard.line(record)}\"`. Without one (no team), the DONE line is `f\"{ticket_id}: plan approved\"`, as before.\n    - It returns `ExitCode.FAILURE` when any ticket is refused, and `ExitCode.SUCCESS` otherwise.\n\nModule `hscaffold.module.ticket.approval.guard`:\n- `class ApprovalGuard`:\n  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.\n  - `active() -> bool`.\n  - `refuse_agent() -> None`: raises `SEApprovalByAgent` when `HSCAFFOLD_AGENT` is set and not empty in `console.probe.environment`.\n  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.\n  - `covering(kind, subject, subject_hash, folder) -> Optional[ApprovalRecord]`.\n  - `hash_of(text) -> str`.\n  - `event(record) -> str`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`.\n  - `line(record) -> str`, for example `plan approved by ana (lead)`.\n  - `async approve(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person through the host account or the Git user, raises `SEApprovalNotNamed` (whose cause names the person and lists the named roles, and whose action lists each role's holders by id, for example `Ask one of them: ana (lead).`) and appends the record to `folder/approvals.json`.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`, each with `.cause` and `.action`.\n\nModels:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.\n\nUsed and unchanged: `PlanApprovalGate.DIGEST_MARK = \" (graph \"` (`hscaffold.module.ticket.plan.approval.gate`), `TicketPlanFile` (`approve()`, `void()`, `digest()`, `approved()`) and `TicketProgressFile` (`add_event`, `events`).\n\nTest stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/ticket/approval/group/test_approval.py tests/module/ticket/group/approval/test_approval.py` collects both files. The only collection errors are imports of the `hscaffold.module.ticket.approval` and `hscaffold.model.module.ticket.approval` modules pinned below, not written yet, and they are reported.",
    "interface": "Module `hscaffold.module.ticket.group.approval.approval`:\n- `class TicketGroupApproval(TicketFlow)`. Its constants and attributes are unchanged: `QUESTION`, `YES`, `approved`, `refused`, `kept`, `left_out`.\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, group: Optional[TicketGroup] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.\n  - `def problem(self, ticket_id: str) -> Optional[str]`: unchanged.\n  - `async def approve(self, refs: Sequence[str]) -> ExitCode`:\n    - `guard = self.guard` or `ApprovalGuard(self.root, self.harness(), self.console)`.\n    - It calls `guard.refuse_agent()` first, so `SEApprovalByAgent` propagates before anything is resolved, asked or written.\n    - Resolving, keeping, checking and asking are unchanged.\n    - After the person's yes, for each waiting ticket:\n      - `plan = TicketPlanFile(folder, console=self.console)` and `digest = plan.digest()`;\n      - `record = await guard.approve(ApprovalKind.PLAN, ticket_id, \"sha256:\" + digest, folder)`;\n      - on an `SEApprovalError`, `refused[ticket_id] = error.cause`, a REFUSED line `f\"{ticket_id}: {error.cause} {error.action}\"` is printed, and the plan line is left unwritten, with no event;\n      - otherwise it calls `plan.approve()`. With a record, it also calls `TicketProgressFile(folder).add_event(f\"{guard.event(record)}{PlanApprovalGate.DIGEST_MARK}{digest})\")` and prints the DONE line `f\"{ticket_id}: {guard.line(record)}\"`. Without one (no team), the DONE line is `f\"{ticket_id}: plan approved\"`, as before.\n    - It returns `ExitCode.FAILURE` when any ticket is refused, and `ExitCode.SUCCESS` otherwise.\n\nModule `hscaffold.module.ticket.approval.guard`:\n- `class ApprovalGuard`:\n  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.\n  - `active() -> bool`.\n  - `refuse_agent() -> None`: raises `SEApprovalByAgent` when `HSCAFFOLD_AGENT` is set and not empty in `console.probe.environment`.\n  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.\n  - `covering(kind, subject, subject_hash, folder) -> Optional[ApprovalRecord]`.\n  - `hash_of(text) -> str`.\n  - `event(record) -> str`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`.\n  - `line(record) -> str`, for example `plan approved by ana (lead)`.\n  - `async approve(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person through the host account or the Git user, raises `SEApprovalNotNamed` (whose cause names the person and lists the named roles, and whose action lists each role's holders by id, for example `Ask one of them: ana (lead).`) and appends the record to `folder/approvals.json`.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`, each with `.cause` and `.action`.\n\nModels:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.\n\nUsed and unchanged: `PlanApprovalGate.DIGEST_MARK = \" (graph \"` (`hscaffold.module.ticket.plan.approval.gate`), `TicketPlanFile` (`approve()`, `void()`, `digest()`, `approved()`) and `TicketProgressFile` (`add_event`, `events`).\n\nTest stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the push approval gate with named approvers",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/push/approval/gate/test_check.py",
      "tests/module/ticket/push/approval/gate/helpers.py",
      "tests/module/ticket/approval/push/test_gate.py"
    ],
    "brief": "`PushApprovalGate.check` becomes a coroutine. With a team, a push line approved by hand is accepted only from a person named in `team.approvers.push`, and is recorded with that person. Write its tests on the interface pinned below.\n\nSpecifications:\n- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), alternative 1a.\n- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).\n- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md).\n- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md).\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).\n\nWhat to write:\n1. Update `tests/module/ticket/push/approval/gate/test_check.py` and its `helpers.py`: every `gate.check(...)` becomes `asyncio.run(gate.check(...))`. Add to the helper project whatever `check` now reads on its approved and complete branch (`harness.yaml` with the tickets module on, no team). The assertions stay as they are.\n2. Write `tests/module/ticket/approval/push/test_gate.py`, one `TestPushGate` class. Use a team (ana `lead`, ben `developer`, approvers `push: [lead]`), a complete ticket whose push line was approved by hand, and inject `ApprovalGuard(..., adapter=TeamHost...)` with the existing stand-in `tests.module.lifecycle.identity.team_host.TeamHost`. Cases:\n   - criterion 4: ben's line raises `SEApprovalNotNamed`; there is no `Push approved` event, no record, and the push line is left as written;\n   - criterion 2: ana's line returns `True`; it writes a `push` record with `sha256:` + `plan.digest()` and the event `Push approved by ana (lead) at <time>`;\n   - a second `check` asks the host nothing and adds nothing;\n   - an existing covering push record passes with no host call;\n   - an agent-written line still raises `SETicketPushRefused`;\n   - an incomplete ticket still returns `False`, as before.\n\nRun coroutines with `asyncio.run`, and use `pathlib` (criterion 8: Windows, macOS and Linux).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.push.approval.gate`:\n- `class PushApprovalGate(TicketFlow)`. Its constants are unchanged: `AGENT_VARIABLE`, `EVENT_PREFIX = \"Push \"`, `AWAITING_EVENT`, `APPROVED_EVENT = \"Push approved\"`, `EARLY_EVENT`, `REFUSED_EVENT`, `NEXT_STEP`.\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.\n  - `async def check(self, ticket_id: str, complete: bool) -> bool`. It was synchronous and is now a coroutine.\n    - Unchanged up to the branch where the line is approved, not written by an agent, and every task is complete: no push line gives `False`; awaiting and incomplete gives `False`; awaiting and complete raises `SETicketPushAwaiting`; written by an agent raises `SETicketPushRefused`; approved early is voided and gives `False`.\n    - On that branch, when the last push event already starts with `APPROVED_EVENT`, it returns `True` without asking anything.\n    - Otherwise `guard = self.guard` or `ApprovalGuard(self.root, self.harness(), self.console)`.\n    - When `guard.active()`:\n      - `subject_hash = \"sha256:\" + plan.digest()`;\n      - `record = guard.covering(ApprovalKind.PUSH, ticket_id, subject_hash, folder)`, or else `await guard.approve(ApprovalKind.PUSH, ticket_id, subject_hash, folder)`;\n      - the event added is `guard.event(record)`, for example `Push approved by ana (lead) at 2026-12-03T10:42:00Z`;\n      - an `SEApprovalError` propagates, and no event is added and the push line is left as written.\n    - Without a team, the event added is `APPROVED_EVENT`, as before.\n    - It returns `True`.\n  - `def await_review(self, ticket_id: str) -> None`: unchanged.\n\nModule `hscaffold.module.ticket.run.run`: `TicketRun.initialize` awaits `PushApprovalGate(self.root, self.console).check(...)`. Nothing else changes.\n\nModule `hscaffold.module.ticket.approval.guard`:\n- `class ApprovalGuard`:\n  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.\n  - `active() -> bool`.\n  - `refuse_agent() -> None`.\n  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.\n  - `covering(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`.\n  - `hash_of(text) -> str`.\n  - `event(record) -> str`, for example `Push approved by ana (lead) at 2026-12-03T10:42:00Z`.\n  - `line(record) -> str`.\n  - `async approve(kind, subject, subject_hash, folder) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person, raises `SEApprovalNotNamed` (whose cause lists the named roles and whose action lists their holders) and appends the record to `folder/approvals.json`.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModels:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.\n\nTest stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/ticket/push/approval/gate/test_check.py tests/module/ticket/approval/push/test_gate.py` collects both files. The only collection errors are imports of the `hscaffold.module.ticket.approval` and `hscaffold.model.module.ticket.approval` modules pinned below, not written yet, and they are reported.",
    "interface": "Module `hscaffold.module.ticket.push.approval.gate`:\n- `class PushApprovalGate(TicketFlow)`. Its constants are unchanged: `AGENT_VARIABLE`, `EVENT_PREFIX = \"Push \"`, `AWAITING_EVENT`, `APPROVED_EVENT = \"Push approved\"`, `EARLY_EVENT`, `REFUSED_EVENT`, `NEXT_STEP`.\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.\n  - `async def check(self, ticket_id: str, complete: bool) -> bool`. It was synchronous and is now a coroutine.\n    - Unchanged up to the branch where the line is approved, not written by an agent, and every task is complete: no push line gives `False`; awaiting and incomplete gives `False`; awaiting and complete raises `SETicketPushAwaiting`; written by an agent raises `SETicketPushRefused`; approved early is voided and gives `False`.\n    - On that branch, when the last push event already starts with `APPROVED_EVENT`, it returns `True` without asking anything.\n    - Otherwise `guard = self.guard` or `ApprovalGuard(self.root, self.harness(), self.console)`.\n    - When `guard.active()`:\n      - `subject_hash = \"sha256:\" + plan.digest()`;\n      - `record = guard.covering(ApprovalKind.PUSH, ticket_id, subject_hash, folder)`, or else `await guard.approve(ApprovalKind.PUSH, ticket_id, subject_hash, folder)`;\n      - the event added is `guard.event(record)`, for example `Push approved by ana (lead) at 2026-12-03T10:42:00Z`;\n      - an `SEApprovalError` propagates, and no event is added and the push line is left as written.\n    - Without a team, the event added is `APPROVED_EVENT`, as before.\n    - It returns `True`.\n  - `def await_review(self, ticket_id: str) -> None`: unchanged.\n\nModule `hscaffold.module.ticket.run.run`: `TicketRun.initialize` awaits `PushApprovalGate(self.root, self.console).check(...)`. Nothing else changes.\n\nModule `hscaffold.module.ticket.approval.guard`:\n- `class ApprovalGuard`:\n  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.\n  - `active() -> bool`.\n  - `refuse_agent() -> None`.\n  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.\n  - `covering(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`.\n  - `hash_of(text) -> str`.\n  - `event(record) -> str`, for example `Push approved by ana (lead) at 2026-12-03T10:42:00Z`.\n  - `line(record) -> str`.\n  - `async approve(kind, subject, subject_hash, folder) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person, raises `SEApprovalNotNamed` (whose cause lists the named roles and whose action lists their holders) and appends the record to `folder/approvals.json`.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModels:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.\n\nTest stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the release asking the people named for releases",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/release/release/test_approval.py",
      "tests/module/board/release/release/conftest.py",
      "tests/module/board/release/release/stand_in_host.py"
    ],
    "brief": "`ReleaseFlow.release` now asks the approval of a person named in `team.approvers.release` before any suite runs or any workflow starts. It records the approval in the release notes folder and prints `release approved by rita (release-manager)`. Write its tests on the interface pinned below.\n\nSpecifications:\n- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), alternative flow 1c.\n- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md): only a `release-manager` approves.\n- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md): a release's approvals are in the release notes folder.\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).\n\nWhat to write: `tests/module/board/release/release/test_approval.py`, one `TestReleaseApproval` class, built on the existing fixtures of this folder.\n- If a fixture must gain a team in `harness.yaml`, add a new fixture to `conftest.py`, so that the existing tests (`test_host.py`, `test_plain.py`, `test_refusal.py`) are unchanged.\n- If needed, extend `stand_in_host.py` (`current_account`) with an optional account, keeping its current default.\n- The team: rita (`release-manager`), ben (`developer`), approvers `release: [release-manager]`.\n- Cases:\n  - criterion 3, local release: rita's approval writes `docs/releases/v<version>/approvals.json` with kind `release`, subject the version and the `sha256:` hash of the development branch's head commit, and prints `release approved by rita (release-manager)`;\n  - criterion 3, refusal: ben raises `SEApprovalNotNamed`; no suite runs, no release document is written, no workflow is started on the stand-in host, and no record is written;\n  - host release: a declined confirmation records nothing;\n  - a dry run asks nothing and writes nothing;\n  - without a team section, nothing changes.\n\nRun coroutines with `asyncio.run`, and use `pathlib` (criterion 8: Windows, macOS and Linux).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.board.release.release`:\n- `class ReleaseFlow(BoardFlow)`. Its constants are unchanged.\n  - `def __init__(self, root: Path, version: Optional[str] = None, dry_run: bool = False, local: bool = False, host: Optional[GitHostAdapter] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.\n  - `async def release(self) -> int`:\n    - The order is unchanged: configuration, then the agent refusal (`SEReleaseReserved`), the host, the version and the plan line. A dry run returns before any approval.\n    - Then the approval: `guard = self.guard` or `ApprovalGuard(self.root, config, self.console, adapter)`.\n    - It calls `record = await guard.approve(ApprovalKind.RELEASE, version, guard.hash_of(head), self.root / \"docs\" / \"releases\" / f\"v{version}\")`, where `head` is `await ReleaseHistory(self.root).head(config.git.development_branch)` and the folder is `ReleaseDocuments.NOTES_FOLDER` plus `v<version>`.\n    - The call comes before the suites on the local path. On the host path it comes after the person's confirmation and before the workflow is started, so a declined confirmation records nothing.\n    - With a record, it prints a DONE line `guard.line(record)`, for example `release approved by rita (release-manager)`.\n    - An `SEApprovalError` propagates: no suite runs, no document is written and no workflow is started.\n    - Without a team, nothing changes.\n    - It also raises `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModule `hscaffold.module.ticket.approval.guard`:\n- `class ApprovalGuard`:\n  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.\n  - `active() -> bool`.\n  - `refuse_agent() -> None`.\n  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.\n  - `covering(kind, subject, subject_hash, folder) -> Optional[ApprovalRecord]`.\n  - `hash_of(text: str) -> str`: `\"sha256:\"` and the hexadecimal SHA-256 of the UTF-8 text.\n  - `event(record) -> str`.\n  - `line(record) -> str`, for example `release approved by rita (release-manager)`.\n  - `async approve(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person through the host account or the Git user, raises `SEApprovalNotNamed` (whose cause lists the named roles and whose action lists their holders by id) and appends the record to `folder/approvals.json`.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModels:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/module/board/release/release` collects every file. The only collection errors are imports of the `hscaffold.module.ticket.approval` and `hscaffold.model.module.ticket.approval` modules pinned below, not written yet, and they are reported.",
    "interface": "Module `hscaffold.module.board.release.release`:\n- `class ReleaseFlow(BoardFlow)`. Its constants are unchanged.\n  - `def __init__(self, root: Path, version: Optional[str] = None, dry_run: bool = False, local: bool = False, host: Optional[GitHostAdapter] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.\n  - `async def release(self) -> int`:\n    - The order is unchanged: configuration, then the agent refusal (`SEReleaseReserved`), the host, the version and the plan line. A dry run returns before any approval.\n    - Then the approval: `guard = self.guard` or `ApprovalGuard(self.root, config, self.console, adapter)`.\n    - It calls `record = await guard.approve(ApprovalKind.RELEASE, version, guard.hash_of(head), self.root / \"docs\" / \"releases\" / f\"v{version}\")`, where `head` is `await ReleaseHistory(self.root).head(config.git.development_branch)` and the folder is `ReleaseDocuments.NOTES_FOLDER` plus `v<version>`.\n    - The call comes before the suites on the local path. On the host path it comes after the person's confirmation and before the workflow is started, so a declined confirmation records nothing.\n    - With a record, it prints a DONE line `guard.line(record)`, for example `release approved by rita (release-manager)`.\n    - An `SEApprovalError` propagates: no suite runs, no document is written and no workflow is started.\n    - Without a team, nothing changes.\n    - It also raises `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModule `hscaffold.module.ticket.approval.guard`:\n- `class ApprovalGuard`:\n  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.\n  - `active() -> bool`.\n  - `refuse_agent() -> None`.\n  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.\n  - `covering(kind, subject, subject_hash, folder) -> Optional[ApprovalRecord]`.\n  - `hash_of(text: str) -> str`: `\"sha256:\"` and the hexadecimal SHA-256 of the UTF-8 text.\n  - `event(record) -> str`.\n  - `line(record) -> str`, for example `release approved by rita (release-manager)`.\n  - `async approve(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person through the host account or the Git user, raises `SEApprovalNotNamed` (whose cause lists the named roles and whose action lists their holders by id) and appends the record to `folder/approvals.json`.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModels:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Approval record model and ApprovalKind enum",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/approval/__init__.py",
      "src/hscaffold/model/module/ticket/approval/enums.py",
      "src/hscaffold/model/module/ticket/approval/record/__init__.py",
      "src/hscaffold/model/module/ticket/approval/record/record.py",
      "src/hscaffold/model/module/ticket/approval/record/exception/__init__.py",
      "src/hscaffold/model/module/ticket/approval/record/exception/approval_record_exceptions.py"
    ],
    "brief": "Write the approval record model of E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md) and its kind enum, exactly as pinned below, so that the tests of K01 pass. The record is never rewritten, as BR-F9-03 says (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md). The kinds are those of BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).\n\nFollow the Pydantic, Exceptions and File shape sections of AGENT.md, and D37 (models import only `hscaffold.model` and `hscaffold.core.exception`, never log, no `@classmethod`). Model it on `hscaffold.model.module.ticket.review.finding.finding.ReviewFinding` and its exceptions:\n- every field has `Field(description=...)` and a `validate_<field>` validator in `mode=\"before\"` that raises the field's own exception;\n- `bool` is rejected where it does not belong;\n- strings are stripped;\n- the `at` serialiser writes `YYYY-MM-DDTHH:MM:SSZ`;\n- the `enums.py` holds `@unique` and lists its members under `Attributes:`;\n- the exceptions `__init__.py` re-exports in a sorted `__all__`.\n\nThe layout is in docs/specs/03-technical/repository-layout.md.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.module.ticket.approval.enums` (src/hscaffold/model/module/ticket/approval/enums.py):\n- `@unique class ApprovalKind(StrEnum)`: `PLAN = \"plan\"`, `PUSH = \"push\"`, `RELEASE = \"release\"`.\n\nModule `hscaffold.model.module.ticket.approval.record.record` (src/hscaffold/model/module/ticket/approval/record/record.py):\n- `class ApprovalRecord(BaseModel)`, `model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, populate_by_name=True)`.\n  - `HASH_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"`\n  - `kind: ApprovalKind`: a member or its value. Anything else, `None` included, raises `SEApprovalRecordInvalidKind`.\n  - `subject: str`: a stripped, non-empty string (the ticket ID or the release version). Otherwise `SEApprovalRecordInvalidSubject`.\n  - `person: str`: a stripped, non-empty person id. Otherwise `SEApprovalRecordInvalidPerson`.\n  - `role: str`: a stripped, non-empty role name. Otherwise `SEApprovalRecordInvalidRole`.\n  - `at: datetime`: an aware `datetime`, or an ISO 8601 text with a zone (`Z` accepted). It is normalised to UTC with microseconds set to 0. A naive time, a `bool`, `None` or any other value raises `SEApprovalRecordInvalidAt`.\n  - `account: str`: a stripped, non-empty string, either the host login or `\"git config\"`. Otherwise `SEApprovalRecordInvalidAccount`.\n  - `subject_hash: str = Field(alias=\"subject-hash\")`: stripped, and must match `HASH_PATTERN`. Otherwise `SEApprovalRecordInvalidSubjectHash`.\n  - Every field is required and none has a default. A missing key raises `pydantic.ValidationError`, and so does an unknown key.\n  - `record.model_dump(mode=\"json\", by_alias=True)` gives exactly the keys `kind`, `subject`, `person`, `role`, `at`, `account` and `subject-hash`, with `at` written `YYYY-MM-DDTHH:MM:SSZ`. `ApprovalRecord.model_validate(that dict) == record`.\n\nModule `hscaffold.model.module.ticket.approval.record.exception`: its `__init__.py` re-exports, in a sorted `__all__`, the classes of `approval_record_exceptions.py`:\n- `SEInvalidApprovalRecordException(SEInvalidModelException)` comes first. It is the base, and `SEInvalidModelException` comes from `hscaffold.core.exception`.\n- Then, each a subclass of the base: `SEApprovalRecordInvalidAccount`, `SEApprovalRecordInvalidAt`, `SEApprovalRecordInvalidKind`, `SEApprovalRecordInvalidPerson`, `SEApprovalRecordInvalidRole`, `SEApprovalRecordInvalidSubject`, `SEApprovalRecordInvalidSubjectHash`.",
    "done_when": "`uv run pytest tests/model/module/ticket/approval -n 2` passes, and so do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/model/module/ticket/approval` and `uv run mypy src/hscaffold/model/module/ticket/approval`.",
    "interface": "Module `hscaffold.model.module.ticket.approval.enums` (src/hscaffold/model/module/ticket/approval/enums.py):\n- `@unique class ApprovalKind(StrEnum)`: `PLAN = \"plan\"`, `PUSH = \"push\"`, `RELEASE = \"release\"`.\n\nModule `hscaffold.model.module.ticket.approval.record.record` (src/hscaffold/model/module/ticket/approval/record/record.py):\n- `class ApprovalRecord(BaseModel)`, `model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, populate_by_name=True)`.\n  - `HASH_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"`\n  - `kind: ApprovalKind`: a member or its value. Anything else, `None` included, raises `SEApprovalRecordInvalidKind`.\n  - `subject: str`: a stripped, non-empty string (the ticket ID or the release version). Otherwise `SEApprovalRecordInvalidSubject`.\n  - `person: str`: a stripped, non-empty person id. Otherwise `SEApprovalRecordInvalidPerson`.\n  - `role: str`: a stripped, non-empty role name. Otherwise `SEApprovalRecordInvalidRole`.\n  - `at: datetime`: an aware `datetime`, or an ISO 8601 text with a zone (`Z` accepted). It is normalised to UTC with microseconds set to 0. A naive time, a `bool`, `None` or any other value raises `SEApprovalRecordInvalidAt`.\n  - `account: str`: a stripped, non-empty string, either the host login or `\"git config\"`. Otherwise `SEApprovalRecordInvalidAccount`.\n  - `subject_hash: str = Field(alias=\"subject-hash\")`: stripped, and must match `HASH_PATTERN`. Otherwise `SEApprovalRecordInvalidSubjectHash`.\n  - Every field is required and none has a default. A missing key raises `pydantic.ValidationError`, and so does an unknown key.\n  - `record.model_dump(mode=\"json\", by_alias=True)` gives exactly the keys `kind`, `subject`, `person`, `role`, `at`, `account` and `subject-hash`, with `at` written `YYYY-MM-DDTHH:MM:SSZ`. `ApprovalRecord.model_validate(that dict) == record`.\n\nModule `hscaffold.model.module.ticket.approval.record.exception`: its `__init__.py` re-exports, in a sorted `__all__`, the classes of `approval_record_exceptions.py`:\n- `SEInvalidApprovalRecordException(SEInvalidModelException)` comes first. It is the base, and `SEInvalidModelException` comes from `hscaffold.core.exception`.\n- Then, each a subclass of the base: `SEApprovalRecordInvalidAccount`, `SEApprovalRecordInvalidAt`, `SEApprovalRecordInvalidKind`, `SEApprovalRecordInvalidPerson`, `SEApprovalRecordInvalidRole`, `SEApprovalRecordInvalidSubject`, `SEApprovalRecordInvalidSubjectHash`.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Approval errors and the append-only approvals.json file",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/ticket/approval/__init__.py",
      "src/hscaffold/module/ticket/approval/exception/__init__.py",
      "src/hscaffold/module/ticket/approval/exception/approval_errors.py",
      "src/hscaffold/module/ticket/approval/file/__init__.py",
      "src/hscaffold/module/ticket/approval/file/file.py"
    ],
    "brief": "Create the package `src/hscaffold/module/ticket/approval/` with the `SEApprovalError` family and `ApprovalFile`, exactly as pinned below, so that the tests of K02 pass.\n\n`ApprovalFile` reads and appends the approval records of a folder (`docs/tickets/<ID>/approvals.json`, or the release notes folder). It is an append-only JSON list, per E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md) and BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md). A second approval is a second record, and the first is kept. UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), error flow 6a: a record that cannot be written raises, so the caller leaves the line unchanged.\n\nRules from AGENT.md:\n- one class per file;\n- errors grouped in `approval_errors.py`, with the base first, each with its `EXIT_CODE` like `hscaffold.module.board.release.exception.release_errors`, and re-exported in a sorted `__all__`;\n- the logger is the last constructor argument and stored by the class itself;\n- an ERROR log before each `raise`, and lazy log arguments;\n- `encoding=\"utf-8\"`;\n- no record value is logged, only paths and counts;\n- Google docstrings and the two banners.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.approval.exception`: src/hscaffold/module/ticket/approval/exception/__init__.py re-exports, in a sorted `__all__`, the classes of `approval_errors.py`.\n- `SEApprovalError(SEError)`, with `SEError` from `hscaffold.core.exception` and `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE` (`hscaffold.core.exception.enums.ExitCode`).\n- Its subclasses, each with `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`:\n  - `SEApprovalByAgent`: an agent asked for an approval.\n  - `SEApprovalCredentialMissing`: the host credential is missing or refused.\n  - `SEApprovalNotInTeam`: the identity is no active person of `team.people`.\n  - `SEApprovalNotNamed`: the person holds no role named for the kind.\n  - `SEApprovalUnreadable`: `approvals.json` cannot be read, or holds an invalid record.\n  - `SEApprovalUnwritable`: `approvals.json` cannot be written.\n- Each is built like every `SEError`, for example `SEApprovalNotNamed(cause: str, action: str)`, and exposes `.cause` and `.action`.\n\nModule `hscaffold.module.ticket.approval.file.file` (src/hscaffold/module/ticket/approval/file/file.py):\n- `class ApprovalFile`:\n  - `FILE_NAME: ClassVar[str] = \"approvals.json\"`\n  - `def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None`: sets `self.path = folder / FILE_NAME`.\n  - `def read(self) -> List[ApprovalRecord]`: returns `[]` when the file does not exist, and otherwise the records in file order. Raises `SEApprovalUnreadable` when the file is not UTF-8 JSON, is not a JSON list, or holds an item `ApprovalRecord` refuses. The cause names the file and the index of the item.\n  - `def append(self, record: ApprovalRecord) -> None`: reads the records, adds `record` at the end and writes the whole list back, creating `folder` when it is missing. The list is written in UTF-8 as `json.dumps(..., indent=2)` of each record's `model_dump(mode=\"json\", by_alias=True)`, with a trailing newline. Earlier records keep their values and their order: a record is never changed or removed. Raises `SEApprovalUnreadable` as `read` does, writing nothing, and `SEApprovalUnwritable` on an `OSError` while writing.\n  - `def covering(self, kind: ApprovalKind, subject: str, subject_hash: str) -> List[ApprovalRecord]`: the records of that kind, subject and hash, in file order. Raises `SEApprovalUnreadable` as `read` does.\n\nModels used:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN = \"plan\"`, `PUSH = \"push\"`, `RELEASE = \"release\"`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`. Its fields are `kind`, `subject`, `person`, `role`, `at` (aware datetime, UTC) and `account`, plus `subject_hash` with the alias `subject-hash` matching `^sha256:[0-9a-f]{64}$`. It is frozen, with `extra=\"forbid\"` and `populate_by_name=True`, and an invalid value raises an `SEInvalidApprovalRecordException` subclass.",
    "done_when": "`uv run pytest tests/module/ticket/approval/exception tests/module/ticket/approval/file -n 2` passes, and so do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/approval` and `uv run mypy src/hscaffold/module/ticket/approval`.",
    "interface": "Module `hscaffold.module.ticket.approval.exception`: src/hscaffold/module/ticket/approval/exception/__init__.py re-exports, in a sorted `__all__`, the classes of `approval_errors.py`.\n- `SEApprovalError(SEError)`, with `SEError` from `hscaffold.core.exception` and `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE` (`hscaffold.core.exception.enums.ExitCode`).\n- Its subclasses, each with `EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE`:\n  - `SEApprovalByAgent`: an agent asked for an approval.\n  - `SEApprovalCredentialMissing`: the host credential is missing or refused.\n  - `SEApprovalNotInTeam`: the identity is no active person of `team.people`.\n  - `SEApprovalNotNamed`: the person holds no role named for the kind.\n  - `SEApprovalUnreadable`: `approvals.json` cannot be read, or holds an invalid record.\n  - `SEApprovalUnwritable`: `approvals.json` cannot be written.\n- Each is built like every `SEError`, for example `SEApprovalNotNamed(cause: str, action: str)`, and exposes `.cause` and `.action`.\n\nModule `hscaffold.module.ticket.approval.file.file` (src/hscaffold/module/ticket/approval/file/file.py):\n- `class ApprovalFile`:\n  - `FILE_NAME: ClassVar[str] = \"approvals.json\"`\n  - `def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None`: sets `self.path = folder / FILE_NAME`.\n  - `def read(self) -> List[ApprovalRecord]`: returns `[]` when the file does not exist, and otherwise the records in file order. Raises `SEApprovalUnreadable` when the file is not UTF-8 JSON, is not a JSON list, or holds an item `ApprovalRecord` refuses. The cause names the file and the index of the item.\n  - `def append(self, record: ApprovalRecord) -> None`: reads the records, adds `record` at the end and writes the whole list back, creating `folder` when it is missing. The list is written in UTF-8 as `json.dumps(..., indent=2)` of each record's `model_dump(mode=\"json\", by_alias=True)`, with a trailing newline. Earlier records keep their values and their order: a record is never changed or removed. Raises `SEApprovalUnreadable` as `read` does, writing nothing, and `SEApprovalUnwritable` on an `OSError` while writing.\n  - `def covering(self, kind: ApprovalKind, subject: str, subject_hash: str) -> List[ApprovalRecord]`: the records of that kind, subject and hash, in file order. Raises `SEApprovalUnreadable` as `read` does.\n\nModels used:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN = \"plan\"`, `PUSH = \"push\"`, `RELEASE = \"release\"`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`. Its fields are `kind`, `subject`, `person`, `role`, `at` (aware datetime, UTC) and `account`, plus `subject_hash` with the alias `subject-hash` matching `^sha256:[0-9a-f]{64}$`. It is frozen, with `extra=\"forbid\"` and `populate_by_name=True`, and an invalid value raises an `SEInvalidApprovalRecordException` subclass.",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "README of model/module/ticket: the approval record",
    "agent": "doc-writer",
    "depends_on": [
      "K09"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/README.md"
    ],
    "brief": "Update `src/hscaffold/model/module/ticket/README.md` (TKT-29, the `readme` skill in `.claude/skills/readme/`) for the new `approval/` package: `ApprovalKind` (plan, push, release) and `ApprovalRecord` with its exceptions.\n\nAdd its row to the package table, a paragraph of prose on how a record is validated and never rewritten, the `approvals.json` shape with its kebab-case key `subject-hash`, and the package in the Mermaid diagram. Link the pages it applies:\n- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md);\n- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md);\n- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).\n\nWrite in British English, with no em dash. Do not draw or touch any `.graphify/` folder: no ticket draws a graph.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "Approver: the person behind the approval, never an agent",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/ticket/approval/approver/__init__.py",
      "src/hscaffold/module/ticket/approval/approver/approver.py"
    ],
    "brief": "Write `Approver` exactly as pinned below, so that the tests of K03 pass. It refuses an agent, then finds the active person who gives an approval: from the verified account of the Git host adapter, or from the Git user when the host has no account lookup or cannot answer.\n\nSpecifications:\n- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md): steps 2 and 3, and flows 2a, 2b and 1d.\n- REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md).\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).\n- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md): `git config`.\n- E-F9-01 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md).\n- The Git host interface: docs/technical/interfaces/git-host.md#operations (`current_account`).\n\nReuse what exists:\n- `hscaffold.module.lifecycle.identity.identity.Identity` shows how the verified account maps to a person, and you may call it for the verified path.\n- `ReleaseFlow._check_access` (src/hscaffold/module/board/release/release.py) shows which credential errors to catch.\n- `GitProcess.call` runs `git config user.email`. Never start a process any other way: the process-runnable convention.\n\nLog only person ids, never an email, a login or a token (the Security budget, docs/specs/05-non-functional/security.md). Follow AGENT.md (logging, messages, docstrings, async after sync). Use `pathlib` only, for Windows, macOS and Linux.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.approval.approver.approver` (src/hscaffold/module/ticket/approval/approver/approver.py):\n- `class Approver`:\n  - `AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"`\n  - `GIT_CONFIG_ACCOUNT: ClassVar[str] = \"git config\"`\n  - `def __init__(self, root: Path, team: TeamConfig, adapter: GitHostAdapter, environment: Mapping[str, str], git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None`. When `git` is `None`, it uses a new `GitProcess()`.\n  - `def by_agent(self) -> bool`: `True` when `environment[AGENT_VARIABLE]` is set and not empty.\n  - `def refuse_agent(self) -> None`: raises `SEApprovalByAgent` when `by_agent()`, after an ERROR log.\n  - `async def find(self) -> Tuple[TeamPerson, str]`: returns the active person who approves, and the account they were found by.\n    1. `refuse_agent()` first, before any host or Git call.\n    2. When `GitHostCapability.ACCOUNTS` is in `adapter.CAPABILITIES`, it calls `adapter.current_account()` through `asyncio.to_thread`.\n       - `SECredentialError` or `SEGitHostUnauthorizedError` raises `SEApprovalCredentialMissing`, whose action names `hscaffold credentials set`. Catch them as `ReleaseFlow._check_access` does.\n       - Any other `SEGitHostError`, or a `Degradation`, goes on to step 3.\n       - A `GitAccount` of kind `GitAccountKind.PERSON` whose login is an active person's `git_account` (`team.person_of(login)`) gives `(person, account.login)`.\n       - Any other account raises `SEApprovalNotInTeam`.\n    3. The Git user, used on a host without `ACCOUNTS`, or one that is degraded or unreachable: `await git.call([\"config\", \"user.email\"], root)`, stripped. The active person whose `email` equals it case-insensitively gives `(person, \"git config\")`. No email, a Git failure (`SEGitError`) or no such person raises `SEApprovalNotInTeam`.\n  - It logs nothing typed and no email, login or token: only person ids. Messages name people by id.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)`, with `EXIT_CODE = ExitCode.FAILURE`, and its subclasses `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`. Each is built `(cause: str, action: str)` and exposes `.cause` and `.action`.\n\nNames used:\n- `TeamConfig` (`hscaffold.model.core.config.team.config`): `people`, `approvers`, `person(person_id)` and `person_of(login)`.\n- `TeamPerson` (`hscaffold.model.core.config.team.person.person`): `id`, `name`, `git_account`, `roles`, `email` and `active`.\n- `GitHostAdapter` (`hscaffold.extension.adapter.git.host`).\n- `GitAccount` (`hscaffold.model.extension.adapter.git.account.account`): `login` and `kind`.\n- `Degradation` (`hscaffold.model.extension.adapter.git.degradation.degradation`).\n- `GitAccountKind` and `GitHostCapability` (`hscaffold.model.extension.adapter.git.enums`).\n- `SEGitHostError` (`hscaffold.model.extension.adapter.git.exception`).\n- `GitProcess` (`hscaffold.core.git.process.process`), with `async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> str`.\n\nTest stand-in: reuse the existing `tests.module.lifecycle.identity.team_host.TeamHost` and do not change it. It is built as `TeamHost.holding(current=..., known=..., accounts=True)(git_config)`, where `current` is a `GitAccount`, a `Degradation` or an `SEGitHostError`, and it keeps the methods called in `.calls`.",
    "done_when": "`uv run pytest tests/module/ticket/approval/approver -n 2` passes, and so do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/approval` and `uv run mypy src/hscaffold/module/ticket/approval`.",
    "interface": "Module `hscaffold.module.ticket.approval.approver.approver` (src/hscaffold/module/ticket/approval/approver/approver.py):\n- `class Approver`:\n  - `AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"`\n  - `GIT_CONFIG_ACCOUNT: ClassVar[str] = \"git config\"`\n  - `def __init__(self, root: Path, team: TeamConfig, adapter: GitHostAdapter, environment: Mapping[str, str], git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None`. When `git` is `None`, it uses a new `GitProcess()`.\n  - `def by_agent(self) -> bool`: `True` when `environment[AGENT_VARIABLE]` is set and not empty.\n  - `def refuse_agent(self) -> None`: raises `SEApprovalByAgent` when `by_agent()`, after an ERROR log.\n  - `async def find(self) -> Tuple[TeamPerson, str]`: returns the active person who approves, and the account they were found by.\n    1. `refuse_agent()` first, before any host or Git call.\n    2. When `GitHostCapability.ACCOUNTS` is in `adapter.CAPABILITIES`, it calls `adapter.current_account()` through `asyncio.to_thread`.\n       - `SECredentialError` or `SEGitHostUnauthorizedError` raises `SEApprovalCredentialMissing`, whose action names `hscaffold credentials set`. Catch them as `ReleaseFlow._check_access` does.\n       - Any other `SEGitHostError`, or a `Degradation`, goes on to step 3.\n       - A `GitAccount` of kind `GitAccountKind.PERSON` whose login is an active person's `git_account` (`team.person_of(login)`) gives `(person, account.login)`.\n       - Any other account raises `SEApprovalNotInTeam`.\n    3. The Git user, used on a host without `ACCOUNTS`, or one that is degraded or unreachable: `await git.call([\"config\", \"user.email\"], root)`, stripped. The active person whose `email` equals it case-insensitively gives `(person, \"git config\")`. No email, a Git failure (`SEGitError`) or no such person raises `SEApprovalNotInTeam`.\n  - It logs nothing typed and no email, login or token: only person ids. Messages name people by id.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)`, with `EXIT_CODE = ExitCode.FAILURE`, and its subclasses `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`. Each is built `(cause: str, action: str)` and exposes `.cause` and `.action`.\n\nNames used:\n- `TeamConfig` (`hscaffold.model.core.config.team.config`): `people`, `approvers`, `person(person_id)` and `person_of(login)`.\n- `TeamPerson` (`hscaffold.model.core.config.team.person.person`): `id`, `name`, `git_account`, `roles`, `email` and `active`.\n- `GitHostAdapter` (`hscaffold.extension.adapter.git.host`).\n- `GitAccount` (`hscaffold.model.extension.adapter.git.account.account`): `login` and `kind`.\n- `Degradation` (`hscaffold.model.extension.adapter.git.degradation.degradation`).\n- `GitAccountKind` and `GitHostCapability` (`hscaffold.model.extension.adapter.git.enums`).\n- `SEGitHostError` (`hscaffold.model.extension.adapter.git.exception`).\n- `GitProcess` (`hscaffold.core.git.process.process`), with `async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> str`.\n\nTest stand-in: reuse the existing `tests.module.lifecycle.identity.team_host.TeamHost` and do not change it. It is built as `TeamHost.holding(current=..., known=..., accounts=True)(git_config)`, where `current` is a `GitAccount`, a `Degradation` or an `SEGitHostError`, and it keeps the methods called in `.calls`.",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "ApprovalGuard: roles named for each kind, records and texts",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/ticket/approval/guard.py"
    ],
    "brief": "Write `ApprovalGuard` in `src/hscaffold/module/ticket/approval/guard.py`, exactly as pinned below, so that the tests of K04 pass. It is the one place where an approval of a plan, a push or a release is accepted.\n\nSpecifications:\n- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md): an approval is given only by a person holding a role named in `team.approvers` for its kind.\n- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md): who and when, recorded and never rewritten.\n- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md): error flow 4a lists the roles and the people who hold them.\n- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md).\n- E-F9-02 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md).\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).\n- D27 (docs/specs/06-decisions/product/d27-several-people-work-with-the-tool.md).\n\nWithout a `team` section nothing changes from F5: BR-F9-02, the one-person project.\n\nThe message text follows the exception-and-log-messages skill. The refusal names people by id, never a token (the Security budget, docs/specs/05-non-functional/security.md). Build the adapter only when `approve` needs it, so that `covering` asks no host. Follow AGENT.md: the logger is the last argument and is never passed when this class creates another; async after sync; Google docstrings.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.approval.guard` (src/hscaffold/module/ticket/approval/guard.py):\n- `class ApprovalGuard`:\n  - `EVENT: ClassVar[str] = \"{kind} approved by {person} ({role}) at {at}\"` and `LINE: ClassVar[str] = \"{kind} approved by {person} ({role})\"`.\n  - `def __init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None`.\n    - `console` `None`: a new `TerminalConsole()`.\n    - `adapter` `None`: built on first need with `AdapterLookup().git_host(config, GitCaller.PERSON)`, the way `ReleaseFlow.release` builds its host.\n    - `git` `None`: a new `GitProcess()`.\n  - `def active(self) -> bool`: `True` when `config.team` is not `None`. Without a team section nothing changes from F5: no check and no record.\n  - `def refuse_agent(self) -> None`: raises `SEApprovalByAgent` when `HSCAFFOLD_AGENT` is set and not empty in `self.console.probe.environment`, with or without a team.\n  - `def roles(self, kind: ApprovalKind) -> List[str]`: the roles of `team.approvers` for the kind, in their order. `[]` without a team.\n  - `def holders(self, kind: ApprovalKind) -> Dict[str, List[str]]`: each role of `roles(kind)` mapped to the ids of the active people who hold it.\n  - `def covering(self, kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`: the last record of `ApprovalFile(folder)` with that kind, subject and hash whose person is an active person of the team who still holds the record's role, that role being in `roles(kind)`. Otherwise `None`, and always `None` without a team. Raises `SEApprovalUnreadable`.\n  - `def hash_of(self, text: str) -> str`: `\"sha256:\"` followed by the hexadecimal SHA-256 of the UTF-8 text.\n  - `def event(self, record: ApprovalRecord) -> str`: `EVENT` with the kind's value capitalised and `at` written `YYYY-MM-DDTHH:MM:SSZ`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`.\n  - `def line(self, record: ApprovalRecord) -> str`: `LINE` with the kind's value, for example `plan approved by ana (lead)`.\n  - `async def approve(self, kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`:\n    - Without a team, it calls `refuse_agent()`, writes nothing and returns `None`.\n    - Otherwise it calls `refuse_agent()`, then `person, account = await Approver(root, team, adapter, console.probe.environment, git).find()`.\n    - The role is the first of `roles(kind)` the person holds. If they hold none, it raises `SEApprovalNotNamed`:\n      - the cause names the person id and the kind, and lists `roles(kind)` (`ben holds none of the roles that approve a plan: lead.`);\n      - the action names, for each role, the ids of the active people who hold it (`Ask one of them: ana (lead).`);\n      - neither ever holds a token, an email or a login.\n    - Then it builds `ApprovalRecord(kind=kind, subject=subject, person=person.id, role=role, at=now in UTC to the second, account=account, subject_hash=subject_hash)`, appends it with `ApprovalFile(folder).append` and returns it.\n    - Raises `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nUsed:\n- `hscaffold.module.ticket.approval.approver.approver.Approver`:\n  - `__init__(self, root: Path, team: TeamConfig, adapter: GitHostAdapter, environment: Mapping[str, str], git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`;\n  - `refuse_agent(self) -> None`;\n  - `async find(self) -> Tuple[TeamPerson, str]`, which gives the active person and either the host login or `\"git config\"`.\n- `hscaffold.module.ticket.approval.file.file.ApprovalFile`:\n  - `FILE_NAME = \"approvals.json\"`;\n  - `__init__(self, folder: Path, logger: Optional[Logger] = None)`;\n  - `read() -> List[ApprovalRecord]`;\n  - `append(record) -> None`;\n  - `covering(kind, subject, subject_hash) -> List[ApprovalRecord]`.\n- `hscaffold.module.ticket.approval.exception`: `SEApprovalError(SEError)`, with `EXIT_CODE = ExitCode.FAILURE`, and its subclasses `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`. Each is built `(cause, action)` and exposes `.cause` and `.action`.\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind`: `PLAN = \"plan\"`, `PUSH = \"push\"`, `RELEASE = \"release\"`.\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`: fields `kind`, `subject`, `person`, `role`, `at` (UTC), `account`, and `subject_hash` with the alias `subject-hash`.\n- `HarnessConfig` (`hscaffold.model.core.config.harness.config.config`), whose `team: Optional[TeamConfig]` has `people`, `roles` and `approvers` (`plan`, `push`, `release`, and `by_kind()`).\n- `TerminalConsole` (`hscaffold.core.terminal.output.console.console`) and `GitProcess` (`hscaffold.core.git.process.process`).\n- Test stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`, built `TeamHost.holding(current=..., accounts=True)(git_config)`.",
    "done_when": "`uv run pytest tests/module/ticket/approval -n 2` passes, and so do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/approval` and `uv run mypy src/hscaffold/module/ticket/approval`.",
    "interface": "Module `hscaffold.module.ticket.approval.guard` (src/hscaffold/module/ticket/approval/guard.py):\n- `class ApprovalGuard`:\n  - `EVENT: ClassVar[str] = \"{kind} approved by {person} ({role}) at {at}\"` and `LINE: ClassVar[str] = \"{kind} approved by {person} ({role})\"`.\n  - `def __init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None`.\n    - `console` `None`: a new `TerminalConsole()`.\n    - `adapter` `None`: built on first need with `AdapterLookup().git_host(config, GitCaller.PERSON)`, the way `ReleaseFlow.release` builds its host.\n    - `git` `None`: a new `GitProcess()`.\n  - `def active(self) -> bool`: `True` when `config.team` is not `None`. Without a team section nothing changes from F5: no check and no record.\n  - `def refuse_agent(self) -> None`: raises `SEApprovalByAgent` when `HSCAFFOLD_AGENT` is set and not empty in `self.console.probe.environment`, with or without a team.\n  - `def roles(self, kind: ApprovalKind) -> List[str]`: the roles of `team.approvers` for the kind, in their order. `[]` without a team.\n  - `def holders(self, kind: ApprovalKind) -> Dict[str, List[str]]`: each role of `roles(kind)` mapped to the ids of the active people who hold it.\n  - `def covering(self, kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`: the last record of `ApprovalFile(folder)` with that kind, subject and hash whose person is an active person of the team who still holds the record's role, that role being in `roles(kind)`. Otherwise `None`, and always `None` without a team. Raises `SEApprovalUnreadable`.\n  - `def hash_of(self, text: str) -> str`: `\"sha256:\"` followed by the hexadecimal SHA-256 of the UTF-8 text.\n  - `def event(self, record: ApprovalRecord) -> str`: `EVENT` with the kind's value capitalised and `at` written `YYYY-MM-DDTHH:MM:SSZ`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`.\n  - `def line(self, record: ApprovalRecord) -> str`: `LINE` with the kind's value, for example `plan approved by ana (lead)`.\n  - `async def approve(self, kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`:\n    - Without a team, it calls `refuse_agent()`, writes nothing and returns `None`.\n    - Otherwise it calls `refuse_agent()`, then `person, account = await Approver(root, team, adapter, console.probe.environment, git).find()`.\n    - The role is the first of `roles(kind)` the person holds. If they hold none, it raises `SEApprovalNotNamed`:\n      - the cause names the person id and the kind, and lists `roles(kind)` (`ben holds none of the roles that approve a plan: lead.`);\n      - the action names, for each role, the ids of the active people who hold it (`Ask one of them: ana (lead).`);\n      - neither ever holds a token, an email or a login.\n    - Then it builds `ApprovalRecord(kind=kind, subject=subject, person=person.id, role=role, at=now in UTC to the second, account=account, subject_hash=subject_hash)`, appends it with `ApprovalFile(folder).append` and returns it.\n    - Raises `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nUsed:\n- `hscaffold.module.ticket.approval.approver.approver.Approver`:\n  - `__init__(self, root: Path, team: TeamConfig, adapter: GitHostAdapter, environment: Mapping[str, str], git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`;\n  - `refuse_agent(self) -> None`;\n  - `async find(self) -> Tuple[TeamPerson, str]`, which gives the active person and either the host login or `\"git config\"`.\n- `hscaffold.module.ticket.approval.file.file.ApprovalFile`:\n  - `FILE_NAME = \"approvals.json\"`;\n  - `__init__(self, folder: Path, logger: Optional[Logger] = None)`;\n  - `read() -> List[ApprovalRecord]`;\n  - `append(record) -> None`;\n  - `covering(kind, subject, subject_hash) -> List[ApprovalRecord]`.\n- `hscaffold.module.ticket.approval.exception`: `SEApprovalError(SEError)`, with `EXIT_CODE = ExitCode.FAILURE`, and its subclasses `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`. Each is built `(cause, action)` and exposes `.cause` and `.action`.\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind`: `PLAN = \"plan\"`, `PUSH = \"push\"`, `RELEASE = \"release\"`.\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`: fields `kind`, `subject`, `person`, `role`, `at` (UTC), `account`, and `subject_hash` with the alias `subject-hash`.\n- `HarnessConfig` (`hscaffold.model.core.config.harness.config.config`), whose `team: Optional[TeamConfig]` has `people`, `roles` and `approvers` (`plan`, `push`, `release`, and `by_kind()`).\n- `TerminalConsole` (`hscaffold.core.terminal.output.console.console`) and `GitProcess` (`hscaffold.core.git.process.process`).\n- Test stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`, built `TeamHost.holding(current=..., accounts=True)(git_config)`.",
    "wave": 5
  },
  {
    "id": "K13",
    "title": "Plan approval gate checks the people named for plans",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/approval/gate.py",
      "src/hscaffold/module/ticket/run/gate/gate.py",
      "tests/module/ticket/run/run/test_resume.py"
    ],
    "brief": "Make `PlanApprovalGate.check` a coroutine. With a team, it accepts a plan approval only from a person named in `team.approvers.plan`, and records it with that person, exactly as pinned below, so that the tests of K05 pass. Then make `TicketRunGate.check` await it.\n\nThis is alternative 1a of UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md): a hand-written `**Plan:** 🟢 Approved` is checked at the next run. Also apply:\n- error flows 4a, 5a and 1d of UC-F9-05;\n- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md);\n- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md);\n- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md);\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).\n\nKeep every current behaviour for a project without a team: the event `Plan approved (graph <digest>)`, voiding and the stale refusal. The new event keeps the prefix `Plan approved` and the ` (graph <digest>)` suffix, so `_is_gate_event` and `_approved_digest` still read it. Update the class docstring's `Notes:` (the approval event now holds the person and the role), and the `Raises:` of `check`. The existing `tests/module/ticket/run/gate/test_gate.py` must still pass.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.approval.gate`:\n- `class PlanApprovalGate(TicketFlow)`. Its constants are unchanged: `APPROVED_EVENT = \"Plan approved\"`, `DIGEST_MARK = \" (graph \"`, `VOID_EVENT`.\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.\n  - `async def check(self, ticket_id: str) -> None`. It was synchronous and is now a coroutine.\n    - Unchanged: an invalid ID, `harness.yaml`, a missing plan (`SETicketPlanMissing`), a plan not approved (`SETicketPlanNotApproved`), a plan changed after its view or approval (void, then `SETicketPlanStale`), and the return when the latest gate event approves the current digest.\n    - New, before the approval event is written: `guard = self.guard` or `ApprovalGuard(self.root, config, self.console)`, with `config = self.harness()`.\n    - When `guard.active()`:\n      - `subject_hash = \"sha256:\" + plan.digest()`;\n      - `record = guard.covering(ApprovalKind.PLAN, ticket_id, subject_hash, folder)`, or else `await guard.approve(ApprovalKind.PLAN, ticket_id, subject_hash, folder)`;\n      - the event is `f\"{guard.event(record)}{DIGEST_MARK}{digest})\"`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z (graph 9f2c...)`;\n      - an `SEApprovalError` propagates: no event is written and the status line of `PLAN.md` is left as the person wrote it.\n    - Without a team, the event is `f\"{APPROVED_EVENT}{DIGEST_MARK}{digest})\"`, as before.\n    - It also raises `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModule `hscaffold.module.ticket.run.gate.gate`: `TicketRunGate.check` awaits `PlanApprovalGate(self.root, self.console).check(identifier)`. Nothing else changes.\n\nModule `hscaffold.module.ticket.approval.guard`:\n- `class ApprovalGuard`:\n  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.\n  - `active() -> bool`: `True` when `config.team` is set.\n  - `refuse_agent() -> None`: raises `SEApprovalByAgent` when `HSCAFFOLD_AGENT` is set and not empty.\n  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.\n  - `covering(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`: the last valid record of a person who still holds a named role.\n  - `hash_of(text: str) -> str`.\n  - `event(record) -> str`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`.\n  - `line(record) -> str`, for example `plan approved by ana (lead)`.\n  - `async approve(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person through the host account or the Git user, raises `SEApprovalNotNamed` (whose cause lists the roles, and whose action lists the holders by id) when the person holds no named role, and appends the record to `folder/approvals.json`.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModels:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.\n\nFile: `docs/tickets/<ID>/approvals.json`, a JSON list.\n\nTest stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`, built `TeamHost.holding(current=GitAccount(...), accounts=True)(git_config)`, with its `.calls`.\n\nBecause `PlanApprovalGate.check` becomes a coroutine, `_approve_again` in `tests/module/ticket/run/run/test_resume.py` (line 59) calls it as `asyncio.run(PlanApprovalGate(root).check(TICKET))` inside the same `pytest.raises(SETicketPlanStale)`. That is the only change to that file. `asyncio` is already imported there.",
    "done_when": "`uv run pytest tests/module/ticket/plan/approval tests/module/ticket/approval/plan tests/module/ticket/run/gate -n 2` passes, and so do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/plan src/hscaffold/module/ticket/run/gate` and `uv run mypy src/hscaffold/module/ticket`.",
    "interface": "Module `hscaffold.module.ticket.plan.approval.gate`:\n- `class PlanApprovalGate(TicketFlow)`. Its constants are unchanged: `APPROVED_EVENT = \"Plan approved\"`, `DIGEST_MARK = \" (graph \"`, `VOID_EVENT`.\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.\n  - `async def check(self, ticket_id: str) -> None`. It was synchronous and is now a coroutine.\n    - Unchanged: an invalid ID, `harness.yaml`, a missing plan (`SETicketPlanMissing`), a plan not approved (`SETicketPlanNotApproved`), a plan changed after its view or approval (void, then `SETicketPlanStale`), and the return when the latest gate event approves the current digest.\n    - New, before the approval event is written: `guard = self.guard` or `ApprovalGuard(self.root, config, self.console)`, with `config = self.harness()`.\n    - When `guard.active()`:\n      - `subject_hash = \"sha256:\" + plan.digest()`;\n      - `record = guard.covering(ApprovalKind.PLAN, ticket_id, subject_hash, folder)`, or else `await guard.approve(ApprovalKind.PLAN, ticket_id, subject_hash, folder)`;\n      - the event is `f\"{guard.event(record)}{DIGEST_MARK}{digest})\"`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z (graph 9f2c...)`;\n      - an `SEApprovalError` propagates: no event is written and the status line of `PLAN.md` is left as the person wrote it.\n    - Without a team, the event is `f\"{APPROVED_EVENT}{DIGEST_MARK}{digest})\"`, as before.\n    - It also raises `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModule `hscaffold.module.ticket.run.gate.gate`: `TicketRunGate.check` awaits `PlanApprovalGate(self.root, self.console).check(identifier)`. Nothing else changes.\n\nModule `hscaffold.module.ticket.approval.guard`:\n- `class ApprovalGuard`:\n  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.\n  - `active() -> bool`: `True` when `config.team` is set.\n  - `refuse_agent() -> None`: raises `SEApprovalByAgent` when `HSCAFFOLD_AGENT` is set and not empty.\n  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.\n  - `covering(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`: the last valid record of a person who still holds a named role.\n  - `hash_of(text: str) -> str`.\n  - `event(record) -> str`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`.\n  - `line(record) -> str`, for example `plan approved by ana (lead)`.\n  - `async approve(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person through the host account or the Git user, raises `SEApprovalNotNamed` (whose cause lists the roles, and whose action lists the holders by id) when the person holds no named role, and appends the record to `folder/approvals.json`.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModels:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.\n\nFile: `docs/tickets/<ID>/approvals.json`, a JSON list.\n\nTest stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`, built `TeamHost.holding(current=GitAccount(...), accounts=True)(git_config)`, with its `.calls`.",
    "wave": 6
  },
  {
    "id": "K14",
    "title": "hscaffold ticket approve records the approver and refuses the others",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/ticket/group/approval/approval.py"
    ],
    "brief": "Change `TicketGroupApproval` exactly as pinned below, so that the tests of K06 pass. `TicketGroupApproval` is the flow of `hscaffold ticket approve <refs>`. It refuses an agent first. After the person's yes, for each plan it writes the approval record through `ApprovalGuard`, then the status line, then the `PROGRESS.md` event, and prints `<ID>: plan approved by ana (lead)`. A person without a role named for plans is refused with the roles and their holders, and the line is not written.\n\nSpecifications:\n- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md): main flow steps 1 to 8 (the card move of step 7 is not part of this ticket), alternative 1b, and error flows 4a, 5a, 6a and 1d.\n- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).\n- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md).\n- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md).\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).\n\nWithout a team, keep the current behaviour and output. The command `src/hscaffold/command/ticket/ticket.py` is not changed: it already calls this flow. Follow AGENT.md: the logger is the last argument, lazy logs, docstrings with `Raises:` for `SEApprovalByAgent`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.group.approval.approval`:\n- `class TicketGroupApproval(TicketFlow)`. Its constants and attributes are unchanged: `QUESTION`, `YES`, `approved`, `refused`, `kept`, `left_out`.\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, group: Optional[TicketGroup] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.\n  - `def problem(self, ticket_id: str) -> Optional[str]`: unchanged.\n  - `async def approve(self, refs: Sequence[str]) -> ExitCode`:\n    - `guard = self.guard` or `ApprovalGuard(self.root, self.harness(), self.console)`.\n    - It calls `guard.refuse_agent()` first, so `SEApprovalByAgent` propagates before anything is resolved, asked or written.\n    - Resolving, keeping, checking and asking are unchanged.\n    - After the person's yes, for each waiting ticket:\n      - `plan = TicketPlanFile(folder, console=self.console)` and `digest = plan.digest()`;\n      - `record = await guard.approve(ApprovalKind.PLAN, ticket_id, \"sha256:\" + digest, folder)`;\n      - on an `SEApprovalError`, `refused[ticket_id] = error.cause`, a REFUSED line `f\"{ticket_id}: {error.cause} {error.action}\"` is printed, and the plan line is left unwritten, with no event;\n      - otherwise it calls `plan.approve()`. With a record, it also calls `TicketProgressFile(folder).add_event(f\"{guard.event(record)}{PlanApprovalGate.DIGEST_MARK}{digest})\")` and prints the DONE line `f\"{ticket_id}: {guard.line(record)}\"`. Without one (no team), the DONE line is `f\"{ticket_id}: plan approved\"`, as before.\n    - It returns `ExitCode.FAILURE` when any ticket is refused, and `ExitCode.SUCCESS` otherwise.\n\nModule `hscaffold.module.ticket.approval.guard`:\n- `class ApprovalGuard`:\n  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.\n  - `active() -> bool`.\n  - `refuse_agent() -> None`: raises `SEApprovalByAgent` when `HSCAFFOLD_AGENT` is set and not empty in `console.probe.environment`.\n  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.\n  - `covering(kind, subject, subject_hash, folder) -> Optional[ApprovalRecord]`.\n  - `hash_of(text) -> str`.\n  - `event(record) -> str`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`.\n  - `line(record) -> str`, for example `plan approved by ana (lead)`.\n  - `async approve(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person through the host account or the Git user, raises `SEApprovalNotNamed` (whose cause names the person and lists the named roles, and whose action lists each role's holders by id, for example `Ask one of them: ana (lead).`) and appends the record to `folder/approvals.json`.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`, each with `.cause` and `.action`.\n\nModels:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.\n\nUsed and unchanged: `PlanApprovalGate.DIGEST_MARK = \" (graph \"` (`hscaffold.module.ticket.plan.approval.gate`), `TicketPlanFile` (`approve()`, `void()`, `digest()`, `approved()`) and `TicketProgressFile` (`add_event`, `events`).\n\nTest stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`.",
    "done_when": "`uv run pytest tests/module/ticket/approval/group tests/module/ticket/group -n 2` passes, and so do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/group` and `uv run mypy src/hscaffold/module/ticket`.",
    "interface": "Module `hscaffold.module.ticket.group.approval.approval`:\n- `class TicketGroupApproval(TicketFlow)`. Its constants and attributes are unchanged: `QUESTION`, `YES`, `approved`, `refused`, `kept`, `left_out`.\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, group: Optional[TicketGroup] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.\n  - `def problem(self, ticket_id: str) -> Optional[str]`: unchanged.\n  - `async def approve(self, refs: Sequence[str]) -> ExitCode`:\n    - `guard = self.guard` or `ApprovalGuard(self.root, self.harness(), self.console)`.\n    - It calls `guard.refuse_agent()` first, so `SEApprovalByAgent` propagates before anything is resolved, asked or written.\n    - Resolving, keeping, checking and asking are unchanged.\n    - After the person's yes, for each waiting ticket:\n      - `plan = TicketPlanFile(folder, console=self.console)` and `digest = plan.digest()`;\n      - `record = await guard.approve(ApprovalKind.PLAN, ticket_id, \"sha256:\" + digest, folder)`;\n      - on an `SEApprovalError`, `refused[ticket_id] = error.cause`, a REFUSED line `f\"{ticket_id}: {error.cause} {error.action}\"` is printed, and the plan line is left unwritten, with no event;\n      - otherwise it calls `plan.approve()`. With a record, it also calls `TicketProgressFile(folder).add_event(f\"{guard.event(record)}{PlanApprovalGate.DIGEST_MARK}{digest})\")` and prints the DONE line `f\"{ticket_id}: {guard.line(record)}\"`. Without one (no team), the DONE line is `f\"{ticket_id}: plan approved\"`, as before.\n    - It returns `ExitCode.FAILURE` when any ticket is refused, and `ExitCode.SUCCESS` otherwise.\n\nModule `hscaffold.module.ticket.approval.guard`:\n- `class ApprovalGuard`:\n  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.\n  - `active() -> bool`.\n  - `refuse_agent() -> None`: raises `SEApprovalByAgent` when `HSCAFFOLD_AGENT` is set and not empty in `console.probe.environment`.\n  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.\n  - `covering(kind, subject, subject_hash, folder) -> Optional[ApprovalRecord]`.\n  - `hash_of(text) -> str`.\n  - `event(record) -> str`, for example `Plan approved by ana (lead) at 2026-12-03T10:42:00Z`.\n  - `line(record) -> str`, for example `plan approved by ana (lead)`.\n  - `async approve(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person through the host account or the Git user, raises `SEApprovalNotNamed` (whose cause names the person and lists the named roles, and whose action lists each role's holders by id, for example `Ask one of them: ana (lead).`) and appends the record to `folder/approvals.json`.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`, each with `.cause` and `.action`.\n\nModels:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.\n\nUsed and unchanged: `PlanApprovalGate.DIGEST_MARK = \" (graph \"` (`hscaffold.module.ticket.plan.approval.gate`), `TicketPlanFile` (`approve()`, `void()`, `digest()`, `approved()`) and `TicketProgressFile` (`add_event`, `events`).\n\nTest stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`.",
    "wave": 6
  },
  {
    "id": "K15",
    "title": "Push approval gate checks the people named for pushes",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/ticket/push/approval/gate.py",
      "src/hscaffold/module/ticket/run/run.py"
    ],
    "brief": "Make `PushApprovalGate.check` a coroutine. With a team, it accepts the approved push line only from a person named in `team.approvers.push` and records it, exactly as pinned below, so that the tests of K07 pass. In `TicketRun.initialize`, await it. That is the only change to `run.py`.\n\nSpecifications:\n- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), alternative 1a.\n- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).\n- BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md).\n- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md).\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).\n\nThe agent refusal (`SETicketPushRefused`) and the early voiding are unchanged and still come first. The run tests `tests/module/ticket/run/run/test_push.py` and `test_resume.py` must keep passing. Update the docstrings (`Raises:`, and `Notes:` on the recorded author).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.push.approval.gate`:\n- `class PushApprovalGate(TicketFlow)`. Its constants are unchanged: `AGENT_VARIABLE`, `EVENT_PREFIX = \"Push \"`, `AWAITING_EVENT`, `APPROVED_EVENT = \"Push approved\"`, `EARLY_EVENT`, `REFUSED_EVENT`, `NEXT_STEP`.\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.\n  - `async def check(self, ticket_id: str, complete: bool) -> bool`. It was synchronous and is now a coroutine.\n    - Unchanged up to the branch where the line is approved, not written by an agent, and every task is complete: no push line gives `False`; awaiting and incomplete gives `False`; awaiting and complete raises `SETicketPushAwaiting`; written by an agent raises `SETicketPushRefused`; approved early is voided and gives `False`.\n    - On that branch, when the last push event already starts with `APPROVED_EVENT`, it returns `True` without asking anything.\n    - Otherwise `guard = self.guard` or `ApprovalGuard(self.root, self.harness(), self.console)`.\n    - When `guard.active()`:\n      - `subject_hash = \"sha256:\" + plan.digest()`;\n      - `record = guard.covering(ApprovalKind.PUSH, ticket_id, subject_hash, folder)`, or else `await guard.approve(ApprovalKind.PUSH, ticket_id, subject_hash, folder)`;\n      - the event added is `guard.event(record)`, for example `Push approved by ana (lead) at 2026-12-03T10:42:00Z`;\n      - an `SEApprovalError` propagates, and no event is added and the push line is left as written.\n    - Without a team, the event added is `APPROVED_EVENT`, as before.\n    - It returns `True`.\n  - `def await_review(self, ticket_id: str) -> None`: unchanged.\n\nModule `hscaffold.module.ticket.run.run`: `TicketRun.initialize` awaits `PushApprovalGate(self.root, self.console).check(...)`. Nothing else changes.\n\nModule `hscaffold.module.ticket.approval.guard`:\n- `class ApprovalGuard`:\n  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.\n  - `active() -> bool`.\n  - `refuse_agent() -> None`.\n  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.\n  - `covering(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`.\n  - `hash_of(text) -> str`.\n  - `event(record) -> str`, for example `Push approved by ana (lead) at 2026-12-03T10:42:00Z`.\n  - `line(record) -> str`.\n  - `async approve(kind, subject, subject_hash, folder) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person, raises `SEApprovalNotNamed` (whose cause lists the named roles and whose action lists their holders) and appends the record to `folder/approvals.json`.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModels:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.\n\nTest stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`.",
    "done_when": "`uv run pytest tests/module/ticket/push tests/module/ticket/approval/push tests/module/ticket/run -n 2` passes, and so do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket/push src/hscaffold/module/ticket/run` and `uv run mypy src/hscaffold/module/ticket`.",
    "interface": "Module `hscaffold.module.ticket.push.approval.gate`:\n- `class PushApprovalGate(TicketFlow)`. Its constants are unchanged: `AGENT_VARIABLE`, `EVENT_PREFIX = \"Push \"`, `AWAITING_EVENT`, `APPROVED_EVENT = \"Push approved\"`, `EARLY_EVENT`, `REFUSED_EVENT`, `NEXT_STEP`.\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.\n  - `async def check(self, ticket_id: str, complete: bool) -> bool`. It was synchronous and is now a coroutine.\n    - Unchanged up to the branch where the line is approved, not written by an agent, and every task is complete: no push line gives `False`; awaiting and incomplete gives `False`; awaiting and complete raises `SETicketPushAwaiting`; written by an agent raises `SETicketPushRefused`; approved early is voided and gives `False`.\n    - On that branch, when the last push event already starts with `APPROVED_EVENT`, it returns `True` without asking anything.\n    - Otherwise `guard = self.guard` or `ApprovalGuard(self.root, self.harness(), self.console)`.\n    - When `guard.active()`:\n      - `subject_hash = \"sha256:\" + plan.digest()`;\n      - `record = guard.covering(ApprovalKind.PUSH, ticket_id, subject_hash, folder)`, or else `await guard.approve(ApprovalKind.PUSH, ticket_id, subject_hash, folder)`;\n      - the event added is `guard.event(record)`, for example `Push approved by ana (lead) at 2026-12-03T10:42:00Z`;\n      - an `SEApprovalError` propagates, and no event is added and the push line is left as written.\n    - Without a team, the event added is `APPROVED_EVENT`, as before.\n    - It returns `True`.\n  - `def await_review(self, ticket_id: str) -> None`: unchanged.\n\nModule `hscaffold.module.ticket.run.run`: `TicketRun.initialize` awaits `PushApprovalGate(self.root, self.console).check(...)`. Nothing else changes.\n\nModule `hscaffold.module.ticket.approval.guard`:\n- `class ApprovalGuard`:\n  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.\n  - `active() -> bool`.\n  - `refuse_agent() -> None`.\n  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.\n  - `covering(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`.\n  - `hash_of(text) -> str`.\n  - `event(record) -> str`, for example `Push approved by ana (lead) at 2026-12-03T10:42:00Z`.\n  - `line(record) -> str`.\n  - `async approve(kind, subject, subject_hash, folder) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person, raises `SEApprovalNotNamed` (whose cause lists the named roles and whose action lists their holders) and appends the record to `folder/approvals.json`.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModels:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.\n\nTest stand-in: the existing `tests.module.lifecycle.identity.team_host.TeamHost`.",
    "wave": 6
  },
  {
    "id": "K16",
    "title": "Release asks the person named for releases",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/board/release/release.py"
    ],
    "brief": "Change `ReleaseFlow` exactly as pinned below, so that the tests of K08 pass. A release asks the approval of a person named in `team.approvers.release` (a `release-manager`) before any suite runs or any workflow starts. It records the approval in `docs/releases/v<version>/approvals.json` and prints `release approved by rita (release-manager)`.\n\nSpecifications:\n- UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), alternative flow 1c.\n- BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).\n- E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md): a release's approvals are in the release notes folder.\n- REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).\n\nThe release itself (changelog, notes, workflow) stays as T6.06 built it. The existing tests of `tests/module/board/release/` must still pass. Keep the logger as the last constructor argument. Update the docstrings (`Args:`, `Raises:`). Build the notes folder from `ReleaseDocuments.NOTES_FOLDER`, never from a new literal.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.board.release.release`:\n- `class ReleaseFlow(BoardFlow)`. Its constants are unchanged.\n  - `def __init__(self, root: Path, version: Optional[str] = None, dry_run: bool = False, local: bool = False, host: Optional[GitHostAdapter] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.\n  - `async def release(self) -> int`:\n    - The order is unchanged: configuration, then the agent refusal (`SEReleaseReserved`), the host, the version and the plan line. A dry run returns before any approval.\n    - Then the approval: `guard = self.guard` or `ApprovalGuard(self.root, config, self.console, adapter)`.\n    - It calls `record = await guard.approve(ApprovalKind.RELEASE, version, guard.hash_of(head), self.root / \"docs\" / \"releases\" / f\"v{version}\")`, where `head` is `await ReleaseHistory(self.root).head(config.git.development_branch)` and the folder is `ReleaseDocuments.NOTES_FOLDER` plus `v<version>`.\n    - The call comes before the suites on the local path. On the host path it comes after the person's confirmation and before the workflow is started, so a declined confirmation records nothing.\n    - With a record, it prints a DONE line `guard.line(record)`, for example `release approved by rita (release-manager)`.\n    - An `SEApprovalError` propagates: no suite runs, no document is written and no workflow is started.\n    - Without a team, nothing changes.\n    - It also raises `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModule `hscaffold.module.ticket.approval.guard`:\n- `class ApprovalGuard`:\n  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.\n  - `active() -> bool`.\n  - `refuse_agent() -> None`.\n  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.\n  - `covering(kind, subject, subject_hash, folder) -> Optional[ApprovalRecord]`.\n  - `hash_of(text: str) -> str`: `\"sha256:\"` and the hexadecimal SHA-256 of the UTF-8 text.\n  - `event(record) -> str`.\n  - `line(record) -> str`, for example `release approved by rita (release-manager)`.\n  - `async approve(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person through the host account or the Git user, raises `SEApprovalNotNamed` (whose cause lists the named roles and whose action lists their holders by id) and appends the record to `folder/approvals.json`.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModels:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.",
    "done_when": "`uv run pytest tests/module/board/release -n 2` passes, and so do `uv run pytest tests/convention -n 2`, `uv run ruff check src/hscaffold/module/board/release` and `uv run mypy src/hscaffold/module/board`.",
    "interface": "Module `hscaffold.module.board.release.release`:\n- `class ReleaseFlow(BoardFlow)`. Its constants are unchanged.\n  - `def __init__(self, root: Path, version: Optional[str] = None, dry_run: bool = False, local: bool = False, host: Optional[GitHostAdapter] = None, packs: Optional[PackSet] = None, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None) -> None`.\n  - `async def release(self) -> int`:\n    - The order is unchanged: configuration, then the agent refusal (`SEReleaseReserved`), the host, the version and the plan line. A dry run returns before any approval.\n    - Then the approval: `guard = self.guard` or `ApprovalGuard(self.root, config, self.console, adapter)`.\n    - It calls `record = await guard.approve(ApprovalKind.RELEASE, version, guard.hash_of(head), self.root / \"docs\" / \"releases\" / f\"v{version}\")`, where `head` is `await ReleaseHistory(self.root).head(config.git.development_branch)` and the folder is `ReleaseDocuments.NOTES_FOLDER` plus `v<version>`.\n    - The call comes before the suites on the local path. On the host path it comes after the person's confirmation and before the workflow is started, so a declined confirmation records nothing.\n    - With a record, it prints a DONE line `guard.line(record)`, for example `release approved by rita (release-manager)`.\n    - An `SEApprovalError` propagates: no suite runs, no document is written and no workflow is started.\n    - Without a team, nothing changes.\n    - It also raises `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModule `hscaffold.module.ticket.approval.guard`:\n- `class ApprovalGuard`:\n  - `__init__(self, root: Path, config: HarnessConfig, console: Optional[TerminalConsole] = None, adapter: Optional[GitHostAdapter] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)`.\n  - `active() -> bool`.\n  - `refuse_agent() -> None`.\n  - `roles(kind) -> List[str]` and `holders(kind) -> Dict[str, List[str]]`.\n  - `covering(kind, subject, subject_hash, folder) -> Optional[ApprovalRecord]`.\n  - `hash_of(text: str) -> str`: `\"sha256:\"` and the hexadecimal SHA-256 of the UTF-8 text.\n  - `event(record) -> str`.\n  - `line(record) -> str`, for example `release approved by rita (release-manager)`.\n  - `async approve(kind: ApprovalKind, subject: str, subject_hash: str, folder: Path) -> Optional[ApprovalRecord]`. It returns `None` without a team. Otherwise it refuses an agent, finds the person through the host account or the Git user, raises `SEApprovalNotNamed` (whose cause lists the named roles and whose action lists their holders by id) and appends the record to `folder/approvals.json`.\n\nErrors: `hscaffold.module.ticket.approval.exception`. It holds `SEApprovalError(SEError)` with `EXIT_CODE = ExitCode.FAILURE`, and `SEApprovalByAgent`, `SEApprovalCredentialMissing`, `SEApprovalNotInTeam`, `SEApprovalNotNamed`, `SEApprovalUnreadable` and `SEApprovalUnwritable`.\n\nModels:\n- `hscaffold.model.module.ticket.approval.enums.ApprovalKind` (`PLAN`, `PUSH`, `RELEASE`).\n- `hscaffold.model.module.ticket.approval.record.record.ApprovalRecord`, with `kind`, `subject`, `person`, `role`, `at`, `account`, and `subject_hash` under the alias `subject-hash`.",
    "wave": 6
  },
  {
    "id": "K18",
    "title": "README of module/ticket: approvals by the people named for them",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K11",
      "K12",
      "K13",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md"
    ],
    "brief": "Update `src/hscaffold/module/ticket/README.md` (TKT-29, the `readme` skill in `.claude/skills/readme/`) for the approvals of T6.11.\n\nCover:\n- the new `approval/` package (`ApprovalGuard`, `Approver`, `ApprovalFile`, `SEApprovalError` and its family);\n- how `hscaffold ticket approve` (`TicketGroupApproval`), the plan gate at the next run (`PlanApprovalGate`, now a coroutine) and the push gate (`PushApprovalGate`, now a coroutine) use it;\n- the agent refusal;\n- the identity from the host account, or `git config` as the fallback;\n- the refusal that lists the roles and their holders;\n- the `docs/tickets/<ID>/approvals.json` record;\n- the `PROGRESS.md` event `Plan approved by ana (lead) at <time> (graph <digest>)`;\n- that a project without a `team` section is unchanged.\n\nUpdate the Mermaid diagram with the approval step. Link UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md), BR-F9-03 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md), E-F9-04 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md), REQ-T03-07 (docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md) and REQ-T08-04 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md).\n\nWrite in British English, with no em dash. Do not draw or touch any `.graphify/` folder.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K19",
    "title": "README of module/board: the release approval",
    "agent": "doc-writer",
    "depends_on": [
      "K16"
    ],
    "files": [
      "src/hscaffold/module/board/README.md"
    ],
    "brief": "Update `src/hscaffold/module/board/README.md` (TKT-29, the `readme` skill in `.claude/skills/readme/`) for the change T6.11 made to `ReleaseFlow`:\n- a release now asks the approval of a person named in `team.approvers.release` before the suites (local) or after the confirmation (host);\n- the approval is recorded in `docs/releases/v<version>/approvals.json`;\n- it prints `release approved by <person> (<role>)`;\n- a refusal starts nothing.\n\nAdd the step to the release prose and its Mermaid diagram. Link UC-F9-05 (docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md), alternative 1c, and BR-F9-02 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md).\n\nOnly add lines; do not rewrite other sections. This README is also changed by T6.07 and T6.09, and a README is mergeable (D52, docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md). Write in British English, with no em dash. Do not draw or touch any `.graphify/` folder.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board` prints nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
