# 🎫 T4.03: GitHub adapter

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T4.03](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11) in [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Phase:** [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Sprint:** [S11](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11), no fixed dates (sprints are ordering groups): The keyring and the two interfaces, with GitHub first
- **Epic:** [E4.2 Git hosts](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#epics): The Git host interface, four adapters, one CI pipeline per host and the pipelines of projects with images, an API or front ends

## 🔭 What it delivers

- The Git host interface implemented on the GitHub API in `src/hscaffold/adapter/git/github/`, with the token of the credential store: branches, pull requests, labels, automerge, check status, branch protection read and set, and issue forms written, as [REQ-T03-02 GitHub](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md) states and [I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations) lists.
- The contract suite of T4.02 run against a recorded GitHub API on Windows, macOS and Linux, in `tests/contract/git/host/github/`, as [I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#tests) states.
- An error that names the credential and never its value when the token is missing, as [I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#errors) lists.
- The token scopes the adapter needs, listed in `docs/technical/adapters/github.md`, as [REQ-T08-05 Least-privilege tokens documented per adapter](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md) asks.

## 📚 Features, use cases and business rules

- [📌 REQ-T03-02 GitHub](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md)
- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [📜 D5 Git hosts of the first release](../../specs/06-decisions/product/d5-git-hosts-of-the-first-release.md): GitHub is one of the four hosts.
- [📜 D19 Credentials in the OS keyring, overridden by environment variables](../../specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md): the token comes from the store.
- [📌 REQ-T08-03 No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [📌 REQ-T08-04 Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [📌 REQ-T08-05 Least-privilege tokens documented per adapter](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T03-02 GitHub](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md): the statement, the eight acceptance criteria and the tests in `tests/contract/` and `tests/adapter/git/github/` against a recorded GitHub API.
- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md): the operations, models, errors and `Degradation` value the adapter implements, and the entry point group `hscaffold.git_hosts`.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): places adapters under `adapter/<kind>/<name>/`, which never import another adapter.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a Git host adapter and touches no screen.

## 📊 Budgets touched

- The ticket touches no budget: no page of `docs/specs/05-non-functional/` is given to it. The one-second time of `open_pull_request` is a Proposed measure of REQ-T03-02.

## ☑️ Acceptance criteria

1. **Given** a recorded GitHub API, **when** the contract suite runs, **then** the adapter passes it on Windows, macOS and Linux. ([📌 REQ-T03-02](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
2. **Given** a branch and a title, **when** a pull request is opened, **then** it targets the base GitFlow gives, carries the automerge label, and is not opened twice for the same branch. ([📌 REQ-T03-02](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
3. **Given** a repository with native auto-merge, **when** automerge is asked, **then** it is enabled on the pull request, and **given** one without, **then** the label is applied and the project's own workflow merges once the checks pass. ([📌 REQ-T03-02](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
4. **Given** a pull request, **when** its checks are read, **then** each check is judged by its latest run only. ([📌 REQ-T03-02](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
5. **Given** a pull request that changes the CI files and a token that cannot merge it, **when** the label is applied, **then** the adapter leaves it to a person with a label and a comment that says why. ([📌 REQ-T03-02](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
6. **Given** a missing or refused token, **when** a call is made, **then** the error names the credential and the way to set it, and never the value. ([📌 REQ-T03-02](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md), [📌 REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md))
7. **Given** the adapter, **when** `hscaffold doctor` runs, **then** it reports the scopes the token has against the scopes the adapter needs, which are listed in `docs/technical/adapters/github.md`. ([📌 REQ-T08-05](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md), [📌 REQ-T03-02](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md))
8. **Given** `harness.yaml` names a GitHub Enterprise address in `git.site`, **when** a call is made, **then** it goes to that address. ([📌 REQ-T03-02](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))
9. **Given** an operation reserved to a person, **when** an agent's role calls it, **then** the adapter refuses it and the refusal is logged. ([📌 REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md), [🔌 I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md))

## 🚫 Out of scope

- The Git host interface and its contract suite, see [T4.02](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The credential store the token is read through, see [T4.01](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s11).
- The GitHub Actions pipeline rendered from templates, see [T4.07](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13) and [T4.17](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).
- GitHub Projects as a project-management tool, see [T4.09](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12).
- The GitLab, Bitbucket and plain Git adapters, see [T4.04](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12), [T4.05](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s12) and [T4.06](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).

## 🧐 Assumptions

- The ticket graph gives T4.01 and T4.02 as prerequisites; the credential name `github` and the `git.site` key are Proposed in REQ-T03-02, taken as written, to be confirmed by the owner.
- The roadmap row lists labels, automerge, check status, branch protection and issue forms; milestones and workflows of REQ-T03-02's statement are not in the row, so they are taken as part of the interface and left to the plan to place.
- The one-second time of `open_pull_request` is Proposed, and no budget page is named for this ticket, so none is claimed.
- Criterion 9 comes from the reserved operations of the interface and REQ-T08-04, which the roadmap row of T4.02 marks apart; the adapter is assumed to refuse them in its own code, as the contract suite expects.
- `docs/technical/adapters/github.md` does not exist yet and is created by this ticket.
