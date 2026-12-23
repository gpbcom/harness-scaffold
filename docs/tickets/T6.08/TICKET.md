# 🎫 T6.08: People and their approval roles

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T6.08](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17) in [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Phase:** [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Sprint:** [S17](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17), no fixed dates (sprints are ordering groups): the board, the pull request and the claim
- **Epic:** [E6.3 Working as a team](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#epics): the people and their approval roles, the claim of a ticket, the start rule across every person's tickets, approvals by the people named for them, and everyone's work in progress

## 🔭 What it delivers

- The people of the project and the roles that approve plans, code and releases, named in the shared configuration and validated when it is read, as [E-F9-01](../../specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md) and [E-F9-02](../../specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md) state. The code is in `src/hscaffold/core/config/people/`, with its tests in `tests/core/config/people/`. The key names of the configuration are set in the ticket (Proposed).
- Each person matched to their Git host account through the adapter: `src/hscaffold/extension/adapter/git/github/account/`, `src/hscaffold/extension/adapter/git/gitlab/reader/`, `src/hscaffold/extension/adapter/git/bitbucket/reader/` and `src/hscaffold/extension/adapter/git/plain/account/`, with tests in `tests/extension/adapter/git/account/`, as [REQ-T03-07](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md) states.
- The newcomer's path: install, store their own credentials and be ready with `hscaffold doctor`, which lists each person with their roles (`src/hscaffold/module/lifecycle/doctor/`), as [FL-F9-02](../../specs/02-functional/f09-team-collaboration/flows/fl-f9-02-a-newcomer-joins-the-project.md) and [UC-F9-02](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md) state.
- The shared configuration changes only through a pull request, and credentials and personal settings stay out of it, as [UC-F9-08](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md) states.
- The accounts are the verified ones of the host, never read from `git config`. On plain Git, a person with no account is asked once and `hscaffold whoami --set` (Proposed) records the answer, in `src/hscaffold/command/whoami.py`, as [D44](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md) states.

## 📚 Features, use cases and business rules

- [📝 UC-F9-01 Name the people of the project and their roles](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md)
- [📝 UC-F9-02 Join a project already on the harness](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md)
- [📝 UC-F9-08 Change the shared configuration through a pull request](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md)
- [🔀 FL-F9-02 A newcomer joins the project](../../specs/02-functional/f09-team-collaboration/flows/fl-f9-02-a-newcomer-joins-the-project.md)
- [🗃️ E-F9-01 Person](../../specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md)
- [🗃️ E-F9-02 Role](../../specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md)
- [🗃️ E-F9-05 Personal settings](../../specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md)
- [📏 BR-F9-05 The shared configuration changes only through a pull request](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md)
- [📏 BR-F9-06 Each person keeps their own credentials and personal settings](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md)
- [📌 REQ-T03-07 The person behind each account](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md)
- [📜 D44 A verified assignee before a ticket is planned or run](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
- [📜 D27 Several people work on one project with the tool](../../specs/06-decisions/product/d27-several-people-work-with-the-tool.md)

## 🏗️ Technical pages it builds on

- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): the layers and folders of `src/hscaffold/` where the people model, the adapters, the command and `doctor` sit.
- [🐙 GitHub adapter](../../technical/adapters/github.md#capabilities): its `accounts` capability (`current_account`, `find_account`, `approvals`), which the GitHub account code of this ticket serves.
- [🦊 GitLab adapter](../../technical/adapters/gitlab.md#what-hscaffold-doctor-reports): `doctor` reads the account of the token from the host, as the person lines of this ticket do.

## 🖥️ Screens touched

- ➖ No screen: the roadmap row names none, and `hscaffold doctor` prints its report with the existing terminal kit (the doctor report with a team block is named by UC-F9-02, linked above, Proposed).

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the roadmap row asks the tests to pass on three systems, and the YAML written is identical on each.
- [🔐 Security](../../specs/05-non-functional/security.md#measure): credentials and personal settings are never in the shared configuration, and no token is printed or logged.

## ☑️ Acceptance criteria

1. **Given** a sample project with two people, each matched to an account of a stand-in host, **when** `hscaffold doctor` runs, **then** it lists both with their roles. ([📏 BR-F9-06](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), [📝 UC-F9-02](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md))
2. **Given** a person who names an account the stand-in host does not know, **when** the configuration is read, **then** the person is refused with the line. ([📏 BR-F9-05](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md), [📝 UC-F9-01](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md))
3. **Given** a person who names a role that does not exist, **when** the configuration is read, **then** the person is refused with the line. ([📏 BR-F9-05](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md), [📝 UC-F9-01](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md))
4. **Given** the shared configuration, **when** it is read, **then** it holds no credential and no personal setting. ([📏 BR-F9-06](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), [📝 UC-F9-08](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md))
5. **Given** plain Git with no account, **when** the person is asked once, **then** `hscaffold whoami --set` records the answer and `git config` is never read for it. ([📏 BR-F9-06](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), [📝 UC-F9-02](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md))
6. **Given** a valid token stored for an account that is not in `team.people`, **when** `doctor` runs, **then** it says so. ([📏 BR-F9-06](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), [📝 UC-F9-02](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md))
7. **Given** the same project on Windows, macOS and Linux, **when** the tests run, **then** they pass on the three systems. ([📏 BR-F9-05](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md), [📝 UC-F9-01](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md))

## 🚫 Out of scope

- Claiming a ticket and the assignee of the board items, see [T6.09](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- The start rule across every person's tickets, see [T6.10](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- Approvals given and recorded by the people named for them, see [T6.11](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- Everyone's work in progress on the terminal, see [T6.12](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).

## 🧐 Assumptions

- The key names of the configuration (`team.people`, `team.roles`, `team.approvers`, `team.me`) and the command `hscaffold whoami --set` are Proposed in the specifications; the ticket sets them as the roadmap row says.
- The `hscaffold team add`, `remove`, `list` and `init` commands of [UC-F9-01](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md) are Proposed and are not named in the roadmap row, so they are not built here; the people are edited in the configuration.
- The roadmap row lists `src/hscaffold/command/whoami.py`, while the use cases write `hscaffold team whoami` (Proposed); the roadmap row is followed.
- No design page of `docs/technical/` describes the people model; the adapter pages above are the closest ones, and the requirement and entities carry the rules.
- The roadmap row lists no Bitbucket page under `docs/technical/`; the Bitbucket reader follows REQ-T03-07 alone.
