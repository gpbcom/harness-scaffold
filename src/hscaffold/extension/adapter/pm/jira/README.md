<p align="center">
  <h1 align="center">🧭 <code>jira/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  The **Jira adapter** of Harness-Scaffold: it mirrors the roadmap's tickets on a **Jira Cloud** project, as issues,
  their statuses, their assignees and their links, through the **REST API v3**, with **least-privilege permissions**
  and a **credential that is never logged**.
</p>

> [!NOTE]
> **Status:** the Jira adapter is built, with its tests, by ticket `T4.10`, on the interface of the
> [project-management adapters](../README.md). It runs against a recorded Jira Cloud stand-in, so no test reaches a live
> site.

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

The Jira adapter lets a team keep its roadmap board in Jira. The engine drives it through the operations of
`ProjectToolAdapter`, so the commands call the same methods for Jira as for GitHub Projects or Linear. The adapter is
registered as `jira` in the `hscaffold.pm_tools` group, and a team selects it with `project-management.tool` in
`harness.yaml`.

This folder holds `JiraAdapter` and its collaborators:

| Collaborator | File | Does |
| --- | --- | --- |
| `JiraAdapter` | [`jira.py`](jira.py) | The 21 operations of the interface, the permissions of each, and the error mapping of the operations |
| `JiraClient` | [`client/client.py`](client/client.py) | The HTTP calls, with Basic authentication and the retries of a rate limit |
| `JiraReader` | [`reader/reader.py`](reader/reader.py) | Reads an issue's JSON into a board item, and chooses the next transition of a move, with no network call. `JiraAdapter` builds the JSON of a create or an update itself |

The adapter sits in the adapter layer of the [repository layout](../../../../../../docs/specs/03-technical/repository-layout.md).
It imports the engine's interfaces and models, and never another adapter. Its models are in [`model/pm/`](../../../../model/extension/adapter/pm/README.md).

It delivers:

| Delivers | Specification |
| --- | --- |
| The Jira adapter, on the REST API of Jira Cloud | [REQ-T04-03](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-03-jira.md) |
| One interface for every project-management tool | [REQ-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md) |
| The adapter interface | [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md) |
| The assignees of the board items | [REQ-T04-07](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md) |
| The credential is never in a configuration file or a log | [REQ-T08-03](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) |
| The least-privilege permissions, documented per adapter | [REQ-T08-05](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md) |
| The columns of the ticket states map to each tool's states | [BR-F6-06](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md) |
| The board is created from the roadmap | [UC-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) |
| A card moves as its ticket progresses | [UC-F6-02](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md) |
| The board item | [E-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md) |

It applies [D6](../../../../../../docs/specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md), which
names Jira as one of the project-management tools of the first release. The platforms it runs on are in
[Platforms](../../../../../../docs/specs/05-non-functional/platforms.md).

## 💼 Business logic

- **A Jira board mirrors the roadmap, and never owns it.** Each roadmap ID is one issue at most: the adapter finds an
  issue that already carries the ID before it creates one, so a second run gives the same issue (`create_item`).
- **A team's own statuses stay its own.** A ticket state is moved to the status its column names in the column
  mapping, and the adapter walks the workflow to reach it. A move Jira does not allow is refused, and says what the
  workflow allows instead of guessing ([BR-F6-06](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)).
- **A phase without a level above the epic is kept as a version.** When the project has no issue type above an epic, the
  phase becomes a Jira version, and the adapter says so with a degradation. The label named after the roadmap ID is carried by the epics and tickets that the engine creates with it.
- **A parent that Jira refuses is kept as a link.** The parent of an issue is set as a parent when Jira allows it. When it
  refuses, the two issues are linked as related, and the link is marked inexact, so that no one believes a parent exists.
- **"Blocked by" is a Blocks link.** A ticket's prerequisite is linked with Jira's `Blocks` link type, from the issue
  that blocks, so the board shows the blocking issue on the blocked one.
- **A claim is never taken from someone else.** An issue held by another account is refused by name, and an unassign
  frees it. A claim by the account that already holds the issue is the same item, not a second claim
  ([REQ-T04-07](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)).
- **Filing an issue twice gives one issue.** Each filed issue carries a fingerprint label, so a second filing of the same
  fingerprint finds the first issue and files nothing.
- **The token needs only the permissions of what is asked.** Each operation names the Jira permissions it needs, and
  `check_access` tells the person which ones the token lacks (REQ-T08-05, see below).
