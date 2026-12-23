# 🎫 T6.10: Start rule across every person's tickets

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T6.10](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18) in [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Phase:** [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Sprint:** [S18](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18), no fixed dates (sprints are ordering groups): GitFlow, release and teamwork complete, every command run from the chat
- **Epic:** [E6.3 Working as a team](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#epics): the people and their approval roles, the claim of a ticket, the start rule across every person's tickets, approvals by the people named for them, and everyone's work in progress

## 🔭 What it delivers

- The start rule reads the open tickets and pull requests of every person, through the adapters, from each person's own clone, and refuses a ticket that overlaps another person's, in `src/hscaffold/module/ticket/start/rule/` with tests in `tests/module/ticket/start/rule/`, as [UC-F9-04](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md) and [BR-F9-04](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md) state.
- The areas and files it compares are the ones the start rule of P5 already compares, with mergeable files left out, as [BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md) and [D52](../../specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md) state.
- A prerequisite that is another person's ticket, not done, makes the ticket wait, and the line names that person, as [FL-F9-01](../../specs/02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md) states.
- The ticket's areas and plan files are published on its board item, as a comment (Proposed), so that the other people read them, as [UC-F9-04](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md) states.
- With the host or the tool unreachable, the start is refused with the reason, never allowed by guess (Proposed), as [BR-F9-04](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md) states.

## 📚 Features, use cases and business rules

- [📝 UC-F9-04 Run tickets from several machines at once](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md)
- [🔀 FL-F9-01 Two people work the same phase](../../specs/02-functional/f09-team-collaboration/flows/fl-f9-01-two-people-work-the-same-phase.md)
- [📏 BR-F9-04 The start rule holds across every person's open tickets](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md)
- [📏 BR-F5-08 The start rule](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)
- [🗃️ E-F9-03 Claim](../../specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md)
- [📜 D52 Tickets that share only mergeable files run at once](../../specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)
- [📜 D27 Several people work on one project with the tool](../../specs/06-decisions/product/d27-several-people-work-with-the-tool.md)

## 🏗️ Technical pages it builds on

- [🏗️ Git host interface](../../technical/interfaces/git-host.md#operations): `list_pull_requests` lists the pull requests in one state, from which the rule reads the open ones.
- [🏗️ Project-management tool interface](../../technical/interfaces/pm-tool.md#operations): `list_items` lists every item of the board, and each item carries its assignee.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): the layers and folders of `src/hscaffold/` where the start rule sits.

## 🖥️ Screens touched

- ➖ No screen: the refusal is a short text, as UC-F9-04 says, and the view of each person's work belongs to T6.12.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the same fixtures give the same verdicts on Windows, macOS and Linux.
- [🔐 Security](../../specs/05-non-functional/security.md#measure): no token or email is printed or logged, and the refusal names only people and tickets.

## ☑️ Acceptance criteria

1. **Given** two clones and a stand-in host, **when** person A has a ticket open on a folder and person B starts a ticket on the same folder, **then** B's start is refused and names A, the ticket and the shared area or file, and nothing is built. ([📏 BR-F9-04](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), [📝 UC-F9-04](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md))
2. **Given** A has a ticket open, **when** B starts a ticket on another folder whose prerequisites are done, **then** it starts. ([📏 BR-F9-04](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), [📝 UC-F9-04](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md))
3. **Given** A's open pull request changes a file that is not mergeable and is in B's plan, **when** B starts, **then** the file lock names A's pull request. ([📏 BR-F9-04](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), [📝 UC-F9-04](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md))
4. **Given** A's open pull request shares only mergeable files with B's plan, **when** B starts, **then** B's ticket starts. ([📏 BR-F9-04](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), [📝 UC-F9-04](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md))
5. **Given** A's ticket is In review on the board and its pull request is not merged, **when** B starts a ticket that overlaps it, **then** it still counts as open and B's start is refused. ([📏 BR-F9-04](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), [📝 UC-F9-04](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md))
6. **Given** B's ticket depends on A's ticket, which is not merged, **when** B starts it, **then** it waits and the line names A. ([📏 BR-F9-04](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), [📝 UC-F9-04](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md))
7. **Given** the host or the tool is unreachable, **when** a start is attempted, **then** it is refused with the reason, never allowed by guess. ([📏 BR-F9-04](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), [📝 UC-F9-04](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md))
8. **Given** an allowed start, **when** the run starts, **then** the ticket's areas and plan files are published on its item, and if they cannot be written the start is refused. ([📏 BR-F9-04](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), [📝 UC-F9-04](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md))
9. **Given** an overlap with A's ticket, **when** B starts with `--force`, **then** the run starts, the problems are logged and A's item gets a comment. ([📏 BR-F9-04](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), [📝 UC-F9-04](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md))
10. **Given** plain Git with no project-management tool, **when** a ticket is started, **then** only the pull requests it can see are read and the line says that other people's local work is not visible. ([📏 BR-F9-04](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), [📝 UC-F9-04](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md))
11. **Given** the same fixtures on Windows, macOS and Linux, **when** the tests run, **then** the verdicts are the same. ([📏 BR-F9-04](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), [📝 UC-F9-04](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md))

## 🚫 Out of scope

- The claim of a ticket and its conflict screen, see [T6.09](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- Approvals given and recorded by the people named for them, see [T6.11](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- Everyone's work in progress on the terminal, see [T6.12](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).

## 🧐 Assumptions

- UC-F9-04 reads the changed files of every open pull request, but the Git host interface lists no operation that gives them and the pull request model holds none. The plan has to add the smallest read needed to the interface and its adapters, outside the folders of the roadmap row, for the person to approve.
- UC-F9-04 publishes areas and plan files as a comment on the item (Proposed), but the project-management tool interface lists no operation that writes or reads a comment. The same applies: the plan adds the smallest one needed, for the person to approve.
- The publishing as a comment, the refusal when the host or the tool is unreachable and the comment that `--force` leaves are marked Proposed in UC-F9-04 and BR-F9-04, and are followed as written until the owner says otherwise.
- UC-F9-04 caches the result for 30 seconds in a clone (Proposed) and limits a start to two calls per adapter with a page of 100 items. The roadmap row names neither, so no cache is planned, and the call limit is kept as a design note and not as an acceptance criterion.
- The roadmap row lists only the start rule folder and its tests, so the wiring of `--force` and of `hscaffold ticket next` into commands is taken as already built by P5, and only the rule they call changes.
