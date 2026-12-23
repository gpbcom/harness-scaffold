# 🎫 T4.15: Shortcut adapter

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T4.15](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12) in [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Phase:** [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Sprint:** [S12](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12), no fixed dates (sprints are ordering groups): Two more hosts and six project-management tools
- **Epic:** [E4.3 Project management](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#epics): the project-management interface and seven adapters

## 🔭 What it delivers

- The Shortcut adapter, in `src/hscaffold/adapter/pm/shortcut/`: the interface of T4.08 implemented on Shortcut, one story per phase, epic and ticket, moved between its workflow states and read back, as [REQ-T04-11](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md) states.
- A state the workflow does not have, or a move it does not allow, is reported and never a crash, as [I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md#errors) names its errors.
- The contract suite of the interface run against a recorded Shortcut API, in `tests/contract/pm/shortcut/`, including a workflow that forbids a move, as [I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md#tests) states.
- The token read from the credential store of T4.01, with its error naming the credential and never its value, and the item assignees of [REQ-T04-07](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md).
- A project that does not choose Shortcut sees no change, and the existing tests pass as they are ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📚 Features, use cases and business rules

- [📌 REQ-T04-11 Shortcut](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md)
- [📌 REQ-T04-01 One interface for every project-management tool](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md)
- [🔌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
- [📌 REQ-T04-05 Columns mapped in `harness.yaml`](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)
- [📌 REQ-T04-06 No tool: the roadmap in files only](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md)
- [📌 REQ-T04-07 Assignees of the board items](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
- [📌 REQ-T08-05 Least-privilege tokens documented per adapter](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)
- [📏 BR-F6-06 Columns map to each tool's own states](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)
- [📝 UC-F6-01 Create the board from the roadmap](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)
- [📝 UC-F6-02 Move a card as its ticket progresses](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)
- [🗃️ E-F6-01 Board item](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): the operations, the data exchanged, the errors and the contract suite the adapter implements, in `src/hscaffold/adapter/pm/<tool>/`.
- [⚙️ T4 Project-management adapters](../../specs/03-technical/t04-project-management-adapters/README.md): the capability the adapter belongs to.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): an adapter imports the engine's interfaces and never another adapter.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds an adapter and its contract tests, and no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the contract suite passes against the recorded Shortcut API on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** a recorded Shortcut API, **when** the contract suite runs, **then** the adapter passes it on Windows, macOS and Linux. ([📌 REQ-T04-11](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
2. **Given** `project-management.tool: shortcut` and `project-management.project`, **when** the board is created, **then** one story exists per phase, epic and ticket, titled with its roadmap ID, and an item whose title starts with the same ID is returned and not created again. ([📌 REQ-T04-11](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
3. **Given** the links of the ticket graph, **when** they are made, **then** the epic of Shortcut holds its tickets as stories and each prerequisite is a "blocked by" story link. ([📌 REQ-T04-11](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
4. **Given** a phase, **when** it is created, **then** it is an objective or a label of the workspace, whichever it has, and the command reports it. ([📌 REQ-T04-11](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
5. **Given** a ticket and a column of `project-management.columns`, **when** it is moved, **then** the adapter sets the workflow state of the team that carries that name, and reports a state the workflow lacks without crashing. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
6. **Given** a state of the ticket that the Shortcut workflow lacks, **when** `doctor` runs, **then** it names the state and the column or status. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
7. **Given** the people named in `team.people`, **when** an item is assigned, **then** the adapter finds the account from the handle, sets the assignee and reports an account it cannot find. ([📌 REQ-T04-07](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
8. **Given** the credential, **when** a call is made, **then** it is read from the store and never from `harness.yaml`, no token appears in an answer, a log line or an error, and with the token missing the error names the credential and never its value. ([📌 REQ-T08-05](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
9. **Given** a call the tool refuses or rate-limits, **when** it is made, **then** the adapter waits and retries within its limit and raises the errors of the interface. ([📌 REQ-T04-11](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md), [📝 UC-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md))
10. **Given** a project that does not set `project-management.tool` to `shortcut`, **when** it runs, **then** it behaves as today and its existing tests pass unchanged. ([📌 REQ-T04-11](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))

## 🚫 Out of scope

- The project-management interface and its contract suite, see [T4.08](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The credential store the adapter reads its token from, see [T4.01](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The other project-management adapters, see [T4.09, T4.10, T4.12 to T4.14](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12) and [T4.11](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).
- The moves of cards by the workflow, see [P6](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md).
- The claim of a ticket that uses the assignee, see [P5](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).

## 🧐 Assumptions

- The roadmap row names no use case or business rule; those of the board (F6) that REQ-T04-11 cites are linked.
- [`docs/technical/`](../../technical/README.md) holds no Shortcut design page; the specification pages of T4 are the technical pages.
- REQ-T04-11 and the interface page are Proposed; the ticket builds them as the roadmap row says.
- `project-management.project` as the workspace's team or project, the API token of the person as the credential, the objective or label for a phase, and the story links of Shortcut's API for "blocked by" are Proposed in REQ-T04-11 and are to be confirmed against the API.
- The assignee operations of the interface (REQ-T04-07) are built as the interface requires, since the contract suite fails an adapter that lacks them.
- A tool or item type with no assignee field is a degradation, and the claim is written to the ticket's file, as REQ-T04-11 states.
- The "three systems" of the roadmap row are taken as Windows, macOS and Linux.