- **The token is never shown.** The email and the token are never returned, logged or quoted in an error, and the
  adapter never reads or keeps an account's email address (REQ-T08-03).
- **The project is never created.** `ensure_project` reads the project and refuses when it does not exist. The adapter
  does not make a Jira project for the team.

### The permissions of each operation (REQ-T08-05)

`JiraAdapter.PERMISSIONS` lists, for each operation, the Jira permissions that the call needs. `check_access` asks Jira
for the permissions of `JiraAdapter.NEEDED` in the project, then reports the ones granted and the ones needed.

| Permission | Operations that need it |
| --- | --- |
| `BROWSE_PROJECTS` | Reading: `check_access`, `ensure_project`, `columns`, `check_columns`, `read_item`, `list_items`, `find_account`, `board_url`; and beside another permission, `create_item`, `file_issue`, `update_item`, `move_item`, `close_item`, `assign`, `ensure_milestone` and `close_milestone` |
| `CREATE_ISSUES` | `create_item`, `file_issue` |
| `RESOLVE_ISSUES` | `create_item`, which sets the fix version (Jira's "Resolve issues" permission covers it) |
| `USER_PICKER` | `find_account`: `/user/search` answers an empty list without the global "Browse users and groups" permission |
| `EDIT_ISSUES` | `update_item`, `ensure_labels`, `remove_label`, and `link` |
| `LINK_ISSUES` | `link` |
| `TRANSITION_ISSUES` | `move_item`, `close_item` |
| `ASSIGN_ISSUES` | `assign`, `unassign` |
| `ADMINISTER_PROJECTS` | `ensure_milestone`, `close_milestone`, and `create_item`, which creates the version first |

The nine permissions together are `NEEDED`. `check_access` returns the account, the permissions granted and the
permissions needed, so a missing permission is named before a run starts, and the adapter never asks for more than an
operation uses.

## ⚙️ How it works

**Interface version 2.** The adapter implements version 2 of [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), in which every operation that calls the tool is a coroutine that the caller awaits, with no thread ([D59](../../../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)). The operations of the adapter are coroutines, and they await the client's `request` method, which awaits `_send_async`, and the reader's calls. `describe` and `board_url` stay synchronous, and so does the parsing of an answer and the error mapping, which send nothing.

```mermaid
flowchart LR
    Command[Engine command] --> Adapter[JiraAdapter]
    Adapter --> Store[CredentialStore]
    Adapter -- awaits --> Client[JiraClient]
    Adapter -- awaits --> Reader[JiraReader]
    Client --> Jira[(Jira Cloud REST API v3)]
    Adapter --> Error[SEProjectToolError family]
```

The steps, in the order they run:

1. **Register.** The adapter is declared in the `hscaffold.pm_tools` group of the package, under the name `jira`, so the
   registry finds it without a list of tools in the engine ([`jira.py`](jira.py)).
2. **Build without a call.** [`JiraAdapter.__init__`](jira.py) stores the configuration, the column mapping and the
   credential store. It reads no credential and makes no call, so `describe` works with no project and no network.
3. **Connect at the first call that needs Jira.** [`JiraAdapter._connect`](jira.py) reads the `jira` credential from the
   store. It is `<email>:<api-token>`. The email and the token are split at the first colon, and a value without a colon,
   an email or a token is refused with the command that fixes it. The client and the issue reader are then built once.
4. **Call Jira.** [`JiraClient.request`](client/client.py) sends each call to `<site>/rest/api/3` with an
   `Authorization: Basic` header made of the base64 of the email and the token. Every call times out after 30 seconds.
5. **Retry a rate limit.** A `429` answer is retried at most three times. The wait is the `Retry-After` header of Jira,
   at most 30 seconds, or one second when Jira gives none. A limit that lasts through every retry is refused as
   `SEProjectToolRateLimitedError`.
6. **Map the errors.** A `401` or a `403` becomes `SEProjectToolUnauthorizedError`, naming the credential and the command
   that sets it. Any other status of 400 or more becomes `SEProjectToolRefusedError`, with Jira's own messages. A failure
   to reach the site becomes `SEProjectToolUnreachableError`, and an answer that is not JSON is refused.
7. **Read the answers.** [`JiraReader`](reader/reader.py) turns an issue into a `BoardItem`. The roadmap ID is the
   `T`, `E` or `P` ID at the start of the summary, and an issue without one is not a roadmap item. The kind comes from
   the hierarchy level of the issue type: a level of two or more is a phase, level one an epic, and level zero a ticket.
   The parent is read from the parent's summary, and the blockers from the `Blocks` links.
8. **Search page by page.** [`JiraAdapter._search`](jira.py) asks `/search/jql` for 100 issues at a time and follows the
   `nextPageToken` until Jira says it is the last page.
9. **Move through the workflow.** [`JiraAdapter._walk_to`](jira.py) maps the state to its status with the column
   mapping. It reads the transitions the issue offers, and `JiraReader.next_transition` takes the
   transition to the target status when one exists. Otherwise it takes the transition to the nearest intermediate
   status that it has not visited yet. It repeats this at most once per ticket state. When no transition leads on, the
   error names the current status, the target status and the transitions the workflow allows.
10. **Link.** A parent is set with the parent field. When Jira refuses it, the adapter posts a `Relates` link and returns
    an inexact link. A `BLOCKED_BY` link posts a `Blocks` link, with the blocker as the inward issue.
11. **File once.** [`JiraAdapter.file_issue`](jira.py) searches for the fingerprint label, `hscaffold-fingerprint-<fingerprint>`,
    and returns the issue that carries it when there is one. A new issue is created as a bug, or as a ticket when the
    project has no bug type.

### The assignee

`JiraAssignee`, in [`assignee/`](assignee/), reads the holder of an issue from its `assignee` field and extends the
`ItemAssignee` base of [`pm/`](../README.md). `assign` takes a free issue, keeps one the same account holds, and raises
`SEProjectToolClaimedError` naming the other holder. `update_item` never sends the assignee, and `move_item` and
`close_item` keep it, so a person's claim survives every harness write.

### The transition error

A move that the workflow cannot make is refused, and the error gives the three facts a person needs:

```text
No transition leads from In review to Done, and the workflow allows Reopen, Move to backlog.
```

The person then moves the issue by hand in Jira, or changes the workflow. A status that
the project does not have raises `SEProjectToolColumnError` instead, with the state, its column and the fix named.

### The degradation of a phase

A phase in a project with no issue type above the epic cannot be an issue of its own. The adapter then makes the version
named after the phase (`ensure_milestone`), and returns a `Degradation` for the creation. The degradation names the
reason, and its instead is to create the version and the label named after the roadmap ID. The adapter creates
the version only: the label is carried by the epics and tickets that the engine creates with it.

### The operations

`JiraAdapter` (ID `jira`) implements the 21 operations of [`ProjectToolAdapter`](../tool.py). Its capabilities are
`assignees`, `blocked-by-links`, `labels`, `milestones`, `parent-links` and `transitions`. It needs
`project-management.site` (the Jira Cloud address) and `project-management.project` (the project key); without them
every operation but `describe` and `board_url` raises `SEProjectToolRefusedError`, and `board_url` gives `None`. Every
path is under `<site>/rest/api/3` (written `/...` below), and "the project" is the key. A Jira *version* is the
adapter's milestone.

| Operation | What it does | Real call | Returns | Raises or refuses |
| --- | --- | --- | --- | --- |
| `describe` | Names the adapter and its capabilities | none | `ToolDescription` | nothing |
| `check_access` | Reads the account and checks nine permissions | `GET /myself`, `GET /mypermissions?projectKey=<key>&permissions=...` | `AccessCheck`: the granted permissions, sorted, against `ADMINISTER_PROJECTS`, `ASSIGN_ISSUES`, `BROWSE_PROJECTS`, `CREATE_ISSUES`, `EDIT_ISSUES`, `LINK_ISSUES`, `RESOLVE_ISSUES`, `TRANSITION_ISSUES`, `USER_PICKER` | `SEProjectToolUnauthorizedError` |
| `ensure_project` | Reads the project; it never creates one | `GET /project/<key>` | `ProjectBoard` (id, name, `<site>/browse/<key>`) | `SEProjectToolRefusedError` when the project is missing |
| `columns` | Lists the statuses of every issue type | `GET /project/<key>/statuses` | `List[str]`, without duplicates | as above |
| `check_columns` | Names the ticket states whose column is not a status (compared without case) | as `columns` | `List[TicketState]` | as above |
| `create_item` | Creates an issue once per roadmap ID | `GET /search/jql` for the project (paged), `GET /project/<key>`, `ensure_milestone` when a milestone is named, then `POST /issue` and `GET /issue/<key>`. The summary is `<roadmap ID> <title>`, the body an Atlassian document, the milestone a `fixVersions` entry | `BoardItem`, the existing one when the ID is listed. Types: a phase takes the lowest issue type of level 2 or more, an epic the type `Epic` (else any level-1 type), a ticket the type `Task` (else any level-0 type); sub-task types are skipped | A `Degradation` for a phase when no type is above the epic: the version named after the phase is created instead. `SEProjectToolRefusedError` when no type fits |
| `update_item` | Rewrites summary, description and labels | `GET /issue/<key>`, `PUT /issue/<key>`, `GET /issue/<key>` | `BoardItem`. The labels given come first, then the labels the issue already held | `SEProjectToolRefusedError` when the summary holds no roadmap ID |
| `read_item` | Reads one issue | `GET /issue/<key>?fields=summary,status,labels,assignee,fixVersions,parent,issuetype,issuelinks` | `BoardItem`: the column is the ticket state of the status name, `closed` is a status category `done`, the blockers are read from the `Blocks` links | as above |
| `list_items` | Lists the project's issues | `GET /search/jql?jql=project = "<key>" ORDER BY key ASC`, 100 a page, following `nextPageToken` until `isLast` | `List[BoardItem]`. An issue whose summary has no `P<n>`, `E<n>.<n>` or `T<n>.<nn>` ID is left out | `SEProjectToolRefusedError` |
| `link` | Links two issues | `parent`: `PUT /issue/<from>` with `fields.parent`. `blocked-by`: `POST /issueLink` with the type `Blocks`, the blocker as `inwardIssue` | `ItemLink`. A parent is exact. When Jira refuses the parent field, a `Relates` link is posted and the link is `relates to`, not exact. A prerequisite is `is blocked by`, exact | `SEProjectToolUnauthorizedError` when `EDIT_ISSUES` or `LINK_ISSUES` is missing |
| `move_item` | Walks the issue to the status mapped to a state | `GET /project/<key>/statuses`, `GET /issue/<key>`, then at most six times `GET /issue/<key>/transitions` and `POST /issue/<key>/transitions`, then `GET /issue/<key>` | `BoardItem`. A transition to the target status is taken when offered. Otherwise the nearest intermediate status not yet visited is taken | `SEProjectToolColumnError` with no mapping or when the status does not exist. `SEProjectToolTransitionError` naming the current status, the target and the transitions the workflow allows, or when the target is not reached after six |
| `close_item` | The same walk, towards the `done` state | as `move_item` | `BoardItem` | as above |
| `ensure_milestone` | Creates the version when missing | `GET /project/<key>/versions`, then `GET /project/<key>` and `POST /version` | `None` | nothing special |
| `close_milestone` | Releases a version | `GET /project/<key>/versions`, then `PUT /version/<id>` with `released` true | `None` | `SEProjectToolRefusedError` when no version has the name |
| `ensure_labels` | Does nothing: Jira creates a label with its first issue | none | `None` | never |
| `assign` | Takes an issue for an account | `GET /issue/<key>`, `PUT /issue/<key>/assignee` with `accountId`, `GET /issue/<key>` | `BoardItem`. The same account again changes nothing | `SEProjectToolClaimedError` naming the holder when another account holds it |
| `unassign` | Clears the assignee | `PUT /issue/<key>/assignee` with `accountId` null | `None` | nothing special |
| `find_account` | Looks an account up | `GET /user/search?query=<handle>` | `ToolAccount` of the first user of type `atlassian`, else `None` | nothing special |
| `remove_label` | Removes a label | `PUT /issue/<key>` with `update.labels` remove | `None` | nothing special |
| `file_issue` | Files an issue once per fingerprint | `GET /search/jql` for `labels = "hscaffold-fingerprint-<fingerprint>"`, then `GET /project/<key>`, `POST /issue` with that label added | `FiledIssue`, the existing issue when the label is found. The type is `Bug`, else a ticket type | `SEProjectToolRefusedError` when no type fits |
| `board_url` | Gives `<site>/browse/<key>`, with no call | none | `str`, or `None` when site or project is unset | never |

Each operation names the permissions it needs, in `PERMISSIONS`. A `403` is reported as
`SEProjectToolUnauthorizedError` naming them, for example "which needs the permissions EDIT_ISSUES, LINK_ISSUES". The
reader's other public methods are `url`, `summary`, `roadmap_id`, `issue_type`, `bug_type`, `account`, `state_of`,
`to_item`, `transitions`, `waypoints` and `next_transition`. The Atlassian document of a description and the JSON body of a
create are built by the private `_document` and `_create_body` of `JiraAdapter`, which the create and the update call.

### Credentials, limits, paging and retries

| Topic | What the code does |
| --- | --- |
| Credential | One secret of the form `<email>:<api-token>`, from `HSCAFFOLD_JIRA_TOKEN`, then the keyring, split at the first colon. A missing secret, a missing colon, or an empty half raises `SEProjectToolUnauthorizedError` with the command that sets it. It is sent as `Authorization: Basic base64(email:token)` |
| Timeout | 30 seconds a request |
| Paging | Search: 100 issues a page with `nextPageToken`. The other reads are single answers |
| Retries | A `429` is retried at most 3 times, waiting `Retry-After`, else 1 second, never more than 30 seconds. Then `SEProjectToolRateLimitedError` |
| Errors | `401` and `403` are `SEProjectToolUnauthorizedError`. Any other status of 300 or more is `SEProjectToolRefusedError` with Jira's `errorMessages` and `errors`, a `5xx` included. An unreachable site is `SEProjectToolUnreachableError`, and a body that is not JSON is refused |

## 🕸️ Code graph

![graphify graph of the Jira adapter](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Its labelled nodes include `JiraAdapter`, `JiraReader` and
`JiraClient`.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/pm/jira
```

## 📁 Structure

```text
jira/
├── __init__.py      # The package of the Jira adapter
├── jira.py          # JiraAdapter: the 21 operations, their permissions and their errors
├── client/
│   ├── __init__.py
│   └── client.py    # JiraClient: the HTTP calls, Basic authentication and the rate-limit retries
├── assignee/
│   └── assignee.py  # JiraAssignee: reads the holder of an issue from its assignee field
└── reader/
    ├── __init__.py
    └── reader.py    # JiraReader: reads issues into items, builds the bodies, chooses the next transition
```

## 🚀 Usage

A team that keeps its board in Jira names the tool `jira` in `project-management.tool` of `harness.yaml`, and sets the
site and the project key in the same section (see the table below). The engine's commands then use the adapter through
the registry. No command names Jira.

## 🔧 Configuration

| Setting | Where | Meaning |
| --- | --- | --- |
| `project-management.tool` | `harness.yaml` | `jira`, the ID of the adapter |
| `project-management.site` | `harness.yaml` | The address of the Jira Cloud site |
| `project-management.project` | `harness.yaml` | The project key of the board |
| `jira` credential | the keyring, or `HSCAFFOLD_JIRA_TOKEN` | `<email>:<api-token>` of the account that acts |

The credential is stored with `hscaffold credentials set jira`, which asks for the value, or passed in the
`HSCAFFOLD_JIRA_TOKEN` environment variable. The value is the email of the account followed by a colon and the API token
of Jira, for instance `bot@example.com:<api-token>`. It is sent only as the Basic authentication header of a call to the
site. It is never written to a configuration file, never logged, and never quoted in an error (REQ-T08-03).

The account needs the permissions of the table above. An account that lacks one is named by `check_access`, and a call
that Jira refuses with a 403 raises an error that names the operation and the permissions it needs.

## ✅ Testing

The Jira tests run in [`tests/contract/pm/jira/`](../../../../../../tests/contract/pm/jira/), against a recorded Jira Cloud
stand-in. They make no call to a live site. Two recorded workflows are used: the **open** workflow, where every status
can be reached from the others, and the **linear** workflow, where a move walks through each status in turn.

```bash
uv run pytest tests/contract/pm/jira -n 2
```

The contract suite of the project-management adapters runs the same checks on this adapter as on every other
(`tests/contract/pm/`), and the tests of this folder cover what the contract cannot: the permissions, the credential, the
pagination, the rate-limit retries and the workflow walk.

## 📖 Related documentation

- [REQ-T04-03, the Jira adapter](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-03-jira.md)
- [I-T04-01, the project-management adapter interface](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
- [REQ-T04-01, one interface for every project-management tool](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md)
- [REQ-T04-07, assignees of the board items](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)
- [REQ-T08-03, no credential in a configuration file or a log](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [REQ-T08-05, least-privilege tokens documented per adapter](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)
- [BR-F6-06, columns map to each tool's own states](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)
- [UC-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md) and [UC-F6-02](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md): the board use cases.
- [E-F6-01, board item](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)
- [D6, the project-management tools of the first release](../../../../../../docs/specs/06-decisions/product/d6-project-management-tools-of-the-first-release.md)
- [Platforms](../../../../../../docs/specs/05-non-functional/platforms.md)
- [The project-management adapters](../README.md) and [the contract suite](../../../../../../tests/contract/README.md)

<p align="center"><sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
