<p align="center">
  <h1 align="center">🧱 <code>pm/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  The <b>models of the project-management adapters</b>: the <b>Pydantic models</b> that every adapter takes and returns, read and
  written in <b>kebab-case</b>, with their <b>enums</b> and their <b>error family</b>, so that a board item means the same thing
  whatever the tool.
</p>

> [!NOTE]
> **Status:** the enums, `PmModel`, the nine models and the `SEProjectToolError` family are built, with their tests, by
> ticket `T4.08`. The adapters that use them come with `T4.09` to `T4.11`. The models that each tool's own answers are read
> into, and the `tool/` models of columns and labels, are listed below, with the adapters that read them.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder holds the data that crosses the boundary between the engine and a project-management tool. The adapters of
[`adapter/pm/`](../../../../extension/adapter/pm/README.md) read and write these models, and the commands of the engine only ever see
these models, never a tool's own response.

It sits in the model layer of the [repository layout](../../../../../../docs/specs/03-technical/repository-layout.md) (D37): it
imports only `hscaffold.model` and `hscaffold.core.exception`, never logs, and raises its own errors. Every model is a
Pydantic model, never a dataclass (D37).

It delivers:

| Delivers | Specification |
| --- | --- |
| The board item, with its roadmap ID, kind, state and assignee | [E-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) |
| The adapter interface that returns these models | [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md) |
| The assignees of the board items | [REQ-T04-07](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) |

It applies [D38](../../../../../../docs/specs/06-decisions/technical/d38-kebab-case-data-names.md) (kebab-case data names), and
[D44](../../../../../../docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md) for the
account an item is assigned to.

## 💼 Business logic

- **A board item names its ticket.** A `BoardItem` carries the roadmap ID (for example `T4.08`), so that a ticket on a
  board is always the same ticket as in the files, whatever the tool ([E-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)).
- **A ticket has one state, mapped to one column.** `TicketState` names the six states (backlog, ready, planned, running,
  in-review and done), and `ColumnMapping` says which column of the tool holds each of them.
- **An assignee is a verified account.** `ToolAccount` holds the tool's ID, the display name and the `team.people`
  handle the account matches, so that a claim is checked against a person ([REQ-T04-07](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)).
- **A gap is a degradation, with what to do instead.** `Degradation` names the adapter, the operation, the reason and what
  a person does instead.
- **A link says when it is only close.** `ItemLink` records the link asked for and the tool's own name of the link it made,
  with `exact` false when the tool has only the closest equivalent.

## ⚙️ How it works

```mermaid
classDiagram
    class PmModel {
        +extra forbid
        +frozen
        +kebab-case keys
    }
    PmModel <|-- BoardItem
    PmModel <|-- ColumnMapping
    PmModel <|-- ToolAccount
    PmModel <|-- ToolColumn
    PmModel <|-- ToolLabel
    PmModel <|-- NotionPage
    PmModel <|-- GitLabIssue
    PmModel <|-- ProjectBoard
    PmModel <|-- ItemLink
    PmModel <|-- FiledIssue
    PmModel <|-- Degradation
    PmModel <|-- ToolDescription
    PmModel <|-- AccessCheck
    BoardItem --> BoardItemKind
    BoardItem --> TicketState
    BoardItem --> ToolAccount
    ItemLink --> LinkKind
    FiledIssue --> FiledIssueKind
    ToolDescription --> PmCapability
    ColumnMapping --> TicketState
    AccessCheck --> ToolAccount
```

The mechanism, in the order it runs:

1. **Base.** [`PmModel`](model.py) forbids unknown keys, freezes every model, and gives each field a kebab-case alias
   (`roadmap_id` is read and written as `roadmap-id`, D38). It reads by field name or by alias.
2. **Enums.** [`enums.py`](enums.py) holds the five `StrEnum` values of the folder: `BoardItemKind` (epic, phase, ticket),
   `FiledIssueKind`, `LinkKind` (blocked-by, parent), `PmCapability` (what a tool offers) and `TicketState`.
