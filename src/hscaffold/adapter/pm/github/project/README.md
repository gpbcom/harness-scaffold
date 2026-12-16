<p align="center">
  <h1 align="center">🐙 <code>github/project/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="GitHub GraphQL" src="https://img.shields.io/badge/API-GitHub%20GraphQL-181717?logo=github&logoColor=white">
  <img alt="Licence AGPL-3.0" src="https://img.shields.io/badge/licence-AGPL--3.0-663399">
</p>

<p align="center">
  <b>The GitHub Projects adapter</b> puts the roadmap on one <b>GitHub project</b>: an issue for each phase, epic and
  ticket, moved across the columns of its <b>Status</b> field as the ticket progresses, and read back from it. It keeps
  every call <b>idempotent</b>, so that a run that is repeated creates nothing twice.
</p>

> [!NOTE]
> **Status:** the adapter exists, built by ticket `T4.09` (REQ-T04-02). It implements every operation of the
> project-management interface, [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md).
> Its contract suite runs against a recorded GitHub API, in [`tests/contract/pm/github/project/`](../../../../../../tests/contract/pm/github/project/).
> The other boards, GitLab and Jira, come with their own adapters on the [roadmap](../../../../../../docs/specs/00-vision/roadmap/README.md).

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

`github/project/` is the adapter of GitHub Projects, the first board of the first release
([D6](../../../../../../docs/specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md)). It is
loaded by the registry under the `hscaffold.pm_tools` group as `github-projects`, and the harness reaches it only
through `ProjectToolAdapter` of [`project_tool.py`](../../project_tool.py). Its package sits in `adapter/pm/github/`,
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
- **A missing feature is reported, never hidden**: when GitHub refuses a sub-issue, the parent gets a task-list line
  and the link is reported as not exact, with a warning in the log. Only `check_access` returns a degradation, when GitHub gives no
  scopes for the token (a fine-grained token or an app), so they could not be read. A scope that is missing is named
  in the access check itself.

## ⚙️ How it works

```mermaid
flowchart LR
    engine[Harness engine] --> adapter[GitHubProjectAdapter]
    adapter --> client[GitHubApiClient]
    client --> library[QueryLibrary]
    library --> documents[(query/*.graphql)]
    client --> store[CredentialStore]
    store --> keyring[(OS keyring or HSCAFFOLD_GITHUB_TOKEN)]
    client --> graphql[GitHub GraphQL API]
    client --> rest[GitHub REST API]
```

1. **The adapter is built without a request.** [`project.py`](project.py) (`GitHubProjectAdapter`) reads the
   `project-management` configuration and the column mapping. Its constructor sends nothing.
2. **The client is built at first use.** `_api` in [`project.py`](project.py) builds a [`GitHubApiClient`](api/client.py)
   from `project-management.site`: `api.github.com` for `github.com`, or `/api/graphql` and `/api/v3` of the host of a
   GitHub Enterprise server.
3. **The documents are read by name.** [`QueryLibrary`](query/library.py) reads one `.graphql` file per operation from
   [`query/`](query/), so that a GraphQL document is never written in Python.
4. **The token is read once.** `_authorization` in [`client.py`](api/client.py) reads the `github` credential through
   `CredentialStore` at the first request: the environment variable `HSCAFFOLD_GITHUB_TOKEN` first, then the keyring.
   A missing token is refused by name, before any request is sent.
5. **Each operation is one or more requests.** `graphql` and `rest` send the request, retry a rate limit up to
   `RETRIES_MAX` times with a wait of at most `WAIT_S_MAX` seconds, and turn an HTTP or GraphQL failure into one of the
   project-management errors (`SEProjectToolUnauthorizedError`, `SEProjectToolRateLimitedError`,
   `SEProjectToolUnreachableError`, `SEProjectToolRefusedError`).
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

## 🕸️ Code graph

![graphify graph of github/project](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its most connected nodes are the ones in
[`.graphify/GRAPH_REPORT.md`](.graphify/GRAPH_REPORT.md), which lists its communities.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/adapter/pm/github/project
```

## 📁 Structure

```text
github/project/
├── README.md                  # This page
├── __init__.py                # The package
├── project.py                 # GitHubProjectAdapter: the operations of the interface
├── api/
│   ├── __init__.py
│   └── client.py              # GitHubApiClient: GraphQL and REST calls, retries, failures
└── query/
    ├── __init__.py
    ├── library.py             # QueryLibrary: reads the .graphql documents by name
    ├── *.graphql              # One document per operation (Projects, Issue, SetStatus, AddSubIssue...)
    └── ...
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
| `project-management.columns` | The columns of the Status field, one per ticket state (`ColumnMapping`) |

The token is not in the configuration. It is read from the keyring under `github`, or from `HSCAFFOLD_GITHUB_TOKEN`, and
never written to a file or a log. The least-privilege scopes of each feature are in
[the GitHub Projects adapter page](../../../../../../docs/technical/adapters/github-projects.md).

## ✅ Testing

The adapter is tested against a recorded GitHub API, in [`tests/contract/pm/github/project/`](../../../../../../tests/contract/pm/github/project/),
with no network call:

```bash
uv run pytest tests/contract/pm/github/project -n 2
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

<p align="center"><sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · AGPL-3.0</sub></p>
