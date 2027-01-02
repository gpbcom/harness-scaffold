<p align="center">
  <h1 align="center">🎫 <code>model/ticket/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The models of a roadmap ticket and of its done check</b>: one <b>Pydantic model</b> for the row of a ticket as the
  roadmap states it, one for the prose that the ticket-writer answers, and four for the outcome of the done check, which
  <b>refuse</b> a malformed value and say <b>what to do</b> about it.
</p>

> [!NOTE]
> **Status:** T5.06 writes the two models that the opening of a ticket reads: `RoadmapTicketRow`, the row of a ticket
> on its phase page, and `TicketDraft`, the prose answered by the ticket-writer, with their exceptions. The done check
> adds `DoneStatus`, `DoneStep`, `DoneFailure`, `DoneVerdict` and `DoneReport`, the models of its outcome, with their
> exceptions. The plan check adds `PlanQuestion`, a question about what a plan seems to miss, with its enums, and
> `PlanQuestionCatalog`, the patterns that the check looks for, with their exceptions. The start rule adds `StartState`,
> `StartPlace` and `StartVerdict`, the verdict of the rule for one ticket (done, held, in review or ready, and where it
> starts), with their exceptions. T5.12 adds `AgentCall`, one agent call of a ticket run with its times and its tokens,
> with its exceptions. T5.25 adds `AgentStep`, the provider, model, reasoning level and turns of one agent call, beside
> `AgentCall`, with its exceptions. T6.11 adds `ApprovalKind`, what an approval lets go ahead (a plan, a push or a release), and
> `ApprovalRecord`, one approval with who gave it and when, with its exceptions. The ticket module reads them and writes
> `TICKET.md`. The ticket is specified by
> [E-F5-01](../../../../../docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md), the opening of a ticket from the
> roadmap by [UC-F5-01](../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md),
> and the done check by [UC-F5-05](../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md).

T7.05 adds `RoleHolders`, `DonePack`, `TicketHolding`, `TaskFindings`, `ReviewPlaceholders`, `HandoffRefusal` and `AgentTotal`, the models that the public methods of the ticket module return in place of dictionaries, with their exceptions.

T5.24 adds `VerdictRecord`, the whole verdict of a done check (the content of `verdict.json`), `VerdictCheck`, one check of it, `VerdictPage`, one page of whole checks, and `CheckStatus`, the status of a check, with their exceptions.

T9.23 adds `IntegratorAnswer`, the integrator agent's answer: the paths that block the integration, its assumptions and its problem, read in kebab-case, with its exceptions. The ticket module asks for it through the one-shot agent call, as it asks for every answer.

T9.72 adds `suite`, `run` and `reuse` to `VerdictRecord`, with `VerdictReuse`, where a reused verdict comes from: the run whose checks were kept and the merge commit the merge was checked onto (REQ-T06-32), with their exceptions.

T9.59 adds `code`, `files` and `base-commit` to `VerdictRecord`, which bind a passed verdict to the code it judged, `reused` to `DoneReport`, which tells that the verdict of the last passing run was reused, and `ExplanationAnswer`, the explainer's answer holding the Markdown of `EXPLAIN.md` and `IMPLEMENTATION.md`, with their exceptions.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

A roadmap ticket is one unit of work of the roadmap, with an id such as `T5.06`, a title, the sprint and epic it belongs
to, and the tickets that must be done before it. Its statement lives on the page of its phase in
`docs/specs/00-vision/roadmap/phases/`. Opening a ticket reads that row, asks the ticket-writer for the prose that the
ticket file needs, and writes `TICKET.md`. The done check then reports, for each of its checks, whether the work of the
ticket passed, failed or does not apply. This folder holds the Python models of those flows, the planning's included. T6.11 adds the approval record
(E-F9-04): `ApprovalKind`, the kind of an approval, and `ApprovalRecord`, the one approval of a person with its
subject and the time it was given, with their exceptions.
Each entity has its own folder, as the one folder per entity (D580) rule asks. T5.09 adds the models of the code review
(UC-F5-06): `ReviewFinding`, one finding of the reviewer, `ReviewAnswer`, the reviewer's verdict with its findings, and
`ReviewRecord`, the record of the last review, with their enums and exceptions. The ticket module reads them and writes
`TICKET.md`:

