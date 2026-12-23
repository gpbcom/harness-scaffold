🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🗂️ [T4 Project-management adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T04-08 Linear

# 📌 REQ-T04-08 Linear

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The Linear adapter must implement [I-T04-01](../../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md) on Linear's API: items for phases, epics and tickets with their links, moved between the states of the project's workflow, with a move the workflow does not allow reported and never a crash.

## 💭 Why

The owner's request of 2026-12-11 asks for the trackers that BMAD reaches and OpenSpec does not ([D46](../../../06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)). Linear is a tool that the interface [I-T04-01](../../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md) takes in without a change, and a team on Linear should not have to leave it for the harness.

## ☑️ Acceptance criteria

1. Given a recorded Linear API, when the contract suite runs, then the adapter passes it on Windows, macOS and Linux.
2. Given `project-management.tool: linear` and `project-management.project` (the team key, Proposed), when the board is created, then one item exists per phase, epic and ticket, titled with its roadmap ID, and an item whose title starts with the same ID is returned and not created again.
3. Given the links of the ticket graph, when they are made, then the epic is the parent issue of its tickets and each prerequisite is a "blocked by" relation, using the parent and relation features of Linear's API (Proposed: to be confirmed against the API before the build).
4. Given a phase, when it is created, then it is a Linear project or a label, whichever the team's workspace has, and the command reports which one (Proposed).
5. Given a ticket and a column of `project-management.columns`, when it is moved, then the adapter sets the workflow state of the team that carries that name, and reports a state the team does not have ([BR-F6-06](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)).
6. Given a state of the ticket that the Linear workflow lacks, when `doctor` runs, then it names the state and the column or status ([REQ-T04-05](../../../03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)).
7. Given the people named in `team.people`, when an item is assigned, then the adapter finds the account from the handle, sets the assignee and reports an account it cannot find; a tool or an item type with no assignee field is a degradation and the claim is written to the ticket's file ([REQ-T04-07](../../../03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md), [REQ-T04-06](../../../03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md)).
8. Given the credential, which is an API key of the person or an OAuth token (Proposed), when a call is made, then it is read from the store, never from `harness.yaml`, and its permissions are documented and checked ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).
9. Given a call the tool refuses or rate-limits, when it is made, then the adapter waits and retries within its limit and raises the errors of [I-T04-01](../../../03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), and a token never appears in an answer, a log line or an error.
10. Given a project that does not set `project-management.tool` to `linear`, when it runs, then it behaves as today and its existing tests pass unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Contract tests passed: all. Moves that crash on a disallowed transition: 0 (each is reported). Items duplicated by two runs: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F6 (the board)](../../../02-functional/f06-board-gitflow-and-release/README.md), [F8 (the bugs the QA fleet files)](../../../02-functional/f08-qa-persona-fleet/README.md), [F9 (claims)](../../../02-functional/f09-team-collaboration/README.md), [F5 (the card moves as the ticket does)](../../../02-functional/f05-tickets/README.md).

## 🧪 Tests

`tests/contract/pm/linear/` against a recorded Linear API, including a workflow that forbids a move ([P4](../../../00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md), ticket T4.12). Run on the three systems.

## ❓ Open questions

None.

---

⬅️ [REQ-T04-07 Assignees of the board items](req-t04-07-assignees-of-the-board-items.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T04-09 Trello](req-t04-09-trello.md)
