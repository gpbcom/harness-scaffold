# 🎫 T4.09: GitHub Projects adapter

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T4.09](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12) in [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Phase:** [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Sprint:** [S12](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12), no fixed dates (sprints are ordering groups): Two more hosts and six project-management tools
- **Epic:** [E4.3 Project management](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#epics): the project-management interface and seven adapters

## 🔭 What it delivers

- The GitHub Projects adapter, implementing the project-management interface on the GitHub GraphQL API: a project with one item per phase, epic and ticket, moved between its columns and read back, in `src/hscaffold/adapter/pm/github/project/`, as [REQ-T04-02](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md) states.
- Items backed by issues, each added to the project, titled with its roadmap ID, with its `phase:<id>` labels and its milestone, created once however many times the board is created, as [REQ-T04-02](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md) states.
- The contract suite run against a recorded GitHub GraphQL API, in `tests/contract/pm/github/project/`, on Windows, macOS and Linux, as [I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md#tests) states.
- The token read through the credential store of T4.01, its scopes (the project scope included) listed in `docs/technical/` and checked by `doctor`, as [REQ-T08-05](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T04-02 GitHub Projects](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md)
- [🔌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
- [📌 REQ-T04-01 One interface for every project-management tool](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md)
- [📌 REQ-T04-05 Columns mapped in `harness.yaml`](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)
- [📌 REQ-T04-07 Assignees of the board items](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
- [📌 REQ-T08-05 Least-privilege tokens documented per adapter](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)
- [📜 D6 Project-management tools of the first release](../../specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md)
- [📝 UC-F6-01 Create the board from the roadmap](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)
- [📝 UC-F6-02 Move a card as its ticket progresses](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)
- [🗃️ E-F6-01 Board item](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): the operations the adapter implements, the errors it raises and the contract suite it passes; `github-projects` is its first implementation.
- [⚙️ T4 Project-management adapters](../../specs/03-technical/t04-project-management-adapters/README.md): the capability whose REQ-T04-02 this ticket closes in P4.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/adapter/pm/` holds the adapters, with `github/project/` for GitHub Projects, and an adapter never imports another adapter.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds an adapter and its contract tests, and no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the contract suite passes on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** a recorded GitHub GraphQL API, **when** the contract suite runs, **then** the adapter passes it on Windows, macOS and Linux. ([📌 REQ-T04-02](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
2. **Given** the roadmap, **when** the board is created, **then** a project exists with one issue per phase, epic and ticket, each added to it, titled with its roadmap ID, with its `phase:<id>` labels and its milestone. ([📌 REQ-T04-02](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
3. **Given** a ticket, **when** it is moved, **then** the project's status field gets the column of `project-management.columns` for its state. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
4. **Given** an epic and its tickets, **when** they are linked, **then** the parent link is the tool's own and each prerequisite is a "blocked by" mention. ([📌 REQ-T04-02](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
5. **Given** a column that the project's status field lacks, **when** `doctor` runs, **then** it names the state and the column, and the move does not crash. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
6. **Given** the board is created twice, **when** the second run ends, **then** no issue or project item is duplicated. ([📌 REQ-T04-02](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
7. **Given** the adapter, **when** it reads its token, **then** it uses the credential store of T4.01, its scopes are listed in `docs/technical/` and checked by `doctor`, and a missing token gives an error that names the credential and never its value. ([📌 REQ-T08-05](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md), [📌 REQ-T04-02](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md))
8. **Given** a claimed item, **when** it is moved, **then** its assignee is left as it is. ([📌 REQ-T04-07](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))

## 🚫 Out of scope

- The interface, the contract suite and the "no tool" adapter, see [T4.08](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The credential store the adapter reads its token from, see [T4.01](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The Jira adapter, see [T4.10](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12).
- The Linear, Trello, Notion and Shortcut adapters, see [T4.12 to T4.15](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12).
- The GitLab issues and boards adapter, see [T4.11](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).
- The columns mapped in `harness.yaml` and the moves of cards by the engine, see [P6](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md).

## 🧐 Assumptions

- The roadmap row names no use case or business rule; the requirements, the interface, the decision and the use cases that REQ-T04-02 and the interface cite are linked instead.
- [`docs/technical/`](../../technical/README.md) holds no design page for the project-management adapters; the specification pages of T4 are the technical pages.
- REQ-T04-02, the interface page and REQ-T04-07 are Proposed; the ticket builds them as the roadmap row says.
- The sub-issue parent link where the repository has it, else a task list, the "blocked by" mention and the limit of at most 3 calls per move are Proposed in REQ-T04-02; the most conservative reading (task list as fallback, the limit kept) is taken.
- The roadmap row places the code in `src/hscaffold/adapter/pm/github/project/` and the tests in `tests/contract/pm/github/project/`, while REQ-T04-02 names `tests/adapter/pm/github/project/` as well; the roadmap row is followed.
- The adapter's entry-point name, `github-projects`, comes from the interface page; the roadmap row does not name it.
- Acceptance criterion 8 (the assignee survives a move) is taken from REQ-T04-07 and the interface contract suite, since T4.08 makes assignee operations a Must for every adapter.
- The live smoke test on a throw-away project is run by hand (Proposed) and is not part of this ticket.
