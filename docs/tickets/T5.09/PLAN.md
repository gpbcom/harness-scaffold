# 🎫 T5.09: Review and the person's push approval

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- [📝 UC-F5-07](../../specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)
- [📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)
- [📏 BR-F5-06 A ticket states nothing the specifications and the roadmap do not state](../../specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)
- [📏 BR-F5-10 Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [🗃️ E-F5-02 Plan and task](../../specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)
- [📌 REQ-T08-04 Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [🏗️ Architecture](../../technical/architecture.md#managed-files-and-the-orchestrator)
- [🖥️ S-F5-02 Plan view](../../specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md)
- [📏 BR-F9-02](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)
<!-- /ticket:specs -->

## 📑 Summary

T5.09 is planned as 15 tasks in 7 waves. Wave 1 has seven test-writer tasks (K01 to K07), one per behaviour:
- the review models
- the push approval gate and the Push line of PLAN.md
- the files the review writes: review-findings.json, REVIEW.md, the follow-ups in PROGRESS.md and the diff
- the reviewer agent call, where an assumption that contradicts the specifications is blocking
- the review flow: one full review, fix rounds, confirm-only re-runs, the stop
- the fix round
- the wiring into `hscaffold ticket run`

Each implementer task depends on its tests and shares their interface word for word:
- K08: the Pydantic models in `model/module/ticket/review/`
- K09: `PushApprovalGate` in `module/ticket/push/approval/` and the push-line methods of `TicketPlanFile`
- K10: `ReviewRecordFile`, `ReviewNoteFile`, `ReviewDiff`, the review errors and the Follow-ups section of `TicketProgressFile`
- K11: `ReviewAgent` and its prompt templates
- K12: `ReviewFixRound`
- K13: `TicketReview`
- K14: `TicketRun`, which now refuses a run while the Push line says awaiting, refuses an approval written by an agent, and ends a complete ticket with the review and `**Push:** 🟡 Awaiting code review`, committing nothing

A last doc-writer task (K15) updates the READMEs of `module/ticket`, `model/module/ticket` and `conf`.

No task touches a file another open ticket holds (T5.26, T6.08). That includes `harness.yaml`'s model, so the fix-round limit is a ClassVar and not a configuration key. No task touches `.graphify/` or `docs/specs/`.

The relayed request to claim all tickets was addressed to the coordinator, not to the planner. It is not acted on here.

## 🧐 Assumptions

- The commands `hscaffold ticket diff` and `hscaffold ticket review <ID> --start|--end`, the key `tickets.fix-rounds-max` and the file name `review-findings.json` are Proposed in the specifications and are not named in the roadmap row. The ticket builds the review and the push gate the row names, and treats those as conservative extras to settle in the plan.
- Who may approve (`team.approvers`, [BR-F9-02](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)) belongs to P6, so the gate here refuses only an approval written by an agent.
- Until review lenses exist (T5.21), the review runs the single `default` lens, the specifications, as UC-F5-06 states.
- The `tickets.push-approval` key (default `true`, Proposed) is not built unless the plan needs it.
- The roadmap row gives T5.09 only the areas `module/ticket/review/` and `module/ticket/push/approval/` and their tests. Meeting criteria 2 and 6 through `hscaffold ticket run` also needs changes outside those areas, none held by an open ticket:
- `TicketRun` in `module/ticket/run/run.py`
- the Push line methods of `TicketPlanFile`, the one class that owns `PLAN.md`
- the Follow-ups section of `TicketProgressFile`, the one class that owns `PROGRESS.md`
- the review models in `model/module/ticket/review/`, where D37 places models
- the stand-in worker of `tests/module/ticket/run/`, which now answers the reviewer with an approval by default

T5.10, in the same sprint, will also change `run.py`, so the start rule may have the two tickets wait for each other.
- The fix-round limit is a ClassVar, `TicketReview.FIX_ROUNDS_MAX = 2`, the Proposed default of UC-F5-06. The Proposed key `tickets.fix-rounds-max` is not built: the harness.yaml model belongs to T6.08, which is open.
- `tickets.push-approval` is not built: the gate is always on.

`hscaffold ticket diff` and `hscaffold ticket review --start|--end` (Proposed) are not built. The awaiting message names the line to change and `hscaffold ticket run <ID>` only.
- An approval counts as written by an agent in two cases:
- the process reading it was started for an agent (`HSCAFFOLD_AGENT` set and not empty, as `BoardRelease` and `RuleAddition` already read it);
- the Push line already says Approved when the completing run is about to write the awaiting line, so it was written while the run's agents worked.

Both are refused, logged at ERROR and recorded in `PROGRESS.md`. Who may approve (`team.approvers`, BR-F9-02) belongs to P6.
- A person's approval of a complete ticket keeps the approval line. The run then runs no agent, commits nothing and ends with success. The commit and the pull request are T5.10.
- The review runs at the end of `hscaffold ticket run`, after the waves. The done check of T5.08 is run inside each fix round, not before the first review, because the run did not run it before (T5.07). The explainer and `EXPLAIN.md`/`IMPLEMENTATION.md` (UC-F5-06 step 5) are not part of T5.09's row.
- Fix routing is the simplest possible: a finding goes to the first task in plan order whose files hold its file. A finding with no file, or with no owner, stays blocking until the confirm review. Fix routing, retries and the verdict file are T5.24.
- Until review lenses exist (T5.21), a single reviewer runs with the `specifications` lens. Each finding still carries its lens, so later merged lists keep it.
- The reviewer's answer is one JSON object, `verdict` plus `findings`. A verdict that contradicts its findings (`approve` with a blocking finding, or `changes` with none) counts as no structured verdict and is asked once more (UC-F5-06 error flow 3).
- The review prompts and the `REVIEW.md` template are Markdown in `src/hscaffold/conf/templates/ticket/review/`, the only place Markdown may live. Their headings use existing entries of the document icon list. Nothing is added to `conf/app.yaml`.
- The relayed request to claim all tickets and plan the parallel ones first was addressed to the coordinator, not to this planner. No action is taken on it here (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08), [K09](#k09) | 2 of 2 |
| 3 | [K10](#k10) | 1 of 1 |
| 4 | [K11](#k11), [K12](#k12) | 2 of 2 |
| 5 | [K13](#k13) | 1 of 1 |
| 6 | [K14](#k14) | 1 of 1 |
| 7 | [K15](#k15) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Write the tests of the review models | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K02](#k02) Write the tests of the push approval gate and the Push line | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Write the tests of the files the review writes | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K04](#k04) Write the tests of the reviewer agent call | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K05](#k05) Write the tests of the review flow | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Write the tests of the fix round | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K07](#k07) Write the tests of the run that ends awaiting the code review | 🧪 test-writer | none | [K14](#k14) |
| 2 | [K08](#k08) Write the review models | 🐍 implementer | [K01](#k01) | [K10](#k10), [K11](#k11), [K12](#k12), [K15](#k15) |
| 2 | [K09](#k09) Build the push approval gate and the Push line of the plan | 🐍 implementer | [K02](#k02) | [K14](#k14), [K15](#k15) |
| 3 | [K10](#k10) Build the files the review writes | 🐍 implementer | [K03](#k03), [K08](#k08) | [K11](#k11), [K12](#k12), [K13](#k13), [K15](#k15) |
| 4 | [K11](#k11) Build the reviewer agent call and its prompts | 🐍 implementer | [K04](#k04), [K08](#k08), [K10](#k10) | [K13](#k13), [K15](#k15) |
| 4 | [K12](#k12) Build the fix round of the review | 🐍 implementer | [K06](#k06), [K08](#k08), [K10](#k10) | [K14](#k14), [K15](#k15) |
| 5 | [K13](#k13) Build the review flow of a ticket | 🐍 implementer | [K05](#k05), [K10](#k10), [K11](#k11) | [K14](#k14), [K15](#k15) |
| 6 | [K14](#k14) Wire the review and the push gate into the ticket run | 🐍 implementer | [K07](#k07), [K09](#k09), [K12](#k12), [K13](#k13) | [K15](#k15) |
| 7 | [K15](#k15) Update the READMEs of the ticket module, its models and conf | 📝 doc-writer | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Write the tests of the review models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Write the tests of the push approval gate and the Push line"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Write the tests of the files the review writes"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Write the tests of the reviewer agent call"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Write the tests of the review flow"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Write the tests of the fix round"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Write the tests of the run that ends awaiting the code review"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Write the review models"]:::implementer
    K09["K09 · 🐍 implementer<br/>Build the push approval gate and the Push line of the plan"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Build the files the review writes"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Build the reviewer agent call and its prompts"]:::implementer
    K12["K12 · 🐍 implementer<br/>Build the fix round of the review"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K13["K13 · 🐍 implementer<br/>Build the review flow of a ticket"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Wire the review and the push gate into the ticket run"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K15["K15 · 📝 doc-writer<br/>Update the READMEs of the ticket module, its models and conf"]:::doc_writer
  end
  K01 --> K08
  K02 --> K09
  K03 --> K10
  K08 --> K10
  K04 --> K11
  K08 --> K11
  K10 --> K11
  K06 --> K12
  K08 --> K12
  K10 --> K12
  K05 --> K13
  K10 --> K13
  K11 --> K13
  K07 --> K14
  K09 --> K14
  K12 --> K14
  K13 --> K14
  K08 --> K15
  K09 --> K15
  K10 --> K15
  K11 --> K15
  K12 --> K15
  K13 --> K15
  K14 --> K15
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Write the tests of the review models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/model/module/ticket/review/test_enums.py`
- `tests/model/module/ticket/review/finding/test_finding.py`
- `tests/model/module/ticket/review/answer/test_answer.py`
- `tests/model/module/ticket/review/record/test_record.py`

**Done when:** The four test files exist and are collected by `uv run pytest tests/model/module/ticket/review --collect-only -q`, where the only errors are imports of the modules the interface names. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the three Pydantic models of a ticket review and of their enums, before the code exists, on the interface below. Per the review use case [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), the reviewer returns approve or changes, and each finding is either blocking or a follow-up. `review-findings.json` holds the blocking findings left by a stop and the follow-ups. Where the models sit follows [the repository layout](docs/specs/03-technical/repository-layout.md) (D37, D38: the enum values and JSON keys are kebab-case).

- `test_enums.py`: one `TestEnums` class. Check every member's value and that each enum is `@unique`.
- Each model gets a `Test<Model>` class with the six tests `AGENT.md` names: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Add the specific cases below, each asserting its exact exception with `pytest.raises`:
  - a blank text
  - a line of 0, or a `bool` as the line
  - a line without a file
  - an unknown severity
  - an `approve` answer holding a blocking finding, and a `changes` answer with no blocking finding
  - a follow-up placed in `blocking`, or a blocking finding placed in `follow-ups`
  - `blocked` that is true only when a blocking finding is left
  - `follow-ups` written with its kebab-case alias by `model_dump(by_alias=True)`
- Tests follow `AGENT.md` "Tests": sentence names, no `__init__.py`, no mocks.

Interface (the tests and the code meet on it): Package hscaffold.model.module.ticket.review (models only: they import only hscaffold.model and hscaffold.core.exception, and never log).

Module hscaffold.model.module.ticket.review.enums (each enum a @unique StrEnum, sorted by name):
- class FindingSeverity(StrEnum): BLOCKING = "blocking"; FOLLOW_UP = "follow-up"
- class ReviewDecision(StrEnum): APPROVE = "approve"; CHANGES = "changes"
- class ReviewMode(StrEnum): CONFIRM = "confirm"; FULL = "full"

Module hscaffold.model.module.ticket.review.finding.finding:
class ReviewFinding(BaseModel)  # model_config extra="forbid", frozen=True
  LINE_MIN: ClassVar[int] = 1
  LENS_DEFAULT: ClassVar[str] = "specifications"
  lens: str = "specifications"  # stripped, not empty; None becomes the default
  severity: FindingSeverity  # a value of the enum, else refused
  file: Optional[str] = None  # stripped, not empty when given, written with "/"
  line: Optional[int] = None  # >= LINE_MIN, bool refused, needs a file
  text: str  # stripped, not empty
  @property def blocking(self) -> bool  # True when severity is BLOCKING
Package hscaffold.model.module.ticket.review.finding.exception re-exports, in a sorted __all__, from review_finding_exceptions.py:
  class SEInvalidReviewFindingException(SEInvalidModelException)
  class SEReviewFindingInvalidFile(SEInvalidReviewFindingException)
  class SEReviewFindingInvalidLens(SEInvalidReviewFindingException)
  class SEReviewFindingInvalidLine(SEInvalidReviewFindingException)
  class SEReviewFindingInvalidSeverity(SEInvalidReviewFindingException)
  class SEReviewFindingInvalidText(SEInvalidReviewFindingException)
  class SEReviewFindingLineWithoutFile(SEInvalidReviewFindingException)

Module hscaffold.model.module.ticket.review.answer.answer:
class ReviewAnswer(BaseModel)  # the structured answer of the reviewer; extra="forbid", frozen=True
  verdict: ReviewDecision
  findings: List[ReviewFinding] = []  # None becomes []
  model_validator(mode="after"): APPROVE with a blocking finding, or CHANGES with no blocking finding -> SEReviewAnswerVerdictMismatch
  @property def blocking(self) -> List[ReviewFinding]
  @property def follow_ups(self) -> List[ReviewFinding]
Package hscaffold.model.module.ticket.review.answer.exception re-exports, in a sorted __all__, from review_answer_exceptions.py:
  class SEInvalidReviewAnswerException(SEInvalidModelException)
  class SEReviewAnswerInvalidFindings(SEInvalidReviewAnswerException)
  class SEReviewAnswerInvalidVerdict(SEInvalidReviewAnswerException)
  class SEReviewAnswerVerdictMismatch(SEInvalidReviewAnswerException)

Module hscaffold.model.module.ticket.review.record.record:
class ReviewRecord(BaseModel)  # the content of tests-evidences/review-findings.json; extra="forbid", frozen=True, populate_by_name=True
  TICKET_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
  ROUNDS_MIN: ClassVar[int] = 0
  ticket: str  # matches TICKET_PATTERN
  mode: ReviewMode  # the mode of the last review
  rounds: int = 0  # the fix rounds done, >= ROUNDS_MIN, bool refused
  tree: Optional[str] = None  # the fingerprint of the diff the last review saw, not empty when given
  blocking: List[ReviewFinding] = []
  follow_ups: List[ReviewFinding] = Field(default=[], alias="follow-ups")
  model_validator(mode="after"): every entry of blocking is BLOCKING and every entry of follow_ups is FOLLOW_UP, else SEReviewRecordSeverityMismatch
  @property def blocked(self) -> bool  # True when blocking is not empty
Package hscaffold.model.module.ticket.review.record.exception re-exports, in a sorted __all__, from review_record_exceptions.py:
  class SEInvalidReviewRecordException(SEInvalidModelException)
  class SEReviewRecordInvalidBlocking(SEInvalidReviewRecordException)
  class SEReviewRecordInvalidFollowUps(SEInvalidReviewRecordException)
  class SEReviewRecordInvalidMode(SEInvalidReviewRecordException)
  class SEReviewRecordInvalidRounds(SEInvalidReviewRecordException)
  class SEReviewRecordInvalidTicket(SEInvalidReviewRecordException)
  class SEReviewRecordInvalidTree(SEInvalidReviewRecordException)
  class SEReviewRecordSeverityMismatch(SEInvalidReviewRecordException)
SEInvalidModelException is imported from hscaffold.core.exception.

### <a id="k02"></a>K02: Write the tests of the push approval gate and the Push line

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/push/approval/gate/helpers.py`
- `tests/module/ticket/push/approval/gate/test_check.py`
- `tests/module/ticket/push/approval/gate/test_await.py`
- `tests/module/ticket/push/approval/exception/test_ticket_push_errors.py`
- `tests/module/ticket/plan/document/test_approve.py`

**Done when:** The test files are collected by `uv run pytest tests/module/ticket/push/approval tests/module/ticket/plan/document/test_approve.py --collect-only -q`, where the only errors are imports of the modules the interface names. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the gate on the `**Push:**` line of `PLAN.md`, before the code exists, on the interface below. They follow:
- [📝 UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md): main flow, alternative flow 3, error flows 1 and 3
- [📏 BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md): its table of examples
- [🗃️ E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md): lifecycle step 4
- [📌 REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md): criterion 2, an approval written by an agent is refused and logged

Cases to cover:
- `test_check.py`:
  - With no Push line, `check` returns False.
  - On a complete ticket whose line says `**Push:** 🟡 Awaiting code review`, `check` raises `SETicketPushAwaiting`. Its cause names that line and the path of `PLAN.md`, its action names the approved line, its exit code is not `SUCCESS`, and nothing is committed (HEAD unchanged on a `SampleRepository` from `tests/core/git/sample_repository.py`).
  - On an incomplete ticket, the same line returns False.
  - An approval read in a process started for an agent (a `TerminalConsole(probe=ModeProbe(environment={"HSCAFFOLD_AGENT": "1"}))`) raises `SETicketPushRefused`, logs at ERROR (caplog) and records `REFUSED_EVENT` in `PROGRESS.md`.
  - An approval on an incomplete ticket is void: the line goes back to awaiting, `EARLY_EVENT` is recorded and False is returned.
  - A person's approval on a complete ticket returns True and records `APPROVED_EVENT` once over two checks.
- `test_await.py`:
  - `await_review` writes the awaiting line right after the plan line, records `AWAITING_EVENT`, prints `NEXT_STEP`, leaves `plan.approved()` and `plan.current()` unchanged, and commits nothing.
  - A Push line already set to Approved during the run counts as written by an agent: it is logged at ERROR, `REFUSED_EVENT` is recorded and the line is set back to awaiting.
  - With no `PLAN.md`, `SETicketPlanMissing` is raised.
- `test_ticket_push_errors.py`: the classes, their bases, their exit codes and the sorted `__all__`.
- `tests/module/ticket/plan/document/test_approve.py`: extend the existing class with tests of `push_awaiting_line`, `push_approved_line` and `write_push`. `write_push` puts the line right after the plan line, replaces an existing Push line, changes nothing else, and `push()` reads it back as `AWAITING CODE REVIEW` or `APPROVED`. Do not add a file to `tests/module/ticket/plan/document/`: that folder is at the five-file limit.

Use `write_approved_plan` and `TICKET` of `tests/module/ticket/run/helpers.py`, and write `harness.yaml` as the existing tests of `tests/module/ticket/plan/approval/test_gate.py` do. Shared fixtures and helpers go in `gate/helpers.py`.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.document.document, class TicketPlanFile (existing; this ticket adds):
  PUSH_AWAITING_WORD: ClassVar[str] = "Awaiting code review"
  def push_awaiting_line(self) -> str  # "**Push:** 🟡 Awaiting code review": PUSH_PREFIX + " " + self.icons.badge(AWAITING_ENTRY, PUSH_AWAITING_WORD)
  def push_approved_line(self) -> str  # "**Push:** 🟢 Approved": PUSH_PREFIX + " " + self.icons.badge(APPROVED_ENTRY, APPROVED_WORD)
  def write_push(self, line: str) -> None  # writes the line right after the plan status line, replacing any line that starts with PUSH_PREFIX, and changes nothing else; approved(), current() and digest() are unchanged
  (existing, unchanged) def push(self) -> str  # "-" with no push line, else its words in capitals: "AWAITING CODE REVIEW", "APPROVED"

Package hscaffold.module.ticket.push.approval.exception re-exports, in a sorted __all__: SETicketPushAwaiting, SETicketPushError, SETicketPushRefused.
Module hscaffold.module.ticket.push.approval.exception.ticket_push_errors:
  class SETicketPushError(SETicketError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE  # base of every push approval error
  class SETicketPushAwaiting(SETicketPushError): EXIT_CODE = ExitCode.FAILURE  # the run started while the Push line awaits the code review
  class SETicketPushRefused(SETicketPushError): EXIT_CODE = ExitCode.FAILURE  # an approval written by an agent
  (SETicketError from hscaffold.module.ticket.exception; ExitCode from hscaffold.core.exception.enums; errors are built as Error(cause: str, action: str) like every SEError)

Module hscaffold.module.ticket.push.approval.gate:
class PushApprovalGate(TicketFlow)  # TicketFlow from hscaffold.module.ticket.flow
  AGENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_AGENT"  # set, not empty, in a process started for an agent; read from self.console.probe.environment
  AWAITING_EVENT: ClassVar[str] = "Push awaiting code review"
  APPROVED_EVENT: ClassVar[str] = "Push approved"
  EARLY_EVENT: ClassVar[str] = "Push approval void: written before every task was integrated"
  REFUSED_EVENT: ClassVar[str] = "Push approval refused: written by an agent"
  NEXT_STEP: ClassVar[str] = "Review the code of {ticket}, then write {line} under the plan line of {path} and run: hscaffold ticket run {ticket}"
  def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
  def check(self, ticket_id: str, complete: bool) -> bool
    # complete: every task of the plan is integrated.
    # No Push line -> False.
    # Awaiting (or any text but APPROVED) and complete -> logs ERROR, raises SETicketPushAwaiting naming the line and PLAN.md. Not complete -> False.
    # APPROVED in an agent's process -> logs ERROR, records REFUSED_EVENT in PROGRESS.md, raises SETicketPushRefused.
    # APPROVED and not complete -> writes push_awaiting_line(), records EARLY_EVENT, logs WARNING, returns False.
    # APPROVED and complete -> records APPROVED_EVENT unless it is the last push event already, returns True.
    # Raises: SETicketIdInvalid, SETicketPlanMissing, SETicketPushAwaiting, SETicketPushRefused.
  def await_review(self, ticket_id: str) -> None
    # A Push line already APPROVED here was written during the run, so by an agent: logs ERROR and records REFUSED_EVENT.
    # Then writes push_awaiting_line() through TicketPlanFile.write_push, records AWAITING_EVENT and prints NEXT_STEP through the console. Never commits or pushes.
    # Raises: SETicketIdInvalid, SETicketPlanMissing (no PLAN.md).
Events are written through TicketProgressFile(folder).add_event (hscaffold.module.ticket.progress.progress).

### <a id="k03"></a>K03: Write the tests of the files the review writes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/review/record/test_record.py`
- `tests/module/ticket/review/note/test_note.py`
- `tests/module/ticket/review/diff/test_diff.py`
- `tests/module/ticket/review/exception/test_ticket_review_errors.py`
- `tests/module/ticket/progress/test_follow_up.py`

**Done when:** The test files are collected by `uv run pytest tests/module/ticket/review/record tests/module/ticket/review/note tests/module/ticket/review/diff tests/module/ticket/review/exception tests/module/ticket/progress/test_follow_up.py --collect-only -q`, where the only errors are imports of the modules the interface names. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of what the review reads and writes, before the code exists, on the interface below. They follow [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): its postconditions, `Files written`, and error flow 2 (a missing or unparsable findings file counts as no open finding, acceptance criterion 3).

- `record/test_record.py`:
  - `ReviewRecordFile.read()` returns None for a missing file, a file that is not JSON, and a file the model refuses, logging a WARNING.
  - `write` then `read` round-trips a record with one blocking finding and one follow-up.
  - The file is `tests-evidences/review-findings.json` in the ticket folder, with kebab-case keys (`follow-ups`), and is created with its folder.
- `note/test_note.py`: `ReviewNoteFile.write` writes `REVIEW.md` in the ticket folder. It names the ticket, the mode and the rounds, lists each follow-up text, says `None.` when there is no follow-up, and holds no `{{` left from the template.
- `diff/test_diff.py`, on a `SampleRepository` (`tests/core/git/sample_repository.py`):
  - `text` shows the change of a tracked own file and the whole of a new untracked own file.
  - It leaves out a changed file that is not an own file.
  - It returns `NO_CHANGE` when nothing changed.
  - It stages and commits nothing (index and HEAD unchanged).
  - `fingerprint` is the same for the same text and differs for another.
- `exception/test_ticket_review_errors.py`: the classes, their bases, their exit codes and the sorted `__all__`.
- `tests/module/ticket/progress/test_follow_up.py` (class `TestTicketProgressFileFollowUps`):
  - `add_follow_ups` writes a Follow-ups section after Events and adds none twice.
  - `follow_ups` reads them back.
  - The assumptions and events stay as they were.
  - The heading carries the `follow-ups` icon of the document icon list.

Tests use `tmp_path`, real files and real Git, and no mocks.

Interface (the tests and the code meet on it): Package hscaffold.module.ticket.review.exception re-exports, in a sorted __all__: SETicketReviewBlocked, SETicketReviewError, SETicketReviewFixFailed, SETicketReviewNoVerdict.
Module hscaffold.module.ticket.review.exception.ticket_review_errors:
  class SETicketReviewError(SETicketError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE  # base of every review error
  class SETicketReviewBlocked(SETicketReviewError): EXIT_CODE = ExitCode.FAILURE  # blocking findings are left after the fix rounds
  class SETicketReviewFixFailed(SETicketReviewError): EXIT_CODE = ExitCode.FAILURE  # a fix round's worker failed or its done check did not pass
  class SETicketReviewNoVerdict(SETicketReviewError): EXIT_CODE = ExitCode.FAILURE  # the reviewer gave no structured verdict twice
  (SETicketError from hscaffold.module.ticket.exception; ExitCode from hscaffold.core.exception.enums; built as Error(cause: str, action: str))

Module hscaffold.module.ticket.review.record.record:
class ReviewRecordFile
  FOLDER: ClassVar[str] = "tests-evidences"
  FILE_NAME: ClassVar[str] = "review-findings.json"
  def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None  # folder: the ticket folder; self.path = folder / FOLDER / FILE_NAME
  def read(self) -> Optional[ReviewRecord]  # None (WARNING logged) when missing, unreadable, not JSON or refused by ReviewRecord
  def write(self, record: ReviewRecord) -> None  # JSON of record.model_dump(mode="json", by_alias=True), indent 2, ensure_ascii=False, a line end at the end; creates the folder

Module hscaffold.module.ticket.review.note.note:
class ReviewNoteFile
  FILE_NAME: ClassVar[str] = "REVIEW.md"
  TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("ticket", "review")
  TEMPLATE_FILE: ClassVar[str] = "note.md"  # src/hscaffold/conf/templates/ticket/review/note.md, placeholders {{ticket}}, {{mode}}, {{rounds}}, {{follow-ups}}
  NONE: ClassVar[str] = "None."
  def __init__(self, folder: Path, text_file: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None  # self.path = folder / FILE_NAME
  def render(self, record: ReviewRecord) -> str
  def write(self, record: ReviewRecord) -> None

Module hscaffold.module.ticket.review.diff.diff:
class ReviewDiff
  NO_CHANGE: ClassVar[str] = "No change."
  def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None  # GitProcess from hscaffold.core.git.process.process, a new one when None
  def fingerprint(self, text: str) -> str  # hexadecimal SHA-256 of the text
  async def text(self, own_files: Sequence[str]) -> str  # the diff against HEAD of the own files (a path ending in "/" is a folder): tracked changes, then each new untracked file in full as an added file; NO_CHANGE when empty; never stages, commits or changes the tree

Module hscaffold.module.ticket.progress.progress, class TicketProgressFile (existing; this ticket adds):
  FOLLOW_UPS: ClassVar[str] = "## Follow-ups"
  FOLLOW_UPS_ENTRY: ClassVar[str] = "follow-ups"
  def follow_ups(self) -> List[str]  # the bullets of the Follow-ups section, empty when absent
  def add_follow_ups(self, follow_ups: List[str]) -> None  # one bullet each, none twice, a line break becoming a space; the section is created after Events

Models used (hscaffold.model.module.ticket.review): ReviewRecord(ticket: str, mode: ReviewMode, rounds: int = 0, tree: Optional[str] = None, blocking: List[ReviewFinding] = [], follow_ups alias "follow-ups": List[ReviewFinding] = [], property blocked -> bool) in record.record; ReviewFinding(lens: str = "specifications", severity: FindingSeverity, file: Optional[str] = None, line: Optional[int] = None, text: str) in finding.finding; enums FindingSeverity(BLOCKING="blocking", FOLLOW_UP="follow-up") and ReviewMode(CONFIRM="confirm", FULL="full") in enums.

### <a id="k04"></a>K04: Write the tests of the reviewer agent call

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/review/agent/stand_in_reviewer.py`
- `tests/module/ticket/review/agent/test_agent.py`

**Done when:** `uv run pytest tests/module/ticket/review/agent --collect-only -q` collects the tests, where the only errors are imports of the modules the interface names. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `ReviewAgent`, the call that asks the reviewer agent for a structured verdict, before the code exists, on the interface below. They follow:
- [📝 UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): main flow steps 1 to 3, error flow 3, `AI involvement` (the reviewer is read-only), acceptance criteria 5 and 6
- [📏 BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md): an assumption that contradicts the specifications is blocking
- [📏 BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md): the reviewer is the `reviewer` agent kind

`stand_in_reviewer.py` holds one class, a stand-in AI tool built on the `StandInAiToolAdapter` that `tests/module/ticket/run/stand_in_worker.py` uses. It starts a real process that answers, in turn, each JSON answer of a scripted list, and keeps every request it got.

Cases:
- A full review fills `full.md`, a confirm review fills `confirm.md`. The prompt holds `Agent: reviewer`, `Task: review`, the ticket ID, the diff, each assumption given and, for a confirm review, each open finding's text.
- The prompt says that an assumption contradicting the specifications is a blocking finding.
- The request runs the `reviewer` kind with only read-only tools.
- A scripted answer with one blocking and one follow-up finding gives a `ReviewAnswer` with one of each.
- A stand-in that marks a contradicting assumption as blocking gives a blocking finding (criterion 5).
- A first answer that is not a valid verdict is asked once more, and the second answer is used.
- Two invalid answers raise `SETicketReviewNoVerdict` with an ERROR log, and no approval is returned.
- `values` returns exactly the placeholder keys of the interface.

Write `harness.yaml` in `tmp_path` as the tests of `tests/module/ticket/run/` do.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.review.agent.agent:
class ReviewAgent
  TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("ticket", "review")
  FULL_FILE: ClassVar[str] = "full.md"  # src/hscaffold/conf/templates/ticket/review/full.md
  CONFIRM_FILE: ClassVar[str] = "confirm.md"  # src/hscaffold/conf/templates/ticket/review/confirm.md
  ATTEMPTS_MAX: ClassVar[int] = 2
  def __init__(self, root: Path, agent: Optional[TicketAgent] = None, logger: Optional[Logger] = None) -> None  # TicketAgent from hscaffold.module.ticket.agent.agent, TicketAgent(root) when None
  def values(self, ticket_id: str, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> Dict[str, str]  # keys exactly: "ticket", "ticket-file" (docs/tickets/&lt;ID>/TICKET.md), "diff", "assumptions" (one "- " bullet each, "None." when empty), "findings" (one "- " bullet per finding with its file and text, "None." when empty)
  async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer
    # Runs AgentKind.REVIEWER through TicketAgent.ask(config, AgentKind.REVIEWER, ticket_id, &lt;template of mode>, values) (TicketAgent gives the read-only tools).
    # An answer refused by ReviewAnswer.model_validate (SEInvalidReviewAnswerException) or SETicketAgentAnswerInvalid is asked once more, at most ATTEMPTS_MAX attempts in all.
    # Then logs ERROR and raises SETicketReviewNoVerdict.
    # Raises: SETicketReviewNoVerdict, SETicketToolMissing.
The templates full.md and confirm.md start with the lines "Agent: reviewer", "Ticket: {{ticket}}", "Task: review". They use the placeholders {{ticket}}, {{ticket-file}}, {{diff}}, {{assumptions}}, {{findings}} and say:
- that an assumption contradicting the specifications is a blocking finding;
- what is blocking (wrong behaviour, safety, an unmet criterion, a rule violation that breaks the checks) and what is a follow-up (everything else, and when in doubt);
- that the answer is one JSON object {"verdict": "approve"|"changes", "findings": [{"lens", "severity": "blocking"|"follow-up", "file", "line", "text"}]}.
confirm.md asks only whether each listed finding is fixed, and returns those still open as blocking.

Types used: HarnessConfig from hscaffold.model.core.config.harness.config.config; AgentKind from hscaffold.model.extension.adapter.ai.run.enums; ReviewMode from hscaffold.model.module.ticket.review.enums; ReviewFinding from hscaffold.model.module.ticket.review.finding.finding; ReviewAnswer (verdict: ReviewDecision, findings: List[ReviewFinding], properties blocking and follow_ups) from hscaffold.model.module.ticket.review.answer.answer; SEInvalidReviewAnswerException from hscaffold.model.module.ticket.review.answer.exception; SETicketReviewNoVerdict from hscaffold.module.ticket.review.exception; SETicketAgentAnswerInvalid and SETicketToolMissing from hscaffold.module.ticket.exception.

### <a id="k05"></a>K05: Write the tests of the review flow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/review/review/helpers.py`
- `tests/module/ticket/review/review/stand_in_agent.py`
- `tests/module/ticket/review/review/test_round.py`
- `tests/module/ticket/review/review/test_confirm.py`
- `tests/module/ticket/review/review/test_stop.py`

**Done when:** `uv run pytest tests/module/ticket/review/review --collect-only -q` collects the tests, where the only errors are imports of the modules the interface names. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `TicketReview`, the step that reviews a ticket until no blocking finding is left, before the code exists, on the interface below. They follow:
- [📝 UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): main flow, alternative flows 1 and 2, error flows 1 and 2, postconditions, criteria 1 to 4
- [📏 BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)
- TICKET.md criteria 1, 3 and 4

The stand-ins, with no mocks:
- `stand_in_agent.py`: one class, a subclass of `ReviewAgent` whose `review` returns scripted `ReviewAnswer`s in turn and keeps each (mode, findings) it was called with.
- `helpers.py`:
  - builds a `SampleRepository` (`tests/core/git/sample_repository.py`) with `harness.yaml` and an approved plan (`write_approved_plan` of `tests/module/ticket/run/helpers.py`);
  - gives a stand-in fixer, a small class whose `async def fix(findings)` records each call and returns the ids it fixed;
  - builds findings.

Cases:
- `test_round.py` (criterion 1): a reviewer that first answers `changes` with one blocking and one follow-up finding, then approves on confirm, gives one full review, then one fix round with only the blocking finding, then one confirm review with only that finding. The record has an empty blocking list. `REVIEW.md` exists. The follow-up is under Follow-ups of `PROGRESS.md` and does not hold the ticket. `review()` returns the record.
- `test_confirm.py`:
  - Criterion 3: with `review-findings.json` holding blocking findings, the first call is a confirm review on exactly those findings and no full review happens.
  - UC-F5-06 criterion 3: a missing or unparsable findings file gives a full review.
  - At most one full review per run.
- `test_stop.py`:
  - Criterion 4: blocking findings still open after `FIX_ROUNDS_MAX` rounds raise `SETicketReviewBlocked`. The findings file then holds them, `STOPPED_EVENT` is in `PROGRESS.md`, `REVIEW.md` is not written, and no second full review happens.
  - A `SETicketReviewNoVerdict` from the agent propagates and nothing is approved.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.review.review:
class TicketReview(TicketFlow)  # TicketFlow from hscaffold.module.ticket.flow
  FIX_ROUNDS_MAX: ClassVar[int] = 2
  FULL_EVENT: ClassVar[str] = "Review: full review"
  CONFIRM_EVENT: ClassVar[str] = "Review: confirm-only review of {count} blocking findings"
  APPROVED_EVENT: ClassVar[str] = "Review approved: {count} follow-ups"
  STOPPED_EVENT: ClassVar[str] = "Review stopped: {count} blocking findings left"
  def __init__(self, root: Path, ticket_id: str, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console: Optional[TerminalConsole] = None, agent: Optional[ReviewAgent] = None, diff: Optional[ReviewDiff] = None, logger: Optional[Logger] = None) -> None
    # agent: ReviewAgent(root) when None; diff: ReviewDiff(root) when None
  async def review(self) -> ReviewRecord
    # 1. ReviewRecordFile(folder).read(): a record with blocking findings starts a confirm review on them (CONFIRM_EVENT); else one full review (FULL_EVENT), at most once per run.
    # 2. Each review gets self.harness(), the diff of own_files (ReviewDiff.text), the assumptions of PROGRESS.md and the open blocking findings.
    # 3. While blocking findings are left and fewer than FIX_ROUNDS_MAX rounds were done: await fixer(blocking), then a confirm review of those findings only.
    # 4. Blocking left: writes ReviewRecord(mode, rounds, tree=fingerprint, blocking, follow-ups), records STOPPED_EVENT, logs ERROR, raises SETicketReviewBlocked.
    # 5. None left: writes the record with an empty blocking list, writes REVIEW.md (ReviewNoteFile), adds the follow-up texts to PROGRESS.md (add_follow_ups), records APPROVED_EVENT, returns the record.
    # Raises: SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketReviewBlocked, SETicketReviewFixFailed, SETicketReviewNoVerdict.

Collaborators (built by other tasks):
- hscaffold.module.ticket.review.agent.agent.ReviewAgent:
  __init__(self, root: Path, agent: Optional[TicketAgent] = None, logger: Optional[Logger] = None)
  async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer
- hscaffold.module.ticket.review.diff.diff.ReviewDiff:
  __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)
  def fingerprint(self, text: str) -> str
  async def text(self, own_files: Sequence[str]) -> str
- hscaffold.module.ticket.review.record.record.ReviewRecordFile(folder: Path): path is folder/tests-evidences/review-findings.json; read() -> Optional[ReviewRecord]; write(record) -> None
- hscaffold.module.ticket.review.note.note.ReviewNoteFile(folder: Path): path is folder/REVIEW.md; write(record: ReviewRecord) -> None
- hscaffold.module.ticket.progress.progress.TicketProgressFile: assumptions() -> List[str], events() -> List[str], add_event(text), follow_ups() -> List[str], add_follow_ups(List[str])
- hscaffold.module.ticket.review.exception: SETicketReviewBlocked, SETicketReviewError, SETicketReviewFixFailed, SETicketReviewNoVerdict
- models: ReviewRecord, ReviewFinding, ReviewAnswer, ReviewMode, ReviewDecision, FindingSeverity of hscaffold.model.module.ticket.review (record.record, finding.finding, answer.answer, enums)

### <a id="k06"></a>K06: Write the tests of the fix round

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/review/fix/test_fix.py`

**Done when:** `uv run pytest tests/module/ticket/review/fix --collect-only -q` collects the tests, where the only errors are imports of the modules the interface names. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `ReviewFixRound`, before the code exists, on the interface below. It sends the blocking findings only to the tasks that own their files, integrates their fixes, then runs the done check. It follows [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md) (alternative flow 1, `AI involvement`: fixers change only the files of the findings they own) and [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md).

Set up as `tests/module/ticket/run/run/test_waves.py` does: a `SampleRepository`, `write_approved_plan`, and `StandInWorkerAdapter` from `tests/module/ticket/run/stand_in_worker.py`. Integrate the plan once through `TicketRun` before the fix. For the done check, use a `DoneCheck` on the stand-in packs of `tests/module/ticket/done/check/` (`fixed_pack_set.py`, `stand_in_pack.py`).

Cases:
- `owners` maps a finding to the first task in plan order whose files hold its file, and leaves out (WARNING logged) a finding with no file or with no owner.
- `fix` runs only the owning task's worker once, with an instruction holding the finding's text, and integrates it. The fixed file is in the working tree and nothing is committed.
- It returns the fixed task ids.
- A passing done check lets it return. A failing one raises `SETicketReviewFixFailed`.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.review.fix.fix:
class ReviewFixRound
  INSTRUCTION: ClassVar[str] = "Fix these blocking review findings, and only them: {findings}"
  def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, load: TicketTestLoad, integration: TicketIntegration, done: Optional[DoneCheck] = None, logger: Optional[Logger] = None) -> None  # done: DoneCheck(root) when None
  def owners(self, findings: List[ReviewFinding]) -> Dict[str, List[ReviewFinding]]  # task id -> its findings; the owner is the first task in plan order whose files hold the finding's file; a finding with no file or no owner is left out with a WARNING
  async def fix(self, findings: List[ReviewFinding]) -> List[str]
    # For each owner: TaskWorkerFactory(root, ticket_id, task, adapter, load, instruction=INSTRUCTION.format(...)).create().execute().
    # Then await integration.integrate(ids), then await done.check(ticket_id); returns the fixed task ids.
    # Raises SETicketReviewFixFailed (ERROR logged) when a worker does not hand off or the done report has not passed.

Types used: PlanTask from hscaffold.model.engine.orchestrator.run.graph.task.task; AiToolAdapter from hscaffold.extension.adapter.ai.tool; TicketTestLoad from hscaffold.module.ticket.run.load.load; TicketIntegration from hscaffold.module.ticket.run.integration.integration (async integrate(task_ids: List[str]) -> Dict[str, List[str]]); TaskWorkerFactory from hscaffold.module.ticket.run.worker.factory.factory; DoneCheck from hscaffold.module.ticket.done.check.check (async check(ticket_id, own_files=None) -> DoneReport, property passed); ReviewFinding from hscaffold.model.module.ticket.review.finding.finding; SETicketReviewFixFailed from hscaffold.module.ticket.review.exception.

### <a id="k07"></a>K07: Write the tests of the run that ends awaiting the code review

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/run/run/test_push.py`
- `tests/module/ticket/run/stand_in_worker.py`
- `tests/module/ticket/run/helpers.py`

**Done when:** `uv run pytest tests/module/ticket/run/run/test_push.py --collect-only -q` collects the tests, where the only errors are imports of the modules the interface names. `uv run pytest tests/module/ticket/run -n 2 --deselect tests/module/ticket/run/run/test_push.py` still passes with the changed stand-in. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `hscaffold ticket run` with the review and the push gate wired in, before the code exists, on the interface below. They follow:
- [📝 UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md): criteria 1, 2 and 5, alternative flow 3
- [📏 BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)
- [📝 UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): step 6
- [📌 REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- TICKET.md criteria 2, 6 and 7

Changes to the stand-ins:
- `stand_in_worker.py`: change the default step of `WORKER_SCRIPT` so that an agent named `reviewer` (prompt line `Agent: reviewer`, task `review`) answers `{"verdict": "approve", "findings": []}` unless the scenario scripts other answers for the key `review`. Every existing test of `tests/module/ticket/run/` must still pass unchanged.
- `helpers.py`: add only what the new tests share.

Cases in `test_push.py`, class `TestTicketRunPush`, on a `SampleRepository` as `test_waves.py` does:
- Criterion 2: a complete run ends with `ExitCode.SUCCESS`, HEAD unchanged, nothing staged, `PLAN.md` holding `**Push:** 🟡 Awaiting code review` right after the plan line, and `REVIEW.md` and `tests-evidences/review-findings.json` written.
- Criterion 6: a second `execute()` while the line still says awaiting raises `SETicketPushAwaiting`, whose cause names the line. Its exit code is not `SUCCESS`, HEAD is unchanged and no worker or reviewer runs again.
- An approval written before every task is integrated does not count: the run works its waves and ends awaiting again.
- Criterion 7: with the line set to Approved and `HSCAFFOLD_AGENT` set in the console's `ModeProbe` environment, `SETicketPushRefused` is raised and `PROGRESS.md` records the refusal.
- With a person's approval on a complete ticket, the run keeps the approval line, runs no agent, commits nothing and ends with `SUCCESS`.
- A reviewer that keeps a blocking finding past the fix rounds makes the run raise `SETicketReviewBlocked`, with no Push line written.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.run.run, class TicketRun(AsyncRunnable) (existing; constructor and factory unchanged: TicketRun(root, ticket_id, console=None, adapter=None, load=None, limit=None, logger=None)). This ticket adds:
  push_approved: bool  # attribute, False until initialize reads a person's approval of a complete ticket
  async def initialize(self) -> None
    # After the journal and the clean-up of the worktrees, calls PushApprovalGate(root, console).check(identifier, complete=&lt;every plan task integrated>) and keeps its result in push_approved.
    # Raises, besides the existing errors: SETicketPushAwaiting, SETicketPushRefused.
  async def run(self) -> None
    # push_approved: runs no wave and no review, keeps the approval, prints DONE_LINE, exit_code SUCCESS, commits nothing.
    # Else, after the waves: await TicketReview(root, ticket_id, own_files, ReviewFixRound(root, ticket_id, plan_tasks, adapter, load, integration).fix, console).review(), then PushApprovalGate(root, console).await_review(ticket_id), then DONE_LINE and SUCCESS.
    # Raises: SETicketReviewBlocked, SETicketReviewFixFailed, SETicketReviewNoVerdict.

Used:
- hscaffold.module.ticket.push.approval.gate.PushApprovalGate(root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) with:
  AGENT_VARIABLE = "HSCAFFOLD_AGENT"
  REFUSED_EVENT = "Push approval refused: written by an agent"
  AWAITING_EVENT = "Push awaiting code review"
  def check(self, ticket_id: str, complete: bool) -> bool
  def await_review(self, ticket_id: str) -> None
- hscaffold.module.ticket.push.approval.exception: SETicketPushAwaiting, SETicketPushError, SETicketPushRefused (EXIT_CODE ExitCode.FAILURE)
- hscaffold.module.ticket.review.review.TicketReview(root, ticket_id, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console=None, agent=None, diff=None, logger=None); async review() -> ReviewRecord
- hscaffold.module.ticket.review.fix.fix.ReviewFixRound(root, ticket_id, tasks, adapter, load, integration, done=None, logger=None); async fix(findings) -> List[str]
- hscaffold.module.ticket.review.exception: SETicketReviewBlocked, SETicketReviewFixFailed, SETicketReviewNoVerdict
- hscaffold.module.ticket.plan.document.document.TicketPlanFile: push() -> str, push_awaiting_line() -> str, push_approved_line() -> str, write_push(line: str) -> None
- hscaffold.core.terminal.output.mode.mode.ModeProbe(environment: Optional[Mapping[str, str]] = None, ...); TerminalConsole(probe=...)

### <a id="k08"></a>K08: Write the review models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K10](#k10), [K11](#k11), [K12](#k12), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/review/__init__.py`
- `src/hscaffold/model/module/ticket/review/enums.py`
- `src/hscaffold/model/module/ticket/review/finding/__init__.py`
- `src/hscaffold/model/module/ticket/review/finding/finding.py`
- `src/hscaffold/model/module/ticket/review/finding/exception/__init__.py`
- `src/hscaffold/model/module/ticket/review/finding/exception/review_finding_exceptions.py`
- `src/hscaffold/model/module/ticket/review/answer/__init__.py`
- `src/hscaffold/model/module/ticket/review/answer/answer.py`
- `src/hscaffold/model/module/ticket/review/answer/exception/__init__.py`
- `src/hscaffold/model/module/ticket/review/answer/exception/review_answer_exceptions.py`
- `src/hscaffold/model/module/ticket/review/record/__init__.py`
- `src/hscaffold/model/module/ticket/review/record/record.py`
- `src/hscaffold/model/module/ticket/review/record/exception/__init__.py`
- `src/hscaffold/model/module/ticket/review/record/exception/review_record_exceptions.py`

**Done when:** `uv run pytest tests/model/module/ticket/review -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/ticket/review` and `uv run mypy src/hscaffold/model/module/ticket/review` print no error.

**Brief:**

Write the Pydantic models of a ticket review on the interface below, until the tests of K01 in `tests/model/module/ticket/review/` pass. They serve the review use case [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md):
- the reviewer's verdict, approve or changes;
- findings that are blocking or follow-up, each naming its lens;
- `review-findings.json`, which keeps the blocking findings of a stop and the follow-ups.

Follow `AGENT.md` "Pydantic models":
- every field has a `Field(description=...)` and its `validate_<field>` (`mode="before"`, no `@classmethod`) raising its own exception;
- `None` becomes the default, `bool` is refused for numbers, strings are stripped and empty ones refused;
- `extra="forbid"`, `frozen=True`.

The models import only `hscaffold.model` and `hscaffold.core.exception`, and never log (D37). The exceptions are grouped as the interface says, each package's `__init__.py` re-exporting them in a sorted `__all__`. Enum values and JSON keys are kebab-case (D38), and each enum is `@unique` with its members under `Attributes:`. Mirror the T5.08 models in `src/hscaffold/model/module/ticket/done/` for the shape. Folders follow [the repository layout](docs/specs/03-technical/repository-layout.md).

Interface (the tests and the code meet on it): Package hscaffold.model.module.ticket.review (models only: they import only hscaffold.model and hscaffold.core.exception, and never log).

Module hscaffold.model.module.ticket.review.enums (each enum a @unique StrEnum, sorted by name):
- class FindingSeverity(StrEnum): BLOCKING = "blocking"; FOLLOW_UP = "follow-up"
- class ReviewDecision(StrEnum): APPROVE = "approve"; CHANGES = "changes"
- class ReviewMode(StrEnum): CONFIRM = "confirm"; FULL = "full"

Module hscaffold.model.module.ticket.review.finding.finding:
class ReviewFinding(BaseModel)  # model_config extra="forbid", frozen=True
  LINE_MIN: ClassVar[int] = 1
  LENS_DEFAULT: ClassVar[str] = "specifications"
  lens: str = "specifications"  # stripped, not empty; None becomes the default
  severity: FindingSeverity  # a value of the enum, else refused
  file: Optional[str] = None  # stripped, not empty when given, written with "/"
  line: Optional[int] = None  # >= LINE_MIN, bool refused, needs a file
  text: str  # stripped, not empty
  @property def blocking(self) -> bool  # True when severity is BLOCKING
Package hscaffold.model.module.ticket.review.finding.exception re-exports, in a sorted __all__, from review_finding_exceptions.py:
  class SEInvalidReviewFindingException(SEInvalidModelException)
  class SEReviewFindingInvalidFile(SEInvalidReviewFindingException)
  class SEReviewFindingInvalidLens(SEInvalidReviewFindingException)
  class SEReviewFindingInvalidLine(SEInvalidReviewFindingException)
  class SEReviewFindingInvalidSeverity(SEInvalidReviewFindingException)
  class SEReviewFindingInvalidText(SEInvalidReviewFindingException)
  class SEReviewFindingLineWithoutFile(SEInvalidReviewFindingException)

Module hscaffold.model.module.ticket.review.answer.answer:
class ReviewAnswer(BaseModel)  # the structured answer of the reviewer; extra="forbid", frozen=True
  verdict: ReviewDecision
  findings: List[ReviewFinding] = []  # None becomes []
  model_validator(mode="after"): APPROVE with a blocking finding, or CHANGES with no blocking finding -> SEReviewAnswerVerdictMismatch
  @property def blocking(self) -> List[ReviewFinding]
  @property def follow_ups(self) -> List[ReviewFinding]
Package hscaffold.model.module.ticket.review.answer.exception re-exports, in a sorted __all__, from review_answer_exceptions.py:
  class SEInvalidReviewAnswerException(SEInvalidModelException)
  class SEReviewAnswerInvalidFindings(SEInvalidReviewAnswerException)
  class SEReviewAnswerInvalidVerdict(SEInvalidReviewAnswerException)
  class SEReviewAnswerVerdictMismatch(SEInvalidReviewAnswerException)

Module hscaffold.model.module.ticket.review.record.record:
class ReviewRecord(BaseModel)  # the content of tests-evidences/review-findings.json; extra="forbid", frozen=True, populate_by_name=True
  TICKET_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
  ROUNDS_MIN: ClassVar[int] = 0
  ticket: str  # matches TICKET_PATTERN
  mode: ReviewMode  # the mode of the last review
  rounds: int = 0  # the fix rounds done, >= ROUNDS_MIN, bool refused
  tree: Optional[str] = None  # the fingerprint of the diff the last review saw, not empty when given
  blocking: List[ReviewFinding] = []
  follow_ups: List[ReviewFinding] = Field(default=[], alias="follow-ups")
  model_validator(mode="after"): every entry of blocking is BLOCKING and every entry of follow_ups is FOLLOW_UP, else SEReviewRecordSeverityMismatch
  @property def blocked(self) -> bool  # True when blocking is not empty
Package hscaffold.model.module.ticket.review.record.exception re-exports, in a sorted __all__, from review_record_exceptions.py:
  class SEInvalidReviewRecordException(SEInvalidModelException)
  class SEReviewRecordInvalidBlocking(SEInvalidReviewRecordException)
  class SEReviewRecordInvalidFollowUps(SEInvalidReviewRecordException)
  class SEReviewRecordInvalidMode(SEInvalidReviewRecordException)
  class SEReviewRecordInvalidRounds(SEInvalidReviewRecordException)
  class SEReviewRecordInvalidTicket(SEInvalidReviewRecordException)
  class SEReviewRecordInvalidTree(SEInvalidReviewRecordException)
  class SEReviewRecordSeverityMismatch(SEInvalidReviewRecordException)
SEInvalidModelException is imported from hscaffold.core.exception.

### <a id="k09"></a>K09: Build the push approval gate and the Push line of the plan

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K14](#k14), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/push/__init__.py`
- `src/hscaffold/module/ticket/push/approval/__init__.py`
- `src/hscaffold/module/ticket/push/approval/gate.py`
- `src/hscaffold/module/ticket/push/approval/exception/__init__.py`
- `src/hscaffold/module/ticket/push/approval/exception/ticket_push_errors.py`
- `src/hscaffold/module/ticket/plan/document/document.py`

**Done when:** `uv run pytest tests/module/ticket/push tests/module/ticket/plan -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/push src/hscaffold/module/ticket/plan` and `uv run mypy src/hscaffold/module/ticket` print no error.

**Brief:**

Build the gate on the `**Push:**` line of `PLAN.md`, on the interface below, until the tests of K02 pass:
- the tests in `tests/module/ticket/push/approval/`;
- the push-line tests added to `tests/module/ticket/plan/document/test_approve.py`.

It applies:
- [📝 UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md): main flow step 1, alternative flow 3, error flows 1 and 3
- [📏 BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md): the run that completes a ticket commits and pushes nothing
- [🗃️ E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md): lifecycle step 4
- [📌 REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md): criterion 2

Model `PushApprovalGate` on `PlanApprovalGate` (`src/hscaffold/module/ticket/plan/approval/gate.py`). Read the agent's process the way `BoardRelease._agent` does (`src/hscaffold/module/board/release/release.py`): `self.console.probe.environment.get(AGENT_VARIABLE)`.

- **The gate never writes the approval**: only a person does. Nothing here commits, stages or pushes.
- Add the push-line methods to `TicketPlanFile`, which is the one class that owns `PLAN.md`. Use the `awaiting` and `approved` entries of the document icon list: "Awaiting code review" is already one of the words of `awaiting`. Do not add to `conf/app.yaml`.
- Follow `AGENT.md`: banners, logs before each raise, messages one sentence per line, Google docstrings in British English.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.document.document, class TicketPlanFile (existing; this ticket adds):
  PUSH_AWAITING_WORD: ClassVar[str] = "Awaiting code review"
  def push_awaiting_line(self) -> str  # "**Push:** 🟡 Awaiting code review": PUSH_PREFIX + " " + self.icons.badge(AWAITING_ENTRY, PUSH_AWAITING_WORD)
  def push_approved_line(self) -> str  # "**Push:** 🟢 Approved": PUSH_PREFIX + " " + self.icons.badge(APPROVED_ENTRY, APPROVED_WORD)
  def write_push(self, line: str) -> None  # writes the line right after the plan status line, replacing any line that starts with PUSH_PREFIX, and changes nothing else; approved(), current() and digest() are unchanged
  (existing, unchanged) def push(self) -> str  # "-" with no push line, else its words in capitals: "AWAITING CODE REVIEW", "APPROVED"

Package hscaffold.module.ticket.push.approval.exception re-exports, in a sorted __all__: SETicketPushAwaiting, SETicketPushError, SETicketPushRefused.
Module hscaffold.module.ticket.push.approval.exception.ticket_push_errors:
  class SETicketPushError(SETicketError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE  # base of every push approval error
  class SETicketPushAwaiting(SETicketPushError): EXIT_CODE = ExitCode.FAILURE  # the run started while the Push line awaits the code review
  class SETicketPushRefused(SETicketPushError): EXIT_CODE = ExitCode.FAILURE  # an approval written by an agent
  (SETicketError from hscaffold.module.ticket.exception; ExitCode from hscaffold.core.exception.enums; errors are built as Error(cause: str, action: str) like every SEError)

Module hscaffold.module.ticket.push.approval.gate:
class PushApprovalGate(TicketFlow)  # TicketFlow from hscaffold.module.ticket.flow
  AGENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_AGENT"  # set, not empty, in a process started for an agent; read from self.console.probe.environment
  AWAITING_EVENT: ClassVar[str] = "Push awaiting code review"
  APPROVED_EVENT: ClassVar[str] = "Push approved"
  EARLY_EVENT: ClassVar[str] = "Push approval void: written before every task was integrated"
  REFUSED_EVENT: ClassVar[str] = "Push approval refused: written by an agent"
  NEXT_STEP: ClassVar[str] = "Review the code of {ticket}, then write {line} under the plan line of {path} and run: hscaffold ticket run {ticket}"
  def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
  def check(self, ticket_id: str, complete: bool) -> bool
    # complete: every task of the plan is integrated.
    # No Push line -> False.
    # Awaiting (or any text but APPROVED) and complete -> logs ERROR, raises SETicketPushAwaiting naming the line and PLAN.md. Not complete -> False.
    # APPROVED in an agent's process -> logs ERROR, records REFUSED_EVENT in PROGRESS.md, raises SETicketPushRefused.
    # APPROVED and not complete -> writes push_awaiting_line(), records EARLY_EVENT, logs WARNING, returns False.
    # APPROVED and complete -> records APPROVED_EVENT unless it is the last push event already, returns True.
    # Raises: SETicketIdInvalid, SETicketPlanMissing, SETicketPushAwaiting, SETicketPushRefused.
  def await_review(self, ticket_id: str) -> None
    # A Push line already APPROVED here was written during the run, so by an agent: logs ERROR and records REFUSED_EVENT.
    # Then writes push_awaiting_line() through TicketPlanFile.write_push, records AWAITING_EVENT and prints NEXT_STEP through the console. Never commits or pushes.
    # Raises: SETicketIdInvalid, SETicketPlanMissing (no PLAN.md).
Events are written through TicketProgressFile(folder).add_event (hscaffold.module.ticket.progress.progress).

### <a id="k10"></a>K10: Build the files the review writes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K08](#k08) | [K11](#k11), [K12](#k12), [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/review/__init__.py`
- `src/hscaffold/module/ticket/review/exception/__init__.py`
- `src/hscaffold/module/ticket/review/exception/ticket_review_errors.py`
- `src/hscaffold/module/ticket/review/record/__init__.py`
- `src/hscaffold/module/ticket/review/record/record.py`
- `src/hscaffold/module/ticket/review/note/__init__.py`
- `src/hscaffold/module/ticket/review/note/note.py`
- `src/hscaffold/module/ticket/review/diff/__init__.py`
- `src/hscaffold/module/ticket/review/diff/diff.py`
- `src/hscaffold/conf/templates/ticket/review/note.md`
- `src/hscaffold/module/ticket/progress/progress.py`

**Done when:** `uv run pytest tests/module/ticket/review/record tests/module/ticket/review/note tests/module/ticket/review/diff tests/module/ticket/review/exception tests/module/ticket/progress -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/review src/hscaffold/module/ticket/progress` and `uv run mypy src/hscaffold/module/ticket` print no error.

**Brief:**

Build what the review reads and writes, on the interface below, until the tests of K03 pass:
- the tests in `tests/module/ticket/review/record`, `note`, `diff` and `exception`;
- `tests/module/ticket/progress/test_follow_up.py`.

The pieces are the review errors, `ReviewRecordFile`, `ReviewNoteFile` with its template, `ReviewDiff`, and the Follow-ups section of `TicketProgressFile`. They apply [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): its postconditions, `Files written`, error flow 2 (a missing or unparsable findings file counts as no open finding) and its non-functional note (the review note is short, for the person).

- `ReviewRecordFile` reads and writes `tests-evidences/review-findings.json` through `TextFile` (`hscaffold.core.file.text.text`).
- `ReviewNoteFile` fills `src/hscaffold/conf/templates/ticket/review/note.md`:
  - through `TemplateRenderer().fill` (`hscaffold.engine.managed.file.template.template`), finding the template as `WorkerPrompt._template` does (`src/hscaffold/module/ticket/run/prompt/prompt.py`);
  - with its headings' icons from the document icon list (`DocumentIcons`), using existing entries only (`ticket`, `follow-ups`), never adding one to `conf/app.yaml`.
- `ReviewDiff` runs Git through `GitProcess` (`hscaffold.core.git.process.process`) and never stages, commits or changes the tree.
- Extend `TicketProgressFile` with the Follow-ups section, the way it writes Assumptions and Events.

The errors mirror `src/hscaffold/module/ticket/run/exception/`. Follow `AGENT.md`: one class per file, banners, loggers, a log before each raise, `encoding="utf-8"`, Google docstrings in British English. Markdown goes only in `conf/templates/`.

Interface (the tests and the code meet on it): Package hscaffold.module.ticket.review.exception re-exports, in a sorted __all__: SETicketReviewBlocked, SETicketReviewError, SETicketReviewFixFailed, SETicketReviewNoVerdict.
Module hscaffold.module.ticket.review.exception.ticket_review_errors:
  class SETicketReviewError(SETicketError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE  # base of every review error
  class SETicketReviewBlocked(SETicketReviewError): EXIT_CODE = ExitCode.FAILURE  # blocking findings are left after the fix rounds
  class SETicketReviewFixFailed(SETicketReviewError): EXIT_CODE = ExitCode.FAILURE  # a fix round's worker failed or its done check did not pass
  class SETicketReviewNoVerdict(SETicketReviewError): EXIT_CODE = ExitCode.FAILURE  # the reviewer gave no structured verdict twice
  (SETicketError from hscaffold.module.ticket.exception; ExitCode from hscaffold.core.exception.enums; built as Error(cause: str, action: str))

Module hscaffold.module.ticket.review.record.record:
class ReviewRecordFile
  FOLDER: ClassVar[str] = "tests-evidences"
  FILE_NAME: ClassVar[str] = "review-findings.json"
  def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None  # folder: the ticket folder; self.path = folder / FOLDER / FILE_NAME
  def read(self) -> Optional[ReviewRecord]  # None (WARNING logged) when missing, unreadable, not JSON or refused by ReviewRecord
  def write(self, record: ReviewRecord) -> None  # JSON of record.model_dump(mode="json", by_alias=True), indent 2, ensure_ascii=False, a line end at the end; creates the folder

Module hscaffold.module.ticket.review.note.note:
class ReviewNoteFile
  FILE_NAME: ClassVar[str] = "REVIEW.md"
  TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("ticket", "review")
  TEMPLATE_FILE: ClassVar[str] = "note.md"  # src/hscaffold/conf/templates/ticket/review/note.md, placeholders {{ticket}}, {{mode}}, {{rounds}}, {{follow-ups}}
  NONE: ClassVar[str] = "None."
  def __init__(self, folder: Path, text_file: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None  # self.path = folder / FILE_NAME
  def render(self, record: ReviewRecord) -> str
  def write(self, record: ReviewRecord) -> None

Module hscaffold.module.ticket.review.diff.diff:
class ReviewDiff
  NO_CHANGE: ClassVar[str] = "No change."
  def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None  # GitProcess from hscaffold.core.git.process.process, a new one when None
  def fingerprint(self, text: str) -> str  # hexadecimal SHA-256 of the text
  async def text(self, own_files: Sequence[str]) -> str  # the diff against HEAD of the own files (a path ending in "/" is a folder): tracked changes, then each new untracked file in full as an added file; NO_CHANGE when empty; never stages, commits or changes the tree

Module hscaffold.module.ticket.progress.progress, class TicketProgressFile (existing; this ticket adds):
  FOLLOW_UPS: ClassVar[str] = "## Follow-ups"
  FOLLOW_UPS_ENTRY: ClassVar[str] = "follow-ups"
  def follow_ups(self) -> List[str]  # the bullets of the Follow-ups section, empty when absent
  def add_follow_ups(self, follow_ups: List[str]) -> None  # one bullet each, none twice, a line break becoming a space; the section is created after Events

Models used (hscaffold.model.module.ticket.review): ReviewRecord(ticket: str, mode: ReviewMode, rounds: int = 0, tree: Optional[str] = None, blocking: List[ReviewFinding] = [], follow_ups alias "follow-ups": List[ReviewFinding] = [], property blocked -> bool) in record.record; ReviewFinding(lens: str = "specifications", severity: FindingSeverity, file: Optional[str] = None, line: Optional[int] = None, text: str) in finding.finding; enums FindingSeverity(BLOCKING="blocking", FOLLOW_UP="follow-up") and ReviewMode(CONFIRM="confirm", FULL="full") in enums.

### <a id="k11"></a>K11: Build the reviewer agent call and its prompts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K08](#k08), [K10](#k10) | [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/review/agent/__init__.py`
- `src/hscaffold/module/ticket/review/agent/agent.py`
- `src/hscaffold/conf/templates/ticket/review/full.md`
- `src/hscaffold/conf/templates/ticket/review/confirm.md`

**Done when:** `uv run pytest tests/module/ticket/review/agent -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/review` and `uv run mypy src/hscaffold/module/ticket` print no error.

**Brief:**

Build `ReviewAgent` and its two prompt templates on the interface below, until the tests of K04 in `tests/module/ticket/review/agent/` pass. It applies:
- [📝 UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): steps 1 to 3, error flow 3, `AI involvement`
- [📏 BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md): an assumption that contradicts the specifications is blocking
- [📏 BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md): the `reviewer` kind, on its tier through `TicketAgent`, which gives read-only tools

The reviewer receives:
- `TICKET.md`'s path;
- the diff of the ticket's own files;
- the assumptions of `PROGRESS.md`;
- for a confirm review, only the open blocking findings.

Until review lenses exist (T5.21), there is one reviewer with the `specifications` lens. Write the templates in `src/hscaffold/conf/templates/ticket/review/`, shaped like `src/hscaffold/conf/templates/ticket/run/worker.md`. Keep their first three lines (`Agent: reviewer`, `Ticket: {{ticket}}`, `Task: review`): the stand-in tools key on them.

Call `TicketAgent.ask` (`src/hscaffold/module/ticket/agent/agent.py`). Validate the answer with `ReviewAgent`'s model `ReviewAnswer`, asking once more on a refusal. **The prompt and the answer are never logged**, only the ticket, the mode and the counts. Follow `AGENT.md`.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.review.agent.agent:
class ReviewAgent
  TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("ticket", "review")
  FULL_FILE: ClassVar[str] = "full.md"  # src/hscaffold/conf/templates/ticket/review/full.md
  CONFIRM_FILE: ClassVar[str] = "confirm.md"  # src/hscaffold/conf/templates/ticket/review/confirm.md
  ATTEMPTS_MAX: ClassVar[int] = 2
  def __init__(self, root: Path, agent: Optional[TicketAgent] = None, logger: Optional[Logger] = None) -> None  # TicketAgent from hscaffold.module.ticket.agent.agent, TicketAgent(root) when None
  def values(self, ticket_id: str, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> Dict[str, str]  # keys exactly: "ticket", "ticket-file" (docs/tickets/&lt;ID>/TICKET.md), "diff", "assumptions" (one "- " bullet each, "None." when empty), "findings" (one "- " bullet per finding with its file and text, "None." when empty)
  async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer
    # Runs AgentKind.REVIEWER through TicketAgent.ask(config, AgentKind.REVIEWER, ticket_id, &lt;template of mode>, values) (TicketAgent gives the read-only tools).
    # An answer refused by ReviewAnswer.model_validate (SEInvalidReviewAnswerException) or SETicketAgentAnswerInvalid is asked once more, at most ATTEMPTS_MAX attempts in all.
    # Then logs ERROR and raises SETicketReviewNoVerdict.
    # Raises: SETicketReviewNoVerdict, SETicketToolMissing.
The templates full.md and confirm.md start with the lines "Agent: reviewer", "Ticket: {{ticket}}", "Task: review". They use the placeholders {{ticket}}, {{ticket-file}}, {{diff}}, {{assumptions}}, {{findings}} and say:
- that an assumption contradicting the specifications is a blocking finding;
- what is blocking (wrong behaviour, safety, an unmet criterion, a rule violation that breaks the checks) and what is a follow-up (everything else, and when in doubt);
- that the answer is one JSON object {"verdict": "approve"|"changes", "findings": [{"lens", "severity": "blocking"|"follow-up", "file", "line", "text"}]}.
confirm.md asks only whether each listed finding is fixed, and returns those still open as blocking.

Types used: HarnessConfig from hscaffold.model.core.config.harness.config.config; AgentKind from hscaffold.model.extension.adapter.ai.run.enums; ReviewMode from hscaffold.model.module.ticket.review.enums; ReviewFinding from hscaffold.model.module.ticket.review.finding.finding; ReviewAnswer (verdict: ReviewDecision, findings: List[ReviewFinding], properties blocking and follow_ups) from hscaffold.model.module.ticket.review.answer.answer; SEInvalidReviewAnswerException from hscaffold.model.module.ticket.review.answer.exception; SETicketReviewNoVerdict from hscaffold.module.ticket.review.exception; SETicketAgentAnswerInvalid and SETicketToolMissing from hscaffold.module.ticket.exception.

### <a id="k12"></a>K12: Build the fix round of the review

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K08](#k08), [K10](#k10) | [K14](#k14), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/review/fix/__init__.py`
- `src/hscaffold/module/ticket/review/fix/fix.py`

**Done when:** `uv run pytest tests/module/ticket/review/fix -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/review` and `uv run mypy src/hscaffold/module/ticket` print no error.

**Brief:**

Build `ReviewFixRound` on the interface below, until the tests of K06 in `tests/module/ticket/review/fix/` pass. It applies [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md) alternative flow 1: the engine sends only the blocking findings to the owners of their files, integrates the fixes and runs the done check. Fixers change only the files of the findings they own.

Reuse the T5.07 and T5.08 pieces, never their copies:
- `TaskWorkerFactory` (`src/hscaffold/module/ticket/run/worker/factory/factory.py`), with the findings as the worker's `instruction`;
- `TicketIntegration.integrate` (`src/hscaffold/module/ticket/run/integration/integration.py`);
- `DoneCheck.check` (`src/hscaffold/module/ticket/done/check/check.py`).

Read how `TicketWave` re-runs a task with an instruction (`src/hscaffold/module/ticket/run/wave/wave.py`), and handle a task the journal already lists as integrated the same way.

The owner lookup is the plain first owning task in plan order: fix routing, retries and the verdict file are T5.24. Nothing here commits. Each runnable is built only through its factory (`AGENT.md`, Lifecycle). Follow `AGENT.md`.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.review.fix.fix:
class ReviewFixRound
  INSTRUCTION: ClassVar[str] = "Fix these blocking review findings, and only them: {findings}"
  def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, load: TicketTestLoad, integration: TicketIntegration, done: Optional[DoneCheck] = None, logger: Optional[Logger] = None) -> None  # done: DoneCheck(root) when None
  def owners(self, findings: List[ReviewFinding]) -> Dict[str, List[ReviewFinding]]  # task id -> its findings; the owner is the first task in plan order whose files hold the finding's file; a finding with no file or no owner is left out with a WARNING
  async def fix(self, findings: List[ReviewFinding]) -> List[str]
    # For each owner: TaskWorkerFactory(root, ticket_id, task, adapter, load, instruction=INSTRUCTION.format(...)).create().execute().
    # Then await integration.integrate(ids), then await done.check(ticket_id); returns the fixed task ids.
    # Raises SETicketReviewFixFailed (ERROR logged) when a worker does not hand off or the done report has not passed.

Types used: PlanTask from hscaffold.model.engine.orchestrator.run.graph.task.task; AiToolAdapter from hscaffold.extension.adapter.ai.tool; TicketTestLoad from hscaffold.module.ticket.run.load.load; TicketIntegration from hscaffold.module.ticket.run.integration.integration (async integrate(task_ids: List[str]) -> Dict[str, List[str]]); TaskWorkerFactory from hscaffold.module.ticket.run.worker.factory.factory; DoneCheck from hscaffold.module.ticket.done.check.check (async check(ticket_id, own_files=None) -> DoneReport, property passed); ReviewFinding from hscaffold.model.module.ticket.review.finding.finding; SETicketReviewFixFailed from hscaffold.module.ticket.review.exception.

### <a id="k13"></a>K13: Build the review flow of a ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K10](#k10), [K11](#k11) | [K14](#k14), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/review/review.py`

**Done when:** `uv run pytest tests/module/ticket/review -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/review` and `uv run mypy src/hscaffold/module/ticket` print no error.

**Brief:**

Build `TicketReview` on the interface below, until the tests of K05 in `tests/module/ticket/review/review/` pass. It applies [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md) (main flow, alternative flows 1 and 2, error flows 1 and 2, postconditions, the flowchart) and [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md):
- The first round is the one full review of a run.
- A re-run after a stop starts confirm-only on the saved blocking findings.
- Only blocking findings are fixed, through the injected `fixer`.
- Follow-ups never hold the ticket.
- Blocking findings left after `FIX_ROUNDS_MAX` rounds stop the run, with the findings saved, and never lead to a new full review.

`FIX_ROUNDS_MAX` is a ClassVar: the Proposed key `tickets.fix-rounds-max` is not built, as `TICKET.md` assumes. Compose `ReviewAgent`, `ReviewDiff`, `ReviewRecordFile`, `ReviewNoteFile` and `TicketProgressFile` as the interface says. Log the ticket, the mode and the counts, never a finding's text. Follow `AGENT.md`.

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.review.review:
class TicketReview(TicketFlow)  # TicketFlow from hscaffold.module.ticket.flow
  FIX_ROUNDS_MAX: ClassVar[int] = 2
  FULL_EVENT: ClassVar[str] = "Review: full review"
  CONFIRM_EVENT: ClassVar[str] = "Review: confirm-only review of {count} blocking findings"
  APPROVED_EVENT: ClassVar[str] = "Review approved: {count} follow-ups"
  STOPPED_EVENT: ClassVar[str] = "Review stopped: {count} blocking findings left"
  def __init__(self, root: Path, ticket_id: str, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console: Optional[TerminalConsole] = None, agent: Optional[ReviewAgent] = None, diff: Optional[ReviewDiff] = None, logger: Optional[Logger] = None) -> None
    # agent: ReviewAgent(root) when None; diff: ReviewDiff(root) when None
  async def review(self) -> ReviewRecord
    # 1. ReviewRecordFile(folder).read(): a record with blocking findings starts a confirm review on them (CONFIRM_EVENT); else one full review (FULL_EVENT), at most once per run.
    # 2. Each review gets self.harness(), the diff of own_files (ReviewDiff.text), the assumptions of PROGRESS.md and the open blocking findings.
    # 3. While blocking findings are left and fewer than FIX_ROUNDS_MAX rounds were done: await fixer(blocking), then a confirm review of those findings only.
    # 4. Blocking left: writes ReviewRecord(mode, rounds, tree=fingerprint, blocking, follow-ups), records STOPPED_EVENT, logs ERROR, raises SETicketReviewBlocked.
    # 5. None left: writes the record with an empty blocking list, writes REVIEW.md (ReviewNoteFile), adds the follow-up texts to PROGRESS.md (add_follow_ups), records APPROVED_EVENT, returns the record.
    # Raises: SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketReviewBlocked, SETicketReviewFixFailed, SETicketReviewNoVerdict.

Collaborators (built by other tasks):
- hscaffold.module.ticket.review.agent.agent.ReviewAgent:
  __init__(self, root: Path, agent: Optional[TicketAgent] = None, logger: Optional[Logger] = None)
  async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer
- hscaffold.module.ticket.review.diff.diff.ReviewDiff:
  __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)
  def fingerprint(self, text: str) -> str
  async def text(self, own_files: Sequence[str]) -> str
- hscaffold.module.ticket.review.record.record.ReviewRecordFile(folder: Path): path is folder/tests-evidences/review-findings.json; read() -> Optional[ReviewRecord]; write(record) -> None
- hscaffold.module.ticket.review.note.note.ReviewNoteFile(folder: Path): path is folder/REVIEW.md; write(record: ReviewRecord) -> None
- hscaffold.module.ticket.progress.progress.TicketProgressFile: assumptions() -> List[str], events() -> List[str], add_event(text), follow_ups() -> List[str], add_follow_ups(List[str])
- hscaffold.module.ticket.review.exception: SETicketReviewBlocked, SETicketReviewError, SETicketReviewFixFailed, SETicketReviewNoVerdict
- models: ReviewRecord, ReviewFinding, ReviewAnswer, ReviewMode, ReviewDecision, FindingSeverity of hscaffold.model.module.ticket.review (record.record, finding.finding, answer.answer, enums)

### <a id="k14"></a>K14: Wire the review and the push gate into the ticket run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K07](#k07), [K09](#k09), [K12](#k12), [K13](#k13) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/run.py`
- `tests/module/ticket/run/run/test_resume.py`
- `tests/module/ticket/run/run/test_waves.py`
- `tests/command/ticket/conftest.py`
- `tests/command/ticket/test_group.py`
- `tests/command/ticket/test_run.py`

**Done when:** `uv run pytest tests/module/ticket/run -n 2`, `uv run pytest tests/module/ticket -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/run` and `uv run mypy src/hscaffold/module/ticket` print no error.

**Brief:**

Wire the review and the push gate into `TicketRun` (`src/hscaffold/module/ticket/run/run.py`) on the interface below, until `tests/module/ticket/run/run/test_push.py` (K07) and every other test of `tests/module/ticket/run/` pass. It applies:
- [📝 UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md): main flow step 1, alternative flow 3, error flows 1 and 3, criteria 1, 2 and 5
- [📏 BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)
- [📝 UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): the review after the waves
- [📌 REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)

The run that completes a ticket commits and pushes nothing, and ends with `**Push:** 🟡 Awaiting code review`. A run started while that line still awaits exits non-zero, naming the line. An approval written by an agent is refused and logged. A person's approval of a complete ticket keeps the approval: the commit and the pull request are T5.10, out of scope here.

Keep the constructor, `TicketRunFactory` and the existing behaviour unchanged. Update the class's `Notes:`: the review is now part of the run, the commit is not. Follow `AGENT.md` (the `Runnable` lifecycle, logs, docstrings).

Interface (the tests and the code meet on it): Module hscaffold.module.ticket.run.run, class TicketRun(AsyncRunnable) (existing; constructor and factory unchanged: TicketRun(root, ticket_id, console=None, adapter=None, load=None, limit=None, logger=None)). This ticket adds:
  push_approved: bool  # attribute, False until initialize reads a person's approval of a complete ticket
  async def initialize(self) -> None
    # After the journal and the clean-up of the worktrees, calls PushApprovalGate(root, console).check(identifier, complete=&lt;every plan task integrated>) and keeps its result in push_approved.
    # Raises, besides the existing errors: SETicketPushAwaiting, SETicketPushRefused.
  async def run(self) -> None
    # push_approved: runs no wave and no review, keeps the approval, prints DONE_LINE, exit_code SUCCESS, commits nothing.
    # Else, after the waves: await TicketReview(root, ticket_id, own_files, ReviewFixRound(root, ticket_id, plan_tasks, adapter, load, integration).fix, console).review(), then PushApprovalGate(root, console).await_review(ticket_id), then DONE_LINE and SUCCESS.
    # Raises: SETicketReviewBlocked, SETicketReviewFixFailed, SETicketReviewNoVerdict.

Used:
- hscaffold.module.ticket.push.approval.gate.PushApprovalGate(root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) with:
  AGENT_VARIABLE = "HSCAFFOLD_AGENT"
  REFUSED_EVENT = "Push approval refused: written by an agent"
  AWAITING_EVENT = "Push awaiting code review"
  def check(self, ticket_id: str, complete: bool) -> bool
  def await_review(self, ticket_id: str) -> None
- hscaffold.module.ticket.push.approval.exception: SETicketPushAwaiting, SETicketPushError, SETicketPushRefused (EXIT_CODE ExitCode.FAILURE)
- hscaffold.module.ticket.review.review.TicketReview(root, ticket_id, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console=None, agent=None, diff=None, logger=None); async review() -> ReviewRecord
- hscaffold.module.ticket.review.fix.fix.ReviewFixRound(root, ticket_id, tasks, adapter, load, integration, done=None, logger=None); async fix(findings) -> List[str]
- hscaffold.module.ticket.review.exception: SETicketReviewBlocked, SETicketReviewFixFailed, SETicketReviewNoVerdict
- hscaffold.module.ticket.plan.document.document.TicketPlanFile: push() -> str, push_awaiting_line() -> str, push_approved_line() -> str, write_push(line: str) -> None
- hscaffold.core.terminal.output.mode.mode.ModeProbe(environment: Optional[Mapping[str, str]] = None, ...); TerminalConsole(probe=...)

Also (plan change approved by the person): the ticket run now has a review step, so the fake AI tool of `tests/command/ticket/conftest.py` must answer it. Its STAND_IN_SCRIPT gives `{}` to any agent but the writer and the planner, so the reviewer gives no valid verdict and `tests/command/ticket/test_group.py` and `test_run.py` fail with SETicketReviewNoVerdict. Make the fake tool answer the reviewer's prompt with a valid ReviewAnswer (`verdict` approve, no findings), as it answers the writer and the planner, and update what `test_group.py` and `test_run.py` expect of a run that now ends awaiting the person's code review (the push line in PLAN.md, nothing committed). `uv run pytest tests/command/ticket -n 2` passes.

### <a id="k15"></a>K15: Update the READMEs of the ticket module, its models and conf

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`
- `src/hscaffold/model/module/ticket/README.md`
- `src/hscaffold/conf/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.

**Brief:**

Update three READMEs for what T5.09 adds, keeping each in the shape the `readme` skill gives (`.claude/skills/readme/`, TKT-29: the root README's header, the sections in order, prose on how it works, a Mermaid diagram).

- `src/hscaffold/module/ticket/README.md`:
  - the review step in `review/`: `TicketReview`, `ReviewAgent`, `ReviewFixRound`, `ReviewDiff`, `ReviewRecordFile`, `ReviewNoteFile` and the review errors;
  - the push approval gate in `push/approval/`;
  - the Push line methods of `TicketPlanFile` and the Follow-ups of `TicketProgressFile`;
  - how `TicketRun` now ends with the review and `**Push:** 🟡 Awaiting code review`;
  - a Mermaid flowchart of full review, fix rounds, confirm-only and stop, and the folder tree.
- `src/hscaffold/model/module/ticket/README.md`: the models of `review/` (`ReviewFinding`, `ReviewAnswer`, `ReviewRecord`, their enums and exceptions).
- `src/hscaffold/conf/README.md`: the three templates of `conf/templates/ticket/review/`.

Link the pages the code applies, by their IDs:
- [📝 UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)
- [📝 UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)
- [📏 BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)
- [📏 BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)
- [📌 REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)

Write in British English, with no em dash. Draw no graph and touch no `.graphify/` folder: graphs are drawn when the phase ends. Do not change the container READMEs (`src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`, `src/hscaffold/README.md`), nor anything in `docs/specs/`.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Write the tests of the review models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/ticket/review/test_enums.py",
      "tests/model/module/ticket/review/finding/test_finding.py",
      "tests/model/module/ticket/review/answer/test_answer.py",
      "tests/model/module/ticket/review/record/test_record.py"
    ],
    "brief": "Write the tests of the three Pydantic models of a ticket review and of their enums, before the code exists, on the interface below. Per the review use case [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md), the reviewer returns approve or changes, and each finding is either blocking or a follow-up. `review-findings.json` holds the blocking findings left by a stop and the follow-ups. Where the models sit follows [the repository layout](docs/specs/03-technical/repository-layout.md) (D37, D38: the enum values and JSON keys are kebab-case).\n\n- `test_enums.py`: one `TestEnums` class. Check every member's value and that each enum is `@unique`.\n- Each model gets a `Test<Model>` class with the six tests `AGENT.md` names: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Add the specific cases below, each asserting its exact exception with `pytest.raises`:\n  - a blank text\n  - a line of 0, or a `bool` as the line\n  - a line without a file\n  - an unknown severity\n  - an `approve` answer holding a blocking finding, and a `changes` answer with no blocking finding\n  - a follow-up placed in `blocking`, or a blocking finding placed in `follow-ups`\n  - `blocked` that is true only when a blocking finding is left\n  - `follow-ups` written with its kebab-case alias by `model_dump(by_alias=True)`\n- Tests follow `AGENT.md` \"Tests\": sentence names, no `__init__.py`, no mocks.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.ticket.review (models only: they import only hscaffold.model and hscaffold.core.exception, and never log).\n\nModule hscaffold.model.module.ticket.review.enums (each enum a @unique StrEnum, sorted by name):\n- class FindingSeverity(StrEnum): BLOCKING = \"blocking\"; FOLLOW_UP = \"follow-up\"\n- class ReviewDecision(StrEnum): APPROVE = \"approve\"; CHANGES = \"changes\"\n- class ReviewMode(StrEnum): CONFIRM = \"confirm\"; FULL = \"full\"\n\nModule hscaffold.model.module.ticket.review.finding.finding:\nclass ReviewFinding(BaseModel)  # model_config extra=\"forbid\", frozen=True\n  LINE_MIN: ClassVar[int] = 1\n  LENS_DEFAULT: ClassVar[str] = \"specifications\"\n  lens: str = \"specifications\"  # stripped, not empty; None becomes the default\n  severity: FindingSeverity  # a value of the enum, else refused\n  file: Optional[str] = None  # stripped, not empty when given, written with \"/\"\n  line: Optional[int] = None  # >= LINE_MIN, bool refused, needs a file\n  text: str  # stripped, not empty\n  @property def blocking(self) -> bool  # True when severity is BLOCKING\nPackage hscaffold.model.module.ticket.review.finding.exception re-exports, in a sorted __all__, from review_finding_exceptions.py:\n  class SEInvalidReviewFindingException(SEInvalidModelException)\n  class SEReviewFindingInvalidFile(SEInvalidReviewFindingException)\n  class SEReviewFindingInvalidLens(SEInvalidReviewFindingException)\n  class SEReviewFindingInvalidLine(SEInvalidReviewFindingException)\n  class SEReviewFindingInvalidSeverity(SEInvalidReviewFindingException)\n  class SEReviewFindingInvalidText(SEInvalidReviewFindingException)\n  class SEReviewFindingLineWithoutFile(SEInvalidReviewFindingException)\n\nModule hscaffold.model.module.ticket.review.answer.answer:\nclass ReviewAnswer(BaseModel)  # the structured answer of the reviewer; extra=\"forbid\", frozen=True\n  verdict: ReviewDecision\n  findings: List[ReviewFinding] = []  # None becomes []\n  model_validator(mode=\"after\"): APPROVE with a blocking finding, or CHANGES with no blocking finding -> SEReviewAnswerVerdictMismatch\n  @property def blocking(self) -> List[ReviewFinding]\n  @property def follow_ups(self) -> List[ReviewFinding]\nPackage hscaffold.model.module.ticket.review.answer.exception re-exports, in a sorted __all__, from review_answer_exceptions.py:\n  class SEInvalidReviewAnswerException(SEInvalidModelException)\n  class SEReviewAnswerInvalidFindings(SEInvalidReviewAnswerException)\n  class SEReviewAnswerInvalidVerdict(SEInvalidReviewAnswerException)\n  class SEReviewAnswerVerdictMismatch(SEInvalidReviewAnswerException)\n\nModule hscaffold.model.module.ticket.review.record.record:\nclass ReviewRecord(BaseModel)  # the content of tests-evidences/review-findings.json; extra=\"forbid\", frozen=True, populate_by_name=True\n  TICKET_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n  ROUNDS_MIN: ClassVar[int] = 0\n  ticket: str  # matches TICKET_PATTERN\n  mode: ReviewMode  # the mode of the last review\n  rounds: int = 0  # the fix rounds done, >= ROUNDS_MIN, bool refused\n  tree: Optional[str] = None  # the fingerprint of the diff the last review saw, not empty when given\n  blocking: List[ReviewFinding] = []\n  follow_ups: List[ReviewFinding] = Field(default=[], alias=\"follow-ups\")\n  model_validator(mode=\"after\"): every entry of blocking is BLOCKING and every entry of follow_ups is FOLLOW_UP, else SEReviewRecordSeverityMismatch\n  @property def blocked(self) -> bool  # True when blocking is not empty\nPackage hscaffold.model.module.ticket.review.record.exception re-exports, in a sorted __all__, from review_record_exceptions.py:\n  class SEInvalidReviewRecordException(SEInvalidModelException)\n  class SEReviewRecordInvalidBlocking(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidFollowUps(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidMode(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidRounds(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidTicket(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidTree(SEInvalidReviewRecordException)\n  class SEReviewRecordSeverityMismatch(SEInvalidReviewRecordException)\nSEInvalidModelException is imported from hscaffold.core.exception.",
    "done_when": "The four test files exist and are collected by `uv run pytest tests/model/module/ticket/review --collect-only -q`, where the only errors are imports of the modules the interface names. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Package hscaffold.model.module.ticket.review (models only: they import only hscaffold.model and hscaffold.core.exception, and never log).\n\nModule hscaffold.model.module.ticket.review.enums (each enum a @unique StrEnum, sorted by name):\n- class FindingSeverity(StrEnum): BLOCKING = \"blocking\"; FOLLOW_UP = \"follow-up\"\n- class ReviewDecision(StrEnum): APPROVE = \"approve\"; CHANGES = \"changes\"\n- class ReviewMode(StrEnum): CONFIRM = \"confirm\"; FULL = \"full\"\n\nModule hscaffold.model.module.ticket.review.finding.finding:\nclass ReviewFinding(BaseModel)  # model_config extra=\"forbid\", frozen=True\n  LINE_MIN: ClassVar[int] = 1\n  LENS_DEFAULT: ClassVar[str] = \"specifications\"\n  lens: str = \"specifications\"  # stripped, not empty; None becomes the default\n  severity: FindingSeverity  # a value of the enum, else refused\n  file: Optional[str] = None  # stripped, not empty when given, written with \"/\"\n  line: Optional[int] = None  # >= LINE_MIN, bool refused, needs a file\n  text: str  # stripped, not empty\n  @property def blocking(self) -> bool  # True when severity is BLOCKING\nPackage hscaffold.model.module.ticket.review.finding.exception re-exports, in a sorted __all__, from review_finding_exceptions.py:\n  class SEInvalidReviewFindingException(SEInvalidModelException)\n  class SEReviewFindingInvalidFile(SEInvalidReviewFindingException)\n  class SEReviewFindingInvalidLens(SEInvalidReviewFindingException)\n  class SEReviewFindingInvalidLine(SEInvalidReviewFindingException)\n  class SEReviewFindingInvalidSeverity(SEInvalidReviewFindingException)\n  class SEReviewFindingInvalidText(SEInvalidReviewFindingException)\n  class SEReviewFindingLineWithoutFile(SEInvalidReviewFindingException)\n\nModule hscaffold.model.module.ticket.review.answer.answer:\nclass ReviewAnswer(BaseModel)  # the structured answer of the reviewer; extra=\"forbid\", frozen=True\n  verdict: ReviewDecision\n  findings: List[ReviewFinding] = []  # None becomes []\n  model_validator(mode=\"after\"): APPROVE with a blocking finding, or CHANGES with no blocking finding -> SEReviewAnswerVerdictMismatch\n  @property def blocking(self) -> List[ReviewFinding]\n  @property def follow_ups(self) -> List[ReviewFinding]\nPackage hscaffold.model.module.ticket.review.answer.exception re-exports, in a sorted __all__, from review_answer_exceptions.py:\n  class SEInvalidReviewAnswerException(SEInvalidModelException)\n  class SEReviewAnswerInvalidFindings(SEInvalidReviewAnswerException)\n  class SEReviewAnswerInvalidVerdict(SEInvalidReviewAnswerException)\n  class SEReviewAnswerVerdictMismatch(SEInvalidReviewAnswerException)\n\nModule hscaffold.model.module.ticket.review.record.record:\nclass ReviewRecord(BaseModel)  # the content of tests-evidences/review-findings.json; extra=\"forbid\", frozen=True, populate_by_name=True\n  TICKET_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n  ROUNDS_MIN: ClassVar[int] = 0\n  ticket: str  # matches TICKET_PATTERN\n  mode: ReviewMode  # the mode of the last review\n  rounds: int = 0  # the fix rounds done, >= ROUNDS_MIN, bool refused\n  tree: Optional[str] = None  # the fingerprint of the diff the last review saw, not empty when given\n  blocking: List[ReviewFinding] = []\n  follow_ups: List[ReviewFinding] = Field(default=[], alias=\"follow-ups\")\n  model_validator(mode=\"after\"): every entry of blocking is BLOCKING and every entry of follow_ups is FOLLOW_UP, else SEReviewRecordSeverityMismatch\n  @property def blocked(self) -> bool  # True when blocking is not empty\nPackage hscaffold.model.module.ticket.review.record.exception re-exports, in a sorted __all__, from review_record_exceptions.py:\n  class SEInvalidReviewRecordException(SEInvalidModelException)\n  class SEReviewRecordInvalidBlocking(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidFollowUps(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidMode(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidRounds(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidTicket(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidTree(SEInvalidReviewRecordException)\n  class SEReviewRecordSeverityMismatch(SEInvalidReviewRecordException)\nSEInvalidModelException is imported from hscaffold.core.exception.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Write the tests of the push approval gate and the Push line",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/push/approval/gate/helpers.py",
      "tests/module/ticket/push/approval/gate/test_check.py",
      "tests/module/ticket/push/approval/gate/test_await.py",
      "tests/module/ticket/push/approval/exception/test_ticket_push_errors.py",
      "tests/module/ticket/plan/document/test_approve.py"
    ],
    "brief": "Write the tests of the gate on the `**Push:**` line of `PLAN.md`, before the code exists, on the interface below. They follow:\n- [UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md): main flow, alternative flow 3, error flows 1 and 3\n- [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md): its table of examples\n- [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md): lifecycle step 4\n- [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md): criterion 2, an approval written by an agent is refused and logged\n\nCases to cover:\n- `test_check.py`:\n  - With no Push line, `check` returns False.\n  - On a complete ticket whose line says `**Push:** 🟡 Awaiting code review`, `check` raises `SETicketPushAwaiting`. Its cause names that line and the path of `PLAN.md`, its action names the approved line, its exit code is not `SUCCESS`, and nothing is committed (HEAD unchanged on a `SampleRepository` from `tests/core/git/sample_repository.py`).\n  - On an incomplete ticket, the same line returns False.\n  - An approval read in a process started for an agent (a `TerminalConsole(probe=ModeProbe(environment={\"HSCAFFOLD_AGENT\": \"1\"}))`) raises `SETicketPushRefused`, logs at ERROR (caplog) and records `REFUSED_EVENT` in `PROGRESS.md`.\n  - An approval on an incomplete ticket is void: the line goes back to awaiting, `EARLY_EVENT` is recorded and False is returned.\n  - A person's approval on a complete ticket returns True and records `APPROVED_EVENT` once over two checks.\n- `test_await.py`:\n  - `await_review` writes the awaiting line right after the plan line, records `AWAITING_EVENT`, prints `NEXT_STEP`, leaves `plan.approved()` and `plan.current()` unchanged, and commits nothing.\n  - A Push line already set to Approved during the run counts as written by an agent: it is logged at ERROR, `REFUSED_EVENT` is recorded and the line is set back to awaiting.\n  - With no `PLAN.md`, `SETicketPlanMissing` is raised.\n- `test_ticket_push_errors.py`: the classes, their bases, their exit codes and the sorted `__all__`.\n- `tests/module/ticket/plan/document/test_approve.py`: extend the existing class with tests of `push_awaiting_line`, `push_approved_line` and `write_push`. `write_push` puts the line right after the plan line, replaces an existing Push line, changes nothing else, and `push()` reads it back as `AWAITING CODE REVIEW` or `APPROVED`. Do not add a file to `tests/module/ticket/plan/document/`: that folder is at the five-file limit.\n\nUse `write_approved_plan` and `TICKET` of `tests/module/ticket/run/helpers.py`, and write `harness.yaml` as the existing tests of `tests/module/ticket/plan/approval/test_gate.py` do. Shared fixtures and helpers go in `gate/helpers.py`.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.document.document, class TicketPlanFile (existing; this ticket adds):\n  PUSH_AWAITING_WORD: ClassVar[str] = \"Awaiting code review\"\n  def push_awaiting_line(self) -> str  # \"**Push:** 🟡 Awaiting code review\": PUSH_PREFIX + \" \" + self.icons.badge(AWAITING_ENTRY, PUSH_AWAITING_WORD)\n  def push_approved_line(self) -> str  # \"**Push:** 🟢 Approved\": PUSH_PREFIX + \" \" + self.icons.badge(APPROVED_ENTRY, APPROVED_WORD)\n  def write_push(self, line: str) -> None  # writes the line right after the plan status line, replacing any line that starts with PUSH_PREFIX, and changes nothing else; approved(), current() and digest() are unchanged\n  (existing, unchanged) def push(self) -> str  # \"-\" with no push line, else its words in capitals: \"AWAITING CODE REVIEW\", \"APPROVED\"\n\nPackage hscaffold.module.ticket.push.approval.exception re-exports, in a sorted __all__: SETicketPushAwaiting, SETicketPushError, SETicketPushRefused.\nModule hscaffold.module.ticket.push.approval.exception.ticket_push_errors:\n  class SETicketPushError(SETicketError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE  # base of every push approval error\n  class SETicketPushAwaiting(SETicketPushError): EXIT_CODE = ExitCode.FAILURE  # the run started while the Push line awaits the code review\n  class SETicketPushRefused(SETicketPushError): EXIT_CODE = ExitCode.FAILURE  # an approval written by an agent\n  (SETicketError from hscaffold.module.ticket.exception; ExitCode from hscaffold.core.exception.enums; errors are built as Error(cause: str, action: str) like every SEError)\n\nModule hscaffold.module.ticket.push.approval.gate:\nclass PushApprovalGate(TicketFlow)  # TicketFlow from hscaffold.module.ticket.flow\n  AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"  # set, not empty, in a process started for an agent; read from self.console.probe.environment\n  AWAITING_EVENT: ClassVar[str] = \"Push awaiting code review\"\n  APPROVED_EVENT: ClassVar[str] = \"Push approved\"\n  EARLY_EVENT: ClassVar[str] = \"Push approval void: written before every task was integrated\"\n  REFUSED_EVENT: ClassVar[str] = \"Push approval refused: written by an agent\"\n  NEXT_STEP: ClassVar[str] = \"Review the code of {ticket}, then write {line} under the plan line of {path} and run: hscaffold ticket run {ticket}\"\n  def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  def check(self, ticket_id: str, complete: bool) -> bool\n    # complete: every task of the plan is integrated.\n    # No Push line -> False.\n    # Awaiting (or any text but APPROVED) and complete -> logs ERROR, raises SETicketPushAwaiting naming the line and PLAN.md. Not complete -> False.\n    # APPROVED in an agent's process -> logs ERROR, records REFUSED_EVENT in PROGRESS.md, raises SETicketPushRefused.\n    # APPROVED and not complete -> writes push_awaiting_line(), records EARLY_EVENT, logs WARNING, returns False.\n    # APPROVED and complete -> records APPROVED_EVENT unless it is the last push event already, returns True.\n    # Raises: SETicketIdInvalid, SETicketPlanMissing, SETicketPushAwaiting, SETicketPushRefused.\n  def await_review(self, ticket_id: str) -> None\n    # A Push line already APPROVED here was written during the run, so by an agent: logs ERROR and records REFUSED_EVENT.\n    # Then writes push_awaiting_line() through TicketPlanFile.write_push, records AWAITING_EVENT and prints NEXT_STEP through the console. Never commits or pushes.\n    # Raises: SETicketIdInvalid, SETicketPlanMissing (no PLAN.md).\nEvents are written through TicketProgressFile(folder).add_event (hscaffold.module.ticket.progress.progress).",
    "done_when": "The test files are collected by `uv run pytest tests/module/ticket/push/approval tests/module/ticket/plan/document/test_approve.py --collect-only -q`, where the only errors are imports of the modules the interface names. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.ticket.plan.document.document, class TicketPlanFile (existing; this ticket adds):\n  PUSH_AWAITING_WORD: ClassVar[str] = \"Awaiting code review\"\n  def push_awaiting_line(self) -> str  # \"**Push:** 🟡 Awaiting code review\": PUSH_PREFIX + \" \" + self.icons.badge(AWAITING_ENTRY, PUSH_AWAITING_WORD)\n  def push_approved_line(self) -> str  # \"**Push:** 🟢 Approved\": PUSH_PREFIX + \" \" + self.icons.badge(APPROVED_ENTRY, APPROVED_WORD)\n  def write_push(self, line: str) -> None  # writes the line right after the plan status line, replacing any line that starts with PUSH_PREFIX, and changes nothing else; approved(), current() and digest() are unchanged\n  (existing, unchanged) def push(self) -> str  # \"-\" with no push line, else its words in capitals: \"AWAITING CODE REVIEW\", \"APPROVED\"\n\nPackage hscaffold.module.ticket.push.approval.exception re-exports, in a sorted __all__: SETicketPushAwaiting, SETicketPushError, SETicketPushRefused.\nModule hscaffold.module.ticket.push.approval.exception.ticket_push_errors:\n  class SETicketPushError(SETicketError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE  # base of every push approval error\n  class SETicketPushAwaiting(SETicketPushError): EXIT_CODE = ExitCode.FAILURE  # the run started while the Push line awaits the code review\n  class SETicketPushRefused(SETicketPushError): EXIT_CODE = ExitCode.FAILURE  # an approval written by an agent\n  (SETicketError from hscaffold.module.ticket.exception; ExitCode from hscaffold.core.exception.enums; errors are built as Error(cause: str, action: str) like every SEError)\n\nModule hscaffold.module.ticket.push.approval.gate:\nclass PushApprovalGate(TicketFlow)  # TicketFlow from hscaffold.module.ticket.flow\n  AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"  # set, not empty, in a process started for an agent; read from self.console.probe.environment\n  AWAITING_EVENT: ClassVar[str] = \"Push awaiting code review\"\n  APPROVED_EVENT: ClassVar[str] = \"Push approved\"\n  EARLY_EVENT: ClassVar[str] = \"Push approval void: written before every task was integrated\"\n  REFUSED_EVENT: ClassVar[str] = \"Push approval refused: written by an agent\"\n  NEXT_STEP: ClassVar[str] = \"Review the code of {ticket}, then write {line} under the plan line of {path} and run: hscaffold ticket run {ticket}\"\n  def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  def check(self, ticket_id: str, complete: bool) -> bool\n    # complete: every task of the plan is integrated.\n    # No Push line -> False.\n    # Awaiting (or any text but APPROVED) and complete -> logs ERROR, raises SETicketPushAwaiting naming the line and PLAN.md. Not complete -> False.\n    # APPROVED in an agent's process -> logs ERROR, records REFUSED_EVENT in PROGRESS.md, raises SETicketPushRefused.\n    # APPROVED and not complete -> writes push_awaiting_line(), records EARLY_EVENT, logs WARNING, returns False.\n    # APPROVED and complete -> records APPROVED_EVENT unless it is the last push event already, returns True.\n    # Raises: SETicketIdInvalid, SETicketPlanMissing, SETicketPushAwaiting, SETicketPushRefused.\n  def await_review(self, ticket_id: str) -> None\n    # A Push line already APPROVED here was written during the run, so by an agent: logs ERROR and records REFUSED_EVENT.\n    # Then writes push_awaiting_line() through TicketPlanFile.write_push, records AWAITING_EVENT and prints NEXT_STEP through the console. Never commits or pushes.\n    # Raises: SETicketIdInvalid, SETicketPlanMissing (no PLAN.md).\nEvents are written through TicketProgressFile(folder).add_event (hscaffold.module.ticket.progress.progress).",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Write the tests of the files the review writes",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/review/record/test_record.py",
      "tests/module/ticket/review/note/test_note.py",
      "tests/module/ticket/review/diff/test_diff.py",
      "tests/module/ticket/review/exception/test_ticket_review_errors.py",
      "tests/module/ticket/progress/test_follow_up.py"
    ],
    "brief": "Write the tests of what the review reads and writes, before the code exists, on the interface below. They follow [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): its postconditions, `Files written`, and error flow 2 (a missing or unparsable findings file counts as no open finding, acceptance criterion 3).\n\n- `record/test_record.py`:\n  - `ReviewRecordFile.read()` returns None for a missing file, a file that is not JSON, and a file the model refuses, logging a WARNING.\n  - `write` then `read` round-trips a record with one blocking finding and one follow-up.\n  - The file is `tests-evidences/review-findings.json` in the ticket folder, with kebab-case keys (`follow-ups`), and is created with its folder.\n- `note/test_note.py`: `ReviewNoteFile.write` writes `REVIEW.md` in the ticket folder. It names the ticket, the mode and the rounds, lists each follow-up text, says `None.` when there is no follow-up, and holds no `{{` left from the template.\n- `diff/test_diff.py`, on a `SampleRepository` (`tests/core/git/sample_repository.py`):\n  - `text` shows the change of a tracked own file and the whole of a new untracked own file.\n  - It leaves out a changed file that is not an own file.\n  - It returns `NO_CHANGE` when nothing changed.\n  - It stages and commits nothing (index and HEAD unchanged).\n  - `fingerprint` is the same for the same text and differs for another.\n- `exception/test_ticket_review_errors.py`: the classes, their bases, their exit codes and the sorted `__all__`.\n- `tests/module/ticket/progress/test_follow_up.py` (class `TestTicketProgressFileFollowUps`):\n  - `add_follow_ups` writes a Follow-ups section after Events and adds none twice.\n  - `follow_ups` reads them back.\n  - The assumptions and events stay as they were.\n  - The heading carries the `follow-ups` icon of the document icon list.\n\nTests use `tmp_path`, real files and real Git, and no mocks.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.ticket.review.exception re-exports, in a sorted __all__: SETicketReviewBlocked, SETicketReviewError, SETicketReviewFixFailed, SETicketReviewNoVerdict.\nModule hscaffold.module.ticket.review.exception.ticket_review_errors:\n  class SETicketReviewError(SETicketError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE  # base of every review error\n  class SETicketReviewBlocked(SETicketReviewError): EXIT_CODE = ExitCode.FAILURE  # blocking findings are left after the fix rounds\n  class SETicketReviewFixFailed(SETicketReviewError): EXIT_CODE = ExitCode.FAILURE  # a fix round's worker failed or its done check did not pass\n  class SETicketReviewNoVerdict(SETicketReviewError): EXIT_CODE = ExitCode.FAILURE  # the reviewer gave no structured verdict twice\n  (SETicketError from hscaffold.module.ticket.exception; ExitCode from hscaffold.core.exception.enums; built as Error(cause: str, action: str))\n\nModule hscaffold.module.ticket.review.record.record:\nclass ReviewRecordFile\n  FOLDER: ClassVar[str] = \"tests-evidences\"\n  FILE_NAME: ClassVar[str] = \"review-findings.json\"\n  def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None  # folder: the ticket folder; self.path = folder / FOLDER / FILE_NAME\n  def read(self) -> Optional[ReviewRecord]  # None (WARNING logged) when missing, unreadable, not JSON or refused by ReviewRecord\n  def write(self, record: ReviewRecord) -> None  # JSON of record.model_dump(mode=\"json\", by_alias=True), indent 2, ensure_ascii=False, a line end at the end; creates the folder\n\nModule hscaffold.module.ticket.review.note.note:\nclass ReviewNoteFile\n  FILE_NAME: ClassVar[str] = \"REVIEW.md\"\n  TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"ticket\", \"review\")\n  TEMPLATE_FILE: ClassVar[str] = \"note.md\"  # src/hscaffold/conf/templates/ticket/review/note.md, placeholders {{ticket}}, {{mode}}, {{rounds}}, {{follow-ups}}\n  NONE: ClassVar[str] = \"None.\"\n  def __init__(self, folder: Path, text_file: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None  # self.path = folder / FILE_NAME\n  def render(self, record: ReviewRecord) -> str\n  def write(self, record: ReviewRecord) -> None\n\nModule hscaffold.module.ticket.review.diff.diff:\nclass ReviewDiff\n  NO_CHANGE: ClassVar[str] = \"No change.\"\n  def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None  # GitProcess from hscaffold.core.git.process.process, a new one when None\n  def fingerprint(self, text: str) -> str  # hexadecimal SHA-256 of the text\n  async def text(self, own_files: Sequence[str]) -> str  # the diff against HEAD of the own files (a path ending in \"/\" is a folder): tracked changes, then each new untracked file in full as an added file; NO_CHANGE when empty; never stages, commits or changes the tree\n\nModule hscaffold.module.ticket.progress.progress, class TicketProgressFile (existing; this ticket adds):\n  FOLLOW_UPS: ClassVar[str] = \"## Follow-ups\"\n  FOLLOW_UPS_ENTRY: ClassVar[str] = \"follow-ups\"\n  def follow_ups(self) -> List[str]  # the bullets of the Follow-ups section, empty when absent\n  def add_follow_ups(self, follow_ups: List[str]) -> None  # one bullet each, none twice, a line break becoming a space; the section is created after Events\n\nModels used (hscaffold.model.module.ticket.review): ReviewRecord(ticket: str, mode: ReviewMode, rounds: int = 0, tree: Optional[str] = None, blocking: List[ReviewFinding] = [], follow_ups alias \"follow-ups\": List[ReviewFinding] = [], property blocked -> bool) in record.record; ReviewFinding(lens: str = \"specifications\", severity: FindingSeverity, file: Optional[str] = None, line: Optional[int] = None, text: str) in finding.finding; enums FindingSeverity(BLOCKING=\"blocking\", FOLLOW_UP=\"follow-up\") and ReviewMode(CONFIRM=\"confirm\", FULL=\"full\") in enums.",
    "done_when": "The test files are collected by `uv run pytest tests/module/ticket/review/record tests/module/ticket/review/note tests/module/ticket/review/diff tests/module/ticket/review/exception tests/module/ticket/progress/test_follow_up.py --collect-only -q`, where the only errors are imports of the modules the interface names. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Package hscaffold.module.ticket.review.exception re-exports, in a sorted __all__: SETicketReviewBlocked, SETicketReviewError, SETicketReviewFixFailed, SETicketReviewNoVerdict.\nModule hscaffold.module.ticket.review.exception.ticket_review_errors:\n  class SETicketReviewError(SETicketError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE  # base of every review error\n  class SETicketReviewBlocked(SETicketReviewError): EXIT_CODE = ExitCode.FAILURE  # blocking findings are left after the fix rounds\n  class SETicketReviewFixFailed(SETicketReviewError): EXIT_CODE = ExitCode.FAILURE  # a fix round's worker failed or its done check did not pass\n  class SETicketReviewNoVerdict(SETicketReviewError): EXIT_CODE = ExitCode.FAILURE  # the reviewer gave no structured verdict twice\n  (SETicketError from hscaffold.module.ticket.exception; ExitCode from hscaffold.core.exception.enums; built as Error(cause: str, action: str))\n\nModule hscaffold.module.ticket.review.record.record:\nclass ReviewRecordFile\n  FOLDER: ClassVar[str] = \"tests-evidences\"\n  FILE_NAME: ClassVar[str] = \"review-findings.json\"\n  def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None  # folder: the ticket folder; self.path = folder / FOLDER / FILE_NAME\n  def read(self) -> Optional[ReviewRecord]  # None (WARNING logged) when missing, unreadable, not JSON or refused by ReviewRecord\n  def write(self, record: ReviewRecord) -> None  # JSON of record.model_dump(mode=\"json\", by_alias=True), indent 2, ensure_ascii=False, a line end at the end; creates the folder\n\nModule hscaffold.module.ticket.review.note.note:\nclass ReviewNoteFile\n  FILE_NAME: ClassVar[str] = \"REVIEW.md\"\n  TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"ticket\", \"review\")\n  TEMPLATE_FILE: ClassVar[str] = \"note.md\"  # src/hscaffold/conf/templates/ticket/review/note.md, placeholders {{ticket}}, {{mode}}, {{rounds}}, {{follow-ups}}\n  NONE: ClassVar[str] = \"None.\"\n  def __init__(self, folder: Path, text_file: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None  # self.path = folder / FILE_NAME\n  def render(self, record: ReviewRecord) -> str\n  def write(self, record: ReviewRecord) -> None\n\nModule hscaffold.module.ticket.review.diff.diff:\nclass ReviewDiff\n  NO_CHANGE: ClassVar[str] = \"No change.\"\n  def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None  # GitProcess from hscaffold.core.git.process.process, a new one when None\n  def fingerprint(self, text: str) -> str  # hexadecimal SHA-256 of the text\n  async def text(self, own_files: Sequence[str]) -> str  # the diff against HEAD of the own files (a path ending in \"/\" is a folder): tracked changes, then each new untracked file in full as an added file; NO_CHANGE when empty; never stages, commits or changes the tree\n\nModule hscaffold.module.ticket.progress.progress, class TicketProgressFile (existing; this ticket adds):\n  FOLLOW_UPS: ClassVar[str] = \"## Follow-ups\"\n  FOLLOW_UPS_ENTRY: ClassVar[str] = \"follow-ups\"\n  def follow_ups(self) -> List[str]  # the bullets of the Follow-ups section, empty when absent\n  def add_follow_ups(self, follow_ups: List[str]) -> None  # one bullet each, none twice, a line break becoming a space; the section is created after Events\n\nModels used (hscaffold.model.module.ticket.review): ReviewRecord(ticket: str, mode: ReviewMode, rounds: int = 0, tree: Optional[str] = None, blocking: List[ReviewFinding] = [], follow_ups alias \"follow-ups\": List[ReviewFinding] = [], property blocked -> bool) in record.record; ReviewFinding(lens: str = \"specifications\", severity: FindingSeverity, file: Optional[str] = None, line: Optional[int] = None, text: str) in finding.finding; enums FindingSeverity(BLOCKING=\"blocking\", FOLLOW_UP=\"follow-up\") and ReviewMode(CONFIRM=\"confirm\", FULL=\"full\") in enums.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Write the tests of the reviewer agent call",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/review/agent/stand_in_reviewer.py",
      "tests/module/ticket/review/agent/test_agent.py"
    ],
    "brief": "Write the tests of `ReviewAgent`, the call that asks the reviewer agent for a structured verdict, before the code exists, on the interface below. They follow:\n- [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): main flow steps 1 to 3, error flow 3, `AI involvement` (the reviewer is read-only), acceptance criteria 5 and 6\n- [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md): an assumption that contradicts the specifications is blocking\n- [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md): the reviewer is the `reviewer` agent kind\n\n`stand_in_reviewer.py` holds one class, a stand-in AI tool built on the `StandInAiToolAdapter` that `tests/module/ticket/run/stand_in_worker.py` uses. It starts a real process that answers, in turn, each JSON answer of a scripted list, and keeps every request it got.\n\nCases:\n- A full review fills `full.md`, a confirm review fills `confirm.md`. The prompt holds `Agent: reviewer`, `Task: review`, the ticket ID, the diff, each assumption given and, for a confirm review, each open finding's text.\n- The prompt says that an assumption contradicting the specifications is a blocking finding.\n- The request runs the `reviewer` kind with only read-only tools.\n- A scripted answer with one blocking and one follow-up finding gives a `ReviewAnswer` with one of each.\n- A stand-in that marks a contradicting assumption as blocking gives a blocking finding (criterion 5).\n- A first answer that is not a valid verdict is asked once more, and the second answer is used.\n- Two invalid answers raise `SETicketReviewNoVerdict` with an ERROR log, and no approval is returned.\n- `values` returns exactly the placeholder keys of the interface.\n\nWrite `harness.yaml` in `tmp_path` as the tests of `tests/module/ticket/run/` do.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.review.agent.agent:\nclass ReviewAgent\n  TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"ticket\", \"review\")\n  FULL_FILE: ClassVar[str] = \"full.md\"  # src/hscaffold/conf/templates/ticket/review/full.md\n  CONFIRM_FILE: ClassVar[str] = \"confirm.md\"  # src/hscaffold/conf/templates/ticket/review/confirm.md\n  ATTEMPTS_MAX: ClassVar[int] = 2\n  def __init__(self, root: Path, agent: Optional[TicketAgent] = None, logger: Optional[Logger] = None) -> None  # TicketAgent from hscaffold.module.ticket.agent.agent, TicketAgent(root) when None\n  def values(self, ticket_id: str, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> Dict[str, str]  # keys exactly: \"ticket\", \"ticket-file\" (docs/tickets/<ID>/TICKET.md), \"diff\", \"assumptions\" (one \"- \" bullet each, \"None.\" when empty), \"findings\" (one \"- \" bullet per finding with its file and text, \"None.\" when empty)\n  async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer\n    # Runs AgentKind.REVIEWER through TicketAgent.ask(config, AgentKind.REVIEWER, ticket_id, <template of mode>, values) (TicketAgent gives the read-only tools).\n    # An answer refused by ReviewAnswer.model_validate (SEInvalidReviewAnswerException) or SETicketAgentAnswerInvalid is asked once more, at most ATTEMPTS_MAX attempts in all.\n    # Then logs ERROR and raises SETicketReviewNoVerdict.\n    # Raises: SETicketReviewNoVerdict, SETicketToolMissing.\nThe templates full.md and confirm.md start with the lines \"Agent: reviewer\", \"Ticket: {{ticket}}\", \"Task: review\". They use the placeholders {{ticket}}, {{ticket-file}}, {{diff}}, {{assumptions}}, {{findings}} and say:\n- that an assumption contradicting the specifications is a blocking finding;\n- what is blocking (wrong behaviour, safety, an unmet criterion, a rule violation that breaks the checks) and what is a follow-up (everything else, and when in doubt);\n- that the answer is one JSON object {\"verdict\": \"approve\"|\"changes\", \"findings\": [{\"lens\", \"severity\": \"blocking\"|\"follow-up\", \"file\", \"line\", \"text\"}]}.\nconfirm.md asks only whether each listed finding is fixed, and returns those still open as blocking.\n\nTypes used: HarnessConfig from hscaffold.model.core.config.harness.config.config; AgentKind from hscaffold.model.extension.adapter.ai.run.enums; ReviewMode from hscaffold.model.module.ticket.review.enums; ReviewFinding from hscaffold.model.module.ticket.review.finding.finding; ReviewAnswer (verdict: ReviewDecision, findings: List[ReviewFinding], properties blocking and follow_ups) from hscaffold.model.module.ticket.review.answer.answer; SEInvalidReviewAnswerException from hscaffold.model.module.ticket.review.answer.exception; SETicketReviewNoVerdict from hscaffold.module.ticket.review.exception; SETicketAgentAnswerInvalid and SETicketToolMissing from hscaffold.module.ticket.exception.",
    "done_when": "`uv run pytest tests/module/ticket/review/agent --collect-only -q` collects the tests, where the only errors are imports of the modules the interface names. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.ticket.review.agent.agent:\nclass ReviewAgent\n  TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"ticket\", \"review\")\n  FULL_FILE: ClassVar[str] = \"full.md\"  # src/hscaffold/conf/templates/ticket/review/full.md\n  CONFIRM_FILE: ClassVar[str] = \"confirm.md\"  # src/hscaffold/conf/templates/ticket/review/confirm.md\n  ATTEMPTS_MAX: ClassVar[int] = 2\n  def __init__(self, root: Path, agent: Optional[TicketAgent] = None, logger: Optional[Logger] = None) -> None  # TicketAgent from hscaffold.module.ticket.agent.agent, TicketAgent(root) when None\n  def values(self, ticket_id: str, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> Dict[str, str]  # keys exactly: \"ticket\", \"ticket-file\" (docs/tickets/<ID>/TICKET.md), \"diff\", \"assumptions\" (one \"- \" bullet each, \"None.\" when empty), \"findings\" (one \"- \" bullet per finding with its file and text, \"None.\" when empty)\n  async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer\n    # Runs AgentKind.REVIEWER through TicketAgent.ask(config, AgentKind.REVIEWER, ticket_id, <template of mode>, values) (TicketAgent gives the read-only tools).\n    # An answer refused by ReviewAnswer.model_validate (SEInvalidReviewAnswerException) or SETicketAgentAnswerInvalid is asked once more, at most ATTEMPTS_MAX attempts in all.\n    # Then logs ERROR and raises SETicketReviewNoVerdict.\n    # Raises: SETicketReviewNoVerdict, SETicketToolMissing.\nThe templates full.md and confirm.md start with the lines \"Agent: reviewer\", \"Ticket: {{ticket}}\", \"Task: review\". They use the placeholders {{ticket}}, {{ticket-file}}, {{diff}}, {{assumptions}}, {{findings}} and say:\n- that an assumption contradicting the specifications is a blocking finding;\n- what is blocking (wrong behaviour, safety, an unmet criterion, a rule violation that breaks the checks) and what is a follow-up (everything else, and when in doubt);\n- that the answer is one JSON object {\"verdict\": \"approve\"|\"changes\", \"findings\": [{\"lens\", \"severity\": \"blocking\"|\"follow-up\", \"file\", \"line\", \"text\"}]}.\nconfirm.md asks only whether each listed finding is fixed, and returns those still open as blocking.\n\nTypes used: HarnessConfig from hscaffold.model.core.config.harness.config.config; AgentKind from hscaffold.model.extension.adapter.ai.run.enums; ReviewMode from hscaffold.model.module.ticket.review.enums; ReviewFinding from hscaffold.model.module.ticket.review.finding.finding; ReviewAnswer (verdict: ReviewDecision, findings: List[ReviewFinding], properties blocking and follow_ups) from hscaffold.model.module.ticket.review.answer.answer; SEInvalidReviewAnswerException from hscaffold.model.module.ticket.review.answer.exception; SETicketReviewNoVerdict from hscaffold.module.ticket.review.exception; SETicketAgentAnswerInvalid and SETicketToolMissing from hscaffold.module.ticket.exception.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Write the tests of the review flow",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/review/review/helpers.py",
      "tests/module/ticket/review/review/stand_in_agent.py",
      "tests/module/ticket/review/review/test_round.py",
      "tests/module/ticket/review/review/test_confirm.py",
      "tests/module/ticket/review/review/test_stop.py"
    ],
    "brief": "Write the tests of `TicketReview`, the step that reviews a ticket until no blocking finding is left, before the code exists, on the interface below. They follow:\n- [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): main flow, alternative flows 1 and 2, error flows 1 and 2, postconditions, criteria 1 to 4\n- [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)\n- TICKET.md criteria 1, 3 and 4\n\nThe stand-ins, with no mocks:\n- `stand_in_agent.py`: one class, a subclass of `ReviewAgent` whose `review` returns scripted `ReviewAnswer`s in turn and keeps each (mode, findings) it was called with.\n- `helpers.py`:\n  - builds a `SampleRepository` (`tests/core/git/sample_repository.py`) with `harness.yaml` and an approved plan (`write_approved_plan` of `tests/module/ticket/run/helpers.py`);\n  - gives a stand-in fixer, a small class whose `async def fix(findings)` records each call and returns the ids it fixed;\n  - builds findings.\n\nCases:\n- `test_round.py` (criterion 1): a reviewer that first answers `changes` with one blocking and one follow-up finding, then approves on confirm, gives one full review, then one fix round with only the blocking finding, then one confirm review with only that finding. The record has an empty blocking list. `REVIEW.md` exists. The follow-up is under Follow-ups of `PROGRESS.md` and does not hold the ticket. `review()` returns the record.\n- `test_confirm.py`:\n  - Criterion 3: with `review-findings.json` holding blocking findings, the first call is a confirm review on exactly those findings and no full review happens.\n  - UC-F5-06 criterion 3: a missing or unparsable findings file gives a full review.\n  - At most one full review per run.\n- `test_stop.py`:\n  - Criterion 4: blocking findings still open after `FIX_ROUNDS_MAX` rounds raise `SETicketReviewBlocked`. The findings file then holds them, `STOPPED_EVENT` is in `PROGRESS.md`, `REVIEW.md` is not written, and no second full review happens.\n  - A `SETicketReviewNoVerdict` from the agent propagates and nothing is approved.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.review.review:\nclass TicketReview(TicketFlow)  # TicketFlow from hscaffold.module.ticket.flow\n  FIX_ROUNDS_MAX: ClassVar[int] = 2\n  FULL_EVENT: ClassVar[str] = \"Review: full review\"\n  CONFIRM_EVENT: ClassVar[str] = \"Review: confirm-only review of {count} blocking findings\"\n  APPROVED_EVENT: ClassVar[str] = \"Review approved: {count} follow-ups\"\n  STOPPED_EVENT: ClassVar[str] = \"Review stopped: {count} blocking findings left\"\n  def __init__(self, root: Path, ticket_id: str, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console: Optional[TerminalConsole] = None, agent: Optional[ReviewAgent] = None, diff: Optional[ReviewDiff] = None, logger: Optional[Logger] = None) -> None\n    # agent: ReviewAgent(root) when None; diff: ReviewDiff(root) when None\n  async def review(self) -> ReviewRecord\n    # 1. ReviewRecordFile(folder).read(): a record with blocking findings starts a confirm review on them (CONFIRM_EVENT); else one full review (FULL_EVENT), at most once per run.\n    # 2. Each review gets self.harness(), the diff of own_files (ReviewDiff.text), the assumptions of PROGRESS.md and the open blocking findings.\n    # 3. While blocking findings are left and fewer than FIX_ROUNDS_MAX rounds were done: await fixer(blocking), then a confirm review of those findings only.\n    # 4. Blocking left: writes ReviewRecord(mode, rounds, tree=fingerprint, blocking, follow-ups), records STOPPED_EVENT, logs ERROR, raises SETicketReviewBlocked.\n    # 5. None left: writes the record with an empty blocking list, writes REVIEW.md (ReviewNoteFile), adds the follow-up texts to PROGRESS.md (add_follow_ups), records APPROVED_EVENT, returns the record.\n    # Raises: SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketReviewBlocked, SETicketReviewFixFailed, SETicketReviewNoVerdict.\n\nCollaborators (built by other tasks):\n- hscaffold.module.ticket.review.agent.agent.ReviewAgent:\n  __init__(self, root: Path, agent: Optional[TicketAgent] = None, logger: Optional[Logger] = None)\n  async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer\n- hscaffold.module.ticket.review.diff.diff.ReviewDiff:\n  __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)\n  def fingerprint(self, text: str) -> str\n  async def text(self, own_files: Sequence[str]) -> str\n- hscaffold.module.ticket.review.record.record.ReviewRecordFile(folder: Path): path is folder/tests-evidences/review-findings.json; read() -> Optional[ReviewRecord]; write(record) -> None\n- hscaffold.module.ticket.review.note.note.ReviewNoteFile(folder: Path): path is folder/REVIEW.md; write(record: ReviewRecord) -> None\n- hscaffold.module.ticket.progress.progress.TicketProgressFile: assumptions() -> List[str], events() -> List[str], add_event(text), follow_ups() -> List[str], add_follow_ups(List[str])\n- hscaffold.module.ticket.review.exception: SETicketReviewBlocked, SETicketReviewError, SETicketReviewFixFailed, SETicketReviewNoVerdict\n- models: ReviewRecord, ReviewFinding, ReviewAnswer, ReviewMode, ReviewDecision, FindingSeverity of hscaffold.model.module.ticket.review (record.record, finding.finding, answer.answer, enums)",
    "done_when": "`uv run pytest tests/module/ticket/review/review --collect-only -q` collects the tests, where the only errors are imports of the modules the interface names. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.ticket.review.review:\nclass TicketReview(TicketFlow)  # TicketFlow from hscaffold.module.ticket.flow\n  FIX_ROUNDS_MAX: ClassVar[int] = 2\n  FULL_EVENT: ClassVar[str] = \"Review: full review\"\n  CONFIRM_EVENT: ClassVar[str] = \"Review: confirm-only review of {count} blocking findings\"\n  APPROVED_EVENT: ClassVar[str] = \"Review approved: {count} follow-ups\"\n  STOPPED_EVENT: ClassVar[str] = \"Review stopped: {count} blocking findings left\"\n  def __init__(self, root: Path, ticket_id: str, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console: Optional[TerminalConsole] = None, agent: Optional[ReviewAgent] = None, diff: Optional[ReviewDiff] = None, logger: Optional[Logger] = None) -> None\n    # agent: ReviewAgent(root) when None; diff: ReviewDiff(root) when None\n  async def review(self) -> ReviewRecord\n    # 1. ReviewRecordFile(folder).read(): a record with blocking findings starts a confirm review on them (CONFIRM_EVENT); else one full review (FULL_EVENT), at most once per run.\n    # 2. Each review gets self.harness(), the diff of own_files (ReviewDiff.text), the assumptions of PROGRESS.md and the open blocking findings.\n    # 3. While blocking findings are left and fewer than FIX_ROUNDS_MAX rounds were done: await fixer(blocking), then a confirm review of those findings only.\n    # 4. Blocking left: writes ReviewRecord(mode, rounds, tree=fingerprint, blocking, follow-ups), records STOPPED_EVENT, logs ERROR, raises SETicketReviewBlocked.\n    # 5. None left: writes the record with an empty blocking list, writes REVIEW.md (ReviewNoteFile), adds the follow-up texts to PROGRESS.md (add_follow_ups), records APPROVED_EVENT, returns the record.\n    # Raises: SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketReviewBlocked, SETicketReviewFixFailed, SETicketReviewNoVerdict.\n\nCollaborators (built by other tasks):\n- hscaffold.module.ticket.review.agent.agent.ReviewAgent:\n  __init__(self, root: Path, agent: Optional[TicketAgent] = None, logger: Optional[Logger] = None)\n  async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer\n- hscaffold.module.ticket.review.diff.diff.ReviewDiff:\n  __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)\n  def fingerprint(self, text: str) -> str\n  async def text(self, own_files: Sequence[str]) -> str\n- hscaffold.module.ticket.review.record.record.ReviewRecordFile(folder: Path): path is folder/tests-evidences/review-findings.json; read() -> Optional[ReviewRecord]; write(record) -> None\n- hscaffold.module.ticket.review.note.note.ReviewNoteFile(folder: Path): path is folder/REVIEW.md; write(record: ReviewRecord) -> None\n- hscaffold.module.ticket.progress.progress.TicketProgressFile: assumptions() -> List[str], events() -> List[str], add_event(text), follow_ups() -> List[str], add_follow_ups(List[str])\n- hscaffold.module.ticket.review.exception: SETicketReviewBlocked, SETicketReviewError, SETicketReviewFixFailed, SETicketReviewNoVerdict\n- models: ReviewRecord, ReviewFinding, ReviewAnswer, ReviewMode, ReviewDecision, FindingSeverity of hscaffold.model.module.ticket.review (record.record, finding.finding, answer.answer, enums)",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Write the tests of the fix round",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/review/fix/test_fix.py"
    ],
    "brief": "Write the tests of `ReviewFixRound`, before the code exists, on the interface below. It sends the blocking findings only to the tasks that own their files, integrates their fixes, then runs the done check. It follows [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md) (alternative flow 1, `AI involvement`: fixers change only the files of the findings they own) and [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md).\n\nSet up as `tests/module/ticket/run/run/test_waves.py` does: a `SampleRepository`, `write_approved_plan`, and `StandInWorkerAdapter` from `tests/module/ticket/run/stand_in_worker.py`. Integrate the plan once through `TicketRun` before the fix. For the done check, use a `DoneCheck` on the stand-in packs of `tests/module/ticket/done/check/` (`fixed_pack_set.py`, `stand_in_pack.py`).\n\nCases:\n- `owners` maps a finding to the first task in plan order whose files hold its file, and leaves out (WARNING logged) a finding with no file or with no owner.\n- `fix` runs only the owning task's worker once, with an instruction holding the finding's text, and integrates it. The fixed file is in the working tree and nothing is committed.\n- It returns the fixed task ids.\n- A passing done check lets it return. A failing one raises `SETicketReviewFixFailed`.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.review.fix.fix:\nclass ReviewFixRound\n  INSTRUCTION: ClassVar[str] = \"Fix these blocking review findings, and only them: {findings}\"\n  def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, load: TicketTestLoad, integration: TicketIntegration, done: Optional[DoneCheck] = None, logger: Optional[Logger] = None) -> None  # done: DoneCheck(root) when None\n  def owners(self, findings: List[ReviewFinding]) -> Dict[str, List[ReviewFinding]]  # task id -> its findings; the owner is the first task in plan order whose files hold the finding's file; a finding with no file or no owner is left out with a WARNING\n  async def fix(self, findings: List[ReviewFinding]) -> List[str]\n    # For each owner: TaskWorkerFactory(root, ticket_id, task, adapter, load, instruction=INSTRUCTION.format(...)).create().execute().\n    # Then await integration.integrate(ids), then await done.check(ticket_id); returns the fixed task ids.\n    # Raises SETicketReviewFixFailed (ERROR logged) when a worker does not hand off or the done report has not passed.\n\nTypes used: PlanTask from hscaffold.model.engine.orchestrator.run.graph.task.task; AiToolAdapter from hscaffold.extension.adapter.ai.tool; TicketTestLoad from hscaffold.module.ticket.run.load.load; TicketIntegration from hscaffold.module.ticket.run.integration.integration (async integrate(task_ids: List[str]) -> Dict[str, List[str]]); TaskWorkerFactory from hscaffold.module.ticket.run.worker.factory.factory; DoneCheck from hscaffold.module.ticket.done.check.check (async check(ticket_id, own_files=None) -> DoneReport, property passed); ReviewFinding from hscaffold.model.module.ticket.review.finding.finding; SETicketReviewFixFailed from hscaffold.module.ticket.review.exception.",
    "done_when": "`uv run pytest tests/module/ticket/review/fix --collect-only -q` collects the tests, where the only errors are imports of the modules the interface names. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.ticket.review.fix.fix:\nclass ReviewFixRound\n  INSTRUCTION: ClassVar[str] = \"Fix these blocking review findings, and only them: {findings}\"\n  def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, load: TicketTestLoad, integration: TicketIntegration, done: Optional[DoneCheck] = None, logger: Optional[Logger] = None) -> None  # done: DoneCheck(root) when None\n  def owners(self, findings: List[ReviewFinding]) -> Dict[str, List[ReviewFinding]]  # task id -> its findings; the owner is the first task in plan order whose files hold the finding's file; a finding with no file or no owner is left out with a WARNING\n  async def fix(self, findings: List[ReviewFinding]) -> List[str]\n    # For each owner: TaskWorkerFactory(root, ticket_id, task, adapter, load, instruction=INSTRUCTION.format(...)).create().execute().\n    # Then await integration.integrate(ids), then await done.check(ticket_id); returns the fixed task ids.\n    # Raises SETicketReviewFixFailed (ERROR logged) when a worker does not hand off or the done report has not passed.\n\nTypes used: PlanTask from hscaffold.model.engine.orchestrator.run.graph.task.task; AiToolAdapter from hscaffold.extension.adapter.ai.tool; TicketTestLoad from hscaffold.module.ticket.run.load.load; TicketIntegration from hscaffold.module.ticket.run.integration.integration (async integrate(task_ids: List[str]) -> Dict[str, List[str]]); TaskWorkerFactory from hscaffold.module.ticket.run.worker.factory.factory; DoneCheck from hscaffold.module.ticket.done.check.check (async check(ticket_id, own_files=None) -> DoneReport, property passed); ReviewFinding from hscaffold.model.module.ticket.review.finding.finding; SETicketReviewFixFailed from hscaffold.module.ticket.review.exception.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Write the tests of the run that ends awaiting the code review",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/run/run/test_push.py",
      "tests/module/ticket/run/stand_in_worker.py",
      "tests/module/ticket/run/helpers.py"
    ],
    "brief": "Write the tests of `hscaffold ticket run` with the review and the push gate wired in, before the code exists, on the interface below. They follow:\n- [UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md): criteria 1, 2 and 5, alternative flow 3\n- [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)\n- [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): step 6\n- [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)\n- TICKET.md criteria 2, 6 and 7\n\nChanges to the stand-ins:\n- `stand_in_worker.py`: change the default step of `WORKER_SCRIPT` so that an agent named `reviewer` (prompt line `Agent: reviewer`, task `review`) answers `{\"verdict\": \"approve\", \"findings\": []}` unless the scenario scripts other answers for the key `review`. Every existing test of `tests/module/ticket/run/` must still pass unchanged.\n- `helpers.py`: add only what the new tests share.\n\nCases in `test_push.py`, class `TestTicketRunPush`, on a `SampleRepository` as `test_waves.py` does:\n- Criterion 2: a complete run ends with `ExitCode.SUCCESS`, HEAD unchanged, nothing staged, `PLAN.md` holding `**Push:** 🟡 Awaiting code review` right after the plan line, and `REVIEW.md` and `tests-evidences/review-findings.json` written.\n- Criterion 6: a second `execute()` while the line still says awaiting raises `SETicketPushAwaiting`, whose cause names the line. Its exit code is not `SUCCESS`, HEAD is unchanged and no worker or reviewer runs again.\n- An approval written before every task is integrated does not count: the run works its waves and ends awaiting again.\n- Criterion 7: with the line set to Approved and `HSCAFFOLD_AGENT` set in the console's `ModeProbe` environment, `SETicketPushRefused` is raised and `PROGRESS.md` records the refusal.\n- With a person's approval on a complete ticket, the run keeps the approval line, runs no agent, commits nothing and ends with `SUCCESS`.\n- A reviewer that keeps a blocking finding past the fix rounds makes the run raise `SETicketReviewBlocked`, with no Push line written.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.run.run, class TicketRun(AsyncRunnable) (existing; constructor and factory unchanged: TicketRun(root, ticket_id, console=None, adapter=None, load=None, limit=None, logger=None)). This ticket adds:\n  push_approved: bool  # attribute, False until initialize reads a person's approval of a complete ticket\n  async def initialize(self) -> None\n    # After the journal and the clean-up of the worktrees, calls PushApprovalGate(root, console).check(identifier, complete=<every plan task integrated>) and keeps its result in push_approved.\n    # Raises, besides the existing errors: SETicketPushAwaiting, SETicketPushRefused.\n  async def run(self) -> None\n    # push_approved: runs no wave and no review, keeps the approval, prints DONE_LINE, exit_code SUCCESS, commits nothing.\n    # Else, after the waves: await TicketReview(root, ticket_id, own_files, ReviewFixRound(root, ticket_id, plan_tasks, adapter, load, integration).fix, console).review(), then PushApprovalGate(root, console).await_review(ticket_id), then DONE_LINE and SUCCESS.\n    # Raises: SETicketReviewBlocked, SETicketReviewFixFailed, SETicketReviewNoVerdict.\n\nUsed:\n- hscaffold.module.ticket.push.approval.gate.PushApprovalGate(root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) with:\n  AGENT_VARIABLE = \"HSCAFFOLD_AGENT\"\n  REFUSED_EVENT = \"Push approval refused: written by an agent\"\n  AWAITING_EVENT = \"Push awaiting code review\"\n  def check(self, ticket_id: str, complete: bool) -> bool\n  def await_review(self, ticket_id: str) -> None\n- hscaffold.module.ticket.push.approval.exception: SETicketPushAwaiting, SETicketPushError, SETicketPushRefused (EXIT_CODE ExitCode.FAILURE)\n- hscaffold.module.ticket.review.review.TicketReview(root, ticket_id, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console=None, agent=None, diff=None, logger=None); async review() -> ReviewRecord\n- hscaffold.module.ticket.review.fix.fix.ReviewFixRound(root, ticket_id, tasks, adapter, load, integration, done=None, logger=None); async fix(findings) -> List[str]\n- hscaffold.module.ticket.review.exception: SETicketReviewBlocked, SETicketReviewFixFailed, SETicketReviewNoVerdict\n- hscaffold.module.ticket.plan.document.document.TicketPlanFile: push() -> str, push_awaiting_line() -> str, push_approved_line() -> str, write_push(line: str) -> None\n- hscaffold.core.terminal.output.mode.mode.ModeProbe(environment: Optional[Mapping[str, str]] = None, ...); TerminalConsole(probe=...)",
    "done_when": "`uv run pytest tests/module/ticket/run/run/test_push.py --collect-only -q` collects the tests, where the only errors are imports of the modules the interface names. `uv run pytest tests/module/ticket/run -n 2 --deselect tests/module/ticket/run/run/test_push.py` still passes with the changed stand-in. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.module.ticket.run.run, class TicketRun(AsyncRunnable) (existing; constructor and factory unchanged: TicketRun(root, ticket_id, console=None, adapter=None, load=None, limit=None, logger=None)). This ticket adds:\n  push_approved: bool  # attribute, False until initialize reads a person's approval of a complete ticket\n  async def initialize(self) -> None\n    # After the journal and the clean-up of the worktrees, calls PushApprovalGate(root, console).check(identifier, complete=<every plan task integrated>) and keeps its result in push_approved.\n    # Raises, besides the existing errors: SETicketPushAwaiting, SETicketPushRefused.\n  async def run(self) -> None\n    # push_approved: runs no wave and no review, keeps the approval, prints DONE_LINE, exit_code SUCCESS, commits nothing.\n    # Else, after the waves: await TicketReview(root, ticket_id, own_files, ReviewFixRound(root, ticket_id, plan_tasks, adapter, load, integration).fix, console).review(), then PushApprovalGate(root, console).await_review(ticket_id), then DONE_LINE and SUCCESS.\n    # Raises: SETicketReviewBlocked, SETicketReviewFixFailed, SETicketReviewNoVerdict.\n\nUsed:\n- hscaffold.module.ticket.push.approval.gate.PushApprovalGate(root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) with:\n  AGENT_VARIABLE = \"HSCAFFOLD_AGENT\"\n  REFUSED_EVENT = \"Push approval refused: written by an agent\"\n  AWAITING_EVENT = \"Push awaiting code review\"\n  def check(self, ticket_id: str, complete: bool) -> bool\n  def await_review(self, ticket_id: str) -> None\n- hscaffold.module.ticket.push.approval.exception: SETicketPushAwaiting, SETicketPushError, SETicketPushRefused (EXIT_CODE ExitCode.FAILURE)\n- hscaffold.module.ticket.review.review.TicketReview(root, ticket_id, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console=None, agent=None, diff=None, logger=None); async review() -> ReviewRecord\n- hscaffold.module.ticket.review.fix.fix.ReviewFixRound(root, ticket_id, tasks, adapter, load, integration, done=None, logger=None); async fix(findings) -> List[str]\n- hscaffold.module.ticket.review.exception: SETicketReviewBlocked, SETicketReviewFixFailed, SETicketReviewNoVerdict\n- hscaffold.module.ticket.plan.document.document.TicketPlanFile: push() -> str, push_awaiting_line() -> str, push_approved_line() -> str, write_push(line: str) -> None\n- hscaffold.core.terminal.output.mode.mode.ModeProbe(environment: Optional[Mapping[str, str]] = None, ...); TerminalConsole(probe=...)",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Write the review models",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/review/__init__.py",
      "src/hscaffold/model/module/ticket/review/enums.py",
      "src/hscaffold/model/module/ticket/review/finding/__init__.py",
      "src/hscaffold/model/module/ticket/review/finding/finding.py",
      "src/hscaffold/model/module/ticket/review/finding/exception/__init__.py",
      "src/hscaffold/model/module/ticket/review/finding/exception/review_finding_exceptions.py",
      "src/hscaffold/model/module/ticket/review/answer/__init__.py",
      "src/hscaffold/model/module/ticket/review/answer/answer.py",
      "src/hscaffold/model/module/ticket/review/answer/exception/__init__.py",
      "src/hscaffold/model/module/ticket/review/answer/exception/review_answer_exceptions.py",
      "src/hscaffold/model/module/ticket/review/record/__init__.py",
      "src/hscaffold/model/module/ticket/review/record/record.py",
      "src/hscaffold/model/module/ticket/review/record/exception/__init__.py",
      "src/hscaffold/model/module/ticket/review/record/exception/review_record_exceptions.py"
    ],
    "brief": "Write the Pydantic models of a ticket review on the interface below, until the tests of K01 in `tests/model/module/ticket/review/` pass. They serve the review use case [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md):\n- the reviewer's verdict, approve or changes;\n- findings that are blocking or follow-up, each naming its lens;\n- `review-findings.json`, which keeps the blocking findings of a stop and the follow-ups.\n\nFollow `AGENT.md` \"Pydantic models\":\n- every field has a `Field(description=...)` and its `validate_<field>` (`mode=\"before\"`, no `@classmethod`) raising its own exception;\n- `None` becomes the default, `bool` is refused for numbers, strings are stripped and empty ones refused;\n- `extra=\"forbid\"`, `frozen=True`.\n\nThe models import only `hscaffold.model` and `hscaffold.core.exception`, and never log (D37). The exceptions are grouped as the interface says, each package's `__init__.py` re-exporting them in a sorted `__all__`. Enum values and JSON keys are kebab-case (D38), and each enum is `@unique` with its members under `Attributes:`. Mirror the T5.08 models in `src/hscaffold/model/module/ticket/done/` for the shape. Folders follow [the repository layout](docs/specs/03-technical/repository-layout.md).\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.ticket.review (models only: they import only hscaffold.model and hscaffold.core.exception, and never log).\n\nModule hscaffold.model.module.ticket.review.enums (each enum a @unique StrEnum, sorted by name):\n- class FindingSeverity(StrEnum): BLOCKING = \"blocking\"; FOLLOW_UP = \"follow-up\"\n- class ReviewDecision(StrEnum): APPROVE = \"approve\"; CHANGES = \"changes\"\n- class ReviewMode(StrEnum): CONFIRM = \"confirm\"; FULL = \"full\"\n\nModule hscaffold.model.module.ticket.review.finding.finding:\nclass ReviewFinding(BaseModel)  # model_config extra=\"forbid\", frozen=True\n  LINE_MIN: ClassVar[int] = 1\n  LENS_DEFAULT: ClassVar[str] = \"specifications\"\n  lens: str = \"specifications\"  # stripped, not empty; None becomes the default\n  severity: FindingSeverity  # a value of the enum, else refused\n  file: Optional[str] = None  # stripped, not empty when given, written with \"/\"\n  line: Optional[int] = None  # >= LINE_MIN, bool refused, needs a file\n  text: str  # stripped, not empty\n  @property def blocking(self) -> bool  # True when severity is BLOCKING\nPackage hscaffold.model.module.ticket.review.finding.exception re-exports, in a sorted __all__, from review_finding_exceptions.py:\n  class SEInvalidReviewFindingException(SEInvalidModelException)\n  class SEReviewFindingInvalidFile(SEInvalidReviewFindingException)\n  class SEReviewFindingInvalidLens(SEInvalidReviewFindingException)\n  class SEReviewFindingInvalidLine(SEInvalidReviewFindingException)\n  class SEReviewFindingInvalidSeverity(SEInvalidReviewFindingException)\n  class SEReviewFindingInvalidText(SEInvalidReviewFindingException)\n  class SEReviewFindingLineWithoutFile(SEInvalidReviewFindingException)\n\nModule hscaffold.model.module.ticket.review.answer.answer:\nclass ReviewAnswer(BaseModel)  # the structured answer of the reviewer; extra=\"forbid\", frozen=True\n  verdict: ReviewDecision\n  findings: List[ReviewFinding] = []  # None becomes []\n  model_validator(mode=\"after\"): APPROVE with a blocking finding, or CHANGES with no blocking finding -> SEReviewAnswerVerdictMismatch\n  @property def blocking(self) -> List[ReviewFinding]\n  @property def follow_ups(self) -> List[ReviewFinding]\nPackage hscaffold.model.module.ticket.review.answer.exception re-exports, in a sorted __all__, from review_answer_exceptions.py:\n  class SEInvalidReviewAnswerException(SEInvalidModelException)\n  class SEReviewAnswerInvalidFindings(SEInvalidReviewAnswerException)\n  class SEReviewAnswerInvalidVerdict(SEInvalidReviewAnswerException)\n  class SEReviewAnswerVerdictMismatch(SEInvalidReviewAnswerException)\n\nModule hscaffold.model.module.ticket.review.record.record:\nclass ReviewRecord(BaseModel)  # the content of tests-evidences/review-findings.json; extra=\"forbid\", frozen=True, populate_by_name=True\n  TICKET_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n  ROUNDS_MIN: ClassVar[int] = 0\n  ticket: str  # matches TICKET_PATTERN\n  mode: ReviewMode  # the mode of the last review\n  rounds: int = 0  # the fix rounds done, >= ROUNDS_MIN, bool refused\n  tree: Optional[str] = None  # the fingerprint of the diff the last review saw, not empty when given\n  blocking: List[ReviewFinding] = []\n  follow_ups: List[ReviewFinding] = Field(default=[], alias=\"follow-ups\")\n  model_validator(mode=\"after\"): every entry of blocking is BLOCKING and every entry of follow_ups is FOLLOW_UP, else SEReviewRecordSeverityMismatch\n  @property def blocked(self) -> bool  # True when blocking is not empty\nPackage hscaffold.model.module.ticket.review.record.exception re-exports, in a sorted __all__, from review_record_exceptions.py:\n  class SEInvalidReviewRecordException(SEInvalidModelException)\n  class SEReviewRecordInvalidBlocking(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidFollowUps(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidMode(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidRounds(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidTicket(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidTree(SEInvalidReviewRecordException)\n  class SEReviewRecordSeverityMismatch(SEInvalidReviewRecordException)\nSEInvalidModelException is imported from hscaffold.core.exception.",
    "done_when": "`uv run pytest tests/model/module/ticket/review -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/ticket/review` and `uv run mypy src/hscaffold/model/module/ticket/review` print no error.",
    "interface": "Package hscaffold.model.module.ticket.review (models only: they import only hscaffold.model and hscaffold.core.exception, and never log).\n\nModule hscaffold.model.module.ticket.review.enums (each enum a @unique StrEnum, sorted by name):\n- class FindingSeverity(StrEnum): BLOCKING = \"blocking\"; FOLLOW_UP = \"follow-up\"\n- class ReviewDecision(StrEnum): APPROVE = \"approve\"; CHANGES = \"changes\"\n- class ReviewMode(StrEnum): CONFIRM = \"confirm\"; FULL = \"full\"\n\nModule hscaffold.model.module.ticket.review.finding.finding:\nclass ReviewFinding(BaseModel)  # model_config extra=\"forbid\", frozen=True\n  LINE_MIN: ClassVar[int] = 1\n  LENS_DEFAULT: ClassVar[str] = \"specifications\"\n  lens: str = \"specifications\"  # stripped, not empty; None becomes the default\n  severity: FindingSeverity  # a value of the enum, else refused\n  file: Optional[str] = None  # stripped, not empty when given, written with \"/\"\n  line: Optional[int] = None  # >= LINE_MIN, bool refused, needs a file\n  text: str  # stripped, not empty\n  @property def blocking(self) -> bool  # True when severity is BLOCKING\nPackage hscaffold.model.module.ticket.review.finding.exception re-exports, in a sorted __all__, from review_finding_exceptions.py:\n  class SEInvalidReviewFindingException(SEInvalidModelException)\n  class SEReviewFindingInvalidFile(SEInvalidReviewFindingException)\n  class SEReviewFindingInvalidLens(SEInvalidReviewFindingException)\n  class SEReviewFindingInvalidLine(SEInvalidReviewFindingException)\n  class SEReviewFindingInvalidSeverity(SEInvalidReviewFindingException)\n  class SEReviewFindingInvalidText(SEInvalidReviewFindingException)\n  class SEReviewFindingLineWithoutFile(SEInvalidReviewFindingException)\n\nModule hscaffold.model.module.ticket.review.answer.answer:\nclass ReviewAnswer(BaseModel)  # the structured answer of the reviewer; extra=\"forbid\", frozen=True\n  verdict: ReviewDecision\n  findings: List[ReviewFinding] = []  # None becomes []\n  model_validator(mode=\"after\"): APPROVE with a blocking finding, or CHANGES with no blocking finding -> SEReviewAnswerVerdictMismatch\n  @property def blocking(self) -> List[ReviewFinding]\n  @property def follow_ups(self) -> List[ReviewFinding]\nPackage hscaffold.model.module.ticket.review.answer.exception re-exports, in a sorted __all__, from review_answer_exceptions.py:\n  class SEInvalidReviewAnswerException(SEInvalidModelException)\n  class SEReviewAnswerInvalidFindings(SEInvalidReviewAnswerException)\n  class SEReviewAnswerInvalidVerdict(SEInvalidReviewAnswerException)\n  class SEReviewAnswerVerdictMismatch(SEInvalidReviewAnswerException)\n\nModule hscaffold.model.module.ticket.review.record.record:\nclass ReviewRecord(BaseModel)  # the content of tests-evidences/review-findings.json; extra=\"forbid\", frozen=True, populate_by_name=True\n  TICKET_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n  ROUNDS_MIN: ClassVar[int] = 0\n  ticket: str  # matches TICKET_PATTERN\n  mode: ReviewMode  # the mode of the last review\n  rounds: int = 0  # the fix rounds done, >= ROUNDS_MIN, bool refused\n  tree: Optional[str] = None  # the fingerprint of the diff the last review saw, not empty when given\n  blocking: List[ReviewFinding] = []\n  follow_ups: List[ReviewFinding] = Field(default=[], alias=\"follow-ups\")\n  model_validator(mode=\"after\"): every entry of blocking is BLOCKING and every entry of follow_ups is FOLLOW_UP, else SEReviewRecordSeverityMismatch\n  @property def blocked(self) -> bool  # True when blocking is not empty\nPackage hscaffold.model.module.ticket.review.record.exception re-exports, in a sorted __all__, from review_record_exceptions.py:\n  class SEInvalidReviewRecordException(SEInvalidModelException)\n  class SEReviewRecordInvalidBlocking(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidFollowUps(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidMode(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidRounds(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidTicket(SEInvalidReviewRecordException)\n  class SEReviewRecordInvalidTree(SEInvalidReviewRecordException)\n  class SEReviewRecordSeverityMismatch(SEInvalidReviewRecordException)\nSEInvalidModelException is imported from hscaffold.core.exception.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "Build the push approval gate and the Push line of the plan",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/module/ticket/push/__init__.py",
      "src/hscaffold/module/ticket/push/approval/__init__.py",
      "src/hscaffold/module/ticket/push/approval/gate.py",
      "src/hscaffold/module/ticket/push/approval/exception/__init__.py",
      "src/hscaffold/module/ticket/push/approval/exception/ticket_push_errors.py",
      "src/hscaffold/module/ticket/plan/document/document.py"
    ],
    "brief": "Build the gate on the `**Push:**` line of `PLAN.md`, on the interface below, until the tests of K02 pass:\n- the tests in `tests/module/ticket/push/approval/`;\n- the push-line tests added to `tests/module/ticket/plan/document/test_approve.py`.\n\nIt applies:\n- [UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md): main flow step 1, alternative flow 3, error flows 1 and 3\n- [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md): the run that completes a ticket commits and pushes nothing\n- [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md): lifecycle step 4\n- [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md): criterion 2\n\nModel `PushApprovalGate` on `PlanApprovalGate` (`src/hscaffold/module/ticket/plan/approval/gate.py`). Read the agent's process the way `BoardRelease._agent` does (`src/hscaffold/module/board/release/release.py`): `self.console.probe.environment.get(AGENT_VARIABLE)`.\n\n- **The gate never writes the approval**: only a person does. Nothing here commits, stages or pushes.\n- Add the push-line methods to `TicketPlanFile`, which is the one class that owns `PLAN.md`. Use the `awaiting` and `approved` entries of the document icon list: \"Awaiting code review\" is already one of the words of `awaiting`. Do not add to `conf/app.yaml`.\n- Follow `AGENT.md`: banners, logs before each raise, messages one sentence per line, Google docstrings in British English.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.plan.document.document, class TicketPlanFile (existing; this ticket adds):\n  PUSH_AWAITING_WORD: ClassVar[str] = \"Awaiting code review\"\n  def push_awaiting_line(self) -> str  # \"**Push:** 🟡 Awaiting code review\": PUSH_PREFIX + \" \" + self.icons.badge(AWAITING_ENTRY, PUSH_AWAITING_WORD)\n  def push_approved_line(self) -> str  # \"**Push:** 🟢 Approved\": PUSH_PREFIX + \" \" + self.icons.badge(APPROVED_ENTRY, APPROVED_WORD)\n  def write_push(self, line: str) -> None  # writes the line right after the plan status line, replacing any line that starts with PUSH_PREFIX, and changes nothing else; approved(), current() and digest() are unchanged\n  (existing, unchanged) def push(self) -> str  # \"-\" with no push line, else its words in capitals: \"AWAITING CODE REVIEW\", \"APPROVED\"\n\nPackage hscaffold.module.ticket.push.approval.exception re-exports, in a sorted __all__: SETicketPushAwaiting, SETicketPushError, SETicketPushRefused.\nModule hscaffold.module.ticket.push.approval.exception.ticket_push_errors:\n  class SETicketPushError(SETicketError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE  # base of every push approval error\n  class SETicketPushAwaiting(SETicketPushError): EXIT_CODE = ExitCode.FAILURE  # the run started while the Push line awaits the code review\n  class SETicketPushRefused(SETicketPushError): EXIT_CODE = ExitCode.FAILURE  # an approval written by an agent\n  (SETicketError from hscaffold.module.ticket.exception; ExitCode from hscaffold.core.exception.enums; errors are built as Error(cause: str, action: str) like every SEError)\n\nModule hscaffold.module.ticket.push.approval.gate:\nclass PushApprovalGate(TicketFlow)  # TicketFlow from hscaffold.module.ticket.flow\n  AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"  # set, not empty, in a process started for an agent; read from self.console.probe.environment\n  AWAITING_EVENT: ClassVar[str] = \"Push awaiting code review\"\n  APPROVED_EVENT: ClassVar[str] = \"Push approved\"\n  EARLY_EVENT: ClassVar[str] = \"Push approval void: written before every task was integrated\"\n  REFUSED_EVENT: ClassVar[str] = \"Push approval refused: written by an agent\"\n  NEXT_STEP: ClassVar[str] = \"Review the code of {ticket}, then write {line} under the plan line of {path} and run: hscaffold ticket run {ticket}\"\n  def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  def check(self, ticket_id: str, complete: bool) -> bool\n    # complete: every task of the plan is integrated.\n    # No Push line -> False.\n    # Awaiting (or any text but APPROVED) and complete -> logs ERROR, raises SETicketPushAwaiting naming the line and PLAN.md. Not complete -> False.\n    # APPROVED in an agent's process -> logs ERROR, records REFUSED_EVENT in PROGRESS.md, raises SETicketPushRefused.\n    # APPROVED and not complete -> writes push_awaiting_line(), records EARLY_EVENT, logs WARNING, returns False.\n    # APPROVED and complete -> records APPROVED_EVENT unless it is the last push event already, returns True.\n    # Raises: SETicketIdInvalid, SETicketPlanMissing, SETicketPushAwaiting, SETicketPushRefused.\n  def await_review(self, ticket_id: str) -> None\n    # A Push line already APPROVED here was written during the run, so by an agent: logs ERROR and records REFUSED_EVENT.\n    # Then writes push_awaiting_line() through TicketPlanFile.write_push, records AWAITING_EVENT and prints NEXT_STEP through the console. Never commits or pushes.\n    # Raises: SETicketIdInvalid, SETicketPlanMissing (no PLAN.md).\nEvents are written through TicketProgressFile(folder).add_event (hscaffold.module.ticket.progress.progress).",
    "done_when": "`uv run pytest tests/module/ticket/push tests/module/ticket/plan -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/push src/hscaffold/module/ticket/plan` and `uv run mypy src/hscaffold/module/ticket` print no error.",
    "interface": "Module hscaffold.module.ticket.plan.document.document, class TicketPlanFile (existing; this ticket adds):\n  PUSH_AWAITING_WORD: ClassVar[str] = \"Awaiting code review\"\n  def push_awaiting_line(self) -> str  # \"**Push:** 🟡 Awaiting code review\": PUSH_PREFIX + \" \" + self.icons.badge(AWAITING_ENTRY, PUSH_AWAITING_WORD)\n  def push_approved_line(self) -> str  # \"**Push:** 🟢 Approved\": PUSH_PREFIX + \" \" + self.icons.badge(APPROVED_ENTRY, APPROVED_WORD)\n  def write_push(self, line: str) -> None  # writes the line right after the plan status line, replacing any line that starts with PUSH_PREFIX, and changes nothing else; approved(), current() and digest() are unchanged\n  (existing, unchanged) def push(self) -> str  # \"-\" with no push line, else its words in capitals: \"AWAITING CODE REVIEW\", \"APPROVED\"\n\nPackage hscaffold.module.ticket.push.approval.exception re-exports, in a sorted __all__: SETicketPushAwaiting, SETicketPushError, SETicketPushRefused.\nModule hscaffold.module.ticket.push.approval.exception.ticket_push_errors:\n  class SETicketPushError(SETicketError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE  # base of every push approval error\n  class SETicketPushAwaiting(SETicketPushError): EXIT_CODE = ExitCode.FAILURE  # the run started while the Push line awaits the code review\n  class SETicketPushRefused(SETicketPushError): EXIT_CODE = ExitCode.FAILURE  # an approval written by an agent\n  (SETicketError from hscaffold.module.ticket.exception; ExitCode from hscaffold.core.exception.enums; errors are built as Error(cause: str, action: str) like every SEError)\n\nModule hscaffold.module.ticket.push.approval.gate:\nclass PushApprovalGate(TicketFlow)  # TicketFlow from hscaffold.module.ticket.flow\n  AGENT_VARIABLE: ClassVar[str] = \"HSCAFFOLD_AGENT\"  # set, not empty, in a process started for an agent; read from self.console.probe.environment\n  AWAITING_EVENT: ClassVar[str] = \"Push awaiting code review\"\n  APPROVED_EVENT: ClassVar[str] = \"Push approved\"\n  EARLY_EVENT: ClassVar[str] = \"Push approval void: written before every task was integrated\"\n  REFUSED_EVENT: ClassVar[str] = \"Push approval refused: written by an agent\"\n  NEXT_STEP: ClassVar[str] = \"Review the code of {ticket}, then write {line} under the plan line of {path} and run: hscaffold ticket run {ticket}\"\n  def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n  def check(self, ticket_id: str, complete: bool) -> bool\n    # complete: every task of the plan is integrated.\n    # No Push line -> False.\n    # Awaiting (or any text but APPROVED) and complete -> logs ERROR, raises SETicketPushAwaiting naming the line and PLAN.md. Not complete -> False.\n    # APPROVED in an agent's process -> logs ERROR, records REFUSED_EVENT in PROGRESS.md, raises SETicketPushRefused.\n    # APPROVED and not complete -> writes push_awaiting_line(), records EARLY_EVENT, logs WARNING, returns False.\n    # APPROVED and complete -> records APPROVED_EVENT unless it is the last push event already, returns True.\n    # Raises: SETicketIdInvalid, SETicketPlanMissing, SETicketPushAwaiting, SETicketPushRefused.\n  def await_review(self, ticket_id: str) -> None\n    # A Push line already APPROVED here was written during the run, so by an agent: logs ERROR and records REFUSED_EVENT.\n    # Then writes push_awaiting_line() through TicketPlanFile.write_push, records AWAITING_EVENT and prints NEXT_STEP through the console. Never commits or pushes.\n    # Raises: SETicketIdInvalid, SETicketPlanMissing (no PLAN.md).\nEvents are written through TicketProgressFile(folder).add_event (hscaffold.module.ticket.progress.progress).",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Build the files the review writes",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K08"
    ],
    "files": [
      "src/hscaffold/module/ticket/review/__init__.py",
      "src/hscaffold/module/ticket/review/exception/__init__.py",
      "src/hscaffold/module/ticket/review/exception/ticket_review_errors.py",
      "src/hscaffold/module/ticket/review/record/__init__.py",
      "src/hscaffold/module/ticket/review/record/record.py",
      "src/hscaffold/module/ticket/review/note/__init__.py",
      "src/hscaffold/module/ticket/review/note/note.py",
      "src/hscaffold/module/ticket/review/diff/__init__.py",
      "src/hscaffold/module/ticket/review/diff/diff.py",
      "src/hscaffold/conf/templates/ticket/review/note.md",
      "src/hscaffold/module/ticket/progress/progress.py"
    ],
    "brief": "Build what the review reads and writes, on the interface below, until the tests of K03 pass:\n- the tests in `tests/module/ticket/review/record`, `note`, `diff` and `exception`;\n- `tests/module/ticket/progress/test_follow_up.py`.\n\nThe pieces are the review errors, `ReviewRecordFile`, `ReviewNoteFile` with its template, `ReviewDiff`, and the Follow-ups section of `TicketProgressFile`. They apply [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): its postconditions, `Files written`, error flow 2 (a missing or unparsable findings file counts as no open finding) and its non-functional note (the review note is short, for the person).\n\n- `ReviewRecordFile` reads and writes `tests-evidences/review-findings.json` through `TextFile` (`hscaffold.core.file.text.text`).\n- `ReviewNoteFile` fills `src/hscaffold/conf/templates/ticket/review/note.md`:\n  - through `TemplateRenderer().fill` (`hscaffold.engine.managed.file.template.template`), finding the template as `WorkerPrompt._template` does (`src/hscaffold/module/ticket/run/prompt/prompt.py`);\n  - with its headings' icons from the document icon list (`DocumentIcons`), using existing entries only (`ticket`, `follow-ups`), never adding one to `conf/app.yaml`.\n- `ReviewDiff` runs Git through `GitProcess` (`hscaffold.core.git.process.process`) and never stages, commits or changes the tree.\n- Extend `TicketProgressFile` with the Follow-ups section, the way it writes Assumptions and Events.\n\nThe errors mirror `src/hscaffold/module/ticket/run/exception/`. Follow `AGENT.md`: one class per file, banners, loggers, a log before each raise, `encoding=\"utf-8\"`, Google docstrings in British English. Markdown goes only in `conf/templates/`.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.ticket.review.exception re-exports, in a sorted __all__: SETicketReviewBlocked, SETicketReviewError, SETicketReviewFixFailed, SETicketReviewNoVerdict.\nModule hscaffold.module.ticket.review.exception.ticket_review_errors:\n  class SETicketReviewError(SETicketError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE  # base of every review error\n  class SETicketReviewBlocked(SETicketReviewError): EXIT_CODE = ExitCode.FAILURE  # blocking findings are left after the fix rounds\n  class SETicketReviewFixFailed(SETicketReviewError): EXIT_CODE = ExitCode.FAILURE  # a fix round's worker failed or its done check did not pass\n  class SETicketReviewNoVerdict(SETicketReviewError): EXIT_CODE = ExitCode.FAILURE  # the reviewer gave no structured verdict twice\n  (SETicketError from hscaffold.module.ticket.exception; ExitCode from hscaffold.core.exception.enums; built as Error(cause: str, action: str))\n\nModule hscaffold.module.ticket.review.record.record:\nclass ReviewRecordFile\n  FOLDER: ClassVar[str] = \"tests-evidences\"\n  FILE_NAME: ClassVar[str] = \"review-findings.json\"\n  def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None  # folder: the ticket folder; self.path = folder / FOLDER / FILE_NAME\n  def read(self) -> Optional[ReviewRecord]  # None (WARNING logged) when missing, unreadable, not JSON or refused by ReviewRecord\n  def write(self, record: ReviewRecord) -> None  # JSON of record.model_dump(mode=\"json\", by_alias=True), indent 2, ensure_ascii=False, a line end at the end; creates the folder\n\nModule hscaffold.module.ticket.review.note.note:\nclass ReviewNoteFile\n  FILE_NAME: ClassVar[str] = \"REVIEW.md\"\n  TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"ticket\", \"review\")\n  TEMPLATE_FILE: ClassVar[str] = \"note.md\"  # src/hscaffold/conf/templates/ticket/review/note.md, placeholders {{ticket}}, {{mode}}, {{rounds}}, {{follow-ups}}\n  NONE: ClassVar[str] = \"None.\"\n  def __init__(self, folder: Path, text_file: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None  # self.path = folder / FILE_NAME\n  def render(self, record: ReviewRecord) -> str\n  def write(self, record: ReviewRecord) -> None\n\nModule hscaffold.module.ticket.review.diff.diff:\nclass ReviewDiff\n  NO_CHANGE: ClassVar[str] = \"No change.\"\n  def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None  # GitProcess from hscaffold.core.git.process.process, a new one when None\n  def fingerprint(self, text: str) -> str  # hexadecimal SHA-256 of the text\n  async def text(self, own_files: Sequence[str]) -> str  # the diff against HEAD of the own files (a path ending in \"/\" is a folder): tracked changes, then each new untracked file in full as an added file; NO_CHANGE when empty; never stages, commits or changes the tree\n\nModule hscaffold.module.ticket.progress.progress, class TicketProgressFile (existing; this ticket adds):\n  FOLLOW_UPS: ClassVar[str] = \"## Follow-ups\"\n  FOLLOW_UPS_ENTRY: ClassVar[str] = \"follow-ups\"\n  def follow_ups(self) -> List[str]  # the bullets of the Follow-ups section, empty when absent\n  def add_follow_ups(self, follow_ups: List[str]) -> None  # one bullet each, none twice, a line break becoming a space; the section is created after Events\n\nModels used (hscaffold.model.module.ticket.review): ReviewRecord(ticket: str, mode: ReviewMode, rounds: int = 0, tree: Optional[str] = None, blocking: List[ReviewFinding] = [], follow_ups alias \"follow-ups\": List[ReviewFinding] = [], property blocked -> bool) in record.record; ReviewFinding(lens: str = \"specifications\", severity: FindingSeverity, file: Optional[str] = None, line: Optional[int] = None, text: str) in finding.finding; enums FindingSeverity(BLOCKING=\"blocking\", FOLLOW_UP=\"follow-up\") and ReviewMode(CONFIRM=\"confirm\", FULL=\"full\") in enums.",
    "done_when": "`uv run pytest tests/module/ticket/review/record tests/module/ticket/review/note tests/module/ticket/review/diff tests/module/ticket/review/exception tests/module/ticket/progress -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/review src/hscaffold/module/ticket/progress` and `uv run mypy src/hscaffold/module/ticket` print no error.",
    "interface": "Package hscaffold.module.ticket.review.exception re-exports, in a sorted __all__: SETicketReviewBlocked, SETicketReviewError, SETicketReviewFixFailed, SETicketReviewNoVerdict.\nModule hscaffold.module.ticket.review.exception.ticket_review_errors:\n  class SETicketReviewError(SETicketError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE  # base of every review error\n  class SETicketReviewBlocked(SETicketReviewError): EXIT_CODE = ExitCode.FAILURE  # blocking findings are left after the fix rounds\n  class SETicketReviewFixFailed(SETicketReviewError): EXIT_CODE = ExitCode.FAILURE  # a fix round's worker failed or its done check did not pass\n  class SETicketReviewNoVerdict(SETicketReviewError): EXIT_CODE = ExitCode.FAILURE  # the reviewer gave no structured verdict twice\n  (SETicketError from hscaffold.module.ticket.exception; ExitCode from hscaffold.core.exception.enums; built as Error(cause: str, action: str))\n\nModule hscaffold.module.ticket.review.record.record:\nclass ReviewRecordFile\n  FOLDER: ClassVar[str] = \"tests-evidences\"\n  FILE_NAME: ClassVar[str] = \"review-findings.json\"\n  def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None  # folder: the ticket folder; self.path = folder / FOLDER / FILE_NAME\n  def read(self) -> Optional[ReviewRecord]  # None (WARNING logged) when missing, unreadable, not JSON or refused by ReviewRecord\n  def write(self, record: ReviewRecord) -> None  # JSON of record.model_dump(mode=\"json\", by_alias=True), indent 2, ensure_ascii=False, a line end at the end; creates the folder\n\nModule hscaffold.module.ticket.review.note.note:\nclass ReviewNoteFile\n  FILE_NAME: ClassVar[str] = \"REVIEW.md\"\n  TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"ticket\", \"review\")\n  TEMPLATE_FILE: ClassVar[str] = \"note.md\"  # src/hscaffold/conf/templates/ticket/review/note.md, placeholders {{ticket}}, {{mode}}, {{rounds}}, {{follow-ups}}\n  NONE: ClassVar[str] = \"None.\"\n  def __init__(self, folder: Path, text_file: Optional[TextFile] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None  # self.path = folder / FILE_NAME\n  def render(self, record: ReviewRecord) -> str\n  def write(self, record: ReviewRecord) -> None\n\nModule hscaffold.module.ticket.review.diff.diff:\nclass ReviewDiff\n  NO_CHANGE: ClassVar[str] = \"No change.\"\n  def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None  # GitProcess from hscaffold.core.git.process.process, a new one when None\n  def fingerprint(self, text: str) -> str  # hexadecimal SHA-256 of the text\n  async def text(self, own_files: Sequence[str]) -> str  # the diff against HEAD of the own files (a path ending in \"/\" is a folder): tracked changes, then each new untracked file in full as an added file; NO_CHANGE when empty; never stages, commits or changes the tree\n\nModule hscaffold.module.ticket.progress.progress, class TicketProgressFile (existing; this ticket adds):\n  FOLLOW_UPS: ClassVar[str] = \"## Follow-ups\"\n  FOLLOW_UPS_ENTRY: ClassVar[str] = \"follow-ups\"\n  def follow_ups(self) -> List[str]  # the bullets of the Follow-ups section, empty when absent\n  def add_follow_ups(self, follow_ups: List[str]) -> None  # one bullet each, none twice, a line break becoming a space; the section is created after Events\n\nModels used (hscaffold.model.module.ticket.review): ReviewRecord(ticket: str, mode: ReviewMode, rounds: int = 0, tree: Optional[str] = None, blocking: List[ReviewFinding] = [], follow_ups alias \"follow-ups\": List[ReviewFinding] = [], property blocked -> bool) in record.record; ReviewFinding(lens: str = \"specifications\", severity: FindingSeverity, file: Optional[str] = None, line: Optional[int] = None, text: str) in finding.finding; enums FindingSeverity(BLOCKING=\"blocking\", FOLLOW_UP=\"follow-up\") and ReviewMode(CONFIRM=\"confirm\", FULL=\"full\") in enums.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "Build the reviewer agent call and its prompts",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K08",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/ticket/review/agent/__init__.py",
      "src/hscaffold/module/ticket/review/agent/agent.py",
      "src/hscaffold/conf/templates/ticket/review/full.md",
      "src/hscaffold/conf/templates/ticket/review/confirm.md"
    ],
    "brief": "Build `ReviewAgent` and its two prompt templates on the interface below, until the tests of K04 in `tests/module/ticket/review/agent/` pass. It applies:\n- [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): steps 1 to 3, error flow 3, `AI involvement`\n- [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md): an assumption that contradicts the specifications is blocking\n- [BR-F5-10](docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md): the `reviewer` kind, on its tier through `TicketAgent`, which gives read-only tools\n\nThe reviewer receives:\n- `TICKET.md`'s path;\n- the diff of the ticket's own files;\n- the assumptions of `PROGRESS.md`;\n- for a confirm review, only the open blocking findings.\n\nUntil review lenses exist (T5.21), there is one reviewer with the `specifications` lens. Write the templates in `src/hscaffold/conf/templates/ticket/review/`, shaped like `src/hscaffold/conf/templates/ticket/run/worker.md`. Keep their first three lines (`Agent: reviewer`, `Ticket: {{ticket}}`, `Task: review`): the stand-in tools key on them.\n\nCall `TicketAgent.ask` (`src/hscaffold/module/ticket/agent/agent.py`). Validate the answer with `ReviewAgent`'s model `ReviewAnswer`, asking once more on a refusal. **The prompt and the answer are never logged**, only the ticket, the mode and the counts. Follow `AGENT.md`.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.review.agent.agent:\nclass ReviewAgent\n  TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"ticket\", \"review\")\n  FULL_FILE: ClassVar[str] = \"full.md\"  # src/hscaffold/conf/templates/ticket/review/full.md\n  CONFIRM_FILE: ClassVar[str] = \"confirm.md\"  # src/hscaffold/conf/templates/ticket/review/confirm.md\n  ATTEMPTS_MAX: ClassVar[int] = 2\n  def __init__(self, root: Path, agent: Optional[TicketAgent] = None, logger: Optional[Logger] = None) -> None  # TicketAgent from hscaffold.module.ticket.agent.agent, TicketAgent(root) when None\n  def values(self, ticket_id: str, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> Dict[str, str]  # keys exactly: \"ticket\", \"ticket-file\" (docs/tickets/<ID>/TICKET.md), \"diff\", \"assumptions\" (one \"- \" bullet each, \"None.\" when empty), \"findings\" (one \"- \" bullet per finding with its file and text, \"None.\" when empty)\n  async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer\n    # Runs AgentKind.REVIEWER through TicketAgent.ask(config, AgentKind.REVIEWER, ticket_id, <template of mode>, values) (TicketAgent gives the read-only tools).\n    # An answer refused by ReviewAnswer.model_validate (SEInvalidReviewAnswerException) or SETicketAgentAnswerInvalid is asked once more, at most ATTEMPTS_MAX attempts in all.\n    # Then logs ERROR and raises SETicketReviewNoVerdict.\n    # Raises: SETicketReviewNoVerdict, SETicketToolMissing.\nThe templates full.md and confirm.md start with the lines \"Agent: reviewer\", \"Ticket: {{ticket}}\", \"Task: review\". They use the placeholders {{ticket}}, {{ticket-file}}, {{diff}}, {{assumptions}}, {{findings}} and say:\n- that an assumption contradicting the specifications is a blocking finding;\n- what is blocking (wrong behaviour, safety, an unmet criterion, a rule violation that breaks the checks) and what is a follow-up (everything else, and when in doubt);\n- that the answer is one JSON object {\"verdict\": \"approve\"|\"changes\", \"findings\": [{\"lens\", \"severity\": \"blocking\"|\"follow-up\", \"file\", \"line\", \"text\"}]}.\nconfirm.md asks only whether each listed finding is fixed, and returns those still open as blocking.\n\nTypes used: HarnessConfig from hscaffold.model.core.config.harness.config.config; AgentKind from hscaffold.model.extension.adapter.ai.run.enums; ReviewMode from hscaffold.model.module.ticket.review.enums; ReviewFinding from hscaffold.model.module.ticket.review.finding.finding; ReviewAnswer (verdict: ReviewDecision, findings: List[ReviewFinding], properties blocking and follow_ups) from hscaffold.model.module.ticket.review.answer.answer; SEInvalidReviewAnswerException from hscaffold.model.module.ticket.review.answer.exception; SETicketReviewNoVerdict from hscaffold.module.ticket.review.exception; SETicketAgentAnswerInvalid and SETicketToolMissing from hscaffold.module.ticket.exception.",
    "done_when": "`uv run pytest tests/module/ticket/review/agent -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/review` and `uv run mypy src/hscaffold/module/ticket` print no error.",
    "interface": "Module hscaffold.module.ticket.review.agent.agent:\nclass ReviewAgent\n  TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"ticket\", \"review\")\n  FULL_FILE: ClassVar[str] = \"full.md\"  # src/hscaffold/conf/templates/ticket/review/full.md\n  CONFIRM_FILE: ClassVar[str] = \"confirm.md\"  # src/hscaffold/conf/templates/ticket/review/confirm.md\n  ATTEMPTS_MAX: ClassVar[int] = 2\n  def __init__(self, root: Path, agent: Optional[TicketAgent] = None, logger: Optional[Logger] = None) -> None  # TicketAgent from hscaffold.module.ticket.agent.agent, TicketAgent(root) when None\n  def values(self, ticket_id: str, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> Dict[str, str]  # keys exactly: \"ticket\", \"ticket-file\" (docs/tickets/<ID>/TICKET.md), \"diff\", \"assumptions\" (one \"- \" bullet each, \"None.\" when empty), \"findings\" (one \"- \" bullet per finding with its file and text, \"None.\" when empty)\n  async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer\n    # Runs AgentKind.REVIEWER through TicketAgent.ask(config, AgentKind.REVIEWER, ticket_id, <template of mode>, values) (TicketAgent gives the read-only tools).\n    # An answer refused by ReviewAnswer.model_validate (SEInvalidReviewAnswerException) or SETicketAgentAnswerInvalid is asked once more, at most ATTEMPTS_MAX attempts in all.\n    # Then logs ERROR and raises SETicketReviewNoVerdict.\n    # Raises: SETicketReviewNoVerdict, SETicketToolMissing.\nThe templates full.md and confirm.md start with the lines \"Agent: reviewer\", \"Ticket: {{ticket}}\", \"Task: review\". They use the placeholders {{ticket}}, {{ticket-file}}, {{diff}}, {{assumptions}}, {{findings}} and say:\n- that an assumption contradicting the specifications is a blocking finding;\n- what is blocking (wrong behaviour, safety, an unmet criterion, a rule violation that breaks the checks) and what is a follow-up (everything else, and when in doubt);\n- that the answer is one JSON object {\"verdict\": \"approve\"|\"changes\", \"findings\": [{\"lens\", \"severity\": \"blocking\"|\"follow-up\", \"file\", \"line\", \"text\"}]}.\nconfirm.md asks only whether each listed finding is fixed, and returns those still open as blocking.\n\nTypes used: HarnessConfig from hscaffold.model.core.config.harness.config.config; AgentKind from hscaffold.model.extension.adapter.ai.run.enums; ReviewMode from hscaffold.model.module.ticket.review.enums; ReviewFinding from hscaffold.model.module.ticket.review.finding.finding; ReviewAnswer (verdict: ReviewDecision, findings: List[ReviewFinding], properties blocking and follow_ups) from hscaffold.model.module.ticket.review.answer.answer; SEInvalidReviewAnswerException from hscaffold.model.module.ticket.review.answer.exception; SETicketReviewNoVerdict from hscaffold.module.ticket.review.exception; SETicketAgentAnswerInvalid and SETicketToolMissing from hscaffold.module.ticket.exception.",
    "wave": 4
  },
  {
    "id": "K12",
    "title": "Build the fix round of the review",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K08",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/ticket/review/fix/__init__.py",
      "src/hscaffold/module/ticket/review/fix/fix.py"
    ],
    "brief": "Build `ReviewFixRound` on the interface below, until the tests of K06 in `tests/module/ticket/review/fix/` pass. It applies [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md) alternative flow 1: the engine sends only the blocking findings to the owners of their files, integrates the fixes and runs the done check. Fixers change only the files of the findings they own.\n\nReuse the T5.07 and T5.08 pieces, never their copies:\n- `TaskWorkerFactory` (`src/hscaffold/module/ticket/run/worker/factory/factory.py`), with the findings as the worker's `instruction`;\n- `TicketIntegration.integrate` (`src/hscaffold/module/ticket/run/integration/integration.py`);\n- `DoneCheck.check` (`src/hscaffold/module/ticket/done/check/check.py`).\n\nRead how `TicketWave` re-runs a task with an instruction (`src/hscaffold/module/ticket/run/wave/wave.py`), and handle a task the journal already lists as integrated the same way.\n\nThe owner lookup is the plain first owning task in plan order: fix routing, retries and the verdict file are T5.24. Nothing here commits. Each runnable is built only through its factory (`AGENT.md`, Lifecycle). Follow `AGENT.md`.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.review.fix.fix:\nclass ReviewFixRound\n  INSTRUCTION: ClassVar[str] = \"Fix these blocking review findings, and only them: {findings}\"\n  def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, load: TicketTestLoad, integration: TicketIntegration, done: Optional[DoneCheck] = None, logger: Optional[Logger] = None) -> None  # done: DoneCheck(root) when None\n  def owners(self, findings: List[ReviewFinding]) -> Dict[str, List[ReviewFinding]]  # task id -> its findings; the owner is the first task in plan order whose files hold the finding's file; a finding with no file or no owner is left out with a WARNING\n  async def fix(self, findings: List[ReviewFinding]) -> List[str]\n    # For each owner: TaskWorkerFactory(root, ticket_id, task, adapter, load, instruction=INSTRUCTION.format(...)).create().execute().\n    # Then await integration.integrate(ids), then await done.check(ticket_id); returns the fixed task ids.\n    # Raises SETicketReviewFixFailed (ERROR logged) when a worker does not hand off or the done report has not passed.\n\nTypes used: PlanTask from hscaffold.model.engine.orchestrator.run.graph.task.task; AiToolAdapter from hscaffold.extension.adapter.ai.tool; TicketTestLoad from hscaffold.module.ticket.run.load.load; TicketIntegration from hscaffold.module.ticket.run.integration.integration (async integrate(task_ids: List[str]) -> Dict[str, List[str]]); TaskWorkerFactory from hscaffold.module.ticket.run.worker.factory.factory; DoneCheck from hscaffold.module.ticket.done.check.check (async check(ticket_id, own_files=None) -> DoneReport, property passed); ReviewFinding from hscaffold.model.module.ticket.review.finding.finding; SETicketReviewFixFailed from hscaffold.module.ticket.review.exception.",
    "done_when": "`uv run pytest tests/module/ticket/review/fix -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/review` and `uv run mypy src/hscaffold/module/ticket` print no error.",
    "interface": "Module hscaffold.module.ticket.review.fix.fix:\nclass ReviewFixRound\n  INSTRUCTION: ClassVar[str] = \"Fix these blocking review findings, and only them: {findings}\"\n  def __init__(self, root: Path, ticket_id: str, tasks: List[PlanTask], adapter: AiToolAdapter, load: TicketTestLoad, integration: TicketIntegration, done: Optional[DoneCheck] = None, logger: Optional[Logger] = None) -> None  # done: DoneCheck(root) when None\n  def owners(self, findings: List[ReviewFinding]) -> Dict[str, List[ReviewFinding]]  # task id -> its findings; the owner is the first task in plan order whose files hold the finding's file; a finding with no file or no owner is left out with a WARNING\n  async def fix(self, findings: List[ReviewFinding]) -> List[str]\n    # For each owner: TaskWorkerFactory(root, ticket_id, task, adapter, load, instruction=INSTRUCTION.format(...)).create().execute().\n    # Then await integration.integrate(ids), then await done.check(ticket_id); returns the fixed task ids.\n    # Raises SETicketReviewFixFailed (ERROR logged) when a worker does not hand off or the done report has not passed.\n\nTypes used: PlanTask from hscaffold.model.engine.orchestrator.run.graph.task.task; AiToolAdapter from hscaffold.extension.adapter.ai.tool; TicketTestLoad from hscaffold.module.ticket.run.load.load; TicketIntegration from hscaffold.module.ticket.run.integration.integration (async integrate(task_ids: List[str]) -> Dict[str, List[str]]); TaskWorkerFactory from hscaffold.module.ticket.run.worker.factory.factory; DoneCheck from hscaffold.module.ticket.done.check.check (async check(ticket_id, own_files=None) -> DoneReport, property passed); ReviewFinding from hscaffold.model.module.ticket.review.finding.finding; SETicketReviewFixFailed from hscaffold.module.ticket.review.exception.",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "Build the review flow of a ticket",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K10",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/ticket/review/review.py"
    ],
    "brief": "Build `TicketReview` on the interface below, until the tests of K05 in `tests/module/ticket/review/review/` pass. It applies [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md) (main flow, alternative flows 1 and 2, error flows 1 and 2, postconditions, the flowchart) and [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md):\n- The first round is the one full review of a run.\n- A re-run after a stop starts confirm-only on the saved blocking findings.\n- Only blocking findings are fixed, through the injected `fixer`.\n- Follow-ups never hold the ticket.\n- Blocking findings left after `FIX_ROUNDS_MAX` rounds stop the run, with the findings saved, and never lead to a new full review.\n\n`FIX_ROUNDS_MAX` is a ClassVar: the Proposed key `tickets.fix-rounds-max` is not built, as `TICKET.md` assumes. Compose `ReviewAgent`, `ReviewDiff`, `ReviewRecordFile`, `ReviewNoteFile` and `TicketProgressFile` as the interface says. Log the ticket, the mode and the counts, never a finding's text. Follow `AGENT.md`.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.review.review:\nclass TicketReview(TicketFlow)  # TicketFlow from hscaffold.module.ticket.flow\n  FIX_ROUNDS_MAX: ClassVar[int] = 2\n  FULL_EVENT: ClassVar[str] = \"Review: full review\"\n  CONFIRM_EVENT: ClassVar[str] = \"Review: confirm-only review of {count} blocking findings\"\n  APPROVED_EVENT: ClassVar[str] = \"Review approved: {count} follow-ups\"\n  STOPPED_EVENT: ClassVar[str] = \"Review stopped: {count} blocking findings left\"\n  def __init__(self, root: Path, ticket_id: str, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console: Optional[TerminalConsole] = None, agent: Optional[ReviewAgent] = None, diff: Optional[ReviewDiff] = None, logger: Optional[Logger] = None) -> None\n    # agent: ReviewAgent(root) when None; diff: ReviewDiff(root) when None\n  async def review(self) -> ReviewRecord\n    # 1. ReviewRecordFile(folder).read(): a record with blocking findings starts a confirm review on them (CONFIRM_EVENT); else one full review (FULL_EVENT), at most once per run.\n    # 2. Each review gets self.harness(), the diff of own_files (ReviewDiff.text), the assumptions of PROGRESS.md and the open blocking findings.\n    # 3. While blocking findings are left and fewer than FIX_ROUNDS_MAX rounds were done: await fixer(blocking), then a confirm review of those findings only.\n    # 4. Blocking left: writes ReviewRecord(mode, rounds, tree=fingerprint, blocking, follow-ups), records STOPPED_EVENT, logs ERROR, raises SETicketReviewBlocked.\n    # 5. None left: writes the record with an empty blocking list, writes REVIEW.md (ReviewNoteFile), adds the follow-up texts to PROGRESS.md (add_follow_ups), records APPROVED_EVENT, returns the record.\n    # Raises: SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketReviewBlocked, SETicketReviewFixFailed, SETicketReviewNoVerdict.\n\nCollaborators (built by other tasks):\n- hscaffold.module.ticket.review.agent.agent.ReviewAgent:\n  __init__(self, root: Path, agent: Optional[TicketAgent] = None, logger: Optional[Logger] = None)\n  async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer\n- hscaffold.module.ticket.review.diff.diff.ReviewDiff:\n  __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)\n  def fingerprint(self, text: str) -> str\n  async def text(self, own_files: Sequence[str]) -> str\n- hscaffold.module.ticket.review.record.record.ReviewRecordFile(folder: Path): path is folder/tests-evidences/review-findings.json; read() -> Optional[ReviewRecord]; write(record) -> None\n- hscaffold.module.ticket.review.note.note.ReviewNoteFile(folder: Path): path is folder/REVIEW.md; write(record: ReviewRecord) -> None\n- hscaffold.module.ticket.progress.progress.TicketProgressFile: assumptions() -> List[str], events() -> List[str], add_event(text), follow_ups() -> List[str], add_follow_ups(List[str])\n- hscaffold.module.ticket.review.exception: SETicketReviewBlocked, SETicketReviewError, SETicketReviewFixFailed, SETicketReviewNoVerdict\n- models: ReviewRecord, ReviewFinding, ReviewAnswer, ReviewMode, ReviewDecision, FindingSeverity of hscaffold.model.module.ticket.review (record.record, finding.finding, answer.answer, enums)",
    "done_when": "`uv run pytest tests/module/ticket/review -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/review` and `uv run mypy src/hscaffold/module/ticket` print no error.",
    "interface": "Module hscaffold.module.ticket.review.review:\nclass TicketReview(TicketFlow)  # TicketFlow from hscaffold.module.ticket.flow\n  FIX_ROUNDS_MAX: ClassVar[int] = 2\n  FULL_EVENT: ClassVar[str] = \"Review: full review\"\n  CONFIRM_EVENT: ClassVar[str] = \"Review: confirm-only review of {count} blocking findings\"\n  APPROVED_EVENT: ClassVar[str] = \"Review approved: {count} follow-ups\"\n  STOPPED_EVENT: ClassVar[str] = \"Review stopped: {count} blocking findings left\"\n  def __init__(self, root: Path, ticket_id: str, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console: Optional[TerminalConsole] = None, agent: Optional[ReviewAgent] = None, diff: Optional[ReviewDiff] = None, logger: Optional[Logger] = None) -> None\n    # agent: ReviewAgent(root) when None; diff: ReviewDiff(root) when None\n  async def review(self) -> ReviewRecord\n    # 1. ReviewRecordFile(folder).read(): a record with blocking findings starts a confirm review on them (CONFIRM_EVENT); else one full review (FULL_EVENT), at most once per run.\n    # 2. Each review gets self.harness(), the diff of own_files (ReviewDiff.text), the assumptions of PROGRESS.md and the open blocking findings.\n    # 3. While blocking findings are left and fewer than FIX_ROUNDS_MAX rounds were done: await fixer(blocking), then a confirm review of those findings only.\n    # 4. Blocking left: writes ReviewRecord(mode, rounds, tree=fingerprint, blocking, follow-ups), records STOPPED_EVENT, logs ERROR, raises SETicketReviewBlocked.\n    # 5. None left: writes the record with an empty blocking list, writes REVIEW.md (ReviewNoteFile), adds the follow-up texts to PROGRESS.md (add_follow_ups), records APPROVED_EVENT, returns the record.\n    # Raises: SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketReviewBlocked, SETicketReviewFixFailed, SETicketReviewNoVerdict.\n\nCollaborators (built by other tasks):\n- hscaffold.module.ticket.review.agent.agent.ReviewAgent:\n  __init__(self, root: Path, agent: Optional[TicketAgent] = None, logger: Optional[Logger] = None)\n  async def review(self, config: HarnessConfig, ticket_id: str, mode: ReviewMode, diff: str, assumptions: List[str], findings: List[ReviewFinding]) -> ReviewAnswer\n- hscaffold.module.ticket.review.diff.diff.ReviewDiff:\n  __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None)\n  def fingerprint(self, text: str) -> str\n  async def text(self, own_files: Sequence[str]) -> str\n- hscaffold.module.ticket.review.record.record.ReviewRecordFile(folder: Path): path is folder/tests-evidences/review-findings.json; read() -> Optional[ReviewRecord]; write(record) -> None\n- hscaffold.module.ticket.review.note.note.ReviewNoteFile(folder: Path): path is folder/REVIEW.md; write(record: ReviewRecord) -> None\n- hscaffold.module.ticket.progress.progress.TicketProgressFile: assumptions() -> List[str], events() -> List[str], add_event(text), follow_ups() -> List[str], add_follow_ups(List[str])\n- hscaffold.module.ticket.review.exception: SETicketReviewBlocked, SETicketReviewError, SETicketReviewFixFailed, SETicketReviewNoVerdict\n- models: ReviewRecord, ReviewFinding, ReviewAnswer, ReviewMode, ReviewDecision, FindingSeverity of hscaffold.model.module.ticket.review (record.record, finding.finding, answer.answer, enums)",
    "wave": 5
  },
  {
    "id": "K14",
    "title": "Wire the review and the push gate into the ticket run",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K09",
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/run.py",
      "tests/module/ticket/run/run/test_resume.py",
      "tests/module/ticket/run/run/test_waves.py",
      "tests/command/ticket/conftest.py",
      "tests/command/ticket/test_group.py",
      "tests/command/ticket/test_run.py"
    ],
    "brief": "Wire the review and the push gate into `TicketRun` (`src/hscaffold/module/ticket/run/run.py`) on the interface below, until `tests/module/ticket/run/run/test_push.py` (K07) and every other test of `tests/module/ticket/run/` pass. It applies:\n- [UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md): main flow step 1, alternative flow 3, error flows 1 and 3, criteria 1, 2 and 5\n- [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)\n- [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md): the review after the waves\n- [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)\n\nThe run that completes a ticket commits and pushes nothing, and ends with `**Push:** 🟡 Awaiting code review`. A run started while that line still awaits exits non-zero, naming the line. An approval written by an agent is refused and logged. A person's approval of a complete ticket keeps the approval: the commit and the pull request are T5.10, out of scope here.\n\nKeep the constructor, `TicketRunFactory` and the existing behaviour unchanged. Update the class's `Notes:`: the review is now part of the run, the commit is not. Follow `AGENT.md` (the `Runnable` lifecycle, logs, docstrings).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.ticket.run.run, class TicketRun(AsyncRunnable) (existing; constructor and factory unchanged: TicketRun(root, ticket_id, console=None, adapter=None, load=None, limit=None, logger=None)). This ticket adds:\n  push_approved: bool  # attribute, False until initialize reads a person's approval of a complete ticket\n  async def initialize(self) -> None\n    # After the journal and the clean-up of the worktrees, calls PushApprovalGate(root, console).check(identifier, complete=<every plan task integrated>) and keeps its result in push_approved.\n    # Raises, besides the existing errors: SETicketPushAwaiting, SETicketPushRefused.\n  async def run(self) -> None\n    # push_approved: runs no wave and no review, keeps the approval, prints DONE_LINE, exit_code SUCCESS, commits nothing.\n    # Else, after the waves: await TicketReview(root, ticket_id, own_files, ReviewFixRound(root, ticket_id, plan_tasks, adapter, load, integration).fix, console).review(), then PushApprovalGate(root, console).await_review(ticket_id), then DONE_LINE and SUCCESS.\n    # Raises: SETicketReviewBlocked, SETicketReviewFixFailed, SETicketReviewNoVerdict.\n\nUsed:\n- hscaffold.module.ticket.push.approval.gate.PushApprovalGate(root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) with:\n  AGENT_VARIABLE = \"HSCAFFOLD_AGENT\"\n  REFUSED_EVENT = \"Push approval refused: written by an agent\"\n  AWAITING_EVENT = \"Push awaiting code review\"\n  def check(self, ticket_id: str, complete: bool) -> bool\n  def await_review(self, ticket_id: str) -> None\n- hscaffold.module.ticket.push.approval.exception: SETicketPushAwaiting, SETicketPushError, SETicketPushRefused (EXIT_CODE ExitCode.FAILURE)\n- hscaffold.module.ticket.review.review.TicketReview(root, ticket_id, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console=None, agent=None, diff=None, logger=None); async review() -> ReviewRecord\n- hscaffold.module.ticket.review.fix.fix.ReviewFixRound(root, ticket_id, tasks, adapter, load, integration, done=None, logger=None); async fix(findings) -> List[str]\n- hscaffold.module.ticket.review.exception: SETicketReviewBlocked, SETicketReviewFixFailed, SETicketReviewNoVerdict\n- hscaffold.module.ticket.plan.document.document.TicketPlanFile: push() -> str, push_awaiting_line() -> str, push_approved_line() -> str, write_push(line: str) -> None\n- hscaffold.core.terminal.output.mode.mode.ModeProbe(environment: Optional[Mapping[str, str]] = None, ...); TerminalConsole(probe=...)\n\nAlso (plan change approved by the person): the ticket run now has a review step, so the fake AI tool of `tests/command/ticket/conftest.py` must answer it. Its STAND_IN_SCRIPT gives `{}` to any agent but the writer and the planner, so the reviewer gives no valid verdict and `tests/command/ticket/test_group.py` and `test_run.py` fail with SETicketReviewNoVerdict. Make the fake tool answer the reviewer's prompt with a valid ReviewAnswer (`verdict` approve, no findings), as it answers the writer and the planner, and update what `test_group.py` and `test_run.py` expect of a run that now ends awaiting the person's code review (the push line in PLAN.md, nothing committed). `uv run pytest tests/command/ticket -n 2` passes.",
    "done_when": "`uv run pytest tests/module/ticket/run -n 2`, `uv run pytest tests/module/ticket -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/ticket/run` and `uv run mypy src/hscaffold/module/ticket` print no error.",
    "interface": "Module hscaffold.module.ticket.run.run, class TicketRun(AsyncRunnable) (existing; constructor and factory unchanged: TicketRun(root, ticket_id, console=None, adapter=None, load=None, limit=None, logger=None)). This ticket adds:\n  push_approved: bool  # attribute, False until initialize reads a person's approval of a complete ticket\n  async def initialize(self) -> None\n    # After the journal and the clean-up of the worktrees, calls PushApprovalGate(root, console).check(identifier, complete=<every plan task integrated>) and keeps its result in push_approved.\n    # Raises, besides the existing errors: SETicketPushAwaiting, SETicketPushRefused.\n  async def run(self) -> None\n    # push_approved: runs no wave and no review, keeps the approval, prints DONE_LINE, exit_code SUCCESS, commits nothing.\n    # Else, after the waves: await TicketReview(root, ticket_id, own_files, ReviewFixRound(root, ticket_id, plan_tasks, adapter, load, integration).fix, console).review(), then PushApprovalGate(root, console).await_review(ticket_id), then DONE_LINE and SUCCESS.\n    # Raises: SETicketReviewBlocked, SETicketReviewFixFailed, SETicketReviewNoVerdict.\n\nUsed:\n- hscaffold.module.ticket.push.approval.gate.PushApprovalGate(root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) with:\n  AGENT_VARIABLE = \"HSCAFFOLD_AGENT\"\n  REFUSED_EVENT = \"Push approval refused: written by an agent\"\n  AWAITING_EVENT = \"Push awaiting code review\"\n  def check(self, ticket_id: str, complete: bool) -> bool\n  def await_review(self, ticket_id: str) -> None\n- hscaffold.module.ticket.push.approval.exception: SETicketPushAwaiting, SETicketPushError, SETicketPushRefused (EXIT_CODE ExitCode.FAILURE)\n- hscaffold.module.ticket.review.review.TicketReview(root, ticket_id, own_files: List[str], fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]], console=None, agent=None, diff=None, logger=None); async review() -> ReviewRecord\n- hscaffold.module.ticket.review.fix.fix.ReviewFixRound(root, ticket_id, tasks, adapter, load, integration, done=None, logger=None); async fix(findings) -> List[str]\n- hscaffold.module.ticket.review.exception: SETicketReviewBlocked, SETicketReviewFixFailed, SETicketReviewNoVerdict\n- hscaffold.module.ticket.plan.document.document.TicketPlanFile: push() -> str, push_awaiting_line() -> str, push_approved_line() -> str, write_push(line: str) -> None\n- hscaffold.core.terminal.output.mode.mode.ModeProbe(environment: Optional[Mapping[str, str]] = None, ...); TerminalConsole(probe=...)",
    "wave": 6
  },
  {
    "id": "K15",
    "title": "Update the READMEs of the ticket module, its models and conf",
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
      "src/hscaffold/model/module/ticket/README.md",
      "src/hscaffold/conf/README.md"
    ],
    "brief": "Update three READMEs for what T5.09 adds, keeping each in the shape the `readme` skill gives (`.claude/skills/readme/`, TKT-29: the root README's header, the sections in order, prose on how it works, a Mermaid diagram).\n\n- `src/hscaffold/module/ticket/README.md`:\n  - the review step in `review/`: `TicketReview`, `ReviewAgent`, `ReviewFixRound`, `ReviewDiff`, `ReviewRecordFile`, `ReviewNoteFile` and the review errors;\n  - the push approval gate in `push/approval/`;\n  - the Push line methods of `TicketPlanFile` and the Follow-ups of `TicketProgressFile`;\n  - how `TicketRun` now ends with the review and `**Push:** 🟡 Awaiting code review`;\n  - a Mermaid flowchart of full review, fix rounds, confirm-only and stop, and the folder tree.\n- `src/hscaffold/model/module/ticket/README.md`: the models of `review/` (`ReviewFinding`, `ReviewAnswer`, `ReviewRecord`, their enums and exceptions).\n- `src/hscaffold/conf/README.md`: the three templates of `conf/templates/ticket/review/`.\n\nLink the pages the code applies, by their IDs:\n- [UC-F5-06](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)\n- [UC-F5-07](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)\n- [BR-F5-07](docs/specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)\n- [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)\n- [REQ-T08-04](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)\n\nWrite in British English, with no em dash. Draw no graph and touch no `.graphify/` folder: graphs are drawn when the phase ends. Do not change the container READMEs (`src/hscaffold/module/README.md`, `src/hscaffold/model/README.md`, `src/hscaffold/README.md`), nor anything in `docs/specs/`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
