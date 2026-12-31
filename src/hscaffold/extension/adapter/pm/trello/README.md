<p align="center">
  <h1 align="center">🟦 <code>pm/trello/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  The **Trello project-management adapter**: one **card per phase, epic and ticket** of the roadmap, moved between the
  **lists of the board** as the ticket moves, with the **links written in the card's description** and a token that holds
  **only the read and write permissions**.
</p>

> [!NOTE]
> **Status:** built by ticket `T4.13`, with its tests. It is the adapter of `project-management.tool: trello` in
> `harness.yaml` ([REQ-T04-09](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-09-trello.md)).
> Trello has no native parent, blocked-by or milestone, so those are written in the card or degraded.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [🔐 Credentials and least privilege](#-credentials-and-least-privilege)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

``TrelloAdapter`` implements the interface of [`ProjectToolAdapter`](../tool.py) on Trello's REST API. It is the
adapter a team uses when its board lives in Trello: the commands of the harness create the board's cards from the
roadmap, move them as the tickets move, and read them back, through the same operations as every other tool
([I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)).

It sits in the adapter layer, imports the engine's models, and imports no other adapter. It delivers
[REQ-T04-09](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-09-trello.md),
the card creation of [UC-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md),
the assignees of [REQ-T04-07](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md),
and the credentials of [REQ-T08-05](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)
and [REQ-T08-03](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md).

## 💼 Business logic

- **One card per item, never a duplicate.** A phase, an epic and a ticket each become one card, titled with its roadmap ID
  (for instance ``T4.13 Trello adapter``). A card whose title already starts with that ID is found and returned, not created
  again, so a second run of the board creation adds nothing ([UC-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)).
- **The columns are the person's lists.** A ticket state goes to the list named by its column in the column mapping
  ([BR-F6-06](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)).
  A list the board lacks is named in the error with the instruction to create it. The adapter never creates a list.
- **A refused move is reported, never a crash of the run.** When Trello refuses a move, the adapter logs it at ``ERROR`` and
  raises ``SEProjectToolTransitionError`` with the state it moved from and to, and what to check on the board.
- **Links live where Trello can read them.** Trello has no parent or blocked-by link, so the link is written in the card's
  description block, and the target card is attached to the source card as a link. `link` always returns a `Degradation` ("Trello has no parent link" or "no blocked-by link") once it has written both, even when both writes worked: the degradation says where the link is kept, and the writes are not undone.
- **A claim is one member.** An assignment sets the card's member to the account found from the handle. A card that another
  member holds is refused with ``SEProjectToolClaimedError``.
- **Milestones are not created.** Trello has no milestones: `ensure_milestone` and `close_milestone` return a `Degradation` that
  says the phase is a card of its own and its tickets carry its label, and they write nothing. Closing a card marks it complete and keeps it in its list
  with its members.

## ⚙️ How it works

**Interface version 2.** The adapter implements version 2 of [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), in which every operation that calls the tool is a coroutine that the caller awaits, with no thread ([D59](../../../../../../docs/specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)). The operations of the adapter are coroutines. They await the reader's calls (`find_board`, `ensure_board`, `require_board`, `lists`, `labels`, `label_ids` and `members`) and the client's `request` and `permissions` methods, which await `_send_async`. `describe` and `board_url` stay synchronous, and so does the parsing of an answer, which send nothing.

```mermaid
flowchart LR
    Command[Engine command] --> Adapter[TrelloAdapter]
    Adapter -- awaits --> Reader[TrelloReader]
    Reader -- awaits --> Api[TrelloApi]
    Adapter -- awaits --> Api
    Api --> Store[Credential store]
    Api --> Trello[(Trello REST API)]
```

The steps, in the order they run:

1. **Select.** The entry point ``trello``, in the group ``hscaffold.pm_tools`` of the [`pyproject.toml`](../../../../../../pyproject.toml),
   names [`TrelloAdapter`](trello.py). ``project-management.tool: trello`` selects it through the
   [lookup](../../lookup/lookup.py), and the adapter is built from the project-management section and the column mapping
   ([I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)).
2. **Name the board.** ``project-management.project`` is the name of the board. [`TrelloReader`](reader/reader.py) finds the board
   by that name and reads its lists, labels and members. With no name set, the adapter builds with no board. Most operations then
   return the degradation ``No Trello board is set`` with the instruction to set ``project-management.project``, but
   ``list_items`` and ``check_columns`` return an empty list, ``find_account`` and ``board_url`` return ``None``, and
   ``describe`` lists no capability. No call is made and no credential is read.
3. **Call.** [`TrelloApi`](client/client.py) sends each call with the API key and the token in the ``Authorization`` header,
   and the parameters of a POST or a PUT in a form body, so that a long description is no part of the address.
   It waits and retries a rate-limited call within its limit, and maps a refusal, a missing credential or an unreachable
   host to the errors of the interface.
4. **Describe.** `TrelloReader` writes the block the engine keeps at the end of a card's description:
   the separator line, then one ``<key>: <value>`` line per value. It holds the kind of the item, its parent and blocked-by
   links, and a filed issue's fingerprint, and it reads them back.
5. **Operate.** [`trello.py`](trello.py) holds the operations: creating a card, reading and listing cards, moving a card to the
   list of its state, closing it, linking it, and assigning it. Each one that cannot act on Trello returns a
   ``Degradation`` with what the person does instead.

### What each operation does

| Operation | On Trello | Without a board |
| --- | --- | --- |
| ``create_item``, ``update_item``, ``read_item`` | Creates, updates and reads cards, with the kind and the links in the description | Degradation |
| ``list_items`` | Lists the cards that start with a roadmap ID | An empty list |
| ``move_item`` | Moves the card to the list of its mapped column, and raises the transition error on a refusal | Degradation |
| ``close_item`` | Marks the card complete, with its list and its members kept | Degradation |
| ``link`` | Writes the link in the description and attaches the target as a card link, then always returns a `Degradation` that says where the link is kept | Degradation |
| ``assign``, ``unassign`` | Sets or clears the card's member, refusing a card another member holds | Degradation |
| ``ensure_milestone``, ``close_milestone`` | Always degrades: the phase is a card, and its tickets carry its label | Degradation |

### The operations

`TrelloAdapter` (ID `trello`) implements the 21 operations of [`ProjectToolAdapter`](../tool.py). Its capabilities are
`assignees`, `labels` and `transitions`: Trello has no parent link, no blocking link and no milestone, and `describe`
lists no capability while no board is named. The board is the open board named by `project-management.project`, found
with `GET /members/me/boards?filter=open`, and its lists are the columns. The engine keeps its own data at the end of a
card's description, after the line `--- hscaffold ---`, as `<key>: <value>` lines (`hscaffold-kind`,
`hscaffold-parent`, `hscaffold-blocked-by`, `hscaffold-fingerprint`, `hscaffold-issue-kind`). All calls go to
`https://api.trello.com/1` (written `/...`); a `POST` or `PUT` sends its parameters as a form body, a `GET` or `DELETE`
in the address. A card's fields read are `name,desc,idList,closed,dueComplete,idMembers,idLabels,url`.

