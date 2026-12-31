<p align="center">
  <h1 align="center">🦊 <code>gitlab/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="GitLab issues and boards" src="https://img.shields.io/badge/GitLab-issues%20%2B%20boards-FC6D26?logo=gitlab&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The GitLab issues and boards adapter</b> puts a project's <b>board</b> on GitLab: one <b>issue</b> per phase, epic
  and ticket, moved between <b>scoped labels</b> as the ticket progresses, with its <b>milestones</b>, its <b>links</b>
  and its <b>assignee</b>. It reads the same GitLab token as the Git host adapter, and implements all 21 operations of the
  project-management interface on the GitLab REST API v4.
</p>

> [!NOTE]
> **Status:** built by ticket `T4.11`, with its tests (`tests/contract/pm/gitlab` and `tests/extension/adapter/pm/gitlab`).
> It is the adapter of `project-management.tool: gitlab` in `harness.yaml`, for gitlab.com and for a self-managed instance.
> Its assignee is handled here too, as [REQ-T04-07](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
> asks. Its least-privilege token scopes are in [the technical page](../../../../../../docs/technical/adapters/gitlab-issues.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🔧 Configuration](#-configuration)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The folder sits in [`adapter/pm/`](../README.md), the project-management tools, under [`adapter/`](../../README.md).
`GitLabIssueAdapter` of [`gitlab.py`](gitlab.py) subclasses `ProjectToolAdapter` of [`tool.py`](../tool.py), sets its
`ID` to `gitlab` and implements the 21 operations on the GitLab REST API. Its HTTP client subclasses `ProjectToolClient`
of [`http/pm.py`](../../http/pm.py), so it reads its token from the credential store, retries a rate limit and maps every
failure to the `SEProjectToolError` family, as the other adapters do.

Its declared capabilities are assignees, blocked-by links, labels, milestones, parent links and transitions. The engine
finds it through the `hscaffold.pm_tools` entry point `gitlab` in [`pyproject.toml`](../../../../../../pyproject.toml).

| Delivers | Specification | Ticket |
| --- | --- | --- |
| The GitLab issues and boards adapter, passing the contract suite against a recorded GitLab API | [REQ-T04-04](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md) | T4.11 |
| The operations every project-management tool answers | [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), [REQ-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md) | T4.11 |
| The six ticket states mapped to the board's lists | [REQ-T04-05](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md), [BR-F6-06](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md) | T4.11 |
| The assignee of a card, so a claim shows on the board | [REQ-T04-07](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) | T4.11 |

It shares its token entry with the [GitLab Git host adapter](../../git/gitlab/README.md), which is why REQ-T04-04 asks both
adapters to document one set of scopes ([REQ-T08-05](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).

## 💼 Business logic

What REQ-T04-04 requires, in business terms:

- **A GitLab team keeps its board where its code is** ([D6](../../../../../../docs/specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md)),
  without a second tool to pay for.
- **One token for both adapters.** The Git host adapter and this one read the same credential entry, so the number of
  credentials a team manages stays down.
- **One item per phase, epic and ticket, never twice.** An issue whose title opens with the roadmap ID is returned, not
  created again ([BR-F6-05](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md),
  [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)).
- **A move replaces the column.** The scoped label of the new column replaces the other column labels, and a ticket in
  Done is closed. Any other state reopens a closed issue.
- **A claim is never lost to a tool gap.** An issue held by another account is refused by name, and a claim of the
  holder is accepted again without a write.
- **A missing parent link is reported, not hidden.** Without a group epic, the closest link GitLab has, `relates_to`, is
  used and the link says it is not exact ([UC-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)).
- **One list per mapped column.** `ensure_project` finds or creates each list of the mapping, so a run stopped half-way is completed by the next one, and a list a person added is kept.
- **A label missing on the project is created once**, when it is first needed.

## ⚙️ How it works

**Interface version 2.** The adapter implements version 2 of [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), in which every operation that calls the tool is a coroutine that the caller awaits, with no thread ([D59](../../../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)). The operations of the adapter are coroutines. Its board, its reader and its links await the client's `request`, `send`, `get_all` and `details` methods, which await `_send_async`. `describe` and `board_url` stay synchronous, and so does the parsing of an answer and the error mapping, which send nothing.

```mermaid
flowchart LR
    cfg[harness.yaml: project-management.tool, site, project] --> lookup[AdapterLookup.project_tool]
    lookup --> reg[Registry, group hscaffold.pm_tools]
    reg --> adapter[GitLabIssueAdapter]
    adapter -- awaits --> board[GitLabIssueBoard]
    adapter -- awaits --> reader[GitLabIssueReader]
    adapter -- awaits --> links[GitLabIssueLinks]
    board --> client[GitLabIssueClient]
    links --> reader
    links --> client
    adapter -- awaits --> client
    client --> api[GitLab REST API v4, token of the gitlab credential]
```

The adapter is a thin layer over four collaborators, each built in its constructor:

1. **The client**, [`client/client.py`](client/client.py): `GitLabIssueClient` builds the paths of the project and of its
   issues, sends each request with the token in its header, pages through the lists (100 items a page) and sends again a
   rate-limited request. It reads the project once and keeps it, and `details` returns that project as a `GitLabProject`
   model. `get_all(operation, path, item, query)` builds one model of `item` for each entry of a list, page after page. An
   entry that is not an object, or that its model refuses, is skipped with a WARNING that names only the error's type.
   `send` makes a request whose answer is not read. The client never logs its token or the whole address of a request.
2. **The reader**, [`reader/reader.py`](reader/reader.py): `GitLabIssueReader` turns a `GitLabIssue` model into a `BoardItem`. It
   reads the roadmap ID from the title, the kind (`P` for a phase, `E` for an epic, otherwise a ticket), the labels, the
   milestone, the assignee, the parent and the blocking links, the column from the `status::` label, and the fingerprint
   of a filed issue from any line of the description. The links it is given are `GitLabIssueLink` models.
3. **The board**, [`board/board.py`](board/board.py): `GitLabIssueBoard` finds or creates the board named `Roadmap`, its
   lists (one per mapped column, whatever its name, and none for Open or Closed, which GitLab gives every board), its labels,
   which it returns as `ToolLabel` models, and reads its columns and its address.
4. **The links**, [`link/link.py`](link/link.py): `GitLabIssueLinks` makes a parent link in a group epic, or a
   `is_blocked_by` link, and falls back to `relates_to` when GitLab refuses or has no epic. It returns the links of an issue
   as `GitLabIssueLink` models.

The adapter in [`gitlab.py`](gitlab.py) then does the rest, in the order each operation runs:

1. **Describe.** `describe` returns the adapter ID, its interface version and its capabilities, sorted by value.
2. **Degrade or fail.** A feature GitLab lacks returns a `Degradation` through `_degrade`, which logs a warning and names the
   operation, the reason and what to do instead. A failure is raised through `_fail` as an `SEProjectToolError` of the
   right family, which logs an error first.
3. **Write in one request.** A move, a close or a reopen is one `PUT` of the issue, with `add_labels`, `remove_labels` and
   `state_event`. No write sends `assignee_ids` except `assign` and `unassign`, so the assignee a person set is kept.
4. **Find items through the list.** Every issue is listed in full and searched here, never with GitLab's search
   parameter, which does not match a title fragment shorter than three characters such as `P4`.

### The 21 operations

Each path is below `/api/v4/projects/<project path, percent-encoded>`, which the client builds. "Degrades" names the
`Degradation` returned, when there is one.

| Operation | Endpoints, in order | Returns | Refuses or degrades |
| --- | --- | --- | --- |
| `describe` | None: it reads the capabilities only | `ToolDescription` | Never |
| `check_access` | `GET /user`, then `GET /personal_access_tokens/self` for the scopes | `AccessCheck` with the scopes granted and needed | `SEProjectToolRefusedError` when the user has no username; degrades when GitLab does not give the scopes |
| `ensure_project` | `GET` the project, then the board: `GET /boards`, `POST /boards` when missing, `POST` each missing list | `ProjectBoard` | Refuses a project that is not the configured path |
| `columns` | `GET /boards`, then the lists of the board | The list of columns: `Open`, the lists by position, then `Closed` | Raises an `SEProjectToolError` when the board cannot be read |
| `check_columns` | The board only, with no write | The states whose column is missing | Never |
| `create_item` | `GET /issues`, `GET /labels`, `POST /labels` for each missing label, `GET /milestones`, `POST /issues` | `BoardItem`: the existing issue when its title has the roadmap ID | Refuses a milestone it cannot resolve |
| `update_item` | `GET /issues/:iid`, `PUT /issues/:iid` with the title, the description and `add_labels` | `BoardItem` | Refuses an issue with no roadmap ID, or a filed one |
| `read_item` | `GET /issues/:iid`, then its links | `BoardItem` | Refuses an issue with no roadmap ID, or a filed one |
| `list_items` | `GET /issues`, page after page, then `GET /issues/:iid/links` for each item | The `BoardItem` of each issue with a roadmap ID, filed issues left out | Never |
| `link` | Parent: `GET /groups/:group/epics`, `POST` the epic when missing, `POST /groups/:group/epics/:iid/issues/:id`. Blocked by: `GET /issues/:iid/links`, `POST /issues/:iid/links` | `ItemLink`, with `exact` true for `epic` or `is_blocked_by` | Degrades to `relates_to` with `exact` false; an issue linked to itself gets the link `none` |
| `move_item` | `GET /issues/:iid`, `GET /boards`, `PUT /issues/:iid` with `add_labels`, `remove_labels` and `state_event` | `BoardItem` | Refuses with `SEProjectToolColumnError` when there is no mapping, or the column is not on the board |
| `close_item` | `GET /issues/:iid`, `PUT` with `state_event` `close` and the Done label | `BoardItem`, closed | Refuses an issue with no roadmap ID, or a filed one |
| `ensure_milestone` | `GET /milestones`, `POST /milestones` when missing | `None` | Never |
| `close_milestone` | `GET /milestones`, `PUT /milestones/:id` with `state_event` `close` | `None`; no write when already closed | Refuses with `SEProjectToolRefusedError` when the milestone does not exist |
| `ensure_labels` | `GET /labels`, `POST /labels` for each missing label | `None` | Never |
| `assign` | `GET /issues/:iid`, `GET /users?username=`, `PUT /issues/:iid` with `assignee_ids` | `BoardItem` | `SEProjectToolClaimedError` when another account holds it; `SEProjectToolRefusedError` when no active user has the name |
| `unassign` | `PUT /issues/:iid` with `assignee_ids` `[0]` | `None` | Never |
| `find_account` | `GET /users?username=` | `ToolAccount`, or `None` with a warning | Never |
| `remove_label` | `GET /issues/:iid`, then `PUT` with `remove_labels`, only when the label is there | `None` | Never |
| `file_issue` | `GET /issues`, looking for the fingerprint; `POST /issues` otherwise, with the marker on its last line | `FiledIssue`, the existing one for a known fingerprint | Never |
| `board_url` | `GET` the project and `GET /boards`: the address is built from the web address of the project and the board; no call when no project is set | `str`, or `None` when no project is set | Refuses a project with no web address |

### The assignee

`GitLabAssignee`, in [`assignee/`](assignee/), reads the holder of an issue from the first of `assignees`, else from
`assignee`, through `GitLabIssueReader`. It extends the `ItemAssignee` base of [`pm/`](../README.md). `assign` takes a
free issue, keeps one the same account holds, and raises `SEProjectToolClaimedError` naming the other holder. Only
`assign` and `unassign` send `assignee_ids`, so `update_item`, `move_item`, `close_item` and `link` keep the assignee.

### The models

The adapter reads GitLab's answers into the models of
[`model/extension/adapter/pm/gitlab/`](../../../../model/extension/adapter/pm/gitlab/), each a `PmModel` with its grouped
exceptions, the base `SEInvalidGitLab<Model>Exception` first. The board's labels are the shared `ToolLabel` and `ToolColumn`
models of [`model/extension/adapter/pm/tool/`](../../../../model/extension/adapter/pm/tool/).

| Model | File | Holds |
| --- | --- | --- |
| `GitLabIssue` | [`issue/issue.py`](../../../../model/extension/adapter/pm/gitlab/issue/issue.py) | A project issue: its id, its IID, its title, its labels, its assignees, its milestone and its web address |
| `GitLabIssueLink` | [`link/link.py`](../../../../model/extension/adapter/pm/gitlab/link/link.py) | One link of an issue: its IID, its project and its link type |
| `GitLabProject` | [`project/project.py`](../../../../model/extension/adapter/pm/gitlab/project/project.py) | The project the adapter works on: its id, its path with namespace and its web address |
| `GitLabBoard` | [`board/board.py`](../../../../model/extension/adapter/pm/gitlab/board/board.py) | An issue board: its id, its name and its lists |
| `GitLabBoardList` | [`board/list/list.py`](../../../../model/extension/adapter/pm/gitlab/board/list/list.py) | One list of a board: its id, its label and its position |
| `GitLabEpic` | [`epic/epic.py`](../../../../model/extension/adapter/pm/gitlab/epic/epic.py) | A group epic: its id, its IID, its title and its description |
| `GitLabLabel` | [`label/label.py`](../../../../model/extension/adapter/pm/gitlab/label/label.py) | A project label: its id and its name |
| `GitLabMilestone` | [`milestone/milestone.py`](../../../../model/extension/adapter/pm/gitlab/milestone/milestone.py) | A milestone: its id, its title and its state |
| `GitLabUser` | [`user/user.py`](../../../../model/extension/adapter/pm/gitlab/user/user.py) | An account: its id, its name, its username and its state |
| `GitLabAccessToken` | [`token/token.py`](../../../../model/extension/adapter/pm/gitlab/token/token.py) | The access token's scopes, read for the check only |
| `GitLabBoardList` | [`board/list/list.py`](../../../../model/extension/adapter/pm/gitlab/board/list/list.py) | One list of a board: its id, its label and its position |
| `GitLabEpic` | [`epic/epic.py`](../../../../model/extension/adapter/pm/gitlab/epic/epic.py) | A group epic: its id, its IID, its title and its description |
| `GitLabLabel` | [`label/label.py`](../../../../model/extension/adapter/pm/gitlab/label/label.py) | A project label, with its integer id |
| `GitLabMilestone` | [`milestone/milestone.py`](../../../../model/extension/adapter/pm/gitlab/milestone/milestone.py) | A project milestone: its id, its title and its state |
| `GitLabUser` | [`user/user.py`](../../../../model/extension/adapter/pm/gitlab/user/user.py) | A GitLab user: its id, its name, its username and its state |
| `GitLabAccessToken` | [`token/token.py`](../../../../model/extension/adapter/pm/gitlab/token/token.py) | The record of an access token, read for its scopes only |

### The degradation against an error

| Situation | Returned or raised | Example |
| --- | --- | --- |
| GitLab has no scopes to report | A `Degradation`, and the caller goes on | `check_access` names the scopes to give the token |
| GitLab has no epic, or refuses it | An `ItemLink` with `exact` false, and the caller goes on | `link` makes `relates_to` |
| The token is refused | `SEProjectToolUnauthorizedError`, and the caller stops | A 401 or 403 answer |
| Another account holds the issue | `SEProjectToolClaimedError`, naming the holder | `assign` on an issue of another user |
| The column of a state is not on the board | `SEProjectToolColumnError`, and the caller stops | `move_item` before `ensure_project` |

## 🕸️ Code graph

![graphify graph of this folder](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its labelled nodes include `GitLabIssueAdapter`, its four
collaborators, the client and `ProjectToolAdapter`.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/pm/gitlab
```

## 📁 Structure

```text
gitlab/
├── .graphify/        # The code graph of this folder, drawn by readmes.py
├── README.md         # This page
├── __init__.py       # The package, with no code of its own
├── gitlab.py         # GitLabIssueAdapter: the 21 operations, the degradations and the errors
├── assignee/
│   └── assignee.py   # GitLabAssignee: reads the holder of an issue, from assignees or assignee
├── board/
│   └── board.py      # GitLabIssueBoard: the Roadmap board, its lists and its labels
├── client/
│   └── client.py     # GitLabIssueClient: the REST calls, the paging and the paths of the project
├── link/
│   └── link.py       # GitLabIssueLinks: the parent epic, the blocked-by link and relates_to
└── reader/
    └── reader.py     # GitLabIssueReader: an issue model as a board item, its labels and its assignee
```

## 🔧 Configuration

The adapter reads the project-management settings of `harness.yaml`, and its token from the `gitlab` credential:

| Key or variable | Value | Use |
| --- | --- | --- |
| `project-management.tool` | `gitlab` | Selects this adapter |
| `project-management.site` | The address of the instance, such as `https://gitlab.com` (the default) | Where the calls go, below `/api/v4` |
| `project-management.project` | The project path, such as `group/name` | The project whose issues and board the calls act on |
| `project-management.columns` | One GitLab state per ticket state | The columns of the board |
| `HSCAFFOLD_GITLAB_TOKEN` | A personal access token | Read by the client at its first call, never written in a file or a log |

The token scopes each feature needs are listed in [the technical page](../../../../../../docs/technical/adapters/gitlab-issues.md).

## ✅ Testing

The contract suite runs every operation against a recorded GitLab project, through a local fake server:

```bash
uv run pytest tests/contract/pm/gitlab -n 2
uv run pytest tests/extension/adapter/pm/gitlab -n 2
```

- [`tests/contract/pm/gitlab/`](../../../../../../tests/contract/pm/gitlab/) checks the contract, the board, the links, the
  moves, the assignee, the paging and the token.
- [`tests/extension/adapter/pm/gitlab/`](../../../../../../tests/extension/adapter/pm/gitlab/) checks the adapter, its
  client, its board, its links and its reader one by one.

## 📖 Related documentation

- [REQ-T04-04, GitLab issues and boards](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-04-gitlab-issues-and-boards.md)
  and [I-T04-01, the project-management adapter interface](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md).
- [The GitLab issues and boards adapter, technical page](../../../../../../docs/technical/adapters/gitlab-issues.md): the
  columns, the credential, the scopes per feature, the links and `check_access`.
- [T4 Project-management adapters](../../../../../../docs/specs/03-technical/t04-project-management-adapters/README.md) and
  [phase P4](../../../../../../docs/specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md).
- [The project-management adapters](../README.md) and [the GitLab Git host adapter](../../git/gitlab/README.md).

<p align="center"><sub>Part of <a href="../../../../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
