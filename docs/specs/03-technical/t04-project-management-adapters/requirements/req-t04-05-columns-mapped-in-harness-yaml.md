🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🗂️ [T4 Project-management adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T04-05 Columns mapped in `harness.yaml`

# 📌 REQ-T04-05 Columns mapped in `harness.yaml`

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must read the mapping of the six ticket states (Backlog, Ready, Planned, Running, In review, Done) to the tool's columns from `project-management.columns` in `harness.yaml`, and every adapter must use it for every move, a creation and a read.

## 💭 Why

The harness works in six ticket states and cannot rename a team's columns ([BR-F6-06](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)). A mapping lets each team keep the names and the workflow it has, in GitHub Projects, Jira and GitLab alike.

## ☑️ Acceptance criteria

1. Given `project-management.columns` with one entry per state (keys `backlog`, `ready`, `planned`, `running`, `in-review`, `done`, Proposed), when the file is loaded, then each is a non-empty name and an unknown state is refused ([REQ-T01-02](../../../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).
2. Given no mapping, when the file is loaded, then the six default names are used (Backlog, Ready, Planned, Running, In review, Done) (Proposed).
3. Given a mapped column that the tool lacks, when `hscaffold doctor` runs, then it fails and names the state and the column, and no move is made.
4. Given two states mapped to one column, when `doctor` runs, then the merge is reported and allowed ([BR-F6-06](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)).
5. Given a card read from the tool, when its column is turned back into a state, then the same mapping is used, so a card moved by hand is seen as the state its column gives.
6. Given each adapter, when its contract suite runs, then it creates an item in a mapped column, moves it to another and reads it back, using only the mapping.
7. Given a Jira workflow that needs several transitions between two mapped statuses, when a move is asked for, then the adapter takes them in order or reports the move it cannot make.

## 📊 Measure

States mapped by every adapter's contract test: 6 of 6. Hard-coded column names in an adapter: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F6](../../../02-functional/f06-board-gitflow-and-release/README.md), [F5](../../../02-functional/f05-tickets/README.md), [F9](../../../02-functional/f09-team-collaboration/README.md). It serves [REQ-T04-02](../../../03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md), [REQ-T04-03](../../../03-technical/t04-project-management-adapters/requirements/req-t04-03-jira.md) and [REQ-T04-04](../../../03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md).

## 🧪 Tests

`tests/core/config/` for the model and `tests/contract/` for each adapter, with a mapping that differs from the defaults ([P6](../../../00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md), where cards are moved). Run on the three systems.

## ❓ Open questions

None.

---

⬅️ [REQ-T04-04 GitLab issues and boards](req-t04-04-gitlab-issues-and-boards.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T04-06 No tool: the roadmap in files only](req-t04-06-no-tool-the-roadmap-in-files-only.md)
