<p align="center">
  <h1 align="center">🧰 <code>command/board/sync/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Typer" src="https://img.shields.io/badge/cli-Typer-009688">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The sync command of the board group of <code>hscaffold</code></b> brings the <b>project-management board</b> back to
  what the repository says: it recomputes the <b>column of every card</b> from the files and the tool, and repairs the
  cards that differ. Running it twice changes nothing the second time. The command class holds <b>no logic</b>: it calls
  <a href="../../../module/board/README.md#how-the-sync-works"><code>module/board/sync/</code></a> once.
</p>

> [!NOTE]
> **Status:** built by T6.14, the ticket that gives the board group its `sync` command. The command name `hscaffold board
> sync` is Proposed in [UC-F6-02](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)
> and may change before the roadmap settles it.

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

This folder is the command `hscaffold board sync`, one of the sub-commands of the `board` group. It sits between the
terminal and [`module/board/sync/`](../../../module/board/README.md#how-the-sync-works), in the layers of [`command/`](../../README.md)
(see [the six layers](../../../../../docs/technical/architecture.md#the-six-layers)). The command line is the contract of
[I-T01-01](../../../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): its output and its
exit codes are what a person, a script or an agent reads.

The command is registered on the `board` group by its own class, `SyncCommand`, in [`sync.py`](sync.py). It serves the
specification [UC-F6-02](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md),
and meets [NFR-REL-09](../../../../../docs/specs/05-non-functional/reliability-and-repeatability.md): a board edited by
hand is corrected by the first run, and the second run changes nothing.

## 💼 Business logic

- **The board follows the repository, not the other way round.** Each ticket's column is worked out from the repository
  alone, the first state that applies: Done when its ticket is merged on the development branch; In review when a commit
  for it is on any branch; otherwise the Running or In review column of the cache is kept; Running when a run journal
  says it started; Planned when its plan folder holds a plan, approved or not; Ready when every prerequisite is Done;
  Backlog otherwise (A1 of [UC-F6-02](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md),
  [BR-F6-05](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md)).
  The columns are then compared with those of the tool: a card moved by hand, or missed by an earlier move, is moved back,
  and an open item of a Done ticket is closed when the board is set to close Done items.
- **A dry run changes nothing.** With `--dry-run` the command prints one line for each close it would make, and a summary
  with the number of moves it would make. It makes none and writes nothing (A2 of UC-F6-02).
- **No tool, no move.** When no project-management tool is set, the command prints one line saying so, moves no card and
  reports no error (A4 of UC-F6-02). It shows no board: the board is shown by another command,
  [UC-F6-03](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md).
- **No tracked file is written.** Moving a card never changes a tracked file ([BR-F6-02](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)).
  The only file the command may write is the local cache of the board, and only when its content changed.
- **A move updates the tickets that waited on it.** When a ticket is done, the tickets that were waiting for it are
  recomputed in the same run ([BR-F6-07](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md)).
- **The card follows the ticket's life.** The moves of a ticket from Backlog to Done are described in
  [FL-F6-01](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md).

## ⚙️ How it works

The command class holds no logic. Its `sync` method takes the `--dry-run` option, and runs the module once through
`asyncio.run`, then leaves with the exit code the module returned.

```mermaid
flowchart LR
    H["hscaffold board sync"] --> S["SyncCommand.sync"]
    S --> B["BoardSync.sync, run by asyncio.run"]
    B --> T["TicketStates: the column of each ticket"]
    B --> C["CardAlignment: the moves that differ"]
    B --> K["BoardClosing: the items to close"]
    T --> R["The repository and the tool"]
    C --> R
    K --> R
```

1. **The command is registered.** [`SyncCommand.register`](sync.py) adds the `sync` command to the `board` group, with its
   help line, and [`SyncCommand.callback`](sync.py) gives Typer the method to run.
2. **The options are read.** [`SyncCommand.sync`](sync.py) takes `--dry-run`, which is passed on unchanged.
3. **The module runs once.** It builds `BoardSync` on the project root and calls its `sync` method through
   `asyncio.run`. [`BoardSync`](../../../module/board/sync/sync.py) reads the states of the tickets with
   `TicketStates`, aligns each card with its state through `CardAlignment`, and closes the items of Done tickets through
   `BoardClosing`, unless a dry run is asked for.
4. **The command leaves.** [`SyncCommand._leave`](../../lifecycle/lifecycle.py) logs the exit code and ends the process
   with it.

### Exit codes

| Command | `0` | `1` | `2` |
| --- | --- | --- | --- |
| `board sync` | Every card matches its state, no board item exists, no tool is set, or a dry run ends | A move stays pending, or the board cache cannot be written | The configuration cannot be used (the board module is off, or `harness.yaml` is refused) |

A refused close does not change the exit code: the item stays Done on the board, and the next sync closes it.
A tool that refuses the credential or cannot be read stops the sync with its error, as the module documents.

## 🕸️ Code graph

![graphify graph of sync](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command/board/sync
```

## 📁 Structure

```text
sync/
├── __init__.py    # Makes the folder a package
├── sync.py        # SyncCommand: the sync command, with --dry-run, calling BoardSync once
└── README.md      # This page
```

## 🚀 Usage

Preview the moves, then make them:

```bash
uv run hscaffold board sync --dry-run
uv run hscaffold board sync
```

A second `uv run hscaffold board sync` after a successful run makes no move and exits with `0` when nothing is pending.

## ✅ Testing

The tests of the command are in [`tests/command/board/sync/`](../../../../../tests/command/board/sync/), and those of the
module it calls in [`tests/module/board/sync/`](../../../../../tests/module/board/sync/). Run them from the repository
root:

```bash
uv run pytest tests/command/board/sync -n 2
uv run pytest tests/module/board/sync -n 2
```

## 📖 Related documentation

- [`command/board/`](../board.py), the group this command belongs to.
- [`module/board/sync/`](../../../module/board/README.md#how-the-sync-works), the module the command calls.
- [UC-F6-02](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md),
  [BR-F6-02](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md),
  [BR-F6-07](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md),
  [FL-F6-01](../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md)
  and [NFR-REL-09](../../../../../docs/specs/05-non-functional/reliability-and-repeatability.md).

<p align="center"><sub>Part of <code>hscaffold</code>, the generic engine of the ticket harness.</sub></p>
