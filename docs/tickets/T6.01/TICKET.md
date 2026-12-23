# 🎫 T6.01: Board created from the roadmap

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T6.01](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17) in [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Phase:** [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Sprint:** [S17](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17), no fixed dates (sprints are ordering groups): the board, the pull request and the claim
- **Epic:** [E6.1 Board](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#epics): the board created from the roadmap, moved as tickets progress, shown in the terminal

## 🔭 What it delivers

- `hscaffold board create` reads the phases, epics and tickets of the roadmap's files and creates one board item per phase, epic and ticket through the project-management adapter, linked as parent and child, in the columns of `harness.yaml`, as [UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) and [BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md) state. The code is in `src/hscaffold/module/board/board/` and `src/hscaffold/command/board/create.py`, with its tests in `tests/module/board/board/`.
- The board item record (`roadmap-id`, `kind`, `title`, `tool-id`, `parent`, `blocked-by`, `milestone`), as [E-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) states.
- With no tool (`project-management.tool: none`), the command creates nothing, says the roadmap stays in files and exits zero, as [REQ-T04-06](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md) states.
- Running it again creates no item twice, as [BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md) states.

## 📚 Features, use cases and business rules

- [📝 UC-F6-01 Create the board from the roadmap](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)
- [📏 BR-F6-05 One board item per phase, epic and ticket](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md)
- [📏 BR-F6-06 Columns map to each tool's own states](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)
- [📏 BR-F6-02 Moving a card never changes a tracked file](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)
- [🗃️ E-F6-01 Board item](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)
- [📌 REQ-T04-06 No tool: the roadmap in files only](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md)
- [📌 REQ-T04-05 Columns mapped in `harness.yaml`](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)

## 🏗️ Technical pages it builds on

- [🏗️ Project-management tool interface](../../technical/interfaces/pm-tool.md#operations): `ensure_project`, `create_item`, `update_item`, `list_items`, `link` and `board_url`, which the creation calls, and `create_item` once per roadmap id.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): the layers and folders of `src/hscaffold/` where the board module and the command sit.

## 🖥️ Screens touched

- ➖ No screen: the command prints a count and an address, and the board itself is shown by [S-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md), built by T6.03 (UC-F6-01, "Terminal screens").

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the roadmap row asks the tests to pass on three systems, and the items and the tracked board file are identical on each.
- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): running the command again creates no item twice, and a failed run resumes where it stopped.
- [🔐 Security](../../specs/05-non-functional/security.md#measure): no credential is printed or written to the tracked board file.

## ☑️ Acceptance criteria

1. **Given** a sample roadmap of 2 phases, 3 epics and 6 tickets and a stand-in tool per adapter, **when** `hscaffold board create` runs, **then** 11 items exist, each ticket is linked to its epic and each epic to its phase. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
2. **Given** the board was just created, **when** the command runs again, **then** no item is created twice. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
3. **Given** `project-management.tool: none`, **when** the command runs, **then** nothing is created, the output says the roadmap stays in files, and the exit code is zero. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
4. **Given** `--dry-run`, **when** the command runs, **then** the stand-in tool received no write call and the exit code is zero. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
5. **Given** the tool fails on the fourth item, **when** the command runs, **then** the first three are recorded, the exit code is non-zero, and a second run creates the remaining items only. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
6. **Given** a roadmap with no phase page, **when** the command runs, **then** it says so and creates nothing. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
7. **Given** the command finished, **when** `git status` runs, **then** only the tracked board file differs, and no credential is in it. ([📏 BR-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
8. **Given** the same inputs on Windows, macOS and Linux, **when** the tests run, **then** they pass on the three systems and the items and the tracked board file are identical. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))

## 🚫 Out of scope

- The ticket states mapped to columns and the moves of a card as a ticket progresses, see [T6.02](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- The board shown in the terminal, see [T6.03](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- The update of the tickets that waited on a card move, see [T6.14](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- The epic efficiency report, see [T6.15](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).

## 🧐 Assumptions

- `hscaffold board refresh`, the paths `.hscaffold/board.json` and `.git/hscaffold/board-items.json`, the `project-management.*` key names and the `--dry-run` option are Proposed in UC-F6-01. The roadmap row names only `board create`, so `refresh` is not built here, and the Proposed names are followed as the most conservative option.
- The roadmap row says the adapter is a "stand-in tool per adapter" and the use case lists GitHub Projects, Jira and GitLab; the ticket builds the creation against the adapter interface and tests it on stand-ins, with no real tool.
- The prerequisites of the ticket graph as "blocked by" links are made where the tool has such a link; the roadmap row does not require them.
- No design page of `docs/technical/` describes the board module itself; the project-management interface page and the repository layout are the closest, and the use case and rules carry the behaviour.
