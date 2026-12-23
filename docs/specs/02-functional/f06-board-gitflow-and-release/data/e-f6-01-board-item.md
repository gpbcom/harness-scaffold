🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F6-01 Board item

# 🗃️ E-F6-01 Board item

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A board item is the record of one phase, epic or ticket on the project-management tool: which roadmap element it mirrors, its identifier on the tool, its parent, its prerequisites and its column. The engine needs it to create each item once, to move it, and to show the board without waiting for the tool ([BR-F6-05](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md)).

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `roadmap-id` | string | yes | The ID in the roadmap: `P6`, `E6.1`, `T6.03`. Unique | `T6.03` |
| `kind` | `phase`, `epic` or `ticket` | yes | From the roadmap page the ID comes from | `ticket` |
| `title` | string | yes | The title on the page | `Board in the terminal` |
| `tool-id` | string | yes once created | The tool's own identifier, issue key or number | `GP-142`, `#142`, `PROJ-17` |
| `url` | string | no | The item's address on the tool | `https://example.org/...` |
| `parent` | `roadmap-id` | no | A ticket's epic, an epic's phase | `E6.1` |
| `blocked-by` | list of `roadmap-id` | no | The prerequisites of the ticket graph | `["T6.01"]` |
| `column` | one of the six states | yes | In the cache only ([BR-F6-02](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)) | `running` |
| `closed` | boolean | yes | In the cache only | `false` |
| `assignee` | person | no | The claim ([E-F9-03](../../../02-functional/f09-team-collaboration/data/e-f9-03-claim.md)), read from the tool | `ana` |
| `milestone` | string | no | One per phase, where the tool has milestones | `P6` |
| `labels` | list of string | no | Roadmap labels such as `phase:P6`, and those a person added | `["phase:P6"]` |
| `pull-request` | string | no | The ticket's pull request, read from the host | `#212` |

## 🧬 Relations

- A ticket item has one epic item as parent, an epic one phase.
- A ticket has zero or more `blocked-by` links to other tickets.
- A ticket item mirrors [E-F5-01 Ticket](../../../02-functional/f05-tickets/data/e-f5-01-ticket.md).
- Its `assignee` is the claim of a person ([E-F9-01](../../../02-functional/f09-team-collaboration/data/e-f9-01-person.md), [E-F9-03](../../../02-functional/f09-team-collaboration/data/e-f9-03-claim.md)).
- Customer issues are items outside the roadmap, in the first column ([UC-F6-07](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md)).

## ♻️ Lifecycle

States of a ticket: Backlog, Ready, Planned, Running, In review, Done ([FL-F6-01](../../../02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md)). An epic or a phase takes its state from its children: Done when all are, Running while one is planned, running or in review or some are done, Ready when one can start, Backlog otherwise.

| From | To | Moved by |
| --- | --- | --- |
| (created) | Backlog or Ready | `hscaffold board create` |
| Backlog | Ready | The last prerequisite becomes Done |
| Ready | Planned | The plan is written |
| Planned | Running | The approved plan starts |
| Running | In review | The commit is made and the pull request is open |
| In review | Running | A check fails or changes are asked, and the fix starts |
| In review | Done | The host merges the pull request |

## 📍 Where it is stored

- **On the tool:** the item itself.
- **Tracked, shared by the team:** the board file, with the `roadmap-id`, `tool-id`, `url`, `parent`, `blocked-by` and `milestone` of each item (Proposed path `.hscaffold/board.json`).
- **Untracked, per clone:** the cache, with `column`, `closed` and the pending moves (Proposed path `.git/hscaffold/board-items.json`). No scope outside the project.

## 🛂 Format and validation

JSON, validated by a model of the engine when read. An unknown key, a `roadmap-id` that is in no roadmap page, a `kind` that does not match the ID, or a parent of the wrong kind is reported with the file and the item, and the command stops before it writes. A damaged cache is rebuilt, and a damaged board file is rebuilt from the tool by `hscaffold board refresh` (Proposed).

## 🔗 Used by

[UC-F6-01](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md), [UC-F6-02](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md), [UC-F6-03](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-03-show-the-board-in-the-terminal.md), [UC-F6-07](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [E-F6-02 Branch verdict](e-f6-02-branch-verdict.md)