With no board name set, every operation below but `describe` makes no call: those that return a value return the
`Degradation` "No Trello board is set", and `check_columns` and `list_items` return `[]`, `find_account` and `board_url`
`None`. A named board that does not exist raises `SEProjectToolRefusedError`, except in `ensure_project`.

| Operation | What it does | Real call | Returns | Raises or refuses |
| --- | --- | --- | --- | --- |
| `describe` | Names the adapter | none | `ToolDescription`, with no capability when no board is named | nothing |
| `check_access` | Reads the member and the token's permissions | `GET /members/me?fields=fullName,username`, `GET /tokens/<token>?fields=permissions` | `AccessCheck`: `granted` is `read` and `write` as the token holds them, against `needed` `read`, `write` | `SEProjectToolUnauthorizedError` on a `401` |
| `ensure_project` | Finds the board by name, or creates it with no default lists | `GET /members/me/boards`, else `POST /boards` | `ProjectBoard` | `SEProjectToolRefusedError` when Trello answers no id |
| `columns` | Lists the open lists | `GET /boards/<id>/lists?filter=open&fields=name` | `List[str]`. A repeated list name counts once | `SEProjectToolRefusedError` when the board is missing |
| `check_columns` | Names the ticket states whose column is not an open list | as `columns` | `List[TicketState]` | as above |
| `create_item` | Creates a card once per roadmap ID | lists, members and labels of the board, `GET /boards/<id>/cards/all`, `POST /labels` for each missing label (the milestone, if named, is a label too), then `POST /cards` in the backlog list when mapped, else the first list | `BoardItem`. The name takes the prefix `<roadmap ID> `, and the description ends with the `hscaffold-kind` line. A card holding a fingerprint is not an item | `SEProjectToolColumnError` when the backlog list is missing, or the board has no list |
| `update_item` | Rewrites name, description and labels | `GET /cards/<id>`, `PUT /cards/<id>` with `name`, `desc` and `idLabels`, then a read | `BoardItem`. The engine's block of the description is kept, the labels are added to the existing ones | `SEProjectToolRefusedError` |
| `read_item` | Reads one card | `GET /cards/<id>`, then lists, members and labels | `BoardItem`: the column is the ticket state of the list, `closed` is a closed or `dueComplete` card, the assignee the first member, the parent and blockers come from the description lines | as above |
| `list_items` | Lists the cards that start with a roadmap ID | `GET /boards/<id>/cards/all` | `List[BoardItem]`. Cards that hold a fingerprint are skipped | as above |
| `link` | Writes the link in the source card | `GET /cards/<to>`, `GET /cards/<from>`, `PUT /cards/<from>` with the `hscaffold-parent` or `hscaffold-blocked-by` line, `GET /cards/<from>/attachments`, `POST /cards/<from>/attachments` with the target's url | a `Degradation` every time ("Trello has no parent link", or no blocked-by link), after the line and the attachment are written. A second call writes nothing twice | `SEProjectToolRefusedError` |
| `move_item` | Moves a card to the list of a state | lists, `GET /cards/<id>`, `PUT /cards/<id>` with `idList`, then a read | `BoardItem` | `SEProjectToolColumnError` with no mapping or when the list is not open. `SEProjectToolTransitionError` naming both lists when Trello refuses |
| `close_item` | Marks the card complete | `PUT /cards/<id>` with `dueComplete` true, then a read | `BoardItem`. The card stays in its list | `SEProjectToolRefusedError` |
| `ensure_milestone` | Would create a milestone | none | a `Degradation`: the phase is a card, and its tickets carry its label | always degrades |
| `close_milestone` | Would close one | none | a `Degradation` | always degrades |
| `ensure_labels` | Creates the missing labels, with no colour | `GET /boards/<id>/labels`, `POST /boards/<id>/labels` | `None` | nothing special |
| `assign` | Adds the member to the card | `GET /cards/<id>`, `POST /cards/<id>/idMembers`, then a read | `BoardItem`. The same member again changes nothing | `SEProjectToolClaimedError` naming the holder when another member holds the card |
| `unassign` | Removes every member | `GET /cards/<id>`, `DELETE /cards/<id>/idMembers/<member>` | `None` | nothing special |
| `find_account` | Looks a member up by username | `GET /boards/<id>/members?fields=fullName,username` | `ToolAccount`, or `None`. The match is exact | nothing special |
| `remove_label` | Removes a label | `GET /boards/<id>/labels`, `GET /cards/<id>`, `DELETE /cards/<id>/idLabels/<label>` | `None`. A label the card does not hold changes nothing | nothing special |
| `file_issue` | Files a card once per fingerprint | `GET /boards/<id>/cards/all` looking for the fingerprint line, then `POST /cards` with the `hscaffold-fingerprint` and `hscaffold-issue-kind` lines | `FiledIssue`, the existing card when found | `SEProjectToolColumnError` when no list exists |
| `board_url` | Gives the board's address | `GET /members/me/boards` | `str`, or `None` when the board does not exist | nothing special |

