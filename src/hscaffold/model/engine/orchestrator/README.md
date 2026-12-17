<p align="center">
  <h1 align="center">🧭 <code>model/orchestrator/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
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
> **Status:** T5.03 adds `Worktree`, `GitRefusal` and `GitAction`, `Handoff` and its enum `HandoffStatus`, and
> `IntegrationResult`, with their exceptions. The worktrees, the hand-offs
> and the integration are run by the orchestrator's code of the tickets that use these models, on the
> [roadmap](../../../../../docs/specs/00-vision/roadmap/README.md).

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
models that describe those objects, one entity per folder, as the
[one folder per entity](../../../../docs/specs/06-decisions/technical/d580-one-folder-per-entity.md) rule asks:

| Folder | Entity | Holds |
| --- | --- | --- |
| [`worktree/`](worktree/) | `Worktree` | One worker's worktree: its ticket, its task, its absolute path, the commit it started from and the tree its patch is made against |
| [`git/refusal/`](worktree/refusal/) | `GitRefusal`, `GitAction` | The event of an agent's Git action that the engine refused, with its task, the action and the moment, in UTC |
| [`handoff/`](worktree/handoff/) | `Handoff`, `HandoffStatus` | The patch a worker hands off for its task, the tree it applies to, the files it changes, how the task ended and what blocks it |
| [`integration/result/`](worktree/integration/result/) | `IntegrationResult` | What integrating the hand-offs of one wave did: the tasks applied, the refused and appended files, and any conflict that stopped the wave |

The enum `GitAction` is in [`git/refusal/enums.py`](worktree/refusal/enums.py), and `HandoffStatus` is in
[`handoff/enums.py`](worktree/handoff/enums.py). The models deliver the following specifications:

| Delivers | Specification |
| --- | --- |
| A worker's worktree, beside the main checkout, and its hand-off | [REQ-T06-04](../../../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-04-worktrees-and-hand-offs.md) |
| The agents never take the Git actions reserved to a person | [REQ-T08-04](../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) |
| The hand-off of a task, its patch and its status | [E-F5-04](../../../../../docs/specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md) |
| Workers hand off uncommitted patches from their own worktrees | [BR-F5-04](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md) |
| A file is owned by one task per wave | [BR-F5-03](../../../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md) |
| Running a ticket in waves | [UC-F5-04](../../../../../docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md) |
| The layer rule of the models | [D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) |
| The keys of the files are kebab-case | [D38](../../../../../docs/specs/06-decisions/technical/d38-kebab-case-data-names.md) |

## 💼 Business logic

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
    Handoff --> HandoffStatus
    GitRefusal --> GitAction
    IntegrationResult ..> Handoff : integrates the hand-offs of one wave
    Worktree ..> Handoff : the patch is made against its base tree
```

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
6. **The stop of a wave is a property.** `IntegrationResult.stopped` is true when `conflict_task` is set.
7. **The models never log.** They raise, and the code that calls them logs the error at `ERROR` before it exits
   ([D37](../../../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)). They import
   only `hscaffold.model` and `hscaffold.core.exception`.

Each family of exceptions derives from its model's base, which derives from `SEInvalidModelException` of
[`hscaffold.core.exception`](../../../core/exception/): `SEInvalidWorktreeException`, `SEInvalidHandoffException`,
`SEInvalidIntegrationResultException` and `SEInvalidGitRefusalException`. Each exception names the field it refuses, as
`SEHandoffInvalidStatus` or `SEGitRefusalInvalidAction` do.

## 🕸️ Code graph

![Code graph of the orchestrator models](.graphify/graph.svg)

The graph shows one node per class and one edge per use. A node is a class, coloured by its community, which groups the
classes that use each other. A solid edge is a use found in the code. A dashed edge is an inferred use.

The most connected nodes, from [`GRAPH_REPORT.md`](.graphify/GRAPH_REPORT.md), are `SEInvalidHandoffException`,
`Handoff` and `IntegrationResult`, each with eleven edges, then `SEInvalidIntegrationResultException`. The graph is
redrawn by `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/engine/orchestrator`.

## 📁 Structure

```text
orchestrator/
├── __init__.py                                       # Package marker, no code
└── worktree/                                         # Worktree: one worker's worktree
    ├── worktree.py                                   # The Worktree model
    ├── exception/
    │   └── worktree_exceptions.py                    # SEInvalidWorktreeException and its subclasses
    ├── handoff/                                      # Handoff and HandoffStatus: a worker's patch
    │   ├── enums.py                                  # HandoffStatus: blocked, done, failed
    │   ├── handoff.py                                # The Handoff model
    │   └── exception/
    │       └── handoff_exceptions.py                 # SEInvalidHandoffException and its subclasses
    ├── integration/
    │   └── result/                                   # IntegrationResult: what integrating one wave did
    │       ├── result.py                             # The IntegrationResult model
    │       └── exception/
    │           └── integration_result_exceptions.py  # SEInvalidIntegrationResultException and its subclasses
    └── refusal/                                      # GitRefusal and GitAction: a refused Git action
        ├── enums.py                                  # GitAction, the actions reserved to a person
        ├── refusal.py                                # The GitRefusal model
        └── exception/
            └── git_refusal_exceptions.py             # SEInvalidGitRefusalException and its subclasses
```

## 📖 Related documentation

- [Managed files](../managed/README.md), the sibling models of the managed files, which follow the same rules.
- [Models](../../README.md), the container of the model folders.
- [Roadmap](../../../../../docs/specs/00-vision/roadmap/README.md), where the tickets that use these models are planned.

<p align="center">
  <sub>Harness-Scaffold, the models of the orchestrator. Licensed under Apache-2.0.</sub>
</p>
