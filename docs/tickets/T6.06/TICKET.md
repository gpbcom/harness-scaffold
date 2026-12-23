# 🎫 T6.06: Release with its changelog and notes

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T6.06](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18) in [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Phase:** [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Sprint:** [S18](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18), no fixed dates (sprints are ordering groups): GitFlow, release and teamwork complete, every command run from the chat
- **Epic:** [E6.2 GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#epics): publishing, branch verdicts, the release and the customer issue forms

## 🔭 What it delivers

- The command `hscaffold release <version>`, which starts the release workflow of the Git host after asking the person to confirm, in `src/hscaffold/command/release.py` and `src/hscaffold/module/board/release/` with tests in `tests/module/board/release/`, as [UC-F6-06 Release a version](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md) and [FL-F6-02 Release a version](../../specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md) state.
- The release flow on the host: every suite runs, then the changelog, the release notes and the test reports are written on `release/<version>`, and automerge merges, tags, publishes and brings the release back to the development branch, as [BR-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md) states, with the release record of [E-F6-03 Release](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md).
- The workflow file of each host (GitHub, GitLab, Bitbucket), rendered from templates beside its adapter, in `src/hscaffold/extension/adapter/git/github/templates/releases/`, `src/hscaffold/extension/adapter/git/gitlab/templates/releases/` and `src/hscaffold/extension/adapter/git/bitbucket/templates/releases/`, managed like any generated file, as [UC-F6-06 Release a version](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md) states under "Files written".
- The command asks the person before it starts, and no agent starts a release, as [REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) states.
- With no host, the command writes the files and says what it did not do, as [UC-F6-06 Release a version](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md) states in its alternative flow A2.

## 📚 Features, use cases and business rules

- [📝 UC-F6-06 Release a version](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md)
- [🔀 FL-F6-02 Release a version](../../specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md)
- [🗃️ E-F6-03 Release](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md)
- [📏 BR-F6-03 A release reaches the main branch by itself](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md)
- [📏 BR-F6-01 Long-lived branches change only through pull requests](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)
- [📌 REQ-T08-04 Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)

## 🏗️ Technical pages it builds on

- [🐙 GitHub adapter](../../technical/adapters/github.md#operations-reserved-to-a-person): `start_workflow` and `create_release` are reserved to a person, and the release job is not yet in the pipeline, which this ticket adds as a template.
- [🦊 GitLab adapter](../../technical/adapters/gitlab.md#ci-pipeline): the release job is listed as not rendered yet, and this ticket renders it beside the adapter.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): the layers and folders of `src/hscaffold/` where the release module, its command and the host templates sit.

## 🖥️ Screens touched

- ➖ No screen: the roadmap row names none, and the use case UC-F6-06 says the command prints a confirmation prompt and one line per job.

## 📊 Budgets touched

- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): the command can run again after a failure and does nothing twice, and a call to the host has a time limit.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the files written are identical on Windows, macOS and Linux, and the tests run on the three.

## ☑️ Acceptance criteria

1. **Given** a sample repository with pull requests merged since the last tag, **when** the release completes on a stand-in host, **then** the changelog groups the merged tickets since the last tag, and the release notes and a test report file exist. ([📏 BR-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md))
2. **Given** the rendered workflow of each host, **when** its syntax is checked, **then** it passes. ([📏 BR-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md))
3. **Given** a failing suite, **when** the release runs, **then** it stops before any tag, no release branch is written and nothing is merged. ([📏 BR-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md))
4. **Given** CI left no report, **when** the files would be written, **then** nothing is written. ([📏 BR-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md))
5. **Given** no Git host, **when** the command runs, **then** it writes the changelog, the notes and the test report locally, says what it did not do, and merges or tags nothing. ([📏 BR-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md))
6. **Given** the person declines the confirmation, or the caller is an agent, **when** the command runs, **then** nothing is started. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md))
7. **Given** a version at or below an existing tag, **when** the command runs, **then** it refuses the version naming the tag it clashes with. ([📏 BR-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md))
8. **Given** the same sample on Windows, macOS and Linux, **when** the tests run, **then** they pass on the three systems and the files written are identical but for line endings set by Git. ([📏 BR-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md))

## 🚫 Out of scope

- Who may release, as a role, and the record of the approval, see [T6.11](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- Publishing a branch with its automerge pull request, see [T6.04](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- Branch verdicts and prune, see [T6.05](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- The rebase of open pull requests after a merge, see [T6.16](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- The skill of the release command in each AI coding tool, see [T6.13](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).

## 🧐 Assumptions

- The options `--yes`, `--follow` and the keys `release.first-version`, `release.notes-dir` and `release.groups` are Proposed in [UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md); the ticket builds only `hscaffold release [<version>]` and `--dry-run`, and takes the defaults the use case gives (`0.1.0` first, `docs/releases`).
- The roadmap row lists no prerequisite of the Git host adapters beyond the sprint before; the workflow templates follow the interface calls the adapter pages name, and no new call is added to the Git host interface.
- The hotfix flow (A4 of the use case) is Proposed and is not built here.
- The role check of [BR-F9-02](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md) belongs to T6.11, so the command here asks only the person's confirmation.
- The Bitbucket workflow follows [REQ-T03-06](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) alone, as no design page of `docs/technical/adapters/` describes Bitbucket releases.
