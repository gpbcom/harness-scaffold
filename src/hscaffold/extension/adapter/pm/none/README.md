<p align="center">
  <h1 align="center">🫥 <code>pm/none/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  The **"no tool" project-management adapter**: every call is a **no-op that says so**, so that a team keeping its roadmap
  in files only runs every command, with **nothing written to a board and no network connection**.
</p>

> [!NOTE]
> **Status:** built by ticket `T4.08`, with its tests. It is the adapter of `project-management.tool: none` in
> `harness.yaml`, for a roadmap kept in files only ([REQ-T04-06](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md)).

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

``NoToolAdapter`` implements the interface of [`ProjectToolAdapter`](../tool.py) for a project that has no
board. The engine still calls the operations of the interface, so the commands need no branch for "no tool": they get a
``Degradation`` where a tool would have answered, and they carry on with what the ``instead`` field says.

Its entry point is ``none``, in the group ``hscaffold.pm_tools`` of the [`pyproject.toml`](../../../../../../pyproject.toml), and
it is found by the [registry](../../../registry/README.md) like every other adapter. It sits in the adapter layer, imports
the engine's models, and imports no other adapter. It delivers [REQ-T04-06](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md),
and the interface of [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md).

## 💼 Business logic

- **A roadmap in files is a complete roadmap.** A team that keeps no board loses no ticket: the files of the roadmap stay
  the source of truth ([REQ-T04-06](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md)).
- **Nothing is silently skipped.** The notice is logged once per run at ``INFO``, and every operation names in its
  degradation that no tool is set and what the person does instead.
- **A claim is never refused.** The ``assign`` operation degrades rather than refusing, so a ticket can be claimed without
  a board to check it against (the claim itself is governed by [D44](../../../../../../docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).
- **Adding a tool later changes one line.** Setting ``project-management.tool`` to a real adapter replaces this no-op,
  with no change to the commands.

## ⚙️ How it works

**Interface version 2.** The adapter implements version 2 of [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), in which every operation that calls the tool is a coroutine that the caller awaits, with no thread ([D59](../../../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)). Every operation is a coroutine that the caller awaits, and each still degrades as before: it logs once per run and returns its `Degradation`, an empty list or `None`. It calls no tool and no client. `describe` and `board_url` stay synchronous, and so does the no-op notice, `_no_op`, which send nothing.

```mermaid
flowchart LR
    Command[Engine command] -- awaits --> Adapter[NoToolAdapter]
    Adapter --> Notice{Notice logged?}
    Notice -- no --> Info[INFO: no tool is set]
    Notice -- yes --> Debug[DEBUG: operation does nothing]
    Info --> Degradation[Degradation]
    Debug --> Degradation
    Adapter --> Empty[Empty list or None]
```

The steps, in the order they run:

1. **Build.** [`NoToolAdapter`](none.py) is built with the project-management configuration and the column mapping. Its
   ``reported`` flag starts ``False``, so the notice is not logged yet.
2. **Notice once.** Each operation calls ``_no_op``, which logs the notice at ``INFO`` the first time only, then sets
   ``reported`` ([`none.py`](none.py)).
3. **Degrade.** ``_no_op`` logs the operation at ``DEBUG`` and returns a ``Degradation`` whose reason is the notice and whose
   ``instead`` says to keep the roadmap in its files or to set ``project-management.tool``.
4. **Answer empty.** Four operations do not return a degradation but an empty answer, after the same notice: ``check_columns``
   and ``list_items`` return an empty list, and ``find_account`` and ``board_url`` return ``None``.

### What each operation returns

The adapter has no capability (`CAPABILITIES` is empty), so `describe`, which the interface implements, lists none. It
has no credential, no limit, no paging and no retry, since it opens no connection. Every row calls `_no_op`, which
logs the notice once and the operation at `DEBUG`.

| Operation | What a tool would do | Endpoint, query or command | Returns here | Raises or refuses |
| --- | --- | --- | --- | --- |
| `describe` | Names the adapter | none | `ToolDescription`: `none`, interface `2`, no capability | nothing |
| `check_access` | Checks the credential | none | `Degradation` | never |
| `ensure_project` | Finds or creates the board | none | `Degradation` | never |
| `columns` | Lists the board columns | none | `Degradation` | never |
| `check_columns` | Names the ticket states with no column | none | `[]`: no state is missing, as no board has columns | never |
| `create_item` | Creates an item | none | `Degradation`: no item is made | never |
| `update_item` | Updates an item | none | `Degradation` | never |
| `read_item` | Reads an item | none | `Degradation` | never |
| `list_items` | Lists the items | none | `[]` | never |
| `link` | Links two items | none | `Degradation` | never |
| `move_item` | Moves an item to a column | none | `Degradation` | never |
| `close_item` | Closes an item | none | `Degradation` | never |
| `ensure_milestone` | Creates a milestone | none | `Degradation` | never |
| `close_milestone` | Closes a milestone | none | `Degradation` | never |
| `ensure_labels` | Creates labels | none | `Degradation` | never |
| `assign` | Assigns an account | none | `Degradation`: a claim is never refused | never |
| `unassign` | Removes the assignee | none | `Degradation` | never |
| `find_account` | Looks an account up | none | `None` | never |
| `remove_label` | Removes a label | none | `Degradation` | never |
| `file_issue` | Files an issue once per fingerprint | none | `Degradation` | never |
| `board_url` | Gives the board address | none | `None` | never |

The `Degradation` carries the adapter `none`, the operation, the reason "No project-management tool is set: the roadmap
stays in files only." and the instead "Keep the roadmap in its files, or set project-management.tool in harness.yaml."

### What it never does

- **It never raises**: no ``SEProjectToolError`` is raised by this adapter.
- **It writes no file**, and it opens no network connection.
- **It never refuses a claim**, and it never changes an item.

## 🕸️ Code graph

![graphify graph of pm/none](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its labelled nodes are ``NoToolAdapter`` and
``ProjectToolAdapter``, which it inherits from.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/pm/none
```

## 📁 Structure

```text
none/
├── __init__.py  # The package of the "no tool" adapter
└── none.py      # NoToolAdapter: the no-op adapter, entry point none
```

## 🚀 Usage

A team sets the tool to ``none`` in `harness.yaml`. ``project-management.tool`` is required, so a file that leaves it out
is refused and never reaches the adapter:

```yaml
project-management:
  tool: none
```

The lookup of [`AdapterLookup`](../../lookup/lookup.py) then builds ``NoToolAdapter``, and each command reads the
degradation of the operation it asked for. The first run logs, at ``INFO``:

```text
No project-management tool is set: the roadmap stays in files only.
```

## ✅ Testing

```bash
uv run pytest tests/contract/pm tests/extension/adapter/pm/none -n 2
```

## 📖 Related documentation

- [REQ-T04-06](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md): the roadmap in files only.
- [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): the adapter interface.
- [D44](../../../../../../docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md): a verified assignee before a ticket is planned or run.
- [The adapters of `pm/`](../README.md): the other adapters and the lookup.

<p align="center"><sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
