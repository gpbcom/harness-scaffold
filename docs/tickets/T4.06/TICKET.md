# 🎫 T4.06: Plain Git adapter

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T4.06](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13) in [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Phase:** [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Sprint:** [S13](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13), no fixed dates (sprints are ordering groups): Plain Git, the pipelines and the last tool
- **Epic:** [E4.2 Git hosts](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#epics): The Git host interface, four adapters, one CI pipeline per host and the pipelines of projects with images, an API or front ends

## 🔭 What it delivers

- The Git host interface implemented with Git alone in `src/hscaffold/adapter/git/plain/`: branches and commits work, as [REQ-T03-05 Plain Git, with the hosting features off](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md) states and [I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations) lists.
- Every hosting call (pull request, label, automerge, check status, branch protection, issue form, workflow) answering `Off` with the feature name, reported once per run, as [I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations) says of plain Git.
- The contract suite of T4.02 run on a local bare repository, with no network, on Windows, macOS and Linux, in `tests/contract/git/host/plain/`, as [I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#tests) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T03-05 Plain Git, with the hosting features off](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)
- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [📜 D5 Git hosts of the first release](../../specs/06-decisions/product/d5-git-hosts-of-the-first-release.md): plain Git is one of the four hosts.
- [📝 UC-F6-04 Publish a branch with its automerge pull request](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md)
- [📝 UC-F5-05 Verify a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)
- [📌 REQ-T03-06 The CI pipeline of each host](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md): none for plain Git.

## 🏗️ Technical pages it builds on

- [📌 REQ-T03-05 Plain Git, with the hosting features off](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md): the statement, the seven acceptance criteria and the tests in `tests/contract/` on a local bare repository, offline.
- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md): the operations, models, errors, the `Degradation` value and `Off` answer the adapter implements, and the entry point group `hscaffold.git_hosts`.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): places adapters under `adapter/<kind>/<name>/`, which never import another adapter.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a Git host adapter and touches no screen.

## 📊 Budgets touched

- The ticket touches no budget: the roadmap row and the specifications give it no measure beyond the contract tests passed and no network connection other than to the Git remote.

## ☑️ Acceptance criteria

1. **Given** a local bare repository, **when** the contract suite runs, **then** the adapter passes it on Windows, macOS and Linux with no network. ([📌 REQ-T03-05](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
2. **Given** `git.host: plain`, **when** a branch is published, **then** it is pushed if a remote exists, and the message says the host has no pull request, that a person merges the branch into the development branch, and what to type. ([📌 REQ-T03-05](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md), [📝 UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md))
3. **Given** any hosting call (pull request, label, automerge, check status, branch protection, issue form, workflow), **when** it is made, **then** the adapter returns the answer "off" with the feature name, and it is reported once per run, not once per call. ([📌 REQ-T03-05](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
4. **Given** no remote, **when** a push is asked, **then** nothing is pushed and the message says so, with exit 0. ([📌 REQ-T03-05](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md))
5. **Given** plain Git, **when** the done check of a ticket runs, **then** it works from Git alone: the base is read from the repository and the merge is detected with Git. ([📌 REQ-T03-05](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md))
6. **Given** plain Git, **when** the pipeline files are asked for, **then** there are none. ([📌 REQ-T03-05](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md), [📌 REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md))
7. **Given** the contract suite, **when** it runs, **then** every hosting call answers "off" and the adapter opens no network connection other than to the Git remote. ([📌 REQ-T03-05](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md))

## 🚫 Out of scope

- The Git host interface and its contract suite, see [T4.02](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The `hscaffold doctor` listing of hosting features as off by choice and the `board publish` command, which the roadmap gives to no row of this ticket, see [P6](../../specs/00-vision/roadmap/phases/README.md).
- The CI pipeline files of the other hosts, see [T4.07](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).
- The GitHub, GitLab and Bitbucket adapters, see [T4.03](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11), [T4.04](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12) and [T4.05](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12).

## 🧐 Assumptions

- The roadmap row names no documentation page for this adapter (T4.03 and T4.04 list `docs/technical/adapters/<host>.md`); none is delivered here.
- The `Degradation` value and the `Off` answer are Proposed in I-T03-01, taken as written, to be confirmed by the owner.
- REQ-T03-05 criteria 2 and 5 (the `board publish` message and the `doctor` listing) belong to commands of later phases; this ticket delivers the adapter answers they read, and the contract tests of its roadmap row.
- Prerequisites per the ticket graph are the tickets of the sprint before S13 (T4.01 to T4.05 and others of S12); the interface is T4.02.
- No budget page of `docs/specs/05-non-functional/` is named for this ticket, so none is claimed.
