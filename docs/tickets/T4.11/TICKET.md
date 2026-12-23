# 🎫 T4.11: GitLab issues and boards adapter

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T4.11](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13) in [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Phase:** [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Sprint:** [S13](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13), no fixed dates: Plain Git, the pipelines and the last tool
- **Epic:** [E4.3 Project management](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#epics): the project-management interface and seven adapters

## 🔭 What it delivers

- The GitLab issues and boards adapter, in `src/hscaffold/extension/adapter/pm/gitlab/`, implementing the project-management interface on the GitLab API, as [REQ-T04-04](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md).
- Issues with their labels and links, and a board whose lists follow the mapped columns, as [I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md).
- The contract suite of the adapter, in `tests/contract/pm/gitlab/`, run against a recorded GitLab API on Windows, macOS and Linux.
- The GitLab token of T4.04 shared through the credential store, with the scopes the two GitLab adapters need together documented, as [GitLab adapter](../../technical/adapters/gitlab.md#credential).

## 📚 Features, use cases and business rules

- [📌 REQ-T04-04 GitLab issues and boards](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md)
- [📌 REQ-T04-01 One interface for every project-management tool](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md)
- [📌 REQ-T04-05 Columns mapped in `harness.yaml`](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)
- [📌 REQ-T04-07 Assignees of the board items](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
- [🔌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
- [📌 REQ-T03-03 GitLab](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [📌 REQ-T08-05 Least-privilege tokens documented per adapter](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)
- [📏 BR-F6-06 Columns map to each tool's own states](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)
- [📝 UC-F6-01 Create the board from the roadmap](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)
- [📜 D6 Project-management tools of the first release](../../specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md)
- [📜 D19 Credentials in the OS keyring, overridden by environment variables](../../specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md)

## 🏗️ Technical pages it builds on

- [🏗️ GitLab adapter](../../technical/adapters/gitlab.md#credential): the token `gitlab` of the store that the Git host adapter reads, and that this adapter shares, with the scopes of both.
- [🔌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): the operations, models, errors and contract suite the adapter implements, and the entry point group `hscaffold.pm_tools`.

## 🖥️ Screens touched

- ➖ No screen: the adapter is back-end code with no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the contract suite passes on Windows, macOS and Linux (systems in the CI matrix: 3).

## ☑️ Acceptance criteria

1. **Given** a recorded GitLab API, **when** the contract suite runs, **then** the adapter passes it on Windows, macOS and Linux. ([📌 REQ-T04-04](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
2. **Given** the roadmap, **when** the board is created, **then** one issue exists per phase, epic and ticket, with labels and a milestone per phase, linked parent to child, and a board whose lists are the mapped columns. ([📌 REQ-T04-04](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
3. **Given** a ticket, **when** it is moved, **then** the scoped label of its column replaces the previous one and a Done ticket is closed. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
4. **Given** an instance without epics, **when** a parent link is asked for, **then** the closest link the instance has is used and reported. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
5. **Given** `project-management.site` and `project-management.project` (the project path), **when** a call is made, **then** it goes to that instance and project. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
6. **Given** the GitLab credential, **when** both GitLab adapters run, **then** they read the same entry of the store, and the scopes the two need together are documented. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
7. **Given** a label that is missing on the project, **when** it is needed, **then** the adapter creates it once, and two runs duplicate no item. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))

## 🚫 Out of scope

- The GitLab Git host adapter and its token scopes, see [T4.04](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12).
- The project-management interface and the contract suite it runs, see [T4.08](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The credential store itself, see [T4.01](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- Moving cards from the ticket workflow and the board commands, see [P6](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md).

## 🧐 Assumptions

- The roadmap row names no use case or business rule for this ticket. The acceptance criteria are the seven of REQ-T04-04, and the use case and business rule linked to each are the ones that requirement itself cites (UC-F6-01, BR-F6-06).
- The sprint has no dates, as the roadmap says sprints have none (D33).
- The interface and the credential store (T4.08, T4.01) are taken as already merged, as the ticket graph makes them prerequisites of an earlier sprint.
- The interface, its error names and the `project-management.site` and `.project` keys are marked Proposed in the specifications, so the names may change.
- The GitLab technical page is the Git host adapter's, since no page of `docs/technical/adapters/` exists yet for the project-management adapter, which the ticket creates.
