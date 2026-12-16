<p align="center">
  <h1 align="center">🗂️ <code>pm/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence AGPL-3.0" src="https://img.shields.io/badge/licence-AGPL--3.0-663399">
</p>

<p align="center">
  The project-management adapters of Harness-Scaffold: **one interface** for every project-management tool, so that the
  roadmap's tickets reach a board, an issue tracker or nothing at all, **the same way** for every tool, with the
  **engine never bound to one of them**.
</p>

> [!NOTE]
> **Status:** the interface ``ProjectToolAdapter``, the lookup ``PmToolLookup`` and the ``none`` adapter are built, with
> their tests, by ticket `T4.08`. The Jira adapter is built by `T4.10` and the GitHub Projects adapter by `T4.09`. The
> first-release adapter for GitLab comes next, with `T4.11`.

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
the [repository layout](../../../../docs/specs/03-technical/repository-layout.md), import the engine's interfaces and
models, and never import another adapter. Their models are in [`model/pm/`](../../model/pm/README.md).

It delivers:

| Delivers | Specification |
| --- | --- |
| One interface for every project-management tool | [REQ-T04-01](../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md) |
| No tool: the roadmap in files only | [REQ-T04-06](../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md) |
| Assignees of the board items | [REQ-T04-07](../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) |
| The adapters are found through the registry | [REQ-T01-05](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md) |
| The adapter interface | [I-T04-01](../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md) |
| GitHub Projects, one project with an issue for each roadmap item | [REQ-T04-02](../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md) |
| The registry of packs and adapters | [I-T01-03](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) |
| The Notion adapter, one database | [REQ-T04-10](../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md) |

