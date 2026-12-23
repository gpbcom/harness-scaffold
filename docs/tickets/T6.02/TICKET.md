# 🎫 T6.02: Cards moved as tickets progress

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T6.02](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17) in [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Phase:** [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Sprint:** [S17](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17), no fixed dates (sprints are ordering groups): the board, the pull request and the claim
- **Epic:** [E6.1 Board](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#epics): the board created from the roadmap, moved as tickets progress, shown in the terminal

## 🔭 What it delivers

- The six ticket states (Backlog, Ready, Planned, Running, In review, Done) mapped to the tool's own columns as `project-management.columns` of `harness.yaml` names them, the six default names used when there is no mapping, as [REQ-T04-05](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md) states. The code is in `src/hscaffold/module/board/column/`, with its tests in `tests/module/board/column/`.
- The moves made by the ticket commands of P5 at each step (plan written, run started, pull request open, merged), through `move_item` of the project-management adapter, as [UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md) and [FL-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md) state. The code is in `src/hscaffold/module/board/move/` and `src/hscaffold/module/ticket/run/`, with its tests in `tests/module/board/move/`.
- The columns of the epic and of the phase recomputed from their children, and on Done the ticket's item closed, then each epic, phase and milestone with nothing left open, as [UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md) states (main flow, steps 6 and 7).
- The local untracked cache of the columns, the closed items and the pending moves, as [E-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) states. No tracked file changes on a move, as [BR-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md) states.
- A tool that is down, or an expired credential, delays the move and never stops a run: the move is reported once, kept pending and replayed by the next move, as [UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md) states (error flows 4a and 4b).

## 📚 Features, use cases and business rules

- [📝 UC-F6-02 Move a card as its ticket progresses](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md): "The ticket commands move a ticket's card through the board's columns as the ticket progresses".
- [🔀 FL-F6-01 A ticket from Backlog to Done](../../specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md): "Each move is made by the ticket commands, and the epic and phase follow."
- [📏 BR-F6-02 Moving a card never changes a tracked file](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md): "each card's column and the closed items live in a local cache outside the working tree".
- [📏 BR-F6-06 Columns map to each tool's own states](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md): "every adapter reads the same mapping".
- [🗃️ E-F6-01 Board item](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md): `column` and `closed` are "In the cache only".
- [📌 REQ-T04-05 Columns mapped in `harness.yaml`](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md): the adapters use the mapping "for every move, a creation and a read".

## 🏗️ Technical pages it builds on

- [🏗️ Project-management tool interface](../../technical/interfaces/pm-tool.md#operations): `move_item` "Moves an item to the column the mapping gives for a ticket state", with `check_columns`, `close_item` and `close_milestone`; a move never clears an assignee.
- [📌 REQ-T04-05 Columns mapped in `harness.yaml`](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md): the keys of the mapping and what a missing column does.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): the layers and folders of `src/hscaffold/` where the column and move modules sit.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes no front end and builds no terminal screen. A move that fails is reported as a line of the running command, and the board is shown by [S-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md), built by T6.03.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): every call to the tool has a time limit (UC-F6-02 proposes 10 seconds for a move), and a second run changes nothing.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the moves and the cache are identical on Windows, macOS and Linux.
- [🔐 Security](../../specs/05-non-functional/security.md#measure): no credential is logged or written to the cache.

## ☑️ Acceptance criteria

1. **Given** a sample ticket and a stand-in tool per adapter, **when** the ticket is planned, run, sent to review and merged, **then** its card goes through Planned, Running, In review and Done in that order. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
2. **Given** a card moved by the engine, **when** `git status` runs, **then** no file is shown as changed by the move. ([📏 BR-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
3. **Given** the tool is unreachable during a run, **when** a move is due, **then** the run ends normally, the move is reported once and kept pending in the cache, and the next move replays it. ([📏 BR-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
4. **Given** `project-management.columns` names a column the tool lacks, **when** a move is due, **then** no move is made and the message names the state and the column. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
5. **Given** every child of an epic is Done, **when** the last one is merged, **then** the epic is Done and closed, and so is its phase when all its epics are. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
6. **Given** an epic whose children only wait, **when** its column is recomputed, **then** it does not show as Running. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
7. **Given** a claimed ticket, **when** its card moves, **then** its assignee is unchanged. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
8. **Given** no project-management tool, **when** a ticket command reaches a step, **then** no move is made and nothing is reported as an error. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
9. **Given** the same sample on Windows, macOS and Linux, **when** the tests run, **then** they pass and the moves and the cache are identical. ([📏 BR-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))

## 🚫 Out of scope

- The creation of the board items, see [T6.01](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- The board shown in the terminal, see [T6.03](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- The claim of a ticket and its assignee, see [T6.09](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- The recomputation of the tickets that waited on a moved one, paced under the tool's write limits ([BR-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md)), see [T6.14](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- The command `hscaffold board sync` and its `--dry-run`, which no roadmap row names, see the [phase page](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).

## 🧐 Assumptions

- `hscaffold board sync` is not built: the roadmap row names only the moves of the ticket commands and lists no command file, although UC-F6-02 names `sync` (Proposed) and the row of T6.14 says "The full sync stays for a missed move". A pending move is replayed by the next move only. **The person should decide which ticket builds `sync` before the plan is approved.**
- The cache path `.git/hscaffold/board-items.json`, the column keys (`backlog`, `ready`, `planned`, `running`, `in-review`, `done`), the default column names, the time limit of 10 seconds and the setting `board.close-done` (default `true`) are Proposed in the specifications and are followed as written.
- A missing or damaged cache is written again from what the repository and the tool give for the items being moved; the full rebuild of UC-F6-02 (error flow 5a) is the one of `sync`, which is not built here.
- The roadmap does not say which ticket command step sees the merge. The Done move is made by a step of the ticket commands that reads the pull request as merged through the Git host adapter; no agent moves a card.
- A new item's first column (Backlog or Ready, E-F6-01 lifecycle) is taken to belong to this ticket, as the column mapping is, although its row does not list the folder of `board create`.
