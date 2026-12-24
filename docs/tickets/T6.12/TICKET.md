# 🎫 T6.12: Everyone's work in progress

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T6.12](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18) in [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Phase:** [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Sprint:** [S18](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18), no fixed dates (sprints are ordering groups): GitFlow, release and teamwork complete, every command run from the chat
- **Epic:** [E6.3 Working as a team](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#epics): the people and their approval roles, the claim of a ticket, the start rule across every person's tickets, approvals by the people named for them, and everyone's work in progress

## 🔭 What it delivers

- `hscaffold board --team` (name Proposed, a view of `hscaffold board`) shows who works on what: each person, their claimed tickets and their pull requests, as [UC-F9-07](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md) and [S-F9-01](../../specs/02-functional/f09-team-collaboration/screens/s-f9-01-who-works-on-what.md) state.
- The screen also shows the claim age, the idle claims, the approvals waiting with who may give them, and the unclaimed tickets the start rule allows, as [S-F9-01](../../specs/02-functional/f09-team-collaboration/screens/s-f9-01-who-works-on-what.md) states.
- The same data in a plain form and, as alternative flows, for one person (`--person`) and as JSON (`--json`) (Proposed), as [REQ-T09-03](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md) and [UC-F9-07](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md) state.
- Colours and icons from the one theme, with ASCII markers in plain output, as [REQ-T09-07](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md) states.
- The work sits in `src/hscaffold/module/board/work/in/progress/` and `src/hscaffold/core/terminal/output/view/work/in/progress/`, with tests in `tests/module/board/work/in/progress/`, as the [roadmap row](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18) states.

## 📚 Features, use cases and business rules

- [📝 UC-F9-07 See everyone's work in progress](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md): "Anyone on the team sees who works on what: each person, their claimed tickets, their pull requests and what waits for an approval."
- [🖥️ S-F9-01 Who works on what](../../specs/02-functional/f09-team-collaboration/screens/s-f9-01-who-works-on-what.md): "each person with their claimed tickets, pull requests and the approvals waiting for them, and the tickets nobody holds that may start."
- [📏 BR-F9-02 Only the people named for an approval may give it](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md): who may approve each waiting plan or push.
- [📏 BR-F9-04 The start rule holds across every person's open tickets](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md): which unclaimed tickets may start.
- [📏 BR-F9-07 A claim left idle is released after a set time](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md): the time left shown on an idle claim.
- [📏 BR-F9-01 One person per ticket at a time](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md): each claimed ticket is listed under one person.
- [📏 BR-F6-02 Moving a card never changes a tracked file](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md): the screen changes no tracked file.
- [🗃️ E-F9-01 Person](../../specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md): the person line's id, name and roles.
- [🗃️ E-F9-03 Claim](../../specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md): the claim time, the last activity and `unknown (<account>)`.
- [🗃️ E-F9-04 Approval](../../specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md): the records that tell which approvals are still waiting.

## 🏗️ Technical pages it builds on

- [🏗️ Project-management tool interface](../../technical/interfaces/pm-tool.md#operations): `list_items` lists every item of the board, and `assignee` and `comments` give who holds it.
- [🏗️ Git host interface](../../technical/interfaces/git-host.md#operations): `list_pull_requests` lists the pull requests in one state and `check_status` reads the checks of a reference.
- [📌 REQ-T09-03](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md): plain text "with no colour code, no cursor movement and no box drawing", carrying the same information as the rich screen.
- [📌 REQ-T09-05](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md): the screen stays readable under 80 columns and at 40.
- [📌 REQ-T09-07](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md): one theme, an icon with its word, ASCII markers without colour.

## 🖥️ Screens touched

- [🖥️ S-F9-01: Who works on what](../../specs/02-functional/f09-team-collaboration/screens/s-f9-01-who-works-on-what.md)

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): a board screen without `--sync` prints in under 1 second on a roadmap of 500 tickets (NFR-PERF-06).
- [♿ Accessibility](../../specs/05-non-functional/accessibility.md#measure): no screen whose meaning depends on colour alone, and no escape code in a piped or `NO_COLOR` run.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the screen and its snapshot test behave the same on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** the sample project with two people and their claims, **when** `hscaffold board --team` runs, **then** each person is listed in `team.people` order with their claimed tickets, state, claim age and worktree or pull request. ([📏 BR-F9-01](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), [📝 UC-F9-07](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md))
2. **Given** an unclaimed ticket the start rule allows, **when** the command runs, **then** it is listed on the `Unclaimed, may start` line with the command that claims it. ([📏 BR-F9-04](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), [📝 UC-F9-07](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md))
3. **Given** a plan or a push awaiting approval, **when** the command runs, **then** it is listed with its kind, ticket, author and who may approve. ([📏 BR-F9-02](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md), [📝 UC-F9-07](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md))
4. **Given** a claim idle for at least half of `team.claim-idle-days`, **when** the command runs, **then** the ticket line says it is idle and how long is left before the release. ([📏 BR-F9-07](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md), [📝 UC-F9-07](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md))
5. **Given** a ticket whose assignee matches no person of the team, **when** the command runs, **then** it is shown as `unknown (<account>)`. ([📏 BR-F9-01](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), [📝 UC-F9-07](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md))
6. **Given** `--plain`, `NO_COLOR` or no terminal, **when** the command runs, **then** the output holds no colour code and no box drawing, and every state is a word. ([📏 BR-F9-01](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), [📝 UC-F9-07](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md))
7. **Given** a terminal under 80 columns, **when** the command runs, **then** each ticket's worktree or pull request is on a second line. ([📏 BR-F9-01](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), [📝 UC-F9-07](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md))
8. **Given** `--person <id>` or `--json`, **when** the command runs, **then** it shows that one person, or prints the people, claims and approvals as JSON. ([📏 BR-F9-01](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), [📝 UC-F9-07](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md))
9. **Given** the host is unreachable, **when** the command runs, **then** the cache is shown with its age and a warning, the pull request cells show `?` and the exit code is zero. ([📏 BR-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), [📝 UC-F9-07](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md))
10. **Given** no cache and no tool, **when** the command runs, **then** it says `The board cannot be read` and exits non-zero. ([📏 BR-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), [📝 UC-F9-07](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md))
11. **Given** no `team` section in `harness.yaml`, **when** the command runs, **then** it prints the board of `hscaffold board` and says no people are named. ([📏 BR-F9-01](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), [📝 UC-F9-07](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md))
12. **Given** any run of the command, **when** it ends, **then** no tracked file has changed and nothing was claimed, moved or approved. ([📏 BR-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), [📝 UC-F9-07](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md))
13. **Given** the same sample on Windows, macOS and Linux, **when** the snapshot test runs, **then** the plain output matches. ([📏 BR-F9-01](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), [📝 UC-F9-07](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-07-see-everyone-s-work-in-progress.md))

## 🚫 Out of scope

- Claiming, handing over and releasing a ticket, see [T6.09](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- Giving and recording an approval, see [T6.11](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- The start rule itself, see [T6.10](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- The `board` skill of each AI coding tool, see [T6.13](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).

## 🧐 Assumptions

- The names `hscaffold board --team`, `--person`, `--json`, `--sync` and `--plain` are Proposed in UC-F9-07 and the roadmap row, and are followed as written until the owner says otherwise.
- The roadmap row lists no folder under `src/hscaffold/command/`, although the view needs its options on `hscaffold board`: the plan adds the smallest change to the command layer, for the person to approve.
- S-F9-01 says `hscaffold team list` prints its first block, but the roadmap row does not name that command, so it is not built here.
- With no `team` section, UC-F9-07 says the board is printed with a note, while S-F9-01 gives a line that points to `hscaffold team add`. The use case is followed and the line of the screen is used as the note.
- With the host unreachable, the cache that is shown (UC-F9-07, S-F9-01) is taken to be the board cache, and whether it holds pull requests is not stated: the pull request cells show `?`.
- UC-F9-07 gives under 3 seconds from the cache and under 10 with `--sync` on 200 items, and NFR-PERF-06 under 1 second without `--sync` on 500 tickets. The stricter one is kept as the budget, and no acceptance criterion measures the time.
- Approvals waiting and worktrees are read from what this clone can see. The specifications do not say how another person's unpushed plan or local worktree is seen, so only what is visible is shown.
