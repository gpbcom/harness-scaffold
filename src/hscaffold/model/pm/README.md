<p align="center">
  <h1 align="center">🧱 <code>pm/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence AGPL-3.0" src="https://img.shields.io/badge/licence-AGPL--3.0-663399">
</p>

<p align="center">
  The **models of the project-management adapters**: the **Pydantic models** that every adapter takes and returns, read and
  written in **kebab-case**, with their **enums** and their **error family**, so that a board item means the same thing
  whatever the tool.
</p>

> [!NOTE]
> **Status:** the enums, ``PmModel``, the nine models and the ``SEProjectToolError`` family are built, with their tests, by
> ticket `T4.08`. The adapters that use them come with `T4.09` to `T4.11`.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder holds the data that crosses the boundary between the engine and a project-management tool. The adapters of
[`adapter/pm/`](../../adapter/pm/README.md) read and write these models, and the commands of the engine only ever see
these models, never a tool's own response.

It sits in the model layer of the [repository layout](../../../../docs/specs/03-technical/repository-layout.md) (D37): it
imports only ``hscaffold.model`` and ``hscaffold.exception``, never logs, and raises its own errors. Every model is a
Pydantic model, never a dataclass (D37).

It delivers:

| Delivers | Specification |
| --- | --- |
| The board item, with its roadmap ID, kind, state and assignee | [E-F6-01](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) |
| The adapter interface that returns these models | [I-T04-01](../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md) |
| The assignees of the board items | [REQ-T04-07](../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) |

It applies [D38](../../../../docs/specs/06-decisions/technical/d38-kebab-case-data-names.md) (kebab-case data names), and
[D44](../../../../docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md) for the
account an item is assigned to.

## 💼 Business logic

- **A board item names its ticket.** A ``BoardItem`` carries the roadmap ID (for example `T4.08`), so that a ticket on a
  board is always the same ticket as in the files, whatever the tool ([E-F6-01](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)).
- **A ticket has one state, mapped to one column.** ``TicketState`` names the six states (backlog, ready, planned, running,
  in-review and done), and ``ColumnMapping`` says which column of the tool holds each of them.
- **An assignee is a verified account.** ``ToolAccount`` holds the tool's ID, the display name and the ``team.people``
  handle the account matches, so that a claim is checked against a person ([REQ-T04-07](../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)).
- **A gap is a degradation, with what to do instead.** ``Degradation`` names the adapter, the operation, the reason and what
  a person does instead.
- **A link says when it is only close.** ``ItemLink`` records the link asked for and the tool's own name of the link it made,
  with ``exact`` false when the tool has only the closest equivalent.

## ⚙️ How it works

```mermaid
classDiagram
    class PmModel {
        +extra forbid
        +frozen
        +kebab-case keys
    }
    PmModel <|-- BoardItem
    PmModel <|-- ColumnMapping
    PmModel <|-- ToolAccount
    PmModel <|-- ProjectBoard
    PmModel <|-- ItemLink
    PmModel <|-- FiledIssue
    PmModel <|-- Degradation
    PmModel <|-- ToolDescription
    PmModel <|-- AccessCheck
    BoardItem --> BoardItemKind
    BoardItem --> TicketState
    BoardItem --> ToolAccount
    ItemLink --> LinkKind
    FiledIssue --> FiledIssueKind
    ToolDescription --> PmCapability
    ColumnMapping --> TicketState
    AccessCheck --> ToolAccount
```

The mechanism, in the order it runs:

1. **Base.** [`PmModel`](model.py) forbids unknown keys, freezes every model, and gives each field a kebab-case alias
   (``roadmap_id`` is read and written as ``roadmap-id``, D38). It reads by field name or by alias.
2. **Enums.** [`enums.py`](enums.py) holds the five ``StrEnum`` values of the folder: ``BoardItemKind`` (epic, phase, ticket),
   ``FiledIssueKind``, ``LinkKind`` (blocked-by, parent), ``PmCapability`` (what a tool offers) and ``TicketState``.
3. **Nine models.** Each one is a ``PmModel`` in its own folder, every field described and checked by its own validator:
   [`AccessCheck`](access/check/check.py), [`BoardItem`](board/item/item.py),
   [`ColumnMapping`](column/mapping/mapping.py), [`Degradation`](degradation/degradation.py),
   [`ToolDescription`](description/description.py), [`FiledIssue`](filed/issue/issue.py),
   [`ItemLink`](item/link/link.py), [`ProjectBoard`](project/board/board.py) and
   [`ToolAccount`](tool/account/account.py).
