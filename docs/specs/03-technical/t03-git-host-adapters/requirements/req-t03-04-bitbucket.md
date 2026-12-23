🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🌿 [T3 Git host adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T03-04 Bitbucket

# 📌 REQ-T03-04 Bitbucket

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The Bitbucket adapter must implement [I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md) on the Bitbucket API: pull requests, automerge as the host allows it, build status and branch restrictions, and it must report, never drop, each operation Bitbucket cannot do.

## 💭 Why

[D5](../../../06-decisions/product/d5-git-hosts-of-the-first-release.md) makes Bitbucket one of the four hosts. Its features differ from GitHub's and GitLab's, so the adapter's honesty about what it lacks is part of the requirement.

## ☑️ Acceptance criteria

1. Given a recorded Bitbucket API, when the contract suite runs, then the adapter passes it on Windows, macOS and Linux.
2. Given a branch, when a pull request is asked for, then one is opened from it to the base GitFlow gives, and is not opened twice.
3. Given automerge, when the host has a native way, then the adapter uses it; when it has none, then the adapter returns a degradation that names the mechanism left (the project's pipeline, or a person) and the engine tells the person once (Proposed).
4. Given a call Bitbucket cannot do (a label on a pull request, an issue form), when the engine makes it, then the adapter returns a degradation a test can read, and nothing is silently skipped.
5. Given build statuses, when checks are read, then the latest status of each build is the check.
6. Given branch restrictions, when branch protection is read, then they map to the fields of the interface, and a restriction with no field is listed in a `notes` field (Proposed).
7. Given the adapter, when `doctor` runs, then it reports the token (or app password) scopes it needs against the ones it has ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).

## 📊 Measure

Contract tests passed: all. Operations the adapter cannot do are named in its documentation and each has a test that reads its degradation.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5](../../../02-functional/f05-tickets/README.md) (the pull request of each ticket), [F6](../../../02-functional/f06-board-gitflow-and-release/README.md) (GitFlow, branches, release), [F2](../../../02-functional/f02-project-adoption/README.md) (what the host enforces), [F8](../../../02-functional/f08-qa-persona-fleet/README.md) (the QA fleet's pull requests), [F9](../../../02-functional/f09-team-collaboration/README.md) (accounts and approvals).

## 🧪 Tests

`tests/contract/` against a recorded Bitbucket API ([P4](../../../00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md), ticket T4.05). The degradation tests read the returned value, on the three systems.

## ❓ Open questions

None.

---

⬅️ [REQ-T03-03 GitLab](req-t03-03-gitlab.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T03-05 Plain Git, with the hosting features off](req-t03-05-plain-git-with-the-hosting-features-off.md)