| Folder | Entity | What it is |
| --- | --- | --- |
| [`row/`](row/) | `RoadmapTicketRow` | One ticket row of the roadmap, as read from its phase page: its id, its title, its sprint, its epic, its prerequisites and its statement |
| [`draft/`](draft/) | `TicketDraft` | What the ticket-writer answers: what the ticket delivers, how it is accepted, its linked sections, what it leaves out and its assumptions |
| [`review/answer/`](review/answer/) | `ReviewAnswer` | The reviewer's verdict on the code of a ticket: its decision and its findings, each a `ReviewFinding` |
| [`review/finding/`](review/finding/) | `ReviewFinding` | One finding of the reviewer on the code of a ticket |
| [`review/owner/`](review/owner/) | `TaskFindings` | The findings one task fixes, each a `ReviewFinding`, with the ID of the task |
| [`review/placeholder/`](review/placeholder/) | `ReviewPlaceholders` | The texts that fill the reviewer's template: the ticket, its file, its diff, the assumptions and the findings |
| [`approval/holder/`](approval/holder/) | `RoleHolders` | The people who hold one role of an approval, the IDs of its active holders, empty when nobody does |
| [`review/record/`](review/record/) | `ReviewRecord` | The record of the last review of a ticket |
| [`review/enums.py`](review/enums.py) | `FindingSeverity`, `ReviewDecision` and `ReviewMode` | The severity of a finding, the decision of a review and its mode |
| [`plan/answer/`](plan/answer/) | `PlanAnswer` | What the planner answers: the tasks of the plan, each a `PlanTask`, and the planner's assumptions |
| [`plan/question/`](plan/question/) | `PlanQuestion` | One question the plan check asks about what a plan seems to miss, with its options, its kind and its enums (`PlanQuestionKind`, `PlanQuestionAnswer`) |
| [`plan/catalog/`](plan/catalog/) | `PlanQuestionCatalog` | The patterns the plan check looks for in a plan: the Compose files, the data models, the images and charts, the storage and the requirement prefixes |
| [`plan/holding/`](plan/holding/) | `TicketHolding` | One other open ticket that lists files, with the files it lists |
| [`start/enums.py`](start/enums.py) | `StartState` and `StartPlace` | The verdict of the start rule for one ticket (`done`, `held`, `review` or `ready`), and where a ready ticket starts (`checkout` or `worktree`) |
| [`start/verdict/`](start/verdict/) | `StartVerdict` | The verdict of the start rule for one ticket: its state, its place, and the reasons of a held ticket |
| [`done/enums.py`](done/enums.py) | `DoneStatus` | The verdict of one check: `passed`, `failed` or `not-applicable` |
| [`done/step/`](done/step/) | `DoneStep` | One command of one language pack, run in one folder of the tree by the done check |
| [`done/failure/`](done/failure/) | `DoneFailure` | One failure of a check, with its file and its line when it has them |
| [`done/pack/`](done/pack/) | `DonePack` | The steps of one language pack, one per pack, as the done check selects them |
| [`done/verdict/`](done/verdict/) | `DoneVerdict` | The verdict of one check, its exit code, its evidence, its reason and its failures |
| [`done/report/`](done/report/) | `DoneReport` | The outcome of the done check of one ticket: one verdict per check, and whether the last passing verdict was reused |
| [`verdict/record/`](verdict/record/) | `VerdictRecord` | The whole verdict of a done check, the content of `verdict.json`, bound to the code fingerprint, the suite fingerprint and the base commit it judged |
| [`verdict/reuse/`](verdict/reuse/) | `VerdictReuse` | Where a reused verdict comes from: the run whose checks were kept and the merge commit the merge was checked onto |
| [`explanation/answer/`](explanation/answer/) | `ExplanationAnswer` | The explainer's answer: the Markdown of `EXPLAIN.md` and the Markdown of `IMPLEMENTATION.md` |
| [`timing/call/`](timing/call/) | `AgentCall` | One agent call of a ticket run: its id, its task, its agent kind, its start and end in UTC, and its tokens per model, or none when not known |
| [`timing/step/`](timing/step/) | `AgentStep` | One agent call of a ticket run as a step: its id, its task, its agent kind, and the provider, model, reasoning level and turns it ran on, each `None` when not known |
| [`timing/total/`](timing/total/) | `AgentTotal` | What the calls of one agent kind add up to: their number, their whole seconds and their tokens per model |
| [`run/refusal/`](run/refusal/) | `HandoffRefusal` | The refusal of one task's hand-off: the task and the files that refused it |
| [`run/sandbox/`](run/sandbox/) | `SandboxHostCatalog` | The `sandbox` section of `app.yaml`: the network hosts of each Git host, in lower case |
| [`run/sandbox/host/`](run/sandbox/host/host.py) | `SandboxGitHosts` | The network hosts of GitHub, GitLab, Bitbucket and the plain hosts, each a list of lower-case names, held by the catalogue |
| [`run/integrator/`](run/integrator/) | `IntegratorAnswer` | The integrator agent's answer: the `blocked-by` entries, its assumptions and its problem, each kebab-case key |

The models deliver the following specifications:

| Delivers | Specification |
| --- | --- |
| A ticket, from its roadmap row to its `TICKET.md`, with what it delivers and how it is accepted | [E-F5-01](../../../../../docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md) |
| Plan a ticket as a task graph: the planner's answer | [UC-F5-02](../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) |
| The plan check asks about what a plan seems to miss, and never refuses the plan | [BR-F5-14](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md) |
| One question at a time, with its options and the recommended one first | [BR-F11-04](../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md) |
| Opening a ticket from the roadmap | [UC-F5-01](../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) |
| The start rule: a ticket starts only when nothing holds it, and a file that merges line by line holds no one | [BR-F5-08](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md) |
| Tickets that share only mergeable files run at once, each in its own worktree | [D52](../../../../../docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md) |
| Verifying a ticket: the done check, its steps, its verdicts and its report | [UC-F5-05](../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) |
| The fixed commands of the done check run by the engine, their exit code deciding the verdict | [REQ-T06-03](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) |
| The layer rule of the models: Pydantic models, in `model/`, that never log | [D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) |
| The timings of an agent call: its times in UTC, and its tokens, or `not known` and never estimated | [REQ-T06-07](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md) |
| The README of this folder, with its graph, as every folder's README | [TKT-29](../../../../../docs/harness/rules/tkt-29.md) |

The task of a plan, `PlanTask`, is not in this folder: it is in
[`model/engine/orchestrator/run/graph/`](../../engine/orchestrator/run/graph/), and `PlanAnswer` only holds a list of them.

## 💼 Business logic

- **A ticket id has one shape.** `RoadmapTicketRow.ID_PATTERN` accepts `T`, a phase number, a dot and two digits, as
  `T5.06`, and nothing else. A row whose id does not match is refused, so that no other file takes its name.
- **A row must say what it delivers and how it is accepted.** `delivers`, `where` and `done_when` are required and may
  not be empty, because a ticket with no statement of its work or of its acceptance cannot be planned or checked.
- **A ticket waits for its prerequisites, each named once.** `prerequisites` lists the ids of the tickets that must be
  done first. An id that is repeated is refused, and an empty list is the default: the ticket has none.
- **An epic is optional, and never blank.** A row of the roadmap may have no epic; when it has one, the text must not be
  empty.
- **The ticket-writer's answer is complete where it must be.** `delivers` and `criteria` are required and non-empty.
  `sections`, `out_of_scope` and `assumptions` are optional, and an absent one becomes an empty value, while a value of
  the wrong kind is refused.
- **A row and a draft are frozen once read.** Neither can be changed after its validation, so that the ticket file is
  written from the values that were checked.
- **A check's verdict agrees with its command.** When a verdict carries an exit code, the status must be `passed` for
  code `0` and `failed` for any other code, so that a check cannot pass on a command that failed (REQ-T06-03).
- **A check that does not apply says why.** A `not-applicable` verdict must carry a reason, so that a skipped check is
  never silent (UC-F5-05).
- **A failure points to a file only when it can.** A failure's line is refused without a file, and a line starts at 1.
- **A plan question always offers the recommended answer first.** `PlanQuestion.options` holds two to four distinct
  answers, with `keep` and `other` among them, and its first answer is the recommended one (BR-F11-04). The check never
  refuses a plan: a question only asks the person (BR-F5-14).
- **A question names what it is about.** Its `kind` is one of the three kinds of a plan that seems to miss something,
  and its `subject` and `finding` are non-empty. Its `task_ids` are distinct, and its `target` is a path or none.
- **The catalogue's patterns are non-empty and distinct.** `compose`, `data-model`, `image` and `storage` each hold a
  list of distinct patterns, and `requirements` holds distinct prefixes made only of the capital letters A to Z.
- **A held ticket says what holds it.** A `held` verdict must carry at least one reason, so that the person can see
  what the start rule waits for (BR-F5-08). A ready ticket may start in its own `worktree` only, and only a ready
  ticket may: a worktree place with any other state is refused (D52).
- **A call ends after it starts, in UTC.** `AgentCall` refuses an `ended` earlier than its `started`, and it keeps both
  times in UTC, so that the duration of a call is never negative.
