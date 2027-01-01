<p align="center">
  <h1 align="center">🧭 <code>model/orchestrator/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The models of the orchestrator</b>: a <b>worktree</b> of one worker, the <b>hand-off</b> of its patch, the
  <b>result</b> of integrating one wave and the <b>refusal</b> of a Git action reserved to a person, each a
  <b>Pydantic model</b> that <b>refuses</b> a bad field and says <b>which field</b> is wrong and <b>what it must be</b>.
</p>

> [!NOTE]
> **Status:** the models of the whole run exist: the plan task and its agent role (T5.01), the fixed command result
> (T5.01), the worktree, the hand-off, the integration result and the Git refusal (T5.03), the run journal (T5.04), the
> progress report (T5.05) and the credit check (T5.14). The code that uses them is in
> [`engine/orchestrator/`](../../../engine/orchestrator/README.md). The models of the agent run itself (request,
> result, output) are not here: they are in the adapters' models, `model/extension/adapter/ai/run/`. T5.24 adds
> `FixBlocker` and `FixRouting`, the blocking problems routed to the owners of their files, and `AgentEndCause`, the
> cause of an agent run that ends without its result, with their exceptions. T7.05 adds `AgentRoute`, the tool one agent
> kind is routed to, with its exceptions. E-F5-03 adds `JournalEvent` and `JournalEventKind` to the run journal, with
> `RunJournal.events`, and the watch of REQ-T06-29 adds `RunStatus` and `RunWatchState`, and `PullRequestLine` for the
> checks of a pull request, in the progress report. The temporary volume of `MachineReading` is specified by REQ-T06-08.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The orchestrator runs a ticket's tasks in waves. Each worker of a wave works in its own Git worktree, beside the main
checkout, and hands off an uncommitted patch that the integrator applies to the ticket's branch. This folder holds the
models of that work, one entity per folder, as the
[one class per entity](../../../../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)
rule asks. It imports only `hscaffold.model` and `hscaffold.core.exception`, and the orchestrator imports it.

