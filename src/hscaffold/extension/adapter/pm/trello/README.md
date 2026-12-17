<p align="center">
  <h1 align="center">🟦 <code>pm/trello/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence AGPL-3.0" src="https://img.shields.io/badge/licence-AGPL--3.0-663399">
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
- **The columns are the person's lists.** A ticket state goes to the list named by its column in ``project-management.columns``
  ([BR-F6-06](../../../../../../docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-06-columns-map-to-each-tool-s-own-states.md)).
  A list the board lacks is named in the error with the instruction to create it. The adapter never creates a list.
- **A refused move is reported, never a crash of the run.** When Trello refuses a move, the adapter logs it at ``ERROR`` and
  raises ``SEProjectToolTransitionError`` with the state it moved from and to, and what to check on the board.
- **Links live where Trello can read them.** Trello has no parent or blocked-by link, so the link is written in the card's
  description block and attached as a card link where the board has one. The closest link used is reported as a degradation.
- **A claim is one member.** An assignment sets the card's member to the account found from the handle. A card that another
  member holds is refused with ``SEProjectToolClaimedError``.
- **Milestones are labels, and closing is Trello's complete mark.** Trello has no milestones: a milestone is carried as a
  label, and the operations on milestones degrade with that reason. Closing a card marks it complete and keeps it in its list
  with its members.

## ⚙️ How it works

```mermaid
flowchart LR
    Command[Engine command] --> Adapter[TrelloAdapter]
    Adapter --> Board[TrelloBoard]
    Adapter --> Description[CardDescription]
    Board --> Api[TrelloApi]
    Adapter --> Api
    Api --> Store[Credential store]
    Api --> Trello[(Trello REST API)]
```

The steps, in the order they run:

1. **Select.** The entry point ``trello``, in the group ``hscaffold.pm_tools`` of the [`pyproject.toml`](../../../../../../pyproject.toml),
   names [`TrelloAdapter`](trello.py). ``project-management.tool: trello`` selects it through the
   [lookup](../../lookup/tool_lookup.py), and the adapter is built from the project-management section and the column mapping
   ([I-T04-01](../../../../../../docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)).
2. **Name the board.** ``project-management.project`` is the name of the board. [`TrelloBoard`](reader/reader.py) finds the board
   by that name and reads its lists, labels and members. With no name set, the adapter builds with no board. Most operations then
   return the degradation ``No Trello board is set`` with the instruction to set ``project-management.project``, but
   ``list_items`` and ``check_columns`` return an empty list, ``find_account`` and ``board_url`` return ``None``, and
   ``describe`` lists no capability. No call is made and no credential is read.
3. **Call.** [`TrelloApi`](client/client.py) sends each call with the API key and the token in the ``Authorization`` header,
   and the parameters of a POST or a PUT in a form body, so that a long description is no part of the address.
   It waits and retries a rate-limited call within its limit, and maps a refusal, a missing credential or an unreachable
   host to the errors of the interface.
4. **Describe.** [`CardDescription`](reader/description.py) writes the block the engine keeps at the end of a card's description:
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
| ``link`` | Writes the link in the description and attaches it as a card link, degrading to the closest link | Degradation |
| ``assign``, ``unassign`` | Sets or clears the card's member, refusing a card another member holds | Degradation |
| ``ensure_milestone``, ``close_milestone`` | Degrades: a milestone is a label on Trello | Degradation |

## 🕸️ Code graph

![graphify graph of pm/trello](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together,
and a dashed edge a link graphify inferred rather than read. The [graph report](.graphify/GRAPH_REPORT.md) lists its
communities and its most connected nodes.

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
    ├── description.py  # CardDescription: the block of the engine at the end of a card's description
    └── reader.py       # TrelloBoard: the board named by project-management.project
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

<p align="center"><sub>Part of <a href="../../../../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · AGPL-3.0</sub></p>