It applies [D6](../../../../docs/specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md) (the
project-management tools of the first release) and [D44](../../../../docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
(a verified assignee before a ticket is planned or run).

## 💼 Business logic

- **A team chooses its tool in one line of `harness.yaml`.** ``project-management.tool`` names the adapter, and the engine
  changes nothing else ([REQ-T04-01](../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md)).
- **A team that keeps no tool still gets a working roadmap.** The ``none`` adapter lets every command run, and says once
  per run that no board is kept ([REQ-T04-06](../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md)).
- **What a tool cannot do is said, not hidden.** An operation the tool lacks returns a ``Degradation`` that names the
  operation, the reason and what a person does instead, so that a missing feature never fails a ticket silently.
- **A claim is never lost to a tool gap.** An item already held by another account is refused by name, and a tool
  without assignees never refuses a claim ([REQ-T04-07](../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)).
- **A failure is a clear error, not a guess.** A refused credential, an unreachable tool, a rate limit or a missing column
  raise a named error of the ``SEProjectToolError`` family, which tells the person the tool, the operation, the cause and
  what to do.

## ⚙️ How it works

```mermaid
flowchart LR
    Command[Engine command] --> Lookup[PmToolLookup]
    Lookup --> Registry[Registry of hscaffold.pm_tools]
    Registry --> Adapter[ProjectToolAdapter subclass]
    Adapter --> Result{Result}
    Result --> Model[BoardItem, ProjectBoard, ...]
    Result --> Degradation[Degradation]
    Adapter --> Error[SEProjectToolError family]
```

The steps, in the order they run:

1. **Look up.** [`PmToolLookup.adapter`](tool_lookup.py) reads ``project-management.tool`` from the configuration and
   asks the registry for the class of that name. The caller names no tool: a new adapter is found without a change to
   the command.
2. **Check the contract.** The registry refuses a class whose ``INTERFACE_VERSION`` the engine does not speak, or that
   lacks one of the 21 operations listed in ``ProjectToolAdapter.CONTRACT`` (see the [registry](../../registry/README.md)).
3. **Build.** The class is built with the project-management configuration and the column mapping of the ticket states.
4. **Describe.** [`ProjectToolAdapter.describe`](project_tool.py) returns a ``ToolDescription``: the adapter's ID, its
   interface version and its capabilities sorted by value (``PmCapability``).
5. **Operate.** Each of the 21 operations returns its model or a ``Degradation``, and raises an ``SEProjectToolError``
   when the tool fails:
   - ``check_access``, ``ensure_project``, ``columns``, ``check_columns``, ``board_url`` read the board;
   - ``create_item``, ``update_item``, ``read_item``, ``list_items``, ``move_item``, ``close_item`` and ``link`` work on
     the items;
   - ``ensure_milestone``, ``close_milestone``, ``ensure_labels`` and ``remove_label`` manage the milestones and labels;
   - ``assign``, ``unassign`` and ``find_account`` manage the assignees;
   - ``file_issue`` files an issue once per fingerprint.
6. **Degrade.** [`ProjectToolAdapter._degrade`](project_tool.py) logs a warning and returns a ``Degradation`` (adapter,
   operation, reason, instead) when the tool cannot do an operation. The caller carries on with the instead.
7. **Fail.** [`ProjectToolAdapter._error`](project_tool.py) logs an error and builds the ``SEProjectToolError`` of the
   right family, for ``raise self._error(...)``. The family is in [`model/pm/exception/`](../../model/pm/exception/project_tool_errors.py):
   ``SEProjectToolClaimedError``, ``SEProjectToolColumnError``, ``SEProjectToolRateLimitedError``,
   ``SEProjectToolRefusedError``, ``SEProjectToolTransitionError``, ``SEProjectToolUnauthorizedError`` and
   ``SEProjectToolUnreachableError``, all under the base ``SEProjectToolError``.

### The degradation against an error

| Situation | Returned or raised | Example |
| --- | --- | --- |
| The tool has no such feature | A ``Degradation``, and the caller goes on | The tool has no milestones: ``ensure_milestone`` degrades |
| The tool refuses or fails | An ``SEProjectToolError``, and the caller stops | The credentials are refused: ``SEProjectToolUnauthorizedError`` |
| Another account holds the item | ``SEProjectToolClaimedError``, naming the holder | ``assign`` on an item already claimed |

### The adapters of this folder

| Adapter | ID | Folder | State |
| --- | --- | --- | --- |
| No tool | `none` | [`none/`](none/README.md) | Built: every call is a no-op that says so |
| GitHub Projects | `github-projects` | [`github/project/`](github/project/README.md) | Built by `T4.09`: one project, tested on a recorded stand-in |
| Jira | `jira` | [`jira/`](jira/README.md) | Built by `T4.10`: Jira Cloud, tested on a recorded stand-in |
| GitLab | `gitlab` | [`gitlab/`](gitlab/README.md) | Comes with `T4.11` |
| Notion | `notion` | [`notion/`](notion/README.md) | Built by `T4.14`: one database, read and written through its API |

The three first-release tools are the ones of [D6](../../../../docs/specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md).

## 🕸️ Code graph

![graphify graph of pm](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are ``NotionAdapter`` (46
edges), ``ProjectToolAdapter`` (31 edges), ``NotionPage`` (26 edges) and ``NoToolAdapter`` (25 edges); the [graph report](.graphify/GRAPH_REPORT.md) lists
its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/adapter/pm
```

## 📁 Structure

```text
pm/
├── __init__.py                 # The package of the adapters
├── project_tool.py             # ProjectToolAdapter: the interface of the 21 operations and the shared logic
├── tool_lookup.py              # PmToolLookup: the adapter of project-management.tool, found in the registry
├── none/                       # The "no tool" adapter, entry point none
├── notion/                     # The Notion adapter, entry point notion
├── github/
│   └── project/                # GitHub Projects adapter (T4.09)
├── jira/                       # Jira adapter (T4.10), its README in jira/
└── gitlab/                     # GitLab adapter (T4.11)
```

## 🔌 Adding a tool

A tool joins in two steps, and the same two steps serve a first-party adapter and a third-party one:

1. **Declare an entry point** in the `pyproject.toml` of the package, in the group ``hscaffold.pm_tools``, as the
   ``none`` adapter does:

   ```toml
   [project.entry-points."hscaffold.pm_tools"]
   none = "hscaffold.adapter.pm.none.no_tool:NoToolAdapter"
   ```

2. **Pass the contract suite.** The class subclasses ``ProjectToolAdapter``, sets ``ID``, ``DISPLAY_NAME`` and
   ``CAPABILITIES``, and the suite of [`tests/contract/pm/`](../../../../tests/contract/pm/) runs
   every operation against it. A class that misses an operation, or that breaks the contract, is refused whole.

The engine reads no list of tools: the registry finds the entry points ([REQ-T01-05](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).

## ✅ Testing

```bash
uv run pytest tests/contract/pm -n 2
```

## 📖 Related documentation

- [I-T04-01](../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): the adapter interface.
- [REQ-T04-01](../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md), [REQ-T04-06](../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md) and [REQ-T04-07](../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md): the requirements.
- [REQ-T01-05](../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md) and [I-T01-03](../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md): the registry.
- [D6](../../../../docs/specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md) and [D44](../../../../docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md): the decisions.
- [Repository layout](../../../../docs/specs/03-technical/repository-layout.md) and [platforms](../../../../docs/specs/05-non-functional/platforms.md).

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · AGPL-3.0</sub></p>
