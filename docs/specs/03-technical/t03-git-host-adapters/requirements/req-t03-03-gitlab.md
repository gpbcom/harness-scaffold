🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🌿 [T3 Git host adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T03-03 GitLab

# 📌 REQ-T03-03 GitLab

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The GitLab adapter must implement [I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) on the GitLab API: merge requests as pull requests, labels, merge when the pipeline succeeds as automerge, pipeline status and protected branches, for gitlab.com and a self-managed instance.

## 💭 Why

[D5](../../../06-decisions/product/d5-git-hosts-of-the-first-release.md) makes GitLab one of the four hosts. GitLab's own words differ (merge request, pipeline, protected branch), and the adapter hides them behind the interface.

## ☑️ Acceptance criteria

1. Given a recorded GitLab API, when the contract suite runs, then the adapter passes it on Windows, macOS and Linux.
2. Given a branch, when a pull request is asked for, then a merge request is opened with the same base rule and label, and `get_pull_request` returns the same model as GitHub's.
3. Given automerge, when it is asked, then the merge request is set to merge when the pipeline succeeds.
4. Given the checks of a merge request, when they are read, then the latest pipeline's jobs are the checks.
5. Given protected branches, when branch protection is read, then it returns the same fields as GitHub's (required checks, required approvals, force push, signed commits), and a field GitLab lacks is a reported degradation.
6. Given an issue form, when forms are written, then GitLab's issue templates in Markdown stand in, and the loss of the form's fields is reported as a degradation (Proposed).
7. Given `git.site` and `git.repository` (Proposed keys), when a call is made, then it goes to that instance and project; the credential is the GitLab token of the store, shared with the GitLab project-management adapter ([REQ-T04-04](../../../03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md)).
8. Given the adapter, when `doctor` runs, then it reports the token scopes it needs, documented in `docs/technical/` ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).

## 📊 Measure

Contract tests passed: all. Operations returned as degradations are listed in the adapter's documentation, and each has a test that reads the degradation.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5](../../../02-functional/f05-tickets/README.md) (the pull request of each ticket), [F6](../../../02-functional/f06-board-gitflow-and-release/README.md) (GitFlow, branches, release), [F2](../../../02-functional/f02-project-adoption/README.md) (what the host enforces), [F8](../../../02-functional/f08-qa-persona-fleet/README.md) (the QA fleet's pull requests), [F9](../../../02-functional/f09-team-collaboration/README.md) (accounts and approvals).

## 🧪 Tests

`tests/contract/` against a recorded GitLab API ([P4](../../../00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md), ticket T4.04). A live smoke test on a throw-away project is run by hand (Proposed).

## ❓ Open questions

None.

---

⬅️ [REQ-T03-02 GitHub](req-t03-02-github.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T03-04 Bitbucket](req-t03-04-bitbucket.md)