- **A call's tokens are known or not known.** `tokens` is a count per model name, `{}` for a call that used none, or
  none when the tool reports no count. A none is written `not known` and is never estimated (REQ-T06-07).
- **A ticket passes when no check failed.** The report of the done check passes when none of its verdicts is `failed`.
  A check that does not apply does not fail the ticket.
- **A passed verdict is bound to the code it judged.** `VerdictRecord` keeps the `code` fingerprint, the `files` it
  covers and the `base-commit` the checked tree started at. A verdict that passed is reused only while the code is
  unchanged: one changed byte runs every check again, and only the documents are checked (UC-F5-05). A verdict with a
  failing check never counts as passed, and `DoneReport.reused` tells the report that the verdict was reused.
- **The explainer's text is checked before it is written.** `ExplanationAnswer` holds the Markdown of `EXPLAIN.md` and
  of `IMPLEMENTATION.md`, each non-empty once stripped, so that the review can write both documents of a ticket
  (UC-F5-06).
- **An approval names who gave it and when.** `ApprovalRecord` holds the `kind` (`plan`, `push` or `release`), the
  `subject`, the `person` and the `role` that made the approval valid, the `at` time, the `account` and the
  `subject-hash` of what was approved. Each field is required, so that every approval can be traced to a person and
  a moment (BR-F9-03).
- **Only a person named for an approval gives it.** The record keeps the `role` the person gave it as, so that a
  check can compare it with the roles the team names for that kind of approval (BR-F9-02).
- **An approval is never rewritten.** A record is frozen once it is built, and a later approval is a new record. A
  plan changed after its approval has another `subject-hash`, so the earlier record no longer covers it.
- **A done check records its timings and its wait.** A `DoneVerdict` holds when its check `started` and `ended`, in UTC,
  with `duration_s` (`None` when not known) and `slot_wait_s`, the seconds it waited for a heavy-work slot, `0.0` by
  default. `ended` is never before `started` (REQ-T06-12, one verdict file per check). The queues a run waits in are
  measured the same way (REQ-T06-33). A verdict file written before these fields existed still loads, each taking its
  default (D47).

## ⚙️ How it works

The opening of a ticket reads a row, then writes a draft into the ticket file. The done check runs one command of each
language pack, records a verdict for each check and collects a report. Every model checks each value when it is built,
and raises its own exception on the first one that is wrong.

```mermaid
flowchart LR
    Phase["Phase page<br/>docs/specs/00-vision/roadmap/phases/"] -->|one row| Row["RoadmapTicketRow"]
    Row -->|id, title, phase, sprint, epic, where, prerequisites, done-when| Ticket["TICKET.md"]
    Writer["Ticket-writer answer"] -->|prose| Draft["TicketDraft"]
    Draft -->|delivers, criteria, sections, out-of-scope| Ticket
    Step["DoneStep<br/>one command of one pack"] -->|exit code| Verdict["DoneVerdict"]
    Verdict -->|failures| Failure["DoneFailure<br/>file, line, message"]
    Verdict -->|one per check| Report["DoneReport<br/>passed, failed"]
    Worker["TaskWorker, after its agent runs"] -->|call id, task, agent, times, tokens| Call["AgentCall"]
    Call -->|duration, tokens| Timings["PROGRESS.md timings, written by the module"]
    Call -. "refuses a bad value" .-> Errors
    Worker -->|call id, task, agent, provider, model, reasoning, turns| Step["AgentStep"]
    Step -->|row of the steps| Steps["PROGRESS.md steps, written by the module"]
    Step -. "refuses a bad value" .-> Errors
    Kind["ApprovalKind<br/>plan, push or release"] -->|kind| Approval["ApprovalRecord<br/>subject, person, role, at, account, subject-hash"]
    Approval -. "refuses a bad value" .-> Errors
    Check["Done check passed"] -->|ticket, checks, code, files, base-commit, suite, run| Record["VerdictRecord<br/>verdict.json"]
    Reuse["VerdictReuse<br/>run, merge-commit"] -->|reuse| Record
    Reuse -. "refuses a bad value" .-> Errors
    Record -. "refuses a bad value" .-> Errors
    Explainer["Explainer answer"] -->|explain, implementation| Explanation["ExplanationAnswer<br/>EXPLAIN.md, IMPLEMENTATION.md"]
    Explanation -. "refuses a bad value" .-> Errors
    Row -. "refuses a bad value" .-> Errors["SERoadmapTicketRow...<br/>SEDone...Exception"]
    Draft -. "refuses a bad value" .-> Errors
    Verdict -. "refuses a bad value" .-> Errors
```

1. **The row is read from its phase page.** The fields `id`, `title`, `phase_title`, `phase_page` and `sprint` are
   required, and `epic` is optional. Each string field is stripped, and an empty one is refused. The `id` is checked
   against `ID_PATTERN` in [`row/row.py`](row/row.py).
2. **The prerequisites are checked.** `validate_prerequisites` in [`row/row.py`](row/row.py) accepts a list of ids, each
   matching `ID_PATTERN`, and refuses a list with a repeated id. An absent list becomes `[]`.
3. **The ticket-writer's answer is checked.** [`draft/draft.py`](draft/draft.py) requires `delivers` and `criteria` to
   be non-empty strings. It turns an absent `sections` or `out_of_scope` into `""`, and an absent `assumptions` into an
   empty list, and it strips every text.
4. **Each model keeps its key names.** `TicketDraft` reads and writes its keys in kebab-case (`out-of-scope`), as D38
   asks for the keys of the files the engine writes. Both models forbid an unknown key and are frozen.
5. **A step names its command.** [`done/step/step.py`](done/step/step.py) holds one command of one pack, the folder
   the pack owns, and the command itself as a `ToolchainCommand`. Its `name` is the pack's id, then the command's name,
   and then the working folder with each `/` written `-` when that folder is not `.`. Its `location` joins the tree, the
   folder and the working folder. A `heavy` step is one whose command has the `HEAVY` cost class. An `end_to_end`
   step is one whose command is named `e2e` (`END_TO_END_NAME`), which the done check runs under the end-to-end lock
   ([REQ-T06-08](../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md)).
6. **A verdict agrees with its exit code.** [`done/verdict/verdict.py`](done/verdict/verdict.py) keeps the status of
   one check. When the exit code is known, `passed` must go with `0` and `failed` with any other code, and a refusal
   raises `SEDoneVerdictStatusMismatch`. A `not-applicable` verdict without a reason raises `SEDoneVerdictReasonMissing`.
7. **A failure names its place.** [`done/failure/failure.py`](done/failure/failure.py) holds a message, and optionally
   the relative POSIX path of its file and its line from 1. A line given with no file is refused.
