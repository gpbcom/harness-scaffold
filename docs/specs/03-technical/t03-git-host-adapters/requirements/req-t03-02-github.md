🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🌿 [T3 Git host adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T03-02 GitHub

# 📌 REQ-T03-02 GitHub

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The GitHub adapter must implement [I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) on the GitHub API with the token of the credential store: branches, pull requests, labels, automerge, check status, branch protection read and set, milestones, issue forms and workflows.

## 💭 Why

GitHub is the host of SimpleERP's harness and of the engine's own repository. The adapter is the generalisation of what SimpleERP does through `gh` ([D5](../../../06-decisions/product/d5-git-hosts-of-the-first-release.md)).

## ☑️ Acceptance criteria

1. Given a recorded GitHub API, when the contract suite runs, then the adapter passes it on Windows, macOS and Linux.
2. Given a branch and a title, when a pull request is opened, then it targets the base GitFlow gives, carries the automerge label, and is not opened twice for the same branch ([UC-F6-04](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md)).
3. Given a repository with native auto-merge, when automerge is asked, then it is enabled on the pull request; given one without, then the label is applied and the project's own workflow merges once the checks pass (the pipeline of [REQ-T03-06](../../../03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)).
4. Given a pull request, when its checks are read, then each check is judged by its latest run only.
5. Given a pull request that changes the CI files and a token that cannot merge it, when the label is applied, then the adapter leaves it to a person with a label and a comment that says why (as SimpleERP's `needs-person`).
6. Given a missing or refused token, when a call is made, then the error names the credential (`github`, Proposed) and the way to set it, and never the value.
7. Given the adapter, when `hscaffold doctor` runs, then it reports the scopes the token has against the scopes the adapter needs, which are listed in `docs/technical/` ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).
8. Given `harness.yaml` names a GitHub Enterprise address in `git.site` (Proposed), when a call is made, then it goes to that address.

## 📊 Measure

Contract tests passed: all. Calls of the adapter that read the token anywhere but the store: 0. Time of `open_pull_request` against the recorded API: under 1 second (Proposed).

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5](../../../02-functional/f05-tickets/README.md) (the pull request of each ticket), [F6](../../../02-functional/f06-board-gitflow-and-release/README.md) (GitFlow, branches, release), [F2](../../../02-functional/f02-project-adoption/README.md) (what the host enforces), [F8](../../../02-functional/f08-qa-persona-fleet/README.md) (the QA fleet's pull requests), [F9](../../../02-functional/f09-team-collaboration/README.md) (accounts and approvals).

## 🧪 Tests

`tests/contract/` and `tests/extension/adapter/git/github/` against a recorded GitHub API ([P4](../../../00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md), ticket T4.03). A live smoke test against a throw-away repository is run by hand before a release (Proposed).

## ❓ Open questions

None.

---

⬅️ [REQ-T03-01 One interface for every Git host](req-t03-01-one-interface-for-every-git-host.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T03-03 GitLab](req-t03-03-gitlab.md)
