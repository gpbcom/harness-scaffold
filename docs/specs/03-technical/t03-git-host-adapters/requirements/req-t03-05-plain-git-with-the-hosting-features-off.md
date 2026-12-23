🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🌿 [T3 Git host adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T03-05 Plain Git, with the hosting features off

# 📌 REQ-T03-05 Plain Git, with the hosting features off

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The plain Git adapter must implement [I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) with Git alone, so that a project with no hosting features still has its branches, commits and worktrees, and every hosting call must answer that the feature is off, reported once, with what the person does instead.

## 💭 Why

[D5](../../../06-decisions/product/d5-git-hosts-of-the-first-release.md) makes plain Git a first-class choice: a team with a bare repository on a server, or a local one, still wants the tickets, the plan and the one commit per ticket.

## ☑️ Acceptance criteria

1. Given a local bare repository, when the contract suite runs, then the adapter passes it on Windows, macOS and Linux with no network.
2. Given `git.host: plain`, when `hscaffold board publish` runs, then the branch is pushed if a remote exists, and the command says the host has no pull request, that a person merges the branch into the development branch, and what to type ([UC-F6-04](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md)).
3. Given any hosting call (pull request, label, automerge, check status, branch protection, issue form, workflow), when it is made, then the adapter returns the answer "off" with the feature name, and the engine says so once per run, not once per call.
4. Given no remote, when a push is asked, then nothing is pushed and the message says so, with exit 0.
5. Given plain Git, when `hscaffold doctor` runs, then it lists the hosting features as off by choice and does not warn.
6. Given plain Git, when the done check of a ticket runs, then it works from Git alone: the base is read from the repository and the merge is detected with Git ([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)).
7. Given plain Git, when the pipeline files are asked for, then there are none ([REQ-T03-06](../../../03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)).

## 📊 Measure

Hosting calls that answer "off" in the contract suite: all of them. Network connections the adapter opens other than to the Git remote: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5](../../../02-functional/f05-tickets/README.md) (the pull request of each ticket), [F6](../../../02-functional/f06-board-gitflow-and-release/README.md) (GitFlow, branches, release), [F2](../../../02-functional/f02-project-adoption/README.md) (what the host enforces), [F8](../../../02-functional/f08-qa-persona-fleet/README.md) (the QA fleet's pull requests), [F9](../../../02-functional/f09-team-collaboration/README.md) (accounts and approvals).

## 🧪 Tests

`tests/contract/` on a local bare repository, offline ([P4](../../../00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md), ticket T4.06). Run on the three systems.

## ❓ Open questions

None.

---

⬅️ [REQ-T03-04 Bitbucket](req-t03-04-bitbucket.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T03-06 The CI pipeline of each host](req-t03-06-the-ci-pipeline-of-each-host.md)
