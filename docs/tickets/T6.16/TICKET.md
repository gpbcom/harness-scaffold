# 🎫 T6.16: Open pull requests rebased after a merge

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T6.16](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18) in [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Phase:** [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Sprint:** [S18](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18), no fixed dates (sprints are ordering groups): branches, release, customer issues and teamwork
- **Epic:** [E6.2 GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#epics): publishing, branch verdicts, the release and the customer issue forms, with the release and rebase workflow templates per host

## 🔭 What it delivers

- The generated pipeline rebases every open pull request onto the main development branch after a merge, when `git.rebase-after-merge` is true (Proposed key, false by default), as [REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) states.
- One run per merge, not one per pull request, so that the CI minutes stay low, as [D42](../../specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md) and [REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) state.
- Rebase templates for GitHub and GitLab, in the engine's template folders for each adapter, as the [repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout) places templates, with tests in `tests/extension/adapter/git/rebase/`.
- A host that cannot rebase reports the lack (Proposed), as [REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) states. The host files for Bitbucket stay as they are (Proposed).

## 📚 Features, use cases and business rules

- [📌 REQ-T03-06 The CI pipeline of each host](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md): "Given `git.rebase-after-merge` set to true (Proposed key, false by default), when a pull request is merged into the main development branch, then the generated pipeline rebases every open pull request onto that branch, in one run per merge".
- [📜 D42 CI minutes spent where they find faults](../../specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md): each job runs only when needed, and the rebase runs once per merge to keep the minutes low.
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): "Every new key is optional and defaults to today's behaviour."
- [📜 D56 The engine's data and templates in one conf folder](../../specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md): the templates of an adapter live in `conf/templates/<owner>/`.
- [📏 BR-F6-01 Long-lived branches change only through pull requests](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md): "The main branch and the development branch change only through pull requests".

## 🏗️ Technical pages it builds on

- [🏗️ GitHub adapter](../../technical/adapters/github.md#ci-pipeline): the managed CI workflow, which does not yet hold the rebase of open pull requests (ticket T6.16).
- [🏗️ GitLab adapter](../../technical/adapters/gitlab.md#ci-pipeline): the managed `.gitlab-ci.yml`, which does not yet hold the rebase of open merge requests.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): where the templates of an adapter live.

## 🖥️ Screens touched

- ➖ No screen: the ticket adds generated pipeline files and changes no front end.

## 📊 Budgets touched

- [🎚️ Maintainability](../../specs/05-non-functional/maintainability.md): with no V2 key in `harness.yaml`, every test that passed before passes unchanged, with the same output and exit codes (NFR-MAINT-10).

## ☑️ Acceptance criteria

1. **Given** `git.rebase-after-merge` true on GitHub or GitLab, **when** a pull request is merged into the main development branch, **then** the rendered workflow rebases two stand-in open pull requests onto that branch, in one run for the merge. ([📌 REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [📜 D42](../../specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md))
2. **Given** an open pull request that is already up to date, **when** the rebase run happens, **then** it is skipped. ([📌 REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [📜 D42](../../specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md))
3. **Given** an open pull request that conflicts with the development branch, **when** the rebase run happens, **then** the conflict is reported on the pull request and nothing is forced. ([📌 REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md))
4. **Given** a rendered rebase workflow of GitHub or GitLab, **when** it is checked, **then** it passes its host's own syntax check or schema, and holds no secret. ([📌 REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md))
5. **Given** `git.rebase-after-merge` false or absent, **when** a pipeline is rendered, **then** the pipeline files of T4.07 are unchanged and no rebase workflow exists. ([📌 REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))
6. **Given** a host that cannot rebase, **when** the key is true, **then** the lack is reported. ([📌 REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md))
7. **Given** a rendered rebase workflow, **when** the manifest is read, **then** its file is listed with its hash, and a hand edit is flagged by `hscaffold doctor --drift-only`. ([📌 REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md))
8. **Given** the `default` pack, **when** the existing tests run, **then** they pass unchanged and reproduce today's flow. ([📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- The CI pipeline of each host itself, see [T4.07](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).
- Publishing a branch with its automerge pull request, see [T6.04](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- Branch verdicts, pruning and the rebase of local live branches, see [T6.05](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- The safeguards of projects with images, an API or front ends, see [REQ-T03-08](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md).

## 🧐 Assumptions

- `git.rebase-after-merge` is a Proposed key of REQ-T03-06, false by default. The roadmap row lists no model folder, so the ticket adds the key to the configuration of `git` as needed, keeping the Proposed name and default.
- The roadmap row names template folders under `src/hscaffold/extension/adapter/git/{github,gitlab}/templates/rebases/`. The repository layout and D56 put the templates of an adapter in `src/hscaffold/conf/templates/`, so they go there. The exact folder name is set by the plan.
- The specifications do not say how the pull requests are rebased, with which credential of the host, or how a rebased branch is updated. "Nothing is forced" is read as: a pull request with a conflict is left as it is and only reported. The plan uses the least-privilege way and names the token as the host's own secret.
- "The main development branch" is read as `git.development-branch`.
- GitLab has one managed file, `.gitlab-ci.yml`, and the specifications do not say whether the rebase is a job of that file or a separate file. With the key false or absent, the rendered files stay byte for byte as today.
- Which hosts "cannot do it" is not listed. Bitbucket is treated as such, its files unchanged (Proposed in the roadmap row), and plain Git has no pipeline.
