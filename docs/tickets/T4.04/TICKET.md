# 🎫 T4.04: GitLab adapter

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T4.04](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12) in [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Phase:** [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Sprint:** [S12](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12), no fixed dates (sprints are ordering groups): Two more hosts and six project-management tools
- **Epic:** [E4.2 Git hosts](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#epics): The Git host interface, four adapters, one CI pipeline per host and the pipelines of projects with images, an API or front ends

## 🔭 What it delivers

- The Git host interface implemented on the GitLab API in `src/hscaffold/adapter/git/gitlab/`: merge requests as pull requests, labels, merge when the pipeline succeeds as automerge, pipeline status and protected branches, as [REQ-T03-03 GitLab](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md) states and [I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations) lists.
- The contract suite of T4.02 run against a recorded GitLab API on Windows, macOS and Linux, in `tests/contract/git/host/gitlab/`, as [I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#tests) states.
- The token scopes the adapter needs, documented in `docs/technical/adapters/gitlab.md`, as [REQ-T08-05 Least-privilege tokens documented per adapter](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md) asks.

## 📚 Features, use cases and business rules

- [📌 REQ-T03-03 GitLab](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md)
- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [📜 D5 Git hosts of the first release](../../specs/06-decisions/product/d5-git-hosts-of-the-first-release.md): GitLab is one of the four hosts.
- [📜 D19 Credentials in the OS keyring, overridden by environment variables](../../specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md): the token comes from the store.
- [📌 REQ-T08-05 Least-privilege tokens documented per adapter](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T03-03 GitLab](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md): the statement, the eight acceptance criteria and the tests in `tests/contract/` against a recorded GitLab API.
- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md): the operations, models, errors and degradations the adapter implements.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): places adapters under `adapter/<kind>/<name>/`, which never import another adapter.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a Git host adapter and touches no screen.

## 📊 Budgets touched

- The ticket touches no budget: no page of `docs/specs/05-non-functional/` is given to it.

## ☑️ Acceptance criteria

1. **Given** a recorded GitLab API, **when** the contract suite runs, **then** the adapter passes it on Windows, macOS and Linux. ([📌 REQ-T03-03](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
2. **Given** a branch, **when** a pull request is asked for, **then** a merge request is opened with the same base rule and label, and `get_pull_request` returns the same model as GitHub's. ([📌 REQ-T03-03](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
3. **Given** automerge, **when** it is asked, **then** the merge request is set to merge when the pipeline succeeds. ([📌 REQ-T03-03](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
4. **Given** the checks of a merge request, **when** they are read, **then** the latest pipeline's jobs are the checks. ([📌 REQ-T03-03](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
5. **Given** protected branches, **when** branch protection is read, **then** it returns the same fields as GitHub's (required checks, required approvals, force push, signed commits), and a field GitLab lacks is a reported degradation. ([📌 REQ-T03-03](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
6. **Given** an issue form, **when** forms are written, **then** GitLab's Markdown issue templates stand in, and the loss of the form's fields is reported as a degradation. ([📌 REQ-T03-03](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
7. **Given** `git.site` and `git.repository`, **when** a call is made, **then** it goes to that instance and project, with the GitLab token of the store. ([📌 REQ-T03-03](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md), [📜 D19](../../specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md))
8. **Given** the adapter, **when** `hscaffold doctor` runs, **then** it reports the token scopes it needs, which are documented in `docs/technical/adapters/gitlab.md`. ([📌 REQ-T08-05](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md), [📌 REQ-T03-03](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md))
9. **Given** each operation the adapter returns as a degradation, **when** the documentation and tests are read, **then** it is listed in the adapter's documentation and a test reads the degradation. ([📌 REQ-T03-03](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))

## 🚫 Out of scope

- The Git host interface and its contract suite, see [T4.02](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The credential store the token is read through, see [T4.01](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The GitLab CI pipeline rendered from templates, see [T4.07](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13) and [T4.17](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).
- GitLab issues and boards as a project-management tool, see [T4.11](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13) and [REQ-T04-04](../../specs/03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md).
- The GitHub, Bitbucket and plain Git adapters, see [T4.03](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11), [T4.05](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12) and [T4.06](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).

## 🧐 Assumptions

- The ticket graph gives T4.01 and T4.02 as prerequisites (the sprint before); the `git.site` and `git.repository` keys are Proposed in REQ-T03-03, taken as written, to be confirmed by the owner.
- Criterion 6 (issue templates as a degradation) is Proposed in REQ-T03-03 and taken as written.
- The roadmap row lists no budget and names no page of `docs/specs/05-non-functional/`, so none is claimed.
- Support for gitlab.com and a self-managed instance comes from the statement of REQ-T03-03; the plan places how the instance address is read.
- `docs/technical/adapters/gitlab.md` does not exist yet and is created by this ticket.