4. **Reject.** A value that breaks a rule raises the exception of its model, from the grouped file of its folder, such as
   ``SEBoardItemInvalidRoadmapId`` in [`board_item_exceptions.py`](board/item/exception/board_item_exceptions.py), under
   the base ``SEInvalidBoardItemException``.
5. **Fail the tool.** The operations of the adapters raise the ``SEProjectToolError`` family of
   [`project_tool_errors.py`](exception/project_tool_errors.py), each naming the adapter, the operation, the cause and the action.

### The nine models

| Model | Fields (kebab-case keys) | Meaning |
| --- | --- | --- |
| ``BoardItem`` | ``roadmap-id``, ``kind``, ``title``, ``tool-id``, ``url``, ``parent``, ``blocked-by``, ``column``, ``closed``, ``assignee``, ``milestone``, ``pull-request``, ``labels`` | An item of the board, with its roadmap ID |
| ``ColumnMapping`` | ``backlog``, ``ready``, ``planned``, ``running``, ``in-review``, ``done`` | The column of each ticket state |
| ``ToolAccount`` | ``id``, ``display-name``, ``handle`` | An account of the tool, and the ``team.people`` handle it matches |
| ``ProjectBoard`` | ``tool-id``, ``name``, ``url`` | The project or board |
| ``ItemLink`` | ``kind``, ``from-id``, ``to-id``, ``tool-link``, ``exact`` | A link between two items |
| ``FiledIssue`` | ``tool-id``, ``url``, ``fingerprint``, ``kind`` | An issue filed once per fingerprint |
| ``Degradation`` | ``adapter``, ``operation``, ``reason``, ``instead`` | An operation the tool cannot do |
| ``ToolDescription`` | ``tool-id``, ``interface-version``, ``capabilities`` | What an adapter is and offers |
| ``AccessCheck`` | ``account``, ``granted``, ``needed`` | The rights an account has, against the rights needed |

### The error family

| Error | Raised when |
| --- | --- |
| ``SEProjectToolError`` | The base of every error an adapter raises |
| ``SEProjectToolClaimedError`` | Another account holds the item |
| ``SEProjectToolColumnError`` | The column of a state does not exist |
| ``SEProjectToolRateLimitedError`` | The tool limits the rate |
| ``SEProjectToolRefusedError`` | The tool refuses the operation |
| ``SEProjectToolTransitionError`` | The tool refuses a move between columns |
| ``SEProjectToolUnauthorizedError`` | The credentials are refused |
| ``SEProjectToolUnreachableError`` | The tool cannot be reached |

## 🕸️ Code graph

![graphify graph of model/pm_adapters](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are ``BoardItem`` (19 edges),
``SEInvalidBoardItemException`` (16 edges), ``ColumnMapping`` (12 edges) and ``PmModel`` (12 edges); the
[graph report](.graphify/GRAPH_REPORT.md) lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/pm
```

## 📁 Structure

```text
pm/
├── enums.py                    # BoardItemKind, FiledIssueKind, LinkKind, PmCapability, TicketState
├── model.py                    # PmModel: the base of every model, kebab-case keys
├── access/
│   └── check/                  # AccessCheck and its exceptions
├── board/
│   └── item/                   # BoardItem and its exceptions
├── column/
│   └── mapping/                # ColumnMapping and its exceptions
├── degradation/                # Degradation and its exceptions
├── description/                # ToolDescription and its exceptions
├── exception/                  # project_tool_errors.py: the SEProjectToolError family
├── filed/
│   └── issue/                  # FiledIssue and its exceptions
├── item/
│   └── link/                   # ItemLink and its exceptions
├── project/
│   └── board/                  # ProjectBoard and its exceptions
└── tool/
    └── account/                # ToolAccount and its exceptions
```

## ✅ Testing

```bash
uv run pytest tests/model/pm -n 2
```

## 📖 Related documentation

- [E-F6-01](../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md): the board item.
- [I-T04-01](../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): the adapter interface that returns these models.
- [REQ-T04-07](../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md): the assignees of the board items.
- [D38](../../../../docs/specs/06-decisions/technical/d38-kebab-case-data-names.md) and [D44](../../../../docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md): the decisions.
- [The adapters of `pm/`](../../adapter/pm/README.md): the adapters that use these models.

<p align="center"><sub>Part of <a href="../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · AGPL-3.0</sub></p>
