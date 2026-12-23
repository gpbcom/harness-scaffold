🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F6-06 Columns map to each tool's own states

# 📏 BR-F6-06 Columns map to each tool's own states

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The columns are the tool's own states: each ticket state (Backlog, Ready, Planned, Running, In review, Done) is mapped in `harness.yaml` to a column, status or workflow state that exists on the project-management tool, and every adapter reads the same mapping.

## 💭 Why

GitHub Projects has status options, Jira has workflow statuses with transitions, GitLab has board lists and labels. The harness works in one set of ticket states and cannot rename the tool's. A mapping lets each team keep the names and workflow it already has. It generalises SimpleERP's columns of TKT-17.

## 🔎 Examples

| Ticket state | GitHub Projects | Jira (Proposed example) | GitLab board (Proposed example) |
| --- | --- | --- | --- |
| Backlog | Backlog | Backlog | Open, no label |
| Ready | Ready | Selected for development | `status::ready` |
| Planned | Planned | Planned | `status::planned` |
| Running | Running | In progress | `status::running` |
| In review | In review | In review | `status::in-review` |
| Done | Done | Done | Closed |

| Case | Result |
| --- | --- |
| A state with no mapped column | `hscaffold doctor` fails and no move is made |
| A mapped column that the tool lacks | The move is refused with its name |
| Two states mapped to one column | Allowed, and reported by `doctor` as a merge of states (Proposed) |
| A Jira transition that is not allowed from the current status | The adapter walks the permitted transitions or reports it |

## 📍 Applies to

[UC-F6-01](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md), [UC-F6-02](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md), [UC-F6-03](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md), [E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md), [FL-F6-01](../../../02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md).

## 🚧 Exceptions

With no tool, there is no column: the states are shown from the files.

## 🎛️ Configurable

Yes: `project-management.columns` maps each of the six states to the tool's name for it, with a default per adapter ([REQ-T04-05](../../../03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)). The six states and their order are fixed.

## ❓ Open questions

None.

---

⬅️ [BR-F6-05 One board item per phase, epic and ticket](br-f6-05-one-board-item-per-phase-epic-and-ticket.md) · ⬆️ [Up](README.md) · ➡️ [BR-F6-07 A card move updates the tickets that waited on it](br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md)
