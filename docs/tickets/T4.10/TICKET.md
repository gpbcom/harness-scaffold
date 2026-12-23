# 🎫 T4.10: Jira adapter

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T4.10](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12) in [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Phase:** [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Sprint:** [S12](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12), no fixed dates (sprints are ordering groups): Two more hosts and six project-management tools
- **Epic:** [E4.3 Project management](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#epics): the project-management interface and seven adapters

## 🔭 What it delivers

- The Jira adapter, in `src/hscaffold/adapter/pm/jira/`: issues for phases, epics and tickets with their links, moved by transition between the states of the project's workflow, as [REQ-T04-03](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-03-jira.md) states.
- A transition the workflow does not allow is reported and never a crash, as [I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md#errors) names it (`SEProjectToolTransitionError`).
- The contract suite of the interface run against a recorded Jira API, in `tests/contract/pm/jira/`, including a workflow that forbids a transition, as [I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md#tests) states.
- The epic link as the parent and each prerequisite as a "blocked by" issue link, and the account's email and API token read from the credential store, as [REQ-T04-03](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-03-jira.md) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T04-03 Jira](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-03-jira.md)
- [📌 REQ-T04-01 One interface for every project-management tool](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md)
- [🔌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
- [📌 REQ-T04-07 Assignees of the board items](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [📌 REQ-T08-05 Least-privilege tokens documented per adapter](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)
- [📝 UC-F6-01 Create the board from the roadmap](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)
- [📝 UC-F6-02 Move a card as its ticket progresses](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)
- [📏 BR-F6-06 Columns map to each tool's own states](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)
- [🗃️ E-F6-01 Board item](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)
- [📜 D6 Project-management tools of the first release](../../specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): the operations, the data exchanged, the errors and the contract suite the adapter implements, in `src/hscaffold/adapter/pm/<tool>/`, registered in the group `hscaffold.pm_tools` with the name `jira`.
- [⚙️ T4 Project-management adapters](../../specs/03-technical/t04-project-management-adapters/README.md): the capability the adapter belongs to.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): an adapter imports the engine's interfaces and never another adapter.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds an adapter and its contract tests, and no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the contract suite passes against the recorded Jira API on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** a recorded Jira API, **when** the contract suite runs, **then** the adapter passes it on Windows, macOS and Linux. ([📌 REQ-T04-03](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-03-jira.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
2. **Given** `project-management.site` and `project-management.project`, **when** the board is created, **then** one issue exists per phase, epic and ticket in that project, titled with its roadmap ID, and creating an item again makes no second one. ([📌 REQ-T04-03](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-03-jira.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
3. **Given** a project whose issue types have no level above an epic, **when** a phase is created, **then** it is a label and a version of the project and the command reports it. ([📌 REQ-T04-03](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-03-jira.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
4. **Given** a ticket and a column of `project-management.columns`, **when** it is moved, **then** the adapter finds the transition to that status and walks the permitted transitions when it takes several. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
5. **Given** a workflow that forbids a transition, **when** a move needs it, **then** the adapter reports the current status, the target and the transitions allowed, and does not crash. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
6. **Given** a status the workflow lacks, **when** `doctor` runs, **then** it names the state and the status. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
7. **Given** the links of the ticket graph, **when** they are made, **then** the epic link is the parent and each prerequisite a "blocked by" issue link. ([📌 REQ-T04-03](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-03-jira.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
8. **Given** the credentials, **when** a call is made, **then** both are read from the store, no value appears in an answer, a log line or an error, and the token's permissions are documented and checked. ([📌 REQ-T08-05](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))

## 🚫 Out of scope

- The project-management interface and its contract suite, see [T4.08](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The credential store the adapter reads its credentials from, see [T4.01](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The other project-management adapters, see [T4.09, T4.12 to T4.15](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12) and [T4.11](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).
- The columns mapped in `harness.yaml` and the moves of cards by the workflow, see [P6](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md).
- The claim of a ticket that uses the assignee, see [P5](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).

## 🧐 Assumptions

- The roadmap row names no use case or business rule; those of the board (F6) that REQ-T04-03 cites are linked.
- [`docs/technical/`](../../technical/README.md) holds no Jira design page; the specification pages of T4 are the technical pages.
- REQ-T04-03 and the interface page are Proposed; the ticket builds them as the roadmap row says.
- The roadmap row places the tests in `tests/contract/pm/jira/` and REQ-T04-03 also names `tests/adapter/pm/jira/`; the roadmap row is followed.
- The account's email and API token as the credentials, the label and version for a phase without a level above an epic, and Jira Cloud as the only tested edition are Proposed in REQ-T04-03; Jira Data Center is not delivered unless the same suite passes against it.
- The assignee operations of the interface (REQ-T04-07) are built as the interface requires, since the contract suite fails an adapter that lacks them.
- The "three systems" of the roadmap row are taken as Windows, macOS and Linux.