8. **The report collects the verdicts.** [`done/report/report.py`](done/report/report.py) holds the ticket's ID, the
   reference it was merged onto, the changed paths and at least one verdict. Its `failed` property lists the failed
   verdicts in order, and `passed` is true when that list is empty.
9. **Each model keeps its key names.** The models of the done check read and write their keys in kebab-case, forbid an
   unknown key and are frozen, as the models of the opening do.
10. **A refusal names the field.** Each validator raises the exception of its field, in the exception file beside its
    model. Every family derives from `SEInvalidModelException` of [`hscaffold.core.exception`](../../../core/exception/),
    and the model never logs.
11. **A question is checked when it is built.** [`plan/question/question.py`](plan/question/question.py) holds the
    `kind`, the `subject`, the `finding`, the `options` and the `task_ids` and `target` of one question. Its `options`
    are checked against `OPTIONS_MIN` and `OPTIONS_MAX`, for distinct answers with `keep` and `other` among them. Its
    `recommended` property is the first option, and its `key` is the kind and the subject joined by a space. The
    question forbids an unknown key and is frozen, with kebab-case keys.
12. **A verdict record is bound to its code.** [`verdict/record/record.py`](verdict/record/record.py) reads `verdict.json`
    with the `code` fingerprint, the `files` it covers, the `base-commit` and the `suite` fingerprint of the checks' own
    code, each checked against `CODE_PATTERN`, `COMMIT_PATTERN` and the relative-path rule. Its `run` is the ID of the
    run that wrote it, and its `reuse`, when set, is a `VerdictReuse`. A `passed` record that holds a failing check
    raises `SEVerdictRecordPassedMismatch`. The keys are kebab-case, as `verdict.json` is written.
13. **A reused verdict names its source.** [`verdict/reuse/reuse.py`](verdict/reuse/reuse.py) holds the `run` whose
    passing checks were kept and the `merge-commit` the merge was checked onto, each checked against `RUN_PATTERN` and
    `COMMIT_PATTERN`. The keys are `run` and `merge-commit` only.
14. **An explanation is two documents.** [`explanation/answer/answer.py`](explanation/answer/answer.py) holds the Markdown of
    `EXPLAIN.md` and of `IMPLEMENTATION.md`, each stripped and refused when blank.
12. **The catalogue holds the patterns of the plan check.** [`plan/catalog/catalog.py`](plan/catalog/catalog.py) is the
    plan-questions section of `app.yaml`. Its `compose`, `data-model`, `image` and `storage` lists are non-empty and
    distinct, and its `requirements` list holds prefixes that match `REQUIREMENT_PATTERN`, made of capital letters.
13. **A call is checked when it is built.** [`timing/call/call.py`](timing/call/call.py) holds the `call-id`, `task`,
    `agent`, `started`, `ended` and `tokens` of one agent call. It reads the times in UTC, refuses an `ended` before
    the `started`, and gives the `duration_s` the module writes in the timings. The `call-id` is the task and the start
    time, so one call is recorded once. The model is frozen and forbids an unknown key, with kebab-case keys.
14. **An approval is checked when it is built.** [`approval/record/record.py`](approval/record/record.py) holds the
    `kind`, the `subject`, the `person`, the `role`, the `at` time, the `account` and the `subject-hash` of one
    approval. The `kind` is an `ApprovalKind` from [`approval/enums.py`](approval/enums.py). The `at` time is read as an
    aware time and written in UTC to the second, and the `subject-hash` must be `sha256:` and 64 lowercase hexadecimal
    digits. The record is frozen and forbids an unknown key, and its key `subject-hash` is written in kebab-case.

    The approvals of a ticket are kept in `docs/tickets/<ID>/approvals.json`, an append-only list of such records,
    one per approval, shaped as follows (the hash is shortened here):

    ```json
    [
      {
        "kind": "plan",
        "subject": "T6.09",
        "person": "ana",
        "role": "lead",
        "at": "2026-12-03T10:42:00Z",
        "account": "ana-martin",
        "subject-hash": "sha256:9f2c..."
      }
    ]
    ```

The models are read by the ticket module, [`module/ticket/`](../../../module/ticket/): `opening/roadmap/roadmap.py` builds
a `RoadmapTicketRow` from its phase page, and `opening/opening.py` validates the ticket-writer's answer into
a `TicketDraft`, turns a refusal into a message, and renders `TICKET.md` from both. The tests of the
models are in
[`tests/model/module/ticket/`](../../../../../tests/model/module/ticket/).

### The fields