3. **Nine models.** Each one is a `PmModel` in its own folder, every field described and checked by its own validator:
   [`AccessCheck`](access/check/check.py), [`BoardItem`](board/item/item.py),
   [`ColumnMapping`](column/mapping/mapping.py), [`Degradation`](degradation/degradation.py),
   [`ToolDescription`](description/description.py), [`FiledIssue`](filed/issue/issue.py),
   [`ItemLink`](item/link/link.py), [`ProjectBoard`](project/board/board.py) and
   [`ToolAccount`](tool/account/account.py).
4. **Reject.** A value that breaks a rule raises the exception of its model, from the grouped file of its folder, such as
   `SEBoardItemInvalidRoadmapId` in [`board_item_exceptions.py`](board/item/exception/board_item_exceptions.py), under
   the base `SEInvalidBoardItemException`.
5. **Fail the tool.** The operations of the adapters raise the `SEProjectToolError` family of
   [`project_tool_errors.py`](exception/project_tool_errors.py), each naming the adapter, the operation, the cause and the action.

### The models, their enums and their errors

Every model is a `PmModel`. In a table, **Default** is the value used when the field is left out, and **required** means
there is none. **Rule** is what the field's validator checks. The folder holds nine models, five enums and the error
family of the adapters. `TicketState` names the six board states, and `ColumnMapping.STATES` fixes their order:
backlog, ready, planned, running, in-review and done.

In [`enums.py`](enums.py).

| Enum | Values | What it is |
| --- | --- | --- |
| `BoardItemKind` | `epic`, `phase`, `ticket` | Kind of item a project-management board holds. |
| `FiledIssueKind` | `ambiguity`, `bug`, `customer`, `usability` | Kind of issue the engine files in a project-management tool. |
| `LinkKind` | `blocked-by`, `parent` | Kind of link between two board items. |
| `PmCapability` | `assignees`, `blocked-by-links`, `labels`, `milestones`, `parent-links`, `transitions` | What a project-management tool may offer, and what a lack of it is reported against. |
| `TicketState` | `backlog`, `done`, `in-review`, `planned`, `ready`, `running` | State of a ticket on the board. |

#### Errors of [`project_tool_errors.py`](exception/project_tool_errors.py)

| Error | Raised when | Exit code |
| --- | --- | --- |
| `SEProjectToolError` | Base class for every error raised by a project-management adapter. | failure, `1` |
| `SEProjectToolClaimedError` | Raised when an item is assigned to another account. | failure, `1` |
| `SEProjectToolColumnError` | Raised when a mapped column or status does not exist, or the adapter has no column mapping. | failure, `1` |
| `SEProjectToolRateLimitedError` | Raised when the tool rate-limits the calls. | failure, `1` |
| `SEProjectToolRefusedError` | Raised when the tool refuses a call, an item not found included. | failure, `1` |
| `SEProjectToolTransitionError` | Raised when the workflow of the tool forbids a move. | failure, `1` |
| `SEProjectToolUnauthorizedError` | Raised when the credential is missing, expired or without the permission. | failure, `1` |
| `SEProjectToolUnreachableError` | Raised when there is no network, DNS or a timeout. | failure, `1` |

Every error of the family has a `wait_s` attribute, `None` by default, the wait in seconds that the tool asked for
before the call is sent again. It is the proposal of
[REQ-T01-09, criterion 7](../../../../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-09-errors-and-retries-through-paramspec-decorators-of-core.md),
and `SEGitHostError` of the Git host adapters, in [`git_host_errors.py`](../git/exception/git_host_errors.py), has the
same attribute. When `AsyncCallGuard` retries a call, its shared retry decision reads `wait_s` and, when it is a number,
waits that wait, never longer than the policy's longest wait ([`guard.py`](../../../../core/call/guard/guard.py)). A
value that is not a number is ignored. The HTTP client of the adapters sets `wait_s` on the rate-limit error it raises
for each retry (`HttpClient._limited`, in [`client.py`](../../../../extension/adapter/http/client.py)): the wait the
service asks for, from its `Retry-After` header, its reset time or the client's own wait. `AsyncCallGuard` then waits
that long with `asyncio.sleep`, never longer than `wait-s-max`.

