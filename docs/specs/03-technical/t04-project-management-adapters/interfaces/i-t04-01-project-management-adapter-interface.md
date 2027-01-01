🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🗂️ [T4 Project-management adapters](../README.md) › 🔌 [Interfaces](README.md) › 🔌 I-T04-01 Project-management adapter interface

# 🔌 I-T04-01 Project-management adapter interface

**Status:** ✅ specified

**Built:** ⬜ not yet: `board.approval-label`.

## 🧭 Purpose

What a project-management tool gives the engine: a board with columns, and items for phases, epics and tickets that are created, linked, moved, assigned, closed and read. The board, the ticket commands, the QA fleet's reports and the claims of several people call it ([F6](../../../02-functional/f06-board-gitflow-and-release/README.md), [F5](../../../02-functional/f05-tickets/README.md), [F8](../../../02-functional/f08-qa-persona-fleet/README.md), [F9](../../../02-functional/f09-team-collaboration/README.md)). One adapter implements it per tool: GitHub Projects, Jira and GitLab issues and boards ([D6](../../../06-decisions/product/d6-project-management-tools-of-the-first-release.md)), then Linear, Trello, Notion and Shortcut ([REQ-T04-08](../../../03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md), [REQ-T04-09](../../../03-technical/t04-project-management-adapters/requirements/req-t04-09-trello.md), [REQ-T04-10](../../../03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md), [REQ-T04-11](../../../03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md)), and a "no tool" adapter leaves the roadmap in files ([REQ-T04-06](../../../03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md)). Every move is made by the engine from the ticket's state; an agent never calls a move.

## 🕹️ Operations

| Operation | Inputs | Output | Errors |
| --- | --- | --- | --- |
| `describe()` | None | The tool id, the interface version and the capabilities: `parent-links`, `blocked-by-links`, `milestones`, `assignees`, `labels`, `transitions` | None |
| `check_access()` | None | The account, the permissions it has against those the adapter needs, for `doctor` ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)) | Credential missing or refused: names the credential |
| `ensure_project()` | `project-management.project`, `.site` | The project or board, found or created, with its address | Not allowed to create: reported |
| `columns()` | None | The columns, statuses or states the tool has now | As `check_access` |
| `check_columns(mapping)` | `project-management.columns` | Each state's column exists, or the states whose column is missing ([REQ-T04-05](../../../03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md), `doctor`) | None: a missing column is the answer |
| `create_item(kind, roadmap_id, title, body, labels, milestone)` | A phase, epic or ticket and its text | The item: tool id and address; an item whose title starts with the same roadmap ID is returned, not created again | The tool refuses; rate limit |
| `update_item(tool_id, title, body, labels)` | An item and its new text | The item, keeping the labels and assignee a person added ([UC-F6-01](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)) | Not found |
| `read_item(tool_id)` | An item | The item with its column, closed flag, assignee, labels and milestone ([E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)) | Not found |
| `list_items()` | None | Every item of the project, for `sync` and `board` | Tool unreachable |
| `link(kind, from_id, to_id)` | `parent` or `blocked-by`, two items | The link exists, or the closest link the tool has, reported ([UC-F6-01](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)) | No link kind at all: a degradation |
| `move_item(tool_id, state)` | An item and a ticket state | The item is in the column the mapping gives for that state (engine only) | Column missing, transition not allowed, tool unreachable: reported, kept pending ([UC-F6-02](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)) |
| `close_item(tool_id)` | An item | The item is closed (engine only), then its epic and phase by the engine's own call | Cannot close: reported, `sync` closes it later |
| `ensure_milestone(name)`, `close_milestone(name)` | A phase's name | The milestone exists, or is closed when none of its items is open | Not supported: a degradation |
| `ensure_labels(labels)` | Label names | The labels exist, created once | Refused |
| `assign(tool_id, account)` | An item and a tool account | The item's assignee is set ([REQ-T04-07](../../../03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)) | Already claimed by another account: names it |
| `unassign(tool_id)` | An item | The assignee is removed | Not found |
| `find_account(handle)` | A handle from `team.people` | The tool's account, or none | None |
| `remove_label(tool_id, label)` (reserved) | An item and the approval label (`board.approval-label`) | The label is removed; only a person may, never an agent ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)) | Refused for an agent's role |
| `file_issue(title, body, labels, fingerprint)` | A bug or a customer issue and its fingerprint | The issue; one with the same fingerprint is returned, not created again ([UC-F8-05](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md), [UC-F6-07](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md)) | The tool refuses; rate limit |
| `board_url()` | None | The address of the board, printed by `board create` | None |

