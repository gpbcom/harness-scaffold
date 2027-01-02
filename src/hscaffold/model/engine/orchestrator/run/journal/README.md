<p align="center">
  <h1 align="center">🗃️ <code>run/journal/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
</p>

<p align="center">
  <b>The run journal models</b> describe, in <b>validated Pydantic models</b>, the record of a ticket's run: the
  <b>state</b> of each task, its <b>UTC timestamps</b>, its <b>hand-off</b> and the <b>digests</b> of the plan it
  follows. They load and check the journal that the orchestrator writes to disk, and <b>refuse</b> anything that would
  make a resumed run wrong, with no logging and no file access.
</p>

> [!NOTE]
> **Status:** the four models (`JournalTaskState`, `JournalTask`, `RunJournal` and `TaskDigest`), their kebab-case keys
> and their exceptions exist. The journal also keeps the events of the run, `JournalEvent` and its kind
> `JournalEventKind`, in its `event/` folder, with `RunJournal.events` (E-F5-03). The one-off agent calls keep a second
> journal, one line per call, in its `call/` folder: `CallRecord`, with `CallStatus` and `CallUsage` (REQ-T06-22). The
> files that read, write and resume the journal are in [`orchestrator/journal/`](../../../../../engine/orchestrator/run/journal/).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder is the model layer of the run journal. It sits in [`model/`](../../../../README.md), so it imports only
`hscaffold.model` and `hscaffold.core.exception`, and never logs: the orchestrator's
[`journal/`](../../../../../engine/orchestrator/run/journal/) folder reads, writes and resumes the journal (D37). The journal is the
record of a run on disk, in `.git/hscaffold/<ID>/state.json`, that lets a stopped run carry on. Its layout is set in
[the repository layout](../../../../../../../docs/specs/03-technical/repository-layout.md).

| Delivers | Specification |
| --- | --- |
| The run journal, with each task's state, timings and hand-off | [E-F5-03](../../../../../../../docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md) |
| The journal and the resume of a stopped run | [REQ-T06-05](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md) |
| Resuming a stopped run from its journal | [UC-F5-11](../../../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md) |
| A hand-off, the patch a worker leaves for integration | [E-F5-04](../../../../../../../docs/specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md) |
| The one-off agent calls, one line of the journal of each call, with its cost | [REQ-T06-22](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md) |

## 💼 Business logic

The journal is what lets a person stop a run and carry on later without losing or repeating work. The models make
sure a journal on disk says only what a run can act on.

| Rule | Why it matters | Source |
| --- | --- | --- |
| A journal names one safe ticket and one plan digest | A ticket's journal sits in one folder of the repository, and a digest that is not a `sha256:` value cannot tie the run to a plan | [E-F5-03](../../../../../../../docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md) |
| Each task is listed once, in plan order | A resume must know each task's place in the waves, so two tasks of one id would be ambiguous | [REQ-T06-05](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md) |
| The launches, starts, stops and ends of a run are kept in order | A watch that follows a run needs to know when it was launched, stopped or ended, and a journal without events reads as before | [E-F5-03](../../../../../../../docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md) |
| A task with a hand-off names its patch | A handed-off or integrated task that lost its patch cannot be integrated, so the journal refuses it | [E-F5-04](../../../../../../../docs/specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md) |
| A running task has a start time, and no task ends before it starts | The timings a person reads in the progress report are true | [E-F5-03](../../../../../../../docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md) |
| Times are kept in UTC | A journal written on one machine reads the same on another | [E-F5-03](../../../../../../../docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md) |
| A task's definition is a digest of its material fields | A wording change keeps an integrated task, and a material change runs it again | [REQ-T06-30](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-30-only-a-material-change-of-an-approved-task-runs-it-again.md) |
| A call's record names its error by type only, and its status is done, failed or refused | A credential that a message might hold never reaches the journal, and a person reads the outcome of each call at a glance | [REQ-T06-22](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md) |
| A call that ends before it starts is refused, and tokens or a cost not known are written `not-known` | The cost a person sums is never negative, and an unknown figure is never mistaken for zero | [REQ-T06-22](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md) |

