# 🎫 T4.02: Git host adapter interface

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T4.02](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11) in [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Phase:** [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Sprint:** [S11](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11), no fixed dates (sprints are ordering groups): The keyring and the two interfaces, with GitHub first
- **Epic:** [E4.2 Git hosts](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#epics): the Git host interface, four adapters, one CI pipeline per host and the pipelines of projects with images, an API or front ends

## 🔭 What it delivers

- The Git host adapter interface, [I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), covering branches, pull requests, labels, automerge, CI status, branch protection and issue forms, in `src/hscaffold/adapters/git/` and `src/hscaffold/models/git_adapters/`.
- The interface registered through the entry points of the registry, group `hscaffold.git_hosts`, as [I-T01-03](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) states.
- A reusable contract test suite, in `tests/contracts/git_hosts/`, that every adapter runs and that fails by name on any operation an adapter lacks, as [REQ-T03-01](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md) states.
- The calls reserved to a person marked apart from the ones an agent may make, as [REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T03-01 One interface for every Git host](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md)
- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [📌 REQ-T08-04 Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [📜 D5 Git hosts of the first release](../../specs/06-decisions/product/d5-git-hosts-of-the-first-release.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md): the operations, the data exchanged, the errors, the versioning and the contract suite in `tests/contracts/`.
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md): an adapter is an entry point of the group `hscaffold.git_hosts`, its name is the value of `git.host`.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `src/hscaffold/adapters/git/` holds the adapters, an adapter imports the engine's interfaces and never another adapter.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds an interface, its models and its contract tests, and no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the contract suite and the convention tests run on Windows, macOS and Linux (NFR-PLAT-09).

## ☑️ Acceptance criteria

1. **Given** the interface, **when** it is read, **then** it covers branches, pull requests, labels, automerge, CI status, branch protection and issue forms. ([📌 REQ-T03-01](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
2. **Given** a stand-in adapter registered by entry point, **when** the registry loads, **then** it is found and passes the contract suite. ([📌 REQ-T03-01](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md), [📌 REQ-T01-05](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md))
3. **Given** an adapter that lacks a call, **when** the contract suite runs, **then** it fails and names the operation and the adapter. ([📌 REQ-T03-01](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md))
4. **Given** the calls reserved to a person, **when** the interface is read, **then** they are marked apart from the ones an agent may make, and an agent's role calling one is refused. ([📌 REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
5. **Given** a host that has no equivalent of an operation, **when** the engine calls it, **then** the adapter returns a reported degradation and never drops it silently. ([📌 REQ-T03-01](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md))
6. **Given** a caller of the interface, **when** it is read, **then** it names no host and asks the registry for `git.host`. ([📌 REQ-T03-01](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md))
7. **Given** the type check and the convention tests, **when** they run on Windows, macOS and Linux, **then** they pass. ([📌 REQ-T03-01](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md), [💻 Platforms](../../specs/05-non-functional/platforms.md))

## 🚫 Out of scope

- The GitHub adapter, see [T4.03](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The GitLab and Bitbucket adapters, see [T4.04 and T4.05](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12).
- The plain Git adapter and the CI pipeline of each host, see [T4.06 and T4.07](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).
- The credential store the adapters read their token from, see [T4.01](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The project-management interface, see [T4.08](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The agents that are refused a reserved call, see [P5](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).

## 🧐 Assumptions

- The roadmap row names no use case or business rule; the requirement, the interface and the decision it cites are linked instead.
- [`docs/technical/`](../../technical/README.md) holds no design page for the Git host interface; the specification pages of T3 are the technical pages.
- The interface page and REQ-T03-01 are Proposed; the ticket builds them as the roadmap row says.
- The interface page places the contract suite in `tests/contracts/git/` while the roadmap row says `tests/contracts/git_hosts/`; the roadmap row is followed.
- The `Degradation` value and the error names (`SEGitHost...Error`) are Proposed; they are built as the interface page names them.
- Which operations are reserved is taken from the interface page: `delete_branch` of a long-lived branch, `merge_pull_request`, `set_branch_protection`, `start_workflow` and `create_release`.
- Operations the roadmap row does not list (accounts, milestones, workflows, releases, pipeline files) are built as signatures of the interface only, since the page lists them; their adapters come with T4.03 to T4.07.