#### `AccessCheck`

The answer of `check_access`. In [`check.py`](access/check/check.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `account` | `Optional[ToolAccount]` | `None` | Must be a ToolAccount, its mapping or None. `None` is accepted. |
| `granted` | `List[str]` | `list()` | Must be a list of non-empty strings. Stripped. `None` is accepted. |
| `needed` | `List[str]` | `list()` | Must be a list of non-empty strings. Stripped. `None` is accepted. |

| Method | What it does |
| --- | --- |
| `missing()` | The needed permissions that are not among the granted ones, in the order needed. |

Exceptions, in [`access_check_exceptions.py`](access/check/exception/access_check_exceptions.py): base `SEInvalidAccessCheckException`; one per invalid field: `SEAccessCheckInvalidAccount` (`account`), `SEAccessCheckInvalidGranted` (`granted`), `SEAccessCheckInvalidNeeded` (`needed`).

#### `BoardItem`

One item of the board. In [`item.py`](board/item/item.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `roadmap_id` | `str` | required | Must be a non-empty string. Stripped. |
| `kind` | `BoardItemKind` | required | Must be one of the values of BoardItemKind. |
| `title` | `str` | required | Must be a non-empty string. Stripped. |
| `tool_id` | `Optional[str]` | `None` | Must be a non-empty string. Stripped. `None` is accepted. |
| `url` | `Optional[str]` | `None` | Must be a non-empty string. Stripped. `None` is accepted. |
| `parent` | `Optional[str]` | `None` | Must be a non-empty string. Stripped. `None` is accepted. |
| `blocked_by` | `List[str]` | `list()` | Must be a list of non-empty strings. Stripped. `None` is accepted. |
| `column` | `Optional[TicketState]` | `None` | Must be one of the values of TicketState. `None` is accepted. |
| `closed` | `bool` | `False` | Must be a boolean. `None` is accepted. |
| `assignee` | `Optional[ToolAccount]` | `None` | Must be a ToolAccount, its mapping or None. `None` is accepted. |
| `milestone` | `Optional[str]` | `None` | Must be a non-empty string. Stripped. `None` is accepted. |
| `pull_request` | `Optional[str]` | `None` | Must be a non-empty string. Stripped. `None` is accepted. |
| `labels` | `List[str]` | `list()` | Must be a list of non-empty strings. Stripped. `None` is accepted. |

Exceptions, in [`board_item_exceptions.py`](board/item/exception/board_item_exceptions.py): base `SEInvalidBoardItemException`; one per invalid field: `SEBoardItemInvalidAssignee` (`assignee`), `SEBoardItemInvalidBlockedBy` (`blocked_by`), `SEBoardItemInvalidClosed` (`closed`), `SEBoardItemInvalidColumn` (`column`), `SEBoardItemInvalidKind` (`kind`), `SEBoardItemInvalidLabels` (`labels`), `SEBoardItemInvalidMilestone` (`milestone`), `SEBoardItemInvalidParent` (`parent`), `SEBoardItemInvalidPullRequest` (`pull_request`), `SEBoardItemInvalidRoadmapId` (`roadmap_id`), `SEBoardItemInvalidTitle` (`title`), `SEBoardItemInvalidToolId` (`tool_id`), `SEBoardItemInvalidUrl` (`url`).

#### `ColumnMapping`

The column of each ticket state. In [`mapping.py`](column/mapping/mapping.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `backlog` | `str` | required | Must be a non-empty string. Stripped. |
| `ready` | `str` | required | Must be a non-empty string. Stripped. |
| `planned` | `str` | required | Must be a non-empty string. Stripped. |
| `running` | `str` | required | Must be a non-empty string. Stripped. |
| `in_review` | `str` | required | Must be a non-empty string. Stripped. |
| `done` | `str` | required | Must be a non-empty string. Stripped. |

Constants: `STATES` = `(TicketState.BACKLOG, TicketState.READY, TicketState.PLANNED, TicketState.RUNNING, TicketState.IN_REVIEW, TicketState.DONE)`.

| Method | What it does |
| --- | --- |
| `column_for(state: TicketState)` | The column name the field of that state holds. |
| `state_of(column: str)` | The first state, in the order of `STATES`, whose column equals the given name exactly, or `None`. |

Exceptions, in [`column_mapping_exceptions.py`](column/mapping/exception/column_mapping_exceptions.py): base `SEInvalidColumnMappingException`; one per invalid field: `SEColumnMappingInvalidBacklog` (`backlog`), `SEColumnMappingInvalidDone` (`done`), `SEColumnMappingInvalidInReview` (`in_review`), `SEColumnMappingInvalidPlanned` (`planned`), `SEColumnMappingInvalidReady` (`ready`), `SEColumnMappingInvalidRunning` (`running`).

#### `Degradation`

What an adapter returns for an operation its tool cannot do. In [`degradation.py`](degradation/degradation.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `adapter` | `str` | required | Must be a non-empty string. Stripped. |
| `operation` | `str` | required | Must be a non-empty string. Stripped. |
| `reason` | `str` | required | Must be a non-empty string. Stripped. |
| `instead` | `str` | required | Must be a non-empty string. Stripped. |

Exceptions, in [`degradation_exceptions.py`](degradation/exception/degradation_exceptions.py): base `SEInvalidDegradationException`; one per invalid field: `SEDegradationInvalidAdapter` (`adapter`), `SEDegradationInvalidInstead` (`instead`), `SEDegradationInvalidOperation` (`operation`), `SEDegradationInvalidReason` (`reason`).

#### `ToolDescription`

The answer of ``describe()``: the tool, the interface version and the capabilities. In [`description.py`](description/description.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `tool_id` | `str` | required | Must be a non-empty string. Stripped. |
| `interface_version` | `str` | required | Must be a non-empty string. Stripped. |
| `capabilities` | `List[PmCapability]` | `[]` | Must be a list of capabilities. Must hold each capability once. Must hold only the listed values. `None` is accepted. |

Exceptions, in [`tool_description_exceptions.py`](description/exception/tool_description_exceptions.py): base `SEInvalidToolDescriptionException`; one per invalid field: `SEToolDescriptionInvalidCapabilities` (`capabilities`), `SEToolDescriptionInvalidInterfaceVersion` (`interface_version`), `SEToolDescriptionInvalidToolId` (`tool_id`).

#### `FiledIssue`

The issue that `file_issue` filed or found. In [`issue.py`](filed/issue/issue.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `tool_id` | `str` | required | Must be a non-empty string. Stripped. |
| `url` | `Optional[str]` | `None` | Must be a non-empty string. Stripped. `None` is accepted. |
| `fingerprint` | `str` | required | Must be a non-empty string. Stripped. |
| `kind` | `FiledIssueKind` | required | Must be one of the values of FiledIssueKind. |

Exceptions, in [`filed_issue_exceptions.py`](filed/issue/exception/filed_issue_exceptions.py): base `SEInvalidFiledIssueException`; one per invalid field: `SEFiledIssueInvalidFingerprint` (`fingerprint`), `SEFiledIssueInvalidKind` (`kind`), `SEFiledIssueInvalidToolId` (`tool_id`), `SEFiledIssueInvalidUrl` (`url`).

#### `ItemLink`

The link that ``link()`` made. In [`link.py`](item/link/link.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `kind` | `LinkKind` | required | Must be one of the values of LinkKind. |
| `from_id` | `str` | required | Must be a non-empty string. Stripped. |
| `to_id` | `str` | required | Must be a non-empty string. Stripped. |
| `tool_link` | `str` | required | Must be a non-empty string. Stripped. |
| `exact` | `bool` | `True` | Must be a boolean. `None` is accepted. |

Exceptions, in [`item_link_exceptions.py`](item/link/exception/item_link_exceptions.py): base `SEInvalidItemLinkException`; one per invalid field: `SEItemLinkInvalidExact` (`exact`), `SEItemLinkInvalidFromId` (`from_id`), `SEItemLinkInvalidKind` (`kind`), `SEItemLinkInvalidToId` (`to_id`), `SEItemLinkInvalidToolLink` (`tool_link`).

#### `PmModel`

Base of every model of a project-management adapter, read and written in kebab-case. In [`model.py`](model.py).

It has no exceptions of its own.

#### `ProjectBoard`

The project or board that `ensure_project` found or created. In [`board.py`](project/board/board.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `tool_id` | `str` | required | Must be a non-empty string. Stripped. |
| `name` | `str` | required | Must be a non-empty string. Stripped. |
| `url` | `Optional[str]` | `None` | Must be a non-empty string. Stripped. `None` is accepted. |

Exceptions, in [`project_board_exceptions.py`](project/board/exception/project_board_exceptions.py): base `SEInvalidProjectBoardException`; one per invalid field: `SEProjectBoardInvalidName` (`name`), `SEProjectBoardInvalidToolId` (`tool_id`), `SEProjectBoardInvalidUrl` (`url`).

#### `ToolAccount`

The tool's account of a person, never a token. In [`account.py`](tool/account/account.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `id` | `str` | required | Must be a non-empty string. Stripped. |
| `display_name` | `str` | required | Must be a non-empty string. Stripped. |
| `handle` | `Optional[str]` | `None` | Must be a non-empty string. Stripped. `None` is accepted. |

Exceptions, in [`tool_account_exceptions.py`](tool/account/exception/tool_account_exceptions.py): base `SEInvalidToolAccountException`; one per invalid field: `SEToolAccountInvalidDisplayName` (`display_name`), `SEToolAccountInvalidHandle` (`handle`), `SEToolAccountInvalidId` (`id`).

### The models of each tool's answers

The adapters read each tool's own answers into the models of that tool's folder, and the generic transports return no raw
dictionary: `GitHubApiClient.graphql`, `rest` and `rest_list`, `LinearGraphqlClient.execute` and `GitLabIssueClient.get_all`
build the model they are given, with one answer model per GraphQL document or REST resource kind. The GitHub models read
GraphQL's camelCase keys and forbid unknown keys (`extra="forbid"`), since a document's model mirrors its selection set;
the REST milestone and comment read their keys with `extra="ignore"`, because REST sends more fields than the adapter reads.
The adapters of each tool and the adapters of the shared
`tool/` folder read and write the columns and labels that every board has. Each of these models is a `PmModel`, or a
base of its own that reads the tool's keys (`GitHubGraphqlModel` and `LinearModel`, in camelCase), with its enums and
its exceptions in an `exception/` folder beside it: the grouped file `<model>_exceptions.py`, base `SEInvalid<Model>Exception`
first, then one `SE<Model>Invalid<Field>` per field.

| Folder | Models | Holds |
| --- | --- | --- |
| [`notion/`](notion/) | `NotionDatabase`, `NotionPage`, `NotionUser`, `NotionProperty` (with the enum `NotionPropertyKind`), `NotionParagraph` | A Notion database, page, user, property value and page paragraph, as the adapter reads and writes them |
| [`gitlab/`](gitlab/) | `GitLabIssue`, `GitLabIssueLink`, `GitLabProject`, `GitLabBoard`, `GitLabBoardList`, `GitLabEpic`, `GitLabLabel`, `GitLabMilestone`, `GitLabUser`, `GitLabAccessToken` | A GitLab issue and its link, the project, its issue board and the board's lists, the epic, label, milestone and user, and an access token read for its scopes only |
| [`github/`](github/) | `GitHubGraphqlModel` (the base), `GitHubAnswer` (the base of the answers), one answer per GraphQL document (`ViewerAnswer`, `ProjectsAnswer`, `IssueAnswer`, `ProjectItemsAnswer`, `RepositoryIssuesAnswer`, `SetStatusAnswer`, `CreateIssueAnswer`... under `answer/`), the nodes they select (`IssueNode`, `ProjectNode`, `ProjectItemNode`, `LabelNode`, `UserNode`, `MilestoneNode`...), the mutation payloads (`ItemPayload`, `SubIssuePayload`...), `CommentResource`, and the REST `MilestoneResource` (with the enum `MilestoneState`) | The `data` object of each GraphQL document as one answer model, the nodes and payloads those documents select, and the REST resources the adapter reads |
| [`linear/`](linear/) | `LinearModel` (the base), `LinearAnswer` and one answer per document (`LinearViewerAnswer`, `LinearIssuesAnswer`, `LinearIssueCreateAnswer`...), `LinearPayload` and its payloads, `LinearConnection`, `LinearPage`, `LinearPageInfo`, `LinearIssue`, `LinearAccount`, `LinearOrganization`, `LinearTeam`, `LinearLabel`, `LinearProject`, `LinearState`, `LinearIssueReference`, `LinearIssueRelation` | The answer of one document, the mutation payloads, the connections and their page information, and the issue, account, team, label, project, state and relation the documents select |
| [`tool/column/`](tool/column/) | `ToolColumn` | One list of a board, as the Trello adapter reads it |
| [`tool/label/`](tool/label/) | `ToolLabel` | One label of a board, as the Trello and GitLab adapters read it |

## 🕸️ Code graph

![graphify graph of model/pm_adapters](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its most connected nodes are `BoardItem` (19 edges),
`SEInvalidBoardItemException` (16 edges), `ColumnMapping` (12 edges) and `PmModel` (12 edges).

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/extension/adapter/pm
```

## 📁 Structure

```text
pm/
├── enums.py      # BoardItemKind, FiledIssueKind, LinkKind, PmCapability, TicketState
├── model.py      # PmModel: the base of every model, kebab-case keys
├── access/
│   └── check/    # AccessCheck and its exceptions
├── board/
│   └── item/     # BoardItem and its exceptions
├── column/
│   └── mapping/  # ColumnMapping and its exceptions
├── degradation/  # Degradation and its exceptions
├── description/  # ToolDescription and its exceptions
├── exception/    # project_tool_errors.py: the SEProjectToolError family
├── filed/
│   └── issue/    # FiledIssue and its exceptions
├── github/       # The GraphQL answers (one per document), their nodes and payloads, and the REST milestone and comment
├── gitlab/       # GitLab's issue, link, project, board and its lists, epic, label, milestone, user and token
├── item/
│   └── link/     # ItemLink and its exceptions
├── linear/       # The Linear answers (one per document), payloads, connections and nodes, with camelCase keys
├── notion/       # The Notion database, page, user, property and paragraph
├── project/
│   └── board/    # ProjectBoard and its exceptions
└── tool/
    ├── account/  # ToolAccount and its exceptions
    ├── column/   # ToolColumn and its exceptions
    └── label/    # ToolLabel and its exceptions
```

## ✅ Testing

```bash
uv run pytest tests/model/extension/adapter/pm -n 2
```

## 📖 Related documentation

- [E-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md): the board item.
- [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): the adapter interface that returns these models.
- [REQ-T04-07](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md): the assignees of the board items.
- [D38](../../../../../../docs/specs/06-decisions/technical/d38-kebab-case-data-names.md) and [D44](../../../../../../docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md): the decisions.
- [The adapters of `pm/`](../../../../extension/adapter/pm/README.md): the adapters that use these models.

<p align="center"><sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