| Folder | Entity | Holds |
| --- | --- | --- |
| [`run/agent/kind/`](run/agent/kind/enums.py) | `AgentKindEntry`, `AgentKindCatalog` and `AgentKindTable` (in [`run/agent/kind/table/`](run/agent/kind/table/table.py)), with `AgentToolSet` in [`run/agent/kind/enums.py`](run/agent/kind/enums.py) | The tier, the tools and the time limit of each agent kind, as the `agent-kinds` section of `app.yaml` gives them (REQ-T06-21). `AgentKindCatalog.kinds` holds an `AgentKindTable`, one entry per agent kind, and the section keeps its mapping shape, with their own exceptions |
| [`routing/route/`](routing/route/route.py) | `AgentRoute` | The tool one agent kind of a run is routed to: its kind and the name of its tool, with its own exceptions |
| [`run/graph/task/`](run/graph/task/task.py) | `PlanTask`, with `AgentRole` in [`run/graph/enums.py`](run/graph/enums.py) | One task of a plan's graph: its id, its agent, its dependencies, its files, its brief and how it is accepted. `AgentRole` is `code`, `tests` or `other` |
| [`run/command/result/`](run/command/result/result.py) | `FixedCommandResult`, with `FixedCommandStatus` in [`run/command/enums.py`](run/command/enums.py) | The evidence of one fixed command: its argument list, its exit code and its output. Its status is `done` for the code 0, else `failed` |
| [`run/journal/`](run/journal/README.md) | `RunJournal`, `JournalTask`, `JournalTaskState`, `JournalEvent`, `JournalEventKind` | The journal of a run, with the events of its launches, starts, stops and ends, its own README |
| [`run/progress/`](run/progress/README.md) | `ProgressReport`, `RunSnapshot`, `ProgressAgentLine`, `MachineReading`, `PullRequestLine`, `RunStatus` | The progress report, and the state the watch gives a run, its own README |
| [`notify/notification/`](notify/notification/notification.py) | `Notification`, with `NotifyEvent` in [`core/config`](../../core/config/orchestrator/notify/enums.py) | What the engine tells the person at one moment of a ticket or a run: its id, event, project, ticket, pull request, address, skill, hint, summary and time, with its own exceptions |
| [`notify/ledger/`](notify/ledger/ledger.py) | `NotifyLedger` | The notifications already dealt with, the content of `.git/hscaffold/notify/sent.json`: the ids sent, the ids dropped and the notifications to try once more, with its own exceptions |
| [`reach/`](reach/reach.py) | `TicketReach` | The way a person reaches a ticket from any conversation: its ID, the pull request's address, the command skill to call and a hint, with its own exceptions |
| [`limit/credit/`](limit/credit/README.md) | `CreditPolicy`, `CreditBudget`, `CreditShare`, `CreditGrant`, `CreditHold`, `CreditWait` | The credit check, its own README |
| [`limit/throttle/`](limit/throttle/README.md) | `ThrottleSlot`, `ThrottleWait`, `ThrottleState` | The throttle that caps the agents running on the machine, its own README |
| [`worktree/`](worktree/worktree.py) | `Worktree` | One worker's worktree: its ticket, its task, its absolute path, the commit it started from and the tree its patch is made against |
| [`worktree/refusal/`](worktree/refusal/refusal.py) | `GitRefusal`, `GitAction` | The event of an agent's Git action that the engine refused, with its task, the action and the moment, in UTC |
| [`worktree/handoff/`](worktree/handoff/handoff.py) | `Handoff`, `HandoffStatus` | The patch a worker hands off for its task, the tree it applies to, the files it changes, how the task ended and what blocks it |
| [`worktree/integration/result/`](worktree/integration/result/result.py) | `IntegrationResult` | What integrating the hand-offs of one wave did: the tasks applied, the refused and appended files, and any conflict that stopped the wave |

The enum `GitAction` is in [`worktree/refusal/enums.py`](worktree/refusal/enums.py), and `HandoffStatus` is in
[`worktree/handoff/enums.py`](worktree/handoff/enums.py). The models deliver the following specifications:

| Delivers | Specification |
| --- | --- |
| The tasks of a plan, with their agent, dependencies and files | [E-F5-02](../../../../../docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), [REQ-T06-01](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md), [BR-F5-02](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md) |
| A moment that needs the person is told once, through the sinks | [REQ-T06-25](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md) |
| A ticket is reached by its ID, its address and its skill from any conversation | [REQ-T05-14](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-14-a-conversation-per-ticket-in-the-desktop-apps.md) |
| A notification holds no comment, no code and no credential | [REQ-T08-08](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md), [REQ-T08-03](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) |
| A fixed command's evidence, its exit code deciding | [REQ-T06-03](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) |
| A worker's worktree, beside the main checkout, and its hand-off | [REQ-T06-04](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md) |
| The agents never take the Git actions reserved to a person | [REQ-T08-04](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) |
| The hand-off of a task, its patch and its status | [E-F5-04](../../../../../docs/specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md) |
| Workers hand off uncommitted patches from their own worktrees | [BR-F5-04](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md) |
| A file is owned by one task per wave | [BR-F5-03](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md) |
| Running a ticket in waves | [UC-F5-04](../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) |
| The tier, the tools and the time limit of each agent kind, and the routing of a kind to a tool | [REQ-T06-21](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md), [BR-F5-10](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md) |
| The layer rule of the models | [D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) |
| The keys of the files are kebab-case | [D38](../../../../../docs/specs/06-decisions/technical/d38-kebab-case-data-names.md) |

## 💼 Business logic

- **A task names what it owns and what it waits for.** A `PlanTask` id is `K` and at least two digits, its `files`
  are a non-empty list of distinct paths and its `depends_on` a list of distinct ids, so the graph can give a file to
  one task per wave ([BR-F5-03](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)).
