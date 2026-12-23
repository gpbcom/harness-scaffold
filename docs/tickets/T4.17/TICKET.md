# 🎫 T4.17: Pipelines of projects with images, an API or front ends

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T4.17](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13) in [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Phase:** [🛣️ P4: Git hosts, project management and credentials](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md)
- **Sprint:** [S13](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13), no fixed dates: plain Git, the pipelines and the last tool
- **Epic:** [E4.2 Git hosts](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#epics): the Git host interface, four adapters, one CI pipeline per host and the pipelines of projects with images, an API or front ends

## 🔭 What it delivers

- One image tag per CI run, with its signing retried, in the pipelines of GitHub, GitLab and Bitbucket, as [REQ-T03-08](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md) (criterion 1).
- Playwright run only when a front end, an API document or the stack changed, as [REQ-T03-08](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md) (criterion 2).
- Each `openapi.json` exported under two hash seeds and compared byte for byte, as [REQ-T03-08](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md) (criterion 3).
- A local image scan that forces a fresh package layer, as [REQ-T03-08](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md) (criterion 4).
- Templates in `src/hscaffold/extension/adapter/git/github/templates/`, `src/hscaffold/extension/adapter/git/gitlab/templates/` and `src/hscaffold/extension/adapter/git/bitbucket/templates/`, and tests in `tests/extension/adapter/git/`, as the roadmap row says.

## 📚 Features, use cases and business rules

- [📌 REQ-T03-08: Pipelines of projects with images, an API or front ends](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md)
- [📌 REQ-T03-06: The CI pipeline of each host](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)
- [📌 REQ-T07-03: Overrides merged at every generation](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)
- [📜 D42: CI minutes spent where they find faults](../../specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)

## 🏗️ Technical pages it builds on

- [📌 REQ-T03-08: Pipelines of projects with images, an API or front ends](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md): what the four safeguards must do, and its tests.
- [📌 REQ-T03-06: The CI pipeline of each host](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md): the pipelines of T4.07 that this ticket extends.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds pipeline templates and tests of a command-line engine, and changes no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the tests of the ticket run on the three systems.

## ☑️ Acceptance criteria

1. **Given** a project whose files hold an image build, **when** its pipeline is rendered, **then** each run tags the images it builds with one tag of its own and the signing step is retried before the run fails. ([REQ-T03-08](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md), criterion 1)
2. **Given** a project with front ends and an API document, **when** a change touches none of a front end, an API document or the stack's files, **then** the Playwright job does not run. ([REQ-T03-08](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md), criterion 2, [D42](../../specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md))
3. **Given** an `openapi.json` committed in the project, **when** the pipeline runs, **then** it exports the document twice under two different hash seeds and fails, naming the file, when the exports differ by a byte. ([REQ-T03-08](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md), criterion 3)
4. **Given** a project that scans its images locally, **when** the scan step runs, **then** it builds the package layer afresh. ([REQ-T03-08](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md), criterion 4)
5. **Given** a project with no image, no API document and no front end, **when** its pipeline is rendered, **then** the file is byte for byte the one of T4.07. ([REQ-T03-08](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md), criterion 5, [REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md))
6. **Given** each of GitHub, GitLab and Bitbucket, **when** a pipeline with these steps is rendered, **then** it passes the host's own syntax check, and plain Git has none. ([REQ-T03-08](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md), criterion 6)
7. **Given** a pipeline file with these steps, **when** the manifest is read, **then** it is a managed file with a hash, a drift check and overrides. ([REQ-T03-08](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md), criterion 7, [REQ-T07-03](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md))
8. **Given** a project that sets none of the new keys, **when** it runs, **then** it behaves as today and the existing tests pass unchanged. ([REQ-T03-08](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md), criterion 8, [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))
9. **Given** the tests of the ticket, **when** CI runs, **then** they pass on the three systems. ([💻 Platforms](../../specs/05-non-functional/platforms.md#measure))

## 🚫 Out of scope

- The base pipeline of each host, see [T4.07](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).
- The plain Git adapter, which has no pipeline, see [T4.06](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).

## 🧐 Assumptions

- The roadmap row cites REQ-T03-08 but no use case or business rule, so the acceptance criteria name the requirement's own criteria.
- REQ-T03-08 is still proposed: the tag made of the commit identifier and the run number, up to three signing retries and `PYTHONHASHSEED` for Python projects are "(Proposed)" values, taken as written until the owner confirms them.
- T4.07 is taken as merged, as the roadmap's sprint order gives its pipelines as the base this ticket extends.
- The `docs/technical/adapters/` pages describe the adapters, not the pipelines, so none is linked as a design page.
