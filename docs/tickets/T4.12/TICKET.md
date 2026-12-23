# 🎫 T4.12: Linear adapter

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T4.12](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12) in [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Phase:** [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Sprint:** [S12](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12), no fixed dates (sprints are ordering groups): Two more hosts and six project-management tools
- **Epic:** [E4.3 Project management](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#epics): the project-management interface and seven adapters

## 🔭 What it delivers

- The Linear adapter, in `src/hscaffold/adapter/pm/linear/`: the interface of T4.08 implemented on Linear, one item per phase, epic and ticket, moved between its states and read back, as [REQ-T04-08](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md) states.
- A state the workspace does not have, or a move the workflow does not allow, is reported and never a crash, as [I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md#errors) names it.
- The contract suite of the interface run against a recorded Linear API, in `tests/contract/pm/linear/`, including a workflow that forbids a move, as [I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md#tests) states.
- The item assignees, read and set, as [REQ-T04-07](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) states, and the token read from the credential store of T4.01, never its value in an answer, a log line or an error.

## 📚 Features, use cases and business rules

- [📌 REQ-T04-08 Linear](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md)
- [📌 REQ-T04-07 Assignees of the board items](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
- [📌 REQ-T04-05 Columns mapped in harness.yaml](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)
- [🔌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
- [📌 REQ-T08-05 Least-privilege tokens documented per adapter](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)
- [📝 UC-F6-01 Create the board from the roadmap](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)
- [📝 UC-F6-02 Move a card as its ticket progresses](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)
- [📏 BR-F6-06 Columns map to each tool's own states](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)
- [🗃️ E-F6-01 Board item](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): the operations, the data exchanged, the errors and the contract suite the adapter implements, in `src/hscaffold/adapter/pm/<tool>/`, registered in the group `hscaffold.pm_tools` with the name `linear`.
- [⚙️ T4 Project-management adapters](../../specs/03-technical/t04-project-management-adapters/README.md): the capability the adapter belongs to.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): an adapter imports the engine's interfaces and never another adapter.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds an adapter and its contract tests, and no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the contract suite passes against the recorded Linear API on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** a recorded Linear API, **when** the contract suite runs, **then** the adapter passes it on Windows, macOS and Linux. ([📌 REQ-T04-08](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
2. **Given** `project-management.tool: linear` and `project-management.project`, **when** the board is created, **then** one item exists per phase, epic and ticket, titled with its roadmap ID, and creating an item again makes no second one. ([📌 REQ-T04-08](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
3. **Given** the links of the ticket graph, **when** they are made, **then** the epic is the parent issue of its tickets and each prerequisite is a "blocked by" relation. ([📌 REQ-T04-08](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
4. **Given** a ticket and a column of `project-management.columns`, **when** it is moved, **then** the adapter sets the workflow state of the team that carries that name. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
5. **Given** a state the workspace does not have, **when** a move needs it, **then** the adapter reports it and does not crash. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
6. **Given** a state of the ticket that the Linear workflow lacks, **when** `doctor` runs, **then** it names the state and the column or status. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
7. **Given** the people named in `team.people`, **when** an item is assigned, **then** the adapter finds the account from the handle, sets the assignee, reports an account it cannot find, and leaves the assignee as it is when the item is moved. ([📌 REQ-T04-07](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
8. **Given** the token missing from the store, **when** a call is made, **then** the error names the credential and never its value, and no token appears in an answer, a log line or an error. ([📌 REQ-T08-05](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
9. **Given** a project that does not choose Linear, **when** it runs, **then** it behaves as today and the existing tests pass as they are. ([📌 REQ-T04-08](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))

## 🚫 Out of scope

- The project-management interface and its contract suite, see [T4.08](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The credential store the adapter reads its token from, see [T4.01](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The other project-management adapters, see [T4.09, T4.10, T4.13 to T4.15](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12) and [T4.11](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).
- The columns mapped in `harness.yaml` and the moves of cards by the workflow, see [P6](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md).
- The claim of a ticket that uses the assignee, see [P5](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).

## 🧐 Assumptions

- The roadmap row names no use case or business rule; those of the board (F6) that REQ-T04-08 and the interface cite are linked.
- [`docs/technical/`](../../technical/README.md) holds no Linear design page; the specification pages of T4 are the technical pages.
- REQ-T04-08 and the interface page are Proposed; the ticket builds them as the roadmap row says.
- The team key as `project-management.project`, the parent and relation features of Linear's API, a phase as a Linear project or a label, and the API key or OAuth token as the credential are Proposed in REQ-T04-08; the most conservative reading is built and reported.
- The assignee operations of the interface (REQ-T04-07) are built as the interface requires, since the contract suite fails an adapter that lacks them.
- The "three systems" of the roadmap row are taken as Windows, macOS and Linux.
