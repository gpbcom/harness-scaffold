# 🎫 T6.03: Board in the terminal

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T6.03](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17) in [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Phase:** [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Sprint:** [S17](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17), no fixed dates (sprints are ordering groups): the board, the pull request and the claim
- **Epic:** [E6.1 Board](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#epics): the board created from the roadmap, moved as tickets progress, shown in the terminal

## 🔭 What it delivers

- `hscaffold board` shows the board with the terminal kit: per phase, what is ready to start, planned, running, in review and done, with each ticket's worktree and pull request, as [UC-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md) and [S-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md) state.
- A plain form for CI and pipes, with no colour code, no box drawing and no cursor control, as [REQ-T09-03](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md) states.
- The options `--sync`, `--plain`, `--phase <id>` and `--json`, and at most three lines of advice, as [UC-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md) states.
- The code is in `src/hscaffold/module/board/view/`, `src/hscaffold/core/terminal/output/view/board/` and `src/hscaffold/command/board/show.py`, with its tests in `tests/module/board/view/`, as the [roadmap row](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17) says.

## 📚 Features, use cases and business rules

- [📝 UC-F6-03 Show the board in the terminal](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md): "per phase, what is ready to start, planned, running, in review and done, with each ticket's worktree and pull request".
- [🖥️ S-F6-01 Board in the terminal](../../specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md): "one block per phase", its column lines, ticket lines, advice and states.
- [📏 BR-F6-02 Moving a card never changes a tracked file](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md): the columns live in a local cache outside the working tree.
- [📏 BR-F6-05 One board item per phase, epic and ticket](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md): the items the screen lists.
- [📏 BR-F6-06 Columns map to each tool's own states](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md): "With no tool, there is no column: the states are shown from the files."
- [📏 BR-F5-08 The start rule](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md): the advice names the Ready tickets the start rule accepts now.
- [🗃️ E-F6-01 Board item](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md): the tracked board file and the untracked cache the screen reads.
- [📌 REQ-T09-03 Plain output without a TTY or with `NO_COLOR`](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md): the plain form.
- [📌 REQ-T09-05 Narrow terminals](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md): the screen stays readable under 80 columns and at 40.
- [📌 REQ-T09-07 Colours and icons in every output](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md): the column icons, their words and their ASCII markers.
- [📌 REQ-T04-06 No tool: the roadmap in files only](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md): the screen with no project-management tool.
- [📜 D32 A colourised terminal with icons](../../specs/06-decisions/product/d32-colourised-terminal-with-icons.md): one theme and icons that always go with their word.

## 🏗️ Technical pages it builds on

- [🏗️ Git host interface](../../technical/interfaces/git-host.md#operations): `find_pull_request`, `get_pull_request` and `check_status`, which give each ticket's pull request and its checks.
- [🏗️ Project-management tool interface](../../technical/interfaces/pm-tool.md#operations): `list_items`, the read of the cards, used only with `--sync`.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#tree): the layers and folders of `src/hscaffold/` where the view, the terminal kit and the command sit.

## 🖥️ Screens touched

- [🖥️ S-F6-01 Board in the terminal](../../specs/02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md)

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): without `--sync`, the screen prints in under 1 second on a roadmap of 500 tickets (NFR-PERF-06, Proposed).
- [♿ Accessibility](../../specs/05-non-functional/accessibility.md#measure): colour is never the only signal, and the plain form reads one ticket per line.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the snapshot test passes on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** the sample roadmap, **when** `hscaffold board` runs, **then** each ticket is listed under its column and each phase shows its counts. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md))
2. **Given** `--plain` or no TTY, **when** the output is captured, **then** it holds no colour code and no cursor control, and the snapshot is the same on Windows, macOS and Linux. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md))
3. **Given** `NO_COLOR` is set, **when** the command runs, **then** the output holds no colour code. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md))
4. **Given** the tool is unreachable, **when** `hscaffold board --sync` runs, **then** the cached screen is printed with a warning that gives the age of the data, and the exit code is zero. ([📏 BR-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), [📝 UC-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md))
5. **Given** no project-management tool, **when** the command runs, **then** the screen is built from the files and says that no tool is configured. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md))
6. **Given** the command ran, **when** `git status` runs, **then** no file changed. ([📏 BR-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), [📝 UC-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md))
7. **Given** a ticket In review whose checks failed, **when** the command runs, **then** the advice lines, at most three, name its pull request. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md))
8. **Given** plain Git, **when** the command runs, **then** each pull request cell says there is none, and the branch is shown. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md))
9. **Given** the Git host is unreachable, **when** the command runs, **then** the pull request cells show that they are unknown and the warning names the adapter. ([📏 BR-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), [📝 UC-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md))
10. **Given** a roadmap with no phase, **when** the command runs, **then** it says so and exits zero. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md))

## 🚫 Out of scope

- The creation of the board on the tool, see [T6.01](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- The moves of the cards as tickets progress, see [T6.02](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- The view of everyone's work in progress, see [T6.12](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- The `board` skill of each AI coding tool, see [T6.13](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- The update of the tickets that waited on a card move, see [T6.14](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).

## 🧐 Assumptions

- The options `--sync`, `--plain`, `--phase <id>` and `--json` are Proposed in UC-F6-03 and S-F6-01. The roadmap row names only the command and its plain form; the options are built because the screen it names lists them, with the Proposed names.
- The roadmap row lists ready to start, planned, running, in review and done; S-F6-01 also shows a Backlog column, and BR-F6-06 fixes six states. The screen shows all six, and leaves out an empty column.
- The roadmap row puts the command in `src/hscaffold/command/board/show.py`, while UC-F6-03 types it as `hscaffold board` with no subcommand. The command typed is `hscaffold board`, and the file of the row holds it.
- The wording of the unreachable-host cell differs: UC-F6-03 says "unknown" and S-F6-01 shows `?`. The use case's word is followed, so that the plain form says it in words.
- The assignee on a ticket line is shown when a claim exists, as S-F6-01 says; the grouping by person is left to T6.12.
- No design page of `docs/technical/` describes the board view itself; the interface pages and the repository layout are the closest, and the use case and screen carry the behaviour.