- **An agent kind has a role.** `AgentRole` tells the graph which tasks write tests and which write code, so that tests
  come first ([BR-F5-02](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md)).
- **A fixed command is judged by its exit code alone.** `FixedCommandResult.status` is `done` when the code is 0 and
  `failed` otherwise. The argument list and the output are evidence, kept as given and never stripped.
- **Each worker works alone in its own worktree.** A `Worktree` names the ticket and the task, and its path is
  absolute, so that two workers never write in the same folder. Its start commit and its base tree are Git object ids,
  so the patch can be checked against the tree it was made for.
- **A worker hands off a patch, never a commit.** A `Handoff` holds the relative path of a patch file, ending in
  `.patch`, and the list of files that patch changes, without duplicates. The engine applies it; the worker does not
  commit, merge or push.
- **A blocked task says what blocks it.** A hand-off with the status `blocked` must name at least one file in
  `blocked_by`. Without it the integrator could not route the block to the task that owns the file
  ([BR-F5-04](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)).
- **A file belongs to one task per wave.** An `IntegrationResult` reports the files of a task that lie outside its
  ownership as `refused`, and the new paths added to a task's own files as `appended`. The owner of a conflicting path
  is in `conflict_owners`
  ([BR-F5-03](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md)).
- **A conflict stops the wave.** When a patch does not apply, the result names it in `conflict_task`, and lists the
  tasks not yet tried in `pending`. Owners and pending tasks are refused without a conflict task, so a result cannot
  claim a stop it does not have ([UC-F5-04](../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)).
