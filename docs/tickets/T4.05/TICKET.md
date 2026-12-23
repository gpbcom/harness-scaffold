# 🎫 T4.05: Bitbucket adapter

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T4.05](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12) in [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Phase:** [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Sprint:** [S12](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12), no fixed dates (sprints are ordering groups): Two more hosts and six project-management tools
- **Epic:** [E4.2 Git hosts](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#epics): The Git host interface, four adapters, one CI pipeline per host and the pipelines of projects with images, an API or front ends

## 🔭 What it delivers

- The Git host interface implemented on the Bitbucket API in `src/hscaffold/adapter/git/bitbucket/`: pull requests, automerge as the host allows it, build status and branch restrictions, as [REQ-T03-04 Bitbucket](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md) states and [I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations) lists.
- What Bitbucket lacks (a label on a pull request, an issue form) returned as a `Degradation` a test can read, never dropped silently, as [I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations) says of every operation a host cannot do.
- The contract suite of T4.02 run against a recorded Bitbucket API on Windows, macOS and Linux, in `tests/contract/git/host/bitbucket/`, as [I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#tests) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T03-04 Bitbucket](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md)
- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [📜 D5 Git hosts of the first release](../../specs/06-decisions/product/d5-git-hosts-of-the-first-release.md): Bitbucket is one of the four hosts.
- [📌 REQ-T08-05 Least-privilege tokens documented per adapter](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T03-04 Bitbucket](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md): the statement, the seven acceptance criteria and the tests in `tests/contract/` against a recorded Bitbucket API.
- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md): the operations, models, errors and `Degradation` value the adapter implements, and the entry point group `hscaffold.git_hosts`.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): places adapters under `adapter/<kind>/<name>/`, which never import another adapter.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a Git host adapter and touches no screen.

## 📊 Budgets touched

- The ticket touches no budget: the roadmap row and the specifications give it no measure beyond the contract tests passed.

## ☑️ Acceptance criteria

1. **Given** a recorded Bitbucket API, **when** the contract suite runs, **then** the adapter passes it on Windows, macOS and Linux. ([📌 REQ-T03-04](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
2. **Given** a branch, **when** a pull request is asked for, **then** one is opened from it to the base GitFlow gives, and is not opened twice. ([📌 REQ-T03-04](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
3. **Given** automerge, **when** the host has a native way, **then** the adapter uses it, and when it has none, **then** the adapter returns a degradation that names the mechanism left. ([📌 REQ-T03-04](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
4. **Given** a call Bitbucket cannot do (a label on a pull request, an issue form), **when** the engine makes it, **then** the adapter returns a reported degradation that a test reads, and nothing is silently skipped. ([📌 REQ-T03-04](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md), [📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md))
5. **Given** build statuses, **when** checks are read, **then** the latest status of each build is the check. ([📌 REQ-T03-04](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
6. **Given** branch restrictions, **when** branch protection is read, **then** they map to the fields of the interface, and a restriction with no field is listed in `notes`. ([📌 REQ-T03-04](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
7. **Given** the adapter, **when** `doctor` runs, **then** it reports the token or app password scopes it needs against the ones it has. ([📌 REQ-T08-05](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md), [📌 REQ-T03-04](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md))

## 🚫 Out of scope

- The Git host interface and its contract suite, see [T4.02](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The credential store the token is read through, see [T4.01](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The Bitbucket Pipelines file rendered from templates, see [T4.07](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13) and [T4.17](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).
- The GitHub, GitLab and plain Git adapters, see [T4.03](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11), [T4.04](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12) and [T4.06](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).

## 🧐 Assumptions

- The roadmap row names no documentation page for this adapter (T4.03 and T4.04 list `docs/technical/adapters/<host>.md`); none is delivered here, though REQ-T03-04's measure says the operations the adapter cannot do are named in its documentation.
- The roadmap cites REQ-T05-07 as the model for reporting a degradation, marked Proposed; the degradation of automerge (criterion 3) and the `notes` field (criterion 6) are Proposed in REQ-T03-04, taken as written, to be confirmed by the owner.
- Prerequisites per the ticket graph are T4.01 and T4.02; the token name and `check_access()` scopes follow the store of T4.01 and are not invented here.
- No budget page of `docs/specs/05-non-functional/` is named for this ticket, so none is claimed.
