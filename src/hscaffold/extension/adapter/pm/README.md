<p align="center">
  <h1 align="center">🗂️ <code>pm/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  The project-management adapters of Harness-Scaffold: **one interface** for every project-management tool, so that the
  roadmap's tickets reach a board, an issue tracker or nothing at all, **the same way** for every tool, with the
  **engine never bound to one of them**.
</p>

> [!NOTE]
> **Status:** the interface ``ProjectToolAdapter``, its lookup by ``AdapterLookup`` and the ``none`` adapter are built, with
> their tests, by ticket `T4.08`. The GitHub Projects adapter is built by `T4.09`, Jira by `T4.10`, Linear by `T4.12`,
> Trello by `T4.13`, Notion by `T4.14` and Shortcut by `T4.15`. The GitLab adapter is built by `T4.11`, with its tests.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🔌 Adding a tool](#-adding-a-tool)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The engine keeps the roadmap in files, and a project-management tool is an optional mirror of it: a board that shows the
tickets, their states and their assignees. This folder holds the **adapters** that talk to those tools. Each adapter is
a class that subclasses ``ProjectToolAdapter`` and implements its 21 operations, so the engine calls the same methods
whatever the tool is.

The adapters are used by the commands of the engine, never by the people who run them. They sit in the adapter layer of
the [repository layout](../../../../../docs/specs/03-technical/repository-layout.md), import the engine's interfaces and
models, and never import another adapter. Their models are in [`model/pm/`](../../../model/extension/adapter/pm/README.md).

It delivers:

| Delivers | Specification |
| --- | --- |
| One interface for every project-management tool | [REQ-T04-01](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md) |
| No tool: the roadmap in files only | [REQ-T04-06](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md) |
| Assignees of the board items | [REQ-T04-07](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) |
| The adapters are found through the registry | [REQ-T01-05](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md) |
| The adapter interface | [I-T04-01](../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md) |
| GitHub Projects, one project with an issue for each roadmap item | [REQ-T04-02](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md) |
| The registry of packs and adapters | [I-T01-03](../../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) |
| The Notion adapter, one database | [REQ-T04-10](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md) |
| Jira | [REQ-T04-03](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-03-jira.md) |
| GitLab issues and boards, built by `T4.11` | [REQ-T04-04](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md) |
| Columns mapped in `harness.yaml` | [REQ-T04-05](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md) |
| Linear, one team | [REQ-T04-08](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md) |
| Trello, one board | [REQ-T04-09](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-09-trello.md) |
| Shortcut, one team | [REQ-T04-11](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md) |

It applies [D6](../../../../../docs/specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md) (the
project-management tools of the first release) and [D44](../../../../../docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
(a verified assignee before a ticket is planned or run).

## 💼 Business logic

- **A team chooses its tool in one line of `harness.yaml`.** ``project-management.tool`` names the adapter, and the engine
  changes nothing else ([REQ-T04-01](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md)).
- **A team that keeps no tool still gets a working roadmap.** The ``none`` adapter lets every command run, and says once
  per run that no board is kept ([REQ-T04-06](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md)).
- **What a tool cannot do is said, not hidden.** An operation the tool lacks returns a ``Degradation`` that names the
  operation, the reason and what a person does instead, so that a missing feature never fails a ticket silently.
- **A claim is never lost to a tool gap.** An item already held by another account is refused by name, and a tool
  without assignees never refuses a claim ([REQ-T04-07](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)).
- **A failure is a clear error, not a guess.** A refused credential, an unreachable tool, a rate limit or a missing column
  raise a named error of the ``SEProjectToolError`` family, which tells the person the tool, the operation, the cause and
  what to do.

## ⚙️ How it works

```mermaid
sequenceDiagram
    participant Caller as Engine command
    participant Adapter as ProjectToolAdapter subclass
    participant Client as ProjectToolClient subclass
    participant Exchange as HttpExchange
    Caller->>Adapter: describe() and board_url(), synchronous
    Adapter-->>Caller: ToolDescription or address
    Caller->>Adapter: await an operation, such as create_item()
    Adapter->>Client: await the request method of the tool
    Client->>Client: await _send_async(), guarded by AdapterCallGuard
    Client->>Exchange: await one HttpExchange per attempt
    Exchange-->>Client: status, headers and body
    Note over Client,Exchange: a rate limit waits with asyncio.sleep, then sends again
    Client-->>Adapter: parsed answer
    Adapter-->>Caller: model or Degradation, or SEProjectToolError raised
```

The steps, in the order they run:

1. **Look up.** [`AdapterLookup.project_tool`](../lookup/lookup.py) reads ``project-management.tool`` from the configuration and
   asks the registry for the class of that name. The caller names no tool: a new adapter is found without a change to
   the command.
2. **Check the contract.** The registry refuses a class whose ``INTERFACE_VERSION`` is not ``2``, the only version the engine speaks (D65), or that
   lacks one of the 21 operations listed in ``ProjectToolAdapter.CONTRACT`` (see the [registry](../../registry/README.md)).
3. **Build.** The class is built with the project-management configuration and the column mapping of the ticket states.
4. **Describe.** [`ProjectToolAdapter.describe`](tool.py) returns a ``ToolDescription``: the adapter's ID, its
   interface version and its capabilities sorted by value (``PmCapability``).
5. **Operate.** The caller awaits each of the 19 operations that call the tool, while ``describe`` and ``board_url`` stay synchronous (version 2 of I-T04-01). Each returns its model or a ``Degradation``, and raises an ``SEProjectToolError``
   when the tool fails:
   - ``check_access``, ``ensure_project``, ``columns``, ``check_columns``, ``board_url`` read the board;
   - ``create_item``, ``update_item``, ``read_item``, ``list_items``, ``move_item``, ``close_item`` and ``link`` work on
     the items;
   - ``ensure_milestone``, ``close_milestone``, ``ensure_labels`` and ``remove_label`` manage the milestones and labels;
   - ``assign``, ``unassign`` and ``find_account`` manage the assignees;
   - ``file_issue`` files an issue once per fingerprint.
6. **Degrade.** [`ProjectToolAdapter._degrade`](tool.py) logs a warning and returns a ``Degradation`` (adapter,
   operation, reason, instead) when the tool cannot do an operation. The caller carries on with the instead.
7. **Fail.** [`ProjectToolAdapter._error`](tool.py) logs an error and builds the ``SEProjectToolError`` of the
   right family, for ``raise self._error(...)``. The family is in [`model/pm/exception/`](../../../model/extension/adapter/pm/exception/project_tool_errors.py):
   ``SEProjectToolClaimedError``, ``SEProjectToolColumnError``, ``SEProjectToolRateLimitedError``,
   ``SEProjectToolRefusedError``, ``SEProjectToolTransitionError``, ``SEProjectToolUnauthorizedError`` and
   ``SEProjectToolUnreachableError``, all under the base ``SEProjectToolError``.

### The degradation against an error

| Situation | Returned or raised | Example |
| --- | --- | --- |
| The tool has no such feature | A ``Degradation``, and the caller goes on | The tool has no milestones: ``ensure_milestone`` degrades |
| The tool refuses or fails | An ``SEProjectToolError``, and the caller stops | The credentials are refused: ``SEProjectToolUnauthorizedError`` |
| Another account holds the item | ``SEProjectToolClaimedError``, naming the holder | ``assign`` on an item already claimed |

### The 21 operations of the interface

`ProjectToolAdapter` implements `describe` itself and leaves the other 20 abstract. In version 2 the 19 that call the tool are coroutines, which the caller awaits, and ``describe`` and ``board_url`` stay synchronous. A model name below is in
[`model/extension/adapter/pm/`](../../../model/extension/adapter/pm/README.md).

| Operation | Takes | Gives | What the engine asks of it |
| --- | --- | --- | --- |
| `describe` | nothing | `ToolDescription` | The adapter ID, interface version `2` and its capabilities, sorted by value |
| `check_access` | nothing | `AccessCheck` or `Degradation` | The account behind the credential, the permissions it holds and those the adapter needs |
| `ensure_project` | nothing | `ProjectBoard` or `Degradation` | Find the board, or create it where the tool lets the adapter |
| `columns` | nothing | `List[str]` or `Degradation` | The board's columns, in order |
| `check_columns` | a `ColumnMapping` | `List[TicketState]` | The ticket states whose mapped column the board lacks |
| `create_item` | kind, roadmap ID, title, body, labels, milestone | `BoardItem` or `Degradation` | Create one item once per roadmap ID |
| `update_item` | tool id, title, body, labels | `BoardItem` or `Degradation` | Rewrite an item |
| `read_item` | tool id | `BoardItem` or `Degradation` | Read one item |
| `list_items` | nothing | `List[BoardItem]` | Every roadmap item of the board |
| `link` | `LinkKind`, from id, to id | `ItemLink` or `Degradation` | Link a child to its parent, or an item to its blocker, and say whether the link is exact |
| `move_item` | tool id, `TicketState` | `BoardItem` or `Degradation` | Put the item in the column of the state |
| `close_item` | tool id | `BoardItem` or `Degradation` | Close the item |
| `ensure_milestone` | name | `Degradation` or `None` | Create the milestone, or its nearest equivalent |
| `close_milestone` | name | `Degradation` or `None` | Close it |
| `ensure_labels` | labels | `Degradation` or `None` | Create the labels that are missing |
| `assign` | tool id, `ToolAccount` | `BoardItem` or `Degradation` | Take the item, refusing one that another account holds |
| `unassign` | tool id | `Degradation` or `None` | Release the item |
| `find_account` | handle | `ToolAccount` or `None` | Resolve a handle to an account of the tool |
| `remove_label` | tool id, label | `Degradation` or `None` | Remove one label |
| `file_issue` | title, body, labels, fingerprint, `FiledIssueKind` | `FiledIssue` or `Degradation` | File an issue once per fingerprint |
| `board_url` | nothing | `str` or `None` | The board's address |

The base class also gives its adapters two protected helpers, `_degrade` and `_error`, described in steps 6 and 7 above.

`assignee` is not one of the 21 operations, so it is not in the table above. It is a concrete coroutine that every adapter
gets from `read_item`: it returns the `ToolAccount` that holds the item, `None` when the item is free, or the
`Degradation` of the read. Each adapter that has assignees reads the holder in its own `assignee/` folder, through the
shared `ItemAssignee` base of [`assignee.py`](assignee.py). That base holds the one check every adapter repeats: a free
item may be taken, an item the same account holds already is kept, and an item another account holds raises
`SEProjectToolClaimedError`, which names the holder by display name and ID. So `assign` refuses a second holder and
names them, while `update_item`, `move_item`, `close_item` and `link` never clear an assignee.

### The comments of an item

`comment` and `comments` are two optional coroutines, outside the 21. They are concrete in
[`tool.py`](tool.py): the base class degrades both, under the operation names `comment` and `comments`, so an adapter
without comments still works. An adapter that has them overrides the two methods. The start rule uses them to publish
the areas and plan files of a ticket on its item, and to read the other people's records
([UC-F9-04](../../../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md),
[BR-F9-04](../../../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md)).
The rule's own behaviour when a degradation comes back is in [the interface page](../../../../../docs/technical/interfaces/pm-tool.md#comments).

### The adapters of this folder

| Adapter | ID (`project-management.tool`) | Folder | State | Capabilities | Credential variable |
| --- | --- | --- | --- | --- | --- |
| No tool | `none` | [`none/`](none/README.md) | Built by `T4.08`: every call is a no-op that says so | none | none |
| GitHub Projects | `github-projects` | [`github/`](github/README.md) | Built by `T4.09`: Projects (v2) over GraphQL, one issue per item | assignees, labels, milestones, parent links, transitions | `HSCAFFOLD_GITHUB_TOKEN` |
| Jira | `jira` | [`jira/`](jira/README.md) | Built by `T4.10`: Jira Cloud REST v3 | assignees, blocked-by links, labels, milestones (versions), parent links, transitions | `HSCAFFOLD_JIRA_TOKEN`, as `<email>:<api-token>` |
| GitLab | `gitlab` | [`gitlab/`](gitlab/README.md) | Built by `T4.11`: REST v4, one project and its board | assignees, blocked-by links, labels, milestones, parent links, transitions | `HSCAFFOLD_GITLAB_TOKEN` |
| Linear | `linear` | [`linear/`](linear/README.md) | Built by `T4.12`: one team, GraphQL | assignees, blocked-by links, labels, parent links | `HSCAFFOLD_LINEAR_TOKEN` |
| Trello | `trello` | [`trello/`](trello/README.md) | Built by `T4.13`: one board, links kept in the card text | assignees, labels, transitions | `HSCAFFOLD_TRELLO_KEY_TOKEN` and `HSCAFFOLD_TRELLO_TOKEN` |
| Notion | `notion` | [`notion/`](notion/README.md) | Built by `T4.14`: one database | assignees, blocked-by links, labels, parent links, transitions | `HSCAFFOLD_NOTION_TOKEN` |
| Shortcut | `shortcut` | [`shortcut/`](shortcut/README.md) | Built by `T4.15`: one team, REST v3 | assignees, blocked-by links, labels, parent links, transitions | `HSCAFFOLD_SHORTCUT_TOKEN` |

Each adapter's page gives its operations one by one, with the real endpoint, what it returns and what it refuses. Three
things hold for every adapter that talks to a tool, because they sit in the shared [HTTP client](../http/client.py): a
request times out after 30 seconds, only `http` and `https` addresses are opened, and a rate limit is retried a few times
before `SEProjectToolRateLimitedError`. The number of retries and the wait are each adapter's own and are in its page.
A token is never written in `harness.yaml`, a log line or an error.

The first-release tools are the ones of [D6](../../../../../docs/specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md).

## 🕸️ Code graph

![graphify graph of pm](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its labelled nodes include the adapters of the tools and their interface,
``ProjectToolAdapter``.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/pm
```

## 📁 Structure

```text
pm/
├── __init__.py  # The package of the adapters
├── tool.py      # ProjectToolAdapter: the interface of the 21 operations, the assignee read and the shared logic
├── assignee.py  # ItemAssignee: the holder check every adapter shares (one holder, named when refused)
├── github/      # GitHub Projects adapter (T4.09), entry point github-projects
├── gitlab/      # GitLab adapter (T4.11), entry point gitlab
├── jira/        # Jira adapter (T4.10), entry point jira
├── linear/      # Linear adapter (T4.12), entry point linear
├── none/        # The "no tool" adapter, entry point none
├── notion/      # The Notion adapter (T4.14), entry point notion
├── shortcut/    # Shortcut adapter (T4.15), entry point shortcut
└── trello/      # Trello adapter (T4.13), entry point trello
```

## 🔌 Adding a tool

A tool joins in two steps, and the same two steps serve a first-party adapter and a third-party one:

1. **Declare an entry point** in the `pyproject.toml` of the package, in the group ``hscaffold.pm_tools``, as the
   ``none`` adapter does:

   ```toml
   [project.entry-points."hscaffold.pm_tools"]
   none = "hscaffold.extension.adapter.pm.none.none:NoToolAdapter"
   ```

2. **Pass the contract suite.** The class subclasses ``ProjectToolAdapter``, sets ``ID``, ``DISPLAY_NAME`` and
   ``CAPABILITIES``, and the suite of [`tests/contract/pm/`](../../../../../tests/contract/pm/) runs
   every operation against it. A class that misses an operation, or that breaks the contract, is refused whole.

The engine reads no list of tools: the registry finds the entry points ([REQ-T01-05](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).

## ✅ Testing

```bash
uv run pytest tests/contract/pm -n 2
```

## 📖 Related documentation

- [I-T04-01](../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): the adapter interface.
- [REQ-T04-01](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md), [REQ-T04-06](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md) and [REQ-T04-07](../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md): the requirements.
- [REQ-T01-05](../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md) and [I-T01-03](../../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md): the registry.
- [D6](../../../../../docs/specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md) and [D44](../../../../../docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md): the decisions.
- [Repository layout](../../../../../docs/specs/03-technical/repository-layout.md) and [platforms](../../../../../docs/specs/05-non-functional/platforms.md).

<p align="center"><sub>Part of <a href="../../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