- **Git actions reserved to a person are refused and recorded.** `GitAction` lists the actions that only a person may
  take: commit, merge, push, rebase, reset and stash. A `GitRefusal` records the refused action, its task and the
  moment, so the refusal can be read later ([REQ-T08-04](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

- **A notification says what happened and holds nothing more.** A `Notification` is frozen and takes no field
  beyond its own: an id of 16 lowercase hexadecimal characters, one `NotifyEvent`, the project, the optional
  ticket, pull request, address, skill and hint, a summary of at most 200 characters and an aware time. No
  comment text, code or secret has a field to go in ([REQ-T06-25](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md), [REQ-T08-08](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md)).
- **Each moment is sent once.** A `NotifyLedger` keeps the ids sent in `sent`, the ids dropped after their second
  failure in `dropped`, and the notifications to try once more in `retry`. It refuses an id held by two of them,
  and `knows()` says whether an id is already dealt with, so a round that still waits at the same gate sends
  nothing twice ([REQ-T06-25](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md)).
- **A ticket is reached from any conversation.** A `TicketReach` names the ticket and the command skill to call
  with its ID. Its address is optional and must be an http or https URL, and its hint is a command the person may
  use, such as `claude --from-pr <number>` for Claude Code. The desktop apps document no route to one conversation
  per ticket yet, so each moment names its ticket this way ([REQ-T05-14](../../../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-14-a-conversation-per-ticket-in-the-desktop-apps.md)).

## ⚙️ How it works

```mermaid
classDiagram
    class Worktree {
        +str ticket
        +str task
        +Path path
        +str start_commit
        +str base_tree
    }
    class Handoff {
        +str task
        +str base_tree
        +str patch
        +List~str~ files
        +HandoffStatus status
        +List~str~ blocked_by
        +List~str~ assumptions
    }
    class HandoffStatus {
        <<enumeration>>
    }
    class IntegrationResult {
        +List~str~ integrated
        +Dict refused
        +Dict appended
        +Optional~str~ conflict_task
        +Dict conflict_owners
        +List~str~ pending
        +stopped()
    }
    class GitRefusal {
        +str task
        +GitAction action
        +datetime at
    }
    class GitAction {
        <<enumeration>>
    }
    class AgentRoute {
        +AgentKind kind
        +str tool
    }
    class AgentKindTable {
        +List~AgentKindEntry~ kinds
    }
    AgentKindTable ..> AgentKindEntry : one entry per agent kind
    class RunJournal {
        +List~JournalEvent~ events
        +with_event(event) RunJournal
        +last_event(kinds) JournalEvent
    }
    class JournalEvent {
        +datetime time
        +JournalEventKind kind
        +str by
        +int pid
    }
    class JournalEventKind {
        <<enumeration>>
    }
    class RunStatus {
        +str ticket_id
        +RunWatchState state
        +is_over() bool
    }
    class RunWatchState {
        <<enumeration>>
    }
    class PlanTask {
        +str id
        +str title
        +str agent
        +List~str~ depends_on
        +List~str~ files
        +str brief
        +str done_when
        +List~str~ covers
        +str interface
    }
    class AgentRole {
        <<enumeration>>
    }
    class FixedCommandResult {
        +List~str~ argv
        +int exit_code
        +str output
        +status()
    }
    class FixedCommandStatus {
        <<enumeration>>
    }
    FixedCommandResult --> FixedCommandStatus
    AgentRoute ..> AgentKind : the kind it is routed for
    RunJournal "1" *-- "many" JournalEvent : events
    JournalEvent --> JournalEventKind : kind
    RunStatus --> RunWatchState : state
    Handoff --> HandoffStatus
    GitRefusal --> GitAction
    IntegrationResult ..> Handoff : integrates the hand-offs of one wave
    Worktree ..> Handoff : the patch is made against its base tree
```

`AgentRole` is not a field of `PlanTask`: the graph maps each agent kind of the project to a role, and reads it for the
`agent` of each task. The models of the journal, the progress report and the credit check have
[their own READMEs](#-structure).

Each model is a frozen Pydantic model with `extra="forbid"`, so an unknown key is refused. The keys are kebab-case,
`base-tree` for instance, as [D38](../../../../../docs/specs/06-decisions/technical/d38-kebab-case-data-names.md) asks.
The mechanism, in the order it runs:

1. **Each field is validated by its own validator.** A `@field_validator` named `validate_<field>`, with
   `mode="before"`, reads the raw value and raises its model's own exception. It does not rely on Pydantic's coercion.
2. **Identifiers and paths are checked by pattern.** `Worktree` and `GitRefusal` accept an identifier of letters,
   digits, dots, underscores and hyphens. `Worktree.path` must be absolute, and the Git object ids of `Worktree` and
   `Handoff` are lower-cased before they are checked against 40 or 64 hexadecimal digits.
3. **A hand-off's files and patch are relative.** `Handoff.patch` must end in `.patch`, and `Handoff.files` is a list
   of distinct relative paths, with no leading slash, no backslash and no `..` part.
4. **Cross-field rules run last.** `Handoff.validate_blockers` refuses a `blocked` hand-off with no `blocked_by`.
   `IntegrationResult.validate_conflict` refuses owners or pending tasks when there is no `conflict_task`.
5. **Times are in UTC.** `GitRefusal.validate_at` requires a timezone-aware datetime or an ISO 8601 string with a UTC
   offset, and converts it to UTC.
6. **A plan task is checked field by field.** `PlanTask.id` must match `^K\d{2,}$`. `title`, `agent`, `brief` and
   `done_when` are non-empty strings. `depends_on` is a list of distinct ids of that shape, and may be empty. `files` is
   a non-empty list of distinct non-empty strings. `covers` (default `[]`) is a list of distinct non-empty strings, and
   `interface` (default empty) any string, `None` giving the default. The keys are kebab-case, as `depends-on` and
   `done-when`.
7. **A fixed command result keeps its evidence as given.** `FixedCommandResult.argv` is a non-empty list of strings whose
   first item is not blank, `exit_code` an integer, never a bool, and `output` a string, `None` giving the empty string.
   Neither the argument list nor the output is stripped. `status` is a property, so a dump leaves it out.
8. **The stop of a wave is a property.** `IntegrationResult.stopped` is true when `conflict_task` is set.
9. **The models never log.** They raise, and the code that calls them logs the error at `ERROR` before it exits
   ([D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)). They import
   only `hscaffold.model` and `hscaffold.core.exception`.

Each family of exceptions derives from its model's base, which derives from `SEInvalidModelException` of
[`hscaffold.core.exception`](../../../core/exception/): `SEInvalidWorktreeException`, `SEInvalidHandoffException`,
`SEInvalidIntegrationResultException` and `SEInvalidGitRefusalException`. Each exception names the field it refuses, as
`SEHandoffInvalidStatus` or `SEGitRefusalInvalidAction` do.

**Fields at a glance.**

| Model | Field (key) | Type | Default | Rule |
| --- | --- | --- | --- | --- |
| `PlanTask` | `id` | `str` | required | `K` and at least two digits |
| `PlanTask` | `title`, `agent`, `brief`, `done_when` (`done-when`) | `str` | required | Stripped, non-empty |
| `PlanTask` | `depends_on` (`depends-on`) | `List[str]` | required | Distinct ids of the same shape, may be empty |
| `PlanTask` | `files` | `List[str]` | required | Non-empty, distinct, non-empty strings |
| `PlanTask` | `covers`, `interface` | `List[str]`, `str` | `[]`, empty | As in step 6 |
| `FixedCommandResult` | `argv`, `exit_code` (`exit-code`), `output` | `List[str]`, `int`, `str` | required, required, empty | As in step 7 |
| `Worktree` | `ticket`, `task` | `str` | required | Letters, digits, dots, underscores and hyphens, starting with a letter or a digit |
| `Worktree` | `path` | `Path` | required | Absolute |
| `Worktree` | `start_commit` (`start-commit`), `base_tree` (`base-tree`) | `str` | required | 40 or 64 hexadecimal digits, lower-cased |
| `Handoff` | `task` | `str` | required | An identifier of the same shape |
| `Handoff` | `base_tree` | `str` | required | 40 or 64 lowercase hexadecimal digits |
| `Handoff` | `patch` | `str` | required | A relative posix path ending in `.patch`: no leading slash, no backslash, no `..` part |
| `Handoff` | `files` | `List[str]` | required | Distinct relative posix paths |
| `Handoff` | `status` | `HandoffStatus` | required | `done`, `blocked` or `failed` |
| `Handoff` | `blocked_by` (`blocked-by`), `assumptions` | `List[str]` | `[]` | Non-empty strings, `None` becomes `[]`. A `blocked` hand-off needs at least one `blocked_by` |
| `IntegrationResult` | `integrated`, `pending` | `List[str]` | `[]` | Task identifiers |
| `IntegrationResult` | `refused`, `appended` | `Dict[str, List[str]]` | `{}` | A task to the relative posix paths concerned |
| `IntegrationResult` | `conflict_task` (`conflict-task`) | `Optional[str]` | `None` | A task identifier |
| `IntegrationResult` | `conflict_owners` (`conflict-owners`) | `Dict[str, str]` | `{}` | A path to its owning task. Owners or pending tasks need a `conflict_task` |
| `GitRefusal` | `task` | `str` | required | An identifier |
| `GitRefusal` | `action` | `GitAction` | required | `commit`, `merge`, `push`, `rebase`, `reset` or `stash` |
| `GitRefusal` | `at` | `datetime` | required | Timezone-aware, kept in UTC |
| `AgentRoute` | `kind` | `AgentKind` | required | An agent kind, or its string value |
| `AgentRoute` | `tool` | `str` | required | Stripped, non-empty |

### Lists of entries

Several fields that held a mapping now hold a list of entries, one per key, so that each model has one shape in memory
and the files keep theirs. The files are read and written as before, and a refusal names the same field:

- `StepShaping.tool_calls` and `AgentOutput.tool_calls` hold one entry per tool name, each with its count, in the order
  read. The journal line still writes `tool-calls` as a mapping of each tool name to its count, so the journal line is
  unchanged (K55, K15).
- `PackItem.fields`, `LayerChange.fields` and `ResolvedWorkflowPack.origins` hold a list of entries, one per field or
  origin name, where they used to hold a mapping (K57, K58). The written form is the mapping it was.

### The notification and its ledger

A moment that needs the person becomes a `Notification`. Before any sink is told, the run looks its id up in the
`NotifyLedger`, so each moment is sent once. The models build and check the values; the engine sends them, as [REQ-T06-25](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md) sets.

```mermaid
sequenceDiagram
    participant Run as Run or round
    participant Ledger as NotifyLedger
    participant Sink as Sink of orchestrator.notify
    Run->>Ledger: knows(id)?
    alt the id is new
        Run->>Sink: tell the Notification
        Sink-->>Run: sent, or failed
        Run->>Ledger: record it as sent, or keep it in retry
    else the id is known
        Run-->>Run: no second notification
    end
```

1. **The notification is built.** [`Notification`](notify/notification/notification.py) checks its id, its event,
   its project and its optional text fields, and its summary of at most 200 characters.
2. **The ledger is read.** [`NotifyLedger`](notify/ledger/ledger.py) says whether an id is in `sent`, `dropped` or
   `retry`, and refuses an id that is in two of them.
3. **The sinks are chosen.** `OrchestratorNotifyConfig.sinks_for` returns the sinks that list the event
   ([`core/config/orchestrator/notify/config.py`](../../core/config/orchestrator/notify/config.py)).
4. **The ticket is reached.** The [`TicketReach`](reach/reach.py) gives the way to the ticket that a progress
   report carries, so a person can reach it from any conversation.

### The exceptions

Each model has a base that derives from `SEInvalidModelException` and one subclass per refused field or rule. The credit, journal and progress exceptions are in their own READMEs.

[`routing/route/exception/agent_route_exceptions.py`](routing/route/exception/agent_route_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidAgentRouteException` | An invalid AgentRoute is provided. |
| `SEAgentRouteInvalidKind` | The rule is broken: Must be one of the agent kind values. |
| `SEAgentRouteInvalidTool` | The rule is broken: Must be a non-empty string. |

[`run/agent/kind/entry/exception/agent_kind_entry_exceptions.py`](run/agent/kind/entry/exception/agent_kind_entry_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidAgentKindEntryException` | An invalid AgentKindEntry is provided. |
| `SEAgentKindEntryInvalidTier` | The rule is broken: Must be one of the values of AgentTier. |
| `SEAgentKindEntryInvalidTimeout` | The rule is broken: Must be an integer of at least 1. |
| `SEAgentKindEntryInvalidTools` | The rule is broken: Must be one of the values of AgentToolSet. |

[`run/agent/kind/catalog/exception/agent_kind_catalog_exceptions.py`](run/agent/kind/catalog/exception/agent_kind_catalog_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidAgentKindCatalogException` | An invalid AgentKindCatalog is provided. |
| `SEAgentKindCatalogInvalidKinds` | The rule is broken: Must be a mapping from each agent kind to its entry. |
| `SEAgentKindCatalogMissingKind` | The rule is broken: Must be one entry for each agent kind. |
| `SEAgentKindCatalogUnknownKind` | The rule is broken: Must be one of the agent kind values. |

[`run/command/result/exception/fixed_command_result_exceptions.py`](run/command/result/exception/fixed_command_result_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidFixedCommandResultException` | An invalid FixedCommandResult is provided. |
| `SEFixedCommandResultInvalidArgv` | The rule is broken: Must be a non-empty list of strings whose first item is not blank. |
| `SEFixedCommandResultInvalidExitCode` | The rule is broken: Must be an integer. |
| `SEFixedCommandResultInvalidOutput` | The rule is broken: Must be a string. |

[`run/graph/task/exception/plan_task_exceptions.py`](run/graph/task/exception/plan_task_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidPlanTaskException` | An invalid PlanTask is provided. |
| `SEPlanTaskInvalidAgent` | The rule is broken: Must be a non-empty string. |
| `SEPlanTaskInvalidBrief` | The rule is broken: Must be a non-empty string. |
| `SEPlanTaskInvalidCovers` | The rule is broken: Must be a list of distinct non-empty strings. |
| `SEPlanTaskInvalidDependsOn` | The rule is broken: Must be a list of distinct ids, as K01. |
| `SEPlanTaskInvalidDoneWhen` | The rule is broken: Must be a non-empty string. |
| `SEPlanTaskInvalidFiles` | The rule is broken: Must be a non-empty list of distinct non-empty strings. / Must be a non-empty list. |
| `SEPlanTaskInvalidId` | The rule is broken: Must be K and at least two digits, as K01. |
| `SEPlanTaskInvalidInterface` | The rule is broken: Must be a string. |
| `SEPlanTaskInvalidTitle` | The rule is broken: Must be a non-empty string. |

[`worktree/exception/worktree_exceptions.py`](worktree/exception/worktree_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidWorktreeException` | An invalid Worktree is provided. |
| `SEWorktreeInvalidBaseTree` | The rule is broken: Must be a Git object id of 40 or 64 hexadecimal characters. |
| `SEWorktreeInvalidPath` | The rule is broken: Must be an absolute path. |
| `SEWorktreeInvalidStartCommit` | The rule is broken: Must be a Git object id of 40 or 64 hexadecimal characters. |
| `SEWorktreeInvalidTask` | The rule is broken: Must be an identifier of letters, digits, dots, underscores and hyphens. |
| `SEWorktreeInvalidTicket` | The rule is broken: Must be an identifier of letters, digits, dots, underscores and hyphens. |

[`worktree/handoff/exception/handoff_exceptions.py`](worktree/handoff/exception/handoff_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidHandoffException` | An invalid Handoff is provided. |
| `SEHandoffBlockedWithoutBlockers` | A blocked hand-off lists no ``blocked_by``. |
| `SEHandoffInvalidAssumptions` | The rule is broken: Must be a list of non-empty strings. |
| `SEHandoffInvalidBaseTree` | The rule is broken: Must be 40 or 64 hexadecimal characters. |
| `SEHandoffInvalidBlockedBy` | The rule is broken: Must be a list of non-empty strings. |
| `SEHandoffInvalidFiles` | The rule is broken: Must be a list of distinct relative paths. |
| `SEHandoffInvalidPatch` | The rule is broken: Must be a relative path ending in .patch, as pending/K03.patch. |
| `SEHandoffInvalidStatus` | The rule is broken: Must be one of the `HandoffStatus` values. |
| `SEHandoffInvalidTask` | The rule is broken: Must be an identifier, as K03. |

[`worktree/integration/result/exception/integration_result_exceptions.py`](worktree/integration/result/exception/integration_result_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidIntegrationResultException` | An invalid IntegrationResult is provided. |
| `SEIntegrationResultConflictWithoutTask` | A conflict is described without a ``conflict_task``. |
| `SEIntegrationResultInvalidAppended` | The rule is broken: Must map task identifiers to lists of relative paths. |
| `SEIntegrationResultInvalidConflictOwners` | The rule is broken: Must map relative paths to task identifiers. |
| `SEIntegrationResultInvalidConflictTask` | The rule is broken: Must be a task identifier. |
| `SEIntegrationResultInvalidIntegrated` | The rule is broken: Must be a list of task identifiers. |
| `SEIntegrationResultInvalidPending` | The rule is broken: Must be a list of task identifiers. |
| `SEIntegrationResultInvalidRefused` | The rule is broken: Must map task identifiers to lists of relative paths. |

[`worktree/refusal/exception/git_refusal_exceptions.py`](worktree/refusal/exception/git_refusal_exceptions.py):

| Exception | Raised when |
| --- | --- |
| `SEInvalidGitRefusalException` | An invalid GitRefusal is provided. |
| `SEGitRefusalInvalidAction` | The rule is broken: Must be one of the `GitAction` values. |
| `SEGitRefusalInvalidAt` | The rule is broken: Must be a datetime or an ISO 8601 string with a UTC offset. |
| `SEGitRefusalInvalidTask` | The rule is broken: Must be an identifier of letters, digits, dots, underscores and hyphens. |

## 🕸️ Code graph

![Code graph of the orchestrator models](.graphify/graph.svg)

The graph shows one node per class and one edge per use. A node is a class, coloured by its community, which groups the
classes that use each other. A solid edge is a use found in the code. A dashed edge is an inferred use.

Among the nodes it shows are `SEInvalidHandoffException`, `Handoff`, `IntegrationResult` and
`SEInvalidIntegrationResultException`. The graph is redrawn by `python3 .claude/scripts/docs/readmes.py graph
--folder src/hscaffold/model/engine/orchestrator`.

## 📁 Structure

```text
orchestrator/
├── README.md                          # this page
├── __init__.py                        # Package marker, no code
├── limit/
│   ├── credit/                        # The credit models: budget, policy, share, grant, hold, wait (own README)
│   └── throttle/                      # The throttle models: slot, wait, state (own README)
├── routing/
│   └── route/                         # AgentRoute: the tool one agent kind is routed to, with exception/
├── fix/
│   ├── blocker/                       # FixBlocker: one blocking problem, with its file, line and text, with exception/
│   └── routing/                       # FixRouting: the blockers of one fix round per owner, with exception/
├── run/
│   ├── agent/
│   │   ├── enums.py                   # AgentEndCause: no-answer, out-of-context, turn-limit
│   │   └── kind/                      # AgentToolSet (enums.py), AgentKindEntry (entry/), AgentKindTable (table/) and AgentKindCatalog (catalog/), with their exception/ folders (REQ-T06-21)
│   ├── command/
│   │   ├── enums.py                   # FixedCommandStatus: done, failed
│   │   └── result/                    # FixedCommandResult and its exception
│   ├── graph/
│   │   ├── enums.py                   # AgentRole: code, other, tests
│   │   └── task/                      # PlanTask and its exception
│   ├── journal/                       # RunJournal, JournalTask, JournalTaskState, JournalEvent, JournalEventKind (own README)
│   └── progress/                      # ProgressReport, RunSnapshot, ProgressAgentLine, MachineReading, PullRequestLine, RunStatus (own README)
├── notify/
│   ├── ledger/                    # NotifyLedger: the ids sent, dropped and to retry, with exception/
│   └── notification/              # Notification: what the engine tells the person, with exception/
├── reach/                         # TicketReach: how a person reaches a ticket, with exception/
└── worktree/
    ├── worktree.py                    # The Worktree model
    ├── exception/                     # SEInvalidWorktreeException and its subclasses
    ├── handoff/                       # Handoff and HandoffStatus: a worker's patch, with enums.py and exception/
    ├── integration/result/            # IntegrationResult: what integrating one wave did, with exception/
    └── refusal/                       # GitRefusal and GitAction: a refused Git action, with enums.py and exception/
```

## 📖 Related documentation

- [Managed files](../managed/README.md), the sibling models of the managed files, which follow the same rules.
- [Models](../../README.md), the container of the model folders.
- [Roadmap](../../../../../docs/specs/00-vision/roadmap/README.md), where the tickets that use these models are planned.

<p align="center">
  <sub>Harness-Scaffold, the models of the orchestrator. Licensed under Apache-2.0.</sub>
</p>
