# 🎫 T3.19: Board moves update the tickets that waited on them

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T3.19](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09) in [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Phase:** [🛣️ P3: Rules and specifications](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md)
- **Sprint:** [S09](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#s09), no fixed dates (sprints are ordering groups): Rules, enforcement, the specifications folder, packs and the bootstrap harness fixes
- **Epic:** [E3.4 Bootstrap harness V2](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics): the fixes of the harness that builds this repository (bootstrap harness only, removed after P5)

## 🔭 What it delivers

- A card move in the bootstrap harness also recomputes the column of each ticket the moved one blocked, so that a ticket whose last prerequisite just became Done moves from Backlog to Ready at once, as [BR-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md) states.
- The extra moves are paced under the tracker's write limits, and none is dropped.
- The full sync stays, to repair a move that was missed.
- A move that blocks nothing changes the board as before, and the existing tests pass as they are ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- The code is in `.claude/scripts/bootstrap_harness/github/board/`, with its tests in `tests/harness/board/`, as the roadmap row says. It touches no engine code in `src/`.

## 📚 Features, use cases and business rules

- [📏 BR-F6-07 A card move updates the tickets that waited on it](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md)
- [📝 UC-F6-02 Move a card as its ticket progresses](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)
- [🗃️ E-F6-01 Board item](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)
- [📏 BR-F6-02 Moving a card never changes a tracked file](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)
- [📜 D34 A bootstrap harness copied from the source project's](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T04-02 GitHub Projects](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md): the board tool of this repository is a GitHub project, whose write limits pace the extra moves.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the bootstrap harness's board scripts only, and builds no front end.

## 📊 Budgets touched

- The ticket touches no budget: the roadmap row and BR-F6-07 give no measure, only the pacing under the tracker's own write limit.

## ☑️ Acceptance criteria

1. **Given** T5.06 becomes Done and T5.07 and T5.08 waited only on it, **when** its card moves to Done, **then** both move from Backlog to Ready in the same move. ([📏 BR-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
2. **Given** a ticket that waited on the moved one and on another ticket not Done, **when** the card moves, **then** that ticket stays in Backlog. ([📏 BR-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
3. **Given** a move that unblocks several tickets while the tracker's write limit is near, **when** the moves are made, **then** they are spaced, the rest are made as the limit allows, and none is dropped. ([📏 BR-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
4. **Given** a write refused or the tool down, **when** a card moves, **then** the failure is reported once and kept pending, and the next move or the full sync brings the card up to date. ([📏 BR-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
5. **Given** a card moved by hand or a move that was missed, **when** a move runs, **then** that card is left as it is, and the full sync still repairs it. ([📏 BR-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
6. **Given** a move that blocks nothing, or no project-management tool, **when** a card moves, **then** the board changes as before and nothing is reported as an error. ([📏 BR-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
7. **Given** any move, **when** it runs, **then** it changes no tracked file. ([📏 BR-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))

## 🚫 Out of scope

- The engine's own version of this rule, see [T6.14](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md).
- The other fixes of the bootstrap harness, see [E3.4](../../specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md#epics).

## 🧐 Assumptions

- The roadmap row names only BR-F6-07; UC-F6-02, E-F6-01 and BR-F6-02 are linked because BR-F6-07 lists them under "Applies to".
- The rate limit is not given as a number; the pacing follows the tracker's own limit, as BR-F6-07 says it is not configurable.
- REQ-T04-02 is the closest technical page for the GitHub project board; it does not itself state the write limit.
- The ticket adds no tracked-file change on a move, keeping BR-F6-02.