| Model | Field | Rule | Default |
| --- | --- | --- | --- |
| `RoadmapTicketRow` | `id` | `T`, a phase number, a dot and two digits, such as `T5.06` | none, required |
| | `title`, `phase_title`, `phase_page`, `sprint` | A non-empty string, stripped | none, required |
| | `epic` | A non-empty string such as `E5.2 Tickets`, stripped, or none | `None` |
| | `delivers`, `where`, `done_when` | A non-empty string, stripped | none, required |
| | `prerequisites` | A list of distinct ticket IDs, each matching `ID_PATTERN`, `None` giving `[]` | `[]` |
| `TicketDraft` | `delivers`, `criteria` | A non-empty string of Markdown, stripped | none, required |
| | `sections`, `out-of-scope` | A string, stripped, `None` giving an empty string | `""` |
| | `assumptions` | A list of non-empty strings, stripped, `None` giving `[]` | `[]` |
| `PlanAnswer` | `tasks` | A non-empty list. Each item is a `PlanTask` or a mapping that becomes one, and a refused task is named by its ID and position | none, required |
| | `assumptions` | A list of non-empty strings, stripped, `None` giving `[]` | `[]` |
| `PlanQuestion` | `kind` | A `PlanQuestionKind`: `compose-file`, `data-model` or `requirement` | none, required |
| | `subject`, `finding` | A non-empty string, stripped | none, required |
| | `options` | Two to four distinct `PlanQuestionAnswer`, with `keep` and `other` among them; the first is recommended | none, required |
| | `task_ids` | A list of distinct non-empty strings, stripped, `None` giving `[]` | `[]` |
| | `target` | A non-empty string, stripped, or none | `None` |
| `PlanQuestionCatalog` | `compose`, `data-model`, `image`, `storage` | A non-empty list of distinct non-empty strings, stripped | none, required |
| | `requirements` | A non-empty list of distinct prefixes made only of the capital letters A to Z | none, required |
| `DoneStep` | `pack` | A non-empty string, stripped | none, required |
| | `command` | A `ToolchainCommand`, or a mapping that becomes one | none, required |
| | `folder` | A relative POSIX path with no `..` part, `None` giving `.` | `"."` |
| `DoneFailure` | `file` | A relative POSIX path, or none | `None` |
| | `line` | An integer of at least 1, never a boolean, only with a `file` | `None` |
| | `message` | A non-empty string, stripped | none, required |
| `DoneVerdict` | `name` | A non-empty string, stripped | none, required |
| | `status` | A `DoneStatus`, or its exact value | none, required |
| | `exit_code` | An integer, never a boolean, agreeing with `status` | `None` |
| | `evidence` | A non-empty string, the name of a file in `tests-evidences/`, or none | `None` |
| | `reason` | A string, stripped, `None` giving an empty string, required for `not-applicable` | `""` |
| | `failures` | A list of `DoneFailure`, or mappings that become them, `None` giving `[]` | `[]` |
| `DoneReport` | `ticket` | A non-empty string, stripped | none, required |
| | `base` | A non-empty string, such as `origin/develop`, or none | `None` |
| | `changed` | A list of non-empty relative paths, stripped, `None` giving `[]` | `[]` |
| | `verdicts` | A non-empty list of `DoneVerdict`, or mappings that become them | none, required |
| | `reused` | A boolean, `None` giving `False`: true only when the last passing verdict was reused because the code is unchanged | `False` |
| `VerdictRecord` | `ticket` | A ticket ID matching `TICKET_PATTERN`, stripped | none, required |
| | `passed` | A boolean, which no failing check may contradict | none, required |
| | `checks` | A non-empty list of `VerdictCheck`, or mappings that become them | none, required |
| | `code` | A SHA-256 fingerprint of 64 lowercase hexadecimal characters (`CODE_PATTERN`), or none when no fingerprint was taken | `None` |
| | `files` | A list of relative POSIX paths with no `..` part and no backslash, in the order given, a path ending in `/` being a folder | `[]` |
| | `base-commit` | A commit ID of 40 or 64 lowercase hexadecimal characters (`COMMIT_PATTERN`), or none | `None` |
| | `suite` | A SHA-256 fingerprint of 64 lowercase hexadecimal characters (`CODE_PATTERN`) of the checks' own code, or none when none was taken | `None` |
| | `run` | The ID of the done-check run that wrote the record, a run ID matching `VerdictReuse.RUN_PATTERN` (`^\d{8}T\d{12}Z$`), or none | `None` |
| | `reuse` | A `VerdictReuse` in kebab-case keys (`run`, `merge-commit`), or none when the checks ran | `None` |
| `VerdictReuse` | `run` | A run ID matching `RUN_PATTERN`, stripped: the run whose passing verdict was reused | none, required |
| | `merge-commit` | A commit ID of 40 or 64 lowercase hexadecimal characters (`COMMIT_PATTERN`), stripped: the commit of the base the merge was checked onto | none, required |
| `ExplanationAnswer` | `explain` | A non-empty string of Markdown, stripped: the text of `EXPLAIN.md` | none, required |
| | `implementation` | A non-empty string of Markdown, stripped: the text of `IMPLEMENTATION.md` | none, required |
| `AgentCall` | `call-id`, `task`, `agent` | A non-empty string, stripped | none, required |
| | `started`, `ended` | A UTC time, `ended` not before `started` | none, required |
| | `tokens` | A mapping of model name to a count, `{}` for none, or none when not known | `None` |
| `AgentStep` | `call-id`, `task`, `agent` | A non-empty string, stripped | none, required |
| | `provider`, `model`, `reasoning` | A non-empty string, stripped, or none when not known | `None` |
| | `turns` | An integer of at least 0, not a boolean, or none when not known | `None` |
| `ApprovalRecord` | `kind` | An `ApprovalKind`: `plan`, `push` or `release` | none, required |
| | `subject` | A non-empty string, stripped: the ticket ID or the release version | none, required |
| | `person` | A non-empty string, stripped: the person's `id` | none, required |
| | `role` | A non-empty string, stripped: the role's `name` | none, required |
| | `at` | An aware time, written in UTC to the second | none, required |
| | `account` | A non-empty string, stripped: the host login, or `git config` | none, required |
| | `subject-hash` | `sha256:` and 64 lowercase hexadecimal digits | none, required |

### The exceptions

Each model has one file of exceptions beside it. Its first class is the base, derived from `SEInvalidModelException`,
and each other class is named after one field and raised by its validator.

