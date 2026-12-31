<p align="center">
  <h1 align="center">🐙 <code>pm/github/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="GitHub GraphQL" src="https://img.shields.io/badge/API-GitHub%20GraphQL-181717?logo=github&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The GitHub Projects adapter</b> puts the roadmap on one <b>GitHub project</b>: an issue for each phase, epic and
  ticket, moved across the columns of its <b>Status</b> field as the ticket progresses, and read back from it. It keeps
  every call <b>idempotent</b>, so that a run that is repeated creates nothing twice.
</p>

> [!NOTE]
> **Status:** the adapter exists, built by ticket `T4.09` (REQ-T04-02). It implements every operation of the
> project-management interface, [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md).
> Its contract suite runs against a recorded GitHub API, in [`tests/contract/pm/github/`](../../../../../../tests/contract/pm/github/).
> The other boards have their own adapters, listed in [the `pm/` README](../README.md); GitLab has none yet ([roadmap](../../../../../../docs/specs/00-vision/roadmap/README.md), T4.11).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [🔧 Configuration](#-configuration)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`pm/github/` is the adapter of GitHub Projects, the first board of the first release
([D6](../../../../../../docs/specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md)). It is
loaded by the registry under the `hscaffold.pm_tools` group as `github-projects`, and the harness reaches it only
through `ProjectToolAdapter` of [`tool.py`](../tool.py). Its package sits in `adapter/pm/github/`,
beside no other adapter, and it imports the engine's interfaces and models, never another adapter.

| Delivers | Specification |
| --- | --- |
| One GitHub project, with an issue for each roadmap item | [REQ-T04-02](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md) |
| The project-management adapter interface | [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md) |
| The assignee of a board item is never changed by the harness | [REQ-T04-07](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) |
| The least-privilege scopes of the token, per adapter | [REQ-T08-05](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md) |
| Create the board from the roadmap | [UC-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) |
| Move a card as its ticket progresses | [UC-F6-02](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md) |
| The project-management tools of the first release | [D6](../../../../../../docs/specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md) |
| The platforms the harness runs on | [Platforms](../../../../../../docs/specs/05-non-functional/platforms.md) |

## 💼 Business logic

The adapter lets a company see its roadmap where its developers already work, and keeps that view honest.

- **One card per roadmap item**, titled with its roadmap ID (`T4.04`, `E4.1`, `P4`), so that a person finds any item by
  its ID, and an item is never filed twice.
- **The card follows the ticket**: a move sets the Status field to the column of the ticket's state
  ([UC-F6-02](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)).
- **The assignee is never touched** by the harness on `update_item`, `move_item`, `close_item` or `link`, so a person who
  claimed a card keeps it ([REQ-T04-07](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)).
- **Least privilege**: the token needs the `project` scope for the board and the `repo` scope for the issues, and the
  adapter says which one is missing, rather than guessing ([REQ-T08-05](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).
- **Comments are the record of a run's lock.** `comment` writes one comment on the issue of an item through the REST
  comments endpoint, and `comments` reads every comment of the issue, oldest first, a page of 100 at a time. The start
  rule uses them to publish the areas and plan files of a ticket, and to read the other people's records
  ([UC-F9-04](../../../../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md)).
  Neither degrades on GitHub, and a refused comment raises an error.
- **A missing feature is reported, never hidden**: when GitHub refuses a sub-issue, the parent gets a task-list line
  and the link is reported as not exact, with a warning in the log. Only `check_access` returns a degradation, when GitHub gives no
  scopes for the token (a fine-grained token or an app), so they could not be read. A scope that is missing is named
  in the access check itself.

## ⚙️ How it works

**Interface version 2.** The adapter implements version 2 of [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), in which every operation that calls the tool is a coroutine that the caller awaits, with no thread ([D59](../../../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)). The operations of the adapter (`check_access` to `file_issue`, `comment` and `comments`) are coroutines. They await the client's `graphql`, `rest` and `rest_list` methods, which await `_send_async`, and the helper `_graphql`. `describe` and `board_url` stay synchronous, and so does the parsing of an answer, such as the client's `document`, `names` and the status mapping, which send nothing.

```mermaid
flowchart LR
    engine[Harness engine] --> adapter[GitHubProjectAdapter]
    adapter -- awaits --> client[GitHubApiClient]
    client --> documents[(query/*.graphql)]
    client --> store[CredentialStore]
    store --> keyring[(OS keyring or HSCAFFOLD_GITHUB_TOKEN)]
    client --> graphql[GitHub GraphQL API]
    client --> rest[GitHub REST API]
```

1. **The adapter is built without a request.** [`github.py`](github.py) (`GitHubProjectAdapter`) reads the
   `project-management` configuration and the column mapping. Its constructor sends nothing.
2. **The client is built at first use.** `_api` in [`github.py`](github.py) builds a [`GitHubApiClient`](client/client.py)
   from `project-management.site`: `api.github.com` for `github.com`, or `/api/graphql` and `/api/v3` of the host of a
   GitHub Enterprise server.
3. **The documents are read by name.** `GitHubApiClient.document` reads one `.graphql` file per operation from
   [`query/`](client/query/), so that a GraphQL document is never written in Python.
4. **The token is read once.** [`GitHubApiClient`](client/client.py) reads the `github` credential through
   `CredentialStore` at the first request: the environment variable `HSCAFFOLD_GITHUB_TOKEN` first, then the keyring.
   A missing token is refused by name, before any request is sent.
5. **Each operation is one or more requests.** `graphql` and `rest` send the request, retry a rate limit up to
   `RETRIES_MAX` times with a wait of at most `RETRY_WAIT_S_MAX` seconds, and turn an HTTP or GraphQL failure into one of the
   project-management errors (`SEProjectToolUnauthorizedError`, `SEProjectToolRateLimitedError`,
   `SEProjectToolUnreachableError`, `SEProjectToolRefusedError`). Every answer is read into the model it is given:
   `graphql(operation, answer, variables)` sends the document named by the model's `DOCUMENT`, `rest(operation, method,
   path, answer, body)` reads one resource, and `rest_list(operation, path, answer)` reads a list of them. An answer the
   model refuses is `SEProjectToolRefusedError`, so no caller reads a raw dictionary.
6. **The project is found or created once.** `ensure_project` and `board_url` read the project titled with
   `project-management.project` (else the repository's name), and cache its ID and its Status field in the adapter.
7. **A move sends few requests.** `move_item` sends `Projects` once, to find the project, then `Issue` to read the
   item and `SetStatus` to set the column: three requests when the issue is on the project already. An issue that is not
   on the project yet also sends `AddProjectItem` (four requests), and a project that is missing also sends `Repository`
   and `CreateProject` the first time.
8. **A link is a sub-issue, else a task list.** `_link_parent` sends `AddSubIssue` when GitHub accepts it. When GitHub
   refuses, the parent gets a task line instead (`- [ ] #<number> <roadmap ID>`), and the link is reported as not exact
   (an `ItemLink` with `tool_link` `task-list`, not a degradation).
9. **A prerequisite is a mention.** `_link_blocked` writes `Blocked by #<number> <roadmap ID>` in the body of the
   blocked item, once.

### Idempotency

Every write is repeatable, so a second run changes nothing that is already there.

- **The title prefix.** `create_item` titles an item `<roadmap ID> <title>`, and only once: a title that already starts
  with its roadmap ID is not prefixed again. `_first_word` reads the ID back from the first word of a title, without its
  trailing colon.
- **The kind marker.** Each created item carries `<!-- hscaffold-kind: <kind> -->` in its body. `_kind_of` reads it back,
  and an item with no marker is read as a ticket.
- **The fingerprint marker.** `file_issue` writes `<!-- hscaffold-fingerprint: <fingerprint> -->` and searches the
  repository for it first, so that a known fingerprint returns the existing issue, and no second one is filed.
- **The task line and the blocked line** are written once: a second call finds its line and adds nothing.

### Limits and degradations

- A **move** sends three requests when the issue is on the project already, four when it must be added to it, and more
  only when the project itself is missing (see step 7).
- A **rate limit** is retried, then reported as `SEProjectToolRateLimitedError` once the retries are spent.
- A **column the Status field lacks** is an error naming the state and the column, so the person adds it before a move
  (`check_columns` lists every missing column in board order). The card is not moved.
- A **claimed card** that another account tries to take is refused with `SEProjectToolClaimedError`.
- An adapter with **no mapping** refuses a move, rather than guessing a column.
- **Sub-issues off**: a parent link becomes a task list line, and the returned link says so with `exact` set to `False`.

### The operations

`GitHubProjectAdapter` (ID `github-projects`) implements the 21 operations of
[`ProjectToolAdapter`](../tool.py). Its capabilities are `assignees`, `labels`, `milestones`, `parent-links` and
`transitions`. It works on one repository, read from `project-management.site` as `https://<host>/<owner>/<repository>`,
and on one Projects (v2) board of that repository's owner. A site that is not a repository address raises
`SEProjectToolRefusedError` before any request. "Document" below is a file of [`client/query/`](client/query/), sent as
`POST` to the GraphQL address with its name as `operationName`.

| Operation | What it does | Real call | Returns | Raises or refuses |
| --- | --- | --- | --- | --- |
| `describe` | Names the adapter and its five capabilities, from the base class | none | `ToolDescription` | nothing |
| `check_access` | Reads the account behind the token and compares its scopes | document `Viewer`; the scopes come from the `X-OAuth-Scopes` header of the answer | `AccessCheck` with `needed` `project` and `repo` | A `Degradation` when GitHub gives no scopes header; `SEProjectToolUnauthorizedError` when the token is refused |
| `ensure_project` | Finds the board titled `project-management.project` (else the repository name), or creates it | `Projects` (paged, owner and title), else `Repository` then `CreateProject` | `ProjectBoard`. The board and its `Status` field options are cached | `SEProjectToolRefusedError` |
| `columns` | Lists the options of the `Status` field | as `ensure_project` | `List[str]` in the order of the field | as above |
| `check_columns` | Names the ticket states whose mapped column the field lacks | as `ensure_project` | `List[TicketState]` | as above |
| `create_item` | Creates an issue and puts it on the board, once per roadmap ID | `ensure_project`; `ProjectItems` to look for the ID on the board; `RepositoryIssues` (paged) to look for an issue already titled with it; then `Repository`, `CreateLabel` for each missing label, a REST `GET /repos/<o>/<r>/milestones` (and `POST` when the milestone is missing), `CreateIssue`, `AddProjectItem` | `BoardItem`. The title takes the prefix `<roadmap ID> `, and the body ends with the marker `<!-- hscaffold-kind: <kind> -->`. An issue found by ID is added to the board and returned as it is | `SEProjectToolRefusedError` |
| `update_item` | Rewrites title, body and labels | `Issue`, `CreateLabel` for new labels, `UpdateIssue` | `BoardItem`. Existing labels are kept, the new ones added | `SEProjectToolRefusedError` when the id matches no issue |
| `read_item` | Reads one issue with its board column | `Issue` | `BoardItem` | as above |
| `list_items` | Lists the board's issues | `ProjectItems`, paged by cursor | `List[BoardItem]`, each with its column mapped to a ticket state | nothing special |
| `link` | Links two items | `parent`: `Issue` then `AddSubIssue`. `blocked-by`: `Issue` then `UpdateIssue` | `ItemLink`. A parent is `sub-issue` and exact. When GitHub refuses the sub-issue, the parent body gets the line `- [ ] #<n> <roadmap ID>` and the link is `task-list`, not exact. A prerequisite is the line `Blocked by #<n> <roadmap ID>`, `blocked-by-mention`, not exact. A line already present is not added again | `SEProjectToolRefusedError` for an unknown id |
| `move_item` | Sets the `Status` of an issue | `ensure_project`, `Issue`, `AddProjectItem` when the issue is not on the board, then `SetStatus` | `BoardItem` in the new column | `SEProjectToolColumnError` when no mapping is set, or when the mapped column is not an option of the field |
| `close_item` | Closes an issue | `Issue`, then `CloseIssue` | `BoardItem`. An issue already closed is returned with no write | `SEProjectToolRefusedError` |
| `ensure_milestone` | Creates a milestone when missing | REST `GET /repos/<o>/<r>/milestones?state=all&per_page=100&page=N`, then `POST /repos/<o>/<r>/milestones` | `None` | nothing special |
| `close_milestone` | Closes an open milestone by title | the same `GET`, then `PATCH /repos/<o>/<r>/milestones/<number>` with `state` `closed` | `None`. No such open milestone changes nothing | nothing special |
| `ensure_labels` | Creates the missing labels, colour `ededed`, matched without case | `Repository` (with its labels, paged), `CreateLabel` | `None` | nothing special |
| `assign` | Takes an issue for an account | `Issue`, then `AddAssignees` | `BoardItem`. The same account again changes nothing | `SEProjectToolClaimedError` naming the holder when another account holds it |
| `unassign` | Removes every assignee | `Issue`, then `RemoveAssignees` | `None` | nothing special |
| `find_account` | Looks a login up | `User` | `ToolAccount`, or `None` when GitHub finds none or refuses | never |
| `remove_label` | Removes one label | `Issue`, then `RemoveLabels` | `None`. A label the issue does not hold changes nothing | nothing special |
| `file_issue` | Files an issue once per fingerprint | `RepositoryIssues` (paged) to look for `<!-- hscaffold-fingerprint: <fingerprint> -->` in a body, then `CreateLabel` and `CreateIssue` | `FiledIssue`, the existing issue when the fingerprint is known | `SEProjectToolRefusedError` |
| `board_url` | Gives the board's address | as `ensure_project` | `str` or `None` | as `ensure_project` |

The adapter never returns a `Degradation` but for `check_access`: what GitHub lacks is carried by a non-exact link.

### The assignee

`GitHubAssignee`, in [`assignee/`](assignee/), reads the holder of an issue from its first assignee, the display name
else the login. It extends the `ItemAssignee` base of [`pm/`](../README.md) with GitHub's reading of an issue. `assign` takes a free issue,
keeps one the same account holds, and raises `SEProjectToolClaimedError` naming the other holder when another account
holds it. `update_item`, `move_item`, `close_item` and `link` never send the assignees, so a claim is kept.

### Credentials, limits, paging and retries

| Topic | What the code does |
| --- | --- |
| Credential | `Authorization: bearer <token>`, from `HSCAFFOLD_GITHUB_TOKEN`, then the keyring, read at the first request. The scopes needed are `project` for the board and `repo` for the issues |
| Addresses | For the hosts `github.com` and `www.github.com`: `https://api.github.com/graphql` and `https://api.github.com`. For any other host: `<scheme>://<host>/api/graphql` and `/api/v3` (GitHub Enterprise Server) |
| Timeout | 30 seconds a request |
| Paging | GraphQL connections are followed with `after` cursor and `pageInfo.hasNextPage`. Milestones are read 100 a page until a short page |
| Retries | A `403` or `429` with `Retry-After` or `x-ratelimit-remaining: 0`, or a GraphQL error of type `RATE_LIMITED`, is retried at most 3 times, waiting `Retry-After` when sent, else not at all, never more than 60 seconds. Then `SEProjectToolRateLimitedError` |
| Errors | `401` and `403` are `SEProjectToolUnauthorizedError`. `5xx` is `SEProjectToolUnreachableError`, as is a network failure. Any other status, a GraphQL error, an answer with no `data`, and a `data` object its answer model refuses are `SEProjectToolRefusedError`, and a GraphQL error `INSUFFICIENT_SCOPES` is `SEProjectToolUnauthorizedError` |

`GitHubApiClient` has `document` (reads one `.graphql` file by name, and refuses a name that is not alphanumeric or has
no file), `names` (lists the documents), `graphql`, `rest` and `rest_list`, the last three returning answer models.

## 🕸️ Code graph

![graphify graph of the GitHub Projects adapter](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its labelled nodes include
`GitHubProjectAdapter` and `GitHubApiClient`.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/pm/github
```

## 📁 Structure

```text
src/hscaffold/extension/adapter/pm/github/
├── README.md            # This page
├── __init__.py          # The package
├── github.py            # GitHubProjectAdapter: the operations of the interface
├── assignee/
│   └── assignee.py      # GitHubAssignee: reads the holder of an issue, the first assignee of the issue
└── client/
    ├── __init__.py
    ├── client.py        # GitHubApiClient: the documents by name, GraphQL and REST calls, failures
    └── query/
        ├── __init__.py
        ├── add-assignees.graphql  # AddAssignees: assigns accounts to an issue
        ├── add-project-item.graphql  # AddProjectItem: puts an issue on the board
        ├── add-sub-issue.graphql  # AddSubIssue: makes an issue a sub-issue of another
        ├── close-issue.graphql  # CloseIssue: closes an issue
        ├── create-issue.graphql  # CreateIssue: creates an issue with its labels and milestone
        ├── create-label.graphql  # CreateLabel: creates a label in the repository
        ├── create-project.graphql  # CreateProject: creates the Projects (v2) board
        ├── issue.graphql  # Issue: reads one issue, its assignees, labels, parent and board column
        ├── project-items.graphql  # ProjectItems: the items of the board, paged
        ├── projects.graphql  # Projects: finds the board by its title
        ├── remove-assignees.graphql  # RemoveAssignees: removes the assignees of an issue
        ├── remove-labels.graphql  # RemoveLabels: removes labels from an issue
        ├── repository.graphql  # Repository: the repository and owner ids, and its labels
        ├── repository-issues.graphql  # RepositoryIssues: the issues of the repository, paged
        ├── set-status.graphql  # SetStatus: sets the Status field of a board item
        ├── update-issue.graphql  # UpdateIssue: rewrites title, body and labels of an issue
        ├── user.graphql  # User: finds an account by its login
        └── viewer.graphql  # Viewer: the account behind the token
```

## 🚀 Usage

The engine uses the adapter through the registry, after the person has set the token and the project in `harness.yaml`:

```bash
hscaffold credentials set github
```

The engine builds the adapter from the `project-management` configuration, through the `github-projects` entry of the
`hscaffold.pm_tools` group in [`pyproject.toml`](../../../../../../pyproject.toml). Its constructor takes the
configuration and the column mapping, and sends nothing: the first call of an operation makes the requests.

`move_item` takes the GraphQL node ID of the issue, the `tool_id` of a board item, and the adapter sends nothing before
its first call.

## 🔧 Configuration

| Key | Holds |
| --- | --- |
| `project-management.site` | The repository's address, `https://github.com/<owner>/<repository>`. A path that is not a repository is refused by name |
| `project-management.project` | The title of the project. When it is missing, the name of the repository is used |

The columns of the Status field, one per ticket state, come from a `ColumnMapping` that the caller passes to the adapter: the `project-management.columns` key of `harness.yaml` is not in the configuration model yet and comes with P6 ([REQ-T04-05](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md)).

The token is not in the configuration. It is read from the keyring under `github`, or from `HSCAFFOLD_GITHUB_TOKEN`, and
never written to a file or a log. The least-privilege scopes of each feature are in
[the GitHub Projects adapter page](../../../../../../docs/technical/adapters/github-projects.md).

## ✅ Testing

The adapter is tested against a recorded GitHub API, in [`tests/contract/pm/github/`](../../../../../../tests/contract/pm/github/),
with no network call:

```bash
uv run pytest tests/contract/pm/github -n 2
```

## 📖 Related documentation

- [GitHub Projects adapter: least-privilege scopes](../../../../../../docs/technical/adapters/github-projects.md)
- [I-T04-01, the project-management adapter interface](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
- [REQ-T04-02, GitHub Projects](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-02-github-projects.md)
- [REQ-T04-07, assignees of the board items](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
- [REQ-T08-05, least-privilege tokens documented per adapter](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)
- [UC-F6-01, create the board from the roadmap](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)
- [UC-F6-02, move a card as its ticket progresses](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md)
- [D6, the project-management tools of the first release](../../../../../../docs/specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md)
- [`tests/contract/`, the contract suite](../../../../../../tests/contract/README.md)

<p align="center"><sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
