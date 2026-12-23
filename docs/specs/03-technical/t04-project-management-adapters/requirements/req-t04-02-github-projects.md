🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🗂️ [T4 Project-management adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T04-02 GitHub Projects

# 📌 REQ-T04-02 GitHub Projects

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The GitHub Projects adapter must implement [I-T04-01](../../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md) on the GitHub API: one project with one item per phase, epic and ticket, backed by issues, linked and moved between the project's status columns, and read back.

## 💭 Why

GitHub Projects is the board of SimpleERP's harness. It is the first tool of [D6](../../../06-decisions/product/d6-project-management-tools-of-the-first-release.md) and the model the interface is drawn from.

## ☑️ Acceptance criteria

1. Given a recorded GitHub GraphQL API, when the contract suite runs, then the adapter passes it on Windows, macOS and Linux.
2. Given the roadmap, when the board is created, then a project exists with one issue per phase, epic and ticket, each added to it, titled with its roadmap ID, with its labels (`phase:<id>`) and its milestone.
3. Given a ticket, when it is moved, then the project's status field gets the column of `project-management.columns` for its state ([REQ-T04-05](../../../03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)).
4. Given an epic and its tickets, when they are linked, then the parent link is the tool's own (a sub-issue link where the repository has it, else a task list, Proposed), and each prerequisite is a "blocked by" mention (Proposed).
5. Given a column that the project's status field lacks, when `doctor` runs, then it names the state and the column ([UC-F6-02](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)).
6. Given the board is created twice, when the second run ends, then no issue or project item is duplicated.
7. Given the adapter, when it reads its token, then it uses the store of [T8](../../../03-technical/t08-credentials-and-safety/README.md), and its scopes (including the project scope) are listed in `docs/technical/` and checked by `doctor` ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).

## 📊 Measure

Contract tests passed: all. Items duplicated by two runs: 0. Calls made per move: at most 3 (Proposed).

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F6](../../../02-functional/f06-board-gitflow-and-release/README.md) (the board), [F8](../../../02-functional/f08-qa-persona-fleet/README.md) (the bugs the QA fleet files), [F9](../../../02-functional/f09-team-collaboration/README.md) (claims), [F5](../../../02-functional/f05-tickets/README.md) (the card moves as the ticket does).

## 🧪 Tests

`tests/contract/` and `tests/extension/adapter/pm/github/project/` against a recorded GraphQL API ([P4](../../../00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md), ticket T4.09). A live smoke test on a throw-away project is run by hand (Proposed).

## ❓ Open questions

None.

---

⬅️ [REQ-T04-01 One interface for every project-management tool](req-t04-01-one-interface-for-every-project-management-tool.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T04-03 Jira](req-t04-03-jira.md)
