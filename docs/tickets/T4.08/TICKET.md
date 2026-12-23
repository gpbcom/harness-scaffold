# 🎫 T4.08: Project-management adapter interface

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T4.08](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11) in [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Phase:** [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Sprint:** [S11](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11), no fixed dates (sprints are ordering groups): The keyring and the two interfaces, with GitHub first
- **Epic:** [E4.3 Project management](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#epics): the project-management interface and seven adapters

## 🔭 What it delivers

- The project-management adapter interface, [I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): create the items of phases, epics and tickets, link them, move them between columns and read their state, in `src/hscaffold/adapters/pm/` and `src/hscaffold/models/pm_adapters/`.
- The reading and setting of the assignee of an item, as a Must, as [REQ-T04-07](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) and [D44](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md) state.
- A contract test suite, in `tests/contracts/pm_adapters/`, that every adapter runs and that fails by name on any operation it lacks, the assignee operations included, as [REQ-T04-01](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md) states.
- The "no tool" adapter that leaves the roadmap in files, every call a no-op that says so, as [REQ-T04-06](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md) states, placed in this ticket by the roadmap row.

## 📚 Features, use cases and business rules

- [📌 REQ-T04-01 One interface for every project-management tool](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md)
- [🔌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
- [📌 REQ-T04-06 No tool: the roadmap in files only](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md)
- [📌 REQ-T04-07 Assignees of the board items](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [📜 D6 Project-management tools of the first release](../../specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md)
- [📜 D44 A verified assignee before a ticket is planned or run](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): the operations, the data exchanged, the errors, the versioning and the contract suite.
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md): an adapter is an entry point of the group `hscaffold.pm_tools`, its name is the value of `project-management.tool`.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/adapters/pm/` holds the adapters, an adapter imports the engine's interfaces and never another adapter.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds an interface, its models, the "no tool" adapter and contract tests, and no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the contract suite and the convention tests run on Windows, macOS and Linux.

## ☑️ Acceptance criteria

1. **Given** the interface, **when** it is read, **then** it covers the project and its columns, the creation, update, linking, moving, closing and reading of an item, milestones, assignees and filed issues. ([📌 REQ-T04-01](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md), [🔌 I-T04-01](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md))
2. **Given** a stand-in adapter registered through an entry point, **when** the registry loads, **then** it is found and passes the contract suite. ([📌 REQ-T04-01](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md), [📌 REQ-T01-05](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md))
3. **Given** an adapter that lacks a call, **when** the contract suite runs, **then** it fails and names the operation and the adapter. ([📌 REQ-T04-01](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md))
4. **Given** an adapter that cannot read and set the assignee of an item, **when** the contract suite runs, **then** it fails and names the operation and the adapter. ([📌 REQ-T04-07](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), [📜 D44](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md))
5. **Given** an item that exists already, found by its roadmap ID, **when** it is created again, **then** no second item is made. ([📌 REQ-T04-01](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md))
6. **Given** a claimed item, **when** it is moved, **then** its assignee is left as it is, and a second claim by another account is refused naming the claimant. ([📌 REQ-T04-07](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md))
7. **Given** the "no tool" adapter, **when** the contract suite runs, **then** it passes it with every call a no-op that says so, reported once per run. ([📌 REQ-T04-06](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md))
8. **Given** a tool that lacks a link kind or an operation, **when** the engine calls it, **then** the adapter uses the closest equivalent and reports which, or returns a degradation, and drops nothing silently. ([📌 REQ-T04-01](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md))
9. **Given** a caller of the interface, **when** it is read, **then** it names no tool and asks the registry for `project-management.tool`. ([📌 REQ-T04-01](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md))
10. **Given** the type check, the convention tests and the existing tests, **when** they run on Windows, macOS and Linux, **then** they pass as they are. ([📌 REQ-T04-01](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md), [💻 Platforms](../../specs/05-non-functional/platforms.md))

## 🚫 Out of scope

- The GitHub Projects and Jira adapters, see [T4.09 and T4.10](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12).
- The Linear, Trello, Notion and Shortcut adapters, see [T4.12 to T4.15](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12).
- The GitLab issues and boards adapter, see [T4.11](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).
- The credential store the adapters read their token from, see [T4.01](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The Git host interface, see [T4.02](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The columns mapped in `harness.yaml` and the moves of cards, see [P6](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md).
- The claim of a ticket that uses the assignee, see [P5](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).

## 🧐 Assumptions

- The roadmap row names no use case or business rule; the requirements, the interface and the decisions it cites are linked instead.
- [`docs/technical/`](../../technical/README.md) holds no design page for the project-management interface; the specification pages of T4 are the technical pages.
- The interface page and REQ-T04-01 are Proposed; the ticket builds them as the roadmap row says.
- The interface page places the contract suite in `tests/contracts/pm/` while the roadmap row says `tests/contracts/pm_adapters/`; the roadmap row is followed.
- The "no tool" adapter is placed in this ticket as the roadmap row says (Proposed); its place under `src/hscaffold/adapters/pm/` is not named, so the folder is left to the plan.
- The `Degradation` value and the error names (`SEProjectTool...Error`) are Proposed; they are built as the interface page names them.
- Operations the roadmap row does not list (milestones, labels, filed issues, `remove_label`, accounts) are built as signatures of the interface only, since the page lists them; their adapters come with T4.09 to T4.15.
- The ticket's row also says "the existing tests pass as they are"; this is taken as acceptance criterion 10.
