<p align="center">
  <h1 align="center">🟣 <code>pm/linear/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  The **Linear project-management adapter**: it puts the **roadmap on a Linear team**, one issue per phase, epic and
  ticket, with their **links** and **workflow states**, using only the **standard library** to call Linear's
  **GraphQL API**.
</p>

> [!NOTE]
> **Status:** built by ticket `T4.12`, with its tests. It is the adapter of `project-management.tool: linear` in
> `harness.yaml` ([REQ-T04-08](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md)).
> The "(Proposed)" items of that page are not yet confirmed by its owner, and each is marked as such below.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🔐 Permissions and the token](#-permissions-and-the-token)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [🔧 Configuration](#-configuration)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

``LinearAdapter`` implements the interface of [`ProjectToolAdapter`](../tool.py) on Linear. A team on Linear
can keep its board there, and the harness moves the cards as the tickets progress, without a team having to leave Linear
for the harness. The adapter sits in the adapter layer, imports the engine's models, and imports no other adapter.

Its entry point is ``linear``, in the group ``hscaffold.pm_tools`` of the [`pyproject.toml`](../../../../../../pyproject.toml),
and the [registry](../../../registry/README.md) finds it like every other adapter. It delivers
[REQ-T04-08](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md),
on the interface of [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md),
and it reads and writes the board items of [E-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md).

## 💼 Business logic

- **The roadmap is on the board.** The board is created from the roadmap: one item per phase, epic and ticket, titled with
  its roadmap ID, as [UC-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) asks.
  An item whose title starts with the same ID is returned and never created twice (Proposed in REQ-T04-08).
- **The structure of the roadmap is visible.** The epic is the parent issue of its tickets, and each prerequisite is a
  "blocks" relation (Proposed: to be confirmed against Linear's API before the build).
- **A phase is a project, or a label.** A phase becomes a Linear project when the workspace has that feature, and a
  label otherwise. When Linear refuses the project, ``ensure_milestone`` returns a ``Degradation`` and the phase is kept as
  a label (Proposed).
- **The card moves with the ticket.** A move sets the workflow state of the team that carries the name of the column in
  the column mapping (a `ColumnMapping`, which the caller of `AdapterLookup.project_tool` passes in; the `project-management.columns` key of `harness.yaml` that fills it is not in the configuration model yet and comes with P6, [REQ-T04-05](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)), as [UC-F6-02](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)
  describes. A state the team lacks is reported, never guessed ([BR-F6-06](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)).
- **People are found in the workspace.** An assignee is looked up among the active users of the workspace, by the handle
  it is given, which may be a display name, an e-mail or the part of the e-mail before the `@`. The `team.people` list that
  [REQ-T04-07](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) proposes for those handles is not in the configuration model: the caller passes the handle.
  An account that cannot be found is logged as a warning, and no account is returned.
- **Nothing is filed twice.** A filed issue carries the fingerprint of its finding, and the same fingerprint is kept once.

## ⚙️ How it works

**Interface version 2.** The adapter implements version 2 of [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), in which every operation that calls the tool is a coroutine that the caller awaits, with no thread ([D59](../../../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)). The operations of the adapter are coroutines. They await the client's `execute` method, which awaits `_send_async`, and the reader's calls. `describe` and `board_url` stay synchronous, and so does the parsing of an answer, which send nothing.

```mermaid
flowchart LR
    Command[Engine command] --> Adapter[LinearAdapter]
    Adapter -- awaits --> Reader[LinearIssueReader]
    Adapter -- awaits --> Client[LinearGraphqlClient]
    Client --> Store[(Credential store)]
    Client --> Api[Linear GraphQL API]
    Api -- RATELIMITED or 429 --> Retry[Wait, then retry]
    Retry --> Client
    Api --> Adapter
    Adapter --> Board[ProjectBoard, BoardItem, Degradation]
```

The steps, in the order they run:

1. **Build.** [`LinearAdapter`](linear.py) is built with the project-management configuration and the column mapping. It
   makes no call and reads no credential when built.
2. **Look up the team once.** The first operation that needs the team reads it from the API: its states, its labels and
   the URL key of the organisation. ``check_columns`` checks the states against the column mapping.
3. **Send GraphQL.** [`LinearGraphqlClient`](client/client.py) reads the token from the store at its first call, and
   sends each document to ``https://api.linear.app/graphql`` with the standard library. A rate limit (HTTP 429, or the
   ``RATELIMITED`` code) waits ``RETRY_WAIT_S`` and retries, at most ``RETRIES_MAX`` times, then raises
   ``SEProjectToolRateLimitedError``.
4. **Read the items.** [`LinearIssueReader`](reader/reader.py) turns each Linear issue into a ``BoardItem``, with its
   state mapped back to a column, its labels and its assignee.
5. **Move, link, file.** Moves set the state id of the team's state of that name. Links use the ``parent`` and ``blocks``
   relations. An issue is filed once per fingerprint, which the body carries as a marker line.
6. **Raise or degrade.** A move to a state the team lacks raises ``SEProjectToolColumnError``, and a move that the workflow
   forbids raises ``SEProjectToolTransitionError``, both naming the states. A phase that Linear refuses as a project
   returns a ``Degradation`` with the reason and what the person does instead, and the phase is kept as a label.

### Degradations and errors

| Case | Result |
| --- | --- |
| A move to a state the team does not have | ``SEProjectToolColumnError``, naming the state and the column |
| A workflow that forbids a move | ``SEProjectToolTransitionError``, naming the current state, the target and the states of the team |
| A phase that Linear refuses as a project | A ``Degradation``, and the phase is kept as a label (Proposed) |
| An assignee the workspace does not have | ``find_account`` logs a warning and returns no account; nothing is written |
| A rate limit that lasts through every retry | ``SEProjectToolRateLimitedError`` |
| No token in the store | ``SEProjectToolUnauthorizedError``, naming ``linear`` and never a value |

The errors are those of [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md).

### The operations

`LinearAdapter` (ID `linear`) implements the 21 operations of [`ProjectToolAdapter`](../tool.py). Its capabilities are
`assignees`, `blocked-by-links`, `labels` and `parent-links`: Linear has no milestone object and no `transitions`
capability, so a phase is a Linear project, or a label when Linear refuses the project. The board is one Linear team,
named by its key in `project-management.project`, and every call is a `POST` of one GraphQL document to
`https://api.linear.app/graphql`. The documents are constants of `LinearGraphqlClient`, not files. A missing team key
raises `SEProjectToolRefusedError`.

| Operation | What it does | Real call | Returns | Raises or refuses |
| --- | --- | --- | --- | --- |
| `describe` | Names the adapter and its four capabilities | none | `ToolDescription` | nothing |
| `check_access` | Reads the account behind the token, and the team | query `Viewer`, then `Team` | `AccessCheck`. `granted` is the constant `read`, `write`, equal to `needed`: the adapter reads no scope from the token | `SEProjectToolUnauthorizedError` on a refused token; `SEProjectToolRefusedError` when no team has the key |
| `ensure_project` | Reads the team; it creates none | `Team` (states, labels, organisation URL key), once, then `TeamLabels` while pages remain | `ProjectBoard`: team id and name, `https://linear.app/<urlKey>/team/<key>` | `SEProjectToolRefusedError` |
| `columns` | Lists the workflow states of the team | as `ensure_project` | `List[str]` | as above |
| `check_columns` | Names the ticket states whose column is not a team state (exact match) | as `ensure_project` | `List[TicketState]` | as above |
| `create_item` | Creates an issue once per roadmap ID | `Issues` (paged, 50), `IssueLabelCreate` for each missing label, `Projects` (paged, 100) to find the milestone as a project, `IssueCreate` | `BoardItem`. The title takes the prefix `<roadmap ID> `. A milestone that matches no project name is ignored | `SEProjectToolRefusedError` |
| `update_item` | Rewrites title, description and labels | `Issue`, `IssueLabelCreate` for new labels, `IssueUpdate` | `BoardItem`. The labels it already holds are kept and the new ones added | `SEProjectToolRefusedError` when the title holds no roadmap ID |
| `read_item` | Reads one issue | `Issue` (up to 250 labels, 100 inverse relations) | `BoardItem`. The column is the ticket state of the state name, `closed` is a state of type `completed` or `canceled`, the blockers are the inverse relations of type `blocks` | as above |
| `list_items` | Lists the team's issues | `Issues`, 50 a page, by cursor (20 labels and 30 relations per issue) | `List[BoardItem]`. An issue with no `P<n>`, `E<n>.<n>` or `T<n>.<nn>` at the start of its title is left out | nothing special |
| `link` | Links two issues | `parent`: `IssueUpdate` with `parentId`. `blocked-by`: `IssueRelationCreate` of type `blocks`, the blocker as `issueId` | `ItemLink`, exact. An item linked to itself gives a link `none`, not exact, with no call | `SEProjectToolRefusedError` |
| `move_item` | Sets the workflow state | `Team`, then `IssueUpdate` with the `stateId` of the state named by the mapping, then `Issue` | `BoardItem` | `SEProjectToolColumnError` with no mapping or no state of that name. `SEProjectToolTransitionError` naming the current state, the target and the team's states when Linear refuses the move |
| `close_item` | Moves to the `done` column, else to the first state of type `completed` | `Team`, `IssueUpdate` | `BoardItem` | `SEProjectToolRefusedError` when no completed state exists |
| `ensure_milestone` | Creates a Linear project of that name when missing | `Projects`, then `ProjectCreate` with the team | `None` | A `Degradation` when Linear refuses: the name is created as a label and the issues are labelled instead |
| `close_milestone` | Completes the project of that name | `Projects`, then `ProjectUpdate` with `state` `completed` | `None` | A `Degradation` when no project has the name, or Linear refuses ("close the phase by hand") |
| `ensure_labels` | Creates the missing team labels | `IssueLabelCreate` for each name not among the team's labels | `None` | nothing special |
| `assign` | Takes an issue for an account | `Issue`, then `IssueUpdate` with `assigneeId` | `BoardItem`. The same account again changes nothing | `SEProjectToolClaimedError` naming the holder when another account holds it |
| `unassign` | Clears the assignee | `IssueUpdate` with `assigneeId` null | `None` | nothing special |
| `find_account` | Looks up an active user by display name, e-mail or the part of the e-mail before `@`, without case | `Users`, 100 a page | `ToolAccount`, or `None` with a warning in the log | nothing special |
| `remove_label` | Removes a label | `Issue`, then `IssueUpdate` with the remaining label ids | `None`. A label the issue does not hold changes nothing | nothing special |
| `file_issue` | Files an issue once per fingerprint | `Issues` to look for `hscaffold-fingerprint: <fingerprint>` in a description, then `IssueLabelCreate` and `IssueCreate` | `FiledIssue`, the existing issue when the marker is found | `SEProjectToolRefusedError` |
| `board_url` | Gives the team address | as `ensure_project`; `None` when no team key is set | `str` or `None` | as `ensure_project` |

`LinearGraphqlClient.execute(operation, operation_name, query, variables, answer)` sends one named document with its
variables (the only place a `JsonValue` is sent), and returns the answer model it is given, built from the `data` object.
`LinearIssueReader` has `roadmap_id` (the leading `P`, `E` or `T` identifier), `kind_of` (the letter gives phase, epic or
ticket) and `read` (a `LinearIssue` model as a `BoardItem`, or `None`).

### Credentials, limits, paging and retries

| Topic | What the code does |
| --- | --- |
| Credential | A token from `HSCAFFOLD_LINEAR_TOKEN`, then the keyring. A key starting `lin_api_` is sent as it is in `Authorization`; any other token as `Bearer <token>` |
| Timeout | 30 seconds a request |
| Paging | Cursor `after` and `pageInfo.hasNextPage`: issues 50 a page, projects, users and labels 100 a page |
| Retries | An HTTP `429`, or a GraphQL error with the code `RATELIMITED`, is retried at most 3 times with a fixed wait of 2 seconds (`Retry-After` is not read). Then `SEProjectToolRateLimitedError` |
| Errors | A `401`, a `403` or the codes `AUTHENTICATION_ERROR` and `FORBIDDEN` are `SEProjectToolUnauthorizedError`. Any other status of 400 or more, an answer with `errors`, or a `data` object its answer model refuses, is `SEProjectToolRefusedError` with Linear's message, the token masked as `***`. An unreachable host is `SEProjectToolUnreachableError` |

## 🔐 Permissions and the token

The credential is named ``linear`` ([REQ-T08-05](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).
It is stored with the command below, or read from the environment variable ``HSCAFFOLD_LINEAR_TOKEN``. It is **never** written
in `harness.yaml`:

```bash
hscaffold credentials set linear
```

Two kinds of token are accepted:

| Token | How it is sent | Scopes |
| --- | --- | --- |
| A personal API key, starting with ``lin_api_`` | As it is, in the ``Authorization`` header | ``read`` and ``write`` needed, none read back |
| An OAuth token | As ``Bearer <token>`` | ``read`` and ``write`` needed, none read back |

- **``read``** lists the team, its states and labels, the projects and the issues, and looks up the users of the workspace
  for the handle it is given.
- **``write``** creates the issues, the labels and the projects of a phase, sets their parent and blocking links, moves
  their states, and changes their assignee.

The adapter never sends the assignee with an update, a move or a close. The token stays in the client: it appears in
no return value, no log line and no error message.

## 🕸️ Code graph

![graphify graph of pm/linear](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its labelled nodes include ``LinearAdapter``,
``LinearGraphqlClient`` and ``LinearIssueReader``.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/pm/linear
```

## 📁 Structure

```text
linear/
├── __init__.py      # The package of the Linear adapter
├── linear.py        # LinearAdapter: the adapter, entry point linear
├── client/          # The GraphQL client and its documents
│   ├── __init__.py  # The package of the GraphQL client
│   └── client.py    # LinearGraphqlClient: the GraphQL documents, sent and retried on a rate limit
└── reader/          # The issues read as board items
    ├── __init__.py  # The package of the issue reader
    └── reader.py    # LinearIssueReader: a Linear issue as a BoardItem
```

## 🚀 Usage

A team sets the tool and its team key in `harness.yaml`, then stores the token:

```yaml
project-management:
  tool: linear
  project: ENG
```

```bash
hscaffold credentials set linear
hscaffold doctor
```

The adapter's ``check_access`` returns the account of the token, and its `granted` list is the constant ``read``, ``write``, the same as `needed`: no scope is read from the token. 
``check_columns`` names each state of the column mapping that the workflow lacks
([REQ-T04-05](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)).
``hscaffold doctor`` does not call the project-management adapter yet: it is wired to these two checks in P6, and only then
will it show their result.

## 🔧 Configuration

| Key | Value | Meaning |
| --- | --- | --- |
| ``project-management.tool`` | ``linear`` | Selects this adapter |
| ``project-management.project`` | the team key, such as ``ENG`` (Proposed) | The Linear team that carries the board |

The six ticket states are mapped to the team's workflow states by a `ColumnMapping` that the caller passes to the adapter, since `harness.yaml` has no `project-management.columns` key yet (P6, [REQ-T04-05](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)). The section `project-management` holds `tool`, `site` and `project` only; `site` is not read by this adapter, which always calls `https://api.linear.app/graphql`.

The token is the only secret, and it lives in the credential store, under the name ``linear``. See the
[credential store](../../../../core/credential/README.md) and the [configuration](../../../../model/core/config/README.md).

## ✅ Testing

The contract suite runs against a recorded Linear API, so it needs no network connection. It runs on Windows, macOS and
Linux:

```bash
uv run pytest tests/contract/pm/linear tests/extension/adapter/pm/linear -n 2
```

The contract suite includes a workflow that forbids a move, so that the ``SEProjectToolTransitionError`` of [REQ-T04-08](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md) is tested.

## 📖 Related documentation

- [REQ-T04-08](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-08-linear.md): the Linear adapter (the "Proposed" items are not yet confirmed).
- [REQ-T04-07](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md): assignees of the board items.
- [REQ-T04-05](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md): columns mapped in `harness.yaml`.
- [REQ-T08-05](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md): least-privilege tokens per adapter.
- [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): the adapter interface.
- [BR-F6-06](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md): columns map to each tool's own states.
- [The adapters of `pm/`](../README.md): the other adapters and the lookup.

<p align="center"><sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