`TrelloReader` has `find_board`, `ensure_board`, `require_board`, `lists`, `labels`, `label_ids`, `members`, `body_of`,
`values_of`, `with_body` and `with_values`. `TrelloApi` has `request` and `permissions`.

`lists` returns the board's lists as `ToolColumn` models, and `labels` returns its labels as `ToolLabel` models
([`model/extension/adapter/pm/tool/`](../../../../model/extension/adapter/pm/tool/)). `members`
returns the board's members as `ToolAccount` models. The context of one operation, the columns, the members and the
labels together, is read once and passed on as these three typed lists, never as a dictionary.

### Credentials, limits, paging and retries

| Topic | What the code does |
| --- | --- |
| Credential | Two secrets: the API key (`trello-key`, from `HSCAFFOLD_TRELLO_KEY_TOKEN`) and the person's token (`trello`, from `HSCAFFOLD_TRELLO_TOKEN`), each then from the keyring. Both are sent in `Authorization: OAuth oauth_consumer_key="<key>", oauth_token="<token>"`. A value with a control character or a non-ASCII character raises `SEProjectToolUnauthorizedError`. Trello's own error text is cut to 200 characters, with the key and the token masked as `********` |
| Timeout | 30 seconds a request |
| Paging | None: boards, lists, labels, members and cards are each read in one answer, with `cards/all` for every card |
| Retries | A `429` is retried at most 2 times, waiting `Retry-After`, else 2 seconds then 4 seconds, never more than 60 seconds. Then `SEProjectToolRateLimitedError` |
| Errors | `401` is `SEProjectToolUnauthorizedError`. A `404` is `SEProjectToolRefusedError`. Any other status of 300 or more is the refusal the call names, usually `SEProjectToolRefusedError`, with Trello's text. An unreachable host is `SEProjectToolUnreachableError` |