| Model | Base and field exceptions |
| --- | --- |
| `RoadmapTicketRow` | [`SEInvalidRoadmapTicketRowException`](row/exception/roadmap_ticket_row_exceptions.py) and `SERoadmapTicketRowInvalidDelivers`, `SERoadmapTicketRowInvalidDoneWhen`, `SERoadmapTicketRowInvalidEpic`, `SERoadmapTicketRowInvalidId`, `SERoadmapTicketRowInvalidPhasePage`, `SERoadmapTicketRowInvalidPhaseTitle`, `SERoadmapTicketRowInvalidPrerequisites`, `SERoadmapTicketRowInvalidSprint`, `SERoadmapTicketRowInvalidTitle`, `SERoadmapTicketRowInvalidWhere` |
| `TicketDraft` | [`SEInvalidTicketDraftException`](draft/exception/ticket_draft_exceptions.py) and `SETicketDraftInvalidAssumptions`, `SETicketDraftInvalidCriteria`, `SETicketDraftInvalidDelivers`, `SETicketDraftInvalidOutOfScope`, `SETicketDraftInvalidSections` |
| `PlanAnswer` | [`SEInvalidPlanAnswerException`](plan/answer/exception/plan_answer_exceptions.py) and `SEPlanAnswerInvalidAssumptions`, `SEPlanAnswerInvalidTasks` |
| `PlanQuestion` | [`SEInvalidPlanQuestionException`](plan/question/exception/plan_question_exceptions.py) and `SEPlanQuestionInvalidFinding`, `SEPlanQuestionInvalidKind`, `SEPlanQuestionInvalidOptions`, `SEPlanQuestionInvalidSubject`, `SEPlanQuestionInvalidTarget`, `SEPlanQuestionInvalidTaskIds` |
| `PlanQuestionCatalog` | [`SEInvalidPlanQuestionCatalogException`](plan/catalog/exception/plan_question_catalog_exceptions.py) and `SEPlanQuestionCatalogInvalidPatterns`, `SEPlanQuestionCatalogInvalidRequirements` |
| `TicketHolding` | [`SEInvalidTicketHoldingException`](plan/holding/exception/ticket_holding_exceptions.py) and `SETicketHoldingInvalidFiles`, `SETicketHoldingInvalidTicket` |
| `DoneStep` | [`SEInvalidDoneStepException`](done/step/exception/done_step_exceptions.py) and `SEDoneStepInvalidCommand`, `SEDoneStepInvalidFolder`, `SEDoneStepInvalidPack` |
| `DoneFailure` | [`SEInvalidDoneFailureException`](done/failure/exception/done_failure_exceptions.py) and `SEDoneFailureInvalidFile`, `SEDoneFailureInvalidLine`, `SEDoneFailureInvalidMessage`, `SEDoneFailureLineWithoutFile` |
| `DonePack` | [`SEInvalidDonePackException`](done/pack/exception/done_pack_exceptions.py) and `SEDonePackInvalidPack`, `SEDonePackInvalidSteps`, `SEDonePackStepMismatch` |
| `DoneVerdict` | [`SEInvalidDoneVerdictException`](done/verdict/exception/done_verdict_exceptions.py) and `SEDoneVerdictInvalidEvidence`, `SEDoneVerdictInvalidExitCode`, `SEDoneVerdictInvalidFailures`, `SEDoneVerdictInvalidName`, `SEDoneVerdictInvalidReason`, `SEDoneVerdictInvalidStatus`, `SEDoneVerdictReasonMissing`, `SEDoneVerdictStatusMismatch` |
| `DoneReport` | [`SEInvalidDoneReportException`](done/report/exception/done_report_exceptions.py) and `SEDoneReportInvalidBase`, `SEDoneReportInvalidChanged`, `SEDoneReportInvalidReused`, `SEDoneReportInvalidTicket`, `SEDoneReportInvalidVerdicts` |
| `VerdictRecord` | [`SEInvalidVerdictRecordException`](verdict/record/exception/verdict_record_exceptions.py) and `SEVerdictRecordInvalidBaseCommit`, `SEVerdictRecordInvalidChecks`, `SEVerdictRecordInvalidCode`, `SEVerdictRecordInvalidFiles`, `SEVerdictRecordInvalidPassed`, `SEVerdictRecordInvalidReuse`, `SEVerdictRecordInvalidRun`, `SEVerdictRecordInvalidSuite`, `SEVerdictRecordInvalidTicket`, `SEVerdictRecordPassedMismatch` |
| `VerdictReuse` | [`SEInvalidVerdictReuseException`](verdict/reuse/exception/verdict_reuse_exceptions.py) and `SEVerdictReuseInvalidMergeCommit`, `SEVerdictReuseInvalidRun` |
| `ExplanationAnswer` | [`SEInvalidExplanationAnswerException`](explanation/answer/exception/explanation_answer_exceptions.py) and `SEExplanationAnswerInvalidExplain`, `SEExplanationAnswerInvalidImplementation` |
| `AgentCall` | [`SEInvalidAgentCallException`](timing/call/exception/agent_call_exceptions.py) and `SEAgentCallEndedBeforeStarted`, `SEAgentCallInvalidAgent`, `SEAgentCallInvalidCallId`, `SEAgentCallInvalidEnded`, `SEAgentCallInvalidStarted`, `SEAgentCallInvalidTask`, `SEAgentCallInvalidTokens` |
| `AgentStep` | [`SEInvalidAgentStepException`](timing/step/exception/agent_step_exceptions.py) and `SEAgentStepInvalidAgent`, `SEAgentStepInvalidCallId`, `SEAgentStepInvalidModel`, `SEAgentStepInvalidProvider`, `SEAgentStepInvalidReasoning`, `SEAgentStepInvalidTask`, `SEAgentStepInvalidTurns` |
| `AgentTotal` | [`SEInvalidAgentTotalException`](timing/total/exception/agent_total_exceptions.py) and its field exceptions |
| `ApprovalRecord` | [`SEInvalidApprovalRecordException`](approval/record/exception/approval_record_exceptions.py) and `SEApprovalRecordInvalidAccount`, `SEApprovalRecordInvalidAt`, `SEApprovalRecordInvalidKind`, `SEApprovalRecordInvalidPerson`, `SEApprovalRecordInvalidRole`, `SEApprovalRecordInvalidSubject`, `SEApprovalRecordInvalidSubjectHash` |
| `RoleHolders` | [`SEInvalidRoleHoldersException`](approval/holder/exception/role_holders_exceptions.py) and `SERoleHoldersInvalidPeople`, `SERoleHoldersInvalidRole` |
| `TaskFindings` | [`SEInvalidTaskFindingsException`](review/owner/exception/task_findings_exceptions.py) and `SETaskFindingsInvalidFindings`, `SETaskFindingsInvalidTaskId` |
| `ReviewPlaceholders` | [`SEInvalidReviewPlaceholdersException`](review/placeholder/exception/review_placeholders_exceptions.py) and its five field exceptions |
| `HandoffRefusal` | [`SEInvalidHandoffRefusalException`](run/refusal/exception/handoff_refusal_exceptions.py) and `SEHandoffRefusalInvalidFiles`, `SEHandoffRefusalInvalidTask` |

The planner's answer is validated by `TicketPlanning` in [`module/ticket/plan/planning.py`](../../../module/ticket/plan/planning.py), which sends a refused answer back once.

### The schedule models

The models of the parallel plan are in `schedule/`, one folder per entity, each with its exceptions in its own
`exception/` folder ([REQ-T04-12](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-12-the-roadmap-s-parallel-plan-calibrated-from-the-time-measured.md)):

- `graph/` (`TicketGraph`) is the ticket graph file, holding its tickets as a list, and `external_items` as a list of
  `ExternalGroup`s; `node/` (`GraphTicket`) one ticket of it, with its `id`, `hour/` (`GraphHours`) the
  agent and review hours of each size, as lists of `HourEntry`s, and `scenario/` (`GraphScenario`) one scenario, a triple of the graph's lanes.
- `calibration/` (`Calibration`) holds the hours calibrated from a phase as a list of `SizeCalibration`s, and `agent` as a list of
  `HourEntry`s; `size/` (`SizeCalibration`) one size of it, with its `size` name.
- `entry/hour/` (`HourEntry`) is one name and its hours, a list entry in place of a dictionary, and `external/`
  (`ExternalGroup`) one group of external items, with its `key` and its `items`.
- `merge/` (`MergedTickets`) holds the tickets merged on the development branch and the day the schedule starts.
- `setting/` (`GanttSettings`) is the `board-gantt` section of `conf/app.yaml`, and `kind/` (`AreaKind`) one entry of its
  area kinds.
- `wait/` (`FieldWait`) is an external item a ticket only exists after, and `pilot/` (`Pilot`) one pilot ticket of a phase.
- `plan/` (`RoadmapPlan`) is the parallel plan the page and the chart draw, its `areas`, `ranks_h` and `waves` held as lists,
  and `timeline/` (`ScenarioSchedule`) the start and merge hour of every software ticket in one scenario, its `starts_h` and
  `ends_h` held as lists.

The models never log, and they raise their own exceptions, as every model of this folder does.

### The sandbox host catalogue

The `sandbox` section of `app.yaml` is read as `SandboxHostCatalog`, in `run/sandbox/`. It maps each Git host to the
network hosts an agent run of a project may reach. The reader that uses it, `SandboxPolicyReader` of the module layer,
adds the host of the project's Git site and the package indexes of its packs, and puts the result on each agent request
([REQ-T13-15](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md)).

