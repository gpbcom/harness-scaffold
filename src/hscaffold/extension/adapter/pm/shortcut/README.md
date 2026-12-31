<p align="center">
  <h1 align="center">🩳 <code>pm/shortcut/</code></h1>
</p>

<p align="center">
  The **Shortcut project-management adapter**: it puts the roadmap on a **Shortcut workspace**, one story per ticket, one
  epic per roadmap epic and one objective per phase, and it moves each story through the workflow states of its team, with
  **a token of the person and no more rights than that person has**.
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

> [!NOTE]
> **Status:** built by ticket `T4.15`, with its tests (`tests/contract/pm/shortcut` and `tests/extension/adapter/pm/shortcut`). It is
> the adapter of `project-management.tool: shortcut` in `harness.yaml` ([REQ-T04-11](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md),
> Proposed). The choices marked **Proposed** are the ones the specifications do not settle yet.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [🔧 Configuration](#-configuration)
- [🔐 Permissions of the token](#-permissions-of-the-token)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

``ShortcutAdapter`` implements the interface of [`ProjectToolAdapter`](../tool.py) for a Shortcut workspace. The
commands of the engine call the operations of that interface, and the adapter answers each one with the Shortcut
equivalent: a story for a phase, an epic, a ticket or an issue, an objective for a phase, a label, a workflow state and a
story link.

Its entry point is ``shortcut``, in the group ``hscaffold.pm_tools`` of the [`pyproject.toml`](../../../../../../pyproject.toml),
and the [registry](../../../registry/README.md) finds it like every other adapter. It sits in the adapter layer, imports
the engine's models and imports no other adapter. It delivers [REQ-T04-11](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md)
(Proposed) and the interface of [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md).
The board of the roadmap is created from the roadmap by [UC-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md),
and a card moves as its ticket progresses by [UC-F6-02](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md).

The adapter is split in two packages, which keep the HTTP and the mapping apart:

- [`client/`](client/client.py): ``ShortcutRestClient``, which talks HTTP to the REST API v3 of Shortcut, with retries and the token.
- [`reader/`](reader/reader.py): ``ShortcutStoryReader``, which reads a story as a board item, with its labels, its links and its state.

## 💼 Business logic

- **A story is found by its roadmap ID.** Every phase, epic and ticket is one story, titled with its ID (`T4.15`, `E4.1`,
  `P4`), so a rerun finds the story it made before and never files a second one ([E-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)).
- **A roadmap epic is also a Shortcut epic**, which holds its tickets as stories. Today `create_item` of an epic creates its story, then finds the Shortcut epic whose name opens with the same roadmap ID, or creates it, and returns the story. `link` of a parent that is an epic sets `epic_id` on the story the same way. The epic is what a reader of the workspace
  sees grouped, so the tickets of one epic stay together ([UC-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)).
- **A prerequisite is a 'blocks' link, and any other parent is a 'relates to' link.** A ticket that waits for another cannot
  start before it is done, which the 'blocks' link shows on the workspace ([REQ-T04-11](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md), Proposed).
- **A column is a workflow state of the team.** A card moves to the state that the column mapping names for its
  column, and no other state. Each tool keeps its own states ([BR-F6-06](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)).
- **A phase is an objective**, or a label when the workspace has no objectives ([REQ-T04-11](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md), Proposed).
- **An assignee is an active member of the workspace**, found by a handle that matches the mention name, the email or the local
  part of the email of that member. A story held by another account is never taken over: ``assign`` refuses it
  ([REQ-T04-07](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md)).
- **A filed issue is kept once per fingerprint.** The same problem reported twice gives one story, not two.

## ⚙️ How it works

**Interface version 2.** The adapter implements version 2 of [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), in which every operation that calls the tool is a coroutine that the caller awaits, with no thread ([D59](../../../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)). The operations of the adapter are coroutines. They await the reader's calls and the client's `request` method, which awaits `_send_async`. `describe` and `board_url` stay synchronous, and so does the parsing of an answer and the error mapping, which send nothing.

```mermaid
flowchart LR
    Command[Engine command] --> Adapter[ShortcutAdapter]
    Adapter -- awaits --> Client[ShortcutRestClient]
    Adapter -- awaits --> Reader[ShortcutStoryReader]
    Client --> Token{Token in the store?}
    Token -- no --> Unauthorized[SEProjectToolUnauthorizedError]
    Token -- yes --> API[REST API v3 of Shortcut]
    API --> Status{HTTP status}
    Status -- 401 or 403 --> Unauthorized
    Status -- 429 --> Retry[Send again, then rate limited]
    Status -- other --> Answer[Parsed answer]
    Status -- refused --> Refused[SEProjectToolRefusedError]
    Answer --> Reader
    Reader --> Item[BoardItem or Degradation]
```

The steps, in the order they run:

1. **Build.** [`ShortcutAdapter`](shortcut.py) is built with the project-management configuration and the column mapping.
   [`ShortcutRestClient`](client/client.py) makes no call and reads no credential when it is built.
2. **Read the token.** At its first request, the client reads the ``shortcut`` credential from the store and keeps it in memory.
   A missing token stops the operation with ``SEProjectToolUnauthorizedError``, which names the command that stores it.
3. **Send.** Each request carries the token in the ``Shortcut-Token`` header. A refused token (HTTP 401 or 403)
   raises ``SEProjectToolUnauthorizedError``, and a rate-limited request (HTTP 429) is sent again a fixed number of times
   before ``SEProjectToolRateLimitedError`` is raised ([`client.py`](client/client.py)).
4. **Read the answer.** [`ShortcutStoryReader`](reader/reader.py) turns a story into a board item: its ID, its title, its
   labels, its state and its links.
5. **Degrade where Shortcut cannot answer.** An operation that cannot be done returns a ``Degradation`` with the reason and
   what the person does instead, rather than a half-written board ([`shortcut.py`](shortcut.py)).

### Degradations and errors

| Case | What happens | What the person does |
| --- | --- | --- |
| A missing state | The team and its workflow are read first, then ``SEProjectToolColumnError`` is raised and the move is not sent: the column maps to no state of the workflow | Map the state to a state of the team, or fix the column mapping |
| A forbidden move | Shortcut refuses the move the workflow does not allow: ``SEProjectToolTransitionError``, which names the current state and every state of the workflow. A refused token (HTTP 401 or 403) raises ``SEProjectToolUnauthorizedError`` | Move the story to an allowed state, or give the member of the token the right to edit stories |
| A refused call | Any other refused call raises ``SEProjectToolRefusedError``, which quotes Shortcut's message | Read the message and fix the request |
| A rate-limited call | Every attempt answers HTTP 429: ``SEProjectToolRateLimitedError`` | Wait, then run the command again |
| A missing token | ``SEProjectToolUnauthorizedError`` before any request is sent | Store the token with `hscaffold credentials set shortcut` |
| No objectives in the workspace | The phase becomes a label, with a ``Degradation`` that says so | Nothing, unless the phase should be an objective |

### The operations

`ShortcutAdapter` (ID `shortcut`) implements the 21 operations of [`ProjectToolAdapter`](../tool.py). Its capabilities
are `assignees`, `blocked-by-links`, `labels`, `parent-links` and `transitions`. The board is one Shortcut team (a
group), named by its name or mention name in `project-management.project`, and the states are those of the first
workflow the team uses. Every call is a REST call under `https://api.app.shortcut.com/api/v3` (written `/...` below).
The first operation that needs the team reads `GET /groups` (archived groups are skipped) and `GET /workflows`; a missing
team name, an unknown team or a team with no workflow raises `SEProjectToolRefusedError`. A story id that is not a
decimal number raises it too, before any call.

| Operation | What it does | Real call | Returns | Raises or refuses |
| --- | --- | --- | --- | --- |
| `describe` | Names the adapter and its capabilities | none | `ToolDescription` | nothing |
| `check_access` | Reads the member behind the token and the team | `GET /member`, `GET /groups`, `GET /workflows` | `AccessCheck`. `granted` is the constant `read`, `write`, equal to `needed`: no scope is read from the token | `SEProjectToolUnauthorizedError` |
| `ensure_project` | Reads the team; it creates none | as `check_access` | `ProjectBoard`: team id and name, `https://app.shortcut.com/<workspace slug>` | `SEProjectToolRefusedError` |
| `columns` | Lists the workflow states, by position | `GET /groups`, `GET /workflows` | `List[str]` | as above |
| `check_columns` | Names the ticket states whose column is not a workflow state (exact match) | as `columns` | `List[TicketState]` | as above |
| `create_item` | Creates a story once per roadmap ID | `POST /stories/search` (team's stories, not archived), `GET /members`, `GET /epics`, then `POST /stories` of type `feature`, in the backlog state when the workflow has one, else its first state. For an epic, `GET /epics` and `POST /epics` follow, with the milestone as an objective when found | `BoardItem`, the existing story when the ID is listed. The name takes the prefix `<roadmap ID> ` | `SEProjectToolRefusedError` |
| `update_item` | Rewrites name, description and labels | `GET /stories/<id>`, `PUT /stories/<id>`, then a read as `read_item`. Existing labels are kept and the new ones added | `BoardItem` | `SEProjectToolRefusedError` when the name has no roadmap ID |
| `read_item` | Reads one story | `GET /stories/<id>`, `POST /stories/search`, `GET /workflows`, `GET /members`, `GET /epics` | `BoardItem`: the column is the ticket state of the workflow state, `closed` is the story's `completed`, the parent the epic's roadmap ID, the blockers the `blocks` links | as above |
| `list_items` | Lists the team's stories | `POST /stories/search`, with the members, epics and workflow read to name them | `List[BoardItem]`. A story whose name has no `P<n>`, `E<n>.<n>` or `T<n>.<nn>` ID is left out | nothing special |
| `link` | Links two stories | `parent`, when the target is an `E` item: `GET /stories/<to>`, `GET /epics` (and `POST /epics` when missing), `PUT /stories/<from>` with `epic_id`. Otherwise `POST /story-links` with the verb `relates to`. `blocked-by`: `POST /story-links` with the verb `blocks`, the blocker as subject | `ItemLink`. An epic is exact. `relates to` is not exact. A blocking link is exact. A story linked to itself gives the link `none`, not exact, with no call | `SEProjectToolRefusedError` for a non-numeric id |
| `move_item` | Sets the workflow state | `GET /groups`, `GET /workflows`, `PUT /stories/<id>` with `workflow_state_id`, then a read | `BoardItem` | `SEProjectToolColumnError` with no mapping or when the column is no workflow state. `SEProjectToolTransitionError` naming the current state and every state of the workflow when Shortcut refuses the move |
| `close_item` | Moves to the `done` column, else to the first state of type `done` | `PUT /stories/<id>` | `BoardItem` | `SEProjectToolRefusedError` when the workflow has no done state |
| `ensure_milestone` | Creates an objective of that name when missing | `GET /objectives`, then `POST /objectives` | `None` | A `Degradation` when the workspace refuses objectives: the name is created as a label instead |
| `close_milestone` | Marks the objective done | `GET /objectives`, then `PUT /objectives/<id>` with `state` `done` | `None` | A `Degradation` when no objective has the name ("close the phase by hand") |
| `ensure_labels` | Creates the missing labels | `GET /labels`, then `POST /labels` for each missing name | `None` | nothing special |
| `assign` | Takes a story for a member | `GET /stories/<id>`, then `PUT /stories/<id>` with `owner_ids` | `BoardItem`. The same member again changes nothing | `SEProjectToolClaimedError` naming the holder when another member owns it |
| `unassign` | Empties the owners | `PUT /stories/<id>` with `owner_ids` empty | `None` | nothing special |
| `find_account` | Looks up an active member by mention name, e-mail or the part of the e-mail before `@`, without case | `GET /members` | `ToolAccount`, or `None`. Disabled and deactivated members are skipped | nothing special |
| `remove_label` | Removes a label | `GET /stories/<id>`, `PUT /stories/<id>` with the labels left | `None`. A label the story does not hold changes nothing | nothing special |
| `file_issue` | Files a story once per fingerprint | `POST /stories/search` with descriptions, looking for the line `hscaffold-fingerprint: <fingerprint>`, then `POST /stories` of type `bug` for a bug, else `chore`, with the line added to the description | `FiledIssue`, the existing story when the marker is found | `SEProjectToolRefusedError` |
| `board_url` | Gives the workspace address | as `ensure_project`; `None` when no team is set | `str` or `None` | as `ensure_project` |

`ShortcutStoryReader` has `roadmap_id` (the leading `P`, `E` or `T` identifier), `kind_of` and `read` (a story as a
`BoardItem`, or `None` when it has no roadmap ID). Its `milestone` is always `None`.

### Credentials, limits, paging and retries

| Topic | What the code does |
| --- | --- |
| Credential | A token in the header `Shortcut-Token`, from `HSCAFFOLD_SHORTCUT_TOKEN`, then the keyring, read once per client. None found raises `SEProjectToolUnauthorizedError` |
| Timeout | 30 seconds a request |
| Paging | None: each list is read in one answer |
| Retries | A `429` is retried at most 3 times with a fixed wait of 2 seconds (`Retry-After` is not read). Then `SEProjectToolRateLimitedError` |
| Errors | `401` and `403` are `SEProjectToolUnauthorizedError`. Any other status of 400 or more is `SEProjectToolRefusedError` with Shortcut's `message`. An unreachable host is `SEProjectToolUnreachableError`, and a body that is not JSON is refused |

## 🕸️ Code graph

![graphify graph of pm/shortcut](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. Its labelled nodes include ``ShortcutAdapter``,
``ShortcutRestClient`` and ``ShortcutStoryReader``.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/pm/shortcut
```

## 📁 Structure

```text
shortcut/
├── __init__.py      # The package of the Shortcut adapter
├── shortcut.py      # ShortcutAdapter: the operations of the interface, entry point shortcut
├── client/
│   ├── __init__.py  # The package of the REST client
│   └── client.py    # ShortcutRestClient: HTTP, the token, retries and the error statuses
└── reader/
    ├── __init__.py  # The package of the story reader
    └── reader.py    # ShortcutStoryReader: a story read as a board item
```

## 🚀 Usage

A team sets the tool to ``shortcut`` in `harness.yaml`, and names its team in ``project-management.project``:

```yaml
project-management:
  tool: shortcut
  project: harness-team
```

The lookup of [`AdapterLookup`](../../lookup/lookup.py) then builds ``ShortcutAdapter``, and each command reads the degradation
of the operation it asked for.

## 🔧 Configuration

| Key | Setting | What it sets |
| --- | --- | --- |
| `project-management` | `tool` | `shortcut`, required |
| `project-management` | `project` | The team's mention name or its name (Proposed, [REQ-T04-11](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md)) |

The column mapping is a `ColumnMapping` that the caller of `AdapterLookup.project_tool` passes in. The `project-management.columns` key that would fill it is not in the configuration model yet ([REQ-T04-05](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md), P6).

The token is not in `harness.yaml`. It is stored with `hscaffold credentials set shortcut`, or given in the variable
``HSCAFFOLD_SHORTCUT_TOKEN``.

## 🔐 Permissions of the token

The token is the least-privilege credential documented for this adapter ([REQ-T08-05](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)):

- **The credential is `shortcut`**, stored with `hscaffold credentials set shortcut` or in ``HSCAFFOLD_SHORTCUT_TOKEN``, and never in `harness.yaml` (Proposed).
- **It is an API token of the person**, sent in the ``Shortcut-Token`` header (Proposed).
- **No scope is read from the token.** `check_access` returns the member and the team it reads, and its `granted` list is the constant `read`, `write`, the same as `needed`, whatever the token can do.
- **It has the rights of its member.** The member must be allowed to create and edit stories, epics, labels and objectives,
  and nothing else is needed. A token with more rights than that is not needed by the adapter.
- **The token never appears** in an answer, a log line or an error. Logs, errors and answers never show the token, though they may show Shortcut's refusal message, paths, handles and story names.

## ✅ Testing

The tests run against the recorded Shortcut API, so no network connection is needed. They run on Windows, macOS and Linux:

```bash
uv run pytest tests/contract/pm/shortcut tests/extension/adapter/pm/shortcut -n 2
```

## 📖 Related documentation

- [REQ-T04-11](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-11-shortcut.md): the Shortcut adapter (Proposed).
- [REQ-T04-07](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md): the assignees of the board items.
- [REQ-T04-05](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-05-columns-mapped-in-harness-yaml.md): the columns mapped in `harness.yaml`.
- [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): the adapter interface.
- [REQ-T08-05](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md): the least-privilege tokens.
- [BR-F6-06](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md), [UC-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md), [UC-F6-02](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-02-move-a-card-as-its-ticket-progresses.md) and [E-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md): the board of the roadmap.
- [The adapters of `pm/`](../README.md): the other adapters and the lookup.

<p align="center"><sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