The no-tool adapter answers every operation as a no-op that says so once per run, and returns the files' own state for `list_items`. An operation a tool cannot do returns a `Degradation` value, as in [I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md). The calls that read and write a pull request or a branch are the Git host's, not this one's.

## 🏷️ Data exchanged

| Model | Holds |
| --- | --- |
| `BoardItem` | The fields of [E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md): roadmap ID, kind, title, tool id, address, parent, blocked by, column, closed, assignee, milestone, labels, pull request |
| `ColumnMapping` | The six ticket states and the column of each, from `project-management.columns` ([REQ-T04-05](../../../03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)) |
| `ToolAccount` | The tool's id for a person, the display name, never a token |
| `FiledIssue` | Tool id, address, fingerprint, kind (bug, usability, ambiguity, customer) |
| `Degradation` | Operation, reason, what a person does instead |

The ticket states are Backlog, Ready, Planned, Running, In review and Done ([BR-F6-06](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)). The configuration is [I-T01-02](../../../03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md): `project-management.tool`, `.site`, `.project`, `.columns`, and `board.*`. The identifiers the tool gave are recorded by the engine in the tracked board file, and the columns in its local cache ([BR-F6-02](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)); an adapter writes neither.

## <a id="errors"></a>🚨 Errors

| Error | Raised when | The engine reports |
| --- | --- | --- |
| `SEProjectToolUnreachableError` | No network, DNS or timeout | The call is named; a run goes on and the move is kept pending; `sync` repairs it ([FL-F6-01](../../../02-functional/f06-board-gitflow-and-release/flows/fl-f6-01-a-ticket-from-backlog-to-done.md)) |
| `SEProjectToolUnauthorizedError` | Credential missing, expired or without the permission | The adapter, the credential's name and `hscaffold credentials set`; never the value ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)) |
| `SEProjectToolColumnError` | A mapped column or status does not exist | The state and the column; no move is made; `doctor` names it |
| `SEProjectToolTransitionError` | The tool's workflow forbids a move | The current status, the target and the transitions it allows; no crash |
| `SEProjectToolRefusedError` | The tool refuses a call | The tool's reason quoted |
| `SEProjectToolRateLimitedError` | The tool rate-limits the calls | The adapter waits and retries within its limit, then raises ([UC-F6-01](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)) |
| `SEProjectToolClaimedError` | An item is assigned to another account | The claimant's name ([UC-F9-03](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md)) |

An error names the adapter, the operation and the cause, and logs before it is raised. A tool that lacks a feature is a `Degradation`, not an error.

## 🪛 Implementations

First release: `github-projects` ([REQ-T04-02](../../../03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md)), `jira` ([REQ-T04-03](../../../03-technical/t04-project-management-adapters/requirements/req-t04-03-jira.md)), `gitlab` ([REQ-T04-04](../../../03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md)), `linear` ([REQ-T04-08](../../../03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md)), `trello` ([REQ-T04-09](../../../03-technical/t04-project-management-adapters/requirements/req-t04-09-trello.md)), `notion` ([REQ-T04-10](../../../03-technical/t04-project-management-adapters/requirements/req-t04-10-notion.md)), `shortcut` ([REQ-T04-11](../../../03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md)) and `none` ([REQ-T04-06](../../../03-technical/t04-project-management-adapters/requirements/req-t04-06-no-tool-the-roadmap-in-files-only.md)), in `src/hscaffold/extension/adapter/pm/<tool>/`. A new tool (Azure DevOps boards) is its own package with an entry point in the group `hscaffold.pm_tools` ([I-T01-03](../../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)); its name is the value of `project-management.tool`. It passes the contract suite and documents its permissions ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)). The guide is [REQ-T11-05](../../../03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md).

## 🔖 Versioning

The interface has a version that an adapter declares in `describe()`. A new optional operation with a default (a degradation) keeps the version. Removing or changing an operation raises it, and the engine supports the current version and the one before ([I-T01-03](../../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)). The capability list lets the engine ask what a tool has instead of testing its name. Version 2 makes every operation that calls the tool a coroutine ([D59](../../../06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md), [REQ-T01-10](../../../03-technical/t01-engine-core/requirements/req-t01-10-every-class-that-does-network-input-and-output-or-starts-a-thread-or-a-process-is-a-runnable-in-src-and-packaging.md)).

## <a id="tests"></a>🧪 Tests

One contract suite in `tests/contract/pm/` runs on every registered adapter: each operation exists; `create_item` twice gives one item; `move_item` uses only the mapping; a forbidden transition returns `SEProjectToolTransitionError` and no crash; an assignee survives a move; `file_issue` with one fingerprint twice gives one issue; a token never appears in an answer, a log line or an error. The seven tools run it against a recorded API, the no-tool adapter on a folder. All run on Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬆️ [Up](README.md)