```mermaid
flowchart LR
    Y[app.yaml: sandbox section] -->|git-hosts| C[SandboxHostCatalog]
    C -->|hosts_of, by Git host| H[Hosts of one Git host]
    C -. refused .-> E[SESandboxHostCatalogInvalidGitHosts]
```

- The keys are the Git hosts of `GitHost`, and each value is a list of host names, stripped and in lower case. A host name
  that is empty, a key that is no Git host, or a value that is not a list is refused, so a misspelt host never passes
  silently.
- `hosts_of(host)` gives a copy of the list of one Git host, empty when the catalogue has none for it.
- `SandboxGitHosts`, in [`run/sandbox/host/`](run/sandbox/host/host.py), holds the network hosts of each Git host as one list
  per host, so that the catalogue reads `github`, `gitlab`, `bitbucket` and `plain` by name and never a dictionary.
- The model never logs and raises its own exceptions, from [`sandbox_host_catalog_exceptions.py`](run/sandbox/exception/sandbox_host_catalog_exceptions.py):
  `SEInvalidSandboxHostCatalogException` and `SESandboxHostCatalogInvalidGitHosts`.

## 🕸️ Code graph

![Code graph of the ticket models](.graphify/graph.svg)

Each node is a class or a file, and each edge is a link between them: an inheritance, a call or an import. A node's
colour is its community, the group of nodes that are linked together. A dashed edge is an inference, not a line of the
code. The exceptions of each model form their own family, under its base class.

The most connected nodes:

- `DoneVerdict`, 15 edges: the verdict of one check, which links the status, the failures and the exceptions of the
  done check.
- `SEInvalidRoadmapTicketRowException` and `RoadmapTicketRow`, 13 edges each: the family of the row and its model.
- `DoneReport`, 11 edges: the report of the done check, which collects its verdicts.
- `SEInvalidDoneVerdictException`, 11 edges: the family of the verdict.
- `PlanQuestion`, 11 edges: the question of the plan check, with its options and its kind.
- `DoneFailure`, 9 edges, `DoneStep`, 9 edges, and `SEInvalidPlanQuestionException`, 9 edges: the failure and the step of
  the done check, and the family of the plan question.
- `SEInvalidStartVerdictException`, 9 edges: the family of the start rule's verdict, with its state, place and reasons.
- `TicketDraft`, 8 edges: the ticket-writer's answer.

