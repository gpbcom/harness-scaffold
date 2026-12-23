# 🎫 T4.14: Notion adapter

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T4.14](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12) in [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Phase:** [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Sprint:** [S12](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12), no fixed dates (sprints are ordering groups): Two more hosts and six project-management tools
- **Epic:** [E4.3 Project management](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#epics): the project-management interface and seven adapters

## 🔭 What it delivers

- The Notion adapter, in `src/hscaffold/adapter/pm/notion/`: the interface of T4.08 implemented on Notion, one page of a database per phase, epic and ticket, moved between its statuses and read back, as [REQ-T04-10](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md) states.
- A status the database does not have is reported and never a crash, as [I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md) names its errors.
- The contract suite of the interface run against a recorded Notion API, in `tests/contract/pm/notion/`, including a workflow that forbids a move, as [REQ-T04-10](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md) states.
- The assignee of a page read and set, as [REQ-T04-07](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) states, and the credentials read from the store of T4.01, never written to a file or a log, as [REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T04-10 Notion](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md)
- [📌 REQ-T04-01 One interface for every project-management tool](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md)
- [🔌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
- [📌 REQ-T04-07 Assignees of the board items](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [📌 REQ-T08-05 Least-privilege tokens documented per adapter](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)
- [📝 UC-F6-01 Create the board from the roadmap](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)
- [📏 BR-F6-06 Columns map to each tool's own states](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)
- [🗃️ E-F6-01 Board item](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)
- [📜 D6 Project-management tools of the first release](../../specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md)
- [📜 D44 A verified assignee before a ticket is planned or run](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): the operations, the data exchanged, the errors and the contract suite the adapter implements, in `src/hscaffold/adapter/pm/<tool>/`.
- [⚙️ T4 Project-management adapters](../../specs/03-technical/t04-project-management-adapters/README.md): the capability the adapter belongs to.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): an adapter imports the engine's interfaces and never another adapter.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds an adapter and its contract tests, and no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the contract suite passes against the recorded Notion API on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** a recorded Notion API, **when** the contract suite runs, **then** the adapter passes it on Windows, macOS and Linux. ([📌 REQ-T04-10](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
2. **Given** `project-management.tool: notion` and `project-management.project`, **when** the board is created, **then** one page exists per phase, epic and ticket, titled with its roadmap ID, and creating an item again makes no second one. ([📌 REQ-T04-10](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
3. **Given** the links of the ticket graph, **when** they are made, **then** the epic is held by a relation property and each prerequisite by a second one, and the closest link used is reported as a degradation. ([📌 REQ-T04-10](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
4. **Given** a ticket and a column of `project-management.columns`, **when** it is moved, **then** the status property of the page is set to the value mapped for that state. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
5. **Given** a status the database does not have, **when** a move needs it, **then** the adapter reports it, names it in `doctor` and does not crash. ([📏 BR-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
6. **Given** a person named in `team.people`, **when** a page is assigned, **then** the adapter sets the assignee, reports an account it cannot find, and treats an item with no assignee field as a degradation. ([📌 REQ-T04-07](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
7. **Given** the credentials, **when** the token is missing, **then** the error names the credential and never its value, and no value appears in an answer, a log line or an error. ([📌 REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))
8. **Given** a project that does not choose Notion, **when** it runs, **then** it sees no change and the existing tests pass as they are. ([📌 REQ-T04-10](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md), [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md))

## 🚫 Out of scope

- The project-management interface and its contract suite, see [T4.08](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The credential store the adapter reads its credentials from, see [T4.01](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The other project-management adapters, see [T4.09, T4.10, T4.12, T4.13 and T4.15](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12) and [T4.11](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).
- The columns mapped in `harness.yaml` and the moves of cards by the workflow, see [P6](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md).
- The claim of a ticket that uses the assignee, see [P5](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).

## 🧐 Assumptions

- The roadmap row names no use case or business rule; those of the board (F6) that REQ-T04-10 cites are linked.
- [`docs/technical/`](../../technical/README.md) holds no Notion design page; the specification pages of T4 are the technical pages.
- REQ-T04-10 and the interface page are Proposed; the ticket builds them as the roadmap row says.
- The credential being the token of an integration the database is shared with, the database named by `project-management.project`, the placement of a phase (a page of kind `phase` or a select value) and the relation properties for links are Proposed in REQ-T04-10; the most conservative reading is taken, and a missing relation property is created only with the person's confirmation.
- The assignee operations of the interface (REQ-T04-07) are built as the interface requires, since the contract suite fails an adapter that lacks them.
- The "three systems" of the roadmap row are taken as Windows, macOS and Linux.