## 🕸️ Code graph

![graphify graph of pm/trello](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/adapter/pm/trello
```

## 📁 Structure

```text
trello/
├── __init__.py         # The package of the Trello adapter
├── trello.py           # TrelloAdapter: the operations of the interface, entry point trello
├── client/
│   └── client.py       # TrelloApi: one authenticated call to Trello's REST API
└── reader/
    └── reader.py       # TrelloReader: the board of the project, and the engine's block in a card's description
```

## 🚀 Usage

A team sets the tool and the board's name in `harness.yaml`. Both are read from the project-management section, and the board
name is the one shown in Trello:

```yaml
project-management:
  tool: trello
  project: Harness-Scaffold roadmap
```

The credentials are set beforehand, as described below. The lists named by the columns must exist on the board: the adapter
never creates one, and ``check_columns`` names each list that is missing. The wiring of ``doctor`` to that check comes with P6.

## 🔐 Credentials and least privilege

The adapter uses two credentials, both read from the credential store and never from `harness.yaml`:

| Credential | Set with | Environment variable (CI) | Holds |
| --- | --- | --- | --- |
| The API key | `hscaffold credentials set trello-key` | `HSCAFFOLD_TRELLO_KEY_TOKEN` | Trello's API key of the application |
| The person's token | `hscaffold credentials set trello` | `HSCAFFOLD_TRELLO_TOKEN` | The token of the person, with the **read** and **write** permissions only, and **no account scope** |

- **Least privilege.** The token is requested with the read and write permissions only, and no account scope: the adapter
  needs no more ([REQ-T08-05](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).
  The permissions are declared in ``TrelloApi`` and checked against what the token grants.
- **Sent in the header.** Both the key and the token go in the ``Authorization`` header of each call, never in a query
  string. The one exception is ``permissions``, which puts the token in the path of ``GET /tokens/<token>``: that address
  is never logged. A key or a token with a line break or a control character is refused before any call. They are never
  written to a file, never logged, and never quoted in an error or an answer
  ([REQ-T08-03](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- **Variables before the keyring.** A variable overrides the operating system's keyring when it is set, as in
  [the credential package](../../../../core/credential/README.md), which holds the environment names of every credential.

## ✅ Testing

The tests run against a recorded Trello API and a stand-in server that answers in the shape of that recording, including a
workflow that forbids a move. They are expected to pass on Windows, macOS and Linux
([REQ-T04-09](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-09-trello.md)).

```bash
uv run pytest tests/extension/adapter/pm/trello -n 2
uv run pytest tests/contract/pm/trello -n 2
```

## 📖 Related documentation

- [REQ-T04-09](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-09-trello.md): the Trello adapter.
- [I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md): the adapter interface.
- [REQ-T04-07](../../../../../../docs/specs/03-technical/t04-project-management-adapters/requirements/req-t04-07-assignees-of-the-board-items.md): the assignees of the board items.
- [UC-F6-01](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md): create the board from the roadmap.
- [BR-F6-06](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md): the columns map to each tool's own states.
- [REQ-T08-05](../../../../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md): the least-privilege tokens, documented per adapter.
- [The adapters of `pm/`](../README.md): the other adapters and the lookup.

<p align="center"><sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
