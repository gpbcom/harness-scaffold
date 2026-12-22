# 🎫 T6.09: Claim a ticket

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T6.09](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17) in [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Phase:** [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Sprint:** [S17](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17), no fixed dates (sprints are ordering groups): the board, the pull request and the claim
- **Epic:** [E6.3 Working as a team](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#epics): the people and their approval roles, the claim of a ticket, the start rule across every person's tickets, approvals by the people named for them, and everyone's work in progress

## 🔭 What it delivers

- A person claims a ticket and the claim is written on the board item through the project-management adapter, so that everyone sees it, in `src/hscaffold/module/board/claim/` and `src/hscaffold/command/claim.py`, as [UC-F9-03](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md) and [E-F9-03](../../specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md) state.
- A second claim on a claimed ticket is refused on the claim conflict screen, which names the holder, as [S-F9-02](../../specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md) and [BR-F9-01](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md) state.
- A ticket handed over to another person, as [UC-F9-06](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md) states.
- A claim left idle released after a set time, as [BR-F9-07](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md) states.
- The assignee carried by the project-management adapters of GitHub, Jira and GitLab (`assign`, `assignee`, `unassign`), in `src/hscaffold/extension/adapter/pm/github/assignee/`, `src/hscaffold/extension/adapter/pm/jira/assignee/` and `src/hscaffold/extension/adapter/pm/gitlab/assignee/`, with tests in `tests/extension/adapter/pm/assignee/` and `tests/module/board/claim/`, as [REQ-T04-07](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) states, and as [the project-management tool interface](../../technical/interfaces/pm-tool.md#operations) lists them.
- The assignee is a verified account, never one inferred from `git config`, as [D44](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md) states.

## 📚 Features, use cases and business rules

- [📝 UC-F9-03 Claim a ticket](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)
- [📝 UC-F9-06 Hand a ticket over to another person](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md)
- [🗃️ E-F9-03 Claim](../../specs/02-functional/f09-team-collaboration/data/e-f9-03-claim.md)
- [🖥️ S-F9-02 Claim conflict](../../specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md)
- [📏 BR-F9-01 One person per ticket at a time](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md)
- [📏 BR-F9-07 A claim left idle is released after a set time](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md)
- [📌 REQ-T04-07 Assignees of the board items](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
- [📜 D44 A verified assignee before a ticket is planned or run](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)

## 🏗️ Technical pages it builds on

- [🏗️ Project-management tool interface](../../technical/interfaces/pm-tool.md#operations): the `assign`, `unassign` and `find_account` operations the claim calls on each adapter.
- [🏗️ GitLab issues and boards adapter](../../technical/adapters/gitlab-issues.md#how-the-board-and-the-items-map-to-gitlab): the assignee of an issue is set by `assign` and removed by `unassign`, and no other write changes it.
- [🏗️ GitHub Projects adapter](../../technical/adapters/github-projects.md#notes): the assignee of an item is never changed by `update_item`, `move_item`, `close_item` or `link`.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): the layers and folders of `src/hscaffold/` where the claim module, the adapters and the command sit.

## 🖥️ Screens touched

- [🖥️ S-F9-02 Claim conflict](../../specs/02-functional/f09-team-collaboration/screens/s-f9-02-claim-conflict.md)

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the same commands give the same outcome on Windows, macOS and Linux, and the tests pass on the three systems.
- [🔐 Security](../../specs/05-non-functional/security.md#measure): no token or email is printed or logged, and an agent never claims for a person.

## ☑️ Acceptance criteria

1. **Given** a stand-in tool for each adapter and a ticket with no claimant, **when** a person claims it, **then** the item names them. ([📏 BR-F9-01](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), [📝 UC-F9-03](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md))
2. **Given** a ticket claimed by one person, **when** a second person claims it, **then** the command exits non-zero, names the first person on the claim conflict screen and leaves the item unchanged. ([📏 BR-F9-01](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), [📝 UC-F9-03](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md))
3. **Given** a ticket claimed by a person, **when** the same person claims it again, **then** nothing changes and the command exits zero. ([📏 BR-F9-01](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), [📝 UC-F9-03](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md))
4. **Given** a ticket claimed by one person, **when** it is handed over to another, **then** the item names the new person. ([📏 BR-F9-01](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), [📝 UC-F9-06](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md))
5. **Given** a claim with no activity for longer than the set idle time, **when** the claims are checked, **then** the claim is released. ([📏 BR-F9-07](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md), [📝 UC-F9-03](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md))
6. **Given** a tool with no assignee, **when** a claim is made, **then** the lack is reported. ([📏 BR-F9-01](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), [📝 UC-F9-03](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md))
7. **Given** an account that is not verified, **when** a claim is made, **then** it is refused, nothing is written and `git config` is never read for it. ([📏 BR-F9-01](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), [📝 UC-F9-03](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md))
8. **Given** the same commands on Windows, macOS and Linux, **when** the tests run, **then** they pass on the three systems. ([📏 BR-F9-01](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md), [📝 UC-F9-03](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md))

## 🚫 Out of scope

- The people and their approval roles, see [T6.08](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- The start rule across every person's tickets, see [T6.10](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- Approvals given and recorded by the people named for them, see [T6.11](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- Everyone's work in progress on the terminal, see [T6.12](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).

## 🧐 Assumptions

- The default idle time of a claim is 7 days, recorded here as an assumption as the roadmap row asks: BR-F9-07 and `team.claim-idle-days` give it as Proposed and nobody has confirmed it.
- The roadmap row lists `src/hscaffold/command/claim.py`, while the use cases write `hscaffold ticket claim`, `handover` and `release` (Proposed); the roadmap row's path is followed and the command names stay Proposed.
- The roadmap row names the adapters of GitHub, Jira and GitLab only; the other project-management adapters and the files-only fallback in `TICKET.md` of UC-F9-03 are not built here.
- The roadmap row says that on a tool with no assignee "the lack is reported"; UC-F9-03 and REQ-T04-07 (Proposed) write the assignee in `TICKET.md` instead. The roadmap row is followed: the lack is reported.
- No design page of `docs/technical/` describes the claim; the adapter and interface pages above are the closest, and the use cases, entity and requirement carry the rules.
