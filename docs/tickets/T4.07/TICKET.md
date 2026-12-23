# 🎫 T4.07: CI pipeline per Git host

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T4.07](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13) in [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Phase:** [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Sprint:** [S13](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13), no fixed dates: plain Git, the pipelines and the last tool
- **Epic:** [E4.2 Git hosts](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#epics): the Git host interface, four adapters, one CI pipeline per host and the pipelines of projects with images, an API or front ends

## 🔭 What it delivers

- The pipeline file of each host, rendered from templates that live beside its adapter and registered as managed files: GitHub Actions, GitLab CI and Bitbucket Pipelines, and none for plain Git, as [REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md).
- Each pipeline runs the checks of the language packs, as [REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) (criterion 3).
- Templates in `src/hscaffold/extension/adapter/git/github/templates/`, `src/hscaffold/extension/adapter/git/gitlab/templates/` and `src/hscaffold/extension/adapter/git/bitbucket/templates/`, and tests in `tests/extension/adapter/git/`, as the roadmap row says.

## 📚 Features, use cases and business rules

- [📌 REQ-T03-06: The CI pipeline of each host](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)
- [📌 REQ-T07-04: Drift check](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md)
- [📜 D15: Managed files plus overrides](../../specs/06-decisions/product/d15-managed-files-plus-overrides.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T03-01: Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md): the adapters beside which the pipeline templates live.
- [⚙️ T7 Templates and managed files](../../specs/03-technical/t07-templates-and-managed-files/README.md): the templates and the manifest the pipeline files are registered in.
- [📌 REQ-T03-06: The CI pipeline of each host](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md): what each pipeline must do.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds templates and tests of a command-line engine, and changes no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the tests of the ticket run on the three systems.

## ☑️ Acceptance criteria

1. **Given** `git.host: github`, `gitlab` or `bitbucket`, **when** a pipeline is rendered, **then** it passes its host's own syntax check or schema. ([REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), criterion 4)
2. **Given** `git.host: plain`, **when** the files are generated, **then** no pipeline file is written. ([REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), criterion 2)
3. **Given** a rendered pipeline, **when** the manifest is read, **then** the file is listed with its hash. ([REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), criterion 5)
4. **Given** a rendered pipeline edited by hand, **when** the drift check runs, **then** the file is flagged as drifted. ([REQ-T07-04](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md), [D15](../../specs/06-decisions/product/d15-managed-files-plus-overrides.md))
5. **Given** the languages of `harness.yaml`, **when** a pipeline is rendered, **then** it runs the checks of each language pack. ([REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), criterion 3)
6. **Given** the tests of the ticket, **when** CI runs, **then** they pass on the three systems. ([💻 Platforms](../../specs/05-non-functional/platforms.md#measure))

## 🚫 Out of scope

- The rebase of open pull requests after a merge, see [T6.16](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md).
- The pipelines of projects with images, an API or front ends, see [T4.17](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).
- The plain Git adapter itself, see [T4.06](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).

## 🧐 Assumptions

- The roadmap row cites REQ-T03-06 but no use case or business rule, so the acceptance criteria name the requirement's own criteria and D15.
- Criterion 3 of REQ-T03-06 carries "only for what changed" as Proposed: it is left out of this ticket.
- Criteria 6 to 9 of REQ-T03-06 (overrides, secrets, rebase) are not named in the roadmap's "done when": they are left out, the rebase being T6.16.
- The roadmap names the P1 managed files and the P2 packs as prerequisites, and their interfaces are taken as settled by their own tickets.
- The `docs/technical/adapters/` pages describe the adapters, not the pipelines, so none is linked as a design page.
