# 🎫 T6.04: Publish a branch with its automerge pull request

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T6.04](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17) in [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Phase:** [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Sprint:** [S17](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17), no fixed dates (sprints are ordering groups): the board, the pull request and the claim
- **Epic:** [E6.2 GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#epics): publishing, branch verdicts, the release and the customer issue forms

## 🔭 What it delivers

- The command `hscaffold board publish` (name Proposed) pushes the current branch and opens its pull request with the automerge label through the Git host adapter, as [UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md) states. The code is in `src/hscaffold/module/board/publication/` and `src/hscaffold/command/board/publish.py`, with its tests in `tests/module/board/publication/`.
- A refusal, before any push, of the long-lived branches and of any branch name outside the GitFlow prefixes (`feature/`, `bugfix/`, `release/`, `hotfix/`), as [BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) states.
- One pull request per branch: an open one is found and labelled, and no second one is opened, through the operations of [I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations).
- On plain Git, only the push, with the missing pull request reported, as [REQ-T03-05](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md) states.
- The merge is left to the host's automerge once CI passes, never to an agent, as [REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) states.
- The hooks of the generated harness refuse a direct push to the long-lived branches, as [BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) states.

## 📚 Features, use cases and business rules

- [📝 UC-F6-04 Publish a branch with its automerge pull request](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md)
- [📏 BR-F6-01 Long-lived branches change only through pull requests](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)
- [📌 REQ-T03-01 One interface for every Git host](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md)
- [📌 REQ-T03-02 GitHub](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md)
- [📌 REQ-T03-03 GitLab](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md)
- [📌 REQ-T03-04 Bitbucket](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md)
- [📌 REQ-T03-05 Plain Git, with the hosting features off](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)
- [📌 REQ-T08-04 Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [📜 D5 Git hosts of the first release](../../specs/06-decisions/product/d5-git-hosts-of-the-first-release.md)

## 🏗️ Technical pages it builds on

- [🏗️ Git host interface](../../technical/interfaces/git-host.md#long-lived-branches): `push_branch`, `find_pull_request`, `open_pull_request`, `ensure_label`, `label_pull_request` and `enable_automerge`, the refusal of a long-lived branch and the `Degradation` of a host that lacks an operation.
- [🏗️ GitHub adapter](../../technical/adapters/github.md#automerge): how automerge is turned on, the automerge label and the `needs-person` path of a pull request that changes the CI files.
- [🏗️ GitLab adapter](../../technical/adapters/gitlab.md): merge requests, labels and merge when the pipeline succeeds.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): the layers and folders of `src/hscaffold/` where the publication module and the command sit.

## 🖥️ Screens touched

- ➖ No screen: the command prints three lines, and UC-F6-04 gives it no terminal screen.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the calls made against a stand-in host are identical on Windows, macOS and Linux.
- [🔁 Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure): running the command twice leaves one pull request, and a degradation of an adapter is never silent.
- [🔐 Security](../../specs/05-non-functional/security.md#measure): no credential is printed in an output, a log line or an error.

## ☑️ Acceptance criteria

1. **Given** a stand-in host for each of GitHub, GitLab and Bitbucket, **when** a `feature/` branch is published, **then** it is pushed and one pull request is open with the automerge setting, to the development branch, and the command prints the branch, its base and the pull request's address. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md))
2. **Given** a `hotfix/` branch, **when** it is published, **then** its pull request goes to the main branch. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md))
3. **Given** a branch already published, **when** the command runs again, **then** one pull request exists, it carries the automerge label and its address is printed. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md))
4. **Given** the current branch is the main branch, the development branch or `feature/tickets`, **when** the command runs, **then** the exit code is non-zero, the reason is printed and nothing was pushed. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md))
5. **Given** a branch named `wip/x`, **when** the command runs, **then** it is refused before any push. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md))
6. **Given** `git.host: plain`, **when** the command runs, **then** the branch is pushed, the output says there is no pull request, that a person merges the branch into the development branch and what to type, and the exit code is zero. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md))
7. **Given** plain Git with no remote, **when** the command runs, **then** nothing is pushed, the output says so and the exit code is zero. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md))
8. **Given** the push fails, **when** the command runs, **then** it prints the Git message, exits non-zero and makes no pull request call. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md))
9. **Given** the credential is missing or refused after the push, **when** the command runs, **then** it says the branch is pushed and how to set the credential, and prints no secret. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md))
10. **Given** the host refuses the pull request, **when** the command runs, **then** the branch stays pushed and the message quotes the host's reason. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md))
11. **Given** the label cannot be applied, **when** the command runs, **then** the message says the pull request exists but will not merge by itself. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md))
12. **Given** the hooks of the generated harness, **when** a direct push to a long-lived branch is tried, **then** it is refused. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md))
13. **Given** the same stand-in on Windows, macOS and Linux, **when** a branch is published, **then** the calls made are identical and none of them merges the pull request. ([📏 BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [📝 UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md))

## 🚫 Out of scope

- The branch verdicts and the pruning of branches, including the deletion of a merged one, see [T6.05](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- The release workflow and its own pull request, see [T6.06](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- The skill that runs the publish command from the chat, see [T6.13](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- The rebase of open pull requests after a merge, see [T6.16](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- The CI pipeline files of each host, with the automerge job that merges once the checks pass and leaves a draft alone, see [T4.07](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#s13).

## 🧐 Assumptions

- `hscaffold board publish`, its `--title` and `--body-file` options, the automerge label `automerge` by default and the `git.branch-prefixes` key are Proposed (roadmap row, UC-F6-04, BR-F6-01). The Proposed names are followed, and the four GitFlow prefixes of the roadmap row are the default.
- A `release/` branch is accepted, since the roadmap row lists its prefix. UC-F6-04 names only `feature/`, `bugfix/` and `hotfix/` in its preconditions and gives a base for no release branch. Its base is taken to be the main branch, from BR-F6-01 ("only `release/` and `hotfix/` go to the main branch").
- The shared tickets branch refused by UC-F6-04 is `feature/tickets`, as its acceptance criterion 4 names it; no configuration key is stated for it.
- The roadmap row says the generated harness's hooks refuse a direct push, but the ticket's areas in the ticket graph hold no hook folder. The ticket is taken to verify the refusal the generated hooks already give, and to add none, unless the plan finds it missing. How the hooks behave on Windows is open (Q10).
- UC-F6-04 says the ticket commands call the same code at their finish. The roadmap row and areas name no ticket module, so wiring the ticket finish to the publication is not built here.
- The "stand-in host" of the roadmap row is used for GitHub, GitLab and Bitbucket, with no call to a real host.