**Queues in the journal.** A `JournalEvent` names the `task` it is about and the `waited-s` that task waited, in seconds,
at least `WAITED_S_MIN` and left out when no wait is recorded. Two of its kinds carry a wait: `throttle-wait`, a task
waited for the throttle, and `slot-give-up`, a task gave up waiting for a slot. The queues of a run are measured this way
([REQ-T06-33](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md)).
Events written before these fields existed still load, each taking its default, as E-F5-03 and
[D47](../../../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) require.

## ⚙️ How it works

```mermaid
classDiagram
    class RunJournal {
        +str ticket
        +str plan_digest
        +List~str~ own_files
        +List~JournalTask~ tasks
        +List~JournalEvent~ events
        +task(task_id) JournalTask
        +with_task(task) RunJournal
        +with_event(event) RunJournal
        +last_event(kinds) JournalEvent
        +integrated_ids() List~str~
        +is_finished() bool
    }
    class JournalEvent {
        +datetime time
        +JournalEventKind kind
        +str by
        +str reason
        +int pid
    }
    class JournalEventKind {
        <<enumeration>>
        LAUNCH
        START
        STOP
        END
    }
    class JournalTask {
        +str id
        +str digest
        +JournalTaskState state
        +datetime started
        +datetime ended
        +str handoff
        +str tool
        +str definition
    }
    class TaskDigest {
        +str id
        +str digest
    }
    class JournalTaskState {
        <<enumeration>>
        PENDING
        RUNNING
        HANDED_OFF
        INTEGRATED
        FAILED
        BLOCKED
    }
    RunJournal "1" *-- "many" JournalTask : tasks
    RunJournal "1" *-- "many" JournalEvent : events
    JournalEvent --> JournalEventKind : kind
    RunJournal ..> TaskDigest : planned digests
    JournalTask --> JournalTaskState : state
```

**Keys.** Every model reads and writes its keys in kebab-case (D38): `plan-digest`, `own-files`, `started`, `handoff`,
`tool` and `definition`, and the event keys `time`, `kind`, `by`, `reason` and `pid`.
Each model forbids unknown keys, freezes its values and validates its defaults. The enum values are kebab-case too,
such as `handed-off`.

**Journal.** [`RunJournal`](journal.py) is the journal of a ticket:

1. `ticket` is a non-empty name with no slash, no backslash, and not `.` or `..`, stripped.
2. `plan_digest` is `sha256:` then 64 lowercase hexadecimal characters.
3. `own_files` is a non-empty list of unique, non-empty, stripped paths.
4. `tasks` is a non-empty list, and no two tasks share an id.
5. `events` (default `[]`) is a list of [`JournalEvent`](event/event.py) models, or mappings they accept, in the order
   they happened. `None` becomes `[]`. A journal with no event leaves the `events` key out of its file, so a journal
   written before events existed is written exactly as before (E-F5-03).

`task()` finds one task, `with_task()` returns a journal with one task replaced, `integrated_ids()` lists the
integrated tasks in plan order and `is_finished()` tells whether every task is integrated. `with_event()` returns a
journal with one event appended at the end, and `last_event(kinds)` returns the last event whose kind is one of
`kinds`, or `None`. The model never changes itself: each method returns a new journal.

**Task.** [`JournalTask`](task/task.py) is one task of the plan:

1. `id` is a non-empty, stripped string, and `digest` a `sha256:` value like the plan's.
2. `state` is a [`JournalTaskState`](enums.py) or its value, and `None` becomes `pending`.
3. `started` and `ended` must be timezone-aware. They are converted to UTC, so every time the journal holds is in UTC.
4. `handoff` is a non-empty, stripped path, or `None`.
5. `tool` is the kebab-case name of the AI coding tool the task last started on, such as `ai-tool`, stripped, or
   `None` when unknown. It is left out of the file when unknown. A task's [agent kind](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-16-agent-kinds-routed-to-several-ai-coding-tools.md)
   may be routed to several tools, and the tool of each start is recorded here, under [D47](../../../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
   when a choice of tool is in doubt.
6. The consistency check then makes the times and the hand-off agree with the state: `ended` is not earlier than
   `started`, a `running` task has a `started`, and a `handed-off` or `integrated` task has a `handoff`.

7. `definition` is optional. When it is given, it is `sha256:` then 64 lowercase hexadecimal characters, the digest of
   the task's material fields (`agent`, `files`, `interface`, `depends-on` and `done-when`, a missing one as null) and of
   the code its brief quotes, as the orchestrator's `JournalResumePlanner.definition` computes it. The title and the
   prose of a brief do not count. A journal written by an earlier engine has no `definition`, which reads as `None`.
   On an unchanged plan, `begin` returns such a journal as it is, and its integrated tasks are still skipped. They run
   again only when a changed plan is approved again and adopted, because a task with no `definition` counts as changed.
   It is left out of the file when unknown.

The provider, model, reasoning and turns of a step are not in this journal: they are recorded by the step's own
record, as [REQ-T06-18](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-18-each-step-records-its-provider-model-reasoning-and-turns.md)
sets, and that record belongs to T5.25.

**Event.** [`JournalEvent`](event/event.py) is one event of a run, such as its launch, a start, a stop or its end:

1. `time` is a timezone-aware time, converted to UTC, as an ISO 8601 string or a datetime.
2. `kind` is a [`JournalEventKind`](event/enums.py) or its value: `launch`, `start`, `stop` or `end`.
3. `by` is a non-empty, stripped name of who caused the event, `engine` by default, and `None` becomes `engine`.
4. `reason` is an optional non-empty, stripped text saying why the event happened.
5. `pid` is an optional process id of at least 1, never a bool. It is the process the event is about.

**Digest.** [`TaskDigest`](digest/digest.py) is the digest of one task of a plan, `id` and `digest`, in plan order. The
orchestrator's `JournalResumePlanner.task_digests` gives one per task, so the list of a plan is a list of models, never a
dictionary. Its `id` is a non-empty, stripped string, and its `digest` a `sha256:` value like the task's.

**Event kinds.** [`JournalEventKind`](event/enums.py) has four kinds, each a kebab-case value: `launch`, `start`,
`stop` and `end`.

**Enum.** [`JournalTaskState`](enums.py) has six states, each a kebab-case value: `pending` (not started), `running`,
`handed-off` (its patch waits to be integrated), `integrated`, `failed` and `blocked` (it needs something it cannot
get).

**Fields at a glance.**

| Model | Field (key) | Type | Default | Rule |
| --- | --- | --- | --- | --- |
| `RunJournal` | `ticket` | `str` | required | Stripped, non-empty, no `/` or `\`, not `.` or `..` |
| `RunJournal` | `plan_digest` (`plan-digest`) | `str` | required | `sha256:` and 64 lowercase hexadecimal characters |
| `RunJournal` | `own_files` (`own-files`) | `List[str]` | required | Non-empty, each entry stripped, non-empty and unique |
| `RunJournal` | `tasks` | `List[JournalTask]` | required | Non-empty, ids distinct |
| `RunJournal` | `events` | `List[JournalEvent]` | `[]` | A list of events, `None` becomes `[]`, left out of the file while empty |
| `JournalEvent` | `time` | `datetime` | required | Timezone-aware, kept in UTC |
| `JournalEvent` | `kind` | `JournalEventKind` | required | `launch`, `start`, `stop` or `end` |
| `JournalEvent` | `by` | `str` | `engine` | Stripped, non-empty, `None` becomes `engine` |
| `JournalEvent` | `reason` | `Optional[str]` | `None` | Stripped and non-empty when given |
| `JournalEvent` | `pid` | `Optional[int]` | `None` | An integer of at least 1, never a bool |
| `JournalTask` | `id` | `str` | required | Stripped, non-empty |
| `JournalTask` | `digest` | `str` | required | `sha256:` and 64 lowercase hexadecimal characters |
| `JournalTask` | `state` | `JournalTaskState` | `pending` | A state or its value, `None` becomes `pending` |
| `JournalTask` | `started` | `Optional[datetime]` | `None` | Timezone-aware, kept in UTC |
| `JournalTask` | `ended` | `Optional[datetime]` | `None` | Timezone-aware, kept in UTC, not before `started` |
| `JournalTask` | `handoff` | `Optional[str]` | `None` | Stripped and non-empty when given. Its shape as a POSIX path is not checked here |
| `JournalTask` | `tool` | `Optional[str]` | `None` | Kebab-case name of the tool the task last started on, stripped. Left out when unknown |
| `JournalTask` | `definition` | `Optional[str]` | `None` | `sha256:` and 64 lowercase hexadecimal characters when given. Left out when unknown, as in an earlier engine's journal |
| `JournalTask` | `shaping` | `Optional[StepShaping]` | `None` | A step shaping, or its kebab-case keys. Left out when unknown, as in a journal written before the key existed |
| `JournalTask` | `credit_wait` | `Optional[CreditWait]` | `None` | The credit wait of the task's agent, with its task, provider and reason, or its kebab-case keys (`credit-wait`). Left out when the agent waits for no credit |
| `TaskDigest` | `id` | `str` | required | Stripped, non-empty |
| `TaskDigest` | `digest` | `str` | required | `sha256:` and 64 lowercase hexadecimal characters |

**Refusals.** Each refusal derives from `SEInvalidModelException` through its model's base, names the field and the
value, and says what must hold. The task refusals are in
[`task/exception/journal_task_exceptions.py`](task/exception/journal_task_exceptions.py), and the journal's in
[`exception/run_journal_exceptions.py`](exception/run_journal_exceptions.py), and the event's in
[`event/exception/journal_event_exceptions.py`](event/exception/journal_event_exceptions.py).

| Exception | Raised when |
| --- | --- |
| `SEInvalidRunJournalException` | Base of the journal's refusals |
| `SERunJournalInvalidTicket` | `ticket` is no string, is empty, holds a slash or a backslash, or is `.` or `..` |
| `SERunJournalInvalidPlanDigest` | `plan_digest` is not a `sha256:` value of 64 lowercase hexadecimal characters |
| `SERunJournalInvalidOwnFiles` | `own_files` is no list, is empty, or holds a blank, non-string or repeated entry |
| `SERunJournalInvalidTasks` | `tasks` is no list or is empty |
| `SERunJournalDuplicateTask` | Two entries of `tasks` share one `id` |
| `SERunJournalUnknownTask` | `with_task` is given a task whose id is not in `tasks` |
| `SERunJournalInvalidEvents` | `events` is no list, or one of its items is no valid event |
| `SEInvalidJournalEventException` | Base of the event's refusals |
| `SEJournalEventInvalidBy` | `by` is no string or is empty |
| `SEJournalEventInvalidKind` | `kind` is neither a kind nor one of the four values |
| `SEJournalEventInvalidPid` | `pid` is given and is no integer of at least 1 |
| `SEJournalEventInvalidReason` | `reason` is given and is no string or is empty |
| `SEJournalEventInvalidTime` | `time` is not a timezone-aware ISO 8601 time |
| `SEInvalidJournalTaskException` | Base of the task's refusals |
| `SEJournalTaskInvalidId` | `id` is no string or is empty |
| `SEJournalTaskInvalidDigest` | `digest` is not a `sha256:` value of 64 lowercase hexadecimal characters |
| `SEJournalTaskInvalidState` | `state` is neither a state nor one of the six values |
| `SEJournalTaskInvalidStarted`, `SEJournalTaskInvalidEnded` | `started` or `ended` is not a timezone-aware ISO 8601 time |
| `SEJournalTaskInvalidHandoff` | `handoff` is given and is no string or is empty |
| `SEJournalTaskInvalidTool` | `tool` is given and is no string or is not a kebab-case name |
| `SEJournalTaskInvalidDefinition` | `definition` is given and is not a `sha256:` value of 64 lowercase hexadecimal characters |
| `SEJournalTaskInvalidCreditWait` | `credit_wait` is given and is neither a credit wait nor its keys |
| `SEJournalTaskEndedBeforeStarted` | `ended` is earlier than `started` |
| `SEJournalTaskMissingStarted` | The task is `running` and has no `started` |
| `SEJournalTaskMissingHandoff` | The task is `handed-off` or `integrated` and has no `handoff` |
| `SEInvalidTaskDigestException` | Base of the digest's refusals |
| `SETaskDigestInvalidId` | `id` is no string or is empty |
| `SETaskDigestInvalidDigest` | `digest` is not a `sha256:` value of 64 lowercase hexadecimal characters |

### The call record

The one-off agent calls are not tasks of a ticket's run, so their records do not share its `state.json`. Each call
writes one `CallRecord` line to its own journal, once it has ended, with the time it waited for the credit share and the
retries it took. The line is a record of what happened, not a point to resume from: a stopped ticket run still resumes
from its run journal, as
[REQ-T06-05](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-
resume.md) sets it, and no call is replayed from this journal.

```mermaid
flowchart LR
    A[One-off call ends] --> B[CallRecord]
    B --> C{Tokens and cost known?}
    C -- yes --> D[Numbers per model and USD]
    C -- no --> E["not-known"]
    D --> F[One line of JSON, kebab-case keys]
    E --> F
```

1. **The record is checked when it is built.** `CallRecord` ([`call/call.py`](call/call.py)) refuses a call that is
   not a uuid4 in hexadecimal, an agent kind or reasoning level outside its enum, a time that is not timezone-aware,
   and an end earlier than the start. Its `status` is a `CallStatus` ([`call/enums.py`](call/enums.py)): `done`,
   `failed` or `refused`.
2. **Errors are kept by type.** `error` holds the name of the exception type, such as `SEAgentNotDone`, never its
   message, because a message may quote a credential (REQ-T08-03). A value that matches no type name is refused, and
   the refused value is not quoted back.
3. **Unknown figures are written `not-known`.** `tokens` holds one `CountEntry` per model name, the count summed over
   the attempts, and `cost` is in US dollars. `CallUsage` ([`call/usage/usage.py`](call/usage/usage.py)) checks both: a
   name is refused when it is blank or repeated, a count is an integer of at least 0 and a cost a finite number. The
   model keeps the entries as a list, and the line still writes `tokens` as a mapping of each model name to its count,
   so the journal line is unchanged. A field that is not known is written as `not-known` on the line and read back as
   `None`, so a missing figure is never taken for zero.
4. **The line is written with kebab-case keys.** `CallRecord.line()` returns the JSON of the record on one line, with
   no line feed, so the journal reads one call per line.

The refusals of the record are in [`call/exception/`](call/exception/), each derived from
`SEInvalidCallRecordException`, and those of the usage are in [`call/usage/exception/`](call/usage/exception/).

**The shaping key.** A task may hold an optional `shaping` key (`shaping` in the file, the same name in Python), the record
of what shaped the agent of its last step ([REQ-T06-27](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md),
[E-F5-03](../../../../../../../docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md)). Its model is
[`StepShaping`](../shaping/shaping.py), built from the inputs of the packs, overrides and personal variants
([`ShapingInput`](../shaping/input/input.py), whose kind is one of the [`ShapingInputKind`](../shaping/enums.py) values:
`workflow-pack`, `agent-pack`, `catalogue`, `override` and `personal-variant`), and from the tool calls and the refusals
of the agent's output. Each input holds a name and a version for a pack, a POSIX path for a file, and a `sha256:` hash
that is `None` when unknown, never the content. Its refusals are in [`shaping/exception/`](../shaping/exception/step_shaping_exceptions.py)
and [`shaping/input/exception/`](../shaping/input/exception/shaping_input_exceptions.py), and the task refuses a
`shaping` that is no valid record with `SEJournalTaskInvalidShaping`.
A journal written before this key existed reads without it, and nothing is refused: its task's shaping is `not known`,
the value `ShapingInput.NOT_KNOWN` gives to a part that is not known, as D47 requires
([D47](../../../../../../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
**Telemetry form.** `StepShaping.telemetry()` returns the copy that telemetry may hold: every path is removed, and the
company source is left out. The content of a file was never in the record, so the copy holds names, versions, hashes,
tool counts and refusals only.
## 🕸️ Code graph

![graphify graph of run_journals](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Among the nodes it shows are `RunJournal` and
`JournalTask`.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/engine/orchestrator/run/journal
```

## 📁 Structure

```text
journal/
├── README.md                           # This page
├── __init__.py                         # The run journal models package
├── enums.py                            # JournalTaskState: the states of one task
├── journal.py                          # RunJournal: the ticket, its plan digest, its files, its tasks and its events
├── event/                              # One entity: one event of the run, with its kind
│   ├── __init__.py                     # Re-exports JournalEvent
│   ├── enums.py                        # JournalEventKind: launch, start, stop, end
│   ├── event.py                        # JournalEvent: when, what, by whom, why and which process
│   └── exception/
│       ├── __init__.py                 # Re-exports the event's exceptions, sorted in __all__
│       └── journal_event_exceptions.py # SEInvalidJournalEventException and its refusals
├── call/                               # One entity: one line of the journal of the one-off calls
│   ├── __init__.py                     # The models of the journal of the one-off calls
│   ├── call.py                         # CallRecord: one call, its kind, times, attempts, status, error, tokens and cost
│   ├── enums.py                        # CallStatus: done, failed or refused
│   ├── exception/
│   │   ├── __init__.py                 # Re-exports the call record's exceptions, sorted in __all__
│   │   └── call_record_exceptions.py   # SEInvalidCallRecordException and its refusals
│   └── usage/                          # One entity: the tokens and the cost of one call
│       ├── usage.py                    # CallUsage: the tokens per model and the cost, not-known when unknown
│       └── exception/
│           ├── __init__.py             # Re-exports the usage's exceptions, sorted in __all__
│           └── call_usage_exceptions.py # SECallUsageInvalidTokens and SECallUsageInvalidCost
├── digest/                             # One entity: the digest of one planned task
│   ├── __init__.py                     # Re-exports TaskDigest
│   ├── digest.py                       # TaskDigest: the id and the digest of one task, in plan order
│   └── exception/
│       ├── __init__.py                 # Re-exports the digest's exceptions, sorted in __all__
│       └── task_digest_exceptions.py   # SEInvalidTaskDigestException and its refusals
├── exception/
│   ├── __init__.py                     # Re-exports the journal's exceptions, sorted in __all__
│   └── run_journal_exceptions.py       # SEInvalidRunJournalException and its refusals
└── task/                               # One entity: one task of the journal
    ├── task.py                         # JournalTask: one task, its state, times and hand-off
    └── exception/
        ├── __init__.py                 # Re-exports the task's exceptions, sorted in __all__
        └── journal_task_exceptions.py  # SEInvalidJournalTaskException and its refusals
```

## 🚀 Usage

The models are imported from their package, and built from the kebab-case keys of the file:

```python
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal

journal = RunJournal.model_validate(
    {
        "ticket": "T5.04",
        "plan-digest": "sha256:" + "0" * 64,
        "own-files": ["src/hscaffold/README.md"],
        "tasks": [{"id": "K12", "digest": "sha256:" + "1" * 64, "state": JournalTaskState.PENDING.value}],
    }
)
journal.task("K12")
```

The orchestrator's [`JournalRecorder`](../../../../../engine/orchestrator/run/journal/journal.py) reads and writes the same
keys, so a file written by a run loads here unchanged.

## ✅ Testing

```bash
uv run pytest tests/model/engine/orchestrator/run/journal -n 2
```

The tests of this folder mirror its layout in `tests/model/engine/orchestrator/run/journal/`: each model has its own test class, with its
defaults, its valid construction, its refusals, its unknown keys and its round trip through the kebab-case keys.

## 📖 Related documentation

- [E-F5-03, the run journal](../../../../../../../docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md).
- [E-F5-04, a hand-off](../../../../../../../docs/specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md).
- [REQ-T06-05, the journal and the resume](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-05-journal-and-resume.md).
- [REQ-T06-22, the one-off agent calls, their throttle slot and their journal](../../../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md).
- [UC-F5-11, resume a stopped run](../../../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md).
- [BR-F5-01, nothing is built before a person approves the plan](../../../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md).
- [The orchestrator](../../../../../engine/orchestrator/README.md), which writes and resumes the journal.

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