The graph is redrawn with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/ticket`.

## 📁 Structure

```text
ticket/
├── .graphify/                                # The code graph of this folder, drawn by readmes.py
├── README.md                                 # This page
├── __init__.py                               # Package marker, no code
├── done/                                     # The models of the done check (UC-F5-05)
│   ├── __init__.py                           # Package marker, no code
│   ├── enums.py                              # DoneStatus, the verdict of one check
│   ├── failure/                              # DoneFailure, one failure of a check
│   │   ├── __init__.py                       # Package marker, no code
│   │   ├── failure.py                        # DoneFailure and its validators
│   │   └── exception/                        # The exceptions of the failure
│   │       ├── __init__.py                   # Re-exports the exceptions of the failure
│   │       └── done_failure_exceptions.py    # SEInvalidDoneFailureException and its fields
│   ├── pack/                                 # DonePack, the steps of one language pack
│   ├── report/                               # DoneReport, the outcome of the done check
│   │   ├── __init__.py                       # Package marker, no code
│   │   ├── report.py                         # DoneReport, its passed and failed properties
│   │   └── exception/                        # The exceptions of the report
│   │       ├── __init__.py                   # Re-exports the exceptions of the report
│   │       └── done_report_exceptions.py     # SEInvalidDoneReportException and its fields
│   ├── step/                                 # DoneStep, one command of one language pack
│   │   ├── __init__.py                       # Package marker, no code
│   │   ├── step.py                           # DoneStep, its name, its heaviness, its end-to-end test and its location
│   │   └── exception/                        # The exceptions of the step
│   │       ├── __init__.py                   # Re-exports the exceptions of the step
│   │       └── done_step_exceptions.py       # SEInvalidDoneStepException and its fields
│   └── verdict/                              # DoneVerdict, the verdict of one check
│       ├── __init__.py                       # Package marker, no code
│       ├── verdict.py                        # DoneVerdict and its status and reason rules
│       └── exception/                        # The exceptions of the verdict
│           ├── __init__.py                   # Re-exports the exceptions of the verdict
│           └── done_verdict_exceptions.py   # SEInvalidDoneVerdictException and its fields
├── draft/                                    # TicketDraft, what the ticket-writer answers
│   ├── __init__.py                           # Package marker, no code
│   ├── draft.py                              # TicketDraft and its validators
│   └── exception/                            # The exceptions of the draft
│       ├── __init__.py                       # Re-exports the exceptions of the draft
│       └── ticket_draft_exceptions.py        # SEInvalidTicketDraftException and its fields
├── review/                                   # The models of the code review (UC-F5-06)
│   ├── __init__.py                           # Package marker, no code
│   ├── enums.py                              # FindingSeverity, ReviewDecision and ReviewMode
│   ├── answer/                               # ReviewAnswer, the reviewer's verdict and findings
│   │   ├── __init__.py                       # Package marker, no code
│   │   ├── answer.py                         # ReviewAnswer and its validators
│   │   └── exception/                        # The exceptions of the answer
│   │       ├── __init__.py                   # Re-exports the exceptions of the answer
│   │       └── review_answer_exceptions.py   # SEInvalidReviewAnswerException and its fields
│   ├── finding/                              # ReviewFinding, one finding of the review
│   │   ├── __init__.py                       # Package marker, no code
│   │   ├── finding.py                        # ReviewFinding and its validators
│   │   └── exception/                        # The exceptions of the finding
│   │       ├── __init__.py                   # Re-exports the exceptions of the finding
│   │       └── review_finding_exceptions.py  # SEInvalidReviewFindingException and its fields
│   ├── owner/                                # TaskFindings, the findings one task fixes
│   ├── placeholder/                          # ReviewPlaceholders, the texts of the reviewer's template
│   └── record/                               # ReviewRecord, the record of the last review
│       ├── __init__.py                       # Package marker, no code
│       ├── record.py                         # ReviewRecord and its validators
│       └── exception/                        # The exceptions of the record
│           ├── __init__.py                   # Re-exports the exceptions of the record
│           └── review_record_exceptions.py   # SEInvalidReviewRecordException and its fields
├── plan/                                     # The models of the plan and of its check
│   ├── __init__.py                           # Package marker, no code
│   ├── answer/                               # PlanAnswer, what the planner answers
│   │   ├── __init__.py                       # Package marker, no code
│   │   ├── answer.py                         # PlanAnswer, the tasks and the assumptions of the planner
│   │   └── exception/                        # The exceptions of the answer
│   │       ├── __init__.py                   # Re-exports the exceptions of the answer
│   │       └── plan_answer_exceptions.py     # SEInvalidPlanAnswerException and its two fields
│   ├── catalog/                              # PlanQuestionCatalog, the patterns the plan check looks for
│   │   ├── __init__.py                       # Package marker, no code
│   │   ├── catalog.py                        # PlanQuestionCatalog and its validators
│   │   └── exception/                        # The exceptions of the catalogue
│   │       ├── __init__.py                   # Re-exports the exceptions of the catalogue
│   │       └── plan_question_catalog_exceptions.py  # SEInvalidPlanQuestionCatalogException and its fields
│   ├── holding/                              # TicketHolding, the files another open ticket holds
│   └── question/                             # PlanQuestion, one question of the plan check
│       ├── __init__.py                       # Package marker, no code
│       ├── enums.py                          # PlanQuestionAnswer and PlanQuestionKind
│       ├── question.py                       # PlanQuestion, its recommended answer and its key
│       └── exception/                        # The exceptions of the question
│           ├── __init__.py                   # Re-exports the exceptions of the question
│           └── plan_question_exceptions.py   # SEInvalidPlanQuestionException and its fields
├── approval/                                 # The models of an approval of a person (E-F9-04)
│   ├── __init__.py                           # Package marker, no code
│   ├── enums.py                              # ApprovalKind, what an approval lets go ahead
│   ├── holder/                               # RoleHolders, the people who hold one role
│   └── record/                               # ApprovalRecord, one approval, never rewritten
│       ├── __init__.py                       # Package marker, no code
│       ├── record.py                         # ApprovalRecord and its validators
│       └── exception/                        # The exceptions of the record
│           ├── __init__.py                   # Re-exports the exceptions of the record
│           └── approval_record_exceptions.py # SEInvalidApprovalRecordException and its fields
├── run/                                      # The models of a run of a ticket
│   ├── integrator/                           # IntegratorAnswer, the integrator agent's answer (kebab-case keys)
│   │   ├── __init__.py                       # Package marker, no code
│   │   ├── integrator.py                     # IntegratorAnswer and its validators
│   │   └── exception/                        # The exceptions of the answer
│   │       ├── __init__.py                   # Re-exports the exceptions of the answer
│   │       └── integrator_answer_exceptions.py  # SEInvalidIntegratorAnswerException and its fields
│   ├── refusal/                              # HandoffRefusal, the refusal of one task's hand-off
│   └── sandbox/                              # SandboxHostCatalog, the hosts of each Git host in the sandbox section
│       ├── __init__.py                       # Package marker, no code
│       ├── sandbox.py                        # SandboxHostCatalog and its validators
│       └── exception/                        # The exceptions of the catalogue
│           ├── __init__.py                   # Re-exports the exceptions of the catalogue
│           └── sandbox_host_catalog_exceptions.py  # SEInvalidSandboxHostCatalogException and its fields
├── timing/                                   # The models of the timings of agent calls
│   ├── __init__.py                           # Package marker, no code
│   └── call/                                 # AgentCall, one agent call of a ticket run
│       ├── __init__.py                       # Package marker, no code
│       ├── call.py                           # AgentCall and its validators, the duration and the times
│       └── exception/                        # The exceptions of the call
│           ├── __init__.py                   # Re-exports the exceptions of the call
│           └── agent_call_exceptions.py      # SEInvalidAgentCallException and its fields
├── timing/step/                              # AgentStep, the provider, model, reasoning and turns of one call (REQ-T06-18)
│   ├── __init__.py                           # Package marker, no code
│   ├── step.py                               # AgentStep and its validators, each optional value None when not known
│   └── exception/                            # The exceptions of the step
│       ├── __init__.py                       # Re-exports the exceptions of the step
│       └── agent_step_exceptions.py          # SEInvalidAgentStepException and its fields
├── timing/total/                             # AgentTotal, what the calls of one agent add up to
├── verdict/                                  # The verdict file of a done check (REQ-T06-12)
│   ├── enums.py                              # CheckStatus: failed, passed, skipped, timed-out
│   ├── check/                                # VerdictCheck, one check of the verdict, with exception/
│   ├── page/                                 # VerdictPage, one page of whole checks, with exception/
│   ├── record/                               # VerdictRecord, the whole verdict bound to its code, with exception/
│   └── reuse/                                # VerdictReuse, the run and merge commit a reused verdict comes from, with exception/
├── explanation/answer/                       # ExplanationAnswer, the Markdown of EXPLAIN.md and IMPLEMENTATION.md
│   ├── __init__.py                           # Package marker, no code
│   ├── answer.py                             # ExplanationAnswer and its validators, each text stripped and non-empty
│   └── exception/                            # The exceptions of the answer
│       ├── __init__.py                       # Re-exports the exceptions of the answer
│       └── explanation_answer_exceptions.py  # SEInvalidExplanationAnswerException and its fields
└── row/                                      # RoadmapTicketRow, one row of the roadmap
    ├── __init__.py                           # Package marker, no code
    ├── row.py                                # RoadmapTicketRow, its ID_PATTERN and its validators
    └── exception/                            # The exceptions of the row
        ├── __init__.py                       # Re-exports the exceptions of the row
        └── roadmap_ticket_row_exceptions.py  # SEInvalidRoadmapTicketRowException and its fields
```

## 📖 Related documentation

- [Ticket specification, E-F5-01](../../../../../docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [Opening a ticket from the roadmap, UC-F5-01](../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md)
- [Verifying a ticket, UC-F5-05](../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)
- [The fixed commands of the done check, REQ-T06-03](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md)
- [The plan check asks about what a plan seems to miss, BR-F5-14](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md)
- [One question at a time, with its options and the recommended one first, BR-F11-04](../../../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)
- [Layer rule of the models, D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)
- [The rule that every README explains its folder, TKT-29](../../../../../docs/harness/rules/tkt-29.md)
- [`PlanTask` and the task graph models](../../engine/orchestrator/run/graph/)
- [Writing the runs of Claude Code goes through the tool's sandbox, REQ-T13-15](../../../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md)
- [The sandbox policy is layered per level, D61](../../../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)
- [The timings of an agent call, REQ-T06-07](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-07-timings-tokens-and-costs-of-each-run.md)
- [The approval record, E-F9-04](../../../../../docs/specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md)
- [Every approval records who gave it and when, BR-F9-03](../../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md)
- [Only the people named for an approval may give it, BR-F9-02](../../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)
- [The rule models, in `model/rule/`](../rule/), the sibling folder written the same way
