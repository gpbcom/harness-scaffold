🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🗂️ [T4 Project-management adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T04-03 Jira

# 📌 REQ-T04-03 Jira

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The Jira adapter must implement [I-T04-01](../../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md) on the Jira API: issues for phases, epics and tickets with their links, moved by transition between the states of the project's workflow, with a transition the workflow does not allow reported and never a crash.

## 💭 Why

Jira is the tool of most teams that adopt the harness ([U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [D6](../../../06-decisions/product/d6-project-management-tools-of-the-first-release.md)). Its workflow is the team's own, and cannot be changed by the harness.

## ☑️ Acceptance criteria

1. Given a recorded Jira API, when the contract suite runs, then the adapter passes it on Windows, macOS and Linux.
2. Given `project-management.site` and `project-management.project` (the site address and the project key), when the board is created, then one issue exists per phase, epic and ticket in that project, titled with its roadmap ID.
3. Given a project whose issue types have no level above an epic, when a phase is created, then it is a label and a version of the project (Proposed), and the command reports it ([UC-F6-01](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)).
4. Given a ticket and a column of `project-management.columns`, when it is moved, then the adapter finds the transition to that status, walks the permitted transitions when it takes several, and reports a move no transition allows ([BR-F6-06](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)).
5. Given a status the workflow lacks, when `doctor` runs, then it names the state and the status.
6. Given the links of the ticket graph, when they are made, then the epic link is the parent and each prerequisite a "blocked by" issue link.
7. Given the credentials (the account's email and an API token, Proposed), when a call is made, then both are read from the store and the token's permissions are documented and checked ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).
8. Given the adapter's first release, when it is used, then Jira Cloud is what is tested; Jira Data Center is supported only if the same contract suite passes against it (Proposed).

## 📊 Measure

Contract tests passed: all. Moves that crash on a disallowed transition: 0 (each is reported).

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F6](../../../02-functional/f06-board-gitflow-and-release/README.md) (the board), [F8](../../../02-functional/f08-qa-persona-fleet/README.md) (the bugs the QA fleet files), [F9](../../../02-functional/f09-team-collaboration/README.md) (claims), [F5](../../../02-functional/f05-tickets/README.md) (the card moves as the ticket does).

## 🧪 Tests

`tests/contract/` and `tests/extension/adapter/pm/jira/` against a recorded Jira API, including a workflow that forbids a transition ([P4](../../../00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md), ticket T4.10).

## ❓ Open questions

None.

---

⬅️ [REQ-T04-02 GitHub Projects](req-t04-02-github-projects.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T04-04 GitLab issues and boards](req-t04-04-gitlab-issues-and-boards.md)
