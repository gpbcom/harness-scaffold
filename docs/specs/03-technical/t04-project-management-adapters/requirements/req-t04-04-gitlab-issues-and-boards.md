🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🗂️ [T4 Project-management adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T04-04 GitLab issues and boards

# 📌 REQ-T04-04 GitLab issues and boards

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The GitLab issues and boards adapter must implement [I-T04-01](../../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md) on the GitLab API: issues with their labels and links, and a board whose lists follow the mapped columns, for gitlab.com and a self-managed instance, sharing the GitLab token with the GitLab Git host adapter.

## 💭 Why

GitLab teams keep their issues and their board where their code is ([D6](../../../06-decisions/product/d6-project-management-tools-of-the-first-release.md)). One token for both adapters keeps the credential count down ([REQ-T03-03](../../../03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md)).

## ☑️ Acceptance criteria

1. Given a recorded GitLab API, when the contract suite runs, then the adapter passes it on Windows, macOS and Linux.
2. Given the roadmap, when the board is created, then one issue exists per phase, epic and ticket, with labels and a milestone per phase, linked parent to child, and a board whose lists are the mapped columns.
3. Given a ticket, when it is moved, then the scoped label of its column replaces the previous one (for example `status::running`, as in [BR-F6-06](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)), and a Done ticket is closed.
4. Given an instance without epics, when a parent link is asked for, then the closest link the instance has is used and reported ([UC-F6-01](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)).
5. Given `project-management.site` and `project-management.project` (the project path), when a call is made, then it goes to that instance and project.
6. Given the GitLab credential, when both GitLab adapters run, then they read the same entry of the store ([T8](../../../03-technical/t08-credentials-and-safety/README.md)), and the scopes the two need together are documented ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).
7. Given a label that is missing on the project, when it is needed, then the adapter creates it once.

## 📊 Measure

Contract tests passed: all. Items duplicated by two runs: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F6](../../../02-functional/f06-board-gitflow-and-release/README.md) (the board), [F8](../../../02-functional/f08-qa-persona-fleet/README.md) (the bugs the QA fleet files), [F9](../../../02-functional/f09-team-collaboration/README.md) (claims), [F5](../../../02-functional/f05-tickets/README.md) (the card moves as the ticket does).

## 🧪 Tests

`tests/contract/` against a recorded GitLab API ([P4](../../../00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md), ticket T4.11). Run on the three systems.

## ❓ Open questions

None.

---

⬅️ [REQ-T04-03 Jira](req-t04-03-jira.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T04-05 Columns mapped in `harness.yaml`](req-t04-05-columns-mapped-in-harness-yaml.md)
